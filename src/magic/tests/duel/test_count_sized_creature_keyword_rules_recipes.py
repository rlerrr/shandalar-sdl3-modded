from pathlib import Path
from copy import deepcopy
import sys,json,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import count_sized_creature_keyword_rules_recipes as m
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
 def test_independent_counts_and_printed_toughness(self):
  for b in self.boards():
   c=b.csvid;k=b.mode;v=3 if c in (9580,4393,15256) else 2
   if k=='count_changed':v+=1 if c in (3413,11685,16902) else -1
   self.assertEqual(b.stats(),(v,4 if c in (15256,16902) else v))
 def test_actual_count_changes_are_paid(self):
  for b in self.boards():
   if b.mode=='count_changed':self.assertTrue(any(s[0]=='cast' and s[1]=='change' for s in b.steps))
 def test_no_synthetic_life_or_rules(self):
  for b in self.boards():self.assertFalse({s[0] for s in b.steps}&{'set_power','set_toughness','set_type','set_color','set_counter','set_life','gain_life','lose_life','deal_damage','destroy','attach','set_special_flags'})
 def test_real_combat_follows_count(self):
  for b in self.boards():self.assertEqual(b.life[b.foe],20-b.stats()[0]);self.assertTrue(any(s[0]=='attack' and s[1]=='source' for s in b.steps))
 def test_true_owner_zones(self):
  for b in self.boards():
   for r,o in b.objects.items():
    if o['zone'] not in ('battlefield','stack'):self.assertEqual(o['player'],b.owners[r])

 def test_printed_flying_rejects_ground_blocks(self):
  for b in self.boards():
   if b.csvid in m.FLYING:self.assertTrue(any(s[0]=='block' and s[1]=='ground' and s[5]==0 for s in b.steps))
 def test_vigilance_attacks_without_tapping(self):
  for b in self.boards():
   if b.csvid==9580:self.assertEqual(b.tapped['source'],0)
 def test_hexproof_allows_own_targeted_pump_and_expiry(self):
  for b in self.boards():
   if b.csvid==11802 and b.mode=='count_changed':self.assertTrue(any(s[0]=='cast' and s[1]=='own_pump' for s in b.steps));self.assertTrue(any(s[0]=='assert_card' and s[1]=='source' and s[3]=='power' and s[5]==4 for s in b.steps));self.assertEqual(b.stats(),(1,1))

 def test_protected_probe_is_followed_by_real_legal_activation(self):
  for seat in (0,1):
   b=m.Board(11802,'Dungrove Elder','hexproof_opposing_target',seat,self.rows,self.oracle);b.run();self.assertEqual(b.life[seat],19);self.assertTrue(any(s[0]=='probe_activation_target' and s[5]==0 for s in b.steps));self.assertTrue(any(s[0]=='activate' and s[1]=='pyro' and s[5]==1 for s in b.steps));self.assertEqual(b.tapped['pyro'],1)
 def test_donation_changes_controller_then_brand_preserves_owner(self):
  for seat in (0,1):
   b=m.Board(11802,'Dungrove Elder','donate_return',seat,self.rows,self.oracle);b.run();self.assertEqual(b.objects['source']['player'],seat);self.assertEqual(b.owners['source'],seat);self.assertEqual(b.life[1-seat],19);self.assertEqual(b.stats(),(2,2));self.assertTrue(any(s[0]=='assert_card' and s[1]=='source' and s[3]=='power' and s[5]==6 for s in b.steps));self.assertTrue(any(s[0]=='cast' and s[1]=='brand' for s in b.steps))


 def matrix_boards(self):
  for n,pin in m.profiles()['sources'].items():
   for k in m.MATRIX_MODES[pin['registry']['csvid']]:
    for seat in (0,1):b=m.Board(pin['registry']['csvid'],n,k,seat,self.rows,self.oracle);b.run();yield b
 def test_matrix_has_no_synthetic_state(self):
  for b in self.matrix_boards():self.assertFalse({s[0] for s in b.steps}&{'set_power','set_toughness','set_type','set_color','set_counter','set_life','gain_life','lose_life','deal_damage','destroy','attach','set_special_flags'})
 def test_zero_toughness_deaths_have_no_missing_bind(self):
  for b in self.matrix_boards():
   if b.mode=='zero' and b.csvid in (11802,13985,11685,3413):self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertFalse(any(s[0]=='bind_permanent' and s[1]=='source' for s in b.steps))
 def test_fixed_toughness_survives_zero_power(self):
  for b in self.matrix_boards():
   if b.mode=='zero' and b.csvid in (15256,16902):self.assertEqual(b.stats(),(0,4));self.assertEqual(b.objects['source']['zone'],'battlefield')
 def test_creature_and_white_source_include_themselves(self):
  for b in self.matrix_boards():
   if b.mode=='zero' and b.csvid in (4393,9580):self.assertEqual(b.stats(),(1,1));self.assertEqual(b.objects['source']['zone'],'battlefield')
 def test_crypt_exiles_its_own_sacrificed_card(self):
  for b in self.matrix_boards():
   if b.mode in ('late_remove','pending_remove') and b.csvid in (3413,16902,11685):self.assertEqual(b.objects['crypt']['zone'],'exile');self.assertTrue(any(s[0] in ('activate','activate_response') and s[1]=='crypt' for s in b.steps))
 def test_actual_reach_is_paid_for_flying_blocks(self):
  for b in self.matrix_boards():
   if b.mode=='combat_blocked' and b.csvid in m.FLYING:self.assertTrue(any(s[0]=='activate' and s[1]=='wall' for s in b.steps));self.assertTrue(any(s[0]=='block' and s[1]=='wall' and s[5]==1 for s in b.steps))
 def test_vigilance_lost_and_restored(self):
  for b in self.matrix_boards():
   if b.csvid==9580 and b.mode in ('keyword_lost','keyword_restored'):self.assertEqual(b.tapped['source'],int(b.mode=='keyword_lost'));self.assertEqual(b.life[b.foe],19 if b.mode=='keyword_lost' else 17)
 def test_real_laces_change_white_count(self):
  for b in self.matrix_boards():
   if b.mode in ('white_source_recolored','white_other_recolored'):self.assertEqual(b.stats(),(2,2) if b.mode=='white_source_recolored' else (4,4));self.assertTrue(any(s[0]=='cast' and s[1]=='lace' for s in b.steps))
 def test_short_cost_fixtures_exclude_alternative_mana(self):
  for b in self.matrix_boards():
   if b.mode.startswith('short_'):
    for r,o in b.objects.items():
     if o['player']==b.owner and o['zone']=='battlefield' and 'Land' in b.oracle[o['name']]['type_line']:self.assertEqual(b.tapped[r],1)
