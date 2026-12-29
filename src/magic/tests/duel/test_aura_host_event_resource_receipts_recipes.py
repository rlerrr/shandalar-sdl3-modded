"""Self-contained installed ordinary discovery guards, scoped to six own homes."""
from pathlib import Path
from copy import deepcopy
import json,sys,unittest
sys.dont_write_bytecode=True
ROOT=next(p for p in Path(__file__).resolve().parents if(p/'src/magic/tests/duel').is_dir())
sys.path[:0]=[str(Path(__file__).resolve().parent),str(ROOT/'src/magic/tests/duel')]
import aura_host_event_resource_receipts_recipes as m
class HostEventAuraControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        d=m.profiles();pins=d['sources']|d['witnesses'];cls.oracle={n:v['oracle']for n,v in pins.items()};cls.rows={n:v['registry']for n,v in pins.items()};cls.names={v['registry']['csvid']:n for n,v in d['sources'].items()}
    def board(self,cid):
        b=m.Board(self.rows[self.names[cid]],0,m.SCENES[cid],self.rows,self.oracle);b.run();return b
    def test_whole_Oracle_strict_declarations_and_own_homes(self):
        self.assertEqual(set(m.MODES),{137,768,2206,7513,680,10916});self.assertFalse(m.CONTROL_ONLY);m.validate_witnesses(self.oracle,self.rows)
        for cid,n in self.names.items():
            o=self.oracle[n];shape=m.classify(o,cid);d=dict(family=m.FAMILY,version=2,params=shape,variants=m.variants(shape),oracle_text=o['oracle_text']);m.spec(d,o)
            for delta in({'version':True},{'version':2.0},{'params':dict(shape,csvid=True)},{'variants':['fake_0']}):
                x=deepcopy(d);x.update(delta)
                with self.assertRaises(ValueError):m.spec(x,o)
            homes=list((m.PROFILE.parent/f'cases/cards/{cid//100:03d}').glob(f'{cid:05d}-*.json'));self.assertEqual(len(homes),1);h=json.loads(homes[0].read_text(encoding='utf8'));self.assertEqual(h['csvid'],cid);m.spec(h['recipes'][0],o)
    def test_current_Oracle_registry_and_normal_witnesses(self):
        import generate_cases
        oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_text(encoding='utf8'))['cards'];rows={r['name']:r for r in generate_cases.registry()if r['kind']!='internal'}
        for n in self.oracle:self.assertEqual(self.oracle[n],oracle[n]);self.assertEqual(self.rows[n],rows[n]);self.assertEqual(self.oracle[n]['layout'],'normal')
        self.assertIn('Elvish Mystic',m.WITNESSES);self.assertNotIn('Llanowar Elves',m.WITNESSES)
    def test_real_aging_payments_and_no_synthetic_events(self):
        for cid in m.MODES:
            b=self.board(cid);self.assertEqual([(s['player'],s['color'],s['value'])for s in b.steps[:16]if s['op']=='set_mana'],[(p,c,0)for p in(0,1)for c in range(6)]);self.assertEqual([s['value']for s in b.steps if s['op']=='advance_scheduled_turn'][:2],[1,0]);self.assertIn(dict(op='cast',ref='source',value=1),b.steps)
            self.assertFalse(any(s['op']in('set_counter','set_life','set_history','set_tapped','set_attachment','set_color','can_target_creature','activate_granted_mana')for s in b.steps))
            i=b.steps.index(dict(op='cast',ref='source',value=1));self.assertIn(dict(op='choose_target',ref='host',player=0),b.steps[:i]);self.assertFalse(any(s['op']=='require_can_cast'for s in b.steps))
    def test_Kudzu_actual_second_tap_proves_relocation(self):
        b=self.board(m.KUDZU);self.assertTrue(all(b.objects[r]['zone']=='graveyard'for r in('host','away_land','source','tap_first','tap_again')));self.assertEqual(b.life,[20,20]);self.assertEqual([s['value']for s in b.steps if s['op']=='choose_dialog'],[0,0])
        self.assertEqual(sum(s==dict(op='choose_target',ref='away_land',player=0)for s in b.steps),2)
        i=b.steps.index(dict(op='cast',ref='tap_first',value=1));j=b.steps.index(dict(op='cast',ref='tap_again',value=1));self.assertLess(i,j);self.assertTrue(any(s==dict(op='require_card',ref='source',property='in_play',value=1)for s in b.steps[i:j]))
    def test_Relic_two_actual_modes_and_untap_negative(self):
        b=self.board(m.RELIC);self.assertEqual(b.life,[21,19]);self.assertTrue(b.live('source')and b.live('host'));self.assertTrue(b.tapped['host']);self.assertEqual([s['value']for s in b.steps if s['op']=='choose_dialog'],[0,0,1,0,1]);self.assertEqual([s['value']for s in b.steps if s['op']=='choose_player'],[1,0]);self.assertEqual(b.objects['host']['player'],1);self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(0,2))
    def test_Funeral_real_bounce_and_required_other_sacrifice(self):
        b=self.board(m.FUNERAL);self.assertEqual(b.objects['host']['zone'],'hand');self.assertEqual(b.objects['sacrifice']['zone'],'graveyard');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.life,[20,20]);self.assertIn(dict(op='bind_hand',ref='host',player=0,value=106),b.steps)
        i=b.steps.index(dict(op='cast',ref='bounce',value=1));j=b.steps.index(dict(op='choose_target',ref='sacrifice',player=0));self.assertGreater(j,i);self.assertEqual(b.steps[j+1],dict(op='resolve'))
    def test_Mark_real_phase_drain_and_generated_G_spend(self):
        b=self.board(m.MARK);self.assertEqual(b.life,[20,18]);self.assertEqual(b.mana,[[0,0,0,1,0,0],m.ZERO]);self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(5,5));self.assertEqual(b.objects['growth']['zone'],'graveyard')
        i=b.steps.index(dict(op='end_combat_step',value=0));j=b.steps.index(dict(op='cast',ref='growth',value=1));self.assertLess(i,j);self.assertFalse(any(s['op']=='set_mana'for s in b.steps[i:j]));self.assertIn(dict(op='assert_mana',player=0,color=3,value=2),b.steps[i:j]);self.assertFalse(any(s['op']=='end_combat'for s in b.steps))
    def test_Imprison_paid_removal_then_true_cannot_pay_activation(self):
        b=self.board(m.IMPRISON);self.assertEqual(b.life,[20,19]);self.assertEqual(b.mana,[m.ZERO,m.ZERO]);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertTrue(b.tapped['host']);self.assertEqual([s['value']for s in b.steps if s['op']=='choose_dialog'],[0,0]);self.assertIn(dict(op='assert_card',ref='host',property='attacking',value=0),b.steps)
        self.assertEqual([s['value']for s in b.steps if s['op']=='advance_scheduled_turn'],[1,0,1,0,1,0])
        self.assertEqual(b.steps.count(dict(op='activate',ref='host',value=1)),2)
        self.assertEqual([s['value']for s in b.steps if s['op']=='choose_player'],[1,1])
    def test_Conscription_printed_boost_and_forced_two_homogeneous_sacrifices(self):
        b=self.board(m.CONSCRIPTION);self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(12,12));self.assertEqual(b.life,[20,8]);self.assertEqual(b.objects['def_land0']['zone'],b.objects['def_land1']['zone']);self.assertEqual(b.objects['def_land0']['zone'],'graveyard');self.assertTrue(b.live('source'))
        self.assertFalse(any(s['op']=='choose_target'and s['player']==1 for s in b.steps));i=b.steps.index(dict(op='finish_attackers'));j=b.steps.index(dict(op='combat_damage'));self.assertIn(dict(op='assert_zone_multiplicity',player=1,zone='graveyard',index=91,value=2),b.steps[i:j])
    def test_holds_are_explicit_and_no_raw_unqualified_aliases(self):
        g=' '.join(m.GAPS);self.assertIn('not complete card acceptance',g);self.assertIn('engine UI omission',g);self.assertIn('Trample',g);self.assertIn('end_combat_step',g)
        for cid in m.MODES:self.assertFalse(any(s.get('property')in('trample','annihilator','is_basic','is_land','attached_to','sick')for s in self.board(cid).steps))
    def matrix(self,cid,mode):
        b=m.Board(self.rows[self.names[cid]],0,mode,self.rows,self.oracle);b.run();return b
    def test_full_matrix_distinct_and_controls_preserved_by_scope(self):
        self.assertEqual(sum(len(v)for v in m.MODES.values()),66)
        for cid,modes in m.MODES.items():
            self.assertEqual(modes[0],m.SCENES[cid]);self.assertEqual(len(set(modes)),len(modes))
            for mode in modes:
                b=self.matrix(cid,mode);self.assertGreater(len(b.steps),100)
                self.assertFalse(any(s['op']in('set_counter','set_life','set_history','set_tapped','set_attachment','set_color','can_target_creature','activate_granted_mana')for s in b.steps))
    def test_real_cost_rejection_and_parent_response(self):
        for cid in m.MODES:
            b=self.matrix(cid,'short_payment');self.assertIn(dict(op='cast',ref='source',value=0),b.steps);self.assertFalse(any(s['op']=='choose_target'for s in b.steps));self.assertEqual(b.objects['source']['zone'],'hand')
            b=self.matrix(cid,'target_left');self.assertIn(dict(op='cast_response',ref='answer',value=1),b.steps);self.assertEqual(b.objects['host']['zone'],'hand');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertTrue(any(s['op']=='bind_hand'and s['ref']=='host'for s in b.steps))
            b=self.matrix(cid,'countered');self.assertIn(dict(op='cast_response',ref='counter',value=1),b.steps);self.assertEqual(sum(s['op']=='choose_target'for s in b.steps),1)
    def test_Kudzu_real_indestructible_and_chooser_roles(self):
        b=self.matrix(m.KUDZU,'indestructible_land');self.assertTrue(b.live('host')and b.live('source'));self.assertEqual(b.objects['host']['name'],'Darksteel Citadel');self.assertEqual(b.objects['away_land']['zone'],'graveyard')
        b=self.matrix(m.KUDZU,'foreign_chooser');self.assertEqual(b.objects['host']['owner'],1);self.assertEqual(b.objects['host']['zone'],'graveyard');self.assertTrue(b.live('source'));self.assertEqual([s for s in b.steps if s['op']=='choose_target'and s['player']==1],[dict(op='choose_target',ref='away_land',player=1)])
        b=self.matrix(m.KUDZU,'decline_relocation');self.assertIn(dict(op='choose_cancel_target',player=0),b.steps);self.assertEqual(b.objects['source']['zone'],'graveyard')
    def test_Relic_planeswalker_and_actual_mana_mode(self):
        b=self.matrix(m.RELIC,'planeswalker');self.assertEqual(b.loyalty['walker'],3);self.assertIn(dict(op='choose_target',ref='walker',player=0),b.steps);self.assertEqual(b.life,[20,20])
        b=self.matrix(m.RELIC,'mana_tap');self.assertEqual(b.mana,[m.ZERO,[2,0,0,0,0,0]]);self.assertEqual(b.life,[21,20]);self.assertIn(dict(op='activate',ref='host',value=1),b.steps)
        b=self.matrix(m.RELIC,'host_becomes_owned');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['host']['owner'],1);self.assertEqual(b.objects['host']['player'],1)
    def test_Funeral_cost_and_last_controller_are_physical(self):
        b=self.matrix(m.FUNERAL,'sacrifice_cost');self.assertTrue(all(b.objects[r]['zone']=='graveyard'for r in('host','sacrifice','source','reap')));self.assertEqual(b.objects['library0_0']['zone'],'hand');self.assertEqual(b.objects['library0_1']['zone'],'hand');self.assertTrue(any(s['op']=='bind_hand'and s['ref']=='library0_0'for s in b.steps))
        b=self.matrix(m.FUNERAL,'temporary_controller');self.assertEqual(b.objects['host']['owner'],1);self.assertEqual(b.objects['host']['player'],1);self.assertEqual(b.objects['host']['zone'],'hand');self.assertEqual(b.objects['sacrifice']['owner'],0);self.assertEqual(b.objects['sacrifice']['zone'],'graveyard');self.assertIn(dict(op='cast',ref='borrow',value=1),b.steps)
    def test_Mark_actual_recipient_prevention_and_amount(self):
        b=self.matrix(m.MARK,'foreign_recipient');self.assertEqual(b.life,[18,20]);self.assertEqual(b.mana,[m.ZERO,[0,0,0,2,0,0]]);self.assertIn(dict(op='end_combat_step',value=0),b.steps)
        b=self.matrix(m.MARK,'prevented');self.assertEqual(b.life,[20,20]);self.assertEqual(b.mana,[m.ZERO,m.ZERO]);self.assertIn(dict(op='cast',ref='fog',value=1),b.steps)
        b=self.matrix(m.MARK,'grown_power');self.assertEqual(b.life,[20,15]);self.assertEqual(b.mana[0][3],5)
        b=self.matrix(m.MARK,'blocked_creature');self.assertEqual(b.marks['blocker'],2);self.assertEqual(b.objects['host']['zone'],'graveyard')
    def test_Imprison_block_and_ability_exceptions(self):
        b=self.matrix(m.IMPRISON,'block_paid');self.assertEqual(b.life,[18,20]);self.assertTrue(b.live('host')and b.live('source'));self.assertTrue(b.tapped['host']);self.assertIn(dict(op='assert_card',ref='attacker',property='blocked',value=0),b.steps)
        b=self.matrix(m.IMPRISON,'block_decline');self.assertEqual(b.life,[20,20]);self.assertEqual(b.objects['host']['zone'],'graveyard');self.assertEqual(b.marks['attacker'],1)
        b=self.matrix(m.IMPRISON,'mana_exception');self.assertTrue(b.live('source'));self.assertEqual(b.mana[0][3],1)
        b=self.matrix(m.IMPRISON,'nontap_exception');self.assertTrue(b.live('source'));self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(5,5));self.assertFalse(b.tapped['host'])
    def test_Conscription_trample_independent_of_missing_grant_route(self):
        b=self.matrix(m.CONSCRIPTION,'trample_sacrifice_protected');self.assertEqual(b.life,[20,11]);self.assertEqual(b.marks['host'],3);self.assertTrue(b.live('preserver'));self.assertTrue(b.live('def_land0')and b.live('def_land1'));self.assertEqual(b.objects['blocker']['zone'],'graveyard');self.assertFalse(any(s['op'].startswith('choose_damage')for s in b.steps))
        b=self.matrix(m.CONSCRIPTION,'blocks_not_attacks');self.assertTrue(b.live('def_land0')and b.live('def_land1'));self.assertEqual(b.objects['attacker']['zone'],'graveyard');self.assertEqual(b.marks['host'],3)
if __name__=='__main__':unittest.main()
