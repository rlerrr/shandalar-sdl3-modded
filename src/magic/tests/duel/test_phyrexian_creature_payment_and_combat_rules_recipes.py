from pathlib import Path
from copy import deepcopy
import sys,json,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import phyrexian_creature_payment_and_combat_rules_recipes as m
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









 def test_life_is_two_per_symbol_after_actual_cast(self):
  for b in self.boards():self.assertEqual(b.life[b.owner],20-2*b.life_symbols());self.assertEqual(b.wallet,[list(m.ZERO),list(m.ZERO)]);self.assertTrue(any(s[0]=='choose_number' and s[5]==b.life_symbols() for s in b.steps));self.assertFalse({s[0] for s in b.steps}&{'set_life','lose_life','gain_life','set_type','set_power','set_toughness'})
 def test_printed_color_and_artifact_creature_do_not_change_with_life_payment(self):
  for b in self.boards():self.assertTrue(any(s[0]=='assert_card' and s[1]=='source' and s[3]=='color' and s[5]=={11660:32,11686:16,11690:4,11697:8}[b.csvid] for s in b.steps));self.assertTrue(any(s[0]=='assert_matching_permanents' and s[3]=='artifact' and s[5]==1 for s in b.steps))
 def test_haste_attacks_fresh_and_other_pilots_age_source(self):
  for b in self.boards():self.assertEqual(sum(s[0]=='advance_turn' for s in b.steps),0 if b.csvid==11686 else 2);self.assertTrue(any(s[0]=='attack' and s[1]=='source' and s[5]==1 for s in b.steps))
 def test_combat_has_keyword_specific_independent_outcomes(self):
  for b in self.boards():
   if b.csvid==11660:self.assertEqual(b.objects['foe']['zone'],'graveyard');self.assertEqual(b.damage.get('source',0),0);self.assertEqual(b.life[b.foe],20)
   elif b.csvid==11697:self.assertEqual(b.objects['foe']['zone'],'graveyard');self.assertEqual(b.damage['source'],2);self.assertEqual(b.life[b.foe],17)
   else:self.assertEqual(b.life[b.foe],16 if b.csvid==11686 else 18)

 def matrix_boards(self):
  for n,pin in m.profiles()['sources'].items():
   for k in m.MATRIX_MODES[pin['registry']['csvid']]:
    for p in (0,1):b=m.Board(pin['registry']['csvid'],n,k,p,self.rows,self.oracle);b.run();yield b
 def test_matrix_no_synthetic_state(self):
  for b in self.matrix_boards():self.assertFalse({s[0] for s in b.steps}&{'set_life','gain_life','lose_life','deal_damage','set_color','set_type','set_tapped','set_power','set_toughness','destroy','attach','set_counter'})
 def test_matrix_life_payment_ledger(self):
  for b in self.matrix_boards():
   if b.mode in ('paid_life','wrong_color_life'):self.assertEqual(b.life[b.owner],20-2*m.PAYS[b.csvid][2]);self.assertEqual(b.wallet,[list(m.ZERO),list(m.ZERO)])
 def test_matrix_mixed_tanadon_exact(self):
  for b in self.matrix_boards():
   if b.mode=='payment_mixed':self.assertEqual(b.cost('source'),[4,0,0,1,0,0]);self.assertEqual(b.life[b.owner],18)
 def test_matrix_generic_shortage_no_alternative(self):
  for b in self.matrix_boards():
   if b.mode=='short_generic':self.assertEqual(b.wallet[b.owner],[m.PAYS[b.csvid][0]-1,0,0,0,0,0]);self.assertEqual(b.objects['source']['zone'],'hand');self.assertEqual(b.life[b.owner],20)
 def test_matrix_low_life_from_real_spells(self):
  for b in self.matrix_boards():
   if b.mode=='insufficient_life':self.assertEqual(b.life[b.owner],1);self.assertEqual(sum(o['zone']=='graveyard' and r.startswith('life_fee') for r,o in b.objects.items()),5);self.assertEqual(b.objects['source']['zone'],'hand')
 def test_matrix_low_life_colored_skips_number(self):
  for b in self.matrix_boards():
   if b.mode=='low_life_colored':self.assertEqual(b.life[b.owner],1);self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertFalse(any(s[0]=='choose_number' for s in b.steps))
 def test_matrix_countering_does_not_refund_life(self):
  for b in self.matrix_boards():
   if b.mode=='source_countered_life':self.assertEqual(b.life[b.owner],20-2*m.PAYS[b.csvid][2]);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['counter']['zone'],'graveyard')
 def test_matrix_replay_pays_life_again(self):
  for b in self.matrix_boards():
   if b.mode=='source_replayed_life':self.assertEqual(b.life[b.owner],20-4*m.PAYS[b.csvid][2]);self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertEqual(sum(s[0]=='cast' and s[1]=='source' for s in b.steps),2)
 def test_matrix_cleanup_keeps_paid_life(self):
  for b in self.matrix_boards():
   if b.mode=='life_payment_cleanup':self.assertEqual(b.life[b.owner],20-2*m.PAYS[b.csvid][2]);self.assertTrue(any(s[0]=='cleanup' for s in b.steps))
 def test_matrix_fresh_haste_loss_restore(self):
  for b in self.matrix_boards():
   if b.mode in ('fresh_attack','fresh_tapped','haste_lost_fresh','haste_restored_fresh','haste_lignify_fresh'):self.assertEqual(sum(s[0]=='advance_turn' for s in b.steps),0);self.assertEqual(next(s[5] for s in b.steps if s[0]=='attack'),int(b.mode in ('fresh_attack','haste_restored_fresh')));self.assertTrue(any(s[0]=='combat_damage' for s in b.steps))
 def test_matrix_flying_actual_legal_and_denied_blocks(self):
  for b in self.matrix_boards():
   if b.csvid==11690 and b.mode in ('attack_blocked','flying_air_attack','flying_reach_attack','flying_lost_defend'):self.assertEqual(next(s[5] for s in b.steps if s[0]=='block'),int(b.mode in ('flying_air_attack','flying_reach_attack')))
 def test_matrix_trample_lethal_spill_and_defend(self):
  for b in self.matrix_boards():
   if b.mode in ('trample_exact','trample_large','trample_marked','trample_defend'):self.assertEqual(b.life[b.foe],18 if b.mode=='trample_marked' else 20);self.assertEqual(b.life[b.owner],20)
 def test_matrix_first_strike_double_strike_peer(self):
  for b in self.matrix_boards():
   if b.mode in ('first_strike_peer','first_strike_peer_defend'):self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertEqual(b.objects['foe']['zone'],'graveyard');self.assertEqual(b.damage['source'],1)
 def test_matrix_lignify_preserves_external_modifiers(self):
  for b in self.matrix_boards():
   if b.mode=='lignify_keyword':self.assertEqual(b.stats(),(4,9));self.assertFalse(b.active());self.assertEqual(b.objects['blank']['zone'],'battlefield');self.assertEqual(b.objects['aura']['zone'],'battlefield')
 def test_matrix_control_fresh_only_haste(self):
  for b in self.matrix_boards():
   if b.mode=='control_fresh':self.assertEqual(next(s[5] for s in b.steps if s[0]=='attack'),int(b.csvid==11686));self.assertEqual(b.life[b.owner],16 if b.csvid==11686 else 20);self.assertEqual(b.objects['source']['player'],b.owner)
