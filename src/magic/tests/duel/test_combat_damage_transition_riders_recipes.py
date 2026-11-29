"""Focused whole-record, real-action, ownership and capability-boundary guards."""
from copy import deepcopy
import unittest
import combat_damage_transition_riders_recipes as m
class Guards(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'}
  cls.oracle={n:p['oracle'] for group in ('sources','witnesses') for n,p in m.pins()[group].items()}
 def scene(self,cid,mode,p=0):
  n=next(n for n,x in m.pins()['sources'].items() if x['registry']['csvid']==cid)
  s=m.Scene(self.rows[n],p,mode,self.rows,self.oracle);s.play();return s
 def test_exact_eight_pilots(self):self.assertEqual(set(m.PILOT_IDS),{7524,9082,14017,8794,10166,11384,11762,19127});self.assertEqual(len(m.MODES),45)
 def test_whole_oracle_mutation_rejected(self):
  for n,p in m.pins()['sources'].items():
   for field,new in [('oracle_text',p['oracle']['oracle_text']+' Draw a card.'),('mana_cost','{0}'),('layout','transform')]:
    x=deepcopy(p['oracle']);x[field]=new
    with self.assertRaises(ValueError):m.shape(x,p['registry']['csvid'])
 def test_registry_mutation_rejected(self):
  rows=deepcopy(self.rows);rows['Ninja of the Deep Hours']['handler']='manalinkeh_card_dummy'
  with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,rows)
 def test_cost_version_and_variants_are_exact(self):
  for n,p in m.pins()['sources'].items():
   x=m.shape(p['oracle'],p['registry']['csvid']);d=dict(family=m.FAMILY,version=2,params=x,oracle_text=p['oracle']['oracle_text'],variants=m.variants(x));m.spec(d,p['oracle'])
   for change in ('cost','duplicate','version'):
    bad=deepcopy(d)
    if change=='cost':bad['params']['cost']=[0]*6
    elif change=='duplicate':bad['variants']+=bad['variants'][:1]
    else:bad['version']=1
    with self.assertRaises(ValueError):m.spec(bad,p['oracle'])
 def test_no_synthetic_counter_history_or_permission(self):
  for cid in m.MODES:
   for mode,p in m.mode_seats(cid):
    s=self.scene(cid,mode,p);self.assertFalse(any(x[0].startswith('set_') and x[0]!='set_mana' for x in s.steps));self.assertFalse(any(x[0] in ('destroy','reset_death_history') for x in s.steps))
 def test_every_scene_replays_real_actions_with_saved_refs(self):
  for cid in m.MODES:
   for mode,p in m.mode_seats(cid):
    ops=[x[0] for x in self.scene(cid,mode,p).steps]
    for op in ('capture','record_state','restore','ai_roundtrip','assert_recorded_state'):self.assertEqual(ops.count(op),1)
    self.assertLess(ops.index('capture'),ops.index('record_state'));self.assertLess(ops.index('restore'),ops.index('ai_roundtrip'))
 def test_ninjutsu_cost_after_real_blocker_completion(self):
  for p in (0,1):
   s=self.scene(m.NINJA,'ninjutsu',p);a=next(i for i,x in enumerate(s.steps) if x[0]=='advance_combat');b=next(i for i,x in enumerate(s.steps) if x[0]=='activate_hand');self.assertLess(a,b)
   self.assertEqual(s.cards['attacker'][2],'hand');self.assertEqual(s.cards['source'][2],'battlefield');self.assertEqual(s.life[1-p],18);self.assertEqual(s.cards['own_top'][2],'hand')
   self.assertTrue(any(x[:2]==('assert_card','source') and x[3]=='attacking' and x[5]==1 for x in s.steps))
 def test_hand_shortage_and_no_unblocked_attacker_are_real_denials(self):
  for mode in ('short_fee','blocked_guard','wrong_phase','no_attacker'):
   s=self.scene(m.NINJA,mode);self.assertEqual(s.cards['source'][2],'hand');self.assertEqual(s.cards['own_top'][2],'library');self.assertTrue(any(x[0]=='require_can_activate_hand' and x[5]==0 for x in s.steps))
 def test_ninja_normal_cost_and_noncombat_boundary(self):
  s=self.scene(m.NINJA,'normal_draw');self.assertTrue(any(x[:2]==('cast','source') for x in s.steps));self.assertEqual(s.cards['own_top'][2],'hand')
  s=self.scene(m.NINJA,'noncombat');self.assertEqual(s.cards['own_top'][2],'library');self.assertEqual(s.life[1],18)
 def test_champion_real_exile_return_and_no_eligible_sacrifice(self):
  for p in (0,1):
   a=self.scene(m.MOB,'champion_hit',p);self.assertEqual(a.cards['championed'][2],'exile')
   b=self.scene(m.MOB,'champion_return',p);self.assertEqual(b.cards['championed'][2],'battlefield');self.assertEqual(b.cards['source'][2],'hand')
   c=self.scene(m.MOB,'no_champion',p);self.assertEqual(c.cards['source'][2],'graveyard')
 def test_goblin_controller_and_subtype_foils(self):
  for mode,life in [('other_goblin',18),('non_goblin',18),('opposing_goblin',20)]:
   s=self.scene(m.MOB,mode);created=[v for v in s.cards.values() if v[0]=='Goblin Rogue'];self.assertEqual(len(created),int(mode=='other_goblin'));self.assertEqual(s.life[1],life)
 def test_blink_resets_real_counter_and_retriggers_actual_draw(self):
  for p in (0,1):
   s=self.scene(m.BRAGO,'two_targets',p);self.assertEqual(len(s.zones[p]['hand']),2);self.assertEqual(s.cards['draw2'][2],'hand');self.assertTrue(any(x[:2]==('cast','growth') for x in s.steps));self.assertTrue(any(x[:2]==('assert_card','other') and x[3]=='plus1_counters' and x[5]==0 for x in s.steps))
 def test_foreign_owned_blink_then_natural_owner_hand(self):
  for p in (0,1):
   s=self.scene(m.BRAGO,'foreign_owner',p);self.assertEqual(s.owners['other'],1-p);self.assertEqual(s.cards['other'],('Grizzly Bears',1-p,'hand'));self.assertEqual(s.cards['steal'][2],'graveyard');self.assertTrue(any(x[:2]==('cast','owner_probe') for x in s.steps))
 def test_blink_zero_and_noncombat_keep_counters(self):
  for mode in ('zero_targets','noncombat','blocked'):
   s=self.scene(m.BRAGO,mode);self.assertEqual(s.cards['draw2'][2],'library');self.assertTrue(any(x[:2]==('assert_card','other') and x[3]=='plus1_counters' and x[5]==1 for x in s.steps))
 def test_intet_actual_fee_and_native_attached_permission(self):
  s=self.scene(m.INTET,'free_spell');self.assertTrue(any(x[0]=='activate_granted_legacy' and x[7]==m.INTET for x in s.steps));self.assertFalse(any(x[0]=='play_exiled' for x in s.steps));self.assertEqual(s.cards['own_top'][2],'graveyard');self.assertEqual(s.cards['behind'][2],'hand')
 def test_hidden_exile_is_explicit_not_fake_public_slot(self):
  s=self.scene(m.INTET,'look');self.assertEqual(s.cards['own_top'][2],'hidden_exile');self.assertNotIn('own_top',s.zones[0]['exile']);self.assertTrue(any(x[0]=='assert_offered_count' and x[5]==1 for x in s.steps));self.assertTrue(any(x[0]=='assert_offered_card' and x[5]==self.rows['Reach Through Mists']['csvid'] for x in s.steps))
 def test_actual_source_departure_and_new_object_cannot_reuse_permission(self):
  s=self.scene(m.INTET,'source_left');self.assertEqual(sum(x[:2]==('cast','source') for x in s.steps),4);self.assertEqual(s.cards['source'][2],'battlefield');self.assertTrue(any(x[0]=='can_activate_granted_legacy' and x[5]==0 for x in s.steps))
 def test_free_spell_is_actual_cast_from_genuine_hand(self):
  for p in (0,1):
   a=self.scene(m.ARCHANGEL,'free_creature',p);self.assertEqual(a.cards['gift'][2],'battlefield')
   b=self.scene(m.ARCHANGEL,'free_targeted',p);self.assertEqual(b.cards['victim'][2],'hand');self.assertEqual(b.cards['gift'][2],'graveyard');self.assertTrue(any(x[0]=='choose_zone_card' and x[5]==self.rows['Unsummon']['csvid'] for x in b.steps))
 def test_proliferate_counter_setup_is_paid_and_oracle_all_kinds(self):
  s=self.scene(m.BIRD,'manual_two_kinds');self.assertTrue(any(x[:2]==('cast','worker') for x in s.steps));self.assertTrue(any(x[:2]==('activate','tapper') for x in s.steps));self.assertTrue(any(x[:2]==('assert_card','worker') and x[3]=='plus1_counters' and x[5]==2 for x in s.steps));self.assertTrue(any(x[:2]==('assert_counter','worker') and x[3]=='charge' and x[5]==2 for x in s.steps))
 def test_manual_foreign_and_zero_recipient_choices(self):
  s=self.scene(m.BIRD,'manual_foreign');self.assertEqual(s.cards['worker'][1],1)
  s=self.scene(m.BIRD,'manual_zero');self.assertTrue(any(x[:2]==('assert_counter','worker') and x[3]=='charge' and x[5]==1 for x in s.steps));self.assertTrue(any(x[0]=='choose_done_target' for x in s.steps))
 def test_skullbriar_retention_requires_real_reentry(self):
  for mode in ('death_return','exile_blink','exile_recover'):
   s=self.scene(m.SKULLBRIAR,mode);self.assertTrue(any(x[0]=='bind_permanent_copy' and x[5]==m.SKULLBRIAR for x in s.steps));self.assertTrue(any(x[:2]==('require_card','source') and x[3]=='plus1_counters' and x[5]==1 for x in s.steps));self.assertEqual(s.cards['source'][2],'battlefield')
 def test_skullbriar_hand_and_library_reset_are_actual_paid_recasts(self):
  for mode in ('hand_reset','library_reset'):
   s=self.scene(m.SKULLBRIAR,mode);self.assertEqual(sum(x[:2]==('cast','source') for x in s.steps),4);self.assertTrue(any(x[:2]==('assert_card','source') and x[3]=='plus1_counters' and x[5]==0 for x in s.steps))
 def test_varchild_opponent_tokens_are_not_seeded(self):
  for p in (0,1):
   s=self.scene(m.VARCHILD,'created_three',p);cid=self.rows['Survivor']['csvid'];self.assertFalse(any(x[3]==cid for x in s.setup));self.assertEqual(sum(s.cards[x][0]=='Survivor' for x in s.zones[1-p]['battlefield']),3)
 def test_real_survivor_restrictions_then_control_and_legal_attack(self):
  s=self.scene(m.VARCHILD,'restriction_and_control');self.assertTrue(any(x[0]=='attack' and x[5]==0 for x in s.steps));self.assertTrue(any(x[0]=='block' and x[5]==0 for x in s.steps));self.assertEqual(s.cards['source'][2],'hand');self.assertEqual(s.life[1],14);self.assertEqual(sum(s.cards[x][0]=='Survivor' for x in s.zones[0]['battlefield']),3)
 def test_declines_and_manual_ai_gaps_are_explicit(self):
  for cid,mode in m.HUMAN_ONLY:self.assertEqual([p for v,p in m.mode_seats(cid) if v==mode],[0])
  self.assertIn('AI',m.GAPS[m.BIRD][0]);self.assertIn('ownership',m.GAPS[m.VARCHILD][0])
 def test_returned_ninjutsu_cost_binds_actual_hand_object(self):
  for p in (0,1):
   steps=self.scene(m.NINJA,'ninjutsu',p).steps
   i=next(i for i,x in enumerate(steps) if x[:2]==('assert_card','attacker') and x[3]=='in_hand')
   self.assertEqual(steps[i-1][:2],('bind_hand_copy','attacker'));self.assertEqual(steps[i-1][5],self.rows['Grizzly Bears']['csvid'])
 def test_attached_free_play_finishes_actual_activation(self):
  for mode in ('free_spell','free_creature','flying_ground'):
   for p in (0,1):
    steps=self.scene(m.INTET,mode,p).steps;i=next(i for i,x in enumerate(steps) if x[0]=='activate_granted_legacy')
    tail=steps[i:];a=next(i for i,x in enumerate(tail) if x[0]=='assert_stack');b=next(i for i,x in enumerate(tail) if x[0]=='resolve')
    self.assertEqual(tail[a][5],1);self.assertLess(a,b);self.assertTrue(any(x[0]=='assert_stack' and x[5]==0 for x in tail[b:]))
 def test_real_pull_targets_player_at_cast_card_at_resolution(self):
  for p in (0,1):
   steps=self.scene(m.SKULLBRIAR,'exile_recover',p).steps
   i=next(i for i,x in enumerate(steps) if x[:2]==('cast','recover'))
   self.assertEqual(steps[i-1][0],'choose_player');self.assertEqual(steps[i-1][4:6],(p,p))
   j=next(j for j in range(i+1,len(steps)) if steps[j][0]=='choose_zone_card')
   self.assertEqual(steps[i+1][0],'assert_unused_choices');self.assertLess(i+1,j);self.assertEqual(steps[j][5],m.SKULLBRIAR);self.assertEqual(steps[j+1][0],'resolve')
 def test_all_frozen_45_whole_records_and_substantive_population(self):
  self.assertEqual(len(m.MODES),45);self.assertEqual(len(m.NEW_MODES),37);self.assertEqual(set(m.PILOT_IDS)&set(m.NEW_MODES),set());self.assertEqual(len(m.pins()['sources']),45)
 def test_copy_reward_is_real_token_and_owner_hand_probe(self):
  for cid in (1479,12954):
   s=self.scene(cid,'copy_hit');ops=[x[:2] for x in s.steps];self.assertIn(('cast','source'),ops);self.assertIn(('cast','token_probe'),ops);self.assertEqual(s.cards['copy'][2],'ceased');self.assertTrue(any(x[0]=='assert_zone_multiplicity' and x[6]==m.ZONE['hand'] and x[7]==cid and x[5]==0 for x in s.steps))
 def test_new_ninjutsu_fees_and_real_bounced_cost(self):
  for cid in (7485,7528,7562,12534):
   for p in (0,1):
    s=self.scene(cid,'ninjutsu',p);self.assertEqual(s.cards['attacker'][2],'hand');self.assertEqual(s.cards['source'][2],'battlefield');self.assertTrue(any(x[0]=='activate_hand' and x[5]==1 for x in s.steps))
 def test_contact_freeze_real_turn_cycle_and_paid_force(self):
  for cid in (7301,7674):
   s=self.scene(cid,'contact_freeze');checks=[x[5] for x in s.steps if x[:2]==('assert_card','blocker') and x[3]=='tapped'];self.assertIn(1,checks);self.assertEqual(checks[-1],0);self.assertGreaterEqual(sum(x[0]=='untap_step' for x in s.steps),6)
  s=self.scene(7301,'forced_contact',1);self.assertTrue(any(x[:2]==('activate','source') for x in s.steps));self.assertTrue(any(x[:2]==('assert_card','source') and x[3]=='blocked' and x[5]==1 for x in s.steps));self.assertFalse(any(x[:2]==('choose_target','blocker') and x[4]==0 for x in s.steps))
 def test_printed_shroud_uses_actual_target_legality(self):
  for mode,value in [('legendary_snake',0),('nonlegendary_snake',1),('foreign_snake',1)]:
   s=self.scene(7674,mode);self.assertTrue(any(x[:3]==('can_target_creature','source','snake') and x[5]==value for x in s.steps))
 def test_extra_turns_use_real_scheduler_and_medomei_denial(self):
  for cid in (9305,13482):
   s=self.scene(cid,'extra_turn',1);self.assertTrue(any(x[0]=='advance_scheduled_turn' and x[5]==1 for x in s.steps))
  s=self.scene(13482,'extra_turn');self.assertTrue(any(x[:2]==('attack','source') and x[5]==0 for x in s.steps))
 def test_real_player_guesser_is_not_an_ai_policy(self):
  for cid,mode in [(10473,'named_match'),(14132,'low_wrong'),(14132,'high_wrong'),(14132,'correct_guess')]:self.assertEqual([p for v,p in m.mode_seats(cid) if v==mode],[1])
 def test_nightveil_full_hybrid_pin_and_native_play_path(self):
  pin=m.pins()['sources']['Nightveil Specter'];self.assertEqual(pin['oracle']['mana_cost'],'{U/B}{U/B}{U/B}');self.assertEqual(m.shape(pin['oracle'],13017)['cost'],[0,0,3,0,0,0]);s=self.scene(13017,'paid_spell');self.assertTrue(any(x[:2]==('activate','source') for x in s.steps));self.assertEqual(s.cards['permission'][2],'graveyard')
 def test_yidris_choices_are_after_paid_cast_before_real_announcement(self):
  s=self.scene(16639,'cascade_spell');i=next(i for i,x in enumerate(s.steps) if x[:2]==('cast','parent'));a=next(i for i,x in enumerate(s.steps) if x[:2]==('announce_spell','parent'));d=next(i for i,x in enumerate(s.steps[i:],i) if x[0]=='choose_dialog');self.assertLess(i,d);self.assertLess(d,a);self.assertEqual(s.cards['cascade_child'][2],'battlefield')
 def test_manifest_is_live_face_down_then_paid_faceup(self):
  s=self.scene(14513,'manifest_creature');self.assertTrue(any(x[0]=='bind_permanent_copy' and x[5]==self.rows['Face-Down Creature']['csvid'] for x in s.steps));self.assertTrue(any(x[:2]==('activate_granted_legacy','manifested') and x[7]==14513 for x in s.steps));self.assertEqual(s.cards['manifested'][0],'Grizzly Bears')
 def test_hapatra_real_external_actor_and_deathtouch_combat(self):
  for mode,p in [('external_counter',0),('foreign_putter',1)]:
   s=self.scene(16931,mode);self.assertEqual(s.cards['counter_source'][1],p);self.assertEqual(s.cards['counter_source'][2],'graveyard');self.assertTrue(any(x[:2]==('activate','counter_source') for x in s.steps))
  s=self.scene(16931,'minus_counter');self.assertEqual(s.cards['prey'][2],'graveyard')
 def test_gishath_random_bottom_never_guesses_permutation(self):
  s=self.scene(17420,'typed_reveal');self.assertEqual(s.cards['dino'][2],'battlefield');self.assertTrue(any(x[:2]==('assert_card','source') and x[3]=='tapped' and x[5]==0 for x in s.steps));self.assertFalse(any(x[0]=='assert_zone_card' and x[6]==m.ZONE['library'] and x[4]==0 for x in s.steps))
 def test_phage_terminal_and_thief_unique_live_binding_are_honest(self):
  self.assertIn('combat_damage',m.GAPS[6422][0]);self.assertIn('Multiple concurrent902',m.GAPS[19503][0]);s=self.scene(6422,'grave_entry_loss');self.assertTrue(any(x[0]=='resolve_duel_result' and x[5]==0 for x in s.steps))
  for mode in ('foreign_permission','source_left','short_library'):
   for p in (0,1):
    s=self.scene(19503,mode,p);self.assertTrue(any(x[:2]==('bind_internal_effect','permission_effect') and x[5]==902 for x in s.steps));self.assertTrue(any(x[:2]==('activate','permission_effect') for x in s.steps));self.assertFalse(any(x[0] in ('activate_granted_legacy','play_exiled') for x in s.steps));self.assertEqual(s.cards['stolen'][2],'graveyard');self.assertEqual(s.cards['stolen'][1],1-p);self.assertEqual(s.cards['own_top'][2],'hand')
 def test_rogue_return_witness_has_no_unrelated_reveal_dependency(self):
  self.assertIn('Rogue',self.oracle['Invisible Stalker']['type_line']);self.assertNotIn('Goblin',self.oracle['Invisible Stalker']['type_line'])
  for p in (0,1):
   s=self.scene(9322,'grave_rogue',p);self.assertEqual(s.cards['attacker'][0],'Invisible Stalker');self.assertNotIn('revealed',s.cards);self.assertEqual(s.cards['source'][2],'hand');self.assertEqual(s.life[1-p],19);self.assertFalse(any(x[0]=='choose_zone' for x in s.steps))
 def test_islandwalk_keeps_real_passive_without_random_reveal(self):
  for p in (0,1):
   s=self.scene(11148,'islandwalk',p);self.assertNotIn('revealed',s.cards);self.assertEqual(s.cards['walk_land'][0],'Island');self.assertEqual(s.life[1-p],19);self.assertTrue(any(x[0]=='block' and x[5]==0 for x in s.steps));self.assertFalse(any(x[0]=='choose_zone' for x in s.steps))
if __name__=='__main__':unittest.main()
