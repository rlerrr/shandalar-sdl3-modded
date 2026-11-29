"""Independent whole-record, cost/lifetime and true death reward contracts."""
from copy import deepcopy
import unittest
import death_event_reward_riders_recipes as m
def inputs():
 p=m.profiles();rows={n:v['registry'] for role in ('sources','witnesses','tokens') for n,v in p[role].items()};oracle={n:v['oracle'] for role in ('sources','witnesses') for n,v in p[role].items()};return rows,oracle
def board(c,mode,p=0):
 rows,oracle=inputs();n=next(n for n,v in m.profiles()['sources'].items() if v['registry']['csvid']==c);b=m.Board(c,n,mode,p,rows,oracle);b.run();return b
class Guards(unittest.TestCase):
 def test_whole_records_and_closed_explicit_variant_contract(self):
  for n,p in m.profiles()['sources'].items():
   o=p['oracle'];c=p['registry']['csvid'];shape=m.classify(o,c);d=dict(family=m.FAMILY,version=2,params=shape,oracle_text=o['oracle_text'],variants=m.variants(shape));m.spec(d,o)
   for k,v in (('family','wrong'),('version',True),('variants',[]),('variants',['fake_0']),('variants',[d['variants'][0]]*2)):
    bad=deepcopy(d);bad[k]=v
    with self.assertRaises(ValueError):m.spec(bad,o)
   bad=deepcopy(o);bad['oracle_text']+=' Changed'
   with self.assertRaises(ValueError):m.classify(bad,c)
 def test_every_source_is_paid_and_no_fixture_counter_or_history_mutation(self):
  for c,modes in m.MODES.items():
   if c in m.FOLLOWER_MODES:continue
   for mode in modes:
    for p in (0,1):
     b=board(c,mode,p);self.assertEqual(next(z for r,_,z,_,_ in b.setup if r=='source'),0)
     self.assertTrue(any(s[0]=='cast' and s[1]=='source' for s in b.steps));self.assertEqual(len(b.setup),len({r for r,*_ in b.setup}))
     self.assertFalse(any(s[0] in ('set_counter','dispatch_event','reset_death_history') for s in b.steps));self.assertTrue(all(s in (0,8) for *_,s in b.setup))
 def test_power_lki_and_toughness_lki_are_independent(self):
  life=board(m.BURIAL,'toughness_lki');counter=board(m.PRESENCE,'power_lki')
  self.assertEqual(life.life[life.owner],25);self.assertEqual(counter.plus['recipient'],4)
  self.assertTrue(any(s[0]=='cast' and s[1]=='growth' for s in life.steps));self.assertEqual(counter.oracle['Wirewood Elf']['power'],'1');self.assertEqual(counter.oracle['Wirewood Elf']['toughness'],'2')
 def test_temporary_first_strike_composes_with_second_creature_death(self):
  b=board(m.ALTAC,'first_strike');self.assertEqual(b.altac,2);self.assertEqual(b.stats('source'),(6,1));self.assertEqual(b.objects['blocker']['zone'],'graveyard');self.assertEqual(b.life[b.foe],20)
  s=b.steps;attack=next(i for i,x in enumerate(s) if x[0]=='attack');self.assertEqual(s[attack+1][0],'require_card');self.assertFalse(any(x[0]=='advance_turn' for x in s[:attack]))
  e=board(m.ALTAC,'expiry');self.assertEqual(e.altac,0)
 def test_real_token_creators_and_negative_token_filters(self):
  for c in (m.BURIAL,m.REAPER,m.OGRE,m.QUEST,m.JUDITH):
   b=board(c,'token_death');self.assertTrue(any(s[0]=='cast' and s[1]=='factory' for s in b.steps));self.assertFalse(any(i in (18746,18806,18861) for _,_,_,i,_ in b.setup));self.assertEqual(b.objects['goblin_0']['zone'],'ceased')
  self.assertEqual(board(m.REAPER,'token_death').life[0],20);self.assertEqual(board(m.QUEST,'token_death').quest,1)
 def test_atomic_twin_tokens_are_both_present_before_first_bind(self):
  for c in (m.BURIAL,m.REAPER,m.OGRE,m.QUEST,m.JUDITH):
   for owner in (0,1):
    b=board(c,'token_death',owner);s=b.steps;first=next(i for i,x in enumerate(s) if x[0]=='bind_permanent_copy' and x[1]=='goblin_0');second=next(i for i,x in enumerate(s) if x[0]=='bind_permanent_copy' and x[1]=='goblin_1')
    for i in (first,second):self.assertEqual(s[i-2][0],'assert_zone_multiplicity');self.assertEqual(s[i-2][5],2)
    self.assertEqual(s[first][7],0);self.assertEqual(s[second][7],1)
 def test_quest_cost_follows_three_real_deaths(self):
  b=board(m.QUEST,'three_activate');s=b.steps;a=next(i for i,x in enumerate(s) if x[0]=='activate' and x[1]=='source')
  self.assertEqual(sum(x[0]=='cast' and x[1].startswith('kill_') for x in s[:a]),3);self.assertTrue(any(x[0]=='assert_counter' and x[3]=='quest' and x[5]==3 for x in s[:a]))
  self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.token_meta['giant'],dict(power=5,toughness=5,color=2))
 def test_skullclamp_zero_toughness_is_real_paid_equip_and_draw_two(self):
  b=board(m.CLAMP,'zero_toughness');self.assertEqual(b.objects['victim']['zone'],'graveyard');self.assertEqual(len(b.library[b.owner]),2);self.assertTrue(any(s[0]=='activate' and s[1]=='source' for s in b.steps));self.assertFalse(any(s[0]=='cast' and s[1]=='kill_1' for s in b.steps))
 def test_source_death_and_mandatory_damage_draw_are_retained(self):
  b=board(m.REAPER,'source_death',1);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.life[1],19);self.assertEqual(len(b.library[1]),3)
  j=board(m.JUDITH,'source_death');self.assertEqual(j.life[j.foe],19);self.assertEqual(j.stats('victim'),(1,2))
 def test_judith_real_planeswalker_target_and_lord_scope(self):
  b=board(m.JUDITH,'planeswalker');s=b.steps;self.assertTrue(any(x[0]=='cast' and x[1]=='walker' for x in s));self.assertTrue(any(x[0]=='choose_target' and x[1]=='walker' for x in s));self.assertTrue(any(x[0]=='assert_counter' and x[1]=='walker' and x[3]=='loyalty' and x[5]==2 for x in s));self.assertEqual(b.stats('enemy'),(2,2))
 def test_replay_keeps_actual_actions_receipts_and_choice_clearing(self):
  for c in m.MODES:
   b=board(c,'replay');s=b.steps;a=next(i for i,x in enumerate(s) if x[0]=='capture');z=next(i for i,x in enumerate(s) if x[0]=='record_state');r=next(i for i,x in enumerate(s) if x[0]=='restore')
   self.assertEqual(s[a+1:z],s[r+1:-1]);self.assertEqual(s[-1][0],'assert_recorded_state')
  b=board(m.OGRE,'own_death');s=b.steps;bind=next(i for i,x in enumerate(s) if x[0]=='bind_permanent_copy');self.assertEqual(s[bind-1][0],'assert_unused_choices')
 def test_decline_is_human_only_and_does_not_queue_phantom_trigger(self):
  for c in (m.OGRE,m.QUEST):
   b=board(c,'decline');self.assertFalse(any(s[0]=='choose_trigger_source' for s in b.steps));self.assertIn('decline_0',m.variants(m.parameters(b.oracle[b.name],c)));self.assertNotIn('decline_1',m.variants(m.parameters(b.oracle[b.name],c)))
 def test_frozen_followers_all_have_paid_sources_real_actions_and_closed_variants(self):
  self.assertEqual(len(m.FOLLOWER_MODES),41);self.assertEqual(len(m.MODES),49)
  for c,modes in m.FOLLOWER_MODES.items():
   for mode in modes:
    for owner in (0,1):
     b=board(c,mode,owner);self.assertEqual(next(z for r,p,z,*_ in b.setup if r=='source'),0)
     self.assertTrue(any(s[0]=='cast' and s[1]=='source' and s[5]==1 for s in b.steps));self.assertEqual(len(b.setup),len({r for r,*_ in b.setup}))
     self.assertFalse(any(s[0] in ('set_counter','dispatch_event','reset_death_history') for s in b.steps))
     self.assertTrue(any(s[0] in ('cast','activate','combat_damage','cleanup') for s in b.steps))
 def test_new_ai_costs_constrain_real_eligible_creatures_instead_of_forcing_identity(self):
  for owner in (0,1):
   b=board(8146,'activation',owner);self.assertTrue(any(s[0]=='activate' and s[1]=='source' for s in b.steps))
   self.assertEqual(b.objects['source']['zone'],'graveyard' if owner==1 else 'battlefield');self.assertEqual(b.objects['target']['zone'],'exile')
   self.assertEqual(board(8146,'short_cost',owner).objects['source']['zone'],'battlefield')
   y=board(16831,'indestructible',owner);self.assertEqual(y.objects['victim']['zone'],'hand');self.assertEqual(y.objects['fodder']['zone'],'graveyard');self.assertEqual(y.objects['source']['zone'],'battlefield')
 def test_blowfly_uses_real_counter_entry_and_then_independent_death(self):
  b=board(9485,'countered');self.assertTrue(any(s[0]=='cast' and s[1]=='clasp' for s in b.steps));self.assertEqual(b.minus['victim'],1);self.assertEqual(b.minus['recipient'],1)
  self.assertEqual(board(9485,'uncountered').minus.get('recipient',0),0)
 def test_real_pelt_threshold_includes_entry_death_comparison_and_trample(self):
  self.assertEqual(board(19454,'equal_death').plus.get('source',0),0);self.assertEqual(board(19454,'greater_death').plus['source'],1);self.assertEqual(board(19454,'greater_entry').plus['source'],1)
  b=board(19454,'trample');self.assertEqual(b.plus['source'],3);self.assertEqual(b.stats('source'),(4,4));self.assertEqual(b.life[b.foe],17)
  self.assertEqual(sum(s[0]=='cast' and s[1].startswith('growth') for s in b.steps),3)
 def test_exact_improvise_and_printed_five_mana_alternative(self):
  b=board(16800,'improvise',1);self.assertTrue(all(b.tapped['improvise'+str(i)]==1 for i in range(4)));self.assertEqual(b.tapped['foreign_artifact'],0)
  self.assertEqual(sum(s[0]=='choose_target' and s[1].startswith('improvise') for s in b.steps),4)
  normal=board(16800,'own_death');self.assertTrue(any(s[0]=='choose_dialog' and s[5]==1 for s in normal.steps))
 def test_real_lki_mark_and_corpse_change_without_mutating_counters(self):
  b=board(11869,'toughness_lki');self.assertTrue(b.marked);self.assertEqual(b.life[b.owner],30)
  s=b.steps;damage=next(i for i,x in enumerate(s) if x[0]=='combat_damage');grow=next(i for i,x in enumerate(s) if x[0]=='cast' and x[1]=='growth');kill=next(i for i,x in enumerate(s) if x[0]=='cast' and x[1]=='kill')
  self.assertLess(damage,grow);self.assertLess(grow,kill);self.assertEqual(b.objects['blocker']['zone'],'graveyard')
 def test_jar_remove_all_observed_by_real_second_activation_not_a_counter_setter(self):
  b=board(12221,'repeat_activation');self.assertEqual(sum(s[0]=='activate' and s[1]=='source' for s in b.steps),2);self.assertEqual(b.eyeballs,0);self.assertEqual(len(b.library[b.owner]),3)
  self.assertEqual(sum(s[0]=='choose_zone_card' for s in b.steps),1);self.assertTrue(any(s[0]=='cast' and s[1]=='untap' for s in b.steps))
 def test_creator_counts_and_dynamic_scope_use_real_created_objects(self):
  e=board(18194,'power_lki');self.assertEqual(len(e.tokens),4);self.assertEqual(e.objects['source']['zone'],'graveyard');self.assertTrue(all(t['color']==32 and t['power']==t['toughness']==1 for t in e.tokens.values()))
  g=board(11978,'repeat');self.assertEqual(g.slime,2);self.assertTrue(all(g.stats(r)==(2,2) for r in g.tokens))
  v=board(13243,'live_count');self.assertEqual(v.stats('token0'),(2,2));self.assertEqual(v.objects['victim']['zone'],'graveyard')

 def test_real_basic_land_search_choice_is_planned_for_both_actors(self):
  for mode in ('search','own_search'):
   for owner in (0,1):
    b=board(14145,mode,owner);searcher=owner if mode=='own_search' else 1-owner
    choices=[s for s in b.steps if s[0]=='choose_zone_card'];self.assertEqual(len(choices),1);self.assertEqual(choices[0][4],searcher);self.assertEqual(choices[0][5],b.rows['Forest']['csvid'])
    self.assertEqual(b.objects['found']['zone'],'battlefield');self.assertEqual(b.tapped['found'],1)

 def test_searched_land_uses_rebound_battlefield_identity_before_card_receipts(self):
  for mode in ('search','own_search'):
   for owner in (0,1):
    b=board(14145,mode,owner);s=b.steps;bind=next(i for i,x in enumerate(s) if x[0]=='bind_permanent_copy' and x[1]=='found');checks=[i for i,x in enumerate(s) if x[0]=='assert_card' and x[1]=='found'];self.assertTrue(checks);self.assertTrue(all(i>bind for i in checks));self.assertEqual(s[bind][4],owner if mode=='own_search' else 1-owner)

 def test_last_creature_carrier_is_real_paid_red_spell_after_cleanup(self):
  for owner in (0,1):
   b=board(5832,'last_creature',owner);s=b.steps;cleanup=[i for i,x in enumerate(s) if x[0]=='cleanup'];self.assertEqual(len(cleanup),1);i=cleanup[0]
   cast=next(j for j,x in enumerate(s) if x[0]=='cast' and x[1]=='carrier');self.assertGreater(cast,i);self.assertEqual(b.objects['carrier']['zone'],'graveyard');self.assertTrue(any(r=='carrier' and z==0 and c==b.rows['Shock']['csvid'] for r,p,z,c,flags in b.setup))
   self.assertEqual(b.life[owner],19);self.assertEqual(b.life[1-owner],17);self.assertEqual(b.oracle['Shock']['mana_cost'],'{R}')
   self.assertTrue(any(x[0]=='set_mana' and x[4]==owner and x[8]==4 and x[5]==1 for x in s[i:cast]));self.assertTrue(any(x[0]=='choose_player' and x[4]==owner and x[5]==1-owner for x in s[i:cast]));self.assertFalse(any(x[0]=='turn' for x in s[i:]))
   self.assertFalse(any(x[0]=='assert_life' for x in s[i:cast]));self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertFalse(any(b.alive(r) and b.creature(r) for r in b.objects));self.assertEqual(b.wallet,[[0]*6,[0]*6])
