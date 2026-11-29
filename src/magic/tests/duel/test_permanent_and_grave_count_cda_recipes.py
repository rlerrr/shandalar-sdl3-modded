from pathlib import Path
from copy import deepcopy
import sys,json,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import permanent_and_grave_count_cda_recipes as m
class Guards(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'};cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards']
 def boards(self):
  for n,pin in m.profiles()['sources'].items():
   for k in ('condition','count_changed'):
    for p in (0,1):b=m.Board(pin['registry']['csvid'],n,k,p,self.rows,self.oracle);b.run();yield b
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
 def test_independent_own_counts(self):
  for b in self.boards():
   if b.mode=='condition':self.assertEqual(b.stats(),(3,3) if b.csvid in (608,7945,12558) else (2,3) if b.csvid==3603 else (2,4))
 def test_actual_count_change(self):
  for b in self.boards():
   if b.mode=='count_changed':self.assertEqual(b.stats(),(2,2) if b.csvid in (608,7945,12558) else (3,3) if b.csvid==3603 else (1,4));self.assertTrue(any(s[0]=='cast' and s[1]=='change' for s in b.steps))
 def test_no_synthetic_life_or_rules(self):
  for b in self.boards():self.assertFalse({s[0] for s in b.steps}&{'set_power','set_toughness','set_type','set_color','set_counter','set_life','gain_life','lose_life','deal_damage','destroy','attach','set_special_flags'})
 def test_real_combat_follows_count(self):
  for b in self.boards():self.assertEqual(b.life[b.foe],20-b.stats()[0]);self.assertTrue(any(s[0]=='attack' and s[1]=='source' for s in b.steps))
 def test_true_owner_zones(self):
  for b in self.boards():
   for r,o in b.objects.items():
    if o['zone'] not in ('battlefield','stack'):self.assertEqual(o['player'],b.owners[r])

 def matrix_boards(self):
  for n,pin in m.profiles()['sources'].items():
   for k in m.MATRIX_MODES[pin['registry']['csvid']]:
    for seat in (0,1):b=m.Board(pin['registry']['csvid'],n,k,seat,self.rows,self.oracle);b.run();yield b
 def test_matrix_no_synthetic_state(self):
  for b in self.matrix_boards():self.assertFalse({s[0] for s in b.steps}&{'set_power','set_toughness','set_type','set_color','set_counter','set_life','gain_life','lose_life','deal_damage','destroy','attach','set_special_flags'})
 def test_dakkon_zero_never_binds_missing_permanent(self):
  for b in self.matrix_boards():
   if b.csvid==608 and b.mode in ('zero','foreign_only'):self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertFalse(any(s[0]=='bind_permanent' and s[1]=='source' for s in b.steps))
 def test_source_counts_itself_as_sole_creature(self):
  for b in self.matrix_boards():
   if b.csvid in (7945,12558) and b.mode in ('zero','foreign_only'):self.assertEqual(b.stats(),(1,1));self.assertEqual(b.objects['source']['zone'],'battlefield')
 def test_zero_power_printed_toughness_survives(self):
  for b in self.matrix_boards():
   if b.csvid in (3597,3603,4281) and b.mode in ('zero','foreign_only'):self.assertEqual(b.stats(),(0,3 if b.csvid==3603 else 4));self.assertEqual(b.objects['source']['zone'],'battlefield')
 def test_humility_zero_land_source_survives(self):
  for b in self.matrix_boards():
   if b.mode=='humility_zero':self.assertEqual(b.stats(),(1,1));self.assertEqual(b.objects['source']['zone'],'battlefield')
 def test_multiple_sources_count_creature_selfs(self):
  for b in self.matrix_boards():
   if b.csvid in (7945,12558) and b.mode=='multiple_sources':self.assertEqual(b.stats(),(4,4));self.assertTrue(any(s[0]=='bind_permanent_copy' and s[1]=='source2' and s[7]==1 for s in b.steps))
 def test_animated_land_is_not_a_grave_creature_card(self):
  for b in self.matrix_boards():
   if b.mode=='animated_land_dies':self.assertEqual(b.objects['animland0']['zone'],'graveyard');self.assertEqual(b.stats(),(2,3));self.assertTrue(any(s[0]=='cast' and s[1]=='kill_land' for s in b.steps))
 def test_actual_animation_and_cleanup_changes_creature_count(self):
  for b in self.matrix_boards():
   if b.mode=='animated_lands':self.assertEqual(b.stats(),(3,3));self.assertTrue(any(s[0]=='assert_card' and s[1]=='source' and s[3]=='power' and s[5]==5 for s in b.steps));self.assertFalse(b.animated)
 def test_real_swamp_type_addition(self):
  for b in self.matrix_boards():
   if b.mode=='swamp_type_added':self.assertEqual(b.stats(),(2,4));self.assertTrue(any(s[0]=='cast' and s[1]=='type_aura' for s in b.steps))
 def test_mixed_land_subtype_and_card_type_counts(self):
  for b in self.matrix_boards():
   if b.mode=='nonbasic_swamp':self.assertEqual(b.stats(),(2,4))
   if b.mode in ('artifact_creature','artifact_land'):self.assertEqual(b.stats(),(3,3))

 def test_land_type_aura_changes_and_restores_source_power(self):
  for b in self.matrix_boards():
   if b.mode=='swamp_type_added':self.assertTrue(any(s[0]=='assert_card' and s[1]=='source' and s[3]=='power' and s[5]==3 for s in b.steps));self.assertEqual(b.stats(),(2,4));self.assertEqual(b.objects['nonqualifying']['name'],'Forest');self.assertEqual(b.objects['type_aura']['zone'],'graveyard')
 def test_nonbasic_swamp_fixture_has_no_entry_choice(self):
  for b in self.matrix_boards():
   if b.mode=='nonbasic_swamp':self.assertEqual(b.objects['own0']['name'],'Badlands');self.assertEqual(b.stats(),(2,4))

 def test_short_wallet_has_no_untapped_alternative_lands(self):
  for b in self.matrix_boards():
   if b.mode.startswith('short_'):
    for r,o in b.objects.items():
     if o['player']==b.owner and o['zone']=='battlefield' and 'Land' in b.oracle[o['name']]['type_line']:self.assertEqual(b.tapped[r],1)
