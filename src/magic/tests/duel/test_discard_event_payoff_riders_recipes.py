"""Ordinary discovery guards for independent whole-rule discard worlds."""
import copy,json,pathlib,sys,unittest
HERE=pathlib.Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel').is_dir());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import discard_event_payoff_riders_recipes as m
class Contract(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.p=json.loads(m.PROFILE.read_bytes());cls.o={n:v['oracle'] for g in ('sources','witnesses') for n,v in cls.p[g].items()};cls.rows={n:v['registry'] for g in ('sources','witnesses') for n,v in cls.p[g].items()}
 def scene(self,cid,mode=None,p=0):
  row=next(v['registry'] for v in self.p['sources'].values() if v['registry']['csvid']==cid);b=m.Scene(row,p,mode or m.MODES[cid][0],self.rows,self.o);b.play();return b
 def declaration(self,cid):
  p=next(v for v in self.p['sources'].values() if v['registry']['csvid']==cid);d=dict(family=m.FAMILY,version=2,params=dict(csvid=cid,mana_cost=p['oracle']['mana_cost']),oracle_text=p['oracle']['oracle_text'],variants=m.variants(dict(csvid=cid)));return p,d
 def test_exact_population(self):self.assertEqual(set(m.PILOT_IDS),{1082,11143,14012,8019,16894,16905,17009,4615});self.assertEqual(len(self.p['sources']),14)
 def test_whole_oracle_cost_and_identity_guards(self):
  p,d=self.declaration(m.FAITH)
  for k,v in [('oracle_text','Whenever you discard, deal2damage.'),('mana_cost','{B}'),('type_line','Creature')]:
   changed=copy.deepcopy(p['oracle']);changed[k]=v
   with self.assertRaises(ValueError):m.spec(d,changed)
 def test_distinct_variants_exact_parameters(self):
  p,d=self.declaration(m.MEGRIM);d['variants']*=2
  with self.assertRaises(ValueError):m.spec(d,p['oracle'])
  p,d=self.declaration(m.MEGRIM);d['params']['color']=2
  with self.assertRaises(ValueError):m.spec(d,p['oracle'])
 def test_full_witness_pin_guard(self):
  o=copy.deepcopy(self.o);o['Mind Rot']['oracle_text']='Target player discards one card.'
  with self.assertRaises(ValueError):m.validate_witnesses(o,self.rows)
 def test_actual_source_paid_cast_without_raw_creature_preflight(self):
  for cid in m.PILOT_IDS:
   b=self.scene(cid);self.assertTrue(any(s[0]=='cast' and s[1]=='source' for s in b.steps));self.assertTrue(any(s[0]=='require_card' and s[1]=='source' and s[3]=='in_hand' and s[5]==0 for s in b.steps))
   if 'Creature' in self.o[b.name]['type_line']:self.assertFalse(any(s[0]=='require_can_cast' and s[1]=='source' for s in b.steps))
 def test_mirrors_and_snapshot_replay(self):
  for cid in m.PILOT_IDS:
   for mode in m.MODES[cid]:self.assertEqual([p for x,p in m.mode_seats(cid) if x==mode],[0,1])
   self.assertEqual(self.scene(cid).steps[-1][0],'assert_recorded_state')
 def test_no_fabricated_resources_history_or_callbacks(self):
  forbidden={'set_life','set_counter','set_power','set_toughness','reset_death_history','set_history','dispatch_event','set_card_available'}
  for cid in m.PILOT_IDS:
   for mode,p in m.mode_seats(cid):self.assertTrue(forbidden.isdisjoint(s[0] for s in self.scene(cid,mode,p).steps))
 def test_caress_loss_unaffected_by_real_damage_prevention(self):
  a=self.scene(m.CARESS,'prevention');b=self.scene(m.MEGRIM,'prevention');self.assertEqual(a.life,[20,17]);self.assertEqual(b.life,[20,18]);self.assertEqual(a.cards['armor'][0],"Urza's Armor");self.assertEqual(a.cards['carrier'][0],'Shock');self.assertEqual(a.cards['carrier'][2],'graveyard')
 def test_carrier_cost_zone_and_two_events_accounted(self):
  for cid in (m.MEGRIM,m.CARESS):
   b=self.scene(cid,'two_cards');self.assertEqual(b.life,[20,14]);self.assertEqual(len(b.discard_receipts),2);self.assertEqual(b.cards['driver'][2],'graveyard');self.assertEqual(b.cards['carrier'][2],'graveyard');self.assertEqual(b.pools,[[0]*6,[0]*6])
 def test_owner_discard_foils_never_gain_opponent_payoff(self):
  for cid in (m.MEGRIM,m.CARESS,m.WASTE,m.NOCTURNUS):
   b=self.scene(cid,'own_discard');self.assertEqual(b.life,[20,20]);self.assertFalse(b.tokens);self.assertEqual(b.boost,0)
 def test_waste_printed_typed_rewards_are_independent(self):
  a=self.scene(m.WASTE,'creature');self.assertEqual(len(a.tokens),1);self.assertEqual(next(iter(a.tokens.values())),(2,2,2));b=self.scene(m.WASTE,'nonland');self.assertEqual([b.cards[r][0] for r in b.zones[0]['hand']],['Forest']);self.assertFalse(b.tokens)
 def test_waste_land_reward_pays_actual_spell_without_pool_reset(self):
  b=self.scene(m.WASTE,'land');self.assertEqual(b.cards['payoff'][0],'Sign in Blood');self.assertEqual(b.cards['payoff'][2],'graveyard');self.assertEqual(b.life,[18,20]);self.assertEqual(len(b.zones[0]['hand']),2);at=next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='payoff');driver=next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='driver');before=next(i for i,s in enumerate(b.steps[driver+1:],driver+1) if s[0]=='resolve');self.assertFalse(any(s[0]=='set_mana' for s in b.steps[before+1:at]));self.assertEqual(b.pools,[[0]*6,[0]*6])
 def test_creature_land_gets_both_zombie_and_black_mana(self):
  b=self.scene(m.WASTE,'creature_land');self.assertIn('Land',self.o['Dryad Arbor']['type_line']);self.assertIn('Creature',self.o['Dryad Arbor']['type_line']);self.assertEqual(len(b.tokens),1);self.assertEqual(b.cards['payoff'][2],'graveyard')
 def test_nocturnus_fear_actual_ground_rejection_and_artifact_block(self):
  a=self.scene(m.NOCTURNUS,'fear_ground');self.assertEqual(a.life,[20,16]);self.assertEqual(a.pt('source'),[4,4]);self.assertTrue(any(s[0]=='block' and s[5]==0 for s in a.steps));b=self.scene(m.NOCTURNUS,'fear_artifact');self.assertEqual(b.cards['blocker'][0],'Ornithopter');self.assertEqual(b.cards['blocker'][2],'graveyard');self.assertEqual(b.life,[20,20])
 def test_nocturnus_expiry_uses_actual_scheduled_cleanup(self):
  b=self.scene(m.NOCTURNUS,'cleanup');self.assertTrue(any(s[0]=='advance_scheduled_turn' for s in b.steps));self.assertEqual(b.boost,0);self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(b.cards['blocker'][2],'graveyard')
 def test_actual_cycling_cost_and_menu_before_native_activation(self):
  for cid in (m.DRAKE,m.FAITH,m.SNIPER):
   b=self.scene(cid);a=next(i for i,s in enumerate(b.steps) if s[0]=='activate_hand');q=next(i for i,s in enumerate(b.steps) if s[0]=='choose_dialog' and s[5]==1);self.assertLess(q,a);self.assertEqual(b.cards['cycle'][2],'graveyard');self.assertEqual(b.pools,[[0]*6,[0]*6]);self.assertEqual([b.cards[r][0] for r in b.zones[0]['hand']],['Forest'])
 def test_drake_true_token_not_preplaced_and_flying_combat(self):
  b=self.scene(m.DRAKE,'air_block');self.assertFalse(any(s[0].startswith('token') for s in b.setup));self.assertTrue(any(s[0]=='bind_permanent_copy' for s in b.steps));self.assertTrue(any(s[0]=='block' and s[1]=='ground' and s[5]==0 for s in b.steps));self.assertTrue(any(s[0]=='block' and s[1].startswith('token') and s[5]==1 for s in b.steps));self.assertEqual(b.life,[20,20]);self.assertEqual(b.damage['attacker'],2)
 def test_faith_real_single_budget_across_two_cards(self):
  b=self.scene(m.FAITH,'one_budget_two');self.assertEqual(b.life,[22,18]);self.assertEqual(len(b.discard_receipts),2);self.assertEqual([r['pay'] for r in b.discard_receipts],[True,False]);self.assertEqual(b.pools,[[0]*6,[0]*6])
 def test_unfunded_and_opposing_cycles_have_no_reward_or_target(self):
  for cid in (m.DRAKE,m.FAITH,m.SNIPER):
   for mode in ('no_budget','opponent_cycle'):
    b=self.scene(cid,mode);self.assertFalse(b.tokens);self.assertEqual(b.life,[20,20]);self.assertFalse(b.counters);self.assertFalse(any(s[0]=='choose_target' for s in b.steps))
 def test_sniper_own_target_and_toughness_death(self):
  a=self.scene(m.SNIPER,'own_target');self.assertEqual(a.counters['source'],1);self.assertEqual(a.pt('source'),[0,1]);b=self.scene(m.SNIPER,'two_events');self.assertEqual(b.counters['victim'],2);self.assertEqual(b.cards['victim'][2],'graveyard')
 def test_focus_opposing_main_spell_and_ability_cause(self):
  a=self.scene(m.FOCUS);self.assertEqual(a.caster,1);self.assertEqual(a.life,[24,20]);self.assertEqual(len(a.zones[0]['hand']),2);self.assertTrue(any(s[0]=='advance_scheduled_turn' for s in a.steps));b=self.scene(m.FOCUS,'opponent_etb');self.assertEqual(b.cards['driver'][0],"Liliana's Specter");self.assertEqual(b.cards['driver'][2],'battlefield');self.assertEqual(b.life,[22,20])
 def test_focus_draw_decline_keeps_mandatory_life(self):
  b=self.scene(m.FOCUS,'imposed_decline');self.assertEqual(b.life,[24,20]);self.assertFalse(b.zones[0]['hand']);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[1,1,1,1])
 def test_focus_ai_discard_notice_precedes_same_seat_optional_draw(self):
  b=self.scene(m.FOCUS,p=1);values=[s[5] for s in b.steps if s[0]=='choose_dialog'];self.assertEqual(values,[0,0,0,0]*2);self.assertNotIn('own_spell',m.MODES[m.FOCUS]);self.assertIn('no conditional-dialog',' '.join(m.GAPS[m.FOCUS]))
 def test_real_blocker_completion_precedes_every_damage_step(self):
  for cid,modes in ((m.NOCTURNUS,('fear_ground','fear_artifact','cleanup')),(m.DRAKE,('air_block',))):
   for mode in modes:
    for p in (0,1):
     b=self.scene(cid,mode,p)
     for i,step in enumerate(b.steps):
      if step[0]=='combat_damage':self.assertEqual(b.steps[i-1][0],'advance_combat')
 def test_dead_drake_token_ceases_before_settled_zone_receipts(self):
  for p in (0,1):
   b=self.scene(m.DRAKE,'air_block',p);r=next(iter(b.tokens));self.assertEqual(b.cards[r][2],'ceased');self.assertNotIn(r,b.zones[p]['battlefield']);self.assertNotIn(r,b.zones[p]['graveyard']);self.assertEqual(len(b.zones[p]['graveyard']),2);self.assertEqual(b.damage['attacker'],2);self.assertEqual(b.life,[20,20])


 def test_follower_population_whole_rules_and_real_costs(self):
  self.assertEqual(set(m.FOLLOWER_MODES),{5522,6009,6896,16839,17073,17191});self.assertEqual(len(self.p['sources']),14)
  for cid in m.FOLLOWER_MODES:
   p,d=self.declaration(cid);self.assertEqual(m.spec(d,p['oracle'])['csvid'],cid)
   for mode,actor in m.mode_seats(cid):
    b=self.scene(cid,mode,actor);self.assertEqual(b.steps[-1][0],'assert_recorded_state');self.assertFalse(any(s[0] in ('set_life','set_counter','dispatch_event','set_history') for s in b.steps))
 def test_any_player_life_is_distinct_from_opponent_only_draw(self):
  for actor in (0,1):
   for mode in ('own_discard','opponent_discard','own_cycle','opponent_cycle'):
    b=self.scene(m.CONFESSOR,mode,actor);self.assertEqual(b.life[actor],21);self.assertEqual(len(b.discard_receipts),0 if b.cycling else 1)
   b=self.scene(m.GRIMOIRE,'draw',actor);self.assertEqual(len(b.zones[actor]['hand']),1);self.assertEqual(len(b.zones[actor]['library']),15)
   b=self.scene(m.GRIMOIRE,'own_discard',actor);self.assertFalse(b.zones[actor]['hand']);self.assertEqual(len(b.zones[actor]['library']),16)
 def test_human_optional_trigger_uses_real_source_selection(self):
  for cid in (m.CONFESSOR,m.CAIRN,m.GRIMOIRE):
   b=self.scene(cid);self.assertEqual(sum(s[0]=='choose_trigger_source' and s[1]=='source' and s[4]==0 for s in b.steps),2)
   self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps))
 def test_cairn_white_cost_and_printed_token_air_block(self):
  for actor in (0,1):
   b=self.scene(m.CAIRN,'air_block',actor);r=next(iter(b.tokens));self.assertEqual(b.tokens[r],(1,1,32));self.assertEqual(b.cards[r][2],'ceased');self.assertEqual(b.damage['attacker'],1);self.assertEqual(b.pools,[[0]*6,[0]*6]);self.assertFalse(any(b.cards[x][0]=='Spirit' for x in b.zones[actor]['graveyard']))
  b=self.scene(m.CAIRN,'one_budget_two',1);self.assertEqual(len(b.tokens),1);self.assertEqual(len(b.discard_receipts),2)
 def test_archfiend_real_source_cycling_and_another_card(self):
  for actor in (0,1):
   b=self.scene(m.ARCHFIEND,'cycle_source',actor);self.assertEqual(b.cards['source'][2],'graveyard');self.assertFalse(b.counters);self.assertFalse(any(s[0]=='cast' for s in b.steps));self.assertTrue(any(s[0]=='activate_hand' and s[1]=='source' for s in b.steps));self.assertEqual(len(b.zones[actor]['hand']),1)
   b=self.scene(m.ARCHFIEND,'cycle_source_short',actor);self.assertEqual(b.cards['source'][2],'hand');self.assertFalse(any(s[0]=='activate_hand' for s in b.steps))
 def test_archfiend_team_counter_scope_and_cleanup(self):
  b=self.scene(m.ARCHFIEND,'discard_all');self.assertEqual(b.counters,{'victim':1,'second':1});self.assertEqual(b.pt('victim'),[1,1]);self.assertEqual(b.pt('second'),[-1,1]);self.assertEqual(b.pt('own'),[2,2]);self.assertEqual(b.pt('source'),[5,4])
  b=self.scene(m.ARCHFIEND,'two_events');self.assertEqual(b.cards['victim'][2],'graveyard');self.assertEqual(b.cards['second'][2],'graveyard')
  b=self.scene(m.ARCHFIEND,'counter_cleanup');self.assertEqual(b.counters,{'victim':1,'second':1});self.assertTrue(any(s[0]=='advance_scheduled_turn' for s in b.steps))
 def test_targeted_temporary_riders_and_true_expiry(self):
  for actor in (0,1):
   b=self.scene(m.ZENITH,'cycle_flying',actor);self.assertTrue(any(s[0]=='choose_target' and s[1]=='target' for s in b.steps));self.assertTrue(any(s[0]=='block' and s[5]==0 for s in b.steps));self.assertEqual(b.life[1-actor],18)
   b=self.scene(m.ZENITH,'cleanup_flying',actor);self.assertTrue(any(s[0]=='block' and s[5]==1 for s in b.steps));self.assertEqual(b.cards['target'][2],'graveyard')
   b=self.scene(m.SPHINX,'two_events',actor);self.assertEqual(b.pt('victim'),[-1,3]);self.assertEqual(b.pt('own'),[2,2]);self.assertFalse(b.counters)
   b=self.scene(m.SPHINX,'cleanup',actor);self.assertEqual(b.pt('victim'),[3,3]);self.assertTrue(any(s[0]=='advance_scheduled_turn' for s in b.steps))
 def test_all_new_combat_steps_complete_declarations(self):
  for cid in m.FOLLOWER_MODES:
   for mode,actor in m.mode_seats(cid):
    b=self.scene(cid,mode,actor)
    for i,s in enumerate(b.steps):
     if s[0]=='combat_damage':self.assertEqual(b.steps[i-1][0],'advance_combat')
 def test_source_printed_white_token_matches_independent_native_white_mask(self):
  import re
  definitions=(ROOT/'src/defs.h').read_text(encoding='utf8');white=int(re.search(r'COLOR_TEST_WHITE\s*=\s*(0x[0-9A-Fa-f]+)',definitions).group(1),16);red=int(re.search(r'COLOR_TEST_RED\s*=\s*(0x[0-9A-Fa-f]+)',definitions).group(1),16);self.assertEqual(white,32);self.assertEqual(red,16);self.assertNotEqual(white,red);self.assertIn('1/1 white Spirit creature token with flying',self.p['sources']['Spirit Cairn']['oracle']['oracle_text'])
  b=self.scene(m.CAIRN);self.assertTrue(b.tokens);self.assertTrue(all(v[2]==white for v in b.tokens.values()))
if __name__=='__main__':unittest.main()
