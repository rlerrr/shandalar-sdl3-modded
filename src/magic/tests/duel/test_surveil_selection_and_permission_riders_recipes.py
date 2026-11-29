"""Self-contained own-home guards for the complete three-card Surveil pool."""
import copy,json,pathlib,sys,unittest
HERE=pathlib.Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel').is_dir());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import surveil_selection_and_permission_riders_recipes as m
class Controls(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.pin=json.loads(m.PROFILE.read_bytes());cls.o={n:p['oracle'] for g in ('sources','witnesses') for n,p in cls.pin[g].items()};cls.rows={n:p['registry'] for g in ('sources','witnesses') for n,p in cls.pin[g].items()}
 def board(self,cid):
  r=next(v['registry'] for v in self.pin['sources'].values() if v['registry']['csvid']==cid);b=m.Scene(r,0,m.MODES[cid][0],self.rows,self.o);b.play();return b
 def test_three_own_homes_from_full_tree(self):
  self.assertEqual(set(m.MODES),{19344,19434,19445});self.assertEqual(len(m.EARLY_CONTROLS),3)
  for cid in m.MODES:
   homes=list((HERE/'data/cases/cards').glob(f'*/{cid:05d}-*.json'));self.assertEqual(len(homes),1);h=json.loads(homes[0].read_bytes());p=next(v for v in self.pin['sources'].values() if v['registry']['csvid']==cid);m.spec(h['recipes'][0],p['oracle']);self.assertEqual(h['card'],p['registry']['name'])
 def test_whole_oracle_params_and_variant_guard(self):
  for cid in m.MODES:
   p=next(v for v in self.pin['sources'].values() if v['registry']['csvid']==cid);o=p['oracle'];d=dict(family=m.FAMILY,version=2,params=dict(csvid=cid,mana_cost=o['mana_cost']),oracle_text=o['oracle_text'],variants=m.variants(dict(csvid=cid)));m.spec(d,o)
   bad=copy.deepcopy(o);bad['oracle_text']='Draw a card.'
   with self.assertRaises(ValueError):m.spec(d,bad)
   bad=copy.deepcopy(d);bad['params']['count']=1
   with self.assertRaises(ValueError):m.spec(bad,o)
   bad=copy.deepcopy(d);bad['variants']*=2
   with self.assertRaises(ValueError):m.spec(bad,o)
 def test_full_witness_pins(self):
  m.validate_witnesses(self.o,self.rows);bad=copy.deepcopy(self.o);bad['Shock']['mana_cost']='{0}'
  with self.assertRaises(ValueError):m.validate_witnesses(bad,self.rows)
  self.assertEqual(self.o['Shock']['mana_cost'],'{R}');self.assertEqual(self.o['Air Elemental']['power'],'4');self.assertEqual(self.o['Giant Spider']['toughness'],'4');self.assertIn('Reach',self.o['Giant Spider']['keywords'])
 def test_real_source_and_no_mana_life_setter(self):
  for cid in m.MODES:
   b=self.board(cid);prep=next(i for i,s in enumerate(b.steps) if s[0]=='prepare_graveyard_abilities');capture=next(i for i,s in enumerate(b.steps) if s[0]=='capture');cast=next(i for i,s in enumerate(b.steps) if s[0]=='cast');self.assertLess(prep,capture);self.assertLess(capture,cast);self.assertFalse(any(s[0] in ('require_can_cast','set_life','set_counter','dispatch_event','create_legacy','set_library') for s in b.steps));self.assertEqual(b.pools,[[0]*6,[0]*6])
 def test_any_number_positive_exhausts_actual_two_card_window(self):
  for cid in m.MODES:
   b=self.board(cid);choices=[s[5] for s in b.steps if s[0]=='choose_zone_card'];self.assertEqual(choices,([1147,106,1147] if cid==m.BRIEFING else [1147,106])*2);self.assertFalse(any(s[0] in ('choose_zone','choose_optional_zone','choose_dialog') for s in b.steps));self.assertFalse(any(s[0]=='assert_zone_card' and s[6]==3 for s in b.steps))
 def test_Doom_actual_life_fee_fresh_nontap_and_full_keywords(self):
  b=self.board(m.DOOM);self.assertEqual(self.o['Doom Whisperer']['mana_cost'],'{3}{B}{B}');self.assertEqual(self.o['Doom Whisperer']['power'],'6');self.assertEqual(self.o['Doom Whisperer']['toughness'],'6');self.assertEqual(b.life,[18,8]);self.assertEqual(sum(s[0]=='activate' and s[1]=='source' for s in b.steps),2);self.assertTrue(any(s[0]=='require_card' and s[1]=='source' and s[3]=='sick' and s[5]==1 for s in b.steps));self.assertEqual(sum(s[0]=='combat_damage' for s in b.steps),6)
 def test_Trample_proof_preserves_blocked_after_real_bounce_and_has_foil(self):
  b=self.board(m.DOOM);self.assertEqual([s[5] for s in b.steps if s[0]=='block'],[0,1,1]*2);self.assertEqual(sum(s[0]=='require_card' and s[3]=='blocked' and s[5]==1 for s in b.steps),8);self.assertEqual(sum(s[0]=='cast' and s[1] in ('bounce_a','bounce_b') for s in b.steps),4);self.assertEqual(b.cards['reach_a'][2],b.cards['reach_b'][2]);self.assertEqual(b.cards['reach_a'][2],'hand');self.assertNotIn('Trample',self.o['Air Elemental']['keywords']);self.assertIn('Flying',self.o['Air Elemental']['keywords']);self.assertTrue(any(s[0]=='cast' and s[1]=='foil' for s in b.steps))
 def test_Briefing_real_permission_source_choice_regular_cost_and_exile(self):
  b=self.board(m.BRIEFING);self.assertEqual(self.o['Mission Briefing']['mana_cost'],'{U}{U}');self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(b.cards['deck0_0'][2],'exile');self.assertEqual(b.cards['deck0_1'][2],'graveyard');self.assertEqual(b.life,[20,18]);self.assertEqual(sum(s[0]=='bind_internal_effect' and s[1]=='permission' and s[5]==902 for s in b.steps),2);self.assertEqual(sum(s[0]=='activate' and s[1]=='permission' for s in b.steps),2);self.assertTrue(any(s[0]=='set_mana' and s[8]==4 and s[5]==1 for s in b.steps));self.assertFalse(any(s[0]=='cast_graveyard' for s in b.steps))
 def test_Rain_draws_after_current_Surveil_then_dealt_self_damage(self):
  b=self.board(m.RAIN);self.assertEqual(b.life,[18,20]);self.assertEqual([b.cards[r][0] for r in b.zones[0]['hand']],['Hill Giant','Island','Mountain']);self.assertEqual([b.cards[r][0] for r in b.zones[0]['library']],['Plains','Craw Wurm','Spellbook','Swamp']);self.assertEqual({b.cards[r][0] for r in b.zones[0]['graveyard']},{'Shock','Grizzly Bears','Notion Rain'})
 def test_replay_determinism_schema_and_no_forged_history(self):
  from generate_cases import OPS,PROPERTIES
  for cid in m.MODES:
   b=self.board(cid);self.assertEqual(b.steps,self.board(cid).steps);self.assertTrue(all(s[0] in OPS for s in b.steps));self.assertTrue(all(s[3] in PROPERTIES for s in b.steps if s[0] in ('assert_card','require_card')));self.assertEqual(len(b.steps),len(list(m.shaped_steps(b.steps))));self.assertEqual(b.steps[-1][0],'assert_recorded_state');self.assertTrue(m.GAPS[cid])
class Matrix(Controls):
 def novel(self,cid,mode,p=0):
  r=next(v['registry'] for v in self.pin['sources'].values() if v['registry']['csvid']==cid);b=m.Scene(r,p,mode,self.rows,self.o);b.play();return b
 def test_all_matrix_operations_deterministic_and_no_forged_state(self):
  from generate_cases import OPS,PROPERTIES
  for cid in m.MODES:
   for mode,p in m.mode_seats(cid):
    b=self.novel(cid,mode,p);self.assertEqual(b.steps,self.novel(cid,mode,p).steps);self.assertTrue(all(s[0] in OPS for s in b.steps));self.assertTrue(all(s[3] in PROPERTIES for s in b.steps if s[0] in ('assert_card','require_card')));self.assertFalse(any(s[0] in ('set_life','set_counter','dispatch_event','create_legacy','set_library') for s in b.steps));self.assertEqual(b.steps[-1][0],'assert_recorded_state')
 def test_human_reorder_and_unambiguous_first_draw(self):
  b=self.novel(m.DOOM,'keep_reordered');self.assertEqual([b.cards[r][0] for r in b.zones[0]['library'][:2]],['Grizzly Bears','Shock']);self.assertFalse(b.zones[0]['graveyard']);self.assertEqual(sum(s[0]=='choose_optional_zone' for s in b.steps),4)
  b=self.novel(m.RAIN,'ordered_first_draw');self.assertEqual(self.o['Spirit of the Labyrinth']['oracle_text'],"Each player can't draw more than one card each turn.");self.assertEqual(self.o['Spirit of the Labyrinth']['mana_cost'],'{1}{W}');self.assertEqual([b.cards[r][0] for r in b.zones[0]['hand']],['Hill Giant','Grizzly Bears']);self.assertEqual(b.cards[b.zones[0]['library'][0]][0],'Shock');self.assertEqual(b.life,[18,20]);self.assertTrue(any(s[0]=='cast' and s[1]=='draw_limit' for s in b.steps))
 def test_real_life_cost_repeat_tap_and_prevention(self):
  b=self.novel(m.DOOM,'repeat');self.assertEqual(b.life,[16,20]);self.assertEqual(len(b.zones[0]['graveyard']),4);self.assertEqual(sum(s[0]=='activate' and s[1]=='source' for s in b.steps),4)
  b=self.novel(m.DOOM,'tapped_usable');self.assertEqual(b.taps['source'],1);self.assertEqual(b.taps['tap_tool'],1);self.assertEqual(self.o['Icy Manipulator']['mana_cost'],'{4}')
  b=self.novel(m.DOOM,'life_is_cost');self.assertEqual(b.life,[18,20]);self.assertTrue(any(s[0]=='cast' and s[1]=='prevention' for s in b.steps));b=self.novel(m.RAIN,'prevention');self.assertEqual(b.life,[20,20]);self.assertEqual(len(b.zones[0]['hand']),3)
 def test_real_normal_cost_sorcery_permission_and_timing_gate(self):
  b=self.novel(m.BRIEFING,'sorcery_permission');self.assertEqual(self.o['Divination']['mana_cost'],'{2}{U}');self.assertEqual(b.cards['deck0_0'][0],'Divination');self.assertEqual(b.cards['deck0_0'][2],'exile');self.assertEqual([b.cards[r][0] for r in b.zones[0]['hand']],['Hill Giant','Island','Mountain']);self.assertEqual(b.life,[20,20]);self.assertTrue(any(s[0]=='set_mana' and s[8]==0 and s[5]==2 for s in b.steps));self.assertTrue(any(s[0]=='set_mana' and s[8]==2 and s[5]==1 for s in b.steps))
  b=self.novel(m.BRIEFING,'off_turn_sorcery');self.assertTrue(any(s[0]=='advance_scheduled_turn' and s[5]==1 for s in b.steps));self.assertEqual(b.cards['deck0_0'][2],'graveyard');self.assertEqual([s[5] for s in b.steps if s[0]=='activate' and s[1]=='permission'],[0,0]);self.assertFalse(any(s[0]=='cast_graveyard' for s in b.steps))
 def test_card_identity_source_departure_and_expiry(self):
  b=self.novel(m.BRIEFING,'grave_shift');self.assertEqual(b.cards['deck0_1'][2],'library');self.assertEqual(b.zones[0]['library'][0],'deck0_1');self.assertEqual(b.cards['deck0_0'][2],'exile');self.assertEqual([s[5] for s in b.steps if s[0]=='choose_number'],[0,0])
  b=self.novel(m.BRIEFING,'source_departure');self.assertEqual(b.zones[0]['library'][0],'source');self.assertEqual(b.cards['deck0_0'][2],'exile')
  b=self.novel(m.BRIEFING,'chosen_leaves');self.assertEqual(b.cards['deck0_0'][2],'exile');self.assertTrue(any(s[0]=='require_can_activate' and s[1]=='permission' and s[5]==0 for s in b.steps));self.assertEqual(b.life,[20,20]);b=self.novel(m.BRIEFING,'expiry');self.assertEqual(b.cards['deck0_0'][2],'graveyard');self.assertTrue(any(s[0]=='cleanup' for s in b.steps));self.assertTrue(any(s[0]=='require_card' and s[1]=='permission' and s[3]=='in_play' and s[5]==0 for s in b.steps))
 def test_empty_short_windows_and_countered_no_Surveil(self):
  b=self.novel(m.DOOM,'empty_library');self.assertFalse(b.zones[0]['library']);self.assertEqual(b.life,[18,20]);self.assertFalse(any(s[0]=='choose_zone_card' for s in b.steps));b=self.novel(m.RAIN,'short_surveil_window');self.assertEqual([b.cards[r][0] for r in b.zones[0]['hand']],['Hill Giant','Island','Mountain']);self.assertFalse(b.zones[0]['library'])
  for cid in m.MODES:
   b=self.novel(cid,'countered');self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(len(b.zones[0]['library']),8);self.assertFalse(any(s[0]=='choose_zone_card' for s in b.steps));self.assertTrue(any(s[0]=='cast_response' for s in b.steps))
if __name__=='__main__':unittest.main()
