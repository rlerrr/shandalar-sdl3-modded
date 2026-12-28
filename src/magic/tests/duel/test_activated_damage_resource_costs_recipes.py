from copy import deepcopy
import unittest
import activated_damage_resource_costs_recipes as m

class ResourceDamageFamilyContracts(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  entries=m.profiles()['sources']|m.profiles()['witnesses'];cls.rows={n:p['registry'] for n,p in entries.items()};cls.oracle={n:p['oracle'] for n,p in entries.items()}
 def render(self,card,variant):
  name=next(n for n,r in self.rows.items() if r['csvid']==card);rec=self.oracle[name];shape=m.classify(rec,card)
  d=dict(family=m.FAMILY,version=2,params=shape,oracle_text=rec['oracle_text'],variants=[variant]);checked=m.spec(d,rec)
  return m.expand(name,card,d,checked,[variant],self.rows,self.oracle)[0]
 def test_whole_oracle_typed_declaration(self):
  m.validate_witnesses(self.oracle,self.rows)
  rec=self.oracle['Molten Vortex'];shape=m.classify(rec,15183)
  d=dict(family=m.FAMILY,version=2,params=shape,oracle_text=rec['oracle_text'],variants=['land_0'])
  for bad in (dict(d,version=2.0),dict(d,params=dict(shape,csvid=15183.0)),dict(d,variants=['land_0','land_0'])):
   with self.assertRaises(ValueError):m.spec(bad,rec)
  altered=deepcopy(self.oracle);altered['Flamewright']['oracle_text']+='x'
  with self.assertRaises(ValueError):m.validate_witnesses(altered,self.rows)
 def test_all_primaries_have_real_cast_and_no_fake_counters(self):
  self.assertEqual(len(m.profiles()['sources']),36)
  for name,pin in m.profiles()['sources'].items():
   for v in m.variants(m.classify(pin['oracle'],pin['registry']['csvid'])):
    c=self.render(pin['registry']['csvid'],v)
    self.assertFalse(any(a['op'] in ('set_counter','set_life') for a in c['steps']))
    self.assertTrue(any(a['op']=='cast' and a.get('ref')=='source' for a in c['steps']))
    self.assertEqual(sum(a['op']=='set_mana' for a in c['steps'][:30]),12)
    self.assertEqual(c['_recipe']['untested_components'],m.GAPS[str(pin['registry']['csvid'])])
 def test_random_identity_uses_exact_hand_resource(self):
  for card,variant in ((5044,'player_0'),(3527,'player_1'),(2123,'player_0'),(8299,'multi_1')):
   c=self.render(card,variant)
   self.assertFalse(any(a['op']=='choose_zone_card' for a in c['steps']))
   hand=[x for x in c['setup'] if x['zone']=='hand' and x['ref'].startswith('discard')]
   self.assertEqual(len(hand),2 if card==5044 else 1)
   self.assertEqual(len({x['name'] for x in hand}),1)
 def test_exile_costs_and_foe_negatives(self):
  for card,n in ((6612,10),(2382,2)):
   for seat in (0,1):
    c=self.render(card,'foe_only_'+str(seat))
    self.assertTrue(any(a['op']=='can_activate' and a['value']==0 for a in c['steps']))
    self.assertFalse(any(a['op']=='activate' for a in c['steps']))
    c=self.render(card,('player_' if card==6612 else 'sweep_')+str(seat));s=c['steps']
    act=next(i for i,a in enumerate(s) if a['op']=='activate');resolve=next(i for i,a in enumerate(s[act:],act) if a['op']=='resolve')
    self.assertTrue(any(a['op']=='assert_zone' and a['zone']=='exile' and a['value']==n for a in s[act:resolve]))
 def test_specialty_and_multi_mode_riders(self):
  self.assertIn('inferno_0',m.variants(dict(csvid=8585)))
  self.assertIn('prevent_regen_1',m.variants(dict(csvid=8585)))
  self.assertIn('mana_foe_0',m.variants(dict(csvid=9710)))
  for card,variant in ((7017,'entry_foe_0'),(10256,'foe_death_1'),(14035,'token_sac_0'),(6973,'two_0'),(2307,'return_0'),(8232,'multi_0')):
   self.assertTrue(self.render(card,variant)['steps'])
  for seat in (0,1):
   station=self.render(7017,'entry_own_'+str(seat))['steps'];act=next(i for i,a in enumerate(station) if a['op']=='activate')
   if seat==0:self.assertEqual([a.get('ref') for a in station[:act] if a['op']=='choose_target'][-1:],["cost"])
   mana=self.render(9710,'mana_foe_'+str(seat))['steps'];act=next(i for i,a in enumerate(mana) if a['op']=='activate')
   self.assertTrue(any(a['op']=='assert_stack' and a['value']==0 for a in mana[act:]))
   self.assertTrue(any(a['op']=='assert_mana' and a['player']==1-seat and a['color']==3 and a['value']==3 for a in mana[act:]))
   horror=self.render(2307,'wrong_above_'+str(seat))['setup']
   self.assertEqual(next(a['name'] for a in horror if a['ref']=='above'),'Millstone')
 def test_no_forced_ai_sacrifice_identity(self):
  for card,variant in ((9281,'self_1'),(10988,'self_1'),(8122,'player_1'),(8232,'self_1')):
   c=self.render(card,variant)
   # Selected targets may be scripted, discretionary cost identities are absent.
   self.assertFalse(any(a['op']=='choose_target' and a.get('ref') in ('cost','source') for a in c['steps']))

 def test_native_fixture_revision_guards(self):
  for seat in (0,1):
   c=self.render(10988,'short_'+str(seat))
   self.assertFalse(any(x['name']=='Forest' and x['zone']=='battlefield' and x['player']==seat for x in c['setup']))
   for variant in ('artifact','countered'):
    s=self.render(17462,variant+'_'+str(seat))['steps'];guard=next(i for i,a in enumerate(s) if a['op']=='require_can_cast')
    actual=next(i for i,a in enumerate(s) if a['op']=='cast' and a['ref']=='source');self.assertLess(guard,actual)
    self.assertEqual(s[guard]['value'],1)
   s=self.render(9710,'mana_owner_'+str(seat))['steps'];cast=next(i for i,a in enumerate(s) if a['op']=='cast')
   self.assertTrue(any(a['op']=='set_mana' and a['color']==3 and a['value']==1 for a in s[:cast]))
   self.assertFalse(any(a['op']=='set_mana' and a['color']==4 and a['value']==1 for a in s[:cast]))
  for seat in (0,1):
   s=self.render(8585,'prevent_regen_'+str(seat))['steps']
   self.assertEqual([a['value'] for a in s if a['op']=='assert_unused_choices'][-1],1)
   self.assertEqual([a['value'] for a in s if a['op']=='assert_mana' and a['player']==1-seat and a['color']==1][-1],1)

 def test_opponent_mana_transport_gap_is_bounded(self):
  for seat in (0,1):
   for mode in ('mana_owner','mana_foe'):
    s=self.render(9710,mode+'_'+str(seat))['steps'];act=next(i for i,a in enumerate(s) if a['op']=='activate')
    stack=next(i for i,a in enumerate(s[act:],act) if a['op']=='assert_stack')
    self.assertEqual(sum(a['op']=='resolve' for a in s[act:stack]),int(mode=='mana_foe'))
    self.assertEqual(s[stack]['value'],0)
    recipient=1-seat if mode=='mana_foe' else seat
    self.assertTrue(any(a['op']=='assert_mana' and a['player']==recipient and a['color']==3 and a['value']==3 for a in s[stack:]))

if __name__=='__main__':unittest.main()

