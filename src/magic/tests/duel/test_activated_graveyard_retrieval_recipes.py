"""Focused full-record, payment and actual-history retrieval guards."""
from copy import deepcopy
import unittest
import activated_graveyard_retrieval_recipes as m
class RetrievalGuard(unittest.TestCase):
 def setUp(self):
  p=m.profiles();self.o={n:p['oracle'] for n,p in (p['sources']|p['witnesses']).items()};self.r={n:p['registry'] for n,p in (p['sources']|p['witnesses']).items()}
 def board(self,cid,variant):
  n=next(n for n,r in self.r.items() if r['csvid']==cid);return m.trial(cid,n,variant,self.r,self.o)
 def declaration(self,n):
  sh=m.classify(self.o[n],self.r[n]['csvid']);return dict(family=m.FAMILY,version=2,params=sh,oracle_text=self.o[n]['oracle_text'],variants=m.variants(sh))
 def test_complete_records_fail_closed(self):
  for n in m.profiles()['sources']:
   for field,value in [('oracle_text','altered'),('mana_cost','{0}'),('keywords',['Flying'])]:
    rec=deepcopy(self.o[n]);rec[field]=value
    with self.assertRaises(ValueError):m.classify(rec,self.r[n]['csvid'])
 def test_exact_version_and_full_variants(self):
  for n in m.profiles()['sources']:
   for version in (True,2.0,'2',1):
    d=self.declaration(n);d['version']=version
    with self.assertRaises(ValueError):m.spec(d,self.o[n])
   d=self.declaration(n);d['variants'].pop()
   with self.assertRaises(ValueError):m.spec(d,self.o[n])
 def test_actual_tap_cost_source_matures(self):
  for seat in (0,1):
   b=self.board(m.ADVOCATE,'own_'+str(seat));actual=next(i for i,s in enumerate(b.steps) if s[0]=='activate')
   self.assertEqual(sum(s[0]=='advance_turn' for s in b.steps[:actual]),2)
   self.assertTrue(any(s[0]=='assert_counter' and s[5]==0 for s in b.steps[actual:]))
 def test_legal_mismatch_still_pays_cost(self):
  for seat in (0,1):
   b=self.board(m.WISDOM,'nonmatching_'+str(seat))
   self.assertEqual(b.objects['exile_cost']['zone'],'exile');self.assertEqual(b.objects['target']['zone'],'graveyard')
   self.assertEqual(sum(s[0]=='choose_zone_card' for s in b.steps),2)
 def test_gutter_uses_real_loss_before_proxy_activation(self):
  b=self.board(m.GUTTER,'paid_1');prepare=next(i for i,s in enumerate(b.steps) if s[0]=='prepare_graveyard_abilities');history=next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='history');activation=next(i for i,s in enumerate(b.steps) if s[0]=='activate_graveyard')
  self.assertLess(prepare,history);self.assertLess(history,activation)
  self.assertFalse(any(s[0] in ('set_life','reset_death_history') for s in b.steps))
  self.assertIn(('assert_stack','','','',0,1,0,0,0),b.steps[activation:])
 def test_pinned_sources_and_witnesses(self):
  m.validate_witnesses(self.o,self.r);self.assertEqual(len(m.profiles()['sources']),15)
 def test_short_ruin_uses_real_payment_cancel(self):
  b=self.board(m.RUIN,'short_0');mode=next(i for i,s in enumerate(b.steps) if s[0]=='choose_activation_mode');cancel=next(i for i,s in enumerate(b.steps) if s[0]=='choose_cancel_mana');target=next(i for i,s in enumerate(b.steps) if s[0]=='choose_zone_card');actual=next(i for i,s in enumerate(b.steps) if s[0]=='activate')
  self.assertLess(mode,target);self.assertLess(target,cancel);self.assertLess(cancel,actual)
  self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertEqual(b.objects['target']['zone'],'graveyard')
 def test_new_mixed_random_receipts_and_no_identity_choice(self):
  for seat in (0,1):
   b=self.board(m.FENGRAF,'mixed_random_'+str(seat));self.assertEqual(len({b.objects[r]['name'] for r in b.random_refs}),2)
   self.assertFalse(any(s[0]=='choose_zone_card' for s in b.steps));self.assertEqual(sum(s[0]=='assert_hand_graveyard_total' for s in b.steps),2)
 def test_missing_mana_mode_keeps_correct_precondition(self):
  for seat in (0,1):
   b=self.board(m.RESERVOIR,'mana_myr_cast_'+str(seat));required=next(i for i,s in enumerate(b.steps) if s[0]=='require_can_activate');actual=next(i for i,s in enumerate(b.steps) if s[0]=='activate');self.assertLess(required,actual);self.assertEqual(b.steps[required][5],1)
 def test_multani_costs_return_foreign_land_to_owner(self):
  for seat in (0,1):
   b=self.board(m.MULTANI,'foreign_owner_'+str(seat));self.assertEqual(b.objects['land_0']['player'],1-seat);self.assertEqual(b.objects['land_0']['zone'],'hand');self.assertEqual(b.objects['land_1']['player'],seat)


 def test_actual_offered_inputs_and_foe_main_handoff(self):
  for seat in (0,1):
   b=self.board(m.TITAN,'alternate_'+str(seat));self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps))
   self.assertEqual(sum(s[0]=='choose_target' for s in b.steps),3 if seat==0 else 0)
   b=self.board(m.FIELD,'mana_'+str(seat));act=next(i for i,s in enumerate(b.steps) if s[0]=='activate');self.assertEqual(b.steps[act-1],('choose_dialog','','','',seat,0,0,0,0))
   b=self.board(m.NISSA,'emblem_foe_'+str(seat));play=max(i for i,s in enumerate(b.steps) if s[0]=='play_land');self.assertEqual(b.steps[play-1],('turn','','','',1-seat,0,0,0,0));self.assertEqual(b.steps[play-3][0],'advance_turn');self.assertEqual(b.steps[play-2][0],'untap_step')
  for mode in ('mana','wrong_type_mana'):
   b=self.board(m.FOLLY,mode+'_1');act=next(i for i,s in enumerate(b.steps) if s[0]=='activate');self.assertEqual(b.steps[act-1],('choose_dialog','','','',1,0,0,0,0))
  b=self.board(m.SEER,'mana_green_1');act=next(i for i,s in enumerate(b.steps) if s[0]=='activate');self.assertEqual(b.steps[act-1],('choose_color','','','',1,3,0,0,0))

if __name__=='__main__':unittest.main()
