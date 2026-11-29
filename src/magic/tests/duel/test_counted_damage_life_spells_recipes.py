"""Source-local ordinary-discovery guards for counted-damage fixed payment."""
from pathlib import Path
import sys,json,copy,unittest
sys.dont_write_bytecode=True
R=next(p for p in Path(__file__).resolve().parents if(p/'src/magic/tests/duel/generate_cases.py').is_file());D=R/'src/magic/tests/duel'
if str(D) not in sys.path:sys.path.append(str(D))
import counted_damage_life_spells_recipes as m
class CountedDamageControls(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'};cls.o=json.loads((m.PROFILE.parent/'oracle.json').read_bytes())['cards']
 def case(self,cid):
  n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==cid);p=m.classify(self.o[n],cid);d=dict(family=m.FAMILY,version=2,params=p,oracle_text=self.o[n]['oracle_text']);return m.expand(n,cid,d,p,[m.CONTROLS[cid]],self.rows,self.o)[0]
 def variant(self,cid,v):
  n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==cid);p=m.classify(self.o[n],cid);d=dict(family=m.FAMILY,version=2,params=p,oracle_text=self.o[n]['oracle_text']);return m.expand(n,cid,d,p,[v],self.rows,self.o)[0]
 def test_complete_Oracle_and_registry_changes_fail_closed(self):
  m.validate_witnesses(self.o,self.rows)
  for n in m.profiles()['sources']:
   r=copy.deepcopy(self.o[n]);r['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(r)
  rows=copy.deepcopy(self.rows);rows['Corrupt']['handler']='card_dummy'
  with self.assertRaises(ValueError):m.validate_witnesses(self.o,rows)
 def test_gain_basis_and_target_scope_preserve_printed_distinctions(self):
  for cid in m.KINDS:
   n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==cid);p=m.classify(self.o[n]);self.assertEqual('actual_damage' if cid==1588 else 'computed_X',p['gain_basis']);self.assertEqual('creature' if cid in (1592,8363) else 'any',p['target_scope'])
 def test_real_fixed_cost_main_cast_one_legal_target_no_X_UI(self):
  for cid in m.KINDS:
   s=self.case(cid)['steps'];self.assertIn(dict(op='turn',player=0,value=0),s);self.assertIn(dict(op='cast',ref='source',value=1),s);self.assertIn(dict(op='choose_target',player=0,ref='victim'),s);self.assertFalse(any(x['op'] in ('choose_x','choose_number','choose_dialog') for x in s))
 def test_public_counts_give_independent_damage_and_life(self):
  for cid,value in ((1588,2),(1592,2),(6227,3),(8363,4),(14566,2)):
   s=self.case(cid)['steps'];self.assertEqual(value,[x['value'] for x in s if x['op']=='assert_card' and x.get('ref')=='victim' and x.get('property')=='damage'][-1]);self.assertIn(dict(op='assert_life',player=0,value=20+value),s)
 def test_nonbasic_swamp_and_opposing_wrong_type_counts_are_distinct(self):
  for cid in (1588,1592):
   c=self.case(cid);self.assertIn(dict(name='Underground Sea',ref='dual_swamp',player=0,zone='battlefield',state=['tapped']),c['setup']);self.assertIn(dict(name='Swamp',ref='opponent_swamp',player=1,zone='battlefield',state=['tapped']),c['setup']);self.assertIn(dict(name='Forest',ref='wrong_land',player=0,zone='battlefield',state=['tapped']),c['setup'])
 def test_global_Cleric_and_Changeling_include_opponent(self):
  c=self.case(6227);self.assertEqual(1,next(x['player'] for x in c['setup'] if x['ref']=='opponent_cleric'));self.assertEqual('Soltari Monk',next(x['name'] for x in c['setup'] if x['ref']=='opponent_cleric'));self.assertIn('Changeling',self.o['Avian Changeling']['keywords']);self.assertIn('Cleric',self.o['Soltari Priest']['type_line'])
 def test_named_both_graves_does_not_count_current_source_until_finish(self):
  c=self.case(8363);self.assertEqual([0,1,1],[x['player'] for x in c['setup'] if x['name']=='Feast of Flesh' and x['zone']=='graveyard']);self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='graveyard',index=8363,value=2),c['steps']);self.assertIn(dict(op='assert_zone_multiplicity',player=1,zone='graveyard',index=8363,value=2),c['steps'])
 def test_artifact_creature_counts_noncreature_and_opponent_do_not(self):
  c=self.case(14566);self.assertIn('Artifact Creature',self.o['Memnite']['type_line']);self.assertIn(dict(name='Sol Ring',ref='noncreature',player=0,zone='battlefield',state=['tapped']),c['setup']);self.assertIn(dict(op='assert_life',player=0,value=22),c['steps'])
 def test_no_counter_history_callback_or_timing_shortcuts(self):
  for cid in m.KINDS:
   c=self.case(cid);self.assertTrue(all(x['op'] not in {'dispatch_event','create_legacy','reset_death_history','set_counter','set_card_state'} for x in c['steps']));self.assertFalse(any(x['op']=='assert_card' and x.get('property') in ('subtype_Cleric','subtype_Swamp') for x in c['steps']))
 def test_damage_prevention_distinguishes_actual_dealt_from_computed_gain(self):
  for cid,value in ((1588,0),(1592,2),(6227,3),(8363,4),(14566,2)):
   s=self.variant(cid,'prevention_0')['steps'];self.assertIn(dict(op='cast_response',ref='response',value=1),s);self.assertIn(dict(op='assert_card',ref='victim',property='damage',value=0),s);self.assertIn(dict(op='assert_life',player=0,value=20+value),s)
 def test_real_count_down_responses_change_public_inputs(self):
  for cid,value in ((1588,1),(1592,1),(6227,2),(8363,2),(14566,1)):
   c=self.variant(cid,'count_down_0');s=c['steps'];self.assertIn(dict(op='activate_response' if cid==8363 else 'cast_response',ref='response',value=1),s);self.assertIn(dict(op='assert_life',player=0,value=20+value),s)
   self.assertEqual(value,[x['value'] for x in s if x['op']=='assert_card' and x.get('ref')=='victim' and x.get('property')=='damage'][-1])
 def test_paid_token_response_adds_two_real_creatures_before_damage(self):
  c=self.variant(14566,'token_up_0');s=c['steps'];self.assertIn('Raise the Alarm',[x['name'] for x in c['setup']]);self.assertIn(dict(op='cast_response',ref='response',value=1),s);self.assertIn(dict(op='assert_card',ref='victim',property='damage',value=4),s);self.assertIn(dict(op='assert_life',player=0,value=24),s);self.assertEqual(2,sum(x['op']=='bind_permanent_copy' for x in s));self.assertFalse(any('token' in x.get('state',[]) for x in c['setup']))
 def test_actual_target_departure_and_hexproof_retain_paid_cost_no_gain(self):
  for cid in m.KINDS:
   for v in ('target_removed_0','target_hexproof_0'):
    s=self.variant(cid,v)['steps'];self.assertIn(dict(op='cast_response',ref='response',value=1),s);self.assertIn(dict(op='assert_life',player=0,value=20),s)
   s=self.variant(cid,'countered_0')['steps'];self.assertIn(dict(op='cast_response',ref='response',value=1),s);self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='graveyard',index=cid,value=1),s)
 def test_any_target_planeswalker_is_paid_before_counter_observer(self):
  for cid in (1588,6227,14566):
   s=self.variant(cid,'walker_0')['steps'];i=s.index(dict(op='cast',ref='victim',value=1));self.assertTrue(all(j>i for j,x in enumerate(s) if x['op']=='assert_counter'));self.assertIn(dict(op='advance_scheduled_turn',value=0),s);self.assertIn(dict(op='assert_counter',ref='victim',counter_kind='loyalty',value=1),s)
 def test_named_repeat_uses_next_real_source_card_and_new_grave_count(self):
  s=self.variant(8363,'repeat_0')['steps'];self.assertIn(dict(op='bind_hand_copy',ref='source_copy',player=0,index=0,value=8363),s);self.assertIn(dict(op='cast',ref='source_copy',value=1),s);self.assertIn(dict(op='assert_life',player=0,value=29),s);self.assertIn(dict(op='assert_zone_multiplicity',player=1,zone='graveyard',index=self.rows['Armored Cancrix']['csvid'],value=1),s)
 def test_zero_counts_and_artifact_or_Changeling_scope_keep_legal_casts(self):
  for cid,value in ((1588,0),(1592,0),(6227,0),(8363,1),(14566,0)):
   s=self.variant(cid,'zero_0')['steps'];self.assertIn(dict(op='cast',ref='source',value=1),s);self.assertIn(dict(op='assert_life',player=0,value=20+value),s)
  for cid,v in ((6227,'changeling_0'),(14566,'artifact_only_0'),(1588,'dual_only_0')):self.assertIn(dict(op='assert_life',player=0,value=21),self.variant(cid,v)['steps'])
 def test_overkill_is_actual_damage_not_a_toughness_cap_and_dead_ref_not_inspected(self):
  s=self.variant(1588,'overkill_0')['steps'];self.assertIn(dict(op='assert_life',player=0,value=22),s);self.assertIn(dict(op='assert_zone_multiplicity',player=1,zone='graveyard',index=self.rows['Savannah Lions']['csvid'],value=1),s)
  # Initial live properties are legal; no victim properties follow its settled death.
  i=s.index(dict(op='resolve'));self.assertFalse(any(x['op']=='assert_card' and x.get('ref')=='victim' for x in s[i:]))
 def test_every_mirror_replay_and_failed_fee_is_plain_real_gameplay(self):
  for cid in m.KINDS:
   s=self.variant(cid,'effect_1')['steps'];self.assertIn(dict(op='turn',player=1,value=0),s);self.assertIn(dict(op='choose_target',player=1,ref='victim'),s)
   for v in ('unfunded_0','wrong_color_1'):self.assertIn(dict(op='cast',ref='source',value=0),self.variant(cid,v)['steps'])
   self.assertEqual('assert_recorded_state',self.variant(cid,'replay_0')['steps'][-1]['op'])
   n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==cid)
   for v in m.variants(m.classify(self.o[n],cid)):self.assertFalse(any(x['op'] in {'dispatch_event','create_legacy','reset_death_history','set_counter','set_card_state'} for x in self.variant(cid,v)['steps']))
if __name__=='__main__':unittest.main()
