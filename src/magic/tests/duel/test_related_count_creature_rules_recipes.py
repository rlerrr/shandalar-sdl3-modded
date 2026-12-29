from pathlib import Path
from copy import deepcopy
import sys,json,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import related_count_creature_rules_recipes as m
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



 def test_independent_scope_and_printed_stats(self):
  initial={1631:(4,4),7107:(5,5),12630:(4,4),5713:(5,5),2172:(2,5),3931:(2,2),323:(1,2),12061:(6,6)}
  for b in self.boards():
   a,t=initial[b.csvid]
   if b.mode=='count_changed':a-=int(b.csvid not in (2172,3931,323));t-=1
   self.assertEqual(b.stats(),(a,t));self.assertEqual(b.life[b.foe],20-a)
 def test_named_duplicate_source_binding_is_ordinal(self):
  for b in self.boards():
   if b.csvid in (7107,12630,5713):self.assertTrue(any(s[0]=='bind_permanent_copy' and s[1]=='source' and s[7]==2 for s in b.steps))
 def test_full_physical_battlefield_counts_are_observed(self):
  for b in self.boards():self.assertTrue(any(s[0]=='assert_zone' and s[2]=='' for s in b.steps))
 def test_real_changed_members_are_bounced_to_hand(self):
  for b in self.boards():
   if b.mode=='count_changed':self.assertEqual(b.objects['own0']['zone'],'hand');self.assertEqual(b.objects['change']['zone'],'graveyard')

 def matrix_boards(self):
  for n,pin in m.profiles()['sources'].items():
   for k in m.MATRIX_MODES[pin['registry']['csvid']]:
    for p in (0,1):b=m.Board(pin['registry']['csvid'],n,k,p,self.rows,self.oracle);b.run();yield b
 def test_no_synthetic_rules_state(self):
  for b in self.matrix_boards():self.assertFalse({s[0] for s in b.steps}&{'set_power','set_toughness','set_type','set_color','set_counter','set_tapped','set_life','gain_life','lose_life','deal_damage','destroy','attach','set_special_flags'})
 def test_zero_boundaries_preserve_printed_power_and_fixed_terms(self):
  for b in self.matrix_boards():
   if b.mode=='zero':self.assertEqual(b.stats(),{1631:(2,2),7107:(2,2),12630:(2,2),5713:(2,2),2172:(2,2),3931:(2,0),323:(1,0),12061:(3,3)}[b.csvid])
 def test_zero_forests_means_death_without_missing_bind(self):
  for b in self.matrix_boards():
   if b.csvid in (323,3931) and b.mode=='zero':self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertFalse(any(s[0].startswith('bind_permanent') and s[1]=='source' for s in b.steps))
 def test_soldier_warrior_union_changeling_counts_once(self):
  for b in self.matrix_boards():
   if b.csvid==1631 and b.mode=='changeling_live':self.assertEqual(b.stats(),(5,5))
 def test_noncreature_kindred_soldier_or_warrior_is_counted(self):
  for b in self.matrix_boards():
   if b.mode in ('kindred_soldier','kindred_warrior'):self.assertEqual(b.stats(),(5,5));self.assertNotIn('Creature',b.type_line('kindred'))
 def test_named_sources_do_not_require_original_creature_subtype(self):
  for b in self.matrix_boards():
   if b.mode=='lignify_other' and b.csvid in (7107,12630):self.assertEqual(b.stats(),(5,5) if b.csvid==7107 else (4,4));self.assertEqual(b.type_overrides['own0'],{'Treefolk'})
 def test_other_rat_or_wolf_name_is_ignored(self):
  for b in self.matrix_boards():
   if b.mode=='same_type_other_name' and b.csvid in (7107,12630):self.assertFalse(b.qualifies('different'))
 def test_real_copy_spells_restore_names_after_cleanup(self):
  for b in self.matrix_boards():
   if b.mode=='mirrorweave':self.assertEqual(b.name_overrides,{});self.assertEqual(b.objects['weave']['zone'],'graveyard');self.assertTrue(any(s[0]=='cleanup' for s in b.steps))
 def test_created_copy_token_ceases_and_does_not_become_grave_card(self):
  for b in self.matrix_boards():
   if b.mode=='copy_token_dies':self.assertEqual(b.objects['created_copy']['zone'],'ceased');self.assertTrue(any(s[0]=='cast' and s[1]=='copier' for s in b.steps))
 def test_foreign_and_own_created_tokens_change_different_scopes(self):
  for b in self.matrix_boards():
   if b.mode=='tokens':self.assertEqual(b.stats(),{1631:(6,6),5713:(6,6),2172:(2,8),12061:(8,8)}[b.csvid])
 def test_constable_lace_changes_source_count_but_not_printed_power(self):
  for b in self.matrix_boards():
   if b.mode=='recolor_zero':self.assertEqual(b.stats(),(2,1));self.assertEqual(b.color_overrides['source'],{'U'})
 def test_nonbasic_forest_is_not_just_green_or_basic_land(self):
  for b in self.matrix_boards():
   if b.mode=='nonbasic_forest':self.assertEqual(b.objects['own0']['name'],'Taiga');self.assertTrue(b.qualifies('own0'));self.assertEqual(b.stats()[1],2)
 def test_pending_shields_keeps_cast_mob_reference(self):
  cases=[b for b in self.matrix_boards() if b.csvid==5713 and b.mode=='pending_add']
  self.assertEqual(len(cases),2)
  for b in cases:
   self.assertFalse(any(s[0] in ('bind_permanent','bind_permanent_copy') and s[1]=='source' for s in b.steps))
   self.assertTrue(any(s[0]=='require_card' and s[1]=='source' and s[3]=='in_play' and s[5]==1 for s in b.steps))
 def test_real_land_activation_adds_pending_forest(self):
  for b in self.matrix_boards():
   if b.mode=='pending_add' and b.csvid in (323,3931):self.assertEqual(b.stats()[1],3);self.assertEqual(b.tapped['scout'],1);self.assertTrue(any(s[0]=='activate_response' for s in b.steps))
 def test_forest_type_restores_after_paid_aura_removal(self):
  for b in self.matrix_boards():
   if b.mode=='forest_type_removed':self.assertEqual(b.land_overrides,{});self.assertEqual(b.stats()[1],2);self.assertEqual(b.objects['type_aura']['zone'],'graveyard')

 def test_lignify_for_forest_sources_uses_legal_creature_not_land(self):
  for b in self.matrix_boards():
   if b.csvid in (323,3931) and b.mode=='lignify_other':self.assertIn('green_creature',b.type_overrides);self.assertTrue(b.creature('green_creature'));self.assertEqual(b.stats()[1],2)
 def test_shields_response_and_after_entry_both_restore_at_cleanup(self):
  for b in self.matrix_boards():
   if b.csvid in (1631,5713) and b.mode in ('pending_add','shields_after'):self.assertEqual(b.type_overrides,{});self.assertEqual(b.shields_toughness,0);self.assertEqual(b.stats(),(4,4) if b.csvid==1631 else (5,5))
 def test_shields_after_entry_includes_source_and_plus_one_toughness(self):
  for b in self.matrix_boards():
   if b.mode=='shields_after':self.assertTrue(any(s[0]=='assert_card' and s[1]=='source' and s[3]=='toughness' and s[5]==7 for s in b.steps));self.assertTrue(any(s[0]=='assert_card' and s[1]=='source' and s[3]=='power' and s[5]==6 for s in b.steps))
