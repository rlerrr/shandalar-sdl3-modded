"""Ordinary discovery; pinned data and independent whole-effect invariants."""
from pathlib import Path
import sys,json,copy,unittest
sys.dont_write_bytecode=True
ROOT=next(p for p in Path(__file__).resolve().parents if(p/'src/magic/tests/duel/generate_cases.py').is_file())
LIVE=ROOT/'src/magic/tests/duel'
if str(LIVE) not in sys.path:sys.path.append(str(LIVE))
import immediate_targeted_blink_spells_recipes as m
class BlinkContracts(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'};cls.o=json.loads((m.PROFILE.parent/'oracle.json').read_bytes())['cards']
 def case(self,cid,v):
  n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==cid);p=m.classify(self.o[n],cid);d=dict(family=m.FAMILY,version=2,params=p,oracle_text=self.o[n]['oracle_text']);m.spec(d,self.o[n]);return m.expand(n,cid,d,p,[v],self.rows,self.o)[0]
 def has(self,c,op,**v):return dict(op=op,**v) in c['steps']
 def last(self,c,op,**v):
  found=[s for s in c['steps'] if s['op']==op and all(s.get(k)==x for k,x in v.items())];self.assertTrue(found,(op,v));return found[-1]['value']
 def zone(self,c,n,p,z,num):self.assertEqual(num,self.last(c,'assert_zone_multiplicity',player=p,zone=z,index=self.rows[n]['csvid']))
 def test_exact_record_registry_and_declaration_fail_closed(self):
  m.validate_witnesses(self.o,self.rows)
  for n in m.profiles()['sources']:
   o=copy.deepcopy(self.o[n]);o['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(o)
  rows=copy.deepcopy(self.rows);rows['Ghostly Flicker']['handler']='card_dummy'
  with self.assertRaises(ValueError):m.validate_witnesses(self.o,rows)
  p=m.classify(self.o['Cloudshift']);d=dict(family=m.FAMILY,version=2,params=dict(p,return_control='owner'),oracle_text=self.o['Cloudshift']['oracle_text'])
  with self.assertRaises(ValueError):m.spec(d,self.o['Cloudshift'])
 def test_target_count_and_destination_requirements_are_distinct(self):
  expected={12330:(1,1,'caster',0),4130:(1,1,'owner',0),12378:(2,2,'caster',0),16726:(0,2,'owner',1),16076:(0,2,'owner',0),16267:(1,1,'owner',1)}
  for n,pin in m.profiles()['sources'].items():
   p=m.classify(self.o[n]);self.assertEqual(expected[pin['registry']['csvid']],tuple(p[k] for k in ('minimum','maximum','return_control','draw')))
 def test_actual_paid_casts_and_new_object_rebinding(self):
  for cid in m.KINDS:
   c=self.case(cid,'effect_0');cast=next(i for i,s in enumerate(c['steps']) if s==dict(op='cast',ref='source',value=1));bind=next(i for i,s in enumerate(c['steps']) if s['op']=='bind_permanent' and s['ref']=='first');self.assertGreater(bind,cast);self.zone(c,next(n for n,pin in m.profiles()['sources'].items() if pin['registry']['csvid']==cid),0,'graveyard',1)
 def test_borrowed_return_controller_is_not_original_owner(self):
  for cid in m.KINDS:
   for seat in (0,1):
    c=self.case(cid,'borrowed_'+str(seat));who=seat if cid in (12330,12378) else 1-seat;self.assertTrue(self.has(c,'bind_permanent',ref='first',player=who,value=self.rows['Grizzly Bears']['csvid'],index=-1));self.zone(c,'Grizzly Bears',who,'battlefield',1)
   c=self.case(cid,'borrowed_death_1');self.assertTrue(self.has(c,'destroy',ref='first'));self.zone(c,'Grizzly Bears',0,'graveyard',1)
 def test_countered_single_illegal_and_partial_multitarget(self):
  for cid in m.KINDS:
   for mode in ('countered','removed'):
    c=self.case(cid,mode+'_0');self.assertTrue(self.has(c,'cast_response',ref='response',value=1));self.assertFalse(any(s['op']=='bind_permanent' for s in c['steps']) if mode=='countered' or cid in (12330,4130,16267) else False)
   c=self.case(cid,'countered_0');self.assertEqual(3,self.last(c,'assert_zone',player=0,zone='library'))
  c=self.case(16726,'removed_0');self.assertEqual(2,self.last(c,'assert_zone',player=0,zone='library'));self.zone(c,'Grizzly Bears',0,'hand',1)
 def test_actual_counter_damage_and_growth_are_reset(self):
  for cid in m.KINDS:
   c=self.case(cid,'reset_0')
   for ref in ('counter_spell','damage_spell','pump_spell'):self.assertTrue(self.has(c,'cast',ref=ref,value=1))
   for prop,value in [('power',2),('toughness',2),('plus1_counters',0),('damage',0),('tapped',0)]:self.assertEqual(value,self.last(c,'assert_card',ref='first',property=prop))
   self.assertTrue(self.has(c,'assert_card',ref='first',property='power',value=6));self.assertTrue(self.has(c,'assert_card',ref='first',property='damage',value=2))
 def test_real_aged_creature_returns_fresh_and_cannot_attack(self):
  for cid in m.KINDS:
   c=self.case(cid,'fresh_0');self.assertEqual(2,sum(s['op']=='advance_scheduled_turn' for s in c['steps']));self.assertTrue(self.has(c,'assert_card',ref='first',property='sick',value=0));self.assertTrue(self.has(c,'attack',ref='first',value=0));self.assertTrue(self.has(c,'combat_damage'))
 def test_optional_zero_one_targets_draw_exact_actual_card(self):
  for v in ('zero_0','zero_1','one_0','one_card_0'):
   c=self.case(16726,v);seat=int(v[-1]);self.zone(c,'Plains',seat,'hand',1);self.assertTrue(self.has(c,'cast',ref='source',value=1))
   if v=='one_0':self.assertTrue(self.has(c,'choose_cancel_target',player=seat))
   if v.startswith('zero_'):self.assertFalse(any(s['op']=='choose_cancel_target' for s in c['steps']))
  c=self.case(16726,'one_card_0');self.assertEqual(0,self.last(c,'assert_zone',player=0,zone='library'))
 def test_partial_validity_resolves_but_all_illegal_does_not_draw(self):
  for cid,seat in ((12378,0),(16726,1)):
   c=self.case(cid,'partial_'+str(seat));self.zone(c,'Grizzly Bears',seat,'hand',1);self.assertTrue(any(s['op']=='bind_permanent' and s['ref']=='second' for s in c['steps']))
  c=self.case(16726,'all_illegal_0');self.assertTrue(self.has(c,'cast_response',ref='response',value=1));self.zone(c,'Grizzly Bears',0,'hand',1);self.zone(c,'Hill Giant',0,'hand',1);self.assertEqual(3,self.last(c,'assert_zone',player=0,zone='library'))
 def test_simultaneous_human_entry_not_order_dependent(self):
  for cid in (12378,16726):
   for v in ('simultaneous_0','simultaneous_1', 'reverse_0' if cid==12378 else 'reverse_1'):
    c=self.case(cid,v);first=next(i for i,s in enumerate(c['setup']) if s['ref']=='first');champ=next(i for i,s in enumerate(c['setup']) if s['ref']=='second');self.assertLess(first,champ);self.assertEqual('Elite Vanguard',c['setup'][first]['name']);self.assertEqual('Champion of the Parish',c['setup'][champ]['name']);self.assertEqual(1,self.last(c,'assert_card',ref='second',property='plus1_counters'));self.assertEqual(2,self.last(c,'assert_card',ref='second',property='power'))
 def test_real_tokens_are_legal_except_nontoken_flicker(self):
  for cid,seat in ((12330,0),(12378,1),(16726,0)):
   c=self.case(cid,'tokens_'+str(seat));self.assertTrue(self.has(c,'cast',ref='tokens_spell',value=1));self.zone(c,'Soldier',seat,'battlefield',1);self.zone(c,'Soldier',seat,'graveyard',0);self.zone(c,'Soldier',seat,'exile',0)
  c=self.case(4130,'token_only_0');self.assertTrue(self.has(c,'require_can_cast',ref='source',value=0));self.assertTrue(self.has(c,'cast',ref='source',value=0));self.zone(c,'Soldier',0,'battlefield',2)
 def test_actual_aura_equipment_lifecycle_and_selected_aura_entry(self):
  for cid,seat in ((12330,0),(4130,1)):
   c=self.case(cid,'attachments_'+str(seat));self.assertTrue(self.has(c,'cast',ref='aura',value=1));self.assertTrue(self.has(c,'activate',ref='equipment',value=1));self.zone(c,'Holy Strength',seat,'graveyard',1);self.zone(c,'Bonesplitter',seat,'battlefield',1);self.assertEqual(2,self.last(c,'assert_card',ref='first',property='power'))
  c=self.case(4130,'aura_target_0');self.assertTrue(self.has(c,'bind_permanent',ref='aura',player=0,value=self.rows['Holy Strength']['csvid'],index=-1));self.assertEqual(3,self.last(c,'assert_card',ref='first',property='power'));self.assertEqual(4,self.last(c,'assert_card',ref='first',property='toughness'))
 def test_type_and_control_boundaries_have_legal_witnesses(self):
  c=self.case(12378,'mixed_0');self.assertTrue(self.has(c,'choose_target',player=0,ref='second'));self.assertEqual('Forest',next(s['name'] for s in c['setup'] if s['ref']=='second'));self.assertTrue(self.has(c,'assert_card',ref='second',property='tapped',value=0));self.assertTrue(self.has(c,'activate',ref='second',value=1));self.assertEqual(1,self.last(c,'assert_mana',player=0,color=3))
  c=self.case(4130,'opponent_0');self.assertTrue(self.has(c,'choose_target',player=0,ref='first'));self.assertTrue(self.has(c,'bind_permanent',ref='first',player=1,value=self.rows['Grizzly Bears']['csvid'],index=-1))
  for cid in (12330,12378):self.assertTrue(self.has(self.case(cid,'foe_only_0'),'cast',ref='source',value=0))
 def test_offturn_instants_and_explicit_sorcery_timing_hold(self):
  for cid in (12330,12378,16726,16076,16267):
   c=self.case(cid,'offturn_1');self.assertTrue(self.has(c,'turn',player=0,value=0));self.assertTrue(self.has(c,'cast',ref='source',value=1))
  with self.assertRaises(ValueError):self.case(4130,'offturn_1')
 def test_followers_have_independent_printed_costs_and_draw(self):
  for cid,n,due,draw in ((16076,'Displace',[2,0,1,0,0,0],False),(16267,'Acrobatic Maneuver',[2,0,0,0,0,1],True)):
   self.assertEqual('{2}{U}' if cid==16076 else '{2}{W}',self.o[n]['mana_cost']);c=self.case(cid,'effect_0');cast=next(i for i,s in enumerate(c['steps']) if s==dict(op='cast',ref='source',value=1));fund=c['steps'][cast-10:cast]
   for color,amount in enumerate(due):self.assertTrue(any(s==dict(op='set_mana',player=0,color=color,value=amount) for s in fund))
   self.assertEqual(2 if draw else 3,self.last(c,'assert_zone',player=0,zone='library'))
   self.assertTrue(self.has(c,'bind_permanent',ref='first',player=0,value=self.rows['Grizzly Bears']['csvid'],index=-1))
 def test_followers_zero_target_and_invalid_draw_are_distinct(self):
  for seat in (0,1):
   c=self.case(16076,'zero_'+str(seat));self.assertTrue(self.has(c,'cast',ref='source',value=1));self.assertFalse(any(s['op']=='choose_cancel_target' for s in c['steps']));self.assertEqual(3,self.last(c,'assert_zone',player=seat,zone='library'))
  c=self.case(16267,'removed_0');self.assertEqual(3,self.last(c,'assert_zone',player=0,zone='library'));self.zone(c,'Grizzly Bears',0,'hand',1)
  c=self.case(16267,'one_card_0');self.assertEqual(0,self.last(c,'assert_zone',player=0,zone='library'));self.zone(c,'Plains',0,'hand',1)
  c=self.case(16076,'simultaneous_0');self.assertEqual(1,self.last(c,'assert_card',ref='second',property='plus1_counters'));self.assertEqual(2,self.last(c,'assert_card',ref='second',property='power'))
 def test_replay_covers_real_resolution_no_counter_or_history_setter(self):
  forbidden={'set_counter','set_card_state','reset_death_history','set_storm_count'}
  for cid in m.KINDS:
   c=self.case(cid,'replay_0');self.assertEqual('assert_recorded_state',c['steps'][-1]['op']);self.assertFalse(any(s['op'] in forbidden for s in c['steps']))
if __name__=='__main__':unittest.main()
