"""Self-contained discovery guards for real reveal choices and printed effects."""
import ast,copy,importlib.util,inspect,sys,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel').is_dir());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
spec=importlib.util.spec_from_file_location('_guarded_hand_reveal',HERE/'hand_reveal_counted_effects_recipes.py');m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
class Contract(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.p=m.pins();cls.o={n:p['oracle'] for g in ('sources','witnesses') for n,p in cls.p[g].items()};cls.rows={n:p['registry'] for g in ('sources','witnesses') for n,p in cls.p[g].items()}
 def scene(self,cid,mode='one',p=0):
  row=next(v['registry'] for v in self.p['sources'].values() if v['registry']['csvid']==cid);b=m.Scene(row,p,mode,self.rows,self.o);b.play();return b
 def declaration(self,cid):
  p=next(v for v in self.p['sources'].values() if v['registry']['csvid']==cid);s=dict(csvid=cid,mana_cost=p['oracle']['mana_cost']);return p,dict(family=m.FAMILY,version=2,params=s,oracle_text=p['oracle']['oracle_text'],variants=m.variants(s))
 def test_exact_eight(self):self.assertEqual(m.PILOT_IDS,{4184,4145,4186,4159,10050,4182,8411,4164});self.assertEqual(len(self.p['sources']),12)
 def test_complete_record_guard(self):
  p,d=self.declaration(m.FROST)
  for k,v in (('oracle_text','Counter target spell.'),('mana_cost','{1}'),('power','2'),('keywords',['Flying'])):
   o=copy.deepcopy(p['oracle']);o[k]=v
   with self.assertRaises(ValueError):m.spec(d,o)
 def test_exact_cost_params(self):
  p,d=self.declaration(m.IVY);d['params']['mana_cost']='{G}'
  with self.assertRaises(ValueError):m.spec(d,p['oracle'])
 def test_duplicate_unknown_variants_rejected(self):
  p,d=self.declaration(m.GIFT)
  for vs in (['one_0','one_0'],['fake_reveal_1'],['manual_subset_1']):
   d['variants']=vs
   with self.assertRaises(ValueError):m.spec(d,p['oracle'])
 def test_witness_whole_record_guard(self):
  o=copy.deepcopy(self.o);o['Spined Wurm']['power']='4'
  with self.assertRaises(ValueError):m.validate_witnesses(o,self.rows)
 def test_both_actors_except_human_subset(self):
  for cid in m.MODES:
   for mode in m.MODES[cid]:self.assertEqual([p for mm,p in m.mode_seats(cid) if mm==mode],[0] if mode=='manual_subset' else [0,1])
 def test_actual_source_is_paid_and_removed_from_logical_hand(self):
  for cid in m.MODES:
   b=self.scene(cid);self.assertTrue(any(s[0]=='require_card' and s[1]=='source' and s[3]=='in_hand' and s[5]==0 for s in b.steps));self.assertNotIn('source',b.zones[b.actor]['hand']);self.assertEqual(sum(s[0]=='cast' and s[1]=='source' and s[5]==1 for s in b.steps),2)
 def test_no_raw_creature_cast_preflight(self):
  for cid in (m.IVY,m.NIGHT,m.METAL,m.GODSPEAKER,m.FROST):self.assertFalse(any(s[0]=='require_can_cast' and s[1]=='source' for s in self.scene(cid).steps))
 def test_revealed_cards_remain_in_hand(self):
  for cid in m.MODES:
   b=self.scene(cid,'three')
   for r in b.selected:self.assertEqual(b.cards[r][2],'hand')
 def test_zero_no_notice(self):
  for cid in m.MODES:
   for p in (0,1):
    b=self.scene(cid,'zero',p);self.assertEqual(len(b.selected),0);self.assertFalse(any(s[0]=='choose_zone' for s in b.steps) if p==1 else False)
 def test_human_subset_stops_with_eligible_remaining(self):
  b=self.scene(m.CINDER,'manual_subset');self.assertEqual(len(b.reveal_refs),3);self.assertEqual(len(b.selected),1);self.assertEqual(b.life,[20,19]);self.assertEqual(sum(s[0]=='choose_zone_card' for s in b.steps),2)
 def test_source_qualified_notice_actor_one_is_chooser_zero(self):
  for cid in m.MODES:
   b=self.scene(cid,'one',1);zs=[s for s in b.steps if s[0]=='choose_zone'];self.assertEqual([s[4] for s in zs],[0,0]);self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps))
 def test_manual_mode_precedes_named_reveals_and_done(self):
  b=self.scene(m.JASMINE);ops=[s[0] for s in b.steps];a=ops.index('choose_dialog');self.assertEqual(ops[a:a+4],['choose_dialog','choose_zone_card','choose_zone','choose_zone'])
 def test_multicolor_counts_once(self):
  for cid in (m.CINDER,m.JASMINE,m.IVY,m.NIGHT,m.GIFT,m.FROST):self.assertEqual(len(self.scene(cid,'mixed').selected),1)
 def test_other_controller_matching_cards_are_foils(self):
  for cid in m.MODES:
   b=self.scene(cid,'one');self.assertEqual(len(b.selected),1);self.assertEqual(len(b.zones[b.foe]['hand']),2)
 def test_colorless_forest_not_green_card(self):
  self.assertEqual(self.o['Forest']['colors'],[]);self.assertEqual(self.o['Forest']['color_identity'],['G']);self.assertEqual(self.scene(m.GIFT,'zero').cards['foil0_0'][2],'hand')
 def test_cinder_damage_player_and_creature(self):
  b=self.scene(m.CINDER,'three');self.assertEqual(b.life,[20,17]);b=self.scene(m.CINDER,'creature');self.assertEqual(b.damage['mark'],1);self.assertEqual(b.cards['mark'][1],1)
 def test_cinder_own_target(self):
  b=self.scene(m.CINDER,'own_creature');self.assertEqual(b.cards['mark'][1],0);self.assertEqual(b.damage['mark'],1)
 def test_cinder_planeswalker_real_loyalty(self):
  b=self.scene(m.CINDER,'planeswalker');self.assertEqual(b.loyalty,2);self.assertTrue(any(s[0]=='assert_counter' and s[3]=='loyalty' and s[5]==2 for s in b.steps))
 def test_lost_spell_target_no_reveal(self):
  b=self.scene(m.CINDER,'target_lost');self.assertEqual(b.cards['mark'][2],'hand');self.assertEqual(b.life,[20,20]);self.assertFalse(any(s[0]=='choose_zone' for s in b.steps));self.assertTrue(any(s[0]=='cast_response' for s in b.steps))
 def test_jasmine_two_life_per_card(self):self.assertEqual(self.scene(m.JASMINE,'three').life,[26,20]);self.assertEqual(self.scene(m.JASMINE,'zero').life,[20,20])
 def test_seer_tap_fee_and_pending_before_reveal(self):
  for cid in (m.IVY,m.NIGHT):
   b=self.scene(cid);a=next(i for i,s in enumerate(b.steps) if s[0]=='activate');r=next(i for i,s in enumerate(b.steps) if s[0]=='choose_dialog');self.assertLess(a,r);self.assertTrue(b.tapped);self.assertEqual(sum(s[0]=='untap_step' for s in b.steps),4)
 def test_ivy_both_target_controllers_and_cleanup(self):
  self.assertEqual(self.scene(m.IVY).pt('mark'),[5,5]);self.assertEqual(self.scene(m.IVY,'own_creature').cards['mark'][1],0);b=self.scene(m.IVY,'cleanup');self.assertEqual(b.pt('mark'),[4,4]);self.assertFalse(b.temporary)
 def test_nightshade_lethal_and_cleanup(self):
  b=self.scene(m.NIGHT,'lethal');self.assertEqual(b.cards['mark'][2],'graveyard');self.assertEqual(b.pt('mark'),[-1,-1]);self.assertEqual(self.scene(m.NIGHT,'cleanup').pt('mark'),[4,4])
 def test_fresh_and_short_fee_do_not_reveal_or_tap(self):
  for cid in (m.IVY,m.NIGHT):
   for mode in ('fresh','short_fee'):
    b=self.scene(cid,mode);self.assertFalse(b.tapped);self.assertFalse(any(s[0]=='choose_zone' for s in b.steps));self.assertTrue(any(s[0]=='activate' and s[5]==0 for s in b.steps))
 def test_already_tapped_denial_uses_actual_first_activation(self):
  for cid in (m.IVY,m.NIGHT,m.METAL,m.GODSPEAKER):
   b=self.scene(cid,'tapped');self.assertEqual([s[5] for s in b.steps if s[0]=='activate'],[1,0,1,0]);self.assertTrue(b.tapped)
 def test_mana_ability_immediate_no_resolve_after_activation(self):
  for cid in (m.METAL,m.GODSPEAKER):
   b=self.scene(cid,'three');i=next(i for i,s in enumerate(b.steps) if s[0]=='activate');self.assertEqual([s[0] for s in b.steps[i:i+3]],['activate','assert_unused_choices','assert_stack']);self.assertEqual(b.steps[i+2][5],0)
 def test_metalworker_two_colorless_per_artifact(self):
  b=self.scene(m.METAL,'three');self.assertTrue(any(s[0]=='assert_mana' and s[8]==0 and s[5]==6 for s in b.steps));self.assertEqual(len(self.scene(m.METAL,'mixed').selected),2)
 def test_godspeaker_exact_power_threshold(self):
  b=self.scene(m.GODSPEAKER,'mixed');self.assertEqual([self.cards_power(b,r) for r in b.selected],[5,6]);self.assertEqual(self.o['Rumbling Baloth']['power'],'4');self.assertTrue(any(s[0]=='assert_mana' and s[8]==3 and s[5]==2 for s in b.steps))
 def cards_power(self,b,r):return int(self.o[b.cards[r][0]]['power'])
 def test_real_produced_mana_spent(self):
  for cid in (m.METAL,m.GODSPEAKER):
   b=self.scene(cid,'spend');self.assertEqual(b.cards['spend'][2],'battlefield');self.assertEqual(sum(s[0]=='cast' and s[1]=='spend' for s in b.steps),2);self.assertEqual(b.pools,[list(m.ZERO),list(m.ZERO)])
 def test_gift_count_and_only_own_enchantments(self):
  b=self.scene(m.GIFT,'three');self.assertEqual([b.cards['return'+str(i)][2] for i in range(3)],['hand']*3);self.assertEqual(b.cards['foe_enchantment'][2],'graveyard');self.assertEqual(b.cards['old_grave0'][2],'graveyard')
 def test_gift_shroud_gap_is_explicit_not_unused_input(self):
  self.assertNotIn('grave_shroud',m.MODES[m.GIFT]);self.assertTrue(any('shrouded-grave contrast is held' in x for x in m.GAPS[m.GIFT]))
 def test_martyr_actual_cost_before_counter_resolution(self):
  b=self.scene(m.FROST);self.assertEqual(b.cards['source'][2],'graveyard');ops=[s[0] for s in b.steps];self.assertLess(ops.index('activate_response'),ops.index('resolve_response'));self.assertEqual(len(b.zones[b.foe]['library']),12)
 def test_martyr_zero_and_paid_allow_actual_parent_draw(self):
  for mode in ('zero','tax_paid'):
   b=self.scene(m.FROST,mode);self.assertEqual(len(b.zones[b.foe]['library']),10);self.assertEqual(b.cards['parent'][2],'graveyard')
 def test_martyr_decline_exact_payment_remains_until_cleanup(self):
  b=self.scene(m.FROST,'tax_decline');self.assertEqual(len(b.zones[b.foe]['library']),12);self.assertTrue(any(s[0]=='choose_dialog' and s[4]==1 and s[5]==1 for s in b.steps))
 def test_martyr_no_stack_and_short_fee(self):
  for mode in ('no_stack','short_fee'):
   b=self.scene(m.FROST,mode);self.assertEqual(b.cards['source'][2],'battlefield');self.assertFalse(any(s[0]=='choose_zone' for s in b.steps))
 def test_exact_short_cast_and_real_counterspell(self):
  for cid in m.MODES:
   self.assertEqual(self.scene(cid,'short_mana').cards['source'][2],'hand');b=self.scene(cid,'countered');self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(b.cards['reply'][2],'graveyard');self.assertFalse(any(s[0]=='choose_zone' for s in b.steps))
 def test_no_fake_state_and_replay_every_case(self):
  for cid in m.MODES:
   for mode,p in m.mode_seats(cid):
    b=self.scene(cid,mode,p);self.assertFalse(any(s[0].startswith('set_') and s[0]!='set_mana' for s in b.steps));self.assertTrue(all(r[4] in (0,1) for r in b.setup));self.assertEqual(b.steps[-1][0],'assert_recorded_state')
 def test_no_unordered_serialization(self):self.assertFalse(any(isinstance(n,ast.For) and isinstance(n.iter,(ast.Set,ast.SetComp)) for n in ast.walk(ast.parse(inspect.getsource(m)))))


class ArtifactCastingContract(unittest.TestCase):
 setUpClass=classmethod(Contract.setUpClass.__func__)
 scene=Contract.scene
 def test_mind_stone_uses_real_cast_and_cost_not_raw_callback(self):
  for p in (0,1):
   b=self.scene(m.METAL,'spend',p);self.assertFalse(any(s[0]=='require_can_cast' and s[1]=='spend' for s in b.steps));self.assertEqual(sum(s[0]=='cast' and s[1]=='spend' and s[5]==1 for s in b.steps),2);self.assertEqual(sum(s[0]=='require_card' and s[1]=='spend' and s[3]=='in_hand' and s[5]==0 for s in b.steps),2);self.assertEqual(b.cards['spend'][2],'battlefield')
   for v in (4,2):self.assertTrue(any(s[0]=='assert_mana' and s[4]==p and s[8]==0 and s[5]==v for s in b.steps))
 def test_other_source_raw_queries_still_present(self):
  for cid in (m.CINDER,m.JASMINE,m.GIFT):self.assertEqual(sum(s[0]=='require_can_cast' and s[1]=='source' for s in self.scene(cid).steps),2)


class FollowerContract(unittest.TestCase):
 setUpClass=classmethod(Contract.setUpClass.__func__)
 scene=Contract.scene
 def test_exact_four_followers(self):self.assertEqual(set(m.MODES)-m.PILOT_IDS,{4102,8410,4185,4187});self.assertEqual(len(self.p['sources']),12)
 def test_follower_whole_record_guard(self):
  for cid in (m.BRINE,m.BONES,m.SCENT_IVY,m.SCENT_NIGHT):
   pin=next(x for x in self.p['sources'].values() if x['registry']['csvid']==cid);o=copy.deepcopy(pin['oracle']);o['oracle_text']='Reveal cards.'
   with self.assertRaises(ValueError):m.classify(o,cid)
 def test_scent_own_and_foe_targets(self):
  for cid in (m.SCENT_IVY,m.SCENT_NIGHT):
   self.assertEqual(self.scene(cid).cards['mark'][1],1);self.assertEqual(self.scene(cid,'own_creature').cards['mark'][1],0)
 def test_scent_resolution_time_paid_draw(self):
  for cid,pt in ((m.SCENT_IVY,[7,7]),(m.SCENT_NIGHT,[1,1])):
   for p in (0,1):
    b=self.scene(cid,'resolution_draw',p);self.assertEqual(b.pt('mark'),pt);self.assertEqual(len(b.selected),3);self.assertEqual(b.cards['draw_spell'][2],'graveyard');self.assertEqual(sum(s[0]=='cast_response' and s[1]=='draw_spell' for s in b.steps),2)
 def test_scent_actual_target_loss_no_reveal(self):
  for cid in (m.SCENT_IVY,m.SCENT_NIGHT):
   b=self.scene(cid,'target_lost');self.assertEqual(b.cards['mark'][2],'hand');self.assertFalse(any(s[0]=='choose_zone' for s in b.steps));self.assertEqual(b.cards['source'][2],'graveyard')
 def test_scent_temporary_cleanup_and_lethal(self):
  for cid in (m.SCENT_IVY,m.SCENT_NIGHT):self.assertEqual(self.scene(cid,'cleanup').pt('mark'),[4,4])
  self.assertEqual(self.scene(m.SCENT_NIGHT,'lethal').cards['mark'][2],'graveyard')
 def test_brine_reveals_at_resolution_after_real_tap(self):
  b=self.scene(m.BRINE);ops=[s[0] for s in b.steps];self.assertLess(ops.index('activate_response'),ops.index('choose_dialog'));self.assertEqual(b.cards['source'][2],'battlefield');self.assertTrue(b.tapped);self.assertEqual(len(b.zones[1]['library']),12)
 def test_brine_pay_zero_and_decline(self):
  for mode in ('zero','tax_paid'):self.assertEqual(len(self.scene(m.BRINE,mode).zones[1]['library']),10)
  self.assertEqual(len(self.scene(m.BRINE,'tax_decline').zones[1]['library']),12)
 def test_brine_real_tapped_second_response_denial(self):
  b=self.scene(m.BRINE,'tapped');self.assertEqual([s[5] for s in b.steps if s[0]=='activate_response'],[1,0,1,0]);self.assertEqual(b.cards['parent_again'][2],'graveyard');self.assertEqual(len(b.zones[1]['library']),10)
 def test_brine_short_fee_and_fresh_preserve_source(self):
  for mode in ('short_fee','fresh'):
   b=self.scene(m.BRINE,mode);self.assertFalse(b.tapped);self.assertEqual(b.cards['source'][2],'battlefield');self.assertFalse(any(s[0]=='choose_zone' for s in b.steps));self.assertEqual(len(b.zones[1]['library']),10)
 def test_bones_any_card_types_and_real_sacrifice(self):
  b=self.scene(m.BONES,'three');self.assertEqual([b.cards['exile_target'+str(i)][2] for i in range(3)],['exile']*3);self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual([b.cards['exile_target'+str(i)][0] for i in range(3)],['Island','Shock','Spellbook']);self.assertEqual(b.cards['black_grave'][2],'graveyard')
 def test_bones_own_only_grave_receives_correct_owner_effect(self):
  for p in (0,1):
   b=self.scene(m.BONES,'own_grave',p);self.assertEqual(b.cards['exile_target0'][1],p);self.assertEqual(b.cards['exile_target0'][2],'exile');self.assertFalse(b.zones[1-p]['graveyard'])
 def test_bones_lawful_up_to_zero_and_partial(self):
  b=self.scene(m.BONES,'up_to_zero');self.assertEqual(b.cards['source'][2],'graveyard');self.assertTrue(all(b.cards['exile_target'+str(i)][2]=='graveyard' for i in range(3)));b=self.scene(m.BONES,'grave_subset');self.assertEqual(len(b.selected),3);self.assertEqual([b.cards['exile_target'+str(i)][2] for i in range(3)],['exile','graveyard','graveyard'])
 def test_bones_empty_grave_guard_precedes_offered_inputs(self):
  b=self.scene(m.BONES,'empty_graves');a=next(i for i,s in enumerate(b.steps) if s[0]=='require_can_activate');q=next(i for i,s in enumerate(b.steps) if s[0]=='choose_dialog');self.assertLess(a,q);self.assertFalse(any(s[0]=='choose_zone_card' and s[5] in (self.rows['Island']['csvid'],self.rows['Shock']['csvid']) for s in b.steps));self.assertEqual(sum(s[0]=='choose_zone' for s in b.steps),4)
 def test_bones_denied_fee_does_not_queue_reveal(self):
  b=self.scene(m.BONES,'short_fee');self.assertEqual(b.cards['source'][2],'battlefield');self.assertFalse(any(s[0]=='choose_zone' for s in b.steps))
 def test_bones_cost_guard_precedes_resolution(self):
  b=self.scene(m.BONES);a=next(i for i,s in enumerate(b.steps) if s[0]=='require_card' and s[1]=='source' and s[3]=='in_play' and s[5]==0);r=next(i for i,s in enumerate(b.steps[a+1:],a+1) if s[0]=='resolve');self.assertLess(a,r)
if __name__=='__main__':unittest.main()
