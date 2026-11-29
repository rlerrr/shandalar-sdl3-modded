"""Self-contained ordinary discovery for seven paid diagnostic controls."""
from pathlib import Path
from copy import deepcopy
import unittest,sys
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import sacrifice_reduced_creature_payments_recipes as m
class SacrificePaymentContracts(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  p=m.profiles();cls.oracle={n:v['oracle'] for n,v in (p['sources']|p['witnesses']).items()};cls.rows={n:v['registry'] for n,v in (p['sources']|p['witnesses']).items()};cls.names={r['csvid']:n for n,r in cls.rows.items()}
 def board(self,c):return m.trial(c,self.names[c],'alternate_0',self.rows,self.oracle)
 def test_whole_records_and_strict_version(self):
  for c in set(m.SOURCES)-m.FOLLOWERS:
   r=self.oracle[self.names[c]];s=m.classify(r,c);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=r['oracle_text'],variants=m.variants(s));m.spec(d,r)
   for version in (True,2.0,'2'):
    with self.assertRaises(ValueError):m.spec(dict(d,version=version),r)
   for field in ('mana_cost','oracle_text','power','keywords'):
    bad=deepcopy(r);bad[field]='changed' if isinstance(bad[field],str) else ['changed']
    with self.assertRaises(ValueError):m.classify(bad,c)
 def test_profile_and_scope_fail_closed(self):
  m.validate_witnesses(self.oracle,self.rows)
  for c in set(m.SOURCES)-m.FOLLOWERS:
   with self.assertRaises(ValueError):m.require_variants(dict(csvid=c),['injected_0'])
  bad=deepcopy(self.rows);bad['Hill Giant']['csvid']+=1
  with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,bad)
 def test_emerge_only_reduces_generic_by_payer_mana_value(self):
  expected={m.MAW:[2,1,0,0,0,0],m.DECIMATOR:[2,0,0,3,0,0],m.MINDBENDER:[1,2,0,0,0,0],m.LURKER:[1,0,1,1,0,0]}
  for c,fee in expected.items():self.assertEqual(self.board(c).alternative(),fee)
 def test_offering_uses_printed_colored_mana_cost_difference(self):
  for c,fee in ((m.AKKI,[3,0,0,0,1,0]),(m.MOON,[4,0,1,0,0,0]),(m.NEZUMI,[4,1,0,0,0,0])):self.assertEqual(self.board(c).alternative(),fee)
 def test_real_paid_sacrifice_pending_and_entry(self):
  for c in set(m.SOURCES)-m.FOLLOWERS:
   if c==m.LURKER:continue
   b=self.board(c);self.assertEqual(b.objects['payer']['zone'],'graveyard');self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertEqual(b.pools,[list(m.ZERO),list(m.ZERO)]);self.assertTrue(any(s[0]=='cast' and s[1]=='source' and s[5]==1 for s in b.steps));self.assertTrue(any(s[0]=='choose_target' and s[1]=='payer' for s in b.steps));self.assertTrue(any(s[0]=='assert_card' and s[1]=='source' and s[3]=='in_hand' and s[5]==0 for s in b.steps));self.assertTrue(any(s[0]=='assert_zone_multiplicity' and s[4]==0 and s[6]==0 and s[7]==c and s[5]==1 for s in b.steps));self.assertFalse({s[0] for s in b.steps}&{'set_life','add_counter','set_tapped','set_x_value','bind_internal_effect'})
 def test_replay_and_legal_main_turn(self):
  for c in set(m.SOURCES)-m.FOLLOWERS:
   if c==m.LURKER:continue
   b=self.board(c);self.assertEqual(b.steps[0][0],'capture');self.assertEqual(b.steps[-1][0],'assert_recorded_state');self.assertTrue(any(s[0]=='turn' and s[4]==0 for s in b.steps));self.assertEqual(sum(s[0]=='cast' and s[1]=='source' for s in b.steps),2)
 def test_independent_cast_rewards_and_owner_library_top(self):
  b=self.board(m.MAW);self.assertEqual(b.life,[23,17]);b=self.board(m.DECIMATOR);self.assertEqual(b.boost,{'companion':2});self.assertEqual(b.toughness_boost,{'companion':2});self.assertNotIn('source',b.boost)
  b=self.board(m.MINDBENDER);self.assertEqual(self.oracle['Divination']['cmc'],3);self.assertEqual(self.oracle['Hill Giant']['cmc'],4);self.assertTrue(all(b.objects[r]['zone']=='graveyard' for r in ('low','high')));self.assertEqual(b.objects['land']['zone'],'hand')
  b=m.Board(m.LURKER,self.names[m.LURKER],'alternate',0,self.rows,self.oracle);b.run();self.assertEqual(b.library[1][0],'target');self.assertEqual(b.objects['target']['player'],b.true_owner['target']);self.assertEqual(b.shuffles,[0,0]) # Explicit held full-intent model, not executed prefix.
 def test_real_low_BF_witness_opens_native_menu_without_rewriting_hand(self):
  b=self.board(m.MINDBENDER);self.assertEqual(b.objects['foe_low'],dict(name='Grizzly Bears',player=1,zone='battlefield'));self.assertEqual(self.oracle['Grizzly Bears']['cmc'],2);self.assertEqual(b.objects['low']['name'],'Divination');self.assertEqual(b.objects['high']['name'],'Hill Giant');self.assertTrue(all(b.objects[r]['zone']=='graveyard' for r in ('low','high')))
 def test_Lurker_reached_admission_does_not_claim_unexecuted_effect(self):
  b=self.board(m.LURKER);self.assertEqual(b.steps[-2][0:2],('cast','source'));self.assertEqual(b.steps[-2][5],1);self.assertEqual(b.steps[-1],('require_card','source','','in_hand',0,0,0,0,0));self.assertEqual(b.alternative(),[1,0,1,1,0,0]);self.assertEqual(b.objects['payer']['zone'],'battlefield');self.assertEqual(b.objects['target']['zone'],'battlefield');self.assertFalse(any(s[0] in ('choose_dialog','choose_target','announce_spell','resolve','record_state','restore') for s in b.steps))
if __name__=='__main__':unittest.main()

class FullPilotContracts(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  p=m.profiles();cls.oracle={n:v['oracle'] for n,v in (p['sources']|p['witnesses']).items()};cls.rows={n:v['registry'] for n,v in (p['sources']|p['witnesses']).items()};cls.names={r['csvid']:n for n,r in cls.rows.items()}
 def board(self,c,mode,p=0):return m.trial(c,self.names[c],mode+'_'+str(p),self.rows,self.oracle)
 def test_scope_and_generic_floor_preserve_colored_cost(self):
  self.assertEqual(sum(len(m.VARIANTS[c]) for c in set(m.SOURCES)-m.FOLLOWERS),85)
  for c,fee in ((m.MAW,[0,1,0,0,0,0]),(m.DECIMATOR,[0,0,0,3,0,0]),(m.MINDBENDER,[0,2,0,0,0,0])):
   b=self.board(c,'floor');self.assertEqual(b.wallet(),fee);self.assertEqual(b.objects['payer']['name'],'Scaled Wurm');self.assertEqual(b.objects['payer']['zone'],'graveyard')
  self.assertEqual(self.board(m.MAW,'zero_payer').wallet(),[6,1,0,0,0,0])
 def test_real_underfunded_or_illegal_payer_reject_without_hints(self):
  for c in (m.MAW,m.DECIMATOR,m.MINDBENDER,m.AKKI,m.MOON,m.NEZUMI):
   for mode in ('short','foe_payer','wrong_type'):
    b=self.board(c,mode);self.assertEqual(b.objects['source']['zone'],'hand');self.assertTrue(any(s[0]=='cast' and s[1]=='source' and s[5]==0 for s in b.steps));self.assertFalse(any(s[0] in ('choose_dialog','choose_target','choose_zone_card') for s in b.steps))
 def test_paid_cast_counter_and_real_no_cast_entry(self):
  for c in (m.MAW,m.DECIMATOR,m.MINDBENDER,m.LURKER):
   b=self.board(c,'counter');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['answer']['zone'],'graveyard');self.assertTrue(any(s[0]=='cast_response' for s in b.steps))
   if c==m.MAW:self.assertEqual(b.life,[23,17])
   b=self.board(c,'put_not_cast');self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertEqual(b.objects['raiser']['zone'],'graveyard');self.assertFalse(any(s[0]=='cast' and s[1]=='source' for s in b.steps));self.assertEqual(b.life,[20,20]);self.assertEqual(b.boost,{})
 def test_Mindbender_boundaries_own_hand_negative_and_optional_Lurker(self):
  b=self.board(m.MINDBENDER,'only_low');self.assertEqual(b.objects['low']['zone'],'graveyard');self.assertNotIn('high',b.objects);self.assertEqual(b.objects['land']['zone'],'hand')
  b=self.board(m.MINDBENDER,'only_high');self.assertEqual(b.objects['high']['zone'],'graveyard');self.assertNotIn('low',b.objects)
  b=self.board(m.MINDBENDER,'foe_empty');self.assertTrue(all(b.objects[r]['player']==0 and b.objects[r]['zone']=='hand' for r in ('low','high','land')));self.assertFalse(any(s[0]=='choose_zone_card' for s in b.steps))
  b=self.board(m.LURKER,'foreign_owner');self.assertEqual(b.objects['target']['player'],0);self.assertEqual(b.library[0][0],'target')
  self.assertNotIn('land_eligibility_0',m.VARIANTS[m.LURKER]);self.assertIn('nonland permanent',self.oracle[self.names[m.LURKER]]['oracle_text'])
 def test_Decimator_real_Haste_team_trample_and_cleanup(self):
  b=self.board(m.DECIMATOR,'trample');self.assertEqual(b.life[1],11);self.assertEqual(b.objects['blocker']['zone'],'graveyard');self.assertEqual(b.boost,{});self.assertEqual(b.toughness_boost,{});self.assertTrue(any(s[0]=='attack' and s[1]=='source' and s[5]==1 for s in b.steps));self.assertTrue(any(s[0]=='block' and s[2]=='companion' and s[5]==1 for s in b.steps))
 def test_Offering_independent_base_riders_and_source_attack_only(self):
  for c in (m.AKKI,m.MOON,m.NEZUMI):
   for actor in (0,1):
    b=self.board(c,'base',actor);self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertNotIn('payer',b.objects);self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps));self.assertTrue(any(s[0]=='turn' and s[4]==actor for s in b.steps))
  b=self.board(m.AKKI,'attack_team');self.assertEqual(b.life[1],9);self.assertEqual(b.boost,{})
  b=self.board(m.AKKI,'foe_attack');self.assertEqual(b.life,[16,20]);self.assertEqual(b.boost,{})
 def test_Moon_zero_one_two_tapped_lands_real_play_contrast_and_Flying(self):
  for mode,count in (('lands_zero',0),('lands_one',1),('lands_two',2)):
   b=self.board(m.MOON,mode);self.assertEqual(sum(b.objects[r]['zone']=='battlefield' for r in ('land0','land1')),count);self.assertTrue(all(b.tapped[r] for r in ('land0','land1')[:count]));self.assertEqual(len(b.library[0]),8);self.assertEqual(b.objects['nonland']['zone'],'hand')
  b=self.board(m.MOON,'lands_put_not_play');self.assertEqual(b.objects['observer']['zone'],'battlefield');self.assertEqual(b.objects['third_land']['zone'],'battlefield');self.assertEqual(len(b.library[0]),7);self.assertTrue(any(s[0]=='cast' and s[1]=='observer' for s in b.steps));self.assertTrue(any(s[0]=='play_land' and s[1]=='third_land' for s in b.steps))
  self.assertEqual(self.board(m.MOON,'flight').life[1],15);b=self.board(m.MOON,'air_block');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['blocker']['zone'],'graveyard')
 def test_Nezumi_exact_one_each_permanent_owner_and_no_death_negatives(self):
  for mode in ('foe_death','artifact_death','land_death','foreign_owner'):self.assertEqual(self.board(m.NEZUMI,mode).life[1],19)
  self.assertEqual(self.board(m.NEZUMI,'two_deaths').life[1],18)
  for mode in ('own_death','foe_controls_own','bounce','source_removed','regeneration'):self.assertEqual(self.board(m.NEZUMI,mode).life[1],20)
  self.assertEqual(self.board(m.NEZUMI,'exile').life[1],22);b=self.board(m.NEZUMI,'regeneration');self.assertEqual(b.objects['victim']['zone'],'battlefield');self.assertTrue(b.tapped['victim']);self.assertTrue(any(s[0]=='choose_regeneration' for s in b.steps));self.assertEqual(b.pools[1],[0]*6)

class FixtureRevisionContracts(unittest.TestCase):
 setUpClass=FullPilotContracts.__dict__['setUpClass']
 board=FullPilotContracts.board
 def test_empty_ranges_use_observed_empty_result_without_forced_card(self):
  for mode in ('only_low','only_high'):
   b=self.board(m.MINDBENDER,mode);self.assertTrue(any(s[0]=='observe_search_filters' and s[5]==1 for s in b.steps));self.assertEqual(sum(s[0]=='choose_optional_zone' for s in b.steps),1)
   hand=[self.names[s[3]] for s in b.setup if s[1:3]==(1,0)]
   if mode=='only_low':self.assertFalse(any(float(self.oracle[n]['cmc'])>=4 for n in hand))
   else:self.assertFalse(any('Land' not in self.oracle[n]['type_line'] and float(self.oracle[n]['cmc'])<=3 for n in hand))
 def test_foreign_Rat_has_same_cost_without_setup_ETB_discard(self):
  b=self.board(m.NEZUMI,'foe_payer');self.assertEqual(b.objects['payer']['name'],'Nezumi Cutthroat');self.assertEqual(self.oracle['Nezumi Cutthroat']['mana_cost'],self.oracle['Ravenous Rats']['mana_cost']);self.assertNotIn('enters',self.oracle['Nezumi Cutthroat']['oracle_text']);self.assertEqual(b.objects['source']['zone'],'hand')
 def test_regeneration_intent_follows_actual_Bolt_target_and_spurious_hand_choices_are_contingent(self):
  b=self.board(m.NEZUMI,'regeneration');target=next(i for i,s in enumerate(b.steps) if s[0]=='choose_target' and s[1]=='victim');regen=next(i for i,s in enumerate(b.steps) if s[0]=='choose_regeneration');cast=next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='action');self.assertLess(target,regen);self.assertLess(regen,cast)
  b=self.board(m.MINDBENDER,'put_not_cast');self.assertEqual(sum(s[0]=='choose_optional_zone' for s in b.steps),2);self.assertTrue(all(b.objects[r]['zone']=='hand' for r in ('low','high')))


class ReleasedFollowerContracts(unittest.TestCase):
 setUpClass=FullPilotContracts.__dict__['setUpClass']
 board=FullPilotContracts.board
 def test_all_four_whole_record_headers_and_all_variants_construct(self):
  for c in m.FOLLOWERS:
   r=self.oracle[self.names[c]];s=m.classify(r,c);self.assertEqual(s['oracle_text'],r['oracle_text']);m.spec(dict(family=m.FAMILY,version=2,params=s,oracle_text=r['oracle_text'],variants=m.variants(s)),r)
   for v in m.variants(s):self.assertTrue(m.trial(c,self.names[c],v,self.rows,self.oracle).steps)
 def test_actual_emerge_fees_keep_blue_green_and_generic_floor(self):
  for c,fee in ((m.SWARM,[2,0,0,1,0,0]),(m.SCUTTLER,[2,0,1,0,0,0]),(m.GRYFF,[1,0,1,0,0,0])):self.assertEqual(self.board(c,'alternate').alternative(),fee)
  b=self.board(m.SCUTTLER,'floor');self.assertEqual(b.wallet(),[0,0,1,0,0,0]);self.assertEqual(b.objects['payer']['zone'],'graveyard')
 def test_cast_reward_independent_of_counter_and_real_no_cast_entry(self):
  for c in (m.SWARM,m.SCUTTLER,m.GRYFF):
   b=self.board(c,'counter');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['answer']['zone'],'graveyard')
   b=self.board(c,'put_not_cast');self.assertFalse(any(s[0]=='cast' and s[1]=='source' for s in b.steps));self.assertEqual(len(b.library[0]),8)
   if c==m.SWARM:self.assertFalse(b.insects)
   if c==m.SCUTTLER:self.assertEqual(b.objects['recovery']['zone'],'graveyard')
 def test_tokens_plain_grounded_and_source_not_hasty(self):
  b=self.board(m.SWARM,'base');self.assertEqual(len(b.insects),2);self.assertTrue(all(b.objects[r]['name']=='Insect' for r in b.insects));self.assertTrue(any(s[0]=='assert_matching_permanents' and s[3]=='subtype_Insect' for s in b.steps))
  b=self.board(m.SWARM,'fresh_attack');self.assertTrue(any(s[0]=='attack' and s[1]=='source' and s[5]==0 for s in b.steps))
  for mode in ('token_ground','token_air'):
   b=self.board(m.SWARM,mode);self.assertTrue(any(s[0]=='block' and s[5]==1 for s in b.steps));self.assertEqual(b.objects['insect0']['zone'],'ceased')
 def test_own_graveyard_instant_sorcery_decline_and_flying(self):
  for mode in ('base','sorcery'):self.assertEqual(self.board(m.SCUTTLER,mode).objects['recovery']['zone'],'hand')
  for mode in ('return_decline','foe_only'):self.assertEqual(self.board(m.SCUTTLER,mode).objects['recovery']['zone'],'graveyard')
  self.assertEqual(len(self.board(m.GRYFF,'base').library[0]),7);self.assertTrue(any(s[0]=='block' and s[5]==0 for s in self.board(m.GRYFF,'flight').steps))
 def test_Kitsune_real_base_cost_any_side_attacks_and_removal(self):
  self.assertNotIn('alternate_0',m.VARIANTS[m.KITSUNE]);self.assertEqual(self.board(m.KITSUNE,'own_attack').life,[22,13]);self.assertEqual(self.board(m.KITSUNE,'foe_attack').life,[17,20]);self.assertEqual(self.board(m.KITSUNE,'source_removed').life,[16,20])

class FinalInputRevisionContracts(unittest.TestCase):
 setUpClass=FullPilotContracts.__dict__['setUpClass']
 board=FullPilotContracts.board
 def test_single_actual_combined_offer_and_ceased_token_Oracle_accounting(self):
  b=self.board(m.KITSUNE,'own_attack');self.assertEqual(sum(s[0]=='choose_trigger_source' for s in b.steps),1);self.assertEqual(b.life,[22,13])
  for mode in ('token_air','token_ground'):
   b=self.board(m.SWARM,mode);self.assertEqual(b.objects['insect0']['zone'],'ceased');self.assertEqual(sum(o['zone']=='graveyard' and o['name']=='Insect' for o in b.objects.values()),0)
