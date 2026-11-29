from pathlib import Path
from copy import deepcopy
import sys,json,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import life_gain_optional_payments_recipes as m
class OptionalGainGuards(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'};cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards']
 def boards(self):
  for n,p in m.profiles()['sources'].items():
   for seat in (0,1):
    b=m.Board(p['registry']['csvid'],n,'gain_four',seat,self.rows,self.oracle);b.run();yield b
 def test_whole_oracle_required(self):
  for n,p in m.profiles()['sources'].items():
   m.classify(self.oracle[n],p['registry']['csvid']);o=deepcopy(self.oracle[n]);o['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(o,p['registry']['csvid'])
 def test_witness_rebinding_rejected(self):
  r=deepcopy(self.rows);r['Sacred Nectar']['csvid']=-1
  with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,r)
 def test_real_gain_and_fee_reserve(self):
  for b in self.boards():
   ops=[s[0] for s in b.steps];self.assertEqual(ops.count('cast'),2);self.assertEqual(b.life[b.owner],24);self.assertEqual(b.wallet[b.owner],[0]*6);self.assertIn('choose_trigger_source' if b.csvid==15432 and b.owner==0 else 'choose_dialog' if b.csvid!=15432 else 'choose_target',ops)
 def test_no_synthetic_event_or_state(self):
  for b in self.boards():self.assertFalse({s[0] for s in b.steps}&{'set_life','gain_life','deal_damage','set_counter','destroy','spawn_token'})

 def matrix_boards(self):
  for n,p in m.profiles()['sources'].items():
   for v in m.variants({'csvid':p['registry']['csvid']}):
    k,seat=v.rsplit('_',1);b=m.Board(p['registry']['csvid'],n,k,int(seat),self.rows,self.oracle);b.run();yield b
 def test_decline_retains_real_available_fee(self):
  for b in self.matrix_boards():
   if b.mode=='decline':self.assertEqual(b.wallet[b.owner],b.fee());self.assertEqual(b.total,0);self.assertEqual(len(b.library[b.owner]),4)
 def test_real_source_removal_and_event_exclusions(self):
  for b in self.matrix_boards():
   if b.mode=='source_removed':self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertTrue(any(s[0]=='cast' and s[1]=='kill' for s in b.steps))
   if b.mode=='no_gain':self.assertEqual(b.life[b.owner],18)
   if b.mode=='opponent_gain':self.assertEqual(b.life[b.foe],24);self.assertEqual(b.life[b.owner],20)
 def test_well_zero_and_exact_maximum_preserve_real_draws_and_fees(self):
  n='Well of Lost Dreams'
  for k,drawn,mana in (('x_zero',0,[2,0,0,0,0,0]),('x_maximum',4,[0]*6)):
   for p in (0,1):
    b=m.Board(6995,n,k,p,self.rows,self.oracle);b.run();self.assertEqual(len(b.library[p]),4-drawn);self.assertEqual(b.wallet[p],mana)
 def test_matrix_has_no_synthetic_damage_counter_or_life_history(self):
  for b in self.matrix_boards():self.assertFalse({s[0] for s in b.steps}&{'set_life','gain_life','deal_damage','set_counter','destroy','spawn_token'})

 def test_opponent_gain_card_returns_to_its_actual_owner_grave(self):
  for b in self.matrix_boards():
   if b.mode=='opponent_gain':self.assertEqual(b.owners['gain'],b.foe);self.assertEqual(b.objects['gain']['player'],b.foe);self.assertEqual(b.objects['gain']['zone'],'graveyard')
