"""Self-contained ordinary-discovery whole-Oracle and actual typed-cast guards."""
import copy,json,pathlib,sys,unittest
HERE=pathlib.Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel').is_dir());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import typed_hand_reveal_cast_riders_recipes as m
class Controls(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.pin=json.loads(m.PROFILE.read_bytes());cls.o={n:p['oracle'] for g in ('sources','witnesses') for n,p in cls.pin[g].items()};cls.rows={n:p['registry'] for g in ('sources','witnesses') for n,p in cls.pin[g].items()}
 def scene(self,cid,p=0):
  row=next(v['registry'] for v in self.pin['sources'].values() if v['registry']['csvid']==cid);b=m.Scene(row,p,'reveal',self.rows,self.o);b.play();return b
 def declaration(self,cid):
  pin=next(p for p in self.pin['sources'].values() if p['registry']['csvid']==cid);d=dict(family=m.FAMILY,version=2,params=dict(csvid=cid,mana_cost=pin['oracle']['mana_cost']),oracle_text=pin['oracle']['oracle_text'],variants=m.variants(dict(csvid=cid)));return pin,d
 def test_exact_five_pilots_and_eight_mechanism_controls(self):
  self.assertEqual(set(m.MODES),{1360,1465,9139,9271,15007,18182,18279});self.assertEqual(len(m.EARLY_CONTROLS),8);self.assertEqual(sum(len(list(m.mode_seats(c))) for c in m.MODES),134);self.assertNotIn(1359,m.MODES);self.assertIn(9139,m.MODES);self.assertIn(18182,m.MODES)
 def test_whole_source_and_exact_parameter_guard(self):
  for c in m.MODES:
   pin,d=self.declaration(c);self.assertEqual(m.spec(d,pin['oracle'])['csvid'],c);changed=copy.deepcopy(pin['oracle']);changed['oracle_text']='Draw a card.'
   with self.assertRaises(ValueError):m.spec(d,changed)
   d['params']['generic_override']=0
   with self.assertRaises(ValueError):m.spec(d,pin['oracle'])
 def test_variant_and_witness_whole_record_guards(self):
  pin,d=self.declaration(m.STALWART);d['variants']*=2
  with self.assertRaises(ValueError):m.spec(d,pin['oracle'])
  o=copy.deepcopy(self.o);o['Goldmeadow Harrier']['type_line']='Creature — Human'
  with self.assertRaises(ValueError):m.validate_witnesses(o,self.rows)
 def test_each_other_card_has_actual_printed_subtype(self):
  for cid,(name,subtype,extra) in m.BUDDY.items():self.assertIn(subtype,self.o[name]['type_line']);self.assertEqual(self.rows[name]['kind'],'card')
  self.assertNotIn('Dragon',self.o['Grizzly Bears']['type_line'])
 def test_real_cast_cost_and_reveal_does_not_discard_or_exile(self):
  for c in m.MODES:
   for mode,p in m.mode_seats(c):
    b=self.scene(c,p);self.assertEqual(b.cards['source'][2],'battlefield');self.assertEqual(b.cards['buddy'][2],'hand');self.assertEqual(b.cards['own_foil'][2],'hand');self.assertEqual(b.cards['opponent_buddy'][2],'hand');self.assertEqual(b.pools,[[0]*6,[0]*6]);self.assertEqual(sum(s[0]=='cast' and s[1]=='source' and s[5]==1 for s in b.steps),2);self.assertFalse(any(s[0]=='require_can_cast' for s in b.steps))
 def test_real_notice_only_after_the_matching_hand_intent(self):
  for c in m.MODES:
   for mode,p in m.mode_seats(c):
    b=self.scene(c,p);choices=[s for s in b.steps if s[0] in ('choose_zone_card','choose_dialog')];self.assertEqual(len(choices),4 if p==0 else 2);self.assertEqual(choices[0][0],'choose_zone_card');self.assertEqual(choices[0][4],p);self.assertEqual(choices[0][5],self.rows[m.BUDDY[c][0]]['csvid']);self.assertFalse(any(s[0]=='choose_dialog' and s[4]==1 for s in b.steps))
 def test_dragon_reveal_has_counter_only_after_real_entry(self):
  for p in (0,1):
   b=self.scene(m.SENTINELS,p);at=next(i for i,s in enumerate(b.steps) if s[0]=='resolve');counters=[(i,s) for i,s in enumerate(b.steps) if s[0]=='assert_card' and s[3]=='plus1_counters'];self.assertTrue(all(i>at for i,s in counters));self.assertTrue(all(s[5]==1 for i,s in counters));self.assertTrue(any(s[0]=='assert_card' and s[3]=='power' and s[5]==3 for s in b.steps));self.assertTrue(any(s[0]=='assert_card' and s[3]=='toughness' and s[5]==4 for s in b.steps))
 def test_no_battlefield_dragon_or_extra_mana_in_reveal_controls(self):
  for c in m.MODES:
   for mode,p in m.mode_seats(c):
    b=self.scene(c,p);self.assertFalse(any(s[2]==m.ZONE['battlefield'] for s in b.setup));fee=m.cost_from_oracle(self.o[b.name]);self.assertEqual([s[5] for s in b.steps if s[0]=='set_mana' and s[4]==p][:6],[0]*6);self.assertEqual([s[5] for s in b.steps if s[0]=='set_mana' and s[4]==p][6:12],fee)
 def test_real_snapshot_replay_and_no_forged_history(self):
  bad={'set_life','set_counter','set_history','set_sick','set_face_down','create_legacy','dispatch_event'}
  for c in m.MODES:
   b=self.scene(c);self.assertEqual(b.steps[-1][0],'assert_recorded_state');self.assertTrue(any(s[0]=='ai_roundtrip' for s in b.steps));self.assertTrue(bad.isdisjoint(s[0] for s in b.steps));self.assertEqual([len(b.zones[p]['library']) for p in (0,1)],[8,8]);self.assertEqual(b.life,[20,20])
 def test_shaped_operation_count_and_explicit_serialization(self):
  from generate_cases import OPS
  for c in m.MODES:
   for mode,p in m.mode_seats(c):
    b=self.scene(c,p);self.assertEqual(len(list(m.shaped_steps(b.steps))),len(b.steps));self.assertTrue(all(s[0] in OPS for s in b.steps));self.assertEqual(b.steps,self.scene(c,p).steps)


class Matrix(Controls):
 def modeled(self,cid,mode,p=0):
  row=next(v['registry'] for v in self.pin['sources'].values() if v['registry']['csvid']==cid);b=m.Scene(row,p,mode,self.rows,self.o);b.play();return b
 def test_exact_pilot_population_and_explicit_full_mirrors(self):
  self.assertEqual(sum(len(list(m.mode_seats(c))) for c in m.MODES),134);self.assertEqual(set(m.MODES),{1360,1465,9139,9271,15007,18182,18279});self.assertEqual(len(m.EARLY_CONTROLS),8)
 def test_all_models_are_schema_shaped_and_not_forged(self):
  from generate_cases import OPS
  forbidden={'set_life','set_counter','set_history','set_sick','dispatch_event','create_legacy','draw_step','ai_turns'}
  for c in m.MODES:
   for mode,p in m.mode_seats(c):
    b=self.modeled(c,mode,p);self.assertTrue(all(s[0] in OPS for s in b.steps));self.assertTrue(forbidden.isdisjoint(s[0] for s in b.steps));self.assertEqual(len(list(m.shaped_steps(b.steps))),len(b.steps));self.assertEqual(b.steps[-1][0],'assert_recorded_state');self.assertEqual(b.steps,self.modeled(c,mode,p).steps)
 def test_extra_payment_budget_is_printed_cost_plus_extra_only(self):
  for c in (m.VANQUISHER,m.STALWART,m.SNEAK,m.SKYMARCHER):
   for p in (0,1):
    b=self.modeled(c,'choose_pay',p);self.assertTrue(any(s[0]=='choose_dialog' and s[4]==p and s[5]==1 for s in b.steps));self.assertFalse(any(s[0]=='choose_zone_card' for s in b.steps));self.assertTrue(any(s[0]=='assert_mana' and s[4]==p and s[8]==0 and s[5]==5 for s in b.steps));self.assertEqual(b.cards['buddy'][2],'hand')
 def test_explicit_reveal_with_extra_budget_does_not_pay_alternate_fee(self):
  for c in (m.VANQUISHER,m.STALWART,m.SNEAK,m.SKYMARCHER):
   for p in (0,1):
    b=self.modeled(c,'choose_reveal',p);self.assertTrue(any(s[0]=='assert_mana' and s[4]==p and s[8]==0 and s[5]==5+m.BUDDY[c][2] for s in b.steps));choices=[s for s in b.steps if s[0] in ('choose_dialog','choose_zone_card')];self.assertEqual(choices[0][0],'choose_dialog');self.assertEqual(choices[0][5],0);self.assertEqual(choices[1][0],'choose_zone_card');self.assertEqual(b.cards['buddy'][2],'hand')
 def test_no_own_match_requires_extra_despite_opponent_match_and_own_foil(self):
  for c in (m.VANQUISHER,m.STALWART,m.SNEAK,m.SKYMARCHER):
   for p in (0,1):
    b=self.modeled(c,'no_buddy_pay',p);self.assertNotIn('buddy',b.cards);self.assertEqual(b.cards['opponent_buddy'][2],'hand');self.assertEqual(b.cards['own_foil'][2],'hand');self.assertFalse(any(s[0] in ('choose_dialog','choose_zone_card') for s in b.steps));self.assertEqual(b.cards['source'][2],'battlefield')
 def test_actual_shortage_has_no_queued_unoffered_selection(self):
  for c in m.MODES:
   for mode in ('colored_short',)+(() if c==m.SENTINELS else ('no_buddy_short',)):
    for p in (0,1):
     b=self.modeled(c,mode,p);self.assertEqual(b.cards['source'][2],'hand');self.assertFalse(any(s[0] in ('choose_dialog','choose_zone_card','require_can_cast') for s in b.steps));self.assertTrue(any(s[0]=='cast' and s[5]==0 for s in b.steps));self.assertEqual(b.pools,[[0]*6,[0]*6])
 def test_source_counterspell_keeps_paid_reveal_witness(self):
  for c in m.MODES:
   for p in (0,1):
    b=self.modeled(c,'countered',p);self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(b.cards['reply'][2],'graveyard');self.assertEqual(b.cards['buddy'][2],'hand');self.assertTrue(any(s[0]=='announce_spell' for s in b.steps));self.assertTrue(any(s[0]=='cast_response' for s in b.steps))
 def test_dragon_as_cast_and_noncast_entry_are_distinct(self):
  for p in (0,1):
   for mode,extra in (('decline',0),('no_dragon',0),('controlled',1),('opponent_dragon',0),('controlled_leaves',1),('arrives_late',0),('reanimated',0)):
    b=self.modeled(m.SENTINELS,mode,p);self.assertEqual(b.plus,extra);self.assertEqual(b.cards['source'][2],'battlefield');self.assertTrue(any(s[0]=='assert_card' and s[3]=='plus1_counters' and s[5]==extra for s in b.steps))
    if mode in ('controlled_leaves','arrives_late'):self.assertLess(next(i for i,s in enumerate(b.steps) if s[0]=='announce_spell'),next(i for i,s in enumerate(b.steps) if s[0]=='cast_response'))
    if mode=='reanimated':self.assertTrue(any(s[0]=='bind_permanent' and s[1]=='source' for s in b.steps));self.assertFalse(any(s[0]=='cast' and s[1]=='source' for s in b.steps))
 def test_dragon_decline_only_queues_actual_optional_selector(self):
  for p in (0,1):
   a=self.modeled(m.SENTINELS,'decline',p);self.assertEqual(sum(s[0]=='choose_zone' for s in a.steps),2);self.assertFalse(any(s[0]=='choose_dialog' for s in a.steps));b=self.modeled(m.SENTINELS,'no_dragon',p);self.assertFalse(any(s[0] in ('choose_zone','choose_zone_card','choose_dialog') for s in b.steps))
 def test_deathtouch_actual_combat_and_fight_kill_nonlethal_wall(self):
  self.assertEqual(self.o['Wall of Stone']['toughness'],'8')
  for p in (0,1):
   for mode in ('deathtouch_combat','deathtouch_fight'):
    b=self.modeled(m.VANQUISHER,mode,p);self.assertEqual(b.cards['blocker'][2],'graveyard');self.assertEqual(b.cards['source'][2],'battlefield');self.assertEqual(b.life,[20,20]);self.assertTrue(any(s[0]=='combat_damage' for s in b.steps) if mode=='deathtouch_combat' else any(s[0]=='cast' and s[1]=='fight' for s in b.steps))
 def test_fear_is_distinct_from_flying_and_artifact_black_exceptions(self):
  for p in (0,1):
   a=self.modeled(m.SNEAK,'fear_ground',p);self.assertEqual(a.life[1-p],18);self.assertEqual(a.cards['blocker'][2],'battlefield');b=self.modeled(m.SNEAK,'fear_artifact',p);self.assertEqual(b.life,[20,20]);self.assertEqual(b.cards['blocker'][2],'graveyard');c=self.modeled(m.SNEAK,'fear_black',p);self.assertEqual(c.cards['blocker'][2],'graveyard');self.assertEqual(c.cards['source'][2],'graveyard')
 def test_real_lifelink_gains_for_creature_or_player_damage_but_not_fog(self):
  for p in (0,1):
   for mode in ('flying_ground','flying_air','lifelink_unblocked'):
    b=self.modeled(m.SKYMARCHER,mode,p);self.assertEqual(b.life[p],22);self.assertEqual(b.life[1-p],20 if mode=='flying_air' else 18)
   b=self.modeled(m.SKYMARCHER,'lifelink_fog',p);self.assertEqual(b.life,[20,20]);self.assertEqual(b.cards['fog'][2],'graveyard');self.assertTrue(any(s[0]=='cast' and s[1]=='fog' for s in b.steps))
 def test_exact_two_numeric_followers_and_printed_zero_base_generic(self):
  self.assertEqual(m.FOLLOWER_CONTROLS,((9139,'reveal_0'),(18182,'reveal_0')))
  for cid,extra,subtype in ((9139,3,'Elemental'),(18182,2,'Pirate')):
   self.assertEqual(len(list(m.mode_seats(cid))),16);self.assertEqual(m.BUDDY[cid][1:],(subtype,extra));pin=next(p for p in self.pin['sources'].values() if p['registry']['csvid']==cid);self.assertEqual(pin['oracle']['mana_cost'],'{R}');self.assertIn('pay {'+str(extra)+'}',pin['oracle']['oracle_text']);self.assertEqual(m.cost_from_oracle(pin['oracle'])[0],0)
   for p in (0,1):
    for mode in m.COMMON:
     b=self.modeled(cid,mode,p);self.assertEqual(b.cards['source'][2],'hand' if mode.endswith('short') else 'graveyard' if mode=='countered' else 'battlefield');self.assertEqual(b.cards['opponent_buddy'][2],'hand')
     if mode=='choose_pay':self.assertTrue(any(s[0]=='assert_mana' and s[4]==p and s[8]==0 and s[5]==5 for s in b.steps));self.assertFalse(any(s[0]=='choose_zone_card' for s in b.steps))
if __name__=='__main__':unittest.main()

