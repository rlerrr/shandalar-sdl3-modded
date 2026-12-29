from pathlib import Path
from copy import deepcopy
import sys,json,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import granted_mana_ability_scope_rules_recipes as m
class Guards(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'};cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards']
 def boards(self):
  for n,pin in m.profiles()['sources'].items():
   for k in ('own','foreign'):
    for p in (0,1):b=m.Board(pin['registry']['csvid'],n,k,p,self.rows,self.oracle);b.run();yield b
 def test_whole_oracle_required(self):
  for n,p in m.profiles()['sources'].items():
   m.classify(self.oracle[n],p['registry']['csvid']);o=deepcopy(self.oracle[n]);o['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(o,p['registry']['csvid'])
 def test_witness_rebinding_rejected(self):
  r=deepcopy(self.rows);r['Sliver Construct']['csvid']=-1
  with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,r)
 def test_declarations_complete(self):
  for n,p in m.profiles()['sources'].items():
   c=p['registry']['csvid'];d=json.loads(next((HERE/'data/cases/cards'/f'{c//100:03}').glob(f'{c:05}-*.json')).read_bytes())['recipes'][0];m.spec(d,self.oracle[n]);d['variants'].pop()
   with self.assertRaises(ValueError):m.spec(d,self.oracle[n])













 def test_actual_rules_costs_no_synthetic_history(self):
  for b in self.boards():self.assertFalse({s[0] for s in b.steps}&{'set_life','gain_life','lose_life','deal_damage','set_type','set_color','set_power','set_toughness','set_tapped','set_counter','destroy','attach'});self.assertEqual(b.life,[20,20]);self.assertTrue(any(s[0]=='cast' and s[1]=='source' and s[5]==1 for s in b.steps))
 def test_global_sliver_grants_require_foreign_real_payment(self):
  for b in self.boards():
   if b.mode=='foreign' and b.csvid in (8484,8559):self.assertEqual(b.objects['payment']['zone'],'battlefield');self.assertTrue(any(s[0]=='cast' and s[1]=='payment' and s[5]==1 for s in b.steps));self.assertEqual(b.objects['subject']['zone'],'graveyard' if b.csvid==8484 else 'battlefield');self.assertEqual(b.wallet,[list(m.ZERO),list(m.ZERO)])
 def test_owned_grants_do_not_fund_foreign_spells(self):
  for b in self.boards():
   if b.mode=='foreign' and b.csvid not in (8484,8559):self.assertEqual(b.objects['payment']['zone'],'hand');self.assertEqual(b.objects['subject']['zone'],'battlefield');self.assertEqual(b.tapped['subject'],0);self.assertTrue(any(s[0]=='cast' and s[1]=='payment' and s[5]==0 for s in b.steps))
 def test_terrain_sacrifices_all_old_own_lands_before_real_new_land_play(self):
  for b in self.boards():
   if b.csvid==4727:self.assertEqual(b.objects['entry_land']['zone'],'graveyard');self.assertEqual(b.owners['entry_land'],b.owner);self.assertEqual(sum(s[0]=='play_land' for s in b.steps),int(b.mode=='own'));self.assertEqual(b.wallet[b.owner],[0,0,0,0,2,0] if b.mode=='own' else list(m.ZERO))
 def test_sachi_other_owned_snakes_and_owned_shamans_are_independent(self):
  for b in self.boards():
   if b.csvid==7364:self.assertEqual(b.stats('source'),(1,3));self.assertEqual(b.stats('own_snake'),(2,2));self.assertEqual(b.stats('foreign_snake'),(2,1));self.assertEqual(b.wallet[b.owner],[0,0,0,2,0,0] if b.mode=='own' else list(m.ZERO))
 def test_rain_real_spell_payment_pays_sacrifice_then_resolves_bbb(self):
  for b in self.boards():
   if b.csvid==3862:self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertFalse(any(s[0]=='advance_turn' for s in b.steps));self.assertEqual(b.objects['subject']['zone'],'graveyard' if b.mode=='own' else 'battlefield');self.assertEqual(b.wallet[b.owner],[0,3,0,0,0,0] if b.mode=='own' else list(m.ZERO))

 def test_own_sliver_grants_have_actual_complete_payment_controls(self):
  for b in self.boards():
   if b.mode=='own' and b.csvid in (8484,8559):self.assertEqual(b.objects['payment']['zone'],'battlefield');self.assertEqual(b.wallet,[list(m.ZERO),list(m.ZERO)]);self.assertTrue(any(s[0]=='cast' and s[1]=='payment' and s[5]==1 for s in b.steps))
 def test_native_rain_carrier_is_bound_not_fabricated_and_piper_has_no_fixture_etb_draw(self):
  for b in self.boards():
   if b.csvid==3862:self.assertNotIn('native_carrier',b.objects);self.assertTrue(any(s[0]=='bind_permanent' and s[1]=='native_carrier' and s[5]==3863 for s in b.steps));self.assertEqual(sum(s[0]=='choose_mana_source' for s in b.steps),int(b.mode=='own' and b.owner==0))
   if b.csvid==7364:self.assertEqual(b.objects['subject']['name'],'Elvish Piper');self.assertEqual(b.life,[20,20])

 def test_mana_source_transport_uses_actual_reference_without_fixed_chooser(self):
  for b in self.boards():
   for s in m.operations(b.steps):
    if s['op']=='choose_mana_source':self.assertEqual(s,dict(op='choose_mana_source',ref='subject' if b.csvid in (8484,8559) else 'native_carrier'))

 def matrix_boards(self,ids=None,modes=None):
  for n,pin in m.profiles()['sources'].items():
   c=pin['registry']['csvid']
   if ids is not None and c not in ids:continue
   for k in m.MATRIX_MODES[c]:
    if modes is not None and k not in modes:continue
    for p in m.seats(c,k):b=m.Board(c,n,k,p,self.rows,self.oracle);b.run();yield b
 def test_full_matrix_has_no_synthetic_rule_history(self):
  for b in self.matrix_boards():self.assertFalse({s[0] for s in b.steps}&{'set_life','gain_life','lose_life','deal_damage','set_type','set_color','set_power','set_toughness','set_tapped','set_counter','destroy','attach','set_special_flags'})
 def test_forks_check_actual_effects_before_restore_without_later_game_actions(self):
  for b in self.matrix_boards():
   if not any(s[0]=='capture' for s in b.steps):continue
   a=next(i for i,s in enumerate(b.steps) if s[0]=='capture');z=next(i for i,s in enumerate(b.steps) if s[0]=='restore');self.assertTrue(any(s[0] in ('cast','activate') for s in b.steps[a:z]));self.assertTrue(any(s[0]=='assert_mana' for s in b.steps[a:z]));self.assertFalse({s[0] for s in b.steps[z+1:]}&{'cast','activate','cleanup','advance_turn','play_land','attack','block'})
 def test_all_five_output_colors_are_exact(self):
  for b in self.matrix_boards(ids=m.ANY,modes={'black','blue','green','red','white'}):
   col={'black':1,'blue':2,'green':3,'red':4,'white':5}[b.mode];v=list(m.ZERO);v[col]=2 if b.csvid==4727 else 1;self.assertEqual(b.wallet[b.owner],v)
 def test_lands_keep_their_printed_ability_when_joiner_loses_its_grant(self):
  for b in self.matrix_boards(ids={7076},modes={'humility','lignify'}):self.assertTrue(any(s[0]=='cast' and s[1]=='payment' and s[5]==0 for s in b.steps));self.assertFalse(any(s[0]=='activate' and s[1]=='subject' and s[5]==0 for s in b.steps))
 def test_rain_locks_real_new_acquired_and_replayed_land_objects(self):
  for b in self.matrix_boards(ids={3862},modes={'land_after','land_acquired','land_replayed'}):
   self.assertTrue(any(s[0]=='capture' for s in b.steps));self.assertTrue(any(s[0]=='cast' and s[1] in ('payment','payment2') and s[5]==0 for s in b.steps));self.assertTrue(any(s[0]=='cast' and s[1]=='annex' for s in b.steps) if b.mode=='land_acquired' else any(s[0]=='play_land' for s in b.steps));self.assertEqual(b.objects['source']['zone'],'graveyard')
 def test_overlaid_sacrifices_actual_indestructible_and_tapped_old_lands(self):
  for b in self.matrix_boards(ids={4727},modes={'entry_zero','entry_many','entry_tapped','entry_indestructible','reentry'}):
   self.assertTrue(all(o['zone']=='graveyard' for r,o in b.objects.items() if r.startswith('entry_')));self.assertEqual(b.wallet[b.owner],[0,0,0,0,2,0]);self.assertTrue(any(s[0]=='play_land' for s in b.steps))
 def test_sachi_snake_survives_one_real_combat_damage_only_with_lord(self):
  for b in self.matrix_boards(ids={7364},modes={'snake_combat','snake_defend','snake_lord_removed_combat'}):self.assertEqual(b.objects['own_snake']['zone'],'graveyard' if b.mode=='snake_lord_removed_combat' else 'battlefield');self.assertTrue(any(s[0]=='combat_damage' for s in b.steps));self.assertEqual(b.damage['combat_peer'],2)
 def test_fresh_creature_and_tapped_recipients_use_real_casts_and_taps(self):
  for b in self.matrix_boards(ids={8559,13311,3725,7364},modes={'recipient_fresh','recipient_tapped'}):self.assertTrue(any(s[0]=='cast' and s[1]=='payment' and s[5]==0 for s in b.steps));self.assertTrue(any(s[0]=='activate' and s[1].startswith('tapper') for s in b.steps))
 def test_automatic_payments_are_real_casts_with_cost_and_stack_receipts(self):
  for b in self.matrix_boards(modes={'auto_payment','auto_payment_other'}):
   a=next(i for i,s in enumerate(b.steps) if s[0]=='capture');z=next(i for i,s in enumerate(b.steps) if s[0]=='restore');mid=b.steps[a:z];self.assertTrue(any(s[0]=='cast' and s[1]=='payment' and s[5]==1 for s in mid));self.assertTrue(any(s[0]=='assert_stack' and s[5]==1 for s in mid));self.assertTrue(any(s[0]=='assert_card' and s[1]=='payment' and s[3]=='in_hand' and s[5]==0 for s in mid))
 def test_sorceries_and_creatures_are_actually_requested_in_their_actors_main_turn(self):
  for b in self.matrix_boards():
   current=b.owner
   for s in b.steps:
    if s[0]=='turn':current=s[4]
    if s[0]=='cast' and 'Instant' not in b.oracle[b.objects[s[1]]['name']]['type_line'] and 'Flash' not in b.oracle[b.objects[s[1]]['name']]['keywords']:self.assertEqual(current,b.owners[s[1]],(b.csvid,b.mode,b.owner,s))
 def test_source_control_changes_preserve_the_owner_and_shift_grant_controller(self):
  for b in self.matrix_boards(modes={'control','control_return'}):self.assertEqual(b.owners['source'],b.owner);self.assertEqual(b.objects['source']['player'],b.owner if b.mode=='control_return' or b.csvid==8484 else b.foe)
 def test_mana_modifiers_have_independent_closed_transport_controls(self):
  for b in self.matrix_boards(modes={'transport_control','suppression','damping'}):
   a=next(i for i,s in enumerate(b.steps) if s[0]=='capture');z=next(i for i,s in enumerate(b.steps) if s[0]=='restore');self.assertTrue(any(s[0]=='activate' for s in b.steps[a:z]));self.assertTrue(any(s[0]=='assert_choices_consumed' for s in b.steps[a:z]) if b.mode=='transport_control' else True)

 def test_overlaid_new_controller_land_exists_before_entry_and_survives_old_controller_sacrifice(self):
  for b in self.matrix_boards(ids={4727},modes={'control'}):self.assertEqual(b.objects['subject']['zone'],'battlefield');self.assertEqual(b.owners['subject'],b.foe);self.assertFalse(any(s[0]=='play_land' and s[1]=='subject' for s in b.steps));self.assertEqual(b.wallet[b.foe],[0,0,0,0,2,0])
 def test_automatic_payment_forks_never_hide_unused_positive_inputs(self):
  for b in self.matrix_boards(modes={'auto_payment','auto_payment_other'}):
   a=next(i for i,s in enumerate(b.steps) if s[0]=='capture');z=next(i for i,s in enumerate(b.steps) if s[0]=='restore');self.assertTrue(any(s[0]=='assert_choices_consumed' for s in b.steps[a:z]))

 def test_fixed_red_cast_payment_does_not_queue_a_second_output_palette(self):
  for b in self.matrix_boards(ids=m.ANY,modes={'auto_payment'}):
   a=next(i for i,s in enumerate(b.steps) if s[0]=='capture');z=next(i for i,s in enumerate(b.steps) if s[0]=='restore');self.assertFalse(any(s[0]=='choose_color' for s in b.steps[a:z]));self.assertTrue(any(s[0]=='assert_choices_consumed' for s in b.steps[a:z]))
