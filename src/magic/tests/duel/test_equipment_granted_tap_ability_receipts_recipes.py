"""Self-contained ordinary discovery guards for actual Equipment recipient costs."""
from pathlib import Path
from copy import deepcopy
import sys,unittest
sys.dont_write_bytecode=True
ROOT=next(p for p in Path(__file__).resolve().parents if(p/'src/magic/tests/duel').is_dir())
sys.path[:0]=[str(Path(__file__).resolve().parent),str(ROOT/'src/magic/tests/duel')]
import equipment_granted_tap_ability_receipts_recipes as m
class GrantedEquipmentControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=m.profiles();pins=p['sources']|p['witnesses'];cls.oracle={n:v['oracle']for n,v in pins.items()};cls.rows={n:v['registry']for n,v in pins.items()};cls.names={v['registry']['csvid']:n for n,v in p['sources'].items()}
    def board(self,cid,p=0):
        b=m.Board(self.rows[self.names[cid]],p,m.SCENES[cid],self.rows,self.oracle);b.run();return b
    def test_whole_Oracle_and_eight_substantive_primaries(self):
        self.assertEqual(set(m.MODES),{6901,6909,7688,7098,13807,14258,7067,8271});m.validate_witnesses(self.oracle,self.rows)
        cid=m.KNIFE;o=deepcopy(self.oracle[self.names[cid]]);d=dict(family=m.FAMILY,version=2,params=m.classify(o,cid),variants=m.variants(m.classify(o,cid)),oracle_text=o['oracle_text']);o['oracle_text']+=' Changed rider.'
        with self.assertRaises(ValueError):m.spec(d,o)
    def test_both_actors_and_strict_typed_variants(self):
        for cid in m.MODES:self.assertGreaterEqual(len(m.variants(m.classify(self.oracle[self.names[cid]],cid))),2)
        cid=m.HEART;o=self.oracle[self.names[cid]];d=dict(family=m.FAMILY,version=2,params=m.classify(o,cid),variants=m.variants(m.classify(o,cid)),oracle_text=o['oracle_text'])
        for edit in({'version':True},{'version':2.0},{'variants':[]},{'variants':['fake_0']},{'family':'other'}):
            x=deepcopy(d);x.update(edit)
            with self.assertRaises(ValueError):m.spec(x,o)
    def test_actual_untargeted_casts_cleared_pools_and_real_aging(self):
        for cid in m.MODES:
            for p in(0,1):
                b=self.board(cid,p);s=b.steps;self.assertEqual([(x['player'],x['color'],x['value'])for x in s[:16]if x['op']=='set_mana'],[(q,k,0)for q in(0,1)for k in range(6)])
                first=next(i for i,x in enumerate(s)if x['op']=='cast');self.assertFalse(any(x['op']=='choose_target'for x in s[:first]));self.assertEqual(len([x for x in s[:first]if x['op']=='advance_scheduled_turn']),2)
                self.assertFalse(any(x['op']in('set_life','set_counter','set_card_state','set_color','set_history','set_attachment','require_can_cast','activate_granted_mana')for x in s))
    def test_recipient_tap_provider_untapped_and_exact_cost_before_stack(self):
        for cid in(m.HEART,m.BOLA,m.MANRIKI,m.LYRE,m.THRONE,m.KNIFE):
            b=self.board(cid);self.assertIn(dict(op='assert_card',ref='host',property='tapped',value=1),b.steps);self.assertIn(dict(op='assert_card',ref='source',property='tapped',value=0),b.steps)
            if cid in(m.LYRE,m.THRONE):self.assertTrue(any(x['op']=='set_mana'and x['player']==0 and x['color']==0 and x['value']==2 for x in b.steps))
    def test_unattach_cost_has_real_untap_then_no_grant_admission(self):
        for cid in(m.HEART,m.BOLA):
            b=self.board(cid);self.assertIsNone(b.equipped);self.assertFalse(b.tapped['host']);self.assertEqual([x for x in b.steps if x['op']=='can_activate'][-1],dict(op='can_activate',ref='source',value=0));self.assertEqual(b.objects['untap']['zone'],'graveyard')
    def test_Heart_destroy_Bola_tap_and_typed_Equipment_destroy(self):
        self.assertEqual(self.board(m.HEART).objects['foreign_creature']['zone'],'graveyard');self.assertTrue(self.board(m.BOLA).tapped['foreign_creature'])
        b=self.board(m.MANRIKI);self.assertEqual(b.objects['foreign_equipment']['zone'],'graveyard');self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(3,4));self.assertEqual([x for x in b.steps if x['op']=='can_activate'][-1]['value'],1)
    def test_zero_cost_Mantle_real_mana_immediate_and_no_wallet_refill(self):
        for p in(0,1):
            b=self.board(m.MANTLE,p);self.assertEqual(b.price('source'),[0]*6);s=b.steps;i=max(i for i,x in enumerate(s)if x['op']=='activate');j=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='spend')
            self.assertFalse(any(x['op']=='set_mana'for x in s[i+1:j]));self.assertEqual(next(x for x in s[i+1:]if x['op']=='assert_stack'),dict(op='assert_stack',value=0));self.assertEqual(b.objects['spend']['zone'],'battlefield');self.assertEqual(b.mana[p],[0]*6)
    def test_Mantle_actual_mana_dialog_before_color_both_actors(self):
        for p in(0,1):
            s=self.board(m.MANTLE,p).steps;i=max(i for i,x in enumerate(s)if x['op']=='activate')
            self.assertEqual(s[i-2:i],[dict(op='choose_dialog',player=p,value=0),dict(op='choose_color',player=p,value=m.COLORS['G'])])
            first=next(i for i,x in enumerate(s)if x['op']=='activate')
            self.assertFalse(any(x['op']=='choose_dialog'for x in s[:first]))
    def test_Throne_actual_Defender_then_other_team_power_expiry(self):
        b=self.board(m.THRONE);self.assertIn(dict(op='attack',ref='host',value=0),b.steps);self.assertIn(dict(op='assert_card',ref='other',property='power',value=7),b.steps);self.assertEqual(b.temp,{});self.assertEqual((b.stat('host','power'),b.stat('other','power')),(5,2))
    def test_actual_damage_window_for_Healer_no_synthetic_event(self):
        for p in(0,1):
            b=self.board(m.HEALER,p);self.assertEqual(b.life[p],19);self.assertTrue(b.tapped['host']);self.assertEqual(b.stat('host','toughness'),4)
            self.assertIn(dict(op='choose_priority',ref='source'),b.steps);self.assertIn(dict(op='choose_dialog',player=p,value=2),b.steps);self.assertIn(dict(op='choose_damage_player',player=p,value=p),b.steps)
    def test_real_sacrifice_blood_counter_and_printed_power(self):
        for p,power in((0,3),(1,5)):
            b=self.board(m.KNIFE,p);self.assertEqual(b.blood,1);self.assertEqual(b.stat('host','power'),power);self.assertEqual(b.objects['fodder']['zone'],'graveyard');self.assertIn(dict(op='assert_counter',ref='source',counter_kind='blood',value=1),b.steps)
            if p==1:self.assertTrue(b.suit_on);self.assertFalse(any(x['op']=='choose_target'and x['ref']=='fodder'for x in b.steps))
    def test_initial_life_before_any_paid_spell_or_cost(self):
        for cid in m.MODES:
            s=self.board(cid).steps;i=next(i for i,x in enumerate(s)if x['op']=='cast')
            for p in(0,1):self.assertIn(dict(op='assert_life',player=p,value=20),s[:i])
    def test_matrix_population_and_all_fresh_boards(self):
        self.assertEqual(set(m.EXTRA_MATRIX),set(m.SCENES))
        for cid,modes in m.MODES.items():
            for mode in modes:
                for p in(0,1):
                    b=m.Board(self.rows[self.names[cid]],p,mode,self.rows,self.oracle);b.run()
                    self.assertTrue(b.steps);self.assertFalse(any(s['op']in('set_counter','set_attachment','set_history','set_card_state','activate_granted_mana','require_can_cast')for s in b.steps))
    def test_actual_WW_modal_reserve_and_BR_self_sacrifice(self):
        for p in(0,1):
            for mode in('instant_WW','offturn_WW'):
                b=m.Board(self.rows[self.names[m.HEALER]],p,mode,self.rows,self.oracle);b.run()
                self.assertEqual(b.equipped,'other');self.assertEqual(b.mana[p],[1,0,0,0,0,0]);self.assertIn(dict(op='choose_dialog',player=p,value=1),b.steps)
            b=m.Board(self.rows[self.names[m.KNIFE]],p,'BR_zero',self.rows,self.oracle);b.run()
            self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.mana[p],[0]*6);self.assertIn(dict(op='choose_player',player=p,value=1),b.steps)
    def test_real_tap_sickness_removal_and_snapshot(self):
        for cid in m.SCENES:
            for mode in('tapped_recipient','sick_recipient','remove_equipment','leave_recipient','replay'):
                b=m.Board(self.rows[self.names[cid]],0,mode,self.rows,self.oracle);b.run()
                if mode=='sick_recipient':self.assertEqual(next(s for s in b.setup if s['ref']=='host')['zone'],'hand')
                if mode=='replay':self.assertEqual(sum(s['op']=='capture'for s in b.steps),1);self.assertEqual(sum(s['op']=='restore'for s in b.steps),1)
    def test_no_counter_observation_after_actual_source_sacrifice(self):
        for p in(0,1):
            for mode in('BR_zero','BR_one','BR_two'):
                b=m.Board(self.rows[self.names[m.KNIFE]],p,mode,self.rows,self.oracle);b.run()
                i=max(i for i,s in enumerate(b.steps)if s['op']=='activate'and s['ref']=='source')
                self.assertFalse(any(s['op']=='assert_counter'and s['ref']=='source'for s in b.steps[i+1:]))
                self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.mana[p],[0]*6)
                if mode!='BR_zero':self.assertTrue(any(s['op']=='assert_counter'and s['ref']=='source'and s['value']>=1 for s in b.steps[:i]))
if __name__=='__main__':unittest.main()
