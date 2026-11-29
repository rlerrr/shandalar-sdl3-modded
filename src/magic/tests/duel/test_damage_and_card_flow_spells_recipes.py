"""Self-contained ordinary discovery guards for independent card/damage effects."""
from pathlib import Path
from copy import deepcopy
import json,sys,unittest
STAGE=Path(__file__).resolve().parent;ROOT=next(p for p in STAGE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(STAGE),str(ROOT/'src/magic/tests/duel')]
import damage_and_card_flow_spells_recipes as m
ROWS=ORACLE=None
def setUpModule():
 global ROWS,ORACLE
 from generate_cases import registry
 ROWS={r['name']:r for r in registry() if r['kind']!='internal'};ORACLE=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];m.validate_witnesses(ORACLE,ROWS)
def board(c,mode='replay',actor=0):
 n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==c);return m.Board(c,n,mode,actor,ROWS,ORACLE)
def names(b,z,p):return [o['name'] for o in b.objects.values() if o['zone']==z and o['player']==p]
class Guards(unittest.TestCase):
 def test_exact_five_complete_normal_sources(self):
  self.assertEqual(m._PILOT_IDS,{1552,5421,7936,13122,14325});self.assertEqual(set(m.MODES),m._PILOT_IDS|{9151,14533});self.assertEqual(len(m.profiles()['sources']),7)
  for n,p in m.profiles()['sources'].items():self.assertEqual(p,dict(oracle=ORACLE[n],registry=ROWS[n]));self.assertEqual(p['oracle']['layout'],'normal')
 def test_discard_mana_value_clause_mutation_rejected(self):
  o=deepcopy(ORACLE['Blast of Genius']);o['oracle_text']=o['oracle_text'].replace('mana value','power')
  with self.assertRaises(ValueError):m.classify(o,m.BLAST)
 def test_blue_spent_rider_cannot_be_erased(self):
  o=deepcopy(ORACLE['Ribbons of Night']);o['oracle_text']=o['oracle_text'].split(' If ')[0]
  with self.assertRaises(ValueError):m.classify(o,m.RIBBONS)
 def test_typed_witness_registry_and_printed_stats_guarded(self):
  self.assertEqual((ORACLE['Armored Cancrix']['power'],ORACLE['Armored Cancrix']['toughness']),('2','5'))
  for n in ('Armored Cancrix','Jace Beleren'):
   r=deepcopy(ROWS);r[n]['csvid']=-1
   with self.assertRaises(ValueError):m.validate_witnesses(ORACLE,r)
 def test_source_swap_and_duplicate_variant_rejected(self):
  with self.assertRaises(ValueError):m.classify(ORACLE['Master the Way'],m.BLAST)
  o=ORACLE['Electrolyze'];s=m.classify(o,m.ELECTRO);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=o['oracle_text'],variants=['split_0']*2)
  with self.assertRaises(ValueError):m.spec(d,o)
 def test_both_seeded_pools_explicitly_cleared(self):
  b=board(m.ELECTRO,'split');b.run();self.assertTrue(all(('set_mana','','','',p,0,0,0,c) in b.steps[:16] for p in (0,1) for c in range(6)))
 def test_two_actual_player_picks_encode_two_to_one_no_numeric_dialog(self):
  b=board(m.ELECTRO,'player',1);b.run();self.assertEqual([(x[4],x[5]) for x in b.steps if x[0]=='choose_player'],[(1,0),(1,0)]);self.assertEqual(b.life,[18,20]);self.assertEqual(names(b,'hand',1),['Forest']);self.assertFalse(any(x[0] in ('choose_dialog','choose_x') for x in b.steps))
 def test_split_keeps_each_allocated_point_and_draw1(self):
  b=board(m.ELECTRO,'split');b.run();self.assertEqual(b.damage['victim'],1);self.assertEqual(b.life,[20,19]);self.assertEqual(names(b,'hand',0),['Forest']);self.assertEqual(b.objects['victim']['zone'],'battlefield')
 def test_partial_target_loss_never_reassigns_damage(self):
  b=board(m.ELECTRO,'lost_first');b.run();self.assertEqual(b.objects['first']['zone'],'hand');self.assertEqual(b.damage['second'],1);self.assertEqual(names(b,'hand',0),['Forest']);self.assertIn('Boomerang',names(b,'graveyard',0));self.assertTrue(any(x[0]=='cast_response' for x in b.steps))
 def test_all_targets_lost_suppresses_both_damage_and_draw(self):
  b=board(m.ELECTRO,'lost_all');b.run();self.assertEqual(names(b,'hand',0),[]);self.assertEqual(names(b,'hand',1),['Armored Cancrix','Grizzly Bears']);self.assertEqual(b.damage,{});self.assertEqual(b.life,[20,20]);self.assertEqual(len(b.library[0]),4)
 def test_dead_creature_ref_is_not_dereferenced_after_lethal(self):
  b=board(m.ELECTRO,'own_target');b.run();self.assertEqual(b.objects['victim']['zone'],'graveyard');self.assertFalse(any(x[0] in ('assert_card','require_card') and x[1]=='victim' for x in b.steps));self.assertEqual(names(b,'hand',0),['Forest'])
 def test_paid_planeswalker_entry_and_real_owner_turns_precede_source(self):
  b=board(m.ELECTRO,'planeswalker');b.run();self.assertEqual([x[1] for x in b.steps if x[0]=='cast'],['walker','source']);self.assertGreaterEqual(sum(x[0]=='advance_turn' for x in b.steps),2);self.assertEqual(b.loyalty['walker'],1);self.assertTrue(any(x[0]=='assert_counter' and x[1]=='walker' and x[3]=='loyalty' and x[5]==3 for x in b.steps));self.assertEqual(b.objects['walker']['zone'],'battlefield')
 def test_four_damage_kills_real_three_loyalty_planeswalker_without_stale_read(self):
  b=board(m.BOLT,'planeswalker');b.run();self.assertEqual(b.objects['walker']['zone'],'graveyard');self.assertEqual(b.loyalty['walker'],-1);self.assertEqual([x[5] for x in b.steps if x[0]=='assert_counter' and x[1]=='walker'],[3])
 def test_prophetic_exact_original_four_then_selected_hand_bottom_and_suffix(self):
  b=board(m.BOLT,'player');b.run();self.assertEqual(names(b,'hand',0),['Grizzly Bears']);self.assertEqual([b.objects[r]['name'] for r in b.library[0]],['Spellbook','Fervor','Island','Shock','Forest']);self.assertEqual([x[5] for x in b.steps if x[0]=='choose_zone_card'],[106,126,1147]);self.assertEqual(b.life,[20,16]);self.assertEqual(b.shuffles,[0,0])
 def test_prophetic_short_and_empty_do_not_draw_or_add_spare_choices(self):
  b=board(m.BOLT,'short_library');b.run();self.assertEqual([x[5] for x in b.steps if x[0]=='choose_zone_card'],[106]);self.assertEqual(names(b,'hand',0),['Grizzly Bears']);b=board(m.BOLT,'empty');b.run();self.assertFalse(any(x[0]=='choose_zone_card' for x in b.steps));self.assertEqual(b.life,[20,16])
 def test_blue_fee_exact_total_and_human_menu_precedes_target(self):
  b=board(m.RIBBONS,'blue');b.run();choices=[x for x in b.steps if x[0].startswith('choose_')];self.assertEqual(choices[0],('choose_dialog','','','',0,1,0,0,0));self.assertEqual(choices[1][0],'choose_target');self.assertTrue(all(('set_mana','','','',0,v,0,0,c) in b.steps for c,v in enumerate([3,1,1,0,0,0])));self.assertEqual(b.wallet[0],m.ZERO);self.assertEqual(b.life,[24,20]);self.assertEqual(names(b,'hand',0),['Forest'])
 def test_actor1_blue_payment_is_not_forced_AI_menu(self):
  b=board(m.RIBBONS,'blue',1);b.run();self.assertFalse(any(x[0]=='choose_dialog' for x in b.steps));self.assertEqual(b.life,[20,24]);self.assertEqual(names(b,'hand',1),['Forest'])
 def test_opposing_blue_does_not_grant_draw(self):
  b=board(m.RIBBONS,'opponent_blue');b.run();self.assertEqual(names(b,'hand',0),[]);self.assertEqual(b.wallet[1],[0,0,1,0,0,0]);self.assertEqual(b.life,[24,20]);self.assertFalse(any(x[0]=='choose_dialog' for x in b.steps))
 def test_ribbons_no_creature_uses_actual_admission_without_target_intent(self):
  b=board(m.RIBBONS,'no_creature');b.run();self.assertEqual([x[5] for x in b.steps if x[0]=='cast'],[0]);self.assertFalse(any(x[0].startswith('choose_') or x[0]=='resolve' for x in b.steps));self.assertEqual(b.objects['source']['zone'],'hand')
 def test_blast_old_hand_discard_is_real_MV3_not_drawn_card_MV4(self):
  b=board(m.BLAST,'old_hand');b.run();self.assertEqual(names(b,'hand',0),['Forest','Hill Giant','Island']);self.assertEqual(b.objects['old']['zone'],'graveyard');self.assertEqual(b.life,[20,17]);self.assertEqual([x[5] for x in b.steps if x[0]=='choose_zone_card'],[ROWS['Divination']['csvid']])
 def test_blast_zero_mana_value_deals_zero(self):
  b=board(m.BLAST,'zero');b.run();self.assertEqual(names(b,'hand',0),['Hill Giant','Island']);self.assertEqual(b.life,[20,20]);self.assertIn('Forest',names(b,'graveyard',0))
 def test_master_counts_logical_hand_after_draw_and_Source_left(self):
  b=board(m.MASTER,'player');b.run();self.assertEqual(b.life,[20,19]);self.assertEqual(names(b,'hand',0),['Forest']);b=board(m.MASTER,'large_hand');b.run();self.assertEqual(b.life,[20,17]);self.assertEqual(len(names(b,'hand',0)),3)
 def test_master_actual_paid_response_changes_hand_before_draw_and_damage(self):
  b=board(m.MASTER,'response_hand_change');b.run();self.assertEqual(names(b,'hand',0),['Spellbook','Forest']);self.assertEqual(b.life,[20,18]);self.assertEqual(b.buffs['helper'],(3,3));self.assertEqual(b.stats('helper'),(5,8));self.assertEqual([x[1] for x in b.steps if x[0]=='cast_response'],['growth']);self.assertEqual(b.wallet[0],m.ZERO)
 def test_single_target_lost_never_queues_draw_discard_or_library_choice(self):
  for c in (m.BOLT,m.RIBBONS,m.BLAST,m.MASTER):
   b=board(c,'lost_target');b.run();self.assertEqual(b.objects['victim']['zone'],'hand');self.assertFalse(any(x[0]=='choose_zone_card' for x in b.steps));self.assertEqual(b.life,[20,20]);self.assertEqual(names(b,'hand',0),[])
 def test_offturn_instants_have_actual_handoff_no_generic_sorcery_negative(self):
  for c in (m.ELECTRO,m.BOLT):
   b=board(c,'offturn');b.run();self.assertEqual(b.current,1);self.assertTrue(any(x[0]=='advance_turn' for x in b.steps))
  for c in (m.RIBBONS,m.BLAST,m.MASTER):self.assertNotIn('offturn_0',m.variants({'csvid':c}))
 def test_countered_has_no_resolution_only_card_choices(self):
  for c in m.MODES:
   for p in (0,1):
    b=board(c,'countered',p);b.run();self.assertFalse(any(x[0]=='choose_zone_card' for x in b.steps));self.assertEqual(b.objects['source']['zone'],'graveyard')
 def test_short_never_leaves_queued_decisions(self):
  for c in m.MODES:
   for p in (0,1):
    b=board(c,'short',p);b.run();self.assertEqual([x[5] for x in b.steps if x[0]=='cast'],[0]);self.assertFalse(any(x[0].startswith('choose_') for x in b.steps))
 def test_replay_has_paid_real_tail_and_roundtrip(self):
  b=board(m.BLAST);b.run();ops=[x[0] for x in b.steps];self.assertEqual(ops.count('cast'),2);self.assertTrue(all(x in ops for x in ('capture','restore','record_state','ai_roundtrip','assert_recorded_state')))
 def test_all_bodies_deterministic_with_no_speculative_carrier_or_synthetic_state(self):
  for c in m.MODES:
   for v in m.variants({'csvid':c}):
    mode,p=v.rsplit('_',1);a=board(c,mode,int(p));a.run();b=board(c,mode,int(p));b.run();self.assertEqual((a.setup,a.steps),(b.setup,b.steps));self.assertFalse(any(x[0] in ('set_life','set_counter','bind_internal_effect') for x in a.steps));self.assertFalse(any(o['name']=='Shock' and o['zone']=='hand' for o in a.objects.values()));self.assertFalse(any(x[0]=='cleanup' for x in a.steps))

 def test_ire_source_kindred_does_not_qualify_own_BF_Giant(self):
  b=board(m.IRE,'player');b.run();self.assertEqual(names(b,'hand',0),[]);self.assertEqual(b.life,[20,16]);self.assertIn('Giant',ORACLE["Giant's Ire"]['type_line']);self.assertIn('Sorcery',ORACLE["Giant's Ire"]['type_line'])
 def test_ire_real_own_vs_opposing_Giant_draw_scope(self):
  a=board(m.IRE,'giant',1);a.run();b=board(m.IRE,'enemy_giant',1);b.run();self.assertEqual(names(a,'hand',1),['Forest']);self.assertEqual(names(b,'hand',1),[]);self.assertEqual(a.life,b.life);self.assertEqual(a.objects['giant']['player'],1);self.assertEqual(b.objects['giant']['player'],0)
 def test_ire_real_paid_response_removes_draw_qualifier_before_resolution(self):
  b=board(m.IRE,'lost_giant');b.run();self.assertEqual(names(b,'hand',0),['Hill Giant']);self.assertEqual(b.life,[20,16]);self.assertTrue(any(x[0]=='cast_response' and x[1]=='answer' for x in b.steps));self.assertIn('Boomerang',names(b,'graveyard',0));self.assertEqual(b.wallet[0],m.ZERO)
 def test_ire_planeswalker4_uses_real_three_loyalty_entry(self):
  b=board(m.IRE,'planeswalker',1);b.run();self.assertEqual([x[1] for x in b.steps if x[0]=='cast'],['walker','source']);self.assertEqual(b.objects['walker']['zone'],'graveyard');self.assertEqual(b.loyalty['walker'],-1);self.assertEqual(names(b,'hand',1),[])
 def test_cunning_two_distinct_typed_target_slots(self):
  b=board(m.CUNNING,'player');b.run();self.assertEqual(b.targets,['victim','player']);self.assertEqual(b.damage['victim'],2);self.assertEqual(b.life,[20,18]);self.assertEqual(names(b,'hand',0),['Forest']);self.assertEqual([(x[0],x[1]) for x in b.steps if x[0].startswith('choose_')],[('choose_target','victim'),('choose_player','')])
 def test_cunning_own_creature_is_legal_but_second_slot_is_player_or_PW(self):
  b=board(m.CUNNING,'own_creature',1);b.run();self.assertEqual(b.objects['victim']['player'],1);self.assertEqual(b.damage['victim'],2);self.assertEqual(b.life,[18,20]);self.assertEqual(names(b,'hand',1),['Forest'])
 def test_cunning_two_to_real_planeswalker_leaves_one_loyalty(self):
  b=board(m.CUNNING,'planeswalker');b.run();self.assertEqual(b.targets,['victim','walker']);self.assertEqual(b.loyalty['walker'],1);self.assertEqual(b.objects['walker']['zone'],'battlefield');self.assertEqual(b.damage['victim'],2);self.assertEqual(b.life,[20,20]);self.assertEqual(names(b,'hand',0),['Forest'])
 def test_cunning_partial_target_losses_keep_other2_and_draw1(self):
  a=board(m.CUNNING,'lost_creature');a.run();b=board(m.CUNNING,'lost_walker');b.run();self.assertEqual(a.objects['victim']['zone'],'hand');self.assertEqual(a.life,[20,18]);self.assertEqual(b.objects['walker']['zone'],'hand');self.assertEqual(b.damage['victim'],2);self.assertEqual(b.life,[20,20]);self.assertEqual(names(a,'hand',0),['Forest']);self.assertEqual(names(b,'hand',0),['Forest'])
 def test_cunning_all_targets_lost_are_real_two_paid_nested_responses(self):
  b=board(m.CUNNING,'lost_all');b.run();self.assertEqual([x[1] for x in b.steps if x[0]=='cast_response'],['answer','answer2']);self.assertTrue(any(x[0]=='assert_stack' and x[5]==3 for x in b.steps));self.assertEqual(b.objects['victim']['zone'],'hand');self.assertEqual(b.objects['walker']['zone'],'hand');self.assertEqual(names(b,'hand',0),[]);self.assertEqual(b.life,[20,20]);self.assertEqual(b.damage,{});self.assertEqual(b.wallet[0],m.ZERO)
 def test_cunning_missing_creature_is_clean_actual_cast_rejection(self):
  b=board(m.CUNNING,'no_creature',1);b.run();self.assertEqual([x[5] for x in b.steps if x[0]=='cast'],[0]);self.assertFalse(any(x[0].startswith('choose_') for x in b.steps));self.assertEqual(b.objects['source']['zone'],'hand')
 def test_follower_no_shock_carrier_and_genuine_instant_offturn(self):
  b=board(m.CUNNING,'offturn');b.run();self.assertEqual(b.current,1);self.assertTrue(any(x[0]=='advance_turn' for x in b.steps));self.assertNotIn('offturn_0',m.variants({'csvid':m.IRE}));self.assertFalse(any(o['name']=='Shock' for o in b.objects.values()))
