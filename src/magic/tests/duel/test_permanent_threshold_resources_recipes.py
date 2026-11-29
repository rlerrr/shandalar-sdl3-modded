
from pathlib import Path
from copy import deepcopy
import sys,json,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import permanent_threshold_resources_recipes as m
class Guards(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'};cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards']
 def boards(self):
  for n,pin in m.profiles()['sources'].items():
   for p in (0,1):
    b=m.Board(pin['registry']['csvid'],n,'threshold',p,self.rows,self.oracle);b.run();yield b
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
 def test_no_synthetic_resource_history(self):
  for b in self.boards():self.assertFalse({s[0] for s in b.steps}&{'set_life','gain_life','deal_damage','set_counter','destroy','spawn_token'})
 def test_actual_tapped_entry_before_own_untap(self):
  for b in self.boards():
   if b.csvid in (9587,9592):self.assertEqual(sum(s[0]=='advance_turn' for s in b.steps),2);self.assertTrue(any(s[0]=='require_card' and s[3]=='tapped' and s[5]==1 for s in b.steps))
 def test_mox_output_really_spent(self):
  for b in self.boards():
   if b.csvid==11311:i=next(i for i,s in enumerate(b.steps) if s[0]=='activate');self.assertFalse(any(s[0]=='set_mana' for s in b.steps[i:]));self.assertEqual(b.wallet[b.owner],[0]*6);self.assertEqual(b.life[b.foe],18)
 def test_edge_cost_is_spent_before_destroy_effect(self):
  for b in self.boards():
   if b.csvid==10846:self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['victim']['zone'],'graveyard');self.assertTrue(any(s[0]=='require_card' and s[3]=='in_play' and s[5]==0 for s in b.steps))
 def test_shuffle_preserves_membership_and_never_assumes_order(self):
  for b in self.boards():
   if b.csvid==9592:self.assertFalse(b.ordered[b.owner]);self.assertTrue(b.ordered[b.foe]);self.assertEqual(b.shuffles[b.owner],1);self.assertEqual(list(map(len,b.library)),[3,3])
 def matrix(self,c,k,p=0):
  n=next(n for n,r in self.rows.items() if r['csvid']==c);b=m.Board(c,n,k,p,self.rows,self.oracle);b.run();return b
 def test_expansion_never_forges_history_or_costs(self):
  for c in m.IDS:
   for v in m.variants({'csvid':c}):
    k,p=v.rsplit('_',1);b=self.matrix(c,k,int(p));self.assertFalse({s[0] for s in b.steps}&{'set_life','gain_life','deal_damage','set_counter','destroy','spawn_token'})
 def test_mox_threshold_denial_has_no_unoffered_color_choice(self):
  for k in ('zero_support','one_support','foreign_support','wrong_support_type'):
   for p in (0,1):self.assertFalse(any(s[0]=='choose_color' for s in self.matrix(11311,k,p).steps))
 def test_paid_responses_preserve_pending_activation_depth(self):
  for c in (9587,9592,10846):
   for k in ('ability_countered','threshold_lost_pending'):
    b=self.matrix(c,k);r='counter' if k=='ability_countered' else 'answer';i=next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]==r);self.assertTrue(any(s[0]=='assert_stack' and s[5]==2 for s in b.steps[i:i+5]))
 def test_countered_shuffle_does_not_permute_or_increment(self):
  for p in (0,1):
   b=self.matrix(9592,'ability_countered',p);self.assertTrue(b.ordered[p]);self.assertEqual(b.shuffles[p],0);self.assertEqual(len(b.library[p]),3)
 def test_edge_self_sacrifice_survives_countering_as_a_paid_cost(self):
  for p in (0,1):
   b=self.matrix(10846,'ability_countered',p);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['victim']['zone'],'battlefield');self.assertEqual(b.wallet[p],[0]*6)
 def test_late_threshold_loss_does_not_cancel_committed_ability(self):
  for c in (9587,9592,10846):
   for p in (0,1):
    b=self.matrix(c,'threshold_lost_pending',p)
    if c==9587:self.assertEqual(b.life[b.foe],19)
    elif c==9592:self.assertEqual(b.shuffles[p],1)
    else:self.assertEqual(b.objects['victim']['zone'],'graveyard')
 def test_tax_fee_is_nonmana_except_mox(self):
  for c in m.IDS:
   for p in (0,1):
    b=self.matrix(c,'tax',p);self.assertTrue(any(s[0]=='cast' and s[1]=='taxer' for s in b.steps));self.assertEqual(b.wallet[p],[0,0,0,0,1,0] if c==11311 else [0]*6)
 def test_real_second_legend_reuses_unique_survivor(self):
  b=self.matrix(11311,'legendary');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['second_mox']['zone'],'battlefield');self.assertTrue(any(s[0]=='cast' and s[1]=='second_mox' for s in b.steps));self.assertTrue(any(s[0]=='choose_target' and s[1]=='source' for s in b.steps))

 def test_edge_itself_is_a_legal_nonbasic_target(self):
  for p in (0,1):
   b=self.matrix(10846,'self_target',p);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['victim']['zone'],'battlefield');self.assertTrue(any(s[0]=='choose_target' and s[1]=='source' for s in b.steps))
