from pathlib import Path
from copy import deepcopy
import sys,json,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import life_gain_amount_and_team_receipts_recipes as m
class LifeGainAmountTeamGuards(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'};cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards']
 def boards(self):
  for name,pin in m.profiles()['sources'].items():
   for k in m.MODES:
    for p in (0,1):
     b=m.Board(pin['registry']['csvid'],name,k,p,self.rows,self.oracle);b.run();yield b
 def test_whole_oracle_changes_rejected(self):
  for name,p in m.profiles()['sources'].items():
   m.classify(self.oracle[name],p['registry']['csvid']);o=deepcopy(self.oracle[name]);o['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(o,p['registry']['csvid'])
 def test_witness_rebinding_rejected(self):
  rows=deepcopy(self.rows);rows['Sacred Nectar']['csvid']=-1
  with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,rows)
 def test_declarations_complete_and_exact(self):
  for n,p in m.profiles()['sources'].items():
   c=p['registry']['csvid']
   homes=[q for q in (HERE/'data/cases/cards'/f'{c//100:03}').glob(f'{c:05}-*.json')];self.assertEqual(len(homes),1);d=json.loads(homes[0].read_bytes())['recipes'][0];m.spec(d,self.oracle[n]);bad=deepcopy(d);bad['variants'].pop()
   with self.assertRaises(ValueError):m.spec(bad,self.oracle[n])
 def test_no_synthetic_history_or_card_state(self):
  for b in self.boards():self.assertFalse({s[0] for s in b.steps}&{'gain_life','set_life','set_counter','deal_damage','spawn_token','destroy'})
 def test_gain_amount_and_event_contrasts(self):
  for b in self.boards():
   k=b.mode;p=b.owner;gain=k not in ('gain_prevented','no_gain');seat=b.foe if k=='opponent_gain' else p
   self.assertEqual(b.life[seat],20+(8 if k=='two_events' else 4) if gain else 18 if k=='no_gain' else 20)
 def test_expiry_uses_real_turn_and_independent_paid_removal(self):
  for b in self.boards():
   if b.mode=='expiry':self.assertTrue(any(s[0]=='advance_turn' for s in b.steps))
   if b.mode=='source_removed':self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertTrue(any(s[0]=='cast' and s[1]=='kill' for s in b.steps))

 def test_opponent_target_legality_keeps_correct_oracle_expectation(self):
  for c in (10463,15307):
   name=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==c)
   for seat in (0,1):
    b=m.Board(c,name,'protected_opponent',seat,self.rows,self.oracle);b.run();self.assertEqual(b.objects['mask']['player'],1-seat);self.assertEqual(b.life,[24,20] if seat==0 else [20,24]);self.assertFalse(any(s[0] in ('choose_player','choose_target') for s in b.steps))
 def test_printed_combat_is_real_and_feeds_distinct_gain_events(self):
  for c,life,drawn,team in ((15307,20,0,0),(12167,26,2,0),(13258,23,0,1)):
   name=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==c)
   for seat in (0,1):
    b=m.Board(c,name,'printed_combat',seat,self.rows,self.oracle);b.run();ops=[s[0] for s in b.steps];self.assertGreaterEqual(ops.count('advance_turn'),2);self.assertIn('combat_damage',ops);self.assertTrue(any(s[0]=='block' and s[5]==0 for s in b.steps));self.assertEqual(b.life[seat],life);self.assertEqual(len(b.library[seat]),3-drawn);self.assertEqual(b.team,team);self.assertFalse(set(ops)&{'set_life','deal_damage','set_counter','destroy'})
