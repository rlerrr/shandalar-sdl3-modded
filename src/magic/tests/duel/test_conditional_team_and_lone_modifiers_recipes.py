
from pathlib import Path
from copy import deepcopy
import sys,json,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import conditional_team_and_lone_modifiers_recipes as m
class Guards(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'};cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards']
 def boards(self):
  for n,pin in m.profiles()['sources'].items():
   for p in (0,1):
    b=m.Board(pin['registry']['csvid'],n,'condition',p,self.rows,self.oracle);b.run();yield b
 def test_whole_oracle_required(self):
  for n,p in m.profiles()['sources'].items():
   m.classify(self.oracle[n],p['registry']['csvid']);o=deepcopy(self.oracle[n]);o['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(o,p['registry']['csvid'])
 def test_witness_rebinding_rejected(self):
  r=deepcopy(self.rows);r['Forest']['csvid']=-1
  with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,r)
 def test_declarations_complete(self):
  for n,p in m.profiles()['sources'].items():
   c=p['registry']['csvid'];d=json.loads(next((HERE/'data/cases/cards'/f'{c//100:03}').glob(f'{c:05}-*.json')).read_bytes())['recipes'][0];m.spec(d,self.oracle[n]);d['variants'].pop()
   with self.assertRaises(ValueError):m.spec(d,self.oracle[n])

 def test_independent_recipient_stats(self):
  for b in self.boards():self.assertEqual(b.stats('bear'),{12398:(5,3),14879:(4,2),11624:(5,2),15695:(2,2)}[b.csvid])
 def test_exact_actual_thresholds(self):
  for b in self.boards():
   if b.csvid==11624:self.assertEqual(b.count(b.owner,'Artifact'),3);self.assertEqual(b.stats('source'),(8,4))
   if b.csvid==15695:self.assertEqual(b.count(b.owner,'Land'),6);self.assertEqual(b.stats('source'),(4,5))
 def test_actual_combat_and_animations(self):
  for n,pin in m.profiles()['sources'].items():
   for seat in (0,1):
    b=m.Board(pin['registry']['csvid'],n,'combat',seat,self.rows,self.oracle);b.run();self.assertTrue(any(s[0]=='combat_damage' for s in b.steps))
    if b.csvid==15695:self.assertEqual(b.stats('land0'),(4,4));self.assertEqual(b.stats('foreignland'),(2,2));self.assertEqual(b.tapped['source'],0);self.assertEqual(b.tapped['land0'],1)
 def test_lifelink_gained_from_real_blocked_damage(self):
  for n,pin in m.profiles()['sources'].items():
   if pin['registry']['csvid'] in m.LONE:
    b=m.Board(pin['registry']['csvid'],n,'combat',0,self.rows,self.oracle);b.run();self.assertEqual(b.life[b.owner],25 if b.csvid==12398 else 24)
 def test_no_synthetic_state_or_history(self):
  for b in self.boards():self.assertFalse({s[0] for s in b.steps}&{'set_power','set_toughness','set_type','set_color','set_counter','set_life','deal_damage','destroy','attach','set_special_flags'})

 def matrix_boards(self):
  for n,pin in m.profiles()['sources'].items():
   for k in m.FULL_MODES[pin['registry']['csvid']]:
    for seat in (0,1):
     b=m.Board(pin['registry']['csvid'],n,k,seat,self.rows,self.oracle);b.run();yield b
 def test_no_synthetic_state_in_matrix(self):
  for b in self.matrix_boards():self.assertFalse({s[0] for s in b.steps}&{'set_power','set_toughness','set_type','set_color','set_counter','set_life','deal_damage','destroy','attach','set_special_flags'})
 def test_multiple_lifelink_does_not_multiply_damage_life(self):
  for b in self.matrix_boards():
   if b.csvid in m.LONE and b.mode=='multiple_sources':self.assertEqual(b.life[b.owner],28 if b.csvid==12398 else 26)
 def test_multiple_sylvan_self_and_land_layers_are_distinct(self):
  for b in self.matrix_boards():
   if b.csvid==15695 and b.mode=='multiple_sources':self.assertEqual(b.stats('source'),(4,5));self.assertEqual(b.stats('source2'),(4,5));self.assertEqual(b.stats('land0'),(6,6));self.assertEqual(b.stats('bear'),(2,2))
 def test_real_threshold_resources_added(self):
  for b in self.matrix_boards():
   if b.mode=='artifact_added':self.assertEqual(b.count(b.owner,'Artifact'),3);self.assertEqual(b.stats('source'),(8,4))
   if b.mode=='land_added':self.assertEqual(b.count(b.owner,'Land'),6);self.assertEqual(b.stats('source'),(4,5))
 def test_real_exactly_one_transition(self):
  for b in self.matrix_boards():
   if b.mode in ('one_to_two','two_to_one'):self.assertEqual(b.count(b.owner,'Creature'),2 if b.mode=='one_to_two' else 1);self.assertEqual(bool(b.effects('bear')),b.mode=='two_to_one')
 def test_source_self_artifact_expires_through_actual_cleanup(self):
  for b in self.matrix_boards():
   if b.mode=='self_artifact':self.assertFalse(b.source_artifact);self.assertEqual(b.count(b.owner,'Artifact'),2);self.assertEqual(b.stats('source'),(5,4));self.assertTrue(any(s[0]=='activate' and s[1]=='coating' for s in b.steps))
 def test_animation_cleanup_returns_to_lands(self):
  for b in self.matrix_boards():
   if b.mode=='animation_cleanup':self.assertFalse(b.animated);self.assertEqual(b.stats('source'),(4,5));self.assertFalse(b.is_creature('land0'))
 def test_true_owner_restored_outside_battlefield(self):
  for b in self.matrix_boards():
   for r,o in b.objects.items():
    if o['zone'] not in ('battlefield','stack'):self.assertEqual(o['player'],b.owners[r])
