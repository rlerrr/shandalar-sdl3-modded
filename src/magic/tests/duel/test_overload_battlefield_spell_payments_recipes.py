"""Self-contained ordinary-discovery guards for real Overload compositions."""
from pathlib import Path
from copy import deepcopy
import sys,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import overload_battlefield_spell_payments_recipes as m
class OverloadContracts(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  pin=m.profiles();cls.oracle={n:v['oracle'] for n,v in (pin['sources']|pin['witnesses']).items()};cls.rows={n:v['registry'] for n,v in (pin['sources']|pin['witnesses']).items()};cls.rows.update({n:v['registry'] for n,v in pin['runtime_tokens'].items()});cls.names={r['csvid']:n for n,r in cls.rows.items()}
 def board(self,c,mode='normal',p=0):return m.trial(c,self.names[c],mode+'_'+str(p),self.rows,self.oracle)
 def test_exact_whole_record_and_version(self):
  for n,v in m.profiles()['sources'].items():
   s=m.classify(v['oracle'],v['registry']['csvid']);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=v['oracle']['oracle_text'],variants=m.variants(s));m.spec(d,v['oracle'])
   for version in (True,2.0,'2'):
    with self.assertRaises(ValueError):m.spec(dict(d,version=version),v['oracle'])
   for field in ('mana_cost','oracle_text','keywords','type_line'):
    bad=deepcopy(v['oracle']);bad[field]=['Bad'] if field=='keywords' else 'Changed'
    with self.assertRaises(ValueError):m.classify(bad,v['registry']['csvid'])
 def test_all_profiles_and_complete84_scope(self):
  m.validate_witnesses(self.oracle,self.rows);self.assertEqual(sum(len(m.variants(dict(csvid=c))) for c in sorted(m.PILOT_IDS)),84)
  for c in m.SOURCES:
   with self.assertRaises(ValueError):m.require_variants(dict(csvid=c),[])
  bad=deepcopy(self.rows);bad['Elemental']['csvid']+=1
  with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,bad)
 def test_independent_printed_costs(self):
  expected={m.TRICK:([0,0,1,0,1,0],[3,0,1,0,1,0]),m.DRAGON:([1,0,1,0,1,0],[3,0,2,0,2,0]),m.DYNA:([0,0,0,0,1,0],[2,0,0,0,1,0]),m.SPASM:([0,0,0,0,1,0],[0,0,0,0,2,0]),m.PORTAL:([0,0,1,0,1,0],[3,0,1,0,1,0]),m.VANDAL:([0,0,0,0,1,0],[4,0,0,0,1,0])}
  for c,pair in expected.items():
   s=m.classify(self.oracle[self.names[c]],c);self.assertEqual((s['normal_payment'],s['overload_payment']),pair)
 def test_real_normal_target_and_nontargeted_alternative(self):
  for c in m.SOURCES:
   for p in (0,1):
    b=self.board(c,p=p);self.assertFalse(b.overloaded);self.assertEqual([s[1] for s in b.steps if s[0]=='choose_target'],['victim']*(2 if p==0 else 1));self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps))
    b=self.board(c,'overload',p);self.assertTrue(b.overloaded);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[0]);self.assertFalse(any(s[0]=='choose_target' for s in b.steps if s[1]!='victim' or c!=m.DRAGON))
 def test_ai_overload_has_only_protected_normal_candidates(self):
  for c in m.SOURCES:
   b=self.board(c,'overload',1);self.assertTrue(b.protected);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[0])
   if c==m.VANDAL:self.assertEqual(b.objects['abunas']['name'],'Leonin Abunas');self.assertEqual(b.objects['abunas']['player'],0)
   else:
    for r in b.subjects:
     self.assertTrue(set(self.oracle[b.objects[r]['name']]['keywords'])&{'Shroud','Hexproof'})
 def test_empty_overload_is_paid_without_target_or_unoffered_menu(self):
  for c in m.SOURCES:
   for p in (0,1):
    b=self.board(c,'empty_overload',p);self.assertEqual(b.subjects,[]);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertFalse(any(s[0]=='choose_target' for s in b.steps));self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[0] if p==1 else []);self.assertEqual(b.life,[20,20])
 def test_short_payment_is_actual_rejection_with_retained_funds(self):
  for c in m.SOURCES:
   for p in (0,1):
    b=self.board(c,'short',p);self.assertEqual(b.objects['source']['zone'],'hand');self.assertTrue(any(s[0]=='cast' and s[5]==0 for s in b.steps));self.assertFalse(any(s[0] in ('choose_dialog','choose_target','choose_x','announce_spell') for s in b.steps));self.assertEqual(b.pools[p][4],1 if c==m.SPASM else b.fee()[4])
 def test_real_single_and_double_x_requests_and_exact_payment(self):
  for p in (0,1):
   b=self.board(m.SPASM,p=p);self.assertEqual(b.fee(),[1,0,0,0,1,0]);self.assertEqual(b.damage['victim'],1);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_x'],[1]*(2 if p==0 else 1))
   b=self.board(m.SPASM,'overload',p);self.assertEqual(b.fee(),[4,0,0,0,2,0]);self.assertTrue(all(b.damage[r]==2 for r in b.subjects));self.assertNotIn('flyer',b.damage);self.assertNotIn('own',b.damage)
   b=self.board(m.SPASM,'x0',p);self.assertEqual(b.fee(),[0,0,0,0,1,0]);self.assertEqual(b.damage['victim'],0)
 def test_temporary_stat_riders_and_correct_teleportal_oracle(self):
  for p in (0,1):
   self.assertEqual(self.board(m.DYNA,'normal',p).pump,{'victim':(2,0)})
   self.assertEqual(self.board(m.PORTAL,'normal',p).pump,{'victim':(1,0)})
   b=self.board(m.TRICK,'overload',p);self.assertTrue(all(b.pump[r]==(-2,0) for r in b.subjects));self.assertNotIn('own',b.pump)
 def test_dragon_form_real_lost_ability_and_paid_layered_growth(self):
  for p in (0,1):
   b=self.board(m.DRAGON,'normal',p);self.assertEqual(b.forms,['victim']);self.assertTrue(any(s[0]=='can_activate' and s[1]=='victim' and s[5]==0 for s in b.steps));self.assertTrue(any(s[0]=='assert_matching_permanents' and s[3]=='subtype_Dragon' and s[5]==1 for s in b.steps));self.assertTrue(any(s[0]=='assert_card' and s[3]=='color' and s[5]==20 for s in b.steps))
   b=self.board(m.DRAGON,'overload',p);self.assertEqual(b.pump['victim'],(3,3));self.assertTrue(any(s[0]=='cast' and s[1]=='growth' for s in b.steps));self.assertEqual(b.objects['growth']['zone'],'graveyard')
 def test_chemister_attack_requirement_uses_production_and_tapped_exception(self):
  for p in (0,1):
   b=self.board(m.TRICK,'forced_attack',p);ops=[s[0] for s in b.steps];self.assertIn('begin_required_attackers',ops);self.assertTrue(any(s[0]=='can_finish_attackers' and s[5]==0 for s in b.steps));self.assertTrue(any(s[0]=='can_finish_attackers' and s[5]==1 for s in b.steps));self.assertEqual([s[1] for s in b.steps if s[0]=='attack'],['victim','second']);self.assertTrue(any(s[0]=='activate' and s[1]=='icy' for s in b.steps));self.assertTrue(b.tapped['unable']);self.assertTrue(any(s[0]=='assert_card' and s[1]=='unable' and s[3]=='attacking' and s[5]==0 for s in b.steps))
 def test_real_flying_and_unblockability_have_legal_ground_contrast(self):
  for c in (m.DRAGON,m.PORTAL):
   for p in (0,1):
    b=self.board(c,'combat',p);self.assertTrue(any(s[0]=='block' and s[2]=='victim' and s[5]==0 for s in b.steps));self.assertTrue(any(s[0]=='block' and s[2]=='second' and s[5]==1 for s in b.steps));self.assertEqual(b.objects['second']['zone'],'graveyard');self.assertEqual(b.damage['blocker'],1);self.assertEqual(b.life[1-p],16 if c==m.DRAGON else 17)
 def test_vandal_controller_owner_and_indestructible(self):
  for p in (0,1):
   b=self.board(m.VANDAL,'foreign_owner',p);self.assertEqual(b.objects['victim']['zone'],'graveyard');self.assertEqual(b.objects['victim']['player'],p);self.assertEqual(b.objects['own_artifact']['zone'],'battlefield');self.assertEqual(b.objects['nonartifact']['zone'],'battlefield')
   b=self.board(m.VANDAL,'indestructible',p);self.assertEqual(b.objects['victim']['zone'],'battlefield');self.assertEqual(b.objects['second']['zone'],'graveyard')
 def test_counter_does_not_apply_effect_or_refund_and_cleanup_is_real(self):
  for c in m.SOURCES:
   for p in (0,1):
    b=self.board(c,'countered',p);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['counter']['zone'],'graveyard');self.assertEqual(b.forms,[]);self.assertEqual(b.pump,{});self.assertEqual(b.damage,{});self.assertTrue(any(s[0]=='resolve_response' for s in b.steps))
  for c in (m.TRICK,m.DRAGON,m.DYNA,m.PORTAL):
   b=self.board(c,'expiry');self.assertEqual(b.forms,[]);self.assertEqual(b.pump,{});self.assertTrue(any(s[0]=='advance_turn' for s in b.steps))
 def test_pending_raw_and_replay_without_state_injection(self):
  for c in m.SOURCES:
   b=self.board(c);self.assertEqual(b.steps[0][0],'capture');self.assertEqual(b.steps[-1][0],'assert_recorded_state');self.assertFalse({s[0] for s in b.steps}&{'add_counter','set_tapped','set_life','reset_death_history'});self.assertTrue(all(s[5]==0 for s in b.steps if s[0]=='assert_unused_choices'))
   i=next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='source');j=next(j for j,s in enumerate(b.steps[i+1:],i+1) if s[0]=='announce_spell');pending=b.steps[i+1:j];self.assertTrue(any(s[0]=='assert_card' and s[1]=='source' and s[3]=='in_hand' and s[5]==0 for s in pending));self.assertEqual([s[5] for s in pending if s[0]=='assert_zone_multiplicity' and s[4]==0 and s[6]==0 and s[7]==c],[1])
 def test_captured_AI_dialog_precedes_actual_double_X_and_only_enabled_alternative(self):
  total=0
  for c in sorted(m.PILOT_IDS):
   for mode in m.MODES[c]:
    b=self.board(c,mode,1)
    if not b.overloaded or mode=='short':continue
    total+=1;choices=[(i,s) for i,s in enumerate(b.steps) if s[0]=='choose_dialog'];self.assertEqual(len(choices),1);index,step=choices[0];self.assertEqual(step[4:6],(1,0));self.assertTrue(b.protected or mode=='empty_overload');cast=next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='source');self.assertLess(index,cast)
    if c==m.SPASM:self.assertLess(index,next(i for i,s in enumerate(b.steps) if s[0]=='choose_x'))
  self.assertEqual(total,19)
 def test_downsize_independent_printed_cost_and_numeric_targets(self):
  s=m.classify(self.oracle[self.names[m.DOWNSIZE]],m.DOWNSIZE);self.assertEqual(s['normal_payment'],[0,0,1,0,0,0]);self.assertEqual(s['overload_payment'],[2,0,1,0,0,0]);self.assertEqual(set(m.SOURCES)-m.PILOT_IDS,{12707});self.assertEqual(len(m.variants(dict(csvid=m.DOWNSIZE))),14)
  for p in (0,1):
   b=self.board(m.DOWNSIZE,'normal',p);self.assertEqual(b.pump,{'victim':(-4,0)});self.assertNotIn('own',b.pump)
   b=self.board(m.DOWNSIZE,'overload',p);self.assertTrue(all(b.pump[r]==(-4,0) for r in b.subjects));self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[0]);self.assertNotIn('own',b.pump)
   b=self.board(m.DOWNSIZE,'expiry',p);self.assertEqual(b.pump,{})
 def test_downsize_has_no_chemister_attack_requirement(self):
  for p in (0,1):
   b=self.board(m.DOWNSIZE,'no_attack_requirement',p);self.assertEqual(b.current,1-p);self.assertTrue(any(s[0]=='begin_required_attackers' for s in b.steps));self.assertTrue(any(s[0]=='can_finish_attackers' and s[5]==1 for s in b.steps));self.assertFalse(any(s[0]=='attack' for s in b.steps));self.assertTrue(any(s[0]=='assert_card' and s[1]=='victim' and s[3]=='attacking' and s[5]==0 for s in b.steps))
if __name__=='__main__':unittest.main()
