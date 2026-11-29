"""Self-contained discovery guards; no author sibling paths or injected globals."""
from pathlib import Path
from copy import deepcopy
import json,sys,unittest
S=Path(__file__).resolve().parent;R=next(p for p in S.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(S),str(R/'src/magic/tests/duel')]
import changeling_type_layer_riders_recipes as m
ROWS=ORACLE=None
def setUpModule():
 global ROWS,ORACLE
 from generate_cases import registry
 ROWS={r['name']:r for r in registry() if r['kind']!='internal'};ORACLE=json.loads((R/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];m.validate_witnesses(ORACLE,ROWS)
def board(c):
 n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==c);b=m.Board(c,n,(m.CONTROLS[c] if c in m.CONTROLS else m.FOLLOWER_CONTROLS[c])[:-2],0,ROWS,ORACLE);b.run();return b
class ChangelingGuards(unittest.TestCase):
 def test_only_eight_released_normal_complete_sources(self):
  self.assertEqual(set(m.MODES),{9059,9074,9103,9218,9313,9334,9387,9390,9115,9256,9294,9335,9458});self.assertEqual(len(m.profiles()['sources']),13)
  for n,p in m.profiles()['sources'].items():self.assertEqual(p,dict(oracle=ORACLE[n],registry=ROWS[n]));self.assertEqual(p['oracle']['layout'],'normal')
 def test_intrinsic_changeling_clause_cannot_be_omitted(self):
  o=deepcopy(ORACLE['Amoeboid Changeling']);o['oracle_text']='\n'.join(o['oracle_text'].splitlines()[1:])
  with self.assertRaises(ValueError):m.classify(o,m.AMOEBOID)
 def test_base_four_four_not_additive_pump(self):
  o=deepcopy(ORACLE['Wings of Velis Vel']);o['oracle_text']=o['oracle_text'].replace('base power and toughness 4/4','+4/+4')
  with self.assertRaises(ValueError):m.classify(o,m.WINGS)
 def test_target_controller_token_rider_not_changed_to_caster(self):
  o=deepcopy(ORACLE['Crib Swap']);o['oracle_text']=o['oracle_text'].replace('Its controller','You')
  with self.assertRaises(ValueError):m.classify(o,m.CRIB)
 def test_protection_and_power_based_clause_guarded(self):
  for word in ('Protection from black','where X is its power'):
   o=deepcopy(ORACLE['Chameleon Colossus']);o['oracle_text']=o['oracle_text'].replace(word,'')
   with self.assertRaises(ValueError):m.classify(o,m.COLOSSUS)
 def test_text_tap_cost_is_not_replaced_by_tap_symbol(self):
  o=deepcopy(ORACLE['Mothdust Changeling']);o['oracle_text']=o['oracle_text'].replace('Tap an untapped creature you control','{T}')
  with self.assertRaises(ValueError):m.classify(o,m.MOTHDUST)
 def test_witness_identity_and_printed_stat_mutation_rejected(self):
  for name in ('Wirewood Guardian','Arcbound Worker','Armored Cancrix','Shapeshifter Token'):
   rows=deepcopy(ROWS);rows[name]['csvid']=-1
   with self.assertRaises(ValueError):m.validate_witnesses(ORACLE,rows)
 def test_duplicate_or_unknown_variant_and_source_swap_rejected(self):
  with self.assertRaises(ValueError):m.classify(ORACLE['Crib Swap'],m.WINGS)
  o=ORACLE['Crib Swap'];d=dict(family=m.FAMILY,version=2,params=m.classify(o,m.CRIB),oracle_text=o['oracle_text'],variants=['foreign_token_0']*2)
  with self.assertRaises(ValueError):m.spec(d,o)
 def test_default_mana_pools_cleared(self):
  b=board(m.CRIB);self.assertTrue(all(('set_mana','','','',p,0,0,0,c) in b.steps[:16] for p in (0,1) for c in range(6)))
 def test_amoeboid_actual_target_precedes_actual_dialog_and_tap(self):
  b=board(m.AMOEBOID);choices=[x for x in b.steps if x[0].startswith('choose_')];self.assertEqual([(x[0],x[1],x[5]) for x in choices],[('choose_target','ally',0),('choose_dialog','',0)]);self.assertEqual(b.tapped['source'],1);self.assertGreaterEqual(sum(x[0]=='advance_turn' for x in b.steps),3);self.assertEqual(b.stats('ally'),(6,6));self.assertEqual(b.types('ally'),{'Elf'});self.assertEqual(b.types('source'),set(m.TYPE_SAMPLE))
 def test_all_type_effect_has_real_named_before_after_expiry_observations(self):
  b=board(m.AMOEBOID);r=ROWS['Wirewood Guardian']['csvid'];checks=[x[5] for x in b.steps if x[0]=='assert_matching_permanents' and x[7]==r and x[3]=='subtype_Dragon'];self.assertEqual(checks,[0,1,0]);self.assertTrue(all(x[0]!='can_target_creature' for x in b.steps))
 def test_power_pump_pays_real_two_green_and_adds_current_power(self):
  b=board(m.COLOSSUS);self.assertEqual(b.stats('source'),(4,4));checks=[x[5] for x in b.steps if x[0]=='assert_card' and x[1]=='source' and x[3]=='power'];self.assertEqual(checks,[4,8,4]);self.assertIn(('set_mana','','','',0,2,0,0,3),b.steps);self.assertEqual(b.wallet[0],m.ZERO)
 def test_crib_actual_foreign_exile_and_real_token_controller(self):
  b=board(m.CRIB);self.assertEqual(b.objects['blocker']['zone'],'exile');self.assertEqual(b.objects['blocker']['player'],1);self.assertEqual(b.objects['gift']['player'],1);self.assertEqual(b.stats('gift'),(1,1));self.assertEqual(b.token_meta['gift']['color'],0);self.assertEqual(b.types('gift'),set(m.TYPE_SAMPLE));self.assertFalse(any(r=='gift' for r,p,z,c,f in b.setup));self.assertEqual([x[1] for x in b.steps if x[0]=='cast'],['source'])
 def test_nameless_survives_plus_three_minus_three_then_restores_elf(self):
  b=board(m.NAMELESS);self.assertEqual(b.objects['ally']['zone'],'battlefield');self.assertEqual(b.stats('ally'),(6,6));self.assertEqual([x[5] for x in b.steps if x[0]=='assert_card' and x[1]=='ally' and x[3]=='power'],[6,9,6]);self.assertEqual([x[5] for x in b.steps if x[0]=='assert_card' and x[1]=='ally' and x[3]=='toughness'],[6,3,6]);self.assertEqual([x[5] for x in b.steps if x[0]=='assert_matching_permanents' and x[7]==ROWS['Wirewood Guardian']['csvid'] and x[3]=='subtype_Elf'],[1,0,1])
 def test_wings_real_modular_counter_remains_additional_to_base_four(self):
  b=board(m.WINGS);self.assertEqual([x[1] for x in b.steps if x[0]=='cast'],['worker','source']);self.assertEqual(b.plus['worker'],1);self.assertEqual([x[5] for x in b.steps if x[0]=='assert_card' and x[1]=='worker' and x[3]=='power'],[1,5,5,1]);self.assertEqual(b.stats('worker'),(1,1));self.assertEqual(b.life,[20,15]);self.assertEqual([x[5] for x in b.steps if x[0]=='block'],[0]);self.assertEqual(b.types('worker'),{'Construct'})
 def test_mothdust_fresh_donor_taps_but_source_can_really_attack_with_flying(self):
  b=board(m.MOTHDUST);self.assertEqual([x[1] for x in b.steps if x[0]=='cast'],['source','donor']);self.assertEqual([x[1] for x in b.steps if x[0]=='choose_target'],['donor']);self.assertTrue(any(x[0]=='assert_card' and x[1]=='donor' and x[3]=='sick' and x[5]==1 for x in b.steps));self.assertEqual(b.tapped['donor'],1);self.assertEqual(b.life,[20,19]);self.assertEqual([x[5] for x in b.steps if x[0]=='block'],[0])
 def test_deathtouch_is_real_high_toughness_creature_death_not_keyword_probe(self):
  b=board(m.MOONGLOVE);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['blocker']['zone'],'graveyard');self.assertEqual(b.life,[20,20]);self.assertIn(('set_mana','','','',0,1,0,0,1),b.steps);self.assertTrue(any(x[0]=='combat_damage' for x in b.steps));self.assertTrue(any(x[0]=='end_combat' for x in b.steps))
 def test_blades_two_distinct_real_targets_no_unneeded_done(self):
  b=board(m.BLADES);self.assertEqual([x[1] for x in b.steps if x[0]=='choose_target'],['ally','blocker']);self.assertFalse(any(x[0]=='choose_done_target' for x in b.steps));self.assertEqual([x[5] for x in b.steps if x[0]=='assert_card' and x[1]=='ally' and x[3]=='power'],[6,8,6]);self.assertEqual([x[5] for x in b.steps if x[0]=='assert_card' and x[1]=='blocker' and x[3]=='power'],[2,4,2]);self.assertEqual(b.type_effects,{})
 def test_no_injected_state_or_unsupported_general_zone_probe(self):
  for c in m.PILOT_IDS:
   a=board(c);b=board(c);self.assertEqual((a.setup,a.steps),(b.setup,b.steps));self.assertFalse(any(x[0] in ('set_counter','set_life','set_poison','set_energy','bind_internal_effect','can_target_creature') for x in a.steps));self.assertFalse(any(x[0]=='choose_dialog' and x[4]==1 for x in a.steps))
 def test_every_successful_ordinary_cast_has_actual_own_active_turn(self):
  for c in m.PILOT_IDS:
   b=board(c);turn=0
   for x in b.steps:
    if x[0]=='turn':turn=x[4]
    if x[0]=='advance_turn':turn=1-turn
    if x[0]=='cast' and x[5]==1 and any(t in ORACLE[b.objects[x[1]]['name']]['type_line'] for t in ('Creature','Enchantment','Artifact','Sorcery')):self.assertEqual(turn,b.owners[x[1]])
 def test_complete_pilot_is_mirrored_and_follower_free(self):
  self.assertEqual(sum(len(v) for c,byseat in m.MODES.items() if c in m.PILOT_IDS for v in byseat.values()),130)
  for c,v in m.MODES.items():self.assertEqual(v[0],v[1]);self.assertIn('replay',v[0]);self.assertEqual(v[0],m.MATRIX[c] if c in m.PILOT_IDS else m.FOLLOWER_MODES[c])
 def test_all_new_paths_are_deterministic_and_real_ordinary_casts_legal_turn(self):
  for c in m.MODES:
   n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==c)
   for v in m.variants({'csvid':c}):
    mode,seat=v.rsplit('_',1);args=(c,n,mode,int(seat),ROWS,ORACLE);a=m.Board(*args);a.run();b=m.Board(*args);b.run();self.assertEqual((a.setup,a.steps),(b.setup,b.steps));turn=int(seat)
    for x in a.steps:
     if x[0]=='capture':captured_turn=turn
     if x[0]=='restore':turn=captured_turn
     if x[0]=='turn':turn=x[4]
     if x[0]=='advance_turn':turn=1-turn
     if x[0] in ('cast','cast_response') and x[5]==1 and any(t in ORACLE[a.objects[x[1]]['name']]['type_line'] for t in ('Creature','Enchantment','Artifact','Sorcery')):self.assertEqual(turn,a.owners[x[1]],(c,v,x))
 def test_changeling_loses_intrinsic_types_without_changing_color_card_type_or_pt(self):
  b=m.Board(m.NAMELESS,'Nameless Inversion','changeling_loss',0,ROWS,ORACLE);b.run();self.assertEqual(b.objects['ally']['name'],'Turtleshell Changeling');self.assertEqual(b.stats('ally'),(1,4));self.assertEqual(b.types('ally'),set(m.TYPE_SAMPLE));checks=[x[5] for x in b.steps if x[0]=='assert_matching_permanents' and x[7]==ROWS['Turtleshell Changeling']['csvid'] and x[3]=='subtype_Dragon'];self.assertEqual(checks,[1,0,1])
 def test_black_protection_has_completed_combat_positive_and_negative_contrasts(self):
  for mode,block,life in (('black_block',0,[20,16]),('black_damage',1,[20,20]),('nonblack_block',1,[20,20])):
   b=m.Board(m.COLOSSUS,'Chameleon Colossus',mode,0,ROWS,ORACLE);b.run();self.assertEqual([x[5] for x in b.steps if x[0]=='block'],[block]);self.assertEqual(b.life,life);self.assertTrue(any(x[0]=='end_combat' for x in b.steps))
 def test_replay_uses_capture_restore_real_input_tail_and_full_state_record(self):
  for c in m.MODES:
   n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==c);b=m.Board(c,n,'replay',0,ROWS,ORACLE);b.run();ops=[x[0] for x in b.steps];left=ops.index('capture')+1;middle=ops.index('record_state');right=ops.index('restore')+1;end=ops.index('assert_recorded_state');self.assertEqual(b.steps[left:middle],b.steps[right:end]);self.assertEqual(ops.count('ai_roundtrip'),1)
 def test_no_new_named_mode_intent_or_type_counter_or_keyword_mutation(self):
  for c in m.MODES:
   n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==c)
   for v in m.variants({'csvid':c}):
    mode,seat=v.rsplit('_',1);b=m.Board(c,n,mode,int(seat),ROWS,ORACLE);b.run();self.assertFalse(any(x[0] in ('set_counter','set_life','set_poison','set_energy','can_target_creature','bind_internal_effect','choose_mode') for x in b.steps))
 def test_lost_activation_target_uses_paid_seal_then_ordinary_pending_activation(self):
  for seat in (0,1):
   b=m.Board(m.AMOEBOID,'Amoeboid Changeling','lost_target',seat,ROWS,ORACLE);b.run();self.assertEqual([x[1] for x in b.steps if x[0]=='cast'],['source','answer']);self.assertEqual(b.objects['answer']['name'],'Seal of Removal');self.assertEqual([x[1] for x in b.steps if x[0]=='activate'],['source','answer']);self.assertFalse(any(x[0] in ('cast_response','activate_response') for x in b.steps));self.assertEqual(b.objects['answer']['zone'],'graveyard');self.assertEqual(b.objects['ally']['zone'],'hand');self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertEqual(b.tapped['source'],1);self.assertTrue(any(x[0]=='assert_stack' and x[5]==2 for x in b.steps))
 def test_own_crib_target_retains_seeded_actual_owner_in_exile(self):
  for seat in (0,1):
   b=m.Board(m.CRIB,'Crib Swap','own_token',seat,ROWS,ORACLE);b.run();self.assertEqual(b.owners['blocker'],seat);self.assertEqual(b.objects['blocker']['player'],seat);self.assertEqual(b.objects['blocker']['zone'],'exile');self.assertEqual(b.objects['gift']['player'],seat);self.assertEqual(b.stats('gift'),(1,1));self.assertTrue(any(x[0]=='assert_zone_multiplicity' and x[4]==seat and x[6]==4 and x[7]==ROWS['Armored Cancrix']['csvid'] and x[5]==1 for x in b.steps))
 def test_five_exact_followers_and_mirrored_whole_clause_catalog(self):
  self.assertEqual(set(m.FOLLOWER_MODES),{9115,9256,9294,9335,9458});self.assertEqual(sum(len(v)*2 for v in m.FOLLOWER_MODES.values()),86)
  for c in m.FOLLOWER_MODES:
   n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==c);self.assertEqual(m.classify(ORACLE[n],c)['whole_clauses'],ORACLE[n]['oracle_text'].splitlines())
 def test_turtle_switch_follows_asymmetric_real_aura_modifier_and_expires(self):
  b=m.Board(m.TURTLE,'Turtleshell Changeling','asymmetric_aura',0,ROWS,ORACLE);b.run();self.assertEqual([x[1] for x in b.steps if x[0]=='cast'],['source','aura']);self.assertEqual([x[5] for x in b.steps if x[0]=='assert_card' and x[1]=='source' and x[3]=='power'],[1,3,5,3]);self.assertEqual([x[5] for x in b.steps if x[0]=='assert_card' and x[1]=='source' and x[3]=='toughness'],[4,5,3,5]);self.assertEqual(b.objects['aura']['zone'],'battlefield');self.assertEqual(b.stats('source'),(3,5))
 def test_player_effect_uses_real_player_target_and_snapshot_scope(self):
  for c,n in ((m.EGO,'Ego Erasure'),(m.SHIELDS,'Shields of Velis Vel')):
   b=m.Board(c,n,'later_entry',0,ROWS,ORACLE);b.run();self.assertEqual([x[5] for x in b.steps if x[0]=='choose_player'],[0]);self.assertEqual([x[1] for x in b.steps if x[0]=='cast'],['source','later']);self.assertEqual(b.stats('later'),(1,2));self.assertNotIn('later',b.type_effects);self.assertEqual(b.objects['artifact']['name'],'Spellbook')
 def test_vigilance_is_real_untapped_ground_attack_without_inherited_flying(self):
  b=m.Board(m.SENTINEL,'Changeling Sentinel','vigilance_attack',0,ROWS,ORACLE);b.run();self.assertEqual(b.tapped['source'],0);self.assertEqual(b.life,[20,17]);g=m.Board(m.SENTINEL,'Changeling Sentinel','ground_block',0,ROWS,ORACLE);g.run();self.assertEqual([x[5] for x in g.steps if x[0]=='block'],[1]);self.assertEqual(g.objects['source']['zone'],'graveyard');self.assertEqual(g.damage['blocker'],3)
 def test_first_strike_prevents_return_damage_but_expiry_restores_simultaneous_damage(self):
  for mode in ('first_strike','ordinary_combat','expiry'):
   b=m.Board(m.WARSPIKE,'War-Spike Changeling',mode,0,ROWS,ORACLE);b.run();self.assertEqual(b.objects['blocker']['zone'],'graveyard');self.assertEqual(b.objects['source']['zone'],'battlefield' if mode=='first_strike' else 'graveyard');self.assertEqual(b.life,[20,20]);self.assertTrue(any(x[0]=='combat_damage' for x in b.steps))
