"""Focused full-record guards and independent cost/lifecycle conservation."""
from copy import deepcopy
import unittest
import graveyard_alternative_spell_payments_recipes as m
class GravePaymentContracts(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  pins=m.profiles();cls.oracle={n:v['oracle'] for n,v in (pins['sources']|pins['witnesses']).items()};cls.rows={n:v['registry'] for n,v in (pins['sources']|pins['witnesses']).items()};cls.rows.update({n:v['registry'] for n,v in pins['runtime_tokens'].items()});cls.names={r['csvid']:n for n,r in cls.rows.items()}
 def board(self,cid,mode='grave',p=0):return m.trial(cid,self.names[cid],mode+'_'+str(p),self.rows,self.oracle)
 def test_exact_whole_record_and_strict_version(self):
  for n,p in m.profiles()['sources'].items():
   cid=p['registry']['csvid'];s=m.classify(p['oracle'],cid);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=p['oracle']['oracle_text'],variants=m.variants(s));m.spec(d,p['oracle'])
   for v in (True,2.0,'2'):
    with self.assertRaises(ValueError):m.spec(dict(d,version=v),p['oracle'])
   for field in ('oracle_text','type_line','mana_cost','keywords'):
    bad=deepcopy(p['oracle']);bad[field]=[] if field=='keywords' else 'wrong'
    with self.assertRaises(ValueError):m.classify(bad,cid)
 def test_exact_source_witness_runtime_and_variant_bindings(self):
  m.validate_witnesses(self.oracle,self.rows);bad=deepcopy(self.rows);bad['Elemental Cat']['csvid']+=1
  with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,bad)
  for c in m.SOURCES:
   s=dict(csvid=c)
   for v in ([],m.variants(s)[:-1],m.variants(s)+['invented_0']):
    with self.assertRaises(ValueError):m.require_variants(s,v)
 def test_real_sacrifice_cost_and_distinct_native_naming_inputs(self):
  for p in (0,1):
   b=self.board(m.THERAPY,p=p);self.assertEqual(b.objects['fodder']['zone'],'graveyard');self.assertEqual(b.objects['source']['zone'],'exile');self.assertEqual(sum(o['zone']=='graveyard' and r.startswith('named_hand') for r,o in b.objects.items()),2)
   self.assertTrue(any(s[0]==('choose_card_name' if p==0 else 'choose_zone_card') and s[5]==self.rows['Grizzly Bears']['csvid'] for s in b.steps));self.assertFalse(any(s[0]=='choose_zone' for s in b.steps))
 def test_conflagrate_variable_payment_not_invented_x(self):
  for p in (0,1):
   b=self.board(m.CONFLAG,p=p);self.assertEqual(b.fee(),[0,0,0,0,2,0]);self.assertEqual(sum(o['zone']=='graveyard' and r.startswith('payment') for r,o in b.objects.items()),2);self.assertEqual(b.life[1-p],18);self.assertFalse(any(s[0]=='choose_x' for s in b.steps))
   b=self.board(m.CONFLAG,'hand',p);self.assertEqual(b.fee(),[4,0,0,0,1,0]);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.life[1-p],18)
 def test_firecat_actual_typed_land_cost_haste_and_eot(self):
  self.assertIn('Mountain',self.oracle['Volcanic Island']['type_line'])
  for p in (0,1):
   b=self.board(m.FIRECAT,'typed_mountain',p);self.assertEqual(b.objects['mountain0']['zone'],'graveyard');self.assertEqual(b.objects['wrong_land']['zone'],'battlefield');self.assertEqual(b.objects['foreign_land']['zone'],'battlefield');self.assertTrue(all(b.objects[r]['zone']=='ceased' for r in b.dynamic))
   b=self.board(m.FIRECAT,'haste',p);self.assertTrue(any(s[0]=='attack' and s[5]==1 for s in b.steps));self.assertEqual(b.life[1-p],19);self.assertTrue(any(s[0]=='advance_turn' for s in b.steps))
 def test_flash_of_insight_cost_excludes_self_and_foe_cards(self):
  for p in (0,1):
   b=self.board(m.INSIGHT,'two_blue',p);self.assertEqual(b.objects['source']['zone'],'exile');self.assertEqual(sum(r.startswith('blue') and o['zone']=='exile' for r,o in b.objects.items()),2);self.assertEqual(b.objects['foreign_blue']['zone'],'graveyard');self.assertEqual(b.objects['wrong_grave']['zone'],'graveyard');self.assertEqual(sum(r.startswith('deck_') and o['zone']=='hand' for r,o in b.objects.items()),1)
 def test_put_hand_has_actual_paid_draw_replacement_observer(self):
  for p in (0,1):
   b=self.board(m.INSIGHT,'put_not_draw',p);self.assertEqual(b.objects['archive']['zone'],'battlefield');self.assertTrue(any(s[0]=='cast' and s[1]=='archive' for s in b.steps));self.assertEqual(sum(r.startswith('deck_') and o['zone']=='hand' for r,o in b.objects.items()),1);self.assertEqual(len(b.library[p]),4)
 def test_strands_real_fresh_creature_tap_cost_and_expiry(self):
  for p in (0,1):
   b=self.board(m.STRANDS,'fresh_tapper',p);self.assertTrue(any(s[0]=='cast' and s[1]=='tapper' for s in b.steps));self.assertTrue(any(s[0]=='assert_card' and s[1]=='tapper' and s[3]=='sick' and s[5]==1 for s in b.steps));self.assertTrue(b.tapped['tapper']);self.assertEqual(b.life,[20,20])
   b=self.board(m.STRANDS,'expiry',p);self.assertEqual(b.life[p],17);self.assertEqual(b.life[1-p],20)
 def test_retrace_is_actual_native_menu_and_source_remains_repeatable(self):
  for p in (0,1):
   b=self.board(m.SKY,'repeat',p);self.assertEqual(sum(s[0]=='activate' and s[1]=='rules' and s[5]==1 for s in b.steps),2);self.assertFalse(any(s[0]=='cast_graveyard' for s in b.steps));self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(sum(r.startswith('payment') and o['zone']=='graveyard' for r,o in b.objects.items()),2);self.assertEqual(len(b.dynamic),2)
 def test_jumpstart_damage_counts_actual_cost_and_own_zones(self):
  for p in (0,1):
   b=self.board(m.BEACON,'grave',p);self.assertEqual(b.damage['victim'],3);self.assertEqual(b.objects['source']['zone'],'exile');self.assertEqual(b.objects['payment0']['zone'],'graveyard');self.assertTrue(any(s[0]=='bind_internal_effect' and s[5]==24922 for s in b.steps))
   b=self.board(m.BEACON,'discard_spell',p);self.assertEqual(b.objects['victim']['zone'],'graveyard');self.assertEqual(b.objects['payment0']['name'],'Lightning Bolt')
   b=self.board(m.BEACON,'foreign_zones',p);self.assertEqual(b.damage['victim'],3)
 def test_real_permission_grant_actual_colored_fee_and_cleanup(self):
  for p in (0,1):
   b=self.board(m.RECOUP,'cast_granted',p);self.assertTrue(any(s[0]=='bind_internal_effect' and s[1]=='permission' and s[5]==902 for s in b.steps));self.assertTrue(any(s[0]=='activate' and s[1]=='permission' for s in b.steps));self.assertEqual(b.objects['granted']['zone'],'exile');self.assertEqual(len(b.library[p]),6)
   b=self.board(m.RECOUP,'expired',p);self.assertEqual(b.objects['granted']['zone'],'graveyard');self.assertEqual(sum(s[0]=='advance_turn' for s in b.steps),2);self.assertTrue(any(s[0]=='can_activate' and s[1]=='permission' and s[5]==0 for s in b.steps))
 def test_recovery_filter_is_observed_without_forcing_wrong_target(self):
  b=self.board(m.RECOUP,'instant_filter');self.assertEqual(b.objects['ineligible']['name'],'Shock');self.assertEqual(b.objects['ineligible']['zone'],'graveyard');self.assertTrue(any(s[0]=='observe_search_filters' for s in b.steps));self.assertTrue(any(s[0]=='assert_offered_legal_card' and s[7]==self.rows['Shock']['csvid'] and s[5]==0 for s in b.steps));self.assertFalse(any(s[0]=='choose_zone_card' and s[5]==self.rows['Shock']['csvid'] for s in b.steps))
 def test_grave_counter_comes_from_actual_cast_trigger(self):
  b=self.board(m.THERAPY,'grave_countered');self.assertEqual(b.objects['dove']['name'],'Dovescape');self.assertEqual(b.objects['source']['zone'],'exile');self.assertEqual(b.objects['fodder']['zone'],'graveyard');self.assertEqual(len(b.dynamic),1);self.assertFalse(any(s[0]=='choose_card_name' for s in b.steps));self.assertTrue(all(b.objects['named_hand'+str(i)]['zone']=='hand' for i in range(4)))
 def test_no_fake_pending_grave_spell_or_fabricated_game_history(self):
  for c in m.SOURCES:
   b=self.board(c);ops={s[0] for s in b.steps};self.assertFalse(ops&{'add_counter','set_life','set_tapped','reset_death_history'});self.assertEqual(b.steps[0][0],'capture');self.assertEqual(b.steps[-1][0],'assert_recorded_state');self.assertTrue(all(s[5]==0 for s in b.steps if s[0]=='assert_unused_choices'))
   if c not in (m.SKY,m.BEACON,m.OONA,m.SPIT,m.WORM,m.QUASI,m.RISK):self.assertTrue(any(s[0]=='cast_graveyard' for s in b.steps))

 def test_only_unperformable_firecat_hand_x1_is_held_with_oracle_preserved(self):
  selected=m.variants(dict(csvid=m.FIRECAT));self.assertNotIn('hand_0',selected);self.assertNotIn('hand_1',selected);self.assertIn('grave_0',selected);self.assertIn('typed_mountain_1',selected)
  for p in (0,1):
   held=m.profiles()['held_branches'][f'Behavior.{m.PREFIX}_{m.FIRECAT}_hand_{p}'];self.assertIs(held['oracle_expectation_preserved'],True);self.assertEqual(held['expected_chosen_X'],1);self.assertEqual(held['expected_tokens'],1);self.assertEqual(held['expected_total_payment'],[1,0,0,0,2,0]);draft=self.board(m.FIRECAT,'hand',p);self.assertEqual(draft.x,1);self.assertEqual(draft.fee(),[1,0,0,0,2,0]);self.assertTrue(any(s[0]=='choose_x' and s[5]==1 for s in draft.steps))

 def test_follower_x_costs_and_real_recipient_choice(self):
  for p in (0,1):
   b=self.board(m.DEVIL,p=p);self.assertEqual(b.fee(),[2,0,0,0,3,0]);self.assertEqual(b.life[1-p],18);self.assertEqual(sum(s[0]=='choose_x' for s in b.steps),2 if p==0 else 1)
   b=self.board(m.GAMBIT,'redirect',p);self.assertEqual(b.damage['victim'],2);self.assertEqual(b.life,[20,20]);self.assertTrue(any(s[0]=='choose_target' and s[1]=='victim' and s[4]==1-p for s in b.steps))
   b=self.board(m.GAMBIT,'self_target',p);self.assertEqual(b.life[p],18);self.assertTrue(any(s[0]=='choose_cancel_target' and s[4]==p for s in b.steps))
 def test_fixed_six_allocation_preserves_independently_invalid_share(self):
  b=self.board(m.VOLLEY,'partial_invalid');self.assertEqual(b.life[1],16);self.assertEqual(b.objects['victim']['zone'],'hand');self.assertTrue(any(s[0]=='cast_response' and s[1]=='bounce' for s in b.steps));self.assertEqual(sum(s[0]=='choose_player' for s in b.steps),4)
 def test_past_permission_is_created_unique_and_actual_spell_resolves(self):
  for p in (0,1):
   b=self.board(m.PAST,'instant',p);self.assertEqual(b.objects['granted']['name'],'Shock');self.assertEqual(b.objects['granted']['zone'],'exile');self.assertEqual(b.life[1-p],18);self.assertTrue(any(s[0]=='activate' and s[1]=='permission' for s in b.steps));self.assertEqual(b.objects['land']['zone'],'graveyard');self.assertEqual(b.objects['ineligible']['zone'],'graveyard')
   b=self.board(m.PAST,'expired',p);self.assertEqual(b.objects['granted']['zone'],'graveyard');self.assertEqual(sum(s[0]=='advance_turn' for s in b.steps),2)
 def test_opponent_draw_is_actual_player_target_not_creature_probe(self):
  for p in (0,1):
   b=self.board(m.OONA,'opponent_draw',p);self.assertEqual(len(b.library[1-p]),7);self.assertEqual(len(b.library[p]),8);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertTrue(any(s[0]=='choose_player' and s[5]==1-p for s in b.steps));self.assertFalse(any(s[0]=='can_target_creature' for s in b.steps))
 def test_copy_hybrid_payment_and_real_characteristics_avoid_mixed_token_getter(self):
  for p in (0,1):
   self.assertEqual(self.board(m.SPIT,'hand_blue',p).fee(),[4,0,2,0,0,0]);self.assertEqual(self.board(m.SPIT,'hand_green',p).fee(),[4,0,0,2,0,0])
   b=self.board(m.QUASI,'artifact_copy',p);self.assertEqual(len(b.dynamic),1);self.assertEqual(b.dynamic['token_0'],(0,1,0));self.assertEqual(b.objects['first']['zone'],'battlefield');self.assertFalse(any(s[0]=='assert_matching_permanents' and s[3]=='token' and s[7]==self.rows['Darksteel Myr']['csvid'] for s in b.steps));self.assertTrue(any(s[0]=='assert_matching_permanents' and s[3]=='artifact' for s in b.steps))
 def test_worm_cost_enters_own_grave_before_printed_count(self):
  for p in (0,1):
   b=self.board(m.WORM,'foreign_lands',p);self.assertEqual(len(b.dynamic),1);self.assertEqual(b.dynamic['token_0'],(1,1,10));self.assertTrue(all(b.objects['foe_land'+str(i)]['zone']=='graveyard' for i in range(3)))
   b=self.board(m.WORM,'repeat',p);self.assertEqual(len(b.dynamic),7);self.assertEqual(sum(r.startswith('payment') and o['zone']=='graveyard' for r,o in b.objects.items()),2);self.assertEqual(sum(s[0]=='activate' and s[1]=='rules' and s[5]==1 for s in b.steps),2)
 def test_jumpstart_nonland_and_opponent_damage_choice_are_independent(self):
  for p in (0,1):
   b=self.board(m.RISK,'nonland_cost',p);self.assertEqual(b.objects['payment0']['name'],'Spellbook');self.assertEqual(b.objects['payment0']['zone'],'graveyard');self.assertEqual(b.objects['source']['zone'],'exile');self.assertEqual(b.life[1-p],16)
   b=self.board(m.RISK,'prevented',p);self.assertEqual(b.life[1-p],17);self.assertEqual(len(b.library[p]),8);self.assertTrue(any(s[0]=='choose_dialog' and s[4]==1-p and s[5]==0 for s in b.steps))
   b=self.board(m.RISK,'draw_three',p);self.assertEqual(len(b.library[p]),5);self.assertEqual(b.life,[20,20])
