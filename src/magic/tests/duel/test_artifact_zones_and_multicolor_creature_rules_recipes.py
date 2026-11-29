from pathlib import Path
from copy import deepcopy
import sys,json,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import artifact_zones_and_multicolor_creature_rules_recipes as m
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






 def test_independent_source_stats_and_fixed_toughness(self):
  for b in self.boards():
   if b.csvid!=10299:self.assertEqual(b.stats(),{6745:(4-int(b.mode=='count_changed'),1),6748:(3-int(b.mode=='count_changed'),1),10196:(4+int(b.mode=='count_changed'),1)}[b.csvid])
   elif b.objects['source']['zone']=='battlefield':self.assertEqual(b.stats(),(2,2))
 def test_other_multicolor_source_excluded_and_colors_count_once(self):
  for b in self.boards():
   if b.csvid==10299:self.assertEqual(b.stats('three'),(8,7) if b.mode=='condition' else (5,4));self.assertEqual(b.stats('two'),(4,5) if b.mode=='condition' else (2,3));self.assertEqual(b.stats('mono'),(2,2));self.assertEqual(b.stats('foreign_three'),(5,4))
 def test_count_change_is_real_spell_and_physical_zone(self):
  for b in self.boards():
   if b.mode=='count_changed':self.assertTrue(any(s[0]=='cast' and s[1]=='change' for s in b.steps));self.assertEqual(b.objects['change']['zone'],'graveyard');self.assertEqual(b.objects['source' if b.csvid==10299 else 'own0']['zone'],'hand' if b.csvid==10299 else 'graveyard')
 def test_real_damage_and_flying(self):
  for b in self.boards():
   r='three' if b.csvid==10299 else 'source';self.assertEqual(b.life[b.foe],20-b.stats(r)[0]);self.assertTrue(any(s[0]=='combat_damage' for s in b.steps))
   if b.csvid==6748:self.assertTrue(any(s[0]=='block' and s[1]=='ground' and s[5]==0 for s in b.steps))

 def matrix_boards(self):
  for n,pin in m.profiles()['sources'].items():
   for k in m.MATRIX_MODES[pin['registry']['csvid']]:
    for p in (0,1):b=m.Board(pin['registry']['csvid'],n,k,p,self.rows,self.oracle);b.run();yield b
 def test_no_synthetic_rules_state(self):
  for b in self.matrix_boards():self.assertFalse({s[0] for s in b.steps}&{'set_power','set_toughness','set_type','set_color','set_counter','set_tapped','set_life','gain_life','lose_life','deal_damage','destroy','attach','set_special_flags'})
 def test_zero_and_fixed_axes_are_independent(self):
  for b in self.matrix_boards():
   if b.mode=='zero':self.assertEqual(b.stats(),{6745:(1,1),6748:(0,1),10196:(1,1),10299:(2,2)}[b.csvid])
 def test_shrieker_shared_handler_keeps_zero_base_and_flying_combat(self):
  for b in self.matrix_boards():
   if b.csvid==6748 and b.mode=='flying_attack':self.assertEqual(b.stats(),(3,1));self.assertEqual(b.life[b.foe],17);self.assertTrue(any(s[0]=='block' and s[1]=='wall' and s[5]==0 for s in b.steps))
 def test_token_counts_on_battlefield_but_never_as_grave_card(self):
  for b in self.matrix_boards():
   if b.mode in ('artifact_token','token_dies'):
    self.assertEqual(b.stats(),({6745:(5,1),6748:(4,1),10196:(5,1)} if b.mode=='artifact_token' else {6745:(4,1),6748:(3,1),10196:(5,1)})[b.csvid])
 def test_artifact_creature_and_land_count_once(self):
  for b in self.matrix_boards():
   if b.mode in ('artifact_land','artifact_creature'):self.assertEqual(b.stats(),(5,1) if b.csvid==6745 else (4,1))
 def test_animated_artifact_land_moves_from_battlefield_to_grave(self):
  for b in self.matrix_boards():
   if b.mode=='animated_land_dies':self.assertEqual(b.objects['artifact_land']['zone'],'graveyard');self.assertEqual(b.stats(),{6745:(4,1),6748:(3,1),10196:(5,1)}[b.csvid]);self.assertFalse(b.animated_lands)
 def test_two_actual_artifact_discards_both_count(self):
  for b in self.matrix_boards():
   if b.mode=='discard':self.assertEqual(b.stats(),(6,1));self.assertEqual([b.objects[r]['zone'] for r in ('discard0','discard1')],['graveyard','graveyard'])
 def test_grave_exile_includes_sacrificed_crypt_and_opponent_ignored(self):
  for b in self.matrix_boards():
   if b.mode=='grave_exile':self.assertEqual(b.stats(),(1,1));self.assertEqual(b.objects['crypt']['zone'],'exile')
   if b.mode=='foreign_grave_exile':self.assertEqual(b.stats(),(4,1))
 def test_reanimate_removes_artifact_creature_from_grave_and_pays_life(self):
  for b in self.matrix_boards():
   if b.mode=='reanimate':self.assertEqual(b.stats(),(3,1));self.assertEqual(b.life[b.owner],17);self.assertEqual(b.objects['grave2']['zone'],'battlefield')
 def test_source_and_other_sources_have_distinct_own_static_bonuses(self):
  for b in self.matrix_boards():
   if b.csvid==10299 and b.mode=='multiple_sources':self.assertEqual(b.stats(),(4,4));self.assertEqual(b.stats('source2'),(4,4));self.assertEqual(b.stats('three'),(11,10))
 def test_multicolor_coefficients_two_through_five(self):
  for b in self.matrix_boards():
   if b.csvid==10299 and b.mode in ('two_colors','four_colors','five_colors','mono','colorless'):self.assertEqual(b.stats('three'),{'two_colors':(4,5),'four_colors':(7,7),'five_colors':(13,13),'mono':(2,2),'colorless':(0,1)}[b.mode]);self.assertEqual(b.stats(),(2,2))
 def test_color_addition_changes_existing_unique_color_count(self):
  for b in self.matrix_boards():
   if b.mode=='color_added':self.assertEqual(b.stats('three'),(9,8));self.assertEqual(b.stats('two'),(5,6));self.assertEqual(b.stats('mono'),(4,4));self.assertEqual(b.stats(),(2,2));self.assertEqual(b.stats('foreign_three'),(5,4))
 def test_color_replacement_and_expiry_restore_multicolor_bonus(self):
  for b in self.matrix_boards():
   if b.mode=='recolor_other':self.assertEqual(b.stats('three'),(5,4))
   if b.mode=='recolor_expiry':self.assertEqual(b.stats('three'),(8,7));self.assertFalse(b.color_overrides)
 def test_lignify_keeps_colors_and_other_lord_bonus(self):
  for b in self.matrix_boards():
   if b.mode=='ally_lignify':self.assertEqual(b.stats('three'),(3,7));self.assertEqual(b.objects['ally_blank']['zone'],'battlefield')
 def test_pending_changes_use_actual_committed_responses(self):
  for b in self.matrix_boards():
   if b.mode in ('pending_add','pending_remove'):self.assertTrue(any(s[0] in ('cast_response','activate_response') for s in b.steps));self.assertTrue(any(s[0]=='resolve_response' for s in b.steps))
