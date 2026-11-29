from pathlib import Path
from copy import deepcopy
import sys,json,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import derived_and_limited_mana_creature_rules_recipes as m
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
  r=deepcopy(self.rows);r['Goblin Piker']['csvid']=-1
  with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,r)
 def test_declarations_complete(self):
  for n,p in m.profiles()['sources'].items():
   c=p['registry']['csvid'];d=json.loads(next((HERE/'data/cases/cards'/f'{c//100:03}').glob(f'{c:05}-*.json')).read_bytes())['recipes'][0];m.spec(d,self.oracle[n]);d['variants'].pop()
   with self.assertRaises(ValueError):m.spec(d,self.oracle[n])












 def test_actual_activation_without_synthetic_costs(self):
  for b in self.boards():self.assertTrue(any(s[0]=='activate' and s[1]=='source' and s[5]==1 for s in b.steps));self.assertFalse({s[0] for s in b.steps}&{'set_life','gain_life','lose_life','deal_damage','set_type','set_color','set_power','set_toughness','set_tapped','set_counter','destroy','attach'});self.assertEqual(b.life,[20,20])
 def test_fresh_heritage_costs_and_foreign_elf_exclusion(self):
  for b in self.boards():
   if b.csvid==9366:self.assertFalse(any(s[0]=='advance_turn' for s in b.steps));self.assertEqual(b.wallet[b.owner],[0,0,0,3,0,0]);self.assertEqual([b.tapped[r] for r in ('source','elf0','elf1','foreign_elf')],[1,1,1,0])
 def test_color_and_dinosaur_conditions_are_owned(self):
  for b in self.boards():
   if b.csvid==9744:self.assertEqual(b.wallet[b.owner],[0,1,1,1,1,1] if b.mode=='condition' else [0,1,0,1,1,0])
   if b.csvid==17400:self.assertEqual(b.stats('source'),(3,3) if b.mode=='condition' else (1,1))
 def test_repeated_filters_and_wall_counter_are_real(self):
  for b in self.boards():
   if b.csvid in (1778,1806) and b.mode=='count_changed':self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertEqual(sum(b.wallet[b.owner]),4)
   if b.csvid==9594 and b.mode=='count_changed':self.assertEqual(b.wallet[b.owner],[0,0,0,0,3,0]);self.assertEqual(sum(s[0]=='activate' and s[1]=='source' and s[5]==1 for s in b.steps),3)
   if b.csvid==2656 and b.mode=='count_changed':self.assertEqual(b.root_counters,2);self.assertEqual(b.stats('source'),(0,3));self.assertEqual(b.wallet,[list(m.ZERO),list(m.ZERO)]);self.assertTrue(any(s[0]=='attack' and s[1]=='source' and s[5]==0 for s in b.steps))

 def matrix_boards(self,ids=None,modes=None):
  for name,pin in m.profiles()['sources'].items():
   c=pin['registry']['csvid']
   if ids is not None and c not in ids:continue
   for k in m.MATRIX_MODES[c]:
    if modes is not None and k not in modes:continue
    for p in m.seats(c,k):b=m.Board(c,name,k,p,self.rows,self.oracle);b.run();yield b
 def test_matrix_no_synthetic_mana_cost_history_types_or_counters(self):
  for b in self.matrix_boards():self.assertFalse({s[0] for s in b.steps}&{'set_life','gain_life','lose_life','deal_damage','set_type','set_color','set_power','set_toughness','set_counter','set_tapped','destroy','attach','set_special_flags'})
 def test_matrix_snapshot_checks_effects_before_restore_and_ends_the_branch(self):
  for b in self.matrix_boards(modes={'scoped_activation_control','suppression','damping','limit_third_scoped','limit_fourth_scoped','control_limit_scoped'}):
   cap=next(i for i,s in enumerate(b.steps) if s[0]=='capture');end=next(i for i,s in enumerate(b.steps) if s[0]=='restore');mid=b.steps[cap+1:end];self.assertTrue(any(s[0]=='activate' and s[1]=='source' for s in mid));self.assertTrue(any(s[0]=='assert_mana' for s in mid));self.assertFalse({s[0] for s in b.steps[end+1:]}&{'activate','cast','advance_turn','cleanup','attack','block','play_land'})
   if b.mode in ('scoped_activation_control','limit_third_scoped'):self.assertTrue(any(s[0]=='assert_choices_consumed' for s in mid))
 def test_matrix_third_legal_and_fourth_denied_use_the_same_black_palette(self):
  for b in self.matrix_boards(ids={9594},modes={'limit_third_scoped','limit_fourth_scoped'}):
   cap=next(i for i,s in enumerate(b.steps) if s[0]=='capture');end=next(i for i,s in enumerate(b.steps) if s[0]=='restore');acts=[s for s in b.steps[cap:end] if s[0]=='activate' and s[1]=='source'];self.assertEqual(len(acts),1);self.assertEqual(acts[0][5],int(b.mode=='limit_third_scoped'));self.assertTrue(any(s[0]=='choose_color' and s[5]==1 for s in b.steps[cap:end]))
 def test_matrix_yawgmoth_uses_printed_mana_value_not_stats_or_affinity_price(self):
  for b in self.matrix_boards(ids={549},modes={'zero_mana_value','artifact_creature_cost','discount_cost','indestructible_cost'}):
   n=0 if b.mode=='zero_mana_value' else 3 if b.mode=='indestructible_cost' else 7;self.assertEqual(b.wallet[b.owner],[0,n,0,0,0,0]);self.assertEqual(b.objects['fuel']['zone'],'graveyard');self.assertEqual(b.tapped['source'],1)
   if b.mode=='discount_cost':self.assertEqual(b.owner,0);self.assertEqual(b.cost('fuel'),[5,0,0,0,0,0]);self.assertEqual(int(self.oracle['Myr Enforcer']['cmc']),7)
 def test_matrix_fresh_other_elves_are_actual_casts_without_a_tap_symbol(self):
  for b in self.matrix_boards(ids={9366},modes={'other_three_fresh','source_tapped_other'}):
   self.assertEqual(b.wallet[b.owner],[0,0,0,3,0,0]);self.assertEqual([b.tapped[r] for r in b.elves],[1,1,1]);self.assertEqual(b.tapped['source'],int(b.mode=='source_tapped_other'))
   if b.mode=='other_three_fresh':self.assertFalse(any(s[0]=='advance_turn' for s in b.steps));self.assertEqual({s[1] for s in b.steps if s[0]=='cast' and s[1].startswith('elf')},{'elf0','elf1','elf2'})
 def test_matrix_bloom_counts_colors_once_and_counts_actual_white_tokens(self):
  for b in self.matrix_boards(ids={9744},modes={'multiple_same_color','multicolor','token_colors','colorless_land','planeswalker_color'}):
   expected=[0,1,1,1,1,1] if b.mode=='multiple_same_color' else [0,0,0,1,1,1] if b.mode=='multicolor' else [0,0,0,1,0,1] if b.mode=='token_colors' else [0,0,1,1,0,0] if b.mode=='planeswalker_color' else [0,0,0,1,0,0];self.assertEqual(b.wallet[b.owner],expected)
   if b.mode=='token_colors':self.assertEqual(len(b.token_meta),2);self.assertEqual(b.objects['tokens']['zone'],'graveyard')
 def test_matrix_colorless_source_produces_zero_and_restores_through_real_untap(self):
  for b in self.matrix_boards(ids={9744},modes={'colorless_lens','colorless_lens_restore'}):
   self.assertEqual(b.wallet[b.owner],[0,1,1,1,1,1] if b.mode.endswith('restore') else list(m.ZERO));self.assertEqual(b.tapped['source'],int(b.owner==0 or b.mode.endswith('restore')));self.assertTrue(any(s[0]=='cast' and s[1]=='thran_lens' for s in b.steps))
 def test_matrix_drover_bonus_is_owned_boolean_and_tracks_real_type_changes(self):
  for b in self.matrix_boards(ids={17400},modes={'dino_foreign','dino_multiple','changeling','type_removed','type_restore','dino_added','dino_removed','pending_add','pending_remove'}):self.assertEqual(b.stats(),(1,1) if b.mode in ('dino_foreign','type_removed','dino_removed','pending_remove') else (3,3))
 def test_matrix_turn_limited_sources_reset_through_actual_phase_transitions(self):
  for b in self.matrix_boards(ids={9594,2656},modes={'turn_reset','offturn_reset','own_and_opponent_reset'}):self.assertTrue(any(s[0]=='advance_turn' for s in b.steps));self.assertGreaterEqual(sum(s[0]=='activate' and s[1]=='source' and s[5]==1 for s in b.steps),2)
 def test_matrix_four_conversions_schedule_end_step_sacrifice_even_when_blanked(self):
  for b in self.matrix_boards(ids=m.PRIESTS,modes={'three_end_step','fourth_end_step','fifth_end_step','sixth_end_step','fourth_humility','fourth_lignify','offturn_fourth','fourth_controlled'}):self.assertEqual(b.objects['source']['zone'],'battlefield' if b.mode in ('three_end_step','fourth_controlled') else 'graveyard');self.assertTrue(any(s[0]=='cleanup' for s in b.steps));self.assertEqual(b.wallet,[list(m.ZERO),list(m.ZERO)])
 def test_matrix_blink_creates_new_object_and_three_uses_do_not_accumulate_across_turns(self):
  for b in self.matrix_boards(ids=m.PRIESTS,modes={'fourth_blinked','split_three_turns'}):self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertFalse(b.scheduled);self.assertEqual(b.wallet,[list(m.ZERO),list(m.ZERO)])
 def test_matrix_root_fifth_counter_and_boosted_sixth_pay_mana_before_state_based_death(self):
  for b in self.matrix_boards(ids={2656},modes={'fifth_counter_death','boosted_sixth_counter_death','indestructible_fifth'}):self.assertEqual(b.root_counters,6 if b.mode=='boosted_sixth_counter_death' else 5);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.wallet,[list(m.ZERO),list(m.ZERO)]);self.assertTrue(any(s[0]=='cast' and s[1].startswith('growth') for s in b.steps))
 def test_matrix_mana_ability_modifiers_leave_correct_unspent_surplus(self):
  for b in self.matrix_boards(modes={'suppression','damping','scoped_activation_control'}):
   cap=next(i for i,s in enumerate(b.steps) if s[0]=='capture');end=next(i for i,s in enumerate(b.steps) if s[0]=='restore');mid=b.steps[cap:end];self.assertTrue(any(s[0]=='assert_mana' and s[4]==b.owner and s[8]==0 and s[5]==(2 if b.mode=='suppression' else 0) for s in mid));self.assertEqual(b.activation_fee(),b.base_fee())
 def test_matrix_actual_new_controller_gets_output_and_artifact_owner_gets_graveyard(self):
  for b in self.matrix_boards(modes={'control','other_controlled_cost'}):
   if b.mode=='control':self.assertEqual(sum(b.wallet[b.foe]),b.default_total());self.assertEqual(b.wallet[b.owner],list(m.ZERO))
   else:self.assertEqual(b.objects['fuel']['player'],b.foe);self.assertEqual(b.objects['fuel']['zone'],'graveyard');self.assertEqual(b.objects['theft_cost']['zone'],'graveyard')
 def test_matrix_spending_and_root_defender_are_real_actions(self):
  for b in self.matrix_boards(modes={'spend','root_defender_pumped','root_defender_lost','root_defender_restored'}):
   if b.mode=='spend':self.assertEqual(b.objects['spender']['zone'],'battlefield');self.assertEqual(b.wallet,[list(m.ZERO),list(m.ZERO)])
   else:self.assertTrue(any(s[0]=='attack' and s[1]=='source' and s[5]==int(b.mode=='root_defender_lost') for s in b.steps))

 def test_zero_and_unchanged_pool_mana_bridge_has_no_parent_or_priority_window(self):
  for b in self.matrix_boards(ids={549,1778},modes={'zero_mana_value','same_color_input'}):
   i=next(i for i,s in enumerate(b.steps) if s[0]=='activate' and s[1]=='source');self.assertEqual(b.steps[i-1][0],'assert_stack');self.assertEqual(b.steps[i-1][5],0);self.assertEqual(b.steps[i+1][0],'resolve');self.assertEqual(b.steps[i+2][0],'refresh');self.assertEqual(b.steps[i+3][0],'assert_stack');self.assertEqual(b.steps[i+3][5],0)

 def test_delayed_sacrifice_cannot_sacrifice_permanent_controlled_by_another_player(self):
  for b in self.matrix_boards(ids=m.PRIESTS,modes={'fourth_controlled'}):
   self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertEqual(b.objects['source']['player'],b.foe);self.assertEqual(b.owners['source'],b.owner);self.assertTrue(any(s[0]=='activate' and s[1]=='beguiler' and s[5]==1 for s in b.steps));self.assertEqual(b.tapped['beguiler'],1);self.assertNotIn('ray',b.objects)
 def test_zero_output_ai_preference_is_not_a_known_rules_failure(self):
  for b in self.matrix_boards(ids={9744},modes={'colorless_lens','colorless_lens_restore'}):
   acts=[s for s in b.steps if s[0]=='activate' and s[1]=='source'];self.assertEqual(len(acts),(2 if b.mode.endswith('restore') else 1)-int(b.owner==1));self.assertTrue(all(s[5]==1 for s in acts))
