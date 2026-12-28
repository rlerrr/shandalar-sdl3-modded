"""Focused independent Oracle/cost/ownership/native-input pilot contracts."""
import unittest
from copy import deepcopy
import death_trigger_zone_transitions_recipes as m
def inputs():
 p=m.profiles();rows={n:v['registry'] for role in ('sources','witnesses','tokens') for n,v in p[role].items()};rows.update({n:v['registry'] for n,v in p.get('native_forms',{}).items()});oracle={n:v['oracle'] for role in ('sources','witnesses') for n,v in p[role].items()};return rows,oracle
def board(c,mode,owner=0):
 rows,oracle=inputs();n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==c);b=m.Board(c,n,mode,owner,rows,oracle);b.run();return b
class Guards(unittest.TestCase):
 def test_whole_records_and_exact_distinct_variant_schema(self):
  self.assertEqual(len(m.MODES),8)
  for n,p in m.profiles()['sources'].items():
   o=p['oracle'];c=p['registry']['csvid'];shape=m.classify(o,c);d=dict(family=m.FAMILY,version=2,params=shape,oracle_text=o['oracle_text'],variants=m.variants(shape));m.spec(d,o)
   for k,v in (('family','wrong'),('version',True),('variants',[]),('variants',['unknown_0']),('variants',[d['variants'][0]]*2)):
    x=deepcopy(d);x[k]=v
    with self.assertRaises(ValueError):m.spec(x,o)
   x=deepcopy(o);x['oracle_text']+=' Changed'
   with self.assertRaises(ValueError):m.classify(x,c)
 def test_every_scene_uses_actual_cast_or_native_provider_no_fabricated_history(self):
  count=0
  for c,modes in m.MODES.items():
   for mode in modes:
    for owner in (0,1):
     b=board(c,mode,owner);count+=1;self.assertEqual(len(b.setup),len({r for r,*_ in b.setup}));self.assertFalse(any(x[0] in ('set_counter','dispatch_event','reset_death_history') for x in b.steps))
     self.assertTrue(any(x[0] in ('cast','activate','require_can_cast','require_can_activate') for x in b.steps));self.assertTrue(all(flags in (0,8) for *_,flags in b.setup))
  self.assertEqual(count,114)
 def test_athreos_is_owner_scope_and_opponent_real_three_life_payment(self):
  for owner in (0,1):
   ret=board(m.ATHREOS,'return',owner);pay=board(m.ATHREOS,'pay',owner);low=board(m.ATHREOS,'low_life',owner);foreign=board(m.ATHREOS,'foreign_death',owner)
   self.assertEqual(ret.objects['victim']['zone'],'hand');self.assertEqual(pay.objects['victim']['zone'],'graveyard');self.assertEqual(pay.life[1-owner],17);self.assertEqual(low.life[1-owner],2);self.assertEqual(low.objects['victim']['zone'],'hand');self.assertEqual(foreign.objects['victim']['zone'],'graveyard')
   stolen=board(m.ATHREOS,'stolen',owner);self.assertTrue(any(x[0]=='cast' and x[1]=='theft' for x in stolen.steps));self.assertEqual(stolen.objects['victim'],dict(name='Sage of Lat-Nam',player=owner,zone='hand'))
 def test_devotion_seven_is_real_colored_permanents_not_counter_setter(self):
  b=board(m.ATHREOS,'devotion_high');self.assertTrue(b.athreos_creature);self.assertEqual(b.stats('source'),(5,4));self.assertEqual([b.oracle[b.objects[r]['name']]['mana_cost'] for r in ('source','devotion_b','devotion_w')],['{1}{W}{B}','{B}{B}{B}','{2}{W}{W}'])
  self.assertEqual(board(m.ATHREOS,'indestructible').objects['source']['zone'],'battlefield')
 def test_puca_unique_hybrid_payment_actual_copy_and_retained_ability(self):
  b=board(m.PUCA,'retained');self.assertEqual(b.objects['source']['name'],'Furnace Whelp');self.assertEqual(b.stats('source'),(2,2));self.assertEqual(sum(x[0]=='cast' and x[1].startswith('kill') for x in b.steps),2)
  self.assertEqual(board(m.PUCA,'copy_black').cost('source'),[1,2,0,0,0,0]);self.assertEqual(board(m.PUCA,'copy_blue').cost('source'),[1,0,2,0,0,0])
  for mode in ('decline','unfunded'):self.assertEqual(board(m.PUCA,mode).objects['source']['name'],'Cemetery Puca')
 def test_marked_return_and_later_death_preserve_actual_owner(self):
  for owner in (0,1):
   b=board(m.SLAVER,'marked',owner);self.assertEqual(b.objects['victim']['player'],owner);self.assertEqual(b.owners['victim'],1-owner);self.assertIn('victim',b.zombies);self.assertEqual(b.damage['source'],1)
   dead=board(m.SLAVER,'owner_grave',owner);self.assertEqual(dead.objects['victim']['player'],1-owner);self.assertEqual(dead.objects['victim']['zone'],'graveyard')
   self.assertEqual(board(m.SLAVER,'mark_expired',owner).objects['victim']['zone'],'graveyard')
 def test_delayed_betrayal_has_grave_receipt_then_real_end_step_and_rebind(self):
  b=board(m.BETRAYAL,'foe');s=b.steps;end=next(i for i,x in enumerate(s) if x[0]=='cleanup');bind=next(i for i,x in enumerate(s) if x[0]=='bind_permanent_copy' and x[1]=='victim');self.assertLess(end,bind);self.assertEqual(b.plus['victim'],1);self.assertEqual(b.stats('victim'),(2,3));self.assertTrue(any(x[0]=='assert_zone_multiplicity' and x[6]==3 and x[5]==1 for x in s[:end]))
  self.assertEqual(board(m.BETRAYAL,'source_removed').objects['victim']['zone'],'battlefield');self.assertEqual(board(m.BETRAYAL,'missing_corpse').objects['victim']['zone'],'exile')
 def test_gift_owner_return_precedes_delayed_aura_and_lost_host(self):
  b=board(m.GIFT,'foreign_host');s=b.steps;end=next(i for i,x in enumerate(s) if x[0]=='cleanup');host=next(i for i,x in enumerate(s) if x[0]=='bind_permanent_copy' and x[1]=='host');aura=next(i for i,x in enumerate(s) if x[0]=='bind_permanent_copy' and x[1]=='source');self.assertLess(host,end);self.assertLess(end,aura);self.assertEqual(b.objects['host']['player'],1)
  twice=board(m.GIFT,'own');self.assertEqual(sum(x[0]=='bind_permanent_copy' and x[1]=='host' for x in twice.steps),2);self.assertEqual(sum(x[0]=='bind_permanent_copy' and x[1]=='source' for x in twice.steps),2)
  lost=board(m.GIFT,'host_removed_before_end');self.assertEqual(lost.objects['source']['zone'],'graveyard');self.assertEqual(lost.objects['host']['zone'],'graveyard')
 def test_haunt_is_real_spell_exile_link_and_second_effect_not_token_setup(self):
  b=board(m.SEIZE,'haunt_death');self.assertEqual(b.objects['source']['zone'],'exile');self.assertEqual(b.objects['second']['zone'],'graveyard');self.assertEqual(len(b.token_meta),2);self.assertFalse(any(c==b.rows['Spirit']['csvid'] for _,_,_,c,_ in b.setup));self.assertTrue(all(x==dict(power=1,toughness=1,color=32) for x in b.token_meta.values()))
  self.assertEqual(board(m.SEIZE,'haunt_target_gone').objects['haunted']['zone'],'hand')
  for mode in ('wrong_white','wrong_black'):
   b=board(m.SEIZE,mode);self.assertFalse(any(x[0]=='cast' for x in b.steps));self.assertTrue(any(x[0]=='require_can_cast' and x[5]==0 for x in b.steps))
 def test_haakon_native_provider_not_instant_only_wrapper_or_fake_hand_cast(self):
  for owner in (0,1):
   b=board(m.HAAKON,'grave_cast',owner);self.assertEqual(b.setup[0][2],3);self.assertTrue(any(x[0]=='bind_internal_effect' and x[5]==24922 for x in b.steps));self.assertTrue(any(x[0]=='activate' and x[1]=='rules' for x in b.steps));self.assertTrue(any(x[0]=='choose_dialog' and x[5]==1 for x in b.steps));self.assertFalse(any(x[0] in ('cast_graveyard','cast') for x in b.steps));self.assertEqual(b.objects['source']['zone'],'battlefield')
   self.assertEqual(board(m.HAAKON,'death',owner).life[owner],18)
   self.assertEqual(board(m.HAAKON,'knight_creature',owner).objects['knight']['zone'],'battlefield')
   self.assertEqual(board(m.HAAKON,'knight_instant',owner).objects['victim']['zone'],'graveyard')
 def test_gate_real_sixth_death_then_costs_and_typed_named_zone_search(self):
  for mode in ('gift_hand','gift_grave','gift_library'):
   b=board(m.GATE,mode);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['gift']['zone'],'battlefield');self.assertEqual(b.life[0],21);self.assertEqual(sum(o['zone']=='graveyard' and b.creature(r) for r,o in b.objects.items()),6)
   self.assertTrue(any(x[0]=='activate' and x[1]=='source' for x in b.steps));self.assertTrue(any(x[0]=='cast' and x[1]=='kill' for x in b.steps))
  library=board(m.GATE,'gift_library');self.assertTrue(any(x[0]=='assert_shuffle_count' and x[5]==1 for x in library.steps))
  self.assertEqual(board(m.GATE,'threshold_five').objects['source']['zone'],'battlefield');self.assertEqual(board(m.GATE,'foreign_death').life,[20,20]);self.assertEqual(board(m.GATE,'token_death').life,[20,20])
 def test_gate_unique_discard_and_atomic_real_goblin_pair(self):
  b=board(m.GATE,'loot');self.assertEqual(len(b.library[0]),3);self.assertEqual(b.objects['deck0']['zone'],'graveyard');self.assertTrue(any(x[0]=='discard_policy' and x[5]==1 for x in b.steps))
  b=board(m.GATE,'token_death');bind=next(i for i,x in enumerate(b.steps) if x[0]=='bind_permanent_copy' and x[1].startswith('goblin'));self.assertEqual(b.steps[bind-2][5],2)
 def test_all_moved_permanent_refs_are_explicitly_rebound(self):
  for c,mode in ((m.SLAVER,'marked'),(m.BETRAYAL,'foe'),(m.GIFT,'foreign_host'),(m.HAAKON,'grave_cast'),(m.GATE,'gift_hand')):
   b=board(c,mode);self.assertTrue(any(x[0]=='bind_permanent_copy' for x in b.steps))
 def test_replay_copies_real_actions_and_preserves_strict_choice_clearing(self):
  for c in m.MODES:
   b=board(c,'replay');s=b.steps;a=next(i for i,x in enumerate(s) if x[0]=='capture');z=next(i for i,x in enumerate(s) if x[0]=='record_state');r=next(i for i,x in enumerate(s) if x[0]=='restore');self.assertEqual(s[a+1:z],s[r+1:-1]);self.assertEqual(s[-1][0],'assert_recorded_state');self.assertEqual(s[z-3][0],'assert_unused_choices')

 def test_delayed_aura_reentry_uses_returned_host_without_retargeting(self):
  for mode in ('own','foreign_host','replay'):
   for owner in (0,1):
    s=board(m.GIFT,mode,owner).steps
    ends=[i for i,x in enumerate(s) if x[0]=='cleanup']
    self.assertTrue(ends)
    for i in ends:
     self.assertNotEqual(s[i-1][0],'choose_target')
     self.assertEqual(s[i+1][0],'refresh')
     self.assertEqual(s[i+4][0:2],('bind_permanent_copy','source'))
     self.assertEqual(s[i+4][4],owner)
 def test_named_gift_uses_actual_hand_grave_library_search_order(self):
  hand=board(m.GATE,'gift_hand');self.assertEqual(sum(x[0]=='choose_optional_zone' for x in hand.steps),1);self.assertFalse(any(x[0]=='choose_zone_card' for x in hand.steps));self.assertTrue(any(x[0]=='assert_forced_zone_choices' and x[5]==0 for x in hand.steps))
  grave=board(m.GATE,'gift_grave');s=grave.steps;wanted=next(i for i,x in enumerate(s) if x[0]=='choose_zone_card');self.assertEqual(s[wanted+1][0],'choose_optional_zone');self.assertEqual(s[wanted+1][5],grave.rows['Forest']['csvid'])
  self.assertFalse(any(x[0]=='choose_optional_zone' for x in board(m.GATE,'gift_library').steps))
 def test_devotion_receipt_uses_real_paired_creature_form_without_changing_primary(self):
  for owner in (0,1):
   b=board(m.ATHREOS,'devotion_high',owner);self.assertEqual(b.objects['source']['name'],'Athreos, God of Passage');self.assertTrue(any(x[0]=='assert_zone_multiplicity' and x[4]==owner and x[6]==1 and x[7]==13846 and x[5]==1 for x in b.steps));self.assertEqual(b.stats('source'),(5,4))
 def test_expired_damage_is_observed_after_actual_next_turn_and_untap(self):
  for owner in (0,1):
   b=board(m.SLAVER,'mark_expired',owner);s=b.steps;kill=next(i for i,x in enumerate(s) if x[0]=='cast' and x[1]=='kill');untap=next(i for i,x in enumerate(s) if x[0]=='untap_step');self.assertLess(untap,kill);self.assertEqual(s[untap][4],1-owner);self.assertEqual(s[untap-1][0],'advance_turn')

 def test_retained_copy_human_selects_actual_native_legacy_not_copied_creature(self):
  b=board(m.PUCA,'retained',0);s=b.steps;bind=next(i for i,x in enumerate(s) if x[0]=='bind_internal_effect' and x[1]=='retained_trigger');self.assertEqual(s[bind][5],903);second=next(i for i,x in enumerate(s) if x[0]=='cast' and x[1]=='kill2');self.assertLess(bind,second);choices=[x[1] for x in s if x[0]=='choose_trigger_source'];self.assertEqual(choices,['source','retained_trigger'])
  self.assertFalse(any(x[0]=='bind_internal_effect' for x in board(m.PUCA,'retained',1).steps))


def follower(c,mode,owner=0):
 rows,oracle=inputs();n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==c);b=m.followers.FollowerBoard(c,n,mode,owner,rows,oracle);b.run();return b
class FollowerGuards(unittest.TestCase):
 def test_all35_follower_models_are_pinned_real_actions_without_fake_history(self):
  total=0
  for c in m.followers.IDS:
   n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==c)
   for v in m.variants(m.classify(m.profiles()['sources'][n]['oracle'],c)):
    mode,p=v.rsplit('_',1);b=follower(c,mode,int(p));total+=1;self.assertEqual(len(b.setup),len({r for r,*_ in b.setup}));self.assertTrue(any(x[0] in ('cast','play_land') and x[5]==1 for x in b.steps) or c==13014 and mode=='foreign_denied' and any(x[0]=='require_can_cast' and x[5]==0 for x in b.steps));self.assertFalse(any(x[0] in ('set_counter','dispatch_event','reset_death_history') for x in b.steps));self.assertTrue(all(x[-1] in (0,8) for x in b.setup))
  self.assertEqual(total,367)
 def test_true_iname_twelve_mana_source_fee_is_not_clamped(self):
  b=follower(7661,'cast_search');self.assertEqual(b.cost('source'),[8,2,0,2,0,0]);self.assertEqual(b.oracle[b.name]['mana_cost'],'{8}{B}{B}{G}{G}')
 def test_withdrawn_gate_hand_intent_remains_only_in_private_unenrolled_model(self):
  # Enrollment omission is proved independently by the production generator.
  self.assertIn('gift_hand',m.MODES[m.GATE]);self.assertEqual(m.profiles()['sources']['Gate to the Afterlife']['oracle']['oracle_id'],'5a682ec5-78e6-4238-b5c2-e94b7a8f8066')
 def test_aura_owner_and_source_controller_return_are_distinct(self):
  for c in (2280,12499):
   b=follower(c,'foreign_host');self.assertEqual(b.owners['host'],1);self.assertEqual(b.objects['host']['player'],0);self.assertEqual(b.objects['host']['zone'],'battlefield')
  b=follower(5436,'foreign_host');self.assertEqual(b.objects['host']['player'],1);self.assertEqual(b.objects['host']['zone'],'hand')
 def test_real_token_death_never_becomes_same_name_search(self):
  for c in (3869,5747):
   b=follower(c,'token_death');self.assertEqual(len(b.token_meta),2);self.assertEqual(sum(o['zone']=='ceased' for o in b.objects.values()),1);self.assertTrue(any(x[0]=='cast' and x[1]=='factory' for x in b.steps));self.assertFalse(any(x[0]=='choose_zone_card' for x in b.steps))
 def test_power_lki_tokens_follow_actual_growth_and_negative_power(self):
  self.assertEqual(len(follower(13014,'power_four').token_meta),4);self.assertEqual(len(follower(13014,'power_one').token_meta),1);self.assertEqual(len(follower(13014,'negative_power').token_meta),0)
 def test_helvault_never_promotes_ai_strategy_denial_into_oracle_ban(self):
  self.assertIn('own_human_0',m.variants({'csvid':12206}));self.assertNotIn('own_human_1',m.variants({'csvid':12206}));b=follower(12206,'linked_return',1);self.assertEqual(b.objects['victim']['player'],0);self.assertEqual(b.objects['victim2']['player'],0);self.assertEqual(b.objects['source']['zone'],'graveyard')
 def test_merens_thresholds_use_real_death_and_real_mana_values(self):
  for mode in ('equal','below','above','foreign_death'):
   b=follower(15527,mode);self.assertTrue(any(x[0]=='cast' and x[1]=='kill' for x in b.steps));r='target' if mode in ('below','foreign_death') else 'victim';self.assertEqual(b.objects[r]['zone'],'hand' if mode in ('above','foreign_death') else 'battlefield')
  b=follower(15527,'experience_persists');self.assertTrue(any(x[0]=='cast' and x[1]=='reanimate' for x in b.steps));self.assertEqual(b.life[0],16)
 def test_land_source_uses_actual_play_and_printed_immediate_color(self):
  for c,color in ((7478,0),(8545,5)):
   b=follower(c,'mana');self.assertTrue(any(x[0]=='play_land' for x in b.steps));self.assertEqual(b.wallet[0][color],1);self.assertEqual(b.tapped['source'],1)
  b=follower(7478,'death');self.assertEqual(list(b.token_meta.values()),[dict(power=1,toughness=1,color=0)])
 def test_recurring_auras_use_real_upkeep_and_no_creature_damage_carrier(self):
  b=follower(807,'no_creature');self.assertTrue(any(x[0]=='upkeep_step' for x in b.steps));self.assertTrue(any(x[0]=='cast' and x[1]=='carrier' for x in b.steps));self.assertEqual(b.life,[19,18])
  b=follower(11152,'replay');self.assertTrue(any(x[0]=='choose_target' and x[1]=='next' for x in b.steps));self.assertEqual(b.objects['source']['zone'],'graveyard')
 def test_oathkeeper_grave_and_exile_are_real_distinct_departures(self):
  grave=follower(7328,'source_grave');exiled=follower(7328,'source_exile');self.assertEqual(grave.objects['source']['zone'],'graveyard');self.assertEqual(grave.objects['host']['zone'],'exile');self.assertEqual(exiled.objects['source']['zone'],'exile');self.assertEqual(exiled.objects['host']['zone'],'battlefield')
 def test_funded_toshiro_has_real_payable_instant_and_safe_optional_decline(self):
  b=follower(7584,'cast_instant');self.assertEqual(b.objects['instant']['zone'],'exile');self.assertEqual(b.wallet[0],[0]*6);self.assertEqual(b.stats('source'),(5,5));self.assertNotIn('decline_1',m.variants({'csvid':7584}));self.assertEqual(follower(7584,'decline').objects['instant']['zone'],'graveyard')

 def test_real_griffin_token_flying_and_white_guardian_are_observed(self):
  b=follower(8570,'death');self.assertEqual(b.life,[20,18]);self.assertTrue(any(x[0]=='block' and x[1]=='other' and x[5]==0 for x in b.steps))
  b=follower(10771,'land_mana');self.assertTrue(any(x[0]=='assert_matching_permanents' and x[3]=='color' and x[5]==32 for x in b.steps))

class CalibratedFixtureGuards(unittest.TestCase):
 def test_helvault_real_twiddle_has_actual_untap_menu_after_paid_cast(self):
  for p in (0,1):
   b=follower(12206,'linked_return',p);s=b.steps;i=next(i for i,x in enumerate(s) if x[0]=='cast' and x[1]=='untap');menu=next(i for i in range(i+1,len(s)) if s[i][0]=='choose_dialog');self.assertEqual(s[menu][4:6],(p,1));self.assertLess(menu,next(i for i in range(i+1,len(s)) if s[i][0]=='resolve'))
 def test_optional_duplicate_search_can_retire_without_forced_choice(self):
  for p in (0,1):
   for mode in ('search','decline','wrong_name'):
    b=follower(3869,mode,p);s=b.steps;self.assertTrue(any(x[0]=='choose_optional_zone' for x in s));self.assertTrue(any(x[0]=='assert_forced_zone_choices' and x[5]==0 for x in s));self.assertEqual(sum(x[0]=='assert_shuffle_count' and x[5]==1 for x in s),1);self.assertEqual(s[-3][0],'assert_unused_choices')
   b=follower(5747,'token_death',p);self.assertTrue(any(x[0]=='choose_optional_zone' for x in b.steps));self.assertTrue(any(x[0]=='assert_shuffle_count' and x[5]==0 for x in b.steps));self.assertFalse(any(x[0]=='choose_zone_card' for x in b.steps))
 def test_real_death_legacy_is_selected_by_printed_identity_before_death(self):
  for c,mode,ps in ((7250,'one',(0,)),(7661,'death_return',(0,1)),(9108,'put_creature',(0,))):
   for p in ps:
    s=follower(c,mode,p).steps;choose=next(i for i,x in enumerate(s) if x[0]=='choose_trigger' and x[1]=='source');self.assertEqual(s[choose][4],p);self.assertLess(choose,next(i for i in range(choose+1,len(s)) if s[i][0]=='resolve'));self.assertFalse(any(x[0]=='choose_trigger_source' for x in s))
 def test_scythe_distinguishes_old_host_from_later_same_name_return(self):
  for p in (0,1):
   b=follower(6777,'marked',p);x=next(x for x in b.steps if x[0]=='bind_permanent_copy' and x[1]=='victim');self.assertEqual(x[7],1);self.assertEqual(b.objects['host']['name'],b.objects['victim']['name']);self.assertEqual(b.stats('victim'),(3,4));self.assertEqual(b.tapped['victim'],0)
 def test_merens_only_below_candidate_follows_real_paid_donor_exile(self):
  b=follower(15527,'below',1);s=b.steps;purify=next(i for i,x in enumerate(s) if x[0]=='cast' and x[1]=='purify');self.assertEqual(b.cost('purify'),[0,0,0,0,0,1]);self.assertEqual(b.objects['victim']['zone'],'exile');self.assertEqual(b.objects['purify']['zone'],'graveyard');self.assertEqual(b.objects['target']['zone'],'battlefield');self.assertEqual(b.wallet[1],[0]*6)
  choices=[x for x in s[purify+1:] if x[0] in ('choose_zone_card','choose_optional_zone')]
  self.assertEqual([(x[0],x[4],x[5]) for x in choices],[('choose_zone_card',1,b.rows['Dryad Arbor']['csvid'])])
 def test_graceful_ai_cast_uses_real_destroy_window_and_printed_fee(self):
  for mode in ('own','foreign','replay'):
   b=follower(9363,mode,1);s=b.steps;k=next(i for i,x in enumerate(s) if x[0]=='cast' and x[1]=='kill');r=next(i for i,x in enumerate(s) if x[0]=='choose_regeneration' and x[1]=='source');self.assertLess(k,r);self.assertFalse(any(x[0]=='cast' and x[1]=='source' for x in s));self.assertEqual(b.cost('source'),[1,0,0,0,0,1]);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['kill']['zone'],'graveyard');self.assertEqual(b.objects['host']['zone'],'battlefield');self.assertEqual(b.objects['host']['player'],b.owners['host']);self.assertEqual(b.wallet[1],[0]*6)

class FinalLegalChoiceGuards(unittest.TestCase):
 def test_iname_ai_decline_has_distinct_names_and_no_forced_optional_input(self):
  for mode in ('death_decline','replay_decline'):
   b=follower(7661,mode,1);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['spirit']['zone'],'graveyard');self.assertFalse(any(x[0]=='choose_trigger' for x in b.steps));self.assertEqual(sum(x[0]=='choose_zone_card' for x in b.steps),2 if mode=='replay_decline' else 1);self.assertEqual(sum(x[0]=='cast' and x[1]=='kill' for x in b.steps),2 if mode=='replay_decline' else 1)
 def test_bushido_receipts_follow_completed_blocker_declaration(self):
  for p in (0,1):
   s=follower(7584,'bushido',p).steps;b=next(i for i,x in enumerate(s) if x[0]=='block');edge=next(i for i,x in enumerate(s) if x[0]=='advance_combat');pt=next(i for i,x in enumerate(s) if i>b and x[0]=='assert_card' and x[1]=='source' and x[3]=='power');damage=next(i for i,x in enumerate(s) if x[0]=='combat_damage');self.assertLess(b,edge);self.assertLess(edge,pt);self.assertLess(pt,damage);self.assertEqual(s[pt][5],3);self.assertEqual(sum(x[0]=='advance_combat' for x in s),1)
