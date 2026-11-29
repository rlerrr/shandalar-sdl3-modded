"""Focused whole-record, lifecycle and exact-action guards for the pilot."""
from copy import deepcopy
import unittest
import end_step_movement_and_ascension_recipes as m

class MovementContracts(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  p=m.profiles();cls.oracle={n:v['oracle'] for n,v in (p['sources']|p['witnesses']).items()};cls.rows={n:v['registry'] for n,v in (p['sources']|p['witnesses']).items()};r=p['native_face_down_observer'];cls.rows[r['name']]=r;cls.names={r['csvid']:n for n,r in cls.rows.items()}
 def board(self,cid,mode,p=0):return m.trial(cid,self.names[cid],mode+'_'+str(p),self.rows,self.oracle)
 def test_complete_records_exact_integer_version(self):
  for n,p in m.profiles()['sources'].items():
   cid=p['registry']['csvid'];s=m.classify(p['oracle'],cid);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=p['oracle']['oracle_text'],variants=m.variants(s));m.spec(d,p['oracle'])
   for version in (True,2.0,'2'):
    with self.assertRaises(ValueError):m.spec(dict(d,version=version),p['oracle'])
   for field in ('oracle_text','mana_cost','type_line','keywords'):
    bad=deepcopy(p['oracle']);bad[field]=['changed'] if field=='keywords' else 'changed'
    with self.assertRaises(ValueError):m.classify(bad,cid)
 def test_witness_and_face_down_identity(self):
  m.validate_witnesses(self.oracle,self.rows)
  for name in ('Hill Giant','Face-Down Creature'):
   bad=deepcopy(self.rows);bad[name]['csvid']+=1
   with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,bad)
 def test_real_control_and_owner_rebinding(self):
  b=self.board(m.DOMESTICATION,'power3',1);self.assertEqual(b.objects['host']['player'],1);self.assertEqual(b.true_owner['host'],0)
  b=self.board(m.CLOSET,'foreign_owner',1);self.assertEqual((b.objects['host']['player'],b.objects['host']['zone']),(0,'hand'));self.assertTrue(any(s[0]=='bind_permanent_copy' for s in b.steps))
 def test_ascension_uses_real_draw_cast_and_turn_buildup(self):
  b=self.board(m.ARCHMAGE,'replace',1);self.assertEqual(b.quest,6);self.assertEqual(b.shuffles,[0,2]);self.assertFalse(b.ordered[1]);ops=[s[0] for s in b.steps];self.assertGreaterEqual(ops.count('advance_turn'),12);self.assertGreaterEqual(ops.count('cast'),20);self.assertNotIn('add_counter',ops);self.assertNotIn('reset_draw_history',ops)
  b=self.board(m.ARCHMAGE,'remove_quests',1);self.assertEqual(b.quest,1);self.assertEqual(b.objects['hexmage']['zone'],'graveyard')
 def test_linked_deaths_threshold_and_opponent_end(self):
  for p in (0,1):
   b=self.board(m.URN,'three',p);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(sum(o['zone']=='battlefield' and r.startswith('victim') for r,o in b.objects.items()),3)
   b=self.board(m.URN,'opponent_end',p);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.current,p)
   b=self.board(m.URN,'foreign_owner',p);self.assertEqual(b.objects['victim0']['zone'],'graveyard');self.assertEqual(b.objects['victim0']['player'],1-p);self.assertEqual(b.linked,[])
 def test_manifest_actual_paid_legacy_and_real_death_grant(self):
  b=self.board(m.WHISPERWOOD,'flip',1);self.assertEqual(b.hidden,set());self.assertTrue(any(s[0]=='activate_granted_legacy' and s[7]==m.WHISPERWOOD for s in b.steps));self.assertEqual(b.pools,[list(m.ZERO),list(m.ZERO)]);self.assertTrue(any(s[0]=='assert_zone_multiplicity' and s[7]==m.FACE_DOWN and s[5]==0 for s in b.steps))
  b=self.board(m.WHISPERWOOD,'death_grant',1);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['victim']['zone'],'graveyard');self.assertEqual(len(b.hidden),1)
  for mode in ('expired','token_negative','foe_negative','face_down_negative'):
   self.assertEqual(self.board(m.WHISPERWOOD,mode,1).hidden,set())
 def test_missing_printed_modes_keep_independent_effect_receipts(self):
  b=self.board(m.MANABOND,'mixed',1);self.assertEqual(b.objects['nonland']['zone'],'graveyard');self.assertEqual(b.objects['land']['zone'],'battlefield')
  b=self.board(m.VEIL,'no_loyalty',1);self.assertEqual(b.life[1],18)
  b=self.board(m.KYNAIOS,'empty_foe',1);self.assertEqual([len(x) for x in b.library],[15,15])
 def test_paid_loyalty_permissions_and_repeat(self):
  b=self.board(m.VEIL,'two_walkers',1);self.assertEqual(b.loyalty['walker'],7);self.assertEqual(b.loyalty['walker2'],8);self.assertEqual(b.life[1],20);self.assertEqual(b.life[0],18);self.assertTrue(b.tapped['source'])
  b=self.board(m.VEIL,'next_turn',1);self.assertEqual(b.loyalty['walker'],9);self.assertFalse(b.tapped['source'])
 def test_snapshot_and_strict_legacy_schema(self):
  b=self.board(m.CLOSET,'blink_entry');ops=[s[0] for s in b.steps];record=ops.index('record_state');restore=ops.index('restore');self.assertEqual(b.steps[1:record],b.steps[restore+1:-1]);self.assertEqual(ops[0],'capture');self.assertEqual(ops[-1],'assert_recorded_state')
  b=self.board(m.WHISPERWOOD,'flip',1)
  for s in b.steps:
   if s[0] in ('can_activate_granted_legacy','activate_granted_legacy'):self.assertEqual(set(m.action(s,{v:k for k,v in m.ZONES.items()})),{'op','ref','index','value'})
 def test_raw_callback_is_not_creature_or_artifact_cast_gate(self):
  for cid,mode in ((m.CLOSET,'blink_entry'),(m.URN,'three'),(m.WHISPERWOOD,'flip'),(m.VEIL,'bonus'),(m.KYNAIOS,'empty_foe')):
   b=self.board(cid,mode,1);self.assertFalse(any(s[0]=='require_can_cast' and s[1]=='source' for s in b.steps));self.assertTrue(any(s[0]=='cast' and s[1]=='source' and s[5]==1 for s in b.steps))
  b=self.board(m.DOMESTICATION,'power3',1);self.assertTrue(any(s[0]=='require_can_cast' and s[1]=='source' for s in b.steps))
 def test_each_actual_drawn_creature_is_rebound_before_paid_cast(self):
  b=self.board(m.ARCHMAGE,'replace',1)
  for i,s in enumerate(b.steps):
   if s[0]=='cast' and s[1].startswith('deck_'):
    bind=next(j for j in range(i-1,-1,-1) if b.steps[j][0]=='bind_hand_copy' and b.steps[j][1]==s[1]);self.assertLess(bind,i);self.assertEqual(b.steps[bind][4],1)
 def test_human_manabond_workaround_is_scoped_and_actual(self):
  for mode in ('mixed','lands_only','no_lands','decline','opponent_end'):
   b=self.board(m.MANABOND,mode);self.assertTrue(any(s[0]=='set_card_available' and s[7]==5716 and s[5]==1 for s in b.steps));self.assertTrue(any(s[0]=='assert_card_available' and s[7]==5716 and s[5]==1 for s in b.steps));self.assertTrue(any(s[0]=='advance_turn' for s in b.steps))
  b=self.board(m.MANABOND,'empty');ops=[s[0] for s in b.steps];self.assertNotIn('set_card_available',ops);self.assertNotIn('require_can_cast',ops);self.assertNotIn('advance_turn',ops);self.assertIn('can_cast',ops);self.assertIn('cast',ops);self.assertEqual(b.objects['source']['zone'],'pending');self.assertTrue(any(s[0]=='assert_card_available' and s[7]==m.MANABOND and s[5]==1 for s in b.steps))
 def test_discard_entire_single_nonland_hand_needs_no_selector_hint(self):
  for mode in ('mixed','no_lands'):
   b=self.board(m.MANABOND,mode);self.assertFalse(any(s[0]=='choose_zone_card' for s in b.steps));self.assertEqual(b.objects['nonland']['zone'],'graveyard');self.assertTrue(any(s[0]=='assert_zone_multiplicity' and s[6]==3 and s[7]==145 and s[5]==1 for s in b.steps));self.assertTrue(any(s[0]=='choose_trigger_source' for s in b.steps))
 def test_kynaios_single_wildcard_decline_and_real_offered_filter(self):
  for p in (0,1):
   for mode in ('foe_decline_both_land','foe_decline_owner_no_land','foe_no_land','opponent_end','put_not_play'):
    b=self.board(m.KYNAIOS,mode,p);wild=[s for s in b.steps if s[0]=='choose_zone' and s[4]==-1];self.assertTrue(wild);self.assertFalse(any(s[0] in ('choose_zone','choose_zone_card') and s[4]==1-p for s in b.steps));self.assertTrue(all(s[5]==0 for s in b.steps if s[0]=='assert_unused_choices'))
    if mode.startswith('foe_decline_'):self.assertEqual(b.objects['foe_land']['zone'],'hand');self.assertTrue(any(s[0]=='assert_offered_legal_card' and s[7]==91 and s[5]==1 for s in b.steps))
   b=self.board(m.KYNAIOS,'empty_foe',p);self.assertTrue(any(s[0]=='choose_zone' and s[4]==p and s[5]==-1 for s in b.steps));self.assertEqual(len(b.library[1-p]),15)
 def test_optional_ascension_policy_is_same_actor_and_unused_zero(self):
  for mode in ('quest5','replace','remove_quests'):
   b=self.board(m.ARCHMAGE,mode,1);optional=[s for s in b.steps if s[0]=='choose_optional_zone'];self.assertTrue(optional);self.assertTrue(all(s[4]==1 for s in optional));self.assertTrue(all(s[5]==0 for s in b.steps if s[0]=='assert_unused_choices'))
 def test_corrupt_source_departure_is_held_without_erasing_oracle(self):
  self.assertFalse({'three_0','three_1','source_removed_0','source_removed_1'}&set(m.variants(dict(csvid=m.URN))));self.assertIn('opponent_end_0',m.variants(dict(csvid=m.URN)));self.assertIn('sacrifice',self.oracle[self.names[m.URN]]['oracle_text']);self.assertNotIn('both_land_0',m.variants(dict(csvid=m.KYNAIOS)));self.assertIn('foe_decline_both_land_0',m.variants(dict(csvid=m.KYNAIOS)))
 def test_bloodchief_actual_opponent_auto_target_and_optional_eot_acceptance(self):
  b=self.board(m.BLOOD,'nondamage');self.assertEqual(b.quest,1);self.assertEqual(b.life[b.foe],17);self.assertTrue(any(s[0]=='choose_trigger_source' for s in b.steps));self.assertFalse(any(s[0]=='choose_player' for s in b.steps));self.assertTrue(any(o['name']=='Bump in the Night' and o['zone']=='graveyard' for o in b.objects.values()))
 def test_obzedat_actual_upkeep_provenance_and_foreign_owner(self):
  b=self.board(m.OBZEDAT,'foreign_owner',1);ops=[s[0] for s in b.steps];upkeep=ops.index('upkeep_step');untap=max(i for i,s in enumerate(ops[:upkeep]) if s=='untap_step');self.assertNotIn('turn',ops[untap+1:upkeep]);self.assertEqual(b.true_owner['source'],0);self.assertEqual(b.objects['source']['player'],0);self.assertEqual(b.objects['take']['zone'],'graveyard');self.assertEqual(b.life,[24,16])
  b=self.board(m.OBZEDAT,'roundtrip_haste',1);self.assertEqual(b.life,[11,24]);self.assertTrue(any(s[0]=='attack' and s[1]=='source' and s[5]==1 for s in b.steps))
 def test_proliferate_real_two_kind_setup_and_modern_expectation(self):
  b=self.board(m.ATRAXA,'mixed_counter');self.assertEqual(b.counters['mixed'],3);self.assertEqual(b.extra_counters['mixed']['charge'],2);self.assertTrue(b.tapped['core']);ops=[s[0] for s in b.steps];self.assertNotIn('add_counter',ops);self.assertTrue(any(s[0]=='cast' and s[1]=='mixed' for s in b.steps));self.assertTrue(any(s[0]=='activate' and s[1]=='core' for s in b.steps))
 def test_real_siren_timing_and_three_distinct_pirates(self):
  b=self.board(m.SIREN,'attack_and_destroy',1);self.assertEqual(b.objects['unable']['zone'],'graveyard');self.assertEqual(b.objects['new']['zone'],'battlefield');self.assertTrue(any(s[0]=='begin_required_attackers' for s in b.steps));self.assertFalse(any(s[0]=='set_sick' for s in b.steps))
  b=self.board(m.ADMIRAL,'three_pirates',1);self.assertEqual(b.objects['prize']['player'],1);self.assertTrue(any(s[0]=='end_combat_step' and s[5]==0 for s in b.steps));self.assertEqual(sum(s[0]=='attack' and s[5]==1 for s in b.steps),3)

 def test_scoped_actual_optional_and_automatic_input_protocols(self):
  b=self.board(m.BLOOD,'three_and_drain');self.assertEqual(b.quest,3);self.assertTrue(any(s[0]=='choose_trigger_source' for s in b.steps));self.assertEqual(b.shuffles[1],1)
  for mode in ('own_walker','foe_walker','reset'):
   b=self.board(m.OATHLI,mode);self.assertFalse(any(s[0]=='choose_target' and s[1]=='victim' for s in b.steps));self.assertEqual(b.objects['victim']['zone'],'graveyard')
  b=self.board(m.GLEAN,'trample');self.assertFalse(any(s[0]=='choose_target' and s[1]=='blocker' for s in b.steps));self.assertEqual(b.life[1],16);self.assertEqual(b.objects['blocker']['zone'],'graveyard')
 def test_admiral_land_only_has_no_inadvertent_nonland_victim(self):
  for p in (0,1):
   b=self.board(m.ADMIRAL,'land_only',p);self.assertFalse(any(o['player']==1-p and o['zone']=='battlefield' and 'Land' not in self.oracle[o['name']]['type_line'] for o in b.objects.values()));self.assertEqual(b.objects['prize']['player'],1-p)
 def test_portal_ai_sacrifice_is_choice_independent_only_in_one_scene(self):
  b=self.board(m.PORTAL,'sacrifice_both',1);self.assertTrue(any(s[0]=='assert_zone' and s[4]==1 and s[6]==3 and s[5]==1 for s in b.steps));self.assertFalse(any(s[0]=='assert_zone_multiplicity' and s[4]==1 and s[7] in (m.PORTAL,self.rows['Spellbook']['csvid']) for s in b.steps));self.assertFalse(any(s[0]=='assert_card' and s[1]=='source' for s in b.steps));self.assertTrue(any(s[0]=='assert_zone_multiplicity' and s[4]==0 and s[6]==3 and s[7]==self.rows['Spellbook']['csvid'] and s[5]==1 for s in b.steps))

if __name__=='__main__':unittest.main()
