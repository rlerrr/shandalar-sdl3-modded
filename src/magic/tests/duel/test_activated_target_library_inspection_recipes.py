"""Local identity, printed cost, chooser ordering and physical effect guards."""
import copy,json,pathlib,sys,unittest
HERE=pathlib.Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel').is_dir());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import activated_target_library_inspection_recipes as m
class Controls(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.pin=json.loads(m.PROFILE.read_bytes());cls.o={n:v['oracle'] for group in ('sources','witnesses') for n,v in cls.pin[group].items()};cls.rows={n:v['registry'] for group in ('sources','witnesses') for n,v in cls.pin[group].items()}
 def scene(self,cid):
  row=next(v['registry'] for v in self.pin['sources'].values() if v['registry']['csvid']==cid);b=m.Scene(row,0,m.MODES[cid][0],self.rows,self.o);b.play();return b
 def test_exact_four_positive_controls_no_follower(self):
  self.assertEqual(set(m.MODES),{2809,3550,7897,7985,9608});self.assertEqual(len(m.EARLY_CONTROLS),4);self.assertEqual(sum(len(list(m.mode_seats(c))) for c in m.MODES),116);self.assertIn(3550,m.MODES)
 def test_whole_source_and_declaration_reject_native_override(self):
  for cid in m.MODES:
   pin=next(v for v in self.pin['sources'].values() if v['registry']['csvid']==cid);o=pin['oracle'];d=dict(family=m.FAMILY,version=2,params=dict(csvid=cid,mana_cost=o['mana_cost']),oracle_text=o['oracle_text'],variants=m.variants(dict(csvid=cid)));self.assertEqual(m.spec(d,o)['csvid'],cid)
   bad=copy.deepcopy(o);bad['oracle_text']='Look at a card.'
   with self.assertRaises(ValueError):m.spec(d,bad)
   bad=copy.deepcopy(d);bad['params']['native_blue_fee']=2
   with self.assertRaises(ValueError):m.spec(bad,o)
   d['variants']*=2
   with self.assertRaises(ValueError):m.spec(d,o)
 def test_whole_witnesses_and_true_blue_permanents(self):
  bad=copy.deepcopy(self.o);bad['Wind Drake']['colors']=[]
  with self.assertRaises(ValueError):m.validate_witnesses(bad,self.rows)
  self.assertEqual(self.o['Wind Drake']['colors'],['U']);self.assertEqual(self.o['Prodigal Sorcerer']['colors'],['U']);self.assertEqual(self.o['Moonring Island']['colors'],[])
 def test_sources_actually_paid_or_land_played_before_activation(self):
  for cid in m.MODES:
   b=self.scene(cid);first=next(i for i,s in enumerate(b.steps) if s[0] in ('cast','play_land'));activate=next(i for i,s in enumerate(b.steps) if s[0]=='activate');self.assertLess(first,activate);self.assertFalse(any(s[0]=='require_can_cast' for s in b.steps));self.assertEqual(b.cards['source'][2],'battlefield')
 def test_wand_measured_display_then_real_payment_dialog(self):
  b=self.scene(m.WAND);self.assertEqual(b.life,[18,20]);self.assertEqual(b.cards['deck1_0'][2],'graveyard');self.assertEqual([s[5] for s in b.steps if s[0]=='choose_zone'],[-1,-1]);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[0,0]);done=next(i for i,s in enumerate(b.steps) if s[0]=='choose_zone');dialog=next(i for i,s in enumerate(b.steps) if s[0]=='choose_dialog');self.assertLess(done,dialog)
 def test_informant_hybrid_fee_and_display_selection_are_independent(self):
  b=self.scene(m.INFORMANT);self.assertEqual(self.o[b.name]['mana_cost'],'{1}{U/B}');self.assertEqual(m.source_fee(self.o[b.name]),[1,0,1,0,0,0]);self.assertEqual((self.o[b.name]['power'],self.o[b.name]['toughness']),('1','2'));self.assertEqual(b.cards['deck1_0'][2],'graveyard');self.assertEqual(b.life,[20,20]);self.assertFalse(any(s[0] in ('choose_dialog','choose_zone') for s in b.steps));self.assertEqual([s[5] for s in b.steps if s[0]=='choose_zone_card'],[self.rows['Craw Wurm']['csvid']]*2)
 def test_witch_sacrifice_before_player_then_actual_top_two_choice(self):
  b=self.scene(m.WITCH);payer=next(i for i,s in enumerate(b.steps) if s[0]=='choose_target');player=next(i for i,s in enumerate(b.steps) if s[0]=='choose_player');activate=next(i for i,s in enumerate(b.steps) if s[0]=='activate');choice=next(i for i,s in enumerate(b.steps) if s[0]=='choose_zone_card');self.assertLess(payer,player);self.assertLess(player,activate);self.assertLess(activate,choice);self.assertEqual(b.cards['payer'][2],'graveyard');self.assertEqual(b.cards['deck1_1'][2],'exile');self.assertEqual(b.cards['deck1_0'][2],'library');self.assertFalse(b.tapped);self.assertFalse(any(s[0]=='advance_scheduled_turn' for s in b.steps))
 def test_witch_pending_cost_guard_precedes_resolution_intents(self):
  b=self.scene(m.WITCH);cost=next(i for i,s in enumerate(b.steps) if s[0]=='require_card' and s[1]=='payer' and s[3]=='in_play');zone=next(i for i,s in enumerate(b.steps) if s[0]=='choose_zone_card');self.assertLess(cost,zone);self.assertEqual(b.steps[cost][5],0)
 def test_moonring_real_land_etbt_untap_and_printed_one_blue_payment(self):
  b=self.scene(m.MOONRING);self.assertIn('{U}, {T}',self.o[b.name]['oracle_text']);self.assertEqual(self.o[b.name]['mana_cost'],'');self.assertEqual(sum(s[0]=='play_land' for s in b.steps),2);self.assertFalse(any(s[0]=='cast' for s in b.steps));self.assertEqual(sum(s[0]=='advance_scheduled_turn' for s in b.steps),4);self.assertEqual(b.pools[0],[0,0,1,0,0,0]);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[1,1]);self.assertEqual(b.cards['deck1_0'][2],'library');self.assertTrue(b.tapped)
 def test_each_target_is_real_other_owner_and_snapshot_offer_is_exact(self):
  for cid in m.MODES:
   b=self.scene(cid);self.assertEqual(b.target,1);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_player'],[1,1]);self.assertTrue(any(s[0]=='assert_offered_count' and s[5]==(2 if cid==m.WITCH else 1) for s in b.steps));self.assertEqual([b.cards[r][0] for r in b.zones[0]['library']],['Plains','Hill Giant','Island','Craw Wurm','Mountain']);self.assertTrue(any(s[0]=='assert_offered_card' for s in b.steps))
 def test_only_actual_human_choices_no_forged_events_or_optional_ack(self):
  from generate_cases import OPS
  bad={'set_life','set_counter','set_sick','set_history','dispatch_event','create_legacy','choose_optional_zone','ai_turns'}
  for cid in m.MODES:
   b=self.scene(cid);self.assertTrue(bad.isdisjoint(s[0] for s in b.steps));self.assertTrue(all(s[0] in OPS for s in b.steps));self.assertEqual(len(list(m.shaped_steps(b.steps))),len(b.steps));self.assertEqual(b.steps,self.scene(cid).steps);self.assertEqual(b.steps[-1][0],'assert_recorded_state');self.assertTrue(all(s[4]==0 for s in b.steps if s[0].startswith('choose_')))


class PilotMatrix(Controls):
 def scenario(self,cid,mode,p=0):
  row=next(v['registry'] for v in self.pin['sources'].values() if v['registry']['csvid']==cid);b=m.Scene(row,p,mode,self.rows,self.o);b.play();return b
 def test_complete_scope_and_explicit_ai_policy_holds(self):
  self.assertEqual(sum(len(list(m.mode_seats(c))) for c in m.MODES),116);self.assertIn(3550,m.MODES);self.assertEqual({mode for mode,p in m.mode_seats(m.INFORMANT) if p}, {'empty_library','short_fee','sick','short_cast','countered'})
 def test_wand_land_decline_and_two_real_payments(self):
  for p in (0,1):
   b=self.scenario(m.WAND,'land_top',p);self.assertEqual(b.life,[20,20]);self.assertEqual(b.cards[f'deck{b.target}_0'][2],'library');self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps))
   b=self.scenario(m.WAND,'decline',p);self.assertEqual(b.life,[20,20]);self.assertEqual(b.cards[f'deck{b.target}_0'][2],'library');self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[1,1])
   b=self.scenario(m.WAND,'repeat',p);self.assertEqual(b.life[p],16);self.assertEqual(b.cards[f'deck{b.target}_0'][2],'graveyard');self.assertEqual(b.cards[f'deck{b.target}_1'][2],'graveyard');self.assertEqual(sum(s[0]=='activate' and s[1]=='source' for s in b.steps),4)
 def test_empty_libraries_never_queue_a_display_or_find(self):
  for cid in (m.WAND,m.INFORMANT,m.WITCH,m.MOONRING):
   for p in (0,1):
    b=self.scenario(cid,'empty_library',p);self.assertEqual(b.zones[b.target]['library'],[]);self.assertFalse(any(s[0] in ('choose_zone','choose_zone_card') for s in b.steps));self.assertFalse(any(s[0]=='assert_offered_count' for s in b.steps))
 def test_countered_and_short_cast_only_claim_source_prefix(self):
  for cid in (m.WAND,m.INFORMANT,m.WITCH):
   for p in (0,1):
    b=self.scenario(cid,'short_cast',p);self.assertEqual(b.cards['source'][2],'hand');self.assertFalse(any(s[0]=='activate' for s in b.steps));self.assertTrue(any(s[0]=='cast' and s[5]==0 for s in b.steps))
    b=self.scenario(cid,'countered',p);self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(b.cards['reply'][2],'graveyard');self.assertFalse(any(s[0]=='activate' for s in b.steps));self.assertTrue(any(s[0]=='cast_response' for s in b.steps))
 def test_informant_black_is_real_alternative_and_ai_has_no_optional_hint(self):
  b=self.scenario(m.INFORMANT,'black_payment');self.assertTrue(any(s[0]=='set_mana' and s[4]==0 and s[8]==1 and s[5]==1 for s in b.steps));self.assertEqual(b.cards['deck1_0'][2],'graveyard');self.assertEqual(b.life,[20,20])
  b=self.scenario(m.INFORMANT,'decline');self.assertEqual(b.cards['deck1_0'][2],'library');self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps))
  for mode,p in m.mode_seats(m.INFORMANT):
   if p:
    b=self.scenario(m.INFORMANT,mode,p);self.assertFalse(any(s[0] in ('choose_zone','choose_zone_card','choose_dialog') for s in b.steps))
 def test_witch_self_sacrifice_and_ai_single_payer_not_strategy(self):
  for p in (0,1):
   b=self.scenario(m.WITCH,'sac_self',p);self.assertEqual(b.cards['source'][2],'graveyard');self.assertFalse(any(n=='Grizzly Bears' and q==p and z=='battlefield' for n,q,z in b.cards.values()));self.assertEqual(len(b.zones[b.target]['exile']),2)
   if p:self.assertFalse(any(s[0]=='choose_target' for s in b.steps));self.assertEqual([b.cards[r][0] for r in b.zones[b.target]['library'][:1]],['Forest'])
 def test_real_tapped_and_shroud_creatures_can_pay_sacrifice(self):
  b=self.scenario(m.WITCH,'sac_tapped');self.assertEqual(b.cards['payer'][2],'graveyard');self.assertTrue(any(s[0]=='activate' and s[1]=='tap_tool' for s in b.steps));self.assertTrue(any(s[0]=='require_card' and s[1]=='payer' and s[3]=='tapped' and s[5]==1 for s in b.steps))
  b=self.scenario(m.WITCH,'sac_shroud');self.assertIn('Shroud',self.o['Deadly Insect']['keywords']);self.assertEqual(b.cards['payer'][2],'graveyard');self.assertFalse(any(s[0]=='can_target_creature' for s in b.steps))
 def test_witch_real_foils_and_not_search_remain_independent(self):
  for mode,ref in (('foreign_payer_foil','foreign_foil'),('noncreature_foil','type_foil')):
   b=self.scenario(m.WITCH,mode);self.assertEqual(b.cards[ref][2],'battlefield');self.assertEqual(b.cards['payer'][2],'graveyard')
  b=self.scenario(m.WITCH,'not_search');self.assertEqual(b.cards['search_foil'][0],'Aven Mindcensor');self.assertEqual(b.cards['deck1_1'][2],'exile');self.assertTrue(any(s[0]=='assert_offered_count' and s[5]==2 for s in b.steps))
 def test_wand_destroy_and_informant_bounce_preserve_pending_effect(self):
  for cid,dest in ((m.WAND,'graveyard'),(m.INFORMANT,'hand')):
   b=self.scenario(cid,'source_lost');self.assertEqual(b.cards['source'][2],dest);self.assertEqual(b.cards['remove_tool'][2],'graveyard');self.assertEqual(b.cards['deck1_0'][2],'graveyard');self.assertTrue(any(s[0]=='assert_stack' and s[5]==2 for s in b.steps))
 def test_moonring_normal_blue_mana_and_look_are_separate(self):
  for p in (0,1):
   for mode in ('mana','one_blue_mana','opponent_blue_mana','nonblue_mana'):
    b=self.scenario(m.MOONRING,mode,p);self.assertEqual(b.pools[p],[0,0,1,0,0,0]);self.assertFalse(any(s[0] in ('choose_dialog','choose_player','choose_zone') for s in b.steps));self.assertTrue(b.tapped)
   b=self.scenario(m.MOONRING,'blue_two_look',p);self.assertEqual(b.pools[p],[0,0,1,0,0,0]);self.assertTrue(any(s[0]=='choose_player' for s in b.steps))
   if p:self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps))
 def test_moonring_enters_tapped_and_repeat_observes_each_printed_u(self):
  for p in (0,1):
   b=self.scenario(m.MOONRING,'enters_tapped',p);self.assertTrue(b.tapped);self.assertFalse(any(s[0]=='advance_scheduled_turn' for s in b.steps));self.assertTrue(any(s[0]=='activate' and s[5]==0 for s in b.steps))
   b=self.scenario(m.MOONRING,'repeat',p);self.assertEqual(sum(s[0]=='activate' and s[1]=='source' for s in b.steps),4);self.assertEqual(b.pools[p],[0,0,1,0,0,0])
 def test_short_fee_sickness_and_payable_repeat_tap_are_cost_receipts(self):
  for cid in (m.INFORMANT,m.WITCH):
   for p in (0,1):
    b=self.scenario(cid,'short_fee',p);self.assertTrue(any(s[0]=='require_can_activate' and s[5]==0 for s in b.steps));self.assertFalse(any(s[0] in ('choose_target','choose_player','choose_zone','choose_zone_card') for s in b.steps))
  b=self.scenario(m.INFORMANT,'sick');self.assertFalse(any(s[0]=='advance_scheduled_turn' for s in b.steps))
  b=self.scenario(m.INFORMANT,'tapped_again');self.assertTrue(any(s[0]=='activate' and s[5]==0 for s in b.steps));self.assertTrue(b.tapped)
 def test_full_matrix_explicit_ops_and_replay_determinism(self):
  from generate_cases import OPS
  for cid in m.MODES:
   for mode,p in m.mode_seats(cid):
    b=self.scenario(cid,mode,p);self.assertEqual(b.steps,self.scenario(cid,mode,p).steps);self.assertTrue(all(s[0] in OPS for s in b.steps));self.assertEqual(len(list(m.shaped_steps(b.steps))),len(b.steps));self.assertEqual(b.steps[-1][0],'assert_recorded_state');self.assertFalse(any(s[0] in ('set_life','set_counter','set_sick','create_legacy','dispatch_event','choose_optional_zone') for s in b.steps))


class MysticControl(Controls):
 def test_one_follower_control_plus_ninety_certified_pilots(self):
  self.assertEqual(m.FOLLOWER_CONTROLS,((3550,'look_other_0'),));self.assertIn(('look_other',0),list(m.mode_seats(m.MYSTIC)));self.assertEqual(sum(len(list(m.mode_seats(c))) for c in m.MODES),116)
 def test_mystic_is_real_paid_nontap_inspection_with_source_qualified_done(self):
  b=self.scene(m.MYSTIC);self.assertEqual(self.o[b.name]['mana_cost'],'{U}');self.assertIn('{1}{U}:',self.o[b.name]['oracle_text']);self.assertNotIn('{T}',self.o[b.name]['oracle_text']);self.assertEqual(b.pools[0],list(m.ZERO));self.assertFalse(b.tapped);self.assertFalse(any(s[0]=='advance_scheduled_turn' for s in b.steps));self.assertEqual([s[5] for s in b.steps if s[0]=='choose_zone'],[-1,-1]);self.assertFalse(any(s[0] in ('choose_zone_card','choose_dialog','choose_optional_zone') for s in b.steps));self.assertEqual([b.cards[r][0] for r in b.zones[1]['library']],['Craw Wurm','Hill Giant','Island','Forest','Swamp']);self.assertEqual(b.cards['source'][2],'battlefield');self.assertEqual(b.life,[20,20])


class MysticMatrix(Controls):
 def scenario(self,mode,p=0):
  row=self.pin['sources']['Rootwater Mystic']['registry'];b=m.Scene(row,p,mode,self.rows,self.o);b.play();return b
 def test_exact_twenty_six_mystic_variants_and_full116(self):
  self.assertEqual(len(list(m.mode_seats(m.MYSTIC))),26);self.assertEqual(sum(len(list(m.mode_seats(c))) for c in m.MODES),116);self.assertEqual(m.FOLLOWER_CONTROLS,((3550,'look_other_0'),))
 def test_both_target_owners_and_empty_request_boundaries(self):
  for p in (0,1):
   for mode,target in (('look_other',1-p),('look_own',p)):
    b=self.scenario(mode,p);self.assertEqual(b.target,target);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_player'],[target,target]);self.assertEqual([s[4] for s in b.steps if s[0]=='choose_zone'],[p,p]);self.assertEqual(b.life,[20,20]);self.assertEqual(b.pools[p],list(m.ZERO))
   b=self.scenario('empty_library',p);self.assertEqual(b.zones[b.target]['library'],[]);self.assertFalse(any(s[0] in ('choose_zone','assert_offered_count','assert_offered_card') for s in b.steps))
 def test_singleton_is_one_real_done_and_repeat_does_not_tap_or_wait(self):
  for p in (0,1):
   b=self.scenario('one_card',p);self.assertEqual(len(b.zones[b.target]['library']),1);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_zone'],[-1,-1])
   b=self.scenario('repeat',p);self.assertFalse(b.tapped);self.assertFalse(any(s[0]=='advance_scheduled_turn' for s in b.steps));self.assertEqual(sum(s[0]=='activate' and s[1]=='source' for s in b.steps),4);self.assertEqual(b.pools[p],list(m.ZERO))
 def test_icy_tapped_fresh_mystic_still_uses_its_nontap_ability(self):
  for p in (0,1):
   b=self.scenario('tapped_usable',p);self.assertTrue(b.tapped);self.assertFalse(any(s[0]=='advance_scheduled_turn' for s in b.steps));self.assertTrue(any(s[0]=='activate' and s[1]=='tap_tool' for s in b.steps));self.assertTrue(any(s[0]=='require_card' and s[1]=='source' and s[3]=='tapped' and s[5]==1 for s in b.steps));self.assertTrue(any(s[0]=='choose_zone' for s in b.steps))
 def test_missing_u_and_missing_total_generic_are_separate_real_shortages(self):
  for mode in ('short_fee','short_generic'):
   for p in (0,1):
    b=self.scenario(mode,p);self.assertTrue(any(s[0]=='require_can_activate' and s[5]==0 for s in b.steps));self.assertTrue(any(s[0]=='activate' and s[5]==0 for s in b.steps));self.assertFalse(any(s[0] in ('choose_player','choose_zone') for s in b.steps));self.assertEqual(b.cards['source'][2],'battlefield');self.assertEqual(b.pools[p],list(m.ZERO))
 def test_real_targeted_draw_changes_top_at_resolution_without_mystic_draw(self):
  for p in (0,1):
   b=self.scenario('top_changed',p);q=1-p;self.assertEqual(b.cards[f'deck{q}_0'][2],'hand');self.assertEqual(b.cards[b.zones[q]['library'][0]][0],'Hill Giant');self.assertEqual(len(b.zones[q]['hand']),3);self.assertEqual(len(b.zones[p]['hand']),2);self.assertEqual(b.cards['draw_tool'][1],q);self.assertTrue(any(s[0]=='activate' and s[1]=='draw_tool' for s in b.steps));self.assertTrue(any(s[0]=='assert_stack' and s[5]==2 for s in b.steps));self.assertTrue(any(s[0]=='assert_offered_card' and s[5]==self.rows['Hill Giant']['csvid'] for s in b.steps))
 def test_real_source_bounce_and_counter_prefix_preserve_intended_tail_scope(self):
  for p in (0,1):
   b=self.scenario('source_lost',p);self.assertEqual(b.cards['source'][2],'hand');self.assertEqual(b.cards['remove_tool'][2],'graveyard');self.assertTrue(any(s[0]=='assert_offered_count' and s[5]==1 for s in b.steps))
   b=self.scenario('countered',p);self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(b.cards['reply'][2],'graveyard');self.assertFalse(any(s[0]=='activate' for s in b.steps))
   b=self.scenario('short_cast',p);self.assertEqual(b.cards['source'][2],'hand');self.assertFalse(any(s[0]=='activate' for s in b.steps))
 def test_only_real_requests_and_stable_snapshot_operations(self):
  from generate_cases import OPS
  for mode,p in m.mode_seats(m.MYSTIC):
   b=self.scenario(mode,p);self.assertEqual(b.steps,self.scenario(mode,p).steps);self.assertTrue(all(s[0] in OPS for s in b.steps));self.assertEqual(len(list(m.shaped_steps(b.steps))),len(b.steps));self.assertEqual(b.steps[-1][0],'assert_recorded_state');self.assertFalse(any(s[0] in ('set_life','set_counter','set_sick','dispatch_event','create_legacy','choose_optional_zone') for s in b.steps))
if __name__=='__main__':unittest.main()
