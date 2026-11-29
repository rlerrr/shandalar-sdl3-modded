from pathlib import Path
from copy import deepcopy
import sys,json,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import scaled_count_and_attachment_creature_rules_recipes as m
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





 def test_independent_fixed_axes_and_coefficients(self):
  a={9327:(12,12),11117:(4,7),18525:(3,4),7095:(6,6),15890:(4,3),11267:(4,1),6712:(5,4),14925:(7,9)};z={9327:(8,8),11117:(4,6),18525:(2,4),7095:(5,6),15890:(3,3),11267:(1,1),6712:(2,2),14925:(5,7)}
  for b in self.boards():self.assertEqual(b.stats(),(a if b.mode=='condition' else z)[b.csvid])
 def test_bone_saw_is_really_cast_and_equipped_for_one(self):
  for b in self.boards():
   if b.csvid in (11267,6712):self.assertTrue(any(s[0]=='cast' and s[1]=='equipment' for s in b.steps));self.assertTrue(any(s[0]=='activate' and s[1]=='equipment' for s in b.steps));self.assertEqual(b.attachments['equipment'],'source')
 def test_graceblade_foreign_pacifism_blocks_attack_until_actual_removal(self):
  for b in self.boards():
   if b.csvid==14925:self.assertEqual(b.life[b.foe],20 if b.mode=='condition' else 15);self.assertEqual(b.objects['foreign_aura']['player'],b.foe);self.assertTrue(any(s[0]=='attack' and s[1]=='source' and s[5]==int(b.mode!='condition') for s in b.steps))
 def test_trample_and_flying_are_proven_by_real_combat(self):
  for b in self.boards():
   if b.csvid in (9327,11267):self.assertEqual(b.objects['blocker']['zone'],'graveyard');self.assertEqual(b.life[b.foe],20-b.stats()[0])
   if b.csvid==18525:self.assertTrue(any(s[0]=='block' and s[1]=='ground' and s[5]==0 for s in b.steps))

 def matrix_boards(self):
  for n,pin in m.profiles()['sources'].items():
   for k in m.MATRIX_MODES[pin['registry']['csvid']]:
    for p in (0,1):b=m.Board(pin['registry']['csvid'],n,k,p,self.rows,self.oracle);b.run();yield b
 def test_no_synthetic_rules_state(self):
  for b in self.matrix_boards():self.assertFalse({s[0] for s in b.steps}&{'set_power','set_toughness','set_type','set_color','set_counter','set_tapped','set_life','gain_life','lose_life','deal_damage','destroy','attach','set_special_flags'})
 def test_zero_counts_preserve_all_printed_fixed_axes(self):
  for b in self.matrix_boards():
   if b.mode=='zero':self.assertEqual(b.stats(),{9327:(4,4),11117:(4,4),18525:(0,4),7095:(3,6),15890:(2,3),11267:(1,1),6712:(2,2),14925:(2,3)}[b.csvid])
 def test_coefficient_four_excludes_source_but_counts_other_giant_source(self):
  for b in self.matrix_boards():
   if b.csvid==9327 and b.mode=='multiple_sources':self.assertEqual(b.stats(),(16,16));self.assertEqual(b.stats('source2'),(16,16))
 def test_second_unattached_source_keeps_its_own_printed_stats(self):
  for b in self.matrix_boards():
   if b.csvid in m.ATTACHED and b.mode=='multiple_sources':self.assertEqual(b.stats('source2'),{11267:(1,1),6712:(2,2),14925:(2,3)}[b.csvid]);self.assertNotEqual(b.stats(),b.stats('source2'))
 def test_equipment_really_moves_away_and_back_with_paid_equip(self):
  for b in self.matrix_boards():
   if b.mode=='equip_move':self.assertEqual(sum(s[0]=='activate' and s[1]=='equipment' for s in b.steps),3);self.assertEqual(b.attachments['equipment'],'source')
 def test_foreign_equipment_attachment_ignores_controller(self):
  for b in self.matrix_boards():
   if b.mode=='foreign_attach' and b.csvid in (11267,6712):self.assertEqual(b.objects['foreign_equipment']['player'],b.foe);self.assertEqual(b.attachments['foreign_equipment'],'source');self.assertEqual(b.stats(),(7,1) if b.csvid==11267 else (8,6))
 def test_pending_attachment_change_and_growth_both_expire_correctly(self):
  for b in self.matrix_boards():
   if b.mode=='pending_attach':self.assertEqual(b.pump_bonus,0);self.assertEqual(b.objects['pending_pump']['zone'],'graveyard');self.assertTrue(any(s[0]=='resolve_response' for s in b.steps))
 def test_humility_keeps_external_equipment_and_aura_modifiers(self):
  for b in self.matrix_boards():
   if b.mode=='humility':self.assertEqual(b.stats(),(2,1) if b.csvid in (11267,6712) else (2,3) if b.csvid==14925 else (1,1))
 def test_aura_transfer_has_two_real_activations_and_restores_primary(self):
  for b in self.matrix_boards():
   if b.mode=='aura_move':self.assertEqual(sum(s[0]=='activate' and s[1]=='guildmage' for s in b.steps),2);self.assertEqual(b.attachments['own_aura'],'source');self.assertEqual(b.stats(),(7,9))
 def test_source_bounce_drops_auras_but_keeps_equipment_unattached(self):
  for b in self.matrix_boards():
   if b.mode=='source_bounced' and b.csvid in m.ATTACHED:
    self.assertEqual(b.objects['source']['zone'],'hand');self.assertFalse(any(t=='source' for t in b.attachments.values()))
    if b.csvid==14925:self.assertEqual(b.objects['own_aura']['zone'],'graveyard');self.assertEqual(b.objects['foreign_aura']['zone'],'graveyard')
    else:self.assertEqual(b.objects['equipment']['zone'],'battlefield')
 def test_other_creature_aura_is_ignored_for_attached_count(self):
  for b in self.matrix_boards():
   if b.mode=='aura_on_other':self.assertEqual(b.attachments['own_aura'],'partner');self.assertEqual(b.stats(),(4,5))
 def test_basic_supertype_is_independent_from_island_type(self):
  for b in self.matrix_boards():
   if b.mode=='nonbasic_type_change':self.assertEqual(b.objects['nonbasic_island']['name'],'Tropical Island');self.assertEqual(b.stats(),(3,4));self.assertTrue(any(s[0]=='assert_card' and s[1]=='source' and s[3]=='power' and s[5]==3 for s in b.steps))
 def test_equipment_copy_counts_unattached_token_after_real_damage(self):
  for b in self.matrix_boards():
   if b.mode=='equipment_copy':self.assertEqual(b.stats(),(8,3));self.assertEqual(b.life[b.foe],13);self.assertNotIn('axe_copy',b.attachments);self.assertTrue(any(s[0]=='combat_damage' for s in b.steps))
 def test_actual_myr_sire_death_replaces_one_artifact_with_one_token(self):
  for b in self.matrix_boards():
   if b.mode=='artifact_token':self.assertEqual(b.objects['sire']['zone'],'graveyard');self.assertEqual(b.stats(),(7,6));self.assertEqual(b.objects['created_myr']['zone'],'battlefield')
