"""Self-contained ordinary discovery guards for the six exact positive controls."""
from pathlib import Path
import json,sys,copy,unittest
sys.dont_write_bytecode=True
R=next(p for p in Path(__file__).resolve().parents if(p/'src/magic/tests/duel/generate_cases.py').is_file());D=R/'src/magic/tests/duel'
if str(D) not in sys.path:sys.path.append(str(D))
import targeted_removal_damage_riders_recipes as m
class RemovalDamageControls(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'};cls.o=json.loads((m.PROFILE.parent/'oracle.json').read_bytes())['cards']
 def case(self,cid):
  n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==cid);p=m.classify(self.o[n],cid);d=dict(family=m.FAMILY,version=2,params=p,oracle_text=self.o[n]['oracle_text']);return m.expand(n,cid,d,p,[m.CONTROLS[cid]],self.rows,self.o)[0]
 def matrix(self,cid,v):
  n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==cid);p=m.classify(self.o[n],cid);d=dict(family=m.FAMILY,version=2,params=p,oracle_text=self.o[n]['oracle_text']);return m.expand(n,cid,d,p,[v],self.rows,self.o)[0]
 def test_whole_Oracle_and_registry_changes_rejected(self):
  m.validate_witnesses(self.o,self.rows)
  for n in m.profiles()['sources']:
   o=copy.deepcopy(self.o[n]);o['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(o)
  rows=copy.deepcopy(self.rows);rows['Word of Blasting']['handler']='card_dummy'
  with self.assertRaises(ValueError):m.validate_witnesses(self.o,rows)
 def test_only_six_declared_paid_positive_controls(self):
  for cid in m.KINDS:
   c=self.case(cid);s=c['steps'];self.assertEqual(['effect_0'],m.variants(m.classify(self.o[c['card']]))[:1]);self.assertIn(dict(op='turn',player=0,value=0),s);self.assertIn(dict(op='cast',ref='source',value=1),s);self.assertIn(dict(op='require_card',ref='source',property='in_hand',value=0),s);self.assertIn(dict(op='assert_stack',value=1),s)
 def test_Word_uses_normal_Wall_and_MV_controller_damage(self):
  c=self.case(2163);self.assertEqual('Wall of Roots',next(x['name'] for x in c['setup'] if x['ref']=='victim'));self.assertIn(dict(op='assert_life',player=1,value=18),c['steps']);self.assertFalse(any(x.get('property')=='subtype_Wall' for x in c['steps']))
 def test_Maw_real_independent_target_order(self):
  s=self.case(11993)['steps'];self.assertEqual(['victim','second'],[x['ref'] for x in s if x['op']=='choose_target']);self.assertIn(dict(op='assert_zone_multiplicity',player=1,zone='graveyard',index=self.rows['Armored Cancrix']['csvid'],value=1),s)
 def test_Human_typed_damage_both_sides_and_nonhuman_control(self):
  s=self.case(12252)['steps'];self.assertIn(dict(op='assert_card',ref='surviving_Human',property='damage',value=1),s);self.assertIn(dict(op='assert_card',ref='non_Human',property='damage',value=0),s)
  for p in (0,1):self.assertIn(dict(op='assert_zone_multiplicity',player=p,zone='graveyard',index=self.rows['Elite Vanguard']['csvid'],value=1),s)
 def test_exile_and_condition_have_independent_physical_receipts(self):
  s=self.case(15979)['steps'];self.assertIn(dict(op='assert_zone_multiplicity',player=1,zone='exile',index=self.rows['Bonesplitter']['csvid'],value=1),s);self.assertIn(dict(op='assert_life',player=1,value=18),s)
  c=self.case(16561);self.assertIn('tapped',next(x for x in c['setup'] if x['ref']=='condition')['state']);self.assertIn(dict(op='assert_life',player=1,value=17),c['steps'])
 def test_Star_actual_paid_walker_and_indestructible_damage20(self):
  c=self.case(17544);s=c['steps'];self.assertIn(dict(name='Jace Beleren',ref='walker',player=1,zone='hand'),c['setup']);self.assertLess(s.index(dict(op='cast',ref='walker',value=1)),s.index(dict(op='cast',ref='source',value=1)));self.assertIn(dict(op='assert_counter',ref='walker',counter_kind='loyalty',value=3),s);self.assertIn(dict(op='assert_card',ref='survivor',property='damage',value=20),s);self.assertFalse(any(x['op']=='assert_counter' and x.get('value')==0 for x in s))
 def test_no_synthetic_events_types_counters_or_optional_hints(self):
  for cid in m.KINDS:
   s=self.case(cid)['steps'];self.assertFalse(any(x['op'] in ('set_life','set_counter','set_card_state','dispatch_event','create_legacy','reset_death_history','choose_dialog','choose_regeneration','require_can_cast','assert_unused_choices') for x in s))
 def test_negative_payment_and_type_guards_do_not_force_illegal_targets(self):
  for cid in m.KINDS:
   for v in ('unfunded_0','wrong_color_1','invalid_type_0'):
    s=self.matrix(cid,v)['steps'];self.assertIn(dict(op='cast',ref='source',value=0),s);self.assertIn(dict(op='require_card',ref='source',property='in_hand',value=1),s);self.assertFalse(any(x['op']=='choose_target' for x in s))
 def test_actual_responses_and_partial_Maw_target_legality(self):
  for v,target,grave,hand in (('target_removed_0','victim','Armored Cancrix','Mountain'),('second_removed_0','second','Mountain','Armored Cancrix')):
   s=self.matrix(11993,v)['steps'];self.assertIn(dict(op='choose_target',player=1,ref=target),s);self.assertIn(dict(op='cast_response',ref='response',value=1),s);self.assertIn(dict(op='resolve_response'),s);self.assertIn(dict(op='assert_zone_multiplicity',player=1,zone='graveyard',index=self.rows[grave]['csvid'],value=1),s);self.assertIn(dict(op='assert_zone_multiplicity',player=1,zone='hand',index=self.rows[hand]['csvid'],value=1),s)
  s=self.matrix(17544,'target_hexproof_0')['steps'];self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='battlefield',index=self.rows['Grizzly Bears']['csvid'],value=1),s)
 def test_Safe_Passage_protects_creatures_but_not_planeswalker(self):
  s=self.matrix(17544,'prevention_0')['steps'];self.assertIn(dict(op='assert_zone_multiplicity',player=1,zone='battlefield',index=self.rows['Grizzly Bears']['csvid'],value=1),s);self.assertIn(dict(op='assert_zone_multiplicity',player=1,zone='graveyard',index=self.rows['Jace Beleren']['csvid'],value=1),s);self.assertIn(dict(op='assert_card',ref='survivor',property='damage',value=0),s)
  s=self.matrix(12252,'prevention_0')['steps'];self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='graveyard',index=self.rows['Elite Vanguard']['csvid'],value=1),s);self.assertIn(dict(op='assert_zone_multiplicity',player=1,zone='battlefield',index=self.rows['Elite Vanguard']['csvid'],value=1),s)
 def test_Word_regeneration_control_is_actual_human_same_creature(self):
  c=self.matrix(2163,'regeneration_boundary_0');s=c['steps'];self.assertEqual(0,next(x for x in c['setup'] if x['ref']=='victim')['player']);self.assertLess(s.index(dict(op='cast',ref='wings',value=1)),s.index(dict(op='cast',ref='reg_control',value=1)));self.assertLess(s.index(dict(op='require_card',ref='victim',property='in_play',value=1)),s.index(dict(op='cast',ref='source',value=1)));self.assertFalse(any(x['op'] in ('choose_regeneration','assert_unused_choices') or x.get('property')=='subtype_Wall' for x in s));self.assertIn(dict(op='assert_life',player=0,value=19),s)
 def test_artifact_condition_is_after_actual_destruction_or_response(self):
  for v in ('no_artifact_0','foe_artifact_0','artifact_removed_0','last_artifact_target_0'):
   s=self.matrix(16561,v)['steps'];self.assertIn(dict(op='assert_life',player=1,value=20),s)
  s=self.matrix(16561,'artifact_removed_0')['steps'];self.assertIn(dict(op='choose_target',player=0,ref='condition'),s);self.assertIn(dict(op='cast_response',ref='response',value=1),s)
 def test_owner_controller_movement_and_cleanup_replay_are_independent(self):
  c=self.matrix(15979,'foreign_0');self.assertIn('opponent_owned',next(x for x in c['setup'] if x['ref']=='victim')['state']);s=c['steps'];self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='exile',index=self.rows['Bonesplitter']['csvid'],value=1),s);self.assertIn(dict(op='assert_life',player=1,value=18),s)
  for cid in m.KINDS:
   s=self.matrix(cid,'replay_0')['steps'];self.assertEqual(dict(op='assert_recorded_state'),s[-1]);self.assertIn(dict(op='ai_roundtrip'),s);self.assertIn(dict(op='cleanup'),self.matrix(cid,'cleanup_0')['steps'])
 def test_illegal_Star_target_requires_live_walker_before_dependent_counter(self):
  for v in ('target_removed_0','target_hexproof_0'):
   s=self.matrix(17544,v)['steps'];last=max(i for i,x in enumerate(s) if x['op']=='assert_counter' and x.get('ref')=='walker');self.assertEqual(dict(op='require_card',ref='walker',property='in_play',value=1),s[last-1]);self.assertEqual(dict(op='assert_counter',ref='walker',counter_kind='loyalty',value=3),s[last]);self.assertIn(dict(op='assert_zone_multiplicity',player=1,zone='battlefield',index=self.rows['Jace Beleren']['csvid'],value=1),s)
if __name__=='__main__':unittest.main()
