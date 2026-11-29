"""Ordinary discovery against independent delayed-return gameplay invariants."""
from pathlib import Path
import sys,json,copy,unittest
sys.dont_write_bytecode=True
ROOT=next(p for p in Path(__file__).resolve().parents if(p/'src/magic/tests/duel/generate_cases.py').is_file());LIVE=ROOT/'src/magic/tests/duel'
if str(LIVE) not in sys.path:sys.path.append(str(LIVE))
import next_end_step_blink_spells_recipes as m
class DelayedBlinkContracts(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'};cls.o=json.loads((m.PROFILE.parent/'oracle.json').read_bytes())['cards']
 def case(self,cid,v):
  n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==cid);p=m.classify(self.o[n],cid);d=dict(family=m.FAMILY,version=2,params=p,oracle_text=self.o[n]['oracle_text']);m.spec(d,self.o[n]);return m.expand(n,cid,d,p,[v],self.rows,self.o)[0]
 def has(self,c,op,**v):return dict(op=op,**v) in c['steps']
 def last(self,c,op,**v):
  xs=[s for s in c['steps'] if s['op']==op and all(s.get(k)==x for k,x in v.items())];self.assertTrue(xs,(op,v));return xs[-1]['value']
 def zone(self,c,n,p,z,num):self.assertEqual(num,self.last(c,'assert_zone_multiplicity',player=p,zone=z,index=self.rows[n]['csvid']))
 def test_whole_record_registry_and_declaration_fail_closed(self):
  m.validate_witnesses(self.o,self.rows)
  for n in m.profiles()['sources']:
   o=copy.deepcopy(self.o[n]);o['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(o)
  rows=copy.deepcopy(self.rows);rows['Ghostway']['handler']='card_dummy'
  with self.assertRaises(ValueError):m.validate_witnesses(self.o,rows)
  p=m.classify(self.o['Ghostway']);d=dict(family=m.FAMILY,version=2,params=dict(p,return_when='immediate'),oracle_text=self.o['Ghostway']['oracle_text'])
  with self.assertRaises(ValueError):m.spec(d,self.o['Ghostway'])
 def test_scope_unbounded_number_and_next_end_owner_return(self):
  for n,pin in m.profiles()['sources'].items():
   p=m.classify(self.o[n]);self.assertEqual('owner',p['return_control']);self.assertEqual('beginning_of_next_end_step',p['return_when']);self.assertEqual(int(pin['registry']['csvid']==7340),p['return_counter'])
  self.assertIsNone(m.classify(self.o['Eerie Interlude'])['maximum'])
  with self.assertRaises(ValueError):self.case(15797,'eleven_0')
  with self.assertRaises(ValueError):m.classify(self.o['Long Road Home'],16147)
 def test_intermediate_real_exile_precedes_actual_end_transition(self):
  for cid in m.KINDS:
   c=self.case(cid,'effect_0');end=next(i for i,s in enumerate(c['steps']) if s['op']=='advance_scheduled_turn');bind=next(i for i,s in enumerate(c['steps']) if s['op']=='bind_permanent' and s['ref']=='first');self.assertGreater(bind,end);self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='exile',index=self.rows['Grizzly Bears']['csvid'],value=1),c['steps'][:end]);self.zone(c,'Grizzly Bears',0,'exile',0);self.zone(c,'Grizzly Bears',0,'battlefield',1)
 def test_independent_printed_cost_and_real_stack_before_end(self):
  expected={8058:[2,0,0,0,0,1],7340:[1,0,0,0,0,1],9706:[1,0,0,0,0,1],12273:[5,0,0,0,0,1],15797:[2,0,0,0,0,1],5030:[1,0,0,0,0,1]}
  for cid,due in expected.items():
   c=self.case(cid,'effect_0');cast=next(i for i,s in enumerate(c['steps']) if s==dict(op='cast',ref='source',value=1));fund=c['steps'][cast-12:cast]
   for color,amount in enumerate(due):self.assertIn(dict(op='set_mana',player=0,color=color,value=amount),fund)
   self.assertTrue(self.has(c,'assert_stack',value=1));self.assertEqual(0,self.last(c,'assert_stack'))
 def test_AI_policy_only_original_is_held_not_a_rules_known(self):
  with self.assertRaises(ValueError):self.case(7340,'effect_1')
  with self.assertRaises(ValueError):self.case(5030,'effect_1')
  c=self.case(7340,'effect_0');self.assertTrue(self.has(c,'cast',ref='source',value=1))
  self.assertNotIn('effect_1',m.variants(m.classify(self.o['Otherworldly Journey'])))
 def test_real_hybrid_mono_blue_and_white_without_invented_menu(self):
  for v,color in (('blue_0',2),('white_1',5)):
   c=self.case(9706,v);self.assertTrue(self.has(c,'set_mana',player=int(v[-1]),color=color,value=1));self.assertTrue(self.has(c,'cast',ref='source',value=1));self.assertFalse(any(s['op']=='choose_dialog' for s in c['steps']))
 def test_original_owner_return_then_actual_owner_grave(self):
  for cid in m.KINDS:
   c=self.case(cid,'borrowed_0');self.assertIn('opponent_owned',next(s for s in c['setup'] if s['ref']=='first')['state']);self.assertTrue(self.has(c,'bind_permanent',ref='first',player=1,value=self.rows['Grizzly Bears']['csvid'],index=-1));self.assertTrue(self.has(c,'destroy',ref='first'));self.zone(c,'Grizzly Bears',1,'graveyard',1)
 def test_countered_source_creates_no_return_and_preserves_creatures(self):
  for cid in m.KINDS:
   c=self.case(cid,'countered_0');self.assertTrue(self.has(c,'cast_response',ref='response',value=1));self.assertFalse(any(s['op']=='bind_permanent' for s in c['steps']));self.zone(c,'Grizzly Bears',0,'battlefield',1)
 def test_real_old_counter_damage_boost_reset_and_printed_new_counter(self):
  for cid in m.KINDS:
   c=self.case(cid,'reset_0')
   for ref in ('counter_spell','damage_spell','pump_spell'):self.assertTrue(self.has(c,'cast',ref=ref,value=1))
   expected=3 if cid==7340 else 2;self.assertEqual(expected,self.last(c,'assert_card',ref='first',property='power'));self.assertEqual(int(cid==7340),self.last(c,'assert_card',ref='first',property='plus1_counters'));self.assertEqual(0,self.last(c,'assert_card',ref='first',property='damage'))
 def test_journey_real_arcane_cast_trigger_not_fake_counter(self):
  c=self.case(7340,'arcane_0');self.assertIn('Arcane',self.o['Otherworldly Journey']['type_line']);self.assertTrue(self.has(c,'announce_spell',ref='source'));self.assertTrue(self.has(c,'assert_card',ref='kami',property='power',value=3));self.assertEqual(2,self.last(c,'assert_card',ref='kami',property='power'));self.assertEqual(1,self.last(c,'assert_card',ref='first',property='plus1_counters'))
 def test_optional_target_end_menu_only_when_remaining_candidates(self):
  c=self.case(15797,'zero_empty_0');self.assertFalse(any(s['op']=='choose_cancel_target' for s in c['steps']))
  for v in ('zero_1','one_0'):self.assertTrue(self.has(self.case(15797,v),'choose_cancel_target',player=int(v[-1])))
  for v in ('effect_0','three_1'):self.assertFalse(any(s['op']=='choose_cancel_target' for s in self.case(15797,v)['steps']))
 def test_partial_and_all_illegal_targets_keep_physical_destinations(self):
  c=self.case(15797,'partial_0');self.zone(c,'Grizzly Bears',0,'hand',1);self.zone(c,'Hill Giant',0,'battlefield',1);self.assertTrue(self.has(c,'bind_permanent',ref='second',player=0,value=self.rows['Hill Giant']['csvid'],index=-1))
  c=self.case(15797,'all_illegal_0');self.assertFalse(any(s['op']=='bind_permanent' for s in c['steps']));self.zone(c,'Grizzly Bears',0,'hand',1);self.zone(c,'Hill Giant',0,'hand',1)
 def test_real_tokens_disappear_in_exile_not_return_or_grave(self):
  for cid in m.KINDS:
   c=self.case(cid,'tokens_0');self.assertTrue(self.has(c,'cast',ref='tokens_spell',value=1));self.zone(c,'Soldier',0,'battlefield',0 if cid in (8058,12273) else 1);self.zone(c,'Soldier',0,'graveyard',0);self.zone(c,'Soldier',0,'exile',0)
 def test_actual_attachment_loss_and_group_Aura_legal_existing_host(self):
  for cid,v in ((8058,'attachments_0'),(9706,'attachments_1')):
   c=self.case(cid,v);seat=int(v[-1]);self.assertTrue(self.has(c,'activate',ref='equipment',value=1));self.zone(c,'Holy Strength',seat,'graveyard',1);self.zone(c,'Bonesplitter',seat,'battlefield',1)
  c=self.case(12273,'aura_group_0');self.assertTrue(self.has(c,'choose_target',player=0,ref='enemy'));self.zone(c,'Holy Strength',0,'battlefield',1);self.assertEqual(2,self.last(c,'assert_card',ref='first',property='power'));self.assertEqual(4,self.last(c,'assert_card',ref='enemy',property='power'));self.assertEqual(5,self.last(c,'assert_card',ref='enemy',property='toughness'))
 def test_nonland_group_keeps_both_basic_and_artifact_land(self):
  c=self.case(12273,'types_0');self.assertTrue(self.has(c,'choose_player',player=0,value=0))
  for n in ('Forest','Darksteel Citadel'):self.zone(c,n,0,'battlefield',1)
  self.assertTrue(self.has(c,'assert_zone_multiplicity',player=0,zone='exile',index=self.rows['Primal Rage']['csvid'],value=1))
 def test_group_entry_counter_is_simultaneous_and_old_counter_resets(self):
  for cid in (8058,12273,15797):
   for v in ('simultaneous_0','reverse_1'):
    c=self.case(cid,v);self.assertEqual(1,self.last(c,'assert_card',ref='second',property='plus1_counters'));self.assertEqual(2,self.last(c,'assert_card',ref='second',property='power'))
    if cid!=15797 and v=='reverse_1':self.assertTrue(self.has(c,'cast',ref='first',value=1))
 def test_unique_real_exile_removal_means_no_return_or_stale_inspection(self):
  c=self.case(9706,'exile_removed_0');self.assertTrue(self.has(c,'cast',ref='pull',value=1));self.assertTrue(self.has(c,'choose_zone_card',player=0,value=self.rows['Grizzly Bears']['csvid']));self.zone(c,'Grizzly Bears',0,'graveyard',1);self.zone(c,'Grizzly Bears',0,'battlefield',0);self.assertFalse(any(s['op']=='bind_permanent' for s in c['steps']))
 def test_fresh_object_then_real_own_turn_allows_actual_attack(self):
  for cid in m.KINDS:
   c=self.case(cid,'fresh_0');self.assertEqual([0,1,0],[s['value'] for s in c['steps'] if s['op']=='assert_card' and s['ref']=='first' and s['property']=='sick']);self.assertEqual(4,sum(s['op']=='advance_scheduled_turn' for s in c['steps']));self.assertTrue(self.has(c,'attack',ref='first',value=1));self.assertEqual(17 if cid==7340 else 18,self.last(c,'assert_life',player=1))
 def test_liberate_own_controller_gate_without_foreign_target_intent(self):
  p=m.classify(self.o['Liberate']);self.assertEqual('own',p['target_controller']);self.assertEqual(0,p['return_counter']);self.assertEqual('{1}{W}',p['printed_cost'])
  c=self.case(5030,'wrong_controller_0');self.assertTrue(self.has(c,'require_can_cast',ref='source',value=0));self.assertTrue(self.has(c,'cast',ref='source',value=0));self.assertFalse(any(s['op']=='choose_target' for s in c['steps']));self.assertEqual(1,next(s['player'] for s in c['setup'] if s['ref']=='first'))
  c=self.case(5030,'effect_0');self.assertEqual(2,self.last(c,'assert_card',ref='first',property='power'));self.assertEqual(0,self.last(c,'assert_card',ref='first',property='plus1_counters'))
 def test_real_snapshot_replay_and_no_forged_history_legacy_or_phase(self):
  forbidden={'set_counter','set_card_state','reset_death_history','set_storm_count','set_phase','create_legacy'}
  for cid in m.KINDS:
   c=self.case(cid,'replay_0');self.assertEqual('assert_recorded_state',c['steps'][-1]['op']);self.assertFalse(any(s['op'] in forbidden for s in c['steps']))
if __name__=='__main__':unittest.main()
