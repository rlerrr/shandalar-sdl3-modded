"""Focused full-Oracle, cost, ownership and real-choice contract guards."""
import copy,unittest
import library_tutor_hand_exchange_recipes as m
class Contract(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.p=m.pins();cls.oracle={n:p['oracle'] for g in ('sources','witnesses') for n,p in cls.p[g].items()};cls.rows={n:p['registry'] for g in ('sources','witnesses') for n,p in cls.p[g].items()}
 def source(self,cid):return next((n,p) for n,p in self.p['sources'].items() if p['registry']['csvid']==cid)
 def scene(self,cid,mode,p=0):
  n,r=self.source(cid);b=m.Scene(r['registry'],p,mode,self.rows,self.oracle);b.play();return b
 def declaration(self,cid):
  n,p=self.source(cid);s=dict(csvid=cid,mana_cost=p['oracle']['mana_cost']);return n,p,dict(family=m.FAMILY,version=2,params=s,oracle_text=p['oracle']['oracle_text'],variants=m.variants(s))
 def test_exact_eight_pilots_both_actors(self):
  self.assertEqual(len(m.MODES),20);self.assertEqual(len(m.PILOT_MODES),8);self.assertEqual({p['registry']['csvid'] for p in self.p['sources'].values()},set(m.MODES))
  for cid in m.MODES:self.assertEqual({p for _,p in m.mode_seats(cid)},{0,1})
 def test_full_oracle_other_clause_rejected(self):
  n,p,d=self.declaration(m.COLLUSION);r=copy.deepcopy(p['oracle']);r['oracle_text']=r['oracle_text'].split('\n')[-1]
  with self.assertRaises(ValueError):m.spec(d,r)
 def test_full_source_field_drift_rejected(self):
  n,p,d=self.declaration(m.QUEEN);r=copy.deepcopy(p['oracle']);r['cmc']=3
  with self.assertRaises(ValueError):m.spec(d,r)
 def test_printed_cost_drift_rejected(self):
  n,p,d=self.declaration(m.UNCAGE);d['params']['mana_cost']='{2}{G}{G}'
  with self.assertRaises(ValueError):m.spec(d,p['oracle'])
 def test_unknown_or_repeated_variant_rejected(self):
  n,p,d=self.declaration(m.GIFTS)
  for choices in (['four_found_0','four_found_0'],['unreviewed_0']):
   d['variants']=choices
   with self.assertRaises(ValueError):m.spec(d,p['oracle'])
 def test_witness_subtype_record_drift_rejected(self):
  bad=copy.deepcopy(self.oracle);bad['Hallowed Fountain']['type_line']='Land'
  with self.assertRaises(ValueError):m.validate_witnesses(bad,self.rows)
 def test_queen_real_hybrid_fee_and_independent_mana_value(self):
  sums=[]
  for mode in ('black_three','mixed_one','mixed_two','generic_six'):
   b=self.scene(m.QUEEN,mode);sums.append(sum(b.fee()));self.assertEqual(self.oracle[b.name]['cmc'],6)
  self.assertEqual(sums,[3,4,5,6]);b=self.scene(m.QUEEN,'foe_lands');self.assertEqual([b.cards[r][0] for r in b.zones[0]['hand']],['Forest'])
 def test_queen_bbb_payment_is_still_high_mana_value_counter_target(self):
  b=self.scene(m.QUEEN,'countered');self.assertEqual(b.fee(),[0,3,0,0,0,0]);self.assertEqual(b.cards['reply'][0],'Disdainful Stroke')
  self.assertEqual(self.oracle['Disdainful Stroke']['oracle_text'],'Counter target spell with mana value 4 or greater.')
  self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(b.shuffles,[0,0])
 def test_buyback_real_discard_cost_and_counter_does_not_refund(self):
  for mode,dest in [('buyback','hand'),('countered_buyback','graveyard')]:
   b=self.scene(m.COLLUSION,mode);self.assertEqual(b.cards['source'][2],dest)
   self.assertEqual(sum(b.cards[r][0]=='Divination' for r in b.zones[0]['graveyard']),2)
   self.assertEqual(b.shuffles[0],int(mode=='buyback'))
 def test_estates_live_land_condition_and_nonbasic_plains(self):
  for mode,search in [('equal_lands',False),('fewer_foe_lands',False),('three_plains',True)]:self.assertEqual(self.scene(m.ESTATES,mode).shuffles[0],int(search))
  b=self.scene(m.ESTATES,'nonbasic_plains');self.assertEqual([b.cards[r][0] for r in b.zones[0]['hand']],['Hallowed Fountain','Plains','Plains'])
 def test_gifts_opponent_decisions_are_independent_and_real(self):
  b=self.scene(m.GIFTS,'four_found',1);picks=[s[4] for s in b.steps if s[0]=='choose_zone_card'];self.assertEqual(picks[:6],[1,1,1,1,0,0])
  self.assertEqual(len(b.zones[1]['hand']),2);self.assertEqual(len(b.zones[1]['graveyard']),4)
 def test_gifts_fewer_than_two_found_go_to_grave(self):
  b=self.scene(m.GIFTS,'one_found');self.assertFalse(b.zones[0]['hand']);self.assertEqual([b.cards[r][0] for r in b.zones[0]['graveyard']],['Hill Giant','Forest','Gifts Ungiven'])
 def test_infernal_hellbent_excludes_real_pending_source(self):
  b=self.scene(m.INFERNAL,'hellbent_any');self.assertEqual([b.cards[r][0] for r in b.zones[0]['hand']],['Spellbook'])
  b=self.scene(m.INFERNAL,'named_match');self.assertEqual([b.cards[r][0] for r in b.zones[0]['hand']],['Grizzly Bears','Grizzly Bears'])
 def test_dreams_additional_cost_precedes_effect_and_ordered_top(self):
  b=self.scene(m.DREAMS,'discard_two');ops=[s[0] for s in b.steps];self.assertLess(ops.index('choose_number'),ops.index('cast'))
  self.assertEqual([b.cards[r][0] for r in b.zones[0]['library'][:2]],['Grizzly Bears','Forest']);self.assertEqual(b.shuffles[0],1)
  self.assertEqual(sum(b.cards[r][0]=='Divination' for r in b.zones[0]['graveyard']),2)
 def test_gamble_random_outcome_is_identity_invariant(self):
  b=self.scene(m.GAMBLE,'other_same_cards',1);self.assertEqual([b.cards[r][0] for r in b.zones[1]['hand']],['Forest','Forest'])
  self.assertEqual(sum(b.cards[r][0]=='Forest' for r in b.zones[1]['graveyard']),1)
 def test_uncage_oracle_fee_receipt_before_explicit_pool_clear(self):
  b=self.scene(m.UNCAGE,'two_creatures');cast=next(i for i,s in enumerate(b.steps) if s[0]=='cast');after=b.steps[cast+1:]
  receipt=next(i for i,s in enumerate(after) if s[0]=='assert_mana' and s[8]==0);clear=next(i for i,s in enumerate(after) if s[0]=='set_mana')
  self.assertEqual(after[receipt][5],2);self.assertLess(receipt,clear);self.assertEqual(sum(s[0]=='choose_x' for s in b.steps),2)
 def test_uncage_selected_count_value_and_distinct_names(self):
  b=self.scene(m.UNCAGE,'two_creatures');chosen=[b.cards[r][0] for r in b.zones[0]['hand']];self.assertEqual(chosen,['Grizzly Bears','Walking Corpse'])
  self.assertTrue(all(self.oracle[n]['cmc']==2 for n in chosen));self.assertEqual(len(chosen),len(set(chosen)))
 def test_zero_and_empty_search_still_printed_shuffle(self):
  for cid,mode in [(m.UNCAGE,'zero'),(m.GIFTS,'empty_library'),(m.DREAMS,'zero'),(m.GAMBLE,'empty_both')]:self.assertEqual(self.scene(cid,mode).shuffles[0],1)
 def test_no_forged_flags_counters_or_hidden_instance_receipts(self):
  for cid in m.MODES:
   for mode,p in m.mode_seats(cid):
    b=self.scene(cid,mode,p)
    self.assertFalse(any(s[0].startswith('set_') and s[0]!='set_mana' for s in b.steps))
    self.assertTrue(all(s[1] in ('source','reply') for s in b.steps if s[0] in ('assert_card','require_card')))
 def test_every_effect_replays_actual_actions(self):
  for cid in m.MODES:
   mode,p=next(iter(m.mode_seats(cid)));b=self.scene(cid,mode,p);ops=[s[0] for s in b.steps]
   self.assertEqual(ops.count('cast'),2);self.assertEqual(ops.count('resolve'),2);self.assertEqual(ops[-1],'assert_recorded_state')
 def test_no_affordability_claim_from_bare_can_cast(self):
  for cid in m.MODES:
   b=self.scene(cid,'short_fee');self.assertFalse(any(s[0]=='can_cast' for s in b.steps));self.assertEqual(sum(s[0]=='cast' and s[5]==0 for s in b.steps),2)

 def test_twelve_followers_are_disjoint(self):
  self.assertEqual(len(m.FOLLOWER_MODES),12);self.assertFalse(set(m.PILOT_MODES)&set(m.FOLLOWER_MODES));self.assertEqual(set(m.MODES),set(m.PILOT_MODES)|set(m.FOLLOWER_MODES))
 def test_intuition_ai_choices_have_one_name(self):
  for mode in ('three_creatures','three_noncreatures','short_library','one_card'):
   for p in (0,1):
    b=self.scene(m.INTUITION,mode,p);names=[b.cards[r][0] for r in b.zones[p]['hand']];self.assertEqual(len(names),1)
    self.assertEqual(len({v[0] for k,v in b.cards.items() if k.startswith('deck'+str(p)+'_')}),1)
 def test_pack_hunt_uses_actual_live_target(self):
  b=self.scene(m.PACK,'opponent_target',1);self.assertEqual(b.cards['mark'][1],0);self.assertEqual(sum(s[0]=='choose_target' and s[1]=='mark' and s[4]==1 for s in b.steps),2)
  b=self.scene(m.PACK,'target_lost');self.assertEqual(b.cards['mark'][2],'graveyard');self.assertEqual(b.shuffles[0],0)
 def test_rites_policy_has_independent_outcome(self):
  b=self.scene(m.RITES,'discard_one');self.assertEqual(sum(s[0]=='assert_discard_choices' and s[5]==1 for s in b.steps),2)
  self.assertEqual([b.cards[r][0] for r in b.zones[0]['hand']],['Forest']);self.assertIn('Divination',[b.cards[r][0] for r in b.zones[0]['graveyard']])
 def test_safewright_both_real_payment_colors(self):
  self.assertEqual(self.scene(m.SAFE,'forest_green').fee(),[0,0,0,1,0,0]);self.assertEqual(self.scene(m.SAFE,'plains_white').fee(),[0,0,0,0,0,1])
 def test_secret_own_nonland_target_and_exile(self):
  b=self.scene(m.SECRET,'two_matches',1);self.assertEqual(b.cards['grave_target'],('Grizzly Bears',1,'exile'));self.assertEqual([b.cards[r][0] for r in b.zones[1]['hand']],['Grizzly Bears','Grizzly Bears'])
  for mode in ('land_only','foe_only'):
   b=self.scene(m.SECRET,mode);self.assertFalse(any(s[0]=='cast' for s in b.steps));self.assertEqual(sum(s[0]=='can_cast' and s[5]==0 for s in b.steps),2)
 def test_weird_human_pass_and_searching_player_shuffles(self):
  b=self.scene(m.WEIRD,'human_declines',1);self.assertEqual(b.shuffles,[0,1]);self.assertEqual(len(b.zones[1]['hand']),2);self.assertEqual(len(b.zones[0]['hand']),0)
 def test_realms_is_untargeted_even_against_hexproof(self):
  b=self.scene(m.REALMS,'opponent_hexproof');self.assertEqual(sum(s[0]=='cast' and s[5]==1 for s in b.steps),2);self.assertEqual(len(b.zones[0]['hand']),2)


 def test_behold_human_discard_inputs_precede_library_inputs(self):
  b=self.scene(m.BEHOLD,'discard_hand');picks=[s[5] for s in b.steps if s[0]=='choose_zone_card'];self.assertEqual(picks[:5],[106,10405,91,1154,10405]);self.assertEqual(picks[5:],picks[:5])
  b=self.scene(m.BEHOLD,'discard_hand',1);self.assertEqual(sum(s[0]=='choose_zone_card' for s in b.steps),6)

if __name__=='__main__':unittest.main()
