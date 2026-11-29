
from pathlib import Path
from copy import deepcopy
import sys,json,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import conditional_lifelink_attack_riders_recipes as m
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

 def test_independent_life_receipts_from_real_combat(self):
  for b in self.boards():self.assertEqual(b.life[b.owner],{12540:23,10123:25,6698:20,10828:22,11374:24,14504:23,15088:24,16152:24}[b.csvid]);self.assertTrue(any(s[0]=='combat_damage' for s in b.steps))
 def test_haste_is_actual_fresh_attack(self):
  for b in self.boards():
   if b.csvid in (10123,16152):self.assertFalse(any(s[0]=='advance_turn' for s in b.steps));self.assertTrue(any(s[0]=='attack' for s in b.steps))
 def test_equipment_is_paid_and_leonin_printed_base_is_one_three(self):
  for b in self.boards():
   if b.csvid in (6698,11374):self.assertTrue(any(s[0]=='activate' and s[1]=='equipment' for s in b.steps));self.assertEqual(b.stats(),(4,4) if b.csvid==6698 else (4,2))
 def test_arctic_real_white_activation_after_maturity(self):
  for b in self.boards():
   if b.csvid==12540:self.assertTrue(any(s[0]=='activate' and s[1]=='source' for s in b.steps));self.assertEqual(b.stats(),(3,2));self.assertEqual(b.wallet,[[0]*6,[0]*6])
 def test_no_fake_keyword_history_or_effect(self):
  for b in self.boards():self.assertFalse({s[0] for s in b.steps}&{'set_power','set_toughness','set_type','set_color','set_counter','set_life','deal_damage','destroy','attach','set_special_flags'})

 def matrix_boards(self):
  for n,pin in m.profiles()['sources'].items():
   for k in m.MATRIX_MODES[pin['registry']['csvid']]:
    for seat in (0,1):
     b=m.Board(pin['registry']['csvid'],n,k,seat,self.rows,self.oracle);b.run();yield b
 def test_no_synthetic_state_or_history(self):
  for b in self.matrix_boards():self.assertFalse({s[0] for s in b.steps}&{'set_power','set_toughness','set_type','set_color','set_counter','set_life','deal_damage','destroy','attach','set_special_flags'})
 def test_stolen_knight_has_actual_confiscate_as_own_enchantment(self):
  for b in self.matrix_boards():
   if b.csvid==15088 and b.mode=='source_control_damage':self.assertEqual(b.life[b.foe],24);self.assertEqual(b.objects['theft']['zone'],'graveyard');self.assertTrue(any(s[0]=='cast' and s[1]=='bite' for s in b.steps))
 def test_arctic_missing_plains_does_not_prevent_paid_lifelink(self):
  for b in self.matrix_boards():
   if b.mode in ('ability_no_plains','ability_pending_remove'):self.assertFalse(b.plains());self.assertEqual(b.stats(),(2,1));self.assertEqual(b.life[b.owner],22)
 def test_arctic_repeat_does_not_duplicate_lifelink_and_expiry_removes_it(self):
  for b in self.matrix_boards():
   if b.mode=='ability_repeat':self.assertEqual(b.life[b.owner],23);self.assertEqual(sum(s[0]=='activate' and s[1]=='source' for s in b.steps),2)
   if b.mode in ('ability_expiry','ability_fresh','ability_other_turn'):self.assertEqual(b.life[b.owner],20);self.assertFalse(b.active_lifelink)
 def test_equipment_move_loses_and_restores_conditional_keywords(self):
  for b in self.matrix_boards():
   if b.mode=='equip_other':self.assertFalse(b.equipped);self.assertFalse(b.lifelink());self.assertFalse(b.vigilance())
   if b.mode=='equip_move_back':self.assertTrue(b.equipped);self.assertEqual(b.stats(),(4,4) if b.csvid==6698 else (4,2))
 def test_true_owner_preserved_outside_battlefield(self):
  for b in self.matrix_boards():
   for r,o in b.objects.items():
    if o['zone'] not in ('battlefield','stack'):self.assertEqual(o['player'],b.owners[r])
 def test_real_scarcity_for_arctic_negative_fee(self):
  for b in self.matrix_boards():
   if b.mode in ('ability_short','ability_wrong_color'):self.assertEqual(next(s[4] for s in b.setup if s[0]=='enabler'),1);self.assertTrue(any(s[0]=='activate' and s[5]==0 for s in b.steps))
 def test_printed_markov_lifelink_survives_absent_other_vampire(self):
  for b in self.matrix_boards():
   if b.csvid==16152 and b.mode in ('mature_no_other','other_foreign'):self.assertFalse(b.other_vampire());self.assertTrue(b.lifelink());self.assertEqual(b.life[b.owner],24)

 def test_flying_blocker_is_legal_and_survives_arctic(self):
  for b in self.matrix_boards():
   if b.csvid==12540 and b.mode=='lifelink_blocked':self.assertEqual(b.objects['wall']['name'],'Wall of Tanglecord');self.assertTrue(any(s[0]=='activate' and s[1]=='wall' for s in b.steps));self.assertGreater(int(b.oracle['Wall of Tanglecord']['toughness']),b.stats()[0])
 def test_expiry_returns_through_actual_turns_to_first_main(self):
  for b in self.matrix_boards():
   if b.mode=='ability_expiry':self.assertEqual(sum(s[0]=='advance_turn' for s in b.steps),4);self.assertFalse(b.active_lifelink);self.assertEqual(b.life[b.owner],20)
