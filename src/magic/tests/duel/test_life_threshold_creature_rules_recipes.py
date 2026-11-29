
from pathlib import Path
from copy import deepcopy
import sys,json,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import life_threshold_creature_rules_recipes as m
class Guards(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'};cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards']
 def boards(self):
  for n,pin in m.profiles()['sources'].items():
   for p in (0,1):
    b=m.Board(pin['registry']['csvid'],n,'condition',p,self.rows,self.oracle);b.run();yield b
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

 def test_independent_final_stats(self):
  for b in self.boards():self.assertEqual(b.stats(),{13125:(10,10),10752:(2,2),9764:(8,8),11172:(6,6)}[b.csvid])
 def test_no_fake_life_or_rule_history(self):
  for b in self.boards():self.assertFalse({s[0] for s in b.steps}&{'set_power','set_toughness','set_type','set_color','set_counter','set_life','gain_life','lose_life','deal_damage','destroy','attach','set_special_flags'})
 def test_life_thresholds_come_from_actual_paid_spells(self):
  for b in self.boards():self.assertEqual(b.life[b.owner],{13125:40,10752:11,9764:33,11172:36}[b.csvid]);self.assertGreater(sum(s[0]=='cast' for s in b.steps),1);self.assertEqual(b.wallet,[[0]*6,[0]*6])
 def test_shadow_self_damage_does_not_target_the_future_source(self):
  for b in self.boards():
   if b.csvid==10752:self.assertEqual(sum(s[0]=='choose_player' and s[5]==b.owner for s in b.steps),3);self.assertFalse(any(s[0]=='choose_target' for s in b.steps))
 def test_divinity_single_legal_hybrid_path(self):
  for b in self.boards():
   if b.csvid==9764:self.assertEqual(b.cost('source'),[0,0,0,0,0,5]);self.assertFalse(any(s[0]=='choose_color' for s in b.steps))

 def matrix_boards(self):
  for n,pin in m.profiles()['sources'].items():
   for k in m.MATRIX_MODES[pin['registry']['csvid']]:
    for seat in (0,1):
     b=m.Board(pin['registry']['csvid'],n,k,seat,self.rows,self.oracle);b.run();yield b
 def test_no_synthetic_life_or_rules(self):
  for b in self.matrix_boards():self.assertFalse({s[0] for s in b.steps}&{'set_power','set_toughness','set_type','set_color','set_counter','set_life','gain_life','lose_life','deal_damage','destroy','attach','set_special_flags'})
 def test_zero_toughness_resolution_never_binds_dead_slot(self):
  for b in self.matrix_boards():
   if b.csvid==10752 and b.mode in ('life_thirteen','life_fourteen','initial_twenty','pending_gain'):self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertFalse(any(s[0]=='bind_permanent' and s[1]=='source' for s in b.steps))
 def test_real_pending_three_bolts_rescue_shadow(self):
  for b in self.matrix_boards():
   if b.mode=='pending_rescue':self.assertEqual(b.life[b.owner],11);self.assertEqual(b.stats(),(2,2));self.assertEqual(sum(s[0]=='cast_response' for s in b.steps),3)
 def test_real_monk_counter_and_pump_survival(self):
  for b in self.matrix_boards():
   if b.mode in ('counter_survival','pump_survival'):self.assertEqual(b.life[b.owner],13);self.assertEqual(b.objects['source']['zone'],'battlefield' if b.mode=='counter_survival' else 'graveyard');self.assertTrue(any(s[0]=='cast' and s[1]=='monk' for s in b.steps))
 def test_lifelink_crosses_without_retroactive_damage(self):
  for b in self.matrix_boards():
   if b.mode=='combat_below' and b.csvid==11172:self.assertEqual(b.life[b.owner],30);self.assertEqual(b.stats(),(6,6));self.assertEqual(b.life[b.foe],20)
   if b.mode=='combat_below' and b.csvid==9764:self.assertEqual(b.life[b.owner],28);self.assertEqual(b.life[b.foe],16);self.assertEqual(b.stats(),(8,8))
   if b.mode=='opponent_crossing':self.assertEqual(b.life[b.owner],34);self.assertEqual(b.life[b.foe],7);self.assertEqual(b.stats(),(10,10))
 def test_hybrid_paths_have_exact_printed_five_pips(self):
  for b in self.matrix_boards():
   if b.mode in ('alternate_black','mixed_hybrid'):self.assertEqual(b.cost('source'),[0,5,0,0,0,0] if b.mode=='alternate_black' else [0,2,0,0,0,3]);self.assertEqual(sum(b.cost('source')),5)
 def test_no_illegal_protected_target_plan(self):
  for b in self.matrix_boards():
   if b.mode.startswith('protection_'):self.assertFalse(any(s[0]=='choose_target' and s[1]=='source' for s in b.steps));self.assertTrue(any(s[0]=='block' and s[5]==0 for s in b.steps))
 def test_true_owner_preserved(self):
  for b in self.matrix_boards():
   for r,o in b.objects.items():
    if o['zone'] not in ('battlefield','stack'):self.assertEqual(o['player'],b.owners[r])

 def test_white_blocker_has_no_entry_trigger_plan(self):
  for b in self.matrix_boards():
   if b.mode=='protection_white_block':self.assertEqual(b.objects['blocker']['name'],'Gavony Ironwright');self.assertNotIn('When ',b.oracle['Gavony Ironwright']['oracle_text']);self.assertEqual(b.oracle['Gavony Ironwright']['colors'],['W'])
 def test_orphan_aura_stability_uses_an_actual_spell(self):
  for b in self.matrix_boards():
   if b.mode=='control_death_stability':self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['theft']['zone'],'graveyard');self.assertEqual(b.life[b.foe],18);self.assertTrue(any(s[0]=='cast' and s[1]=='carrier' for s in b.steps))
