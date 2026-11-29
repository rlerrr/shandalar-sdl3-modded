
from pathlib import Path
from copy import deepcopy
import sys,json,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import multicolor_blade_conditions_recipes as m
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
 def test_hybrid_path_comes_from_pinned_symbols(self):
  for b in self.boards():self.assertEqual(b.cost('source'),{10285:[0,1,1,0,0,0],10294:[0,1,0,0,1,0],10322:[0,0,0,1,1,0]}[b.csvid]);self.assertEqual(b.wallet[b.owner],[0]*6)
 def test_another_own_multicolor_is_a_real_separate_permanent(self):
  for b in self.boards():self.assertEqual(b.stats(),(3,2));self.assertEqual(b.objects['enabler']['player'],b.owner);self.assertGreater(len(b.oracle['Rhox War Monk']['colors']),1)
 def test_jund_haste_is_actual_fresh_attack(self):
  for b in self.boards():
   if b.csvid==10294:self.assertTrue(any(s[0]=='attack' and s[1]=='source' for s in b.steps));self.assertFalse(any(s[0]=='advance_turn' for s in b.steps));self.assertEqual(b.life[b.foe],17)
 def test_no_illegal_shroud_target_or_fake_history(self):
  for b in self.boards():self.assertFalse({s[0] for s in b.steps}&{'set_power','set_toughness','set_type','set_counter','set_life','deal_damage','attach','set_special_flags'});self.assertFalse(any(s[0]=='choose_target' and s[1]=='source' for s in b.steps))
 def test_sources_really_cast(self):
  for b in self.boards():self.assertEqual(sum(s[0]=='cast' and s[1]=='source' for s in b.steps),1);self.assertEqual(list(map(len,b.library)),[3,3])

 def matrix_boards(self):
  for name,pin in m.profiles()['sources'].items():
   for mode in m._MATRIX_MODES[pin['registry']['csvid']]:
    for seat in (0,1):
     b=m.Board(pin['registry']['csvid'],name,mode,seat,self.rows,self.oracle);b.run();yield b
 def test_matrices_use_no_synthetic_rules_or_history(self):
  for b in self.matrix_boards():self.assertFalse({s[0] for s in b.steps}&{'set_power','set_toughness','set_type','set_counter','set_life','gain_life','deal_damage','destroy','spawn_token','attach','set_special_flags'})
 def test_alternate_hybrid_is_other_printed_symbol(self):
  colors={'B':1,'U':2,'G':3,'R':4,'W':5}
  for b in self.matrix_boards():
   if b.mode=='alternate_hybrid':
    cost=b.oracle[b.name]['mana_cost'];a,z=cost[1],cost[3];self.assertEqual(b.cost('source')[colors[a]],0);self.assertEqual(b.cost('source')[colors[z]],1);self.assertEqual(sum(b.cost('source')),2)
 def test_shroud_has_real_flash_response_and_monocolor_contrast(self):
  for b in self.matrix_boards():
   if b.mode in ('shroud_late','shroud_mono'):
    self.assertTrue(any(s[0]=='cast_response' and s[1]=='flash' for s in b.steps));self.assertEqual(b.objects['source']['zone'],'battlefield' if b.mode=='shroud_late' else 'graveyard')
 def test_real_answers_preserve_the_true_owner(self):
  for b in self.matrix_boards():
   for r,o in b.objects.items():
    if o['zone'] not in ('battlefield','stack'):self.assertEqual(o['player'],b.owners[r])
 def test_negative_fees_have_actual_failed_admission(self):
  for b in self.matrix_boards():
   if b.mode.startswith('short_'):self.assertTrue(any(s[0]=='cast' and s[1]=='source' and s[5]==0 for s in b.steps));self.assertEqual(b.objects['source']['zone'],'hand')
 def test_combat_conditions_have_actual_block_and_damage(self):
  for b in self.matrix_boards():
   if b.mode.startswith(('keyword','deathtouch')):self.assertTrue(any(s[0]=='block' for s in b.steps));self.assertTrue(any(s[0]=='combat_damage' for s in b.steps))
