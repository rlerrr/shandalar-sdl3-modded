"""Self-contained ordinary-discovery guards using local whole-record pins."""
import copy,json,pathlib,sys,unittest
HERE=pathlib.Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel').is_dir());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import discard_cost_and_choice_spells_recipes as m
class Contract(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.p=json.loads(m.PROFILE.read_bytes());cls.o={n:v['oracle'] for g in ('sources','witnesses') for n,v in cls.p[g].items()};cls.rows={n:v['registry'] for g in ('sources','witnesses') for n,v in cls.p[g].items()}
 def scene(self,cid,p=0):
  row=next(v['registry'] for v in self.p['sources'].values() if v['registry']['csvid']==cid);b=m.Scene(row,p,m.MODES[cid][0],self.rows,self.o);b.play();return b
 def declaration(self,cid):
  p=next(v for v in self.p['sources'].values() if v['registry']['csvid']==cid);d=dict(family=m.FAMILY,version=2,params=dict(csvid=cid,mana_cost=p['oracle']['mana_cost']),oracle_text=p['oracle']['oracle_text'],variants=m.variants(dict(csvid=cid)));return p,d
 def test_exact_pilot_population(self):self.assertEqual(set(m.PILOT_IDS),{1337,6486,346,12800,12821,5877,3564,9708});self.assertEqual(len(self.p['sources']),9)
 def test_whole_source_and_exact_parameters(self):
  for cid in m.MODES:
   p,d=self.declaration(cid);self.assertEqual(m.spec(d,p['oracle'])['csvid'],cid);changed=copy.deepcopy(p['oracle']);changed['oracle_text']='Draw a card.'
   with self.assertRaises(ValueError):m.spec(d,changed)
   d['params']['native_override']=True
   with self.assertRaises(ValueError):m.spec(d,p['oracle'])
 def test_variant_and_whole_witness_guards(self):
  p,d=self.declaration(m.BURST);d['variants']*=2
  with self.assertRaises(ValueError):m.spec(d,p['oracle'])
  o=copy.deepcopy(self.o);o['Hill Giant']['mana_cost']='{R}'
  with self.assertRaises(ValueError):m.validate_witnesses(o,self.rows)
 def test_actual_paid_spell_and_snapshot_replay(self):
  for cid in m.MODES:
   for actor in (0,1):
    b=self.scene(cid,actor);self.assertEqual(sum(s[0]=='cast' and s[1]=='source' for s in b.steps),2);self.assertEqual(b.steps[-1][0],'assert_recorded_state');self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(b.pools,[[0]*6,[0]*6]);self.assertEqual(b.steps[0][0],'turn');self.assertEqual(b.steps[0][4],actor)
 def test_no_fabricated_cost_history_or_life(self):
  forbidden={'set_life','set_counter','set_history','dispatch_event','set_power','set_toughness'}
  for cid in m.MODES:self.assertTrue(forbidden.isdisjoint(s[0] for s in self.scene(cid).steps))
 def test_random_cost_is_real_homogeneous_hand_and_paid_before_effect(self):
  for actor in (0,1):
   b=self.scene(m.BURST,actor);self.assertEqual(b.fee(),[1,0,0,0,1,0]);self.assertEqual([b.cards[r][0] for r in b.zones[actor]['graveyard']],['Hill Giant','Forest','Sonic Burst']);self.assertFalse(any(s[0]=='choose_zone_card' for s in b.steps));self.assertEqual(b.life[1-actor],16)
 def test_cabal_quantity_uses_own_printed_permanent_mv(self):
  for actor in (0,1):
   b=self.scene(m.CABAL,actor);self.assertEqual(self.o['Hill Giant']['cmc'],4);self.assertEqual(self.o['Craw Wurm']['cmc'],6);self.assertEqual(len(b.zones[1-actor]['hand']),0);self.assertEqual(len(b.zones[1-actor]['graveyard']),5);self.assertEqual(sum(s[0]=='choose_done_target' for s in b.steps),2 if actor==0 else 0)
 def test_mind_bomb_real_human_choice_and_no_forced_ai_strategy(self):
  for actor in (0,1):
   b=self.scene(m.BOMB,actor);self.assertEqual(b.life,[20,17]);self.assertEqual([len(b.zones[p]['hand']) for p in (0,1)],[0,3]);self.assertEqual(sum(s[0]=='choose_zone_card' and s[4]==0 for s in b.steps),6);self.assertFalse(any(s[0]=='choose_zone_card' and s[4]==1 for s in b.steps))
 def test_actual_x_and_hybrid_fees_remain_independent(self):
  b=self.scene(m.RETURN);self.assertEqual(b.fee(),[2,1,0,0,1,0]);self.assertEqual(sum(s[0]=='choose_x' and s[5]==2 for s in b.steps),2);self.assertEqual(b.life,[20,18]);b=self.scene(m.TYRANNIZE);self.assertEqual(b.fee(),[3,2,0,0,0,0]);self.assertEqual(self.p['sources']['Tyrannize']['oracle']['mana_cost'],'{3}{B/R}{B/R}');self.assertEqual(b.life,[20,13]);self.assertEqual(len(b.zones[1]['hand']),2)
 def test_player_stamped_choice_is_consumed_by_actual_effect(self):
  for cid in (m.SCORCH,m.TYRANNIZE):
   for actor in (0,1):
    b=self.scene(cid,actor);self.assertEqual([(s[4],s[5]) for s in b.steps if s[0]=='choose_dialog'],[(1-actor,0)]*2)
 def test_source_oracle_not_shared_native_damage_number(self):
  self.assertEqual(self.scene(m.BLIGHT).life,[20,17]);self.assertEqual(self.scene(m.REND).life,[20,18]);self.assertEqual(self.scene(m.BURST).life,[20,16]);self.assertEqual(self.scene(m.SCORCH).life,[20,20])


 def variant(self,cid,mode,actor=0):
  row=next(v['registry'] for v in self.p['sources'].values() if v['registry']['csvid']==cid);b=m.Scene(row,actor,mode,self.rows,self.o);b.play();return b
 def test_full_matrix_mirrors_real_costs_without_forged_state(self):
  for cid in m.MODES:
   for mode,actor in m.mode_seats(cid):
    b=self.variant(cid,mode,actor);self.assertEqual(b.steps[-1][0],'assert_recorded_state');self.assertFalse(any(s[0] in ('set_life','set_counter','set_history','dispatch_event') for s in b.steps));self.assertEqual(b.pools,[[0]*6,[0]*6])
 def test_typed_planeswalker_controller_hand_is_not_card_owner(self):
  for actor in (0,1):
   b=self.variant(m.BLIGHT,'planeswalker',actor);self.assertEqual(b.cards['mark'][1:],(actor,'graveyard'));self.assertFalse(b.zones[1-actor]['hand']);self.assertEqual(b.life,[20,20]);self.assertEqual(b.loyalty,0)
   b=self.variant(m.RETURN,'own_planeswalker',actor);self.assertEqual(b.foreign_owner['mark'],1-actor);self.assertEqual(b.loyalty,1);self.assertFalse(b.zones[actor]['hand']);self.assertEqual(b.life,[20,20])
 def test_both_and_zero_player_targets_are_real_native_plans(self):
  for actor in (0,1):
   b=self.variant(m.CABAL,'both_players',actor);self.assertEqual([(s[4],s[5]) for s in b.steps if s[0]=='choose_player'],[(actor,actor),(actor,1-actor)]*2);self.assertFalse(b.zones[0]['hand']);self.assertFalse(b.zones[1]['hand'])
   b=self.variant(m.CABAL,'no_targets',actor);self.assertEqual(sum(s[0]=='choose_done_target' for s in b.steps),2);self.assertEqual(len(b.zones[1-actor]['hand']),4)
 def test_highest_mv_is_counted_after_actual_paid_response(self):
  for actor in (0,1):
   b=self.variant(m.CABAL,'mv_changed',actor);self.assertEqual(b.cards['highest'][2],'hand');self.assertEqual(len(b.zones[1-actor]['hand']),2);self.assertEqual(self.o['Grizzly Bears']['cmc'],2);self.assertTrue(any(s[0]=='cast_response' and s[1]=='response' for s in b.steps));self.assertEqual(b.cards['response'][2],'graveyard')
 def test_any_count_human_choices_and_damage_prevention(self):
  for actor in (0,1):
   b=self.variant(m.BOMB,'decline',actor);self.assertEqual(b.life,[17,17]);self.assertEqual(sum(s[0]=='choose_zone' and s[4]==0 and s[5]==-1 for s in b.steps),2)
   b=self.variant(m.BOMB,'prevention',actor);self.assertEqual(b.life,[19,18]);self.assertEqual(len(b.zones[0]['hand']),2)
 def test_x_zero_and_boundary_hand_caps_keep_printed_damage(self):
  for actor in (0,1):
   b=self.variant(m.RETURN,'x_zero',actor);self.assertEqual(b.fee(),[0,1,0,0,1,0]);self.assertEqual(b.life,[20,20]);self.assertEqual(sum(s[0]=='choose_x' and s[5]==0 for s in b.steps),2)
   b=self.variant(m.BLIGHT,'empty_hand',actor);self.assertEqual(b.life[1-actor],17);self.assertEqual(len(b.zones[1-actor]['graveyard']),1)
 def test_random_cost_lost_target_rebinds_actual_homogeneous_survivor(self):
  for actor in (0,1):
   b=self.variant(m.BURST,'lost_target',actor);self.assertEqual(b.cards['mark'][2],'hand');self.assertEqual(b.life,[20,20]);self.assertEqual([b.cards[r][0] for r in b.zones[actor]['graveyard']],['Hill Giant','Unsummon','Unsummon','Sonic Burst']);self.assertEqual(sum(s[0]=='bind_hand' and s[5]==self.rows['Unsummon']['csvid'] for s in b.steps),2)
 def test_damage_and_life_payment_remain_distinct_from_armor(self):
  for actor in (0,1):
   b=self.variant(m.SCORCH,'prevention',actor);self.assertEqual(b.life[1-actor],17);b=self.variant(m.TYRANNIZE,'prevention',actor);self.assertEqual(b.life[1-actor],13);b=self.variant(m.REND,'prevention',actor);self.assertEqual(b.life[1-actor],19)
 def test_hybrid_modes_preserve_true_cost_and_whole_hand_discard(self):
  self.assertEqual(self.variant(m.TYRANNIZE,'red_paid').fee(),[3,0,0,0,2,0]);self.assertEqual(self.variant(m.TYRANNIZE,'mixed_paid').fee(),[3,1,0,0,1,0])
  for actor in (0,1):
   b=self.variant(m.TYRANNIZE,'own_player',actor);self.assertFalse(b.zones[actor]['hand']);self.assertEqual(b.life,[20,20]);self.assertEqual([(s[4],s[5]) for s in b.steps if s[0]=='choose_dialog'],[(actor,1)]*2)
 def test_countered_and_denied_costs_have_no_inferred_payoff(self):
  for cid in m.MODES:
   for actor in (0,1):
    b=self.variant(cid,'countered',actor);self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(b.cards['reply'][2],'graveyard');self.assertEqual(b.life,[20,20])
    b=self.variant(cid,'short_fee',actor);self.assertEqual(b.cards['source'][2],'hand');self.assertFalse(any(s[0]=='choose_player' for s in b.steps));self.assertEqual(b.life,[20,20])


 def test_one_exact_follower_retains_real_identity_and_printed_effect(self):
  self.assertEqual(set(m.PILOT_IDS),{1337,6486,346,12800,12821,5877,3564,9708});self.assertEqual(set(m.MODES)-set(m.PILOT_IDS),{5880});self.assertEqual(len(self.p['sources']),9);pin=self.p['sources']['Sonic Seizure'];self.assertEqual(pin['oracle']['mana_cost'],'{R}');self.assertIn('3 damage',pin['oracle']['oracle_text']);self.assertEqual(pin['registry']['handler'],'manalinkeh_card_sonic_seizures')
  for mode,actor in m.mode_seats(m.SEIZURE):
   b=self.variant(m.SEIZURE,mode,actor);self.assertEqual(b.cid,5880);self.assertEqual(b.id('source'),5880);self.assertEqual(b.cards['source'][0],'Sonic Seizure');self.assertEqual(b.fee(),[0,0,0,0,1,0]);self.assertEqual(b.steps[-1][0],'assert_recorded_state')
 def test_new_spell_does_not_normalize_burst_fee_or_damage(self):
  for actor in (0,1):
   a=self.scene(m.BURST,actor);b=self.variant(m.SEIZURE,'player',actor);self.assertEqual(a.fee(),[1,0,0,0,1,0]);self.assertEqual(a.life[1-actor],16);self.assertEqual(b.life[1-actor],17);self.assertEqual([b.cards[r][0] for r in b.zones[actor]['graveyard']],['Hill Giant','Forest','Sonic Seizure'])
   b=self.variant(m.SEIZURE,'creature_survives',actor);self.assertEqual(b.damage['mark'],3);self.assertEqual(b.cards['mark'][2],'battlefield')
 def test_new_random_cost_lost_target_preserves_actual_survivor_binding(self):
  for actor in (0,1):
   b=self.variant(m.SEIZURE,'lost_target',actor);self.assertEqual(b.life,[20,20]);self.assertEqual([b.cards[r][0] for r in b.zones[actor]['graveyard']],['Hill Giant','Unsummon','Unsummon','Sonic Seizure']);self.assertTrue(any(s[0]=='bind_hand' and s[7]==-1 for s in b.steps));self.assertEqual(b.cards['mark'][2],'hand')
if __name__=='__main__':unittest.main()
