
from pathlib import Path
from copy import deepcopy
import sys,json,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import threshold_kind_creature_conditions_recipes as m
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

 def test_independent_positive_stats(self):
  for b in self.boards():self.assertEqual(b.stats(),{9191:(3,2),6440:(4,4),2161:(3,2),13362:(8,8),19083:(15,15),14893:(4,4)}[b.csvid])
 def test_thresholds_are_actual_lands(self):
  for b in self.boards():
   if b.csvid in m.LIMITS:self.assertEqual(sum(o['zone']=='battlefield' and 'Land' in b.oracle[o['name']]['type_line'] for o in b.objects.values()),m.LIMITS[b.csvid])
 def test_no_fake_type_keyword_or_history(self):
  for b in self.boards():self.assertFalse({s[0] for s in b.steps}&{'set_power','set_toughness','set_type','set_color','set_counter','set_life','deal_damage','destroy','attach','set_special_flags'})
 def test_real_keyword_combat(self):
  for n,pin in m.profiles()['sources'].items():
   for seat in (0,1):
    b=m.Board(pin['registry']['csvid'],n,'keyword_transport',seat,self.rows,self.oracle);b.run();self.assertTrue(any(s[0]=='combat_damage' for s in b.steps));self.assertEqual(b.objects['blocker']['zone'],'graveyard');self.assertEqual(b.objects['source']['zone'],'battlefield')
 def test_printed_mammoth_and_idol_bases_are_preserved(self):
  self.assertEqual((self.oracle['Woolly Mammoths']['power'],self.oracle['Woolly Mammoths']['toughness']),('3','2'));self.assertEqual((self.oracle['Dragonloft Idol']['power'],self.oracle['Dragonloft Idol']['toughness']),('3','3'))

 def matrix_boards(self):
  for n,pin in m.profiles()['sources'].items():
   for k in m.FULL_MODES[pin['registry']['csvid']]:
    for seat in (0,1):
     b=m.Board(pin['registry']['csvid'],n,k,seat,self.rows,self.oracle);b.run();yield b
 def test_no_synthetic_state_in_matrix(self):
  for b in self.matrix_boards():self.assertFalse({s[0] for s in b.steps}&{'set_power','set_toughness','set_type','set_color','set_counter','set_life','deal_damage','destroy','attach','set_special_flags'})
 def test_foreign_snow_creature_and_below_do_not_qualify(self):
  for b in self.matrix_boards():
   if b.mode in ('foreign','wrong_kind','count_below','count_foreign','non_snow_land'):self.assertFalse(b.condition())
 def test_real_eighth_and_tenth_land_crosses_threshold(self):
  for b in self.matrix_boards():
   if b.csvid in m.LIMITS and b.mode=='enabler_added':self.assertTrue(b.condition());self.assertEqual(sum('Land' in b.oracle[o['name']]['type_line'] and o['zone']=='battlefield' and o['player']==b.owner for o in b.objects.values()),m.LIMITS[b.csvid]);self.assertTrue(any(s[0]=='play_land' for s in b.steps))
 def test_printed_trample_survives_false_stat_condition(self):
  for b in self.matrix_boards():
   if b.csvid==19083 and b.mode in ('keyword_absent','keyword_removed'):self.assertFalse(b.condition());self.assertEqual(b.life[b.foe],15)
 def test_conditional_trample_absence_gives_no_player_damage(self):
  for b in self.matrix_boards():
   if b.csvid in (2161,6440,13362,14893) and b.mode in ('keyword_absent','keyword_removed'):self.assertFalse(b.condition());self.assertEqual(b.life[b.foe],20)
 def test_humility_is_real_paid_spell(self):
  for b in self.matrix_boards():
   if b.mode=='humility':self.assertTrue(any(s[0]=='cast' and s[1]=='blank' for s in b.steps));self.assertEqual(b.stats(),(1,1))
 def test_layers_expire_only_temporary_bonus(self):
  for b in self.matrix_boards():
   if b.mode in ('counter_layer','pump_expiry'):self.assertEqual(b.counter_bonus,int(b.mode=='counter_layer'));self.assertEqual(b.pump_bonus,0)
 def test_actual_owner_preserved(self):
  for b in self.matrix_boards():
   for r,o in b.objects.items():
    if o['zone'] not in ('battlefield','stack'):self.assertEqual(o['player'],b.owners[r])
