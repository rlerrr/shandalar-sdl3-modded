"""Ordinary discovery guards, entirely local whole-record profile data."""
import copy,json,pathlib,sys,unittest
HERE=pathlib.Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel').is_dir());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import delayed_upkeep_draw_riders_recipes as m
class Contract(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.p=json.loads(m.PROFILE.read_bytes());cls.o={n:v['oracle'] for g in ('sources','witnesses') for n,v in cls.p[g].items()};cls.rows={n:v['registry'] for g in ('sources','witnesses') for n,v in cls.p[g].items()}
 def scene(self,cid):
  row=next(v['registry'] for v in self.p['sources'].values() if v['registry']['csvid']==cid);b=m.Scene(row,0,m.MODES[cid][0],self.rows,self.o);b.play();return b
 def declaration(self,cid):
  p=next(v for v in self.p['sources'].values() if v['registry']['csvid']==cid);d=dict(family=m.FAMILY,version=2,params=dict(csvid=cid,mana_cost=p['oracle']['mana_cost']),oracle_text=p['oracle']['oracle_text'],variants=m.variants(dict(csvid=cid)));return p,d
 def test_exact_four_pilots_and_held_followers(self):self.assertEqual(set(m.PILOT_IDS),{2215,2019,2311,2314});self.assertEqual(set(m.MODES)-set(m.PILOT_IDS),{2062,2255});self.assertEqual(len(self.p['sources']),6)
 def test_whole_oracle_and_strict_declaration_guard(self):
  for cid in m.PILOT_IDS:
   p,d=self.declaration(cid);self.assertEqual(m.spec(d,p['oracle'])['csvid'],cid);changed=copy.deepcopy(p['oracle']);changed['oracle_text']='Draw a card.'
   with self.assertRaises(ValueError):m.spec(d,changed)
   d['params']['override']=1
   with self.assertRaises(ValueError):m.spec(d,p['oracle'])
 def test_duplicate_variant_and_changed_witness_rejected(self):
  p,d=self.declaration(m.BAUBLE);d['variants']*=2
  with self.assertRaises(ValueError):m.spec(d,p['oracle'])
  o=copy.deepcopy(self.o);o['Grizzly Bears']['toughness']='3'
  with self.assertRaises(ValueError):m.validate_witnesses(o,self.rows)
 def test_real_paid_source_and_two_actual_upkeeps_replay(self):
  for cid in m.PILOT_IDS:
   b=self.scene(cid);self.assertEqual(sum(s[0]=='cast' and s[1]=='source' and s[5]==1 for s in b.steps),2);self.assertEqual([(s[0],s[4]) for s in b.steps if s[0]=='upkeep_step'],[('upkeep_step',1),('upkeep_step',0)]*2);self.assertFalse(any(s[0] in ('ai_turns','draw_step','cleanup') for s in b.steps));self.assertEqual(b.steps[-1][0],'assert_recorded_state');self.assertEqual(b.cards['source'][2],'graveyard')
 def test_no_fake_legacy_history_damage_or_draw_setters(self):
  bad={'set_life','set_counter','set_hand_size','set_history','dispatch_event','set_power','set_toughness','set_sick','create_legacy'}
  for cid in m.PILOT_IDS:self.assertTrue(bad.isdisjoint(s[0] for s in self.scene(cid).steps))
 def test_jinx_real_blue_production_and_same_pool_spend(self):
  b=self.scene(m.JINX);self.assertEqual(self.o['Jinx']['mana_cost'],'{1}{U}');self.assertEqual(self.o['Unsummon']['mana_cost'],'{U}');self.assertEqual(b.cards['victim'][2],'hand');self.assertEqual(sum(s[0]=='choose_color' and s[5]==2 for s in b.steps),2);ops=b.steps;start=next(i for i,s in enumerate(ops) if s[0]=='activate' and s[1]=='land');end=next(i for i in range(start+1,len(ops)) if ops[i][0]=='cast' and ops[i][1]=='bounce');self.assertFalse(any(s[0]=='set_mana' for s in ops[start+1:end]));self.assertEqual(b.pools,[[0]*6,[0]*6]);self.assertEqual(len(b.zones[0]['hand']),1);self.assertEqual(len(b.zones[0]['library']),11)
 def test_lightning_blow_real_first_strike_lethal_without_return_harm(self):
  b=self.scene(m.BLOW);self.assertEqual(self.o['Grizzly Bears']['power'],'2');self.assertEqual(self.o['Grizzly Bears']['toughness'],'2');self.assertEqual(b.cards['attacker'][2],'battlefield');self.assertEqual(b.cards['blocker'][2],'graveyard');self.assertEqual(b.damage['attacker'],0);self.assertEqual(b.life,[20,20]);self.assertEqual(sum(s[0]=='combat_damage' for s in b.steps),2);self.assertNotIn('First strike',self.o['Grizzly Bears']['oracle_text'])
 def test_library_opponent_chooser_and_exact_delayed_three(self):
  b=self.scene(m.LIBRARY);self.assertEqual([(s[4],s[5]) for s in b.steps if s[0]=='choose_dialog'],[(1,0)]*2);self.assertEqual(len(b.zones[0]['hand']),3);self.assertEqual(len(b.zones[0]['library']),9);self.assertEqual(len(b.zones[1]['hand']),0);self.assertEqual(len(b.zones[1]['library']),12)
 def test_bauble_actual_tap_sacrifice_and_ordered_native_selectors(self):
  b=self.scene(m.BAUBLE);self.assertEqual(self.o['Lodestone Bauble']['mana_cost'],'{0}');self.assertIn('{1}, {T}, Sacrifice',self.o['Lodestone Bauble']['oracle_text']);self.assertEqual(sum(s[0]=='activate' and s[1]=='source' for s in b.steps),2);self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual([b.cards[r][0] for r in b.zones[0]['hand']],['Island']);self.assertEqual([b.cards[r][0] for r in b.zones[0]['library']],['Forest']+['Craw Wurm']*12);self.assertEqual(sum(s[0]=='choose_zone_card' for s in b.steps),6);self.assertEqual(sum(s[0]=='choose_zone' and s[5]==-1 for s in b.steps),2)
 def test_optional_grave_cancel_retired_before_distinct_order_loop(self):
  b=self.scene(m.BAUBLE);ops=b.steps;at=next(i for i,s in enumerate(ops) if s[0]=='activate');optional=max(i for i in range(at) if ops[i][0]=='choose_optional_zone');receipt=next(i for i in range(at+1,len(ops)) if ops[i][0]=='assert_unused_choices');order=next(i for i in range(receipt+1,len(ops)) if ops[i][0]=='choose_zone_card');self.assertLess(optional,at);self.assertLess(at,receipt);self.assertLess(receipt,order)
 def test_no_natural_draw_conflation_or_automatic_shuffle(self):
  for cid in m.PILOT_IDS:
   b=self.scene(cid);self.assertFalse(any(s[0]=='draw_step' for s in b.steps));self.assertTrue(all(s[5]==0 for s in b.steps if s[0]=='assert_shuffle_count'));self.assertEqual(b.pools,[[0]*6,[0]*6])


class FullPilot(Contract):
 def branch(self,cid,mode,p=0):
  row=next(v['registry'] for v in self.p['sources'].values() if v['registry']['csvid']==cid);b=m.Scene(row,p,mode,self.rows,self.o);b.play();return b
 def test_both_actors_real_delayed_draw_controls(self):
  for cid in (m.JINX,m.BLOW,m.LIBRARY):
   for p in (0,1):
    b=self.branch(cid,m.CONTROL_MODES[cid],p);self.assertEqual(len(b.zones[p]['hand']),3 if cid==m.LIBRARY else 1);self.assertEqual(b.steps[-1][0],'assert_recorded_state')
 def test_source_countered_and_target_lost_cannot_schedule_draw(self):
  for cid in m.PILOT_IDS:
   for p in (0,1):
    b=self.branch(cid,'countered',p);self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(b.cards['response'][2],'graveyard');self.assertEqual(len(b.zones[p]['library']),12);self.assertEqual(sum(s[0]=='cast_response' for s in b.steps),2)
  for cid,target in ((m.JINX,'land'),(m.BLOW,'attacker')):
   for p in (0,1):
    b=self.branch(cid,'lost_target',p);self.assertEqual(b.cards[target][2],'hand');self.assertEqual(len(b.zones[p]['library']),12)
 def test_jinx_basic_color_modes_retain_real_unspent_output(self):
  for name,color in (('black',1),('green',3),('red',4),('white',5)):
   b=self.branch(m.JINX,'color_'+name);self.assertEqual(b.pools[0][color],1);self.assertEqual(sum(b.pools[0]),1);self.assertFalse(any(s[0]=='upkeep_step' for s in b.steps));self.assertEqual(self.o['Island']['type_line'],'Basic Land — Island')
 def test_jinx_foreign_land_pays_from_real_foreign_blue_pool(self):
  for p in (0,1):
   b=self.branch(m.JINX,'foreign_land',p);self.assertEqual(b.cards['land'][1],1-p);self.assertEqual(b.cards['bounce'][1],1-p);self.assertEqual(b.cards['victim'][1],p);self.assertEqual(b.cards['victim'][2],'hand');self.assertEqual(b.pools,[[0]*6,[0]*6]);self.assertEqual(len(b.zones[p]['library']),11)
 def test_jinx_expiry_restores_true_original_green_production(self):
  for p in (0,1):
   b=self.branch(m.JINX,'type_expiry',p);self.assertEqual(b.pools[p],[0,0,0,1,0,0]);self.assertEqual(len(b.zones[p]['library']),11);self.assertEqual(sum(s[0]=='activate' and s[1]=='land' and s[5]==1 for s in b.steps),4)
 def test_lightning_expiry_restores_simultaneous_lethal(self):
  for p in (0,1):
   b=self.branch(m.BLOW,'expiry',p);self.assertEqual(b.cards['attacker'][2],b.cards['blocker'][2]);self.assertEqual(b.cards['attacker'][2],'graveyard');self.assertEqual(len(b.zones[p]['library']),11)
 def test_foreign_first_strike_and_double_delays(self):
  for p in (0,1):
   b=self.branch(m.BLOW,'foreign_target',p);self.assertEqual(b.cards['attacker'][2],'graveyard');self.assertEqual(b.cards['blocker'][2],'battlefield');self.assertEqual(b.damage['blocker'],0);self.assertEqual(len(b.zones[p]['library']),11);self.assertEqual(len(b.zones[1-p]['library']),12);b=self.branch(m.BLOW,'two_delays',p);self.assertEqual(len(b.zones[p]['library']),10);self.assertEqual(b.cards['second'][2],'graveyard')
 def test_cast_during_actual_upkeep_does_not_draw_during_same_upkeep(self):
  for p in (0,1):
   b=self.branch(m.BLOW,'cast_upkeep',p);self.assertEqual(sum(s[0]=='upkeep_step' for s in b.steps),6);self.assertEqual(len(b.zones[p]['library']),11);self.assertEqual(len(b.zones[1-p]['library']),12)
 def test_library_tutor_consumed_selected_identity_and_mandatory_shuffle(self):
  for mode in ('tutor','one_card_tutor','empty_tutor'):
   for p in (0,1):
    b=self.branch(m.LIBRARY,mode,p);self.assertEqual(b.shuffles[p],1);self.assertEqual([(s[4],s[5]) for s in b.steps if s[0]=='choose_dialog'],[(1-p,1)]*2)
    if mode=='empty_tutor':self.assertFalse(b.zones[p]['hand']);self.assertFalse(any(s[0]=='choose_zone_card' for s in b.steps))
    else:self.assertEqual([b.cards[r][0] for r in b.zones[p]['hand']],['Island']);self.assertEqual(sum(s[0]=='choose_zone_card' for s in b.steps),2)
 def test_bauble_foreign_return_and_delayed_recipient(self):
  for p in (0,1):
   b=self.branch(m.BAUBLE,'foreign_one',p);self.assertEqual(b.recipient,1-p);self.assertEqual([b.cards[r][0] for r in b.zones[1-p]['hand']],['Forest']);self.assertFalse(b.zones[p]['hand']);self.assertEqual(len(b.zones[p]['library']),12);self.assertEqual(b.cards['source'][2],'graveyard')
 def test_bauble_four_cap_retains_fifth_basic_and_typed_foils(self):
  b=self.branch(m.BAUBLE,'cap_four');self.assertEqual(b.cards['fifth_basic'][2],'graveyard');self.assertEqual([b.cards[r][0] for r in b.zones[0]['hand']],['Forest']);self.assertEqual([b.cards[r][0] for r in b.zones[0]['library'][:3]],['Forest']*3);b=self.branch(m.BAUBLE,'typed_foils');self.assertEqual(b.cards['nonbasic'][2],b.cards['nonland'][2]);self.assertEqual(b.cards['nonbasic'][2],'graveyard');self.assertEqual(sum(s[0]=='assert_offered_legal_card' and s[5]==0 for s in b.steps),4)
 def test_bauble_four_lands_human_moves_to_top_then_done(self):
  b=self.branch(m.BAUBLE,'four_lands');self.assertEqual([b.cards[r][0] for r in b.zones[0]['hand']],['Island']);self.assertEqual([b.cards[r][0] for r in b.zones[0]['library'][:3]],['Mountain','Forest','Plains']);self.assertEqual(sum(s[0]=='choose_zone_card' for s in b.steps),12)
 def test_native_ai_order_is_homogeneous_and_unforced(self):
  for mode,p in (('two_same',1),('foreign_two_same',0)):
   b=self.branch(m.BAUBLE,mode,p);self.assertEqual([b.cards[r][0] for r in b.zones[b.recipient]['hand']],['Forest']);self.assertEqual(b.cards[b.zones[b.recipient]['library'][0]][0],'Forest');self.assertEqual(sum(s[0]=='choose_zone_card' for s in b.steps),4);self.assertFalse(any(s[0]=='choose_zone' for s in b.steps))
 def test_bauble_real_crypt_above_pending_activation_removes_targets(self):
  for p in (0,1):
   b=self.branch(m.BAUBLE,'targets_lost',p);self.assertEqual(b.cards['source'][2],'exile');self.assertEqual(b.cards['crypt'][2],'exile');self.assertEqual(len(b.zones[p]['library']),12);self.assertFalse(b.zones[p]['hand']);self.assertFalse(b.zones[p]['graveyard']);self.assertEqual(sum(s[0]=='activate' and s[1]=='crypt' for s in b.steps),2)


class FixtureCorrections(unittest.TestCase):
 @classmethod
 def setUpClass(cls):Contract.setUpClass.__func__(cls)
 branch=FullPilot.branch
 def test_jinx_shortage_is_blue_not_auto_payable_generic(self):
  self.assertEqual(self.o['Jinx']['mana_cost'],'{1}{U}')
  for p in (0,1):
   b=self.branch(m.JINX,'short_fee',p);self.assertEqual(b.cards['land'][0],'Forest');self.assertEqual(b.cards['source'][2],'hand');self.assertFalse(any(s[0]=='set_mana' and s[4]==p and s[8]==2 and s[5]>0 for s in b.steps));self.assertTrue(any(s[0]=='set_mana' and s[4]==p and s[8]==0 and s[5]==1 for s in b.steps));self.assertEqual(sum(s[0]=='cast' and s[1]=='source' and s[5]==0 for s in b.steps),2)
 def test_upkeep_ai_order_is_homogeneous_and_unforced(self):
  b=self.branch(m.BAUBLE,'activate_upkeep',1);self.assertEqual([b.cards[r][0] for r in b.basics],['Forest','Forest']);self.assertEqual([b.cards[r][0] for r in b.zones[1]['hand']],['Forest']);self.assertEqual(b.cards[b.zones[1]['library'][0]][0],'Forest');self.assertFalse(any(s[0]=='choose_zone' for s in b.steps));self.assertEqual(sum(s[0]=='upkeep_step' for s in b.steps),6)
 def test_exact_foils_keep_oracle_illegality_with_real_mask_observer(self):
  b=self.branch(m.BAUBLE,'typed_foils');ops=b.steps;at=next(i for i,s in enumerate(ops) if s[0]=='activate');observe=next(i for i,s in enumerate(ops) if s[0]=='observe_search_filters' and s[5]==1);self.assertLess(observe,at);self.assertEqual(sum(s[0]=='observe_search_filters' for s in ops),2);self.assertEqual(sum(s[0]=='assert_offered_legal_card' and s[5]==0 for s in ops),4);self.assertEqual(b.cards['nonbasic'][2],b.cards['nonland'][2]);self.assertEqual(b.cards['nonbasic'][2],'graveyard')


class FollowerControls(unittest.TestCase):
 @classmethod
 def setUpClass(cls):Contract.setUpClass.__func__(cls)
 branch=FullPilot.branch
 def test_exact_two_followers_preserve_whole_prints(self):
  self.assertEqual(set(m.MODES)-set(m.PILOT_IDS),{2062,2255});self.assertEqual(len(self.p['sources']),6);self.assertEqual(self.p['sources']['Panic']['oracle']['mana_cost'],'{R}');self.assertIn('only during combat before blockers',self.p['sources']['Panic']['oracle']['oracle_text']);self.assertEqual(self.p['sources']['Arcane Denial']['oracle']['mana_cost'],'{1}{U}');self.assertIn('up to two',self.p['sources']['Arcane Denial']['oracle']['oracle_text'])
 def test_panic_actual_window_block_denial_and_delayed_one(self):
  b=self.branch(m.PANIC,'cannot_block');ops=b.steps;begin=next(i for i,s in enumerate(ops) if s[0]=='begin_attackers');cast=next(i for i,s in enumerate(ops) if s[0]=='cast' and s[1]=='source');finish=next(i for i,s in enumerate(ops) if s[0]=='finish_attackers');self.assertLess(begin,cast);self.assertLess(cast,finish);self.assertEqual(b.life,[20,18]);self.assertEqual(len(b.zones[0]['hand']),1);self.assertEqual(len(b.zones[0]['library']),11);self.assertEqual(sum(s[0]=='block' and s[5]==0 for s in ops),2);self.assertEqual(b.cards['blocker'][2],'battlefield')
 def test_denial_paid_real_parent_counter_and_two_recipients(self):
  b=self.branch(m.DENIAL,'draw_two');self.assertEqual(self.o['Ancestral Recall']['mana_cost'],'{U}');self.assertEqual(sum(s[0]=='cast' and s[1]=='parent' for s in b.steps),2);self.assertEqual(sum(s[0]=='cast_response' and s[1]=='source' for s in b.steps),2);self.assertEqual(b.cards['source'][2],b.cards['parent'][2]);self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual([len(b.zones[p]['hand']) for p in (0,1)],[1,2]);self.assertEqual([len(b.zones[p]['library']) for p in (0,1)],[11,10]);self.assertEqual([(s[4],s[5]) for s in b.steps if s[0]=='choose_dialog'],[(1,0)]*2);self.assertEqual(b.pools,[[0]*6,[0]*6])


class CounterspellContext(unittest.TestCase):
 @classmethod
 def setUpClass(cls):Contract.setUpClass.__func__(cls)
 branch=FullPilot.branch
 def test_real_response_context_replaces_unsupported_bare_query(self):
  b=self.branch(m.DENIAL,'draw_two');self.assertFalse(any(s[0] in ('can_cast','require_can_cast') and s[1]=='source' for s in b.steps));self.assertEqual(sum(s[0]=='cast_response' and s[1]=='source' and s[5]==1 for s in b.steps),2);self.assertEqual(sum(s[0]=='assert_stack' and s[5]==2 for s in b.steps),2);self.assertEqual([len(b.zones[p]['hand']) for p in (0,1)],[1,2]);self.assertEqual([len(b.zones[p]['library']) for p in (0,1)],[11,10]);self.assertEqual(b.cards['source'][2],b.cards['parent'][2]);self.assertEqual(b.cards['source'][2],'graveyard')


class FinalFollowers(unittest.TestCase):
 @classmethod
 def setUpClass(cls):Contract.setUpClass.__func__(cls)
 branch=FullPilot.branch
 def test_panic_expiry_restores_legal_block_and_simultaneous_lethal(self):
  for p in (0,1):
   b=self.branch(m.PANIC,'expiry',p);self.assertEqual(b.cards['attacker'][2],b.cards['blocker'][2]);self.assertEqual(b.cards['attacker'][2],'graveyard');self.assertEqual(b.life[1-p],18);self.assertEqual(len(b.zones[p]['library']),11);self.assertEqual(sum(s[0]=='combat_damage' for s in b.steps),4)
 def test_panic_source_countered_and_target_lost_keep_cost_no_delay(self):
  for p in (0,1):
   b=self.branch(m.PANIC,'countered',p);self.assertEqual(b.life,[20,20]);self.assertEqual(b.cards['attacker'][2],'graveyard');self.assertEqual(b.cards['blocker'][2],'graveyard');self.assertEqual(len(b.zones[p]['library']),12)
   b=self.branch(m.PANIC,'borrowed_lost',p);self.assertEqual(b.cards['blocker'][1],p);self.assertEqual(b.cards['blocker'][2],'hand');self.assertEqual(b.life[1-p],18);self.assertEqual(len(b.zones[p]['library']),12)
 def test_panic_real_start_and_end_window_negatives(self):
  for mode in ('main_phase','at_blockers','short_fee'):
   for p in (0,1):
    b=self.branch(m.PANIC,mode,p);self.assertEqual(b.cards['source'][2],'hand');self.assertEqual(len(b.zones[p]['library']),12);self.assertEqual(sum(s[0]=='cast' and s[1]=='source' and s[5]==0 for s in b.steps),2)
 def test_offturn_panic_and_one_target_only(self):
  for p in (0,1):
   b=self.branch(m.PANIC,'offturn',p);self.assertEqual(b.life[p],18);self.assertEqual(len(b.zones[p]['library']),11);b=self.branch(m.PANIC,'two_defenders',p);self.assertEqual(b.cards['blocker'][2],'battlefield');self.assertEqual(b.cards['other_blocker'][2],'graveyard');self.assertEqual(b.cards['attacker'][2],'graveyard');self.assertEqual(b.life,[20,20])
 def test_denial_explicit_optional_choices_and_same_controller(self):
  for p in (0,1):
   for mode,chosen in (('draw_one',1),('decline',0),('own_spell',2)):
    b=self.branch(m.DENIAL,mode,p);self.assertEqual(b.cards['parent'][2],'graveyard');self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(len(b.zones[p]['hand']),3 if mode=='own_spell' else 1);self.assertEqual(len(b.zones[1-p]['hand']),0 if mode=='own_spell' else chosen);self.assertEqual([(s[4],s[5]) for s in b.steps if s[0]=='choose_dialog'],[(p if mode=='own_spell' else 1-p,2-chosen)]*2)
 def test_denial_short_and_wrong_color_use_actual_pending_context(self):
  for p in (0,1):
   for mode in ('short_fee','wrong_color'):
    b=self.branch(m.DENIAL,mode,p);self.assertEqual(b.cards['source'][2],'hand');self.assertEqual(b.cards['parent'][2],'graveyard');self.assertEqual(len(b.zones[1-p]['hand']),3);self.assertEqual(len(b.zones[1-p]['library']),9);self.assertEqual(sum(s[0]=='cast_response' and s[1]=='source' and s[5]==0 for s in b.steps),2);self.assertFalse(any(s[0]=='require_can_cast' and s[1]=='source' for s in b.steps))
 def test_denial_countered_source_keeps_original_parent_effect(self):
  for p in (0,1):
   b=self.branch(m.DENIAL,'source_countered',p);self.assertEqual(sum(s[0]=='assert_stack' and s[5]==3 for s in b.steps),2);self.assertEqual(len(b.zones[1-p]['hand']),3);self.assertFalse(b.zones[p]['hand']);self.assertEqual({b.cards[r][2] for r in ('source','parent','rebuttal')},{'graveyard'});self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps))
 def test_uncounterable_parent_really_resolves_and_denial_still_delays(self):
  self.assertIn("can't be countered",self.o['Supreme Verdict']['oracle_text'])
  for p in (0,1):
   b=self.branch(m.DENIAL,'uncounterable',p);self.assertEqual(b.cards['own_creature'][2],b.cards['foe_creature'][2]);self.assertEqual(b.cards['own_creature'][2],'graveyard');self.assertEqual([len(b.zones[q]['hand']) for q in (p,1-p)],[1,2]);self.assertTrue(any(s[0]=='turn' and s[4]==1-p for s in b.steps))
 def test_denial_upkeep_cast_uses_real_phase_and_next_turn_delay(self):
  for p in (0,1):
   b=self.branch(m.DENIAL,'upkeep_cast',p);self.assertEqual(sum(s[0]=='upkeep_step' for s in b.steps),6);self.assertEqual([len(b.zones[q]['hand']) for q in (p,1-p)],[1,2]);self.assertEqual(b.pools,[[0]*6,[0]*6])
if __name__=='__main__':unittest.main()
