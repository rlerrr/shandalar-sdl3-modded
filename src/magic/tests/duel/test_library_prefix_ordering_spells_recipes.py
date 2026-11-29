"""Ordinary discovery loads its own exact Oracle and registry inputs."""
from pathlib import Path
from copy import deepcopy
import json,sys,unittest
STAGE=Path(__file__).resolve().parent;ROOT=next(p for p in STAGE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(STAGE),str(ROOT/'src/magic/tests/duel')]
import library_prefix_ordering_spells_recipes as m
ROWS=ORACLE=None

def setUpModule():
 global ROWS,ORACLE
 from generate_cases import registry
 ROWS={r['name']:r for r in registry() if r['kind']!='internal'};ORACLE=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];m.validate_witnesses(ORACLE,ROWS)
def board(c,mode='replay',actor=0):
 n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==c);return m.Board(c,n,mode,actor,ROWS,ORACLE)
class Guards(unittest.TestCase):
 def test_exact_eight_sources_and_whole_normal_records(self):
  self.assertEqual(m._PILOT_IDS,{1511,3410,2847,2597,7345,7460,9466,14400});self.assertEqual(set(m.MODES),m._PILOT_IDS|{170,837,1060,2854,16060});self.assertEqual(len(m.profiles()['sources']),13)
  for n,p in m.profiles()['sources'].items():self.assertEqual(p,dict(oracle=ORACLE[n],registry=ROWS[n]));self.assertEqual(p['oracle']['layout'],'normal')
 def test_source_text_mutation_rejected(self):
  o=deepcopy(ORACLE['Ponder']);o['oracle_text']=o['oracle_text'].replace('Draw a card','Draw two cards')
  with self.assertRaises(ValueError):m.classify(o,m.PONDER)
 def test_modern_surveillance_keyword_cannot_be_replaced_by_legacy_text(self):
  o=deepcopy(ORACLE["Taigam's Scheming"]);o['oracle_text']='Look at five cards and rearrange them.'
  with self.assertRaises(ValueError):m.classify(o,m.TAIGAM)
 def test_witness_registry_mutation_rejected(self):
  r=deepcopy(ROWS);r['Disinformation Campaign']['csvid']=-1
  with self.assertRaises(ValueError):m.validate_witnesses(ORACLE,r)
 def test_source_swap_and_duplicate_variant_rejected(self):
  with self.assertRaises(ValueError):m.classify(ORACLE['Cruel Fate'],m.FATE)
  o=ORACLE['Ponder'];s=m.classify(o,m.PONDER);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=o['oracle_text'],variants=['reorder_0']*2)
  with self.assertRaises(ValueError):m.spec(d,o)
 def test_both_default_seeded_pools_cleared(self):
  b=board(m.PONDER,'reorder');b.run();self.assertTrue(all(('set_mana','','','',p,0,0,0,c) in b.steps[:16] for p in (0,1) for c in range(6)))
 def test_all_short_casts_have_no_unconsumed_intents(self):
  for c in m.MODES:
   for p in (0,1):
    b=board(c,'short',p);b.run();self.assertEqual([x[5] for x in b.steps if x[0]=='cast'],[0]);self.assertFalse(any(x[0].startswith('choose_') for x in b.steps));self.assertEqual(b.objects['source']['zone'],'hand')
 def test_human_reorder_precedes_real_draw(self):
  b=board(m.PONDER,'reorder');b.run();self.assertEqual([b.objects[r]['name'] for r in b.library[0]],['Grizzly Bears','Forest','Spellbook','Fervor']);self.assertEqual(b.objects['deck0_2']['zone'],'hand');self.assertEqual(sum(x[0]=='choose_zone_card' for x in b.steps),3);self.assertIn(('choose_dialog','','','',0,1,0,0,0),b.steps)
 def test_ai_ponder_has_no_faked_manual_reorder_choices(self):
  b=board(m.PONDER,'reorder',1);b.run();self.assertFalse(any(x[0]=='choose_zone_card' for x in b.steps));self.assertEqual([b.objects[r]['name'] for r in b.library[1]],['Forest','Forest','Spellbook','Fervor'])
 def test_explicit_shuffle_uses_true_counter_and_invariant_draw(self):
  for p in (0,1):
   b=board(m.PONDER,'shuffle',p);b.run();self.assertFalse(b.ordered[p]);self.assertEqual(b.shuffles[p],1);self.assertEqual([b.objects[r]['name'] for r in b.library[p]],['Forest']*4);self.assertEqual(sum(o['name']=='Forest' and o['zone']=='hand' and o['player']==p for o in b.objects.values()),1)
 def test_human_ransack_exact_top_and_bottom_with_untouched_suffix(self):
  b=board(m.RANSACK,'split_bottom');b.run();self.assertEqual([b.objects[r]['name'] for r in b.library[0]],['Spellbook','Shock','Forest','Fervor','Divination','Grizzly Bears','Island']);self.assertFalse(any(x[0]=='choose_x' for x in b.steps));self.assertEqual([x[5] for x in b.steps if x[0]=='choose_player'],[0])
 def test_ai_ransack_only_one_top_needs_no_reorder_ack(self):
  b=board(m.RANSACK,'split_bottom',1);b.run();self.assertEqual(sum(x[0]=='choose_zone_card' for x in b.steps),4);self.assertEqual(sum(x[0]=='choose_zone' for x in b.steps),1);self.assertEqual([b.objects[r]['name'] for r in b.library[1]],['Forest','Mountain','Island','Shock','Grizzly Bears','Spellbook','Fervor'])
 def test_all_bottom_and_opposing_target_conserve_exact_cards(self):
  for p in (0,1):
   b=board(m.RANSACK,'all_bottom',p);before=len(b.library[p]);b.run();self.assertEqual(len(b.library[p]),before);self.assertEqual([b.objects[r]['name'] for r in b.library[p]][:2],['Mountain','Island']);self.assertEqual(sum(x[0]=='choose_zone_card' for x in b.steps),5)
  b=board(m.RANSACK,'enemy',1);b.run();self.assertEqual([x[5] for x in b.steps if x[0]=='choose_player'],[0]);self.assertEqual([b.objects[r]['name'] for r in b.library[0]],['Forest']*7)
 def test_cruel_auto_opponent_and_real_grave_selection(self):
  for p in (0,1):
   b=board(m.CRUEL,'choose_middle',p);b.run();self.assertFalse(any(x[0]=='choose_player' for x in b.steps));self.assertEqual(b.objects[f'deck{1-p}_2']['zone'],'graveyard');self.assertEqual(b.objects[f'deck{1-p}_2']['player'],1-p)
 def test_cruel_short_one_remainder_uses_real_info_ack(self):
  for p in (0,1):
   b=board(m.CRUEL,'short_library',p);b.run();self.assertEqual(sum(x[0]=='choose_zone' for x in b.steps),1);self.assertEqual(len(b.library[1-p]),1)
 def test_sealed_fate_single_declared_X_printed_fee_and_owner_exile(self):
  b=board(m.FATE,'x3');b.run();self.assertEqual([x[5] for x in b.steps if x[0]=='choose_x'],[3]);self.assertFalse(any(x[0]=='choose_player' for x in b.steps));self.assertEqual((b.objects['deck1_1']['zone'],b.objects['deck1_1']['player']),('exile',1));self.assertEqual(b.wallet[0],[0]*6);self.assertEqual([b.objects[r]['name'] for r in b.library[1]],['Island','Forest','Spellbook','Fervor'])
 def test_sealed_ai_actual_opponent_reorder_then_invariant_own_AI(self):
  b=board(m.FATE,'x3',1);b.run();self.assertEqual([x[4] for x in b.steps if x[0]=='choose_zone'],[0]);self.assertFalse(any(x[0]=='choose_dialog' for x in b.steps));self.assertEqual(sum(x[0]=='choose_zone_card' for x in b.steps),1)
 def test_sealed_zero_or_empty_has_no_unoffered_resolution_input(self):
  for mode in ('x0','empty'):
   b=board(m.FATE,mode);b.run();self.assertFalse(any(x[0] in ('choose_zone','choose_zone_card','choose_dialog') for x in b.steps));self.assertEqual(b.objects['source']['zone'],'graveyard')
 def test_memories_put_to_hand_is_not_draw_or_entry(self):
  b=board(m.MEMORIES,'mixed_late');b.run();self.assertEqual(b.objects['deck0_2']['zone'],'hand');self.assertFalse(any(o['zone']=='battlefield' for o in b.objects.values()));self.assertEqual([b.objects[r]['name'] for r in b.library[0]],['Island','Fervor','Shock','Forest']);self.assertEqual(sum(x[0]=='choose_zone' for x in b.steps),2)
 def test_memories_all_creatures_keeps_true_original_prefix(self):
  b=board(m.MEMORIES,'all_creatures');b.run();self.assertEqual(b.x,2);self.assertEqual([b.objects[f'deck0_{i}']['zone'] for i in (0,1)],['hand','hand']);self.assertEqual([b.objects[r]['name'] for r in b.library[0]],['Island','Fervor']);self.assertFalse(any(x[0]=='choose_zone_card' for x in b.steps))
 def test_memories_zero_real_helper_ACK_does_not_change_Oracle_zero(self):
  b=board(m.MEMORIES,'x0');original=list(b.library[0]);b.run();self.assertEqual(b.library[0],original);self.assertEqual([x[5] for x in b.steps if x[0]=='choose_x'],[0]);self.assertEqual(sum(x[0]=='choose_zone' for x in b.steps),2);self.assertFalse(any(x[0]=='choose_zone_card' for x in b.steps))
 def test_unique_monohybrid_vectors_are_independently_priced(self):
  for mode,fee in [('more',[0,0,3,0,0,0]),('generic',[6,0,0,0,0,0]),('mixed',[2,0,2,0,0,0])]:
   b=board(m.ADVICE,mode);self.assertEqual(b.cost('source'),fee);b.run();self.assertEqual(b.wallet[0],[0]*6);self.assertFalse(any(x[0]=='choose_dialog' for x in b.steps))
 def test_advice_actual_controlled_creature_count_and_real_removal(self):
  for mode,amount in [('more',2),('equal',1),('less',1),('changed_count',1)]:
   b=board(m.ADVICE,mode);b.run();self.assertEqual(sum(o['zone']=='hand' for r,o in b.objects.items() if r.startswith('deck0_')),amount)
   if mode=='changed_count':self.assertEqual([x[1] for x in b.steps if x[0]=='cast'],['kill','source']);self.assertEqual(b.objects['own1']['zone'],'graveyard')
 def test_surveillance_keyword_uses_real_paid_ETB_and_discard(self):
  for p in (0,1):
   b=board(m.TAIGAM,'keyword_own',p);b.run();self.assertEqual([x[1] for x in b.steps if x[0]=='cast'],['campaign','source']);self.assertEqual(b.objects['campaign']['zone'],'hand');self.assertEqual(b.objects['discard0']['zone'],'graveyard');self.assertEqual(b.objects[f'deck{p}_0']['zone'],'hand');self.assertTrue(any(x[0]=='discard_policy' for x in b.steps))
 def test_foe_campaign_is_legally_cast_on_foe_turn_then_source_turn(self):
  b=board(m.TAIGAM,'keyword_foe');b.run();self.assertEqual(b.objects['campaign']['zone'],'battlefield');self.assertEqual(b.objects['campaign']['player'],1);self.assertEqual(sum(x[0]=='advance_turn' for x in b.steps),2);self.assertNotIn('keyword_foe_1',m.variants({'csvid':m.TAIGAM}))
 def test_petals_actual_bottom_branch_and_draw_branch(self):
  for p in (0,1):
   b=board(m.PETALS,'bottom',p);b.run();self.assertEqual(b.objects['source']['zone'],'hand');self.assertTrue(any(x[0]=='bind_hand' for x in b.steps));self.assertEqual(len(b.library[p]),7);b=board(m.PETALS,'draw',p);b.run();self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(len(b.library[p]),4)
 def test_petals_short_AI_branch_is_held_without_outcome_normalization(self):
  self.assertIn('short_bottom_0',m.variants({'csvid':m.PETALS}));self.assertNotIn('short_bottom_1',m.variants({'csvid':m.PETALS}));self.assertIn('bypasses',' '.join(m.GAPS[m.PETALS]))
 def test_countered_has_no_resolution_only_choices(self):
  for c in m.MODES:
   b=board(c,'countered');b.run();self.assertFalse(any(x[0] in ('choose_zone','choose_zone_card','choose_dialog') for x in b.steps));self.assertEqual(b.objects['source']['zone'],'graveyard')
 def test_replay_real_paid_actions_and_snapshot_roundtrip(self):
  b=board(m.PONDER);b.run();ops=[x[0] for x in b.steps];self.assertEqual(ops.count('cast'),2);self.assertTrue(all(x in ops for x in ('capture','restore','record_state','ai_roundtrip','assert_recorded_state')))
 def test_all_model_bodies_deterministic_and_no_fabricated_effects(self):
  for c in m.MODES:
   for v in m.variants({'csvid':c}):
    mode,p=v.rsplit('_',1);a=board(c,mode,int(p));a.run();b=board(c,mode,int(p));b.run();self.assertEqual((a.setup,a.steps),(b.setup,b.steps));self.assertFalse(any(x[0].startswith('spawn') or x[0] in ('set_life','set_counter','bind_internal_effect') for x in a.steps))

 def test_natural_opposing_order_is_paid_targeted_and_does_not_draw(self):
  b=board(m.NATURAL,'enemy');b.run();self.assertEqual([x[5] for x in b.steps if x[0]=='choose_player'],[1]);self.assertEqual([b.objects[r]['name'] for r in b.library[1]],['Shock','Grizzly Bears','Forest','Island','Spellbook','Fervor','Divination']);self.assertEqual(sum(o['zone']=='hand' for o in b.objects.values()),0);self.assertFalse(any(x[0]=='choose_x' for x in b.steps))
 def test_natural_shuffles_only_actual_target(self):
  b=board(m.NATURAL,'enemy_shuffle',1);b.run();self.assertEqual(b.shuffles,[1,0]);self.assertFalse(b.ordered[0]);self.assertTrue(b.ordered[1]);self.assertEqual([b.objects[r]['name'] for r in b.library[0]],['Forest']*7)
 def test_natural_real_offturn_handoff_keeps_printed_instant(self):
  b=board(m.NATURAL,'offturn');b.run();self.assertTrue(any(x[0]=='advance_turn' for x in b.steps));self.assertEqual(b.current,1);self.assertIn('Instant',ORACLE['Natural Selection']['type_line']);self.assertEqual([x[5] for x in b.steps if x[0]=='cast'],[1])
 def test_visions_opponent_offer_observer_uses_target_not_caster_library(self):
  b=board(m.VISIONS,'enemy');b.run();self.assertEqual([x[5] for x in b.steps if x[0]=='assert_offered_count'],[5]);self.assertEqual([x[5] for x in b.steps if x[0]=='assert_offered_card'],[164,188,110,126,1604]);self.assertEqual(sum(x[0]=='choose_zone' for x in b.steps),1);self.assertFalse(any(x[0]=='choose_zone_card' for x in b.steps));self.assertEqual(b.shuffles,[0,0])
 def test_visions_empty_look_has_no_phantom_card_observations(self):
  b=board(m.VISIONS,'empty');b.run();self.assertEqual([x[5] for x in b.steps if x[0]=='assert_offered_count'],[0]);self.assertFalse(any(x[0]=='assert_offered_card' for x in b.steps))
 def test_index_five_order_and_untouched_suffix(self):
  b=board(m.INDEX,'reorder');b.run();self.assertEqual([b.objects[r]['name'] for r in b.library[0]],['Spellbook','Island','Shock','Grizzly Bears','Forest','Fervor','Divination']);self.assertEqual(sum(x[0]=='choose_zone_card' for x in b.steps),5);self.assertEqual(b.shuffles,[0,0])
 def test_omen_printed_fee_and_draw_not_pilot_alias(self):
  b=board(m.OMEN,'reorder');b.run();self.assertEqual(b.cost('source'),[1,0,1,0,0,0]);self.assertEqual(b.csvid,2854);self.assertEqual(sum(o['zone']=='hand' and o['player']==0 for o in b.objects.values()),1)
 def test_contingency_modern_keyword_uses_real_paid_campaign(self):
  b=board(m.CONTINGENCY,'keyword_own',1);b.run();self.assertEqual([x[1] for x in b.steps if x[0]=='cast'],['campaign','source']);self.assertEqual(b.objects['campaign']['zone'],'hand');self.assertEqual(b.objects['source']['name'],'Contingency Plan');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertNotIn('keyword_foe_1',m.variants({'csvid':m.CONTINGENCY}));self.assertIn('Surveil',ORACLE['Contingency Plan']['keywords'])
