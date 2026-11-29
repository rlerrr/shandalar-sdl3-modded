
from pathlib import Path
from copy import deepcopy
import sys,json,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import resource_defined_creature_size_recipes as m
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
 def test_all_sources_really_cast_and_pay(self):
  for b in self.boards():self.assertEqual(sum(s[0]=='cast' and s[1]=='source' for s in b.steps),1);self.assertEqual(b.wallet[b.owner],[0]*6);self.assertEqual(b.objects['source']['zone'],'battlefield')
 def test_no_fake_pt_type_or_mana_value(self):
  for b in self.boards():self.assertFalse({s[0] for s in b.steps}&{'set_power','set_toughness','set_type','set_cmc','set_life','gain_life','deal_damage','set_counter','destroy','spawn_token'})
 def test_ooze_excludes_itself_and_foreign_creatures(self):
  for b in self.boards():
   if b.csvid==6475:self.assertEqual(b.expected_size(),6);self.assertEqual(b.oracle[b.name]['cmc'],7);self.assertEqual(b.objects['foreign']['player'],b.foe)
 def test_graveyard_type_and_owner_rules_are_distinct(self):
  for b in self.boards():
   if b.csvid!=6475:self.assertEqual(b.expected_size(),2);self.assertTrue(any(o['zone']=='graveyard' and o['player']==b.foe for o in b.objects.values()))
 def test_characteristic_stats_follow_actual_entry_guard(self):
  for b in self.boards():
   i=next(i for i,s in enumerate(b.steps) if s[0]=='require_card' and s[3]=='in_play');self.assertTrue(any(s[0]=='assert_card' and s[1]=='source' and s[3]=='power' for s in b.steps[i:]));self.assertEqual(b.life,[20,20]);self.assertEqual(list(map(len,b.library)),[3,3])

 def compound(self,c):
  n=next(n for n,r in self.rows.items() if r['csvid']==c);b=m.Board(c,n,m.EXTRA[c],0,self.rows,self.oracle);b.run();return b
 def test_wurm_dies_after_exile_and_is_new_grave_creature(self):
  b=self.compound(11890);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['grave0']['zone'],'exile');self.assertEqual(b.objects['grave1']['zone'],'exile');self.assertEqual(b.expected_size(),1)
 def test_keywords_use_real_mature_combat(self):
  for c in (5502,5521):
   b=self.compound(c);self.assertEqual(sum(s[0]=='advance_turn' for s in b.steps),2);self.assertTrue(any(s[0]=='attack' and s[1]=='source' for s in b.steps));self.assertEqual(b.tapped['source'],int(c==5521));self.assertEqual(b.life[b.foe],18)
 def test_ooze_actual_resource_removal_changes_mana_value_sum(self):
  b=self.compound(6475);self.assertEqual(b.expected_size(),4);self.assertEqual(b.objects['small']['zone'],'graveyard');self.assertTrue(any(s[0]=='cast' and s[1]=='answer' for s in b.steps))
 def matrix(self,c,k,p=0):
  n=next(n for n,r in self.rows.items() if r['csvid']==c);b=m.Board(c,n,k,p,self.rows,self.oracle);b.run();return b
 def test_all_matrices_keep_characteristics_independent(self):
  for c in m.IDS:
   for v in m.variants({'csvid':c}):
    k,p=v.rsplit('_',1);b=self.matrix(c,k,int(p));self.assertFalse({s[0] for s in b.steps}&{'set_power','set_toughness','set_type','set_cmc','set_counter','set_life','gain_life','deal_damage','destroy','spawn_token'})
 def test_zero_entry_stops_before_dead_permanent_binding(self):
  for c in m.IDS:
   b=self.matrix(c,'zero');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertFalse(any(s[0]=='bind_permanent' and s[1]=='source' for s in b.steps));self.assertTrue(any(s[0]=='require_card' and s[3]=='in_play' and s[5]==0 for s in b.steps))
 def test_wurm_counter_keeps_zero_characteristic_alive(self):
  b=self.matrix(11890,'counter_resource_change');self.assertEqual(b.expected_size(),0);self.assertEqual(b.counter,1);self.assertEqual(b.total(),1);self.assertEqual(b.objects['source']['zone'],'battlefield')
 def test_cognivore_cleanup_remembers_growth_card_in_grave(self):
  b=self.matrix(5521,'pump_expiry');self.assertEqual(b.expected_size(),3);self.assertEqual(b.pump,0);self.assertEqual(b.total(),3);self.assertEqual(b.objects['layer']['zone'],'graveyard')
 def test_control_observation_does_not_use_stale_reference(self):
  for c in m.IDS:
   b=self.matrix(c,'control_changed');i=next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='answer');self.assertTrue(b.source_global);self.assertEqual(b.objects['source']['player'],b.foe);self.assertFalse(any(s[0]=='assert_card' and s[1]=='source' for s in b.steps[i:]));self.assertTrue(any(s[0]=='assert_matching_permanents' for s in b.steps[i:]))
 def test_recovery_uses_cast_selector_without_missing_hand_lookup(self):
  for c in m.IDS:
   b=self.matrix(c,'recovery');r='recover' if c==6475 else 'grave0';self.assertEqual(b.objects[r]['zone'],'hand');self.assertFalse(any(s[0]=='bind_hand' and s[1]==r for s in b.steps));self.assertTrue(any(s[0]=='choose_zone_card' for s in b.steps))
 def test_mv_and_count_rules_give_distinct_expected_values(self):
  for c in m.IDS:
   b=self.matrix(c,'count_not_mv');self.assertEqual(b.expected_size(),8 if c==6475 else 2)
 def test_both_graves_exile_moves_death_after_second_effect(self):
  for c in (5502,5521):
   b=self.matrix(c,'both_graves_exiled');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(sum(s[0]=='activate' for s in b.steps),2);self.assertEqual(b.expected_size(),0)
 def test_pending_response_updates_resources_before_source_entry(self):
  for c in m.IDS:
   b=self.matrix(c,'pending_resource_added');self.assertTrue(any(s[0]=='cast_response' and s[1]=='addition' for s in b.steps));self.assertEqual(b.expected_size(),8 if c==6475 else 3 if c==5521 else 2);self.assertEqual(b.life[b.foe],20 if c==6475 else 18)
