"""Ordinary-discovery whole-record, legal action and independent receipt guards."""
import copy,importlib.util,sys,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel').is_dir());DUEL=ROOT/'src/magic/tests/duel';sys.path[:0]=[str(HERE),str(DUEL)]
_spec=importlib.util.spec_from_file_location('_guarded_counted_draw_recipe',HERE/'counted_draw_effect_spells_recipes.py');m=importlib.util.module_from_spec(_spec);sys.modules[_spec.name]=m;_spec.loader.exec_module(m)
class Contract(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.p=m.pins();cls.o={n:p['oracle'] for group in ('sources','witnesses') for n,p in cls.p[group].items()};cls.rows={n:p['registry'] for group in ('sources','witnesses') for n,p in cls.p[group].items()}
 def source(self,cid):return next((n,p) for n,p in self.p['sources'].items() if p['registry']['csvid']==cid)
 def scene(self,cid,mode,p=0):
  _,r=self.source(cid);b=m.Scene(r['registry'],p,mode,self.rows,self.o);b.play();return b
 def declaration(self,cid):
  n,p=self.source(cid);s=dict(csvid=cid,mana_cost=p['oracle']['mana_cost']);return p,dict(family=m.FAMILY,version=2,params=s,oracle_text=p['oracle']['oracle_text'],variants=m.variants(s))
 def test_exact_eight_reserved_pilots(self):self.assertEqual(m.PILOT_IDS,{11422,8034,9345,10209,13793,14622,18974,15282});self.assertEqual({r['registry']['csvid'] for r in self.p['sources'].values()},set(m.MODES));self.assertEqual(len(m.MODES),18)
 def test_both_actors_every_variant(self):
  for cid in m.MODES:
   for mode in m.MODES[cid]:self.assertEqual({p for mm,p in m.mode_seats(cid) if mm==mode},{0,1})
 def test_whole_oracle_rider_guard(self):
  p,d=self.declaration(m.VORTEX);bad=copy.deepcopy(p['oracle']);bad['oracle_text']='Target player draws two cards.'
  with self.assertRaises(ValueError):m.spec(d,bad)
 def test_other_oracle_field_guard(self):
  p,d=self.declaration(m.ZENITH);bad=copy.deepcopy(p['oracle']);bad['type_line']='Sorcery'
  with self.assertRaises(ValueError):m.spec(d,bad)
 def test_cost_guard(self):
  p,d=self.declaration(m.SPECTRUM);d['params']['mana_cost']='{U}'
  with self.assertRaises(ValueError):m.spec(d,p['oracle'])
 def test_explicit_distinct_variants(self):
  p,d=self.declaration(m.MELODY)
  for v in (['guessed_auto_type_0'],[d['variants'][0]]*2):
   d['variants']=v
   with self.assertRaises(ValueError):m.spec(d,p['oracle'])
 def test_complete_witness_identity_guard(self):
  bad=copy.deepcopy(self.o);bad['Bitterblossom']['type_line']='Enchantment'
  with self.assertRaises(ValueError):m.validate_witnesses(bad,self.rows)
 def test_zenith_zero_is_real_paid_draw_zero_self_shuffle(self):
  b=self.scene(m.ZENITH,'x_zero');self.assertEqual(b.fee(),[0,0,3,0,0,0]);self.assertEqual(len(b.zones[0]['hand']),1);self.assertEqual(b.cards['source'][2],'library');self.assertEqual(b.shuffles,[1,0]);self.assertEqual(sum(s[0]=='choose_x' and s[5]==0 for s in b.steps),2)
 def test_zenith_other_draws_but_owner_shuffles(self):
  b=self.scene(m.ZENITH,'target_other');self.assertEqual(len(b.zones[1]['hand']),4);self.assertEqual(len(b.zones[0]['hand']),1);self.assertEqual(b.shuffles,[1,0]);self.assertEqual(b.fee(),[3,0,3,0,0,0])
 def test_vortex_actual_prior_draws_not_fake_history(self):
  b=self.scene(m.VORTEX,'prior_three');self.assertEqual(b.life[1],15);self.assertEqual(len(b.zones[1]['hand']),6);self.assertEqual(sum(s[0]=='cast' and s[1]=='history' for s in b.steps),2);self.assertEqual(b.cards['history'][2],'graveyard')
 def test_vortex_own_target_and_actual_turn_reset(self):
  self.assertEqual(self.scene(m.VORTEX,'own_target').life,[18,20]);b=self.scene(m.VORTEX,'turn_reset');self.assertEqual(b.life[1],18);self.assertEqual(sum(s[0]=='advance_turn' for s in b.steps),4);self.assertEqual(sum(s[0]=='untap_step' for s in b.steps),4)
 def test_melody_actual_pick_and_single_subtype_dialog(self):
  for p in (0,1):
   b=self.scene(m.MELODY,'faerie',p);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[2,0,2,0]);self.assertEqual(sum(s[0]=='choose_target' and s[1]=='type_witness' and s[4]==p for s in b.steps),2)
 def test_melody_noncreature_kindred_is_counted(self):
  self.assertIn('Kindred',self.o['Bitterblossom']['type_line']);b=self.scene(m.MELODY,'both_permanent_types');self.assertEqual(len(b.zones[0]['hand']),3);self.assertEqual(b.cards['kindred'][2],'battlefield');self.assertEqual(b.cards['foe_sprite'][1],1)
 def test_melody_opposing_or_hand_type_witness_does_not_count(self):
  b=self.scene(m.MELODY,'opponent_only');self.assertEqual(len(b.zones[0]['hand']),1);b=self.scene(m.MELODY,'hand_witness');self.assertEqual(len(b.zones[0]['hand']),2);self.assertEqual(b.cards['type_witness'][2],'hand')
 def test_majesty_zero_and_actual_target_power(self):
  self.assertEqual(len(self.scene(m.MAJESTY,'power_zero').zones[0]['hand']),1);self.assertEqual(len(self.scene(m.MAJESTY,'power_two').zones[0]['hand']),3)
 def test_majesty_real_pump_then_cleanup(self):
  b=self.scene(m.MAJESTY,'pumped');self.assertEqual(len(b.zones[0]['hand']),6);self.assertEqual(b.pts['mark'],[2,2]);self.assertEqual(sum(s[0]=='cast_response' and s[1]=='response' for s in b.steps),2);self.assertTrue(any(s[0]=='assert_card' and s[1]=='mark' and s[3]=='power' and s[5]==5 for s in b.steps));self.assertEqual(sum(s[0]=='cleanup' for s in b.steps),2)
 def test_majesty_real_lost_target_fizzles_all_draw(self):
  b=self.scene(m.MAJESTY,'target_lost');self.assertEqual(len(b.zones[0]['hand']),2);self.assertEqual(b.cards['mark'][2],'hand');self.assertEqual(b.cards['response'][2],'graveyard');self.assertEqual(sum(s[0]=='resolve_response' for s in b.steps),2)
 def test_majesty_foe_only_uses_actual_cast_rejection(self):
  b=self.scene(m.MAJESTY,'foe_only');self.assertEqual(sum(s[0]=='cast' and s[5]==0 for s in b.steps),2);self.assertFalse(any(s[0]=='choose_target' for s in b.steps));self.assertEqual(b.cards['source'][2],'hand')
 def test_devotion_black_hybrid_and_other_seat_scope(self):
  for mode,n in [('zero',0),('single',1),('hybrid_three',3),('opponent_only',0),('foils',4)]:
   b=self.scene(m.SANGUI,mode);self.assertEqual(len(b.zones[0]['hand']),1+n);self.assertEqual(b.life[0],20-n)
  self.assertEqual(self.o['Nightveil Specter']['mana_cost'],'{U/B}{U/B}{U/B}')
 def test_revelation_separate_creature_and_ferocious_counts(self):
  for mode,n,gain in [('zero',0,0),('one_small',1,0),('ferocious_one',2,4),('ferocious_two',3,8),('opponent_only',0,0)]:
   b=self.scene(m.REVELATION,mode);self.assertEqual(len(b.zones[0]['hand']),1+n);self.assertEqual(b.life[0],20+gain)
 def test_revelation_actual_one_to_four_threshold(self):
  b=self.scene(m.REVELATION,'pump_boundary');self.assertEqual(b.life[0],24);self.assertEqual(len(b.zones[0]['hand']),3);self.assertEqual(b.pts['mark'],[1,1]);self.assertTrue(any(s[0]=='assert_card' and s[1]=='mark' and s[3]=='power' and s[5]==4 for s in b.steps))
 def test_artifact_draw_maximum_not_sum_and_opponent_exclusion(self):
  self.assertEqual(len(self.scene(m.MACHINE,'mixed_max').zones[0]['hand']),9)
  for mode in ('no_artifacts','zero','foe_only'):self.assertEqual(len(self.scene(m.MACHINE,mode).zones[0]['hand']),1)
 def test_artifact_maximum_removed_by_real_response(self):
  b=self.scene(m.MACHINE,'target_removed');self.assertEqual(b.cards['maximum'][2],'graveyard');self.assertEqual(len(b.zones[0]['hand']),1);self.assertEqual(b.cards['response'][2],'graveyard');self.assertEqual(sum(s[0]=='cast_response' for s in b.steps),2)
 def test_spectrum_real_color_count_and_discard_as_much_as_possible(self):
  for mode,hand,picks in [('one_color',0,1),('two_colors',0,2),('three_colors',1,2),('four_colors',2,2),('old_hand',1,2)]:
   b=self.scene(m.SPECTRUM,mode);self.assertEqual(len(b.zones[0]['hand']),hand);self.assertEqual(sum(s[0]=='choose_zone_card' for s in b.steps),picks*2)
 def test_spectrum_human_calibrated_generic_color_clicks(self):
  for mode,colors in [('one_color',[]),('two_colors',[4,4,4]),('three_colors',[3,3,4]),('four_colors',[1,3,4])]:
   b=self.scene(m.SPECTRUM,mode);self.assertEqual([s[8] for s in b.steps if s[0]=='choose_mana'],colors*2);self.assertEqual(sum(b.fee()),4)
 def test_spectrum_ai_has_no_forced_mana_or_discard_identity(self):
  for mode in ('one_color','two_colors','three_colors','four_colors','old_hand'):
   b=self.scene(m.SPECTRUM,mode,1);self.assertFalse(any(s[0] in ('choose_mana','choose_zone_card') for s in b.steps));self.assertTrue(all(b.cards[r][0]=='Forest' for r in b.zones[1]['hand']))
 def test_countered_spell_has_no_draw_life_or_shuffle_effect(self):
  for cid in m.MODES:
   b=self.scene(cid,'countered');self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(b.shuffles,[0,0]);self.assertEqual(b.life,[20,20]);self.assertEqual(sum(s[0]=='resolve_response' for s in b.steps),2)
 def test_short_printed_pip_is_actual_cast_rejection_without_choices(self):
  for cid in m.MODES:
   b=self.scene(cid,'short_mana');self.assertEqual(b.cards['source'][2],'hand');self.assertEqual(sum(s[0]=='cast' and s[5]==0 for s in b.steps),2);self.assertFalse(any(s[0].startswith('choose_') for s in b.steps))
 def test_no_fake_history_counters_callback_or_attack_flags(self):
  for cid in m.MODES:
   for mode,p in m.mode_seats(cid):
    b=self.scene(cid,mode,p);self.assertFalse(any(s[0].startswith('set_') and s[0]!='set_mana' for s in b.steps));self.assertTrue(all(s[2]!=m.ZONE['library'] or s[3]!=self.source(cid)[1]['registry']['csvid'] for s in b.setup))
 def test_every_world_has_safe_library_bound_and_actual_replay(self):
  for cid in m.MODES:
   b=self.scene(cid,m.MODES[cid][0]);self.assertEqual(sum(s[0]=='capture' for s in b.steps),1);self.assertEqual(sum(s[0]=='restore' for s in b.steps),1);self.assertEqual(b.steps[-1][0],'assert_recorded_state');self.assertFalse(any(s[0]=='resolve_duel_result' for s in b.steps))


class FollowerContract(unittest.TestCase):
 setUpClass=classmethod(Contract.setUpClass.__func__)
 source=Contract.source
 scene=Contract.scene
 def test_exact_frozen_followers(self):self.assertEqual(set(m.MODES)-m.PILOT_IDS,{8176,9518,12195,3015,5962,3575,4240,19303,16209,15398})
 def test_biomantic_two_distinct_owners_and_single_actual_target_intent(self):
  b=self.scene(m.BIOMANTIC,'blue_two');self.assertEqual(len(b.zones[0]['hand']),4);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_player'],[0,0]);self.assertEqual(b.fee(),[4,0,3,0,0,0]);self.assertEqual(self.scene(m.BIOMANTIC,'green_two').fee(),[4,0,0,3,0,0])
 def test_biomantic_reverse_and_noncreature_foils(self):
  for mode in ('reverse_first','noncreature_foils'):self.assertEqual(len(self.scene(m.BIOMANTIC,mode).zones[0]['hand']),4)
  self.assertEqual(len(self.scene(m.BIOMANTIC,'zero').zones[0]['hand']),1)
 def test_biomantic_real_one_legal_rejects_cast(self):
  b=self.scene(m.BIOMANTIC,'one_legal');self.assertEqual(b.cards['source'][2],'hand');self.assertEqual(sum(s[0]=='cast' and s[5]==0 for s in b.steps),2);self.assertFalse(any(s[0]=='choose_player' for s in b.steps))
 def test_dream_discard_amounts_are_real_paid_Mind_Rot(self):
  for mode,amount in (('one',1),('two',2)):
   b=self.scene(m.DREAM,mode);self.assertEqual(len(b.zones[0]['hand']),1+amount);self.assertEqual(b.cards['history'][2],'graveyard');self.assertEqual(sum(s[0]=='cast' and s[1]=='history' for s in b.steps),2);self.assertEqual(sum(s[0]=='prepare_graveyard_abilities' for s in b.steps),2)
 def test_dream_own_cycle_does_not_count_for_opponent(self):
  b=self.scene(m.DREAM,'own_only');self.assertEqual(b.cards['own_cycle'][2],'graveyard');self.assertEqual(len(b.zones[0]['hand']),2);self.assertEqual(len(b.zones[1]['hand']),1);self.assertEqual(sum(s[0]=='activate_hand' for s in b.steps),2)
 def test_dream_native_turn_reset_has_no_history_setter(self):
  b=self.scene(m.DREAM,'turn_reset');self.assertEqual(len(b.zones[0]['hand']),1);self.assertEqual(sum(s[0]=='advance_turn' for s in b.steps),4);self.assertFalse(any('trap' in s[0] or 'history' in s[0] for s in b.steps))
 def test_grim_counts_only_own_creature_cards_including_artifact(self):
  for mode,n in (('zero',0),('one',1),('three',3),('typed_foils',1),('foe_only',0)):self.assertEqual(len(self.scene(m.GRIM,mode).zones[0]['hand']),1+n)
 def test_nature_owner_asymmetry(self):
  b=self.scene(m.NATURE,'asymmetric');self.assertEqual([len(b.zones[q]['hand']) for q in (0,1)],[2,4]);self.assertEqual([len(b.zones[q]['graveyard']) for q in (0,1)],[3,4])
 def test_watch_actual_three_declarations_and_opponent_turn(self):
  b=self.scene(m.WATCH,'three');self.assertEqual(len(b.zones[0]['hand']),4);self.assertEqual(sum(s[0]=='attack' for s in b.steps),6);self.assertEqual(sum(s[0]=='advance_turn' for s in b.steps),4);self.assertEqual(self.scene(m.WATCH,'opponent_attack').attacker,1)
 def test_watch_real_tap_foil_and_blocker_boundary(self):
  b=self.scene(m.WATCH,'tapped_foil');self.assertEqual(sum(s[0]=='activate' and s[1]=='tap_tool' for s in b.steps),2);self.assertEqual(len(b.zones[0]['hand']),1);b=self.scene(m.WATCH,'blockers_boundary');self.assertEqual(sum(s[0]=='begin_blockers' for s in b.steps),2)
 def test_theft_tapped_intersection_automatic_opponent_target(self):
  for cid in (m.THEFT,m.ARROWS):
   b=self.scene(cid,'typed_foils');self.assertEqual(len(b.zones[0]['hand']),2);self.assertFalse(any(s[0]=='choose_player' for s in b.steps));self.assertEqual(len(self.scene(cid,'three').zones[0]['hand']),4)
 def test_theft_actual_response_removes_tapped_creature(self):
  for cid in (m.THEFT,m.ARROWS):
   b=self.scene(cid,'target_removed');self.assertEqual(b.cards['tapped0'][2],'hand');self.assertEqual(b.cards['response'][2],'graveyard');self.assertEqual(len(b.zones[0]['hand']),1);self.assertEqual(sum(s[0]=='resolve_response' for s in b.steps),2)
 def test_camaraderie_gain_draw_and_temporary_stat_lifecycle(self):
  b=self.scene(m.CAMARADERIE,'cleanup');self.assertEqual(b.life,[23,20]);self.assertEqual(len(b.zones[0]['hand']),4);self.assertEqual(b.pts['own0'],[0,2]);self.assertEqual(b.pts['foe'],[2,2]);self.assertTrue(any(s[0]=='assert_card' and s[1]=='own0' and s[3]=='power' and s[5]==1 for s in b.steps));self.assertEqual(sum(s[0]=='cleanup' for s in b.steps),2)
 def test_inventory_exact_name_and_real_second_cast_rebind(self):
  self.assertEqual(len(self.scene(m.INVENTORY,'three').zones[0]['hand']),5);self.assertEqual(len(self.scene(m.INVENTORY,'foe_only').zones[0]['hand']),2);b=self.scene(m.INVENTORY,'two_casts');self.assertEqual(len(b.zones[0]['hand']),6);self.assertEqual(sum(s[0]=='bind_hand_copy' for s in b.steps),2);self.assertEqual(b.cards['second'][2],'graveyard')
 def test_painful_truths_real_color_cardinality_and_life(self):
  for mode,n in (('one_color',1),('two_colors',2),('three_colors',3),('duplicate_color',2),('colorless_generic',1)):
   b=self.scene(m.TRUTHS,mode);self.assertEqual(b.life[0],20-n);self.assertEqual(len(b.zones[0]['hand']),1+n)
 def test_painful_human_generic_choices_exclude_printed_black(self):
  b=self.scene(m.TRUTHS,'three_colors');self.assertEqual([s[8] for s in b.steps if s[0]=='choose_mana'],[2,4,2,4]);self.assertFalse(any(s[0]=='choose_mana' for s in self.scene(m.TRUTHS,'three_colors',1).steps))


class DeterministicReceiptContract(unittest.TestCase):
 setUpClass=classmethod(Contract.setUpClass.__func__)
 source=Contract.source
 scene=Contract.scene
 def test_exact_frozen_multi_tap_receipt_order(self):
  for cid in (m.THEFT,m.ARROWS):
   for p in (0,1):
    for mode,expected in (('three',['tapped1','tapped0','tapped2']),('typed_foils',['tapped_artifact','tapped0','own_tapped'])):
     b=self.scene(cid,mode,p);actual=[s[1] for s in b.steps if s[0]=='assert_card' and s[3]=='tapped'];self.assertEqual(actual,expected*3)
 def test_no_direct_unordered_set_receipt_iteration(self):
  import ast,inspect,textwrap
  tree=ast.parse(textwrap.dedent(inspect.getsource(m.ExpandedScene.receipt)))
  self.assertFalse(any(isinstance(n,ast.For) and isinstance(n.iter,ast.Attribute) and n.iter.attr=='tapped' for n in ast.walk(tree)))
if __name__=='__main__':unittest.main()
