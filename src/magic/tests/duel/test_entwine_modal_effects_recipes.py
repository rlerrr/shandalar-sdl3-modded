"""Focused whole-record, cost timing, conditional input and phase guards."""
from copy import deepcopy
from functools import lru_cache
from pathlib import Path
import json,unittest
import entwine_modal_effects_recipes as m
from generate_cases import registry
@lru_cache(maxsize=1)
def inputs():
 live=Path(__import__('generate_cases').__file__).parent
 return {r['name']:r for r in registry() if r['kind']!='internal'},json.loads((live/'data/oracle.json').read_bytes())['cards']
def board(c,mode,p=0):
 rows,o=inputs();name=next(n for n,v in m.profiles()['sources'].items() if v['registry']['csvid']==c);b=m.Board(c,name,mode,p,rows,o);b.run();return b
class EntwinePilotGuards(unittest.TestCase):
 def test_exact_whole_record_and_explicit_typed_cost_fail_closed(self):
  for name,p in m.profiles()['sources'].items():
   o=p['oracle'];c=p['registry']['csvid'];shape=m.classify(o,c);d=dict(family=m.FAMILY,version=2,params=shape,oracle_text=o['oracle_text'],variants=m.variants(shape));m.spec(d,o)
   for k,v in (('mana_cost','{0}'),('oracle_text',o['oracle_text']+' changed'),('keywords',['Flying'])):
    x=deepcopy(o);x[k]=v
    with self.assertRaises(ValueError):m.classify(x,c)
   x=deepcopy(d);x['params']['entwine_cost']={'kind':'mana','vector':[0]*6}
   with self.assertRaises(ValueError):m.spec(x,o)
   x=deepcopy(d);x['variants']=['unreviewed_0']
   with self.assertRaises(ValueError):m.spec(x,o)
 def test_every_case_clears_seeded_pools_and_uses_real_source_cast(self):
  for c in m.MODES:
   for v in m.variants({'csvid':c}):
    mode,p=v.rsplit('_',1);b=board(c,mode,int(p));self.assertTrue(any(x[0]=='cast' and x[1]=='source' for x in b.steps));self.assertEqual({x[4] for x in b.steps[:15] if x[0]=='set_mana'},{0,1});self.assertFalse(any(x[0] in ('set_counter','set_subtype','dispatch_event','reset_death_history') for x in b.steps));self.assertEqual(len(b.setup),len({x[0] for x in b.setup}))
 def test_paid_additional_cost_is_observed_while_source_is_on_stack(self):
  for c,fee in ((m.EYES,[5,0,0,4,0,0]),(m.PROMISE,[6,3,0,0,0,0]),(m.GRAB,[5,0,0,0,2,0]),(m.PLUNGE,[1,2,0,0,0,0]),(m.STIR,[5,0,0,0,0,2])):
   b=board(c,'both');self.assertEqual(b.payment(True),fee);s=b.steps;cast=next(i for i,x in enumerate(s) if x[0]=='cast' and x[1]=='source');resolve=next(i for i,x in enumerate(s) if x[0]=='resolve');pending=s[cast:resolve];self.assertTrue(any(x[0]=='assert_stack' and x[5]==1 for x in pending));self.assertTrue(any(x[0]=='assert_zone_multiplicity' and x[6]==0 and x[7]==c and x[5]==1 for x in pending));self.assertTrue(any(x[0]=='require_card' and x[1]=='source' and x[3]=='in_hand' and x[5]==0 for x in pending));self.assertTrue(all(x==0 for x in b.wallet[b.owner]))
 def test_betrayal_human_cost_picks_precede_targets_and_counter_keeps_cost_paid(self):
  human=board(m.BETRAYAL,'both');self.assertEqual([x[1] for x in human.steps if x[0]=='choose_target'],['land0','land1','land2','victim']);self.assertEqual(human.extra,dict(kind='sacrifice',card_type='Land',count=3));self.assertTrue(all(human.objects['land'+str(i)]['zone']=='graveyard' for i in range(3)))
  for p in (0,1):
   b=board(m.BETRAYAL,'countered',p);s=b.steps;response=next(i for i,x in enumerate(s) if x[0]=='cast_response');self.assertTrue(any(x[0]=='assert_zone_multiplicity' and x[4]==p and x[6]==3 and x[7]==b.rows['Forest']['csvid'] and x[5]==3 for x in s[:response]));self.assertEqual(b.objects['corpse']['zone'],'graveyard');self.assertEqual(b.objects['victim']['zone'],'battlefield');self.assertFalse(any(x[0]=='choose_target' and x[1].startswith('land') for x in s) if p else False)
 def test_grab_deferred_resolution_choice_has_real_new_controller(self):
  b=board(m.GRAB,'both');s=b.steps;choice=next(i for i,x in enumerate(s) if x[0]=='choose_target_card');cast=next(i for i,x in enumerate(s) if x[0]=='cast');self.assertGreater(choice,cast);self.assertEqual(s[choice][4],0);self.assertEqual(s[choice][7],0);self.assertEqual(b.owners['victim'],1);self.assertEqual(b.objects['victim']['player'],1);self.assertEqual(b.objects['victim']['zone'],'graveyard');self.assertEqual(b.life,[20,19]);self.assertNotIn('damage_0',m.variants({'csvid':m.GRAB}));self.assertIn('damage_1',m.variants({'csvid':m.GRAB}))
 def test_plunge_human_choices_preserve_sacrifice_gain_before_life_payment(self):
  b=board(m.PLUNGE,'both');s=b.steps;cast=next(i for i,x in enumerate(s) if x[0]=='cast');choices=[x[0] for x in s[cast+1:] if x[0].startswith('choose')];self.assertEqual(choices,['choose_target','choose_number','choose_zone_card']);self.assertEqual(b.life[0],18);self.assertEqual(b.objects['victim']['zone'],'graveyard');self.assertEqual(sum(o['zone']=='exile' and o['player']==0 for o in b.objects.values()),4);self.assertEqual(sum(o['zone']=='hand' and o['player']==0 for o in b.objects.values()),1);self.assertNotIn('both_1',m.variants({'csvid':m.PLUNGE}));self.assertIn('countered_1',m.variants({'csvid':m.PLUNGE}))
 def test_creator_tokens_and_post_draw_hand_count_are_independent(self):
  b=board(m.EYES,'both');self.assertEqual(len(b.token_meta),6);self.assertEqual(sum(v['power']==5 for v in b.token_meta.values()),1);self.assertEqual(sum(v['power']==1 for v in b.token_meta.values()),5);self.assertTrue(all(v['color']==8 for v in b.token_meta.values()))
  b=board(m.PROMISE,'both');self.assertEqual(b.token_meta['token0'],dict(power=7,toughness=7,color=2));self.assertEqual(b.life[0],15);self.assertFalse(any(x[3]==b.rows['Demon']['csvid'] for x in b.setup));self.assertFalse(any(x[0]=='choose_number' for x in b.steps));self.assertFalse(any(x[3]=='subtype_Demon' for x in b.steps));self.assertFalse(board(m.PROMISE,'demon_zero').token_meta)
 def test_extra_combat_has_real_edge_and_no_fabricated_turn_or_main_phase(self):
  for p in (0,1):
   b=board(m.SAVAGE,'both',p);s=b.steps;edges=[i for i,x in enumerate(s) if x[0]=='end_combat_step'];self.assertEqual([s[i][5] for i in edges],[1,0]);between=s[edges[0]+1:edges[1]];self.assertFalse(any(x[0] in ('turn','begin_attackers','advance_turn') for x in between));self.assertEqual(sum(x[0]=='attack' for x in between),2);self.assertEqual(b.life[1-p],8);self.assertEqual(b.tapped['enemy'],1)
 def test_tooth_real_zone_choices_do_not_seed_returned_permanents(self):
  b=board(m.TOOTH,'both');s=b.steps;choices=[x[5] for x in s if x[0]=='choose_zone_card'];self.assertEqual(choices,[b.rows[n]['csvid'] for n in ('Sage of Lat-Nam','Wild Mongrel')]*2);self.assertTrue(all(z==2 for r,p,z,i,f in b.setup if r in ('first','second')));self.assertEqual([b.objects[r]['zone'] for r in ('first','second')],['battlefield','battlefield']);self.assertEqual(sum(x[0]=='bind_permanent_copy' for x in s),2);self.assertNotIn('both_1',m.variants({'csvid':m.TOOTH}));self.assertIn('countered_1',m.variants({'csvid':m.TOOTH}))
 def test_stir_triggered_life_gain_stacks_and_expiry_removes_it(self):
  b=board(m.STIR,'double_link');self.assertEqual(b.life,[26,17]);self.assertEqual([x[1] for x in b.steps if x[0]=='cast'],['source','link2']);self.assertEqual(board(m.STIR,'expiry').life,[20,17]);self.assertEqual(board(m.STIR,'own_scope').life,[18,20])
 def test_short_mana_cannot_be_supplied_by_untracked_ready_providers(self):
  for c in m.MODES:
   for p in (0,1):
    b=board(c,'short',p);self.assertTrue(all(flags==1 for r,who,z,i,flags in b.setup if z==1 and who==p));self.assertFalse(any(x[0]=='choose_dialog' for x in b.steps));self.assertEqual(sum(b.wallet[p]),sum(b.cost('source'))-1)
 def test_snapshot_replays_exact_same_real_paid_action_sequence(self):
  for c in m.MODES:
   for v in m.variants({'csvid':c}):
    if not v.startswith('replay_'):continue
    mode,p=v.rsplit('_',1);s=board(c,mode,int(p)).steps;cap=next(i for i,x in enumerate(s) if x[0]=='capture');record=next(i for i,x in enumerate(s) if x[0]=='record_state');restore=next(i for i,x in enumerate(s) if x[0]=='restore');self.assertEqual(s[cap+1:record],s[restore+1:-1]);self.assertEqual(s[-1][0],'assert_recorded_state')
 def test_pending_raw_zone_view_adds_only_the_spell_and_preserves_real_hand_state(self):
  for mode,expected in (('link',1),('double_link',2)):
   b=board(m.STIR,mode);s=b.steps;cast=next(i for i,x in enumerate(s) if x[0]=='cast' and x[1]=='source');resolve=next(i for i,x in enumerate(s[cast+1:],cast+1) if x[0]=='resolve');pending=s[cast:resolve];counts=[x[5] for x in pending if x[0]=='assert_zone_multiplicity' and x[4]==0 and x[6]==0 and x[7]==m.STIR];self.assertEqual(counts,[expected]);self.assertTrue(any(x[0]=='require_card' and x[1]=='source' and x[3]=='in_hand' and x[5]==0 for x in pending));self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual([x[5] for x in s if x[0]=='assert_zone_multiplicity' and x[4]==0 and x[6]==0 and x[7]==m.STIR][-1],0)

class EntwineFollowerGuards(unittest.TestCase):
 def test_journey_real_additional_plays_and_next_turn_limit(self):
  for p in (0,1):
   b=board(6692,'additional_expiry',p);self.assertEqual([x[5] for x in b.steps if x[0]=='play_land'],[1,1,1,0,1,0]);self.assertEqual(sum(o['zone']=='battlefield' and o['player']==p and o['name']=='Forest' for o in b.objects.values()),4);self.assertEqual(board(6692,'offturn_land',p).objects['land0']['zone'],'hand')
 def test_reap_partial_target_rule_uses_only_explicit_optional_decline(self):
  for p in (0,1):
   b=board(6942,'lost_land',p);s=b.steps;self.assertEqual(b.objects['land']['zone'],'hand');self.assertEqual(b.objects['found']['zone'],'library');self.assertEqual([x[5] for x in s if x[0]=='assert_shuffle_count'],[0]);self.assertEqual(sum(x[0]=='choose_optional_zone' for x in s),1);self.assertFalse(any(x[0]=='choose_zone_card' for x in s));self.assertEqual([x[5] for x in s if x[0]=='assert_stack' and x[5] in (1,2)],[1,2])
 def test_real_land_tutor_preserves_printed_tapped_entry(self):
  b=board(6942,'both');self.assertEqual(b.objects['found']['name'],'Izzet Guildgate');self.assertEqual(b.objects['found']['zone'],'battlefield');self.assertEqual(b.tapped['found'],1);self.assertTrue(any(x[0]=='bind_permanent_copy' and x[1]=='found' for x in b.steps));self.assertNotIn('both_1',m.variants({'csvid':6942}))
 def test_second_sight_human_reorders_both_actual_libraries_without_ai_order_lock(self):
  b=board(6952,'both');self.assertEqual([x[0] for x in b.steps if x[0].startswith('choose')],['choose_dialog','choose_zone_card','choose_zone','choose_zone_card','choose_zone']);self.assertEqual(b.objects[b.library[0][0]]['name'],'Plains');self.assertEqual(b.objects[b.library[1][0]]['name'],'Plains');a=board(6952,'both',1);self.assertFalse(any(x[0]=='choose_zone_card' for x in a.steps));self.assertEqual({a.objects[r]['name'] for q in (0,1) for r in a.library[q]},{'Forest'});self.assertEqual([x[5] for x in board(6952,'one_card',1).steps if x[0]=='choose_zone'],[-1,-1]);self.assertFalse(any(x[0] in ('choose_zone_card','choose_zone') for x in board(6952,'empty').steps))
 def test_shriveling_real_damage_carrier_and_live_toughness_accounting(self):
  b=board(6955,'both');self.assertEqual(b.life,[20,11]);self.assertEqual(b.objects['victim']['zone'],'graveyard');self.assertEqual([x[1] for x in b.steps if x[0]=='cast'],['source','hit','carrier']);self.assertEqual(board(6955,'drain_grown').life,[20,8]);self.assertEqual(board(6955,'own_drain').life,[18,18]);expired=board(6955,'expiry');self.assertEqual(expired.objects['victim']['zone'],'battlefield');self.assertEqual(expired.damage['victim'],2);self.assertEqual(expired.life,[20,18]);shield=board(6955,'indestructible');self.assertEqual(shield.objects['shield']['zone'],'battlefield');self.assertEqual(shield.damage['shield'],2)
 def test_solar_tide_two_real_land_costs_and_live_power_boundary(self):
  for p in (0,1):
   b=board(6786,'countered',p);self.assertEqual(b.extra,dict(kind='sacrifice',card_type='Land',count=2));self.assertTrue(all(b.objects['land'+str(i)]['zone']=='graveyard' for i in range(2)));self.assertEqual(b.objects['shield']['zone'],'battlefield');self.assertTrue(all(b.objects['small'+str(q)]['zone']=='battlefield' for q in (0,1)))
  b=board(6786,'power_changed');self.assertEqual(b.stats('small0'),(5,5));self.assertEqual(b.objects['small0']['zone'],'battlefield');self.assertEqual(b.objects['small1']['zone'],'graveyard');self.assertEqual(b.objects['large1']['zone'],'battlefield');self.assertEqual(b.oracle[b.objects['large1']['name']]['power'],'3')
 def test_temporal_shuffle_excludes_pending_spell_then_draws_seven_each(self):
  for p in (0,1):
   b=board(6810,'both',p);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual([x[5] for x in b.steps if x[0]=='assert_shuffle_count'],[1,1]);self.assertEqual([sum(o['zone']=='hand' and o['player']==q for o in b.objects.values()) for q in (0,1)],[7,7]);self.assertEqual([sum(o['zone']=='graveyard' and o['player']==q for o in b.objects.values()) for q in (0,1)],[int(p==0),int(p==1)]);self.assertEqual([len(b.library[p]),len(b.library[1-p])],[12,14])
