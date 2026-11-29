from pathlib import Path
from copy import deepcopy
import sys,json,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import color_and_tribal_count_creature_rules_recipes as m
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

 def test_independent_color_and_global_tribal_counts(self):
  for b in self.boards():
   v=3 if b.csvid in m.COLORS or b.csvid==2064 else 4
   if b.mode=='count_changed':v-=1
   self.assertEqual(b.stats(),(v,3 if b.csvid==2064 else v))
 def test_actual_count_changes_are_paid(self):
  for b in self.boards():
   if b.mode=='count_changed':self.assertTrue(any(s[0]=='cast' and s[1]=='change' for s in b.steps))
 def test_no_synthetic_life_or_rules(self):
  for b in self.boards():self.assertFalse({s[0] for s in b.steps}&{'set_power','set_toughness','set_type','set_color','set_counter','set_life','gain_life','lose_life','deal_damage','destroy','attach','set_special_flags'})
 def test_fear_and_flying_reject_ground_block(self):
  for b in self.boards():
   if b.csvid in (9504,9530):self.assertTrue(any(s[0]=='block' and s[1]=='ground' and s[5]==0 for s in b.steps))
 def test_menace_declares_two_real_blockers_without_forcing_allocation(self):
  for b in self.boards():
   if b.csvid==9564:self.assertEqual(sum(s[0]=='block' and s[5]==1 for s in b.steps),2);self.assertFalse(any(s[0]=='combat_damage' for s in b.steps));self.assertEqual(b.life[b.foe],20)
 def test_haste_attacks_without_turn_advance(self):
  for b in self.boards():
   if b.csvid==6232:self.assertFalse(any(s[0]=='advance_turn' for s in b.steps));self.assertTrue(any(s[0]=='attack' and s[1]=='source' and s[5]==1 for s in b.steps))
 def test_trample_keeps_blocked_status_after_actual_blocker_death(self):
  for b in self.boards():
   if b.csvid==6179:self.assertEqual(b.objects['wall']['zone'],'graveyard');self.assertTrue(any(s[0]=='assert_card' and s[1]=='source' and s[3]=='blocked' and s[5]==1 for s in b.steps));self.assertEqual(b.life[b.foe],20-b.stats()[0])
 def test_damage_trigger_gains_life_for_noncombat_and_combat(self):
  for b in self.boards():
   if b.csvid==6123:self.assertEqual(b.life[b.owner],24 if b.mode=='condition' else 26);self.assertTrue(b.mode!='count_changed' or any(s[0]=='cast' and s[1]=='bite' for s in b.steps))
 def test_other_rats_excludes_source_and_grave_member(self):
  for b in self.boards():
   if b.csvid==2064:self.assertEqual(b.stats(),(3,3) if b.mode=='condition' else (2,3));self.assertEqual(b.objects['grave_member']['zone'],'graveyard')
 def test_true_owner_zones(self):
  for b in self.boards():
   for r,o in b.objects.items():
    if o['zone'] not in ('battlefield','stack'):self.assertEqual(o['player'],b.owners[r])

 def matrix_boards(self):
  for n,pin in m.profiles()['sources'].items():
   for k in m.MATRIX_MODES[pin['registry']['csvid']]:
    for seat in (0,1):b=m.Board(pin['registry']['csvid'],n,k,seat,self.rows,self.oracle);b.run();yield b
 def test_matrix_never_invents_rules_state(self):
  for b in self.matrix_boards():self.assertFalse({s[0] for s in b.steps}&{'set_power','set_toughness','set_type','set_color','set_counter','set_tapped','set_life','gain_life','lose_life','deal_damage','destroy','attach','set_special_flags'})
 def test_fixture_reference_names_are_unique(self):
  for b in self.matrix_boards():self.assertEqual(len(b.setup),len({s[0] for s in b.setup}))
 def test_zero_others_self_inclusion_and_rats_exclusion(self):
  for b in self.matrix_boards():
   if b.mode=='zero':self.assertEqual(b.stats(),(0,3) if b.csvid==2064 else (1,1))
 def test_multicolor_permanent_counts_once(self):
  for b in self.matrix_boards():
   if b.mode=='multicolor':self.assertEqual(b.stats(),(3,3));self.assertGreater(len(b.oracle[b.objects['own1']['name']]['colors']),1)
 def test_changeling_live_counts_but_grave_does_not(self):
  for b in self.matrix_boards():
   if b.mode in ('changeling_live','changeling_grave'):v=(3 if b.csvid==2064 else 4)+int(b.mode=='changeling_live');self.assertEqual(b.stats(),(v,3 if b.csvid==2064 else v))
 def test_real_recolor_to_no_qualifying_permanents_causes_death(self):
  for b in self.matrix_boards():
   if b.mode=='recolor_zero':self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertTrue(any(s[0]=='cast' and s[1]=='lace' for s in b.steps))
 def test_token_expectations_come_from_creator_spell(self):
  for b in self.matrix_boards():
   if b.mode=='tokens':self.assertEqual(len(b.token_meta),2 if b.csvid in (9564,6232) else 3);self.assertTrue(all(t['power']==t['toughness']==1 for t in b.token_meta.values()));self.assertTrue(any(s[0]=='cast' and s[1]=='token_spell' for s in b.steps))
 def test_zero_damage_is_actual_hydrosurge_and_bite(self):
  for b in self.matrix_boards():
   if b.mode=='damage_zero':self.assertEqual(b.stats(),(0,5));self.assertEqual(b.life[b.owner],20);self.assertTrue(any(s[0]=='cast' and s[1]=='shrink' for s in b.steps));self.assertTrue(any(s[0]=='cast' and s[1]=='bite' for s in b.steps))
 def test_control_damage_credits_current_controller(self):
  for b in self.matrix_boards():
   if b.csvid==6123 and b.mode.startswith('control_'):self.assertEqual(b.life[b.owner],20);self.assertEqual(b.life[b.foe],24 if b.mode!='control_other_count' else 26);self.assertEqual(b.objects['source']['player'],b.owner)
 def test_short_cost_fixtures_offer_no_untapped_mana_creatures_or_lands(self):
  for b in self.matrix_boards():
   if b.mode.startswith('short_'):
    for r,o in b.objects.items():
     if o['player']==b.owner and o['zone']=='battlefield' and any(t in b.oracle[o['name']]['type_line'] for t in ('Creature','Land')):self.assertEqual(b.tapped[r],1)
 def test_battlefield_totals_include_all_real_created_tokens(self):
  for b in self.matrix_boards():self.assertTrue(any(s[0]=='assert_zone' and s[6]==m.ZONES['battlefield'] for s in b.steps))

 def test_humility_target_is_one_one_and_dies_to_one_bite_damage(self):
  for b in self.matrix_boards():
   if b.mode in ('damage_humility','damage_humility_before'):self.assertEqual(b.objects['tree']['zone'],'graveyard');self.assertEqual(b.stats(),(1,1));self.assertEqual(b.life[b.owner],20);self.assertFalse(any(s[0]=='assert_card' and s[1]=='tree' and s[3]=='damage' for s in b.steps))
 def test_fresh_haste_matrix_case_really_attacks_without_turn_advance(self):
  for b in self.matrix_boards():
   if b.mode=='haste_fresh':self.assertTrue(any(s[0]=='attack' and s[1]=='source' and s[5]==1 for s in b.steps));self.assertFalse(any(s[0]=='advance_turn' for s in b.steps));self.assertEqual(b.life[b.foe],16)
