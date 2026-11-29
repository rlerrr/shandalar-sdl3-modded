"""Installed guards use only source-local pins and ordinary discovery."""
from pathlib import Path
import sys,json,copy,unittest
sys.dont_write_bytecode=True
R=next(p for p in Path(__file__).resolve().parents if(p/'src/magic/tests/duel/generate_cases.py').is_file());D=R/'src/magic/tests/duel'
if str(D) not in sys.path:sys.path.append(str(D))
import graveyard_permanent_return_spells_recipes as m
class ReanimationControls(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'};cls.o=json.loads((m.PROFILE.parent/'oracle.json').read_bytes())['cards']
 def case(self,cid):
  n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==cid);p=m.classify(self.o[n],cid);d=dict(family=m.FAMILY,version=2,params=p,oracle_text=self.o[n]['oracle_text']);return m.expand(n,cid,d,p,[m.CONTROLS[cid]],self.rows,self.o)[0]
 def variant(self,cid,v):
  n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==cid);p=m.classify(self.o[n],cid);d=dict(family=m.FAMILY,version=2,params=p,oracle_text=self.o[n]['oracle_text']);return m.expand(n,cid,d,p,[v],self.rows,self.o)[0]
 def last(self,c,op,**kw):return [s['value'] for s in c['steps'] if s['op']==op and all(s.get(k)==v for k,v in kw.items())][-1]
 def zone(self,c,n,p,z,v):self.assertEqual(v,self.last(c,'assert_zone_multiplicity',player=p,zone=z,index=self.rows[n]['csvid']))
 def test_complete_normal_record_and_primary_pins_fail_closed(self):
  m.validate_witnesses(self.o,self.rows)
  for n in m.profiles()['sources']:
   x=copy.deepcopy(self.o[n]);x['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(x)
  rows=copy.deepcopy(self.rows);rows['Victimize']['handler']='card_dummy'
  with self.assertRaises(ValueError):m.validate_witnesses(self.o,rows)
 def test_actual_main_and_exact_control_costs(self):
  costs={3949:(0,[2,1,0,0,0,0]),12983:(0,[2,3,0,0,0,0]),9849:(0,[3,3,0,0,0,0]),15809:(0,[4,2,0,0,0,0]),15373:(0,[3,1,0,0,0,1]),13645:(1,[4,1,0,0,0,0]),18483:(0,[5,1,0,0,0,1]),3762:(0,[1,1,0,0,0,0])}
  for cid,(p,cost) in costs.items():
   c=self.case(cid);steps=c['steps'];cast=steps.index(dict(op='cast',ref='source',value=1));self.assertIn(dict(op='turn',player=p,value=0),steps[:cast])
   for color,amount in enumerate(cost):self.assertIn(dict(op='set_mana',player=p,color=color,value=amount),steps[14:cast]);self.assertEqual(0,self.last(c,'assert_mana',player=p,color=color))
 def test_victimize_effect_sacrifice_and_tapped_returns(self):
  c=self.case(3949);steps=c['steps'];announce=steps.index(dict(op='announce_spell',ref='source'));sac=steps.index(dict(op='choose_target',player=0,ref='fodder'));self.assertLess(announce,sac);self.assertEqual(1,self.last(c,'assert_card',ref='first',property='tapped'));self.zone(c,'Grizzly Bears',0,'graveyard',1)
 def test_X_and_hybrid_do_not_invent_payment_prompts(self):
  c=self.case(12983);self.assertIn(dict(op='choose_x',player=0,value=2),c['steps']);self.zone(c,'Grizzly Bears',0,'battlefield',1);self.zone(c,'Runeclaw Bear',0,'battlefield',1);self.zone(c,'Hill Giant',0,'graveyard',1)
  c=self.case(9849);self.assertFalse(any(s['op'] in ('choose_dialog','choose_payment') for s in c['steps']))
 def test_real_minus_counters_both_owners(self):
  c=self.case(9849)
  for ref,power,toughness in (('first',1,1),('second',1,4),('foe_return',1,1)):
   self.assertEqual(1,self.last(c,'assert_card',ref=ref,property='minus1_counters'));self.assertEqual(power,self.last(c,'assert_card',ref=ref,property='power'));self.assertEqual(toughness,self.last(c,'assert_card',ref=ref,property='toughness'))
 def test_ever_adds_black_Zombie_and_keeps_original_types_bottom(self):
  c=self.case(15809)
  for ref,color,subtype in (('first',10,'subtype_Bear'),('second',6,'subtype_Drake')):
   n=next(s['name'] for s in c['setup'] if s['ref']==ref);self.assertEqual(color,self.last(c,'assert_card',ref=ref,property='color'));self.assertEqual(1,self.last(c,'assert_matching_permanents',player=0,index=self.rows[n]['csvid'],property='subtype_Zombie'));self.assertEqual(1,self.last(c,'assert_matching_permanents',player=0,index=self.rows[n]['csvid'],property=subtype))
  self.assertIn(dict(op='assert_zone_card',player=0,zone='library',index=3,value=15809),c['steps'])
 def test_Ally_creature_budget_exact8_Kindred_negative(self):
  c=self.case(15373);refs=('first','second','third');names=[s['name'] for s in c['setup'] if s['ref'] in refs];self.assertEqual(8,sum(self.o[n]['cmc'] for n in names));self.zone(c,'Nameless Inversion',0,'graveyard',1);self.zone(c,'Wind Drake',0,'graveyard',1)
  for ref in refs:
   n=next(s['name'] for s in c['setup'] if s['ref']==ref);self.assertEqual(1,self.last(c,'assert_matching_permanents',player=0,index=self.rows[n]['csvid'],property='subtype_Ally'))
 def test_Tempt_human_decline_has_legal_optional_fallback_no_AI_claim(self):
  c=self.case(13645);self.assertIn(dict(op='choose_optional_zone',player=0,value=self.rows['Runeclaw Bear']['csvid']),c['steps']);self.assertIn(dict(op='assert_forced_zone_choices',value=0),c['steps']);self.zone(c,'Runeclaw Bear',0,'graveyard',1);self.zone(c,'Armored Cancrix',1,'graveyard',1);self.zone(c,'Wind Drake',1,'battlefield',1)
 def test_legend_permission_and_return_every_permanent_type_not_legend_sorcery(self):
  c=self.case(18483);self.assertIn('Legendary',self.o[next(s['name'] for s in c['setup'] if s['ref']=='resident')]['type_line'])
  for n in ('Jedit Ojanen','Pendelhaven','Mox Opal','Jace Beleren'):self.zone(c,n,0,'battlefield',1)
  self.zone(c,"Urza's Ruinous Blast",0,'graveyard',1);self.assertIn(dict(op='assert_counter',ref='walker',counter_kind='loyalty',value=3),c['steps'])
 def test_Exhume_each_owner_non_targeted_resolution(self):
  c=self.case(3762);announce=c['steps'].index(dict(op='announce_spell',ref='source'));choices=[i for i,s in enumerate(c['steps']) if s['op']=='choose_zone_card'];self.assertTrue(all(i>announce for i in choices));self.zone(c,'Wind Drake',0,'battlefield',1);self.zone(c,'Runeclaw Bear',1,'battlefield',1)
 def test_fresh_bind_precedes_every_grave_ref_property_and_no_forgery(self):
  forbidden={'set_counter','set_card_state','create_legacy','set_phase','reset_death_history'}
  for cid in m.KINDS:
   c=self.case(cid);graves={s['ref'] for s in c['setup'] if s['zone']=='graveyard'};bound=set()
   for s in c['steps']:
    self.assertNotIn(s['op'],forbidden)
    if s['op']=='bind_permanent':bound.add(s['ref'])
    if s['op'] in ('assert_card','assert_counter','require_card') and s.get('ref') in graves:self.assertIn(s['ref'],bound)
 def test_countered_or_all_grave_targets_illegal_has_no_effect_sacrifice(self):
  c=self.variant(3949,'countered_0');self.assertIn(dict(op='cast_response',ref='response',value=1),c['steps']);self.assertNotIn(dict(op='choose_target',player=0,ref='fodder'),c['steps']);self.zone(c,'Grizzly Bears',0,'battlefield',1)
  c=self.variant(15809,'grave_removed_0');self.assertIn(dict(op='activate_response',ref='crypt',value=1),c['steps']);self.zone(c,'Ever After',0,'graveyard',1);self.assertFalse(any(s['op']=='bind_permanent' for s in c['steps']))
 def test_actual_counter_damage_boost_then_death_resets_new_object(self):
  c=self.variant(15809,'reset_0');ops=c['steps']
  for ref in ('first','counter_spell','pump_spell','damage_spell','death_spell'):self.assertIn(dict(op='cast',ref=ref,value=1),ops)
  self.assertEqual([1,0],[s['value'] for s in ops if s['op']=='assert_card' and s.get('ref')=='first' and s.get('property')=='plus1_counters']);self.assertEqual(0,self.last(c,'assert_card',ref='first',property='damage'));self.assertEqual(2,self.last(c,'assert_card',ref='first',property='power'))
 def test_real_age_untap_then_actual_combat_not_synthetic_aging(self):
  c=self.variant(3949,'lifecycle_0');ops=c['steps'];self.assertEqual(2,sum(s['op']=='advance_scheduled_turn' for s in ops));self.assertEqual(2,sum(s['op']=='untap_step' for s in ops));self.assertEqual([1,0,0],[s['value'] for s in ops if s['op']=='assert_card' and s.get('ref')=='first' and s.get('property')=='sick']);self.assertIn(dict(op='attack',ref='first',value=1),ops);self.assertEqual(18,self.last(c,'assert_life',player=1))
 def test_X_samples_white_hybrid_and_exact_type_scope(self):
  for v,x in (('x_zero_0',0),('x_three_0',3)):
   c=self.variant(12983,v);self.assertIn(dict(op='choose_x',player=0,value=x),c['steps'])
  c=self.variant(12983,'white_0');self.assertIn(dict(op='set_mana',player=0,color=5,value=3),c['steps']);self.assertIn(dict(op='set_mana',player=0,color=0,value=2),c['steps']);self.zone(c,'Nameless Inversion',0,'graveyard',1)
 def test_SBA_entry_and_simultaneous_group_have_real_printed_observers(self):
  c=self.variant(9849,'sba_0');self.assertEqual([21,25],[s['value'] for s in c['steps'] if s['op']=='assert_life' and s['player']==0]);self.zone(c,'Savannah Lions',0,'graveyard',1);self.assertFalse(any(s['op']=='bind_permanent' and s['ref']=='sba' for s in c['steps']))
  c=self.variant(15809,'simultaneous_0');self.assertEqual(1,self.last(c,'assert_card',ref='first',property='plus1_counters'));self.assertEqual(2,self.last(c,'assert_card',ref='first',property='power'));self.assertEqual(34,self.last(c,'assert_card',ref='first',property='color'))
 def test_real_filter_capture_no_illegal_selection(self):
  c=self.variant(15373,'filter_0');self.assertIn(dict(op='observe_search_filters',value=1),c['steps']);self.assertFalse(any(s['op']=='choose_zone_card' for s in c['steps']))
  for n,v in (('Avian Changeling',1),('Wind Drake',0),('Nameless Inversion',0),('Forest',0)):self.assertIn(dict(op='assert_offered_legal_card',index=self.rows[n]['csvid'],value=v),c['steps'])
 def test_legendary_permission_uses_real_paid_planeswalker_or_controller(self):
  c=self.variant(18483,'planeswalker_permission_0');cast=c['steps'].index(dict(op='cast',ref='source',value=1));self.assertIn(dict(op='cast',ref='permission_walker',value=1),c['steps'][:cast]);self.assertIn(dict(op='assert_counter',ref='permission_walker',counter_kind='loyalty',value=3),c['steps'][:cast])
  for v in ('no_permission_0','opponent_legend_0'):self.assertIn(dict(op='cast',ref='source',value=0),self.variant(18483,v)['steps'])
  c=self.variant(18483,'borrowed_legend_0');self.assertIn('opponent_owned',next(s['state'] for s in c['setup'] if s['ref']=='resident'))
  c=self.variant(18483,'enchantment_0');self.assertEqual(7,self.last(c,'assert_card',ref='first',property='power'));self.zone(c,'Day of Destiny',0,'battlefield',1)
 def test_human_mandatory_fallback_and_empty_offer_observe_physical_contracts(self):
  c=self.variant(3762,'mandatory_decline_0');self.assertIn(dict(op='choose_optional_zone',player=0,value=self.rows['Wind Drake']['csvid']),c['steps']);self.assertIn(dict(op='assert_forced_zone_choices',value=1),c['steps']);self.zone(c,'Wind Drake',0,'battlefield',1)
  c=self.variant(13645,'empty_opponent_0');self.zone(c,'Armored Cancrix',0,'graveyard',1);self.assertIn(dict(op='assert_forced_zone_choices',value=0),c['steps'])
 def test_all_matrix_schema_shapes_bound_before_properties_and_replay(self):
  for cid in m.KINDS:
   c=self.variant(cid,'replay_0');self.assertEqual('assert_recorded_state',c['steps'][-1]['op'])
   n=c['card'];p=m.classify(self.o[n],cid)
   for v in m.variants(p):
    c=self.variant(cid,v);graves={s['ref'] for s in c['setup'] if s['zone']=='graveyard'};bound=set()
    for s in c['steps']:
     self.assertNotIn(s['op'],{'set_counter','set_card_state','create_legacy','set_phase','reset_death_history'})
     if s['op']=='bind_permanent':bound.add(s['ref'])
     if s['op'] in ('assert_card','assert_counter') and s.get('ref') in graves:self.assertIn(s['ref'],bound)
 def test_calibrated_failed_fixture_cost_and_setup_paths(self):
  c=self.variant(3949,'effect_1');self.assertNotIn('resident',{s['ref'] for s in c['setup']});self.assertFalse(any(s['op']=='choose_target' for s in c['steps']));self.zone(c,'Grizzly Bears',1,'graveyard',1)
  c=self.variant(3949,'no_fodder_0');self.assertEqual([self.rows[n]['csvid'] for n in ('Wind Drake','Armored Cancrix')],[s['value'] for s in c['steps'] if s['op']=='choose_zone_card']);self.assertFalse(any(s['op']=='choose_optional_zone' for s in c['steps']));self.zone(c,'Wind Drake',0,'graveyard',1)
if __name__=='__main__':unittest.main()
