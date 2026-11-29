from pathlib import Path
from copy import deepcopy
import sys,json,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import life_gain_event_receipts_recipes as m
class LifeGainGuards(unittest.TestCase):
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

 def test_printed_and_temporary_keyword_clauses_have_real_combat(self):
  for c,values in m.EXTRA.items():
   name=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==c)
   for k in values:
    for seat in (0,1):
     b=m.Board(c,name,k,seat,self.rows,self.oracle);b.run();ops=[s[0] for s in b.steps];self.assertGreaterEqual(ops.count('advance_turn'),4 if k.startswith('expired_') else 2);self.assertIn('combat_damage',ops);self.assertIn('block',ops);self.assertFalse(set(ops)&{'deal_damage','set_life','set_counter','destroy'})
 def test_deathtouch_uses_toughness_above_source_power(self):
  for c,k in ((15372,'printed_deathtouch'),(15384,'granted_deathtouch'),(15384,'expired_deathtouch')):
   name=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==c);b=m.Board(c,name,k,0,self.rows,self.oracle);b.run();self.assertEqual(b.objects['blocker']['name'],'Giant Spider');self.assertGreater(int(self.oracle['Giant Spider']['toughness']),int(self.oracle[name]['power']));self.assertEqual(b.objects['blocker']['zone'],'battlefield' if k.startswith('expired_') else 'graveyard')
