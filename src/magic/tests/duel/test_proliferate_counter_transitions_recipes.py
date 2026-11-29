"""Ordinary-discovery guards for paid, independently modeled counter transitions."""
from pathlib import Path
from copy import deepcopy
import json,sys,unittest
STAGE=Path(__file__).resolve().parent;ROOT=next(p for p in STAGE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(STAGE),str(ROOT/'src/magic/tests/duel')]
import proliferate_counter_transitions_recipes as m
ROWS=ORACLE=None
def setUpModule():
 global ROWS,ORACLE
 from generate_cases import registry
 ROWS={r['name']:r for r in registry() if r['kind']!='internal'};ORACLE=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];m.validate_witnesses(ORACLE,ROWS)
def board(c,mode,actor=0):
 n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==c);b=m.Board(c,n,mode,actor,ROWS,ORACLE);b.run();return b
class Guards(unittest.TestCase):
 def test_exact_seven_sources_and_only_released_pilots(self):
  self.assertEqual(m._PILOT_IDS,{11284,11368,11383,11507,11612,11696,11708});self.assertEqual(len(m.profiles()['sources']),8);self.assertEqual(set(m.MODES)-m._PILOT_IDS,{11533})
  for n,p in m.profiles()['sources'].items():self.assertEqual(p,dict(oracle=ORACLE[n],registry=ROWS[n]));self.assertEqual(p['oracle']['layout'],'normal')
 def test_modern_each_kind_clause_cannot_be_replaced_by_one_kind(self):
  o=deepcopy(ORACLE['Steady Progress']);o['oracle_text']=o['oracle_text'].replace('each kind','a kind')
  with self.assertRaises(ValueError):m.classify(o,m.STEADY)
 def test_infect_and_no_tap_ability_cannot_be_erased(self):
  for old in ('Infect','{3}{U}:'):
   o=deepcopy(ORACLE['Viral Drake']);o['oracle_text']=o['oracle_text'].replace(old,'')
   with self.assertRaises(ValueError):m.classify(o,m.VIRAL)
 def test_phyrexian_full_cost_guarded(self):
  o=deepcopy(ORACLE["Tezzeret's Gambit"]);o['mana_cost']='{3}{U}'
  with self.assertRaises(ValueError):m.classify(o,m.GAMBIT)
 def test_witness_records_and_real_counter_sources_guarded(self):
  for n in ('Jace Beleren','Arcbound Worker','Coretapper','Aether Hub'):
   r=deepcopy(ROWS);r[n]['csvid']=-1
   with self.assertRaises(ValueError):m.validate_witnesses(ORACLE,r)
 def test_source_swap_duplicate_or_unreleased_variant_rejected(self):
  with self.assertRaises(ValueError):m.classify(ORACLE['Grim Affliction'],m.STEADY)
  o=ORACLE['Steady Progress'];d=dict(family=m.FAMILY,version=2,params=m.classify(o,m.STEADY),oracle_text=o['oracle_text'],variants=['loyalty_0']*2)
  with self.assertRaises(ValueError):m.spec(d,o)
  d['variants']=['loyalty_1']
  with self.assertRaises(ValueError):m.spec(d,o)
 def test_default_seeded_mana_is_explicitly_cleared(self):
  b=board(m.STEADY,'loyalty');self.assertTrue(all(('set_mana','','','',p,0,0,0,c) in b.steps[:16] for p in (0,1) for c in range(6)))
 def test_paid_walker_actual_entry_counters_then_manual_advance(self):
  b=board(m.STEADY,'loyalty');self.assertEqual([x[1] for x in b.steps if x[0]=='cast'],['walker','source']);self.assertEqual(b.counts['walker'],{'loyalty':4});self.assertEqual([x[5] for x in b.steps if x[0]=='assert_counter' and x[1]=='walker'],[3,4]);self.assertEqual([x[5] for x in b.steps if x[0]=='choose_dialog'],[1,0]);self.assertFalse(any(x[0]=='choose_done_target' for x in b.steps));self.assertEqual(b.objects['deck0_0']['zone'],'hand')
 def test_actual_opposing_counter_control_not_arbitrary_AI_choice(self):
  b=board(m.STEADY,'subset');self.assertEqual(b.counts['foreign_walker'],{'loyalty':3});self.assertEqual(b.counts['walker'],{'loyalty':4});self.assertGreaterEqual(sum(x[0]=='advance_turn' for x in b.steps),2);self.assertEqual(sum(x[0]=='choose_done_target' for x in b.steps),1)
 def test_multikind_is_real_modular_entry_plus_paid_tap_charge(self):
  b=board(m.STEADY,'multikind');self.assertEqual([x[1] for x in b.steps if x[0]=='cast'],['worker','core','source']);self.assertEqual([x[1] for x in b.steps if x[0]=='activate'],['core']);self.assertEqual(b.plus['worker'],2);self.assertEqual(b.counts['worker'],{'charge':2});self.assertEqual(b.stats('worker'),(2,2));self.assertEqual(b.tapped['core'],1);self.assertGreaterEqual(sum(x[0]=='advance_turn' for x in b.steps),2)
 def test_native_one_kind_input_does_not_weaken_both_kind_expectations(self):
  for c in (m.STEADY,m.GRIM,m.GAMBIT,m.THRONE,m.BEAST):
   b=board(c,'multikind');self.assertEqual(b.plus['worker'],2);self.assertEqual(b.counts['worker']['charge'],2)
 def test_non_targeting_proliferate_can_select_actual_shroud(self):
  b=board(m.STEADY,'shroud');self.assertEqual(b.counts['shroud'],{'fade':4});self.assertEqual([x[1] for x in b.steps if x[0]=='cast'],['shroud','source']);self.assertIn(('choose_target','shroud','','',0,0,0,0,0),b.steps);self.assertFalse(any(x[0]=='can_target_creature' for x in b.steps))
 def test_grim_mandatory_minus_precedes_independent_proliferation(self):
  b=board(m.GRIM,'minus_target');self.assertEqual(b.minus['victim'],2);self.assertEqual(b.stats('victim'),(0,3));self.assertEqual(b.objects['victim']['zone'],'battlefield');self.assertEqual([x[1] for x in b.steps if x[0]=='choose_target'],['victim','victim'])
 def test_grim_decline_keeps_first_minus_only_with_real_done(self):
  b=board(m.GRIM,'decline');self.assertEqual(b.minus['victim'],1);self.assertEqual(b.stats('victim'),(1,4));self.assertEqual(sum(x[0]=='choose_done_target' for x in b.steps),1)
 def test_lost_only_target_queues_no_proliferate_or_kind_dialog(self):
  for p in (0,1):
   b=board(m.GRIM,'lost_target',p);self.assertFalse(any(x[0]=='choose_dialog' for x in b.steps));self.assertEqual(b.minus,{});self.assertEqual(b.objects['victim']['zone'],'hand');self.assertEqual([x[1] for x in b.steps if x[0]=='cast_response'],['answer'])
 def test_phyrexian_two_life_and_exact_generic_vs_blue(self):
  a=board(m.GAMBIT,'colored_loyalty');b=board(m.GAMBIT,'life_loyalty');self.assertEqual(a.life,[20,20]);self.assertEqual(b.life,[18,20]);self.assertEqual([x[5] for x in a.steps if x[0]=='choose_number'],[0]);self.assertEqual([x[5] for x in b.steps if x[0]=='choose_number'],[1]);self.assertEqual(a.wallet[0],m.ZERO);self.assertEqual(b.wallet[0],m.ZERO);self.assertEqual(sum(o['zone']=='hand' for o in b.objects.values()),2)
 def test_actor1_unique_life_payment_has_no_proliferation_policy_claim(self):
  b=board(m.GAMBIT,'life_none',1);self.assertEqual(b.life,[20,18]);self.assertEqual([x[5] for x in b.steps if x[0]=='choose_number'],[1]);self.assertFalse(any(x[0]=='choose_dialog' for x in b.steps));self.assertEqual(b.counts,{})
 def test_real_self_sacrifice_is_permitted_and_destination_is_owner(self):
  for c in (m.THRONE,m.BEAST):
   b=board(c,'self_loyalty');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['source']['player'],0);self.assertIn(('choose_target','source','','',0,0,0,0,0),b.steps);self.assertEqual(b.counts['walker']['loyalty'],4)
 def test_other_sacrifice_preserves_source_and_actual_tapped_denial(self):
  b=board(m.THRONE,'tapped');self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertEqual(b.tapped['source'],1);self.assertEqual(b.objects['donor']['zone'],'graveyard');self.assertEqual([x[5] for x in b.steps if x[0]=='require_can_activate'],[1,0])
 def test_fresh_creature_tap_cost_denied_both_seats_without_phantom_inputs(self):
  for p in (0,1):
   b=board(m.BEAST,'fresh',p);self.assertEqual([x[5] for x in b.steps if x[0]=='require_can_activate'],[0]);self.assertFalse(any(x[0] in ('activate','choose_target','choose_dialog') for x in b.steps));self.assertEqual(b.objects['source']['zone'],'battlefield')
 def test_viral_repeat_pays_twice_without_tapping(self):
  b=board(m.VIRAL,'repeat');self.assertEqual(b.counts['walker']['loyalty'],5);self.assertEqual([x[1] for x in b.steps if x[0]=='activate'],['source','source']);self.assertEqual(b.tapped['source'],0);self.assertEqual(b.wallet[0],m.ZERO)
 def test_viral_insufficient_activation_has_no_queued_choice(self):
  for p in (0,1):
   b=board(m.VIRAL,'short_activation',p);self.assertEqual([x[5] for x in b.steps if x[0]=='activate'],[0]);self.assertFalse(any(x[0].startswith('choose_') for x in b.steps));self.assertEqual(b.wallet[p],[2,0,1,0,0,0])
 def test_real_flying_infect_combat_no_life_damage(self):
  for p in (0,1):
   b=board(m.VIRAL,'flying',p);self.assertEqual(b.poison[1-p],1);self.assertEqual(b.life,[20,20]);self.assertIn(('block','blocker','source','',0,0,0,0,0),b.steps);self.assertTrue(any(x[0]=='combat_damage' for x in b.steps));self.assertTrue(any(x[0]=='end_combat' for x in b.steps))
 def test_real_flying_blocker_gets_infect_counter_not_marked_damage(self):
  b=board(m.VIRAL,'blocked');self.assertEqual(b.minus['blocker'],1);self.assertEqual(b.stats('blocker'),(1,1));self.assertEqual(b.damage['source'],2);self.assertEqual(b.poison,[0,0]);self.assertNotIn('blocker',b.damage)
 def test_player_each_kind_created_by_real_infect_plus_land_energy(self):
  b=board(m.VIRAL,'poison_energy');self.assertEqual(b.poison,[0,2]);self.assertEqual(b.energy,[0,2]);self.assertEqual([x[1] for x in b.steps if x[0]=='play_land'],['hub']);self.assertEqual(b.objects['hub']['player'],1);self.assertEqual([x[5] for x in b.steps if x[0]=='choose_player'],[1]);self.assertEqual(b.life,[20,20])
 def test_tide_uses_real_paid_announced_spell_not_synthetic_event(self):
  b=board(m.TIDE,'loyalty');self.assertEqual([x[1] for x in b.steps if x[0]=='cast'],['walker','source','trigger']);self.assertEqual([x[1] for x in b.steps if x[0]=='announce_spell'],['trigger']);self.assertEqual(b.counts['walker']['loyalty'],4);self.assertEqual(b.objects['trigger']['zone'],'battlefield')
 def test_tide_opposing_spell_never_queues_manual_or_increments(self):
  for p in (0,1):
   b=board(m.TIDE,'opponent_spell',p);self.assertFalse(any(x[0]=='choose_dialog' for x in b.steps));self.assertEqual(b.counts,{});self.assertEqual(b.objects['trigger']['player'],1-p)
 def test_tide_own_cast_trigger_independent_of_later_counter(self):
  b=board(m.TIDE,'countered_witness');self.assertEqual(b.counts['walker']['loyalty'],4);self.assertEqual(b.objects['trigger']['zone'],'graveyard');self.assertEqual(b.objects['counter']['zone'],'graveyard');self.assertEqual([x[1] for x in b.steps if x[0]=='cast_response'],['counter'])
 def test_countered_source_has_no_resolution_only_manual_inputs(self):
  for c in m.MODES:
   for p in (0,1):
    b=board(c,'countered',p);self.assertFalse(any(x[0]=='choose_dialog' for x in b.steps));self.assertEqual(b.objects['source']['zone'],'graveyard')
 def test_short_source_preserves_correct_deficiency_no_queued_decisions(self):
  for c in m.MODES:
   for p in (0,1):
    b=board(c,'short',p);self.assertEqual([x[5] for x in b.steps if x[0]=='cast'],[0]);self.assertFalse(any(x[0].startswith('choose_') for x in b.steps));self.assertEqual(b.objects['source']['zone'],'hand')
 def test_replay_deterministic_paid_tail_contains_snapshot_roundtrip(self):
  for c in m.MODES:
   b=board(c,'replay');ops=[x[0] for x in b.steps];self.assertEqual(sum(x[0]=='cast' and x[1]=='source' for x in b.steps),2);self.assertEqual(sum(x[0]=='cast' and x[1]=='trigger' for x in b.steps),2 if c==m.TIDE else 0);self.assertTrue(all(x in ops for x in ('capture','restore','record_state','ai_roundtrip','assert_recorded_state')))
 def test_all_variants_have_no_fabricated_counter_or_legacy_state(self):
  for c in m.MODES:
   for v in m.variants({'csvid':c}):
    mode,p=v.rsplit('_',1);a=board(c,mode,int(p));b=board(c,mode,int(p));self.assertEqual((a.setup,a.steps),(b.setup,b.steps));self.assertFalse(any(x[0] in ('set_counter','set_poison','set_energy','set_life','bind_internal_effect') for x in a.steps));self.assertFalse(any(x[0]=='choose_dialog' and x[4]==1 for x in a.steps))

class GenericShortageRegression(unittest.TestCase):
 def test_phyrexian_short_has_only_two_total_mana_even_if_life_is_paid(self):
  for p in (0,1):
   b=board(m.GAMBIT,'short',p);self.assertEqual(b.wallet[p],[2,0,0,0,0,0]);self.assertLess(sum(b.wallet[p]),3);self.assertEqual([x[5] for x in b.steps if x[0]=='cast'],[0]);self.assertFalse(any(x[0].startswith('choose_') for x in b.steps));self.assertEqual(b.life,[20,20]);self.assertEqual(b.objects['source']['zone'],'hand')

class SpreadGuards(unittest.TestCase):
 def test_full_printed_destroy_then_each_kind_guarded(self):
  o=deepcopy(ORACLE['Spread the Sickness']);o['oracle_text']=o['oracle_text'].replace('Destroy','Exile')
  with self.assertRaises(ValueError):m.classify(o,m.SPREAD)
 def test_actual_destroy_then_manual_counter_receipt(self):
  b=board(m.SPREAD,'loyalty');self.assertEqual(b.objects['victim']['zone'],'graveyard');self.assertEqual(b.objects['victim']['player'],1);self.assertEqual(b.counts['walker']['loyalty'],4);self.assertEqual([x[1] for x in b.steps if x[0]=='choose_target'],['victim','walker']);self.assertEqual(b.wallet[0],m.ZERO)
 def test_own_creature_owner_destination(self):
  b=board(m.SPREAD,'own_target');self.assertEqual(b.objects['victim']['zone'],'graveyard');self.assertEqual(b.objects['victim']['player'],0);self.assertEqual(b.owners['victim'],0)
 def test_valid_indestructible_survives_but_proliferation_is_not_suppressed(self):
  for p in (0,1):
   b=board(m.SPREAD,'indestructible',p);self.assertEqual(b.objects['victim']['zone'],'battlefield');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual([x[5] for x in b.steps if x[0]=='choose_dialog'],[1] if p==0 else [])
 def test_no_creature_actual_admission_has_no_unoffered_target_intent(self):
  for p in (0,1):
   b=board(m.SPREAD,'empty',p);self.assertEqual([x[5] for x in b.steps if x[0]=='cast'],[0]);self.assertFalse(any(x[0].startswith('choose_') for x in b.steps));self.assertEqual(b.objects['source']['zone'],'hand');self.assertEqual(b.wallet[p],[4,1,0,0,0,0])
 def test_multikind_retains_modern_both_kind_expectations_after_real_death(self):
  b=board(m.SPREAD,'multikind');self.assertEqual(b.objects['victim']['zone'],'graveyard');self.assertEqual(b.plus['worker'],2);self.assertEqual(b.counts['worker']['charge'],2);self.assertEqual(b.stats('worker'),(2,2))
 def test_actual_lost_target_response_has_no_resolution_only_choice(self):
  for p in (0,1):
   b=board(m.SPREAD,'lost_target',p);self.assertEqual(b.objects['victim']['zone'],'hand');self.assertFalse(any(x[0]=='choose_dialog' for x in b.steps));self.assertEqual([x[1] for x in b.steps if x[0]=='cast_response'],['answer'])
