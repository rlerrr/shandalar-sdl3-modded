from pathlib import Path
from copy import deepcopy
import sys,json,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import finite_counter_resource_activations_recipes as m
class FiniteCounterGuards(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'};cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards']
 def boards(self):
  for n,pin in m.profiles()['sources'].items():
   for p in (0,1):
    b=m.Board(pin['registry']['csvid'],n,'paid_activate',p,self.rows,self.oracle);b.run();yield b
 def test_whole_oracle_required(self):
  for n,p in m.profiles()['sources'].items():
   m.classify(self.oracle[n],p['registry']['csvid']);o=deepcopy(self.oracle[n]);o['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(o,p['registry']['csvid'])
 def test_witness_rebinding_rejected(self):
  r=deepcopy(self.rows);r['Hill Giant']['csvid']=-1
  with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,r)
 def test_complete_source_specific_declarations(self):
  for n,p in m.profiles()['sources'].items():
   c=p['registry']['csvid'];homes=list((HERE/'data/cases/cards'/f'{c//100:03}').glob(f'{c:05}-*.json'));self.assertEqual(len(homes),1);d=json.loads(homes[0].read_bytes())['recipes'][0];m.spec(d,self.oracle[n]);bad=deepcopy(d);bad['variants'].pop()
   with self.assertRaises(ValueError):m.spec(bad,self.oracle[n])
 def test_sphere_uses_real_future_untap(self):
  for b in self.boards():
   if b.csvid==11528:self.assertGreaterEqual(sum(s[0]=='advance_turn' for s in b.steps),2)
 def test_morselhoarder_fresh_activation_does_not_tap(self):
  for b in self.boards():
   if b.csvid==9609:self.assertEqual(b.tapped['source'],0);self.assertEqual(b.wallet[b.owner],[0,0,0,0,1,0]);self.assertFalse(any(s[0]=='advance_turn' for s in b.steps))
 def test_no_synthetic_counters_damage_or_life(self):
  for b in self.boards():self.assertFalse({s[0] for s in b.steps}&{'set_life','gain_life','deal_damage','set_counter','destroy','spawn_token'})

 def matrix_boards(self):
  for n,pin in m.profiles()['sources'].items():
   for v in m.variants({'csvid':pin['registry']['csvid']}):
    k,p=v.rsplit('_',1);b=m.Board(pin['registry']['csvid'],n,k,int(p),self.rows,self.oracle);b.run();yield b
 def test_depletion_has_exact_cost_count_and_no_refund_of_produced_mana(self):
  for b in self.matrix_boards():
   if b.mode=='deplete':
    self.assertEqual(b.remaining,0);self.assertEqual(sum(s[0]=='activate' and s[5]==1 for s in b.steps),2 if b.csvid in (9609,11317) else 3);self.assertEqual(b.steps[-2][0],'assert_choices_consumed')
    if b.csvid in (9609,11528):
     start=next(i for i,s in enumerate(b.steps) if s[0]=='activate');self.assertFalse(any(s[0]=='set_mana' for s in b.steps[start:]));self.assertEqual(b.wallet[b.owner],[0]*6)
 def test_source_absence_is_real_and_countered_source_never_enters(self):
  for b in self.matrix_boards():
   if b.mode in ('removed','countered'):self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertTrue(any(s[0]=='cast_response' if b.mode=='countered' else s[0]=='cast' and s[1]=='answer' for s in b.steps))
   if b.mode=='bounce_replay':self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertTrue(any(s[0]=='bind_hand' for s in b.steps))
 def test_tapped_morselhoarder_uses_real_attack_and_spent_mana(self):
  for b in self.matrix_boards():
   if b.mode=='tapped_combat':self.assertTrue(any(s[0]=='attack' for s in b.steps));self.assertTrue(any(s[0]=='combat_damage' for s in b.steps));self.assertEqual(b.tapped['source'],1);self.assertEqual(b.life[b.foe],13)
 def test_no_synthetic_resource_or_damage_history_in_matrix(self):
  for b in self.matrix_boards():self.assertFalse({s[0] for s in b.steps}&{'set_life','gain_life','deal_damage','set_counter','destroy','spawn_token'})

 def test_instant_responses_to_abilities_use_ordinary_paid_cast(self):
  for b in self.matrix_boards():
   if b.mode in ('shroud_response','loss_through_prevention','target_lost'):
    self.assertIn('Instant',self.oracle[b.objects['answer']['name']]['type_line']);self.assertTrue(any(s[0]=='cast' and s[1]=='answer' for s in b.steps));self.assertFalse(any(s[0] in ('cast_response','resolve_response') for s in b.steps));self.assertTrue(any(s[0]=='assert_stack' and s[5]==2 for s in b.steps))

 def test_bounced_target_uses_its_actual_new_hand_identity(self):
  for b in self.matrix_boards():
   if b.mode=='target_lost':
    bind=next(i for i,s in enumerate(b.steps) if s[0]=='bind_hand' and s[1]=='target');inspect=next(i for i,s in enumerate(b.steps) if s[0]=='assert_card' and s[1]=='target' and s[3]=='in_hand');self.assertLess(bind,inspect);self.assertEqual(b.objects['target']['player'],b.foe);self.assertEqual(b.objects['target']['zone'],'hand')

 def test_only_stack_abilities_are_stifled_and_costs_remain_spent(self):
  for b in self.matrix_boards():
   if b.mode=='ability_countered':
    self.assertIn(b.csvid,(11317,11392));self.assertEqual(b.remaining,1 if b.csvid==11317 else 2);self.assertEqual(b.tapped['source'],1);self.assertEqual(b.life,[20,20]);self.assertEqual(b.tapped['target'],0);self.assertTrue(any(s[0]=='cast' and s[1]=='ability_counter' for s in b.steps));self.assertEqual(b.objects['ability_counter']['zone'],'graveyard')
