"""Focused Oracle/zone/choice contract guards; no engine execution."""
import copy,json,unittest
from pathlib import Path
import hand_and_library_choice_spells_recipes as m

class Contract(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.p=m.pins();cls.oracle={n:p['oracle'] for g in ('sources','witnesses') for n,p in cls.p[g].items()};cls.rows={n:p['registry'] for g in ('sources','witnesses') for n,p in cls.p[g].items()}
 def source(self,cid):return next((n,p) for n,p in self.p['sources'].items() if p['registry']['csvid']==cid)
 def declaration(self,cid):
  n,p=self.source(cid);return n,p,dict(family=m.FAMILY,version=2,params=dict(csvid=cid,cost=m.cost_from_oracle(p['oracle'])),oracle_text=p['oracle']['oracle_text'],variants=m.variants(dict(csvid=cid)))
 def scene(self,cid,mode,p=0):
  n,r=self.source(cid);b=m.Scene(r['registry'],p,mode,self.rows,self.oracle);b.play();return b
 def test_whole_oracle_pin_rejects_unprinted_clause(self):
  n,p,d=self.declaration(m.RESEARCH);bad=copy.deepcopy(p['oracle']);bad['oracle_text']+='\nDraw a card.'
  with self.assertRaises(ValueError):m.spec(d,bad)
 def test_full_record_color_drift_rejected(self):
  n,p,d=self.declaration(m.STIRRINGS);bad=copy.deepcopy(p['oracle']);bad['colors']=['G','U']
  with self.assertRaises(ValueError):m.spec(d,bad)
 def test_declared_cost_drift_rejected(self):
  n,p,d=self.declaration(m.CASTIGATE);d['params']['cost'][0]+=1
  with self.assertRaises(ValueError):m.spec(d,p['oracle'])
 def test_unknown_or_duplicate_variant_rejected(self):
  n,p,d=self.declaration(m.ADDLE)
  for variants in [['blue_0','blue_0'],['made_up_0']]:
   d['variants']=variants
   with self.assertRaises(ValueError):m.spec(d,p['oracle'])
 def test_typed_witness_whole_record_rejected(self):
  bad=copy.deepcopy(self.oracle);bad['Forest']['colors']=['G']
  with self.assertRaises(ValueError):m.validate_witnesses(bad,self.rows)
 def test_pilot_ids_and_mirrors(self):
  self.assertEqual(len(m.PILOT_IDS),8);self.assertEqual(len(m.MODES),35)
  for cid in m.MODES:self.assertEqual({p for _,p in m.mode_seats(cid)},{0,1})
 def test_only_typed_source_set(self):
  self.assertEqual({p['registry']['csvid'] for p in self.p['sources'].values()},set(m.MODES))
 def test_research_other_player_actual_destinations(self):
  b=self.scene(m.RESEARCH,'target_other_land',0)
  self.assertEqual(b.target,1);self.assertEqual(len(b.zones[0]['hand']),0)
  self.assertEqual([b.cards[r][0] for r in b.zones[1]['graveyard']],['Hill Giant','Forest'])
 def test_pulse_boundary_is_after_draw_and_discard(self):
  for mode,dest in [('return','hand'),('equal_no_return','graveyard'),('less_no_return','graveyard')]:
   b=self.scene(m.PULSE,mode,1);self.assertEqual(b.cards['source'][2],dest)
   self.assertEqual({b.cards[r][0] for r in b.zones[1]['hand'] if r!='source'},{'Divination'})
 def test_short_telling_retains_top_card(self):
  b=self.scene(m.TELLING,'short_two',1)
  self.assertEqual([b.cards[r][0] for r in b.zones[1]['library']],['Grizzly Bears'])
  self.assertEqual([b.cards[r][0] for r in b.zones[1]['hand']],['Divination'])
 def test_distinct_order_is_human_only(self):
  self.assertIn(('ordered',0),list(m.mode_seats(m.VISION)));self.assertNotIn(('ordered',1),list(m.mode_seats(m.VISION)))
  b=self.scene(m.VISION,'ordered');self.assertEqual(b.cards[b.zones[0]['library'][0]][0],'Mountain')
 def test_decline_preserves_full_prefix(self):
  b=self.scene(m.STIRRINGS,'decline');self.assertEqual([b.cards[r][0] for r in b.zones[0]['library']],['Mountain','Island','Divination','Forest','Spellbook','Grizzly Bears','Shock'])
  self.assertFalse(b.zones[0]['hand'])
 def test_both_seats_zero_startup_and_actual_payment(self):
  for cid in m.MODES:
   mode,p=next(iter(m.mode_seats(cid)));b=self.scene(cid,mode,p);first_cast=next(i for i,s in enumerate(b.steps) if s[0]=='cast')
   self.assertEqual({(s[4],s[8]) for s in b.steps[:first_cast] if s[0]=='set_mana' and s[5]==0},set((a,c) for a in (0,1) for c in range(6)))
   self.assertTrue(any(s[0]=='assert_card' and s[1]=='source' and s[3]=='in_hand' and s[5]==0 for s in b.steps))
 def test_replay_includes_real_choice_and_effect(self):
  b=self.scene(m.ADDLE,'blue');ops=[s[0] for s in b.steps]
  self.assertEqual(ops.count('cast'),2);self.assertEqual(ops.count('choose_color'),2);self.assertEqual(ops.count('resolve'),2);self.assertEqual(ops[-1],'assert_recorded_state')
 def test_no_synthetic_history_or_hidden_instance_assertions(self):
  for cid in m.MODES:
   for mode,p in m.mode_seats(cid):
    b=self.scene(cid,mode,p)
    self.assertFalse(any(s[0].startswith('set_') and s[0]!='set_mana' for s in b.steps))
    self.assertFalse(any(s[0]=='assert_card' and s[1] not in ('source','reply') for s in b.steps))
 def test_nondecline_library_intent_precedes_resolution(self):
  for cid,mode in [(m.STIRRINGS,'artifact'),(m.VISION,'choose'),(m.TELLING,'split')]:
   b=self.scene(cid,mode);ops=[s[0] for s in b.steps];self.assertLess(ops.index('choose_zone_card'),ops.index('resolve'))
   after=ops.index('resolve');self.assertEqual(ops[after+1],'assert_unused_choices')

 def test_stirrings_one_human_reveal_notice_before_bottom(self):
  b=self.scene(m.STIRRINGS,'artifact');ops=[s[0] for s in b.steps]
  picks=[i for i,s in enumerate(b.steps) if s[0]=='choose_zone_card']
  self.assertEqual(b.steps[picks[0]+1][0],'choose_dialog')
  self.assertEqual(ops.count('choose_dialog'),2)
  b=self.scene(m.STIRRINGS,'artifact',1);self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps))
  b=self.scene(m.STIRRINGS,'decline');self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps))
 def test_erasure_automatic_opponent_no_target_hint(self):
  for p in (0,1):
   b=self.scene(m.ERASURE,'discard_mill',p)
   self.assertFalse(any(s[0]=='choose_player' for s in b.steps))
   self.assertEqual(sum(s[0]=='choose_zone_card' for s in b.steps),4)
   self.assertEqual([b.cards[r][0] for r in b.zones[1-p]['graveyard']],['Hill Giant','Grizzly Bears'])
 def test_ai_empty_filtered_searches_have_real_none_inputs(self):
  b=self.scene(m.RESEARCH,'nonland_pair',1)
  self.assertEqual(sum(s[0]=='choose_zone' and s[5]==-1 for s in b.steps),4)
  b=self.scene(m.STIRRINGS,'one_ineligible',1)
  self.assertEqual(sum(s[0]=='choose_zone' and s[5]==-1 for s in b.steps),4)
 def test_ai_any_order_prefix_not_fixed_but_suffix_observed(self):
  b=self.scene(m.VISION,'alternate',1);at=next(i for i,s in enumerate(b.steps) if s[0]=='resolve')
  checks=[s for s in b.steps[at:] if s[0]=='assert_zone_card' and s[4]==1]
  self.assertFalse(any(s[7]<4 for s in checks));self.assertTrue(any(s[7]==4 for s in checks))
 def test_denied_payment_uses_actual_cast_not_legality_callback(self):
  for cid in m.MODES:
   b=self.scene(cid,'short_mana');self.assertFalse(any(s[0]=='can_cast' for s in b.steps))
   self.assertEqual(sum(s[0]=='cast' and s[5]==0 for s in b.steps),2)

 def test_follower_population_and_no_pilot_mode_drift(self):
  self.assertEqual(len(m.NEW_MODES),27);self.assertFalse(m.PILOT_IDS & m.NEW_MODES.keys())
  self.assertEqual(set(m.MODES),m.PILOT_IDS|m.NEW_MODES.keys())
 def test_printed_predicates_reject_typed_foils(self):
  self.assertFalse(m.printed_eligible(self.oracle['Forest'],'nonland'))
  self.assertFalse(m.printed_eligible(self.oracle['Divination'],'mv4'))
  self.assertTrue(m.printed_eligible(self.oracle['Hill Giant'],'mv4'))
  self.assertTrue(m.printed_eligible(self.oracle['History of Benalia'],'historic'))
  self.assertFalse(m.printed_eligible(self.oracle['Grizzly Bears'],'historic'))
 def test_named_exile_real_search_intents_and_other_owner_negative(self):
  b=self.scene(m.LOBOTOMY,'named_zones');self.assertEqual(b.shuffles,[0,1])
  self.assertEqual(sum(b.cards[r][0]=='Divination' for r in b.zones[1]['exile']),5)
  self.assertEqual(sum(b.cards[r][0]=='Divination' for r in b.zones[0]['graveyard']),1)
  self.assertEqual(sum(s[0]=='choose_zone_card' for s in b.steps),12)
 def test_creature_exception_uses_legal_retiring_extra_prompt_probe(self):
  b=self.scene(m.MEDITATION,'creature');self.assertEqual([b.cards[r][0] for r in b.zones[0]['graveyard']],['Hill Giant','Walking Corpse','Mystic Meditation'])
  self.assertEqual(sum(s[0]=='choose_optional_zone' for s in b.steps),2)
  self.assertFalse(any(s[0]=='assert_forced_zone_choices' and s[5] for s in b.steps))
 def test_artifact_is_not_a_creature_discard_exception(self):
  b=self.scene(m.MEDITATION,'artifact_is_not_exception');self.assertEqual([b.cards[r][0] for r in b.zones[0]['graveyard']],['Hill Giant','Spellbook','Divination','Mystic Meditation'])
  self.assertEqual(sum(s[0]=='assert_forced_zone_choices' and s[5]==1 for s in b.steps),2)
 def test_all_matching_lair_keeps_later_eligible_after_foil(self):
  b=self.scene(m.LAIR,'leading_foil');self.assertEqual([b.cards[r][0] for r in b.zones[0]['hand']],['Grizzly Bears'])
  self.assertEqual([b.cards[r][0] for r in b.zones[0]['library']],['Island','Swamp','Fervor'])
  self.assertEqual(sum(s[0]=='choose_optional_zone' for s in b.steps),2)
 def test_live_domain_and_artifact_counts_exclude_opponent(self):
  self.assertEqual(self.scene(m.COUNSEL,'duplicates').window,2)
  self.assertEqual(self.scene(m.COUNSEL,'foe_only').window,0)
  self.assertEqual(self.scene(m.MACHINATE,'artifact_creature').window,1)
  self.assertEqual(self.scene(m.MACHINATE,'foe_only').window,0)
 def test_random_bottom_observes_multiset_and_untouched_suffix(self):
  b=self.scene(m.SHIMMER,'choose');self.assertEqual(b.unordered[0],{4,5,6})
  self.assertEqual([b.cards[r][0] for r in b.zones[0]['library'][:4]],['Spellbook','Fervor','Mountain','Island'])
 def test_split_choice_does_not_double_count_dryad(self):
  b=self.scene(m.GIFT,'dual_type',1);self.assertEqual([b.cards[r][0] for r in b.zones[1]['hand']],['Dryad Arbor','Forest'])
 def test_ai_automatic_names_and_discards_are_not_guessed(self):
  self.assertEqual({p for mode,p in m.mode_seats(m.PRY) if mode=='name_match'},{0})
  b=self.scene(m.SYPHON,'two_available',1);self.assertEqual([b.cards[r][0] for r in b.zones[0]['hand']],['Forest'])
 def test_vapors_life_uses_chosen_oracle_mana_value(self):
  self.assertEqual(self.scene(m.VAPORS,'chosen_value').life[0],23)
  self.assertEqual(self.scene(m.VAPORS,'zero_value').life[0],20)

if __name__=='__main__':unittest.main()
