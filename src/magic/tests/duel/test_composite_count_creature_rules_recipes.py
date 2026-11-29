from pathlib import Path
from copy import deepcopy
import sys,json,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import composite_count_creature_rules_recipes as m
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


 def test_independent_composite_sizes_after_attack(self):
  for b in self.boards():self.assertEqual(b.stats(),{3006:(6,6),3479:(4,1),6274:(6,6),9106:(4,4)}[b.csvid] if b.mode=='condition' else {3006:(4,4),3479:(3,1),6274:(5,5),9106:(3,3)}[b.csvid])
 def test_no_synthetic_rules_or_taps(self):
  for b in self.boards():self.assertFalse({s[0] for s in b.steps}&{'set_power','set_toughness','set_type','set_color','set_counter','set_tapped','set_life','gain_life','lose_life','deal_damage','destroy','attach','set_special_flags'})
 def test_maraxus_artifact_creature_counts_once(self):
  for b in self.boards():
   if b.csvid==3006:self.assertTrue(any(s[0]=='assert_card' and s[1]=='source' and s[3]=='power' and s[5]==7 for s in b.steps));self.assertEqual(b.life[b.foe],14 if b.mode=='condition' else 16)
 def test_real_mana_tap_and_prune_remove_counts(self):
  for b in self.boards():
   if b.csvid==3006 and b.mode=='count_changed':self.assertTrue(any(s[0]=='activate' and s[1]=='own0' for s in b.steps));self.assertEqual(b.tapped['own0'],1);self.assertEqual(b.objects['artifact']['zone'],'graveyard')
 def test_conditional_trample_lost_and_real_blocker_removed(self):
  for b in self.boards():
   if b.csvid==9106:self.assertEqual(b.objects['wall']['zone'],'graveyard');self.assertEqual(b.tramples(),b.mode=='condition');self.assertEqual(b.life[b.foe],16 if b.mode=='condition' else 20)
 def test_shadow_has_fixed_one_toughness_and_ground_denial(self):
  for b in self.boards():
   if b.csvid==3479:self.assertEqual(b.stats()[1],1);self.assertTrue(any(s[0]=='block' and s[1]=='ground' and s[5]==0 for s in b.steps))
 def test_bounced_zombie_is_excluded_from_battlefield_plus_graves(self):
  for b in self.boards():
   if b.csvid==6274 and b.mode=='count_changed':self.assertEqual(b.objects['own0']['zone'],'hand');self.assertEqual(b.stats(),(5,5))

 def matrix_boards(self):
  for n,pin in m.profiles()['sources'].items():
   for k in m.MATRIX_MODES[pin['registry']['csvid']]:
    for seat in (0,1):b=m.Board(pin['registry']['csvid'],n,k,seat,self.rows,self.oracle);b.run();yield b
 def test_matrix_never_invents_rules_state(self):
  for b in self.matrix_boards():self.assertFalse({s[0] for s in b.steps}&{'set_power','set_toughness','set_type','set_color','set_counter','set_tapped','set_life','gain_life','lose_life','deal_damage','destroy','attach','set_special_flags'})
 def test_fixture_reference_names_are_unique(self):
  for b in self.matrix_boards():self.assertEqual(len(b.setup),len({s[0] for s in b.setup}))
 def test_zero_others_still_counts_source(self):
  for b in self.matrix_boards():
   if b.mode=='zero':self.assertEqual(b.stats(),(1,1))
 def test_real_tap_to_zero_dies(self):
  for b in self.matrix_boards():
   if b.mode=='tap_to_zero':self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertTrue(any(s[0]=='cast' and s[1]=='twiddle' for s in b.steps))
 def test_actual_attack_can_cause_zero_toughness_death(self):
  for b in self.matrix_boards():
   if b.mode=='attack_to_zero':self.assertTrue(any(s[0]=='attack' and s[1]=='source' and s[5]==1 for s in b.steps));self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.life[b.foe],20)
 def test_forest_treefolk_overlap_preserves_land_subtype(self):
  for b in self.matrix_boards():
   if b.mode=='animated_forest_treefolk':self.assertTrue(any(s[0]=='assert_card' and s[1]=='source' and s[3]=='power' and s[5]==6 for s in b.steps));self.assertEqual(b.stats(),(4,4));self.assertEqual(b.objects['lignify']['zone'],'graveyard');self.assertTrue(b.subtype('forest0','Forest'))
 def test_kindred_treefolk_aura_itself_enables_trample(self):
  for b in self.matrix_boards():
   if b.mode=='kindred_trample':self.assertNotIn('own0',b.objects);self.assertTrue(b.tramples());self.assertEqual(b.stats(),(4,4));self.assertEqual(b.life[b.foe],16)
 def test_kindred_instant_changeling_counts_in_grave(self):
  for b in self.matrix_boards():
   if b.csvid==6274 and b.mode=='changeling_grave':self.assertEqual(b.objects['changeling']['name'],'Nameless Inversion');self.assertEqual(b.stats(),(7,7))
 def test_zombie_death_preserves_live_plus_grave_count(self):
  for b in self.matrix_boards():
   if b.mode=='death_transition':self.assertEqual(b.objects['own0']['zone'],'graveyard');self.assertEqual(b.stats(),(6,6))
 def test_dead_created_token_ceases_without_grave_card(self):
  for b in self.matrix_boards():
   if b.mode=='token_dies':self.assertEqual(sum(b.objects[r]['zone']=='ceased' for r in b.token_meta),1);self.assertEqual(b.stats(),(7,7));self.assertTrue(all(r not in {s[0] for s in b.setup} for r in b.token_meta))
 def test_response_additions_use_real_spells_or_typed_activation(self):
  for b in self.matrix_boards():
   if b.mode=='pending_add':self.assertTrue(any(s[0] in ('cast_response','activate_response') for s in b.steps));self.assertEqual(b.stats(),{3006:(8,8),3479:(5,1),6274:(7,7),9106:(6,6)}[b.csvid])
 def test_vitalize_untaps_two_physical_creatures_without_double_count(self):
  for b in self.matrix_boards():
   if b.mode=='creature_untap':self.assertEqual(b.tapped['bear0'],0);self.assertEqual(b.tapped['myr'],0);self.assertEqual(b.stats(),(7,7))

 def test_attack_to_zero_waits_for_two_real_turn_changes(self):
  for b in self.matrix_boards():
   if b.mode=='attack_to_zero':self.assertEqual(sum(s[0]=='advance_turn' for s in b.steps),2)
 def test_animated_forest_retains_forest_count_for_dungrove_observer(self):
  for b in self.matrix_boards():
   if b.mode=='animated_forest_treefolk':self.assertEqual(sum(s[0]=='assert_card' and s[1]=='own0' and s[3]=='power' and s[5]==2 for s in b.steps),2)

 def test_attack_to_zero_finishes_declaration_before_death_assertions(self):
  for b in self.matrix_boards():
   if b.mode=='attack_to_zero':self.assertTrue(any(s[0]=='finish_attackers' for s in b.steps))
