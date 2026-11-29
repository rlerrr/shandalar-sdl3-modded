"""Focused whole-record and actual-action contracts, not simulated native results."""
import unittest,copy
import named_zone_exile_spells_recipes as m
class Contract(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.p=m.pins();cls.oracle={n:p['oracle'] for g in ('sources','witnesses') for n,p in cls.p[g].items()};cls.rows={n:p['registry'] for g in ('sources','witnesses') for n,p in cls.p[g].items()}
 def source(self,cid):return next((n,p) for n,p in self.p['sources'].items() if p['registry']['csvid']==cid)
 def scene(self,cid,mode,p=0):
  n,r=self.source(cid);b=m.Scene(r['registry'],p,mode,self.rows,self.oracle);b.play();return b
 def declaration(self,cid):
  n,p=self.source(cid);s=dict(csvid=cid,mana_cost=p['oracle']['mana_cost']);return n,p,dict(family=m.FAMILY,version=2,params=s,oracle_text=p['oracle']['oracle_text'],variants=m.variants(s))
 def test_exact_eight_reserved_pilots(self):
  self.assertEqual(m.PILOT_IDS,{7185,10359,15156,16438,19514,8778,11693,13867});self.assertEqual(set(m.MODES),m.PILOT_IDS|{11304,12824,16890,5577});self.assertEqual({r['registry']['csvid'] for r in self.p['sources'].values()},set(m.MODES))
 def test_both_actors_have_actual_positive(self):
  for cid in m.MODES:self.assertEqual({p for _,p in m.mode_seats(cid)},{0,1})
 def test_full_oracle_not_primary_clause_only(self):
  n,p,d=self.declaration(m.THOUGHT);r=copy.deepcopy(p['oracle']);r['oracle_text']=r['oracle_text'].split('.')[0]
  with self.assertRaises(ValueError):m.spec(d,r)
 def test_cost_and_name_restriction_records_pinned(self):
  n,p,d=self.declaration(m.SURGICAL);d['params']['mana_cost']='{B}'
  with self.assertRaises(ValueError):m.spec(d,p['oracle'])
 def test_secondary_field_drift_rejected(self):
  n,p,d=self.declaration(m.INFINITE);r=copy.deepcopy(p['oracle']);r['type_line']='Instant'
  with self.assertRaises(ValueError):m.spec(d,r)
 def test_duplicate_and_unreviewed_variant_rejected(self):
  n,p,d=self.declaration(m.EGO)
  for v in (['all_zones_0']*2,['unbounded_mixed_cap_0']):
   d['variants']=v
   with self.assertRaises(ValueError):m.spec(d,p['oracle'])
 def test_god_witness_full_record_rejected_on_drift(self):
  bad=copy.deepcopy(self.oracle);bad['Heliod, God of the Sun']['type_line']='Enchantment'
  with self.assertRaises(ValueError):m.validate_witnesses(bad,self.rows)
 def test_no_injected_name_for_ai_actor(self):
  for cid in m.NAMED:
   b=self.scene(cid,'all_zones',1);self.assertFalse(any(s[0]=='choose_card_name' for s in b.steps))
  b=self.scene(m.CRANIAL,'all_zones',1);self.assertTrue(all(n=='Grizzly Bears' for ref,(n,p,z) in b.cards.items() if ref.startswith('deck0_')))
 def test_actual_human_name_and_player_target(self):
  b=self.scene(m.CRANIAL,'artifact_name');self.assertEqual(sum(s[0]=='choose_card_name' and s[4]==0 and s[5]==1154 for s in b.steps),2)
  self.assertEqual(sum(s[0]=='choose_player' and s[5]==1 for s in b.steps),2)
 def test_thought_damage_uses_only_hand_count(self):
  b=self.scene(m.THOUGHT,'all_zones');self.assertEqual(b.life,[20,14]);self.assertEqual(len([r for r in b.zones[1]['exile'] if b.cards[r][0]=='Grizzly Bears']),5)
 def test_lost_replacement_draw_is_identity_invariant(self):
  b=self.scene(m.LOST,'all_zones');self.assertEqual([b.cards[r][0] for r in b.zones[1]['hand']],['Forest','Forest','Forest']);self.assertEqual(b.shuffles,[0,1])
 def test_ego_bounded_four_has_no_other_search_zones(self):
  b=self.scene(m.EGO,'cap_four_library');self.assertFalse([s for s in b.setup if s[1]==1 and s[2] in (m.ZONE['hand'],m.ZONE['graveyard'])]);self.assertEqual(sum(b.cards[r][0]=='Grizzly Bears' for r in b.zones[1]['library']),1);self.assertEqual(sum(b.cards[r][0]=='Grizzly Bears' for r in b.zones[1]['exile']),4)
 def test_extirpate_pending_logical_and_physical_separate(self):
  b=self.scene(m.EXTIRPATE,'all_zones');cast=next(i for i,s in enumerate(b.steps) if s[0]=='cast');resolve=next(i for i,s in enumerate(b.steps) if s[0]=='resolve');pending=b.steps[cast+1:resolve]
  self.assertTrue(any(s[0]=='require_card' and s[1]=='source' and s[3]=='in_hand' and s[5]==0 for s in pending));self.assertFalse(any(s[0]=='assert_unused_choices' for s in pending));self.assertEqual(b.cards['source'][2],'graveyard')
 def test_grave_selector_uses_actual_player_only_when_both(self):
  b=self.scene(m.EXTIRPATE,'both_graves',1);self.assertEqual(sum(s[0]=='choose_player' and s[4]==1 and s[5]==0 for s in b.steps),2)
  b=self.scene(m.SURGICAL,'both_graves',1);self.assertFalse(any(s[0]=='choose_player' for s in b.steps))
 def test_actual_phyrexian_payments(self):
  b=self.scene(m.SURGICAL,'pay_life',1);self.assertEqual(b.life,[20,18]);self.assertEqual(b.fee(),[0]*6);self.assertEqual(sum(s[0]=='choose_number' and s[4]==1 and s[5]==1 for s in b.steps),2)
  b=self.scene(m.SURGICAL,'all_zones');self.assertEqual(b.life,[20,20]);self.assertEqual(b.fee(),[0,1,0,0,0,0])
 def test_countered_life_does_not_refund(self):
  b=self.scene(m.SURGICAL,'countered_life');self.assertEqual(b.life,[18,20]);self.assertEqual(b.shuffles,[0,0]);self.assertEqual(b.cards['source'][2],'graveyard')
 def test_god_and_non_god_have_distinct_secondary_scope(self):
  b=self.scene(m.DEICIDE,'god');self.assertEqual(b.cards['mark'][2],'exile');self.assertEqual(b.shuffles,[0,1]);self.assertEqual(sum(b.cards[r][0]=='Heliod, God of the Sun' for r in b.zones[1]['exile']),6)
  b=self.scene(m.DEICIDE,'non_god');self.assertEqual(b.shuffles,[0,0]);self.assertEqual(sum(b.cards[r][0]=='Fervor' for r in b.zones[1]['exile']),1)
 def test_real_target_departure_stops_secondary_effect(self):
  b=self.scene(m.DEICIDE,'target_lost');self.assertEqual(b.cards['mark'][2],'graveyard');self.assertEqual(b.shuffles,[0,0]);self.assertEqual(sum(s[0]=='destroy' and s[1]=='mark' for s in b.steps),2)
 def test_any_number_zero_is_a_real_legal_done_plan(self):
  for cid in (m.INFINITE,m.LOST,m.EGO,m.SURGICAL,m.DEICIDE):
   b=self.scene(cid,'god_decline' if cid==m.DEICIDE else 'decline_all');self.assertEqual(sum(s[0]==('choose_optional_zone' if cid==m.DEICIDE else 'choose_zone') and (cid==m.DEICIDE or s[5]==-1) for s in b.steps),6);self.assertEqual(b.shuffles,[0,1]);self.assertEqual(len(b.zones[1]['exile']),int(cid==m.DEICIDE))
 def test_split_second_actual_actions_and_mana_exception(self):
  for mode,op,value in [('spell_block','cast_response',0),('activation_block','activate_response',0),('mana_allowed','activate_response',1)]:
   b=self.scene(m.EXTIRPATE,mode);self.assertEqual(sum(s[0]==op and s[1]=='probe' and s[5]==value for s in b.steps),2)
   if mode!='mana_allowed':
    guard='require_can_cast' if mode=='spell_block' else 'require_can_activate';first_cast=next(i for i,s in enumerate(b.steps) if s[0]=='cast');self.assertTrue(any(s[0]==guard and s[1]=='probe' and s[5]==1 for s in b.steps[:first_cast]))
 def test_no_forged_counters_history_or_hidden_index_inspection(self):
  for cid in m.MODES:
   for mode,p in m.mode_seats(cid):
    b=self.scene(cid,mode,p);self.assertFalse(any(s[0].startswith('set_') and s[0]!='set_mana' for s in b.steps));self.assertTrue(all(s[1] in ('source','reply','probe') for s in b.steps if s[0] in ('assert_card','require_card')))
 def test_every_case_snapshot_replays_real_actions(self):
  for cid in m.MODES:
   b=self.scene(cid,m.MODES[cid][0]);self.assertEqual(sum(s[0]=='cast' for s in b.steps),2);self.assertEqual(sum(s[0]=='resolve' for s in b.steps),2);self.assertEqual(b.steps[-1][0],'assert_recorded_state')

 def test_infinite_actual_single_option_ai_notice(self):
  for mode in ('all_zones','artifact_creature','decline_all','only_library'):
   b=self.scene(m.INFINITE,mode,1);self.assertEqual(sum(s[0]=='choose_dialog' and s[4]==1 and s[5]==0 for s in b.steps),2)
 def test_actual_high_and_low_devotion_worlds(self):
  self.assertEqual(self.oracle['White Knight']['mana_cost'],'{W}{W}');self.assertEqual(self.oracle['Heliod, God of the Sun']['mana_cost'],'{3}{W}')
  for mode,creature in [('god',1),('own_god',1),('off_turn',1),('god_decline',0),('no_matches',0)]:
   b=self.scene(m.DEICIDE,mode);self.assertEqual(sum(n=='White Knight' for n,p,z in b.cards.values()),2*creature);self.assertEqual(sum(s[0]=='can_target_creature' and s[1]=='source' and s[2]=='mark' and s[5]==creature for s in b.steps),2)
 def test_low_devotion_keeps_mandatory_shuffle_and_zero_find(self):
  for mode,picks in [('god_decline',6),('no_matches',4)]:
   b=self.scene(m.DEICIDE,mode);self.assertEqual(sum(s[0]=='choose_optional_zone' for s in b.steps),picks);self.assertEqual(b.shuffles,[0,1]);self.assertEqual(len(b.zones[1]['exile']),1)


 def test_native_incarnate_receipts_preserve_logical_god(self):
  pin=self.p['native_representations']['Heliod, God of the Sun Incarnate'];self.assertEqual(pin['registry']['csvid'],13455);self.assertEqual(pin['primary_name'],'Heliod, God of the Sun');self.assertEqual(pin['registry']['handler'],self.rows['Heliod, God of the Sun']['handler'])
  b=self.scene(m.DEICIDE,'god');self.assertEqual(b.cards['mark'][0],'Heliod, God of the Sun');self.assertEqual(sum(b.cards[r][0]=='Heliod, God of the Sun' for r in b.zones[1]['exile']),6)
  before=b.steps[:next(i for i,s in enumerate(b.steps) if s[0]=='cast')];self.assertTrue(any(s[0]=='assert_zone_multiplicity' and s[4]==1 and s[6]==1 and s[7]==13455 and s[5]==1 for s in before));self.assertTrue(any(s[0]=='assert_zone_multiplicity' and s[4]==1 and s[6]==1 and s[7]==13454 and s[5]==0 for s in before))


 def test_explicit_holds_preserve_original_drafts(self):
  self.assertEqual(len(m.HELD_VARIANTS),7);self.assertNotIn(('own_grave',1),list(m.mode_seats(m.SURGICAL)))
  for mode in ('god','own_god','off_turn'):
   self.assertFalse(any(v.rsplit('_',1)[0]==mode for v in m.variants(dict(csvid=m.DEICIDE))));self.assertEqual(sum(self.scene(m.DEICIDE,mode).shuffles),1)
 def test_distinct_high_devotion_zero_find_with_real_name_foil(self):
  for p in (0,1):
   b=self.scene(m.DEICIDE,'god_decline_high',p);t=1-p;self.assertEqual(len(b.zones[t]['exile']),1);self.assertEqual(sum(b.cards[r][0]=='Heliod, God of the Sun' for r in b.zones[t]['hand']),2);self.assertEqual(b.shuffles[t],1)
   self.assertEqual(sum(s[0]=='choose_optional_zone' for s in b.steps),6);self.assertEqual(sum(s[0]=='assert_offered_legal_card' and s[7]==0 and s[5]==0 for s in b.steps),2);self.assertEqual(sum(s[0]=='assert_offered_legal_card' and s[7]==13454 and s[5]==1 for s in b.steps),2)
   self.assertTrue(any(n=='Air Elemental' and q==t and z=='library' for n,q,z in b.cards.values()));self.assertFalse(any(s[0]=='choose_zone_card' and s[5]==0 for s in b.steps))
 def test_opponent_hexproof_still_allows_legal_self_target(self):
  for cid in (m.CRANIAL,m.THOUGHT,m.LOST):
   for p in (0,1):self.assertEqual(sum(s[0]=='can_cast' and s[5]==1 for s in self.scene(cid,'hexproof_opponent',p).steps),2)
  self.assertEqual(sum(s[0]=='can_cast' and s[5]==0 for s in self.scene(m.EGO,'hexproof_opponent').steps),2)



 def test_four_follower_whole_records_and_fee(self):
  for cid,cost in ((11304,'{3}{B}'),(12824,'{2}{B}{R}'),(16890,'{2}{B}'),(5577,'{3}{B}{B}')):
   n,p,d=self.declaration(cid);self.assertEqual(p['oracle']['mana_cost'],cost);self.assertEqual(m.spec(d,p['oracle'])['csvid'],cid)
 def test_follower_ai_random_names_have_no_alternate_fallback(self):
  for cid in (m.MEMORICIDE,m.SLAUGHTER):
   b=self.scene(cid,'all_zones',1);self.assertTrue(all(b.cards[r][0]=='Grizzly Bears' for r in b.zones[0]['exile']));self.assertEqual(sum(s[0]=='choose_dialog' and s[4]==0 for s in b.steps),2)
 def test_dispossess_real_artifact_name_and_opponent_target(self):
  for p in (0,1):
   b=self.scene(m.DISPOSSESS,'artifact_creature',p);self.assertEqual(b.named,'Ornithopter');self.assertEqual(b.target,1-p);self.assertFalse(any(s[0]=='choose_player' for s in b.steps));self.assertEqual(b.shuffles[1-p],1)
 def test_echoes_basic_grave_and_hand_survive(self):
  for p in (0,1):
   b=self.scene(m.ECHOES,'nonbasic_land',p);t=1-p;self.assertEqual([b.cards[r][0] for r in b.zones[t]['graveyard']],['Forest']);self.assertEqual([b.cards[r][0] for r in b.zones[t]['hand']],['Temple Garden','Temple Garden','Forest']);self.assertTrue(any(b.cards[r][0]=='Temple Garden' for r in b.zones[t]['exile']));self.assertEqual(b.shuffles[t],1)
 def test_echoes_manual_find_and_decline_are_consumable(self):
  for mode,count in (('manual_matching',3),('manual_decline',1),('manual_multiple_names',5)):
   b=self.scene(m.ECHOES,mode);self.assertEqual(len(b.zones[1]['exile']),count);self.assertEqual(sum(s[0]=='choose_dialog' and s[4]==0 and s[5]==1 for s in b.steps),2);self.assertEqual(sum(s[0]=='assert_offered_legal_card' and s[7]==self.rows['Forest']['csvid'] and s[5]==0 for s in b.steps),2)
 def test_echoes_ai_no_hidden_matching_find_is_prescribed(self):
  for mode,p in m.mode_seats(m.ECHOES):
   if p!=1 or mode in ('short_fee','hexproof_opponent','countered'):continue
   b=self.scene(m.ECHOES,mode,p);names={b.cards[r][0] for r in b.zones[b.target]['exile']};self.assertFalse(names&{b.cards[r][0] for r in b.zones[b.target]['library']});self.assertFalse(any(s[0]=='choose_zone_card' for s in b.steps));self.assertEqual(sum(s[0]=='choose_zone' and s[5]==-1 for s in b.steps),2)
 def test_slaughter_counter_attempt_is_legal_and_original_still_effective(self):
  b=self.scene(m.SLAUGHTER,'counter_attempt');first=next(i for i,s in enumerate(b.steps) if s[0]=='cast_response');guard=next(i for i,s in enumerate(b.steps) if s[0]=='require_card' and s[1]=='reply');name=next(i for i,s in enumerate(b.steps) if s[0]=='choose_card_name');self.assertLess(first,guard);self.assertLess(guard,name);self.assertEqual(sum(s[0]=='cast_response' and s[5]==1 for s in b.steps),2);self.assertEqual(sum(s[0]=='resolve_response' for s in b.steps),2);self.assertEqual(b.shuffles[1],1)
if __name__=='__main__':unittest.main()
