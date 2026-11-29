"""Ordinary discovery guards use only source-relative data and production APIs."""
from pathlib import Path
import json,sys,unittest,copy
sys.dont_write_bytecode=True
R=next(p for p in Path(__file__).resolve().parents if(p/'src/magic/tests/duel/generate_cases.py').is_file());D=R/'src/magic/tests/duel'
if str(D) not in sys.path:sys.path.append(str(D))
import public_count_life_receipt_spells_recipes as m
class PublicCountLifeControls(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'};cls.o=json.loads((m.PROFILE.parent/'oracle.json').read_bytes())['cards']
 def case(self,cid):
  n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==cid);p=m.classify(self.o[n],cid);d=dict(family=m.FAMILY,version=2,params=p,oracle_text=self.o[n]['oracle_text']);return m.expand(n,cid,d,p,m.variants(p),self.rows,self.o)[0]
 def matrix(self,cid,v):
  n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==cid);p=m.classify(self.o[n],cid);d=dict(family=m.FAMILY,version=2,params=p,oracle_text=self.o[n]['oracle_text']);return m.expand(n,cid,d,p,[v],self.rows,self.o)[0]
 def test_complete_source_registry_and_clause_mutations_rejected(self):
  m.validate_witnesses(self.o,self.rows)
  for n in m.profiles()['sources']:
   o=copy.deepcopy(self.o[n]);o['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(o)
  r=copy.deepcopy(self.rows);r["Archangel of Thune"]['handler']='card_dummy'
  with self.assertRaises(ValueError):m.validate_witnesses(self.o,r)
 def test_real_paid_main_and_exact_untargeted_or_selected_paths(self):
  for cid,v in m.CONTROLS.items():
   c=self.case(cid);s=c['steps'];p=int(v[-1]);self.assertIn(dict(op='turn',player=p,value=0),s);self.assertIn(dict(op='cast',ref='source',value=1),s);self.assertFalse(any(x['op'] in ('choose_x','choose_dialog','require_can_cast') for x in s))
   if cid in (2945,2173,11715):self.assertFalse(any(x['op'] in ('choose_target','choose_player') for x in s))
   elif cid==13029:self.assertIn(dict(op='choose_target',player=p,ref='victim'),s)
   else:self.assertIn(dict(op='choose_player',player=p,value=p if cid==5600 else 1-p),s)
 def test_all_public_count_outcomes_are_independently_Oracle_derived(self):
  for cid,expected in ((2945,22),(2173,23),(11715,24),(13029,27),(5600,32),(12363,22)):
   p=int(m.CONTROLS[cid][-1]);self.assertEqual(expected,[x['value'] for x in self.case(cid)['steps'] if x['op']=='assert_life' and x['player']==p][-1])
 def test_grave_creature_and_global_type_sum_include_artifact_creatures(self):
  c=self.case(2945);self.assertIn(dict(name='Memnite',ref='artifact_creature',player=0,zone='graveyard'),c['setup']);self.assertIn(dict(name='Sol Ring',ref='noncreature',player=0,zone='graveyard'),c['setup']);self.assertIn('Artifact Creature',self.o['Memnite']['type_line'])
  c=self.case(11715);self.assertIn(dict(name='Memnite',ref='both_types',player=0,zone='battlefield'),c['setup']);self.assertIn(dict(op='assert_life',player=0,value=24),c['steps'])
 def test_green_both_players_excludes_nongreen_and_noncreature(self):
  c=self.case(2173);self.assertEqual([1,0],[x['player'] for x in c['setup'] if x['ref'] in ('own_green','foe_green')]);self.assertIn(dict(name='Primal Rage',ref='green_noncreature',player=1,zone='battlefield'),c['setup']);self.assertEqual([],self.o['Memnite']['colors'])
 def test_target_PT_is_current_sum_not_power_or_toughness_alone(self):
  c=self.case(13029);self.assertIn(dict(name='Armored Cancrix',ref='victim',player=1,zone='battlefield'),c['setup']);self.assertEqual(('2','5'),tuple(self.o['Armored Cancrix'][k] for k in ('power','toughness')));self.assertIn(dict(op='assert_life',player=1,value=27),c['steps'])
 def test_life_Burst_two_gains_have_a_real_paid_live_event_observer(self):
  c=self.case(5600);s=c['steps'];self.assertIn(dict(op='cast',ref='observer',value=1),s);self.assertLess(s.index(dict(op='cast',ref='observer',value=1)),s.index(dict(op='cast',ref='source',value=1)));self.assertIn(dict(op='assert_card',ref='observer',property='plus1_counters',value=0),s);self.assertIn(dict(op='assert_card',ref='observer',property='plus1_counters',value=2),s);self.assertIn(dict(op='assert_card',ref='observer',property='power',value=5),s);self.assertEqual([0,1],[x['player'] for x in c['setup'] if x['name']=='Life Burst' and x['zone']=='graveyard'])
 def test_Essence_is_life_loss_gain_and_only_own_maximum(self):
  c=self.case(12363);s=c['steps'];self.assertIn(dict(name='Craw Wurm',ref='foe_larger',player=0,zone='battlefield'),c['setup']);self.assertIn(dict(op='assert_life',player=0,value=18),s);self.assertIn(dict(op='assert_life',player=1,value=22),s);self.assertTrue(all(x['value']==0 for x in s if x['op']=='assert_card' and x.get('property')=='damage'))
 def test_no_forged_effect_counter_history_or_unsupported_property(self):
  for cid in m.KINDS:
   c=self.case(cid);self.assertFalse(any(x['op'] in ('set_life','set_counter','set_card_state','dispatch_event','create_legacy','reset_death_history') for x in c['steps']));self.assertFalse(any(x['op']=='assert_card' and x.get('property','').startswith('subtype_') for x in c['steps']))
 def test_true_zero_counts_keep_base_and_two_gain_event_boundary(self):
  for cid,life in ((2945,20),(2173,21),(11715,20),(12363,20),(5600,24)):
   self.assertEqual(life,[s['value'] for s in self.matrix(cid,'zero_0')['steps'] if s['op']=='assert_life' and s['player']==0][-1])
  self.assertIn(dict(op='assert_card',ref='observer',property='plus1_counters',value=1),self.matrix(5600,'zero_0')['steps'])
 def test_global_type_sum_is_not_union_and_multicolor_green_counts_once(self):
  for mode,life in (('artifact_only_0',21),('creature_only_0',21),('both_types_0',22)):
   self.assertIn(dict(op='assert_life',player=0,value=life),self.matrix(11715,mode)['steps'])
  c=self.matrix(2173,'multicolor_0');self.assertEqual(['G','W'],self.o['Qasali Pridemage']['colors']);self.assertIn(dict(op='assert_life',player=0,value=24),c['steps']);self.assertIn(dict(op='assert_life',player=0,value=22),self.matrix(2173,'opponent_only_0')['steps'])
 def test_actual_count_responses_use_real_exile_death_Flash_and_tokens(self):
  for cid,mode,life in ((2945,'count_up_0',23),(2945,'count_down_0',20),(2173,'count_up_0',24),(2173,'count_down_0',22),(11715,'count_up_0',26),(11715,'count_down_0',22),(5600,'count_down_0',28)):
   s=self.matrix(cid,mode)['steps'];self.assertIn(dict(op='resolve_response'),s);self.assertIn(dict(op='assert_life',player=0,value=life),s)
  c=self.matrix(2173,'count_up_0');self.assertIn(dict(name='Ashcoat Bear',ref='response',player=0,zone='hand'),c['setup']);self.assertIn(dict(op='cast_response',ref='response',value=1),c['steps']);self.assertIn('Flash',self.o['Ashcoat Bear']['keywords'])
  c=self.matrix(11715,'count_up_0');self.assertFalse(any(x['name']=='Soldier' for x in c['setup']));self.assertEqual([0,1],[x['index'] for x in c['steps'] if x['op']=='bind_permanent_copy' and x.get('ref','').startswith('soldier_')])
 def test_real_growth_uses_current_sum_or_maximum_before_gain_trigger_counters(self):
  s=self.matrix(13029,'growth_0')['steps'];self.assertIn(dict(op='assert_life',player=0,value=33),s)
  s=self.matrix(12363,'growth_0')['steps'];self.assertIn(dict(op='assert_life',player=0,value=25),s);self.assertIn(dict(op='assert_life',player=1,value=15),s)
  s=self.matrix(12363,'count_down_0')['steps'];self.assertIn(dict(op='choose_target',player=1,ref='own_max'),s);self.assertIn(dict(op='assert_life',player=0,value=22),s)
  s=self.matrix(13029,'gain_event_0')['steps'];self.assertIn(dict(op='assert_life',player=0,value=27),s);self.assertIn(dict(op='assert_card',ref='victim',property='power',value=3),s);self.assertIn(dict(op='assert_card',ref='victim',property='toughness',value=6),s)
 def test_life_loss_is_not_prevented_and_self_target_proves_gain_event(self):
  s=self.matrix(12363,'prevention_0')['steps'];self.assertIn(dict(op='cast_response',ref='response',value=1),s);self.assertIn(dict(op='assert_life',player=1,value=18),s);self.assertIn(dict(op='assert_life',player=0,value=22),s)
  s=self.matrix(12363,'self_target_0')['steps'];self.assertIn(dict(op='choose_player',player=0,value=0),s);self.assertEqual(20,[x['value'] for x in s if x['op']=='assert_life' and x['player']==0][-1]);self.assertIn(dict(op='assert_card',ref='observer',property='plus1_counters',value=1),s)
 def test_LifeBurst_both_graves_beneficiary_repeat_and_real_team_events(self):
  for mode,life in (('own_only_0',28),('foe_only_0',28),('repeat_0',48)):
   self.assertIn(dict(op='assert_life',player=0,value=life),self.matrix(5600,mode)['steps'])
  s=self.matrix(5600,'repeat_0')['steps'];self.assertIn(dict(op='bind_hand_copy',ref='source_copy',player=0,index=0,value=5600),s);self.assertIn(dict(op='assert_card',ref='observer',property='plus1_counters',value=4),s)
  s=self.matrix(5600,'foe_target_0')['steps'];self.assertIn(dict(op='choose_player',player=0,value=1),s);self.assertIn(dict(op='assert_life',player=1,value=32),s);self.assertEqual(0,[x['value'] for x in s if x['op']=='assert_card' and x.get('ref')=='observer' and x.get('property')=='plus1_counters'][-1])
  s=self.matrix(11715,'gain_event_0')['steps'];self.assertIn(dict(op='assert_card',ref='both_types',property='plus1_counters',value=1),s);self.assertIn(dict(op='assert_life',player=0,value=25),s)
 def test_own_target_controller_hexproof_and_zero_power_stay_legal(self):
  c=self.matrix(13029,'borrowed_0');self.assertIn(dict(name='Armored Cancrix',ref='victim',player=0,zone='battlefield',state=['opponent_owned']),c['setup']);self.assertIn(dict(op='assert_life',player=0,value=27),c['steps'])
  s=self.matrix(13029,'own_hexproof_0')['steps'];self.assertIn(dict(op='choose_target',player=0,ref='victim'),s);self.assertIn(dict(op='assert_life',player=0,value=29),s)
  s=self.matrix(13029,'zero_power_0')['steps'];self.assertIn(dict(op='assert_card',ref='victim',property='power',value=0),s);self.assertIn(dict(op='assert_life',player=0,value=22),s)
  s=self.matrix(13029,'foe_only_0')['steps'];self.assertIn(dict(op='cast',ref='source',value=0),s);self.assertFalse(any(x['op']=='choose_target' for x in s))
  s=self.matrix(13029,'target_removed_0')['steps'];cut=s.index(dict(op='resolve_response'));self.assertFalse(any(x['op']=='assert_card' and x.get('ref')=='victim' for x in s[cut+1:]));self.assertIn(dict(op='assert_life',player=0,value=20),s)
 def test_every_added_variant_is_real_paid_and_deterministic_replay(self):
  for cid in m.KINDS:
   n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==cid)
   for v in m.matrix_variants(m.classify(self.o[n])):
    s=self.matrix(cid,v)['steps'];self.assertTrue(any(x['op']=='cast' and x.get('ref')=='source' for x in s));self.assertFalse(any(x['op'] in ('set_life','set_counter','set_card_state','create_legacy','dispatch_event','reset_death_history') for x in s))
   s=self.matrix(cid,'replay_0')['steps'];self.assertEqual(dict(op='assert_recorded_state'),s[-1]);self.assertIn(dict(op='capture'),s);self.assertIn(dict(op='restore'),s)
if __name__=='__main__':unittest.main()
