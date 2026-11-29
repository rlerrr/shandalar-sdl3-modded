"""Self-contained discovery guards; select only this family's own CSVID homes."""
import copy,json,pathlib,sys,unittest
HERE=pathlib.Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel').is_dir());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import graveyard_library_restoration_effects_recipes as m
class Controls(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.pin=json.loads(m.PROFILE.read_bytes());cls.o={n:p['oracle'] for g in ('sources','witnesses') for n,p in cls.pin[g].items()};cls.rows={n:p['registry'] for g in ('sources','witnesses') for n,p in cls.pin[g].items()}
 def board(self,cid):
  r=next(p['registry'] for p in self.pin['sources'].values() if p['registry']['csvid']==cid);b=m.Scene(r,0,m.MODES[cid][0],self.rows,self.o);b.play();return b
 def test_eight_own_homes_and_whole_source_records(self):
  self.assertEqual(set(m.MODES),{8474,4484,4333,11647,6307,3452,15906,2349});self.assertEqual(len(m.EARLY_CONTROLS),8)
  for cid in m.MODES:
   homes=list((HERE/'data/cases/cards').glob(f'*/{cid:05d}-*.json'));self.assertEqual(len(homes),1);h=json.loads(homes[0].read_bytes());p=next(v for v in self.pin['sources'].values() if v['registry']['csvid']==cid);m.spec(h['recipes'][0],p['oracle']);self.assertEqual(h['card'],p['registry']['name'])
 def test_whole_oracle_parameters_and_variants_are_guarded(self):
  for cid in m.MODES:
   p=next(v for v in self.pin['sources'].values() if v['registry']['csvid']==cid);o=p['oracle'];d=dict(family=m.FAMILY,version=2,params=dict(csvid=cid,mana_cost=o['mana_cost']),oracle_text=o['oracle_text'],variants=m.variants(dict(csvid=cid)));m.spec(d,o)
   bad=copy.deepcopy(o);bad['oracle_text']='Put a card into hand.'
   with self.assertRaises(ValueError):m.spec(d,bad)
   bad=copy.deepcopy(d);bad['params']['mode']=0
   with self.assertRaises(ValueError):m.spec(bad,o)
   bad=copy.deepcopy(d);bad['variants']*=2
   with self.assertRaises(ValueError):m.spec(bad,o)
 def test_witness_and_token_records_are_not_fabricated(self):
  m.validate_witnesses(self.o,self.rows);bad=copy.deepcopy(self.o);bad['Walking Corpse']['type_line']='Creature â€” Human'
  with self.assertRaises(ValueError):m.validate_witnesses(bad,self.rows)
  self.assertEqual(self.rows['Spirit']['csvid'],18829);self.assertEqual(self.o['Spirit']['layout'],'token');self.assertEqual(self.pin['token_contract']['printed_color_mask'],32);self.assertEqual(self.pin['token_contract']['shared_token_oracle'],self.o['Spirit'])
 def test_real_preparation_precedes_empty_stack_capture_and_paid_actions(self):
  for cid in m.MODES:
   b=self.board(cid);prep=next(i for i,s in enumerate(b.steps) if s[0]=='prepare_graveyard_abilities');capture=next(i for i,s in enumerate(b.steps) if s[0]=='capture');paid=next(i for i,s in enumerate(b.steps) if s[0] in ('cast','play_land'));self.assertLess(prep,capture);self.assertLess(capture,paid);self.assertFalse(any(s[0]=='require_can_cast' for s in b.steps));self.assertEqual(b.pools,[list(m.ZERO),list(m.ZERO)])
 def test_actual_land_play_C_output_and_Mind_Stone_spend(self):
  for cid in m.LANDS:
   b=self.board(cid);self.assertEqual(sum(s[0]=='play_land' and s[1]=='source' for s in b.steps),2);self.assertTrue(any(s[0]=='assert_mana' and s[8]==0 and s[5]==2 for s in b.steps));self.assertEqual(sum(s[0]=='cast' and s[1]=='spend' for s in b.steps),2);self.assertEqual(b.cards['spend'][2],'battlefield');self.assertEqual(self.o['Mind Stone']['mana_cost'],'{2}')
 def test_recycling_printed_charge_is_separate_from_one_generic_reserve(self):
  for cid,color in ((m.ACADEMY,2),(m.STRONGHOLD,1)):
   b=self.board(cid);self.assertTrue(any(s[0]=='set_mana' and s[8]==color and s[5]==1 for s in b.steps));self.assertTrue(any(s[0]=='assert_mana' and s[8]==0 and s[5]==1 for s in b.steps));self.assertEqual(b.cards['target'][2],'library');self.assertEqual(b.zones[0]['library'][0],'target')
 def test_legend_uniqueness_uses_second_actual_copy_and_native_choice(self):
  for cid in m.LEGENDS:
   b=self.board(cid);self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(b.cards['legend_copy'][2],'battlefield');self.assertEqual(sum(s[0]=='choose_target' and s[1]=='source' for s in b.steps),2);self.assertTrue(any(s[0]=='untap_step' for s in b.steps));self.assertTrue(any(s[0] in ('cast','play_land') and s[1]=='legend_copy' for s in b.steps))
 def test_Hua_real_maturity_own_turn_and_Crossroads_nontap_repeat(self):
  b=self.board(m.HUA);self.assertTrue(any(s[0]=='require_card' and s[3]=='sick' and s[5]==0 for s in b.steps));self.assertEqual(b.zones[0]['library'][0],'target')
  b=self.board(m.CROSSROADS);self.assertEqual([b.cards[r][0] for r in b.zones[0]['library'][:2]],['Grizzly Bears','Craw Wurm']);self.assertEqual(sum(s[0]=='activate' and s[1]=='source' for s in b.steps),4);self.assertNotIn('source',b.taps)
 def test_Revival_both_actual_phyrexian_payments_and_owner_libraries(self):
  b=self.board(m.REVIVAL);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_number'],[0,1]*2);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_player'],[1,0]*2);self.assertEqual(b.life,[18,20]);self.assertEqual(b.zones[1]['library'][0],'foreign_target');self.assertEqual(b.zones[0]['library'][0],'target');self.assertEqual(b.cards['source'][2],b.cards['followup'][2]);self.assertEqual(b.cards['source'][2],'graveyard')
 def test_Forgotten_both_positions_real_white_spirits_and_Flying_combat(self):
  b=self.board(m.FORGOTTEN);self.assertEqual(b.zones[1]['library'][0],'foreign_target');self.assertEqual(b.zones[0]['library'][-1],'target');self.assertEqual(len(b.tokens),2);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[0,1]*2)
  for prop,v in (('power',1),('toughness',1),('color',32),('token',1),('subtype_Spirit',1)):self.assertTrue(any(s[0]=='assert_matching_permanents' and s[3]==prop and s[5]==v for s in b.steps))
  self.assertTrue(any(s[0]=='block' and s[1]=='ground' and s[2]=='spirit0' and s[5]==0 for s in b.steps));self.assertTrue(any(s[0]=='combat_damage' for s in b.steps));self.assertEqual(b.life,[20,19]);self.assertTrue(all(s[7]>=0 for s in b.steps if s[0]=='bind_permanent'))
 def test_Digger_top_grave_from_actual_Shock_history_and_no_selector(self):
  b=self.board(m.DIGGER);self.assertEqual(sum(s[0]=='cast' and s[1]=='shock' for s in b.steps),2);self.assertEqual(b.zones[0]['library'][-1],'shock');self.assertEqual(b.cards['shock'][2],'library');self.assertEqual(b.life,[20,18]);self.assertFalse(any(s[0] in ('choose_zone_card','choose_target') for s in b.steps));self.assertTrue(any(s[0]=='assert_zone_card' and s[6]==3 for s in b.steps))
 def test_supported_shapes_replay_and_no_forged_history(self):
  from generate_cases import OPS
  for cid in m.MODES:
   b=self.board(cid);self.assertEqual(b.steps,self.board(cid).steps);self.assertTrue(all(s[0] in OPS for s in b.steps));self.assertEqual(len(b.steps),len(list(m.shaped_steps(b.steps))));self.assertEqual(b.steps[-1][0],'assert_recorded_state');self.assertFalse(any(s[0] in ('dispatch_event','set_counter','set_life','set_sick','set_card_available','create_legacy','set_library') for s in b.steps));self.assertTrue(m.GAPS[cid])
class Expansion(Controls):
 def scene(self,cid,mode):
  row=next(p['registry'] for p in self.pin['sources'].values() if p['registry']['csvid']==cid);b=m.Scene(row,1 if mode=='mirror' else 0,mode,self.rows,self.o);b.play();return b
 def test_explicit82_variants_and_new_only_effect_controls(self):
  self.assertEqual(sum(len(m.variants(dict(csvid=c))) for c in m.MODES),82);self.assertEqual(len(m.NOVEL_CONTROLS),8)
  for c in m.MODES:self.assertEqual(len(m.variants(dict(csvid=c))),len(set(m.variants(dict(csvid=c)))))
 def test_actual_mirrors_use_correct_grave_chooser_and_controller(self):
  for c in m.MODES:
   b=self.scene(c,'mirror');self.assertEqual(b.actor,1);self.assertTrue(any(s[0] in ('cast','play_land') and s[1]=='source' for s in b.steps));self.assertTrue(all(s[4]==1 for s in b.steps if s[0]=='choose_zone_card'))
  b=self.scene(m.GROTTO,'mirror');self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps));self.assertEqual(b.cards['target'][1:],[1,'library'] if False else (1,'library'))
 def test_typed_filter_observes_nonpermanent_Zombie_without_illegal_pick(self):
  b=self.scene(m.GROTTO,'typed_filters');self.assertTrue(any(s[0]=='observe_search_filters' and s[5]==1 for s in b.steps));cid=self.rows['Nameless Inversion']['csvid'];self.assertTrue(any(s[0]=='assert_offered_legal_card' and s[7]==cid and s[5]==1 for s in b.steps));self.assertTrue(all(s[5]!=cid for s in b.steps if s[0]=='choose_zone_card'));self.assertEqual(b.cards['kindred_zombie'][2],'graveyard');self.assertEqual(b.cards['target'][2],'library')
 def test_exact_printed_land_fee_and_real_negative_prefixes(self):
  for c in (m.ACADEMY,m.STRONGHOLD):
   b=self.scene(c,'exact_fee');self.assertFalse(any(s[0]=='set_mana' and s[8]==0 and s[5]==2 for s in b.steps));self.assertTrue(any(s[0]=='set_mana' and s[8]==0 and s[5]==1 for s in b.steps));self.assertEqual(b.cards['target'][2],'library')
  for c,mode in ((m.CROSSROADS,'short_fee'),(m.DIGGER,'short_fee'),(m.HUA,'sick'),(m.HUA,'opponent_turn'),(m.HUA,'after_attackers')):
   b=self.scene(c,mode);self.assertTrue(any(s[0]=='require_can_activate' and s[1]=='source' and s[5]==0 for s in b.steps));self.assertFalse(any(s[0]=='activate' and s[1]=='source' for s in b.steps));self.assertEqual(b.cards['target'][2],'graveyard')
 def test_real_lower_grave_shift_and_pending_source_return(self):
  for c in (m.ACADEMY,m.CROSSROADS,m.HUA,m.GROTTO,m.STRONGHOLD):
   b=self.scene(c,'grave_shift');self.assertEqual(b.zones[0]['library'][:2],['target','old_grave0']);self.assertEqual(b.cards['shift_spell'][2],'graveyard');self.assertTrue(any(s[0]=='cast' and s[1]=='shift_spell' for s in b.steps));self.assertTrue(any(s[0]=='choose_number' and s[5]==0 for s in b.steps))
   b=self.scene(c,'source_lost');self.assertEqual(b.cards['source'][2],'hand');self.assertEqual(b.cards['target'][2],'library');self.assertEqual(b.cards['bounce'][2],'graveyard')
 def test_actual_Crypt_exile_and_not_forgotten_all_target_loss_no_token(self):
  for c in (m.ACADEMY,m.CROSSROADS,m.HUA,m.GROTTO,m.STRONGHOLD):
   b=self.scene(c,'target_lost');self.assertEqual(b.cards['target'][2],'exile');self.assertEqual(b.cards['crypt'][2],'exile');self.assertTrue(any(s[0]=='activate' and s[1]=='crypt' for s in b.steps))
  b=self.scene(m.FORGOTTEN,'target_lost');self.assertFalse(b.tokens);self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps));self.assertEqual(b.cards['foreign_target'][2],'exile');self.assertEqual(b.cards['source'][2],'graveyard')
 def test_untargeted_latest_grave_is_current_at_resolution(self):
  b=self.scene(m.DIGGER,'top_changes');self.assertEqual(b.zones[0]['library'][-1],'shock');self.assertEqual(b.cards['target'][2],'graveyard');self.assertEqual(b.life,[20,18])
  b=self.scene(m.DIGGER,'source_lost');self.assertEqual(b.zones[0]['library'][-1],'bounce');self.assertEqual(b.cards['source'][2],'hand')
  b=self.scene(m.DIGGER,'empty_grave');self.assertEqual(b.zones[0]['graveyard'],[]);self.assertEqual(len(b.zones[0]['library']),5);self.assertTrue(any(s[0]=='activate' and s[1]=='source' for s in b.steps))
  b=self.scene(m.DIGGER,'two_returns');self.assertEqual(b.zones[0]['library'][-2:],['shock','shock2']);self.assertEqual(b.life,[20,16])
 def test_actual_Spirit_death_ceases_without_graveyard_token(self):
  b=self.scene(m.FORGOTTEN,'token_dies');self.assertFalse(b.tokens);self.assertEqual(b.cards['spirit0'][2],'ceased');self.assertFalse(any(b.cards[r][0]=='Spirit' for r in b.zones[0]['graveyard']));self.assertTrue(any(s[0]=='block' and s[1]=='air' and s[5]==1 for s in b.steps));self.assertTrue(any(s[0]=='assert_card' and s[1]=='air' and s[3]=='damage' and s[5]==1 for s in b.steps))
 def test_every_new_scene_is_deterministic_and_uses_supported_actions(self):
  from generate_cases import OPS
  for c in m.MODES:
   for mode,p in m.mode_seats(c):
    b=self.scene(c,mode);self.assertEqual(b.steps,self.scene(c,mode).steps);self.assertTrue(all(s[0] in OPS for s in b.steps));self.assertEqual(len(b.steps),len(list(m.shaped_steps(b.steps))));self.assertEqual(b.steps[-1][0],'assert_recorded_state');self.assertFalse(any(s[0] in ('dispatch_event','set_counter','set_life','set_sick','set_library','create_legacy','set_card_available') for s in b.steps))
if __name__=='__main__':unittest.main()
