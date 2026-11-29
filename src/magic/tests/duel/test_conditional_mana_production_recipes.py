from pathlib import Path
from copy import deepcopy
import sys,json,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import conditional_mana_production_recipes as m
class Guards(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'};cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards']
 def boards(self):
  for n,pin in m.profiles()['sources'].items():
   for p in (0,1):
    b=m.Board(pin['registry']['csvid'],n,'printed_modes',p,self.rows,self.oracle);b.run();yield b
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
 def test_real_source_cast_or_land_and_no_synthetic_resources(self):
  for b in self.boards():self.assertEqual(sum(s[0]=='play_land' for s in b.steps),int(b.csvid in (16803,16863)));self.assertEqual(sum(s[0]=='cast' and s[1]=='source' for s in b.steps),int(b.csvid in (12681,18910)));self.assertFalse({s[0] for s in b.steps}&{'set_life','gain_life','deal_damage','set_counter','destroy','spawn_token'})
 def test_mana_outputs_are_spent_without_pool_replacement(self):
  for b in self.boards():
   if b.csvid!=18910:a=next(i for i,s in enumerate(b.steps) if s[0]=='activate');self.assertFalse(any(s[0]=='set_mana' for s in b.steps[a:]));self.assertEqual(b.wallet[b.owner],[0]*6)
 def test_lantern_grant_survives_provider_tap(self):
  for b in self.boards():
   if b.csvid==12681:self.assertEqual(b.tapped['source'],1);self.assertEqual(b.tapped['land'],1);self.assertEqual(b.life[b.foe],16)
 def test_spire_artifact_and_life_condition_are_distinct(self):
  for b in self.boards():
   if b.csvid==16803:self.assertEqual('artifact' in b.objects,b.owner==0);self.assertEqual(b.life[b.owner],19 if b.owner==0 else 20)
 def test_hoard_has_real_dragon_then_gold_cost_before_draw(self):
  for b in self.boards():
   if b.csvid==18910:self.assertTrue(any(s[0]=='cast' and s[1]=='dragon' for s in b.steps));self.assertEqual([s[5] for s in b.steps if s[0]=='assert_counter' and s[3]=='gold'],[0,1,0]);self.assertEqual(len(b.library[b.owner]),2);self.assertFalse(any(s[0]=='bind_hand' for s in b.steps))
 def matrix(self,c,k,p=0):
  n=next(n for n,r in self.rows.items() if r['csvid']==c);b=m.Board(c,n,k,p,self.rows,self.oracle);b.run();return b
 def test_reserve_is_preserved_by_printed_filter_fee(self):
  for p in (0,1):self.assertEqual(self.matrix(16863,'reserve',p).wallet[p],[2,1,1,1,1,1])
 def test_draw_tax_is_nonmana_and_gold_is_removed_before_response(self):
  for p in (0,1):
   b=self.matrix(18910,'draw_tax',p);self.assertEqual(b.wallet[p],[0]*6);self.assertEqual(b.gold,0);self.assertEqual(len(b.library[p]),2)
 def test_no_synthetic_counter_or_history_in_expansion(self):
  for c in m.IDS:
   for v in m.variants({'csvid':c}):
    k,p=v.rsplit('_',1);b=self.matrix(c,k,int(p));self.assertFalse({s[0] for s in b.steps}&{'set_life','gain_life','deal_damage','set_counter','destroy','spawn_token'})
 def test_foreign_and_original_forest_do_not_queue_unoffered_color(self):
  for k in ('provider_removed','provider_bounced','foreign_land'):
   for p in (0,1):self.assertFalse(any(s[0]=='choose_color' for s in self.matrix(12681,k,p).steps))
 def test_gold_requires_control_type_and_actual_entry(self):
  for k in ('prior_dragon','countered_dragon','non_dragon','foreign_dragon'):
   for p in (0,1):self.assertEqual(self.matrix(18910,k,p).gold,0)
 def test_countered_ability_spends_gold_without_drawing(self):
  for p in (0,1):
   b=self.matrix(18910,'ability_countered',p);self.assertEqual(b.gold,0);self.assertEqual(len(b.library[p]),3);i=next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='answer');self.assertTrue(any(s[0]=='assert_stack' and s[5]==2 for s in b.steps[i:i+5]))
 def test_draw_under_source_loss_has_no_missing_draw_object_bind(self):
  for p in (0,1):
   b=self.matrix(18910,'source_bounced_pending',p);self.assertEqual(b.objects['source']['zone'],'hand');self.assertEqual(len(b.library[p]),2);self.assertFalse(any(s[0]=='bind_hand' and s[1].startswith('deck') for s in b.steps))
 def test_actual_repeated_outputs_are_spent_before_turn_advance(self):
  for c in (12681,16803):
   b=self.matrix(c,'repeat');self.assertEqual(b.wallet[b.owner],[0]*6);self.assertEqual(b.life[b.foe],16);self.assertEqual(sum(s[0]=='advance_turn' for s in b.steps),2)
