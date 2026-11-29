"""Installed discovery guards use only this module/profile and own CSVID homes."""
import copy,json,pathlib,sys,unittest
HERE=pathlib.Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel').is_dir());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import named_and_typed_library_reveal_effects_recipes as m
class Controls(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.pin=json.loads(m.PROFILE.read_bytes());cls.o={n:p['oracle'] for g in ('sources','witnesses') for n,p in cls.pin[g].items()};cls.rows={n:p['registry'] for g in ('sources','witnesses') for n,p in cls.pin[g].items()}
 def board(self,cid):
  r=next(p['registry'] for p in self.pin['sources'].values() if p['registry']['csvid']==cid);b=m.Scene(r,0,m.MODES[cid][0],self.rows,self.o);b.play();return b
 def test_five_exact_full_records_and_own_home_discovery(self):
  self.assertEqual(set(m.MODES),{741,3335,4978,6070,17812});self.assertEqual(len(m.EARLY_CONTROLS),5)
  for cid in m.MODES:
   homes=list((HERE/'data/cases/cards').glob(f'*/{cid:05d}-*.json'));self.assertEqual(len(homes),1);h=json.loads(homes[0].read_bytes());p=next(v for v in self.pin['sources'].values() if v['registry']['csvid']==cid);self.assertEqual(h['card'],p['registry']['name']);m.spec(h['recipes'][0],p['oracle'])
 def test_partial_oracle_parameter_and_variant_rejected(self):
  for cid in m.MODES:
   p=next(v for v in self.pin['sources'].values() if v['registry']['csvid']==cid);o=p['oracle'];d=dict(family=m.FAMILY,version=2,params=dict(csvid=cid,mana_cost=o['mana_cost']),oracle_text=o['oracle_text'],variants=m.variants(dict(csvid=cid)));m.spec(d,o)
   bad=copy.deepcopy(o);bad['oracle_text']='Draw a card.'
   with self.assertRaises(ValueError):m.spec(d,bad)
   bad=copy.deepcopy(d);bad['params']['chosen_type']=0
   with self.assertRaises(ValueError):m.spec(bad,o)
   bad=copy.deepcopy(d);bad['variants']*=2
   with self.assertRaises(ValueError):m.spec(bad,o)
 def test_whole_witness_identity(self):
  m.validate_witnesses(self.o,self.rows);bad=copy.deepcopy(self.o);bad['Craw Wurm']['type_line']='Creature — Bird'
  with self.assertRaises(ValueError):m.validate_witnesses(bad,self.rows)
  self.assertIn('Wurm',self.o['Craw Wurm']['type_line']);self.assertEqual(self.o['Mise']['mana_cost'],'{U}')
 def test_real_paid_cast_zero_final_mana_no_raw_callback(self):
  for cid in m.MODES:
   b=self.board(cid);self.assertEqual(sum(s[0]=='cast' and s[1]=='source' for s in b.steps),2);self.assertFalse(any(s[0]=='require_can_cast' for s in b.steps));self.assertTrue(any(s[0]=='set_mana' and s[5]>0 for s in b.steps))
 def test_tap_sources_really_mature_and_tap(self):
  for cid in (m.PETRA,m.WOOD,m.SHAMAN):
   b=self.board(cid);self.assertEqual(sum(s[0]=='activate' for s in b.steps),2);self.assertTrue(any(s[0]=='untap_step' and s[4]==0 for s in b.steps));self.assertTrue(any(s[0]=='untap_step' and s[4]==1 for s in b.steps));self.assertTrue(any(s[0]=='require_card' and s[3]=='sick' and s[5]==0 for s in b.steps));self.assertTrue(b.tapped)
 def test_petra_real_target_name_and_required_library_move(self):
  b=self.board(m.PETRA);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_player'],[0,0]);self.assertEqual(b.cards['deck0_0'][2],'hand');self.assertEqual(len(b.zones[0]['library']),4);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_card_name'],[self.rows['Craw Wurm']['csvid']]*2)
 def test_wood_and_research_independent_count_destinations(self):
  for cid,rest,count in ((m.WOOD,'graveyard',4),(m.RESEARCH,'exile',7)):
   b=self.board(cid);self.assertEqual(sum(b.cards[f'deck0_{i}'][2]=='hand' for i in range(count)),2);self.assertTrue(all(b.cards[f'deck0_{i}'][2] in ('hand',rest) for i in range(count)));self.assertEqual(b.cards[f'deck0_{count}'][2],'library');self.assertEqual([s[5] for s in b.steps if s[0]=='choose_zone'],[-1,-1]);self.assertFalse(any(s[0]=='choose_zone_card' for s in b.steps))
 def test_shaman_real_subtype_dialog_target_dialog_notice(self):
  b=self.board(m.SHAMAN);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[2,0,0]*2);self.assertEqual([s[1] for s in b.steps if s[0]=='choose_target'],['type_witness']*2);self.assertFalse(any(s[0]=='choose_card_name' for s in b.steps));self.assertEqual(b.cards['deck0_0'][2],'hand');self.assertEqual(b.cards['type_witness'][2],'battlefield')
 def test_mise_three_actual_drawn_prefix_not_put_plus_three(self):
  b=self.board(m.MISE);self.assertEqual([b.cards[f'deck0_{i}'][2] for i in range(5)],['hand','hand','hand','library','library']);self.assertEqual(b.cards['source'][2],'graveyard');self.assertFalse(any(s[0]=='activate' for s in b.steps));self.assertIn('draw three cards',self.o['Mise']['oracle_text'])
 def test_shapes_and_replay_deterministic_no_forged_history(self):
  from generate_cases import OPS
  for cid in m.MODES:
   b=self.board(cid);self.assertEqual(b.steps,self.board(cid).steps);self.assertEqual(len(b.steps),len(list(m.shaped_steps(b.steps))));self.assertTrue(all(s[0] in OPS for s in b.steps));self.assertEqual(b.steps[-1][0],'assert_recorded_state');self.assertFalse(any(s[0] in ('dispatch_event','set_counter','set_life','set_sick','set_card_available','create_legacy') for s in b.steps));self.assertTrue(m.GAPS[cid])
class Expansion(Controls):
 def scene(self,cid,mode,actor=0):
  row=next(p['registry'] for p in self.pin['sources'].values() if p['registry']['csvid']==cid);b=m.Scene(row,actor,mode,self.rows,self.o);b.play();return b
 def test_explicit61_variants_include_exact_calibrated_first_modes(self):
  self.assertEqual(sum(len(m.variants(dict(csvid=c))) for c in m.MODES),61);self.assertEqual(len(m.NOVEL_CONTROLS),5)
  for cid in m.MODES:
   v=m.variants(dict(csvid=cid));self.assertEqual(len(v),len(set(v)));self.assertTrue(all(p==0 or (cid==m.PETRA and mode=='cross_owner' and p==1) for mode,p in m.mode_seats(cid)))
 def test_petra_cross_controller_targets_human_owner_library(self):
  b=self.scene(m.PETRA,'cross_owner',1);self.assertEqual(b.cards['source'][1],1);self.assertEqual(b.cards['deck0_0'][2],'hand');self.assertEqual(b.cards['deck1_0'][2],'library');self.assertEqual([(s[4],s[5]) for s in b.steps if s[0]=='choose_player'],[(1,0)]*2);self.assertTrue(all(s[4]==0 for s in b.steps if s[0]=='choose_card_name'))
 def test_no_match_remainders_and_nonbasic_name_are_independent(self):
  b=self.scene(m.WOOD,'no_match');self.assertTrue(all(b.cards[f'deck0_{i}'][2]=='graveyard' for i in range(4)));self.assertEqual(b.cards['deck0_4'][2],'library')
  b=self.scene(m.RESEARCH,'nonbasic_name');self.assertEqual(b.cards['deck0_0'][2],b.cards['deck0_3'][2]);self.assertEqual(b.cards['deck0_0'][2],'hand');self.assertEqual(b.cards['deck0_7'][2],'library');self.assertTrue(all(s[5]==self.rows['Bojuka Bog']['csvid'] for s in b.steps if s[0]=='choose_card_name'))
 def test_shaman_noncreature_empty_and_real_type_choice_keep_oracle(self):
  b=self.scene(m.SHAMAN,'noncreature_foil');self.assertEqual(b.cards['deck0_0'][0],'Forest');self.assertEqual(b.cards['deck0_0'][2],'graveyard');self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[2,0,0]*2)
  b=self.scene(m.SHAMAN,'empty_library');self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[2,0]*2)
 def test_real_counter_stops_selector_and_source_lost_preserves_effect(self):
  for cid in m.MODES:
   b=self.scene(cid,'countered');self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(b.cards['reply'][2],'graveyard');self.assertFalse(any(s[0] in ('choose_card_name','choose_dialog','choose_zone') for s in b.steps));self.assertEqual(sum(s[0]=='cast_response' for s in b.steps),2)
  for cid in (m.PETRA,m.WOOD,m.SHAMAN):
   b=self.scene(cid,'source_lost');self.assertEqual(b.cards['source'][2],'hand');self.assertEqual(b.cards['remove_tool'][2],'graveyard');self.assertTrue(any(s[0]=='activate' and s[1]=='remove_tool' for s in b.steps))
 def test_current_library_is_changed_only_by_real_paid_tome(self):
  for cid in m.MODES:
   b=self.scene(cid,'current_library');self.assertEqual(b.cards['deck0_0'][2],'hand');self.assertTrue(any(s[0]=='activate' and s[1]=='draw_tool' and s[5]==1 for s in b.steps));self.assertTrue(any(s[0]=='set_mana' and s[8]==0 and s[5]==4 for s in b.steps));self.assertFalse(any(s[0] in ('set_library','set_drawn_count','set_card_available') for s in b.steps))
 def test_draw_versus_put_uses_real_printed_damage_witness(self):
  self.assertIn('Whenever an opponent draws a card',self.o['Nekusar, the Mindrazer']['oracle_text'])
  for cid,mode,life in ((m.MISE,'draw_not_put',17),(m.WOOD,'put_not_draw',20),(m.RESEARCH,'put_not_draw',20),(m.PETRA,'put_not_draw',20)):
   b=self.scene(cid,mode);self.assertEqual(b.life[0],life);self.assertEqual(b.cards['draw_witness'][1],1)
 def test_new_shapes_and_literal_metadata_control_preservation_policy(self):
  from generate_cases import OPS
  for cid in m.MODES:
   for mode,p in m.mode_seats(cid):
    b=self.scene(cid,mode,p);self.assertEqual(b.steps,self.scene(cid,mode,p).steps);self.assertTrue(all(s[0] in OPS for s in b.steps));self.assertEqual(len(b.steps),len(list(m.shaped_steps(b.steps))));self.assertFalse(any(s[0] in ('set_counter','set_sick','dispatch_event','create_legacy','set_card_available') for s in b.steps));self.assertTrue(all(s[4]==0 for s in b.steps if s[0]=='choose_card_name'))
if __name__=='__main__':unittest.main()
