from pathlib import Path
from copy import deepcopy
import sys,json,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import negative_counter_entry_activations_recipes as m
class NegativeCounterGuards(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'};cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards']
 def boards(self):
  for n,pin in m.profiles()['sources'].items():
   for p in (0,1):
    b=m.Board(pin['registry']['csvid'],n,'paid_activate',p,self.rows,self.oracle);b.run();yield b
 def test_whole_oracle_required(self):
  for n,p in m.profiles()['sources'].items():
   m.classify(self.oracle[n],p['registry']['csvid']);o=deepcopy(self.oracle[n]);o['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(o,p['registry']['csvid'])
 def test_witness_rebinding_rejected(self):
  r=deepcopy(self.rows);r['Hill Giant']['csvid']=-1
  with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,r)
 def test_complete_source_specific_declarations(self):
  for n,p in m.profiles()['sources'].items():
   c=p['registry']['csvid'];homes=list((HERE/'data/cases/cards'/f'{c//100:03}').glob(f'{c:05}-*.json'));self.assertEqual(len(homes),1);d=json.loads(homes[0].read_bytes())['recipes'][0];m.spec(d,self.oracle[n]);bad=deepcopy(d);bad['variants'].pop()
   with self.assertRaises(ValueError):m.spec(bad,self.oracle[n])
 def test_chainbreaker_uses_real_future_untap_and_counter_effect(self):
  for b in self.boards():
   if b.csvid==9495:self.assertGreaterEqual(sum(s[0]=='advance_turn' for s in b.steps),2);self.assertEqual(b.minus['source'],1);self.assertEqual(b.tapped['source'],1)
 def test_other_counter_removal_is_a_cost_without_tapping(self):
  for b in self.boards():
   if b.csvid!=9495:self.assertEqual(b.minus['source'],m.INITIAL[b.csvid]-1);self.assertEqual(b.tapped['source'],0)
 def test_no_synthetic_counters_damage_or_life(self):
  for b in self.boards():self.assertFalse({s[0] for s in b.steps}&{'set_life','gain_life','deal_damage','set_counter','destroy','spawn_token'})

 def matrix_boards(self):
  for n,pin in m.profiles()['sources'].items():
   for v in m.variants({'csvid':pin['registry']['csvid']}):
    k,p=v.rsplit('_',1);b=m.Board(pin['registry']['csvid'],n,k,int(p),self.rows,self.oracle);b.run();yield b
 def test_counterless_and_another_target_expectations_are_not_rewritten(self):
  for b in self.matrix_boards():
   if b.mode in ('counterless_target','self_target_illegal'):
    s=next(s for s in b.steps if s[0]=='probe_activation_target');self.assertEqual(s[5],1 if b.mode=='counterless_target' else 0);self.assertEqual(s[2],'target' if b.mode=='counterless_target' else 'source');self.assertEqual(b.minus['target'],0)
 def test_tap_requirement_and_untapped_counter_costs_are_distinct(self):
  for b in self.matrix_boards():
   if b.mode=='fresh_denied':self.assertEqual(b.minus['source'],2);self.assertTrue(any(s[0]=='activate' and s[5]==0 for s in b.steps))
   if b.mode=='deplete':self.assertEqual(b.minus['source'],0)
 def test_actual_countered_and_removed_sources_are_absent(self):
  for b in self.matrix_boards():
   if b.mode in ('countered','removed','source_removed_pending'):self.assertEqual(b.objects['source']['zone'],'graveyard')
 def test_real_foreign_counter_is_created_by_a_paid_spell(self):
  for b in self.matrix_boards():
   if b.csvid==9495 and b.mode in ('foreign_counter','source_removed_pending'):
    self.assertTrue(any(s[0]=='cast' and s[1]=='wound' for s in b.steps));self.assertEqual(b.minus['target'],0);self.assertEqual(b.objects['wound']['zone'],'graveyard')
 def test_printed_flying_uses_real_attack_and_denied_ground_block(self):
  for b in self.matrix_boards():
   if b.mode in ('flying','tapped_activate'):self.assertTrue(any(s[0]=='attack' for s in b.steps));self.assertTrue(any(s[0]=='block' and s[5]==0 for s in b.steps));self.assertTrue(any(s[0]=='combat_damage' for s in b.steps))
 def test_no_synthetic_counters_damage_or_life_in_matrix(self):
  for b in self.matrix_boards():self.assertFalse({s[0] for s in b.steps}&{'set_life','gain_life','deal_damage','set_counter','destroy','spawn_token'})
