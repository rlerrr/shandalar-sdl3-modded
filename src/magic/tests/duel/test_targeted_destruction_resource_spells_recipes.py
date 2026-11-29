"""Ordinary discovery guards use local pins, never sibling packet resources."""
from pathlib import Path
import json,sys,unittest,copy
sys.dont_write_bytecode=True
R=next(p for p in Path(__file__).resolve().parents if(p/'src/magic/tests/duel/generate_cases.py').is_file());D=R/'src/magic/tests/duel'
if str(D) not in sys.path:sys.path.append(str(D))
import targeted_destruction_resource_spells_recipes as m
class DestructionResourceControls(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'};cls.o=json.loads((m.PROFILE.parent/'oracle.json').read_bytes())['cards']
 def case(self,cid,v=None):
  n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==cid);p=m.classify(self.o[n],cid);d=dict(family=m.FAMILY,version=2,params=p,oracle_text=self.o[n]['oracle_text']);return m.expand(n,cid,d,p,[v or m.CONTROLS[cid]],self.rows,self.o)[0]
 def matrix(self,cid,v):return self.case(cid,v)
 def test_whole_Oracle_and_registry_changes_rejected(self):
  m.validate_witnesses(self.o,self.rows)
  for n in m.profiles()['sources']:
   o=copy.deepcopy(self.o[n]);o['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(o)
  r=copy.deepcopy(self.rows);r['Seed Spark']['handler']='card_dummy'
  with self.assertRaises(ValueError):m.validate_witnesses(self.o,r)
 def test_controls_are_actual_paid_main_one_legal_target_no_X_guess(self):
  for cid in m.PILOT_IDS:
   c=self.case(cid);s=c['steps'];self.assertIn(dict(op='turn',player=0,value=0),s);self.assertIn(dict(op='choose_target',player=0,ref='victim'),s);self.assertIn(dict(op='cast',ref='source',value=1),s);self.assertFalse(any(x['op'] in ('choose_x','require_can_cast') for x in s))
 def test_green_generic_cost_human_menu_and_unforced_AI_are_distinct(self):
  for seat in (0,1):
   s=self.case(7948,'green_'+str(seat))['steps'];self.assertEqual([dict(op='choose_dialog',player=0,value=1)] if seat==0 else [],[x for x in s if x['op']=='choose_dialog']);self.assertIn(dict(op='set_mana',player=seat,color=0,value=2),s);self.assertIn(dict(op='set_mana',player=seat,color=3,value=1),s);self.assertIn(dict(op='set_mana',player=seat,color=5,value=1),s);self.assertIn(dict(op='assert_zone_multiplicity',player=seat,zone='battlefield',index=self.rows['Saproling']['csvid'],value=2),s)
 def test_populate_follows_real_token_producer_and_selects_existing_token(self):
  c=self.case(12841);s=c['steps'];self.assertFalse(any(x['name']=='Soldier' for x in c['setup']));self.assertLess(s.index(dict(op='cast',ref='producer',value=1)),s.index(dict(op='cast',ref='source',value=1)));self.assertIn(dict(op='choose_target',player=0,ref='token_Soldier_0'),s);self.assertEqual([0,1,2],[x['index'] for x in s if x['op']=='bind_permanent_copy' and x.get('value')==self.rows['Soldier']['csvid']]);self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='battlefield',index=self.rows['Soldier']['csvid'],value=3),s)
 def test_mutation_and_Survey_tokens_follow_source_Oracle_not_ambiguous_token_name(self):
  for cid,name,color in ((4935,'Saproling',8),(12844,'Goblin',16)):
   c=self.case(cid);s=c['steps'];self.assertFalse(any(x['name']==name for x in c['setup']));ref='token_'+name+'_0';self.assertIn(dict(op='assert_card',ref=ref,property='power',value=1),s);self.assertIn(dict(op='assert_card',ref=ref,property='toughness',value=1),s);self.assertIn(dict(op='assert_card',ref=ref,property='color',value=color),s);self.assertIn(dict(op='assert_matching_permanents',player=0,index=self.rows[name]['csvid'],property='subtype_'+name,value=1),s)
  self.assertEqual('2',self.o['Goblin']['power']);self.assertEqual((1,1,16,'Goblin'),m.TOKEN_RULES['Goblin'])
 def test_MV_life_and_Arcane_draw_use_actual_source_target_hand_and_library(self):
  s=self.case(7575)['steps'];self.assertIn(dict(op='assert_life',player=0,value=22),s)
  c=self.case(7725);s=c['steps'];self.assertIn(dict(name='Forest',ref='hand_count',player=0,zone='hand'),c['setup']);self.assertIn(dict(op='assert_zone',player=0,zone='hand',value=2),s);self.assertIn(dict(op='assert_zone_card',player=0,zone='library',index=0,value=self.rows['Mountain']['csvid']),s)
 def test_tutor_is_actual_offered_selection_tapped_new_object_and_shuffle_multiset(self):
  s=self.case(5002)['steps'];self.assertIn(dict(op='choose_zone_card',player=0,value=self.rows['Forest']['csvid']),s);self.assertIn(dict(op='observe_search_filters',value=1),s);self.assertIn(dict(op='assert_offered_legal_card',index=self.rows['Forest']['csvid'],value=1),s);self.assertIn(dict(op='bind_permanent_copy',ref='find_land',player=0,index=0,value=self.rows['Forest']['csvid']),s);self.assertIn(dict(op='assert_card',ref='find_land',property='tapped',value=1),s);self.assertIn(dict(op='assert_shuffle_count',player=0,value=1),s)
  cut=s.index(dict(op='resolve'));self.assertFalse(any(x['op']=='assert_zone_card' and x['player']==0 for x in s[cut+1:]));self.assertIn(dict(op='assert_zone',player=0,zone='library',value=2),s)
 def test_no_callback_history_counter_effect_setters_or_illegal_property(self):
  for cid in m.PILOT_IDS:
   c=self.case(cid);self.assertFalse(any(x['op'] in ('set_life','set_counter','set_card_state','dispatch_event','create_legacy','reset_death_history') for x in c['steps']));self.assertFalse(any(x['op']=='assert_card' and x.get('property','').startswith('subtype_') for x in c['steps']))
 def test_indestructible_target_stays_legal_and_independent_reward_resolves(self):
  for cid in m.PILOT_IDS:
   s=self.matrix(cid,'indestructible_0')['steps'];n='Darksteel Citadel' if cid in (5002,12844) else 'Darksteel Ingot';self.assertIn(dict(op='assert_zone_multiplicity',player=1,zone='battlefield',index=self.rows[n]['csvid'],value=1),s)
  self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='battlefield',index=self.rows['Saproling']['csvid'],value=3),self.matrix(4935,'indestructible_0')['steps']);self.assertIn(dict(op='assert_life',player=0,value=23),self.matrix(7575,'indestructible_0')['steps'])
 def test_all_illegal_target_and_countered_skip_all_later_rider_choices(self):
  for cid in m.PILOT_IDS:
   for mode in ('countered_0','target_removed_0'):
    s=self.matrix(cid,mode)['steps'];self.assertIn(dict(op='cast_response',ref='response',value=1),s);self.assertIn(dict(op='resolve_response'),s);cut=s.index(dict(op='announce_spell',ref='source'));self.assertFalse(any(x['op']=='choose_zone_card' for x in s[cut:]));self.assertFalse(any(x['op']=='choose_target' and x.get('ref')=='token_Soldier_0' for x in s[cut:]));self.assertIn(dict(op='assert_shuffle_count',player=0,value=0),s)
 def test_actual_generic_color_spends_green_not_red_and_no_extra_printed_fee(self):
  for mode,color,tokens in (('green_generic_0',3,2),('red_generic_0',4,0)):
   c=self.matrix(7948,mode);s=c['steps'];self.assertIn(dict(op='choose_mana',player=0,color=color),s);self.assertIn(dict(op='set_mana',player=0,color=0,value=2),s)
   if tokens:self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='battlefield',index=self.rows['Saproling']['csvid'],value=tokens),s)
   else:self.assertFalse(any(x['op']=='bind_permanent_copy' and x.get('value')==self.rows['Saproling']['csvid'] for x in s))
  self.assertEqual([dict(op='choose_dialog',player=0,value=0)],[x for x in self.matrix(7948,'green_generic_0')['steps'] if x['op']=='choose_dialog']);self.assertFalse(any(x['op']=='choose_dialog' for x in self.matrix(7948,'red_generic_0')['steps']))
 def test_populate_rejects_foe_and_noncreature_tokens_but_AI_uses_no_human_hint(self):
  s=self.matrix(12841,'populate_1')['steps'];self.assertFalse(any(x['op']=='choose_target' and x.get('ref')=='token_Soldier_0' for x in s));self.assertIn(dict(op='assert_zone_multiplicity',player=1,zone='battlefield',index=self.rows['Soldier']['csvid'],value=3),s)
  for mode in ('no_token_0','foe_token_0','noncreature_token_0'):
   s=self.matrix(12841,mode)['steps'];self.assertFalse(any(x['op']=='choose_target' and x.get('ref')=='token_Soldier_0' for x in s))
  s=self.matrix(12841,'noncreature_token_0')['steps'];self.assertIn(dict(op='cast',ref='producer',value=1),s);self.assertIn(dict(op='assert_matching_permanents',player=0,index=self.rows['Clue']['csvid'],property='artifact',value=1),s);self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='battlefield',index=self.rows['Clue']['csvid'],value=1),s)
 def test_Rending_threshold_is_current_hand_and_draw_follows_legal_failure(self):
  for mode,hand in (('no_hand_0',1),('threshold_fail_0',2),('hand_up_0',5),('hand_down_0',1)):
   s=self.matrix(7725,mode)['steps'];self.assertIn(dict(op='assert_zone',player=0,zone='hand',value=hand),s)
  s=self.matrix(7725,'hand_up_0')['steps'];self.assertIn(dict(op='cast_response',ref='response',value=1),s);self.assertIn(dict(op='assert_zone_multiplicity',player=1,zone='graveyard',index=self.rows['Thran Dynamo']['csvid'],value=1),s)
  s=self.matrix(7725,'hand_down_0')['steps'];self.assertIn(dict(op='assert_mana',player=0,color=1,value=3),s);self.assertIn(dict(op='assert_zone_multiplicity',player=1,zone='battlefield',index=self.rows['Sol Ring']['csvid'],value=1),s)
 def test_search_cancel_no_match_and_real_untap_generated_mana_spent_without_setter(self):
  for mode in ('no_match_0','decline_0'):
   s=self.matrix(5002,mode)['steps'];self.assertTrue(any(x['op']=='choose_optional_zone' for x in s));self.assertIn(dict(op='assert_offered_selection_required',value=0),s);self.assertIn(dict(op='assert_shuffle_count',player=0,value=1),s);self.assertFalse(any(x['op']=='bind_permanent_copy' and x.get('ref')=='find_land' for x in s))
  s=self.matrix(5002,'mana_spend_0')['steps'];i=s.index(dict(op='activate',ref='find_land',value=1));j=s.index(dict(op='cast',ref='spend',value=1));self.assertFalse(any(x['op']=='set_mana' for x in s[i:j]));self.assertIn(dict(op='assert_mana',player=0,color=3,value=1),s[i:j]);self.assertIn(dict(op='advance_scheduled_turn',value=1),s);self.assertIn(dict(op='advance_scheduled_turn',value=0),s)
 def test_regeneration_rule_uses_real_automatic_control_without_unused_intent(self):
  s=self.matrix(4935,'regeneration_boundary_0')['steps'];self.assertIn(dict(op='cast',ref='coating',value=1),s);self.assertIn(dict(op='activate',ref='coating',value=1),s);self.assertIn(dict(op='cast',ref='return_coating',value=1),s);self.assertIn(dict(op='cast',ref='reg_control',value=1),s);self.assertIn(dict(op='require_card',ref='victim',property='in_play',value=1),s);self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='graveyard',index=self.rows['Clergy of the Holy Nimbus']['csvid'],value=1),s);self.assertFalse(any(x['op'] in ('choose_regeneration','assert_unused_choices') for x in s))
  s=self.matrix(7575,'regeneration_allowed_0')['steps'];self.assertIn(dict(op='choose_regeneration',ref='victim'),s);self.assertIn(dict(op='assert_card',ref='victim',property='tapped',value=1),s);self.assertIn(dict(op='assert_life',player=0,value=24),s)
 def test_regeneration_control_uses_human_own_normal_creature_and_same_paid_target(self):
  c=self.matrix(4935,'regeneration_boundary_0');v=next(x for x in c['setup'] if x['ref']=='victim');self.assertEqual('Clergy of the Holy Nimbus',v['name']);self.assertEqual(0,v['player']);self.assertFalse(v.get('state'));s=c['steps'];self.assertIn(dict(op='assert_matching_permanents',player=0,index=self.rows['Clergy of the Holy Nimbus']['csvid'],property='artifact',value=1),s);self.assertLess(s.index(dict(op='cast',ref='reg_control',value=1)),s.index(dict(op='cast',ref='source',value=1)));self.assertEqual(3,sum(x==dict(op='choose_target',player=0,ref='victim') for x in s));self.assertFalse(any(x['op'] in ('choose_regeneration','assert_unused_choices') for x in s))
 def test_fresh_Goblin_cannot_attack_then_later_real_combat_deals_one(self):
  s=self.matrix(12844,'fresh_token_0')['steps'];self.assertIn(dict(op='attack',ref='token_Goblin_0',value=0),s)
  s=self.matrix(12844,'token_combat_0')['steps'];self.assertIn(dict(op='attack',ref='token_Goblin_0',value=1),s);self.assertIn(dict(op='combat_damage'),s);self.assertIn(dict(op='end_combat'),s);self.assertIn(dict(op='assert_life',player=1,value=19),s)
 def test_every_added_variant_has_actual_cast_and_replay_and_owner_provenance(self):
  for cid in m.PILOT_IDS:
   n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==cid)
   for v in m.matrix_variants(m.classify(self.o[n])):
    s=self.matrix(cid,v)['steps'];self.assertTrue(any(x['op']=='cast' and x.get('ref')=='source' for x in s));self.assertFalse(any(x['op'] in ('set_life','set_counter','set_card_state','dispatch_event','create_legacy','reset_death_history') for x in s))
   s=self.matrix(cid,'replay_0')['steps'];self.assertEqual(dict(op='assert_recorded_state'),s[-1]);self.assertIn(dict(op='restore'),s)
   c=self.matrix(cid,'foreign_0');self.assertIn('opponent_owned',next(x['state'] for x in c['setup'] if x['ref']=='victim'));self.assertEqual(1,next(x['player'] for x in c['setup'] if x['ref']=='victim'))
 def test_followers_preserve_distinct_target_and_regeneration_contracts(self):
  for cid,target in ((4939,['Enchantment']),(8613,['Land'])):
   n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==cid);p=m.classify(self.o[n],cid);self.assertEqual(target,p['target_types']);self.assertFalse(p['no_regeneration'])
  self.assertTrue(m.classify(self.o['Artifact Mutation'])['no_regeneration']);s=self.matrix(4939,'MV_three_0')['steps'];self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='battlefield',index=self.rows['Saproling']['csvid'],value=3),s);s=self.matrix(4939,'invalid_type_0')['steps'];self.assertIn(dict(op='cast',ref='source',value=0),s);self.assertFalse(any(x['op']=='choose_target' for x in s))
 def test_Forest_follower_accepts_nonbasic_and_rejects_nonforest_basic(self):
  c=self.case(8613);self.assertEqual('Tropical Island',next(x['name'] for x in c['setup'] if x['ref']=='find_land'));s=c['steps'];self.assertIn(dict(op='choose_zone_card',player=0,value=self.rows['Tropical Island']['csvid']),s);self.assertIn(dict(op='assert_card',ref='find_land',property='tapped',value=1),s);s=self.matrix(8613,'nonforest_guard_0')['steps'];self.assertIn(dict(op='assert_offered_legal_card',index=self.rows['Mountain']['csvid'],value=0),s);self.assertIn(dict(op='assert_offered_legal_card',index=self.rows['Tropical Island']['csvid'],value=1),s);s=self.matrix(8613,'basic_0')['steps'];self.assertIn(dict(op='choose_zone_card',player=0,value=self.rows['Forest']['csvid']),s)
 def test_all_follower_variants_use_paid_actual_actions_and_no_synthetic_effects(self):
  for cid in m.FOLLOWER_IDS:
   n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==cid)
   for v in m.variants(m.classify(self.o[n])):
    s=self.case(cid,v)['steps'];self.assertIn(dict(op='turn',player=int(v[-1]),value=0),s);self.assertTrue(any(x['op']=='cast' and x.get('ref')=='source' for x in s));self.assertFalse(any(x['op'] in ('set_counter','set_life','dispatch_event','create_legacy','set_card_state') for x in s))
  c=self.matrix(8613,'mana_spend_0');self.assertEqual('Forest',next(x['name'] for x in c['setup'] if x['ref']=='find_land'));self.assertIn(dict(op='activate',ref='find_land',value=1),c['steps']);self.assertIn(dict(op='cast',ref='spend',value=1),c['steps'])
if __name__=='__main__':unittest.main()
