"""Standalone normal-discovery guards for real reactive Aura histories."""
from copy import deepcopy
from pathlib import Path
import sys,unittest
sys.dont_write_bytecode=True
ROOT=next(p for p in Path(__file__).resolve().parents if(p/'src/magic/tests/duel').is_dir())
sys.path.insert(0,str(ROOT/'src/magic/tests/duel'));sys.path.insert(0,str(Path(__file__).resolve().parent))
import aura_damage_and_lifecycle_riders_recipes as m

class ReactiveAuras(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=m.profiles();cls.oracle={n:v['oracle']for n,v in(p['sources']|p['witnesses']).items()};cls.rows={n:v['registry']for n,v in(p['sources']|p['witnesses']).items()}
        cls.names={v['registry']['csvid']:n for n,v in p['sources'].items()}
    def board(self,cid,mode='own',p=0):
        b=m.Board(self.rows[self.names[cid]],p,mode,self.rows,self.oracle);b.run();return b
    def declaration(self,cid):
        r=self.oracle[self.names[cid]];shape=m.classify(r,cid)
        return dict(family=m.FAMILY,version=2,params=shape,variants=m.variants(shape),oracle_text=r['oracle_text'])
    def test_exact_fourteen_source_and_witness_scope(self):
        self.assertEqual(set(m.MODES),{1319,5434,575,6539,8369,50,462,473,8872,12269,10611,2745,16874,566});m.validate_witnesses(self.oracle,self.rows)
        self.assertNotIn('Battlegrowth',self.rows)
    def test_whole_Oracle_and_independent_witness_pins(self):
        r=deepcopy(self.oracle[self.names[m.BOND]]);r['oracle_text']=r['oracle_text'].replace("equal to that creature's toughness",'2')
        with self.assertRaises(ValueError):m.spec(self.declaration(m.BOND),r)
        o=deepcopy(self.oracle);o['Hill Giant']['toughness']='2'
        with self.assertRaises(ValueError):m.validate_witnesses(o,self.rows)
    def test_strict_JSON_declarations(self):
        c=m.WARD;r=self.oracle[self.names[c]]
        for change in({'version':2.0},{'version':True},{'family':'other'},{'params':dict(csvid=float(c),printed_cost=r['mana_cost'],model=m.MODELS[c])},
                       {'variants':[]},{'variants':['own_0','own_0']},{'variants':['unknown_0']}):
            d=self.declaration(c);d.update(change)
            with self.assertRaises(ValueError):m.spec(d,r)
    def test_all_cases_clear_pools_and_never_forge_game_history(self):
        for c in m.MODES:
            for v in m.variants(dict(csvid=c)):
                mode,p=v.rsplit('_',1);b=self.board(c,mode,int(p))
                initial=[s for s in b.steps[:16]if s['op']=='set_mana']
                self.assertEqual([(s['player'],s['color'],s['value'])for s in initial],[(p,k,0)for p in(0,1)for k in range(6)])
                self.assertFalse(any(s['op']in('can_cast','require_can_cast','set_counter','set_history','set_card_state','set_life','reset_death_history','ai_turns','ai_roundtrip')for s in b.steps))
    def test_negative_payment_fields_have_no_mana_producers(self):
        for c in m.MODES:
            for mode in('unfunded','short','wrong_color'):
                b=self.board(c,mode);self.assertIn(dict(op='cast',ref='source',value=0),b.steps)
                for o in b.objects.values():
                    if o['player']==0 and o['zone']=='battlefield':
                        self.assertNotIn('Land',self.oracle[o['name']]['type_line']);self.assertNotIn('Add {',self.oracle[o['name']]['oracle_text'])
    def test_actual_paid_Aura_cast_and_pending_target_loss(self):
        for c in m.MODES:
            b=self.board(c);self.assertIn(dict(op='cast',ref='source',value=1),b.steps);self.assertEqual(b.attached,'host')
            b=self.board(c,'lost_target');self.assertEqual(b.objects['host']['zone'],'hand');self.assertEqual(b.objects['source']['zone'],'graveyard')
            self.assertTrue(any(s['op']=='announce_spell'and s['ref']=='source'for s in b.steps));self.assertTrue(any(s['op']=='cast_response'and s['ref']=='bounce'for s in b.steps))
    def test_cloak_Aura_owner_life_is_not_recipient_lifelink(self):
        self.assertEqual(self.board(m.CLOAK,'unblocked').life,[24,16]);self.assertEqual(self.board(m.CLOAK,'trample').life,[24,18])
        self.assertEqual(self.board(m.CLOAK,'foreign_damage').life,[20,20]);self.assertEqual(self.board(m.CLOAK,'other_damage').life,[20,15])
        self.assertEqual(self.board(m.CLOAK,'prevented_player').life,[23,17])
    def test_soul_link_dealt_and_received_packets_each_gain_for_owner(self):
        self.assertEqual(self.board(m.SOUL,'bidirectional').life,[24,20]);self.assertEqual(self.board(m.SOUL,'received_noncombat').life,[22,20])
        self.assertEqual(self.board(m.SOUL,'dealt_noncombat').life,[23,17]);self.assertEqual(self.board(m.SOUL,'foreign_damage').life,[20,20])
        self.assertEqual(self.board(m.SOUL,'foreign_received').life,[22,20]);self.assertEqual(self.board(m.SOUL,'second_packet').life,[24,20])
        b=self.board(m.SOUL,'prevented_received');self.assertEqual(b.life,[20,20]);self.assertEqual(b.marks.get('host',0),0);self.assertTrue(b.armor)
    def test_backfire_restricts_damage_to_Aura_owner_and_reflection_source(self):
        self.assertEqual(self.board(m.BACKFIRE,'to_Aura_owner').life,[17,17]);self.assertEqual(self.board(m.BACKFIRE,'to_other_player').life,[20,17])
        self.assertEqual(self.board(m.BACKFIRE,'blocked').life,[20,20]);self.assertEqual(self.board(m.BACKFIRE,'self_player').life,[14,20])
        b=self.board(m.BACKFIRE,'prevented_player');self.assertEqual(b.life,[17,20]);self.assertEqual([x['amount']for x in b.damage_history],[2,1])
    def test_guilty_reflection_actual_damage_prevention_and_indestructibility(self):
        b=self.board(m.GUILT,'unblocked');self.assertEqual(b.life,[20,17]);self.assertEqual(b.objects['host']['zone'],'graveyard');self.assertEqual(b.objects['source']['zone'],'graveyard')
        b=self.board(m.GUILT,'prevented_reflection');self.assertEqual(b.life,[20,15]);self.assertEqual(b.objects['host']['zone'],'battlefield');self.assertEqual(b.marks.get('host',0),0)
        b=self.board(m.GUILT,'indestructible');self.assertEqual(b.marks['host'],3);self.assertEqual(b.objects['host']['zone'],'battlefield')
        self.assertEqual(self.board(m.GUILT,'other_damage').objects['host']['zone'],'battlefield')
    def test_frozen_solid_real_untap_boundary_and_external_untap(self):
        self.assertTrue(self.board(m.FROZEN,'skip_untap').tapped['host']);self.assertTrue(self.board(m.FROZEN,'foreign_untap').tapped['host'])
        self.assertFalse(self.board(m.FROZEN,'external_untap').tapped['host']);self.assertFalse(self.board(m.FROZEN,'removed_untap').tapped['host'])
        b=self.board(m.FROZEN,'external_untap');self.assertEqual([s['value']for s in b.steps if s['op']=='choose_dialog'],[0,1])
    def test_frozen_damage_destruction_is_not_lethal_damage_only(self):
        for mode in('noncombat','combat_damage'):self.assertEqual(self.board(m.FROZEN,mode).objects['host']['zone'],'graveyard')
        self.assertEqual(self.board(m.FROZEN,'other_damage').objects['host']['zone'],'battlefield')
        self.assertEqual(self.board(m.FROZEN,'prevented_received').objects['host']['zone'],'battlefield')
        self.assertEqual(self.board(m.FROZEN,'indestructible').objects['host']['zone'],'battlefield')
    def test_creature_bond_last_known_toughness_not_legacy_constant(self):
        self.assertEqual(self.board(m.BOND,'dies').life,[17,20]);self.assertEqual(self.board(m.BOND,'toughness_large').life,[14,20]);self.assertEqual(self.board(m.BOND,'growth_lki').life,[14,20])
        self.assertEqual(self.board(m.BOND,'combat_death').life,[17,20]);self.assertEqual(self.board(m.BOND,'prevented_player').life,[18,20])
        self.assertEqual(self.board(m.BOND,'bounce_not_death').life,[20,20]);self.assertEqual(self.board(m.BOND,'exile_not_death').life,[23,20]);self.assertEqual(self.board(m.BOND,'removed_before_death').life,[20,20])
        b=self.board(m.BOND,'growth_lki');self.assertEqual(b.objects['growth']['zone'],'graveyard');self.assertEqual(b.objects['host']['zone'],'graveyard')
    def test_mutation_counter_history_is_actual_recipient_upkeep(self):
        self.assertEqual(self.board(m.MUTATION,'first_upkeep').minus['host'],1);self.assertEqual(self.board(m.MUTATION,'foreign_upkeep').minus['host'],1)
        self.assertEqual(self.board(m.MUTATION,'opposing_upkeep').minus.get('host',0),0);self.assertEqual(self.board(m.MUTATION,'two_upkeeps').minus['host'],2)
        b=self.board(m.MUTATION,'remove_keeps_counters');self.assertEqual(b.minus['host'],1);self.assertEqual(b.stat('host','toughness'),2)
        b=self.board(m.MUTATION,'lethal_boundary');self.assertEqual(b.minus['host'],6);self.assertEqual(b.objects['host']['zone'],'graveyard');self.assertEqual(b.objects['source']['zone'],'graveyard')
    def test_ward_blocking_direction_and_real_artifact_damage(self):
        self.assertEqual([s['value']for s in self.board(m.WARD,'artifact_blocker').steps if s['op']=='block'],[0])
        self.assertEqual([s['value']for s in self.board(m.WARD,'nonartifact_blocker').steps if s['op']=='block'],[1])
        b=self.board(m.WARD,'artifact_incoming');self.assertEqual([s['value']for s in b.steps if s['op']=='block'],[1]);self.assertEqual(b.marks.get('host',0),0)
        self.assertEqual(self.board(m.WARD,'nonartifact_damage').marks['host'],2)
    def test_ward_probes_use_real_paid_counter_bearing_source(self):
        for mode in('artifact_ability_probe','opponent_artifact_probe'):
            b=self.board(m.WARD,mode);self.assertEqual(b.objects['trike']['zone'],'battlefield');self.assertEqual(b.plus['trike'],3)
            self.assertTrue(any(s['op']=='cast'and s.get('ref')=='trike'for s in b.steps))
            self.assertEqual([(s['other'],s['value'])for s in b.steps if s['op']=='probe_activation_target'],[('host',0),('other',1)])
        b=self.board(m.WARD,'nonartifact_ability');self.assertEqual(b.marks['host'],1);self.assertTrue(b.tapped['pinger'])
    def test_ward_existing_Equipment_must_remain_despite_new_target_prohibition(self):
        b=self.board(m.WARD,'existing_equipment');casts=[s['ref']for s in b.steps if s['op']=='cast'];self.assertEqual(casts[:2],['equipment','source'])
        self.assertTrue(b.equipment);self.assertEqual(b.stat('host','power'),5);self.assertEqual(b.mana[0],[1,0,0,0,0,0])
        self.assertIn(dict(op='probe_activation_target',ref='equipment',other='host',index=-1,value=0),b.steps)
    def test_real_Caltrops_damage_and_complete_declaration(self):
        protected=self.board(m.WARD,'caltrops');bare=self.board(m.WARD,'caltrops_bare')
        self.assertEqual(protected.marks.get('host',0),0);self.assertEqual(bare.marks['host'],1)
        for b in(protected,bare):
            self.assertTrue(any(s['op']=='cast'and s.get('ref')=='caltrops'for s in b.steps))
            self.assertEqual(sum(s['op']=='finish_attackers'for s in b.steps),1)
    def test_pending_spell_probe_uses_real_stack_and_retains_actual_target(self):
        b=self.board(m.WARD,'pending_spell_probe');cast=next(i for i,s in enumerate(b.steps)if s['op']=='cast'and s.get('ref')=='hit')
        queries=[i for i,s in enumerate(b.steps)if s['op']=='can_target_creature'];resolve=next(i for i in range(cast+1,len(b.steps))if b.steps[i]['op']=='resolve')
        self.assertTrue(all(cast<i<resolve for i in queries));self.assertEqual(len(queries),2);self.assertEqual(b.objects['hit']['zone'],'graveyard');self.assertEqual(b.marks['other'],2)
        self.assertFalse(any(s['op']=='assert_zone'for s in b.steps[cast:resolve]))
    def test_real_phase_provenance_snapshot_and_no_dead_reference_queries(self):
        for c in m.MODES:
            b=self.board(c,'replay');self.assertEqual(sum(s['op']=='restore'for s in b.steps),1);self.assertIn(dict(op='assert_recorded_state'),b.steps)
            for v in m.variants(dict(csvid=c)):
                mode,p=v.rsplit('_',1);b=self.board(c,mode,int(p));s=b.steps
                for i,x in enumerate(s):
                    if x['op']=='untap_step':self.assertEqual(s[i-1],dict(op='advance_turn'));self.assertEqual(set(x),{'op','player'})
            b=self.board(c,'leave_host');tail=b.steps[max(i for i,s in enumerate(b.steps)if s['op']=='cast')+1:]
            self.assertFalse(any(s['op']=='assert_card'and s.get('ref')in('host','source')for s in tail))

class Followers(unittest.TestCase):
    setUpClass=ReactiveAuras.__dict__['setUpClass']
    board=ReactiveAuras.board
    declaration=ReactiveAuras.declaration
    def test_link_no_received_damage_gain_and_foreign_owner(self):
        self.assertEqual(self.board(m.LINK,'unblocked').life,[23,17]);self.assertEqual(self.board(m.LINK,'bidirectional').life,[23,20])
        self.assertEqual(self.board(m.LINK,'received_noncombat').life,[20,20]);self.assertEqual(self.board(m.LINK,'foreign_damage').life,[20,20])
        self.assertEqual(self.board(m.LINK,'dealt_noncombat').life,[23,17])
    def test_shadows_actual_received_packets_and_scope(self):
        self.assertEqual(self.board(m.SHADOWS,'received_noncombat').life,[18,20]);self.assertEqual(self.board(m.SHADOWS,'foreign_received').life,[20,18])
        self.assertEqual(self.board(m.SHADOWS,'second_packet').life,[16,20]);self.assertEqual(self.board(m.SHADOWS,'unblocked').life,[20,17])
        self.assertEqual(self.board(m.SHADOWS,'bidirectional').life,[19,20]);self.assertEqual(self.board(m.SHADOWS,'prevented_received').life,[20,20])
        self.assertEqual(self.board(m.SHADOWS,'removed_then_damage').life,[20,20]);self.assertEqual(self.board(m.SHADOWS,'reflected_prevention').life,[19,20])
    def test_damage_destruction_aliases_printed_payment_and_real_scope(self):
        for cid in(m.MIRE,m.MORTAL):
            self.assertEqual(self.board(cid,'noncombat').objects['host']['zone'],'graveyard');self.assertEqual(self.board(cid,'foreign_received').objects['host']['zone'],'graveyard')
            for mode in('indestructible','prevented_received','removed_then_damage','other_damage','outgoing_only'):self.assertEqual(self.board(cid,mode).objects['host']['zone'],'battlefield')
        self.assertEqual(self.board(m.MIRE).price('source'),[0,1,0,0,0,0]);self.assertEqual(self.board(m.MORTAL).price('source'),[0,0,0,1,0,0])
    def test_fervor_recipient_upkeep_not_Aura_owner(self):
        for mode,n in(('first_upkeep',1),('foreign_upkeep',1),('opposing_upkeep',0),('two_upkeeps',2)):
            b=self.board(m.FERVOR,mode);self.assertEqual(b.minus.get('host',0),n)
        self.assertEqual(self.board(m.FERVOR,'remove_keeps_counters').stat('host','toughness'),2);self.assertEqual(self.board(m.FERVOR,'lethal_boundary').objects['host']['zone'],'graveyard')
    def test_antimagic_existing_and_other_Aura_scope(self):
        for mode in('existing_aura','foreign_existing_aura'):
            b=self.board(m.ANTI,mode);self.assertEqual([s['ref']for s in b.steps if s['op']=='cast'][:2],['holy','source'])
            self.assertEqual(b.objects['holy']['zone'],'graveyard');self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertEqual(b.stat('host','power'),3)
        b=self.board(m.ANTI,'other_aura');self.assertEqual(b.holy_attached,'other');self.assertEqual(b.stat('other','power'),6)
        b=self.board(m.ANTI,'remove_then_aura');self.assertEqual(b.holy_attached,'host');self.assertEqual(b.stat('host','toughness'),5)
    def test_antimagic_queries_use_real_pending_spell_and_legal_paid_target(self):
        for mode in('spell_probe','foreign_spell_probe','removed_spell_probe'):
            b=self.board(m.ANTI,mode);ss=b.steps;i=next(i for i,x in enumerate(ss)if x['op']=='cast'and x.get('ref')=='growth');j=next(j for j in range(i+1,len(ss))if ss[j]['op']=='resolve')
            qs=[x for x in ss[i:j]if x['op']=='can_target_creature'];self.assertEqual([(x['other'],x['value'])for x in qs],[('host',int(mode=='removed_spell_probe')),('other',1)])
            self.assertFalse(any(x['op']=='assert_zone'for x in ss[i:j]));self.assertEqual(b.stat('other','power'),8);self.assertEqual(b.objects['growth']['zone'],'graveyard')
    def test_antimagic_host_leaves_by_real_untargeted_spell(self):
        for p in(0,1):
            b=self.board(m.ANTI,'leave_host',p);self.assertEqual(b.objects['bounce']['name'],'Evacuation');self.assertEqual(b.price('bounce'),[3,0,2,0,0,0])
            self.assertEqual([s for s in b.steps if s['op']=='choose_target'],[dict(op='choose_target',ref='host',player=p)])
            self.assertEqual(b.objects['bounce']['zone'],'graveyard');self.assertEqual(b.objects['source']['zone'],'graveyard')
            for r in('host','other','away'):self.assertEqual(b.objects[r]['zone'],'hand')
            self.assertEqual(b.mana,[[0]*6,[0]*6]);self.assertEqual(b.life,[20,20])
    def test_antimagic_allows_artifact_and_nonartifact_abilities(self):
        b=self.board(m.ANTI,'artifact_ability_probe');self.assertEqual(b.plus['trike'],3);self.assertEqual([(s['other'],s['value'])for s in b.steps if s['op']=='probe_activation_target'],[('host',1),('other',1)])
        b=self.board(m.ANTI,'nonartifact_ability');self.assertEqual(b.marks['host'],1);self.assertTrue(b.tapped['pinger'])

if __name__=='__main__':unittest.main()
