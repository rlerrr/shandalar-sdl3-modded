"""Guard whole Oracle, scope exclusions, actual paid actions and complete variants."""
from pathlib import Path
from copy import deepcopy
import json,sys,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file())
sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import global_x_damage_scope_recipes as m
class GlobalXDamageGuards(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];cls.rows={r['name']:r for r in registry() if r['kind']!='internal'}
 def test_whole_source_and_witness_changes_are_rejected(self):
  for n,p in m.profiles()['sources'].items():
   m.classify(self.oracle[n],p['registry']['csvid']);bad=deepcopy(self.oracle[n]);bad['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(bad,p['registry']['csvid'])
  bad=deepcopy(self.rows);bad['Shu Cavalry']['csvid']=-1
  with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,bad)
 def test_exact_three_homes_and_complete_both_seat_variants(self):
  from case_files import select_case_files
  homes=select_case_files(HERE/'data/cases',csvids=sorted(m.SCOPES));self.assertEqual(len(homes),3)
  for f in homes:
   d=json.loads(f.read_bytes());s=d['recipes'][0];m.spec(s,self.oracle[d['card']]);self.assertEqual(len(s['variants']),12);bad=deepcopy(s);bad['variants'].pop()
   with self.assertRaises(ValueError):m.spec(bad,self.oracle[d['card']])
 def boards(self):
  for n,p in m.profiles()['sources'].items():
   c=p['registry']['csvid']
   for k in m.MODES:
    for seat in (0,1):
     b=m.Board(c,n,k,seat,self.rows,self.oracle);b.run();yield b
 def test_only_real_payment_movement_and_permission_actions(self):
  for b in self.boards():
   ops={s[0] for s in b.steps};self.assertFalse(ops&{'destroy','set_counter','set_life','deal_damage','spawn_token','observe_search_filters'})
   self.assertEqual(b.objects['source']['zone'],'hand' if b.mode=='short_color' else 'graveyard')
   self.assertTrue(all(o['zone']!='library' or o['name'] in ('Island','Plains','Swamp','Forest','Mountain') for o in b.objects.values()))
   if b.csvid==m.MAGMA:
    for p in (0,1):self.assertTrue(any(s[0]=='cast' and s[1]==f'walker{p}' for s in b.steps))
 def test_counter_prevention_and_replay_receipts_are_present(self):
  for b in self.boards():
   ops=[s[0] for s in b.steps]
   if b.mode=='countered':self.assertTrue(any(s[0]=='cast_response' and s[1]=='counter' for s in b.steps));self.assertIn('resolve_response',ops)
   if b.mode=='prevented':self.assertTrue(any(s[0]=='cast' and s[1]=='shield' for s in b.steps));self.assertEqual(b.objects['shield']['player'],b.foe)
   if b.mode=='replay':
    start=ops.index('capture');end=ops.index('record_state');rest=ops.index('restore');self.assertEqual(b.steps[start+1:end],b.steps[rest+1:-1]);self.assertEqual(ops[-1],'assert_recorded_state')
 def test_scope_exclusions_and_plane_damage_follow_oracle(self):
  for b in self.boards():
   if b.mode=='short_color':continue
   if b.csvid==m.MAGMA:
    self.assertEqual(b.life,[20,20])
    for p in (0,1):self.assertTrue(any(s[0]=='assert_counter' and s[1]==f'walker{p}' and s[5]==(3 if b.mode in ('countered','zero') else 1) for s in b.steps))
   elif b.mode=='prevented':self.assertEqual((b.life[b.owner],b.life[b.foe]),(18,20))
   elif b.mode in ('countered','zero'):self.assertEqual(b.life,[20,20])
   else:self.assertEqual(b.life,[18,18])
