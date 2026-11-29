"""Focused Oracle/fixture contracts; these checks do not run either engine."""
from copy import deepcopy
import unittest
import activated_untap_transitions_recipes as m
def inputs():
 p=m.profiles();return ({n:v['registry'] for role in ('sources','witnesses') for n,v in p[role].items()},
                       {n:v['oracle'] for role in ('sources','witnesses') for n,v in p[role].items()})
def board(c,mode,p=0):
 rows,oracle=inputs();name=next(n for n,v in m.profiles()['sources'].items() if v['registry']['csvid']==c)
 b=m.Board(c,name,mode,p,rows,oracle);b.run();return b
class Guards(unittest.TestCase):
 def test_exact_identity_and_closed_variant_contract(self):
  for n,p in m.profiles()['sources'].items():
   c=p['registry']['csvid'];o=p['oracle'];shape=m.classify(o,c);d=dict(family=m.FAMILY,version=2,params=shape,oracle_text=o['oracle_text'],variants=m.variants(shape));m.spec(d,o)
   for k,v in (('family','other'),('version',True),('variants',[]),('variants',['unknown_0']),('variants',[d['variants'][0]]*2)):
    bad=deepcopy(d);bad[k]=v
    with self.assertRaises(ValueError):m.spec(bad,o)
   bad=deepcopy(o);bad['oracle_text']+=' Changed'
   with self.assertRaises(ValueError):m.classify(bad,c)
 def test_real_source_entry_and_no_counter_or_phase_fabrication(self):
  for c,modes in m.MODES.items():
   for mode in modes:
    for p in (0,1):
     b=board(c,mode,p);self.assertEqual(next(z for r,_,z,_,_ in b.setup if r=='source'),0)
     self.assertTrue(any(s[0]==('play_land' if c==m.TEMPLE else 'cast') and s[1]=='source' for s in b.steps))
     self.assertFalse(any(s[0] in ('set_counter','dispatch_event','set_property') for s in b.steps))
     self.assertTrue(all(s in (0,1,8) for *_,s in b.setup));self.assertEqual(len(b.setup),len({r for r,*_ in b.setup}))
 def test_two_distinct_land_targets_and_partial_resolution(self):
  b=board(m.ELDER,'partial_removed');s=b.steps;a=next(i for i,x in enumerate(s) if x[0]=='activate')
  self.assertEqual([x[1] for x in s[:a] if x[0]=='choose_target'],['land_a','land_b'])
  self.assertEqual(b.objects['land_b']['zone'],'hand');self.assertEqual(b.tapped['land_a'],0)
  self.assertTrue(any(x[0]=='assert_stack' and x[5]==2 for x in s))
 def test_minus_counter_is_real_activation_cost_before_pending_receipt(self):
  b=board(m.DRUID,'second_counter_death');s=b.steps
  self.assertEqual(sum(x[0]=='activate' for x in s),2);self.assertEqual(b.objects['source']['zone'],'graveyard')
  self.assertFalse(any(x[0]=='assert_counter' and x[5]==2 for x in s))
  for i,x in enumerate(s):
   if x[0]=='activate':self.assertEqual(s[i+1][0],'require_activation_mode');self.assertEqual(s[i+2][0],'refresh')
 def test_green_mana_sibling_pays_a_real_spell(self):
  for p in (0,1):
   b=board(m.DRUID,'mana_payment',p);s=b.steps;cast=next(i for i,x in enumerate(s) if x[0]=='cast' and x[1]=='growth')
   self.assertEqual(sum(x[0]=='choose_mana_source' for x in s[:cast]),int(p==0));self.assertEqual(b.growth,3)
   self.assertEqual(b.counters,1);self.assertEqual(b.objects['growth']['zone'],'graveyard')
 def test_clock_cost_choices_are_distinct_from_artifact_target(self):
  b=board(m.CLOCK,'foreign');s=b.steps;a=next(i for i,x in enumerate(s) if x[0]=='activate')
  self.assertEqual([x[1] for x in s[:a] if x[0]=='choose_target'],['source','cost','artifact'])
  self.assertEqual(b.objects['artifact']['player'],b.foe);self.assertEqual(b.tapped['source'],1);self.assertEqual(b.tapped['cost'],1);self.assertEqual(b.tapped['artifact'],0)
 def test_temple_printed_one_generic_cost_and_real_mode_receipt(self):
  for p in (0,1):
   b=board(m.TEMPLE,'self_target',p);s=b.steps;a=next(i for i,x in enumerate(s) if x[0]=='activate')
   self.assertTrue(any(x[0]=='set_mana' and x[4]==p and x[8]==0 and x[5]==1 for x in s[:a]))
   self.assertEqual(s[a+1][0],'require_activation_mode');self.assertEqual(b.wallet[p],[0]*6);self.assertEqual(b.tapped['source'],0)
 def test_upkeep_self_cost_and_ai_policy_are_separate(self):
  human=board(m.CARRIAGE,'self_cost',0);ai=board(m.CARRIAGE,'self_cost',1)
  self.assertEqual(human.objects['source']['zone'],'graveyard');self.assertEqual(ai.objects['source']['zone'],'battlefield')
  self.assertTrue(any(x[0]=='upkeep_step' and x[4]==0 for x in human.steps));self.assertFalse(any(x[0]=='activate' for x in ai.steps))
  b=board(m.CARRIAGE,'trample');self.assertEqual(b.life[b.foe],17);self.assertEqual(b.objects['blocker']['zone'],'graveyard')
 def test_replay_repeats_actual_operations_and_exact_observers(self):
  for c in m.MODES:
   b=board(c,'replay');s=b.steps;start=next(i for i,x in enumerate(s) if x[0]=='capture');end=next(i for i,x in enumerate(s) if x[0]=='record_state');restore=next(i for i,x in enumerate(s) if x[0]=='restore')
   self.assertEqual(s[start+1:end],s[restore+1:-1]);self.assertEqual(s[-1][0],'assert_recorded_state')

class ActualInputGuards(unittest.TestCase):
 def test_ai_payment_menu_is_observed_not_a_second_mana_action(self):
  human=board(m.DRUID,'mana_payment',0);ai=board(m.DRUID,'mana_payment',1)
  for b in (human,ai):
   a=next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='growth')
   dialogs=[s for s in b.steps[:a] if s[0]=='choose_dialog']
   self.assertEqual(len(dialogs),b.owner)
   if dialogs:self.assertEqual(dialogs[0][5],0)
   self.assertFalse(any(s[0]=='activate' for s in b.steps[:a]))
 def test_ai_upkeep_observes_completed_legal_sacrifice_once(self):
  for mode in ('upkeep_pay','trample','replay'):
   b=board(m.CARRIAGE,mode,1)
   self.assertFalse(any(s[0]=='activate' for s in b.steps));self.assertEqual(b.objects['victim']['zone'],'graveyard')
   self.assertTrue(any(s[0]=='upkeep_step' and s[4]==1 for s in b.steps))
   self.assertTrue(any(s[0]=='assert_card' and s[1]=='source' and s[3]=='tapped' and s[5]==0 for s in b.steps))

class WholeCohortGuards(unittest.TestCase):
 def test_exact_x_cost_and_independent_distinct_targets(self):
  for c in (m.CANDELABRA,m.MAGUS):
   b=board(c,'x_two');s=b.steps;a=next(i for i,x in enumerate(s) if x[0]=='activate')
   self.assertEqual([x[5] for x in s[:a] if x[0]=='choose_x'],[2]);self.assertEqual([x[1] for x in s[:a] if x[0]=='choose_target'],['land_a','land_b'])
   z=board(c,'x_zero',1);self.assertEqual(z.tapped['source'],1);self.assertTrue(any(x[0]=='choose_x' and x[5]==0 for x in z.steps))
 def test_snow_cost_activates_real_snow_source_without_pool_substitution(self):
  for p in (0,1):
   b=board(m.IRONFOOT,'snow_paid',p);s=b.steps;a=next(i for i,x in enumerate(s) if x[0]=='activate')
   self.assertTrue(any(x[0]=='choose_target' and x[1]=='snow' for x in s[:a]));self.assertEqual(b.tapped['snow'],1);self.assertEqual(b.tapped['support'],0)
   self.assertEqual(b.wallet[p],[0]*6);self.assertEqual(b.objects['snow']['name'],'Snow-Covered Mountain')
 def test_offering_is_real_sacrifice_and_exact_colored_difference(self):
  b=board(m.PATRON,'offturn_offering');s=b.steps;cast=next(i for i,x in enumerate(s) if x[0]=='cast' and x[1]=='source')
  self.assertEqual(s[0][4],b.foe);self.assertEqual(b.objects['snake']['zone'],'graveyard')
  self.assertTrue(any(x[0]=='choose_target' and x[1]=='snake' for x in s[:cast]));self.assertTrue(any(x[0]=='set_mana' and x[4]==b.owner and x[8]==0 and x[5]==6 for x in s[:cast]))
  self.assertEqual(m.profiles()['sources'][b.name]['oracle']['mana_cost'],'{6}{G}{G}')
 def test_printed_scope_counts_both_seats_and_excludes_other_types(self):
  b=board(m.PATRON,'scope')
  for p in (0,1):
   self.assertEqual(b.tapped[f'forest_{p}'],0);self.assertEqual(b.tapped[f'green_{p}'],0);self.assertEqual(b.tapped[f'nongreen_{p}'],1);self.assertEqual(b.tapped[f'nonforest_{p}'],1)
 def test_soulbond_real_entry_and_both_paired_cost_paths(self):
  a=board(m.ALCHEMIST,'self');b=board(m.ALCHEMIST,'partner',1)
  self.assertTrue(any(x[0]=='choose_target' and x[1]=='partner' for x in a.steps));self.assertTrue(any(x[0]=='choose_dialog' and x[5]==1 for x in b.steps))
  self.assertEqual(a.tapped['source'],0);self.assertEqual(b.tapped['partner'],0)
 def test_grimgrin_counters_follow_actual_sacrifice_and_attack(self):
  b=board(m.GRIMGRIN,'attack');self.assertEqual(b.plus,2);self.assertEqual(b.objects['cost']['zone'],'graveyard');self.assertEqual(b.objects['enemy']['zone'],'graveyard');self.assertEqual(b.life[b.foe],13)
  a=next(i for i,s in enumerate(b.steps) if s[0]=='activate');attack=next(i for i,s in enumerate(b.steps) if s[0]=='attack')
  self.assertLess(a,attack);self.assertTrue(any(s[0]=='assert_counter' and s[3]=='plus1' and s[5]==1 for s in b.steps[a:attack]))
 def test_high_alert_real_defender_attack_and_toughness_damage(self):
  b=board(m.ALERT,'toughness_damage');self.assertEqual(b.life[b.foe],13)
  self.assertTrue(any(s[0]=='attack' and s[1]=='wall' and s[5]==1 for s in b.steps));self.assertEqual(b.oracle['Dazzling Ramparts']['power'],'0');self.assertEqual(b.oracle['Dazzling Ramparts']['toughness'],'7')

# Extend the entry guard's land classification to the newly enrolled printed
# lands; its paid-entry/no-synthetic-state contract remains the same.
def whole_cohort_entry_guard(self):
 for c,modes in m.MODES.items():
  for mode in modes:
   for p in (0,1):
    b=board(c,mode,p);self.assertEqual(next(z for r,_,z,_,_ in b.setup if r=='source'),0)
    entry='play_land' if 'Land' in b.oracle[b.name]['type_line'] else 'cast'
    self.assertTrue(any(s[0]==entry and s[1]=='source' for s in b.steps))
    self.assertFalse(any(s[0] in ('set_counter','dispatch_event','set_property') for s in b.steps))
    self.assertTrue(all(s in (0,1,8) for *_,s in b.setup));self.assertEqual(len(b.setup),len({r for r,*_ in b.setup}))
Guards.test_real_source_entry_and_no_counter_or_phase_fabrication=whole_cohort_entry_guard

class NativeControlsInputGuards(unittest.TestCase):
 def test_nature_uses_menu_then_one_actual_target_without_generic_aura_probe(self):
  for p in (0,1):
   b=board(m.CHOSEN,'tap_white',p);s=b.steps;a=next(i for i,x in enumerate(s) if x[0]=='activate')
   self.assertEqual([x[0] for x in s[a-2:a]],['choose_dialog','choose_target']);self.assertEqual(s[a-2][5],1)
   self.assertFalse(any(x[0]=='can_target_creature' for x in s))
 def test_offering_real_menu_precedes_real_sacrifice(self):
  for mode in ('offering','offturn_offering'):
   for p in (0,1):
    b=board(m.PATRON,mode,p);s=b.steps;a=next(i for i,x in enumerate(s) if x[0]=='cast' and x[1]=='source')
    choices=[x for x in s[:a] if x[0].startswith('choose_')]
    self.assertEqual(choices[0][0],'choose_dialog');self.assertEqual(choices[0][5],0);self.assertEqual(len(choices),2 if p==0 else 1)
    self.assertEqual(b.objects['snake']['zone'],'graveyard');self.assertEqual(b.wallet[p],[0]*6)
 def test_grimgrin_mandatory_target_has_no_unoffered_priority_in_front(self):
  for mode in ('attack','no_enemy'):
   b=board(m.GRIMGRIN,mode);s=b.steps;attack=next(i for i,x in enumerate(s) if x[0]=='attack')
   self.assertFalse(any(x[0]=='choose_trigger_source' for x in s[attack:]));self.assertEqual(sum(x[0]=='choose_target' for x in s[attack:]),int(mode=='attack'))

class PendingLedgerGuards(unittest.TestCase):
 def test_paid_tap_cost_is_committed_before_the_first_pending_receipt(self):
  for c,mode in ((m.EARTHCRAFT,'own'),(m.SHAKU,'paid')):
   for p in (0,1):
    b=board(c,mode,p);s=b.steps;a=next(i for i,x in enumerate(s) if x[0]=='activate');end=next(i for i in range(a+1,len(s)) if s[i][0]=='resolve')
    costs=[x for x in s[a+1:end] if x[0]=='assert_card' and x[1]=='cost' and x[3]=='tapped']
    self.assertTrue(costs);self.assertTrue(all(x[5]==1 for x in costs))
 def test_return_cost_has_its_real_hand_zone_before_pending_receipts(self):
  for p in (0,1):
   b=board(m.SYMBIOTE,'own',p);s=b.steps;a=next(i for i,x in enumerate(s) if x[0]=='activate');end=next(i for i in range(a+1,len(s)) if s[i][0]=='resolve')
   i=b.rows['Elvish Mystic']['csvid'];checks=[x for x in s[a+1:end] if x[0]=='assert_zone_multiplicity' and x[7]==i]
   self.assertTrue(any(x[6]==0 and x[5]==1 for x in checks));self.assertTrue(any(x[6]==1 and x[5]==0 for x in checks));self.assertFalse(any(x[0]=='assert_card' and x[1]=='cost' for x in s[a+1:end]))
 def test_legal_attack_taps_colossus_even_when_damage_is_not_entered(self):
  for p in (0,1):
   b=board(m.PHYREXIAN,'three_available',p);s=b.steps;attack=next(i for i,x in enumerate(s) if x[0]=='attack')
   checks=[x for x in s[attack:] if x[0]=='assert_card' and x[1]=='source' and x[3]=='tapped'];self.assertTrue(checks);self.assertTrue(all(x[5]==1 for x in checks));self.assertFalse(any(x[0]=='combat_damage' for x in s))
