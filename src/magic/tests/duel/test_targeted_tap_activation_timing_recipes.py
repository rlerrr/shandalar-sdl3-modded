from pathlib import Path
from copy import deepcopy
import sys,json,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import targeted_tap_activation_timing_recipes as m
class Guards(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'};cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards']
 def boards(self):
  for n,pin in m.profiles()['sources'].items():
   for p in (0,1):
    b=m.Board(pin['registry']['csvid'],n,'tap',p,self.rows,self.oracle);b.run();yield b
 def test_whole_oracle_required(self):
  for n,p in m.profiles()['sources'].items():
   m.classify(self.oracle[n],p['registry']['csvid']);o=deepcopy(self.oracle[n]);o['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(o,p['registry']['csvid'])
 def test_witness_rebinding_rejected(self):
  r=deepcopy(self.rows);r['Forest']['csvid']=-1
  with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,r)
 def test_source_declarations_complete(self):
  for n,p in m.profiles()['sources'].items():
   c=p['registry']['csvid'];d=json.loads(next((HERE/'data/cases/cards'/f'{c//100:03}').glob(f'{c:05}-*.json')).read_bytes())['recipes'][0];m.spec(d,self.oracle[n]);d['variants'].pop()
   with self.assertRaises(ValueError):m.spec(d,self.oracle[n])
 def test_actual_source_play_or_paid_cast(self):
  for b in self.boards():
   self.assertEqual(sum(s[0]=='play_land' for s in b.steps),int(b.csvid in (4578,6625)));self.assertEqual(sum(s[0]=='cast' and s[1]=='source' for s in b.steps),int(b.csvid not in (4578,6625)))
 def test_target_must_wait_for_resolution(self):
  for b in self.boards():
   a=next(i for i,s in enumerate(b.steps) if s[0]=='activate');g=next(i for i,s in enumerate(b.steps) if s[0]=='require_card' and s[1]=='target');r=next(i for i,s in enumerate(b.steps[a:],a) if s[0]=='resolve');self.assertLess(a,g);self.assertLess(g,r);self.assertEqual(b.steps[g][3:6],('tapped',0,0))
 def test_exact_fee_and_empty_pools(self):
  for b in self.boards():
   a=next(i for i,s in enumerate(b.steps) if s[0]=='activate');funds=[s[5] for s in b.steps[:a] if s[0]=='set_mana' and s[4]==b.owner][-6:];self.assertEqual(funds,m.cost_from_oracle({'mana_cost':m.IDS[b.csvid][1]}));self.assertEqual(b.wallet[b.owner],[0]*6)
 def test_creature_matures_through_real_untap(self):
  for b in self.boards():self.assertEqual(sum(s[0]=='untap_step' for s in b.steps),2 if b.csvid==12397 else 0)
 def test_no_synthetic_effects_or_resources(self):
  for b in self.boards():self.assertFalse({s[0] for s in b.steps}&{'set_life','gain_life','deal_damage','set_counter','tap','untap','destroy','spawn_token'})

 def matrices(self):
  for n,pin in m.profiles()['sources'].items():
   for v in m.variants({'csvid':pin['registry']['csvid']}):
    k,p=v.rsplit('_',1);b=m.Board(pin['registry']['csvid'],n,k,int(p),self.rows,self.oracle);b.run();yield b
 def test_zombie_exile_has_non_zombie_contrast(self):
  for b in self.matrices():
   if b.mode in ('zombie','zombie_friendly','zombie_source_lost'):self.assertEqual(b.objects['target']['name'],'Gravedigger');self.assertEqual(b.objects['target']['zone'],'exile')
 def test_probe_uses_definition_without_illegal_choice(self):
  for b in self.matrices():
   if b.mode.startswith('probe_'):self.assertEqual(sum(s[0]=='probe_activation_target' for s in b.steps),1);self.assertFalse(any(s[0]=='choose_target' for s in b.steps))
 def test_tax_uses_exact_extra_two_only_for_nonmana(self):
  for b in self.matrices():
   if b.mode=='tax':self.assertEqual(b.fee()[0],m.cost_from_oracle({'mana_cost':m.IDS[b.csvid][1]})[0]+2)
   if b.mode=='mana_tax':self.assertEqual(b.wallet[b.owner],[1,0,0,0,0,0])
 def test_tapped_denial_comes_from_real_carrier_activation(self):
  for b in self.matrices():
   if b.mode=='tapped_denied':self.assertTrue(any(s[0]=='activate' and s[1]=='carrier' and s[5]==1 for s in b.steps));self.assertTrue(any(s[0]=='activate' and s[1]=='source' and s[5]==0 for s in b.steps))
 def test_repeated_activation_has_real_full_turn_cycle(self):
  for b in self.matrices():
   if b.mode=='repeat':self.assertEqual(sum(s[0]=='activate' and s[1]=='source' for s in b.steps),2);self.assertGreaterEqual(sum(s[0]=='untap_step' for s in b.steps),2)
 def test_pending_responses_are_paid_instants_on_actual_stack(self):
  for b in self.matrices():
   if b.mode in ('source_bounced_pending','target_bounced_pending','ability_countered','zombie_target_lost','zombie_source_lost'):
    a=next(i for i,s in enumerate(b.steps) if s[0]=='activate');r=next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='answer');self.assertLess(a,r);self.assertFalse(any(s[0]=='cast_response' for s in b.steps))
