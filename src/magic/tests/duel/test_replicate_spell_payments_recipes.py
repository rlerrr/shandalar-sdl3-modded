"""Ordinary discovery: exact records, real costs/copies and independent riders."""
from pathlib import Path
from copy import deepcopy
import unittest,sys
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import replicate_spell_payments_recipes as m
class ReplicateContracts(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  p=m.profiles();cls.oracle={n:v['oracle'] for n,v in (p['sources']|p['witnesses']).items()};cls.rows={n:v['registry'] for n,v in (p['sources']|p['witnesses']).items()};cls.names={r['csvid']:n for n,r in cls.rows.items()}
 def board(self,c,mode='one',p=0):return m.trial(c,self.names[c],mode+'_'+str(p),self.rows,self.oracle)
 def test_whole_record_and_strict_version(self):
  for n,p in m.profiles()['sources'].items():
   c=p['registry']['csvid'];s=m.classify(p['oracle'],c);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=p['oracle']['oracle_text'],variants=m.variants(s));m.spec(d,p['oracle'])
   for v in (True,2.0,'2'):
    with self.assertRaises(ValueError):m.spec(dict(d,version=v),p['oracle'])
   for k in ('mana_cost','oracle_text','keywords','colors'):
    bad=deepcopy(p['oracle']);bad[k]='changed' if isinstance(bad[k],str) else ['bad']
    with self.assertRaises(ValueError):m.classify(bad,c)
 def test_profile_and_fail_closed_scope(self):
  m.validate_witnesses(self.oracle,self.rows);self.assertEqual(sum(len(m.VARIANTS[c]) for c in m.PILOT_IDS),52)
  for c in m.SOURCES:
   with self.assertRaises(ValueError):m.require_variants(dict(csvid=c),m.variants(dict(csvid=c))+['injected_0'])
  bad=deepcopy(self.rows);bad['Grizzly Bears']['csvid']+=1
  with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,bad)
 def test_independent_printed_and_incremental_costs(self):
  fees={m.LEAP:[0,0,1,0,1,0],m.MIMEO:[3,0,1,0,0,0],m.PYRO:[1,0,0,0,1,0],m.SPREE:[0,0,0,0,1,0]}
  for c,cost in fees.items():
   s=m.classify(self.oracle[self.names[c]],c);self.assertEqual(s['payment'],cost);self.assertEqual(s['replicate_payment'],cost)
   for n,mode in ((0,'normal'),(1,'one'),(2,'two')):
    b=self.board(c,mode);self.assertEqual(b.reps,n);self.assertEqual(len(b.effects),n+1);self.assertEqual(b.pools,[list(m.ZERO),list(m.ZERO)])
 def test_actual_stop_with_affordable_another_payment(self):
  for c in m.SOURCES:
   b=self.board(c,'stop');self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[0,1]);self.assertEqual(b.pools[0],m.classify(self.oracle[self.names[c]],c)['replicate_payment']);self.assertEqual(b.reps,1)
 def test_no_unoffered_stop_or_wrong_color_fee_plan(self):
  for c in m.SOURCES:
   for mode in ('normal','wrong_fee'):
    b=self.board(c,mode);self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps));self.assertEqual(b.reps,0);self.assertEqual(len(b.effects),1);self.assertEqual(b.objects['source']['zone'],'graveyard')
   b=self.board(c,'one',1);self.assertTrue(all(s[4]==1 for s in b.steps if s[0]=='choose_dialog'));self.assertTrue(any(s[0]=='cast' and s[5]==1 for s in b.steps))
 def test_real_original_counter_does_not_refund_or_undo_resolved_copy(self):
  for c in m.SOURCES:
   b=self.board(c,'counter');self.assertEqual(b.reps,1);self.assertEqual(b.effects,[dict(target=b.copy_targets[0],copied=True)]);self.assertTrue(any(s[0]=='cast_response' and s[1]=='answer' for s in b.steps));self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['answer']['zone'],'graveyard')
 def test_copies_not_cast_with_real_paid_Guttersnipe(self):
  for c in m.SOURCES:
   b=self.board(c,'cast_event');self.assertEqual(b.life[1],18);self.assertEqual(b.objects['observer']['zone'],'battlefield');self.assertEqual(len(b.effects),2);self.assertTrue(any(s[0]=='cast' and s[1]=='observer' for s in b.steps));self.assertEqual(sum(s[0]=='cast' and s[1]=='source' for s in b.steps),1)
 def test_physical_source_pending_and_replay(self):
  for c in m.SOURCES:
   b=self.board(c);self.assertEqual(b.steps[0][0],'capture');self.assertEqual(b.steps[-1][0],'assert_recorded_state');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertFalse({s[0] for s in b.steps}&{'add_counter','set_tapped','set_life','bind_internal_effect'});self.assertTrue(any(s[0]=='assert_card' and s[1]=='source' and s[3]=='in_hand' and s[5]==0 for s in b.steps))
 def test_stat_stack_real_keywords_and_cleanup(self):
  b=self.board(m.LEAP);self.assertEqual(b.boost['target'],2);self.assertEqual(self.oracle['Grizzly Bears']['power'],'2')
  b=self.board(m.LEAP,'first_strike');self.assertEqual(b.objects['blocker']['name'],'Air Elemental');self.assertEqual(b.objects['blocker']['zone'],'graveyard');self.assertEqual(b.objects['target']['zone'],'battlefield');self.assertEqual(b.damage.get('target',0),0)
  b=self.board(m.LEAP,'flight');self.assertEqual(b.life[1],16);self.assertTrue(any(s[0]=='block' and s[5]==0 for s in b.steps))
  b=self.board(m.LEAP,'expiry');self.assertEqual(b.boost,{});self.assertTrue(any(s[0]=='advance_turn' for s in b.steps))
 def test_any_target_creature_player_self_and_paid_walker(self):
  b=self.board(m.PYRO,'two');self.assertEqual(b.damage['target'],3);self.assertEqual(self.oracle['Armored Cancrix']['toughness'],'5')
  b=self.board(m.PYRO,'player');self.assertEqual(b.life,[20,18]);b=self.board(m.PYRO,'new_target');self.assertEqual(b.life,[19,20]);self.assertEqual(b.damage['target'],1)
  b=self.board(m.PYRO,'walker');self.assertEqual(b.loyalty['target'],1);self.assertTrue(any(s[0]=='cast' and s[1]=='target' for s in b.steps));self.assertTrue(any(s[0]=='turn' and s[4]==1 for s in b.steps))
 def test_distinct_artifacts_indestructible_and_artifact_creature(self):
  b=self.board(m.SPREE,'two');self.assertTrue(all(b.objects[r]['zone']=='graveyard' for r in ('target','copy0','copy1')))
  b=self.board(m.SPREE,'indestructible');self.assertEqual(b.objects['target']['zone'],'battlefield');self.assertEqual(len(b.effects),2)
  b=self.board(m.SPREE,'artifact_creature');self.assertEqual(b.objects['target']['name'],'Memnite');self.assertEqual(b.objects['target']['zone'],'graveyard');self.assertEqual(b.objects['copy0']['name'],'Ornithopter')
 def test_same_name_opponent_library_owner_shuffle_and_not_cast(self):
  b=self.board(m.MIMEO);self.assertEqual(b.shuffles,[0,2]);self.assertEqual(len(b.transfers),2);self.assertTrue(all(b.objects[r]['player']==0 and b.true_owner[r]==1 for r in b.transfers));self.assertFalse(b.ordered[1])
  b=self.board(m.MIMEO,'owner_return');self.assertEqual(b.objects[b.transfers[0]]['zone'],'hand');self.assertEqual(b.objects[b.transfers[0]]['player'],1)
  b=self.board(m.MIMEO,'put_not_cast');self.assertEqual(len(b.library[0]),12);self.assertEqual(b.objects['observer']['name'],'Beast Whisperer');self.assertFalse(any(s[0]=='cast' and s[1].startswith('match') for s in b.steps))
 def test_real_optional_search_and_wrong_library_match(self):
  for mode in ('decline_search','own_library_only'):
   b=self.board(m.MIMEO,mode);self.assertEqual(b.transfers,[]);self.assertEqual(b.shuffles,[0,1]);self.assertTrue(any(s[0]=='choose_zone' and s[5]==-1 for s in b.steps))
  b=self.board(m.MIMEO,'own_library_only');self.assertTrue(all(b.objects[r]['player']==0 and b.objects[r]['zone']=='library' for r in b.match_refs))
 def test_untargeted_follower_printed_fee_and_actual_copied_draw_counts(self):
  shape=m.classify(self.oracle[self.names[m.TRAIN]],m.TRAIN);self.assertEqual(shape['payment'],[1,0,1,0,0,0]);self.assertEqual(shape['replicate_payment'],[1,0,1,0,0,0])
  for mode,n in (('normal',1),('one',2),('two',3),('three',4)):
   b=self.board(m.TRAIN,mode);self.assertEqual(len(b.effects),n);self.assertEqual(len(b.library[0]),12-n);self.assertFalse(any(s[0] in ('choose_target','choose_player') for s in b.steps));self.assertEqual(b.objects['source']['zone'],'graveyard')
 def test_follower_exact_library_and_counter_are_real_boundaries(self):
  b=self.board(m.TRAIN,'exact_library');self.assertEqual(len(b.effects),2);self.assertEqual(b.library[0],[]);self.assertEqual(len(b.library[1]),12);self.assertFalse(any(s[0]=='resolve_duel_result' for s in b.steps))
  b=self.board(m.TRAIN,'counter');self.assertEqual(len(b.effects),1);self.assertEqual(len(b.library[0]),11);self.assertEqual(b.objects['answer']['zone'],'graveyard')
 def test_follower_short_optional_fee_vs_unpayable_base_colored_requirement(self):
  b=self.board(m.TRAIN,'short_fee');self.assertEqual(b.reps,0);self.assertEqual(len(b.effects),1);self.assertEqual(b.pools[0],[0,0,1,0,0,0]);self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps))
  b=self.board(m.TRAIN,'wrong_base');self.assertEqual(b.objects['source']['zone'],'hand');self.assertEqual(b.effects,[]);self.assertEqual(b.pools[0],[2,0,0,0,0,0]);self.assertTrue(any(s[0]=='cast' and s[5]==0 for s in b.steps));self.assertFalse(any(s[0]=='announce_spell' for s in b.steps))
if __name__=='__main__':unittest.main()
