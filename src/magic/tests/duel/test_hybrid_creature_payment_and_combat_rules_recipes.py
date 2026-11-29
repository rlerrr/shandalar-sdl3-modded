from pathlib import Path
from copy import deepcopy
import sys,json,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import hybrid_creature_payment_and_combat_rules_recipes as m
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
  r=deepcopy(self.rows);r['Forest']['csvid']=-1
  with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,r)
 def test_declarations_complete(self):
  for n,p in m.profiles()['sources'].items():
   c=p['registry']['csvid'];d=json.loads(next((HERE/'data/cases/cards'/f'{c//100:03}').glob(f'{c:05}-*.json')).read_bytes())['recipes'][0];m.spec(d,self.oracle[n]);d['variants'].pop()
   with self.assertRaises(ValueError):m.spec(d,self.oracle[n])








 def test_two_true_payments_preserve_printed_colors_and_sizes(self):
  for b in self.boards():self.assertEqual(b.stats(),{7780:(1,1),1421:(3,2),9571:(2,1),9757:(4,2)}[b.csvid]);self.assertEqual(b.wallet,[list(m.ZERO),list(m.ZERO)]);self.assertTrue(any(s[0]=='assert_card' and s[1]=='source' and s[3]=='color' and s[5]=={7780:48,1421:10,9571:6,9757:20}[b.csvid] for s in b.steps))
 def test_crag_puca_pays_real_hybrid_activation_and_attacks_four(self):
  for b in self.boards():
   if b.csvid==9757:self.assertTrue(any(s[0]=='activate' and s[1]=='source' for s in b.steps));self.assertEqual(b.life[b.foe],16)
 def test_each_landwalk_and_unblockable_has_real_denied_block(self):
  for b in self.boards():
   if b.csvid in (1421,9571):self.assertTrue(any(s[0]=='block' and s[1]=='foe' and s[2]=='source' and s[5]==0 for s in b.steps));self.assertEqual(b.life[b.foe],17 if b.csvid==1421 else 18)
 def test_first_strike_survival_and_cannot_block_positive_control(self):
  for b in self.boards():
   if b.csvid==7780:self.assertEqual(b.objects['foe']['zone'],'graveyard');self.assertEqual(b.damage.get('source',0),0);self.assertEqual(b.life,[20,20])
   if b.csvid==9571:self.assertTrue(any(s[0]=='block' and s[1]=='source' and s[5]==0 for s in b.steps));self.assertTrue(any(s[0]=='block' and s[1]=='own' and s[5]==1 for s in b.steps));self.assertEqual(b.damage['own'],1);self.assertEqual(b.damage['foe'],2)

 def matrix_boards(self):
  for n,pin in m.profiles()['sources'].items():
   for k in m.MATRIX_MODES[pin['registry']['csvid']]:
    for p in (0,1):b=m.Board(pin['registry']['csvid'],n,k,p,self.rows,self.oracle);b.run();yield b
 def test_no_synthetic_rules_state(self):
  for b in self.matrix_boards():self.assertFalse({s[0] for s in b.steps}&{'set_power','set_toughness','set_type','set_color','set_counter','set_tapped','set_life','gain_life','lose_life','deal_damage','destroy','attach','set_special_flags'})
 def test_mixed_hybrid_payments_are_exact_unique_vectors(self):
  for b in self.matrix_boards():
   if b.mode=='payment_mixed':self.assertEqual(b.cost('source'),{1421:[0,1,0,2,0,0],9571:[0,1,1,0,0,0]}[b.csvid])
   if b.mode in ('source_mixed','source_mixed_other'):self.assertEqual(b.cost('source'),[0,0,1,0,2,0] if b.mode=='source_mixed' else [0,0,2,0,1,0])
 def test_cast_payment_preserves_both_printed_colors(self):
  for b in self.matrix_boards():
   if b.mode in ('paid','payment_other','payment_mixed','source_paid','source_other','source_mixed','source_mixed_other'):self.assertTrue(any(s[0]=='assert_card' and s[1]=='source' and s[3]=='color' and s[5]=={7780:48,1421:10,9571:6,9757:20}[b.csvid] for s in b.steps));self.assertEqual(b.wallet,[list(m.ZERO),list(m.ZERO)])
 def test_first_strike_and_double_strike_peer_exchange_simultaneously(self):
  for b in self.matrix_boards():
   if b.mode in ('first_strike_peer','first_strike_peer_defend'):self.assertEqual(b.stats(),(2,2));self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertEqual(b.objects['foe']['zone'],'graveyard');self.assertEqual(b.damage['source'],1)
 def test_lost_first_strike_has_real_simultaneous_death(self):
  for b in self.matrix_boards():
   if b.csvid==7780 and b.mode in ('keyword_lost_attack','keyword_lost_defend'):self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['foe']['zone'],'graveyard')
 def test_lignify_keeps_external_aura_but_removes_keyword(self):
  for b in self.matrix_boards():
   if b.mode=='lignify_keyword':self.assertEqual(b.stats(),(1,6));self.assertEqual(b.damage['source'],2 if b.csvid==7780 else 1);self.assertEqual(b.objects['aura']['zone'],'battlefield')
 def test_each_landwalk_scope_has_real_blocking_boundary(self):
  for b in self.matrix_boards():
   if b.csvid==1421 and b.mode in ('no_walk_land','own_land_only','forest_only','swamp_only','both_walk_lands','nonbasic_forest','nonbasic_swamp'):
    blocked=b.mode in ('no_walk_land','own_land_only');self.assertEqual(b.life[b.foe],20 if blocked else 17);self.assertTrue(any(s[0]=='block' and s[1]=='foe' and s[5]==int(blocked) for s in b.steps))
 def test_type_change_does_not_conflate_either_landwalk_with_name(self):
  for b in self.matrix_boards():
   if b.mode in ('land_type_removed','land_type_union'):self.assertEqual(b.objects['walk_land']['name'],'Forest');self.assertEqual(b.life[b.foe],20 if b.mode=='land_type_removed' else 17);self.assertFalse(b.land_types)
 def test_actual_land_changes_before_blockers_change_legality(self):
  for b in self.matrix_boards():
   if b.mode in ('remove_before_block','add_before_block'):self.assertEqual(b.life[b.foe],20 if b.mode=='remove_before_block' else 17);self.assertTrue(any(s[0]=='block' and s[1]=='foe' and s[5]==int(b.mode=='remove_before_block') for s in b.steps))
 def test_inkfathom_lost_and_restored_both_prohibitions(self):
  for b in self.matrix_boards():
   if b.mode in ('lost_unblockable','restored_unblockable'):self.assertEqual(b.life[b.foe],20 if b.mode=='lost_unblockable' else 18)
   if b.mode=='lost_cannot_block':self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['foe']['zone'],'graveyard')
   if b.mode=='restored_cannot_block':self.assertTrue(any(s[0]=='block' and s[1]=='source' and s[5]==0 for s in b.steps));self.assertEqual(b.damage['own'],1)
 def test_current_controller_combat_changes_correct_players_life(self):
  for b in self.matrix_boards():
   if b.mode=='control_combat':self.assertEqual(b.life[b.owner],20-{7780:1,1421:3,9571:2}[b.csvid]);self.assertEqual(b.objects['source']['player'],b.owner);self.assertEqual(b.tapped['source'],1)
 def test_fresh_creatures_can_block_without_tap_ability(self):
  for b in self.matrix_boards():
   if b.csvid==7780 and b.mode=='defend_fresh':self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertEqual(b.objects['foe']['zone'],'graveyard');self.assertEqual(b.damage.get('source',0),0)
 def test_puca_unequal_layers_and_aura_are_applied_before_switch(self):
  for b in self.matrix_boards():
   if b.mode in ('unequal_before','unequal_after'):self.assertEqual(b.stats(),(4,6))
   if b.mode in ('aura_before','aura_after'):self.assertEqual(b.stats(),(6,3))
 def test_puca_repeat_and_expiry_expect_correct_oracle_order(self):
  for b in self.matrix_boards():
   if b.mode in ('repeat_twice','repeat_cleanup','cleanup','next_turn'):self.assertEqual(b.stats(),(2,4))
   if b.mode=='repeat_three':self.assertEqual(b.stats(),(4,2))
 def test_puca_zero_and_negative_toughness_die_after_real_switch(self):
  for b in self.matrix_boards():
   if b.mode in ('zero_toughness','negative_toughness'):self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['own']['zone'],'battlefield');self.assertTrue(any(s[0]=='activate' and s[1]=='source' for s in b.steps))
