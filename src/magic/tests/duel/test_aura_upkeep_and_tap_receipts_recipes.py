"""Ordinary-discovery guards for real mandatory Aura event fixtures."""
from copy import deepcopy
from pathlib import Path
import sys,unittest
sys.dont_write_bytecode=True
ROOT=next(p for p in Path(__file__).resolve().parents if(p/'src/magic/tests/duel').is_dir())
sys.path[:0]=[str(Path(__file__).resolve().parent),str(ROOT/'src/magic/tests/duel')]
import aura_upkeep_and_tap_receipts_recipes as m
class AuraEvents(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=m.profiles();pins=p['sources']|p['witnesses'];cls.oracle={n:v['oracle']for n,v in pins.items()};cls.rows={n:v['registry']for n,v in pins.items()};cls.names={v['registry']['csvid']:n for n,v in p['sources'].items()}
    def board(self,cid,mode='own',p=0):
        b=m.Board(self.rows[self.names[cid]],p,mode,self.rows,self.oracle);b.run();return b
    def declaration(self,cid):
        r=self.oracle[self.names[cid]];shape=m.classify(r,cid)
        return dict(family=m.FAMILY,version=2,params=shape,variants=m.variants(shape),oracle_text=r['oracle_text'])
    def test_exact_scope_and_whole_Oracle_guard(self):
        self.assertEqual(set(m.MODES),{53,82,516,582,10893,11346,795,2227,10734,278,276,1919});m.validate_witnesses(self.oracle,self.rows)
        r=deepcopy(self.oracle[self.names[m.POSSESSION]]);r['oracle_text']=r['oracle_text'].replace('without {T}','with {T}')
        with self.assertRaises(ValueError):m.spec(self.declaration(m.POSSESSION),r)
        o=deepcopy(self.oracle);o['Twiddle']['oracle_text']='Tap target permanent.'
        with self.assertRaises(ValueError):m.validate_witnesses(o,self.rows)
    def test_closed_JSON_types_and_variants(self):
        c=m.MINE;r=self.oracle[self.names[c]]
        for patch in({'version':2.0},{'version':True},{'family':'other'},{'params':dict(csvid=float(c),printed_cost=r['mana_cost'],model=m.MODELS[c])},{'variants':[]},{'variants':['own_0','own_0']},{'variants':['not_reviewed_0']}):
            d=self.declaration(c);d.update(patch)
            with self.assertRaises(ValueError):m.spec(d,r)
    def test_both_pools_clear_before_real_actions_and_no_history_setters(self):
        for cid in m.MODES:
            for v in m.variants(dict(csvid=cid)):
                mode,p=v.rsplit('_',1);b=self.board(cid,mode,int(p))
                self.assertEqual([(x['player'],x['color'],x['value'])for x in b.steps[:16]if x['op']=='set_mana'],[(p,k,0)for p in(0,1)for k in range(6)])
                self.assertFalse(any(x['op']in('set_life','set_counter','set_history','set_card_state','reset_death_history','ai_turns','ai_roundtrip','can_cast','require_can_cast')for x in b.steps))
    def test_actual_host_preparation_not_seeded_counters_or_fake_attachments(self):
        b=self.board(m.FEEDBACK);self.assertEqual([x['ref']for x in b.steps if x['op']=='cast'],['host','source']);self.assertEqual(b.stat('recipient','power'),4);self.assertEqual(b.stat('recipient','toughness'),5)
        b=self.board(m.POSSESSION,'nontap_ability');self.assertEqual([x['ref']for x in b.steps if x['op']=='cast'][:2],['host','source']);self.assertEqual(b.plus['host'],2)
        self.assertEqual(b.objects['host']['name'],'Triskelion');self.assertFalse(b.tapped['host'])
    def test_failed_payment_land_is_really_tapped_first(self):
        for cid in m.MODES:
            for mode in('unfunded','short','wrong_color'):
                b=self.board(cid,mode);self.assertIn(dict(op='cast',ref='source',value=0),b.steps)
                if cid in(m.CURSED,m.BLIGHT,m.GROUND,m.MINE,m.BRINK):
                    self.assertTrue(b.tapped['host']);self.assertEqual(b.objects['pre']['zone'],'graveyard')
                    self.assertLess(next(i for i,x in enumerate(b.steps)if x['op']=='cast'and x.get('ref')=='pre'),next(i for i,x in enumerate(b.steps)if x['op']=='cast'and x.get('ref')=='source'))
    def test_upkeep_exact_recipient_controller_and_once_each_visit(self):
        for cid in(m.CURSED,m.FEEDBACK,m.WARP,m.WANDER):
            self.assertEqual(self.board(cid,'first_upkeep').life,[19,20]);self.assertEqual(self.board(cid,'foreign_upkeep').life,[20,19])
            self.assertEqual(self.board(cid,'opposing_upkeep').life,[20,20]);self.assertEqual(self.board(cid,'two_upkeeps').life,[18,20])
            self.assertEqual(self.board(cid,'prevented_upkeep').life,[20,20]);self.assertEqual(self.board(cid,'remove_aura').life,[20,20])
    def test_tap_and_nonTap_activation_damage_are_distinct(self):
        for mode,n in(('tap',2),('second_tap',4),('same_tap',2),('other_tap',0),('already_tapped',0),('untap_only',0),('nontap_ability',2),('tap_ability',2)):
            b=self.board(m.POSSESSION,mode);self.assertEqual(b.life,[20-n,20])
        b=self.board(m.POSSESSION,'foreign_tap_ability');self.assertEqual(b.life,[20,18]);self.assertTrue(b.tapped['host'])
        b=self.board(m.POSSESSION,'tap_ability');self.assertEqual(b.objects['library1_0']['zone'],'graveyard');self.assertEqual(b.objects['library1_1']['zone'],'graveyard')
    def test_real_damage_prevention_not_life_loss_prevention(self):
        self.assertEqual(self.board(m.POSSESSION,'prevented_damage').life,[19,20]);self.assertEqual(self.board(m.GROUND,'prevented_life_loss').life,[18,20])
        self.assertEqual(self.board(m.MINE,'prevented_last').life,[19,20])
    def test_blight_tap_transition_not_current_tapped_state(self):
        for mode in('tap','foreign_tap'):self.assertEqual(self.board(m.BLIGHT,mode).objects['host']['zone'],'graveyard')
        for mode in('already_tapped','untap_only','other_tap','indestructible'):self.assertEqual(self.board(m.BLIGHT,mode).objects['host']['zone'],'battlefield')
        self.assertFalse(self.board(m.BLIGHT,'untap_only').tapped['host']);self.assertEqual(self.board(m.BLIGHT,'remove_aura').objects['host']['zone'],'battlefield')
    def test_Ground_actual_B_production_and_paid_black_spell_without_refill(self):
        for mode,p in(('mana_black',0),('foreign_mana_black',1)):
            b=self.board(m.GROUND,mode);self.assertEqual(b.mana[p],[0,1,0,0,0,0]);self.assertEqual(b.life[p],18)
        b=self.board(m.GROUND,'black_spend');self.assertEqual(b.mana[0],[0]*6);self.assertEqual(b.stat('other','power'),7);self.assertEqual(b.stat('other','toughness'),5)
        i=next(i for i,x in enumerate(b.steps)if x['op']=='activate'and x.get('ref')=='host');j=next(i for i,x in enumerate(b.steps)if x['op']=='cast'and x.get('ref')=='black_spell')
        self.assertFalse(any(x['op']=='set_mana'for x in b.steps[i+1:j]))
    def test_Ground_wrong_color_preserves_produced_B_and_removal_restores_R(self):
        b=self.board(m.GROUND,'wrong_red_spend');self.assertIn(dict(op='cast',ref='red_spell',value=0),b.steps);self.assertEqual(b.mana[0],[0,1,0,0,0,0])
        self.assertFalse(any(x['op']=='choose_target'and x.get('ref')=='red_spell'for x in b.steps))
        b=self.board(m.GROUND,'removed_restore_red');self.assertEqual(b.mana[0],[0,0,0,0,1,0]);self.assertEqual(b.life,[18,20]);self.assertEqual(b.objects['source']['zone'],'graveyard')
    def test_Ground_no_guessed_Swamp_identity_or_is_basic_observer(self):
        b=self.board(m.GROUND,'mana_black');swamp=self.rows['Swamp']['csvid']
        self.assertFalse(any(x['op']=='assert_zone_multiplicity'and x.get('zone')=='battlefield'and x.get('index')==swamp for x in b.steps))
        self.assertFalse(any(x.get('property')=='is_basic'for x in b.steps))
    def test_poison_independent_of_life_and_mana_costs(self):
        for mode,n in(('tap',1),('second_tap',2),('same_tap',1),('other_tap',0),('untap_only',0),('already_tapped',0),('tap_ability',1)):
            b=self.board(m.PUTRESCENCE,mode);self.assertEqual(b.poison,[n,0]);self.assertEqual(b.life,[20,20])
        self.assertEqual(self.board(m.PUTRESCENCE,'foreign_tap').poison,[0,1])
    def test_asymmetric_counter_behavior_persists_and_zero_toughness_dies(self):
        b=self.board(m.SHACKLE,'tap');self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(3,1));self.assertEqual(b.tap_counters,1)
        b=self.board(m.SHACKLE,'persistent');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.stat('host','toughness'),1)
        self.assertEqual(self.board(m.SHACKLE,'second_tap').objects['host']['zone'],'graveyard');self.assertEqual(self.board(m.SHACKLE,'same_tap').tap_counters,1)
    def test_ore_three_real_removal_events_and_controller_scope(self):
        b=self.board(m.MINE,'first_two');self.assertEqual(b.ore,1);self.assertEqual(b.mine_removals,2);self.assertTrue(b.live('host'));self.assertEqual(b.life,[20,20])
        for mode in('third_tap','three_upkeeps','mixed_threshold'):
            b=self.board(m.MINE,mode);self.assertEqual(b.ore,0);self.assertEqual(b.mine_removals,3);self.assertEqual(b.objects['host']['zone'],'graveyard');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.life,[18,20])
        b=self.board(m.MINE,'host_upkeep_not_owner');self.assertEqual(b.life,[20,18]);self.assertEqual(b.mine_removals,3)
    def test_specialty_observer_drafts_are_not_generated_aliases(self):
        import generate_cases
        self.assertFalse({'ore','minus0_minus1','minus0_minus2'}&generate_cases.COUNTER_KINDS)
        for cid in(m.MINE,m.SHACKLE):
            for v in m.variants(dict(csvid=cid)):
                mode,p=v.rsplit('_',1);b=self.board(cid,mode,int(p));self.assertTrue(all(x['counter_kind']in('plus1','minus1')for x in b.steps if x['op']=='assert_counter'))
    def test_real_dialogs_taps_and_untaps_not_seeded_state(self):
        b=self.board(m.POSSESSION,'second_tap');self.assertEqual([x['value']for x in b.steps if x['op']=='choose_dialog'],[0,1,0])
        b=self.board(m.MINE,'third_tap');self.assertEqual([x['value']for x in b.steps if x['op']=='choose_dialog'],[0,1,0,1,0])
    def test_phase_readiness_and_snapshot_restore_actual_events(self):
        for cid in m.MODES:
            b=self.board(cid,'replay');self.assertEqual(sum(x['op']=='capture'for x in b.steps),1);self.assertEqual(sum(x['op']=='restore'for x in b.steps),1)
            for i,x in enumerate(b.steps):
                if x['op']=='untap_step':self.assertEqual(b.steps[i-1],dict(op='advance_turn'))
                if x['op']=='upkeep_step':self.assertEqual(b.steps[i-1],dict(op='untap_step',player=x['player']))
            if cid==m.MINE:self.assertEqual((b.ore,b.mine_removals),(2,1))
            if cid==m.SHACKLE:self.assertEqual(b.tap_counters,1)
    def test_actual_leaves_and_target_loss_never_inspect_dead_refs(self):
        for cid in m.MODES:
            b=self.board(cid,'leave_host');self.assertEqual(b.objects['host']['zone'],'hand');self.assertEqual(b.objects['source']['zone'],'graveyard')
            tail=b.steps[max(i for i,x in enumerate(b.steps)if x['op']=='cast')+1:]
            self.assertFalse(any(x['op']=='assert_card'and x.get('ref')in('host','source')for x in tail))
            b=self.board(cid,'lost_target');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertTrue(any(x['op']=='cast_response'and x.get('ref')=='bounce'for x in b.steps))
    def test_card_operation_order_is_explicit_not_hash_set_iteration(self):
        b=self.board(m.MINE,'third_tap');refs=list(b.objects)
        self.assertLess(refs.index('tap1'),refs.index('tap2'));self.assertLess(refs.index('tap2'),refs.index('tap3'))
        self.assertLess(refs.index('untap1'),refs.index('untap2'))
    def test_followers_exact_printed_colors_and_typed_hosts(self):
        expected={m.BRINK:([2,2,0,0,0,0],'Mountain'),m.WARP:([0,2,0,0,0,0],'Millstone'),m.WANDER:([2,0,0,1,0,0],'Hill Giant'),m.FLARE:([0,0,1,0,0,0],'Spined Wurm')}
        for cid,(cost,host)in expected.items():
            b=self.board(cid);self.assertEqual(b.price('source'),cost);self.assertEqual(b.objects['host']['name'],host)
    def test_Brink_real_creature_and_land_tap_plus_indestructibility(self):
        for mode in('tap','foreign_tap','creature_tap','foreign_creature_tap'):
            b=self.board(m.BRINK,mode);self.assertEqual(b.objects['host']['zone'],'graveyard');self.assertEqual(b.objects['source']['zone'],'graveyard')
            self.assertEqual(b.objects['host']['name'],'Hill Giant'if 'creature'in mode else'Mountain')
        for mode in('already_tapped','untap_only','other_tap','indestructible','remove_aura'):self.assertTrue(self.board(m.BRINK,mode).live('host'))
    def test_Essence_real_upkeeps_asymmetric_stats_and_persistent_counter_behavior(self):
        for mode,n in(('first_upkeep',1),('foreign_upkeep',1),('opposing_upkeep',0),('two_upkeeps',2)):
            b=self.board(m.FLARE,mode);self.assertEqual(b.upkeep_counters,n);self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(7,4-n));self.assertEqual(b.life,[20,20])
        b=self.board(m.FLARE,'remove_keeps_counters');self.assertEqual(b.upkeep_counters,1);self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(5,3));self.assertEqual(b.objects['source']['zone'],'graveyard')
        b=self.board(m.FLARE,'lethal_boundary');self.assertEqual(b.upkeep_counters,4);self.assertEqual(b.objects['host']['zone'],'graveyard');self.assertEqual(b.objects['source']['zone'],'graveyard')
        b=self.board(m.FLARE,'replay');self.assertEqual(b.upkeep_counters,1);self.assertEqual(b.stat('host','toughness'),3)
if __name__=='__main__':unittest.main()
