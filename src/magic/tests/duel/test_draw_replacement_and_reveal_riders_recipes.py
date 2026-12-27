"""Ordinary-discovery guards; all fixtures/pins are loaded from this private stage."""
import copy,json,pathlib,sys,unittest
HERE=pathlib.Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel').is_dir());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import draw_replacement_and_reveal_riders_recipes as m
class Contract(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.p=json.loads(m.PROFILE.read_bytes());cls.o={n:v['oracle'] for g in ('sources','witnesses') for n,v in cls.p[g].items()};cls.rows={n:v['registry'] for g in ('sources','witnesses') for n,v in cls.p[g].items()}
 def scene(self,cid,mode=None,p=0):
  r=next(v['registry'] for v in self.p['sources'].values() if v['registry']['csvid']==cid);b=m.Scene(r,p,mode or m.MODES[cid][0],self.rows,self.o);b.play();return b
 def declaration(self,cid):
  p=next(v for v in self.p['sources'].values() if v['registry']['csvid']==cid);d=dict(family=m.FAMILY,version=2,params=dict(csvid=cid,mana_cost=p['oracle']['mana_cost']),oracle_text=p['oracle']['oracle_text'],variants=m.variants(dict(csvid=cid)));return p,d
 def test_exact_eight(self):self.assertEqual(m.PILOT_IDS,{3686,10335,7582,13126,5860,19512,1913,2676});self.assertEqual(len(self.p['sources']),16)
 def test_whole_oracle_and_cost_guard(self):
  p,d=self.declaration(m.LICH)
  for k,v in [('oracle_text','Draw a card.'),('mana_cost','{G}'),('power','3'),('type_line','Enchantment')]:
   changed=copy.deepcopy(p['oracle']);changed[k]=v
   with self.assertRaises(ValueError):m.spec(d,changed)
 def test_distinct_declared_variants_and_params(self):
  p,d=self.declaration(m.ABUNDANCE);d['variants']*=2
  with self.assertRaises(ValueError):m.spec(d,p['oracle'])
  p,d=self.declaration(m.ABUNDANCE);d['params']['extra']=0
  with self.assertRaises(ValueError):m.spec(d,p['oracle'])
 def test_witness_whole_record_guard(self):
  o=copy.deepcopy(self.o);o['Murder']['oracle_text']='Destroy target artifact.'
  with self.assertRaises(ValueError):m.validate_witnesses(o,self.rows)
 def test_source_and_driver_real_paid_actions(self):
  for cid in m.PILOT_IDS:
   b=self.scene(cid);self.assertTrue(any(s[0]=='cast' and s[1]=='source' for s in b.steps));self.assertTrue(any(s[0]=='require_card' and s[1]=='source' and s[3]=='in_hand' and s[5]==0 for s in b.steps));self.assertTrue(any(s[0]=='cast' and s[1]=='driver' for s in b.steps))
 def test_both_seats_and_snapshot_replay(self):
  for cid in m.PILOT_IDS:
   for mode in m.MODES[cid]:self.assertEqual([p for x,p in m.mode_seats(cid) if x==mode],[0,1])
   b=self.scene(cid);self.assertEqual(b.steps[-1][0],'assert_recorded_state');self.assertTrue(any(s[0]=='ai_roundtrip' for s in b.steps))
 def test_no_forged_history_callbacks_or_stats(self):
  banned={'set_life','set_counter','set_power','set_toughness','reset_death_history','set_card_available','dispatch_event','set_history'}
  for cid in m.PILOT_IDS:
   for mode,p in m.mode_seats(cid):self.assertTrue(banned.isdisjoint(s[0] for s in self.scene(cid,mode,p).steps))
 def test_abundance_land_and_nonland_are_distinct(self):
  a=self.scene(m.ABUNDANCE,'land');b=self.scene(m.ABUNDANCE,'nonland');self.assertEqual([a.cards[r][0] for r in a.zones[0]['hand']],['Forest']);self.assertEqual([b.cards[r][0] for r in b.zones[0]['hand']],['Spellbook']);self.assertTrue(a.draw_receipts[0]['replacement']);self.assertEqual([a.cards[r][0] for r in a.zones[0]['library'][-2:]],['Spellbook','Grizzly Bears'])
 def test_abundance_decline_is_genuine_draw(self):
  b=self.scene(m.ABUNDANCE,'decline');self.assertFalse(b.draw_receipts[0]['replacement']);self.assertEqual(b.cards[b.zones[0]['hand'][0]][0],'Spellbook');self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[2,2])
 def test_abundance_notice_precedes_bottom_selection(self):
  b=self.scene(m.ABUNDANCE);choices=[s[0] for s in b.steps if s[0] in ('choose_dialog','choose_zone','choose_zone_card')];self.assertEqual(choices[:3],['choose_dialog','choose_zone','choose_zone_card'])
 def test_sages_all_matching_and_grave_unchanged(self):
  b=self.scene(m.SAGES);self.assertEqual([b.cards[r][0] for r in b.zones[0]['hand']],['Grizzly Bears','Ornithopter']);self.assertEqual([b.cards[r][0] for r in b.zones[0]['graveyard']],['Hill Giant','Reach Through Mists']);self.assertEqual(b.cards[b.zones[0]['library'][-1]][0],'Forest')
 def test_sages_zero_matches_and_empty_are_not_draw_loss(self):
  b=self.scene(m.SAGES,'no_creatures');self.assertFalse(b.zones[0]['hand']);self.assertEqual([b.cards[r][0] for r in b.zones[0]['library'][-3:]],['Forest','Spellbook','Island'])
  b=self.scene(m.SAGES,'empty_library');self.assertFalse(b.zones[0]['hand']);self.assertFalse(any(s[0]=='choose_zone' for s in b.steps));self.assertTrue(b.draw_receipts[0]['replacement'])
 def test_tomorrow_alternate_consumed_selection_not_ai_guess(self):
  for p in (0,1):
   b=self.scene(m.TOMORROW,'alternate',p);self.assertEqual([b.cards[r][0] for r in b.zones[p]['hand']],['Spellbook']);self.assertTrue(any(s[0]=='choose_zone_card' and s[4]==p and s[5]==b.rows['Spellbook']['csvid'] for s in b.steps))
 def test_tomorrow_short_and_empty_boundaries(self):
  for mode,n in [('short_one',0),('short_two',1),('empty_library',0)]:
   b=self.scene(m.TOMORROW,mode);self.assertEqual(len(b.zones[0]['library']),n);self.assertTrue(b.draw_receipts[0]['replacement'])
 def test_scrivener_empty_logical_hand_pending_spell(self):
  b=self.scene(m.SCRIVENER);self.assertEqual(b.life,[19,20]);self.assertEqual([b.cards[r][0] for r in b.zones[0]['hand']],['Forest','Island']);self.assertEqual(b.cards['driver'][2],'graveyard')
 def test_scrivener_hand_one_and_sequential_recheck(self):
  self.assertEqual(self.scene(m.SCRIVENER,'one_in_hand').life,[20,20]);b=self.scene(m.SCRIVENER,'draw_two');self.assertEqual(b.life,[19,20]);self.assertEqual(len(b.zones[0]['hand']),3);self.assertEqual([r['replacement'] for r in b.draw_receipts],[True,False])
 def test_plagiarize_distinct_own_library_redirect(self):
  b=self.scene(m.PLAGIARIZE);self.assertEqual([b.cards[r][0] for r in b.zones[0]['hand']],['Forest']);self.assertFalse(b.zones[1]['hand']);self.assertEqual(b.cards[b.zones[1]['library'][0]][0],'Divination');self.assertEqual(b.cards['driver'][1:],(1,'graveyard'))
 def test_plagiarize_cleanup_and_own_draw_foils(self):
  b=self.scene(m.PLAGIARIZE,'expiry');self.assertEqual([b.cards[r][0] for r in b.zones[1]['hand']],['Divination']);self.assertFalse(b.zones[0]['hand']);self.assertFalse(b.active)
  b=self.scene(m.PLAGIARIZE,'own_draw');self.assertEqual([b.cards[r][0] for r in b.zones[0]['hand']],['Forest'])
 def test_plagiarize_self_and_natural_drafts_not_forced(self):
  self.assertNotIn('self_target',m.MODES[m.PLAGIARIZE]);self.assertNotIn('natural_draw',m.MODES[m.PLAGIARIZE]);self.assertIn('preparation gap',' '.join(m.GAPS[m.PLAGIARIZE]))
 def test_lich_rejected_cards_to_grave_not_bottom(self):
  b=self.scene(m.LICH);self.assertEqual([b.cards[r][0] for r in b.zones[0]['hand']],['Grizzly Bears']);self.assertEqual([b.cards[r][0] for r in b.zones[0]['graveyard']],['Hill Giant','Spellbook','Forest','Reach Through Mists']);self.assertEqual(b.cards[b.zones[0]['library'][0]][0],'Island')
 def test_lich_real_life_repeat_while_tapped(self):
  b=self.scene(m.LICH,'repeat_life');self.assertEqual(b.life,[12,20]);self.assertTrue(b.tapped);self.assertEqual(sum(s[0]=='activate' for s in b.steps),4);self.assertFalse(any(s[0]=='choose_target' for s in b.steps))
 def test_lich_paid_destroy_then_cleanup_destroy(self):
  b=self.scene(m.LICH,'cleanup');ops=[(s[0],s[1]) for s in b.steps];a=ops.index(('cast','removal'));c=ops.index(('cleanup',''));d=ops.index(('cast','removal2'));self.assertLess(a,c);self.assertLess(c,d);self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(b.life,[16,20]);self.assertEqual(self.o['Murder']['oracle_text'],'Destroy target creature.')
 def test_renewal_library_creature_does_not_die_from_play(self):
  b=self.scene(m.RENEWAL);self.assertFalse(b.zones[0]['hand']);self.assertIn('Grizzly Bears',[b.cards[r][0] for r in b.zones[0]['graveyard']])
 def test_renewal_own_death_and_foreign_controller_owner_hand(self):
  for mode in ('death_return','foreign_owned_death'):
   b=self.scene(m.RENEWAL,mode);self.assertEqual(b.owners['victim'],0);self.assertEqual(b.cards['victim'][1:],(0,'hand'))
  b=self.scene(m.RENEWAL,'foreign_owned_death');self.assertEqual(b.cards['borrow'][1:],(1,'graveyard'));self.assertTrue(any(s[0]=='bind_permanent_copy' and s[1]=='victim' and s[4]==1 for s in b.steps))
 def test_renewal_noncreature_grave_and_nondrawn_card_foil(self):
  b=self.scene(m.RENEWAL,'noncreature_foil');self.assertEqual(b.cards['victim'][2],'graveyard');self.assertFalse(b.zones[0]['hand']);b=self.scene(m.RENEWAL,'noncreature_draw');self.assertEqual([b.cards[r][0] for r in b.zones[0]['hand']],['Forest'])
 def test_crypt_player_stamped_pay_and_discard(self):
  for p in (0,1):
   a=self.scene(m.CRYPT,'other_pay',p);d=self.scene(m.CRYPT,'other_discard',p);self.assertEqual(a.life[1-p],17);self.assertEqual(d.life[1-p],20);self.assertEqual([s[4] for s in a.steps if s[0]=='choose_dialog'],[1-p,1-p]);self.assertEqual([a.cards[r][0] for r in a.zones[1-p]['hand']],['Grizzly Bears']);self.assertFalse(d.zones[1-p]['hand'])
 def test_crypt_noncreature_no_payment_choice(self):
  b=self.scene(m.CRYPT,'noncreature');self.assertEqual(b.life,[20,20]);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[0,0]);self.assertEqual([b.cards[r][0] for r in b.zones[0]['hand']],['Forest']);other=self.scene(m.CRYPT,'noncreature',1);self.assertFalse(any(s[0]=='choose_dialog' for s in other.steps))
 def test_natural_draw_uses_real_schedule_untap_upkeep_before_draw(self):
  for cid in (m.ABUNDANCE,m.SAGES,m.TOMORROW,m.SCRIVENER,m.RENEWAL,m.CRYPT):
   b=self.scene(cid,'natural_draw');i=next(i for i,s in enumerate(b.steps) if s[0]=='draw_step');self.assertTrue(any(s[0]=='advance_scheduled_turn' for s in b.steps[:i]));self.assertTrue(any(s[0]=='upkeep_step' and s[4]==0 for s in b.steps[:i]));self.assertFalse(any(s[0]=='cast' for s in b.steps[next(j for j,s in enumerate(b.steps) if s[0]=='advance_scheduled_turn'):i]))


class FollowerContract(unittest.TestCase):
 setUpClass=classmethod(Contract.setUpClass.__func__)
 scene=Contract.scene
 def test_exact_follower_population(self):self.assertEqual(set(m.MODES)-m.PILOT_IDS,{393,2166,2772,6329,6330,8779,9698,15075});self.assertEqual(len(self.p['sources']),16)
 def test_printed_advance_activations_stop_before_dependent_input(self):
  for cid in (m.LAMP,m.WILDING,m.WIND):
   b=self.scene(cid);a=next(i for i,s in enumerate(b.steps) if s[0]=='require_can_activate');self.assertEqual(b.steps[a][5],1);self.assertTrue(any(s[0]=='activate' for s in b.steps[a+1:]));self.assertFalse(any(s[0]=='choose_x' for s in b.steps[:a]));self.assertTrue(any(s[0]=='assert_mana' for s in b.steps[a:]));self.assertIn('guard',' '.join(m.GAPS[cid]))
 def test_lamp_x_three_tap_and_actual_draw(self):
  b=self.scene(m.LAMP);self.assertTrue(b.tapped);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_x'],[3,3]);self.assertEqual([b.cards[r][0] for r in b.zones[0]['hand']],['Forest']);self.assertEqual(b.cards['source'][2],'battlefield')
  size=len(b.zones[0]['library'])
  self.assertEqual(b.unordered[0],{size-2,size-1})
 def test_weirding_real_nondrawer_life_and_owner_grave(self):
  b=self.scene(m.WEIRDING);self.assertEqual(b.drawer,1);self.assertEqual(b.life,[18,20]);self.assertFalse(b.zones[1]['hand']);self.assertEqual([b.cards[r][0] for r in b.zones[1]['graveyard']],['Hill Giant','Divination','Reach Through Mists']);self.assertEqual([s[4] for s in b.steps if s[0]=='choose_dialog'],[0,0])
 def test_rowen_basic_first_actual_extra_card(self):
  b=self.scene(m.ROWEN);self.assertEqual([b.cards[r][0] for r in b.zones[0]['hand']],['Forest','Grizzly Bears']);self.assertEqual(len(b.draw_receipts),1);self.assertEqual([s[4] for s in b.steps if s[0]=='choose_dialog'],[0,0])
 def test_wilding_real_token_is_not_seeded_in_setup(self):
  b=self.scene(m.WILDING);self.assertEqual(b.cards['bear'][2],'battlefield');self.assertFalse(any(s[0]=='bear' for s in b.setup));a=next(i for i,s in enumerate(b.steps) if s[0]=='bind_permanent_copy' and s[1]=='bear');self.assertEqual(b.steps[a-1][0],'refresh');self.assertEqual(self.rows['Bear']['csvid'],18694);self.assertIn('2/2 green Bear creature token',self.o[b.name]['oracle_text']);self.assertTrue(any(s[0]=='assert_card' and s[1]=='bear' and s[3]=='power' and s[5]==2 for s in b.steps));self.assertFalse(b.zones[0]['hand'])
 def test_words_returns_owners_without_draw(self):
  b=self.scene(m.WIND);self.assertEqual(b.cards['own_return'][1:],(0,'hand'));self.assertEqual(b.cards['other_return'][1:],(1,'hand'));self.assertEqual(len(b.zones[0]['library']),12)
 def test_seer_paid_cast_true_ready_tap_reveal_land_kept(self):
  b=self.scene(m.SEER);self.assertTrue(b.tapped);self.assertEqual([b.cards[r][0] for r in b.zones[0]['hand']],['Forest']);self.assertTrue(any(s[0]=='advance_scheduled_turn' for s in b.steps));self.assertEqual([s[4] for s in b.steps if s[0]=='choose_dialog'],[0,0]);self.assertEqual(self.p['sources'][b.name]['registry']['handler'],'manalinkeh_card_sindbad')
 def test_reflection_double_literal_card_count(self):
  b=self.scene(m.REFLECTION);self.assertEqual([b.cards[r][0] for r in b.zones[0]['hand']],['Forest','Grizzly Bears']);self.assertTrue(b.draw_receipts[0]['replacement'])
 def test_archive_life_gain_uses_real_modal_salve(self):
  b=self.scene(m.ARCHIVE);self.assertEqual(b.life,[26,20]);self.assertEqual(b.cards['driver'][0],'Healing Salve');a=next(i for i,s in enumerate(b.steps) if s[0]=='choose_dialog');c=next(i for i,s in enumerate(b.steps[a:],a) if s[0]=='cast' and s[1]=='driver');self.assertLess(a,c);self.assertEqual(b.steps[a][5],1)


class FullFollowerContract(unittest.TestCase):
 setUpClass=classmethod(Contract.setUpClass.__func__)
 scene=Contract.scene
 def test_unavailable_advance_paths_are_concise(self):
  for cid in (m.LAMP,m.WILDING,m.WIND):self.assertEqual(len(list(m.mode_seats(cid))),2)
 def test_weirding_allow_is_draw_without_life_loss(self):
  for mode in ('allow_other_draw','allow_own_draw'):
   b=self.scene(m.WEIRDING,mode);self.assertEqual(b.life,[20,20]);self.assertEqual(len(b.zones[b.drawer]['hand']),1);self.assertFalse(b.draw_receipts[0]['replacement'])
 def test_weirding_two_actual_denials_have_distinct_cards(self):
  b=self.scene(m.WEIRDING,'multiple_denials');self.assertEqual(b.life,[16,20]);self.assertEqual([b.cards[r][0] for r in b.zones[1]['graveyard']],['Hill Giant','Divination','Island','Divination']);self.assertFalse(b.zones[1]['hand'])
 def test_rowen_nonbasic_is_not_basic(self):
  for mode,n in [('nonbasic_first','Darksteel Citadel'),('nonland_first','Spellbook')]:
   b=self.scene(m.ROWEN,mode);self.assertEqual([b.cards[r][0] for r in b.zones[0]['hand']],[n]);self.assertEqual(sum(s[0]=='choose_dialog' for s in b.steps),2)
 def test_rowen_next_draw_same_turn_is_not_first_again(self):
  b=self.scene(m.ROWEN,'second_same_turn');self.assertEqual([b.cards[r][0] for r in b.zones[0]['hand']],['Forest','Grizzly Bears','Island']);self.assertEqual(sum(s[0]=='choose_dialog' for s in b.steps),2)
 def test_rowen_real_lifecycle_resets_first_draw(self):
  b=self.scene(m.ROWEN,'reset_next_turn');self.assertEqual([b.cards[r][0] for r in b.zones[0]['hand']],['Forest','Grizzly Bears','Island','Spellbook']);self.assertEqual(sum(s[0]=='choose_dialog' for s in b.steps),4);self.assertTrue(any(s[0]=='advance_scheduled_turn' for s in b.steps));self.assertFalse(any(s[0].startswith('reset_') for s in b.steps))
 def test_seer_discards_new_nonland_not_old_land(self):
  b=self.scene(m.SEER,'older_draw_foil');self.assertEqual([b.cards[r][0] for r in b.zones[0]['hand']],['Forest']);self.assertEqual([b.cards[r][0] for r in b.zones[0]['graveyard']],['Hill Giant','Reach Through Mists','Spellbook']);self.assertEqual(sum(s[0]=='advance_scheduled_turn' for s in b.steps),4)
 def test_seer_repeat_requires_actual_untap_spell(self):
  b=self.scene(m.SEER,'repeat');self.assertEqual(b.cards['untap'][0],'Vitalize');self.assertEqual(b.cards['untap'][2],'graveyard');self.assertTrue(any(s[0]=='cast' and s[1]=='untap' for s in b.steps));self.assertEqual([b.cards[r][0] for r in b.zones[0]['hand']],['Forest'])
 def test_reflection_two_events_become_four_draws(self):
  b=self.scene(m.REFLECTION,'multiple');self.assertEqual(len(b.zones[0]['hand']),4);self.assertEqual(len(b.draw_receipts),2);self.assertEqual([b.cards[r][0] for r in b.zones[0]['hand']],['Forest','Grizzly Bears','Island','Spellbook'])
 def test_archive_life_scope_and_natural_first_exception(self):
  b=self.scene(m.ARCHIVE,'gain_other');self.assertEqual(b.life,[20,23]);b=self.scene(m.ARCHIVE,'outside_draw');self.assertEqual(len(b.zones[0]['hand']),2);self.assertTrue(b.draw_receipts[0]['replacement']);b=self.scene(m.ARCHIVE,'natural_draw');self.assertEqual(len(b.zones[0]['hand']),1);self.assertFalse(b.draw_receipts[0]['replacement'])
if __name__=='__main__':unittest.main()
