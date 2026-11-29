from pathlib import Path
from copy import deepcopy
import sys,json,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import equipment_support_creature_rules_recipes as m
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






 def test_independent_primary_and_team_sizes(self):
  a={10497:((3,2),(2,3)),6616:((3,2),(3,2)),7104:((6,6),(4,4)),11424:((1,3),(3,2))};z={10497:((2,2),(0,1)),6616:((1,1),(2,1)),7104:((3,4),(2,2)),11424:((2,3),(2,2))}
  for b in self.boards():self.assertEqual((b.stats(),b.stats('ally')),(a if b.mode=='condition' else z)[b.csvid])
 def test_true_cost_zero_or_one_and_actual_two_target_tap(self):
  for b in self.boards():
   if b.csvid==11424:self.assertEqual(b.tapped['source'],1);self.assertTrue(any(s[0]=='activate' and s[1]=='source' for s in b.steps))
   else:self.assertTrue(any(s[0]=='activate' and s[1]=='equipment' for s in b.steps))
 def test_raksha_actual_double_strike_and_vigilance(self):
  for b in self.boards():
   if b.csvid==7104:self.assertEqual(b.tapped['source'],0);self.assertEqual(b.life[b.foe],8 if b.mode=='condition' else 17)
 def test_other_player_and_nonmembers_not_boosted(self):
  for b in self.boards():self.assertEqual(b.stats('foreign_ally'),tuple(int(b.oracle[b.objects['foreign_ally']['name']][p]) for p in ('power','toughness')));self.assertEqual(b.stats('nonmember'),(2,2))

 def matrix_boards(self):
  for n,pin in m.profiles()['sources'].items():
   for k in m.MATRIX_MODES[pin['registry']['csvid']]:
    for p in (0,1):b=m.Board(pin['registry']['csvid'],n,k,p,self.rows,self.oracle);b.run();yield b
 def test_no_synthetic_rules_state(self):
  for b in self.matrix_boards():self.assertFalse({s[0] for s in b.steps}&{'set_power','set_toughness','set_type','set_color','set_counter','set_tapped','set_life','gain_life','lose_life','deal_damage','destroy','attach','set_special_flags'})
 def test_zero_equipment_restores_printed_base_and_no_team_bonus(self):
  for b in self.matrix_boards():
   if b.mode=='zero':self.assertEqual(b.stats(),{10497:(2,2),6616:(1,1),7104:(3,4)}[b.csvid]);self.assertEqual(b.eq_count(),0)
 def test_many_equipment_scales_master_but_boolean_lords_only_once(self):
  for b in self.matrix_boards():
   if b.mode=='many':self.assertEqual(b.eq_count(),3);self.assertEqual(b.stats('ally'),{10497:(6,7),6616:(3,2),7104:(4,4)}[b.csvid])
 def test_humility_preserves_only_external_bone_saw_modifier(self):
  for b in self.matrix_boards():
   if b.mode=='humility':self.assertEqual(b.stats(),(2,1));self.assertEqual(b.stats('ally'),(1,1))
 def test_soldier_knight_union_counts_changeling_once(self):
  for b in self.matrix_boards():
   if b.csvid==6616 and b.mode=='changeling':self.assertEqual(b.stats('changeling'),(2,2))
 def test_equip_zero_floor_and_equip_two_reduction_use_actual_activation(self):
  for b in self.matrix_boards():
   if b.mode in ('equip_two_fee','equip_zero_floor'):self.assertEqual(b.wallet[b.owner],[0]*6);self.assertEqual(b.attachments['priced'],'source');self.assertTrue(any(s[0]=='activate' and s[1]=='priced' and s[5]==1 for s in b.steps))
 def test_humility_cost_loss_and_restoration_uses_three_actual_equips(self):
  for b in self.matrix_boards():
   if b.mode=='humility_fee_restore':self.assertEqual(b.stats(),(6,2));self.assertEqual(sum(s[0]=='activate' for s in b.steps),3);self.assertEqual(b.stats('ally'),(3,2))
 def test_raksha_after_humility_restores_double_strike_vigilance(self):
  for b in self.matrix_boards():
   if b.csvid==7104 and b.mode=='keyword_restored':self.assertEqual(b.stats(),(6,6));self.assertEqual(b.life[b.foe],8);self.assertEqual(b.tapped['source'],0)
 def test_real_brass_tap_untap_repeat_transfers_modifier_to_self(self):
  for b in self.matrix_boards():
   if b.mode=='repeat_untap':self.assertEqual(b.tapped['source'],1);self.assertEqual(b.attachments['equipment'],'source');self.assertEqual(b.stats(),(2,3));self.assertEqual(b.stats('ally'),(2,2))
 def test_brass_pending_source_death_does_not_cancel_independent_ability(self):
  for b in self.matrix_boards():
   if b.mode=='source_lost':self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.attachments['equipment'],'ally');self.assertEqual(b.stats('ally'),(3,2))
 def test_brass_pending_target_loss_keeps_unattached_equipment(self):
  for b in self.matrix_boards():
   if b.mode=='recipient_lost':self.assertEqual(b.objects['ally']['zone'],'hand');self.assertEqual(b.objects['equipment']['zone'],'battlefield');self.assertNotIn('equipment',b.attachments)
 def test_two_equipped_masters_exclude_self_but_boost_each_other(self):
  for b in self.matrix_boards():
   if b.mode=='two_equipped_sources':self.assertEqual(b.stats(),(5,4));self.assertEqual(b.stats('source2'),(5,4));self.assertEqual(b.stats('ally'),(4,5))
