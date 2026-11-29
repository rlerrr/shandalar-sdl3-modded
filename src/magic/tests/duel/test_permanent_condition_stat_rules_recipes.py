
from pathlib import Path
from copy import deepcopy
import sys,json,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import permanent_condition_stat_rules_recipes as m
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

 def test_exact_condition_bonuses(self):
  expected={10795:(2,3),1326:(3,3),14521:(3,2),14167:(5,3),16345:(3,2),16382:(3,1),16416:(2,3),18926:(2,2)}
  for b in self.boards():self.assertEqual(b.stats(),expected[b.csvid])
 def test_sources_actually_cast(self):
  for b in self.boards():self.assertEqual(sum(s[0]=='cast' and s[1]=='source' for s in b.steps),1);self.assertEqual(b.wallet,[[0]*6,[0]*6])
 def compound(self):
  for n,pin in m.profiles()['sources'].items():
   if pin['registry']['csvid'] in (14521,14167,16345,16382):
    for seat in (0,1):
     b=m.Board(pin['registry']['csvid'],n,'keyword_transport',seat,self.rows,self.oracle);b.run();yield b
 def test_real_combat_not_synthetic_keywords(self):
  for b in self.compound():self.assertTrue(any(s[0]=='combat_damage' for s in b.steps));self.assertFalse({s[0] for s in b.steps}&{'set_power','set_toughness','set_type','set_counter','set_life','deal_damage','destroy','attach','set_special_flags'})
 def test_trample_requires_actual_blocker_removal_and_still_blocked(self):
  for b in self.compound():
   if b.csvid==14167:self.assertTrue(any(s[0]=='cast' and s[1]=='kill' for s in b.steps));self.assertEqual(sum(s[0]=='require_card' and s[3]=='blocked' and s[5]==1 for s in b.steps),2);self.assertEqual(b.life[b.foe],15)
 def test_nacatl_has_two_distinct_real_land_enablers(self):
  for b in self.boards():
   if b.csvid==1326:self.assertEqual({b.objects[r]['name'] for r in ('enabler','enabler2')},{'Mountain','Plains'})

 def matrix_boards(self):
  for n,pin in m.profiles()['sources'].items():
   for k in m.MATRIX_MODES[pin['registry']['csvid']]:
    for seat in (0,1):
     b=m.Board(pin['registry']['csvid'],n,k,seat,self.rows,self.oracle);b.run();yield b
 def test_no_synthetic_rule_state_or_history(self):
  for b in self.matrix_boards():self.assertFalse({s[0] for s in b.steps}&{'set_power','set_toughness','set_type','set_color','set_counter','set_life','deal_damage','destroy','attach','set_special_flags'})
 def test_self_artifact_requires_actual_activation_and_bounce_then_cleanup(self):
  for b in self.matrix_boards():
   if b.mode=='self_artifact_expiry':
    self.assertTrue(any(s[0]=='activate' and s[1]=='coating' for s in b.steps));self.assertEqual(b.objects['coating']['zone'],'hand');self.assertFalse(b.source_artifact);self.assertFalse(b.enabled());self.assertTrue(any(s[0]=='cleanup' for s in b.steps))
 def test_nacatl_dual_type_is_one_permanent_two_clauses(self):
  for b in self.matrix_boards():
   if b.csvid==1326 and b.mode=='dual_plateau':self.assertEqual(b.stats(),(3,3));self.assertEqual(b.objects['enabler']['name'],'Plateau');self.assertNotIn('enabler2',b.objects)
 def test_white_source_condition_persists_after_real_cleanup(self):
  for b in self.matrix_boards():
   if b.mode in ('self_white','self_white_cleanup'):self.assertTrue(b.source_white);self.assertTrue(b.enabled());self.assertEqual(b.objects['lace']['zone'],'graveyard');self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertEqual(b.objects['blocker']['zone'],'graveyard')
 def test_foreign_and_wrong_kind_are_not_enablers(self):
  for b in self.matrix_boards():
   if b.mode in ('foreign','wrong_kind','enabler_hand','enabler_grave','mana_land_colorless'):self.assertFalse(b.enabled())
 def test_counter_layer_survives_condition_change_and_cleanup(self):
  for b in self.matrix_boards():
   if b.mode=='counter_layer':self.assertEqual(b.counter_bonus,1);self.assertEqual(b.pump_bonus,0);self.assertTrue(b.enabled())
 def test_short_fee_admission_preserves_physical_hand(self):
  for b in self.matrix_boards():
   if b.mode.startswith('short_'):self.assertEqual(b.objects['source']['zone'],'hand');self.assertTrue(any(s[0]=='cast' and s[5]==0 for s in b.steps))
 def test_true_owner_restored_outside_battlefield(self):
  for b in self.matrix_boards():
   for r,o in b.objects.items():
    if o['zone'] not in ('battlefield','stack'):self.assertEqual(o['player'],b.owners[r])
