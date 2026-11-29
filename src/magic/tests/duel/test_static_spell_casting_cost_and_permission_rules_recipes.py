from pathlib import Path
from copy import deepcopy
import sys,json,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import static_spell_casting_cost_and_permission_rules_recipes as m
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










 def test_pilot_tax_costs_are_exact_and_have_actual_shortage_then_payment(self):
  for b in self.boards():
   if b.csvid in m.TAXES and b.mode=='condition':self.assertEqual([s[5] for s in b.steps if s[0]=='cast' and s[1]=='target'],[0,1]);self.assertEqual(b.wallet,[list(m.ZERO),list(m.ZERO)])
 def test_pilot_controller_creature_prohibition_has_noncreature_control(self):
  for b in self.boards():
   if b.csvid in (6681,3043):self.assertEqual(next(s[5] for s in b.steps if s[0]=='cast' and s[1]=='target'),int(b.mode=='count_changed'));self.assertEqual(b.objects['target']['zone'],'hand' if b.mode=='condition' else 'graveyard');self.assertEqual(b.life[b.foe],20 if b.mode=='condition' else 18)
 def test_pilot_dosan_both_turns_and_actual_response_denial(self):
  for b in self.boards():
   if b.csvid==7198:self.assertEqual(b.current,b.owner if b.mode=='condition' else b.foe);self.assertEqual(next(s[5] for s in b.steps if s[0]=='cast_response'),0);self.assertEqual(b.life[1-b.current],18);self.assertTrue(any(s[0]=='assert_stack' and s[5]==1 for s in b.steps))
 def test_pilot_native_printed_keywords_have_real_combat(self):
  for b in self.boards():
   if b.csvid in (15249,12275) and b.mode=='count_changed':self.assertEqual(next(s[5] for s in b.steps if s[0]=='block'),int(b.csvid==12275));self.assertEqual(b.objects['foe']['zone'],'graveyard' if b.csvid==12275 else 'battlefield');self.assertEqual(b.damage.get('source',0),0);self.assertEqual(b.life[b.foe],20 if b.csvid==12275 else 18)

 def matrix_boards(self):
  for n,pin in m.profiles()['sources'].items():
   for k in m.MATRIX_MODES[pin['registry']['csvid']]:
    for p in (0,1):b=m.Board(pin['registry']['csvid'],n,k,p,self.rows,self.oracle);b.run();yield b
 def test_matrix_no_synthetic_rule_history(self):
  for b in self.matrix_boards():self.assertFalse({s[0] for s in b.steps}&{'set_life','lose_life','gain_life','deal_damage','set_type','set_color','set_power','set_toughness','set_counter','set_tapped','attach','destroy','set_special_flags'})
 def test_matrix_hand_and_countered_source_do_not_apply(self):
  for b in self.matrix_boards():
   if b.mode in ('before_source_probe','source_countered'):self.assertFalse(b.active());self.assertEqual(b.objects['source']['zone'],'hand' if b.mode=='before_source_probe' else 'graveyard');self.assertTrue(any(s[0]=='cast' and s[1]=='probe' and s[5]==1 for s in b.steps))
 def test_matrix_tax_type_filters_are_oracle_scoped(self):
  for b in self.matrix_boards():
   if b.mode in ('probe_instant','probe_sorcery','probe_artifact','probe_enchantment','probe_creature','probe_artifact_creature'):self.assertEqual(b.taxed('probe'),b.csvid in (6387,15249,12275) and b.mode in ('probe_instant','probe_sorcery','probe_artifact','probe_enchantment') or b.csvid==10796 and b.mode not in ('probe_artifact','probe_artifact_creature') or b.csvid==16109 and b.mode in ('probe_creature','probe_artifact_creature'))
 def test_matrix_creature_prohibition_includes_artifact_creatures(self):
  for b in self.matrix_boards():
   if b.csvid in (6681,3043) and b.mode in ('probe_creature','probe_artifact_creature'):self.assertEqual(b.objects['probe']['zone'],'hand');self.assertEqual(next(s[5] for s in b.steps if s[0]=='cast' and s[1]=='probe'),0)
 def test_matrix_dosan_allows_actual_own_turn_responses(self):
  for b in self.matrix_boards():
   if b.mode=='own_turn_response':self.assertEqual(b.life[b.foe],16);self.assertEqual(next(s[5] for s in b.steps if s[0]=='cast_response'),1)
 def test_matrix_pending_add_puts_source_without_casting(self):
  for b in self.matrix_boards():
   if b.mode=='pending_add':self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertEqual(b.objects['probe']['zone'],'battlefield');self.assertFalse(any(s[0]=='cast' and s[1]=='source' for s in b.steps));self.assertEqual(b.tapped['amulet'],1)
 def test_matrix_pending_remove_does_not_refund_paid_mana(self):
  for b in self.matrix_boards():
   if b.mode=='pending_remove':self.assertEqual(b.objects['source']['zone'],'hand');self.assertEqual(b.objects['answer']['zone'],'graveyard');self.assertEqual(b.wallet,[list(m.ZERO),list(m.ZERO)]);self.assertTrue(any(s[0]=='cast_response' and s[1]=='answer' for s in b.steps))
 def test_matrix_humility_source_rules_return_after_real_removal(self):
  for b in self.matrix_boards():
   if b.mode=='humility_restore':self.assertFalse(b.humility);self.assertEqual(b.objects['blank']['zone'],'graveyard');self.assertEqual(b.objects['probe2']['zone'],'hand' if b.csvid in (6681,3043) else 'graveyard' if b.objects['probe2']['name']=='Shock' else 'battlefield')
 def test_matrix_lignify_restores_real_printed_body_and_rule(self):
  for b in self.matrix_boards():
   if b.mode=='lignify_restore':self.assertFalse(b.lignified);self.assertEqual(b.stats(),(int(self.oracle[b.name]['power']),int(self.oracle[b.name]['toughness'])));self.assertEqual(b.objects['blank']['zone'],'graveyard')
 def test_matrix_qualified_costs_have_actual_casts(self):
  for b in self.matrix_boards():
   if b.mode in ('probe_instant','probe_sorcery','probe_artifact','probe_enchantment') and b.csvid in m.TAXES:self.assertEqual(b.wallet,[list(m.ZERO),list(m.ZERO)]);self.assertTrue(any(s[0]=='cast' and s[1]=='probe' and s[5]==1 for s in b.steps))
 def test_matrix_reductions_floor_generic_and_preserve_colored_costs(self):
  for b in self.matrix_boards():
   if b.mode=='reduction_floor':fee=b.cost('probe');self.assertEqual(fee[0],0);self.assertEqual(sum(fee[1:]),1);self.assertEqual(b.objects['helm']['zone'],'battlefield');self.assertEqual(b.objects['helm2']['zone'],'battlefield')
 def test_matrix_cumulative_tax_uses_real_sphere(self):
  for b in self.matrix_boards():
   if b.mode=='cumulative_tax':self.assertEqual(b.objects['sphere']['zone'],'battlefield');self.assertEqual(b.cost('probe')[0],3 if b.csvid in (10796,16109) else 2);self.assertEqual(b.wallet,[list(m.ZERO),list(m.ZERO)])
 def test_matrix_lands_abilities_and_offturn_trigger_are_not_casting(self):
  for b in self.matrix_boards():
   if b.mode=='probe_land':self.assertTrue(any(s[0]=='play_land' and s[5]==1 for s in b.steps));self.assertEqual(b.objects['probe']['zone'],'battlefield')
   if b.mode=='ability_exempt':self.assertTrue(any(s[0]=='activate' and s[1]=='ability' and s[5]==1 for s in b.steps));self.assertEqual(b.life[b.owner if b.csvid==7198 else b.foe],19)
   if b.mode=='trigger_exempt':self.assertEqual(b.life[b.foe],21)
 def test_matrix_native_keywords_have_real_attack_defense_and_loss(self):
  for b in self.matrix_boards():
   if b.mode in ('first_strike_peer','first_strike_peer_defend'):self.assertEqual(b.objects['foe']['zone'],'graveyard');self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertEqual(b.damage['source'],1)
   if b.mode=='lignify_keyword':self.assertEqual(b.stats(),(1,6));self.assertTrue(b.lignified);self.assertEqual(b.damage['source'],2)
 def test_matrix_control_moves_controller_specific_prohibition(self):
  for b in self.matrix_boards():
   if b.mode=='control_probe' and b.csvid in (6681,3043):self.assertEqual(b.objects['probe']['zone'],'battlefield');self.assertEqual(b.objects['probe2']['zone'],'hand');self.assertEqual(b.objects['source']['player'],b.owner)
   if b.mode=='control_new' and b.csvid in (6681,3043):self.assertEqual(b.objects['source']['player'],b.foe);self.assertEqual(b.objects['probe']['zone'],'hand')
