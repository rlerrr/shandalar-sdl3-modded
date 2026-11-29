"""Ordinary discovery: independent Oracle scan quantities and real actions."""
import ast,copy,importlib.util,inspect,sys,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel').is_dir());sys.dont_write_bytecode=True;sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
spec=importlib.util.spec_from_file_location('_guarded_reveal_until',HERE/'library_reveal_until_effects_recipes.py');m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
class Contract(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.p=m.pins();cls.o={n:r['oracle'] for g in ('sources','witnesses') for n,r in cls.p[g].items()};cls.rows={n:r['registry'] for g in ('sources','witnesses') for n,r in cls.p[g].items()}
 def scene(self,cid,mode=None,p=0):
  row=next(x['registry'] for x in self.p['sources'].values() if x['registry']['csvid']==cid);b=m.Scene(row,p,mode or m.MODES[cid][0],self.rows,self.o);b.play();return b
 def declaration(self,cid):
  p=next(r for r in self.p['sources'].values() if r['registry']['csvid']==cid);s=dict(csvid=cid,mana_cost=p['oracle']['mana_cost']);return p,dict(family=m.FAMILY,version=2,params=s,oracle_text=p['oracle']['oracle_text'],variants=m.variants(s))
 def test_exact_eight_pilots(self):self.assertEqual(m.PILOT_IDS,{6134,8775,9133,3379,13009,1898,14121,6981});self.assertEqual(len(self.p['sources']),18)
 def test_whole_record_and_cost_guard(self):
  p,d=self.declaration(m.JALIRA)
  for k,v in (('oracle_text','Reveal until a creature.'),('mana_cost','{U}'),('type_line','Creature'),('power','3')):
   o=copy.deepcopy(p['oracle']);o[k]=v
   with self.assertRaises(ValueError):m.spec(d,o)
 def test_exact_params(self):
  p,d=self.declaration(m.GRIND);d['params']['mana_cost']='{1}{U}{B}'
  with self.assertRaises(ValueError):m.spec(d,p['oracle'])
 def test_explicit_distinct_variants(self):
  p,d=self.declaration(m.CONSULT)
  for v in (['match_0']*2,['match_1'],['fake_counter_0']):
   d['variants']=v
   with self.assertRaises(ValueError):m.spec(d,p['oracle'])
 def test_whole_witness_guard(self):
  o=copy.deepcopy(self.o);o['Air Elemental']['cmc']=2
  with self.assertRaises(ValueError):m.validate_witnesses(o,self.rows)
 def test_mirrors_and_exact_ai_holds(self):
  for cid in m.MODES:
   for mode in m.MODES[cid]:self.assertEqual([p for mm,p in m.mode_seats(cid) if mm==mode],[0] if mode=='ordered' or cid==m.CONSULT and mode not in ('short_mana','countered') or cid in (m.RIPTIDE,m.SPOILS,m.TUNNEL) and mode not in ('short_fee','short_mana','countered') or cid==m.INFORMER and mode not in ('self_sacrifice','short_fee','short_mana','countered') else [0,1])
 def test_real_paid_source_and_logical_hand(self):
  for cid in m.MODES:
   b=self.scene(cid);self.assertTrue(any(s[0]=='cast' and s[1]=='source' and s[5]==1 for s in b.steps));self.assertTrue(any(s[0]=='require_card' and s[1]=='source' and s[3]=='in_hand' and s[5]==0 for s in b.steps));self.assertNotIn('source',b.zones[b.actor]['hand'])
 def test_creature_and_artifact_no_raw_cast_preflight(self):
  for cid in (m.DRUID,m.JALIRA,m.DISSECTOR):self.assertFalse(any(s[0]=='require_can_cast' and s[1]=='source' for s in self.scene(cid).steps))
 def test_mana_value_not_revealed_count(self):
  for cid in (m.EXPLOSION,m.MUTATION):
   for mode,mv in (('mv_zero',0),('mv_two',2),('mv_five',5)):
    b=self.scene(cid,mode);scan=b.scan_receipts[0];self.assertEqual(len(scan['revealed']),3);self.assertEqual(int(self.o[b.cards[scan['matched'][0]][0]]['cmc']),mv)
 def test_explosion_damage_and_any_target(self):
  self.assertEqual(self.scene(m.EXPLOSION,'mv_two').life,[20,18]);self.assertEqual(self.scene(m.EXPLOSION,'mv_zero').life,[20,20]);self.assertEqual(self.scene(m.EXPLOSION,'mv_five').life,[20,15]);self.assertEqual(self.scene(m.EXPLOSION,'planeswalker').loyalty,1)
 def test_explosion_creature_owner_and_lethal(self):
  self.assertEqual(self.scene(m.EXPLOSION,'own_creature').cards['mark'][1],0);self.assertEqual(self.scene(m.EXPLOSION,'creature').damage['mark'],2);self.assertEqual(self.scene(m.EXPLOSION,'lethal').cards['mark'][2],'graveyard')
 def test_all_revealed_cards_bottom_even_matching(self):
  for cid in (m.EXPLOSION,m.MUTATION):
   b=self.scene(cid);scan=b.scan_receipts[0];self.assertEqual(b.zones[0]['library'][-3:],scan['revealed']);self.assertEqual(b.cards[scan['matched'][0]][2],'library')
 def test_native_notice_chooser_contracts(self):
  b=self.scene(m.EXPLOSION,p=1);self.assertEqual([s[4] for s in b.steps if s[0]=='choose_zone'],[1,0,1,0]);b=self.scene(m.MUTATION,p=1);self.assertEqual([s[4] for s in b.steps if s[0]=='choose_zone'],[0,0])
 def test_first_card_match_scans_one(self):
  for cid in (m.EXPLOSION,m.MUTATION,m.DRUID,m.JALIRA):self.assertEqual(len(self.scene(cid,'first_match').scan_receipts[0]['revealed']),1)
 def test_mutation_signed_layers_and_cleanup(self):
  self.assertEqual(self.scene(m.MUTATION,'mv_two').pt('mark'),[6,2]);self.assertEqual(self.scene(m.MUTATION,'mv_five').pt('mark'),[11,1]);b=self.scene(m.MUTATION,'cleanup');self.assertEqual(b.pt('mark'),[4,4]);self.assertFalse(b.temporary)
 def test_mutation_lethal_real_zone(self):self.assertEqual(self.scene(m.MUTATION,'lethal').cards['mark'][2],'graveyard')
 def test_actual_target_loss_prevents_reveal(self):
  for cid in (m.EXPLOSION,m.MUTATION):
   b=self.scene(cid,'target_lost');self.assertEqual(b.cards['mark'][2],'hand');self.assertFalse(b.scan_receipts);self.assertFalse(any(s[0]=='choose_zone' for s in b.steps));self.assertTrue(any(s[0]=='cast_response' and s[1]=='response' for s in b.steps))
 def test_trawl_three_matches_not_three_reveals(self):
  b=self.scene(m.TRAWL);scan=b.scan_receipts[0];self.assertEqual(len(scan['revealed']),5);self.assertEqual(len(scan['matched']),3);self.assertEqual([b.cards[r][0] for r in scan['matched']],['Grizzly Bears','Spellbook','Air Elemental']);self.assertTrue(all(b.cards[r][2]=='hand' for r in scan['matched']))
 def test_trawl_short_and_empty_without_draw(self):
  for mode,n in (('short_two',2),('one',1),('empty_library',0)):
   b=self.scene(m.TRAWL,mode);self.assertEqual(len(b.scan_receipts[0]['matched']),n);self.assertFalse(any(s[0]=='draw_step' for s in b.steps));self.assertEqual(b.cards['source'][2],'graveyard')
 def test_trawl_actual_bottom_order_and_one_card_notice(self):
  b=self.scene(m.TRAWL,'ordered');self.assertEqual([b.cards[r][0] for r in b.zones[0]['library'][-2:]],['Island','Forest']);b=self.scene(m.TRAWL,'short_two');self.assertEqual(sum(s[0]=='choose_zone' for s in b.steps),6)
 def test_druid_basic_vs_nonbasic(self):
  b=self.scene(m.DRUID,'nonbasic_foil');scan=b.scan_receipts[0];self.assertEqual([b.cards[r][0] for r in scan['revealed']],['Darksteel Citadel','Divination','Forest']);self.assertEqual([b.cards[r][0] for r in scan['matched']],['Forest']);self.assertEqual(b.cards[scan['matched'][0]][2],'hand');self.assertEqual(b.cards[scan['revealed'][0]][2],'graveyard')
 def test_druid_first_basic_has_no_reveal_notice(self):self.assertFalse(any(s[0]=='choose_zone' for s in self.scene(m.DRUID,'first_match').steps))
 def test_real_maturity_and_fresh_denial(self):
  for cid in (m.DRUID,m.JALIRA):
   b=self.scene(cid);self.assertEqual(sum(s[0]=='untap_step' for s in b.steps),4);b=self.scene(cid,'fresh');self.assertFalse(b.scan_receipts);self.assertFalse(b.tapped);self.assertFalse(any(s[0].startswith('choose_') for s in b.steps))
 def test_tapped_denials_follow_actual_cost(self):
  for cid in (m.DRUID,m.JALIRA,m.DISSECTOR):
   b=self.scene(cid,'tapped');self.assertTrue(b.tapped);self.assertEqual([s[5] for s in b.steps if s[0]=='activate'],[1,0,1,0]);self.assertEqual(b.cards['source'][2],'battlefield')
 def test_grind_count_lands_not_total_cards(self):
  for mode,x,revealed in (('x_one',1,2),('x_two',2,4),('x_three',3,6)):
   b=self.scene(m.GRIND,mode);scan=b.scan_receipts[0];self.assertEqual(scan['quantity'],x);self.assertEqual(len(scan['matched']),x);self.assertEqual(len(scan['revealed']),revealed);self.assertTrue(all(b.cards[r][2]=='graveyard' for r in scan['revealed']))
 def test_grind_x_zero_actual_cast_rejection(self):
  b=self.scene(m.GRIND,'x_zero');self.assertEqual(b.cards['source'][2],'hand');self.assertFalse(b.scan_receipts);self.assertEqual(sum(s[0]=='choose_x' and s[5]==0 for s in b.steps),2);self.assertEqual(sum(s[0]=='cast' and s[5]==0 for s in b.steps),2)
 def test_grind_untargeted_and_short_library(self):
  b=self.scene(m.GRIND,'short_library');self.assertFalse(any(s[0]=='choose_player' for s in b.steps));self.assertEqual(len(b.scan_receipts[0]['revealed']),4);self.assertFalse(b.zones[1]['library'])
 def test_consult_six_prefix_and_later_named_card(self):
  b=self.scene(m.CONSULT);self.assertEqual(len(b.zones[0]['exile']),9);self.assertEqual([b.cards[r][0] for r in b.zones[0]['library']],['Mountain','Plains']);self.assertEqual([b.cards[r][0] for r in b.zones[0]['hand']],['Forest','Grizzly Bears'])
 def test_consult_prefix_copy_does_not_stop_later_scan(self):
  b=self.scene(m.CONSULT,'prefix_copy');self.assertEqual(sum(b.cards[r][0]=='Grizzly Bears' for r in b.zones[0]['exile']),1);self.assertEqual(sum(b.cards[r][0]=='Grizzly Bears' for r in b.zones[0]['hand']),1)
 def test_consult_at_seven_and_safe_no_match(self):
  b=self.scene(m.CONSULT,'at_seven');self.assertEqual(len(b.scan_receipts[0]['revealed']),1);b=self.scene(m.CONSULT,'no_match');self.assertFalse(b.zones[0]['library']);self.assertEqual(b.life,[20,20]);self.assertEqual(len(b.zones[0]['exile']),10)
 def test_registered_human_card_name_not_ai_guess(self):
  b=self.scene(m.CONSULT);self.assertEqual([(s[4],s[5]) for s in b.steps if s[0]=='choose_card_name'],[(0,self.rows['Grizzly Bears']['csvid'])]*2);self.assertFalse(any(mode not in ('short_mana','countered') and p==1 for mode,p in m.mode_seats(m.CONSULT)))
 def test_jalira_real_other_creature_sacrifice(self):
  b=self.scene(m.JALIRA);self.assertEqual(b.cards['fodder'][2],'graveyard');self.assertEqual(b.cards['source'][2],'battlefield');self.assertTrue(b.tapped);self.assertEqual(sum(s[0]=='choose_target' and s[1]=='fodder' for s in b.steps),2)
 def test_jalira_nonlegendary_filter(self):
  b=self.scene(m.JALIRA,'legendary_foil');scan=b.scan_receipts[0];self.assertEqual([b.cards[r][0] for r in scan['matched']],['Grizzly Bears']);self.assertEqual(len(scan['revealed']),3);self.assertTrue(all(b.cards[r][2]=='library' for r in scan['revealed'][:2]))
 def test_jalira_no_match_and_source_only_denial(self):
  b=self.scene(m.JALIRA,'no_match');self.assertFalse(b.scan_receipts[0]['matched']);self.assertEqual(len(b.zones[0]['library']),8);self.assertEqual(b.cards['source'][2],'battlefield');b=self.scene(m.JALIRA,'self_only');self.assertFalse(b.scan_receipts);self.assertFalse(b.tapped)
 def test_random_bottom_is_exact_multiset_not_arbitrary_order(self):
  b=self.scene(m.JALIRA,'legendary_foil');self.assertEqual(len(b.unordered[0]),2);self.assertTrue(any(s[0]=='assert_zone_multiplicity' and s[2]=='' for s in b.steps));self.assertFalse(any(s[0]=='set_seed' for s in b.steps))
 def test_dissector_opponent_bound_and_artifact_cutoff(self):
  for mode,amount,hit in (('artifact_first',1,1),('artifact_at_limit',3,1),('artifact_beyond',3,0),('no_artifact',3,0),('limited_budget',2,0)):
   b=self.scene(m.DISSECTOR,mode);scan=b.scan_receipts[0];self.assertEqual(scan['player'],1);self.assertEqual(len(scan['revealed']),amount);self.assertEqual(len(scan['matched']),hit);self.assertEqual(b.cards['source'][2],'graveyard' if hit else 'battlefield')
 def test_dissector_true_foreign_owner_hand(self):
  for p in (0,1):
   b=self.scene(m.DISSECTOR,'owner_hand',p);r=b.scan_receipts[0]['matched'][0];self.assertEqual(b.owners[r],1-p);self.assertEqual(b.cards[r][1:],(1-p,'hand'));self.assertEqual(b.cards['bounce'][2],'graveyard');self.assertEqual(sum(s[0]=='cast' and s[1]=='bounce' for s in b.steps),2)
 def test_actual_live_binding_follows_entry_and_physical_receipt(self):
  for cid in (m.JALIRA,m.DISSECTOR):
   b=self.scene(cid);i=next(i for i,s in enumerate(b.steps) if s[0]=='bind_permanent_copy');self.assertTrue(any(s[0]=='resolve' for s in b.steps[:i]));self.assertTrue(any(s[0]=='assert_zone_multiplicity' and s[6]==1 for s in b.steps[:i]));self.assertEqual(b.steps[i][7],0)
 def test_dissector_x0_effect_not_substituted_or_protocol_known(self):
  self.assertNotIn('x_zero',m.MODES[m.DISSECTOR]);b=self.scene(m.DISSECTOR,'zero_budget_availability');self.assertFalse(b.scan_receipts);self.assertFalse(any(s[0]=='activate' for s in b.steps));self.assertTrue(any('X0 no-reveal effect' in s for s in m.GAPS[m.DISSECTOR]))
 def test_dissector_artifact_creature_qualifies(self):
  b=self.scene(m.DISSECTOR,'artifact_creature');r=b.scan_receipts[0]['matched'][0];self.assertEqual(b.cards[r][0],'Ornithopter');self.assertEqual(b.pt(r),[0,2]);self.assertEqual(b.cards[r][1:],(0,'battlefield'))
 def test_explicit_sentinel_and_activation_parent_drafts(self):
  for cid in (m.EXPLOSION,m.MUTATION,m.DRUID):self.assertTrue(any('sentinel' in s for s in m.GAPS[cid]))
  self.assertTrue(any('Activation' in s for s in m.GAPS[m.JALIRA]));self.assertTrue(any('before exiling six' in s for s in m.GAPS[m.CONSULT]))
 def test_short_mana_and_real_counterspell_preserved(self):
  for cid in m.MODES:
   self.assertEqual(self.scene(cid,'short_mana').cards['source'][2],'hand');b=self.scene(cid,'countered');self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(b.cards['reply'][2],'graveyard');self.assertFalse(b.scan_receipts)
 def test_no_forged_state_or_events(self):
  for cid in m.MODES:
   for mode,p in m.mode_seats(cid):
    b=self.scene(cid,mode,p);self.assertFalse(any(s[0].startswith('set_') and s[0]!='set_mana' for s in b.steps));self.assertTrue(all(s[4]==0 for s in b.setup));self.assertEqual(b.steps[-1][0],'assert_recorded_state')
 def test_explicit_serialization(self):self.assertFalse(any(isinstance(n,ast.For) and isinstance(n.iter,(ast.Set,ast.SetComp)) for n in ast.walk(ast.parse(inspect.getsource(m)))))


class NativeTargetProtocol(unittest.TestCase):
 setUpClass=classmethod(Contract.setUpClass.__func__)
 scene=Contract.scene
 def test_jalira_ai_single_legal_other_sacrifice_has_no_hint(self):
  for mode in ('first_match','legendary_foil','no_match','scan','tapped'):
   b=self.scene(m.JALIRA,mode,1);self.assertFalse(any(s[0]=='choose_target' and s[1]=='fodder' for s in b.steps));self.assertEqual(b.cards['fodder'][2],'graveyard');self.assertEqual(b.cards['source'][2],'battlefield')
 def test_jalira_human_real_target_kept(self):
  b=self.scene(m.JALIRA,'scan',0);self.assertEqual(sum(s[0]=='choose_target' and s[1]=='fodder' for s in b.steps),2)
 def test_dissector_automatic_opponent_keeps_actual_x(self):
  for mode in ('artifact_first','artifact_at_limit','artifact_beyond','no_artifact','artifact_creature','owner_hand','limited_budget','tapped','empty_library'):
   for p in (0,1):
    b=self.scene(m.DISSECTOR,mode,p);self.assertFalse(any(s[0]=='choose_player' for s in b.steps));self.assertEqual(sum(s[0]=='choose_x' and s[5]==b.x for s in b.steps),2);self.assertEqual(b.scan_receipts[0]['player'],1-p)
 def test_no_hit_source_survival_rule_guard_unchanged(self):
  for mode in ('artifact_beyond','empty_library','limited_budget','no_artifact','tapped'):
   b=self.scene(m.DISSECTOR,mode);self.assertEqual(b.cards['source'][2],'battlefield');self.assertTrue(any(s[0]=='require_card' and s[1]=='source' and s[3]=='in_play' and s[5]==1 for s in b.steps))


class FollowerContract(unittest.TestCase):
 setUpClass=classmethod(Contract.setUpClass.__func__)
 scene=Contract.scene
 def test_exact_ten_followers(self):self.assertEqual(set(m.MODES)-m.PILOT_IDS,{6241,6761,6793,7992,10317,10926,12703,12911,13088,15123});self.assertEqual(len(self.p['sources']),18)
 def test_riptide_real_subtype_and_sacrifice(self):
  b=self.scene(m.RIPTIDE);self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(b.shuffles[0],1);scan=b.scan_receipts[0];self.assertEqual([b.cards[r][0] for r in scan['matched']],['Grizzly Bears']);self.assertEqual(len(scan['revealed']),3);self.assertEqual(sum(s[0]=='choose_card_name' for s in b.steps),2)
 def test_staff_foreign_target_owner_library_and_old_controller(self):
  b=self.scene(m.STAFF);self.assertEqual(b.owners['mark'],1);self.assertEqual(b.cards['mark'][1:],(1,'library'));self.assertEqual(b.scan_receipts[0]['player'],0);self.assertEqual(b.cards['borrow'][2],'graveyard');self.assertEqual(b.cards['source'][2],'battlefield');self.assertTrue(b.tapped);self.assertEqual(sum(s[0]=='cast' and s[1]=='borrow' for s in b.steps),2)
 def test_staff_rebind_after_real_transfer_before_target(self):
  b=self.scene(m.STAFF);i=next(i for i,s in enumerate(b.steps) if s[0]=='bind_permanent_copy' and s[1]=='mark');j=next(i for i,s in enumerate(b.steps) if s[0]=='activate');self.assertLess(i,j);self.assertTrue(any(s[0]=='cast' and s[1]=='borrow' for s in b.steps[:i]))
 def test_spoils_life_per_exiled_not_total_revealed(self):
  b=self.scene(m.SPOILS);self.assertEqual(len(b.scan_receipts[0]['revealed']),3);self.assertEqual(b.life,[18,20]);self.assertEqual(len(b.zones[0]['exile']),3)
 def test_tunnel_found_stays_top(self):
  b=self.scene(m.TUNNEL);self.assertEqual(b.cards[b.zones[1]['library'][0]][0],'Grizzly Bears');self.assertEqual(len(b.zones[1]['graveyard']),3);self.assertEqual(b.shuffles,[0,0])
 def test_funeral_four_lands_independent_card_count(self):
  b=self.scene(m.FUNERAL);s=b.scan_receipts[0];self.assertEqual(len(s['matched']),4);self.assertEqual(len(s['revealed']),8);self.assertEqual(s['player'],1);self.assertFalse(any(s[0]=='choose_player' for s in b.steps));self.assertEqual([s[4] for s in b.steps if s[0]=='choose_zone'],[0,0])
 def test_explosive_hand_bottom_and_mana_value_damage(self):
  b=self.scene(m.EXPLOSIVE);s=b.scan_receipts[0];self.assertEqual(len(s['revealed']),3);self.assertEqual(b.cards[s['matched'][0]][2],'hand');self.assertEqual(b.life,[20,18]);self.assertEqual([b.cards[r][0] for r in b.zones[0]['library'][-2:]],['Forest','Island'])
 def test_evidence_indestructible_land_does_not_suppress_mill(self):
  b=self.scene(m.EVIDENCE);self.assertEqual(b.cards['land'][0],'Darksteel Citadel');self.assertEqual(b.cards['land'][2],'battlefield');self.assertEqual(len(b.scan_receipts[0]['revealed']),2);self.assertEqual(len(b.zones[1]['graveyard']),3)
 def test_aberration_two_real_casts_and_characteristic_pt(self):
  b=self.scene(m.ABERRATION);self.assertEqual(b.pt('source'),[5,5]);self.assertEqual(len(b.zones[1]['graveyard']),5);self.assertEqual(sum(s[0]=='announce_spell' for s in b.steps),4);self.assertEqual(b.cards['driver'][2],b.cards['driver2'][2]);self.assertEqual(b.cards['driver'][2],'battlefield')
 def test_informer_self_cost_and_target_player_are_distinct(self):
  for p in (0,1):
   b=self.scene(m.INFORMER,p=p);self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(b.scan_receipts[0]['player'],1-p);self.assertEqual(sum(s[0]=='choose_target' and s[1]=='source' for s in b.steps),2 if p==0 else 0);self.assertEqual(sum(s[0]=='choose_player' for s in b.steps),2)
 def test_leap_actual_cost_and_return_not_draw(self):
  for p in (0,1):
   b=self.scene(m.LEAP,p=p);self.assertEqual(b.cards['fodder'][2],'graveyard');self.assertEqual(b.cards['source'][2],'battlefield');self.assertEqual(b.cards[b.scan_receipts[0]['matched'][0]][2],'hand');self.assertFalse(any(s[0]=='draw_step' for s in b.steps));self.assertEqual(sum(s[0]=='choose_target' and s[1]=='fodder' for s in b.steps),2 if p==0 else 0)


class FullFollowerBoundaries(unittest.TestCase):
 setUpClass=classmethod(Contract.setUpClass.__func__)
 scene=Contract.scene
 def test_every_follower_has_paid_cast_and_replay(self):
  for cid in sorted(set(m.MODES)-m.PILOT_IDS):
   for mode,p in m.mode_seats(cid):
    b=self.scene(cid,mode,p);self.assertTrue(any(s[0]=='cast' and s[1]=='source' for s in b.steps));self.assertTrue(any(s[0]=='record_state' for s in b.steps));self.assertEqual(b.steps[-1][0],'assert_recorded_state')
 def test_riptide_first_has_mandatory_shuffle_even_zero_rejected(self):
  for mode in ('bear_first','bear_only','empty_library','no_match'):
   b=self.scene(m.RIPTIDE,mode);self.assertEqual(b.shuffles[0],1);self.assertEqual(b.cards['source'][2],'graveyard')
 def test_spoils_zero_and_all_exiled_are_literal(self):
  for mode,life in [('first_match',20),('last_match',17),('no_match',17)]:self.assertEqual(self.scene(m.SPOILS,mode).life[0],life)
 def test_tunnel_name_hit_never_moves_to_hand(self):
  for mode in ('first_match','last_match','own_target'):
   b=self.scene(m.TUNNEL,mode);self.assertEqual(b.cards[b.zones[b.target]['library'][0]][0],'Grizzly Bears');self.assertEqual(len(b.zones[0]['hand']),1)
 def test_funeral_total_cards_vs_lands_and_finite_empty(self):
  for mode,n in [('first_four',4),('short_library',3),('empty_library',0)]:self.assertEqual(len(self.scene(m.FUNERAL,mode).scan_receipts[0]['revealed']),n)
 def test_explosive_damage_uses_oracle_mv(self):
  for mode,n in [('mv_zero',0),('mv_two',2),('mv_five',5)]:self.assertEqual(self.scene(m.EXPLOSIVE,mode).life[1],20-n)
 def test_evidence_targets_owner_library_and_missing_target_does_nothing(self):
  for p in (0,1):
   b=self.scene(m.EVIDENCE,'own_land',p);self.assertEqual(b.scan_receipts[0]['player'],p);self.assertEqual(b.cards['land'][2],'graveyard');self.assertEqual([s[4] for s in b.steps if s[0]=='choose_zone'],[0,1,0,1])
  b=self.scene(m.EVIDENCE,'target_lost');self.assertFalse(b.scan_receipts);self.assertEqual(b.cards['land'][2],'hand')
 def test_aberration_opposing_spell_grave_counts_without_mill(self):
  b=self.scene(m.ABERRATION,'opposing_cast');self.assertEqual(b.pt('source'),[2,2]);self.assertFalse(b.scan_receipts);self.assertEqual(b.cards['opposing'][2],'graveyard');self.assertEqual(b.life,[17,20])
 def test_aberration_noncast_and_zero_toughness(self):
  b=self.scene(m.ABERRATION,'activation_foil');self.assertFalse(b.scan_receipts);self.assertEqual(b.pt('source'),[1,1]);self.assertTrue(any(s[0]=='activate' and s[1]=='mana_foil' for s in b.steps))
  b=self.scene(m.ABERRATION,'zero_grave');self.assertEqual(b.cards['source'][2],'graveyard')
 def test_informer_targets_self_while_other_creature_cost_is_real(self):
  b=self.scene(m.INFORMER,'own_target');self.assertEqual(b.scan_receipts[0]['player'],0);self.assertEqual(b.cards['fodder'][2],'graveyard');self.assertEqual(b.cards['source'][2],'battlefield')
 def test_leap_no_creature_cost_and_no_match_are_independent(self):
  b=self.scene(m.LEAP,'no_creature_cost');self.assertFalse(b.scan_receipts);self.assertEqual(b.cards['source'][2],'battlefield')
  b=self.scene(m.LEAP,'no_creature');self.assertFalse(b.scan_receipts[0]['matched']);self.assertEqual(b.cards['fodder'][2],'graveyard')
if __name__=='__main__':unittest.main()
