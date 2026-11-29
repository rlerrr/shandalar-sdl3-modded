from pathlib import Path
from copy import deepcopy
import sys,json,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import activated_power_toughness_switch_rules_recipes as m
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







 def test_actual_switch_or_cleanup_has_independent_printed_bases(self):
  for b in self.boards():
   a={5768:(3,1),7092:(4,1),8806:(1,2),7512:(2,1)};z={5768:(1,3),7092:(1,4),8806:(1,2),7512:(1,2)};self.assertEqual(b.stats(),(a if b.mode=='condition' else z)[b.csvid])
 def test_global_and_single_target_scopes(self):
  for b in self.boards():
   active=b.mode=='condition';self.assertEqual(b.stats('own'),(1,2) if active and b.csvid in (7512,8806) else (2,1));self.assertEqual(b.stats('foreign'),(4,1) if active and b.csvid==7512 else (1,4))
 def test_real_activation_cost_and_target_input(self):
  for b in self.boards():
   self.assertEqual(b.wallet,[list(m.ZERO),list(m.ZERO)]);self.assertTrue(any(s[0]=='activate' and s[1]=='source' and s[5]==1 for s in b.steps))
   if b.csvid==5768:self.assertEqual(b.objects['discarded']['zone'],'graveyard')
   if b.csvid==8806:self.assertEqual(b.tapped['source'],int(b.mode=='condition'));self.assertTrue(any(s[0]=='choose_target' and s[1]=='own' for s in b.steps))
 def test_actual_attack_uses_switched_or_restored_power(self):
  for b in self.boards():self.assertEqual(b.life[b.foe],20-b.stats('own' if b.csvid==8806 else 'source')[0]);self.assertTrue(any(s[0]=='combat_damage' for s in b.steps))

 def matrix_boards(self):
  for n,pin in m.profiles()['sources'].items():
   for k in m.MATRIX_MODES[pin['registry']['csvid']]:
    for p in (0,1):b=m.Board(pin['registry']['csvid'],n,k,p,self.rows,self.oracle);b.run();yield b
 def test_no_synthetic_rules_state(self):
  for b in self.matrix_boards():self.assertFalse({s[0] for s in b.steps}&{'set_power','set_toughness','set_type','set_color','set_counter','set_tapped','set_life','gain_life','lose_life','deal_damage','destroy','attach','set_special_flags'})
 def test_fresh_tap_is_restricted_but_nontap_activations_are_not(self):
  for b in self.matrix_boards():
   if b.mode=='fresh':self.assertTrue(any(s[0]=='activate' and s[1]=='source' and s[5]==int(b.csvid!=8806) for s in b.steps))
 def test_two_switches_restore_independent_original_order(self):
  for b in self.matrix_boards():
   if b.mode in ('repeat_twice','repeat_cleanup','repeat_untap'):self.assertEqual(b.stats(),{5768:(1,3),7092:(1,4),8806:(1,2),7512:(1,2)}[b.csvid]);self.assertEqual(b.stats('own'),(2,1));self.assertEqual(b.stats('foreign'),(1,4))
 def test_three_switches_have_odd_parity(self):
  for b in self.matrix_boards():
   if b.mode=='repeat_three':self.assertEqual(b.stats(),{5768:(3,1),7092:(4,1),8806:(1,2),7512:(2,1)}[b.csvid]);self.assertEqual(b.stats('own'),(1,2) if b.csvid in (7512,8806) else (2,1))
 def test_unequal_modifier_applies_before_switch_even_when_cast_later(self):
  for b in self.matrix_boards():
   if b.mode in ('unequal_before','unequal_after'):self.assertEqual(b.stats(b.layer_target()),{5768:(3,5),7092:(4,5),8806:(1,6),7512:(2,5)}[b.csvid])
 def test_aura_modifier_is_not_added_after_switch(self):
  for b in self.matrix_boards():
   if b.mode in ('aura_before','aura_after'):self.assertEqual(b.stats(b.layer_target()),{5768:(5,2),7092:(6,2),8806:(3,3),7512:(4,2)}[b.csvid])
 def test_counter_layer_commutes_with_switch_on_both_axes(self):
  for b in self.matrix_boards():
   if b.mode in ('counter_before','counter_after'):self.assertEqual(b.stats(b.layer_target()),{5768:(4,2),7092:(5,2),8806:(2,3),7512:(3,2)}[b.csvid]);self.assertEqual(b.counters[b.layer_target()],1)
 def test_zero_toughness_switch_causes_actual_state_based_death(self):
  for b in self.matrix_boards():
   if b.mode=='zero_toughness':self.assertEqual(b.objects['foreign' if b.csvid==8806 else 'source']['zone'],'graveyard');self.assertEqual(b.objects['own']['zone'],'graveyard');self.assertEqual(b.objects['noncreature']['zone'],'battlefield')
 def test_negative_toughness_switch_death_is_independent(self):
  for b in self.matrix_boards():
   if b.mode=='negative_toughness':self.assertEqual(b.objects[b.layer_target()]['zone'],'graveyard');self.assertEqual(b.objects['noncreature']['zone'],'battlefield')
 def test_resolved_effect_survives_source_removal_on_other_creatures(self):
  for b in self.matrix_boards():
   if b.csvid==7512 and b.mode in ('source_bounced_after','source_destroyed_after','source_exiled_after'):self.assertEqual(b.stats('own'),(1,2));self.assertEqual(b.stats('foreign'),(4,1))
 def test_real_current_controller_return_uses_two_bindings(self):
  for b in self.matrix_boards():
   if b.mode=='control_return':self.assertEqual(b.objects['source']['player'],b.owner);self.assertTrue(any(s[0]=='bind_permanent' and s[1]=='source' and s[4]==b.foe for s in b.steps));self.assertEqual(b.objects['theft']['zone'],'graveyard')
 def test_global_switch_is_untargeted_and_affects_protected_creatures(self):
  for b in self.matrix_boards():
   if b.mode=='global_protected':self.assertEqual(b.stats('hexproof'),(2,3));self.assertEqual(b.stats('shroud'),(4,6));self.assertFalse(any(s[0]=='choose_target' for s in b.steps))
 def test_only_creatures_present_at_global_resolution_are_switched(self):
  for b in self.matrix_boards():
   if b.mode in ('entry_pending','entry_after'):self.assertEqual(b.stats('addition'),(4,2) if b.mode=='entry_pending' else (2,4));self.assertEqual(b.objects['addition']['zone'],'battlefield')
 def test_countering_ability_keeps_actual_cost_and_draws_opponent_card(self):
  for b in self.matrix_boards():
   if b.mode=='ability_countered':self.assertFalse(b.switched);self.assertEqual(b.objects[f'deck{b.foe}_0']['zone'],'hand');self.assertEqual(b.objects['answer']['zone'],'graveyard');self.assertEqual(b.wallet,[list(m.ZERO),list(m.ZERO)])
   if b.mode=='ability_countered' and b.csvid==5768:self.assertEqual(b.objects['discarded']['zone'],'graveyard')
 def test_target_probes_are_supported_and_have_a_committed_control(self):
  for b in self.matrix_boards():
   if b.mode=='target_probes':self.assertEqual([(s[2],s[5]) for s in b.steps if s[0]=='probe_activation_target'],[('source',1),('own',1),('foreign',1),('noncreature',0)]);self.assertTrue(any(s[0]=='activate' and s[1]=='source' and s[5]==1 for s in b.steps))
