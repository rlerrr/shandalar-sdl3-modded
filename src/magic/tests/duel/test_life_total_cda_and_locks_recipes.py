
from pathlib import Path
from copy import deepcopy
import sys,json,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import life_total_cda_and_locks_recipes as m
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

 def test_positive_sizes_from_independent_life_totals(self):
  for b in self.boards():self.assertEqual(b.stats(),{3890:(25,25),12419:(5,5),11336:(8,8),15494:(7,7)}[b.csvid])
 def test_no_synthetic_life_or_rules(self):
  for b in self.boards():self.assertFalse({s[0] for s in b.steps}&{'set_power','set_toughness','set_type','set_color','set_counter','set_life','gain_life','lose_life','deal_damage','destroy','attach','set_special_flags'})
 def test_real_clause_transports(self):
  for n,pin in m.profiles()['sources'].items():
   for seat in (0,1):
    b=m.Board(pin['registry']['csvid'],n,'clause_transport',seat,self.rows,self.oracle);b.run();self.assertGreater(sum(s[0]=='cast' for s in b.steps),1)
    if b.csvid==3890:self.assertEqual(b.objects['source']['zone'],'library');self.assertEqual(len(b.library[b.owner]),4);self.assertEqual(b.shuffles[b.owner],1)
 def test_fog_contrast_has_ordinary_damage_prevented(self):
  for n,pin in m.profiles()['sources'].items():
   if pin['registry']['csvid']==12419:
    b=m.Board(12419,n,'clause_transport',0,self.rows,self.oracle);b.run();self.assertEqual(b.life[b.foe],9);self.assertTrue(any(s[0]=='cast' and s[1]=='fog' for s in b.steps));self.assertTrue(any(s[0]=='assert_card' and s[1]=='wall' and s[3]=='damage' and s[5]==5 for s in b.steps))
 def test_emperion_lock_is_own_player_only(self):
  for n,pin in m.profiles()['sources'].items():
   if pin['registry']['csvid']==11336:
    b=m.Board(11336,n,'clause_transport',0,self.rows,self.oracle);b.run();self.assertEqual(b.life[b.owner],20);self.assertEqual(b.life[b.foe],9)

 def test_avatar_reveal_ack_is_resolution_only_and_actor_specific(self):
  n='Serra Avatar'
  for seat in (0,1):
   b=m.Board(3890,n,'clause_transport',seat,self.rows,self.oracle);b.run();acks=[i for i,s in enumerate(b.steps) if s[0]=='choose_dialog'];self.assertEqual(len(acks),int(seat==0))
   if acks:self.assertGreater(acks[0],max(i for i,s in enumerate(b.steps) if s[0]=='cast'));self.assertEqual(b.steps[acks[0]][5],0)

 def matrix_boards(self):
  for n,pin in m.profiles()['sources'].items():
   for k in m.MATRIX_MODES[pin['registry']['csvid']]:
    for seat in (0,1):
     b=m.Board(pin['registry']['csvid'],n,k,seat,self.rows,self.oracle);b.run();yield b
 def test_matrix_no_synthetic_state(self):
  for b in self.matrix_boards():self.assertFalse({s[0] for s in b.steps}&{'set_power','set_toughness','set_type','set_color','set_counter','set_life','gain_life','lose_life','deal_damage','destroy','attach','set_special_flags'})
 def test_rounded_opposing_half_boundaries(self):
  for b in self.matrix_boards():
   if b.csvid==12419 and b.mode.startswith('life_'):v=int(b.mode.split('_')[1]);self.assertEqual(b.stats(),((v+1)//2,)*2)
 def test_strict_starting_half_boundary(self):
  for b in self.matrix_boards():
   if b.csvid==15494 and b.mode.startswith('life_'):self.assertEqual(b.stats(),(7,7) if int(b.mode.split('_')[1])<10 else (4,4))
 def test_avatar_hand_and_library_grave_shuffle(self):
  for b in self.matrix_boards():
   if b.mode in ('hand_discard','library_mill'):self.assertEqual(b.shuffles[b.owner],1);self.assertFalse(b.ordered[b.owner]);self.assertEqual(b.objects['source']['zone'],'library');self.assertEqual(len(b.library[b.owner]),3 if b.mode=='library_mill' else 4)
 def test_emperion_pending_change_precedes_lock(self):
  for b in self.matrix_boards():
   if b.csvid==11336 and b.mode in ('pending_gain','pending_loss','late_gain','late_loss'):self.assertEqual(b.life[b.owner],25 if b.mode=='pending_gain' else 19 if b.mode=='pending_loss' else 20)
 def test_humility_releases_life_lock(self):
  for b in self.matrix_boards():
   if b.csvid==11336 and b.mode in ('humility','humility_before'):self.assertEqual(b.life[b.owner],22);self.assertEqual(b.stats(),(1,1))
 def test_paid_draw_allowed_after_source_removed(self):
  for b in self.matrix_boards():
   if b.mode=='payment_after_remove':self.assertEqual(b.life[b.owner],18);self.assertEqual(len(b.library[b.owner]),2);self.assertEqual([s[5] for s in b.steps if s[0]=='activate' and s[1]=='greed'],[0,1])
 def test_sacrifice_bypasses_indestructibility(self):
  for b in self.matrix_boards():
   if b.csvid==15494 and b.mode=='source_sacrificed':self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.life[b.foe],9)
 def test_current_controller_and_true_owner_are_distinct(self):
  for b in self.matrix_boards():
   for r,o in b.objects.items():
    if o['zone'] not in ('battlefield','stack'):self.assertEqual(o['player'],b.owners[r])

 def test_multiple_sources_use_distinct_copy_binding(self):
  for b in self.matrix_boards():
   if b.mode=='multiple_sources':self.assertTrue(any(s[0]=='bind_permanent_copy' and s[1]=='source2' and s[7]==1 for s in b.steps));self.assertEqual(b.life[b.owner],17)
 def test_paid_greed_spends_black_mana(self):
  for b in self.matrix_boards():
   if b.mode=='payment_after_remove':self.assertEqual(b.wallet,[list(m.ZERO),list(m.ZERO)]);self.assertEqual(b.life[b.owner],18)
