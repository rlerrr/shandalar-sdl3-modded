"""Normal discovery from real staged profile/Oracle and immutable live helpers."""
from pathlib import Path
import sys,json,copy,unittest
sys.dont_write_bytecode=True
ROOT=next(p for p in Path(__file__).resolve().parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());LIVE=ROOT/'src/magic/tests/duel'
if str(LIVE) not in sys.path:sys.path.append(str(LIVE))
import mass_temporary_creature_modifiers_recipes as m
class ModifierContracts(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'};cls.o=json.loads((m.PROFILE.parent/'oracle.json').read_bytes())['cards']
 def case(self,cid,variant):
  n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==cid);p=m.classify(self.o[n],cid);d=dict(family=m.FAMILY,version=2,params=p,oracle_text=self.o[n]['oracle_text']);m.spec(d,self.o[n]);return m.expand(n,cid,d,p,[variant],self.rows,self.o)[0]
 def has(self,c,op,**v):return dict(op=op,**v) in c['steps']
 def last(self,c,op,**v):
  matches=[s for s in c['steps'] if s['op']==op and all(s.get(k)==x for k,x in v.items())];self.assertTrue(matches,(op,v));return matches[-1]['value']
 def pt(self,c,ref,p,t):self.assertEqual(p,self.last(c,'assert_card',ref=ref,property='power'));self.assertEqual(t,self.last(c,'assert_card',ref=ref,property='toughness'))
 def zone(self,c,n,who,z,count):self.assertEqual(count,self.last(c,'assert_zone_multiplicity',player=who,zone=z,index=self.rows[n]['csvid']))
 def test_full_identity_and_changed_binding_fail_closed(self):
  m.validate_witnesses(self.o,self.rows)
  for n in m.profiles()['sources']:
   r=copy.deepcopy(self.o[n]);r['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(r)
  rows=copy.deepcopy(self.rows);rows['Stampede']['handler']='card_dummy'
  with self.assertRaises(ValueError):m.validate_witnesses(self.o,rows)
 def test_no_unqualified_ai_x_or_unknown_shapes(self):
  for v in ('effect_1','cleanup_1','x1_1'):
   with self.assertRaises(ValueError):self.case(4694,v)
  p=m.classify(self.o['Battle Frenzy']);d=dict(family=m.FAMILY,version=2,params=dict(p,printed_cost='{0}'),oracle_text=self.o['Battle Frenzy']['oracle_text'])
  with self.assertRaises(ValueError):m.spec(d,self.o['Battle Frenzy'])
 def test_every_pilot_has_paid_guarded_actions_and_exact_control(self):
  for cid in m.KINDS:
   c=self.case(cid,m.CONTROLS[cid]);seq=c['steps'];cast=seq.index(dict(op='cast',ref='source',value=1));self.assertTrue(any(s['op']=='set_mana' and s['value']>0 for s in seq[:cast]));self.assertIn(dict(op='assert_choices_consumed'),seq[cast+1:]);self.assertIn(dict(op='announce_spell',ref='source'),seq)
 def test_green_nongreen_multicolor_and_colorless_have_distinct_stats(self):
  c=self.case(1871,'multicolor_0');self.pt(c,'first',3,3);self.pt(c,'other',3,2);self.pt(c,'colorless',2,1);self.pt(c,'multicolor',4,4);self.pt(c,'enemy',3,3)
 def test_actual_creature_recolor_response_changes_live_green_predicate(self):
  c=self.case(1871,'color_response_0');self.assertEqual("Sea Kings' Blessing",next(x['name'] for x in c['setup'] if x['ref']=='response'));self.assertTrue(self.has(c,'choose_optional_target',player=0,ref='enemy'));self.assertTrue(self.has(c,'cast_response',ref='response',value=1));self.assertTrue(self.has(c,'assert_card',ref='first',property='color',value=4));self.pt(c,'first',3,2)
 def test_borrowed_owner_does_not_select_team(self):
  c=self.case(1871,'foreign_1');self.pt(c,'first',3,3);self.assertIn('opponent_owned',next(s for s in c['setup'] if s['ref']=='first')['state'])
 def test_real_paid_x_and_global_zero_toughness(self):
  c=self.case(4694,'x0_0');self.assertTrue(self.has(c,'choose_x',player=0,value=0));self.pt(c,'first',3,3)
  c=self.case(4694,'x1_0');self.pt(c,'first',4,2);self.pt(c,'enemy',4,2)
  c=self.case(4694,'indestructible_0');self.zone(c,'Darksteel Myr',1,'graveyard',1);self.pt(c,'foe_survivor',5,3)
 def test_maximum_is_own_power_at_resolution_with_real_responses(self):
  c=self.case(11156,'power_up_0');self.pt(c,'first',12,12);self.pt(c,'other',8,8);self.pt(c,'enemy',3,3)
  c=self.case(11156,'max_removed_1');self.zone(c,'Hill Giant',1,'hand',1);self.pt(c,'other',4,4)
 def test_domain_unique_types_dual_and_duplicates(self):
  for v,n in [('domain0_0',0),('domain1_1',1),('domain5_0',5),('dual_0',2),('duplicate_1',2)]:self.pt(self.case(8711,v),'first',2+n,2+n)
  c=self.case(8711,'land_response_0');self.assertTrue(self.has(c,'choose_target',player=0,ref='land_1'));self.pt(c,'first',4,4)
 def test_vampire_and_changeling_are_creatures_and_first_strike_is_actual(self):
  c=self.case(12115,'changeling_0');self.pt(c,'first',5,2);self.pt(c,'changeling',3,1);self.pt(c,'other',2,2)
  c=self.case(12115,'first_strike_0');self.zone(c,'Grizzly Bears',1,'graveyard',1);self.assertTrue(self.has(c,'assert_card',ref='first',property='damage',value=0));self.assertTrue(self.has(c,'combat_damage'))
 def test_intimidate_actual_illegal_and_legal_color_artifact_blocks(self):
  for v,allowed in [('different_block_0',0),('colorless_block_0',0),('same_block_0',1),('artifact_block_1',1),('multicolor_same_1',1),('cleanup_block_0',1)]:
   c=self.case(11818,v);self.assertTrue(self.has(c,'block',ref='blocker',other='first',value=allowed));self.assertTrue(self.has(c,'combat_damage'))
 def test_attacking_scope_is_actual_history_and_defender_cast_pumps_enemy(self):
  c=self.case(2118,'defender_cast_0');seq=c['steps'];self.assertLess(seq.index(dict(op='attack',ref='enemy',value=1)),seq.index(dict(op='cast',ref='source',value=1)));self.pt(c,'enemy',4,3);self.pt(c,'first',2,2);self.assertEqual(16,self.last(c,'assert_life',player=0))
  c=self.case(2118,'effect_0');self.pt(c,'first',2,2)
 def test_real_trample_spill_not_keyword_metadata(self):
  c=self.case(11156,'trample_0');self.assertTrue(self.has(c,'block',ref='blocker',other='first',value=1));self.assertEqual(15,self.last(c,'assert_life',player=1));self.zone(c,'Memnite',1,'graveyard',1)
 def test_infect_poison_minus_counters_and_damage_are_separate(self):
  c=self.case(11702,'player_poison_0');self.assertEqual(3,self.last(c,'assert_poison',player=1));self.assertEqual(20,self.last(c,'assert_life',player=1))
  c=self.case(11702,'creature_counters_0');self.assertEqual(3,self.last(c,'assert_counter',ref='blocker',counter_kind='minus1'));self.pt(c,'blocker',0,2);self.assertEqual(0,self.last(c,'assert_card',ref='blocker',property='damage'))
  c=self.case(11702,'trample_poison_0');self.assertEqual(2,self.last(c,'assert_poison',player=1));self.assertEqual(20,self.last(c,'assert_life',player=1))
 def test_cleanup_expiry_and_late_entry_do_not_retroactively_receive_effect(self):
  self.pt(self.case(1871,'cleanup_0'),'first',2,2);self.pt(self.case(11156,'late_entry_0'),'late',2,2)
  c=self.case(11702,'cleanup_no_infect_0');self.assertEqual(0,self.last(c,'assert_poison',player=1));self.assertEqual(18,self.last(c,'assert_life',player=1));self.assertTrue(any(s['op']=='cleanup' for s in c['steps']))
 def test_actual_counter_and_snapshot_have_no_synthetic_rules_state(self):
  for cid in m.KINDS:
   c=self.case(cid,'countered_0');self.assertTrue(self.has(c,'cast_response',ref='response',value=1));self.assertFalse(any(s['op']=='choose_target' and s.get('ref')=='source' for s in c['steps']))
   c=self.case(cid,'replay_0');self.assertEqual('assert_recorded_state',c['steps'][-1]['op']);self.assertFalse(any(s['op'] in ('set_counter','set_card_state','set_storm_count','reset_death_history') for s in c['steps']))
 def test_real_untap_changes_only_actual_current_player(self):
  c=self.case(8711,'trample_0');self.assertEqual(1,self.last(c,'assert_card',ref='foe_land',property='tapped'));self.assertEqual(0,self.last(c,'assert_card',ref='land_0',property='tapped'))
 def test_new_swamp_and_domain_global_counts_use_real_typed_lands(self):
  self.pt(self.case(5842,'swamp0_0'),'first',3,3);self.pt(self.case(5842,'dual_0'),'first',2,2);self.pt(self.case(5842,'opponent_only_0'),'first',3,3)
  c=self.case(5842,'land_response_0');self.pt(c,'first',2,2);self.zone(c,'Swamp',0,'hand',1)
  c=self.case(5842,'duplicate_1');self.zone(c,'Hill Giant',1,'graveyard',1);self.pt(c,'foe_survivor',0,2)
  c=self.case(5419,'dual_0');self.pt(c,'first',1,1);self.pt(c,'foe_survivor',1,3)
  self.pt(self.case(5419,'domain0_0'),'first',3,3)
 def test_new_global_negative_zero_toughness_ignores_indestructible(self):
  for cid in (5842,5419):self.zone(self.case(cid,'indestructible_0'),'Darksteel Myr',1,'graveyard',1)
 def test_new_rush_keeps_actual_attacking_scope_and_printed_plus_two(self):
  c=self.case(15061,'defender_cast_0');self.pt(c,'enemy',5,3);self.pt(c,'first',2,2);self.assertEqual(15,self.last(c,'assert_life',player=0))
  c=self.case(15061,'trample_1');self.assertEqual(17,self.last(c,'assert_life',player=0))
 def test_new_wind_only_attacking_flyers_change_and_small_flyer_really_dies(self):
  c=self.case(2813,'flying_block_0');self.assertTrue(self.has(c,'block',ref='blocker',other='first',value=1));self.pt(c,'first',2,2);self.pt(c,'enemy',4,4);self.pt(c,'other',2,2)
  c=self.case(2813,'ground_attack_0');self.pt(c,'first',4,4);self.pt(c,'other',2,2)
  c=self.case(2813,'small_flyer_1');self.zone(c,'Wind Drake',1,'graveyard',1);self.assertFalse(any(s['op']=='combat_damage' for s in c['steps']))
 def test_new_wind_cleanup_restores_actual_flying_before_second_combat(self):
  c=self.case(2813,'cleanup_flying_0');blocks=[s['value'] for s in c['steps'] if s['op']=='block'];self.assertEqual([1,0],blocks);self.assertEqual(2,sum(s['op']=='combat_damage' for s in c['steps']));self.pt(c,'first',4,4);self.assertEqual(16,self.last(c,'assert_life',player=1));self.assertEqual(0,self.last(c,'assert_card',ref='blocker',property='damage'))
 def test_new_crash_draw_is_unconditional_and_last_card_is_legal(self):
  c=self.case(17104,'empty_board_0');self.zone(c,'Island',0,'hand',1);self.assertEqual(2,self.last(c,'assert_zone',player=0,zone='library'))
  c=self.case(17104,'one_card_0');self.zone(c,'Island',0,'hand',1);self.assertEqual(0,self.last(c,'assert_zone',player=0,zone='library'))
 def test_new_crash_late_real_haste_entry_does_not_receive_trample(self):
  c=self.case(17104,'late_haste_0');seq=c['steps'];self.assertLess(seq.index(dict(op='cast',ref='source',value=1)),seq.index(dict(op='cast',ref='late',value=1)));self.assertTrue(self.has(c,'attack',ref='late',value=1));self.assertTrue(self.has(c,'block',ref='blocker',other='late',value=1));self.assertEqual(20,self.last(c,'assert_life',player=1))
  c=self.case(17104,'cleanup_trample_0');self.assertEqual(20,self.last(c,'assert_life',player=1))
if __name__=='__main__':unittest.main()
