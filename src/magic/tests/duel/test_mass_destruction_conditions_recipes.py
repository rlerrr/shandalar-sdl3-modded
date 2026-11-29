"""Focused independent clause boundaries and actual chooser guards."""
import copy,json,unittest
import mass_destruction_conditions_recipes as m
class DestructionContracts(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'};cls.o=json.loads((m.PROFILE.parent/'oracle.json').read_bytes())['cards']
 def case(self,cid,v):
  n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==cid);p=m.classify(self.o[n],cid);d=dict(family=m.FAMILY,version=2,params=p,oracle_text=self.o[n]['oracle_text']);m.spec(d,self.o[n]);return m.expand(n,cid,d,p,[v],self.rows,self.o)[0]
 def has(self,c,op,**v):
  seq=c['steps']
  if op.startswith('assert_'):seq=seq[max((i for i,s in enumerate(seq) if s['op'] in ('resolve','resolve_response')),default=-1)+1:]
  return dict(op=op,**v) in seq
 def zone(self,c,n,p,z,value):self.assertTrue(self.has(c,'assert_zone_multiplicity',player=p,zone=z,index=self.rows[n]['csvid'],value=value),(n,p,z,value))
 def test_whole_oracle_source_identity_and_registry_fail_closed(self):
  m.validate_witnesses(self.o,self.rows)
  for n in m.profiles()['sources']:
   bad=copy.deepcopy(self.o[n]);bad['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(bad)
  rows=copy.deepcopy(self.rows);rows['Rout']['handler']='card_dummy'
  with self.assertRaises(ValueError):m.validate_witnesses(self.o,rows)
 def test_unsupported_ai_mode_and_schema_mutation_are_rejected(self):
  for cid in (3719,5163):
   with self.assertRaises(ValueError):self.case(cid,'effect_1')
  p=m.classify(self.o['Rout']);d=dict(family=m.FAMILY,version=2,params=dict(p,mana=[0]*6),oracle_text=self.o['Rout']['oracle_text'])
  with self.assertRaises(ValueError):m.spec(d,self.o['Rout'])
 def test_calming_untapped_land_is_controller_specific_at_resolution(self):
  c=self.case(4806,'untapped_0');self.zone(c,'Primal Rage',0,'graveyard',1);self.zone(c,'Fervor',1,'graveyard',1)
  c=self.case(4806,'enemy_untapped_0');self.zone(c,'Primal Rage',0,'battlefield',1);self.zone(c,'Fervor',1,'graveyard',1)
  c=self.case(4806,'land_bounced_1');self.assertTrue(self.has(c,'cast_response',ref='response',value=1));self.zone(c,'Maze of Ith',1,'hand',1);self.zone(c,'Primal Rage',1,'battlefield',1)
 def test_catastrophe_has_actual_two_modes_and_land_creature_receipts(self):
  c=self.case(3719,'effect_0');self.assertTrue(self.has(c,'choose_dialog',player=0,value=0));self.zone(c,'Grizzly Bears',0,'graveyard',1);self.zone(c,'Forest',0,'battlefield',1)
  c=self.case(3719,'lands_land_creature_0');self.assertTrue(self.has(c,'choose_dialog',player=0,value=1));self.zone(c,'Dryad Arbor',0,'graveyard',1);self.zone(c,'Grizzly Bears',0,'battlefield',1);self.zone(c,'Darksteel Citadel',1,'battlefield',1)
 def test_end_hostilities_real_aura_and_equipment_and_surviving_host(self):
  c=self.case(14267,'attached_0');self.assertTrue(self.has(c,'cast',ref='aura',value=1));self.assertTrue(self.has(c,'cast',ref='equipment',value=1));self.assertTrue(self.has(c,'activate',ref='equipment',value=1));self.zone(c,'Holy Strength',1,'graveyard',1);self.zone(c,'Bonesplitter',0,'graveyard',1)
  c=self.case(14267,'host_indestructible_1');self.zone(c,'Darksteel Myr',1,'battlefield',1);self.zone(c,'Bonesplitter',1,'graveyard',1);self.assertTrue(self.has(c,'assert_card',ref='host',property='toughness',value=1))
 def test_noncreature_attachment_and_unattached_equipment_survive(self):
  c=self.case(14267,'land_aura_0');self.zone(c,'Wild Growth',1,'battlefield',1);self.zone(c,'Forest',0,'battlefield',1)
  c=self.case(14267,'unattached_0');self.zone(c,'Bonesplitter',0,'battlefield',1);self.assertFalse(self.has(c,'activate',ref='equipment',value=1))
 def test_fell_mighty_strict_comparison_response_and_fizzle(self):
  c=self.case(14459,'strict_equal_0');self.zone(c,'Grizzly Bears',1,'battlefield',2);self.zone(c,'Hill Giant',1,'graveyard',1)
  c=self.case(14459,'power_up_0');self.assertTrue(self.has(c,'assert_card',ref='first',property='power',value=5));self.zone(c,'Hill Giant',1,'battlefield',1)
  c=self.case(14459,'target_bounced_0');self.zone(c,'Grizzly Bears',0,'hand',1);self.zone(c,'Hill Giant',1,'battlefield',1)
 def test_hexproof_response_is_by_actual_opposing_target_controller(self):
  c=self.case(14459,'target_hexproof_0');self.assertEqual(1,next(x['player'] for x in c['setup'] if x['ref']=='response'));self.assertTrue(self.has(c,'choose_target',ref='enemy_bear',player=0));self.assertTrue(self.has(c,'choose_target',ref='enemy_bear',player=1));self.zone(c,'Hill Giant',1,'battlefield',1)
 def test_rout_actual_offturn_and_stack_response_pay_extra_two(self):
  for mode in ('offturn','response'):
   c=self.case(5097,mode+'_0');seq=c['steps'];i=next(i for i,s in enumerate(seq) if s.get('ref')=='source' and s['op'] in ('cast','cast_response'));self.assertIn(dict(op='set_mana',player=0,color=0,value=5),seq[:i]);self.assertIn(dict(op='advance_turn'),seq[:i]);self.zone(c,'Grizzly Bears',0,'graveyard',1)
  c=self.case(5097,'response_1');self.assertTrue(self.has(c,'cast_response',ref='source',value=1));self.zone(c,'Sol Ring',0,'battlefield',1)
  self.assertTrue(self.has(self.case(5097,'short_extra_0'),'cast',ref='source',value=0))
 def test_no_regeneration_uses_real_available_mana_without_fake_shield_hint(self):
  for cid in (3719,5097):
   c=self.case(cid,'no_regen_0');self.zone(c,'Drudge Skeletons',1,'graveyard',1);self.assertTrue(self.has(c,'assert_mana',player=1,color=1,value=1));self.assertFalse(any(s['op']=='choose_regeneration' for s in c['steps']))
 def test_hour_actual_nine_ten_threshold_and_land_exclusion(self):
  for mode,cost in [('threshold9',3),('threshold10',0),('threshold11',0)]:
   c=self.case(17157,mode+'_0');i=next(i for i,s in enumerate(c['steps']) if s==dict(op='cast',ref='source',value=1));self.assertIn(dict(op='set_mana',player=0,color=0,value=cost),c['steps'][:i]);self.zone(c,'Forest',0,'battlefield',1);self.zone(c,'Darksteel Citadel',1,'battlefield',1);self.zone(c,'Jace Beleren',1,'graveyard',1)
 def test_tsabo_real_auto_type_choice_and_correct_hand_card_filter(self):
  c=self.case(5163,'effect_0');self.assertTrue(self.has(c,'choose_player',player=0,value=1));self.assertTrue(self.has(c,'choose_dialog',player=0,value=0));self.zone(c,'Grizzly Bears',1,'graveyard',3);self.zone(c,'Nameless Inversion',1,'hand',1);self.zone(c,'Hill Giant',1,'battlefield',1)
  self.assertFalse(any(s['op']=='choose_target' for s in c['steps']))
  c=self.case(5163,'type_giant_0');self.zone(c,'Hill Giant',1,'graveyard',2);self.zone(c,'Grizzly Bears',1,'hand',2)
 def test_tsabo_changeling_and_self_player_scope(self):
  c=self.case(5163,'changeling_0');self.zone(c,'Amoeboid Changeling',1,'graveyard',1)
  c=self.case(5163,'self_player_0');self.assertTrue(self.has(c,'choose_player',player=0,value=0));self.zone(c,'Grizzly Bears',0,'graveyard',3);self.zone(c,'Grizzly Bears',1,'battlefield',1)
 def test_rebirth_token_contract_comes_from_creator_not_generic_registry_token(self):
  c=self.case(11500,'one_destroyed_0');self.assertTrue(self.has(c,'assert_card',ref='horror',property='power',value=1));self.zone(c,'Darksteel Myr',1,'battlefield',1)
  for prop,value in [('color',0),('artifact',1),('subtype_Horror',1),('subtype_Phyrexian',1),('token',1)]:self.assertTrue(self.has(c,'assert_matching_permanents',player=0,index=self.rows['Horror']['csvid'],property=prop,value=value))
  c=self.case(11500,'token_identity_0');self.assertTrue(self.has(c,'can_cast',ref='enchantment_probe',value=0))
  c=self.case(11500,'zero_destroyed_0');self.assertFalse(any(s['op']=='bind_permanent' for s in c['steps']));self.zone(c,'Horror',0,'battlefield',0);self.zone(c,'Horror',0,'graveyard',0)
 def test_owner_zone_replay_and_no_synthetic_rules_history(self):
  c=self.case(14267,'foreign_owner_0');self.zone(c,'Grizzly Bears',1,'graveyard',2);self.assertIn('opponent_owned',next(x for x in c['setup'] if x['ref']=='first')['state'])
  c=self.case(4806,'foreign_owner_0');self.zone(c,'Primal Rage',1,'graveyard',1)
  for cid in m.KINDS:
   c=self.case(cid,'replay_0');self.assertEqual('assert_recorded_state',c['steps'][-1]['op']);self.assertEqual(1,sum(s['op']=='capture' for s in c['steps']));self.assertFalse(any(s['op'] in ('set_counter','set_card_state','reset_death_history','transform') for s in c['steps']))
 def test_rout_short_extra_is_actually_offturn_before_payment_attempt(self):
  for owner in (0,1):
   c=self.case(5097,'short_extra_'+str(owner));seq=c['steps'];a=seq.index(dict(op='advance_turn'));b=seq.index(dict(op='cast',ref='source',value=0));self.assertLess(a,b);self.assertTrue(self.has(c,'assert_mana',player=owner,color=0,value=4));self.assertTrue(self.has(c,'assert_mana',player=owner,color=5,value=2))
 def test_tsabo_no_target_control_shrouds_both_legal_players(self):
  c=self.case(5163,'player_shroud_0');masks=[x for x in c['setup'] if x['name']=='Ivory Mask'];self.assertEqual([0,1],sorted(x['player'] for x in masks));self.assertTrue(self.has(c,'require_can_cast',ref='source',value=0));self.assertFalse(any(s['op'] in ('choose_player','choose_dialog') for s in c['steps']))
 def test_extinction_type_choice_is_untargeted_and_only_battlefield(self):
  c=self.case(3141,'type_giant_0');self.assertTrue(self.has(c,'choose_dialog',player=0,value=0));self.zone(c,'Hill Giant',1,'graveyard',1);self.zone(c,'Grizzly Bears',0,'battlefield',1);self.assertFalse(any(x['op']=='choose_player' for x in c['steps']))
  c=self.case(3141,'other_zones_0');self.zone(c,'Grizzly Bears',0,'hand',1);self.zone(c,'Grizzly Bears',0,'exile',1)
  c=self.case(3141,'changeling_0');self.zone(c,'Amoeboid Changeling',1,'graveyard',1)
 def test_essence_filter_cast_mode_and_white_multicolor_exclusion(self):
  c=self.case(1918,'nonwhite_0');seq=c['steps'];a=seq.index(dict(op='choose_dialog',player=0,value=1));b=seq.index(dict(op='cast',ref='source',value=1));self.assertLess(a,b);self.assertFalse(any(s['op']=='choose_dialog' for s in seq[b+1:]));self.zone(c,'Primal Rage',0,'graveyard',1);self.zone(c,'Fervor',1,'graveyard',1);self.zone(c,'Ivory Mask',0,'battlefield',1);self.zone(c,'Sterling Grove',1,'battlefield',1)
  c=self.case(1918,'countered_1');seq=c['steps'];a=seq.index(dict(op='choose_dialog',player=1,value=0));b=seq.index(dict(op='cast',ref='source',value=1));self.assertLess(a,b);self.assertEqual(1,sum(s['op']=='choose_dialog' for s in seq));self.assertTrue(self.has(c,'cast_response',ref='response',value=1))
 def test_essence_actual_paid_white_aura_and_foreign_owner(self):
  c=self.case(1918,'nonwhite_auras_0');self.assertTrue(self.has(c,'cast',ref='aura',value=1));self.zone(c,'Holy Strength',1,'battlefield',1);self.assertTrue(self.has(c,'assert_card',ref='first',property='power',value=5));self.assertTrue(self.has(c,'assert_card',ref='first',property='toughness',value=4))
  c=self.case(1918,'all_auras_0');self.zone(c,'Holy Strength',1,'graveyard',1);self.assertTrue(self.has(c,'assert_card',ref='first',property='power',value=4));self.assertTrue(self.has(c,'assert_card',ref='first',property='toughness',value=2))
  c=self.case(1918,'foreign_enchantment_0');self.zone(c,'Primal Rage',1,'graveyard',1)
 def test_sublime_actual_undaunted_price_and_real_regeneration_window(self):
  c=self.case(16632,'effect_1');seq=c['steps'];b=seq.index(dict(op='cast',ref='source',value=1));self.assertIn(dict(op='set_mana',player=1,color=0,value=5),seq[:b]);self.assertIn(dict(op='set_mana',player=1,color=5,value=1),seq[:b]);self.zone(c,'Grizzly Bears',0,'graveyard',1)
  c=self.case(16632,'regenerate_1');self.assertTrue(self.has(c,'choose_regeneration',ref='regenerator'));self.zone(c,'Drudge Skeletons',0,'battlefield',1);self.assertTrue(self.has(c,'assert_card',ref='regenerator',property='tapped',value=1));self.assertTrue(self.has(c,'assert_mana',player=0,color=1,value=0))
  self.assertTrue(self.has(self.case(16632,'short_discount_0'),'cast',ref='source',value=0))
 def test_void_one_number_drives_different_battlefield_and_hand_filters(self):
  c=self.case(5184,'effect_0');self.assertTrue(self.has(c,'choose_number',player=0,value=2));self.assertTrue(self.has(c,'choose_player',player=0,value=1));self.zone(c,'Grizzly Bears',0,'graveyard',1);self.zone(c,'Grizzly Bears',1,'graveyard',3);self.zone(c,'Nameless Inversion',1,'graveyard',1);self.zone(c,'Primal Rage',0,'battlefield',1);self.zone(c,'Hill Giant',1,'battlefield',1)
  c=self.case(5184,'number4_0');self.zone(c,'Hill Giant',1,'graveyard',2);self.zone(c,'Dazzling Ramparts',0,'battlefield',1);self.zone(c,'Nameless Inversion',1,'hand',1)
 def test_void_zero_includes_artifact_land_but_never_discards_land(self):
  c=self.case(5184,'number0_0');self.assertTrue(self.has(c,'choose_number',player=0,value=0));self.zone(c,'Seat of the Synod',1,'graveyard',1);self.zone(c,'Darksteel Citadel',1,'battlefield',1);self.zone(c,'Memnite',0,'graveyard',1);self.zone(c,'Memnite',1,'graveyard',1);self.zone(c,'Spellbook',1,'graveyard',1);self.zone(c,'Forest',1,'hand',1)
 def test_follower_ai_choice_gaps_and_target_guard_are_explicit(self):
  for cid in (3141,1918,5184):
   with self.assertRaises(ValueError):self.case(cid,'effect_1')
  c=self.case(5184,'player_shroud_0');self.assertEqual([0,1],sorted(x['player'] for x in c['setup'] if x['name']=='Ivory Mask'));self.assertTrue(self.has(c,'require_can_cast',ref='source',value=0));self.assertFalse(any(x['op'] in ('choose_number','choose_player') for x in c['steps']))
if __name__=='__main__':unittest.main()
