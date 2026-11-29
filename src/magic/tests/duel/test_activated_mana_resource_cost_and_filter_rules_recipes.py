from pathlib import Path
from copy import deepcopy
import sys,json,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import activated_mana_resource_cost_and_filter_rules_recipes as m
class Guards(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'};cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards']
 def boards(self):
  for n,pin in m.profiles()['sources'].items():
   for k in ('condition','count_changed'):
    for p in (0,1):b=m.Board(pin['registry']['csvid'],n,k,p,self.rows,self.oracle);b.run();yield b
 def test_whole_oracle_required(self):
  for n,p in m.profiles()['sources'].items():
   m.classify(self.oracle[n],p['registry']['csvid']);o=deepcopy(self.oracle[n]);o['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(o,p['registry']['csvid'])
 def test_witness_rebinding_rejected(self):
  r=deepcopy(self.rows);r['Goblin Piker']['csvid']=-1
  with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,r)
 def test_declarations_complete(self):
  for n,p in m.profiles()['sources'].items():
   c=p['registry']['csvid'];d=json.loads(next((HERE/'data/cases/cards'/f'{c//100:03}').glob(f'{c:05}-*.json')).read_bytes())['recipes'][0];m.spec(d,self.oracle[n]);d['variants'].pop()
   with self.assertRaises(ValueError):m.spec(d,self.oracle[n])











 def test_pilot_mana_is_actual_immediate_activation(self):
  for b in self.boards():self.assertTrue(any(s[0]=='activate' and s[1]=='source' for s in b.steps));self.assertFalse({s[0] for s in b.steps}&{'set_life','gain_life','lose_life','deal_damage','set_type','set_color','set_power','set_toughness','set_tapped','set_counter','destroy','attach'});self.assertEqual(b.life,[20,20])
 def test_pilot_fresh_tap_denial_does_not_spend_or_discard(self):
  for b in self.boards():
   if b.csvid in (4402,6906) and b.mode=='count_changed':self.assertEqual(next(s[5] for s in b.steps if s[0]=='activate'),0);self.assertEqual(b.tapped['source'],0);self.assertEqual(b.wallet[b.owner],b.input());self.assertEqual(b.objects['fuel']['zone'],'hand' if b.csvid==4402 else 'battlefield')
 def test_pilot_nontap_filters_and_sacrifice_are_legal_fresh(self):
  for b in self.boards():
   if b.csvid in (7337,18454,6265) or b.csvid in (3280,5643) and b.mode=='count_changed':self.assertFalse(any(s[0]=='advance_turn' for s in b.steps));self.assertEqual(next(s[5] for s in b.steps if s[0]=='activate'),1)
 def test_pilot_real_sacrifice_discard_and_druid_tap_receipts(self):
  for b in self.boards():
   if b.csvid==5643:self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['fuel']['zone'],'graveyard');self.assertEqual(b.wallet[b.owner],[0,3,0,0,0,0])
   if b.csvid==6265:self.assertEqual(b.objects['source' if b.mode=='count_changed' else 'fuel']['zone'],'graveyard');self.assertEqual(b.wallet[b.owner],[0,0,0,0,1,0])
   if b.csvid==5691:self.assertEqual(b.tapped['source'],int(b.mode=='condition'));self.assertEqual(b.tapped['druid'],int(b.mode=='count_changed'));self.assertEqual(b.tapped['foreign_druid'],0)

 def matrix_boards(self):
  for n,pin in m.profiles()['sources'].items():
   for k in m.MATRIX_MODES[pin['registry']['csvid']]:
    for p in (0,1):b=m.Board(pin['registry']['csvid'],n,k,p,self.rows,self.oracle);b.run();yield b
 def test_matrix_no_synthetic_production_or_cost(self):
  for b in self.matrix_boards():self.assertFalse({s[0] for s in b.steps}&{'set_life','gain_life','lose_life','deal_damage','set_type','set_color','set_power','set_toughness','set_counter','set_tapped','destroy','attach','set_special_flags'})
 def test_matrix_all_five_filter_outputs_are_literal(self):
  for b in self.matrix_boards():
   if b.csvid in (7337,18454) and b.mode in ('black','blue','green','red','white'):self.assertEqual(b.output(),({'black':1,'blue':2,'green':3,'red':4,'white':5}[b.mode],1));self.assertEqual(b.wallet[b.owner][b.output()[0]],1)
 def test_matrix_skyshroud_both_clauses_do_not_share_tap_restrictions(self):
  for b in self.matrix_boards():
   if b.csvid==3280 and b.mode in ('fresh','green_tap','white','filter_white_tapped'):self.assertEqual(b.wallet[b.owner][3 if b.mode=='green_tap' else 5 if b.mode!='fresh' else 4],1);self.assertEqual(b.tapped['source'],int(b.mode in ('green_tap','filter_white_tapped')))
 def test_matrix_envoy_retains_own_printed_identity(self):
  for b in self.matrix_boards():
   if b.csvid==18454:self.assertEqual(m.profiles()['sources'][b.name]['oracle']['mana_cost'],'{2}{G}');self.assertEqual((self.oracle[b.name]['power'],self.oracle[b.name]['toughness']),('3','2'));self.assertEqual(b.base_fee(),[1,0,0,1,0,0])
 def test_matrix_true_input_shortages_do_not_consume_resources(self):
  for b in self.matrix_boards():
   if b.mode in ('short_input','wrong_input'):self.assertEqual(next(s[5] for s in reversed(b.steps) if s[0]=='activate' and s[1]=='source'),0);self.assertEqual(b.objects['source']['zone'],'battlefield')
 def test_matrix_generated_mana_is_spent_on_actual_spell(self):
  for b in self.matrix_boards():
   if b.mode in ('spend','cleanup'):self.assertEqual(b.objects['spender']['zone'],'battlefield');self.assertEqual(b.wallet,[list(m.ZERO),list(m.ZERO)]);self.assertTrue(any(s[0]=='cast' and s[1]=='spender' and s[5]==1 for s in b.steps))
 def test_matrix_bog_repeat_retains_pool_and_discards_two_cards(self):
  for b in self.matrix_boards():
   if b.csvid==4402 and b.mode=='repeat':self.assertEqual(b.wallet[b.owner],[0,5,0,0,0,0]);self.assertEqual(b.objects['fuel']['zone'],'graveyard');self.assertEqual(b.objects['fuel2']['zone'],'graveyard');self.assertEqual(b.tapped['untapper'],1)
 def test_matrix_self_sacrifice_and_goblin_costs_are_actual(self):
  for b in self.matrix_boards():
   if b.csvid in (5643,6265) and b.mode=='mature':self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.wallet[b.owner],[0,3,0,0,0,0] if b.csvid==5643 else [0,0,0,0,1,0])
 def test_matrix_artifact_creature_indestructible_and_current_type_costs(self):
  for b in self.matrix_boards():
   if b.csvid==6906 and b.mode in ('artifact_creature_cost','indestructible_cost','type_added'):self.assertEqual(b.objects['fuel']['zone'],'graveyard');self.assertEqual(b.wallet[b.owner],[0,0,0,0,2,0]);self.assertEqual(b.tapped['source'],1)
 def test_matrix_seton_fresh_source_and_other_druid_are_legal(self):
  for b in self.matrix_boards():
   if b.csvid==5691 and b.mode in ('fresh','other_fresh_cost'):self.assertFalse(any(s[0]=='advance_turn' for s in b.steps));self.assertEqual(b.wallet[b.owner],[0,0,0,1,0,0]);self.assertEqual(b.tapped['source' if b.mode=='fresh' else 'druid'],1)
 def test_matrix_mana_abilities_ignore_suppression_and_damping(self):
  for b in self.matrix_boards():
   if b.mode in ('suppression','damping'):self.assertEqual(b.activation_fee(),b.base_fee());self.assertTrue(any(s[0]=='activate' and s[1]=='source' and s[5]==1 for s in b.steps));self.assertEqual(b.objects['modifier']['zone'],'battlefield')
 def test_matrix_heartstone_reduction_keeps_surplus_generic(self):
  for b in self.matrix_boards():
   if b.csvid==18454 and b.mode=='heartstone':self.assertEqual(b.activation_fee(),[0,0,0,1,0,0]);self.assertEqual(b.wallet[b.owner],[1,0,0,0,1,0])
 def test_matrix_ability_counter_has_no_mana_ability_stack_target(self):
  for b in self.matrix_boards():
   if b.mode=='ability_counter_denied':self.assertEqual(b.objects['counter_ability']['zone'],'hand');self.assertTrue(any(s[0]=='cast' and s[1]=='counter_ability' and s[5]==0 for s in b.steps));self.assertEqual(b.wallet[b.foe],[1,0,1,0,0,0])
 def test_matrix_cost_types_and_shroud_are_real_effects(self):
  for b in self.matrix_boards():
   if b.mode=='protected_cost':self.assertEqual(b.objects['shield']['zone'],'graveyard' if b.csvid in (5643,6265,6906) else 'battlefield');self.assertTrue(any(s[0]=='cast' and s[1]=='shield' for s in b.steps))
   if b.mode=='type_removed':self.assertIn('source',b.removed_types);self.assertTrue(any(s[0]=='activate' and s[1]=='typechanger' for s in b.steps))
 def test_matrix_new_controller_gets_output_and_owner_gets_sacrificed_source(self):
  for b in self.matrix_boards():
   if b.mode=='control':self.assertEqual(b.wallet[b.owner],list(m.ZERO));self.assertEqual(b.wallet[b.foe][b.output()[0]],b.output()[1]);self.assertEqual(b.objects['source']['player'],b.owner if b.csvid in (5643,6265) else b.foe)
