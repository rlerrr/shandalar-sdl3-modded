
from pathlib import Path
from copy import deepcopy
import sys,json,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import conditional_creature_bonuses_recipes as m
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
 def test_exact_conditional_stats_from_oracle(self):
  for b in self.boards():self.assertEqual(b.stats(),{10129:(2,2),6857:(4,2),10242:(3,2),12653:(2,5)}[b.csvid])
 def test_no_fake_stats_or_equipment_history(self):
  for b in self.boards():self.assertFalse({s[0] for s in b.steps}&{'set_power','set_toughness','set_type','set_counter','set_life','gain_life','deal_damage','destroy','spawn_token','attach','set_special_flags'})
 def test_equipment_is_really_cast_and_activated(self):
  for b in self.boards():
   if b.csvid==6857:self.assertTrue(any(s[0]=='cast' and s[1]=='equipment' for s in b.steps));self.assertTrue(any(s[0]=='activate' and s[1]=='equipment' for s in b.steps));self.assertTrue(b.equipped)
 def test_bant_uses_one_legal_hybrid_path(self):
  for b in self.boards():
   if b.csvid==10242:self.assertEqual(b.cost('source'),[0,0,1,0,0,1]);self.assertEqual(b.oracle[b.name]['mana_cost'],'{G/U}{W}')
 def test_vigilance_has_real_maturity_attack_and_life(self):
  for b in self.boards():
   if b.csvid==12653:self.assertEqual(sum(s[0]=='advance_turn' for s in b.steps),2);self.assertEqual(b.life[b.foe],18);self.assertEqual(b.tapped['source'],0)

 def compound(self,c):
  n=next(n for n,r in self.rows.items() if r['csvid']==c);b=m.Board(c,n,m.EXTRA[c],0,self.rows,self.oracle);b.run();return b
 def test_court_self_artifact_does_not_preserve_departed_bonus(self):
  b=self.compound(10129);self.assertEqual(b.stats(),(1,1));self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertEqual(b.objects['enabler']['zone'],'hand')
 def test_first_strike_is_real_combat_with_zero_source_damage(self):
  for c in (6857,10242):
   b=self.compound(c);self.assertEqual(b.objects['blocker']['zone'],'graveyard');self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertTrue(any(s[0]=='block' and s[1]=='blocker' for s in b.steps));self.assertTrue(any(s[0]=='assert_card' and s[1]=='source' and s[3]=='damage' and s[5]==0 for s in b.steps))
 def test_lost_gate_changes_actual_attack_tap_state(self):
  b=self.compound(12653);self.assertEqual(b.life[b.foe],16);self.assertEqual(b.tapped['source'],1);self.assertEqual(b.objects['enabler']['zone'],'hand');self.assertEqual(sum(s[0]=='attack' and s[1]=='source' for s in b.steps),2)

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
