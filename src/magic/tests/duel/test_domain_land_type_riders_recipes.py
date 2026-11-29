"""Self-contained ordinary-discovery guards for Domain whole-record controls."""
from pathlib import Path
from copy import deepcopy
import json,sys,unittest
S=Path(__file__).resolve().parent;R=next(p for p in S.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(S),str(R/'src/magic/tests/duel')]
import domain_land_type_riders_recipes as m
ROWS=ORACLE=None
def setUpModule():
 global ROWS,ORACLE
 from generate_cases import registry
 ROWS={r['name']:r for r in registry() if r['kind']!='internal'};ORACLE=json.loads((R/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];m.validate_witnesses(ORACLE,ROWS)
def board(c):
 n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==c);mode=m.CONTROLS[c][:-2];b=m.Board(c,n,mode,0,ROWS,ORACLE);b.run();return b
class DomainGuards(unittest.TestCase):
 def test_exact_released_seven_sources_and_full_records(self):
  self.assertEqual(m._PILOT_IDS,{1590,1619,4965,5052,5222,10227,16622});self.assertEqual(len(m.profiles()['sources']),9)
  for n,p in m.profiles()['sources'].items():self.assertEqual(p,dict(oracle=ORACLE[n],registry=ROWS[n]))
 def test_basic_land_type_word_cannot_be_replaced_by_color(self):
  o=deepcopy(ORACLE['Tribal Flames']);o['oracle_text']=o['oracle_text'].replace('basic land types','colors')
  with self.assertRaises(ValueError):m.classify(o,m.FLAMES)
 def test_draco_both_reduced_costs_and_flying_guarded(self):
  for token in ('{2}','{10}','Flying'):
   o=deepcopy(ORACLE['Draco']);o['oracle_text']=o['oracle_text'].replace(token,'')
   with self.assertRaises(ValueError):m.classify(o,m.DRACO)
 def test_geoscope_entry_and_any_combination_whole_clause_guarded(self):
  for token in ('tapped','any combination'):
   o=deepcopy(ORACLE['Prismatic Geoscope']);o['oracle_text']=o['oracle_text'].replace(token,'')
   with self.assertRaises(ValueError):m.classify(o,m.GEOSCOPE)
 def test_source_swap_and_duplicate_variants_rejected(self):
  with self.assertRaises(ValueError):m.classify(ORACLE['Draco'],m.RIOTERS)
  o=ORACLE['Tribal Flames'];d=dict(family=m.FAMILY,version=2,params=m.classify(o,m.FLAMES),oracle_text=o['oracle_text'],variants=['creature_0']*2)
  with self.assertRaises(ValueError):m.spec(d,o)
 def test_actual_land_and_token_registry_pins_not_guessed(self):
  for name in ('Volcanic Island','Forest','Bird','Armored Cancrix'):
   rows=deepcopy(ROWS);rows[name]['csvid']=-1
   with self.assertRaises(ValueError):m.validate_witnesses(ORACLE,rows)
 def test_both_empty_main_pools_cleared_explicitly(self):
  b=board(m.FLAMES);self.assertTrue(all(('set_mana','','','',p,0,0,0,c) in b.steps[:16] for p in (0,1) for c in range(6)))
 def test_only_real_lands_controlled_count_union(self):
  b=board(m.FLAMES);self.assertEqual(b.domain(0),3);self.assertEqual(b.domain(1),0);self.assertEqual(ORACLE['Volcanic Island']['type_line'].count('Land'),1);self.assertIn('Island',ORACLE['Volcanic Island']['type_line']);self.assertIn('Mountain',ORACLE['Volcanic Island']['type_line'])
 def test_fixture_land_taps_are_real_and_cost_probes_cannot_silently_borrow(self):
  b=board(m.FLAMES)
  for r,p,z,c,f in b.setup:
   if r.startswith('land'):self.assertEqual((z,f),(1,1))
 def test_any_target_damage_uses_independent_three_types_and_printed_two_five(self):
  b=board(m.FLAMES);self.assertEqual(b.damage['blocker'],3);self.assertEqual(b.stats('blocker'),(2,5));self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.life,[20,20]);self.assertEqual([x[1] for x in b.steps if x[0]=='choose_target'],['blocker'])
 def test_real_land_play_and_real_paid_bounce_change_live_star_stats(self):
  b=board(m.RIOTERS);self.assertEqual([x[1] for x in b.steps if x[0]=='play_land'],['new_land']);self.assertEqual([x[1] for x in b.steps if x[0]=='cast'],['source','answer']);self.assertEqual(b.domain(0),2);self.assertEqual(b.stats('source'),(2,2));self.assertEqual(b.objects['land0_0']['zone'],'hand');self.assertEqual(b.objects['new_land']['zone'],'battlefield');self.assertEqual(b.wallet[0],m.ZERO)
 def test_migration_uses_real_spell_then_generated_three_blue_birds(self):
  b=board(m.MIGRATION);self.assertEqual(len(b.token_meta),3);self.assertEqual([x[1] for x in b.steps if x[0]=='cast'],['source']);self.assertEqual([x[7] for x in b.steps if x[0]=='bind_permanent_copy'],[0,1,2]);self.assertEqual(b.life,[20,19]);self.assertEqual([x[5] for x in b.steps if x[0]=='block'],[0]);self.assertTrue(all(o['zone']=='battlefield' for r,o in b.objects.items() if r.startswith('bird')))
 def test_birds_are_actual_native_token_identity_not_spawn_or_seed(self):
  b=board(m.MIGRATION);self.assertFalse(any(r.startswith('bird') for r,p,z,c,f in b.setup));self.assertTrue(any(x[0]=='assert_matching_permanents' and x[3]=='token' and x[5]==1 for x in b.steps));self.assertTrue(any(x[0]=='combat_damage' for x in b.steps));self.assertTrue(any(x[0]=='end_combat' for x in b.steps))
 def test_homogeneous_opponent_discard_has_no_arbitrary_AI_identity(self):
  b=board(m.VOICES);self.assertEqual([b.objects[f'hand{i}']['name'] for i in range(3)],['Forest']*3);self.assertEqual([b.objects[f'hand{i}']['zone'] for i in range(3)],['graveyard','graveyard','hand']);self.assertFalse(any(x[0]=='choose_zone_card' for x in b.steps));self.assertEqual([x[5] for x in b.steps if x[0]=='choose_player'],[1])
 def test_draco_source_and_upkeep_fees_are_independently_reduced(self):
  b=board(m.DRACO);self.assertEqual(b.domain(0),1);self.assertEqual(b.cost('source'),[14,0,0,0,0,0]);self.assertEqual(len([x for x in b.steps if x[0]=='choose_mana_source']),8);self.assertFalse(any(x[0]=='set_mana' and x[5]==8 for x in b.steps));self.assertEqual([x[5] for x in b.steps if x[0]=='choose_dialog'],[0]);self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertEqual(b.stats('source'),(9,9));self.assertEqual(b.wallet[0],m.ZERO)
 def test_draco_actual_own_upkeep_precedes_legal_main_combat(self):
  b=board(m.DRACO);ops=[x[0] for x in b.steps];self.assertEqual(ops.count('advance_turn'),2);self.assertLess(ops.index('upkeep_step'),ops.index('begin_attackers'));self.assertEqual(b.life,[20,11]);self.assertEqual([x[5] for x in b.steps if x[0]=='block'],[0])
 def test_geoscope_real_tapped_entry_denial_then_untap_and_three_colors(self):
  b=board(m.GEOSCOPE);self.assertEqual([x[5] for x in b.steps if x[0]=='activate'],[0,1]);self.assertEqual([x[5] for x in b.steps if x[0]=='choose_color'],[1,2,3]);self.assertEqual(b.wallet[0],[0,1,1,1,0,0]);self.assertEqual(b.tapped['source'],1);self.assertTrue(any(x[0]=='assert_stack' and x[5]==0 for x in b.steps));self.assertGreaterEqual(sum(x[0]=='advance_turn' for x in b.steps),2)
 def test_source_mana_not_created_by_setting_the_output_pool(self):
  b=board(m.GEOSCOPE);last=next(i for i,x in enumerate(b.steps) if x[0]=='activate' and x[5]==1);self.assertFalse(any(x[0]=='set_mana' for x in b.steps[last:]));self.assertTrue(all(b.objects[r]['zone']=='battlefield' for r in ('land0_0','land0_1')))
 def test_each_player_gets_own_domain_then_real_three_damage(self):
  b=board(m.BORDERS);self.assertEqual(b.life,[18,19]);self.assertEqual([x[4] for x in b.steps if x[0]=='upkeep_step'],[1,0,1]);self.assertEqual([x[1] for x in b.steps if x[0]=='cast'],['source','remove']);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['remove']['zone'],'graveyard')
 def test_successful_ordinary_cast_seats_are_actual_active_main(self):
  for c in m._PILOT_IDS:
   b=board(c);turn=0
   for x in b.steps:
    if x[0]=='turn':turn=x[4]
    if x[0]=='advance_turn':turn=1-turn
    if x[0]=='cast' and x[5]==1 and any(t in ORACLE[b.objects[x[1]]['name']]['type_line'] for t in ('Creature','Sorcery','Enchantment','Artifact')):self.assertEqual(b.owners[x[1]],turn)
 def test_no_injected_domain_history_or_counter_state(self):
  for c in m._PILOT_IDS:
   a=board(c);b=board(c);self.assertEqual((a.setup,a.steps),(b.setup,b.steps));self.assertFalse(any(x[0] in ('set_counter','set_life','set_poison','set_energy','bind_internal_effect') for x in a.steps));self.assertFalse(any(x[0]=='choose_dialog' and x[4]==1 for x in a.steps))

class EmptyPoolUpkeepRegression(unittest.TestCase):
 def test_eight_actual_wastes_pay_eight_without_adding_domain_or_floating_pool(self):
  b=board(m.DRACO);self.assertEqual(ORACLE['Wastes']['type_line'],'Basic Land');self.assertEqual(ORACLE['Wastes']['oracle_text'],'{T}: Add {C}.');self.assertEqual(b.domain(0),1);self.assertEqual([x[1] for x in b.steps if x[0]=='choose_mana_source'],[f'land0_{i}' for i in range(1,9)]);self.assertTrue(all(b.objects[f'land0_{i}']['name']=='Wastes' and b.tapped[f'land0_{i}']==1 for i in range(1,9)));self.assertEqual(b.tapped['land0_0'],0)
  last_untap=max(i for i,x in enumerate(b.steps) if x[0]=='untap_step');upkeep=next(i for i,x in enumerate(b.steps) if x[0]=='upkeep_step');self.assertFalse(any(x[0]=='set_mana' for x in b.steps[last_untap:upkeep]));self.assertEqual(b.wallet,[m.ZERO,m.ZERO])

def variant(c,mode,p=0):
 n=next(n for n,r in m.profiles()['sources'].items() if r['registry']['csvid']==c);b=m.Board(c,n,mode,p,ROWS,ORACLE);b.run();return b
class FullPilotGuards(unittest.TestCase):
 def test_all_seven_controls_keep_the_original_calibrated_class(self):
  for c,v in m.CONTROLS.items():self.assertIs(type(variant(c,v[:-2])),m._ControlBoard)
 def test_distinct_type_union_not_number_or_basic_supertype_or_mana_color(self):
  for mode,count in (('zero',0),('duplicate',1),('dual',3),('opposing_only',0)):
   b=variant(m.FLAMES,mode);self.assertEqual(b.domain(0),count)
  b=variant(m.FLAMES,'opposing_only');self.assertEqual(b.domain(1),5);self.assertEqual(b.life,[20,20]);self.assertEqual(b.objects['land0_0']['name'],'City of Brass')
 def test_player_damage_uses_five_and_real_land_response_changes_resolution_to_four(self):
  b=variant(m.FLAMES,'player');self.assertEqual(b.life,[20,15]);b=variant(m.FLAMES,'land_response');self.assertEqual(b.life,[20,16]);self.assertEqual(b.domain(0),4);self.assertEqual(b.objects['land0_2']['zone'],'hand');self.assertTrue(any(x[0]=='cast_response' for x in b.steps))
 def test_paid_opposing_planeswalker_actual_owner_main_and_no_dead_ref_read(self):
  for p in (0,1):
   b=variant(m.FLAMES,'planeswalker',p);self.assertEqual([x[1] for x in b.steps if x[0]=='cast'],['walker','source']);self.assertEqual(b.objects['walker']['zone'],'graveyard');self.assertEqual(b.loyalty['walker'],-2);self.assertEqual([x[5] for x in b.steps if x[0]=='assert_counter' and x[1]=='walker'],[3]);self.assertGreaterEqual(sum(x[0]=='advance_turn' for x in b.steps),2)
 def test_only_target_loss_has_no_damage_or_unoffered_resolution_choice(self):
  for p in (0,1):
   b=variant(m.FLAMES,'lost_target',p);self.assertEqual(b.objects['blocker']['zone'],'hand');self.assertEqual(b.life,[20,20]);self.assertEqual(b.damage,{});self.assertFalse(any(x[0]=='choose_zone_card' for x in b.steps))
 def test_zero_domain_rioters_really_dies_and_is_never_bound_as_live(self):
  for p in (0,1):
   b=variant(m.RIOTERS,'zero',p);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertFalse(any(x[0] in ('bind_permanent','assert_card') and x[1]=='source' for x in b.steps));self.assertEqual(b.wallet[p],m.ZERO)
 def test_rioters_five_five_actual_completed_combat_survives_two_damage(self):
  b=variant(m.RIOTERS,'combat');self.assertEqual(b.stats('source'),(5,5));self.assertEqual(b.objects['blocker']['zone'],'graveyard');self.assertEqual(b.damage['source'],2);self.assertTrue(any(x[0]=='combat_damage' for x in b.steps));self.assertEqual(b.life,[20,20])
 def test_zero_migration_has_no_token_or_fake_identity(self):
  for p in (0,1):
   b=variant(m.MIGRATION,'zero',p);self.assertEqual(b.token_meta,{});self.assertFalse(any(x[0]=='bind_permanent_copy' for x in b.steps));self.assertEqual(b.objects['source']['zone'],'graveyard')
 def test_actual_land_response_changes_native_token_quantity_not_printed_cost(self):
  b=variant(m.MIGRATION,'land_response');self.assertEqual(len(b.token_meta),4);self.assertEqual(b.domain(0),4);self.assertEqual(b.wallet[0],m.ZERO);self.assertEqual(b.cost('source'),[3,0,1,0,0,1])
 def test_human_discard_chooser_belongs_to_actual_target_seat(self):
  for p,mode,target,count in ((1,'five',0,5),(0,'own_target',0,5),(1,'short_hand',0,2)):
   b=variant(m.VOICES,mode,p);choices=[x for x in b.steps if x[0]=='choose_zone_card'];self.assertEqual(len(choices),count);self.assertTrue(all(x[4]==target and x[5]==ROWS['Forest']['csvid'] for x in choices));self.assertEqual(sum(o['zone']=='graveyard' and o['name']=='Forest' for o in b.objects.values()),count)
 def test_automated_homogeneous_hand_keeps_all_legal_discard_identities_valid(self):
  b=variant(m.VOICES,'own_target',1);self.assertFalse(any(x[0]=='choose_zone_card' for x in b.steps));self.assertEqual(sum(o['zone']=='graveyard' and o['name']=='Forest' for o in b.objects.values()),5)
 def test_draco_zero_five_and_duplicates_reduce_source_cost_correctly(self):
  for mode,cost in (('zero',16),('five',6),('duplicate',14)):
   for p in (0,1):
    b=variant(m.DRACO,mode,p);self.assertEqual(b.cost('source'),[cost,0,0,0,0,0]);self.assertEqual(b.stats('source'),(9,9));self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertEqual(b.wallet[p],m.ZERO)
 def test_human_optional_upkeep_decline_has_no_forced_mana_choices(self):
  b=variant(m.DRACO,'decline');self.assertEqual([x[5] for x in b.steps if x[0]=='choose_dialog'],[1]);self.assertFalse(any(x[0]=='choose_mana_source' for x in b.steps));self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.domain(0),1);self.assertTrue(all(b.tapped[f'land0_{i}']==0 for i in range(9)))
 def test_unfunded_upkeep_has_no_actual_mana_source_or_optional_choice(self):
  for p in (0,1):
   b=variant(m.DRACO,'unpaid',p);self.assertEqual(b.domain(p),0);self.assertFalse(any('Land' in ORACLE[o['name']]['type_line'] and o['zone']=='battlefield' for o in b.objects.values()));self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertFalse(any(x[0].startswith('choose_') for x in b.steps))
 def test_human_zero_fee_upkeep_keeps_source_with_no_mana_prefund(self):
  b=variant(m.DRACO,'zero_upkeep');self.assertEqual(b.domain(0),5);self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertEqual([x[5] for x in b.steps if x[0]=='choose_dialog'],[0]);self.assertFalse(any(x[0]=='choose_mana_source' for x in b.steps));self.assertEqual(b.wallet[0],m.ZERO)
 def test_geoscope_zero_output_keeps_real_tap_and_no_color_prompt(self):
  for mode in ('zero','opposing_only'):
   b=variant(m.GEOSCOPE,mode);self.assertEqual(b.domain(0),0);self.assertEqual(b.tapped['source'],1);self.assertEqual(b.wallet[0],m.ZERO);self.assertFalse(any(x[0]=='choose_color' for x in b.steps));self.assertEqual([x[5] for x in b.steps if x[0]=='activate'],[1])
 def test_geoscope_five_colored_units_and_real_repeat_after_receipt(self):
  b=variant(m.GEOSCOPE,'five');self.assertEqual(b.wallet[0],[0,1,1,1,1,1]);self.assertEqual([x[5] for x in b.steps if x[0]=='choose_color'],[1,2,3,4,5]);b=variant(m.GEOSCOPE,'repeat');self.assertEqual([x[5] for x in b.steps if x[0]=='activate'],[1,1]);self.assertEqual(b.wallet[0],[0,1,1,1,0,0]);self.assertEqual(sum(x[0]=='untap_step' for x in b.steps),2)
 def test_no_unoffered_actor1_mana_vector_or_optional_upkeep_is_enrolled(self):
  self.assertEqual(m.MODES[m.GEOSCOPE][1],('entry_tapped','countered','short'));self.assertTrue(set(m.MODES[m.DRACO][1]).isdisjoint({'pay_upkeep','decline','zero_upkeep','replay'}))
 def test_borders_zero_damage_and_five_net_gain_are_independent(self):
  b=variant(m.BORDERS,'zero');self.assertEqual(b.life,[17,17]);b=variant(m.BORDERS,'five');self.assertEqual(b.life,[22,17]);self.assertEqual(b.domain(0),5);self.assertEqual(b.domain(1),0)
 def test_borders_repeat_real_each_seat_upkeeps_then_source_departure(self):
  b=variant(m.BORDERS,'repeat');self.assertEqual([x[4] for x in b.steps if x[0]=='upkeep_step'],[1,0,1,0]);self.assertEqual(b.life,[16,18]);b=variant(m.BORDERS,'source_removed');self.assertEqual(b.life,[20,20]);self.assertEqual(b.objects['source']['zone'],'graveyard')
 def test_countered_and_short_have_no_resolution_only_inputs(self):
  for c in m._PILOT_IDS:
   for p in (0,1):
    for mode in ('countered','short'):
     b=variant(c,mode,p);self.assertFalse(any(x[0] in ('choose_color','choose_zone_card','choose_mana_source','choose_dialog') for x in b.steps));self.assertEqual(b.objects['source']['zone'],'graveyard' if mode=='countered' else 'hand')
 def test_replay_includes_real_paid_tail_and_snapshot_roundtrip(self):
  for c in m._PILOT_IDS:
   b=variant(c,'replay');ops=[x[0] for x in b.steps];self.assertEqual(sum(x[0]=='cast' and x[1]=='source' for x in b.steps),2);self.assertTrue(all(x in ops for x in ('capture','record_state','ai_roundtrip','restore','assert_recorded_state')))
 def test_all_variants_deterministic_legal_ordinary_casts_and_no_injected_history(self):
  for c in m._PILOT_IDS:
   for v in m.variants({'csvid':c}):
    mode,p=v.rsplit('_',1);a=variant(c,mode,int(p));b=variant(c,mode,int(p));self.assertEqual((a.setup,a.steps),(b.setup,b.steps));self.assertFalse(any(x[0] in ('set_counter','set_life','set_poison','set_energy','bind_internal_effect') for x in a.steps));turn=int(p)
    captured_turn=None
    for x in a.steps:
     if x[0]=='capture':captured_turn=turn
     if x[0]=='restore':turn=captured_turn
     if x[0]=='turn':turn=x[4]
     if x[0]=='advance_turn':turn=1-turn
     if x[0]=='cast' and x[5]==1 and any(t in ORACLE[a.objects[x[1]]['name']]['type_line'] for t in ('Sorcery','Creature','Enchantment','Artifact')):self.assertEqual(a.owners[x[1]],turn)

class FollowerGuards(unittest.TestCase):
 def test_only_two_exact_frozen_followers_added(self):
  self.assertEqual(set(m.MODES)-m._PILOT_IDS,{5313,10211});self.assertEqual(set(m.FOLLOWER_MODES),{5313,10211})
 def test_full_printed_trample_and_discount_not_erased(self):
  for word in ('Trample','{1}'):
   o=deepcopy(ORACLE['Stratadon']);o['oracle_text']=o['oracle_text'].replace(word,'')
   with self.assertRaises(ValueError):m.classify(o,m.STRATADON)
 def test_stratadon_actual_full_cost_scales_per_type_not_land_count(self):
  for p in (0,1):
   for mode,cost in (('zero',10),('five',5),('duplicate',9),('dual',7),('opposing_only',10)):
    b=variant(m.STRATADON,mode,p);self.assertEqual(b.cost('source'),[cost,0,0,0,0,0]);self.assertEqual(b.wallet[p],m.ZERO);self.assertEqual(b.stats('source'),(5,5))
 def test_actual_trample_packet_has_one_blocker_no_guessed_assignment_choice(self):
  for p in (0,1):
   b=variant(m.STRATADON,'trample',p);self.assertEqual(b.life[1-p],16);self.assertEqual(b.objects['blocker']['zone'],'graveyard');self.assertEqual(b.damage['source'],1);self.assertFalse(any(x[0].startswith('choose_') for x in b.steps));self.assertTrue(any(x[0]=='combat_damage' for x in b.steps))
 def test_indestructible_blocker_keeps_correct_one_damage_not_five_plus_spill(self):
  b=variant(m.STRATADON,'indestructible_blocker');self.assertEqual(b.objects['blocker']['zone'],'battlefield');self.assertEqual(b.damage['blocker'],1);self.assertEqual(b.damage['source'],0);self.assertEqual(b.life,[20,16]);self.assertEqual(b.stats('blocker'),(0,1))
 def test_real_green_saprolings_block_normally_and_dead_token_ceases(self):
  for p in (0,1):
   b=variant(m.SPORE,'ground',p);self.assertEqual(len(b.token_meta),3);self.assertEqual(b.objects['sap0']['zone'],'ceased');self.assertEqual(sum(o['name']=='Saproling' and o['zone']=='battlefield' for o in b.objects.values()),2);self.assertEqual(sum(o['name']=='Saproling' and o['zone']=='graveyard' for o in b.objects.values()),0);self.assertEqual(b.damage['blocker'],1);self.assertEqual(b.life,[20,20]);self.assertEqual([x[5] for x in b.steps if x[0]=='block'],[1]);self.assertTrue(all(v['color']==8 and v['power']==v['toughness']==1 for v in b.token_meta.values()))
 def test_spore_zero_and_real_land_response_count_only_current_domain(self):
  b=variant(m.SPORE,'zero');self.assertEqual(b.token_meta,{});b=variant(m.SPORE,'land_response');self.assertEqual(len(b.token_meta),4);self.assertEqual(b.domain(0),4);self.assertEqual(b.objects['land0_2']['zone'],'hand');self.assertEqual(b.wallet[0],m.ZERO)
 def test_followers_countered_short_and_replay_preserve_real_paid_outcomes(self):
  for c in m.FOLLOWER_MODES:
   for p in (0,1):
    for mode in ('countered','short'):
     b=variant(c,mode,p);self.assertEqual(b.objects['source']['zone'],'graveyard' if mode=='countered' else 'hand');self.assertEqual(b.token_meta,{});self.assertFalse(any(x[0] in ('choose_dialog','choose_color','choose_zone_card') for x in b.steps))
   b=variant(c,'replay');self.assertEqual(sum(x[0]=='cast' and x[1]=='source' for x in b.steps),2);self.assertTrue(any(x[0]=='restore' for x in b.steps))
 def test_all_follower_bodies_deterministic_and_no_fabricated_tokens(self):
  for c in m.FOLLOWER_MODES:
   for v in m.variants({'csvid':c}):
    mode,p=v.rsplit('_',1);a=variant(c,mode,int(p));b=variant(c,mode,int(p));self.assertEqual((a.setup,a.steps),(b.setup,b.steps));self.assertFalse(any(x[0] in ('set_life','set_counter','spawn','bind_internal_effect') for x in a.steps))
