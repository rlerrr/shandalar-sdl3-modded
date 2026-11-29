"""Self-contained pinned identity, payment and native reorder contract guards."""
import copy,json,pathlib,sys,unittest
HERE=pathlib.Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel').is_dir());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import activated_top_library_reordering_recipes as m
class Controls(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.pin=json.loads(m.PROFILE.read_bytes());cls.o={n:v['oracle'] for group in ('sources','witnesses') for n,v in cls.pin[group].items()};cls.rows={n:v['registry'] for group in ('sources','witnesses') for n,v in cls.pin[group].items()}
 def scene(self,cid,mode,p=0):
  row=next(v['registry'] for v in self.pin['sources'].values() if v['registry']['csvid']==cid);b=m.Scene(row,p,mode,self.rows,self.o);b.play();return b
 def test_exact_five_pilots_eight_transport_controls(self):
  self.assertEqual(set(m.MODES),{1543,1910,4612,6183,7626,9154});self.assertIn(9154,m.MODES);self.assertEqual(len(m.EARLY_CONTROLS),8);self.assertEqual(sum(len(list(m.mode_seats(c))) for c in m.MODES),148)
 def test_whole_oracle_and_declaration_are_exact(self):
  for cid in m.MODES:
   pin=next(v for v in self.pin['sources'].values() if v['registry']['csvid']==cid);o=pin['oracle'];d=dict(family=m.FAMILY,version=2,params=dict(csvid=cid,mana_cost=o['mana_cost']),oracle_text=o['oracle_text'],variants=m.variants(dict(csvid=cid)))
   self.assertEqual(m.spec(d,o)['csvid'],cid);bad=copy.deepcopy(o);bad['oracle_text']='Reorder cards.'
   with self.assertRaises(ValueError):m.spec(d,bad)
   bad=copy.deepcopy(d);bad['params']['native_count']=3
   with self.assertRaises(ValueError):m.spec(bad,o)
   d['variants']*=2
   with self.assertRaises(ValueError):m.spec(d,o)
 def test_whole_witness_and_types_independent(self):
  bad=copy.deepcopy(self.o);bad['Prodigal Sorcerer']['type_line']='Creature — Human'
  with self.assertRaises(ValueError):m.validate_witnesses(bad,self.rows)
  self.assertIn('Wizard',self.o['Prodigal Sorcerer']['type_line']);self.assertNotIn('Wizard',self.o['Craw Wurm']['type_line'])
 def test_every_source_is_real_paid_cast_before_activation(self):
  for cid,v in m.EARLY_CONTROLS:
   mode,p=v.rsplit('_',1);b=self.scene(cid,mode,int(p));cast=next(i for i,s in enumerate(b.steps) if s[0]=='cast');activate=next(i for i,s in enumerate(b.steps) if s[0]=='activate');self.assertLess(cast,activate);self.assertFalse(any(s[0]=='require_can_cast' for s in b.steps));self.assertEqual(b.pools[int(p)],list(m.ZERO));self.assertEqual(b.life,[20,20])
 def test_human_order_moves_each_actual_choice_to_front(self):
  for cid,mode in ((m.TOP,'reorder'),(m.AUGURY,'other_owner'),(m.SOOTHSAYING,'x_three'),(m.DEALER,'global_wizards'),(m.SORAMARO,'hand_three')):
   b=self.scene(cid,mode);self.assertEqual([b.cards[r][0] for r in b.zones[b.target]['library'][:3]],['Island','Craw Wurm','Forest']);plans=[s[5] for s in b.steps if s[0] in ('choose_zone_card','choose_zone')];self.assertEqual(plans,[self.rows['Craw Wurm']['csvid'],self.rows['Island']['csvid'],-1]*2)
 def test_augury_player_target_is_other_actual_owner_both_seats(self):
  for p in (0,1):
   b=self.scene(m.AUGURY,'other_owner',p);self.assertEqual(b.target,1-p);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_player'],[1-p]*2);self.assertEqual([b.cards[r][0] for r in b.zones[p]['library']],['Plains','Hill Giant','Island','Craw Wurm','Mountain']);self.assertEqual(b.shuffles,[0,0])
 def test_ai_no_unoffered_order_inputs_or_strategy_identity(self):
  b=self.scene(m.AUGURY,'other_owner',1);self.assertFalse(any(s[0] in ('choose_zone_card','choose_zone','assert_offered_count') for s in b.steps));self.assertEqual([b.cards[r][0] for r in b.zones[0]['library'][:3]],['Forest']*3)
 def test_top_draw_is_tap_real_draw_and_source_owner_top(self):
  b=self.scene(m.TOP,'draw_self_top',1);self.assertEqual(b.cards['source'][2],'library');self.assertEqual(b.zones[1]['library'][0],'source');self.assertEqual(b.cards['deck1_0'][2],'hand');self.assertTrue(b.tapped);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[1,1]);self.assertEqual(b.shuffles,[0,0])
 def test_top_reordering_does_not_tap(self):
  b=self.scene(m.TOP,'reorder');self.assertFalse(b.tapped);self.assertEqual(b.cards['source'][2],'battlefield');self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[0,0])
 def test_soothsaying_real_x_and_separate_printed_shuffle_fee(self):
  b=self.scene(m.SOOTHSAYING,'x_three');self.assertEqual([s[5] for s in b.steps if s[0]=='choose_x'],[3,3]);self.assertEqual(b.shuffles,[0,0]);self.assertFalse(b.tapped)
  b=self.scene(m.SOOTHSAYING,'shuffle',1);self.assertEqual(b.shuffles,[0,1]);self.assertFalse(any(s[0] in ('choose_x','choose_zone','choose_zone_card') for s in b.steps));self.assertEqual(sum(m.cost_from_oracle(dict(mana_cost='{3}{U}{U}'))),5)
 def test_wizard_global_count_and_real_sickness_wait(self):
  b=self.scene(m.DEALER,'global_wizards');self.assertEqual(sum('Wizard' in self.o[n]['type_line'] and z=='battlefield' for n,p,z in b.cards.values()),3);self.assertEqual(b.cards['own_wizard'][1],0);self.assertEqual(b.cards['foe_wizard'][1],1);self.assertEqual(sum(s[0]=='advance_scheduled_turn' for s in b.steps),4);self.assertTrue(b.tapped)
 def test_hand_count_is_actual_after_source_cast_no_tap(self):
  b=self.scene(m.SORAMARO,'hand_three');self.assertEqual(len(b.zones[0]['hand']),3);self.assertEqual(len(b.zones[1]['hand']),2);self.assertFalse(b.tapped);self.assertFalse(any(s[0]=='advance_scheduled_turn' for s in b.steps))
 def test_snapshot_replay_strict_choices_and_no_fabrication(self):
  from generate_cases import OPS
  bad={'set_life','set_counter','set_sick','set_history','create_legacy','dispatch_event','ai_turns'}
  for cid,v in m.EARLY_CONTROLS:
   mode,p=v.rsplit('_',1);b=self.scene(cid,mode,int(p));self.assertEqual(b.steps[-1][0],'assert_recorded_state');self.assertTrue(bad.isdisjoint(s[0] for s in b.steps));self.assertTrue(all(s[0] in OPS for s in b.steps));self.assertEqual(len(list(m.shaped_steps(b.steps))),len(b.steps));self.assertEqual(b.steps,self.scene(cid,mode,int(p)).steps)


class PilotMatrix(Controls):
 def test_full_five_pilot_only_scope(self):
  self.assertEqual(sum(len(list(m.mode_seats(c))) for c in m.MODES),148);self.assertIn(9154,m.MODES)
 def test_short_cast_really_keeps_source_in_hand(self):
  for cid in m.MODES:
   for p in (0,1):
    b=self.scene(cid,'short_cast',p);self.assertEqual(b.cards['source'][2],'hand');self.assertFalse(any(s[0]=='activate' for s in b.steps));self.assertTrue(any(s[0]=='cast' and s[5]==0 for s in b.steps));self.assertEqual(b.pools[p],list(m.ZERO))
 def test_countered_real_source_does_not_execute_ability(self):
  for cid in m.MODES:
   b=self.scene(cid,'countered');self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(b.cards['reply'][2],'graveyard');self.assertTrue(any(s[0]=='cast_response' for s in b.steps));self.assertFalse(any(s[0]=='activate' for s in b.steps))
 def test_singletons_have_one_measured_done_each_replay(self):
  for cid,mode in ((m.TOP,'one_card'),(m.AUGURY,'one_card'),(m.SOOTHSAYING,'x_one'),(m.DEALER,'nonwizard_foils'),(m.SORAMARO,'hand_one')):
   for p in (0,1):
    b=self.scene(cid,mode,p);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_zone'],[-1,-1]);self.assertFalse(any(s[0]=='choose_zone_card' for s in b.steps));self.assertFalse(any(s[0]=='choose_optional_zone' for s in b.steps))
 def test_empty_library_no_informational_intent(self):
  for cid in m.MODES:
   for p in (0,1):
    b=self.scene(cid,'empty_library',p);self.assertFalse(any(s[0] in ('choose_zone','choose_zone_card','choose_optional_zone') for s in b.steps));self.assertEqual(b.zones[b.target]['library'],[])
 def test_zero_x_fee_and_original_no_pool_oracle_admission(self):
  for p in (0,1):
   b=self.scene(m.SOOTHSAYING,'x_zero',p);self.assertEqual(b.pools[p],[1,0,0,0,0,0]);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_x'],[0,0]);self.assertFalse(any(s[0]=='choose_zone' for s in b.steps))
   b=self.scene(m.SOOTHSAYING,'zero_pool',p);self.assertEqual(b.pools[p],list(m.ZERO));at=next(i for i,s in enumerate(b.steps) if s[0]=='require_can_activate');self.assertEqual(b.steps[at][5],1);self.assertLess(at,next(i for i,s in enumerate(b.steps) if s[0]=='choose_dialog'))
 def test_actual_tap_witness_and_sickness_are_not_setters(self):
  for cid,mode in ((m.TOP,'tapped_reorder'),(m.TOP,'tapped_draw'),(m.SORAMARO,'tapped_usable')):
   b=self.scene(cid,mode);self.assertTrue(b.tapped);self.assertEqual(b.cards['tap_tool'][0],'Icy Manipulator');self.assertTrue(any(s[0]=='activate' and s[1]=='tap_tool' for s in b.steps));self.assertFalse(any(s[0] in ('set_tapped','set_sick') for s in b.steps))
  b=self.scene(m.DEALER,'sick');self.assertFalse(any(s[0]=='advance_scheduled_turn' for s in b.steps));self.assertTrue(any(s[0]=='require_can_activate' and s[5]==0 for s in b.steps))
 def test_real_public_wizard_ownership_and_typed_foils(self):
  for mode,owner in (('own_wizards',0),('opponent_wizards',1)):
   b=self.scene(m.DEALER,mode);self.assertEqual([p for n,p,z in b.cards.values() if n=='Prodigal Sorcerer'],[owner,owner]);self.assertEqual(b.amount(),3)
  b=self.scene(m.DEALER,'nonwizard_foils');self.assertEqual(b.amount(),1);self.assertEqual(sum(n=='Grizzly Bears' for n,p,z in b.cards.values()),2)
 def test_resolution_count_changes_are_real_paid_actions(self):
  b=self.scene(m.DEALER,'count_shrinks');self.assertEqual(b.cards['remove_tool'][2],'graveyard');self.assertEqual(b.cards['wizard0'][2],'hand');self.assertEqual(b.amount(),2);self.assertTrue(any(s[0]=='assert_stack' and s[5]==2 for s in b.steps))
  b=self.scene(m.DEALER,'source_lost');self.assertEqual(b.cards['source'][2],'hand');self.assertEqual(b.amount(),2)
  b=self.scene(m.SORAMARO,'hand_changes');self.assertEqual(b.cards['deck0_0'][2],'hand');self.assertEqual(b.amount(),3);self.assertEqual(b.cards['draw_tool'][0],'Jayemdae Tome');self.assertTrue(any(s[0]=='activate' and s[1]=='draw_tool' for s in b.steps))
 def test_top_real_draw_rebind_recast_and_destroyed_source(self):
  for p in (0,1):
   b=self.scene(m.TOP,'draw_recast',p);self.assertEqual(b.cards['source'][2],'battlefield');self.assertEqual(b.cards['draw_spell'][2],'graveyard');self.assertTrue(any(s[0]=='bind_hand' and s[1]=='source' for s in b.steps));self.assertFalse(b.tapped)
   b=self.scene(m.TOP,'source_lost',p);self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(b.cards['remove_tool'][2],'graveyard');self.assertEqual(b.cards[f'deck{p}_0'][2],'hand');self.assertNotIn('source',b.zones[p]['library'])
 def test_full_matrix_ops_explicit_serialization_and_snapshot(self):
  from generate_cases import OPS
  for cid in m.MODES:
   for mode,p in m.mode_seats(cid):
    b=self.scene(cid,mode,p);self.assertEqual(b.steps,self.scene(cid,mode,p).steps);self.assertTrue(all(s[0] in OPS for s in b.steps));self.assertEqual(len(list(m.shaped_steps(b.steps))),len(b.steps));self.assertEqual(b.steps[-1][0],'assert_recorded_state')


class SeerFollower(Controls):
 def test_printed_green_tap_and_exact_two_are_independent(self):
  for p in (0,1):
   b=self.scene(m.SEER,'reorder',p);self.assertEqual(b.amount(),2);self.assertEqual(self.o[b.name]['mana_cost'],'{2}{G}');self.assertEqual((self.o[b.name]['power'],self.o[b.name]['toughness']),('2','2'));self.assertIn('{G}, {T}',self.o[b.name]['oracle_text']);self.assertEqual(b.pools[p],list(m.ZERO));self.assertTrue(b.tapped);self.assertEqual(b.cards['source'][2],'battlefield')
 def test_real_seer_maturity_and_no_ai_order_intent(self):
  for p in (0,1):
   b=self.scene(m.SEER,'reorder',p);self.assertEqual(sum(s[0]=='advance_scheduled_turn' for s in b.steps),4)
   if p:self.assertFalse(any(s[0] in ('choose_zone_card','choose_zone') for s in b.steps))
   else:self.assertEqual([b.cards[r][0] for r in b.zones[p]['library'][:3]],['Island','Forest','Craw Wurm'])
 def test_seer_unpaid_green_sick_and_second_tap_are_real_denials(self):
  for mode in ('short_fee','sick','tapped_again'):
   for p in (0,1):
    b=self.scene(m.SEER,mode,p);self.assertTrue(any(s[0]=='require_can_activate' and s[5]==0 for s in b.steps));self.assertTrue(any(s[0]=='activate' and s[5]==0 for s in b.steps));self.assertFalse(any(s[0] in ('set_tapped','set_sick','set_counter','dispatch_event') for s in b.steps))
 def test_follower_scope_is_exact_twenty_new_variants(self):
  self.assertEqual(len(list(m.mode_seats(m.SEER))),20);self.assertEqual(sum(len(list(m.mode_seats(c))) for c in m.MODES),148);self.assertEqual(m.FOLLOWER_CONTROLS,((9154,'reorder_0'),(9154,'reorder_1')))
if __name__=='__main__':unittest.main()
