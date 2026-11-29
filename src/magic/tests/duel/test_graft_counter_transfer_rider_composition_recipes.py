"""Reject changed Oracle/native identities and incomplete card declarations."""
from pathlib import Path
from copy import deepcopy
import json,sys,unittest
HERE=Path(__file__).resolve().parent
ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').exists())
sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import graft_counter_transfer_rider_composition_recipes as m
class GraftGuards(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards']
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'}
 def test_whole_oracle_change_is_rejected(self):
  for n,p in m.profiles()['sources'].items():
   m.classify(self.oracle[n],p['registry']['csvid']);bad=deepcopy(self.oracle[n]);bad['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(bad,p['registry']['csvid'])
 def test_changed_witness_native_identity_is_rejected(self):
  m.validate_witnesses(self.oracle,self.rows);bad=deepcopy(self.rows);bad['Hill Giant']['csvid']=-1
  with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,bad)
 def test_own_homes_and_incomplete_declaration_rejected(self):
  from case_files import select_case_files
  homes=select_case_files(HERE/'data/cases',csvids=sorted(m.CONTROLS));self.assertEqual(len(homes),5)
  for f in homes:
   d=json.loads(f.read_bytes());m.spec(d['recipes'][0],self.oracle[d['card']]);bad=deepcopy(d['recipes'][0]);bad['variants']=[]
   with self.assertRaises(ValueError):m.spec(bad,self.oracle[d['card']])
 def test_stateful_predicate_is_never_probed(self):
  for n,p in m.profiles()['sources'].items():
   c=p['registry']['csvid'];mode,seat=m.CONTROLS[c].rsplit('_',1);b=m.Board(c,n,mode,int(seat),self.rows,self.oracle);b.run()
   self.assertFalse({'observe_search_filters','destroy','spawn_token','set_counter'}&{s[0] for s in b.steps})
   self.assertEqual(b.wallet,[[0]*6,[0]*6]);self.assertEqual(b.objects['source']['zone'],'graveyard' if c==8283 else 'battlefield')
