"""Ordinary source-local discovery guards; no sibling packet dependency."""
from pathlib import Path
import json,sys,copy,unittest
sys.dont_write_bytecode=True
R=next(p for p in Path(__file__).resolve().parents if(p/'src/magic/tests/duel/generate_cases.py').is_file());D=R/'src/magic/tests/duel'
if str(D) not in sys.path:sys.path.append(str(D))
import targeted_creature_exile_resource_spells_recipes as m
class ExileResourceControls(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'};cls.o=json.loads((m.PROFILE.parent/'oracle.json').read_bytes())['cards']
 def case(self,cid,v=None):
  n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==cid);p=m.classify(self.o[n],cid);d=dict(family=m.FAMILY,version=2,params=p,oracle_text=self.o[n]['oracle_text']);return m.expand(n,cid,d,p,[v or m.CONTROLS[cid][0]],self.rows,self.o)[0]
 def matrix(self,cid,v):return self.case(cid,v)
 def test_whole_Oracle_registry_and_runtime_are_exact(self):
  m.validate_witnesses(self.o,self.rows)
  for n in m.profiles()['sources']:
   o=copy.deepcopy(self.o[n]);o['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(o)
  rows=copy.deepcopy(self.rows);rows['static host effect']['handler']='card_dummy'
  with self.assertRaises(ValueError):m.validate_witnesses(self.o,rows)
 def test_six_controls_have_actual_paid_legal_main_casts(self):
  self.assertEqual(6,sum(len(v) for v in m.CONTROLS.values()))
  for cid in m.KINDS:
   for v in m.CONTROLS[cid]:
    c=self.case(cid,v);s=c['steps'];self.assertIn(dict(op='turn',player=int(v[-1]),value=0),s);self.assertIn(dict(op='cast',ref='source',value=1),s);self.assertIn(dict(op='require_card',ref='source',property='in_hand',value=0),s);self.assertIn(dict(op='assert_stack',value=1),s)
 def test_Path_controller_human_dialog_is_distinct_from_AI_branch(self):
  for v,controller in (('search_0',1),('search_1',0)):
   s=self.case(1559,v)['steps'];self.assertEqual([dict(op='choose_dialog',player=0,value=0)] if controller==0 else [],[x for x in s if x['op']=='choose_dialog']);self.assertIn(dict(op='choose_zone_card',player=controller,value=self.rows['Forest']['csvid']),s);self.assertIn(dict(op='assert_shuffle_count',player=controller,value=1),s);self.assertIn(dict(op='assert_card',ref='find_land',property='tapped',value=1),s);self.assertIn(dict(op='assert_offered_legal_card',index=self.rows['Tropical Island']['csvid'],value=0),s)
 def test_Gold_is_real_produced_artifact_and_actual_mana_is_spent(self):
  c=self.case(13722);s=c['steps'];self.assertFalse(any(x['name']=='Gold' for x in c['setup']));self.assertIn(dict(op='assert_matching_permanents',player=0,index=self.rows['Gold']['csvid'],property='artifact',value=1),s);self.assertIn(dict(op='choose_color',player=0,value=3),s);a=s.index(dict(op='activate',ref='gold0',value=1));b=s.index(dict(op='cast',ref='spend',value=1));self.assertFalse(any(x['op']=='set_mana' for x in s[a:b]));self.assertIn(dict(op='assert_mana',player=0,color=3,value=1),s[a:b])
 def test_populate_uses_paid_real_Soldiers_and_real_copy_binding(self):
  c=self.case(12859);s=c['steps'];self.assertFalse(any(x['name']=='Soldier' for x in c['setup']));self.assertLess(s.index(dict(op='cast',ref='producer',value=1)),s.index(dict(op='cast',ref='source',value=1)));self.assertIn(dict(op='choose_target',player=0,ref='soldier0'),s);self.assertEqual([0,1,2],[x['index'] for x in s if x['op']=='bind_permanent_copy' and x.get('value')==self.rows['Soldier']['csvid']])
 def test_Manifest_binds_real_unique_native_effect_and_pays_actual_creature_cost(self):
  c=self.case(14609);s=c['steps'];self.assertFalse(any(x['name'] in ('Face-Down Creature','static host effect') for x in c['setup']));self.assertIn(dict(op='bind_internal_effect',ref='manifest_activation',player=0,value=902),s);self.assertIn(dict(op='require_can_activate',ref='manifest_activation',value=1),s);self.assertIn(dict(op='activate',ref='manifest_activation',value=1),s);self.assertIn(dict(op='set_mana',player=0,color=0,value=3),s);self.assertIn(dict(op='set_mana',player=0,color=4,value=1),s);self.assertIn(dict(op='require_card',ref='manifested',property='csvid',value=self.rows['Hill Giant']['csvid']),s);self.assertFalse(any(x['op']=='activate' and x.get('ref')=='manifested' for x in s))
 def test_loyalty_is_real_paid_entry_then_actual_resolution_choice(self):
  c=self.case(18501);s=c['steps'];self.assertIn(dict(name='Jace Beleren',ref='walker',player=0,zone='hand'),c['setup']);self.assertLess(s.index(dict(op='cast',ref='walker',value=1)),s.index(dict(op='cast',ref='source',value=1)));self.assertLess(s.index(dict(op='announce_spell',ref='source')),s.index(dict(op='choose_target',player=0,ref='walker')));self.assertIn(dict(op='assert_counter',ref='walker',counter_kind='loyalty',value=3),s);self.assertIn(dict(op='assert_counter',ref='walker',counter_kind='loyalty',value=5),s)
 def test_no_history_counter_callback_seed_or_guessed_optional_intent(self):
  for cid in m.KINDS:
   for v in m.CONTROLS[cid]:
    s=self.case(cid,v)['steps'];self.assertFalse(any(x['op'] in ('set_life','set_counter','set_card_state','dispatch_event','create_legacy','reset_death_history','choose_trigger','choose_regeneration','assert_unused_choices','require_can_cast') for x in s))
 def test_Path_whole_decline_and_accepted_failure_are_distinct(self):
  s=self.matrix(1559,'decline_1')['steps'];self.assertIn(dict(op='choose_dialog',player=0,value=1),s);self.assertFalse(any(x['op'] in ('choose_zone_card','choose_optional_zone') for x in s));self.assertFalse(any(x['op']=='assert_shuffle_count' and x.get('value') for x in s))
  for v in ('fail_find_1','no_basic_1','empty_library_1'):
   s=self.matrix(1559,v)['steps'];self.assertIn(dict(op='choose_dialog',player=0,value=0),s);self.assertIn(dict(op='choose_optional_zone',player=0,value=self.rows['Forest']['csvid']),s);self.assertIn(dict(op='assert_shuffle_count',player=0,value=1),s)
 def test_each_Gold_color_is_real_and_tapped_Gold_still_sacrifices(self):
  for v,color in (('gold_black_0',1),('gold_blue_0',2),('gold_red_0',4),('gold_white_0',5)):
   s=self.matrix(13722,v)['steps'];self.assertIn(dict(op='choose_color',player=0,value=color),s);a=s.index(dict(op='activate',ref='gold0',value=1));b=s.index(dict(op='cast',ref='spend',value=1));self.assertFalse(any(x['op']=='set_mana' for x in s[a:b]))
  s=self.matrix(13722,'gold_tapped_0')['steps'];self.assertLess(s.index(dict(op='assert_card',ref='gold0',property='tapped',value=1)),s.index(dict(op='activate',ref='gold0',value=1)))
 def test_populate_negatives_leave_no_invented_selector(self):
  for v in ('no_tokens_0','foe_tokens_0','noncreature_token_0'):
   c=self.matrix(12859,v);self.assertFalse(any(x['op']=='choose_target' and x.get('ref')=='soldier0' for x in c['steps']))
  c=self.matrix(12859,'invalid_type_0');self.assertFalse(any(x['name']=='Raise the Alarm' for x in c['setup']));self.assertIn(dict(op='cast',ref='source',value=0),c['steps'])
 def test_Manifest_qualified_binder_keeps_actual_noncost_and_type_guards(self):
  for v in ('noncreature_top_1','unaffordable_flip_1'):
   s=self.matrix(14609,v)['steps'];self.assertIn(dict(op='bind_internal_effect',ref='manifest_activation',player=0,value=902),s);self.assertIn(dict(op='can_activate',ref='manifest_activation',value=0),s);self.assertIn(dict(op='activate',ref='manifest_activation',value=0),s);self.assertFalse(any(x['op']=='require_card' and x.get('property')=='csvid' for x in s))
  s=self.matrix(14609,'offturn_flip_1')['steps'];i=s.index(dict(op='activate',ref='manifest_activation',value=1));self.assertEqual([dict(op='turn',player=1,value=0)],[x for x in s[:i] if x['op']=='turn'])
  for v,z in (('manifest_bounce_1','hand'),('manifest_death_1','graveyard')):
   s=self.matrix(14609,v)['steps'];self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone=z,index=self.rows['Hill Giant']['csvid'],value=1),s);self.assertFalse(any(x['op']=='bind_internal_effect' for x in s))
 def test_own_walker_scope_and_two_actual_paid_choices(self):
  for v in ('no_walker_0','foe_walker_0'):
   s=self.matrix(18501,v)['steps'];self.assertFalse(any(x['op']=='choose_target' and x.get('ref')=='walker' for x in s));self.assertFalse(any(x['op']=='assert_counter' and x.get('value')==5 for x in s))
  s=self.matrix(18501,'two_walkers_0')['steps'];self.assertIn(dict(op='cast',ref='other_walker',value=1),s);self.assertIn(dict(op='choose_target',player=0,ref='other_walker'),s);self.assertIn(dict(op='assert_counter',ref='other_walker',counter_kind='loyalty',value=6),s)
 def test_every_matrix_keeps_real_payment_response_and_replay_no_synthetic_op(self):
  for cid in m.KINDS:
   for v in ('unfunded_0','wrong_color_1','invalid_type_0'):
    s=self.matrix(cid,v)['steps'];self.assertIn(dict(op='cast',ref='source',value=0),s);self.assertFalse(any(x['op']=='choose_target' and x.get('ref')=='victim' for x in s))
   for v in ('countered_0','target_removed_0','target_hexproof_0'):
    s=self.matrix(cid,v)['steps'];self.assertIn(dict(op='cast_response',ref='response',value=1),s);self.assertIn(dict(op='resolve_response'),s);self.assertFalse(any(x['op']=='bind_internal_effect' for x in s))
   s=self.matrix(cid,'replay_0')['steps'];self.assertEqual(dict(op='assert_recorded_state'),s[-1]);self.assertIn(dict(op='ai_roundtrip'),s)
 def test_absent_card_is_not_used_as_legality_zero_observation(self):
  s=self.matrix(1559,'empty_library_1')['steps'];self.assertIn(dict(op='assert_offered_count',value=0),s);self.assertFalse(any(x['op']=='assert_offered_legal_card' for x in s));self.assertIn(dict(op='assert_shuffle_count',player=0,value=1),s)
  s=self.matrix(1559,'no_basic_1')['steps'];self.assertIn(dict(op='assert_offered_count',value=3),s);self.assertFalse(any(x['op']=='assert_offered_legal_card' and x.get('index')==self.rows['Forest']['csvid'] for x in s));self.assertIn(dict(op='assert_offered_legal_card',index=self.rows['Grizzly Bears']['csvid'],value=0),s);self.assertIn(dict(op='assert_offered_legal_card',index=self.rows['Tropical Island']['csvid'],value=0),s)
if __name__=='__main__':unittest.main()
