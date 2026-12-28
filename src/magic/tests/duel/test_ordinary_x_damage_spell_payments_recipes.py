"""Reject changed Oracle/native identities and incomplete card declarations."""
from pathlib import Path
from copy import deepcopy
import json,sys,unittest
HERE=Path(__file__).resolve().parent
ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').exists())
sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import ordinary_x_damage_spell_payments_recipes as m
class VariableDamageGuards(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards']
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'}
 def test_whole_oracle_change_is_rejected(self):
  for n,p in m.profiles()['sources'].items():
   m.classify(self.oracle[n],p['registry']['csvid']);bad=deepcopy(self.oracle[n]);bad['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(bad,p['registry']['csvid'])
 def test_changed_witness_native_identity_is_rejected(self):
  m.validate_witnesses(self.oracle,self.rows);bad=deepcopy(self.rows);bad['Hill Giant']['csvid']=-1
  with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,bad)
 def test_own_homes_and_incomplete_declaration_rejected(self):
  from case_files import select_case_files
  homes=select_case_files(HERE/'data/cases',csvids=sorted(m.CONTROLS));self.assertEqual(len(homes),19)
  for f in homes:
   d=json.loads(f.read_bytes());m.spec(d['recipes'][0],self.oracle[d['card']]);bad=deepcopy(d['recipes'][0]);bad['variants']=[]
   with self.assertRaises(ValueError):m.spec(bad,self.oracle[d['card']])
 def test_stateful_predicate_is_never_probed(self):
  for n,p in m.profiles()['sources'].items():
   c=p['registry']['csvid'];mode,seat=m.CONTROLS[c].rsplit('_',1);b=m.Board(c,n,mode,int(seat),self.rows,self.oracle);b.run()
   self.assertFalse({'observe_search_filters','destroy','spawn_token','set_counter'}&{s[0] for s in b.steps})
   self.assertEqual(b.wallet,[[0]*6,[0]*6]);self.assertEqual(b.objects['source']['zone'],'library' if c==m.ZENITH else 'graveyard')
 def rider(self,c):
  n=next(n for n,r in self.rows.items() if r['csvid']==c);b=m.Board(c,n,m.RIDER_MODES[c],0,self.rows,self.oracle);b.run();return b
 def test_distinct_rider_logical_values_and_real_costs(self):
  for c in m.RIDER_MODES:
   b=self.rider(c);ops=[s[0] for s in b.steps]
   self.assertFalse({'destroy','spawn_token','set_counter','set_life','set_zone','deal_damage'}&set(ops))
   x=8 if c==m.TREMORS else 7 if c==m.DRAIN else 0 if c==m.DISINTEGRATE else 2
   self.assertIn(('choose_x','','','',0,x,0,0,0),b.steps)
  b=self.rider(m.GHITU);self.assertEqual(next(s[4] for s in b.steps if s[0]=='turn'),1)
  b=self.rider(m.DRAIN);self.assertEqual(b.life[0],23)
 def test_regeneration_denial_has_paid_positive_control(self):
  b=self.rider(m.DISINTEGRATE);ops=[s[0] for s in b.steps];casts=[s[1] for s in b.steps if s[0]=='cast']
  self.assertEqual(casts,['kill_control','source','kill'])
  self.assertEqual(ops.count('choose_regeneration'),2)
  self.assertEqual([s[5] for s in b.steps if s[0]=='assert_unused_choices' and s[5]],[1])
  self.assertEqual(b.objects['target']['zone'],'exile');self.assertEqual(b.wallet[1],[0,1,0,0,0,0])
  n=next(n for n,r in self.rows.items() if r['csvid']==m.DISINTEGRATE);mirror=m.Board(m.DISINTEGRATE,n,'zero_regeneration_denial',1,self.rows,self.oracle);mirror.run()
  self.assertEqual(sum(s[0]=='choose_regeneration' for s in mirror.steps),2);self.assertEqual(mirror.objects['target']['zone'],'exile');self.assertEqual(mirror.wallet[0],[0,1,0,0,0,0])
 def test_optional_decline_and_thresholds_are_physical_observations(self):
  b=self.rider(m.ELECTRO);self.assertTrue(any(s[0]=='choose_optional_zone' and s[5]==self.rows['Grizzly Bears']['csvid'] for s in b.steps));self.assertEqual(b.objects['child']['zone'],'hand')
  b=self.rider(m.TREMORS)
  for r in ('artifact0','artifact1','ground0','ground1'):self.assertEqual(b.objects[r]['zone'],'graveyard')
  for prop,value in (('token',1),('power',8),('toughness',8),('color',16),('subtype_Lizard',1)):
   self.assertTrue(any(s[0]=='assert_matching_permanents' and s[3]==prop and s[5]==value for s in b.steps))
 def test_player_mirror_preserves_ref_identity_and_neutral_fields(self):
  for c in m.CONTROLS:
   n=next(n for n,r in self.rows.items() if r['csvid']==c)
   for v in m._seat_zero_variants(dict(csvid=c)):
    mode,_=v.rsplit('_',1);a=m.Board(c,n,mode,0,self.rows,self.oracle);a.run();b=m.Board(c,n,mode,1,self.rows,self.oracle);b.run()
    self.assertEqual(b.setup,[(r,1-p,z,i,f) for r,p,z,i,f in a.setup])
    self.assertEqual(b.life,list(reversed(a.life)));self.assertEqual(b.wallet,list(reversed(a.wallet)))
    for step in a.steps:self.assertEqual(m.mirror_step(m.mirror_step(step)),step)
    for r,o in a.objects.items():self.assertEqual(b.objects[r],dict(o,player=1-o['player']))
 def test_early_denial_uses_exact_conditional_x_and_real_paid_enablers(self):
  for c,k in m.EARLY_MODES.items():
   n=next(n for n,r in self.rows.items() if r['csvid']==c);b=m.Board(c,n,k,0,self.rows,self.oracle);b.run();ops=[s[0] for s in b.steps];i=ops.index('choose_x_if_offered')
   self.assertEqual(b.steps[i][1],'source');self.assertEqual(b.steps[i][7],c)
   cast=next(s for s in b.steps if s[0]=='cast' and s[1]=='source');self.assertEqual(cast[5],0)
   self.assertEqual(b.objects['source']['zone'],'hand')
   if c==m.INFERNO:self.assertFalse(any(o['name']=='Isamaru, Hound of Konda' for o in b.objects.values()))
   for r,o in b.objects.items():
    if o['name']=='Ivory Mask':self.assertTrue(any(s[0]=='cast' and s[1]==r for s in b.steps));self.assertEqual(o['zone'],'battlefield')

 def test_counter_is_real_paid_and_does_not_resolve_source_riders(self):
  for c in m.CONTROLS:
   n=next(n for n,r in self.rows.items() if r['csvid']==c)
   for seat in ((0,) if c==m.CATAPULT else (0,1)):
    b=m.Board(c,n,'countered',seat,self.rows,self.oracle);b.run()
    self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['counter']['zone'],'graveyard')
    self.assertEqual(b.objects['counter']['player'],1-seat)
    self.assertEqual(sum(s[0]=='cast_response' and s[1]=='counter' for s in b.steps),1)
    self.assertTrue(any(s[0]=='resolve_response' for s in b.steps))
    self.assertEqual(b.shuffles,[0,0])
    self.assertFalse(any(s[0] in ('spawn_token','set_counter','deal_damage') for s in b.steps))

 def test_zero_matrix_printed_fee_and_physical_rider_boundaries(self):
  self.assertEqual(len(m.ZERO_MATRIX),16)
  for c in m.ZERO_MATRIX:
   n=next(n for n,r in self.rows.items() if r['csvid']==c)
   a=m.Board(c,n,'zero_value',0,self.rows,self.oracle);a.run();b=m.Board(c,n,'zero_value',1,self.rows,self.oracle);b.run()
   self.assertEqual(a.wallet,[[0]*6,[0]*6]);self.assertEqual(b.life,list(reversed(a.life)))
   self.assertEqual(a.life[1],19 if c==m.METEOR else 20)
   if c==m.LAVALANCHE:self.assertTrue(any(s[0]=='untap_step' and s[4]==1 for s in b.steps))
   if c==m.ZENITH:self.assertEqual(a.objects['target']['zone'],'graveyard');self.assertEqual(a.shuffles,[1,0])
   if c in (m.BURN,m.ZENITH):self.assertTrue(any(s[0]=='require_spell_target_count' and s[1]=='source' and s[5]==1 for s in a.steps))
   if c==m.BURN:self.assertEqual(a.objects['target']['zone'],'battlefield')
   self.assertFalse(any(s[0] in ('spawn_token','set_counter','set_life','deal_damage') for s in a.steps))

 def test_short_color_is_mandatory_at_x0_and_mirrors_typed_source_actor(self):
  for c in set(m.CONTROLS)-{m.GALE}:
   n=next(n for n,r in self.rows.items() if r['csvid']==c)
   for seat in (0,1):
    b=m.Board(c,n,'short_color',seat,self.rows,self.oracle);b.run()
    self.assertEqual(b.objects['source']['zone'],'hand')
    root=next(s for s in b.steps if s[0]=='choose_x_if_offered');self.assertEqual((root[1],root[4],root[5],root[7]),('source',seat,0,c))
    fee=m.cost_from_oracle(dict(self.oracle[n],mana_cost=self.oracle[n]['mana_cost'].replace('{X}','{0}')))
    self.assertEqual(sum(b.wallet[seat]),sum(fee)-1)
    if c==m.INFERNO:self.assertEqual(b.objects['legend']['zone'],'battlefield')
    if c==m.ROCK:self.assertTrue(any(s[0]=='advance_combat' for s in b.steps))
 def test_replay_duplicates_actual_actions_and_has_ai_restore_receipt(self):
  for c in m.CONTROLS:
   n=next(n for n,r in self.rows.items() if r['csvid']==c)
   for seat in ((0,) if c==m.CATAPULT else (0,1)):
    b=m.Board(c,n,'replay',seat,self.rows,self.oracle);b.run();ops=[s[0] for s in b.steps]
    cut=ops.index('record_state');restore=ops.index('restore')
    self.assertEqual(b.steps[1:cut],b.steps[restore+1:-1]);self.assertEqual(ops[cut:restore+1],['record_state','ai_roundtrip','restore'])
    self.assertEqual(ops[0],'capture');self.assertEqual(ops[-1],'assert_recorded_state')
    self.assertEqual(sum(s[0]=='cast' and s[1]=='source' for s in b.steps),2)

 def test_prevention_has_real_paid_shield_and_independent_riders(self):
  self.assertEqual(len(m.PREVENTION_MATRIX),20)
  for c in m.PREVENTION_MATRIX:
   n=next(n for n,r in self.rows.items() if r['csvid']==c);a=m.Board(c,n,'prevented_rider',0,self.rows,self.oracle);a.run()
   if c!=m.CATAPULT:
    b=m.Board(c,n,'prevented_rider',1,self.rows,self.oracle);b.run();self.assertEqual(b.life,list(reversed(a.life)))
   else:
    with self.assertRaises(ValueError):m.Board(c,n,'prevented_rider',1,self.rows,self.oracle)
   self.assertEqual(a.objects['shield']['zone'],'graveyard')
   self.assertTrue(any(s[0]=='cast' and s[1]=='shield' for s in a.steps));self.assertEqual(a.wallet,[[0]*6,[0]*6])
   if c==m.DISINTEGRATE:self.assertEqual(a.objects['target']['zone'],'exile')
   if c==m.ZENITH:self.assertEqual(a.objects['target']['zone'],'graveyard');self.assertEqual(a.shuffles,[1,0])
   if c==m.ELECTRO:self.assertEqual(a.objects['child']['zone'],'battlefield')
   if c==m.BRIGHT:self.assertEqual(a.life[0],24)
   self.assertFalse(any(s[0] in ('spawn_token','set_counter','set_life','deal_damage') for s in a.steps))

 def test_target_loss_is_paid_response_and_preserves_independent_fizzle_rules(self):
  self.assertEqual(len(m.TARGET_LOSS_MATRIX),15)
  for c in m.TARGET_LOSS_MATRIX:
   n=next(n for n,r in self.rows.items() if r['csvid']==c);a=m.Board(c,n,'lost_target',0,self.rows,self.oracle);a.run();b=m.Board(c,n,'lost_target',1,self.rows,self.oracle);b.run()
   for r in ('source','target','kill'):self.assertEqual(a.objects[r]['zone'],'graveyard')
   self.assertEqual(a.shuffles,[0,0]);self.assertEqual(a.wallet,[[0]*6,[0]*6]);self.assertEqual(b.life,list(reversed(a.life)))
   self.assertTrue(any(s[0]=='cast_response' and s[1]=='kill' for s in a.steps));self.assertTrue(any(s[0]=='resolve_response' for s in a.steps))
   if c==m.ELECTRO:self.assertEqual(a.objects['child']['zone'],'hand')
   self.assertEqual(a.life[1],18 if c in (m.FURY,m.INFERNO) else 20)
   self.assertFalse(any(s[0] in ('destroy','set_counter','set_life','deal_damage') for s in a.steps))

 def test_named_riders_use_actual_life_damage_payment_and_response_history(self):
  for c,modes in m.NAMED_MODES.items():
   n=next(n for n,r in self.rows.items() if r['csvid']==c)
   for k in modes:
    a=m.Board(c,n,k,0,self.rows,self.oracle);a.run()
    self.assertFalse(any(s[0] in ('set_life','deal_damage','destroy','set_counter','spawn_token') for s in a.steps))
    self.assertEqual(a.wallet,[[0]*6,[0]*6])
    if c==m.GALE:
     self.assertEqual(a.life[0],1);self.assertEqual(sum(s[0]=='cast' and s[1].startswith('hit') for s in a.steps),7);self.assertEqual(a.objects['source']['zone'],'hand')
    if k=='ferocious_lost':self.assertEqual(a.objects['ferocious']['zone'],'graveyard');self.assertEqual(a.life[1],18)
    if k=='mastery_added':
     self.assertEqual(a.objects['enable']['zone'],'graveyard');self.assertEqual(a.life[1],18);self.assertEqual(len(a.library[0]),2)
    if c!=m.CATAPULT:
     b=m.Board(c,n,k,1,self.rows,self.oracle);b.run();self.assertEqual(b.life,list(reversed(a.life)))
 def test_named_thresholds_and_mastery_eligibility_remain_independent(self):
  for c,modes in m.NAMED_MODES.items():
   n=next(n for n,r in self.rows.items() if r['csvid']==c)
   for k in modes:
    b=m.Board(c,n,k,0,self.rows,self.oracle);b.run()
    if c==m.TREMORS:
     self.assertEqual(b.objects['artifact0']['zone'],'battlefield' if k=='threshold_three' else 'graveyard')
     self.assertEqual(b.objects['myr']['zone'],'battlefield');self.assertEqual(b.objects['relic']['zone'],'battlefield')
     self.assertEqual(sum(s[0]=='assert_zone_multiplicity' and s[7]==self.rows['Lizard']['csvid'] and s[5]==0 for s in b.steps),1 if k=='threshold_nine' else 2)
    if c==m.RAVAGING:self.assertEqual(b.life[1],18 if k=='mastery_added' else 20)
    if c==m.CATAPULT:
     if k=='three_creatures':self.assertEqual(b.objects['third']['zone'],'graveyard')
     with self.assertRaises(ValueError):m.Board(c,n,k,1,self.rows,self.oracle)

 def test_planeswalker_pilots_have_real_loyalty_and_noncreature_death(self):
  for c in m.PLANESWALKER_PILOTS:
   n=next(n for n,r in self.rows.items() if r['csvid']==c);a=m.Board(c,n,'planeswalker',0,self.rows,self.oracle);a.run();b=m.Board(c,n,'planeswalker',1,self.rows,self.oracle);b.run()
   self.assertTrue(any(s[0]=='cast' and s[1]=='target' for s in a.steps));self.assertEqual(a.objects['target']['zone'],'graveyard')
   self.assertEqual(a.life[0],21 if c==m.DRAIN else 20);self.assertEqual(a.wallet,[[0]*6,[0]*6]);self.assertEqual(b.life,list(reversed(a.life)))
   self.assertTrue(any(s[0]=='require_spell_target_count' and s[1]=='source' and s[5]==1 for s in a.steps))
   if c==m.DRAIN:self.assertTrue(any(s[0]=='cast' and s[1]=='lower' for s in a.steps))
   else:self.assertTrue(any(s[0]=='cast' and s[1]=='kill' for s in a.steps))
   self.assertEqual(a.shuffles,[1,0] if c==m.ZENITH else [0,0])
   self.assertFalse(any(s[0] in ('set_counter','set_life','deal_damage','destroy') for s in a.steps))

 def test_above_threshold_token_size_is_printed_eight_not_declared_x(self):
  n=next(n for n,r in self.rows.items() if r['csvid']==m.TREMORS)
  for seat in (0,1):
   b=m.Board(m.TREMORS,n,'threshold_nine',seat,self.rows,self.oracle);b.run()
   self.assertTrue(any(s[0]=='choose_x' and s[4]==seat and s[5]==9 for s in b.steps))
   for prop in ('power','toughness'):
    self.assertTrue(any(s[0]=='assert_matching_permanents' and s[4]==seat and s[3]==prop and s[5]==8 for s in b.steps))
   self.assertTrue(any(s[0]=='assert_zone_multiplicity' and s[4]==seat and s[7]==self.rows['Lizard']['csvid'] and s[5]==1 for s in b.steps))

 def test_expiry_uses_actual_turn_and_two_paid_destruction_attempts(self):
  for c in m.TEMPORAL_CARDS:
   n=next(n for n,r in self.rows.items() if r['csvid']==c)
   for seat in (0,1):
    b=m.Board(c,n,'rider_expired',seat,self.rows,self.oracle);b.run();ops=[s[0] for s in b.steps]
    self.assertEqual([s[1] for s in b.steps if s[0]=='cast'],['source','kill_control','kill'])
    self.assertLess(ops.index('advance_turn'),ops.index('choose_regeneration'))
    self.assertEqual(ops.count('choose_regeneration'),1);self.assertEqual(b.objects['target']['zone'],'graveyard')
    self.assertFalse(set(ops)&{'set_life','deal_damage','destroy','set_counter','spawn_token'})
 def test_ferocious_is_gained_by_real_response_not_initial_board(self):
  n=next(n for n,r in self.rows.items() if r['csvid']==m.CLAWS)
  for seat in (0,1):
   b=m.Board(m.CLAWS,n,'ferocious_gained',seat,self.rows,self.oracle);b.run()
   self.assertEqual([s[1] for s in b.steps if s[0] in ('cast','cast_response')],['source','growth'])
   self.assertEqual(b.life[1-seat],16);self.assertEqual(b.objects['growth']['zone'],'graveyard')
   self.assertTrue(any(s[0]=='assert_card' and s[1]=='below' and s[3]=='power' and s[5]==6 for s in b.steps))
 def test_two_more_any_target_sources_use_real_planeswalker_entry(self):
  for c in (m.CLAWS,m.GHITU):
   n=next(n for n,r in self.rows.items() if r['csvid']==c)
   for seat in (0,1):
    b=m.Board(c,n,'planeswalker',seat,self.rows,self.oracle);b.run()
    self.assertEqual([s[1] for s in b.steps if s[0]=='cast'],['target','source','kill'])
    self.assertTrue(any(s[0]=='require_spell_target_count' and s[1]=='source' and s[5]==1 for s in b.steps))

 def scope_edge(self,c,seat=0):
  n=next(n for n,r in self.rows.items() if r['csvid']==c);b=m.Board(c,n,'scope_edge',seat,self.rows,self.oracle);b.run();return b
 def test_radiance_uses_original_target_colors_and_independent_gain(self):
  for seat in (0,1):
   b=self.scope_edge(m.BRIGHT,seat);self.assertEqual(b.life[seat],28)
   for r in ('blue','red','colorless'):self.assertTrue(any(s[0]=='assert_card' and s[1]==r and s[3]=='damage' and s[5]==0 for s in b.steps))
 def test_green_choice_excludes_colorless_and_other_monocolors(self):
  for seat in (0,1):
   b=self.scope_edge(m.DEMISE,seat);self.assertEqual(b.life,[20,20]);self.assertTrue(any(s[0]=='choose_color' and s[4]==seat and s[5]==3 for s in b.steps))
   self.assertTrue(any(s[0]=='require_spell_target_count' and s[1]=='source' and s[5]==0 for s in b.steps))
 def test_fury_creature_permission_and_noncreature_expiry_are_real_casts(self):
  for seat in (0,1):
   b=self.scope_edge(m.FURY,seat);self.assertEqual([s[1] for s in b.steps if s[0]=='cast'],['before','source','creature','probe','probe'])
   self.assertEqual([s[5] for s in b.steps if s[0]=='cast' and s[1]=='probe'],[0,1]);self.assertTrue(any(s[0]=='advance_turn' for s in b.steps))
 def test_legendary_planeswalker_is_really_cast_before_inferno(self):
  for seat in (0,1):
   b=self.scope_edge(m.INFERNO,seat);self.assertEqual([s[1] for s in b.steps if s[0]=='cast'],['legend','source'])
   self.assertTrue(any(s[0]=='require_spell_target_count' and s[5]==3 for s in b.steps));self.assertTrue(any(s[0]=='assert_counter' and s[1]=='legend' and s[5]==1 for s in b.steps))

 def test_fury_expiry_is_independent_of_the_denial_guard(self):
  n=next(n for n,r in self.rows.items() if r['csvid']==m.FURY)
  for seat in (0,1):
   b=m.Board(m.FURY,n,'restriction_expired',seat,self.rows,self.oracle);b.run()
   probes=[(i,s) for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='probe']
   self.assertEqual(len(probes),1);self.assertEqual(probes[0][1][5],1)
   self.assertLess(next(i for i,s in enumerate(b.steps) if s[0]=='advance_turn'),probes[0][0]);self.assertEqual(b.objects['probe']['zone'],'graveyard')

 def combat_free(self,c,k,seat=0):
  n=next(n for n,r in self.rows.items() if r['csvid']==c);b=m.Board(c,n,k,seat,self.rows,self.oracle);b.run();return b
 def test_flying_restriction_changes_only_through_a_real_response(self):
  for seat in (0,1):
   b=self.combat_free(m.ROCK,'flying_response',seat);self.assertEqual([s[1] for s in b.steps if s[0]=='cast_response'],['response'])
   self.assertEqual(b.objects['response']['name'],'Jump');self.assertTrue(any(s[0]=='attack' for s in b.steps));self.assertTrue(any(s[0]=='combat_damage' for s in b.steps))
   self.assertFalse({s[0] for s in b.steps}&{'set_counter','destroy','deal_damage','observe_search_filters'})
 def test_lost_point_allocations_do_not_redistribute(self):
  for c in (m.METEOR,m.THUNDER):
   for seat in (0,1):
    b=self.combat_free(c,'partial_allocation',seat);self.assertEqual(b.life[1-seat],19);self.assertEqual(b.objects['target']['zone'],'graveyard')
    self.assertTrue(any(s[0]=='assert_card' and s[1]=='second' and s[3]=='damage' and s[5]==1 for s in b.steps))
 def test_ineligible_hand_contains_only_a_land_and_above_limit_spell(self):
  for seat in (0,1):
   b=self.combat_free(m.ELECTRO,'ineligible_only',seat);self.assertEqual(b.objects['child']['name'],'Hill Giant');self.assertEqual(b.objects['land']['zone'],'hand')
   self.assertFalse(any(s[0] in ('choose_zone_card','observe_search_filters') for s in b.steps));self.assertEqual(b.objects['child']['zone'],'hand')
 def test_free_sorcery_is_an_offturn_real_draw_with_no_child_payment(self):
  for seat in (0,1):
   b=self.combat_free(m.ELECTRO,'free_sorcery_offturn',seat);self.assertEqual(next(s[4] for s in b.steps if s[0]=='turn'),1-seat)
   self.assertEqual(b.objects['child']['zone'],'graveyard');self.assertEqual(len(b.library[seat]),1);self.assertEqual(b.wallet,[[0]*6,[0]*6])
 def test_free_x_child_is_zero_and_uses_the_real_state_based_death(self):
  for seat in (0,1):
   b=self.combat_free(m.ELECTRO,'free_child_x',seat);self.assertEqual(b.objects['child']['name'],'Endless One');self.assertEqual(b.objects['child']['zone'],'graveyard')
   self.assertEqual(len([s for s in b.steps if s[0]=='choose_x']),1);self.assertFalse({s[0] for s in b.steps}&{'destroy','set_counter','deal_damage'})

 def payment_expiry(self,c,k,seat=0):
  n=next(n for n,r in self.rows.items() if r['csvid']==c);b=m.Board(c,n,k,seat,self.rows,self.oracle);b.run();return b
 def test_player_life_cap_is_lowered_by_paid_spells_and_kept_observable(self):
  for seat in (0,1):
   b=self.payment_expiry(m.DRAIN,'player_life_cap',seat);casts=[s[1] for s in b.steps if s[0]=='cast']
   self.assertEqual(casts,['angel',*[f'burn{i}' for i in range(7)],'source','recovery']);self.assertEqual(b.life[seat],21);self.assertEqual(b.life[1-seat],2)
   self.assertFalse({s[0] for s in b.steps}&{'set_life','deal_damage','destroy','spawn_token'})
 def test_black_x_payment_leaves_all_other_mana_untouched(self):
  for seat in (0,1):
   b=self.payment_expiry(m.DRAIN,'black_x_budget',seat);self.assertEqual(b.wallet[seat],[3,0,3,3,3,3]);self.assertEqual(b.life[seat],23)
 def test_ghitu_flash_fee_uses_opponent_turn_and_real_own_combat(self):
  for seat in (0,1):
   a=self.payment_expiry(m.GHITU,'short_flash',seat);self.assertEqual(a.objects['source']['zone'],'hand');self.assertEqual(a.wallet[seat],[1,0,0,0,1,0])
   b=self.payment_expiry(m.GHITU,'own_combat',seat);self.assertTrue(any(s[0]=='attack' for s in b.steps));self.assertTrue(any(s[0]=='combat_damage' for s in b.steps));self.assertEqual(b.life[1-seat],18)
 def test_burn_expiry_uses_actual_destruction_and_negative_toughness(self):
  for seat in (0,1):
   b=self.payment_expiry(m.BURN,'indestructible_expired',seat);self.assertEqual([s[1] for s in b.steps if s[0]=='cast'],['before','source','after','last'])
   self.assertEqual(b.objects['last']['name'],'Grasp of Darkness');self.assertEqual(b.objects['target']['zone'],'graveyard');self.assertTrue(any(s[0]=='advance_turn' for s in b.steps))
 def test_creature_only_riders_do_not_apply_to_the_actual_player_target(self):
  for c in (m.DISINTEGRATE,m.BURN):
   for seat in (0,1):
    b=self.payment_expiry(c,'player_damage',seat);self.assertEqual(b.life[1-seat],18);self.assertEqual([s[1] for s in b.steps if s[0]=='cast'],['source'])
    self.assertEqual(b.wallet,[[0]*6,[0]*6]);self.assertTrue(any(s[0]=='require_spell_target_count' and s[5]==1 for s in b.steps))

 def target_audit(self,c,k,seat=0):
  n=next(n for n,r in self.rows.items() if r['csvid']==c);b=m.Board(c,n,k,seat,self.rows,self.oracle);b.run();return b
 def test_creature_damage_and_ferocious_amount_are_observed(self):
  for c,amount in ((m.CLAWS,4),(m.GHITU,2)):
   for seat in (0,1):
    b=self.target_audit(c,'target_type',seat);self.assertTrue(any(s[0]=='assert_card' and s[1]=='target' and s[3]=='damage' and s[5]==amount for s in b.steps))
 def test_player_target_zenith_has_real_shuffle_and_exact_life(self):
  for seat in (0,1):
   b=self.target_audit(m.ZENITH,'target_type',seat);self.assertEqual(b.life[1-seat],18);self.assertEqual(b.shuffles[seat],1);self.assertEqual(b.objects['source']['zone'],'library')
 def test_planeswalker_is_really_cast_before_each_source(self):
  for c in (m.ELECTRO,m.FURY,m.METEOR,m.THUNDER):
   for seat in (0,1):
    b=self.target_audit(c,'target_type',seat);self.assertEqual([s[1] for s in b.steps if s[0]=='cast'][:2],['target','source']);self.assertEqual(b.life,[20,20])
    self.assertTrue(any(s[0]=='assert_counter' and s[1]=='target' and s[5]==(2 if c==m.THUNDER else 1) for s in b.steps))
 def test_fury_noncreature_recipient_has_live_controller_probe(self):
  for seat in (0,1):
   b=self.target_audit(m.FURY,'target_type',seat);self.assertEqual(b.objects['probe']['zone'],'graveyard');self.assertEqual(len(b.library[1-seat]),2)
   self.assertTrue(any(s[0]=='assert_card' and s[1]=='target' and s[3]=='tapped' and s[5]==0 for s in b.steps))
 def test_leave_combat_uses_real_murder_and_regeneration(self):
  for seat in (0,1):
   b=self.target_audit(m.ROCK,'left_combat',seat);self.assertEqual([s[1] for s in b.steps if s[0]=='cast_response'],['response']);self.assertEqual(len([s for s in b.steps if s[0]=='choose_regeneration']),1)
   self.assertFalse({s[0] for s in b.steps}&{'remove_from_combat','destroy','set_counter','deal_damage','observe_search_filters'})

 def test_active_registry_excludes_already_accepted_global_homes(self):
  self.assertEqual(len(m.ACTIVE_CSVIDS),19);self.assertEqual(set(m.CONTROLS),set(m.ACTIVE_CSVIDS))
  self.assertFalse(set(m.CONTROLS)&{4319,4329,12589})
  self.assertEqual({p['registry']['csvid'] for p in m.profiles()['sources'].values()},set(m.ACTIVE_CSVIDS))
