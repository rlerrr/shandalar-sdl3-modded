"""Focused fail-closed full-record and actual-timing guards for loyalty recipes."""
from copy import deepcopy
import unittest
import activated_damage_loyalty_recipes as m

class LoyaltyGuard(unittest.TestCase):
 def setUp(self):
  self.p=m.profiles();self.o={n:v['oracle'] for n,v in (self.p['sources']|self.p['witnesses']).items()};self.r={n:v['registry'] for n,v in (self.p['sources']|self.p['witnesses']).items()}
 def declaration(self,n):
  shape=m.classify(self.o[n],self.r[n]['csvid'])
  return dict(family=m.FAMILY,version=2,params=shape,oracle_text=self.o[n]['oracle_text'],variants=m.variants(shape))
 def test_whole_record_changes_are_rejected(self):
  for n in self.p['sources']:
   for field,value in [('oracle_text','altered'),('mana_cost','{0}'),('loyalty','99'),('keywords',['Flying'])]:
    rec=deepcopy(self.o[n]);rec[field]=value
    with self.assertRaises(ValueError):m.classify(rec,self.r[n]['csvid'])
 def test_version_must_be_integer_two(self):
  n=next(iter(self.p['sources']))
  for version in (True,2.0,'2',1):
   d=self.declaration(n);d['version']=version
   with self.assertRaises(ValueError):m.spec(d,self.o[n])
 def test_variants_cannot_omit_printed_modes(self):
  for n in self.p['sources']:
   d=self.declaration(n);d['variants']=d['variants'][:-1]
   with self.assertRaises(ValueError):m.spec(d,self.o[n])
 def test_runtime_pins_and_distinct_full_sources(self):
  m.validate_witnesses(self.o,self.r)
  self.assertEqual(len(self.p['sources']),16)
  self.assertEqual({r['registry']['csvid'] for r in self.p['sources'].values()},set(m.SOURCES))
 def test_markov_uses_real_scheduled_transition(self):
  n=next(n for n,r in self.r.items() if r['csvid']==m.MARKOV)
  for seat in (0,1):
   b=m.trial(m.MARKOV,n,'ultimate_'+str(seat),self.r,self.o)
   schedule=[s for s in b.steps if s[0]=='advance_scheduled_turn'];self.assertEqual(len(schedule),1);self.assertEqual(schedule[0][5],1-seat)
   self.assertGreaterEqual(sum(s[0]=='advance_turn' for s in b.steps),4)
   self.assertFalse(any(s[0] in ('add_counter','set_counter','set_control') for s in b.steps))
 def test_sorin_tokens_have_real_vampire_witness(self):
  n=next(n for n,r in self.r.items() if r['csvid']==m.SORIN)
  for seat in (0,1):
   b=m.trial(m.SORIN,n,'tokens_own_high_'+str(seat),self.r,self.o)
   self.assertFalse(any(s[3]=='subtype_Vampire' for s in b.steps))
   self.assertIn(('cast','vampire_witness','','',0,1,0,0,0),b.steps)
   self.assertIn(('block','combat_blocker','vampire_blocked','',0,1,0,0,0),b.steps)

 def test_actual_new_selector_protocol(self):
  def board(cid,variant):
   n=next(n for n,r in self.r.items() if r['csvid']==cid);return m.trial(cid,n,variant,self.r,self.o)
  for seat in (0,1):
   b=board(m.ABLAZE,'wheel_'+str(seat));choices=[s for s in b.steps if s[0]=='choose_zone_card']
   self.assertEqual(len(choices),2);self.assertTrue(all(s[4]==0 for s in choices))
   self.assertTrue(all(s[5]==self.r[m.FOREST if seat==0 else m.ISLAND]['csvid'] for s in choices))
   mode=next(i for i,s in enumerate(b.steps) if s[0]=='choose_activation_mode');choice=next(i for i,s in enumerate(b.steps) if s[0]=='choose_zone_card');activation=next(i for i,s in enumerate(b.steps) if s[0]=='activate');self.assertLess(mode,choice);self.assertLess(choice,activation)
  b=board(m.TORCH,'mana_0');payment=next(i for i,s in enumerate(b.steps) if s[0]=='choose_mana')
  cast=next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='spend');self.assertLess(payment,cast);self.assertEqual(b.steps[payment][8],4)
  for cid,variant,number in ((m.BOLAS,'ultimate_1',7),(m.PYROMASTER,'ultimate_1',1),(m.SAMUT,'tutor_two_1',2),(m.ANGRATH,'return_pirate_1',1)):
   b=board(cid,variant);self.assertEqual(sum(s[0]=='choose_zone_card' for s in b.steps),number)

if __name__=='__main__':unittest.main()
