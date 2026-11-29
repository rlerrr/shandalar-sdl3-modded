"""Ordinary-discovery guards for real activated hand/library flows."""
import copy,json,pathlib,re,sys,unittest
HERE=pathlib.Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel').is_dir());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import activated_draw_selection_riders_recipes as m
class Contract(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.p=json.loads(m.PROFILE.read_bytes());cls.o={n:v['oracle'] for g in ('sources','witnesses') for n,v in cls.p[g].items()};cls.rows={n:v['registry'] for g in ('sources','witnesses') for n,v in cls.p[g].items()}
 def scene(self,cid,mode=None,p=0):
  row=next(v['registry'] for v in self.p['sources'].values() if v['registry']['csvid']==cid);b=m.Scene(row,p,mode or m.MODES[cid][0],self.rows,self.o);b.play();return b
 def declaration(self,cid):
  p=next(v for v in self.p['sources'].values() if v['registry']['csvid']==cid);d=dict(family=m.FAMILY,version=2,params=dict(csvid=cid,mana_cost=p['oracle']['mana_cost']),oracle_text=p['oracle']['oracle_text'],variants=m.variants(dict(csvid=cid)));return p,d
 def test_exact_pilot_population(self):self.assertEqual(set(m.PILOT_IDS),{7160,8494,13864,3505,6714,14139,19088,14571});self.assertEqual(len(self.p['sources']),12)
 def test_whole_source_oracle_and_parameters_are_pinned(self):
  for cid in m.MODES:
   p,d=self.declaration(cid);self.assertEqual(m.spec(d,p['oracle'])['csvid'],cid)
   for k,value in [('oracle_text','Draw a card.'),('mana_cost','{0}'),('layout','token')]:
    o=copy.deepcopy(p['oracle']);o[k]=value
    with self.assertRaises(ValueError):m.spec(d,o)
   d['params']['tapped']=True
   with self.assertRaises(ValueError):m.spec(d,p['oracle'])
 def test_distinct_variants_and_exact_witness_guard(self):
  p,d=self.declaration(m.AZAMI);d['variants']*=2
  with self.assertRaises(ValueError):m.spec(d,p['oracle'])
  o=copy.deepcopy(self.o);o['Scathe Zombies']['type_line']='Creature — Human'
  with self.assertRaises(ValueError):m.validate_witnesses(o,self.rows)
 def test_actual_paid_source_entry_omits_raw_artifact_creature_preflight(self):
  for cid in m.MODES:
   b=self.scene(cid);self.assertTrue(any(s[0]=='cast' and s[1]=='source' for s in b.steps))
   if any(t in self.o[b.name]['type_line'] for t in ('Creature','Artifact')):self.assertFalse(any(s[0]=='require_can_cast' and s[1]=='source' for s in b.steps))
 def test_all_worlds_replay_and_avoid_fabricated_state(self):
  bad={'set_life','set_counter','set_history','dispatch_event','set_power','set_toughness','set_card_available'}
  for cid in m.MODES:
   for mode,p in m.mode_seats(cid):
    b=self.scene(cid,mode,p);self.assertEqual(b.steps[-1][0],'assert_recorded_state');self.assertTrue(bad.isdisjoint(s[0] for s in b.steps))
 def test_azami_non_tap_symbol_cost_can_use_newly_entered_source(self):
  for actor in (0,1):
   b=self.scene(m.AZAMI,'self_wizard',actor);self.assertFalse(any(s[0]=='advance_scheduled_turn' for s in b.steps));self.assertTrue(any(s[0]=='choose_target' and s[1]=='source' for s in b.steps));self.assertEqual(b.tapped['source'],1);self.assertEqual(len(b.zones[actor]['hand']),1)
   b=self.scene(m.AZAMI,'other_wizard',actor);self.assertEqual(b.tapped['wizard'],1);self.assertEqual(b.tapped['source'],0)
 def test_azami_repeated_distinct_own_wizards_pay_separately(self):
  b=self.scene(m.AZAMI,'two_wizards');self.assertEqual(b.tapped['source'],1);self.assertEqual(b.tapped['wizard'],1);self.assertEqual(len(b.zones[0]['hand']),2)
  for mode in ('foe_wizard','nonwizard'):
   b=self.scene(m.AZAMI,mode);self.assertTrue(any(s[0]=='require_can_activate' and s[5]==0 for s in b.steps))
 def test_candles_matches_own_grave_not_opponent(self):
  for actor in (0,1):
   hit=self.scene(m.CANDLES,'match',actor);miss=self.scene(m.CANDLES,'foe_match',actor);self.assertEqual(len(hit.zones[actor]['hand']),0);self.assertEqual(len(miss.zones[actor]['hand']),1);self.assertEqual(len(hit.zones[actor]['graveyard']),3);self.assertEqual(len(miss.zones[actor]['graveyard']),1)
   self.assertEqual(sum(s[0]=='choose_zone' and s[5]==-1 for s in hit.steps),2)
 def test_dakra_two_notices_precede_actual_branch(self):
  for actor in (0,1):
   b=self.scene(m.DAKRA,'mill',actor);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[0]*6);self.assertEqual([len(b.zones[p]['graveyard']) for p in (0,1)],[2,2]);self.assertEqual([len(b.zones[p]['hand']) for p in (0,1)],[0,0])
   b=self.scene(m.DAKRA,'draw',actor);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[0,0,1]*2);self.assertEqual([len(b.zones[p]['hand']) for p in (0,1)],[1,1])
 def test_keeper_two_card_eligibility_and_resolution_change(self):
  for actor in (0,1):
   b=self.scene(m.KEEPER,'boundary_two',actor);self.assertEqual(len(b.zones[actor]['hand']),1);self.assertEqual(len(b.zones[1-actor]['hand']),2)
   for mode in ('boundary_one','own_more'):
    b=self.scene(m.KEEPER,mode,actor);self.assertFalse(any(s[0]=='activate' for s in b.steps))
   b=self.scene(m.KEEPER,'hand_changes',actor);self.assertEqual(len(b.zones[actor]['hand']),4);self.assertEqual(len(b.zones[1-actor]['hand']),3);self.assertTrue(any(s[0]=='cast' and s[1]=='draw_response' for s in b.steps))
 def test_augur_real_discard_type_controls_untap(self):
  for actor in (0,1):
   b=self.scene(m.AUGUR,'own_artifact',actor);self.assertEqual(b.tapped['source'],0);self.assertEqual([b.cards[r][0] for r in b.zones[actor]['graveyard']],['Hill Giant','Spellbook']);self.assertFalse(b.zones[actor]['hand'])
   b=self.scene(m.AUGUR,'own_nonartifact',actor);self.assertEqual(b.tapped['source'],1);self.assertEqual([b.cards[r][0] for r in b.zones[actor]['graveyard']],['Hill Giant','Giant Growth' if actor==1 else 'Forest'])
  self.assertNotIn(('foreign_artifact',1),list(m.mode_seats(m.AUGUR)))
 def test_stockpile_paid_typed_cost_and_source_printed_tapped_zombie(self):
  definitions=(ROOT/'src/defs.h').read_text(encoding='utf8');black=int(re.search(r'COLOR_TEST_BLACK\s*=\s*(0x[0-9A-Fa-f]+)',definitions).group(1),16);self.assertEqual(black,2);self.assertIn('tapped 2/2 black Zombie',self.p['sources']["Necromancer's Stockpile"]['oracle']['oracle_text'])
  for actor in (0,1):
   b=self.scene(m.STOCKPILE,'zombie',actor);self.assertEqual(list(b.tokens.values()),[(2,2,black)]);self.assertEqual(b.tapped['token0'],1);self.assertEqual(len(b.zones[actor]['hand']),1);self.assertEqual(b.cards['cost'+str(actor)+'_0'][2],'graveyard')
   b=self.scene(m.STOCKPILE,'nonzombie',actor);self.assertFalse(b.tokens)
 def test_stockpile_repeat_is_real_cost_twice(self):
  b=self.scene(m.STOCKPILE,'repeat');self.assertEqual(len(b.tokens),2);self.assertEqual(len(b.zones[0]['hand']),2);self.assertEqual(sum(s[0]=='activate' for s in b.steps),4)
 def test_atlas_own_same_name_threshold_and_offturn(self):
  for actor in (0,1):
   b=self.scene(m.ATLAS,'three_same',actor);self.assertEqual(len(b.zones[actor]['hand']),1);self.assertEqual(b.tapped['source'],1)
   for mode in ('two_same','mixed_names','opponent_only'):
    b=self.scene(m.ATLAS,mode,actor);self.assertFalse(any(s[0]=='activate' for s in b.steps))
   b=self.scene(m.ATLAS,'off_turn',actor);self.assertTrue(any(s[0]=='advance_scheduled_turn' and s[5]==1-actor for s in b.steps));self.assertEqual(len(b.zones[actor]['hand']),1)
 def test_humble_control_is_followed_by_paid_natural_owner_return(self):
  for actor in (0,1):
   b=self.scene(m.HUMBLE,'give_control',actor);self.assertEqual(len(b.zones[actor]['hand']),3);self.assertEqual(b.cards['source'][1:],(actor,'hand'));self.assertTrue(any(s[0]=='bind_permanent_copy' and s[4]==1-actor for s in b.steps));self.assertTrue(any(s[0]=='cast' and s[1]=='return' for s in b.steps));self.assertFalse(any(s[0]=='choose_player' for s in b.steps))
 def test_tap_symbol_sources_use_actual_maturity_except_sick(self):
  for cid in (m.DAKRA,m.KEEPER,m.AUGUR,m.HUMBLE):
   b=self.scene(cid);self.assertTrue(any(s[0]=='advance_scheduled_turn' for s in b.steps));b=self.scene(cid,'sick');self.assertFalse(any(s[0]=='advance_scheduled_turn' for s in b.steps));self.assertFalse(any(s[0]=='activate' for s in b.steps))
 def test_exact_cost_pending_and_unfunded_receipts(self):
  for cid in (m.CANDLES,m.DAKRA,m.KEEPER,m.AUGUR,m.STOCKPILE,m.ATLAS):
   b=self.scene(cid,'short_fee');self.assertFalse(any(s[0]=='activate' for s in b.steps));self.assertEqual(b.pools,[[0]*6,[0]*6])
 def test_real_player_one_zone_selectors_are_explicit_and_not_targets(self):
  for mode in ('zombie','nonzombie','repeat','source_lost'):
   b=self.scene(m.STOCKPILE,mode,1);expected=4 if mode=='repeat' else 2;self.assertEqual(sum(s[0]=='choose_zone_card' and s[4]==1 for s in b.steps),expected)
   if mode=='nonzombie':self.assertEqual(sum(s[0]=='choose_zone' and s[4]==1 and s[5]==-1 for s in b.steps),2)
  for mode,actor in (('own_artifact',1),('own_nonartifact',1),('foreign_artifact',0),('foreign_nonartifact',0),('foreign_nonartifact',1),('repeat',1)):
   b=self.scene(m.AUGUR,mode,actor);chooser=1-actor if mode.startswith('foreign_') else actor;self.assertEqual(sum(s[0]=='choose_zone_card' and s[4]==chooser for s in b.steps),4 if mode=='repeat' else 2)
 def test_ai_nonartifact_witness_is_legally_not_a_land(self):
  for mode in ('own_nonartifact','foreign_nonartifact'):
   b=self.scene(m.AUGUR,mode,1);owner=0 if mode.startswith('foreign_') else 1;names=[b.cards[r][0] for r in b.zones[owner]['graveyard']];self.assertEqual(names,['Hill Giant','Giant Growth']);self.assertNotIn('Artifact',self.o['Giant Growth']['type_line']);self.assertNotIn('Land',self.o['Giant Growth']['type_line']);self.assertEqual(b.tapped['source'],1);self.assertEqual(b.pools,[[0]*6,[0]*6])


 def test_exact_follower_population_and_whole_fields(self):
  self.assertEqual(set(m.PILOT_IDS),{7160,8494,13864,3505,6714,14139,19088,14571});self.assertEqual(set(m.FOLLOWER_MODES),{14245,9808,6267,4250});self.assertEqual(len(self.p['sources']),12)
  for cid in m.FOLLOWER_MODES:
   p,d=self.declaration(cid);self.assertEqual(m.spec(d,p['oracle'])['csvid'],cid)
 def test_archive_exile_cost_target_grave_and_activator_draw_are_distinct(self):
  for actor in (0,1):
   b=self.scene(m.ARCHIVE,'other_grave',actor);self.assertEqual(b.cards['source'][2],'exile');self.assertEqual(b.shuffles[1-actor],1);self.assertEqual(len(b.zones[actor]['hand']),1);self.assertEqual(len(b.zones[1-actor]['hand']),0);self.assertFalse(b.zones[1-actor]['graveyard']);self.assertEqual(len(b.zones[1-actor]['library']),13);self.assertEqual(len(b.zones[actor]['library']),11)
   b=self.scene(m.ARCHIVE,'empty_grave',actor);self.assertEqual(b.shuffles[actor],1);self.assertEqual(len(b.zones[actor]['hand']),1)
 def test_archive_shuffle_does_not_assume_rng_identity(self):
  for mode in ('other_grave','own_grave','empty_grave','multiple_graves'):
   b=self.scene(m.ARCHIVE,mode);target=1 if mode=='other_grave' else 0;self.assertTrue(all(b.cards[r][0]=='Forest' for r in b.zones[target]['library']));self.assertEqual(sum(s[0]=='assert_shuffle_count' and s[4]==target and s[5]==1 for s in b.steps),2)
 def test_idle_condition_is_resolution_not_activation_restriction(self):
  for actor in (0,1):
   b=self.scene(m.IDLE,'nonempty_hand',actor);self.assertTrue(any(s[0]=='require_can_activate' and s[5]==1 for s in b.steps));self.assertEqual(len(b.zones[actor]['hand']),1);self.assertEqual(len(b.zones[actor]['library']),12)
   b=self.scene(m.IDLE,'pending_draw',actor);self.assertEqual(len(b.zones[actor]['hand']),1);self.assertEqual(len(b.zones[actor]['library']),11);self.assertTrue(any(s[0]=='activate' and s[1]=='draw_artifact' for s in b.steps));self.assertEqual(b.tapped['draw_artifact'],1);self.assertEqual(b.pools,[[0]*6,[0]*6])
 def test_slate_discards_entire_hand_before_counted_draw(self):
  for actor in (0,1):
   b=self.scene(m.SLATE,'own_two',actor);self.assertEqual(len(b.zones[actor]['hand']),2);self.assertEqual(len(b.zones[actor]['graveyard']),3);self.assertEqual(len(b.zones[actor]['library']),10);self.assertEqual(b.tapped['source'],1)
   b=self.scene(m.SLATE,'empty_hand',actor);self.assertEqual(len(b.zones[actor]['hand']),2);self.assertEqual(len(b.zones[actor]['graveyard']),1)
   b=self.scene(m.SLATE,'opponent_only',actor);self.assertFalse(b.zones[actor]['hand']);self.assertEqual(len(b.zones[actor]['library']),12)
 def test_slate_resolution_count_and_provider_independence_use_real_seals(self):
  for actor in (0,1):
   b=self.scene(m.SLATE,'count_changed',actor);self.assertEqual(b.cards['own0'][2],'hand');self.assertEqual([b.cards[r][0] for r in b.zones[actor]['hand']],['Grizzly Bears','Forest']);self.assertEqual(b.cards['seal'][2],'graveyard');self.assertTrue(any(s[0]=='activate' and s[1]=='seal' for s in b.steps))
   b=self.scene(m.SLATE,'source_lost',actor);self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(len(b.zones[actor]['hand']),2);self.assertEqual(b.cards['seal'][2],'graveyard')
 def test_lusu_actual_upkeep_and_after_declaration_timing(self):
  for actor in (0,1):
   b=self.scene(m.LUSU,'upkeep',actor);last_upkeep=max(i for i,s in enumerate(b.steps[:-1]) if s[0]=='upkeep_step');self.assertTrue(any(s[0]=='activate' for s in b.steps));self.assertEqual(len(b.zones[actor]['hand']),1)
   b=self.scene(m.LUSU,'after_attackers',actor);decl=next(i for i,s in enumerate(b.steps) if s[0]=='finish_attackers');deny=next(i for i,s in enumerate(b.steps) if s[0]=='require_can_activate' and s[5]==0);self.assertLess(decl,deny);self.assertFalse(any(s[0]=='activate' for s in b.steps));self.assertEqual(b.life[1-actor],18);self.assertTrue(any(s[0]=='end_combat' for s in b.steps))
if __name__=='__main__':unittest.main()
