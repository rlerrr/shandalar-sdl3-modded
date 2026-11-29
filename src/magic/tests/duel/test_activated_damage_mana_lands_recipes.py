"""Focused independent contracts for full source identity and real typed costs."""
from copy import deepcopy
import unittest
import activated_damage_mana_lands_recipes as m
class Guards(unittest.TestCase):
 def test_exact_records_and_explicit_variants(self):
  for name,p in m.profiles()['sources'].items():
   c=p['registry']['csvid'];o=p['oracle'];shape=m.classify(o,c)
   d=dict(family=m.FAMILY,version=2,params=shape,oracle_text=o['oracle_text'],variants=m.variants(shape))
   m.spec(d,o)
   for k,v in (('family','wrong'),('version',True),('variants',[]),('variants',['unknown_0']),('variants',[d['variants'][0]]*2)):
    bad=deepcopy(d);bad[k]=v
    with self.assertRaises(ValueError):m.spec(bad,o)
   bad=deepcopy(o);bad['oracle_text']+='\nChanged'
   with self.assertRaises(ValueError):m.classify(bad,c)
 def test_printed_fee_vectors(self):
  self.assertEqual(m.FEES[m.NECROPOLIS],[4,0,0,0,1,0]);self.assertEqual(m.FEES[m.RUINS],[2,0,0,0,2,0])
  self.assertEqual(m.FEES[m.MOUTH],[4,0,0,0,0,0]);self.assertEqual(m.FEES[m.URAMI],[2,2,0,0,0,0])
 def test_creator_derived_tokens(self):
  t=m.profiles()['tokens'];self.assertEqual(set(t),{'Splinter Token','Urami'})
  for p in t.values():self.assertEqual(p['creator_oracle'],m.profiles()['sources'][p['creator']]['oracle'])
  self.assertEqual(t['Splinter Token']['characteristics']['power'],1);self.assertEqual(t['Urami']['characteristics']['power'],5)
 def test_snow_and_named_mode_intent_order(self):
  pins=m.profiles();oracle={n:p['oracle'] for role in ('sources','witnesses') for n,p in pins[role].items()};rows={n:p['registry'] for role in ('sources','witnesses','tokens') for n,p in pins[role].items()}
  b=m.Board(m.MOUTH,'Mouth of Ronom','creature',0,rows,oracle);b.run();s=b.steps
  mode=next(i for i,x in enumerate(s) if x[0]=='choose_activation_mode');activate=next(i for i,x in enumerate(s[mode:],mode) if x[0]=='activate')
  self.assertEqual(s[activate+1][0],'require_activation_mode');self.assertIn(('choose_target','snow','','',0,0,0,0,0),s[mode:activate])
 def test_no_counter_or_token_seed_substitution(self):
  pins=m.profiles();oracle={n:p['oracle'] for role in ('sources','witnesses') for n,p in pins[role].items()};rows={n:p['registry'] for role in ('sources','witnesses','tokens') for n,p in pins[role].items()}
  for c,n,mode in ((m.HELLKITE,'Skarrgan Hellkite','split'),(m.URAMI,'Tomb of Urami','token'),(m.WIND,'Splintering Wind','creature')):
   b=m.Board(c,n,mode,0,rows,oracle);b.run();self.assertFalse(any(r=='token' for r,*_ in b.setup))
   self.assertFalse(any(x[0].startswith('set_counter') for x in b.steps))
 def test_nahiri_real_fresh_phase_edge(self):
  pins=m.profiles();oracle={n:p['oracle'] for role in ('sources','witnesses') for n,p in pins[role].items()};rows={n:p['registry'] for role in ('sources','witnesses','tokens') for n,p in pins[role].items()}
  b=m.Board(m.NAHIRI,"Nahiri's Machinations",'fresh_shield',0,rows,oracle);b.run();s=b.steps
  edge=next(i for i,x in enumerate(s) if x[0]=='begin_required_attackers')
  self.assertTrue(any(x[0]=='cast' and x[1]=='fresh' for x in s[:edge]))
  self.assertTrue(any(x[0]=='assert_card' and x[1]=='fresh' and x[3]=='sick' and x[5]==1 for x in s[:edge]))
  self.assertEqual(s[edge-1][:2],('choose_target','fresh'))
  self.assertTrue(any(x[0]=='cast' and x[1]=='kill' for x in s[edge:]))
 def test_ai_sacrifice_does_not_assume_strategy(self):
  pins=m.profiles();oracle={n:p['oracle'] for role in ('sources','witnesses') for n,p in pins[role].items()};rows={n:p['registry'] for role in ('sources','witnesses','tokens') for n,p in pins[role].items()}
  b=m.Board(m.MARJHAN,'Marjhan','upkeep_untap',1,rows,oracle);b.run()
  eligible=[ref for ref,o in b.objects.items() if o['player']==1 and 'Creature' in oracle[o['name']]['type_line']]
  self.assertEqual(eligible,['source']);self.assertEqual(b.objects['source']['zone'],'graveyard')
 def test_flying_loss_stays_in_the_same_real_turn(self):
  pins=m.profiles();oracle={n:p['oracle'] for role in ('sources','witnesses') for n,p in pins[role].items()};rows={n:p['registry'] for role in ('sources','witnesses','tokens') for n,p in pins[role].items()}
  for seat in (0,1):
   b=m.Board(m.EFREET,'Burning Palm Efreet','flying',seat,rows,oracle);b.run()
   paid=next(i for i,s in enumerate(b.steps) if s[0]=='activate' and s[1]=='source')
   block=next(i for i,s in enumerate(b.steps) if s[0]=='block')
   self.assertFalse(any(s[0] in ('advance_turn','cleanup') for s in b.steps[paid:block]))
   self.assertEqual(b.objects['flyer']['player'],seat);self.assertEqual(b.objects['ground']['player'],1-seat)
