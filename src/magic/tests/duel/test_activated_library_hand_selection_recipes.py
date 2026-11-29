"""Self-contained whole-record, real cost/rider and native ordering guards."""
import copy,json,pathlib,sys,unittest
HERE=pathlib.Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel').is_dir());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import activated_library_hand_selection_recipes as m
class Controls(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.pin=json.loads(m.PROFILE.read_bytes());cls.o={n:v['oracle'] for group in ('sources','witnesses') for n,v in cls.pin[group].items()};cls.rows={n:v['registry'] for group in ('sources','witnesses') for n,v in cls.pin[group].items()}
 def scene(self,cid):
  row=next(v['registry'] for v in self.pin['sources'].values() if v['registry']['csvid']==cid);b=m.Scene(row,0,m.MODES[cid][0],self.rows,self.o);b.play();return b
 def test_exact_six_controls_and_held_land_follower(self):
  self.assertEqual(set(m.MODES),{2264,11683,13734,15690,16011,16750,18462});self.assertEqual(len(m.EARLY_CONTROLS),6);self.assertGreater(sum(len(list(m.mode_seats(c))) for c in m.MODES),6);self.assertIn(18462,m.MODES)
 def test_whole_source_and_declared_parameters_reject_native_shortcuts(self):
  for cid in m.PILOT_IDS:
   pin=next(v for v in self.pin['sources'].values() if v['registry']['csvid']==cid);o=pin['oracle'];d=dict(family=m.FAMILY,version=2,params=dict(csvid=cid,mana_cost=o['mana_cost']),oracle_text=o['oracle_text'],variants=m.variants(dict(csvid=cid)));self.assertEqual(m.spec(d,o)['csvid'],cid)
   changed=copy.deepcopy(o);changed['oracle_text']='Choose a card.'
   with self.assertRaises(ValueError):m.spec(d,changed)
   bad=copy.deepcopy(d);bad['params']['native_x']=3
   with self.assertRaises(ValueError):m.spec(bad,o)
   d['variants']*=2
   with self.assertRaises(ValueError):m.spec(d,o)
 def test_complete_witnesses_and_real_subtypes(self):
  changed=copy.deepcopy(self.o);changed['Stonework Puma']['type_line']='Artifact Creature — Construct'
  with self.assertRaises(ValueError):m.validate_witnesses(changed,self.rows)
  self.assertIn('Ally',self.o['Stonework Puma']['type_line']);self.assertIn('Equipment',self.o['Bonesplitter']['type_line']);self.assertNotIn('Equipment',self.o['Spellbook']['type_line']);self.assertIn('Legendary Creature',self.o['Isamaru, Hound of Konda']['type_line'])
 def test_each_positive_has_actual_paid_source_before_native_activation(self):
  for cid in m.PILOT_IDS:
   b=self.scene(cid);cast=next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='source');act=next(i for i,s in enumerate(b.steps) if s[0]=='activate' and s[1]=='source');self.assertLess(cast,act);self.assertFalse(any(s[0]=='require_can_cast' for s in b.steps));self.assertEqual(b.pools[0],list(m.ZERO));self.assertEqual(b.pools[1],list(m.ZERO))
 def test_browse_one_actual_top5_hand_and_four_exile(self):
  b=self.scene(m.BROWSE);self.assertEqual(b.cards['deck0_1'][2],'hand');self.assertEqual([b.cards[r][0] for r in b.zones[0]['library']],['Swamp']);self.assertEqual(len(b.zones[0]['exile']),5);self.assertFalse(any(s[0] in ('choose_dialog','choose_zone','choose_done_target') for s in b.steps))
 def test_shrine_counters_come_only_from_actual_upkeep_and_blue_cast(self):
  b=self.scene(m.SHRINE);self.assertEqual(b.charge,2);self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(b.cards['blue_spell'][2],'graveyard');self.assertEqual(b.cards['blue_target'][2],'hand');self.assertTrue(any(s[0]=='upkeep_step' and s[4]==0 for s in b.steps));self.assertTrue(any(s[0]=='upkeep_step' and s[4]==1 for s in b.steps));self.assertEqual(sum(s[0]=='announce_spell' and s[1]=='blue_spell' for s in b.steps),2);self.assertTrue(any(s[0]=='assert_counter' and s[3]=='charge' and s[5]==2 for s in b.steps));self.assertFalse(any(s[0] in ('set_counter','set_history') for s in b.steps));self.assertEqual([b.cards[r][0] for r in b.zones[0]['library']],['Island','Mountain','Swamp','Forest'])
 def test_no_sacrificed_source_counter_sentinel_is_observed(self):
  b=self.scene(m.SHRINE);act=next(i for i,s in enumerate(b.steps) if s[0]=='activate');end=next(i for i,s in enumerate(b.steps) if s[0]=='record_state');self.assertFalse(any(s[0]=='assert_counter' for s in b.steps[act:end]));self.assertTrue(any(s[0]=='require_card' and s[1]=='source' and s[3]=='in_play' and s[5]==0 for s in b.steps[act:end]))
 def test_podium_actual_legend_team_rider_and_homogeneous_random_tail(self):
  b=self.scene(m.PODIUM);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_x'],[3,3]);self.assertEqual(b.cards['deck0_0'][2],'hand');self.assertEqual([b.cards[r][0] for r in b.zones[0]['library']],['Island','Mountain','Swamp','Forest','Forest']);self.assertTrue(any(s[0]=='require_card' and s[1]=='legend_one' and s[3]=='power' and s[5]==3 for s in b.steps));self.assertTrue(any(s[0]=='require_card' and s[1]=='legend_two' and s[3]=='toughness' and s[5]==6 for s in b.steps));self.assertTrue(any(s[0]=='require_card' and s[1]=='own_foil' and s[3]=='power' and s[5]==2 for s in b.steps));self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[0,0])
 def test_cohort_cost_precedes_source_tap_and_bottom_order_has_no_done(self):
  b=self.scene(m.ACOLYTE);self.assertEqual(b.taps['ally'],1);self.assertEqual(b.taps['source'],1);target=next(i for i,s in enumerate(b.steps) if s[0]=='choose_target');act=next(i for i,s in enumerate(b.steps) if s[0]=='activate');self.assertLess(target,act);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_zone_card'],[self.rows['Bonesplitter']['csvid'],self.rows['Craw Wurm']['csvid'],self.rows['Island']['csvid']]*2);self.assertFalse(any(s[0] in ('choose_zone','choose_done_target') for s in b.steps));self.assertEqual([b.cards[r][0] for r in b.zones[0]['library']],['Mountain','Swamp','Craw Wurm','Island','Forest'])
 def test_vessel_source_cost_and_typed_grave_remainder_are_separate(self):
  b=self.scene(m.VESSEL);self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(b.cards['deck0_1'][2],'hand');self.assertTrue(all(b.cards[f'deck0_{i}'][2]=='graveyard' for i in (0,2,3)));self.assertEqual([b.cards[r][0] for r in b.zones[0]['library']],['Island','Mountain']);self.assertFalse(any(s[0] in ('choose_dialog','choose_zone') for s in b.steps))
 def test_dockhand_x_is_three_real_tap_payers_plus_actual_done_not_numeric(self):
  b=self.scene(m.DOCKHAND);self.assertTrue(all(b.taps[r]==1 for r in ('source','payer_one','payer_two','payer_three')));self.assertEqual(b.taps.get('unused_artifact',0),0);self.assertEqual(sum(s[0]=='choose_done_target' for s in b.steps),2);self.assertFalse(any(s[0]=='choose_x' for s in b.steps));self.assertEqual([s[1] for s in b.steps if s[0]=='choose_target'],['payer_one','payer_two','payer_three']*2);self.assertEqual([b.cards[r][0] for r in b.zones[0]['library']],['Mountain','Swamp','Island','Forest'])
 def test_all_control_serialization_is_explicit_strict_replayed_and_nonforged(self):
  from generate_cases import OPS
  for cid in m.PILOT_IDS:
   b=self.scene(cid);self.assertEqual(b.steps,self.scene(cid).steps);self.assertTrue(all(s[0] in OPS for s in b.steps));self.assertEqual(len(list(m.shaped_steps(b.steps))),len(b.steps));self.assertEqual(b.steps[-1][0],'assert_recorded_state');self.assertFalse(any(s[0] in ('set_life','set_counter','set_sick','create_legacy','dispatch_event','choose_optional_zone') for s in b.steps))


class Matrix(Controls):
 def board(self,cid,mode,p=0):
  row=next(v['registry'] for v in self.pin['sources'].values() if v['registry']['csvid']==cid);b=m.Scene(row,p,mode,self.rows,self.o);b.play();return b
 def test_every_declared_matrix_is_strict_replayed_and_deterministic(self):
  from generate_cases import OPS
  for c in m.PILOT_IDS:
   for mode,p in m.mode_seats(c):
    b=self.board(c,mode,p);self.assertEqual(b.steps,self.board(c,mode,p).steps);self.assertEqual(b.steps[-1][0],'assert_recorded_state');self.assertTrue(all(s[0] in OPS for s in b.steps));self.assertFalse(any(s[0] in ('set_counter','set_life','set_sick','create_legacy','dispatch_event') for s in b.steps));self.assertEqual(len(b.steps),len(list(m.shaped_steps(b.steps))))
 def test_both_seats_have_real_paid_countering_and_short_cast_receipts(self):
  for c in m.PILOT_IDS:
   for p in (0,1):
    b=self.board(c,'countered',p);self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(b.cards['reply'][2],'graveyard');self.assertTrue(any(s[0]=='cast_response' for s in b.steps));self.assertFalse(any(s[0]=='activate' and s[1]=='source' for s in b.steps))
    b=self.board(c,'short_cast',p);self.assertEqual(b.cards['source'][2],'hand');self.assertFalse(any(s[0]=='require_can_cast' for s in b.steps));self.assertTrue(any(s[0]=='cast' and s[5]==0 for s in b.steps))
 def test_optional_decline_preserves_mandatory_remainders(self):
  for c in (m.PODIUM,m.ACOLYTE,m.VESSEL):
   b=self.board(c,'decline');self.assertFalse(any(r.startswith('deck0_') for r in b.zones[0]['hand']));self.assertTrue(any(s[0]=='choose_zone' and s[5]==-1 for s in b.steps))
   if c==m.VESSEL:self.assertTrue(all(b.cards[f'deck0_{i}'][2]=='graveyard' for i in range(4)))
   else:self.assertEqual(len(b.zones[0]['library']),6)
 def test_vessel_full_printed_quality_and_nonmatching_destination(self):
  for mode,kind in (('artifact','Artifact'),('land','Land'),('enchantment','Enchantment'),('planeswalker','Planeswalker')):
   b=self.board(m.VESSEL,mode);self.assertEqual(b.cards['deck0_1'][2],'hand');self.assertIn(kind,self.o[b.cards['deck0_1'][0]]['type_line']);self.assertTrue(all(b.cards[f'deck0_{i}'][2]=='graveyard' for i in (0,2,3)))
  b=self.board(m.VESSEL,'no_match');self.assertTrue(all(b.cards[f'deck0_{i}'][2]=='graveyard' for i in range(4)));self.assertEqual(b.cards['source'][2],'graveyard')
 def test_shrine_counters_only_actual_events_and_ignored_foe_nonblue(self):
  for mode,n in (('zero_charges',0),('one_upkeep',1),('blue_only',1),('foe_blue',0),('nonblue',0),('blue_countered',1),('two_upkeeps',2)):
   b=self.board(m.SHRINE,mode);self.assertEqual(b.charge,n);self.assertEqual(b.cards['source'][2],'graveyard');self.assertFalse(any(s[0].startswith('set_') and s[0]!='set_mana' for s in b.steps))
   if 'blue' in mode or mode=='nonblue':self.assertTrue(any(s[0]=='announce_spell' and s[1]=='blue_spell' for s in b.steps))
 def test_shrine_and_dockhand_zero_have_no_invented_zone(self):
  for c,mode in ((m.SHRINE,'zero_charges'),(m.DOCKHAND,'zero_artifacts'),(m.DOCKHAND,'no_artifacts')):
   b=self.board(c,mode);self.assertFalse(any(s[0] in ('choose_zone','choose_zone_card','choose_optional_zone') for s in b.steps))
   self.assertEqual(sum(s[0]=='choose_done_target' for s in b.steps),2 if mode=='zero_artifacts' else 0)
 def test_cohort_denials_and_genuine_sick_ally_non_symbol_payer(self):
  for mode in ('sick','no_ally','foreign_ally','nonally','tapped_ally'):
   b=self.board(m.ACOLYTE,mode);self.assertTrue(any(s[0]=='activate' and s[1]=='source' and s[5]==0 for s in b.steps));self.assertFalse(any(s[0]=='choose_zone_card' for s in b.steps))
  b=self.board(m.ACOLYTE,'fresh_ally');self.assertTrue(any(s[0]=='cast' and s[1]=='ally' for s in b.steps));self.assertTrue(any(s[0]=='require_card' and s[1]=='ally' and s[3]=='sick' and s[5]==1 for s in b.steps));self.assertEqual(b.taps['ally'],1)
 def test_pending_source_departures_leave_independent_effect(self):
  for c in (m.BROWSE,m.PODIUM,m.ACOLYTE,m.DOCKHAND):
   b=self.board(c,'source_lost');self.assertIn(b.cards['source'][2],('hand','graveyard'));act=next(i for i,s in enumerate(b.steps) if s[0]=='activate' and s[1]=='source');tool=next(i for i,s in enumerate(b.steps) if s[0]=='activate' and s[1]=='remove_tool');self.assertLess(act,tool);self.assertTrue(any(s[0]=='assert_stack' and s[5]==2 for s in b.steps));self.assertTrue(any(r.startswith('deck0_') for r in b.zones[0]['hand']))
 def test_current_library_uses_real_paid_draw_above_activation(self):
  for c in (m.BROWSE,m.VESSEL,m.DOCKHAND):
   b=self.board(c,'current_library');self.assertEqual(b.cards['deck0_0'][2],'hand');self.assertTrue(any(s[0]=='activate' and s[1]=='draw_tool' for s in b.steps));self.assertTrue(any(s[0]=='assert_stack' and s[5]==2 for s in b.steps));self.assertFalse(any(s[0]=='set_history' for s in b.steps))
 def test_podium_zero_and_true_legend_departure(self):
  b=self.board(m.PODIUM,'x_zero');self.assertTrue(any(s[0]=='choose_x' and s[5]==0 for s in b.steps));self.assertFalse(any(s[0]=='choose_zone_card' for s in b.steps))
  b=self.board(m.PODIUM,'legend_lost');self.assertEqual(b.cards['legend_two'][2],'hand');self.assertTrue(any(s[0]=='require_card' and s[1]=='legend_one' and s[3]=='power' and s[5]==2 for s in b.steps))
 def test_true_tap_cost_and_fee_boundaries_keep_resources(self):
  for c in (m.BROWSE,m.VESSEL,m.DOCKHAND):
   b=self.board(c,'short_fee');self.assertTrue(any(s[0]=='require_can_activate' and s[1]=='source' and s[5]==0 for s in b.steps));self.assertEqual(b.cards['source'][2],'battlefield')
  b=self.board(m.DOCKHAND,'tapped_payer');self.assertEqual(b.taps['payer_one'],1);self.assertEqual([s[1] for s in b.steps if s[0]=='choose_target'],['payer_one','payer_two']*2)


class Revision(unittest.TestCase):
 def test_browse_tap_witness_printed_any_permanent_and_real_white_fee(self):
  pin=json.loads(m.PROFILE.read_bytes());oracle={n:v['oracle'] for g in ('sources','witnesses') for n,v in pin[g].items()};rows={n:v['registry'] for g in ('sources','witnesses') for n,v in pin[g].items()}
  self.assertIn('Tap target permanent.',oracle['Scepter of Dominance']['oracle_text']);self.assertEqual(rows['Scepter of Dominance']['csvid'],10199)
  for p in (0,1):
   b=m.Scene(rows['Browse'],p,'tapped',rows,oracle);b.play();self.assertEqual(b.cards['tap_tool'][0],'Scepter of Dominance');self.assertEqual(b.taps['source'],1);self.assertTrue(any(x[0]=='set_mana' and x[4]==p and x[8]==5 and x[5]==1 for x in b.steps));self.assertTrue(any(x[0]=='activate' and x[1]=='source' and x[5]==1 for x in b.steps));self.assertEqual(b.cards[f'deck{p}_1'][2],'hand')


class Memorial(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.pin=json.loads(m.PROFILE.read_bytes());cls.o={n:v['oracle'] for g in ('sources','witnesses') for n,v in cls.pin[g].items()};cls.rows={n:v['registry'] for g in ('sources','witnesses') for n,v in cls.pin[g].items()}
 def scene(self):
  b=m.Scene(self.rows['Memorial to Unity'],0,'paid_mana_dig',self.rows,self.o);b.play();return b
 def test_exact_one_follower_control_and_whole_oracle(self):
  self.assertEqual(m.FOLLOWER_CONTROLS,((18462,'paid_mana_dig_0'),));self.assertIn(('paid_mana_dig',0),list(m.mode_seats(18462)));o=self.o['Memorial to Unity'];self.assertIn('enters tapped',o['oracle_text']);self.assertIn('random order',o['oracle_text']);self.assertIn('{2}{G}',o['oracle_text']);self.assertEqual(m.classify(o,18462),dict(csvid=18462,mana_cost=''))
 def test_actual_land_entry_untap_and_independent_green_mana(self):
  b=self.scene();self.assertEqual(sum(s[0]=='play_land' for s in b.steps),2);self.assertFalse(any(s[0]=='cast' and s[1]=='source' for s in b.steps));self.assertTrue(any(s[0]=='require_card' and s[1]=='source' and s[3]=='tapped' and s[5]==1 for s in b.steps));self.assertGreaterEqual(sum(s[0]=='untap_step' for s in b.steps),8);self.assertTrue(any(s[0]=='assert_mana' and s[4]==0 and s[8]==3 and s[5]==1 for s in b.steps))
 def test_named_printed_mode_then_paid_sacrifice_and_typed_hand(self):
  b=self.scene();self.assertEqual([s[3] for s in b.steps if s[0]=='choose_activation_mode'],['Dig for a creature']*2);self.assertEqual(sum(s[0]=='require_activation_mode' and s[5]==1 for s in b.steps),2);self.assertEqual(b.pools[0],[1,0,0,0,0,0]);self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(b.cards['deck0_0'][2],'hand');self.assertEqual([b.cards[r][0] for r in b.zones[0]['library']],['Island','Mountain']+['Forest']*4);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[0,0]);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_zone_card'],[49,49]);self.assertFalse(any(s[0] in ('choose_zone','choose_done_target','choose_x','set_counter','set_life') for s in b.steps))
 def test_memorial_serialization_real_ops_and_repeatable_snapshot(self):
  from generate_cases import OPS
  b=self.scene();self.assertEqual(b.steps,self.scene().steps);self.assertTrue(all(s[0] in OPS for s in b.steps));self.assertEqual(len(b.steps),len(list(m.shaped_steps(b.steps))));self.assertEqual(b.steps[-1][0],'assert_recorded_state')


class MemorialMatrix(Memorial):
 def board(self,mode,p=0):
  b=m.Scene(self.rows['Memorial to Unity'],p,mode,self.rows,self.o);b.play();return b
 def test_all_declared_follower_cases_are_deterministic_real_and_replayed(self):
  from generate_cases import OPS
  self.assertEqual(len(list(m.mode_seats(m.MEMORIAL))),32)
  for mode,p in m.mode_seats(m.MEMORIAL):
   b=self.board(mode,p);self.assertEqual(b.steps,self.board(mode,p).steps);self.assertTrue(all(s[0] in OPS for s in b.steps));self.assertEqual(len(b.steps),len(list(m.shaped_steps(b.steps))));self.assertEqual(b.steps[-1][0],'assert_recorded_state');self.assertFalse(any(s[0] in ('set_counter','set_life','set_sick','dispatch_event') for s in b.steps))
 def test_exact_printed_budget_mode_receipt_precedes_all_conditional_hints(self):
  for p in (0,1):
   b=self.board('exact_budget',p);mode=next(i for i,s in enumerate(b.steps) if s[0]=='choose_activation_mode');stop=next(i for i,s in enumerate(b.steps) if s[0]=='require_activation_mode');first=next(i for i,s in enumerate(b.steps) if s[0]=='choose_zone_card');self.assertLess(mode,stop);self.assertLess(stop,first);self.assertEqual(b.steps[stop][5],1);self.assertEqual(b.pools[p],list(m.ZERO));self.assertTrue(any(s[0]=='set_mana' and s[4]==p and s[8]==0 and s[5]==2 for s in b.steps));self.assertTrue(any(s[0]=='set_mana' and s[4]==p and s[8]==3 and s[5]==1 for s in b.steps))
 def test_short_generic_uses_actual_named_attempt_and_legal_mana_fallback(self):
  b=self.board('short_generic');self.assertTrue(any(s[0]=='require_activation_mode' and s[5]==0 for s in b.steps));self.assertEqual(b.cards['source'][2],'battlefield');self.assertEqual(b.pools[0],[1,0,0,2,0,0]);self.assertFalse(any(s[0] in ('choose_zone','choose_zone_card','choose_dialog') for s in b.steps))
 def test_decline_and_typed_foils_preserve_complete_random_multiset(self):
  for mode in ('decline','artifact_foil','creature_beyond'):
   b=self.board(mode);self.assertFalse(any(r.startswith('deck0_') for r in b.zones[0]['hand']));self.assertTrue(any(s[0]=='choose_zone' and s[5]==-1 for s in b.steps));self.assertEqual(len(b.zones[0]['library']),7)
  b=self.board('creature_beyond');self.assertEqual(b.cards['deck0_5'][2],'library');self.assertEqual(b.cards['deck0_5'][0],'Craw Wurm')
 def test_short_empty_and_actual_current_top_window(self):
  b=self.board('empty_library');self.assertFalse(any(s[0] in ('choose_zone','choose_zone_card','choose_dialog') for s in b.steps));self.assertEqual(b.zones[0]['library'],[])
  b=self.board('one_creature');self.assertEqual(b.cards['deck0_0'][2],'hand');self.assertEqual(b.zones[0]['library'],[])
  b=self.board('one_foil');self.assertEqual(b.cards['deck0_0'][2],'library');self.assertFalse(any(r.startswith('deck0_') for r in b.zones[0]['hand']))
  b=self.board('current_library');self.assertEqual(b.cards['deck0_0'][2],'hand');self.assertEqual(b.cards['deck0_1'][2],'hand');self.assertEqual([b.cards[r][0] for r in b.zones[0]['library']],['Mountain','Swamp']+['Forest']*4);self.assertTrue(any(s[0]=='activate' and s[1]=='draw_tool' for s in b.steps));self.assertTrue(any(s[0]=='assert_stack' and s[5]==2 for s in b.steps))
 def test_real_return_owner_hand_and_land_allowance_replay(self):
  b=self.board('source_returned');self.assertEqual(b.cards['source'][2],'hand');self.assertEqual(b.cards['return_spell'][2],'graveyard');self.assertTrue(any(s[0]=='cast' and s[1]=='return_spell' for s in b.steps));self.assertTrue(any(s[0]=='bind_hand' and s[1]=='source' for s in b.steps));self.assertFalse(any(s[0]=='choose_activation_mode' for s in b.steps))
  b=self.board('return_replay');self.assertEqual(sum(s[0]=='play_land' for s in b.steps),4);self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(b.cards['deck0_0'][2],'hand')


class MemorialRevision(unittest.TestCase):
 def test_only_actual_actor_one_dialogs_and_legal_named_mana_are_queued(self):
  pin=json.loads(m.PROFILE.read_bytes());o={n:v['oracle'] for g in ('sources','witnesses') for n,v in pin[g].items()};rows={n:v['registry'] for g in ('sources','witnesses') for n,v in pin[g].items()}
  def board(mode,p):
   b=m.Scene(rows['Memorial to Unity'],p,mode,rows,o);b.play();return b
  b=board('mana_repeat',1);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[0]*4);self.assertEqual(b.pools[1],[0,0,0,1,0,0]);self.assertEqual(b.cards['source'][2],'battlefield')
  b=board('short_generic',1);self.assertEqual([s[3] for s in b.steps if s[0]=='choose_activation_mode'],['Produce mana']*2);self.assertEqual([s[5] for s in b.steps if s[0]=='require_activation_mode'],[1,1]);self.assertEqual(b.pools[1],[1,0,0,2,0,0]);self.assertFalse(any(s[0] in ('choose_zone','choose_zone_card','choose_dialog') for s in b.steps))
  b=board('short_generic',0);self.assertEqual([s[3] for s in b.steps if s[0]=='choose_activation_mode'],['Dig for a creature']*2);self.assertEqual([s[5] for s in b.steps if s[0]=='require_activation_mode'],[0,0])
if __name__=='__main__':unittest.main()
