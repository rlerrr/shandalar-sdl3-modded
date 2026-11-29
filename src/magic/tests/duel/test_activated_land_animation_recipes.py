"""Independent printed costs, real entry/payment, phase and identity contracts."""
from copy import deepcopy
import unittest
import activated_land_animation_recipes as m
def inputs():
 p=m.profiles();oracle={n:v['oracle'] for role in ('sources','witnesses') for n,v in p[role].items()};rows={n:v['registry'] for role in ('sources','witnesses','forms') for n,v in p[role].items()};return rows,oracle
class Guards(unittest.TestCase):
 def test_full_record_and_explicit_variant_guards(self):
  for n,p in m.profiles()['sources'].items():
   c=p['registry']['csvid'];o=p['oracle'];shape=m.classify(o,c);d=dict(family=m.FAMILY,version=2,params=shape,oracle_text=o['oracle_text'],variants=m.variants(shape));m.spec(d,o)
   for k,v in (('version',True),('family','other'),('variants',[]),('variants',['bogus_0']),('variants',[d['variants'][0]]*2)):
    bad=deepcopy(d);bad[k]=v
    with self.assertRaises(ValueError):m.spec(bad,o)
   bad=deepcopy(o);bad['oracle_text']+='\nChanged'
   with self.assertRaises(ValueError):m.classify(bad,c)
 def test_independent_printed_costs_and_type_rules(self):
  src=m.profiles()['sources']
  self.assertEqual(m.parameters(src['Ghitu Encampment']['oracle'])['fee'],[1,0,0,0,1,0])
  self.assertEqual(m.parameters(src['Needle Spires']['oracle'])['fee'],[2,0,0,0,1,1])
  self.assertEqual(m.parameters(src['Hostile Desert']['oracle'])['fee'],[2,0,0,0,0,0]);self.assertTrue(m.parameters(src['Hostile Desert']['oracle'])['exile_land'])
  self.assertTrue(m.parameters(src['Inkmoth Nexus']['oracle'])['infect']);self.assertTrue(m.parameters(src['Svogthos, the Restless Tomb']['oracle'])['dynamic'])
 def test_real_play_freshness_and_no_synthetic_counters(self):
  rows,oracle=inputs()
  for c,n in ((m.GHITU,'Ghitu Encampment'),(m.NEXUS,'Inkmoth Nexus'),(m.SPIRES,'Needle Spires'),(m.DESERT,'Hostile Desert')):
   b=m.Board(c,n,'fresh',0,rows,oracle);b.run();attack=next(i for i,x in enumerate(b.steps) if x[0]=='attack')
   self.assertTrue(any(x[0]=='play_land' and x[1]=='source' for x in b.steps[:attack]));self.assertFalse(any(x[0]=='advance_turn' for x in b.steps[:attack]))
   self.assertTrue(all(s==0 for *_,s in b.setup));self.assertEqual(next(z for r,_,z,_,_ in b.setup if r=='source'),0)
 def test_keyword_combat_stays_in_paid_animation_turn(self):
  rows,oracle=inputs()
  for c,n,mode in ((m.GHITU,'Ghitu Encampment','first_strike'),(m.NEXUS,'Inkmoth Nexus','flying'),(m.SPIRES,'Needle Spires','combat')):
   b=m.Board(c,n,mode,1,rows,oracle);b.run();act=next(i for i,x in enumerate(b.steps) if x[0]=='activate');attack=next(i for i,x in enumerate(b.steps) if x[0]=='attack')
   self.assertFalse(any(x[0] in ('advance_turn','cleanup') for x in b.steps[act:attack]))
 def test_actual_exile_cost_precedes_resolved_animation(self):
  rows,oracle=inputs();b=m.Board(m.DESERT,'Hostile Desert','offturn',0,rows,oracle);b.run();s=b.steps
  intent=next(i for i,x in enumerate(s) if x[0]=='choose_activation_mode');act=next(i for i,x in enumerate(s) if x[0]=='activate')
  self.assertTrue(any(x[0]=='choose_zone_card' and x[5]==rows['Forest']['csvid'] for x in s[intent:act]));self.assertEqual(s[act+1][0],'require_activation_mode')
  self.assertEqual(b.objects['landcost']['zone'],'exile');self.assertEqual(b.objects['foreign_land']['zone'],'graveyard');self.assertEqual(b.objects['nonland']['zone'],'graveyard')
 def test_dynamic_count_uses_own_grave_creatures_only(self):
  rows,oracle=inputs();b=m.Board(m.SVOGTHOS,'Svogthos, the Restless Tomb','live_count',0,rows,oracle)
  self.assertEqual(b.power(),2);b.run();self.assertEqual(b.power(),3)
  f=m.Board(m.SVOGTHOS,'Svogthos, the Restless Tomb','foreign_only',1,rows,oracle);self.assertEqual(f.power(),0);f.run();self.assertEqual(f.objects['source']['zone'],'graveyard')
 def test_forms_are_native_identity_pins_not_invented_oracle(self):
  p=m.profiles()
  for n,v in p['forms'].items():self.assertEqual(v['oracle'],p['sources'][v['original']]['oracle']);self.assertNotEqual(v['registry']['csvid'],p['sources'][v['original']]['registry']['csvid'])

class ExtensionGuards(unittest.TestCase):
 def test_whole_new_printed_riders(self):
  p=m.profiles()['sources']
  self.assertTrue(m.rider_traits(p['Stalking Stones']['oracle'])['persistent'])
  self.assertTrue(m.rider_traits(p['Wandering Fumarole']['oracle'])['switch'])
  self.assertTrue(m.rider_traits(p['Shambling Vent']['oracle'])['lifelink'])
  self.assertTrue(m.rider_traits(p['Hissing Quagmire']['oracle'])['deathtouch'])
  self.assertTrue(m.rider_traits(p['Lumbering Falls']['oracle'])['hexproof'])
 def test_switch_uses_real_source_created_activation_and_zero_cost(self):
  rows,oracle=inputs()
  for seat in (0,1):
   b=m.Board(m.FUMAROLE,'Wandering Fumarole','switch_twice',seat,rows,oracle);b.run()
   actual=[s for s in b.steps if s[0]=='activate_granted_legacy'];self.assertEqual(len(actual),2)
   self.assertTrue(all(s[1]=='source' and s[7]==m.FUMAROLE and s[5]==1 for s in actual));self.assertFalse(b.swapped)
   self.assertTrue(all(s==0 for *_,s in b.setup))
   for s in m.operations(actual):self.assertEqual(set(s),{'op','ref','index','value'})
 def test_lifelink_ground_block_fixture_has_no_flying_attacker(self):
  rows,oracle=inputs()
  for seat in (0,1):
   b=m.Board(m.VENT,'Shambling Vent','block_lifelink',seat,rows,oracle);b.run()
   n=b.objects['attacker']['name'];self.assertEqual(n,'Wild Mongrel');self.assertNotIn('Flying',oracle[n]['keywords'])
   self.assertEqual((oracle[n]['power'],oracle[n]['toughness']),('2','2'));self.assertEqual(b.life[seat],22)
   self.assertEqual(b.objects['attacker']['zone'],'graveyard')
