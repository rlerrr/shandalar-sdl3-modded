"""Whole-record guards, typed actual resources, chooser seats and seed-independent random receipts."""
import copy,unittest
import activated_discard_receipts_recipes as m
class Guards(unittest.TestCase):
 def setUp(self):
  self.p=m.profiles();merged=self.p['sources']|self.p['witnesses']|self.p['tokens'];self.o={n:v['oracle'] for n,v in merged.items()};self.r={n:v['registry'] for n,v in merged.items()}
 def board(self,cid,mode,seat=0):
  name=next(n for n,p in self.p['sources'].items() if p['registry']['csvid']==cid);g=m.Board(cid,name,mode,seat,self.r,self.o);g.run();return g
 def test_whole_records_and_versioned_variants(self):
  self.assertEqual(len(self.p['sources']),20);m.validate_witnesses(self.o,self.r)
  for name,p in self.p['sources'].items():
   record=p['oracle'];shape=m.classify(record,p['registry']['csvid']);d=dict(family=m.FAMILY,version=2,params=shape,oracle_text=record['oracle_text'],variants=m.variants(shape));m.spec(d,record)
   for field in ('oracle_text','mana_cost','type_line'):
    changed=copy.deepcopy(record);changed[field]+=' changed'
    with self.assertRaises(ValueError):m.spec(d,changed)
   with self.assertRaises(ValueError):m.spec(dict(d,variants=d['variants']*2),record)
   with self.assertRaises(ValueError):m.spec(dict(d,version=True),record)
 def test_choosing_controller_differs_from_discarding_player(self):
  for seat in (0,1):
   g=self.board(m.SURGEON,'choose_opponent',seat)
   selected=[s for s in g.steps if s[0]=='choose_zone_card'];self.assertEqual(len(selected),1);self.assertEqual(selected[0][4],seat)
   self.assertEqual(g.objects[f'hand_{1-seat}_0']['zone'],'graveyard');self.assertEqual(g.objects[f'hand_{1-seat}_1']['zone'],'hand')
   self.assertEqual(g.objects['source']['zone'],'graveyard')
   g=self.board(m.CAO,'two_cards',seat)
   selected=[s for s in g.steps if s[0]=='choose_zone_card'];self.assertEqual(len(selected),2 if seat==1 else 0)
   if selected:self.assertTrue(all(s[4]==0 for s in selected))
 def test_random_expectations_are_independent_of_sampled_slot(self):
  for seat in (0,1):
   g=self.board(m.GWEN,'opponent_three',seat);hand=[r for r in g.setup if r[0].startswith('hand_')]
   self.assertEqual(len(hand),3);self.assertEqual({r[3] for r in hand},{self.r['Forest']['csvid']})
   for mode,amount in (('land_pay',1),('nonland_pay',4),('zero_pay',0)):
    g=self.board(m.WAND,mode,seat);cards=[r for r in g.setup if r[0]=='chosen'];self.assertEqual(len(cards),1);self.assertEqual(g.life[1-seat],20-amount)
 def test_cost_ownership_hybrid_and_replay_receipts(self):
  g=self.board(m.TRADERS,'foreign_cost',0);self.assertEqual(g.objects['fodder']['holder'],1);self.assertEqual(g.objects['fodder']['zone'],'graveyard')
  for mode,color in (('draw_self',2),('black_cast',1)):
   g=self.board(m.DIMIR,mode);cast=next(i for i,s in enumerate(g.steps) if s[0]=='cast' and s[1]=='source')
   self.assertTrue(any(s[0]=='set_mana' and s[8]==color and s[5]==2 for s in g.steps[:cast]))
  for cid in (m.TRADERS,m.DIMIR,m.GWEN,m.SURGEON):self.assertIn('assert_recorded_state',[s[0] for s in self.board(cid,'replay').steps])
 def test_native_selector_order_and_unoffered_intents(self):
  g=self.board(m.TRADERS,'self_cost',0)
  activation=next(i for i,s in enumerate(g.steps) if s[0]=='activate' and s[1]=='source')
  target=next(i for i,s in enumerate(g.steps[:activation]) if s[0]=='choose_target')
  player=next(i for i,s in enumerate(g.steps[:activation]) if s[0]=='choose_player')
  self.assertLess(target,player)
  g=self.board(m.SURGEON,'choose_opponent',0)
  self.assertFalse(any(s[0]=='choose_target' for s in g.steps));self.assertTrue(any(s[0]=='choose_player' for s in g.steps))
  for seat in (0,1):
   g=self.board(m.CAO,'two_cards',seat);self.assertFalse(any(s[0]=='choose_player' for s in g.steps))
 def test_real_generated_insect_and_earned_shrine(self):
  for cid,mode in ((m.LOCUST,'haste_flying'),(m.SHRINE,'own_black')):
   name=next(n for n,p in self.p['sources'].items() if p['registry']['csvid']==cid)
   g=m.FullBoard(cid,name,mode,0,self.r,self.o);g.run()
   self.assertFalse(any(s[0] in ('set_counter','set_life','set_budget','destroy') for s in g.steps))
   if cid==m.LOCUST:
    self.assertFalse(any(x[3]==18770 for x in g.setup));self.assertTrue(any(s[0]=='bind_permanent' and s[1]=='insect' for s in g.steps));self.assertTrue(any(s[0]=='attack' and s[1]=='insect' and s[5]==1 for s in g.steps))
   else:self.assertTrue(any(s[0]=='cast' and s[1]=='black' for s in g.steps));self.assertTrue(any(s[0]=='assert_counter' and s[3]=='charge' and s[5]==1 for s in g.steps))
 def test_source_choice_gaps_fail_closed(self):
  p=next(p for p in self.p['sources'].values() if p['registry']['csvid']==m.NEB);variants=m.variants(m.classify(p['oracle'],m.NEB))
  self.assertIn('named_match_0',variants);self.assertNotIn('named_match_1',variants);self.assertIn('offturn_guard_1',variants)
  for name,p in self.p['tokens'].items():
   self.assertEqual(name,'Insect');self.assertEqual(p['registry']['csvid'],18770)
 def test_real_copy_response_and_sorcery_actor_boundary(self):
  for seat in (0,1):
   name=next(n for n,p in self.p['sources'].items() if p['registry']['csvid']==m.NIVIX)
   g=m.FullBoard(m.NIVIX,name,'copy_same',seat,self.r,self.o);g.run()
   self.assertTrue(any(s[0]=='activate_response' and s[1]=='source' for s in g.steps))
   name=next(n for n,p in self.p['sources'].items() if p['registry']['csvid']==m.WHIP)
   g=m.FullBoard(m.WHIP,name,'opposing_grant',seat,self.r,self.o);g.run()
   before=next(i for i,s in enumerate(g.steps) if s[0]=='can_activate_linked_legacy' and s[4]==1-seat)
   turn=next(s for s in reversed(g.steps[:before]) if s[0]=='turn')
   self.assertEqual(turn[4],1-seat)
  name=next(n for n,p in self.p['sources'].items() if p['registry']['csvid']==m.NEB)
  for mode in ('named_match','named_miss','zero','replay'):
   g=m.FullBoard(m.NEB,name,mode,0,self.r,self.o);g.run()
   self.assertTrue(any(s[0]=='choose_zone' and s[4]==0 and s[5]==-1 for s in g.steps))
if __name__=='__main__':unittest.main()
