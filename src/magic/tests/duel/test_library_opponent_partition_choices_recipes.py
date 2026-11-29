"""Self-contained normal-discovery guards for actual opponent-role protocols."""
from pathlib import Path
from copy import deepcopy
import json,sys,unittest
STAGE=Path(__file__).resolve().parent;ROOT=next(p for p in STAGE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(STAGE),str(ROOT/'src/magic/tests/duel')]
import library_opponent_partition_choices_recipes as m
ROWS=ORACLE=None
def setUpModule():
 global ROWS,ORACLE
 from generate_cases import registry
 ROWS={r['name']:r for r in registry() if r['kind']!='internal'};ORACLE=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];m.validate_witnesses(ORACLE,ROWS)
def board(c,mode='replay',actor=0):
 n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==c);return m.Board(c,n,mode,actor,ROWS,ORACLE)
def names(b,zone,seat=None):return [o['name'] for o in b.objects.values() if o['zone']==zone and (seat is None or o['player']==seat)]
class Guards(unittest.TestCase):
 def test_six_exact_whole_normal_source_records(self):
  self.assertEqual(m._PILOT_IDS,{4996,5381,7700,13561,15803,16101});self.assertEqual(set(m.MODES),m._PILOT_IDS|{3051,16617});self.assertEqual(len(m.profiles()['sources']),8)
  for n,p in m.profiles()['sources'].items():self.assertEqual(p,dict(oracle=ORACLE[n],registry=ROWS[n]));self.assertEqual(p['oracle']['layout'],'normal')
 def test_changed_pile_role_text_rejected(self):
  o=deepcopy(ORACLE['Fact or Fiction']);o['oracle_text']=o['oracle_text'].replace('An opponent','You')
  with self.assertRaises(ValueError):m.classify(o,m.FACT)
 def test_X_plus_one_cannot_be_normalized_to_X(self):
  o=deepcopy(ORACLE['Epiphany at the Drownyard']);o['oracle_text']=o['oracle_text'].replace('X plus one','X')
  with self.assertRaises(ValueError):m.classify(o,m.EPIPHANY)
 def test_source_swap_and_duplicate_declarations_rejected(self):
  with self.assertRaises(ValueError):m.classify(ORACLE['Steam Augury'],m.FACT)
  o=ORACLE['Fact or Fiction'];s=m.classify(o,m.FACT);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=o['oracle_text'],variants=['balanced_1']*2)
  with self.assertRaises(ValueError):m.spec(d,o)
 def test_typed_and_protection_witness_mutation_rejected(self):
  for n in ('Darksteel Myr','Darksteel Citadel','Ivory Mask'):
   r=deepcopy(ROWS);r[n]['csvid']=-1
   with self.assertRaises(ValueError):m.validate_witnesses(ORACLE,r)
 def test_no_unoffered_unequal_AI_outcome_variant(self):
  for c,v in ((m.FACT,'balanced_0'),(m.STEAM,'balanced_1'),(m.EPIPHANY,'x0_pile0_0'),(m.FORTUNE,'face_down_1')):self.assertNotIn(v,m.variants({'csvid':c}))
 def test_both_seeded_pools_are_explicitly_zeroed(self):
  b=board(m.FACT,'balanced',1);b.run();self.assertTrue(all(('set_mana','','','',p,0,0,0,c) in b.steps[:16] for p in (0,1) for c in range(6)))
 def test_fact_human_opponent_divides_equal_piles_then_AI_notice(self):
  b=board(m.FACT,'balanced',1);b.run();self.assertEqual([(x[4],x[5]) for x in b.steps if x[0]=='choose_zone'],[(0,2),(0,3),(0,-1),(0,-1)]);self.assertEqual(names(b,'hand',1),['Forest']*2);self.assertEqual(names(b,'graveyard',1),['Fact or Fiction','Forest','Forest']);self.assertEqual(b.library[1],[])
 def test_steam_reverses_real_roles_with_same_invariant_result(self):
  b=board(m.STEAM,'balanced');b.run();self.assertEqual([(x[4],x[5]) for x in b.steps if x[0]=='choose_zone'],[(0,2),(0,3),(0,-1),(0,-1)]);self.assertEqual(names(b,'hand',0),['Forest']*2);self.assertEqual(len([r for r in names(b,'graveyard',0) if r=='Forest']),2)
 def test_single_card_human_pile_switch_selects_empty(self):
  for c,p in ((m.FACT,0),(m.STEAM,1)):
   b=board(c,'one_pile1',p);b.run();self.assertEqual([(x[4],x[5]) for x in b.steps if x[0]=='choose_zone'],[(0,0),(0,-1)]);self.assertEqual(names(b,'hand',p),[]);self.assertIn('Forest',names(b,'graveyard',p))
 def test_X0_reveals_one_and_preserves_true_U_fee(self):
  b=board(m.EPIPHANY,'x0_pile0',1);b.run();self.assertEqual([x[5] for x in b.steps if x[0]=='choose_x'],[0]);self.assertEqual(names(b,'hand',1),['Forest']);self.assertEqual(b.wallet[1],m.ZERO);self.assertEqual(len([s for s in b.setup if s[1]==1 and s[2]==2]),1)
 def test_short_library_does_not_change_declared_X3_fee(self):
  b=board(m.EPIPHANY,'short_library');b.run();self.assertEqual([x[5] for x in b.steps if x[0]=='choose_x'],[3]);self.assertIn(('set_mana','','','',0,3,0,0,0),b.steps);self.assertEqual(names(b,'hand',0),['Forest']);self.assertEqual([(x[4],x[5]) for x in b.steps if x[0]=='choose_zone'],[(0,1),(0,-1),(0,-1)])
 def test_full_five_does_not_assert_arbitrary_AI_distribution(self):
  for c in (m.FACT,m.STEAM):
   for p in (0,1):
    b=board(c,'full_five',p);b.run();self.assertEqual([x[5] for x in b.steps if x[0]=='assert_hand_graveyard_total'],[5]);self.assertFalse(any(x[0]=='assert_zone_multiplicity' and x[4]==p and x[6] in (0,3) and x[7]==91 for x in b.steps));self.assertEqual([b.objects[r]['name'] for r in b.library[p]],['Island','Spellbook'])
 def test_fortune_human_face_up_and_face_down_are_distinct_real_choices(self):
  up=board(m.FORTUNE,'face_up');up.run();down=board(m.FORTUNE,'face_down');down.run();self.assertEqual(names(up,'hand',0),['Forest','Shock','Island']);self.assertEqual(names(down,'hand',0),['Grizzly Bears']);self.assertEqual([(x[4],x[5]) for x in up.steps if x[0]=='choose_zone_card'],[(1,106),(0,91)]);self.assertEqual([(x[4],x[5]) for x in down.steps if x[0]=='choose_zone'],[(0,-1),(1,-1)])
 def test_fortune_AI_choice_has_equal_identical_piles_not_a_prescribed_pick(self):
  b=board(m.FORTUNE,'balanced',1);b.run();self.assertEqual(names(b,'hand',1),['Forest']*2);self.assertEqual(len([x for x in names(b,'graveyard',1) if x=='Forest']),2);self.assertEqual([x[4] for x in b.steps if x[0]=='choose_zone_card'],[0,0]);self.assertFalse(any(x[0]=='choose_zone_card' and x[4]==1 for x in b.steps))
 def test_opponent_shroud_probe_is_actual_affordable_cast_and_no_dependent_inputs(self):
  for p in (0,1):
   b=board(m.FORTUNE,'protected_opponent',p);b.run();self.assertEqual(b.objects['ward'],dict(name='Ivory Mask',player=1-p,zone='battlefield'));self.assertEqual([x[5] for x in b.steps if x[0]=='cast'],[0]);self.assertFalse(any(x[0].startswith('choose_') or x[0]=='resolve' for x in b.steps));self.assertEqual(b.wallet[p],[3,0,1,0,0,0]);self.assertIn(('require_card','source','','in_hand',0,1,0,0,0),b.steps)
 def test_murmurs_opponent_selects_grave_while_rest_put_to_hand(self):
  b=board(m.MURMURS,'select_middle',1);b.run();self.assertEqual([(x[4],x[5]) for x in b.steps if x[0]=='choose_zone_card'],[(0,106)]);self.assertEqual(names(b,'hand',1),['Forest','Shock']);self.assertIn('Grizzly Bears',names(b,'graveyard',1));self.assertEqual([b.objects[r]['name'] for r in b.library[1]],['Island','Spellbook'])
 def test_guided_missing_types_have_no_phantom_picker(self):
  for mode in ('missing_creature','missing_land','missing_other'):
   b=board(m.GUIDED,mode);b.run();self.assertEqual(sum(x[0]=='choose_zone_card' for x in b.steps),2);self.assertEqual(b.shuffles,[1,0]);self.assertFalse(b.ordered[0])
 def test_guided_artifact_overlaps_are_independently_typed(self):
  b=board(m.GUIDED,'overlap');b.run();self.assertEqual(names(b,'hand',0),['Darksteel Myr','Darksteel Citadel','Shock']);self.assertIn('Creature',ORACLE['Darksteel Myr']['type_line']);self.assertIn('Land',ORACLE['Darksteel Citadel']['type_line']);self.assertEqual([x[4] for x in b.steps if x[0]=='choose_zone_card'],[1,1,1])
 def test_guided_empty_still_really_shuffles(self):
  b=board(m.GUIDED,'empty',1);b.run();self.assertEqual(b.shuffles,[0,1]);self.assertFalse(any(x[0]=='choose_zone_card' for x in b.steps))
 def test_countered_has_no_resolution_only_choices(self):
  for c in m.MODES:
   for p in (0,1):
    b=board(c,'countered',p);b.run();self.assertFalse(any(x[0] in ('choose_zone','choose_zone_card','choose_dialog') for x in b.steps));self.assertEqual(b.objects['source']['zone'],'graveyard')
 def test_short_funding_cannot_leave_scripted_inputs(self):
  for c in m.MODES:
   for p in (0,1):
    b=board(c,'short',p);b.run();self.assertEqual([x[5] for x in b.steps if x[0]=='cast'],[0]);self.assertFalse(any(x[0].startswith('choose_') for x in b.steps))
 def test_replay_contains_real_paid_tail_and_roundtrip(self):
  b=board(m.MURMURS);b.run();ops=[x[0] for x in b.steps];self.assertEqual(ops.count('cast'),2);self.assertTrue(all(x in ops for x in ('capture','restore','record_state','ai_roundtrip','assert_recorded_state')))
 def test_every_model_is_deterministic_and_has_no_synthetic_pile_effect(self):
  for c in m.MODES:
   for v in m.variants({'csvid':c}):
    mode,p=v.rsplit('_',1);a=board(c,mode,int(p));a.run();b=board(c,mode,int(p));b.run();self.assertEqual((a.setup,a.steps),(b.setup,b.steps));self.assertFalse(any(x[0] in ('bind_internal_effect','set_counter','set_life','create_token') for x in a.steps))

 def test_tome_is_really_paid_cast_before_activation_no_raw_preflight(self):
  b=board(m.TOME,'select_middle');b.run();self.assertEqual([x[1] for x in b.steps if x[0]=='cast'],['source']);self.assertEqual(sum(x[0]=='activate' for x in b.steps),1);self.assertFalse(any(x[0] in ('can_cast','require_can_cast') for x in b.steps));self.assertLess(next(i for i,x in enumerate(b.steps) if x[0]=='cast'),next(i for i,x in enumerate(b.steps) if x[0]=='activate'));self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertEqual(b.tapped['source'],1)
 def test_tome_exact_5_tap_and_true_two_draws(self):
  b=board(m.TOME,'select_middle',1);b.run();self.assertIn(('set_mana','','','',1,5,0,0,0),b.steps);self.assertEqual(names(b,'hand',1),['Forest','Shock']);self.assertEqual(names(b,'graveyard',1),['Grizzly Bears']);self.assertEqual([x[4] for x in b.steps if x[0]=='choose_zone_card'],[0]);self.assertEqual([b.objects[r]['name'] for r in b.library[1]],['Island','Spellbook']);self.assertEqual(b.wallet[1],m.ZERO)
 def test_tome_short_activation_never_pays_or_taps(self):
  b=board(m.TOME,'short_activation');b.run();self.assertEqual([x[5] for x in b.steps if x[0]=='activate'],[0]);self.assertFalse(any(x[0]=='choose_zone_card' for x in b.steps));self.assertEqual(b.wallet[0],[4,0,0,0,0,0]);self.assertEqual(b.tapped['source'],0)
 def test_tome_tapped_reactivation_denied_at_full_funds(self):
  b=board(m.TOME,'tapped');b.run();self.assertEqual([x[5] for x in b.steps if x[0]=='activate'],[1,0]);self.assertEqual(b.wallet[0],[5,0,0,0,0,0]);self.assertEqual(b.tapped['source'],1)
 def test_tome_two_paid_activations_require_real_owner_untap(self):
  b=board(m.TOME,'two_activations',1);b.run();self.assertEqual([x[5] for x in b.steps if x[0]=='activate'],[1,1]);self.assertGreaterEqual(sum(x[0]=='advance_turn' for x in b.steps),2);self.assertTrue(any(x[0]=='untap_step' and x[4]==1 for x in b.steps));self.assertEqual(names(b,'hand',1),['Forest','Shock','Island','Fervor']);self.assertEqual(names(b,'graveyard',1),['Grizzly Bears','Spellbook']);self.assertEqual(b.wallet[1],m.ZERO)
 def test_tome_source_departure_uses_real_paid_response_to_activation(self):
  b=board(m.TOME,'source_leaves_pending');b.run();self.assertEqual([x[1] for x in b.steps if x[0]=='cast'],['source','answer']);self.assertFalse(any(x[0]=='cast_response' for x in b.steps));self.assertTrue(any(x[0]=='assert_stack' and x[5]==2 for x in b.steps));self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['answer']['zone'],'graveyard');self.assertEqual(names(b,'hand',0),['Forest','Shock'])
 def test_tome_offturn_is_real_handoff(self):
  b=board(m.TOME,'offturn');b.run();self.assertEqual(b.current,1);self.assertTrue(any(x[0]=='advance_turn' for x in b.steps));self.assertEqual([x[5] for x in b.steps if x[0]=='activate'],[1])
 def test_manifold_actual_ACK_order_and_opposing_nonland_choice(self):
  for p in (0,1):
   b=board(m.MANIFOLD,'nonland',p);b.run();self.assertEqual([x[4] for x in b.steps if x[0]=='choose_zone'],[0,1]);self.assertEqual([(x[4],x[5]) for x in b.steps if x[0]=='choose_zone_card'],[(1-p,106)]);self.assertEqual(names(b,'hand',p),['Grizzly Bears']);self.assertEqual(b.shuffles,[0,0]);self.assertEqual([b.objects[r]['name'] for r in b.front_exact[p]],['Swamp','Darksteel Relic']);self.assertFalse(b.ordered[p])
 def test_manifold_random_block_has_exact_untouched_front_and_no_invented_order(self):
  b=board(m.MANIFOLD,'late_choice');b.run();self.assertEqual(names(b,'hand',0),['Shock']);self.assertEqual([b.objects[r]['name'] for r in b.front_exact[0]],['Island','Spellbook']);look=[(x[7],x[5]) for x in b.steps if x[0]=='assert_zone_card' and x[4]==0];self.assertEqual(look,[(0,126),(1,1154)]);self.assertEqual(len(b.library[0]),11)
 def test_manifold_all_lands_has_no_nonland_picker(self):
  b=board(m.MANIFOLD,'all_lands',1);b.run();self.assertEqual([x[4] for x in b.steps if x[0]=='choose_zone'],[0,1]);self.assertFalse(any(x[0]=='choose_zone_card' for x in b.steps));self.assertEqual(names(b,'hand',1),[]);self.assertEqual(len(b.library[1]),12);self.assertEqual(b.shuffles,[0,0])
 def test_manifold_zero_and_short_preserve_printed_owner_movement(self):
  b=board(m.MANIFOLD,'empty');b.run();self.assertFalse(any(x[0].startswith('choose_') for x in b.steps));self.assertEqual(b.objects['source']['zone'],'graveyard');b=board(m.MANIFOLD,'short_library');b.run();self.assertEqual(names(b,'hand',0),['Grizzly Bears']);self.assertEqual([b.objects[r]['name'] for r in b.library[0]],['Forest']);self.assertTrue(b.ordered[0])

 def test_measured_manifold_actor1_reveal_notice_follows_the_named_card_pick(self):
  for mode in ('late_choice','nonland','one_nonland','short_library','replay'):
   b=board(m.MANIFOLD,mode,1);b.run();dialogs=[(i,x) for i,x in enumerate(b.steps) if x[0]=='choose_dialog'];self.assertEqual(len(dialogs),2 if mode=='replay' else 1)
   for i,x in dialogs:self.assertEqual(x,('choose_dialog','','','',0,0,0,0,0));self.assertEqual(b.steps[i-1][0],'choose_zone_card');self.assertEqual(b.steps[i-1][4],0)
 def test_manifold_no_reveal_notice_without_measured_actor1_selection(self):
  for mode,p in (('nonland',0),('all_lands',1),('empty',1),('countered',1),('short',1)):
   b=board(m.MANIFOLD,mode,p);b.run();self.assertFalse(any(x[0]=='choose_dialog' for x in b.steps))
