"""Ordinary discovery: pinned records, real actions, logical metrics and riders."""
import ast,copy,importlib.util,inspect,sys,textwrap,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel').is_dir());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
spec=importlib.util.spec_from_file_location('_guarded_hand_counted_stats',HERE/'hand_counted_stat_effects_recipes.py');m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
class Contract(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.p=m.pins();cls.o={n:r['oracle'] for g in ('sources','witnesses') for n,r in cls.p[g].items()};cls.rows={n:r['registry'] for g in ('sources','witnesses') for n,r in cls.p[g].items()}
 def scene(self,cid,mode='base',p=0):
  row=next(r['registry'] for r in self.p['sources'].values() if r['registry']['csvid']==cid);b=m.Scene(row,p,mode,self.rows,self.o);b.play();return b
 def declaration(self,cid):
  p=next(r for r in self.p['sources'].values() if r['registry']['csvid']==cid);s=dict(csvid=cid,mana_cost=p['oracle']['mana_cost']);return p,dict(family=m.FAMILY,version=2,params=s,oracle_text=p['oracle']['oracle_text'],variants=m.variants(s))
 def test_exact_pilot_ids(self):self.assertEqual(m.PILOT_IDS,{7597,4025,7689,8199,2967,7692,7752,11510});self.assertEqual(len(self.p['sources']),18)
 def test_whole_oracle_guard(self):
  p,d=self.declaration(m.SORAMARO);o=copy.deepcopy(p['oracle']);o['oracle_text']=o['oracle_text'].splitlines()[0]
  with self.assertRaises(ValueError):m.spec(d,o)
 def test_full_record_type_guard(self):
  p,d=self.declaration(m.DREAD);o=copy.deepcopy(p['oracle']);o['keywords']=[]
  with self.assertRaises(ValueError):m.spec(d,o)
 def test_printed_cost_guard(self):
  p,d=self.declaration(m.CRAWLER);d['params']['mana_cost']='{1}'
  with self.assertRaises(ValueError):m.spec(d,p['oracle'])
 def test_distinct_explicit_variants(self):
  p,d=self.declaration(m.ARMOR)
  for variants in ([d['variants'][0]]*2,['fake_history_0']):
   d['variants']=variants
   with self.assertRaises(ValueError):m.spec(d,p['oracle'])
 def test_both_actors_every_mode(self):
  for cid in m.MODES:
   for mode in m.MODES[cid]:self.assertEqual({p for mm,p in m.mode_seats(cid) if mm==mode},{0} if cid==m.KEFNET and mode in m.HUMAN_OPTIONAL else {0,1})
 def test_witness_guard(self):
  o=copy.deepcopy(self.o);o['Giant Spider']['toughness']='1'
  with self.assertRaises(ValueError):m.validate_witnesses(o,self.rows)
 def test_adamaro_opponent_hand_and_own_foil(self):
  self.assertEqual(self.scene(m.ADAMARO).pt('source'),[3,3]);self.assertEqual(self.scene(m.ADAMARO,'own_draw').pt('source'),[3,3]);self.assertEqual(self.scene(m.ADAMARO,'foe_draw').pt('source'),[6,6])
 def test_adamaro_empty_opponent_is_death(self):self.assertEqual(self.scene(m.ADAMARO,'empty_opponent').cards['source'][2],'graveyard')
 def test_multani_both_hands(self):
  self.assertEqual(self.scene(m.MULTANI).pt('source'),[4,4]);self.assertEqual(self.scene(m.MULTANI,'own_draw').pt('source'),[7,7]);self.assertEqual(self.scene(m.MULTANI,'foe_draw').pt('source'),[7,7])
 def test_shroud_both_actors_plus_legal_foil(self):
  b=self.scene(m.MULTANI,'shroud');qs=[s for s in b.steps if s[0]=='can_target_creature'];self.assertEqual([s[5] for s in qs],[0,1,0,1]*2)
 def test_twice_own_hand_and_opposing_foil(self):
  self.assertEqual(self.scene(m.MASUMARO).pt('source'),[2,2]);self.assertEqual(self.scene(m.MASUMARO,'foe_draw').pt('source'),[2,2]);self.assertEqual(self.scene(m.MASUMARO,'own_draw').pt('source'),[8,8])
 def test_dread_exact_affine_and_lethal_draw(self):
  for mode,pt in (('base',[5,5]),('zero_hand',[9,9]),('two_hand',[1,1])):self.assertEqual(self.scene(m.DREAD,mode).pt('source'),pt)
  self.assertEqual(self.scene(m.DREAD,'own_draw').cards['source'][2],'graveyard')
 def test_real_counter_layer_persists_cleanup(self):
  b=self.scene(m.MASUMARO,'counter_layer');self.assertEqual(b.pt('source'),[3,3]);self.assertEqual(b.counters['source'],1);self.assertEqual(sum(s[0]=='cast' and s[1]=='layer' for s in b.steps),2);self.assertEqual(sum(s[0]=='cleanup' for s in b.steps),2)
 def test_real_temporary_layer_expires(self):
  b=self.scene(m.MASUMARO,'pump_layer');self.assertEqual(b.pt('source'),[2,2]);self.assertFalse(b.temporary);self.assertTrue(any(s[0]=='require_card' and s[3]=='power' and s[5]==5 for s in b.steps))
 def test_armor_foreign_host_uses_aura_controller_hand(self):
  b=self.scene(m.ARMOR,'foreign_host');self.assertEqual(b.cards['host'][1],1);self.assertEqual(b.pt('host'),[3,3]);self.assertEqual(b.hand_count(0),1);self.assertEqual(b.hand_count(1),3)
 def test_armor_departure_and_counter_layer(self):
  b=self.scene(m.ARMOR,'aura_removed');self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(b.pt('host'),[2,2]);self.assertEqual(self.scene(m.ARMOR,'counter_layer').pt('host'),[4,4])
 def test_meishin_all_creatures_toughness_unchanged(self):
  b=self.scene(m.MEISHIN,'global_scope');self.assertEqual(b.pt('own_creature'),[1,2]);self.assertEqual(b.pt('foe_creature'),[2,3]);self.assertEqual(b.pt('own_zero'),[-1,2]);self.assertEqual(b.pt('foe_zero'),[-1,2])
 def test_meishin_real_source_removal_restores_stats(self):
  b=self.scene(m.MEISHIN,'source_removed');self.assertEqual(b.pt('own_creature'),[2,2]);self.assertEqual(b.pt('foe_creature'),[3,3]);self.assertEqual(b.cards['removal'][2],'graveyard')
 def test_real_own_draw_loses_three_not_damage(self):
  b=self.scene(m.CRAWLER,'own_draw');self.assertEqual(b.life,[20,17]);self.assertEqual(b.pt('source'),[4,4]);self.assertEqual(b.cards['draw_spell'][2],'graveyard')
 def test_foe_draw_and_nondraw_return_have_no_crawler_loss(self):
  for mode in ('foe_draw','nondraw_return'):self.assertEqual(self.scene(m.CRAWLER,mode).life,[20,20])
  b=self.scene(m.CRAWLER,'nondraw_return');self.assertEqual(b.cards['returned'][2],'hand');self.assertEqual(b.pt('source'),[2,2])
 def test_zero_hand_state_based_death(self):
  for cid in (m.MASUMARO,m.CRAWLER):self.assertEqual(self.scene(cid,'zero_death').cards['source'][2],'graveyard')
 def test_soramaro_land_cost_then_draw(self):
  b=self.scene(m.SORAMARO,'paid_return');self.assertEqual(b.cards['land'][2],'hand');self.assertEqual(b.pt('source'),[3,3]);self.assertEqual(b.hand_count(0),3);self.assertEqual(len(b.zones[0]['library']),15);ops=[s[0] for s in b.steps];self.assertIn('activate',ops);self.assertIn('choose_target',ops)
 def test_soramaro_no_ready_producer_negative(self):
  for mode in ('insufficient_activation','foe_only_land'):
   b=self.scene(m.SORAMARO,mode);self.assertEqual(b.cards['land'][2],'battlefield');self.assertEqual(sum(s[0]=='activate' and s[5]==0 for s in b.steps),2);self.assertTrue(any(r[0]=='land' and r[4]==1 for r in b.setup))
 def test_flying_ground_vs_real_reach(self):
  a=self.scene(m.SORAMARO,'flying_ground');b=self.scene(m.SORAMARO,'flying_reach');self.assertEqual(a.life[1],19);self.assertEqual(a.cards['source'][2],'battlefield');self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(b.damage['blocker'],1)
 def test_trample_real_small_blocker_and_spill(self):
  b=self.scene(m.DREAD,'trample');self.assertEqual(b.life[1],17);self.assertEqual(b.cards['blocker'][2],'graveyard');self.assertEqual(b.damage['source'],2);self.assertEqual(sum(s[0]=='combat_damage' for s in b.steps),2)
 def test_exact_short_cast_and_countered_actions(self):
  for cid in m.MODES:
   b=self.scene(cid,'short_mana');self.assertEqual(b.cards['source'][2],'hand');self.assertFalse(any(s[0].startswith('choose_') for s in b.steps));b=self.scene(cid,'countered');self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(b.life,[20,20])
 def test_creatures_use_actual_cast_not_raw_callback_preflight(self):
  for cid in m.MODES:
   b=self.scene(cid)
   if 'Creature' in self.o[b.name]['type_line']:self.assertFalse(any(s[0]=='require_can_cast' and s[1]=='source' for s in b.steps))
   self.assertEqual(sum(s[0]=='cast' and s[1]=='source' and s[5]==1 for s in b.steps),2);self.assertTrue(any(s[0]=='require_card' and s[1]=='source' and s[3]=='in_hand' and s[5]==0 for s in b.steps))
 def test_no_fake_setters_or_attack_flags(self):
  for cid in m.MODES:
   for mode,p in m.mode_seats(cid):
    b=self.scene(cid,mode,p);self.assertFalse(any(s[0].startswith('set_') and s[0]!='set_mana' for s in b.steps));self.assertTrue(all(r[4] in (0,1) for r in b.setup));self.assertEqual(b.steps[-1][0],'assert_recorded_state')
 def test_positive_require_guard_precedes_dependent_actions(self):
  b=self.scene(m.CRAWLER,'own_draw');i=next(i for i,s in enumerate(b.steps) if s[0]=='require_card' and s[1]=='source' and s[3]=='power');j=next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='draw_spell');self.assertLess(i,j)
 def test_explicit_dictionary_iteration_not_set_serialization(self):
  tree=ast.parse(inspect.getsource(m));self.assertFalse(any(isinstance(n,ast.For) and isinstance(n.iter,(ast.Set,ast.SetComp)) for n in ast.walk(tree)));self.assertEqual(m.MODES[m.ARMOR],m.COMMON+('foreign_host','pump_layer','counter_layer','aura_removed'))


class OptionalSecondTargetContract(unittest.TestCase):
 setUpClass=classmethod(Contract.setUpClass.__func__)
 scene=Contract.scene
 def test_armor_stops_after_host_before_cast_both_actors(self):
  for p in (0,1):
   b=self.scene(m.ARMOR,'counter_layer',p);cs=[i for i,s in enumerate(b.steps) if s[0]=='choose_cancel_target'];self.assertEqual(len(cs),2)
   for i in cs:self.assertEqual(b.steps[i][4],p);self.assertEqual(b.steps[i-1][0:2],('choose_target','host'));self.assertEqual(b.steps[i+1][0:2],('cast','layer'))
   self.assertEqual(b.counters,{'host':1});self.assertNotIn('host_foil',b.counters)
 def test_single_legal_masumaro_target_has_no_extra_input(self):
  for p in (0,1):self.assertFalse(any(s[0]=='choose_cancel_target' for s in self.scene(m.MASUMARO,'counter_layer',p).steps))


class FollowerContract(unittest.TestCase):
 setUpClass=classmethod(Contract.setUpClass.__func__)
 scene=Contract.scene
 def test_exact_ten_followers(self):self.assertEqual(set(m.MODES)-m.PILOT_IDS,{7624,7670,7682,13937,10182,3647,13247,16928,16953,17046})
 def test_descendant_strict_comparison_and_combat_life(self):
  self.assertEqual(self.scene(m.DESCENDANT,'equal_hand').pt('source'),[2,3]);self.assertEqual(self.scene(m.DESCENDANT,'greater_hand').pt('source'),[3,5]);self.assertEqual(self.scene(m.DESCENDANT,'combat_equal').life,[20,18]);self.assertEqual(self.scene(m.DESCENDANT,'combat_greater').life,[23,17]);self.assertEqual(self.scene(m.DESCENDANT,'noncombat_foil').life,[20,20])
 def test_kagemaro_actual_sacrifice_and_both_sides(self):
  b=self.scene(m.KAGEMARO,'paid_shrink');self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(b.pt('own_small'),[1,1]);self.assertEqual(b.pt('foe_small'),[-1,1]);self.assertEqual(b.pt('foe_large'),[5,5]);self.assertEqual(sum(s[0]=='activate' for s in b.steps),2)
 def test_kagemaro_lethal_shrink_and_cleanup(self):
  b=self.scene(m.KAGEMARO,'shrink_three');self.assertEqual(b.cards['own_small'][2],'graveyard');self.assertEqual(b.cards['foe_small'][2],'graveyard');self.assertEqual(b.pt('foe_large'),[3,3]);b=self.scene(m.KAGEMARO,'cleanup');self.assertEqual(b.pt('own_small'),[2,2]);self.assertFalse(b.vectors)
 def test_kagemaro_no_fabricated_activation_response(self):
  self.assertFalse(any(s[0]=='cast_response' for s in self.scene(m.KAGEMARO,'paid_shrink').steps));self.assertIn('pending draw-response',str(m.GAPS[m.KAGEMARO]))
 def test_kiyomaro_actual_vigilance_and_six_seven_life(self):
  a=self.scene(m.KIYOMARO,'vigilance_three');b=self.scene(m.KIYOMARO,'vigilance_four');self.assertTrue(any(s[0]=='assert_card' and s[3]=='tapped' and s[5]==1 for s in a.steps));self.assertTrue(any(s[0]=='assert_card' and s[3]=='tapped' and s[5]==0 for s in b.steps));self.assertEqual(self.scene(m.KIYOMARO,'damage_six').life,[20,14]);self.assertEqual(self.scene(m.KIYOMARO,'damage_seven').life,[27,13])
 def test_kiyomaro_noncombat_source_damage_gains_seven(self):
  b=self.scene(m.KIYOMARO,'noncombat_gain');self.assertEqual(b.life,[27,20]);self.assertEqual(b.cards['fight_foil'][2],'graveyard');self.assertEqual(sum(s[0]=='cast' and s[1]=='fight_spell' for s in b.steps),2)
 def test_nyxathid_opponent_boundaries_no_unoffered_choice(self):
  self.assertEqual(self.scene(m.NYXATHID,'opponent_zero').pt('source'),[7,7]);self.assertEqual(self.scene(m.NYXATHID,'opponent_six').pt('source'),[1,1]);b=self.scene(m.NYXATHID,'opponent_seven');self.assertEqual(b.cards['source'][2],'graveyard');self.assertFalse(any(s[0]=='choose_player' for s in b.steps))
 def test_yeti_zero_power_fixed_toughness(self):self.assertEqual(self.scene(m.YETI,'zero_power').pt('source'),[0,4]);self.assertEqual(self.scene(m.YETI,'own_draw').pt('source'),[4,4])
 def test_strider_five_six_survival_death(self):self.assertEqual(self.scene(m.STRIDER,'five_hand').pt('source'),[1,1]);self.assertEqual(self.scene(m.STRIDER,'six_death').cards['source'][2],'graveyard')
 def test_lizard_zero_one_two_boundary(self):
  for mode,pt in (('zero_hand',[4,4]),('one_hand',[4,4]),('two_hand',[3,2])):self.assertEqual(self.scene(m.LIZARD,mode).pt('source'),pt)
 def test_hand_scaled_instants_zero_and_actual_response(self):
  self.assertEqual(self.scene(m.NIGHT_END,'zero_count').pt('mark'),[4,4]);b=self.scene(m.WARPED,'base');self.assertEqual(b.pt('mark'),[4,4]);self.assertTrue(any(s[0]=='require_card' and s[1]=='mark' and s[3]=='power' and s[5]==5 for s in b.steps));self.assertTrue(any(s[0]=='require_card' and s[1]=='mark' and s[3]=='toughness' and s[5]==3 for s in b.steps))
  for cid in (m.NIGHT_END,m.WARPED):
   b=self.scene(cid,'resolution_draw');self.assertEqual(b.cards['mark'][2],'graveyard');self.assertEqual(sum(s[0]=='cast_response' and s[1]=='draw_spell' for s in b.steps),2);self.assertEqual(b.cards['draw_spell'][2],'graveyard')
 def test_spell_target_loss_real_bounce_and_cleanup(self):
  for cid in (m.NIGHT_END,m.WARPED):
   b=self.scene(cid,'target_lost');self.assertEqual(b.cards['mark'][2],'hand');self.assertEqual(b.cards['response'][2],'graveyard');self.assertFalse(b.vectors)
 def test_kefnet_attack_and_block_restrictions_real_paths(self):
  b=self.scene(m.KEFNET,'attack_six');self.assertEqual(sum(s[0]=='attack' and s[5]==0 for s in b.steps),2);self.assertFalse(any(s[0]=='combat_damage' for s in b.steps));self.assertEqual(self.scene(m.KEFNET,'attack_seven').life,[20,15]);self.assertEqual(self.scene(m.KEFNET,'block_six').life,[18,20]);b=self.scene(m.KEFNET,'block_seven');self.assertEqual(b.cards['foe_attacker'][2],'graveyard');self.assertEqual(b.cards['source'][2],'battlefield')
 def test_kefnet_indestructible_real_murder(self):
  b=self.scene(m.KEFNET,'destroy');self.assertEqual(b.cards['source'][2],'battlefield');self.assertEqual(b.cards['removal'][2],'graveyard');self.assertEqual(sum(s[0]=='cast' and s[1]=='removal' for s in b.steps),2)
 def test_kefnet_human_optional_return_and_decline(self):
  a=self.scene(m.KEFNET,'draw_return');b=self.scene(m.KEFNET,'draw_decline');self.assertEqual(a.cards['land'][2],'hand');self.assertEqual(b.cards['land'][2],'battlefield');self.assertEqual(a.hand_count(0),3);self.assertEqual(b.hand_count(0),2);self.assertEqual(sum(s[0]=='choose_cancel_target' for s in b.steps),2)
 def test_kefnet_optional_policy_scope_is_explicit(self):
  for mode in m.HUMAN_OPTIONAL:self.assertEqual({p for mm,p in m.mode_seats(m.KEFNET) if mm==mode},{0})
  for p in (0,1):self.assertFalse(any(s[0]=='choose_target' for s in self.scene(m.KEFNET,'draw_no_land',p).steps))
if __name__=='__main__':unittest.main()
