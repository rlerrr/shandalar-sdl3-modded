"""Focused Oracle/typed-cost/input-boundary guards; no runtime."""
import unittest
from copy import deepcopy
import modal_selected_effect_sets_recipes as m
ROWS=ORACLE=None

def setUpModule():
 global ROWS, ORACLE
 import json
 from generate_cases import registry
 ROWS={r['name']:r for r in registry() if r['kind']!='internal'}
 ORACLE=json.loads((m.PROFILE.parent/'oracle.json').read_bytes())['cards']
def board(c,mode='replay',p=0):
 n=next(n for n,v in m.profiles()['sources'].items() if v['registry']['csvid']==c);return m.Board(c,n,mode,p,ROWS,ORACLE)
class Guards(unittest.TestCase):
 def test_only_eight_reserved_pilots(self):self.assertEqual(set(m.MODES),{16035,16041,16043,16055,16056,9237,9238,16504})
 def test_whole_oracle_mutation_rejected(self):
  n=next(iter(m.profiles()['sources']));o=deepcopy(ORACLE[n]);o['oracle_text']+='\nDraw a card.'
  with self.assertRaises(ValueError):m.classify(o,m.profiles()['sources'][n]['registry']['csvid'])
 def test_registry_mutation_rejected(self):
  bad=deepcopy(ROWS);n=next(iter(m.profiles()['witnesses']));bad[n]['csvid']=-1
  with self.assertRaises(ValueError):m.validate_witnesses(ORACLE,bad)
 def test_exact_typed_escalate_costs(self):
  self.assertEqual(board(m.BLESS).payment(3),[5,0,0,0,0,1]);self.assertEqual(board(m.GRACE).payment(2),[3,0,0,0,0,2]);self.assertEqual(board(m.MALEV).payment(2),[2,1,0,0,0,0]);self.assertEqual(board(m.BRUTAL).payment(3),[1,1,0,0,0,0])
 def test_x_cost_is_not_double_counted(self):
  b=board(m.PROFANE,'pair01');self.assertEqual(b.x,2);self.assertEqual(b.payment(2),[2,2,0,0,0,0]);self.assertEqual(board(m.PROFANE,'xzero').payment(2),[0,2,0,0,0,0])
 def test_discard_costs_are_identical_real_cards(self):
  b=board(m.BRUTAL,'all');self.assertEqual([o['name'] for r,o in b.objects.items() if r.startswith('fee')],['Forest','Forest']);b.run();self.assertEqual(sum(x[0]=='choose_zone_card' and x[5]==ROWS['Forest']['csvid'] for x in b.steps),2);self.assertTrue(all(b.objects['fee'+str(i)]['zone']=='graveyard' for i in range(2)))
 def test_ai_optional_and_type_strategy_holds(self):
  self.assertNotIn('pair03_1',m.variants({'csvid':m.PRIMAL}));self.assertNotIn('same_1',m.variants({'csvid':m.ART}));self.assertIn('same_0',m.variants({'csvid':m.ART}))
 def test_raw_pending_count_and_logical_hand_distinct(self):
  b=board(m.GRACE,'both');b.run();i=next(i for i,x in enumerate(b.steps) if x[0]=='cast');j=next(i for i,x in enumerate(b.steps[i+1:],i+1) if x[0]=='resolve');pending=b.steps[i:j];self.assertIn(('require_card','source','','in_hand',0,0,0,0,0),pending);self.assertTrue(any(x[0]=='assert_zone_multiplicity' and x[6]==0 and x[7]==m.GRACE and x[5]==1 for x in pending))
 def test_ai_primal_no_phantom_target_inputs(self):
  b=board(m.PRIMAL,'pair01',1);b.run();self.assertFalse(any(x[0] in ('choose_target','choose_player') for x in b.steps))
 def test_zero_x_has_no_fear_target(self):
  b=board(m.PROFANE,'xzero');b.run();self.assertEqual(sum(x[0]=='choose_x' and x[5]==0 for x in b.steps),1)
 def test_countered_has_no_resolution_only_choices(self):
  for c in m.MODES:
   b=board(c,'countered');b.run();self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['counter']['zone'],'graveyard');self.assertFalse(any(r.startswith('copy') for r in b.objects))
 def test_explicit_replay_uses_real_operations(self):
  b=board(m.GRACE);b.run();ops=[x[0] for x in b.steps];self.assertEqual(ops.count('cast'),2);self.assertTrue(all(x in ops for x in ('capture','restore','ai_roundtrip','assert_recorded_state')))
 def test_ai_grave_priority_selector_precedes_modes(self):
  for mode in ('pair01','pair02','pair12','pair13','lost_shrink','countered','replay'):
   b=board(m.PROFANE,mode,1);b.run();steps=b.steps;z=next(i for i,x in enumerate(steps) if x[0]=='choose_zone_card');d=next(i for i,x in enumerate(steps) if x[0]=='choose_dialog');self.assertLess(z,d);self.assertEqual(steps[z][5],ROWS['Sage of Lat-Nam']['csvid']);self.assertEqual(sum(x[0]=='choose_zone_card' for x in steps),4 if mode=='replay' else 2);self.assertEqual([x[0] for x in steps[z:z+3]],['choose_zone_card','choose_x','choose_zone_card'])
 def test_ineligible_ai_grave_has_no_spurious_choice(self):
  for mode in ('pair03','pair23','xzero','fear_black','fear_artifact','short'):
   b=board(m.PROFANE,mode,1);b.run();self.assertFalse(any(x[0]=='choose_zone_card' for x in b.steps))
 def test_zero_untap_uses_actual_cancel_not_done(self):
  b=board(m.BLESS,'zero_untap');b.run();self.assertTrue(any(x[0]=='choose_cancel_target' for x in b.steps));self.assertFalse(any(x[0]=='choose_done_target' for x in b.steps));self.assertEqual(b.objects['source']['zone'],'graveyard')
 def test_human_wheel_discards_real_stock_after_response_cast(self):
  for mode in ('all','wheel','replay','lost_creature'):
   b=board(m.DEFIANT,mode);b.run();zs=[i for i,x in enumerate(b.steps) if x[0]=='choose_zone_card'];self.assertEqual(len(zs),2 if mode=='replay' else 1);self.assertTrue(all(b.steps[i][5]==ROWS['Mountain']['csvid'] for i in zs))
   if mode=='lost_creature':self.assertLess(next(i for i,x in enumerate(b.steps) if x[0]=='cast_response'),zs[0]);self.assertLess(zs[0],next(i for i,x in enumerate(b.steps) if x[0]=='resolve_response'))
 def test_real_second_sage_bound_before_fear_combat(self):
  for p in (0,1):
   b=board(m.PROFANE,'pair13',p);b.run();bind=next(x for x in b.steps if x[0]=='bind_permanent_copy' and x[1]=='corpse');self.assertEqual(bind[7],1);self.assertTrue(any(x[0]=='assert_card' and x[1]=='corpse' and x[3]=='tapped' and x[5]==0 for x in b.steps))
 def test_two_native_copies_remain_two_independent_refs(self):
  b=board(m.ART,'same');b.run();self.assertEqual(len(b.token_meta),2);bs=[x for x in b.steps if x[0]=='bind_permanent_copy'];self.assertEqual([x[7] for x in bs],[0,1]);self.assertEqual(len(set(x[1] for x in bs)),2);self.assertTrue(all(x[5]==2 for x in b.steps if x[0]=='assert_zone_multiplicity' and x[4]==0 and x[6]==1 and x[7]==ROWS['Darksteel Myr']['csvid'] and x[5]>0))

# New-only guards; calibrated pilot tests above are unchanged.
class FollowerGuards(unittest.TestCase):
 def test_exact_disjoint_six(self):self.assertEqual(set(m.followers.MODES),{9180,12445,12907,14852,16042,16177});self.assertFalse(set(m.followers.MODES)&set(m.MODES))
 def test_typed_hostility_and_savage_extra_cost(self):
  self.assertEqual(board(16042,'both').payment(2),[3,0,0,0,1,0]);self.assertEqual(board(16177,'all').payment(3),[4,0,0,0,1,0]);self.assertEqual(board(12907,'all').payment(3),[2,0,0,1,1,0])
 def test_mode_set_not_assumed_dialog(self):
  for c in (12445,12907):
   b=board(c,'all');b.run();self.assertFalse(any(x[0]=='choose_dialog' for x in b.steps))
 def test_rain_zero_mode_refunds_actual_cast_cancellation(self):
  b=board(12445,'none');b.run();self.assertEqual(sum(x[0]=='choose_cancel_target' for x in b.steps),3);self.assertEqual(b.objects['source']['zone'],'hand');self.assertEqual(b.wallet[0],[4,0,0,2,0,0])
 def test_atarka_positive_hand_land_hold_is_explicit(self):
  self.assertNotIn('pair12_1',m.variants({'csvid':14852}));self.assertIn('land_empty_1',m.variants({'csvid':14852}));b=board(14852,'land_vs_play');b.run();self.assertTrue(any(x[0]=='play_land' and x[5]==1 for x in b.steps))
 def test_flying_and_nonflying_x_receipts_distinct(self):
  b=board(12907,'all');b.run();self.assertEqual(b.damage['flyer'],2);self.assertEqual(b.damage['ground'],2);self.assertEqual(b.life[1],18)
 def test_real_paid_planeswalker_before_damage(self):
  b=board(12907,'planeswalker');b.run();self.assertEqual([x[1] for x in b.steps if x[0]=='cast'],['walker','source']);self.assertEqual([x[5] for x in b.steps if x[0]=='assert_counter' and x[3]=='loyalty'],[3,1])
 def test_human_discard_all_counts_each_actual_card(self):
  for p in (0,1):
   b=board(9180,'pair03',p);b.run();self.assertEqual(sum(x[0]=='choose_zone_card' and x[4]==0 for x in b.steps),1 if p==0 else 2)
 def test_lost_only_target_keeps_sweep_no_effect(self):
  b=board(9180,'lost_land');b.run();self.assertEqual(b.objects['land']['zone'],'hand');self.assertEqual(b.objects['ally']['zone'],'battlefield');self.assertFalse(b.damage)
 def test_countered_followers_have_no_resolution_only_inputs(self):
  for c in m.followers.MODES:
   b=board(c,'countered');b.run();self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertFalse(any(x[0]=='choose_zone_card' for x in b.steps))
