"""Ordinary discovery guards over actual private data and readonly live helpers."""
from pathlib import Path
import sys,json,copy,unittest
sys.dont_write_bytecode=True
ROOT=next(p for p in Path(__file__).resolve().parents if(p/'src/magic/tests/duel/generate_cases.py').is_file());LIVE=ROOT/'src/magic/tests/duel'
if str(LIVE) not in sys.path:sys.path.append(str(LIVE))
import two_creature_temporary_modifiers_recipes as m
class PairContracts(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'};cls.o=json.loads((m.PROFILE.parent/'oracle.json').read_bytes())['cards']
 def case(self,cid,v):
  n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==cid);p=m.classify(self.o[n],cid);d=dict(family=m.FAMILY,version=2,params=p,oracle_text=self.o[n]['oracle_text']);m.spec(d,self.o[n]);return m.expand(n,cid,d,p,[v],self.rows,self.o)[0]
 def has(self,c,op,**v):return dict(op=op,**v) in c['steps']
 def last(self,c,op,**v):
  found=[s for s in c['steps'] if s['op']==op and all(s.get(k)==x for k,x in v.items())];self.assertTrue(found,(op,v));return found[-1]['value']
 def pt(self,c,r,p,t):self.assertEqual(p,self.last(c,'assert_card',ref=r,property='power'));self.assertEqual(t,self.last(c,'assert_card',ref=r,property='toughness'))
 def zone(self,c,n,p,z,num):self.assertEqual(num,self.last(c,'assert_zone_multiplicity',player=p,zone=z,index=self.rows[n]['csvid']))
 def test_whole_oracle_and_registry_mutations_fail_closed(self):
  m.validate_witnesses(self.o,self.rows)
  for n in m.profiles()['sources']:
   bad=copy.deepcopy(self.o[n]);bad['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(bad)
  r=copy.deepcopy(self.rows);r['Symbiosis']['handler']='card_dummy'
  with self.assertRaises(ValueError):m.validate_witnesses(self.o,r)
 def test_typed_optional_mandatory_and_controller_fields(self):
  self.assertEqual(0,m.classify(self.o['Tandem Tactics'])['minimum']);self.assertEqual(2,m.classify(self.o['Sick and Tired'])['minimum']);self.assertEqual('caster',m.classify(self.o['Windborne Charge'])['target_controller'])
  p=m.classify(self.o['Press the Advantage']);d=dict(family=m.FAMILY,version=2,params=dict(p,maximum=3),oracle_text=self.o['Press the Advantage']['oracle_text'])
  with self.assertRaises(ValueError):m.spec(d,self.o['Press the Advantage'])
  with self.assertRaises(ValueError):self.case(3922,'zero_0')
 def test_every_control_has_positive_legal_admission_before_inputs(self):
  for cid in m.MODELS:
   c=self.case(cid,m.CONTROLS[cid]);seq=c['steps'];a=seq.index(dict(op='require_can_cast',ref='source',value=1));b=seq.index(dict(op='cast',ref='source',value=1));self.assertLess(a,b);self.assertTrue(any(s['op']=='set_mana' and s['value']>0 for s in seq[:a]));self.assertFalse(any(s['op']=='choose_target' for s in seq[:a]))
 def test_optional_zero_and_one_use_real_cancel_then_receipts(self):
  for mode,n in (('zero',0),('one',1)):
   c=self.case(15461,mode+'_0');i=c['steps'].index(dict(op='cast',ref='source',value=1));self.assertEqual(n,sum(s['op']=='choose_target' for s in c['steps'][:i]));self.assertEqual(1,sum(s['op']=='choose_optional_target' for s in c['steps'][:i]));self.assertTrue(self.has(c,'assert_forced_target_choices',value=0))
 def test_exactly_two_never_queues_duplicate_or_cancel(self):
  for cid in (4056,3922,10711):
   c=self.case(cid,'two_0');q=[s['ref'] for s in c['steps'] if s['op']=='choose_target'];self.assertEqual(['first','second'],q);self.assertFalse(any(s['op']=='choose_optional_target' for s in c['steps']))
 def test_negative_qualified_admission_precedes_any_illegal_choice(self):
  for cid,mode in ((4056,'one_available'),(10711,'foe_only'),(10711,'owned_elsewhere')):
   c=self.case(cid,mode+'_0');self.assertTrue(self.has(c,'require_can_cast',ref='source',value=0));self.assertTrue(self.has(c,'cast',ref='source',value=0));self.assertFalse(any(s['op'].startswith('choose_') for s in c['steps']))
 def test_symbiosis_substantive_wrong_guard_not_activation_shortcut(self):
  c=self.case(3922,'two_0');self.assertTrue(self.has(c,'require_can_cast',ref='source',value=1));self.assertTrue(self.has(c,'cast',ref='source',value=1));self.assertFalse(any(s['op'] in ('activate','cast_response') for s in c['steps']));self.pt(c,'first',4,4);self.pt(c,'second',5,5)
 def test_selected_objects_only_and_untouched_third(self):
  c=self.case(13412,'two_0');self.pt(c,'first',3,2);self.pt(c,'second',4,3);self.pt(c,'third',2,2)
 def test_negative_targeted_stats_and_indestructible_zero_toughness(self):
  c=self.case(4056,'two_0');self.pt(c,'first',1,1);self.pt(c,'second',2,2);self.pt(c,'third',2,2)
  self.zone(self.case(4056,'zero_toughness_0'),'Darksteel Myr',0,'graveyard',1)
 def test_legal_initial_opponent_target_can_gain_hexproof_by_own_response(self):
  c=self.case(13412,'hexproof_0');self.assertEqual(1,next(s['player'] for s in c['setup'] if s['ref']=='first'));self.assertEqual(1,next(s['player'] for s in c['setup'] if s['ref']=='response'));self.assertTrue(self.has(c,'choose_target',player=1,ref='first'));self.pt(c,'first',3,3);self.pt(c,'second',4,3)
 def test_shroud_invalidates_same_controller_source_target(self):
  c=self.case(10711,'shroud_0');self.zone(c,"Alexi's Cloak",0,'battlefield',1);self.pt(c,'first',2,2);self.pt(c,'second',5,5)
 def test_partial_and_all_removed_target_results_are_distinct(self):
  c=self.case(15461,'removed_0');self.zone(c,'Grizzly Bears',0,'hand',1);self.pt(c,'second',4,5);self.assertEqual(22,self.last(c,'assert_life',player=0))
  c=self.case(15461,'all_removed_0');self.zone(c,'Grizzly Bears',0,'hand',2);self.assertEqual(20,self.last(c,'assert_life',player=0))
 def test_tandem_zero_targets_and_no_creatures_still_gain_two(self):
  for mode in ('zero','no_creatures'):
   c=self.case(15461,mode+'_0');self.assertEqual(22,self.last(c,'assert_life',player=0))
  c=self.case(15461,'countered_0');self.assertEqual(20,self.last(c,'assert_life',player=0))
 def test_real_first_strike_and_lifelink_beneficiary(self):
  c=self.case(13412,'first_strike_0');self.zone(c,'Hill Giant',1,'graveyard',1);self.assertEqual(0,self.last(c,'assert_card',ref='first',property='damage'));self.assertTrue(self.has(c,'combat_damage'))
  c=self.case(13415,'opponent_lifelink_0');self.assertEqual(17,self.last(c,'assert_life',player=0));self.assertEqual(23,self.last(c,'assert_life',player=1))
 def test_flying_reach_and_trample_are_actual_combat_receipts(self):
  c=self.case(10711,'flying_0');self.assertTrue(self.has(c,'block',ref='blocker',other='first',value=0));self.assertEqual(16,self.last(c,'assert_life',player=1))
  c=self.case(10711,'reach_1');self.assertTrue(self.has(c,'block',ref='blocker',other='first',value=1));self.zone(c,'Giant Spider',0,'graveyard',1)
  c=self.case(14979,'trample_1');self.assertEqual(17,self.last(c,'assert_life',player=0))
 def test_cleanup_and_actual_turn_aging_before_expired_keyword_probe(self):
  c=self.case(10711,'expiry_keyword_0');self.assertTrue(self.has(c,'cleanup'));self.assertTrue(self.has(c,'block',ref='blocker',other='first',value=1));self.zone(c,'Grizzly Bears',0,'graveyard',1)
  c=self.case(13415,'expiry_keyword_0');self.assertEqual(20,self.last(c,'assert_life',player=0));self.assertEqual(18,self.last(c,'assert_life',player=1))
 def test_control_is_not_ownership_and_new_objects_do_not_keep_modifiers(self):
  c=self.case(10711,'foreign_1');self.assertIn('opponent_owned',next(s for s in c['setup'] if s['ref']=='first')['state']);self.pt(c,'first',4,4)
  c=self.case(14979,'return_recast_0');self.assertTrue(self.has(c,'bind_hand_copy',ref='returned',player=0,index=0,value=self.rows['Grizzly Bears']['csvid']));self.pt(c,'returned',2,2);self.assertTrue(self.has(c,'attack',ref='returned',value=0))
  c=self.case(14979,'late_entry_0');self.pt(c,'late',2,2)
 def test_counter_and_snapshot_no_forged_rules_state(self):
  for cid in m.MODELS:
   c=self.case(cid,'countered_0');self.assertTrue(self.has(c,'cast_response',ref='response',value=1));self.assertFalse(any(s['op']=='choose_target' and s.get('ref')=='source' for s in c['steps']))
   c=self.case(cid,'replay_0');self.assertEqual('assert_recorded_state',c['steps'][-1]['op']);self.assertFalse(any(s['op'] in ('set_counter','set_card_state','set_storm_count','reset_death_history') for s in c['steps']))
 def test_numeric_followers_preserve_actual_optional_count_and_exact_amount(self):
  c=self.case(13417,'one_0');self.pt(c,'first',4,4);self.pt(c,'second',3,3);self.assertTrue(self.has(c,'choose_optional_target',player=0,ref='second'));self.assertEqual(20,self.last(c,'assert_life',player=0))
  c=self.case(13751,'two_1');self.pt(c,'first',6,6);self.pt(c,'second',7,7);self.pt(c,'third',2,2);self.assertTrue(self.has(c,'set_mana',player=1,color=0,value=4));self.assertTrue(self.has(c,'set_mana',player=1,color=3,value=1))
 def test_numeric_followers_revalidate_partial_targets_and_cleanup(self):
  for cid,amount in ((13417,2),(13751,4)):
   c=self.case(cid,'removed_0');self.zone(c,'Grizzly Bears',0,'hand',1);self.pt(c,'second',3+amount,3+amount)
   c=self.case(cid,'cleanup_0');self.pt(c,'first',2,2);self.pt(c,'second',3,3)
   c=self.case(cid,'zero_0');self.pt(c,'first',2,2);self.pt(c,'second',3,3)
if __name__=='__main__':unittest.main()
