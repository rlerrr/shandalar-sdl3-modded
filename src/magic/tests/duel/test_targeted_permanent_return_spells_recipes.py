"""Ordinary unittest discovery loads its own pinned data; no injected state."""
from copy import deepcopy
from pathlib import Path
import json,sys,unittest
STAGE=Path(__file__).resolve().parent
ROOT=next(p for p in STAGE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file())
sys.path[:0]=[str(STAGE),str(ROOT/'src/magic/tests/duel')]
import targeted_permanent_return_spells_recipes as m
ROWS=ORACLE=None
def setUpModule():
 global ROWS,ORACLE
 from generate_cases import registry
 ROWS={r['name']:r for r in registry() if r['kind']!='internal'};ORACLE=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];m.validate_witnesses(ORACLE,ROWS)
def board(c,mode='replay',actor=0):
 name=next(n for n,v in m.profiles()['sources'].items() if v['registry']['csvid']==c);return m.Board(c,name,mode,actor,ROWS,ORACLE)
class Guards(unittest.TestCase):
 def test_exact_eight(self):self.assertEqual(set(m._PILOT_IDS),{14438,10725,4981,8114,4920,1344,14637,16476});self.assertEqual(len(m.MODES),21)
 def test_whole_oracle_mutation_fails(self):
  o=deepcopy(ORACLE['Paradoxical Outcome']);o['oracle_text']=o['oracle_text'].replace('your hand','a hand')
  with self.assertRaises(ValueError):m.classify(o,m.OUTCOME)
 def test_registry_identity_mutation_fails(self):
  r=deepcopy(ROWS);r['Confiscate']['csvid']=-1
  with self.assertRaises(ValueError):m.validate_witnesses(ORACLE,r)
 def test_source_record_swap_fails(self):
  with self.assertRaises(ValueError):m.classify(ORACLE['Snap'],m.GALE)
 def test_both_default_pools_are_cleared(self):
  b=board(m.GALE,'six');b.run();self.assertTrue(all(('set_mana','','','',p,0,0,0,c) in b.steps[:16] for p in (0,1) for c in range(6)))
 def test_x_cost_is_oracle_not_native_extra_charge(self):
  for c,fee in [(m.WAKE,[2,0,3,0,0,0]),(m.REPEAL,[2,0,1,0,0,0])]:
   b=board(c,'x2');self.assertEqual(b.payment(),fee);self.assertEqual(b.pool()[0],4);b.run();self.assertFalse(any(s[0]=='choose_x' for s in b.steps));self.assertIn(('assert_mana','','','',0,2,0,0,0),b.steps)
 def test_wake_zero_has_no_unoffered_target_done(self):
  b=board(m.WAKE,'x0');b.run();self.assertFalse(any(s[0]=='choose_x' for s in b.steps));self.assertFalse(any(s[0].startswith('choose_') and s[0]!='choose_x' for s in b.steps));self.assertEqual(b.objects['first']['zone'],'battlefield')
 def test_mismatch_admission_stops_without_dependents(self):
  b=board(m.REPEAL,'mismatched_x');b.run();self.assertEqual([s[0] for s in b.steps[-3:]],['cast','assert_unused_choices','assert_choices_consumed']);self.assertEqual(b.steps[-3][5],0);self.assertNotIn('mismatched_x_1',m.variants({'csvid':m.REPEAL}))
 def test_mandatory_six_targets_are_distinct(self):
  b=board(m.GALE,'six');b.run();picks=[s[1] for s in b.steps if s[0]=='choose_target'];self.assertEqual(len(picks),6);self.assertEqual(len(set(picks)),6)
 def test_actual_paid_aura_and_host_both_return(self):
  b=board(m.GALE,'aura_host');b.run();self.assertEqual([s[1] for s in b.steps if s[0]=='cast'],['fourth','source']);self.assertEqual(b.objects['first']['zone'],b.objects['fourth']['zone']);self.assertEqual(b.objects['fourth']['zone'],'hand')
 def test_pair_order_and_typed_ownership(self):
  b=board(m.TRADE,'pair');b.run();self.assertEqual([s[1] for s in b.steps if s[0]=='choose_target'],['first','second']);self.assertEqual(b.owners['first'],0);self.assertEqual(b.owners['second'],1)
 def test_actual_control_change_preserves_owner_return(self):
  b=board(m.TRADE,'foreign_owner');b.run();self.assertEqual([s[1] for s in b.steps if s[0]=='cast'],['theft','source']);self.assertEqual(b.objects['first']['player'],1);self.assertEqual(b.objects['first']['zone'],'hand');self.assertEqual(b.objects['theft']['zone'],'graveyard');self.assertIn('bind_permanent',[s[0] for s in b.steps])
 def test_lost_one_uses_paid_response_and_full_drain(self):
  b=board(m.TRADE,'lost_own');b.run();ops=[s[0] for s in b.steps];self.assertIn('cast_response',ops);self.assertIn('resolve_response',ops);self.assertEqual(b.objects['first']['zone'],b.objects['second']['zone']);self.assertEqual(b.objects['answer']['zone'],'graveyard')
 def test_countered_snap_has_no_resolution_choices(self):
  b=board(m.SNAP,'countered');b.run();self.assertEqual([s[1] for s in b.steps if s[0]=='choose_target'],['first']);self.assertEqual(b.tapped['own_land'],1);self.assertEqual(b.objects['first']['zone'],'battlefield')
 def test_snap_targets_both_controllers_real_lands(self):
  b=board(m.SNAP,'two_lands');b.run();self.assertEqual([s[1] for s in b.steps if s[0]=='choose_target'],['first','own_land','enemy_land']);self.assertEqual((b.tapped['own_land'],b.tapped['enemy_land']),(0,0));self.assertEqual({b.objects[r]['player'] for r in ('own_land','enemy_land')},{0,1})
 def test_zero_untap_is_real_cancel_after_paid_cast(self):
  b=board(m.SNAP,'zero_lands');b.run();ops=[s[0] for s in b.steps];self.assertLess(ops.index('cast'),ops.index('choose_cancel_target'));self.assertEqual((b.tapped['own_land'],b.tapped['enemy_land']),(1,1))
 def test_withdraw_deciding_payer_is_human_both_casters(self):
  for p in (0,1):
   for mode in ('pay','decline'):
    b=board(m.WITHDRAW,mode,p);b.run();self.assertEqual(b.objects['second']['player'],0);self.assertEqual(b.objects['second']['zone'],'battlefield' if mode=='pay' else 'hand');self.assertEqual(any(s[0]=='choose_cancel_mana' for s in b.steps),mode=='decline')
 def test_supplant_copy_uses_base_not_temporary_pump(self):
  b=board(m.SUPPLANT,'grown');b.run();self.assertEqual([s[1] for s in b.steps if s[0]=='cast'],['growth','source']);self.assertEqual(b.token_meta['copy']['power'],2);self.assertEqual(b.token_meta['copy']['toughness'],2);self.assertEqual(b.objects['first']['zone'],'hand')
 def test_real_token_creator_and_token_fate(self):
  b=board(m.SUPPLANT,'real_token');b.run();self.assertEqual([s[1] for s in b.steps if s[0]=='cast'],['factory','source']);self.assertEqual(b.objects['goblin0']['zone'],'ceased');self.assertEqual(sum(o['name']=='Goblin' and o['zone']=='battlefield' for o in b.objects.values()),2);self.assertFalse(any(s[0].startswith('spawn') or s[0].startswith('set_counter') for s in b.steps))
 def test_outcome_borrowed_owner_counts_no_draw(self):
  b=board(m.OUTCOME,'foreign_owner');b.run();self.assertEqual(len(b.library[0]),9);self.assertEqual(b.objects['first']['player'],1);self.assertEqual(b.objects['first']['zone'],'hand');self.assertEqual(b.objects['theft']['zone'],'graveyard')
 def test_outcome_zero_and_one_exact_draws(self):
  for mode,count in [('zero',0),('one',1),('two',2)]:
   b=board(m.OUTCOME,mode);b.run();self.assertEqual(len(b.library[0]),10-count);self.assertEqual(sum(s[0]=='choose_done_target' for s in b.steps),1)
 def test_pending_zone0_keeps_real_stack_and_logical_hand_separate(self):
  b=board(m.GALE,'six');b.begin();b.pending(['first','second','third','fourth','fifth','sixth']);self.assertIn(('require_card','source','','in_hand',0,0,0,0,0),b.steps);self.assertIn(('assert_zone_multiplicity','','','',0,1,0,m.GALE,0),b.steps)
 def test_short_payment_queues_no_unconsumed_plan(self):
  for c in m.MODES:
   b=board(c,'short');b.run();self.assertFalse(any(s[0].startswith('choose_') for s in b.steps));self.assertEqual(b.objects['source']['zone'],'hand')
 def test_replay_actual_actions_and_receipts_restored(self):
  b=board(m.OUTCOME);b.run();ops=[s[0] for s in b.steps];self.assertEqual(ops.count('cast'),2);self.assertTrue(all(x in ops for x in ('capture','record_state','restore','ai_roundtrip','assert_recorded_state')))
 def test_exact_profile_and_explicit_holds(self):
  self.assertEqual(len(m.profiles()['sources']),21);m.validate_witnesses(ORACLE,ROWS);self.assertIn('Terminal draw-loss observer',' '.join(m.GAPS[m.OUTCOME]));self.assertIn('funded AI strategy',' '.join(m.GAPS[m.WITHDRAW]));self.assertIn('Exact-budget positive',' '.join(m.GAPS[m.WAKE]))

 def test_source_derived_x_ui_and_held_numeric_draft_are_distinct(self):
  for mode,done in [('x2',0),('x1',1),('x0',0)]:
   b=board(m.WAKE,mode);b.run();self.assertEqual(sum(s[0]=='choose_done_target' for s in b.steps),done)
  home=json.loads((STAGE/'data/cases/cards/081/08114-repeal.json').read_bytes());self.assertNotIn('mismatched_x_0',home['recipes'][0]['variants']);self.assertIn('mismatched_x_0',m.variants({'csvid':m.REPEAL}))

 def test_short_outcome_has_no_available_blue_land(self):
  for p in (0,1):
   b=board(m.OUTCOME,'short',p);b.run();land=next(x for x in b.setup if x[0]=='land');self.assertEqual(land[4],1);self.assertEqual(b.tapped['land'],1);self.assertEqual(b.wallet[p],[3,0,0,0,0,0]);self.assertEqual([x[5] for x in b.steps if x[0]=='cast'],[0]);self.assertFalse(any(x[0].startswith('choose_') for x in b.steps));self.assertEqual(b.objects['first']['zone'],'battlefield');self.assertEqual(b.objects['second']['zone'],'battlefield')

 def test_follower_thirteen_are_disjoint(self):
  self.assertEqual(len(m.followers.MODES),13);self.assertFalse(set(m.followers.MODES)&m._PILOT_IDS)
 def test_optional_default_cancel_is_not_fabricated_done(self):
  for c in (m.followers.BURST,m.followers.WHIRL):
   b=board(c,'zero');b.run();self.assertIn('choose_cancel_target',[s[0] for s in b.steps]);self.assertNotIn('choose_done_target',[s[0] for s in b.steps])
 def test_void_real_done_and_no_phantom_third_target(self):
  b=board(m.followers.VOID,'one');b.run();self.assertEqual([s[0] for s in b.steps if s[0].startswith('choose_')],['choose_target','choose_done_target'])
 def test_burst_count_is_from_both_graveyards_at_cast(self):
  b=board(m.followers.BURST,'grave_three');b.run();self.assertEqual([s[1] for s in b.steps if s[0]=='choose_target'],['first','second','third']);self.assertEqual({b.objects[r]['player'] for r in ('own_named','foe_named')},{0,1})
 def test_burst_real_crypt_changes_grave_after_selection(self):
  b=board(m.followers.BURST,'fixed_on_cast');b.run();self.assertEqual([s[1] for s in b.steps if s[0]=='cast'],['crypt','source']);self.assertIn('activate_response',[s[0] for s in b.steps]);self.assertEqual(b.objects['own_named']['zone'],'exile');self.assertEqual(b.objects['foe_named']['zone'],'graveyard');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['third']['zone'],'hand')
 def test_two_differently_typed_targets_may_be_same_object(self):
  b=board(m.followers.EDDY,'same_object');b.run();self.assertEqual([s[1] for s in b.steps if s[0]=='choose_target'],['first','first']);self.assertEqual(b.objects['first']['name'],'Dryad Arbor');self.assertEqual(b.objects['first']['zone'],'hand')
 def test_heel_draw_goes_to_controller_and_return_to_owner(self):
  b=board(m.followers.HEEL,'foreign_owner');b.run();self.assertEqual(b.objects['first']['player'],1);self.assertEqual(len(b.library[0]),9);self.assertEqual(len(b.library[1]),10)
 def test_attack_window_uses_real_declaration_and_wrong_phase_progression(self):
  for mode in ('two','wrong_phase','short'):
   b=board(m.followers.COMMAND,mode);b.run();ops=[s[0] for s in b.steps];self.assertIn('attack',ops);self.assertLess(ops.index('finish_attackers'),ops.index('cast'));self.assertEqual('begin_blockers' in ops,mode=='wrong_phase')
 def test_mutation_zero_mv_token_is_real_paid_token(self):
  b=board(m.followers.MUTATION,'token_zero');b.run();self.assertEqual([s[1] for s in b.steps if s[0]=='cast'],['factory','source']);self.assertEqual(b.objects['goblin0']['zone'],'ceased');self.assertFalse(any(o['name']=='Saproling' for o in b.objects.values()))
 def test_roiling_optional_then_mandatory_player_order(self):
  b=board(m.followers.WATERS,'one');b.run();self.assertEqual([s[0] for s in b.steps if s[0].startswith('choose_')],['choose_target','choose_done_target','choose_player']);self.assertEqual(len(b.library[0]),8)
 def test_roiling_empty_enemy_is_input_clean_admission(self):
  b=board(m.followers.WATERS,'empty_enemy');b.run();self.assertEqual([s[0] for s in b.steps[-3:]],['cast','assert_unused_choices','assert_choices_consumed']);self.assertEqual(b.steps[-3][5],1);self.assertFalse(any(s[0].startswith('choose_') for s in b.steps))
 def test_unsub_actual_stack_context_has_no_unoffered_picker(self):
  b=board(m.followers.UNSUB,'spell');b.run();ops=[s[0] for s in b.steps];self.assertIn('cast_response',ops);self.assertIn('resolve_response',ops);self.assertFalse(any(s[0]=='choose_target' for s in b.steps));self.assertEqual(b.objects['parent']['zone'],'hand');self.assertEqual(b.objects['source']['zone'],'graveyard')

 def test_returned_stack_spell_rebinds_unique_actual_owner_hand(self):
  for mode in ('spell','own_spell','instant_spell','replay'):
   for p in (0,1):
    b=board(m.followers.UNSUB,mode,p);b.run();expected=p if mode=='own_spell' else 1-p;picks=[(i,x) for i,x in enumerate(b.steps) if x[0]=='bind_hand' and x[1]=='parent'];self.assertEqual(len(picks),2 if mode=='replay' else 1)
    for i,x in picks:
     self.assertEqual(x[4],expected);self.assertEqual(x[7],-1);self.assertEqual(b.steps[i+1][0:4],('require_card','parent','','in_hand'));self.assertEqual(b.steps[i+1][5],1);self.assertEqual(x[5],ROWS['Giant Growth' if mode=='instant_spell' else 'Spellbook']['csvid'])
