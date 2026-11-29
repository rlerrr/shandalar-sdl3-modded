import copy,unittest
import activated_pump_suspended_resource_recipes as m

class SuspendedResourceContracts(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  p=m.profiles();cls.oracle={n:r['oracle'] for n,r in (p['sources']|p['witnesses']).items()};cls.rows={n:r['registry'] for n,r in (p['sources']|p['witnesses']).items()}
 def declaration(self):
  r=self.oracle['Rift Elemental'];shape=m.classify(r,9002)
  return dict(family=m.FAMILY,version=2,params=shape,oracle_text=r['oracle_text'],variants=m.variants(shape))
 def test_complete_typed_contract(self):
  d=self.declaration();self.assertEqual(m.spec(d,self.oracle['Rift Elemental'])['csvid'],9002)
  for key,val in [('version',2.0),('family','activated_pump_discard_counter_costs')]:
   bad=copy.deepcopy(d);bad[key]=val
   with self.assertRaises(ValueError):m.spec(bad,self.oracle['Rift Elemental'])
  bad=copy.deepcopy(d);bad['params']['csvid']=9002.0
  with self.assertRaises(ValueError):m.spec(bad,self.oracle['Rift Elemental'])
 def test_full_oracle_and_witness_guards(self):
  m.validate_witnesses(self.oracle,self.rows)
  for name in self.oracle:
   changed=copy.deepcopy(self.oracle);changed[name]['oracle_text']+=' changed'
   with self.assertRaises(ValueError):m.validate_witnesses(changed,self.rows)
 def test_every_case_uses_actual_suspend_and_one_binding(self):
  shape=m.spec(self.declaration(),self.oracle['Rift Elemental'])
  cases=m.expand('Rift Elemental',9002,self.declaration(),shape,self.declaration()['variants'],self.rows,self.oracle)
  self.assertEqual(len(cases),12)
  for c in cases:
   s=c['steps'];bind=[(i,a) for i,a in enumerate(s) if a['op']=='bind_internal_effect']
   self.assertEqual(len(bind),1)
   self.assertEqual(set(bind[0][1]),{'op','ref','player','value'})
   suspended=next(i for i,a in enumerate(s) if a['op']=='cast' and a['ref']=='suspended')
   self.assertLess(suspended,bind[0][0]);self.assertEqual(bind[0][1]['value'],903)
   self.assertEqual(c['_recipe']['untested_components'],m.GAPS)

if __name__=='__main__':unittest.main()
