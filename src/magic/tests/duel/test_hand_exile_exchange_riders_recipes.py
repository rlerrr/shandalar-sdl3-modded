"""Local whole-record and actual-action controls; ordinary unittest discovery."""
import copy,json,pathlib,sys,unittest
HERE=pathlib.Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel').is_dir());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import hand_exile_exchange_riders_recipes as m
class Contract(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.p=json.loads(m.PROFILE.read_bytes());cls.o={n:v['oracle'] for g in ('sources','witnesses') for n,v in cls.p[g].items()};cls.rows={n:v['registry'] for g in ('sources','witnesses') for n,v in cls.p[g].items()}
 def scene(self,cid,p=0):
  row=next(v['registry'] for v in self.p['sources'].values() if v['registry']['csvid']==cid);b=m.Scene(row,p,m.MODES[cid][0],self.rows,self.o);b.play();return b
 def declaration(self,cid):
  p=next(v for v in self.p['sources'].values() if v['registry']['csvid']==cid);d=dict(family=m.FAMILY,version=2,params=dict(csvid=cid,mana_cost=p['oracle']['mana_cost']),oracle_text=p['oracle']['oracle_text'],variants=m.variants(dict(csvid=cid)));return p,d
 def test_exact_four_sources_and_two_modal_mirrors(self):
  self.assertEqual(set(m.MODES),{4019,5441,3268,12889,8600});self.assertEqual(len(self.p['sources']),5);self.assertIn(8600,m.MODES);self.assertEqual(len(m.EARLY_CONTROLS),6);self.assertEqual(list(m.mode_seats(m.RACK))[:2],[('exchange',0),('exchange',1)]);self.assertEqual(list(m.mode_seats(m.BROKER))[:2],[('linked_return',0),('linked_return',1)])
 def test_whole_oracle_and_parameter_guard(self):
  for cid in m.MODES:
   p,d=self.declaration(cid);self.assertEqual(m.spec(d,p['oracle'])['csvid'],cid);changed=copy.deepcopy(p['oracle']);changed['oracle_text']='Draw a card.'
   with self.assertRaises(ValueError):m.spec(d,changed)
   d['params']['native_override']=1
   with self.assertRaises(ValueError):m.spec(d,p['oracle'])
 def test_variant_and_whole_witness_guard(self):
  p,d=self.declaration(m.JAR);d['variants']*=2
  with self.assertRaises(ValueError):m.spec(d,p['oracle'])
  o=copy.deepcopy(self.o);o['Craw Wurm']['mana_cost']='{0}'
  with self.assertRaises(ValueError):m.validate_witnesses(o,self.rows)
 def test_actual_paid_entry_and_snapshot_replay(self):
  for cid in m.MODES:
   for mode,p in m.mode_seats(cid):
    b=self.scene(cid,p);self.assertEqual(sum(s[0]=='cast' and s[1]=='source' and s[5]==1 for s in b.steps),2);self.assertEqual(b.pools,[[0]*6,[0]*6]);self.assertEqual(b.steps[-1][0],'assert_recorded_state');self.assertFalse(any(s[0]=='require_can_cast' for s in b.steps))
 def test_no_forged_hidden_visibility_or_legacy_history(self):
  bad={'set_life','set_counter','set_history','set_power','set_toughness','set_sick','set_face_down','create_legacy','dispatch_event'}
  for cid in m.MODES:self.assertTrue(bad.isdisjoint(s[0] for s in self.scene(cid).steps))
 def test_jar_draw_seven_then_real_discard_and_original_return(self):
  b=self.scene(m.JAR);self.assertEqual(self.o['Memory Jar']['mana_cost'],'{5}');self.assertEqual(b.cards['source'][2],'graveyard')
  for p in (0,1):self.assertEqual(len(b.zones[p]['hand']),2);self.assertEqual(len(b.zones[p]['library']),13);self.assertEqual(sum(b.cards[r][0]=='Craw Wurm' for r in b.zones[p]['graveyard']),7);self.assertEqual([b.cards[r][0] for r in b.zones[p]['exile']],['Ornithopter'])
  self.assertEqual(sum(s[0]=='activate' and s[1]=='source' for s in b.steps),2);self.assertTrue(any(s[0]=='cleanup' for s in b.steps))
 def test_jar_hidden_exile_window_uses_counts_not_identities(self):
  b=self.scene(m.JAR);start=next(i for i,s in enumerate(b.steps) if s[0]=='activate');end=next(i for i,s in enumerate(b.steps) if s[0]=='cleanup');window=b.steps[start:end];self.assertFalse(any(s[0]=='assert_zone_multiplicity' and s[6]==4 for s in window));self.assertEqual(sum(s[0]=='assert_zone' and s[6]==4 and s[5]==3 for s in window),2)
 def test_suppress_current_eot_does_not_replace_next_target_turn(self):
  b=self.scene(m.SUPPRESS);self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual([b.cards[r][0] for r in b.zones[1]['hand']],['Forest','Island']);self.assertEqual(len(b.zones[0]['hand']),1);self.assertEqual([len(b.zones[p]['library']) for p in (0,1)],[20,20]);self.assertFalse(any(s[0] in ('draw_step','upkeep_step','ai_turns') for s in b.steps));self.assertEqual([(s[0],s[5]) for s in b.steps if s[0]=='advance_scheduled_turn'],[('advance_scheduled_turn',1),('advance_scheduled_turn',0)]*2)
 def test_rack_human_order_and_ai_equivalent_homogeneous_witnesses(self):
  for p in (0,1):
   b=self.scene(m.RACK,p);self.assertTrue(b.tapped['source']);self.assertEqual(len(b.zones[p]['hand']),3);self.assertEqual(len(b.zones[p]['library']),20);self.assertEqual([b.cards[r][0] for r in b.zones[p]['library'][:2]],['Forest','Island'] if p==0 else ['Forest','Forest']);self.assertEqual(sum(s[0]=='choose_zone_card' for s in b.steps),6 if p==0 else 4);self.assertEqual(sum(s[0]=='choose_zone' for s in b.steps),4 if p==0 else 2)
 def test_broker_real_maturity_tap_draw_exile_and_paid_ub_return(self):
  self.assertEqual(self.o['Bane Alley Broker']['mana_cost'],'{1}{U}{B}');self.assertEqual((self.o['Bane Alley Broker']['power'],self.o['Bane Alley Broker']['toughness']),('0','3'))
  for p in (0,1):
   b=self.scene(m.BROKER,p);self.assertEqual(b.cards['cargo'][2],'hand');self.assertEqual([b.cards[r][0] for r in b.zones[p]['hand']],['Craw Wurm','Forest']);self.assertEqual(len(b.zones[p]['library']),19);self.assertTrue(b.tapped['source']);self.assertTrue(any(s[0]=='require_card' and s[3]=='sick' and s[5]==0 for s in b.steps));self.assertEqual(sum(s[0]=='activate' and s[1]=='source' and s[5]==1 for s in b.steps),4)
 def test_broker_human_show_and_ai_picker_are_distinct_real_paths(self):
  a,b=self.scene(m.BROKER,0),self.scene(m.BROKER,1);self.assertEqual([(s[4],s[5]) for s in a.steps if s[0]=='choose_dialog'],[(0,0),(0,2),(0,1)]*2);self.assertEqual([(s[4],s[5]) for s in b.steps if s[0]=='choose_dialog'],[(1,0),(1,1)]*2);self.assertEqual(sum(s[0]=='activate' and s[5]==0 for s in a.steps),2);self.assertFalse(any(s[0]=='activate' and s[5]==0 for s in b.steps));self.assertEqual(sum(s[0]=='choose_zone_card' for s in a.steps),6);self.assertEqual(sum(s[0]=='choose_zone_card' for s in b.steps),2)
 def test_draw_steps_and_ai_turns_do_not_add_unrelated_cards(self):
  for cid in m.MODES:self.assertFalse(any(s[0] in ('draw_step','ai_turns') for s in self.scene(cid).steps))
 def test_jar_measured_human_discard_plan_is_seven_per_snapshot(self):
  b=self.scene(m.JAR);plans=[s for s in b.steps if s[0]=='choose_zone_card'];self.assertEqual(len(plans),14);self.assertTrue(all(s[4]==0 and s[5]==self.rows['Craw Wurm']['csvid'] for s in plans));first_eot=next(i for i,s in enumerate(b.steps) if s[0]=='cleanup');before=b.steps[:first_eot];self.assertEqual(sum(s[0]=='choose_zone_card' for s in before),7);self.assertTrue(any(s[0]=='resolve' for s in before));self.assertFalse(any(s[0]=='choose_zone_card' and s[4]==1 for s in b.steps))



class Matrix(Contract):
 def modeled(self,cid,mode,p=0):
  row=next(v['registry'] for v in self.p['sources'].values() if v['registry']['csvid']==cid);b=m.Scene(row,p,mode,self.rows,self.o);b.play();return b
 def test_explicit_unique_mirrors_and_single_ai_tapped_boundary(self):
  labels=[(c,a,p) for c in m.MODES for a,p in m.mode_seats(c)];self.assertEqual(len(labels),73);self.assertEqual(len(set(labels)),73);self.assertNotIn((m.BROKER,'tapped',0),labels)
 def test_all_actual_models_are_schema_shaped_without_trackers(self):
  from generate_cases import OPS
  forbidden={'set_life','set_counter','set_history','set_sick','create_legacy','dispatch_event','draw_step','ai_turns'}
  for c in m.MODES:
   for mode,p in m.mode_seats(c):
    b=self.modeled(c,mode,p);self.assertTrue(forbidden.isdisjoint(s[0] for s in b.steps));self.assertTrue(all(s[0] in OPS for s in b.steps));self.assertEqual(len(list(m.shaped_steps(b.steps))),len(b.steps));self.assertEqual(b.steps[-1][0],'assert_recorded_state');self.assertEqual(b.pools,[[0]*6,[0]*6])
 def test_jar_empty_one_asymmetric_return_originals_and_discard_current(self):
  for p in (0,1):
   for mode in ('empty','one','asymmetric'):
    b=self.modeled(m.JAR,mode,p)
    for q in (0,1):
     self.assertEqual(len(b.zones[q]['hand']),0 if mode=='empty' else 1 if mode=='one' or q==p else 3);self.assertEqual(len(b.zones[q]['library']),13);self.assertEqual(sum(b.cards[r][0]=='Craw Wurm' for r in b.zones[q]['graveyard']),7)
    self.assertEqual(sum(s[0]=='choose_zone_card' and s[4]==0 for s in b.steps),14)
 def test_jar_late_draw_discards_nine_not_only_original_seven(self):
  for p in (0,1):
   b=self.modeled(m.JAR,'late_draw',p);self.assertEqual(len(b.zones[p]['library']),10);self.assertEqual(sum(b.cards[r][0]=='Craw Wurm' for r in b.zones[p]['graveyard']),9);self.assertEqual(b.cards[f'deck{p}_0'][2],'graveyard');self.assertEqual(sum(s[0]=='choose_zone_card' and s[4]==0 for s in b.steps),18 if p==0 else 14)
 def test_suppress_own_next_turn_not_current_or_opponent_eot(self):
  for p in (0,1):
   b=self.modeled(m.SUPPRESS,'own_target',p);self.assertEqual(b.cards['own_foil'][2],'hand');self.assertEqual([(s[5]) for s in b.steps if s[0]=='advance_scheduled_turn'],[1-p,p,1-p]*2);self.assertFalse(any(s[0]=='choose_zone_card' for s in b.steps))
 def test_suppress_late_draw_is_separate_from_linked_return(self):
  for p in (0,1):
   b=self.modeled(m.SUPPRESS,'late_card',p);self.assertEqual(len(b.zones[1-p]['hand']),3);self.assertEqual(len(b.zones[1-p]['library']),19);self.assertTrue(any(s[0]=='activate' and s[1]=='tome' for s in b.steps))
 def test_rack_zero_pays_and_taps_without_drawing(self):
  for p in (0,1):
   b=self.modeled(m.RACK,'zero',p);self.assertEqual(len(b.zones[p]['hand']),3);self.assertEqual(len(b.zones[p]['library']),20);self.assertTrue(b.tapped['source']);self.assertEqual(sum(s[0]=='choose_zone_card' for s in b.steps),0);self.assertEqual(sum(s[0]=='choose_zone' for s in b.steps),2)
 def test_rack_one_has_exact_single_top_notice_after_selection_done(self):
  for p in (0,1):
   b=self.modeled(m.RACK,'one',p);self.assertEqual([b.cards[r][0] for r in b.zones[p]['library'][:1]],['Forest']);self.assertEqual(sum(s[0]=='choose_zone' for s in b.steps),4);self.assertEqual(sum(s[0]=='choose_zone_card' for s in b.steps),2)
 def test_rack_three_explicit_human_order_and_homogeneous_ai_order(self):
  for p in (0,1):
   b=self.modeled(m.RACK,'three',p);self.assertEqual([b.cards[r][0] for r in b.zones[p]['library'][:3]],['Forest','Island','Swamp'] if p==0 else ['Forest']*3);self.assertEqual(len(b.zones[p]['hand']),5)
 def test_put_not_draw_contrast_uses_paid_recall_and_paid_damage_carrier(self):
  for p in (0,1):
   b=self.modeled(m.RACK,'put_not_draw',p);self.assertEqual(b.life[p],17);self.assertEqual(b.life[1-p],18);self.assertEqual(b.cards['draw_witness'][2],'graveyard');self.assertEqual(b.cards['damage_carrier'][2],'graveyard');self.assertTrue(any(s[0]=='cleanup' for s in b.steps));self.assertEqual(sum(s[0]=='cast' and s[1]=='draw_witness' for s in b.steps),2)
 def test_broker_drawn_card_return_is_real_new_draw_not_initial_cargo(self):
  for p in (0,1):
   b=self.modeled(m.BROKER,'drawn_card',p);self.assertEqual(b.cards[f'deck{p}_0'][2],'hand');self.assertEqual(b.cards['cargo'][2],'hand');self.assertEqual(len(b.zones[p]['library']),19)
 def test_broker_new_source_does_not_return_old_link(self):
  for p in (0,1):
   b=self.modeled(m.BROKER,'source_lost',p);self.assertEqual(b.cards['cargo'][2],'exile');self.assertEqual(b.cards['cargo2'][2],'hand');self.assertEqual(sum(s[0]=='cast' and s[1]=='source' for s in b.steps),4);self.assertTrue(any(s[0]=='bind_hand' and s[1]=='source' for s in b.steps))
 def test_sick_and_tapped_boundaries_do_not_force_disabled_dialog(self):
  for p in (0,1):
   b=self.modeled(m.BROKER,'sick',p);self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps));self.assertEqual(len(b.zones[p]['library']),20)
  b=self.modeled(m.BROKER,'tapped',1);self.assertEqual([(s[4],s[5]) for s in b.steps if s[0]=='choose_dialog'],[(1,0),(1,1)]*2)
 def test_real_counterspell_and_source_shortage_preserve_unreached_effects(self):
  for c in (m.JAR,m.SUPPRESS,m.RACK,m.BROKER):
   for p in (0,1):
    b=self.modeled(c,'countered',p);self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(b.cards['reply'][2],'graveyard');self.assertEqual([len(b.zones[q]['library']) for q in (0,1)],[20,20]);self.assertTrue(any(s[0]=='cast_response' for s in b.steps))
    a=self.modeled(c,'short_fee',p);self.assertFalse(any(s[0]=='choose_dialog' for s in a.steps));self.assertFalse(any(s[0]=='require_can_cast' for s in a.steps));self.assertEqual(a.cards['source'][2],'battlefield' if c==m.RACK else 'hand')
 def test_three_card_human_reorder_accounts_for_reverse_push(self):
  b=self.modeled(m.RACK,'three',0);plans=[s[5] for s in b.steps if s[0] in ('choose_zone_card','choose_zone')];self.assertEqual(plans,[91,126,239,-1,126,91,-1]*2)
 def test_human_reentry_return_cost_guard_precedes_retrieval_plan(self):
  b=self.modeled(m.BROKER,'source_lost',0);at=next(i for i,s in enumerate(b.steps) if s[0]=='require_card' and s[3]=='tapped');self.assertEqual(b.steps[at-1][0],'activate');self.assertEqual(b.steps[at-1][5],1);self.assertEqual(b.steps[at][5],1);later=next(i for i,s in enumerate(b.steps[at+1:],at+1) if s[0]=='choose_zone_card');self.assertGreater(later,at);self.assertEqual(b.steps[later][5],126)
 def test_magus_paid_three_blue_blue_and_true_maturity_before_sacrifice(self):
  b=self.modeled(m.MAGUS,'swap_restore',0);self.assertEqual(self.o['Magus of the Jar']['mana_cost'],'{3}{U}{U}');self.assertEqual((self.o['Magus of the Jar']['power'],self.o['Magus of the Jar']['toughness']),('3','3'));self.assertEqual(b.cards['source'][2],'graveyard');first=next(i for i,s in enumerate(b.steps) if s[0]=='activate');prefix=b.steps[:first];self.assertEqual(sum(s[0]=='advance_scheduled_turn' for s in prefix),2);self.assertEqual(sum(s[0]=='untap_step' for s in prefix),2);self.assertTrue(any(s[0]=='require_card' and s[3]=='sick' and s[5]==0 for s in prefix));self.assertEqual(sum(s[0]=='choose_zone_card' for s in b.steps),14)
  for q in (0,1):self.assertEqual([b.cards[r][0] for r in b.zones[q]['hand']],['Forest','Island']);self.assertEqual(len(b.zones[q]['library']),13);self.assertEqual(sum(b.cards[r][0]=='Craw Wurm' for r in b.zones[q]['graveyard']),7)
 def test_magus_full_mirrors_empty_one_and_asymmetric_originals(self):
  self.assertEqual(len(list(m.mode_seats(m.MAGUS))),18)
  for p in (0,1):
   for mode in ('empty','one','asymmetric'):
    b=self.modeled(m.MAGUS,mode,p)
    for q in (0,1):self.assertEqual(len(b.zones[q]['hand']),0 if mode=='empty' else 1 if mode=='one' or q==p else 3);self.assertEqual(len(b.zones[q]['library']),13);self.assertEqual(sum(b.cards[r][0]=='Craw Wurm' for r in b.zones[q]['graveyard']),7)
    self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(sum(s[0]=='choose_zone_card' for s in b.steps),14)
 def test_magus_late_actual_draw_is_nine_current_discards(self):
  for p in (0,1):
   b=self.modeled(m.MAGUS,'late_draw',p);self.assertEqual(len(b.zones[p]['library']),10);self.assertEqual(sum(b.cards[r][0]=='Craw Wurm' for r in b.zones[p]['graveyard']),9);self.assertEqual(sum(s[0]=='choose_zone_card' for s in b.steps),18 if p==0 else 14)
 def test_magus_tap_and_sickness_denials_do_not_sacrifice_or_exchange(self):
  for p in (0,1):
   for mode in ('sick','tapped'):
    b=self.modeled(m.MAGUS,mode,p);self.assertEqual(b.cards['source'][2],'battlefield');self.assertEqual([len(b.zones[q]['library']) for q in (0,1)],[20,20]);self.assertFalse(any(s[0]=='choose_zone_card' for s in b.steps));self.assertTrue(any(s[0]=='activate' and s[1]=='source' and s[5]==0 for s in b.steps))
    if mode=='tapped':self.assertTrue(any(s[0]=='activate' and s[1]=='icy' and s[5]==1 for s in b.steps));self.assertTrue(b.tapped['source'])
 def test_magus_paid_spell_counter_and_genuine_blue_shortage(self):
  for p in (0,1):
   b=self.modeled(m.MAGUS,'countered',p);self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(b.cards['reply'][2],'graveyard');self.assertFalse(any(s[0]=='activate' for s in b.steps));a=self.modeled(m.MAGUS,'short_fee',p);self.assertEqual(a.cards['source'][2],'hand');self.assertFalse(any(s[0]=='require_can_cast' for s in a.steps))
if __name__=='__main__':unittest.main()




