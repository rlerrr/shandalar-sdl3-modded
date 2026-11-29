"""Ordinary discovery from pinned whole records; no injected test globals."""
from pathlib import Path
from copy import deepcopy
import unittest,sys
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import buyback_remaining_compositions_recipes as m
class BuybackContracts(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  p=m.profiles();cls.oracle={n:v['oracle'] for n,v in (p['sources']|p['witnesses']).items()};cls.rows={n:v['registry'] for n,v in (p['sources']|p['witnesses']|p['runtime_effects']).items()};cls.names={r['csvid']:n for n,r in cls.rows.items()}
 def board(self,c,mode='paid',p=0):return m.trial(c,self.names[c],mode+'_'+str(p),self.rows,self.oracle)
 def test_exact_records_versions_and_scope(self):
  m.validate_witnesses(self.oracle,self.rows)
  for c in m.SOURCES:
   r=self.oracle[self.names[c]];s=m.classify(r,c);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=r['oracle_text'],variants=m.variants(s));m.spec(d,r)
   for version in (True,2.0,'2'):
    with self.assertRaises(ValueError):m.spec(dict(d,version=version),r)
   for field in ('mana_cost','oracle_text','keywords','colors'):
    bad=deepcopy(r);bad[field]='changed' if isinstance(bad[field],str) else ['changed']
    with self.assertRaises(ValueError):m.classify(bad,c)
   with self.assertRaises(ValueError):m.require_variants(s,d['variants']+['invented_0'])
 def test_profile_drift_rejected(self):
  bad=deepcopy(self.rows);bad['Surge Node']['csvid']+=1
  with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,bad)
  bad=deepcopy(self.oracle);bad['Island']['type_line']='changed'
  with self.assertRaises(ValueError):m.validate_witnesses(bad,self.rows)
 def test_paid_physical_return_replay_and_pending_hand(self):
  for c in m.SOURCES:
   b=self.board(c);self.assertEqual(b.objects['source']['zone'],'hand');self.assertEqual(b.steps[0][0],'capture');self.assertEqual(b.steps[-1][0],'assert_recorded_state')
   at=next(i for i,s in enumerate(b.steps) if s[0] in ('cast','cast_response') and s[1]=='source');end=next(i for i in range(at,len(b.steps)) if b.steps[i][0]=='announce_spell' and b.steps[i][1]=='source');pending=b.steps[at:end]
   self.assertTrue(any(s[0]=='assert_card' and s[1]=='source' and s[3]=='in_hand' and s[5]==0 for s in pending));self.assertTrue(any(s[0]=='assert_zone_multiplicity' and s[4]==0 and s[6]==0 and s[7]==c and s[5]==1 for s in pending))
   self.assertTrue(any(s[0]=='bind_hand_copy' and s[1]=='source' for s in b.steps));self.assertFalse({s[0] for s in b.steps}&{'set_life','add_counter','set_tapped','set_x_value','set_storm_count'})
 def test_mana_fee_decline_and_short_are_independent(self):
  for c,fee in ((m.CHANGE,[3,0,0,0,0,0]),(m.CLOCK,[3,0,0,0,0,0]),(m.FANNING,[3,0,0,0,0,0]),(m.EVANGELIZE,[2,0,0,0,0,2]),(m.HAZE,[2,0,0,0,0,0])):
   self.assertEqual(m.classify(self.oracle[self.names[c]],c)['buyback_payment'],fee)
   b=self.board(c,'decline');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.fees()[2],[a+f for a,f in zip(b.fees()[1],fee)])
   b=self.board(c,'short_fee');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertFalse(any(s[0]=='choose_dialog' and s[5]==0 for s in b.steps if s[0]=='choose_dialog' and c!=m.CLOCK))
 def test_counter_preserves_advance_cost_and_prevents_return(self):
  for c in m.SOURCES:
   b=self.board(c,'counter');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['answer']['zone'],'graveyard');self.assertTrue(any(s[0]=='cast_response' for s in b.steps));self.assertEqual(b.pools,[list(m.ZERO),list(m.ZERO)])
   if c==m.FLOOD:self.assertEqual(b.life[0],17);self.assertEqual(b.objects['discard0']['zone'],'graveyard')
   if c==m.SLAUGHTER:self.assertEqual(b.life[0],16);self.assertEqual(b.objects['target']['zone'],'battlefield')
   if c==m.AEONS:self.assertEqual(sum(o['zone']=='graveyard' for r,o in b.objects.items() if r.startswith('island')),3)
 def test_change_real_denial_companion_and_expiry(self):
  b=self.board(m.CHANGE);self.assertEqual([(s[1],s[5]) for s in b.steps if s[0]=='attack'],[('target',0),('companion',1),('target',1)]*2);self.assertEqual(b.life[1],15)
  b=self.board(m.CHANGE,'counter');self.assertEqual(b.life[1],13)
 def test_clock_real_counter_providers_and_suspend(self):
  self.assertEqual(self.board(m.CLOCK).charge['target'],7);self.assertEqual(self.board(m.CLOCK,'remove').charge['target'],5);self.assertEqual(self.board(m.CLOCK,'plus').counters['target'],2)
  for mode in ('suspended_add','suspended_remove'):
   b=self.board(m.CLOCK,mode);self.assertEqual(b.objects['suspended']['zone'],'graveyard');self.assertEqual(b.life[1],17);self.assertIsNone(b.time);self.assertTrue(any(s[0]=='cast' and s[1]=='suspended' and s[5]==0 for s in b.steps));self.assertTrue(any(s[0]=='bind_internal_effect' and s[5]==903 for s in b.steps))
  b=self.board(m.CLOCK,'no_counter');self.assertFalse(any(s[0]=='choose_dialog' and s[5]==1 for s in b.steps));self.assertEqual(b.objects['source']['zone'],'hand')
 def test_real_X_any_target_and_return_recast(self):
  self.assertEqual(self.board(m.FANNING,'zero').life[1],20);self.assertEqual(self.board(m.FANNING,'player').life[1],17);b=self.board(m.FANNING,'walker');self.assertEqual(b.loyalty['target'],1);self.assertTrue(any(s[0]=='cast' and s[1]=='target' for s in b.steps))
  b=self.board(m.FANNING,'recast');self.assertEqual(b.cast_count,2);self.assertEqual(b.damage['target'],4);self.assertEqual(sum(s[0]=='choose_x' and s[5]==2 for s in b.steps),2)
 def test_nonmana_costs_random_homogeneous_and_no_regeneration(self):
  b=self.board(m.FLOOD,'recast');self.assertEqual(b.life[0],14);self.assertTrue(all(b.objects['discard'+str(i)]['zone']=='graveyard' for i in range(2)));self.assertTrue(all(b.objects['discard'+str(i)]['name']=='Forest' for i in range(2)))
  b=self.board(m.SLAUGHTER,'regeneration');self.assertEqual(b.objects['target']['zone'],'graveyard');self.assertEqual(b.pools[1],[0,0,0,1,0,0]);self.assertTrue(any(s[0]=='choose_regeneration' for s in b.steps));self.assertTrue(any(s[0]=='assert_unused_choices' and s[5]==1 for s in b.steps))
  b=self.board(m.SLAUGHTER,'black_only');self.assertTrue(any(s[0]=='cast' and s[5]==0 for s in b.steps));self.assertFalse(any(s[0]=='choose_target' for s in b.steps))
 def test_opponent_choice_true_owner_and_colored_buyback(self):
  b=self.board(m.EVANGELIZE,'choice',1);self.assertTrue(any(s[0]=='choose_target' and s[4]==0 for s in b.steps));self.assertEqual(b.objects['target']['player'],1);self.assertEqual(b.true_owner['target'],0)
  b=self.board(m.EVANGELIZE,'owner_return');self.assertEqual((b.objects['target']['zone'],b.objects['target']['player']),('hand',1));self.assertEqual(b.objects['bounce']['zone'],'graveyard')
  b=self.board(m.EVANGELIZE,'wrong_color_fee');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps))
 def test_natural_storm_countered_cast_and_copies_not_cast(self):
  b=self.board(m.HAZE,'history');self.assertEqual(b.boost['target'],3);self.assertEqual(b.objects['history']['zone'],'graveyard');self.assertTrue(any(s[0]=='cast_response' and s[1]=='history_answer' for s in b.steps))
  b=self.board(m.HAZE,'history_counter');self.assertEqual(b.boost['target'],2);self.assertEqual(b.objects['source']['zone'],'graveyard')
  b=self.board(m.HAZE,'storm_not_cast');self.assertEqual(b.boost['target'],4);self.assertEqual(b.life[1],16);self.assertEqual(b.objects['observer']['zone'],'battlefield')
  self.assertEqual(self.board(m.HAZE,'expiry').boost,{})
 def test_three_Islands_nonbasic_and_actual_turn_scheduler(self):
  b=self.board(m.AEONS,'nonbasic');self.assertEqual(b.objects['island0']['name'],'Volcanic Island');self.assertEqual(sum(o['zone']=='graveyard' for r,o in b.objects.items() if r.startswith('island')),3);self.assertEqual(b.objects['enemy_island']['zone'],'battlefield');self.assertEqual([s[5] for s in b.steps if s[0]=='advance_scheduled_turn'],[0,1]);self.assertEqual(sum(s[0]=='choose_target' and s[1].startswith('island') for s in b.steps),4)
  b=self.board(m.AEONS,'opponent');self.assertEqual([s[5] for s in b.steps if s[0]=='advance_scheduled_turn'],[1,1]);b=self.board(m.AEONS,'normal',1);self.assertEqual([s[5] for s in b.steps if s[0]=='advance_scheduled_turn'],[1,0])
 def test_actual_two_counter_dialogs_and_measured_fourth_land_input(self):
  b=self.board(m.CLOCK,'remove');self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[0,0,1])
  b=self.board(m.CLOCK,'normal');self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[0,0])
  b=self.board(m.AEONS,'nonbasic');self.assertFalse(any(s[0]=='choose_optional_target' for s in b.steps));self.assertEqual([s[1] for s in b.steps if s[0]=='choose_target'],['island0','island1','island2','island3']);self.assertEqual(b.objects['island3']['zone'],'battlefield')
 def test_counter_observer_requires_real_battlefield_provider(self):
  b=self.board(m.CLOCK,'plus');play=next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='target');self.assertFalse(any(s[0]=='assert_counter' and s[1]=='target' for s in b.steps[:play]));self.assertEqual([s[5] for s in b.steps if s[0]=='assert_counter' and s[1]=='target'],[1,1,2])
if __name__=='__main__':unittest.main()

class BuybackFollowerContracts(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  p=m.profiles();cls.oracle={n:v['oracle'] for n,v in (p['sources']|p['witnesses']).items()};cls.rows={n:v['registry'] for n,v in (p['sources']|p['witnesses']|p['runtime_effects']).items()};cls.names={r['csvid']:n for n,r in cls.rows.items()}
 def board(self,c,mode='paid',p=0):return m.trial(c,self.names[c],mode+'_'+str(p),self.rows,self.oracle)
 def test_followers_are_exact_disjoint_and_fee_is_colored(self):
  self.assertEqual(set(m.FOLLOWERS),{3110,1431,8734});self.assertEqual(sum(len(m.VARIANTS[c]) for c in m.FOLLOWERS),38)
  for c,fee in ((m.DANCE,[2,0,0,0,0,0]),(m.REITERATE,[3,0,0,0,0,0]),(m.WURMCALL,[2,0,0,1,0,0])):self.assertEqual(m.classify(self.oracle[self.names[c]],c)['buyback_payment'],fee)
  b=self.board(m.WURMCALL,'wrong_color_fee');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.pools[0],[3,0,0,0,0,0]);self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps))
 def test_topmost_creature_resolution_recheck_and_no_target_selection(self):
  b=self.board(m.DANCE,'topmost');self.assertEqual(b.objects['corpse']['name'],'Hill Giant');self.assertEqual(b.objects['corpse']['zone'],'exile');self.assertEqual(b.objects['lower']['zone'],'graveyard');self.assertEqual(b.objects['noncreature']['zone'],'graveyard');self.assertFalse(any(s[0] in ('choose_target','choose_zone_card') for s in b.steps))
  b=self.board(m.DANCE,'changed_top');self.assertEqual(b.returned,['new_top']);self.assertEqual(b.objects['corpse']['zone'],'graveyard');self.assertEqual(b.objects['new_top']['zone'],'exile');self.assertTrue(any(s[0]=='cast_response' and s[1]=='kill' for s in b.steps))
  for mode in ('empty','foe_only'):
   b=self.board(m.DANCE,mode);self.assertEqual(b.returned,[]);self.assertEqual(b.objects['foe_corpse']['zone'],'graveyard');self.assertEqual(b.objects['source']['zone'],'hand')
 def test_real_haste_next_end_exile_and_fresh_object(self):
  b=self.board(m.DANCE,'paid',1);self.assertTrue(any(s[0]=='attack' and s[1]=='corpse' and s[5]==1 for s in b.steps));self.assertEqual(b.life[0],18);self.assertEqual(b.objects['corpse']['zone'],'exile')
  b=self.board(m.DANCE,'recast');self.assertEqual(b.cast_count,2);self.assertEqual(b.returned,['corpse','lower']);self.assertTrue(all(b.objects[r]['zone']=='exile' for r in b.returned))
  b=self.board(m.DANCE,'fresh_object');self.assertEqual(b.objects['corpse']['zone'],'battlefield');self.assertTrue(any(s[0]=='cast' and s[1]=='bounce' for s in b.steps));self.assertTrue(any(s[0]=='bind_hand_copy' and s[1]=='corpse' for s in b.steps));self.assertTrue(any(s[0]=='cast' and s[1]=='corpse' for s in b.steps))
 def test_copy_actual_pending_types_owners_and_real_targets(self):
  b=self.board(m.REITERATE,'opponent_spell');self.assertEqual(b.true_owner['parent'],1);self.assertEqual(b.life,[17,17]);self.assertEqual(b.objects['parent']['zone'],'graveyard');self.assertTrue(any(s[0]=='cast_response' and s[1]=='source' for s in b.steps))
  b=self.board(m.REITERATE,'new_target');self.assertEqual(b.life,[17,17]);self.assertTrue(any(s[0]=='choose_player' and s[4:6]==(0,0) for s in b.steps))
  b=self.board(m.REITERATE,'sorcery');self.assertEqual(len(b.library[0]),4);self.assertEqual(b.objects['parent']['zone'],'graveyard')
  b=self.board(m.REITERATE,'creature_parent');self.assertEqual(b.objects['source']['zone'],'hand');self.assertEqual(b.objects['parent']['zone'],'battlefield');self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps));self.assertTrue(any(s[0]=='cast_response' and s[5]==0 for s in b.steps))
 def test_copy_not_cast_no_extra_physical_card_and_counter_cost(self):
  b=self.board(m.REITERATE,'cast_event');self.assertEqual(b.life[1],10);self.assertEqual(b.objects['observer']['zone'],'battlefield');self.assertEqual(sum(s[0]=='cast' and s[1]=='parent' for s in b.steps),1);self.assertEqual(sum(s[0]=='cast_response' and s[1]=='source' for s in b.steps),1)
  b=self.board(m.REITERATE,'counter');self.assertEqual(b.life[1],17);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['parent']['zone'],'graveyard');self.assertEqual(b.pools,[list(m.ZERO),list(m.ZERO)])
  b=self.board(m.REITERATE,'recast');self.assertEqual(b.cast_count,2);self.assertEqual(b.life[1],8);self.assertEqual(b.objects['parent2']['zone'],'graveyard')
 def test_true_variable_Wurm_color_type_zero_and_plain_combat(self):
  b=self.board(m.WURMCALL,'three');self.assertEqual(b.wurm_size,{'wurm0':3});self.assertTrue(any(s[0]=='choose_x' and s[5]==3 for s in b.steps));self.assertTrue(any(s[0]=='assert_matching_permanents' and s[3]=='subtype_Wurm' and s[5]==1 for s in b.steps));self.assertTrue(any(s[0]=='assert_matching_permanents' and s[3]=='color' and s[5]==8 for s in b.steps));self.assertTrue(any(s[0]=='assert_matching_permanents' and s[3]=='artifact' and s[5]==0 for s in b.steps))
  b=self.board(m.WURMCALL,'zero');self.assertEqual(b.wurms,[]);self.assertEqual(b.objects['source']['zone'],'hand');self.assertTrue(any(s[0]=='choose_x' and s[5]==0 for s in b.steps))
  b=self.board(m.WURMCALL,'ordinary_wurm');self.assertEqual(b.objects['wurm0']['zone'],'gone');self.assertEqual(b.objects['blocker']['zone'],'battlefield');self.assertEqual(b.damage['blocker'],2);self.assertEqual(b.life[1],20);self.assertEqual([s[5] for s in b.steps if s[0]=='attack'],[0,1])
