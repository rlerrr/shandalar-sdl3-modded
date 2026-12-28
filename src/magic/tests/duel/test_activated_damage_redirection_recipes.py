from copy import deepcopy
import unittest
import activated_damage_redirection_recipes as m

class WholeRedirectionFamilyContracts(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  entries=m.profiles()['sources']|m.profiles()['witnesses'];cls.rows={n:p['registry'] for n,p in entries.items()};cls.oracle={n:p['oracle'] for n,p in entries.items()}
 def render(self,card,variant):
  name=next(n for n,r in self.rows.items() if r['csvid']==card);r=self.oracle[name];shape=m.classify(r,card)
  d=dict(family=m.FAMILY,version=2,params=shape,oracle_text=r['oracle_text'],variants=[variant]);checked=m.spec(d,r)
  return m.expand(name,card,d,checked,[variant],self.rows,self.oracle)[0]
 def test_complete_exact_source_witness_and_declaration_guards(self):
  m.validate_witnesses(self.oracle,self.rows);self.assertEqual(len(m.profiles()['sources']),12)
  for name in self.oracle:
   wrong=deepcopy(self.oracle);wrong[name]['oracle_text']+='x'
   with self.assertRaises(ValueError):m.validate_witnesses(wrong,self.rows)
  rec=self.oracle['Nova Pentacle'];shape=m.classify(rec,735);d=dict(family=m.FAMILY,version=2,params=shape,oracle_text=rec['oracle_text'],variants=['spell_0'])
  for bad in (dict(d,version=2.0),dict(d,params=dict(shape,csvid=735.0)),dict(d,variants=['spell_0']*2)):
   with self.assertRaises(ValueError):m.spec(bad,rec)
 def test_real_casts_both_seats_no_damage_or_counter_injection(self):
  for name,p in m.profiles()['sources'].items():
   for variant in m.variants(m.classify(p['oracle'],p['registry']['csvid'])):
    c=self.render(p['registry']['csvid'],variant)
    self.assertEqual(sum(a['op']=='set_mana' for a in c['steps'][:30]),12)
    self.assertEqual(sum(a['op']=='cast' and a.get('ref')=='source' for a in c['steps']),1)
    self.assertFalse(any(a['op'] in ('set_life','set_counter','make_damage') for a in c['steps']))
 def test_sacrifice_discard_and_real_opponent_chooser_protocols(self):
  for seat in (0,1):
   for card in (m.DESPAIR,m.MARTYR):
    s=self.render(card,'player_'+str(seat))['steps'];plan=next(i for i,a in enumerate(s) if a['op']=='choose_priority')
    damage=next(i for i,a in enumerate(s) if a['op']=='choose_damage_player')
    costs=[i for i,a in enumerate(s) if a['op']=='choose_target' and a.get('ref')=='cost']
    self.assertEqual(bool(costs),seat==0)
    if costs:self.assertLess(plan,costs[0]);self.assertLess(costs[0],damage)
   nova=self.render(m.NOVA,'spell_'+str(seat))['steps']
   self.assertTrue(any(a['op']=='choose_target' and a.get('ref')=='recipient' and a['player']==1-seat for a in nova))
   alchemist=self.render(m.ALCHEMIST,'spell_'+str(seat))['steps'];self.assertEqual(any(a['op']=='choose_zone_card' for a in alchemist),seat==0)
 def test_rhystic_actual_human_cancellation_and_explicit_engine_omission(self):
  self.assertNotIn('decline_pay_0',m.variants(dict(csvid=m.RHYSTIC)))
  c=self.render(m.RHYSTIC,'decline_pay_1')
  self.assertTrue(any(o['name']=='Wastes' and o['player']==0 and o['zone']=='battlefield' for o in c['setup']))
  self.assertTrue(any(a['op']=='choose_cancel_mana' and a['player']==0 for a in c['steps']))
  self.assertTrue(any('Engine UI omission' in g for g in c['_recipe']['untested_components']))
 def test_shaman_both_printed_modes_and_partial_one_damage(self):
  for seat in (0,1):
   passed=self.render(m.SHAMAN,'pass_one_'+str(seat));taken=self.render(m.SHAMAN,'take_opponent_'+str(seat))
   self.assertTrue(any(a['op']=='choose_target' and a.get('ref')=='recipient' for a in passed['steps']))
   plan=next(i for i,a in enumerate(taken['steps']) if a['op']=='choose_priority')
   self.assertFalse(any(a['op']=='choose_target' and a.get('ref')=='recipient' for a in taken['steps'][plan:]))
   self.assertTrue(any(a['op']=='choose_damage_target' and a.get('ref')=='recipient' for a in taken['steps']))
 def test_prearmed_abilities_resolve_before_damage(self):
  for seat in (0,1):
   for card in (m.AEGIS,m.BEACON,m.JADE,m.STORY,m.ALCHEMIST,m.DESPAIR,m.MARTYR,m.REGALIA,m.RHYSTIC,m.SHAMAN):
    steps=self.render(card,'preemptive_'+str(seat))['steps']
    arm=next(i for i,a in enumerate(steps) if a['op']=='activate' and a['ref']=='source')
    hit=next(i for i,a in enumerate(steps) if a['op'] in ('activate','cast') and a['ref'] in ('hit','pinger'))
    self.assertTrue(any(a['op']=='resolve' for a in steps[arm:hit]))
    self.assertFalse(any(a['op'] in ('choose_damage_target','choose_damage_player') for a in steps))
 def test_shield_dancer_real_preparation_scope_noncombat_and_expiry(self):
  for seat in (0,1):
   c=self.render(m.DANCER,'noncombat_'+str(seat));s=c['steps'];ability=next(i for i,a in enumerate(s) if a['op']=='activate' and a.get('ref')=='source');hit=next(i for i,a in enumerate(s) if a['op']=='cast' and a.get('ref')=='noncombat')
   self.assertLess(ability,hit);self.assertTrue(any(o['name']=="Soul's Fire" for o in c['setup']))
   e=self.render(m.DANCER,'expiry_'+str(seat))['steps']
   self.assertEqual(sum(a['op']=='combat_damage' for a in e),2);self.assertEqual(sum(a['op']=='advance_turn' for a in e),3)
   self.assertEqual(sum(a['op']=='activate' and a.get('ref')=='source' for a in e),1)
   self.assertFalse(any(a['op']=='choose_damage_target' for a in e))

 def test_nova_declines_only_the_earlier_real_response(self):
  for seat in (0,1):
   for mode in ('spell','opponent_creature','repeat','replay','combat'):
    s=self.render(735,mode+'_'+str(seat))['steps']
    passes=[i for i,a in enumerate(s) if a['op']=='choose_priority' and a.get('value')==-2]
    wanted=(2 if mode=='replay' else 1) if seat==0 and mode!='combat' else 0
    self.assertEqual(len(passes),wanted)
    for i in passes:self.assertEqual(s[i+1]['op'],'choose_priority');self.assertEqual(s[i+1]['ref'],'source')
    self.assertEqual(sum(a['op'] in ('choose_damage_player','choose_damage_target') for a in s),2 if mode=='replay' else 1)

if __name__=='__main__':unittest.main()
