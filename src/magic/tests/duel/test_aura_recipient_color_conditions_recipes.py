"""Ordinary-discovery guards for real color-condition and payment fixtures."""
from copy import deepcopy
from pathlib import Path
import sys,unittest
sys.dont_write_bytecode=True
ROOT=next(p for p in Path(__file__).resolve().parents if(p/'src/magic/tests/duel').is_dir())
sys.path[:0]=[str(Path(__file__).resolve().parent),str(ROOT/'src/magic/tests/duel')]
import aura_recipient_color_conditions_recipes as m
class ColorAuras(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=m.profiles();pins=p['sources']|p['witnesses'];cls.oracle={n:v['oracle']for n,v in pins.items()};cls.rows={n:v['registry']for n,v in pins.items()};cls.names={v['registry']['csvid']:n for n,v in p['sources'].items()}
    def board(self,cid,mode='own',p=0):
        b=m.Board(self.rows[self.names[cid]],p,mode,self.rows,self.oracle);b.run();return b
    def declaration(self,cid):
        r=self.oracle[self.names[cid]];shape=m.classify(r,cid)
        return dict(family=m.FAMILY,version=2,params=shape,variants=m.variants(shape),oracle_text=r['oracle_text'])
    def test_exact_whole_Oracle_and_source_scope(self):
        self.assertEqual(set(m.MODES),{9754,9782,9561,2329,9776});m.validate_witnesses(self.oracle,self.rows)
        r=deepcopy(self.oracle[self.names[m.HELM]]);r['oracle_text']=r['oracle_text'].replace('an opponent','a player')
        with self.assertRaises(ValueError):m.spec(self.declaration(m.HELM),r)
    def test_closed_exact_JSON_types_and_variants(self):
        cid=m.CLOUT;r=self.oracle[self.names[cid]]
        for patch in({'version':2.0},{'version':True},{'family':'other'},{'variants':[]},{'variants':['own_0','own_0']},{'variants':['unknown_0']}):
            d=self.declaration(cid);d.update(patch)
            with self.assertRaises(ValueError):m.spec(d,r)
        d=self.declaration(cid);d['params']['mana_options'][0][2]=1.0
        with self.assertRaises(ValueError):m.spec(d,r)
    def test_witness_power_color_and_registry_are_independently_pinned(self):
        for field,value in(('power','4'),('colors',['B'])):
            o=deepcopy(self.oracle);o['Hill Giant'][field]=value
            with self.assertRaises(ValueError):m.validate_witnesses(o,self.rows)
    def test_every_case_zeroes_both_wallets_before_actions(self):
        for cid in m.MODES:
            for v in m.variants(dict(csvid=cid)):
                mode,p=v.rsplit('_',1);b=self.board(cid,mode,int(p))
                self.assertEqual([(x['player'],x['color'],x['value'])for x in b.steps[:17]if x['op']=='set_mana'],[(p,k,0)for p in(0,1)for k in range(6)])
                self.assertFalse(any(x['op']in('set_life','set_counter','set_card_state','set_history','set_color','reset_death_history','ai_turns','can_cast','require_can_cast')for x in b.steps))
    def test_hybrid_exact_single_color_alternatives_and_generic_fee(self):
        for cid,a,b in((m.CLOUT,[0,0,1,0,0,0],[0,0,0,0,1,0]),(m.FAVOR,[1,0,0,1,0,0],[1,0,1,0,0,0]),(m.HELM,[3,0,1,0,0,0],[3,1,0,0,0,0])):
            self.assertEqual(self.board(cid).price('source'),a);self.assertEqual(self.board(cid,'pay_alternate').price('source'),b)
            self.assertEqual(sum(a),sum(b))
    def test_negative_costs_do_not_offer_real_own_mana_sources(self):
        for cid in m.MODES:
            for mode in('unfunded','short','wrong_color'):
                b=self.board(cid,mode);self.assertIn(dict(op='cast',ref='source',value=0),b.steps)
                self.assertFalse(any(o['zone']=='battlefield'and o['player']==0 and'Land'in self.oracle[o['name']]['type_line']for o in b.objects.values()))
    def test_paid_source_retention_before_dependent_plans(self):
        for cid in m.MODES:
            b=self.board(cid);cast=next(i for i,x in enumerate(b.steps)if x['op']=='cast'and x.get('ref')=='source');guard=next(i for i in range(cast+1,len(b.steps))if b.steps[i]['op']=='require_card')
            self.assertEqual(b.steps[guard],dict(op='require_card',ref='source',property='in_play',value=1));self.assertEqual(b.steps[guard+1]['value'],cid)
            self.assertTrue(any(x['op']=='resolve'for x in b.steps[cast:guard]))
    def test_Clout_color_contributions_are_independent(self):
        for mode,boost,shroud,haste in(('blue_only',1,True,False),('red_only',1,False,True),('both_colors',2,True,True),('neither_color',0,False,False),('colorless',0,False,False)):
            b=self.board(m.CLOUT,mode);r=self.oracle[b.objects['host']['name']]
            self.assertEqual(b.stat('host','power'),int(r['power'])+boost);self.assertEqual(b.shroud('host'),shroud);self.assertEqual(b.haste('host'),haste)
    def test_fresh_haste_uses_actual_paid_creature_entry_and_legal_attack(self):
        for mode,want in(('red_fresh_attack',1),('blue_fresh_attack',0),('both_fresh_attack',1),('color_change',0),('color_restore',1)):
            b=self.board(m.CLOUT,mode);cs=[x.get('ref')for x in b.steps if x['op']=='cast']
            self.assertLess(cs.index('host'),cs.index('source'));self.assertEqual([x['value']for x in b.steps if x['op']=='attack'],[want])
    def test_global_color_change_legally_crosses_shroud(self):
        for mode,color in(('color_change',{'B'}),('color_restore',{'U','R'})):
            b=self.board(m.CLOUT,mode);self.assertEqual(b.colors('host'),color)
            hour=next(i for i,x in enumerate(b.steps)if x['op']=='cast'and x.get('ref')=='hour')
            self.assertNotEqual(b.steps[hour-1].get('op'),'choose_target')
            self.assertFalse(any(x['op']=='choose_target'and x.get('ref')=='host'for x in b.steps[hour:]))
    def test_shroud_actual_pending_spell_and_offered_ability_queries(self):
        for mode,want in(('blue_spell_probe',0),('red_spell_probe',1),('remove_restores_target',1)):
            b=self.board(m.CLOUT,mode);self.assertEqual([x['value']for x in b.steps if x['op']=='can_target_creature'],[want,1]);self.assertEqual(b.marks['other'],2)
        b=self.board(m.CLOUT,'blue_ability_probe');self.assertEqual([x['value']for x in b.steps if x['op']=='probe_activation_target'],[0,1]);self.assertEqual(b.marks['other'],1)
    def test_Favor_stats_and_keyword_independence(self):
        for mode,boost,vig,fly in(('green_only',1,True,False),('blue_only',1,False,True),('both_colors',2,True,True),('neither_color',0,False,False),('colorless',0,False,False)):
            b=self.board(m.FAVOR,mode);r=self.oracle[b.objects['host']['name']];self.assertEqual(b.stat('host','power'),int(r['power'])+boost);self.assertEqual(b.vigilance('host'),vig);self.assertEqual(b.flying('host'),fly)
    def test_Favor_real_attack_tap_and_block_eligibility(self):
        for mode,tap in(('green_attack',False),('both_attack',False),('green_color_change',True),('green_color_restore',False)):
            b=self.board(m.FAVOR,mode);self.assertEqual(b.tapped['host'],tap)
        for mode,want in(('blue_block',0),('green_block',1),('color_change',1),('color_restore',0),('removed_block',1)):
            self.assertEqual([x['value']for x in self.board(m.FAVOR,mode).steps if x['op']=='block'],[want])
    def test_Helm_blue_black_both_and_neither_mandatory_receipts(self):
        for mode,draw,discard in(('blue_hit',1,0),('black_hit',0,1),('both_hit',1,1)):
            b=self.board(m.HELM,mode);self.assertEqual(sum(o['zone']=='hand'and o['player']==0 and r.startswith('library')for r,o in b.objects.items()),draw)
            self.assertEqual(sum(o['zone']=='graveyard'and o['player']==1 and r.startswith('discard')for r,o in b.objects.items()),discard)
    def test_Helm_foreign_trigger_belongs_to_recipient_controller(self):
        for p in(0,1):
            b=self.board(m.HELM,'foreign_hit',p);hp=1-p
            self.assertEqual(sum(o['zone']=='hand'and o['player']==hp and r.startswith('library')for r,o in b.objects.items()),1)
            self.assertEqual(b.objects[f'discard{p}_0']['zone'],'graveyard');self.assertEqual(b.life[p],16)
    def test_Helm_noncombat_damage_and_no_player_damage_controls(self):
        for mode,want in(('noncombat_player',1),('foreign_noncombat',1),('noncombat_creature',0),('other_damage',0),('prevented_player',0),('two_packets',2)):
            b=self.board(m.HELM,mode);hp=b.objects['host']['player']
            self.assertEqual(sum(o['zone']=='hand'and o['player']==hp and r.startswith('library')for r,o in b.objects.items()),want)
        b=self.board(m.HELM,'two_packets');self.assertEqual(sum(x['op']=='activate'and x.get('ref')=='host'for x in b.steps),2)
    def test_Helm_dynamic_color_switch_changes_the_actual_grant(self):
        b=self.board(m.HELM,'color_change');self.assertEqual(b.colors('host'),{'B'});self.assertEqual(b.objects['discard1_0']['zone'],'graveyard');self.assertFalse(any(o['zone']=='hand'and r.startswith('library')for r,o in b.objects.items()))
        b=self.board(m.HELM,'color_restore');self.assertEqual(b.colors('host'),{'U','B'});self.assertTrue(any(o['zone']=='hand'and r.startswith('library0')for r,o in b.objects.items()))
    def test_Boon_correct_independent_arithmetic_and_lethal_boundary(self):
        for mode,want in(('black_only',(4,3)),('nonblack',(2,1)),('both_colors',(4,3)),('colorless',(4,2)),('color_change',(5,4)),('color_restore',(2,1))):
            b=self.board(m.BOON,mode);self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),want)
        b=self.board(m.BOON,'lethal_small');self.assertEqual(b.objects['host']['zone'],'graveyard');self.assertEqual(b.objects['source']['zone'],'graveyard')
        self.assertFalse(any(x['op']=='require_card'for x in b.steps))
    def test_lifecycle_and_replay_do_not_inspect_dead_instance_refs(self):
        for cid in m.MODES:
            b=self.board(cid,'replay');self.assertEqual(sum(x['op']=='restore'for x in b.steps),1);self.assertEqual(b.objects['source']['zone'],'graveyard')
            b=self.board(cid,'leave_host');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['host']['zone'],'hand')
    def test_turn_untap_upkeep_provenance_and_no_direct_negative_power_observer(self):
        for cid in m.MODES:
            for v in m.variants(dict(csvid=cid)):
                mode,p=v.rsplit('_',1);b=self.board(cid,mode,int(p))
                for i,x in enumerate(b.steps):
                    if x['op']=='untap_step':self.assertEqual(b.steps[i-1],dict(op='advance_turn'))
                    if x['op']=='upkeep_step':self.assertEqual(b.steps[i-1],dict(op='untap_step',player=x['player']))
                    self.assertFalse(x['op']=='assert_card'and x.get('property')=='power'and x['value']<0)
    def test_Edge_independent_white_black_numeric_components(self):
        for mode,want in(('white_only',(2,4)),('black_only',(4,3)),('both_colors',(5,5)),('neither_color',(3,3)),('colorless',(5,4)),('color_change',(4,3)),('color_restore',(5,5))):
            b=self.board(m.EDGE,mode);self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),want)
        self.assertEqual(self.board(m.EDGE).price('source'),[0,0,0,0,0,1]);self.assertEqual(self.board(m.EDGE,'pay_alternate').price('source'),[0,1,0,0,0,0])
    def test_Edge_global_condition_change_and_paid_combat(self):
        for p in(0,1):
            b=self.board(m.EDGE,'color_restore',p);self.assertEqual(b.colors('host'),{'W','B'});self.assertEqual(b.objects['hour']['zone'],'graveyard');self.assertEqual(b.objects['hour_removal']['zone'],'graveyard')
            b=self.board(m.EDGE,'combat',p);self.assertTrue(any(x['op']=='cast'and x.get('ref')=='source'and x['value']==1 for x in b.steps));self.assertEqual([x['value']for x in b.steps if x['op']=='block'],[1])
if __name__=='__main__':unittest.main()
