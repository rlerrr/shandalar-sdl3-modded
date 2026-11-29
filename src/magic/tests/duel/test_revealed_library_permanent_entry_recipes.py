"""Normal unittest discovery supplies its own exact Oracle/registry records."""
from copy import deepcopy
from pathlib import Path
import json,sys,unittest
STAGE=Path(__file__).resolve().parent
ROOT=next(p for p in STAGE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file())
sys.path[:0]=[str(STAGE),str(ROOT/'src/magic/tests/duel')]
import revealed_library_permanent_entry_recipes as m
ROWS=ORACLE=None

def setUpModule():
 global ROWS,ORACLE
 from generate_cases import registry
 ROWS={r['name']:r for r in registry() if r['kind']!='internal'};ORACLE=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];m.validate_witnesses(ORACLE,ROWS)
def board(c,mode='replay',actor=0):
 name=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==c);return m.Board(c,name,mode,actor,ROWS,ORACLE)
class Guards(unittest.TestCase):
 def test_exact_eight_and_full_normal_records(self):
  self.assertEqual(m._PILOT_IDS,{2563,10214,11260,15079,15543,16439,16732,19118});self.assertEqual(len(m.MODES),12)
  for n,p in m.profiles()['sources'].items():self.assertEqual(p['oracle'],ORACLE[n]);self.assertEqual(p['registry'],ROWS[n]);self.assertEqual(p['oracle']['layout'],'normal')
 def test_full_oracle_mutation_rejected(self):
  o=deepcopy(ORACLE['Polymorph']);o['oracle_text']=o['oracle_text'].replace("can't be regenerated",'can be regenerated')
  with self.assertRaises(ValueError):m.classify(o,m.POLY)
 def test_source_swap_and_registry_mutation_rejected(self):
  with self.assertRaises(ValueError):m.classify(ORACLE['Madcap Experiment'],m.POLY)
  r=deepcopy(ROWS);r['Grizzly Bears']['csvid']=-1
  with self.assertRaises(ValueError):m.validate_witnesses(ORACLE,r)
 def test_explicit_unique_variants(self):
  o=ORACLE['Genesis Wave'];shape=m.classify(o,m.GENESIS);d=dict(family=m.FAMILY,version=2,params=shape,oracle_text=o['oracle_text'],variants=['permanents_0']*2)
  with self.assertRaises(ValueError):m.spec(d,o)
 def test_both_seeded_pools_cleared(self):
  b=board(m.POLY,'deep');b.run();self.assertTrue(all(('set_mana','','','',p,0,0,0,c) in b.steps[:16] for p in (0,1) for c in range(6)))
 def test_all_actual_short_casts_have_no_orphaned_input(self):
  for c in m.MODES:
   for p in (0,1):
    b=board(c,'short',p);b.run();self.assertFalse(any(x[0].startswith('choose_') for x in b.steps));self.assertEqual(b.objects['source']['zone'],'hand');self.assertEqual([x[5] for x in b.steps if x[0]=='cast'],[0])
 def test_real_common_reveal_ack_seat_order(self):
  for p in (0,1):
   b=board(m.TELE,'deep',p);b.run();self.assertEqual([x[4] for x in b.steps if x[0]=='choose_zone'],[p,1-p])
 def test_polymorph_indestructible_survives_but_reveal_still_occurs(self):
  b=board(m.POLY,'indestructible');b.run();self.assertEqual(b.objects['victim']['zone'],'battlefield');self.assertTrue(any(o['name']=='Grizzly Bears' and o['zone']=='battlefield' for o in b.objects.values()));self.assertEqual(sum(x[0]=='choose_zone' for x in b.steps),2)
 def test_actual_control_change_uses_controller_library_and_owner_grave(self):
  b=board(m.POLY,'foreign_controller');b.run();self.assertEqual([x[1] for x in b.steps if x[0]=='cast'],['theft','source']);self.assertEqual((b.objects['victim']['zone'],b.objects['victim']['player']),('graveyard',1));self.assertEqual(b.objects['theft']['zone'],'graveyard');self.assertEqual(b.objects['deck0_2']['zone'],'battlefield')
 def test_telemin_real_owner_return_after_paid_kill(self):
  b=board(m.TELE,'owner_grave',1);b.run();self.assertEqual([x[1] for x in b.steps if x[0]=='cast'],['source','kill']);self.assertEqual((b.objects['deck0_2']['zone'],b.objects['deck0_2']['player']),('graveyard',0));self.assertEqual(b.objects['deck0_0']['zone'],'graveyard')
 def test_optional_decline_is_actual_cancel_not_ai_strategy(self):
  for c in (m.GENESIS,m.DIRECTIVE):
   for p in (0,1):
    b=board(c,'decline',p);b.run();self.assertEqual(sum(x[0]=='choose_zone' and x[5]==-1 for x in b.steps),2);self.assertFalse(any(x[0]=='choose_zone_card' for x in b.steps));self.assertEqual(sum(o['zone']=='graveyard' for r,o in b.objects.items() if r.startswith('deck'+str(p))),b.x)
 def test_short_library_filter_preserves_true_declared_x(self):
  b=board(m.GENESIS,'short_library_filter');b.run();self.assertEqual(b.x,4);self.assertEqual(b.objects['deck0_0']['name'],'Hill Giant');self.assertIn(('assert_offered_legal_card','','','',0,1,0,ROWS['Hill Giant']['csvid'],0),b.steps);self.assertFalse(any(x[0]=='choose_zone_card' for x in b.steps))
 def test_zero_has_no_fictitious_selector(self):
  for c in (m.GENESIS,m.DIRECTIVE):
   b=board(c,'zero');b.run();self.assertFalse(any(x[0] in ('choose_zone','choose_zone_card') for x in b.steps));self.assertEqual(b.objects['source']['zone'],'graveyard')
 def test_mastery_uses_own_real_graves_and_only_new_lands(self):
  for mode,tapped in [('mastery',0),('one_spell',1),('foreign_mastery',1)]:
   b=board(m.AWAKEN,mode);b.run();self.assertEqual(b.tapped['existing'],1);self.assertEqual(b.tapped['deck0_0'],tapped);self.assertEqual(b.tapped['deck0_2'],tapped);self.assertEqual([x[4] for x in b.steps if x[0]=='choose_zone'],[0])
 def test_destiny_actual_next_opposing_end_step_and_one_shot(self):
  b=board(m.DESTINY,'opponent_end');b.run();ops=[x[0] for x in b.steps];self.assertEqual(ops.count('cleanup'),2);self.assertEqual(b.objects['first']['zone'],'exile');self.assertEqual(b.objects['foreign']['zone'],'battlefield');self.assertEqual([x[4] for x in b.steps if x[0]=='choose_zone'],[1,0]);self.assertNotIn('bind_internal_effect',ops)
 def test_destiny_count_is_exiled_creatures_not_later_board(self):
  b=board(m.DESTINY,'count_snapshot');b.run();self.assertEqual([x[1] for x in b.steps if x[0]=='cast'],['source','later']);self.assertEqual(sum(o['zone']=='battlefield' and o['player']==0 and 'Creature' in ORACLE[o['name']]['type_line'] for o in b.objects.values()),3)
 def test_madcap_printed_inclusive_revealed_count_after_real_carrier(self):
  b=board(m.MADCAP,'deep',1);b.run();ops=[x[0] for x in b.steps];self.assertEqual([x[1] for x in b.steps if x[0]=='cast'],['source','carrier']);self.assertLess(ops.index('cleanup'),max(i for i,x in enumerate(ops) if x=='cast'));self.assertEqual(b.life,[18,17]);self.assertFalse(any(x[0] in ('set_life','choose_damage_player') for x in b.steps))
 def test_creativity_real_target_count_not_numeric_intent(self):
  b=board(m.CREATIVE,'cross_controller');b.run();self.assertEqual(b.x,2);self.assertEqual([x[1] for x in b.steps if x[0]=='choose_target'],['first','second']);self.assertFalse(any(x[0] in ('choose_x','choose_done_target') for x in b.steps));self.assertEqual(b.wallet[0],[2,0,0,0,0,0]);self.assertEqual(b.objects['first']['zone'],b.objects['second']['zone']);self.assertEqual(b.objects['deck0_0']['player'],0);self.assertEqual(b.objects['deck1_0']['player'],1)
 def test_creativity_ai_indestructible_policy_is_held(self):
  self.assertNotIn('indestructible_1',m.variants({'csvid':m.CREATIVE}));b=board(m.CREATIVE,'indestructible');b.run();self.assertEqual(b.objects['first']['zone'],'battlefield');self.assertFalse(any(x[0]=='choose_zone' for x in b.steps))
 def test_held_improvise_original_draft_retains_true_cost_and_fresh_creature(self):
  b=board(m.DIRECTIVE,'improvise');b.run();self.assertEqual([x[1] for x in b.steps if x[0]=='cast'],['tap_myr','source']);self.assertEqual([x[5] for x in b.steps if x[0]=='choose_x'],[2,2]);self.assertEqual([x[1] for x in b.steps if x[0]=='choose_target'],['tap_book','tap_myr']);self.assertEqual(b.wallet[0],[4,0,0,0,0,0]);self.assertEqual((b.tapped['tap_book'],b.tapped['tap_myr']),(1,1));self.assertEqual(b.tapped['enemy_artifact'],b.tapped['nonartifact']);self.assertIn(('assert_card','tap_myr','','sick',0,1,0,0,0),b.steps)
 def test_countered_has_no_resolution_only_intents(self):
  for c in m.MODES:
   b=board(c,'countered');b.run();self.assertFalse(any(x[0] in ('choose_zone','choose_zone_card') for x in b.steps));self.assertEqual(b.objects['source']['zone'],'graveyard')
 def test_pending_raw_zone_zero_and_logical_hand_separate(self):
  b=board(m.POLY,'deep');b.begin();b.pending(['victim']);b.state();self.assertIn(('assert_zone_multiplicity','','','',0,1,0,m.POLY,0),b.steps);self.assertIn(('require_card','source','','in_hand',0,0,0,0,0),b.steps)
 def test_replay_has_real_choices_actions_and_restore(self):
  b=board(m.AWAKEN);b.run();ops=[x[0] for x in b.steps];self.assertEqual(ops.count('cast'),2);self.assertTrue(all(x in ops for x in ('capture','record_state','restore','ai_roundtrip','assert_recorded_state')))
 def test_generation_is_deterministic_and_no_fake_effects(self):
  for c in m.MODES:
   for v in m.variants({'csvid':c}):
    mode,p=v.rsplit('_',1);a=board(c,mode,int(p));a.run();b=board(c,mode,int(p));b.run();self.assertEqual((a.setup,a.steps),(b.setup,b.steps));self.assertFalse(any(x[0].startswith('spawn') or x[0] in ('bind_internal_effect','set_life') for x in a.steps))

 def test_printed_nonempty_rest_shuffle_and_delayed_one_shot(self):
  for c,mode in [(m.POLY,'deep'),(m.DESTINY,'own_end')]:
   b=board(c,mode);b.run();seat=1 if c==m.POLY else 0;self.assertEqual(b.shuffles[seat],1);self.assertIn(('assert_shuffle_count','','','',seat,1,0,0,0),b.steps)
  b=board(m.CREATIVE,'cross_controller');b.run();self.assertEqual(b.shuffles,[1,1])

 def test_supported_directive_normal_payment_omits_unoffered_menu_and_helper(self):
  for p in (0,1):
   b=board(m.DIRECTIVE,'artifacts',p);b.run();self.assertEqual([x[5] for x in b.steps if x[0]=='choose_x'],[2]);self.assertFalse(any(x[0] in ('choose_dialog','choose_target') for x in b.steps));self.assertEqual(b.wallet[p],[2,0,0,0,0,0])
 def test_telemin_auto_opponent_omits_only_unoffered_player_intent(self):
  for p in (0,1):
   b=board(m.TELE,'deep',p);b.run();self.assertFalse(any(x[0]=='choose_player' for x in b.steps));self.assertEqual([x[4] for x in b.steps if x[0]=='choose_zone'],[p,1-p])
 def test_only_two_unofferable_improvise_declarations_are_held(self):
  h=json.loads((STAGE/'data/cases/cards/191/19118-saheeli-s-directive.json').read_bytes());self.assertNotIn('improvise_0',h['recipes'][0]['variants']);self.assertNotIn('improvise_1',h['recipes'][0]['variants']);self.assertIn('improvise_0',m.variants({'csvid':m.DIRECTIVE}))

 def test_zero_exile_destiny_never_reveals_or_enters_a_creature(self):
  for p in (0,1):
   b=board(m.DESTINY,'zero',p);original=[list(x) for x in b.library];b.run();self.assertEqual(b.library,original);self.assertEqual([o['name'] for o in b.objects.values() if o['zone']=='battlefield'],['Furnace Whelp']);self.assertFalse(any(x[0] in ('choose_zone','bind_permanent') for x in b.steps));self.assertEqual(b.shuffles,[0,0]);self.assertEqual(sum(x[0]=='cleanup' for x in b.steps),2)

 def test_mass_real_tokens_are_paid_created_then_exiled_and_cease(self):
  from revealed_library_permanent_entry_followers import MASS
  b=board(MASS,'real_tokens');b.run();self.assertEqual([x[1] for x in b.steps if x[0]=='cast'],['factory','source']);self.assertEqual([b.objects[f'goblin{i}']['zone'] for i in range(2)],['ceased','ceased']);self.assertEqual(sum(o['zone']=='battlefield' and o['player']==0 and 'Creature' in ORACLE[o['name']]['type_line'] for o in b.objects.values() if o['name']!='Goblin'),2);self.assertEqual(m.profiles()['tokens']['Goblin']['creator_oracle'],ORACLE['Dragon Fodder'])
 def test_mass_zero_retains_true_no_reveal_or_entry(self):
  from revealed_library_permanent_entry_followers import MASS
  b=board(MASS,'zero');initial=[list(x) for x in b.library];b.run();self.assertEqual(b.library,initial);self.assertEqual(b.shuffles,[1,0]);self.assertFalse(b.ordered[0]);self.assertFalse(any(o['player']==0 and o['zone']=='battlefield' for o in b.objects.values()));self.assertEqual([x[4] for x in b.steps if x[0]=='choose_zone'],[0,1])
 def test_shape_sacrifice_ignores_indestructible_and_owner_is_retained(self):
  from revealed_library_permanent_entry_followers import SHAPE
  b=board(SHAPE,'indestructible',1);b.run();self.assertEqual(b.objects['victim']['name'],'Darksteel Relic');self.assertEqual(b.objects['victim']['zone'],'graveyard');self.assertTrue(any(o['name']=='Bonesplitter' and o['player']==1 and o['zone']=='battlefield' for o in b.objects.values()));b=board(SHAPE,'foreign_controller');b.run();self.assertEqual([x[1] for x in b.steps if x[0]=='cast'],['theft','source']);self.assertEqual((b.objects['victim']['player'],b.objects['victim']['zone']),(1,'graveyard'))
 def test_unwritten_four_power_allows_two_but_only_eight_revealed(self):
  from revealed_library_permanent_entry_followers import UNWRITTEN
  for mode,chosen in [('power_three',1),('power_four',2),('grown',2),('entry_four',1)]:
   b=board(UNWRITTEN,mode);b.run();self.assertEqual(sum(x[0]=='choose_zone_card' for x in b.steps),chosen);self.assertEqual([b.objects[r]['name'] for r in b.library[0]],['Darksteel Relic','Fervor']);self.assertEqual(sum(o['zone']=='graveyard' for r,o in b.objects.items() if r.startswith('deck0_')),8-chosen)
 def test_unwritten_lost_ferocious_uses_paid_response_before_real_selection(self):
  from revealed_library_permanent_entry_followers import UNWRITTEN
  b=board(UNWRITTEN,'lost_ferocious');b.run();self.assertIn('cast_response',[x[0] for x in b.steps]);self.assertEqual(b.objects['holder']['zone'],'hand');self.assertEqual(sum(x[0]=='choose_zone_card' for x in b.steps),1)
 def test_unwritten_explicit_two_seat_decline_and_empty_library(self):
  from revealed_library_permanent_entry_followers import UNWRITTEN
  for p in (0,1):
   b=board(UNWRITTEN,'ferocious_decline',p);b.run();self.assertEqual([x[4] for x in b.steps if x[0]=='choose_zone'],[1-p,p]);self.assertFalse(any(x[0]=='choose_zone_card' for x in b.steps));b=board(UNWRITTEN,'empty',p);b.run();self.assertFalse(any(x[0]=='choose_zone' for x in b.steps))
 def test_divergent_two_real_targets_and_independent_one_opponent_discount(self):
  from revealed_library_permanent_entry_followers import DIVERGENT
  b=board(DIVERGENT,'cross');b.run();self.assertEqual(b.cost('source'),[5,0,0,0,1,0]);self.assertEqual([x[1] for x in b.steps if x[0]=='choose_target'],['first','second']);self.assertEqual((b.objects['first']['zone'],b.objects['second']['zone']),('exile','exile'));self.assertEqual(b.wallet[0],[0]*6)
 def test_divergent_same_controller_has_actual_duplicate_copy_bindings(self):
  from revealed_library_permanent_entry_followers import DIVERGENT
  b=board(DIVERGENT,'same');b.run();self.assertEqual([x[7] for x in b.steps if x[0]=='bind_permanent_copy'],[0,1]);self.assertEqual(sum(o['name']=='Grizzly Bears' and o['zone']=='battlefield' and o['player']==0 for o in b.objects.values()),2);self.assertEqual(b.library[0],[])
 def test_divergent_lost_first_retains_real_second_no_padded_extra_ack(self):
  from revealed_library_permanent_entry_followers import DIVERGENT
  b=board(DIVERGENT,'lost_first',1);b.run();self.assertEqual((b.objects['first']['zone'],b.objects['second']['zone']),('hand','exile'));self.assertEqual([x[4] for x in b.steps if x[0]=='choose_zone'],[1,0]);self.assertIn('cast_response',[x[0] for x in b.steps]);self.assertIn('Second-target-lost',' '.join(m.GAPS[DIVERGENT]))

 def test_lost_ferocious_actual_response_target_is_queued_before_reveal(self):
  from revealed_library_permanent_entry_followers import UNWRITTEN
  for p in (0,1):
   b=board(UNWRITTEN,'lost_ferocious',p);b.run();ops=b.steps;target=next(i for i,x in enumerate(ops) if x[0]=='choose_target' and x[1]=='holder');zone=next(i for i,x in enumerate(ops) if x[0]=='choose_zone');response=next(i for i,x in enumerate(ops) if x[0]=='cast_response');self.assertLess(target,zone);self.assertLess(zone,response);self.assertEqual(sum(x[0]=='choose_target' for x in ops),1)
 def test_zero_mass_shuffle_retains_exact_multiset_without_order(self):
  from revealed_library_permanent_entry_followers import MASS
  for p in (0,1):
   b=board(MASS,'zero',p);b.run();self.assertFalse(b.ordered[p]);self.assertEqual(b.shuffles[p],1);self.assertFalse(any(x[0]=='assert_zone_card' and x[4]==p for x in b.steps));self.assertTrue(any(x[0]=='assert_zone_multiplicity' and x[4]==p and x[6]==2 for x in b.steps))
