"""Guard exact Oracle, native identity and declared replacement pilot scope."""
from pathlib import Path
from copy import deepcopy
import json,sys,unittest
HERE=Path(__file__).resolve().parent
ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file())
sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import graveyard_library_replacement_riders_recipes as model
class ReplacementGuards(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards']
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'}
 def test_complete_oracle_change_rejected(self):
  for n,p in model.profiles()['sources'].items():
   model.classify(self.oracle[n],p['registry']['csvid']);bad=deepcopy(self.oracle[n]);bad['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):model.classify(bad,p['registry']['csvid'])
 def test_native_witness_identity_change_rejected(self):
  model.validate_witnesses(self.oracle,self.rows);bad=deepcopy(self.rows);bad['Grizzly Bears']['csvid']=-1
  with self.assertRaises(ValueError):model.validate_witnesses(self.oracle,bad)
 def test_only_own_declared_homes_and_complete_variants(self):
  from case_files import select_case_files
  homes=select_case_files(HERE/'data/cases',csvids=sorted(model.CONTROLS));self.assertEqual(len(homes),10)
  for path in homes:
   home=json.loads(path.read_bytes());d=home['recipes'][0];model.spec(d,self.oracle[home['card']]);bad=deepcopy(d);bad['variants']=[]
   with self.assertRaises(ValueError):model.spec(bad,self.oracle[home['card']])
 def test_no_replacement_created_by_zone_or_history_setter(self):
  for n,p in model.profiles()['sources'].items():
   c=p['registry']['csvid'];b=model.Board(c,n,'paid_replacement',0,self.rows,self.oracle);b.run()
   self.assertFalse({'destroy','spawn_token','set_counter','set_history','move_card','put_into_play'}&{s[0] for s in b.steps})
   self.assertEqual(b.wallet,[[0]*6,[0]*6])
   self.assertIn('cast',{s[0] for s in b.steps})
