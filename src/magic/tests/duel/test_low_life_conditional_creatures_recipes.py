
from pathlib import Path
from copy import deepcopy
import sys,json,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import low_life_conditional_creatures_recipes as m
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

 def test_independent_source_stats_and_other_exclusion(self):
  for b in self.boards():self.assertEqual(b.stats('source'),{12186:(1,4),12287:(4,5),10558:(3,2),10824:(4,2)}[b.csvid]);self.assertEqual(b.stats('bear'),(3,6) if b.csvid==12186 else (2,2))
 def test_life_is_established_by_actual_spells(self):
  for b in self.boards():self.assertEqual(b.life[b.owner],5 if b.csvid in m.FATEFUL else 20);self.assertEqual(b.life[b.foe],20 if b.csvid in m.FATEFUL else 10);self.assertGreater(sum(s[0]=='cast' for s in b.steps),1)
 def test_actual_combat_keyword_receipts(self):
  for n,pin in m.profiles()['sources'].items():
   for seat in (0,1):
    b=m.Board(pin['registry']['csvid'],n,'combat',seat,self.rows,self.oracle);b.run();self.assertTrue(any(s[0]=='combat_damage' for s in b.steps))
    if b.csvid==12287:self.assertEqual(b.tapped['source'],0);self.assertEqual(b.tapped['bear'],0)
    if b.csvid==10558:self.assertTrue(any(s[0]=='block' and s[5]==0 for s in b.steps));self.assertEqual(b.life[b.foe],7)
 def test_no_synthetic_rules_or_life(self):
  for b in self.boards():self.assertFalse({s[0] for s in b.steps}&{'set_power','set_toughness','set_type','set_color','set_counter','set_life','gain_life','lose_life','deal_damage','destroy','attach','set_special_flags'})
 def test_exact_printed_five_cost_for_village(self):
  for b in self.boards():
   if b.csvid==12287:self.assertEqual(b.cost('source'),[4,0,0,1,0,0]);self.assertEqual(b.oracle[b.name]['toughness'],'5')

 def matrix_boards(self):
  for n,pin in m.profiles()['sources'].items():
   for k in m.FULL_MODES[pin['registry']['csvid']]:
    for seat in (0,1):
     b=m.Board(pin['registry']['csvid'],n,k,seat,self.rows,self.oracle);b.run();yield b
 def test_no_synthetic_state_in_matrix(self):
  for b in self.matrix_boards():self.assertFalse({s[0] for s in b.steps}&{'set_power','set_toughness','set_type','set_color','set_counter','set_life','gain_life','lose_life','deal_damage','destroy','attach','set_special_flags'})
 def test_multiple_ironwrights_exclude_only_themselves(self):
  for b in self.matrix_boards():
   if b.csvid==12186 and b.mode=='multiple_sources':self.assertEqual(b.stats('source'),(2,8));self.assertEqual(b.stats('source2'),(2,8));self.assertEqual(b.stats('bear'),(4,10))
 def test_actual_life_gain_can_kill_wounded_buff_recipient(self):
  for b in self.matrix_boards():
   if b.mode=='damage_then_gain':self.assertEqual(b.life[b.owner],10);self.assertEqual(b.objects['bear']['zone'],'graveyard');self.assertTrue(any(s[0]=='cast' and s[1]=='wound' for s in b.steps))
 def test_source_removed_removes_other_vigilance(self):
  for b in self.matrix_boards():
   if b.mode=='source_removed':self.assertEqual(b.objects['source']['zone'],'hand');self.assertEqual(b.tapped['bear'],1);self.assertEqual(b.life[b.foe],18)
 def test_real_red_recolor_changes_intimidate_sharing(self):
  for b in self.matrix_boards():
   if b.mode=='recolor_red':self.assertEqual(b.source_colors,{'R'});self.assertTrue(any(s[0]=='cast' and s[1]=='lace' for s in b.steps));self.assertTrue(any(s[0]=='block' and s[5]==1 for s in b.steps));self.assertEqual(b.objects['source']['zone'],'graveyard')
 def test_artifact_and_shared_black_blocks_are_real(self):
  for b in self.matrix_boards():
   if b.mode in ('artifact_block','black_block'):self.assertTrue(any(s[0]=='block' and s[5]==1 for s in b.steps));self.assertEqual(b.objects['enemy']['zone'],'graveyard')
 def test_life_threshold_loss_and_restoration_change_vigilance(self):
  for b in self.matrix_boards():
   if b.csvid==12287 and b.mode in ('keyword_lost','keyword_restored'):self.assertEqual(b.tapped['source'],0);self.assertEqual(b.tapped['bear'],int(b.mode=='keyword_lost'))
 def test_true_owner_preserved(self):
  for b in self.matrix_boards():
   for r,o in b.objects.items():
    if o['zone'] not in ('battlefield','stack'):self.assertEqual(o['player'],b.owners[r])
