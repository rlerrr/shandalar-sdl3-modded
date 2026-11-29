"""Self-contained ordinary discovery checks; local pinned Oracle only."""
import copy,json,pathlib,sys,unittest
HERE=pathlib.Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel').is_dir());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import maximum_hand_size_static_riders_recipes as m
class Contract(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.p=json.loads(m.PROFILE.read_bytes());cls.o={n:v['oracle'] for g in ('sources','witnesses') for n,v in cls.p[g].items()};cls.rows={n:v['registry'] for g in ('sources','witnesses') for n,v in cls.p[g].items()}
 def scene(self,cid):
  row=next(v['registry'] for v in self.p['sources'].values() if v['registry']['csvid']==cid);b=m.Scene(row,0 if cid==m.RACK else 1,'limit',self.rows,self.o);b.play();return b
 def declaration(self,cid):
  p=next(v for v in self.p['sources'].values() if v['registry']['csvid']==cid);d=dict(family=m.FAMILY,version=2,params=dict(csvid=cid,mana_cost=p['oracle']['mana_cost']),oracle_text=p['oracle']['oracle_text'],variants=m.variants(dict(csvid=cid)));return p,d
 def test_exact_pilot_and_follower_hold(self):self.assertEqual(set(m.PILOT_IDS),{488,7695,10190,1154,5733,5734,7220,15545});self.assertIn(5735,m.MODES);self.assertEqual(len(self.p['sources']),9)
 def test_whole_oracle_and_exact_parameter_guard(self):
  for cid in m.MODES:
   p,d=self.declaration(cid);self.assertEqual(m.spec(d,p['oracle'])['csvid'],cid);o=copy.deepcopy(p['oracle']);o['oracle_text']='Draw a card.'
   with self.assertRaises(ValueError):m.spec(d,o)
   d['params']['native_override']=True
   with self.assertRaises(ValueError):m.spec(d,p['oracle'])
 def test_duplicates_and_changed_witness_rejected(self):
  p,d=self.declaration(m.RACK);d['variants']*=2
  with self.assertRaises(ValueError):m.spec(d,p['oracle'])
  o=copy.deepcopy(self.o);o['Craw Wurm']['mana_cost']='{0}'
  with self.assertRaises(ValueError):m.validate_witnesses(o,self.rows)
 def test_real_full_turn_and_replay_without_cleanup_shortcut(self):
  for cid in m.MODES:
   b=self.scene(cid);self.assertEqual(sum(s[0]=='ai_turns' and s[5]==2 for s in b.steps),2);self.assertEqual(b.steps[-1][0],'assert_recorded_state');self.assertFalse(any(s[0]=='cleanup' for s in b.steps));self.assertEqual([len(b.zones[q]['library']) for q in (0,1)],[11,11])
 def test_exact_oracle_limits_independent_of_native_boolean(self):
  for cid,limit in ((m.RACK,4),(m.SCROLL,8),(m.DEVOURER,3),(m.EATER,4),(m.BOOK,9),(m.ADEPT,9),(m.TOWER,9),(m.VESSEL,9)):
   b=self.scene(cid);self.assertEqual(len(b.zones[1]['hand']),limit);self.assertEqual(sum(b.cards[r][0]=='Craw Wurm' for r in b.zones[1]['graveyard']),9-limit)
 def test_no_fake_state_history_or_resource_reward(self):
  forbidden={'set_life','set_counter','set_hand_size','set_history','dispatch_event','set_power','set_toughness','set_sick'}
  for cid in m.MODES:self.assertTrue(forbidden.isdisjoint(s[0] for s in self.scene(cid).steps))
 def test_paid_real_pacifism_not_seeded_suppression(self):
  for cid in (m.SCROLL,m.DEVOURER,m.EATER,m.ADEPT):
   b=self.scene(cid);self.assertEqual(self.o['Pacifism']['mana_cost'],'{1}{W}');self.assertEqual(b.cards['restraint'][2],'battlefield');self.assertEqual(sum(s[0]=='cast' and s[1]=='restraint' for s in b.steps),2);self.assertEqual(sum(s[0]=='choose_target' and s[1]=='source' for s in b.steps),2)
 def test_homogeneous_uncastable_hand_and_zero_green(self):
  self.assertEqual(self.o['Craw Wurm']['mana_cost'],'{4}{G}{G}')
  for cid in m.MODES:
   b=self.scene(cid);self.assertEqual(b.pools,[[0]*6,[0]*6]);self.assertEqual({b.cards[r][0] for q in (0,1) for r in b.zones[q]['hand']},{'Craw Wurm'});self.assertFalse(any(s[0]=='set_mana' and s[8]==3 and s[5]>0 for s in b.steps))
 def test_actual_land_allowance_no_setup_lands(self):
  b=self.scene(m.TOWER);self.assertEqual(sum(s[0]=='play_land' and s[1]=='source' for s in b.steps),2);self.assertFalse(any('Land' in self.o[b.cards[r][0]]['type_line'] and z==1 for r,p,z,c,state in b.setup))
 def test_creature_prints_and_controller_scope(self):
  self.assertEqual((self.o['Minamo Scrollkeeper']['power'],self.o['Minamo Scrollkeeper']['toughness']),('2','3'));self.assertIn('Defender',self.o['Minamo Scrollkeeper']['oracle_text'])
  for cid in (m.DEVOURER,m.EATER):self.assertIn('Flying',next(p['oracle']['oracle_text'] for p in self.p['sources'].values() if p['registry']['csvid']==cid))
  self.assertEqual(self.scene(m.RACK).actor,0)
  for cid in set(m.MODES)-{m.RACK}:self.assertEqual(self.scene(cid).actor,1)
 def test_source_only_gap_is_explicit_not_expected_known(self):
  for cid in m.MODES:self.assertTrue(any('Seat0' in s and 'capability hold' in s for s in m.GAPS[cid]))


class FullPilot(Contract):
 def branch(self,cid,mode,actor=1):
  row=next(v['registry'] for v in self.p['sources'].values() if v['registry']['csvid']==cid);b=m.Scene(row,actor,mode,self.rows,self.o);b.play();return b
 def test_actual_default_seven_after_real_paid_removal(self):
  for cid in m.PILOT_IDS:
   b=self.branch(cid,'source_lost',0 if cid==m.RACK else 1);self.assertEqual(len(b.zones[1]['hand']),7);self.assertEqual(sum(b.cards[r][0]=='Craw Wurm' for r in b.zones[1]['graveyard']),2);self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(b.cards['removal'][2],'graveyard');self.assertEqual(sum(s[0]=='cast' and s[1]=='removal' for s in b.steps),2)
 def test_finite_opponent_scope_uses_real_seat_one_default_seven(self):
  for cid in m.PILOT_IDS:
   b=self.branch(cid,'opponent_scope',1 if cid==m.RACK else 0);self.assertEqual(len(b.zones[1]['hand']),7);self.assertEqual(sum(b.cards[r][0]=='Craw Wurm' for r in b.zones[1]['graveyard']),2)
 def test_two_scrollkeepers_add_oracle_two(self):
  b=self.branch(m.SCROLL,'two_sources');self.assertEqual(len(b.zones[1]['hand']),9);self.assertEqual(sum(b.cards[r][0]=='Craw Wurm' for r in b.zones[1]['graveyard']),2);self.assertEqual(b.cards['second'][2],'battlefield');self.assertEqual(b.cards['restraint2'][2],'battlefield')
 def test_mana_is_produced_then_spent_without_refunding(self):
  for cid in (m.TOWER,m.VESSEL):
   for p in (0,1):
    b=self.branch(cid,'mana',p);self.assertEqual(self.o['Bonesplitter']['mana_cost'],'{1}');self.assertEqual(b.cards['spender'][2],'battlefield');ops=b.steps;at=next(i for i,s in enumerate(ops) if s[0]=='activate' and s[5]==1);end=next(i for i in range(at+1,len(ops)) if ops[i][0]=='cast' and ops[i][1]=='spender');self.assertFalse(any(s[0]=='set_mana' for s in ops[at+1:end]));self.assertEqual(b.pools,[[0]*6,[0]*6]);self.assertFalse(any(s[0]=='ai_turns' for s in ops))
 def test_defender_rejection_with_independent_legal_attacker(self):
  for p in (0,1):
   b=self.branch(m.SCROLL,'defender_attack',p);self.assertEqual(b.life[1-p],18);self.assertEqual(sum(s[0]=='attack' and s[1]=='source' and s[5]==0 for s in b.steps),2);self.assertEqual(sum(s[0]=='attack' and s[1]=='attacker' and s[5]==1 for s in b.steps),2);self.assertNotIn('restraint',b.cards)
 def test_defender_can_really_block_and_survive_two_damage(self):
  for p in (0,1):
   b=self.branch(m.SCROLL,'defender_block',p);self.assertEqual(b.cards['attacker'][2],'graveyard');self.assertEqual(b.cards['source'][2],'battlefield');self.assertEqual(b.damages['source'],2);self.assertEqual(b.life,[20,20])
 def test_printed_flying_with_ground_and_air_blockers(self):
  for cid in (m.DEVOURER,m.EATER):
   for p in (0,1):
    b=self.branch(cid,'flying_ground',p);self.assertEqual(b.life[1-p],20-int(self.o[b.name]['power']));self.assertEqual(b.cards['blocker'][2],'battlefield');b=self.branch(cid,'flying_air',p);self.assertEqual(b.life,[20,20]);self.assertEqual(b.cards['blocker'][2],'graveyard');self.assertEqual(b.damages['source'],0);self.assertEqual(self.o['Ornithopter']['toughness'],'2')
 def test_actual_short_fee_does_not_use_raw_callback_preflight(self):
  for cid in (m.RACK,m.SCROLL,m.DEVOURER,m.EATER,m.ADEPT,m.VESSEL):
   for p in (0,1):
    b=self.branch(cid,'short_fee',p);self.assertEqual(b.cards['source'][2],'hand');self.assertEqual(sum(s[0]=='cast' and s[1]=='source' and s[5]==0 for s in b.steps),2);self.assertFalse(any(s[0] in ('require_can_cast','can_cast','ai_turns') for s in b.steps))
 def test_countered_source_pays_then_leaves_no_hand_limit(self):
  for cid in (m.RACK,m.SCROLL,m.BOOK,m.DEVOURER,m.EATER,m.ADEPT,m.VESSEL):
   for p in (0,1):
    b=self.branch(cid,'countered',p);self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(b.cards['reply'][2],'graveyard');self.assertEqual(len(b.zones[1]['hand']),7);self.assertEqual(sum(s[0]=='cast_response' for s in b.steps),2)
 def test_no_limit_large_hand_is_finite_physical_evidence(self):
  for cid in (m.TOWER,m.BOOK,m.ADEPT,m.VESSEL):
   b=self.branch(cid,'large_hand');self.assertEqual(len(b.zones[1]['hand']),13);self.assertEqual(len(b.zones[1]['library']),15);self.assertEqual(sum(b.cards[r][0]=='Craw Wurm' for r in b.zones[1]['graveyard']),0)


class NibblerFollower(FullPilot):
 def test_exact_new_print_and_five_card_limit(self):
  self.assertEqual(set(m.MODES)-set(m.PILOT_IDS),{5735});pin=self.p['sources']['Thought Nibbler'];self.assertEqual(pin['oracle']['mana_cost'],'{U}');self.assertEqual((pin['oracle']['power'],pin['oracle']['toughness']),('1','1'));self.assertIn('Flying',pin['oracle']['oracle_text']);self.assertIn('reduced by two',pin['oracle']['oracle_text']);self.assertEqual(pin['registry']['handler'],'manalinkeh_card_thought_nibbler');b=self.branch(m.NIBBLER,'limit');self.assertEqual(len(b.zones[1]['hand']),5);self.assertEqual(sum(b.cards[r][0]=='Craw Wurm' for r in b.zones[1]['graveyard']),4)
 def test_nibbler_flying_does_not_kill_zero_two_air_blocker(self):
  for p in (0,1):
   b=self.branch(m.NIBBLER,'flying_air',p);self.assertEqual(b.cards['source'][2],b.cards['blocker'][2]);self.assertEqual(b.cards['blocker'][2],'battlefield');self.assertEqual(b.damages,dict(source=0,blocker=1));self.assertEqual(b.life,[20,20]);b=self.branch(m.NIBBLER,'flying_ground',p);self.assertEqual(b.life[1-p],19)
 def test_nibbler_real_short_fee_and_normal_after_removal(self):
  for p in (0,1):
   b=self.branch(m.NIBBLER,'short_fee',p);self.assertEqual(b.cards['source'][2],'hand');self.assertEqual(b.pools,[[0]*6,[0]*6])
  b=self.branch(m.NIBBLER,'source_lost');self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(len(b.zones[1]['hand']),7)
if __name__=='__main__':unittest.main()
