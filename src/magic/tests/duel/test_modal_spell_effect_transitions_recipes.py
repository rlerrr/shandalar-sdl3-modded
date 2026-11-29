"""Focused canonical pin, real-choice order and cost/lifecycle guards."""
from copy import deepcopy
from functools import lru_cache
import json,unittest
from pathlib import Path
import modal_spell_effect_transitions_recipes as m
from generate_cases import registry
@lru_cache(maxsize=1)
def inputs():
 live=Path(__import__('generate_cases').__file__).parent
 return {r['name']:r for r in registry() if r['kind']!='internal'},json.loads((live/'data/oracle.json').read_bytes())['cards']
def board(c,mode,p=0):
 rows,oracle=inputs();name=next(n for n,v in m.profiles()['sources'].items() if v['registry']['csvid']==c);b=m.Board(c,name,mode,p,rows,oracle);b.run();return b
class ModalPilotGuards(unittest.TestCase):
 def test_complete_source_record_and_explicit_variants_fail_closed(self):
  for n,p in m.profiles()['sources'].items():
   o=p['oracle'];c=p['registry']['csvid'];shape=m.classify(o,c);d=dict(family=m.FAMILY,version=2,params=shape,oracle_text=o['oracle_text'],variants=m.variants(shape))
   m.spec(d,o)
   for key,val in (('mana_cost','{0}'),('oracle_text',o['oracle_text']+' changed'),('keywords',['Flying'])):
    x=deepcopy(o);x[key]=val
    with self.assertRaises(ValueError):m.classify(x,c)
   for key,val in (('family','other'),('version',True),('variants',['not_a_variant'])):
    x=deepcopy(d);x[key]=val
    with self.assertRaises(ValueError):m.spec(x,o)
 def test_every_source_is_real_paid_cast_and_clears_both_seeded_pools(self):
  for c in m.MODES:
   for v in m.variants({'csvid':c}):
    mode,p=v.rsplit('_',1);b=board(c,mode,int(p));self.assertTrue(any(x[0]=='cast' and x[1]=='source' for x in b.steps) or mode=='grave_boundary');self.assertFalse(any(x[0] in ('set_counter','dispatch_event','reset_death_history') for x in b.steps));self.assertEqual({x[4] for x in b.steps[:15] if x[0]=='set_mana'},{0,1});self.assertEqual(len(b.setup),len({x[0] for x in b.setup}))
 def test_short_budget_has_no_ready_own_provider_to_silently_pay_it(self):
  for c in m.MODES:
   for p in (0,1):
    b=board(c,'short',p);self.assertTrue(all(flags==1 for r,who,z,i,flags in b.setup if z==1 and who==p));self.assertFalse(any(x[0]=='choose_dialog' for x in b.steps));self.assertEqual(sum(b.wallet[p]),sum(b.cost('source'))-1)
 def test_hull_partial_loss_uses_full_real_response_drain(self):
  for p in (0,1):
   b=board(m.HULL,'lost_artifact',p);s=b.steps;i=next(i for i,x in enumerate(s) if x[0]=='resolve_response');self.assertEqual(s[i-1][0:1],('assert_stack',));self.assertEqual(s[i-1][5],2);self.assertEqual(b.objects['artifact']['zone'],'hand');self.assertEqual(b.objects['enchantment']['zone'],'graveyard');self.assertFalse(any(x[0]=='assert_stack' and x[5]==1 for x in s[i+1:]))
 def test_azorius_stolen_target_really_changes_control_before_owner_topdeck(self):
  b=board(m.AZORIUS,'top_stolen');s=b.steps;self.assertEqual(b.owners['victim'],1);self.assertEqual(b.objects['victim']['zone'],'library');self.assertEqual(b.library[1][0],'victim');self.assertEqual(b.objects['theft']['zone'],'graveyard');self.assertTrue(any(x[0]=='cast' and x[1]=='theft' for x in s));self.assertTrue(any(x[0]=='bind_permanent_copy' and x[1]=='victim' for x in s))
 def test_creators_define_actual_tokens_never_seeded_generic_stats(self):
  for c,mode,name,size,qty in ((m.SELESNYA,'knight','Knight',2,1),(m.MARDU,'tokens','Warrior',1,2)):
   b=board(c,mode);self.assertEqual(len(b.token_meta),qty);self.assertTrue(all(x==dict(power=size,toughness=size,color=32) for x in b.token_meta.values()));self.assertFalse(any(x[3]==b.rows[name]['csvid'] for x in b.setup));self.assertEqual(sum(x[0]=='bind_permanent_copy' for x in b.steps),qty)
 def test_orzhov_auras_have_paid_owner_turns_and_distinct_destinations(self):
  b=board(m.ORZHOV,'bounce_auras');self.assertEqual(b.objects['aura']['zone'],'hand');self.assertEqual(b.objects['foe_aura']['zone'],'graveyard');self.assertEqual(b.objects['host']['zone'],'hand');self.assertTrue(any(x[0]=='advance_turn' for x in b.steps));self.assertEqual({x[1] for x in b.steps if x[0]=='cast'},{'aura','foe_aura','source'})
 def test_orzhov_zero_one_two_mana_value_reanimation_is_independent(self):
  for mode,mv in (('reanimate_zero',0),('reanimate_one',1),('grave_boundary',2)):
   b=board(m.ORZHOV,mode);self.assertEqual(b.oracle[b.objects['corpse']['name']]['cmc'],mv);self.assertEqual(b.objects['corpse']['zone'],'battlefield' if mv<=1 else 'graveyard')
 def test_mardu_first_strike_uses_fresh_blocker_not_illegal_fresh_attacker(self):
  b=board(m.MARDU,'first_strike');s=b.steps;i=next(i for i,x in enumerate(s) if x[0]=='cast' and x[1]=='source');a=next(i for i,x in enumerate(s) if x[0]=='attack');bl=next(i for i,x in enumerate(s) if x[0]=='block');self.assertLess(a,i);self.assertLess(i,bl);self.assertEqual(b.objects['token0']['zone'],'battlefield');self.assertEqual(b.objects['blocker']['zone'],'graveyard')
 def test_austere_distinct_modes_all_pairs_and_indestructible_overlap(self):
  self.assertEqual([x for x in m.MODES[m.AUSTERE] if x.startswith('pair')],['pair01','pair02','pair03','pair12','pair13','pair23'])
  b=board(m.AUSTERE,'pair02');self.assertEqual(b.objects['overlap']['zone'],'battlefield');self.assertEqual(b.objects['shield']['zone'],'battlefield');self.assertEqual(b.objects['small0']['zone'],'graveyard');self.assertEqual(b.objects['large0']['zone'],'battlefield')
 def test_wretched_all_three_menus_precede_every_target(self):
  b=board(m.WRETCHED,'mixed');s=b.steps;menus=[i for i,x in enumerate(s) if x[0]=='choose_dialog'];targets=[i for i,x in enumerate(s) if x[0] in ('choose_target','choose_player','choose_zone_card')];self.assertEqual(len(menus),3);self.assertLess(max(menus),min(targets));self.assertEqual(b.life[0],19);self.assertEqual(b.objects['corpse0']['zone'],'hand');self.assertEqual(b.stats('victim0'),(-2,5))
 def test_replay_repeats_real_paid_actions_without_new_setup_injection(self):
  for c in m.MODES:
   s=board(c,'replay').steps;cap=next(i for i,x in enumerate(s) if x[0]=='capture');record=next(i for i,x in enumerate(s) if x[0]=='record_state');restore=next(i for i,x in enumerate(s) if x[0]=='restore');self.assertEqual(s[cap+1:record],s[restore+1:-1]);self.assertEqual(s[-1][0],'assert_recorded_state')

class WretchedResponseGuard(unittest.TestCase):
 def test_ai_target_loss_uses_actual_paid_nontargeted_bounce_without_rules_override(self):
  b=board(m.WRETCHED,'lost_shrink',1);self.assertEqual(b.objects['answer']['name'],'Evacuation');self.assertEqual(b.cost('answer'),[3,0,2,0,0,0]);self.assertEqual(b.life,[20,19]);self.assertEqual(b.objects['corpse0']['zone'],'hand');self.assertTrue(all(b.objects['victim'+str(i)]['zone']=='hand' and b.objects['victim'+str(i)]['player']==0 for i in range(3)));s=b.steps;cast=next(i for i,x in enumerate(s) if x[0]=='cast_response');end=next(i for i,x in enumerate(s) if x[0]=='resolve_response');self.assertEqual(s[cast+1][5],2);self.assertFalse(any(x[0]=='choose_target' for x in s[cast-7:end]));self.assertFalse(any(x[0] in ('set_card_available','set_counter') for x in s));self.assertEqual(board(m.WRETCHED,'lost_shrink',0).objects['answer']['name'],'Boomerang')

class ModalFollowerGuards(unittest.TestCase):
 def test_target_only_vines_has_no_invented_mode_intent(self):
  for p in (0,1):
   for mode,target in (('artifact','artifact'),('flying','flyer')):
    b=board(12155,mode,p);self.assertFalse(any(x[0]=='choose_dialog' for x in b.steps));self.assertTrue(any(x[0]=='choose_target' and x[1]==target for x in b.steps));self.assertEqual(b.objects[target]['zone'],'graveyard')
 def test_doomfall_opponent_is_native_and_creature_choice_belongs_to_foe(self):
  for p in (0,1):
   b=board(17122,'creature',p);s=b.steps;self.assertFalse(any(x[0]=='choose_player' for x in s));choice=next(i for i,x in enumerate(s) if x[0]=='choose_target');cast=next(i for i,x in enumerate(s) if x[0]=='cast');self.assertGreater(choice,cast);self.assertEqual(s[choice][4],1-p);self.assertEqual(b.objects['victim']['zone'],'exile')
 def test_kolaghan_two_modes_precede_sorted_distinct_target_kinds(self):
  for p in (0,1):
   b=board(14949,'pair02',p);s=b.steps;menus=[x[5] for x in s if x[0]=='choose_dialog'];self.assertEqual(menus,[0,2]);lastmenu=max(i for i,x in enumerate(s) if x[0]=='choose_dialog');targetops=[(i,x[0]) for i,x in enumerate(s) if x[0] in ('choose_zone_card','choose_target')];self.assertEqual([x[1] for x in targetops],['choose_zone_card','choose_target']);self.assertGreater(targetops[0][0],lastmenu);self.assertEqual(b.objects['corpse']['zone'],'hand');self.assertEqual(b.objects['artifact']['zone'],'graveyard')
 def test_confluences_repeat_three_before_targets_and_real_creator_tokens(self):
  for p in (0,1):
   for c,mode,expected in ((15515,'artifacts3',[2,2,2]),(15535,'exile3',[1,1,1])):
    b=board(c,mode,p);s=b.steps;menus=[i for i,x in enumerate(s) if x[0]=='choose_dialog'];targets=[i for i,x in enumerate(s) if x[0]=='choose_target'];self.assertEqual([s[i][5] for i in menus],expected);self.assertLess(max(menus),min(targets))
   b=board(15535,'knights3',p);self.assertEqual(len(b.token_meta),3);self.assertTrue(all(v==dict(power=2,toughness=2,color=32) for v in b.token_meta.values()));self.assertFalse(any(x[3]==b.rows['Knight']['csvid'] for x in b.setup))
   z=board(2282,'zombie',p);self.assertEqual(z.token_meta['token0'],dict(power=2,toughness=2,color=2));self.assertFalse(any(x[3]==z.rows['Zombie']['csvid'] for x in z.setup))
 def test_piety_aura_is_really_paid_and_soldier_is_oracle_soldier(self):
  for p in (0,1):
   b=board(6224,'aura',p);s=b.steps;self.assertEqual([x[1] for x in s if x[0]=='cast'],['aura','source']);self.assertEqual(b.objects['aura']['zone'],'graveyard');self.assertEqual(b.stats('ally'),(4,4));self.assertIn('Soldier',b.oracle[b.objects['ally']['name']]['type_line'])
 def test_landwalk_checks_defending_land_and_real_expiry(self):
  for c,land in ((2710,'Swamp'),(8821,'Island')):
   for p in (0,1):
    walking=board(c,'walk',p);absent=board(c,'no_land',p);expired=board(c,'expiry',p);self.assertEqual(walking.objects['walk_land']['name'],land);self.assertEqual(walking.objects['walk_land']['player'],1-p);self.assertEqual(walking.objects['ally']['zone'],'battlefield');self.assertEqual(absent.objects['ally']['zone'],'graveyard');self.assertEqual(expired.objects['ally']['zone'],'graveyard');self.assertEqual(next(x[5] for x in walking.steps if x[0]=='block'),0);self.assertEqual(next(x[5] for x in expired.steps if x[0]=='block'),1)
 def test_planeswalker_exile_world_uses_both_paid_entries_without_setters(self):
  b=board(13003,'planeswalkers');s=b.steps;self.assertEqual([x[1] for x in s if x[0]=='cast'],['walker','foe_walker','source']);self.assertEqual(b.objects['walker']['zone'],'exile');self.assertEqual(b.objects['foe_walker']['zone'],'exile');self.assertFalse(any(x[0] in ('set_counter','set_subtype','dispatch_event') for x in s))
 def test_response_partial_target_loss_retains_real_drain_and_other_effect(self):
  for p in (0,1):
   b=board(16735,'lost_first',p);s=b.steps;i=next(i for i,x in enumerate(s) if x[0]=='resolve_response');self.assertEqual(s[i-1][5],2);self.assertEqual(b.objects['ally']['zone'],'hand');self.assertEqual(b.stats('ally2'),(4,2));self.assertFalse(any(x[0]=='assert_stack' and x[5]==1 for x in s[i+1:]));self.assertEqual(b.buffs,{'ally2':(2,0)})
 def test_confluence_partial_loss_retains_a_second_legal_target(self):
  for p in (0,1):
   fiery=board(15515,'lost_artifact',p);righteous=board(15535,'lost_enchantment',p)
   for b,stem,menus in ((fiery,'artifact',[1,2,2]),(righteous,'enchantment',[0,1,1])):
    self.assertEqual([x[5] for x in b.steps if x[0]=='choose_dialog'],menus);self.assertEqual([x[1] for x in b.steps if x[0]=='choose_target'][:2],[stem+'0',stem+'1']);self.assertEqual(b.objects[stem+'0']['zone'],'hand');self.assertEqual(b.objects[stem+'1']['zone'],'graveyard' if b.csvid==15515 else 'exile')
   self.assertEqual(fiery.life[1-p],18);self.assertEqual(fiery.damage,{});self.assertEqual(righteous.life,[20,20]);self.assertEqual(len(righteous.token_meta),1)
 def test_disabled_modes_keep_other_printed_modes_legal_and_all_state_unchanged(self):
  for c,mode,index in ((638,'wrong_color',0),(2282,'ineligible',1),(2717,'power_boundary',2),(3052,'ground_only',1),(5210,'black_only',1),(5324,'not_attacking',1),(6224,'not_soldier',1),(14390,'ineligible',0),(14648,'kill_three',1)):
   for p in (0,1):
    b=board(c,mode,p);self.assertEqual(b.objects['source']['zone'],'hand');self.assertEqual(b.wallet[p],b.cost('source'));self.assertEqual([x[5] for x in b.steps if x[0]=='choose_dialog'],[index]);self.assertFalse(any(x[0] in ('choose_target','can_cast') for x in b.steps));self.assertEqual(next(x[5] for x in b.steps if x[0]=='cast'),0)
 def test_union_target_denials_have_only_a_real_nonflying_nonartifact_creature(self):
  for c in (12155,17377):
   for p in (0,1):
    b=board(c,'ground_only',p);self.assertEqual([r for r,o in b.objects.items() if o['zone']=='battlefield'],['ground']);self.assertEqual(b.objects['source']['zone'],'hand');self.assertFalse(any(x[0] in ('choose_dialog','choose_target') for x in b.steps));self.assertEqual([x[5] for x in b.steps if x[0]=='can_cast'],[0])

class ActualEightFixtureGuards(unittest.TestCase):
 def test_countered_resolution_only_menus_are_not_queued(self):
  for c in (13003,14532):
   for p in (0,1):
    b=board(c,'countered',p);self.assertFalse(any(x[0]=='choose_dialog' for x in b.steps));self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['counter']['zone'],'graveyard');self.assertEqual([x[5] for x in b.steps if x[0]=='assert_stack'][-1],0)
 def test_nova_acknowledges_only_actual_extra_cast_dialog_before_response(self):
  for p in (0,1):
   b=board(18895,'countered',p);s=b.steps;menus=[i for i,x in enumerate(s) if x[0]=='choose_dialog'];cast=next(i for i,x in enumerate(s) if x[0]=='cast');response=next(i for i,x in enumerate(s) if x[0]=='cast_response');self.assertEqual(len(menus),2);self.assertLess(menus[0],cast);self.assertLess(cast,menus[1]);self.assertLess(menus[1],response);self.assertTrue(all(s[i][4]==p and s[i][5]==0 for i in menus));self.assertEqual(b.objects['creature0']['zone'],'battlefield');self.assertEqual(b.objects['creature1']['zone'],'battlefield')
 def test_surviving_flyer_has_no_entry_pile_trigger_and_takes_exact_four(self):
  for p in (0,1):
   b=board(3052,'flyer_survives',p);o=b.oracle[b.objects['flyer']['name']];self.assertEqual(b.objects['flyer']['name'],'Sphinx of Magosi');self.assertEqual(o['toughness'],'6');self.assertIn('Flying',o['keywords']);self.assertNotIn('enters',o['oracle_text']);self.assertEqual(b.stats('flyer'),(6,6));self.assertEqual(b.damage['flyer'],4);self.assertFalse(any(x[0]=='activate' for x in b.steps));self.assertEqual(b.objects['flyer']['zone'],'battlefield')
