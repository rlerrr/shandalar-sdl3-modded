"""Self-contained guards for actual paid positive controls."""
import copy,json,pathlib,sys,unittest
HERE=pathlib.Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel').is_dir());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import activated_library_battlefield_entry_riders_recipes as m
class Draft(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.pin=json.loads(m.PROFILE.read_bytes());cls.o={n:v['oracle'] for g in ('sources','witnesses') for n,v in cls.pin[g].items()};cls.rows={n:v['registry'] for g in ('sources','witnesses') for n,v in cls.pin[g].items()}
 def board(self,cid):
  row=next(v['registry'] for v in self.pin['sources'].values() if v['registry']['csvid']==cid);b=m.Scene(row,0,m.MODES[cid][0],self.rows,self.o);b.play();return b
 def test_four_frozen_whole_source_drafts_not_a_next_batch_admission(self):
  self.assertEqual(set(m.MODES),{5761,9568,10011,14047});self.assertEqual(len(m.EARLY_CONTROLS),4);self.assertEqual(self.pin['version'],1);self.assertEqual(self.rows['Impromptu Raid']['handler'],'manalinkeh_card_improptu_raid')
 def test_whole_oracle_and_exact_declared_parameters_reject_partial_guards(self):
  for cid in m.MODES:
   pin=next(v for v in self.pin['sources'].values() if v['registry']['csvid']==cid);o=pin['oracle'];d=dict(family=m.FAMILY,version=2,params=dict(csvid=cid,mana_cost=o['mana_cost']),oracle_text=o['oracle_text'],variants=m.variants(dict(csvid=cid)));self.assertEqual(m.spec(d,o)['csvid'],cid)
   changed=copy.deepcopy(o);changed['oracle_text']='Put a card into play.'
   with self.assertRaises(ValueError):m.spec(d,changed)
   bad=copy.deepcopy(d);bad['params']['native_x']=4
   with self.assertRaises(ValueError):m.spec(bad,o)
   bad=copy.deepcopy(d);bad['variants']*=2
   with self.assertRaises(ValueError):m.spec(bad,o)
 def test_whole_witness_records_cover_power_type_and_mana_value(self):
  m.validate_witnesses(self.o,self.rows);bad=copy.deepcopy(self.o);bad['Fire Elemental']['power']='4'
  with self.assertRaises(ValueError):m.validate_witnesses(bad,self.rows)
  self.assertEqual(self.o['Fire Elemental']['power'],'5');self.assertEqual(self.o['Air Elemental']['power'],'4');self.assertEqual(self.o['Wall of Stone']['toughness'],'8');self.assertIn('Artifact',self.o['Spellbook']['type_line']);self.assertEqual(sum(m.cost_from_oracle(self.o['Icy Manipulator'])),4)
 def test_actual_paid_source_cast_precedes_paid_native_activation(self):
  for c in m.MODES:
   b=self.board(c);cast=next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='source');activate=next(i for i,s in enumerate(b.steps) if s[0]=='activate' and s[1]=='source');self.assertLess(cast,activate);self.assertFalse(any(s[0]=='require_can_cast' for s in b.steps));self.assertEqual(b.pools,[list(m.ZERO),list(m.ZERO)])
 def test_t_symbol_sources_mature_through_real_untaps(self):
  for c in (m.ZOOLOGIST,m.MAYAEL,m.MUZZIO):
   b=self.board(c);self.assertTrue(any(s[0]=='untap_step' and s[4]==0 for s in b.steps));self.assertTrue(any(s[0]=='untap_step' and s[4]==1 for s in b.steps));self.assertTrue(any(s[0]=='require_card' and s[1]=='source' and s[3]=='sick' and s[5]==0 for s in b.steps));self.assertEqual(b.taps['source'],1)
 def test_zoologist_singleton_notice_and_physical_creature_entry(self):
  b=self.board(m.ZOOLOGIST);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_zone'],[-1,-1]);self.assertFalse(any(s[0] in ('choose_zone_card','choose_dialog') for s in b.steps));self.assertEqual(b.cards['deck0_0'][2],'battlefield');self.assertEqual([b.cards[r][0] for r in b.zones[0]['library']],['Forest','Island','Mountain','Plains']);self.assertEqual(b.cards['deck0_0'][0],'Craw Wurm')
 def test_mayael_power_five_and_true_mandatory_remainder_order(self):
  b=self.board(m.MAYAEL);self.assertEqual(b.cards['deck0_1'][0],'Fire Elemental');self.assertEqual(b.cards['deck0_1'][2],'battlefield');self.assertEqual([b.cards[r][0] for r in b.zones[0]['library']],['Plains','Mountain','Island','Forest','Air Elemental']);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_zone_card'],[self.rows[n]['csvid'] for n in ('Fire Elemental','Mountain','Island','Forest')]*2);self.assertFalse(any(s[0] in ('choose_zone','choose_done_target') for s in b.steps))
 def test_muzzio_real_own_artifact_maximum_and_final_not_hand_destination(self):
  b=self.board(m.MUZZIO);self.assertEqual(self.rows[b.cards['own_max'][0]]['name'],'Icy Manipulator');self.assertEqual(b.cards['foreign_foil'][1],1);self.assertEqual(b.cards['deck0_1'][2],'battlefield');self.assertFalse(any(b.cards[r][0]=='Spellbook' for r in b.zones[0]['hand']));self.assertEqual([b.cards[r][0] for r in b.zones[0]['library']],['Mountain','Plains','Island','Forest','Grizzly Bears']);self.assertFalse(any(s[0]=='choose_x' for s in b.steps))
 def test_raid_separate_unambiguous_actual_hybrid_payments(self):
  b=self.board(m.RAID);self.assertTrue(any(s[0]=='set_mana' and s[8]==4 and s[5]==1 for s in b.steps));self.assertTrue(any(s[0]=='set_mana' and s[8]==3 and s[5]==1 for s in b.steps));self.assertFalse(any(s[0] in ('choose_dialog','choose_color','choose_zone','choose_zone_card') for s in b.steps));self.assertFalse(any(s[0]=='untap_step' for s in b.steps));self.assertNotIn('source',b.taps)
 def test_raid_has_actual_fresh_combat_and_real_end_step_sacrifice(self):
  b=self.board(m.RAID);self.assertTrue(any(s[0]=='attack' and s[1]=='deck0_0' and s[5]==1 for s in b.steps));self.assertTrue(any(s[0]=='combat_damage' for s in b.steps));self.assertTrue(any(s[0]=='cleanup' for s in b.steps));self.assertFalse(any(s[0]=='destroy' for s in b.steps));self.assertEqual(b.life,[20,14]);self.assertEqual(b.cards['deck0_0'][2],'graveyard');self.assertEqual(sum(b.cards[r][0]=='Craw Wurm' for r in b.zones[0]['graveyard']),1)
 def test_new_permanents_bind_only_after_real_resolution(self):
  for c in m.MODES:
   b=self.board(c);binds=[(i,s) for i,s in enumerate(b.steps) if s[0]=='bind_permanent'];self.assertEqual(len(binds),2)
   for i,s in binds:self.assertEqual(s[7],-1);self.assertTrue(any(v[0]=='resolve' for v in b.steps[:i]));self.assertTrue(s[1].startswith('deck0_'))
 def test_all_draft_steps_are_explicit_supported_deterministic_and_nonforged(self):
  from generate_cases import OPS
  for c in m.MODES:
   b=self.board(c);self.assertEqual(b.steps,self.board(c).steps);self.assertTrue(all(s[0] in OPS for s in b.steps));self.assertEqual(len(b.steps),len(list(m.shaped_steps(b.steps))));self.assertEqual(b.steps[-1][0],'assert_recorded_state');self.assertFalse(any(s[0] in ('set_counter','set_sick','set_life','dispatch_event','create_legacy','set_card_available') for s in b.steps))


class Matrix(Draft):
 def scene(self,cid,mode,p=0):
  row=next(v['registry'] for v in self.pin['sources'].values() if v['registry']['csvid']==cid);b=m.Scene(row,p,mode,self.rows,self.o);b.play();return b
 def test_every_matrix_scene_is_explicit_supported_and_deterministic(self):
  from generate_cases import OPS
  for cid in m.MODES:
   for mode,p in m.mode_seats(cid):
    b=self.scene(cid,mode,p);self.assertEqual(b.steps,self.scene(cid,mode,p).steps);self.assertTrue(all(s[0] in OPS for s in b.steps));self.assertEqual(len(b.steps),len(list(m.shaped_steps(b.steps))));self.assertEqual(b.steps[-1][0],'assert_recorded_state');self.assertFalse(any(s[0] in ('set_counter','set_life','set_sick','set_card_available','dispatch_event','create_legacy') for s in b.steps))
 def test_negative_source_cast_and_real_countering_have_no_effect_hints(self):
  for cid in m.MODES:
   for p in (0,1):
    b=self.scene(cid,'short_cast',p);self.assertEqual(b.cards['source'][2],'hand');self.assertTrue(any(s[0]=='cast' and s[5]==0 for s in b.steps));self.assertFalse(any(s[0] in ('activate','choose_zone_card') for s in b.steps))
    b=self.scene(cid,'countered',p);self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(b.cards['reply'][2],'graveyard');self.assertTrue(any(s[0]=='cast_response' for s in b.steps));self.assertFalse(any(s[0]=='activate' for s in b.steps))
 def test_printed_underfunding_and_sickness_stop_before_effect_plans(self):
  for cid in m.MODES:
   for p in (0,1):
    for mode in ('short_fee',) if cid==m.RAID else ('short_fee','sick'):
     b=self.scene(cid,mode,p);self.assertTrue(any(s[0]=='require_can_activate' and s[5]==0 for s in b.steps));self.assertTrue(any(s[0]=='activate' and s[5]==0 for s in b.steps));self.assertFalse(any(s[0] in ('choose_zone','choose_zone_card','choose_dialog') for s in b.steps));self.assertEqual(b.cards['source'][2],'battlefield')
 def test_singleton_creature_and_noncreature_destinations_are_distinct(self):
  for cid in (m.ZOOLOGIST,m.RAID):
   for mode in ('land_top','spell_top'):
    b=self.scene(cid,mode);self.assertEqual(b.cards['deck0_0'][2],'graveyard');self.assertFalse(any(s[0]=='bind_permanent' for s in b.steps));self.assertEqual(sum(s[0]=='choose_zone' for s in b.steps),2 if cid==m.ZOOLOGIST else 0)
    if cid==m.RAID:self.assertFalse(any(s[0]=='attack' for s in b.steps))
 def test_optional_decline_no_match_remainders_remain_correct_oracle(self):
  for cid in (m.MAYAEL,m.MUZZIO):
   for mode in ('decline','no_match'):
    b=self.scene(cid,mode);self.assertFalse(any(r.startswith('deck0_') for r in b.zones[0]['battlefield']));self.assertTrue(any(s[0]=='choose_zone' and s[5]==-1 for s in b.steps));self.assertFalse(any(s[0]=='choose_done_target' for s in b.steps));self.assertEqual(len(b.zones[0]['library']),len([s for s in b.setup if s[1]==0 and s[2]==2]))
 def test_mayael_independent_power_not_toughness_and_outside_window(self):
  b=self.scene(m.MAYAEL,'high_toughness_foil');self.assertEqual(b.cards['deck0_0'][0],'Wall of Stone');self.assertEqual(b.cards['deck0_0'][2],'library');self.assertEqual(b.cards['deck0_1'][2],'battlefield')
  b=self.scene(m.MAYAEL,'creature_beyond');self.assertEqual(b.cards['deck0_5'][0],'Fire Elemental');self.assertEqual(b.cards['deck0_5'][2],'library');self.assertFalse(any(s[0]=='bind_permanent' for s in b.steps))
 def test_muzzio_real_maximum_mana_value_and_controller_scope(self):
  b=self.scene(m.MUZZIO,'max_one');self.assertNotIn('own_max',b.cards);self.assertEqual(b.cards['deck0_0'][2],'battlefield');self.assertEqual(b.cards['deck0_0'][0],'Ornithopter');self.assertEqual(b.cards['foreign_foil'][1],1)
  for mode in ('no_artifacts','foe_only'):
   b=self.scene(m.MUZZIO,mode);self.assertFalse(any(s[0] in ('choose_zone','choose_zone_card','bind_permanent') for s in b.steps))
  b=self.scene(m.MUZZIO,'max_departed');self.assertEqual(b.cards['own_max'][2],'graveyard');self.assertEqual(b.cards['deck0_0'][2],'battlefield');self.assertEqual(b.cards['deck0_1'][2],'library');self.assertTrue(any(s[0]=='assert_stack' and s[5]==2 for s in b.steps))
 def test_actual_pending_current_library_draw_and_source_departure(self):
  for cid in m.MODES:
   b=self.scene(cid,'current_library');self.assertEqual(b.cards['deck0_0'][2],'hand');self.assertTrue(any(s[0]=='activate' and s[1]=='draw_tool' for s in b.steps));self.assertTrue(any(s[0]=='assert_stack' and s[5]==2 for s in b.steps))
   b=self.scene(cid,'source_lost');self.assertIn(b.cards['source'][2],('hand','graveyard'));self.assertTrue(any(s[0]=='activate' and s[1]=='remove_tool' for s in b.steps))
   if cid!=m.RAID:self.assertTrue(any(s[0]=='bind_hand' and s[1]=='source' for s in b.steps))
 def test_repeated_entries_have_distinct_real_bound_card_identities(self):
  for cid in m.MODES:
   b=self.scene(cid,'repeat');ids=[s[5] for s in b.steps if s[0]=='bind_permanent'];self.assertEqual(len(ids),4);self.assertNotEqual(ids[0],ids[1]);self.assertTrue(all(s[7]==-1 for s in b.steps if s[0]=='bind_permanent'))
 def test_raid_printed_alternate_hybrid_cost_and_tapped_non_t_source(self):
  b=self.scene(m.RAID,'red_activation');self.assertTrue(any(s[0]=='set_mana' and s[8]==3 and s[5]==1 for s in b.steps));self.assertTrue(any(s[0]=='set_mana' and s[8]==4 and s[5]==1 for s in b.steps));self.assertFalse(any(s[0] in ('choose_dialog','choose_color') for s in b.steps))
  b=self.scene(m.RAID,'tapped');self.assertEqual(b.cards['tap_tool'][0],'Scepter of Dominance');self.assertEqual(b.taps['source'],1);self.assertTrue(any(s[0]=='activate' and s[1]=='source' and s[5]==1 for s in b.steps))
 def test_raid_actual_block_damage_and_target_return_lifetime(self):
  b=self.scene(m.RAID,'blocked');self.assertEqual(b.life,[20,20]);self.assertEqual(b.cards['blocker'][2],'graveyard');self.assertEqual(b.cards['deck0_0'][2],'graveyard');self.assertTrue(any(s[0]=='assert_card' and s[3]=='damage' and s[5]==2 for s in b.steps))
  b=self.scene(m.RAID,'returned_before_end');self.assertEqual(b.life,[20,14]);self.assertEqual(b.cards['deck0_0'][2],'hand');self.assertEqual(sum(b.cards[r][0]=='Craw Wurm' for r in b.zones[0]['hand']),3);self.assertFalse(any(b.cards[r][0]=='Craw Wurm' for r in b.zones[0]['graveyard']))
 def test_raid_opposing_end_step_and_normal_entry_persistence(self):
  for p in (0,1):
   b=self.scene(m.RAID,'off_turn',p);self.assertEqual(b.life,[20,20]);self.assertFalse(any(s[0]=='attack' for s in b.steps));self.assertEqual(b.cards[f'deck{p}_0'][2],'graveyard');self.assertTrue(any(s[0]=='turn' and s[4]==1-p for s in b.steps))
  for cid in (m.ZOOLOGIST,m.MAYAEL,m.MUZZIO):
   b=self.scene(cid,'persistent');self.assertTrue(any(s[0]=='cleanup' for s in b.steps));self.assertTrue(any(r.startswith('deck0_') for r in b.zones[0]['battlefield']))
 def test_singleton_quality_masks_have_observation_and_no_overwriting_bottom_picker(self):
  for cid,mode,expected in ((m.MAYAEL,'one_eligible',1),(m.MAYAEL,'one_ineligible',0),(m.MUZZIO,'one_card',1),(m.MUZZIO,'max_one',1)):
   b=self.scene(cid,mode);self.assertTrue(any(s[0]=='observe_search_filters' and s[5]==1 for s in b.steps));self.assertTrue(any(s[0]=='assert_offered_count' and s[5]==1 for s in b.steps));self.assertEqual([s[5] for s in b.steps if s[0]=='assert_offered_legal_card'],[expected]*2)
if __name__=='__main__':unittest.main()
