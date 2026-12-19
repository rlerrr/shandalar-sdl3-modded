"""Narrow guards for Oracle identity, payment conservation and real upkeep FIFO."""
from copy import deepcopy
import unittest
import graveyard_and_rebound_spell_payments_recipes as m
class PaymentContracts(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  pins=m.profiles();cls.oracle={n:v['oracle'] for n,v in (pins['sources']|pins['witnesses']).items()};cls.rows={n:v['registry'] for n,v in (pins['sources']|pins['witnesses']).items()};cls.names={v['csvid']:n for n,v in cls.rows.items()}
 def board(self,c,mode,p=0):return m.trial(c,self.names[c],mode+'_'+str(p),self.rows,self.oracle)
 def test_whole_oracle_and_exact_integer_version(self):
  for n,p in m.profiles()['sources'].items():
   s=m.classify(p['oracle'],p['registry']['csvid']);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=p['oracle']['oracle_text'],variants=m.variants(s));m.spec(d,p['oracle'])
   for v in (True,2.0,'2'):
    with self.assertRaises(ValueError):m.spec(dict(d,version=v),p['oracle'])
   for field in ('oracle_text','mana_cost','type_line','keywords'):
    q=deepcopy(p['oracle']);q[field]=[] if field=='keywords' else 'wrong'
    with self.assertRaises(ValueError):m.classify(q,p['registry']['csvid'])
 def test_witness_binding_and_complete_scope(self):
  m.validate_witnesses(self.oracle,self.rows);bad=deepcopy(self.rows);bad['Mountain']['csvid']+=1
  with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,bad)
  for cid in m.SOURCES:
   s=m.classify(self.oracle[self.names[cid]],cid)
   for v in ([],m.variants(s)[:-1],m.variants(s)+['invented_0']):
    with self.assertRaises(ValueError):m.require_variants(s,v)
 def test_real_delve_cost_is_exiled_before_resolution(self):
  for c,amount in ((m.DIG,6),(m.RITE,4),(m.TEMPORAL,8)):
   for p in (0,1):
    b=self.board(c,'delve',p);self.assertEqual(sum(o['zone']=='exile' and r.startswith('grave') for r,o in b.objects.items()),amount)
    cast=next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='source');resolved=next(i for i,s in enumerate(b.steps[cast:],cast) if s[0]=='resolve');self.assertTrue(any(s[0]=='assert_zone_multiplicity' and s[6]==4 and s[7]==self.rows['Mountain']['csvid'] and s[5]==amount for s in b.steps[cast:resolved]));self.assertTrue(any(s[0]=='assert_mana' and s[4]==p and s[8]==2 and s[5]==0 for s in b.steps[cast:resolved]))
 def test_partial_delve_and_opponent_grave_cannot_pay(self):
  for c in (m.DIG,m.RITE,m.TEMPORAL):
   b=self.board(c,'partial');self.assertEqual(sum(r.startswith('grave') and o['zone']=='exile' for r,o in b.objects.items()),2)
  b=self.board(m.DIG,'foreign_grave');self.assertEqual(b.objects['source']['zone'],'hand');self.assertFalse(any(s[0]=='choose_zone_card' for s in b.steps))
 def test_xx_tokens_and_fixed_black_floor(self):
  for mode,n,g in (('paid_one',1,2),('paid_two',2,4),('delve',1,0),('delve_two',2,0),('mixed',2,2),('odd_delve',1,1),('zero',0,0)):
   b=self.board(m.PITS,mode);self.assertEqual(b.tokens,n);self.assertTrue(any(s[0]=='choose_x' and s[5]==g for s in b.steps));self.assertEqual(self.oracle[b.name]['mana_cost'],'{X}{X}{B}{B}{B}{B}')
 def test_counter_preserves_real_exile_cost_and_stops_effect(self):
  for c in (m.DIG,m.PITS,m.RITE,m.TEMPORAL):
   b=self.board(c,'countered');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertTrue(any(s[0]=='cast_response' and s[1]=='counter' for s in b.steps));self.assertFalse(any(s[0]=='choose_target' and s[1]=='source' for s in b.steps));self.assertFalse(any(s[0]=='advance_scheduled_turn' for s in b.steps))
 def test_rite_ownership_and_partial_invalidation(self):
  b=self.board(m.RITE,'foreign_owner');self.assertEqual(b.objects['own']['zone'],'hand');self.assertEqual(b.objects['own']['player'],1)
  b=self.board(m.RITE,'partial_invalid');self.assertEqual(b.objects['own']['zone'],'hand');self.assertEqual(b.objects['foe']['zone'],'hand');self.assertTrue(any(s[0]=='cast_response' and s[1]=='bounce' for s in b.steps))
 def test_rebound_fifo_and_real_upkeep_provenance(self):
  for c in (m.EMERGE,m.STAGGER,m.BLESSED):
   b=self.board(c,'rebound');ops=[s[0] for s in b.steps];first=ops.index('cast');trigger=next(i for i,s in enumerate(b.steps) if s[0]=='choose_trigger');resolved=next(i for i in range(trigger+1,len(ops)) if ops[i]=='resolve');upkeeps=[i for i in range(resolved+1,len(ops)) if ops[i]=='upkeep_step'];due=upkeeps[1]
   self.assertGreater(trigger,first);self.assertLess(trigger,resolved);self.assertFalse(any(s[0]=='assert_unused_choices' for s in b.steps[trigger+1:due]));self.assertEqual(b.objects['source']['zone'],'graveyard')
   for i in upkeeps[:2]:self.assertNotIn('turn',[s[0] for s in b.steps[max(j for j in range(i) if b.steps[j][0]=='untap_step')+1:i]])
 def test_decline_and_no_synthetic_history(self):
  for c in (m.EMERGE,m.STAGGER,m.BLESSED):
   b=self.board(c,'decline');self.assertEqual(b.objects['source']['zone'],'exile');self.assertFalse(any(s[0]=='choose_trigger' for s in b.steps))
  for c in m.SOURCES:
   b=self.board(c,m.MODES[c][0]);ops={s[0] for s in b.steps};self.assertFalse(ops&{'set_life','set_tapped','add_counter','reset_death_history'});self.assertTrue(all(s[5]==0 for s in b.steps if s[0]=='assert_unused_choices'));self.assertEqual(b.steps[0][0],'capture');self.assertEqual(b.steps[-1][0],'assert_recorded_state')
 def test_protection_is_real_color_choice_and_real_paid_damage(self):
  for p in (0,1):
   b=self.board(m.EMERGE,'expiry',p);self.assertTrue(any(s[0]=='choose_color' and s[5]==4 for s in b.steps));self.assertTrue(any(s[0]=='cast' and s[1]=='sweep' for s in b.steps));self.assertTrue(any(s[0]=='can_target_creature' and s[5]==0 for s in b.steps));self.assertTrue(any(s[0]=='can_target_creature' and s[5]==1 for s in b.steps));self.assertEqual(b.damage['first'],3)
 def test_blessed_exact_replacement_and_real_reveal_acks(self):
  b=self.board(m.BLESSED,'rebound');self.assertEqual(b.objects['first']['zone'],'exile');self.assertEqual(b.objects['replacement_1']['zone'],'exile');self.assertEqual(b.shuffles[1],2);self.assertTrue(any(s[0]=='bind_permanent_copy' and s[1]=='replacement_1' for s in b.steps));self.assertTrue(any(s[0]=='choose_zone' and s[4]==0 for s in b.steps));self.assertTrue(any(s[0]=='choose_zone' and s[4]==1 for s in b.steps))
 def test_blessed_shuffles_even_when_only_the_replacement_is_revealed(self):
  b=self.board(m.BLESSED,'short_library')
  self.assertEqual(b.library[1],[])
  self.assertEqual(b.shuffles[1],1)
 def test_dig_mixed_put_to_hand_and_bottom_order(self):
  b=self.board(m.DIG,'mixed_library');self.assertEqual([b.objects[r]['name'] for r in b.library[0]],['Rumbling Baloth','Grizzly Bears','Spellbook','Mountain','Plains','Forest']);self.assertEqual(b.objects['deck_3']['zone'],'hand');self.assertEqual(b.objects['deck_1']['zone'],'hand');self.assertEqual(b.shuffles,[0,0])
 def test_actual_extra_turn_queue_and_printed_eleven(self):
  b=self.board(m.TEMPORAL,'paid',1);self.assertEqual(m.classify(self.oracle[b.name],m.TEMPORAL)['payment'],[8,0,3,0,0,0]);self.assertEqual([s[5] for s in b.steps if s[0]=='advance_scheduled_turn'],[1,0]);self.assertEqual(b.objects['source']['zone'],'exile')

 def test_actual_any_target_planeswalker_loyalty(self):
  for p in (0,1):
   b=self.board(m.STAGGER,'walker',p);self.assertEqual(b.loyalty['walker'],1);self.assertEqual(b.life[1-p],18);self.assertTrue(any(s[0]=='choose_target' and s[1]=='walker' for s in b.steps));self.assertTrue(any(s[0]=='assert_counter' and s[1]=='walker' and s[5]==1 for s in b.steps))

 def test_payment_denial_uses_real_cast_not_raw_callback(self):
  for c,modes in ((m.DIG,('wrong_color','short','foreign_grave')),(m.PITS,('wrong_color',)),(m.RITE,('wrong_color',)),(m.TEMPORAL,('wrong_color','short')),(m.EMERGE,('wrong_color',)),(m.STAGGER,('wrong_color',))):
   for mode in modes:
    for p in (0,1):
     b=self.board(c,mode,p);self.assertFalse(any(s[0]=='can_cast' for s in b.steps));self.assertTrue(any(s[0]=='cast' and s[1]=='source' and s[5]==0 for s in b.steps));self.assertEqual(b.objects['source']['zone'],'hand')
  for c,mode in ((m.RITE,'missing_own'),(m.EMERGE,'foe_only'),(m.BLESSED,'own_only')):
   b=self.board(c,mode);self.assertTrue(any(s[0]=='can_cast' and s[5]==0 for s in b.steps))
 def test_unprotected_bear_really_dies_to_paid_pyroclasm(self):
  for p in (0,1):
   for mode in ('protection','expiry'):
    b=self.board(m.EMERGE,mode,p);self.assertEqual(b.objects['second']['zone'],'graveyard');self.assertEqual(b.objects['first']['zone'],'battlefield');self.assertTrue(any(s[0]=='assert_zone_multiplicity' and s[7]==self.rows['Grizzly Bears']['csvid'] and s[6]==3 and s[5]==1 for s in b.steps))

 def test_follower_discard_is_exact_interchangeable_physical_cards(self):
  for p in (0,1):
   for mode,discarded,left in (('delve',2,1),('short_hand',1,0),('empty_hand',0,0)):
    b=self.board(m.TASIGUR,mode,p);self.assertEqual(sum(o['zone']=='graveyard' and r.startswith('foe_hand') for r,o in b.objects.items()),discarded);self.assertEqual(sum(o['zone']=='hand' and r.startswith('foe_hand') for r,o in b.objects.items()),left);self.assertTrue(any(s[0]=='discard_policy' and s[5]==1 for s in b.steps))
 def test_naga_optional_target_termination_and_real_skip_recovery(self):
  for p in (0,1):
   for mode,n in (('delve',2),('one_target',1),('zero_targets',0)):
    b=self.board(m.NAGA,mode,p);self.assertEqual(sum(s[0]=='choose_target' for s in b.steps),n*(2 if p==0 and mode=='delve' else 1));self.assertEqual(sum(s[0]=='choose_cancel_target' for s in b.steps),int(n<2));self.assertFalse(b.tapped['first']);self.assertFalse(b.tapped['second']);self.assertEqual(sum(s[0]=='untap_step' for s in b.steps),4*(2 if p==0 and mode=='delve' else 1))
 def test_insight_second_draw_recounts_actual_hand_after_land_play(self):
  for p in (0,1):
   b=self.board(m.INSIGHT,'changed_hand',p);self.assertEqual(b.objects['foe_hand0']['zone'],'battlefield');self.assertTrue(any(s[0]=='play_land' and s[1]=='foe_hand0' for s in b.steps));self.assertEqual(sum(o['zone']=='hand' and r.startswith('draw_') for r,o in b.objects.items()),5);self.assertEqual(b.objects['source']['zone'],'graveyard')
 def test_swipe_deathtouch_is_lethal_real_combat_with_nonlethal_power(self):
  for p in (0,1):
   b=self.board(m.SWIPE,'combat',p);self.assertEqual(int(self.oracle['Wall of Stone']['toughness']),8);self.assertEqual(b.boost['first'],(2,0));self.assertEqual(int(self.oracle['Grizzly Bears']['power'])+2,4);self.assertEqual(b.objects['wall']['zone'],'graveyard');self.assertEqual(b.objects['first']['zone'],'battlefield');self.assertTrue(any(s[0]=='combat_damage' for s in b.steps));self.assertEqual(sum(s[0]=='advance_turn' for s in b.steps),2)
 def test_center_keeps_independent_printed_cost_and_real_protection(self):
  for p in (0,1):
   b=self.board(m.CENTER,'protection',p);self.assertEqual(m.classify(self.oracle[b.name],m.CENTER)['payment'],[1,0,0,0,0,1]);self.assertEqual(b.objects['second']['zone'],'graveyard');self.assertTrue(any(s[0]=='choose_color' and s[5]==4 for s in b.steps));self.assertTrue(any(s[0]=='cast' and s[1]=='sweep' for s in b.steps))
 def test_void_returns_true_owner_and_actual_second_noncreature(self):
  for p in (0,1):
   b=self.board(m.VOID,'foreign_owner',p);self.assertEqual(b.objects['first']['player'],p);self.assertEqual(b.objects['first']['zone'],'hand');self.assertEqual(b.objects['second']['player'],1-p);self.assertEqual(b.objects['second']['zone'],'hand');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertTrue(any(s[0]=='choose_target' and s[1]=='second' for s in b.steps))

 def test_insight_recipient_is_automatic_without_unoffered_hint(self):
  for v in m.variants(dict(csvid=m.INSIGHT)):
   mode,p=v.rsplit('_',1);b=self.board(m.INSIGHT,mode,int(p));self.assertFalse(any(s[0]=='choose_player' for s in b.steps));self.assertTrue(all(s[5]==0 for s in b.steps if s[0]=='assert_unused_choices'))
 def test_swipe_two_actual_picker_requests_same_single_effect_target(self):
  for v in m.variants(dict(csvid=m.SWIPE)):
   mode,p=v.rsplit('_',1);p=int(p);b=self.board(m.SWIPE,mode,p);choices=[s[1] for s in b.steps if s[0]=='choose_target' and s[4]==p];factor=2 if p==0 and mode=='rebound' else 1;expected=0 if mode=='wrong_color' else 4 if mode in ('rebound','retarget') else 2;self.assertEqual(len(choices),expected*factor)
   for i in range(0,len(choices),2):self.assertEqual(choices[i],choices[i+1])
