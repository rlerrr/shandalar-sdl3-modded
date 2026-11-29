"""Normal self-contained discovery; exact records and independent paid/layer receipts."""
from pathlib import Path
from copy import deepcopy
import json,sys,unittest
S=Path(__file__).resolve().parent;R=next(p for p in S.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(S),str(R/'src/magic/tests/duel')]
import creature_base_characteristic_overrides_recipes as m
ROWS=ORACLE=None
def setUpModule():
 global ROWS,ORACLE
 from generate_cases import registry
 ROWS={r['name']:r for r in registry() if r['kind']!='internal'};ORACLE=json.loads((R/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];m.validate_witnesses(ORACLE,ROWS)
def board(c):
 n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==c);b=m.Board(c,n,(m.CONTROLS[c] if c in m.CONTROLS else m.FOLLOWER_CONTROLS[c])[:-2],0,ROWS,ORACLE);b.run();return b
def values(b,r,prop):return [x[5] for x in b.steps if x[0]=='assert_card' and x[1]==r and x[3]==prop]
class CharacteristicGuards(unittest.TestCase):
 def test_exact_released_normal_eight_only(self):
  self.assertEqual(set(m.MODES),{3173,3808,8247,9212,10935,11862,14155,14878,8818,8844,9551,12892,15603});self.assertEqual(len(m.profiles()['sources']),13)
  for n,p in m.profiles()['sources'].items():self.assertEqual(p,dict(oracle=ORACLE[n],registry=ROWS[n]));self.assertEqual(p['oracle']['layout'],'normal')
 def test_whole_clauses_cost_colors_and_type_loss_cannot_be_mutated(self):
  for c in m.MODES:
   n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==c);o=deepcopy(ORACLE[n]);o['oracle_text']+=' Unprinted clause.'
   with self.assertRaises(ValueError):m.classify(o,c)
   o=deepcopy(ORACLE[n]);o['mana_cost']='{0}'
   with self.assertRaises(ValueError):m.classify(o,c)
 def test_witness_full_record_and_registry_guard(self):
  for n in ('Wind Drake','Furnace Whelp','Prodigal Sorcerer','Arcbound Worker','Disenchant'):
   r=deepcopy(ROWS);r[n]['csvid']=-1
   with self.assertRaises(ValueError):m.validate_witnesses(ORACLE,r)
 def test_duplicate_unknown_variants_and_alias_substitution_rejected(self):
  o=ORACLE['Humble'];d=dict(family=m.FAMILY,version=2,params=m.classify(o,m.HUMBLE),oracle_text=o['oracle_text'],variants=['grounded_0']*2)
  with self.assertRaises(ValueError):m.spec(d,o)
  with self.assertRaises(ValueError):m.classify(ORACLE['Turn to Frog'],m.HUMBLE)
 def test_each_control_is_real_paid_source_and_both_default_pools_clear(self):
  for c in m.MODES:
   b=board(c);self.assertTrue(any(x[0]=='cast' and x[1]=='source' and x[5]==1 for x in b.steps));self.assertTrue(all(('set_mana','','','',p,0,0,0,k) in b.steps[:16] for p in (0,1) for k in range(6)));self.assertEqual(b.wallet,[m.ZERO,m.ZERO])
 def test_humble_changes_base_and_abilities_without_changing_drake_color_type(self):
  b=board(m.HUMBLE);self.assertIn(0,values(b,'victim','power'));self.assertIn(1,values(b,'victim','toughness'));self.assertEqual([x[5] for x in b.steps if x[0]=='block'],[1]);self.assertEqual(b.objects['victim']['zone'],'graveyard');self.assertEqual(b.damage['blocker'],0);self.assertEqual(b.life,[20,20]);self.assertEqual(b.types('victim'),{'Drake'});self.assertEqual(b.color('victim'),4)
 def test_turn_frog_actual_red_activation_and_blue_frog_then_restore(self):
  b=board(m.FROG);self.assertEqual([x[5] for x in b.steps if x[0]=='require_can_activate'],[1,0,1]);self.assertEqual(values(b,'victim','power'),[2,1,2,2]);self.assertEqual(b.types('victim'),{'Dragon'});self.assertEqual(b.color('victim'),16);self.assertTrue(any(x[0]=='assert_matching_permanents' and x[3]=='color' and x[5]==4 for x in b.steps));self.assertEqual(b.stats('victim'),(2,2))
 def test_dance_removes_tap_ability_replaces_types_and_gains_real_flying(self):
  b=board(m.DANCE);self.assertEqual([x[5] for x in b.steps if x[0]=='require_can_activate'],[1,0,1]);self.assertEqual([x[5] for x in b.steps if x[0]=='block'],[0]);self.assertEqual(b.life,[20,16]);self.assertEqual(b.stats('victim'),(1,1));self.assertEqual(b.types('victim'),{'Human'});self.assertTrue(any(x[0]=='assert_matching_permanents' and x[3]=='subtype_Illusion' and x[5]==1 for x in b.steps))
 def test_jest_targets_player_and_preserves_other_team_artifact(self):
  b=board(m.JEST);self.assertEqual([x[5] for x in b.steps if x[0]=='choose_player'],[1]);self.assertEqual(b.stats('own'),(2,2));self.assertEqual(b.objects['artifact']['zone'],'battlefield');self.assertEqual(values(b,'second','power'),[6,1,6]);self.assertEqual(b.color('victim'),16)
 def test_omni_changes_type_base_but_retains_actual_flying_color(self):
  b=board(m.OMNI);self.assertEqual([x[1] for x in b.steps if x[0]=='choose_target'],['victim']);self.assertEqual(b.tapped['source'],1);self.assertEqual([x[5] for x in b.steps if x[0]=='block'],[0]);self.assertEqual(b.life,[20,17]);self.assertEqual(b.stats('victim'),(2,2));self.assertEqual(b.types('victim'),{'Drake'});self.assertEqual(b.color('source'),12)
 def test_giga_real_earned_modular_counter_adds_to_base_seven(self):
  b=board(m.GIGA);self.assertEqual([x[1] for x in b.steps if x[0]=='cast'],['worker','source']);self.assertEqual(b.plus['worker'],1);self.assertIn(8,values(b,'worker','power'));self.assertEqual(b.stats('worker'),(1,1));self.assertEqual(b.stats('enemy'),(2,5));self.assertTrue(any(x[0]=='assert_card' and x[1]=='worker' and x[3]=='sick' and x[5]==1 for x in b.steps))
 def test_mirror_real_x_payment_team_and_all_types_then_expiry(self):
  b=board(m.MIRROR);self.assertEqual([x[5] for x in b.steps if x[0]=='choose_x'],[2]);self.assertEqual(values(b,'ally','power'),[6,2,6]);self.assertEqual(b.stats('source'),(1,1));self.assertEqual(b.types('source'),set(m.TYPE_SAMPLE));self.assertEqual(b.types('ally'),{'Elf'});self.assertEqual(b.stats('enemy'),(2,5))
 def test_humility_is_continuous_with_real_removal_not_a_seeded_flag(self):
  b=board(m.HUMILITY);self.assertEqual([x[1] for x in b.steps if x[0]=='cast'],['worker','source','remove']);self.assertEqual([x[5] for x in b.steps if x[0]=='require_can_activate'],[1,0,1]);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.plus['worker'],1);self.assertIn(2,values(b,'worker','power'));self.assertEqual(b.stats('worker'),(1,1));self.assertEqual(b.stats('enemy'),(6,6));self.assertFalse(b.humility_active)
 def test_no_generic_target_probes_setters_or_invented_effects(self):
  forbidden={'set_counter','set_life','set_poison','set_energy','can_target_creature','bind_internal_effect','choose_mode','suspend_haste'}
  for c in m.MODES:
   a=board(c);b=board(c);self.assertEqual((a.setup,a.steps),(b.setup,b.steps));self.assertFalse(any(x[0] in forbidden for x in a.steps));self.assertFalse(any(x[0]=='choose_dialog' for x in a.steps))
 def test_all_successful_ordinary_casts_use_their_actual_own_main_turn(self):
  for c in m.MODES:
   b=board(c);turn=0
   for x in b.steps:
    if x[0]=='turn':turn=x[4]
    if x[0]=='advance_turn':turn=1-turn
    if x[0]=='cast' and x[5]==1 and any(t in ORACLE[b.objects[x[1]]['name']]['type_line'] for t in ('Creature','Enchantment','Artifact','Sorcery')):self.assertEqual(turn,b.owners[x[1]])
 def test_full_matrix_mirrored_except_explicit_AI_zero_strategy_hold(self):
  self.assertEqual(sum(len(v) for c,x in m.MODES.items() if c in m.PILOT_IDS for v in x.values()),161)
  for c,v in ((c,m.MODES[c]) for c in m.PILOT_IDS):self.assertEqual(tuple(x for x in v[0] if x!='human_zero'),v[1]);self.assertIn('replay',v[0])
  self.assertIn('human_zero',m.MODES[m.MIRROR][0]);self.assertNotIn('human_zero',m.MODES[m.MIRROR][1])
 def test_every_matrix_body_deterministic_no_setters_generic_probe_or_illegal_ordinary_turn(self):
  for c in m.MODES:
   n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==c)
   for v in m.variants({'csvid':c}):
    mode,p=v.rsplit('_',1);args=(c,n,mode,int(p),ROWS,ORACLE);a=m.Board(*args);a.run();b=m.Board(*args);b.run();self.assertEqual((a.setup,a.steps),(b.setup,b.steps));turn=int(p)
    for x in a.steps:
     self.assertNotIn(x[0],('set_counter','set_life','set_poison','set_energy','can_target_creature','bind_internal_effect','choose_mode'))
     if x[0]=='capture':captured_turn=turn
     if x[0]=='restore':turn=captured_turn
     if x[0]=='turn':turn=x[4]
     if x[0]=='advance_turn':turn=1-turn
     if x[0] in ('cast','cast_response') and x[5]==1 and any(t in ORACLE[a.objects[x[1]]['name']]['type_line'] for t in ('Creature','Enchantment','Artifact','Sorcery')):self.assertEqual(turn,a.owners[x[1]],(c,v,x))
 def test_changeling_type_CDA_is_not_removed_by_later_ability_loss_alone(self):
  b=m.Board(m.HUMBLE,'Humble','changeling_types',0,ROWS,ORACLE);b.run();self.assertEqual(b.types('victim'),set(m.TYPE_SAMPLE));checks=[x[5] for x in b.steps if x[0]=='assert_matching_permanents' and x[7]==ROWS['Turtleshell Changeling']['csvid'] and x[3]=='subtype_Dragon'];self.assertEqual(checks,[1,1,1])
 def test_giga_source_leaves_after_real_fee_but_worker_remains_valid_target(self):
  b=m.Board(m.GIGA,'Gigantomancer','source_leaves',0,ROWS,ORACLE);b.run();self.assertEqual(b.objects['source']['zone'],'hand');self.assertEqual(b.objects['seal']['zone'],'graveyard');self.assertIn(8,values(b,'worker','power'));self.assertEqual(b.stats('worker'),(1,1));self.assertTrue(any(x[0]=='assert_stack' and x[5]==2 for x in b.steps));self.assertFalse(any(x[0] in ('activate_response','cast_response') for x in b.steps))
 def test_later_entry_is_unaffected_by_snapshot_player_spell(self):
  b=m.Board(m.JEST,"Polymorphist's Jest",'late_entry',0,ROWS,ORACLE);b.run();self.assertEqual(b.stats('later'),(1,2));self.assertEqual(b.types('later'),{'Human'});self.assertNotIn('later',b.type_effects);self.assertEqual([x[1] for x in b.steps if x[0]=='cast'],['source','later'])
 def test_human_zero_actual_mirror_action_reaches_real_zero_toughness_deaths(self):
  b=m.Board(m.MIRROR,'Mirror Entity','human_zero',0,ROWS,ORACLE);b.run();self.assertEqual([x[5] for x in b.steps if x[0]=='choose_x'],[0]);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['ally']['zone'],'graveyard');self.assertEqual(b.objects['enemy']['zone'],'battlefield');self.assertFalse(any(x[0]=='set_counter' for x in b.steps))
 def test_unique_hybrid_godhead_cost_and_other_source_exclusion(self):
  b=board(m.GODHEAD);self.assertEqual(b.cost('source'),[0,0,5,0,0,0]);self.assertFalse(any(x[0] in ('choose_dialog','choose_payment') for x in b.steps));self.assertIn(4,values(b,'source','power'));self.assertIn(2,values(b,'worker','power'));self.assertEqual(b.stats('worker'),(1,1));self.assertEqual(b.stats('ally'),(6,6));self.assertEqual(b.life,[20,16]);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual([x[1] for x in b.steps if x[0]=='cast'],['worker','source','remove'])
 def test_biomass_has_one_callback_x_after_unique_colored_hybrid_fee(self):
  b=board(m.BIOMASS);self.assertEqual(b.cost('source'),[2,0,2,0,0,0]);self.assertEqual([x[5] for x in b.steps if x[0]=='choose_x'],[2]);self.assertFalse(any(x[0] in ('choose_dialog','choose_payment') for x in b.steps));self.assertIn(3,values(b,'worker','power'));self.assertEqual(values(b,'ally','power'),[6,6,2,6]);self.assertEqual(b.stats('enemy'),(2,5));self.assertEqual(b.plus['worker'],1);self.assertEqual(b.wallet,[m.ZERO,m.ZERO])
 def test_serendib_printed_blue_cast_not_alias_black_cost(self):
  b=board(m.SERENDIB);self.assertEqual(b.cost('source'),[1,0,2,0,0,0]);self.assertEqual(b.tapped['source'],1);self.assertIn(0,values(b,'victim','power'));self.assertEqual([x[5] for x in b.steps if x[0]=='block'],[0]);self.assertEqual(b.life,[20,20]);self.assertEqual(b.types('victim'),{'Drake'});self.assertEqual(b.color('victim'),4)
 def test_tusks_green_elephant_is_separate_from_blue_frog(self):
  b=board(m.TUSKS);self.assertEqual([x[5] for x in b.steps if x[0]=='require_can_activate'],[1,0,1]);self.assertTrue(any(x[0]=='assert_matching_permanents' and x[3]=='color' and x[5]==8 for x in b.steps));self.assertTrue(any(x[0]=='assert_matching_permanents' and x[3]=='subtype_Elephant' and x[5]==1 for x in b.steps));self.assertEqual(b.color('victim'),16);self.assertEqual(b.stats('victim'),(2,2))
 def test_full_five_followers_have_105_variants_with_explicit_human_choice_holds(self):
  self.assertEqual(set(m.FOLLOWER_MATRIX),{8818,8844,9551,12892,15603});self.assertEqual(sum(len(v) for x in m.FOLLOWER_MODES.values() for v in x.values()),105)
  self.assertNotIn('multiple_vectors',m.FOLLOWER_MODES[m.GODHEAD][1]);self.assertNotIn('multiple_vectors',m.FOLLOWER_MODES[m.BIOMASS][1]);self.assertNotIn('human_zero',m.FOLLOWER_MODES[m.BIOMASS][1])
 def test_hybrid_multiple_vector_intent_is_before_biomass_x_and_uses_real_fee(self):
  for c,n,fee in ((m.GODHEAD,'Godhead of Awe',[0,0,3,0,0,2]),(m.BIOMASS,'Biomass Mutation',[2,0,1,1,0,0])):
   b=m.Board(c,n,'multiple_vectors',0,ROWS,ORACLE);b.run();self.assertEqual(b.cost('source'),fee);choices=[x[0] for x in b.steps if x[0] in ('choose_payment','choose_x')];self.assertEqual(choices,['choose_payment']+(['choose_x'] if c==m.BIOMASS else []));self.assertTrue(any(x[0]=='assert_mana' and x[5]>0 for x in b.steps));self.assertEqual(b.wallet,[m.ZERO,m.ZERO]);self.assertTrue(all(set(x)=={'op','player','value'} for x in m.operations(b.steps) if x['op']=='choose_payment'))
 def test_serendib_no_other_creature_is_a_clean_target_availability_board(self):
  b=m.Board(m.SERENDIB,'Serendib Sorcerer','no_other_creature',0,ROWS,ORACLE);b.run();self.assertEqual([r for r,o in b.objects.items() if b.alive(r) and b.creature(r)],['source']);self.assertEqual([x[5] for x in b.steps if x[0]=='require_can_activate'],[0]);self.assertFalse(any(x[0]=='activate' for x in b.steps));self.assertTrue(any(x[0]=='assert_card' and x[1]=='source' and x[3]=='sick' and x[5]==0 for x in b.steps))
 def test_tusks_removes_static_deathtouch_in_real_completed_combat(self):
  b=m.Board(m.TUSKS,'Gift of Tusks','deathtouch_loss',0,ROWS,ORACLE);b.run();self.assertEqual(b.objects['victim']['name'],'Typhoid Rats');self.assertEqual(b.objects['victim']['zone'],'battlefield');self.assertEqual(b.objects['blocker']['zone'],'battlefield');self.assertEqual(b.stats('victim'),(1,1));self.assertEqual(b.damage,{});self.assertEqual(b.life,[20,20]);self.assertTrue(any(x[0]=='end_combat' for x in b.steps))
