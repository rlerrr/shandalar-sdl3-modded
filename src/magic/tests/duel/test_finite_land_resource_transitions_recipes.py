from pathlib import Path
from copy import deepcopy
import sys,json,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import finite_land_resource_transitions_recipes as m
class FiniteLandGuards(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'};cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards']
 def boards(self):
  for n,pin in m.profiles()['sources'].items():
   for p in (0,1):
    b=m.Board(pin['registry']['csvid'],n,'play_mana',p,self.rows,self.oracle);b.run();yield b
 def test_whole_oracle_required(self):
  for n,p in m.profiles()['sources'].items():
   m.classify(self.oracle[n],p['registry']['csvid']);o=deepcopy(self.oracle[n]);o['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(o,p['registry']['csvid'])
 def test_witness_rebinding_rejected(self):
  r=deepcopy(self.rows);r['Island']['csvid']=-1
  with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,r)
 def test_complete_source_specific_declarations(self):
  for n,p in m.profiles()['sources'].items():
   c=p['registry']['csvid'];homes=list((HERE/'data/cases/cards'/f'{c//100:03}').glob(f'{c:05}-*.json'));self.assertEqual(len(homes),1);d=json.loads(homes[0].read_bytes())['recipes'][0];m.spec(d,self.oracle[n]);bad=deepcopy(d);bad['variants'].pop()
   with self.assertRaises(ValueError):m.spec(bad,self.oracle[n])
 def test_actual_land_play_has_no_source_cast_or_cost(self):
  for b in self.boards():self.assertEqual(sum(s[0]=='play_land' for s in b.steps),1);self.assertFalse(any(s[0]=='cast' and s[1]=='source' for s in b.steps));self.assertEqual(self.oracle[b.name]['mana_cost'],'')
 def test_one_real_mana_activation_has_exact_output(self):
  for b in self.boards():
   expected=[0]*6;expected[0 if b.csvid==15176 else 4]=1;self.assertEqual(b.wallet[b.owner],expected);self.assertEqual(b.tapped['source'],1)
 def test_no_synthetic_counters_damage_or_life(self):
  for b in self.boards():self.assertFalse({s[0] for s in b.steps}&{'set_life','gain_life','deal_damage','set_counter','destroy','spawn_token'})

 def test_mage_ring_ai_mana_uses_the_actual_offered_dialog_only(self):
  for b in self.boards():self.assertEqual(sum(s[0]=='choose_dialog' for s in b.steps),int(b.csvid==15176 and b.owner==1))
 def test_storage_mode_retains_exact_one_cost_and_a_paid_reserve_control(self):
  for k,left in (('store_exact_one',0),('store_with_reserve',1)):
   for p in (0,1):
    b=m.Board(15176,'Mage-Ring Network',k,p,self.rows,self.oracle);b.run();self.assertEqual(b.wallet[p],[left,0,0,0,0,0]);self.assertEqual(b.resource,1);self.assertTrue(any(s[0]=='choose_activation_mode' and s[3]=='Add a counter' for s in b.steps));self.assertTrue(any(s[0]=='require_activation_mode' and s[5]==1 for s in b.steps))

 def matrix_boards(self):
  for n,pin in m.profiles()['sources'].items():
   for v in m.variants({'csvid':pin['registry']['csvid']}):
    k,p=v.rsplit('_',1);b=m.Board(pin['registry']['csvid'],n,k,int(p),self.rows,self.oracle);b.run();yield b
 def test_mining_exhaustion_is_three_real_uses_and_sacrifice(self):
  for b in self.matrix_boards():
   if b.mode=='deplete':self.assertEqual(sum(s[0]=='activate' and s[5]==1 for s in b.steps),3);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.life[b.foe],14)
 def test_produced_mana_is_spent_without_refunding(self):
  for b in self.matrix_boards():
   if b.mode in ('deplete','bounce_after_two'):
    start=next(i for i,s in enumerate(b.steps) if s[0]=='activate');funds=[(s[4],s[8],s[5]) for s in b.steps[start:] if s[0]=='set_mana'];expected=[] if b.mode=='deplete' else [(b.owner,i,v) for i,v in enumerate(m.cost_from_oracle(self.oracle['Boomerang']))];self.assertEqual(funds,expected);self.assertEqual(b.wallet[b.owner],[0]*6)
 def test_tendo_colorless_preserves_charge_and_depleted_fallback_remains(self):
  for b in self.matrix_boards():
   if b.mode=='colorless_preserves':self.assertEqual(b.resource,1);self.assertEqual(b.wallet[b.owner],[1,0,0,0,0,0])
   if b.mode=='depleted_fallback':self.assertEqual(b.resource,0);self.assertEqual(b.objects['source']['zone'],'battlefield')
 def test_paradise_has_real_own_untap_and_no_use_contrast(self):
  for b in self.matrix_boards():
   if b.mode in ('return_next_untap','return_and_replay','bounce_used_replay'):
    self.assertGreaterEqual(sum(s[0]=='advance_turn' for s in b.steps),2);self.assertEqual(b.objects['source']['zone'],'hand' if b.mode=='return_next_untap' else 'battlefield')
 def test_any_number_preserves_zero_and_partial_storage_removal(self):
  for b in self.matrix_boards():
   if b.mode=='zero_no_counter':self.assertTrue(any(s[0]=='choose_number' and s[5]==0 for s in b.steps))
   if b.mode=='remove_partial':self.assertEqual([s[5] for s in b.steps if s[0]=='choose_number'],[1,2]);self.assertEqual(b.resource,0);self.assertEqual(b.wallet[b.owner],[0]*6)
 def test_no_synthetic_resources_or_timing_in_matrix(self):
  for b in self.matrix_boards():self.assertFalse({s[0] for s in b.steps}&{'set_life','gain_life','deal_damage','set_counter','destroy','spawn_token'})
