
from pathlib import Path
from copy import deepcopy
import sys,json,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import graveyard_creature_size_rules_recipes as m
class Guards(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'};cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards']
 def boards(self):
  for n,pin in m.profiles()['sources'].items():
   for p in (0,1):
    b=m.Board(pin['registry']['csvid'],n,'size_control',p,self.rows,self.oracle);b.run();yield b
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
 def test_exact_typed_grave_expectations(self):
  for b in self.boards():self.assertEqual(b.expected_size(),{5607:2,5728:3,10305:4,13102:3}[b.csvid])
 def test_no_fake_characteristic_or_history(self):
  for b in self.boards():self.assertFalse({s[0] for s in b.steps}&{'set_power','set_toughness','set_type','set_cmc','set_counter','set_life','gain_life','deal_damage','destroy','spawn_token','set_special_flags'})
 def test_fresh_haste_is_real_attack_without_advance(self):
  for b in self.boards():
   if b.csvid==5607:self.assertFalse(any(s[0]=='advance_turn' for s in b.steps));self.assertTrue(any(s[0]=='attack' and s[1]=='source' and s[5]==1 for s in b.steps));self.assertEqual(b.life[b.foe],18)
 def test_wight_retains_printed_one_and_excludes_own_creatures(self):
  for b in self.boards():
   if b.csvid==13102:self.assertEqual(b.oracle[b.name]['power'],'1');self.assertEqual(b.objects['own_creature']['player'],b.owner);self.assertEqual(b.expected_size(),3)
 def test_real_sources_cast_and_fully_pay(self):
  for b in self.boards():self.assertEqual(sum(s[0]=='cast' and s[1]=='source' for s in b.steps),1);self.assertEqual(b.wallet[b.owner],[0]*6);self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertEqual(list(map(len,b.library)),[3,3])

 def test_removed_blocker_preserves_blocked_guard_and_keyword_contrast(self):
  for c in (5728,13102):
   n=next(n for n,r in self.rows.items() if r['csvid']==c);b=m.Board(c,n,'blocker_removed',0,self.rows,self.oracle);b.run();self.assertEqual(sum(s[0]=='require_card' and s[1]=='source' and s[3]=='blocked' and s[5]==1 for s in b.steps),2);self.assertEqual(b.life[b.foe],17 if c==5728 else 20);self.assertEqual(b.expected_size(),3 if c==5728 else 4);self.assertTrue(any(s[0]=='cast' and s[1]=='answer' for s in b.steps))
 def matrix(self,c,k,p=0):
  n=next(n for n,r in self.rows.items() if r['csvid']==c);b=m.Board(c,n,k,p,self.rows,self.oracle);b.run();return b
 def test_expansion_never_assigns_size_or_history(self):
  for c in m.IDS:
   for v in m.variants({'csvid':c}):
    k,p=v.rsplit('_',1);b=self.matrix(c,k,int(p));self.assertFalse({s[0] for s in b.steps}&{'set_power','set_toughness','set_type','set_cmc','set_counter','set_life','gain_life','deal_damage','destroy','spawn_token','set_special_flags'})
 def test_zero_opposing_count_retains_wight_printed_base(self):
  b=self.matrix(13102,'zero');self.assertEqual(b.total(),1);self.assertEqual(b.objects['source']['zone'],'battlefield')
 def test_dead_lord_becomes_new_grave_card_without_binding(self):
  b=self.matrix(10305,'zero');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.expected_size(),1);self.assertFalse(any(s[0]=='bind_permanent' and s[1]=='source' for s in b.steps))
 def test_lord_pump_cleanup_counts_growth_in_grave(self):
  b=self.matrix(10305,'pump_expiry');self.assertEqual(b.expected_size(),5);self.assertEqual(b.pump,0);self.assertEqual(b.total(),5)
 def test_land_addition_uses_actual_play_and_opposing_main_destruction(self):
  for k in ('own_added','opponent_added'):
   b=self.matrix(5728,k);self.assertTrue(any(s[0]=='play_land' and s[1]=='addition' for s in b.steps));self.assertTrue(any(s[0]=='cast' and s[1]=='answer' for s in b.steps));self.assertEqual(b.expected_size(),4);self.assertEqual(b.objects['addition']['zone'],'graveyard')
 def test_attack_after_control_change_has_fatal_actual_attacking_guard(self):
  for c in m.IDS:
   b=self.matrix(c,'changed_control_attack');self.assertEqual(b.objects['source']['player'],b.foe);self.assertTrue(any(s[0]=='require_card' and s[3]=='attacking' and s[5]==int(c==5607) for s in b.steps));self.assertEqual(b.life[b.owner],18 if c==5607 else 20)
 def test_wight_current_controller_sets_opponent_role(self):
  self.assertEqual(self.matrix(13102,'control_changed').expected_size(),2);self.assertEqual(self.matrix(13102,'control_returned').expected_size(),3)
 def test_both_grave_exiles_do_not_remove_wight_base(self):
  b=self.matrix(13102,'both_graves_exiled');self.assertEqual(b.expected_size(),1);self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertEqual(sum(s[0]=='activate' for s in b.steps),2)
 def test_lord_pending_instant_counts_before_source_enters(self):
  b=self.matrix(10305,'pending_resource_added');self.assertEqual(b.expected_size(),5);self.assertTrue(any(s[0]=='cast_response' and s[1]=='addition' for s in b.steps));self.assertEqual(b.life[b.foe],18)
