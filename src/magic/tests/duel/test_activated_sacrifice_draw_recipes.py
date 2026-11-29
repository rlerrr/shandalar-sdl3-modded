"""Focused whole-record, real production and phase/cost boundary guards."""
import copy,unittest
import activated_sacrifice_draw_recipes as m
class Guards(unittest.TestCase):
 def setUp(self):
  self.p=m.profiles();merged=self.p['sources']|self.p['witnesses']|self.p['tokens']
  self.o={n:x['oracle'] for n,x in merged.items()};self.r={n:x['registry'] for n,x in merged.items()}
 def board(self,cid,mode,seat=0):
  name=next(n for n,p in self.p['sources'].items() if p['registry']['csvid']==cid)
  g=m.Board(cid,name,mode,seat,self.r,self.o);g.run();return g
 def test_complete_pins_and_mutation_rejection(self):
  self.assertEqual(len(self.p['sources']),23);m.validate_witnesses(self.o,self.r)
  for name,p in self.p['sources'].items():
   record=p['oracle'];shape=m.classify(record,p['registry']['csvid']);d=dict(family=m.FAMILY,version=2,params=shape,oracle_text=record['oracle_text'],variants=m.variants(shape));m.spec(d,record)
   for field in ('oracle_text','mana_cost','type_line'):
    bad=copy.deepcopy(record);bad[field]+=' changed'
    with self.assertRaises(ValueError):m.spec(d,bad)
   with self.assertRaises(ValueError):m.spec(dict(d,version=True),record)
   with self.assertRaises(ValueError):m.spec(dict(d,variants=d['variants']*2),record)
 def test_clues_are_produced_and_activated_not_seeded(self):
  for cid,mode in ((m.BISHOP,'small_creature'),(m.GLASS,'investigate')):
   g=self.board(cid,mode)
   self.assertFalse(any(r[3]==18711 for r in g.setup));ops=[s[0] for s in g.steps]
   bind=next(i for i,s in enumerate(g.steps) if s[0]=='bind_permanent' and s[1]=='clue')
   crack=next(i for i,s in enumerate(g.steps) if s[0]=='activate' and s[1]=='clue')
   self.assertLess(bind,crack);self.assertTrue(any(s[0]=='set_mana' and s[5]==2 for s in g.steps[bind:crack]))
   self.assertTrue(any(s[0] in ('cast','activate') and s[1]=='source' for s in g.steps[:bind]))
 def test_study_and_emblem_are_earned(self):
  g=self.board(m.PURSUIT,'three_studies');self.assertEqual(sum(s[0]=='draw_step' for s in g.steps),3)
  self.assertFalse(any(s[0].startswith('set_') and s[0]!='set_mana' for s in g.steps))
  for i,s in enumerate(g.steps):
   if s[0]=='draw_step':self.assertTrue(any(x[0]=='upkeep_step' for x in g.steps[:i]))
  g=self.board(m.OB,'emblem');bind=next(i for i,s in enumerate(g.steps) if s[0]=='bind_internal_effect')
  self.assertEqual(sum(s[0]=='activate' and s[1]=='source' for s in g.steps[:bind]),4)
  self.assertIn(('assert_counter','source','','loyalty',0,1,0,0,0),g.steps[:bind])
 def test_ownership_and_actual_ability_receipts(self):
  g=self.board(m.GOOD,'foreign_cost',1);self.assertEqual(g.objects['fodder']['holder'],0);self.assertEqual(g.objects['fodder']['zone'],'graveyard')
  g=self.board(m.SLIVER,'opposing_grant',0);self.assertTrue(any(s[0]=='activate_linked_legacy' and s[4]==1 and s[7]==1 for s in g.steps))
  for cid,mode in ((m.GOOD,'replay'),(m.GLASS,'replay'),(m.PURSUIT,'replay'),(m.OB,'emblem_replay')):
   g=self.board(cid,mode);self.assertIn('assert_recorded_state',[s[0] for s in g.steps])
 def test_new_riders_use_actual_sources_and_no_seeded_rewards(self):
  for cid,mode in ((m.ERA,'six_energy'),(m.PATROL,'three_clues'),(m.MYSTERY,'token_second')):
   name=next(n for n,p in self.p['sources'].items() if p['registry']['csvid']==cid)
   g=m.FullBoard(cid,name,mode,0,self.r,self.o);g.run()
   self.assertFalse(any(r[3] in (18711,18766) for r in g.setup))
   self.assertFalse(any(s[0] in ('set_energy','set_counter','set_life','destroy') for s in g.steps))
  name=next(n for n,p in self.p['sources'].items() if p['registry']['csvid']==m.EDGE)
  g=m.FullBoard(m.EDGE,name,'cycle_land',1,self.r,self.o);g.run()
  self.assertEqual(g.objects['land']['holder'],0);self.assertEqual(g.objects['source']['zone'],'graveyard')
 def test_real_target_response_and_mana_source_choices(self):
  for cid in (m.CONFRONT,m.GONE,m.HUMBLE,m.SCRUTINY,m.ROOTOUT):
   name=next(n for n,p in self.p['sources'].items() if p['registry']['csvid']==cid)
   g=m.FullBoard(cid,name,'target_lost',0,self.r,self.o);g.run()
   self.assertIn('cast_response',[s[0] for s in g.steps]);self.assertEqual(g.objects['victim']['zone'],'hand')
   self.assertFalse(any(o['name']=='Clue' for o in g.objects.values()))
  name=next(n for n,p in self.p['sources'].items() if p['registry']['csvid']==m.AURA)
  g=m.FullBoard(m.AURA,name,'land_blue',0,self.r,self.o);g.run()
  self.assertTrue(any(s[0]=='activate' and s[1]=='source' for s in g.steps));self.assertTrue(any(s[0]=='require_activation_mode' for s in g.steps))
 def test_per_permanent_boolean_receipts_and_mode_completion(self):
  for cid,mode in ((m.PATROL,'three_clues'),(m.CONFRONT,'two_clues')):
   name=next(n for n,p in self.p['sources'].items() if p['registry']['csvid']==cid)
   g=m.FullBoard(cid,name,mode,0,self.r,self.o);g.run()
   receipts=[s for s in g.steps if s[0]=='assert_matching_permanents' and s[3] in ('token','subtype_Clue')]
   self.assertTrue(receipts);self.assertTrue(all(s[5]==1 for s in receipts))
  for mode in ('land_blue','land_red','sacrifice_draw','tapped_land_draw'):
   name=next(n for n,p in self.p['sources'].items() if p['registry']['csvid']==m.AURA)
   g=m.FullBoard(m.AURA,name,mode,0,self.r,self.o);g.run()
   starts=[i for i,s in enumerate(g.steps) if s[0]=='choose_activation_mode'];ends=[i for i,s in enumerate(g.steps) if s[0]=='require_activation_mode']
   self.assertEqual(len(starts),1);self.assertEqual(len(ends),1);self.assertLess(starts[0],ends[0])
if __name__=='__main__':unittest.main()
