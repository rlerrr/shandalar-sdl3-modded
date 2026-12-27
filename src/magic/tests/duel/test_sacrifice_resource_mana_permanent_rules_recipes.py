from pathlib import Path
from copy import deepcopy
import sys,json,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import sacrifice_resource_mana_permanent_rules_recipes as m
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












 def test_actual_activation_no_synthetic_effects(self):
  for b in self.boards():self.assertTrue(any(s[0]=='activate' and s[1]=='source' and s[5]==1 for s in b.steps));self.assertFalse({s[0] for s in b.steps}&{'set_life','gain_life','lose_life','deal_damage','set_type','set_color','set_power','set_toughness','set_tapped','set_counter','destroy','attach'});self.assertEqual(b.life,[20,20])
 def test_forest_cost_and_independent_source_stats(self):
  for b in self.boards():
   if b.csvid in (2059,6389):self.assertEqual(b.objects['fuel']['zone'],'graveyard');self.assertEqual(b.objects['foreign_forest']['zone'],'battlefield');self.assertEqual(b.objects['wrong_land']['zone'],'battlefield');self.assertEqual(b.tapped['source'],1);self.assertEqual(sum(b.wallet[b.owner]),3);self.assertEqual(b.oracle[b.name]['power'],'1' if b.csvid==2059 else '3')
 def test_artifact_self_and_other_creature_cost(self):
  for b in self.boards():
   if b.csvid==7078:self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['own']['zone'],'battlefield');self.assertEqual(b.wallet[b.owner],[2,0,0,0,0,0])
   if b.csvid==5057:self.assertEqual(b.objects['own']['zone'],'graveyard');self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertEqual(b.objects['foe']['zone'],'battlefield')
 def test_hybrid_payments_and_mixed_outputs(self):
  for b in self.boards():
   if b.csvid==8158:self.assertEqual(b.cost('source'),[0,0,0,0,1,0] if b.mode=='condition' else [0,0,0,1,0,0]);self.assertEqual(b.objects['source']['zone'],'graveyard')
   if b.csvid in (2059,6389) and b.mode=='count_changed':self.assertEqual(b.wallet[b.owner],[0,0,0,2,1,0])

 def matrix_boards(self):
  for n,pin in m.profiles()['sources'].items():
   c=pin['registry']['csvid']
   for k in m.MATRIX_MODES[c]:
    for p in m.seats(c,k):b=m.Board(c,n,k,p,self.rows,self.oracle);b.run();yield b
 def test_matrix_has_no_synthetic_costs_or_mana_production(self):
  for b in self.matrix_boards():self.assertFalse({s[0] for s in b.steps}&{'set_life','gain_life','lose_life','deal_damage','set_type','set_color','set_power','set_toughness','set_counter','set_tapped','destroy','attach','set_special_flags'})
 def test_matrix_five_outputs_and_mixed_red_green_are_independent(self):
  for b in self.matrix_boards():
   if b.csvid in m.ANY_COLOR and b.mode in ('black','blue','green','red','white'):self.assertEqual(sum(b.output()),2 if b.csvid==1805 else 1);self.assertEqual(b.output()[{'black':1,'blue':2,'green':3,'red':4,'white':5}[b.mode]],sum(b.output()))
   if b.csvid in m.WOODS and b.mode in ('all_green','two_red_one_green','one_red_two_green'):self.assertEqual(sum(b.output()),3);self.assertEqual(b.output()[3],3 if b.mode=='all_green' else 1 if b.mode=='two_red_one_green' else 2)
 def test_matrix_woods_keep_distinct_casting_identity(self):
  for b in self.matrix_boards():
   if b.csvid in m.WOODS:self.assertEqual((b.oracle[b.name]['mana_cost'],b.oracle[b.name]['power'],b.oracle[b.name]['toughness']),('{R}','1','1') if b.csvid==2059 else ('{3}{R}','3','3'));self.assertEqual(b.base_fee(),list(m.ZERO))
 def test_matrix_input_shortages_do_not_consume_source(self):
  for b in self.matrix_boards():
   if b.mode in ('short_input','wrong_input'):self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertEqual(next(s[5] for s in reversed(b.steps) if s[0]=='activate' and s[1]=='source'),0)
 def test_matrix_real_generated_mana_pays_real_spells(self):
  for b in self.matrix_boards():
   if b.mode in ('spend','cleanup','repeat_spend'):self.assertEqual(b.objects['spender']['zone'],'battlefield');self.assertTrue(any(s[0]=='cast' and s[1]=='spender' and s[5]==1 for s in b.steps))
   if b.mode=='cleanup':self.assertEqual(b.wallet,[list(m.ZERO),list(m.ZERO)])
 def test_matrix_noncreature_tap_cost_is_legal_fresh(self):
  for b in self.matrix_boards():
   if b.csvid in (1423,1805) and b.mode=='fresh':self.assertFalse(any(s[0]=='advance_turn' for s in b.steps));self.assertEqual(b.objects['source']['zone'],'graveyard')
 def test_matrix_animated_fresh_tap_cost_is_illegal(self):
  for b in self.matrix_boards():
   if b.csvid==1805 and b.mode=='animated_fresh':self.assertTrue(b.animated);self.assertEqual(b.stats(),(2,2));self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertEqual(b.wallet[b.owner],[1,0,0,0,0,0])
   if b.csvid==1423 and b.mode=='animated_zero_dies':self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.wallet[b.owner],list(m.ZERO))
 def test_matrix_non_tap_sources_work_while_tapped(self):
  for b in self.matrix_boards():
   if b.csvid in (7078,5057,16013,8158) and b.mode=='tapped':self.assertEqual(sum(b.wallet[b.owner]),sum(b.output()));self.assertTrue(any(s[0]=='activate' and s[1]=='tapper' for s in b.steps))
 def test_matrix_foreign_or_missing_costs_do_not_qualify(self):
  for b in self.matrix_boards():
   if b.mode in ('empty_cost','foreign_cost','nonmatching_cost'):self.assertEqual(b.wallet[b.owner],list(m.ZERO));self.assertEqual(b.objects['source']['zone'],'battlefield')
 def test_matrix_current_forest_type_is_removed_and_restored_by_real_spells(self):
  for b in self.matrix_boards():
   if b.mode=='type_removed':self.assertEqual(b.land_types['fuel'],{'Island'});self.assertEqual(b.objects['fuel']['zone'],'battlefield');self.assertEqual(b.wallet[b.owner],list(m.ZERO))
   if b.mode=='type_restore':self.assertFalse(b.land_types);self.assertEqual(b.objects['fuel']['zone'],'graveyard');self.assertEqual(sum(b.wallet[b.owner]),3)
 def test_matrix_exact_ironworks_additional_costs_use_human_picker(self):
  for b in self.matrix_boards():
   if b.csvid==7078 and b.mode in m.HUMAN_IRONWORKS:self.assertEqual(b.owner,0);self.assertEqual(b.objects['fuel']['zone'],'graveyard');self.assertEqual(b.objects['source']['zone'],'battlefield')

 def test_matrix_required_spell_payment_spends_all_generated_mana(self):
  for b in self.matrix_boards():
   if not m.payment_mode(b.csvid,b.mode,b.owner):continue
   self.assertFalse(b.auto_palette)
   self.assertEqual(b.objects['mana_spell']['zone'],'graveyard')
   self.assertEqual(b.wallet[b.owner],list(m.ZERO))
   x=next(i for i,s in enumerate(b.steps) if s[0]=='choose_x_if_offered' and s[1]=='mana_spell')
   # The fixed red symbol reserves one mana. Lumberjack and Clearcutter
   # offer the two remaining colors before X, and use both to pay it.
   colors=[i for i,s in enumerate(b.steps) if s[0]=='choose_color']
   self.assertEqual(len(colors),2 if b.csvid in m.WOODS else 0)
   self.assertTrue(all(i<x for i in colors))
 def test_matrix_modifiers_do_not_tax_or_block_mana_abilities(self):
  for b in self.matrix_boards():
   if b.mode in ('suppression','damping'):self.assertEqual(b.activation_fee(),b.base_fee());self.assertEqual(sum(b.wallet[b.owner]),0 if m.payment_mode(b.csvid,b.mode,b.owner) else sum(b.output())+(2 if b.mode=='suppression' else 0));self.assertTrue(any(s[0] in ('activate','cast') and s[1] in ('source','mana_spell') and s[5]==1 for s in b.steps))
 def test_matrix_new_controller_gets_mana_owner_gets_sacrificed_source(self):
  for b in self.matrix_boards():
   if b.mode=='control':self.assertEqual(sum(b.wallet[b.foe]),sum(b.output()));self.assertEqual(b.wallet[b.owner],list(m.ZERO));self.assertEqual(b.objects['source']['player'],b.foe if b.csvid in m.WOODS or b.csvid==5057 else b.owner)
 def test_matrix_shroud_and_indestructible_costs_are_actual_cast_effects(self):
  for b in self.matrix_boards():
   if b.mode=='protected_cost':self.assertTrue(any(s[0]=='cast' and s[1] in ('shield','land_shield') for s in b.steps));self.assertEqual(b.objects[b.selected_cost()]['zone'],'graveyard')
   if b.mode=='indestructible_cost' and b.csvid in m.WOODS:self.assertEqual(b.objects['land_shield']['zone'],'battlefield');self.assertEqual(b.objects['fuel']['zone'],'graveyard')
