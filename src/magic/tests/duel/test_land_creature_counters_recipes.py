
from pathlib import Path
from copy import deepcopy
import sys,json,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import land_creature_counters_recipes as m
class Guards(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'};cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards']
 def boards(self):
  for n,pin in m.profiles()['sources'].items():
   for p in (0,1):
    b=m.Board(pin['registry']['csvid'],n,'counter',p,self.rows,self.oracle);b.run();yield b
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
 def test_no_synthetic_history_or_counters(self):
  for b in self.boards():self.assertFalse({s[0] for s in b.steps}&{'set_life','gain_life','deal_damage','set_counter','destroy','spawn_token','set_special_flags'})
 def test_real_paid_entry_establishes_freshness(self):
  for b in self.boards():self.assertEqual(sum(s[0]=='cast' and s[1]=='recipient' for s in b.steps),int(b.csvid!=16926));self.assertEqual(sum(s[0]=='advance_turn' for s in b.steps),2)
 def test_counters_observed_before_and_after_resolution(self):
  for b in self.boards():
   i=next(i for i,s in enumerate(b.steps) if s[0]=='activate');j=next(j for j in range(i,len(b.steps)) if b.steps[j][0]=='resolve');self.assertTrue(any(s[0]=='assert_card' and s[1]=='recipient' and s[3] in ('plus1_counters','minus1_counters') and s[5]==0 for s in b.steps[i:j]));self.assertTrue(any(s[0]=='assert_card' and s[1]=='recipient' and s[3] in ('plus1_counters','minus1_counters') and s[5]==1 for s in b.steps[j:]))
 def test_dunes_cost_precedes_counter_effect(self):
  for b in self.boards():
   if b.csvid==16926:self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertTrue(any(s[0]=='require_card' and s[1]=='source' and s[3]=='in_play' and s[5]==0 for s in b.steps))
 def test_exact_fee_pools_are_consumed_without_output_inference(self):
  for b in self.boards():self.assertEqual(b.wallet[b.owner],[0]*6);self.assertEqual(b.life,[20,20]);self.assertEqual(list(map(len,b.library)),[3,3])

 def test_two_fresh_uses_two_actual_spells_and_one_target(self):
  for p in (0,1):
   b=m.Board(15671,'Ruins of Oran-Rief','two_fresh',p,self.rows,self.oracle);b.run();self.assertEqual(sum(s[0]=='cast' and s[1] in ('recipient','second') for s in b.steps),2);self.assertEqual([(s[1],s[4]) for s in b.steps if s[0]=='choose_target'],[('recipient',p)]);self.assertFalse({s[0] for s in b.steps}&{'set_counter','set_special_flags','spawn_token'})
 def matrix(self,c,k,p=0):
  n=next(n for n,r in self.rows.items() if r['csvid']==c);b=m.Board(c,n,k,p,self.rows,self.oracle);b.run();return b
 def test_full_matrix_does_not_assign_counter_or_history_flags(self):
  for c in m.IDS:
   for v in m.variants({'csvid':c}):
    k,p=v.rsplit('_',1);b=self.matrix(c,k,int(p));self.assertFalse({s[0] for s in b.steps}&{'set_counter','set_special_flags','set_life','gain_life','deal_damage','destroy','spawn_token'})
 def test_old_ruins_uses_actual_mode_denial_guard(self):
  for p in (0,1):
   b=self.matrix(15671,'old_only',p);self.assertEqual(sum(s[0]=='advance_turn' for s in b.steps),4);self.assertTrue(any(s[0]=='require_activation_mode' and s[5]==0 for s in b.steps));self.assertEqual(b.counters['recipient'],0)
 def test_late_flash_entry_is_a_paid_ordinary_response_to_activation(self):
  for c in (8243,10629,15671):
   b=self.matrix(c,'late_foreign');i=next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='late');self.assertTrue(any(s[0]=='assert_stack' and s[5]==2 for s in b.steps[i:i+5]));self.assertFalse(any(s[0]=='cast_response' and s[1]=='late' for s in b.steps));self.assertEqual(b.objects['late']['player'],b.foe)
 def test_dunes_pending_spell_stays_pending_through_mana_fallback(self):
  for p in (0,1):
   b=self.matrix(16926,'pending_stack',p);i=next(i for i,s in enumerate(b.steps) if s[0]=='activate');j=next(j for j in range(i,len(b.steps)) if b.steps[j][0]=='resolve');self.assertTrue(any(s[0]=='assert_stack' and s[5]==1 for s in b.steps[i:j]));self.assertEqual(b.life[p],18);self.assertEqual(b.objects['source']['zone'],'battlefield')
 def test_zero_toughness_death_has_no_dead_stat_lookups(self):
  for k in ('one_toughness','indestructible'):
   b=self.matrix(16926,k);self.assertEqual(b.objects['recipient']['zone'],'graveyard');i=max(i for i,s in enumerate(b.steps) if s[0]=='require_card' and s[1]=='recipient' and s[3]=='in_play');self.assertFalse(any(s[0]=='assert_card' and s[1]=='recipient' for s in b.steps[i+1:]))
 def test_tax_is_paid_by_real_nonmana_cost(self):
  for c in m.IDS:
   b=self.matrix(c,'tax');self.assertEqual(b.wallet[b.owner],[0]*6);self.assertTrue(any(s[0]=='cast' and s[1]=='taxer' for s in b.steps))
 def test_green_filter_differs_from_unrestricted_novijen(self):
  self.assertEqual(self.matrix(8243,'wrong_color').counters['recipient'],1);self.assertEqual(self.matrix(10629,'wrong_color').counters['recipient'],0)
 def test_repeat_preserves_old_counter_without_reusing_entry_history(self):
  for c in (8243,10629,15671):
   b=self.matrix(c,'repeat');self.assertEqual(b.counters['recipient'],1);self.assertEqual(b.counters['second'],1);self.assertNotIn('recipient',b.fresh);self.assertIn('second',b.fresh)
 def test_real_combat_and_opposing_turn_block_dunes_counter_only(self):
  for k in ('opposing_turn','combat_denied'):
   b=self.matrix(16926,k);self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertEqual(b.counters.get('recipient',0),0);self.assertEqual(b.wallet[b.owner][0],2)
