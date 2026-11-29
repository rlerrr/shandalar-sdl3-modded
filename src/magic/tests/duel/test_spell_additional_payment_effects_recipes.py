"""Self-contained discovery guards for exact additional-payment contracts."""
from pathlib import Path
from copy import deepcopy
import sys,unittest
HERE=Path(__file__).resolve().parent
ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file())
sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import spell_additional_payment_effects_recipes as m
class AdditionalPaymentContracts(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  pin=m.profiles();cls.oracle={n:v['oracle'] for n,v in (pin['sources']|pin['witnesses']).items()};cls.rows={n:v['registry'] for n,v in (pin['sources']|pin['witnesses']).items()};cls.rows.update({n:v['registry'] for n,v in pin['runtime_tokens'].items()});cls.names={r['csvid']:n for n,r in cls.rows.items()}
 def board(self,cid,mode=None,p=0):return m.trial(cid,self.names[cid],(mode or m.MODES[cid][0])+'_'+str(p),self.rows,self.oracle)
 def test_whole_record_strict_versions_and_mutations(self):
  for n,pin in m.profiles()['sources'].items():
   cid=pin['registry']['csvid'];s=m.classify(pin['oracle'],cid);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=pin['oracle']['oracle_text'],variants=m.variants(s));m.spec(d,pin['oracle'])
   for version in (True,2.0,'2'):
    with self.assertRaises(ValueError):m.spec(dict(d,version=version),pin['oracle'])
   for field in ('oracle_text','mana_cost','keywords','type_line'):
    bad=deepcopy(pin['oracle']);bad[field]=['Unprinted keyword'] if field=='keywords' else 'changed'
    with self.assertRaises(ValueError):m.classify(bad,cid)
 def test_source_witness_runtime_and_variant_bindings(self):
  m.validate_witnesses(self.oracle,self.rows);bad=deepcopy(self.rows);bad['Elemental']['csvid']+=1
  with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,bad)
  for cid in m.SOURCES:
   for vs in ([],m.variants(dict(csvid=cid))[:-1]):
    with self.assertRaises(ValueError):m.require_variants(dict(csvid=cid),vs)
 def test_both_axe_payments_and_actual_discard_contract(self):
  for p in (0,1):
   b=self.board(m.AXE,'discard',p);self.assertEqual(b.objects['payment']['zone'],'graveyard');self.assertEqual(b.damage['victim'],5);self.assertEqual(b.fee(),[0,0,0,0,1,0]);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[0] if p==1 else []);self.assertTrue(any(s[0]=='discard_policy' and s[5]==1 for s in b.steps))
   b=self.board(m.AXE,'mana',p);self.assertNotIn('payment',b.objects);self.assertEqual(b.fee(),[5,0,0,0,1,0]);self.assertEqual(b.damage['victim'],5)
  b=self.board(m.AXE,'mana_with_card');self.assertEqual(b.objects['payment']['zone'],'hand');self.assertTrue(any(s[0]=='choose_dialog' and s[5]==1 for s in b.steps));self.assertNotIn('mana_with_card_1',m.variants(dict(csvid=m.AXE)))
 def test_land_discard_draw_and_paid_archive_are_real(self):
  for p in (0,1):
   b=self.board(m.INSIGHT,'nonbasic',p);self.assertEqual(b.objects['payment']['name'],'Volcanic Island');self.assertEqual(b.objects['payment']['zone'],'graveyard');self.assertEqual(len(b.library[p]),6)
   b=self.board(m.INSIGHT,'archive',p);self.assertTrue(any(s[0]=='cast' and s[1]=='archive' for s in b.steps));self.assertEqual(b.objects['archive']['zone'],'battlefield');self.assertEqual(len(b.library[p]),4)
 def test_exiled_power_is_paid_before_pending_and_not_recovered(self):
  for p in (0,1):
   b=self.board(m.LUNGE,'power4',p);self.assertEqual(b.objects['cost']['zone'],'exile');self.assertEqual(b.damage['victim'],4);self.assertEqual(b.objects['wrong_grave']['zone'],'graveyard')
   b=self.board(m.LUNGE,'countered',p);self.assertEqual(b.objects['cost']['zone'],'exile');self.assertNotIn('victim',b.damage);self.assertTrue(any(s[0]=='resolve_response' for s in b.steps))
   b=self.board(m.LUNGE,'fizzle',p);self.assertEqual(b.objects['victim']['zone'],'hand');self.assertEqual(b.objects['cost']['zone'],'exile');self.assertNotIn('victim',b.damage)
 def test_variable_land_sacrifices_and_token_characteristics(self):
  for p in (0,1):
   b=self.board(m.SUMMONS,'one',p);self.assertEqual(b.objects['land0']['zone'],'graveyard');self.assertEqual(len(b.dynamic),2);self.assertTrue(all(v==(1,1,16) for v in b.dynamic.values()));self.assertEqual(b.objects['foe_land']['zone'],'battlefield');self.assertEqual(sum(s[0]=='choose_target' for s in b.steps),2 if p==0 else 0)
  b=self.board(m.SUMMONS,'two');self.assertEqual(b.dynamic['token_0'],(2,2,16));self.assertNotIn('two_1',m.variants(dict(csvid=m.SUMMONS)))
 def test_zero_land_legality_boundary_never_announces_uncreated_parent(self):
  for p in (0,1):
   b=self.board(m.SUMMONS,'no_land',p);self.assertTrue(any(s[0]=='cast' and s[5]==1 for s in b.steps));self.assertTrue(any(s[0]=='assert_stack' and s[5]==1 for s in b.steps));self.assertFalse(any(s[0] in ('announce_spell','resolve','bind_permanent_copy') for s in b.steps));self.assertEqual(b.objects['source']['zone'],'pending');self.assertEqual(len(b.dynamic),0)
 def test_life_cost_distinct_from_resolution_and_damage(self):
  for p in (0,1):
   b=self.board(m.BOND,'countered',p);self.assertEqual(b.life[p],18);self.assertEqual(b.life[1-p],20)
   b=self.board(m.BOND,'armor',p);self.assertEqual(b.life,[18,18]);self.assertEqual(b.objects['armor']['zone'],'battlefield')
   b=self.board(m.BOND,'x0',p);self.assertEqual(b.life,[20,20]);self.assertEqual(b.fee(),[0,1,0,0,0,0]);self.assertTrue(any(s[0]=='choose_x' and s[5]==0 for s in b.steps))
 def test_tap_non_symbol_cost_fresh_tapped_and_real_done(self):
  for p in (0,1):
   b=self.board(m.STAKE,'fresh',p);self.assertTrue(any(s[0]=='cast' and s[1]=='payer0' for s in b.steps));self.assertTrue(any(s[0]=='assert_card' and s[1]=='payer0' and s[3]=='sick' and s[5]==1 for s in b.steps));self.assertTrue(b.tapped['payer0']);self.assertEqual(b.life[1-p],17)
   b=self.board(m.STAKE,'zero',p);self.assertTrue(any(s[0]=='choose_done_target' for s in b.steps));self.assertEqual(b.life[1-p],20);self.assertTrue(all(not b.tapped[r] for r in b.pay_refs))
   b=self.board(m.STAKE,'tapped',p);self.assertTrue(any(s[0]=='activate' and s[1]=='icy' for s in b.steps));self.assertEqual(b.life[1-p],20)
 def test_real_counter_cost_shroud_lethal_and_hybrid_mana(self):
  for p in (0,1):
   b=self.board(m.RITUAL,'shroud',p);self.assertIn('Shroud',self.oracle[b.objects['payer']['name']]['keywords']);self.assertEqual(b.minus['payer'],1);self.assertTrue(any(s[0]=='assert_counter' and s[3]=='minus1' for s in b.steps))
   b=self.board(m.RITUAL,'lethal',p);self.assertEqual(b.objects['payer']['zone'],'graveyard');self.assertEqual(len(b.library[p]),6)
   b=self.board(m.RITUAL,'countered',p);self.assertEqual(b.minus['payer'],1);self.assertEqual(len(b.library[p]),8)
   self.assertEqual(self.board(m.RITUAL,'black',p).fee(),[1,1,0,0,0,0]);self.assertEqual(self.board(m.RITUAL,'blue',p).fee(),[1,0,1,0,0,0])
 def test_reveal_is_retained_and_only_opposing_creatures_damaged(self):
  for p in (0,1):
   b=self.board(m.RADIUS,'reveal',p);self.assertEqual(b.objects['reveal']['zone'],'hand');self.assertEqual(b.damage['wall'],2);self.assertEqual(b.objects['small']['zone'],'graveyard');self.assertNotIn('own',b.damage);self.assertEqual(b.loyalty['walker'],3);self.assertEqual(b.life,[20,20])
   b=self.board(m.RADIUS,'zero_mv',p);self.assertEqual(b.objects['reveal']['name'],'Dryad Arbor');self.assertEqual(b.damage['small'],0);self.assertEqual(b.objects['small']['zone'],'battlefield')
   b=self.board(m.RADIUS,'indestructible',p);self.assertEqual(b.objects['indestructible']['zone'],'battlefield');self.assertEqual(b.damage['indestructible'],2)
 def test_no_source_injection_and_actual_snapshot_replay(self):
  for cid in m.SOURCES:
   b=self.board(cid);self.assertEqual(b.steps[0][0],'capture');self.assertEqual(b.steps[-1][0],'assert_recorded_state');self.assertFalse({s[0] for s in b.steps}&{'add_counter','set_life','set_tapped','reset_death_history'});self.assertTrue(all(s[5]==0 for s in b.steps if s[0]=='assert_unused_choices'))
 def test_pending_raw_zone_zero_contains_source_but_logical_hand_is_zero(self):
  for cid in m.SOURCES:
   for p in (0,1):
    b=self.board(cid,p=p)
    for i,step in enumerate(b.steps):
     if step[0]=='cast' and step[1]=='source' and step[5]==1:
      end=next(j for j in range(i+1,len(b.steps)) if b.steps[j][0]=='announce_spell')
      paid=b.steps[i+1:end]
      self.assertTrue(any(s[0]=='assert_card' and s[1]=='source' and s[3]=='in_hand' and s[5]==0 for s in paid))
      raw=[s for s in paid if s[0]=='assert_zone_multiplicity' and s[4]==p and s[6]==0 and s[7]==cid]
      self.assertEqual([s[5] for s in raw],[1])
 def test_captured_reveal_ack_and_ai_discard_menu_are_in_native_order(self):
  for mode in ('discard','nonland_discard','countered','fizzle'):
   b=self.board(m.AXE,mode,1);menu=next(i for i,s in enumerate(b.steps) if s[0]=='choose_dialog');target=next(i for i,s in enumerate(b.steps) if s[0]=='choose_target' and s[1]=='victim');cast=next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='source');self.assertLess(menu,target);self.assertLess(target,cast);self.assertEqual(b.steps[menu][4:6],(1,0))
  b=self.board(m.RADIUS,'high_mv',0);select=next(i for i,s in enumerate(b.steps) if s[0]=='choose_zone_card');ack=next(i for i,s in enumerate(b.steps) if s[0]=='choose_dialog');cast=next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='source');self.assertLess(select,ack);self.assertLess(ack,cast);self.assertEqual(b.steps[ack][4:6],(0,0));self.assertFalse(any(s[0]=='choose_dialog' for s in self.board(m.RADIUS,'high_mv',1).steps))
 def test_follower_costs_precede_effect_and_mixed_hand_selection(self):
  for p in (0,1):
   b=self.board(m.HOPE,'one',p);self.assertEqual(b.objects['payment0']['zone'],'graveyard');self.assertEqual(b.objects['opponent_hand0']['zone'],'graveyard');self.assertEqual(b.objects['opponent_hand1']['name'],'Island');self.assertEqual(b.objects['opponent_hand1']['zone'],'hand');self.assertEqual(b.fee(),[2,1,0,0,0,0]);self.assertFalse(any(s[0]=='choose_x' for s in b.steps))
   b=self.board(m.HOPE,'countered',p);self.assertEqual(b.objects['payment0']['zone'],'graveyard');self.assertTrue(all(b.objects[r]['zone']=='hand' for r in b.foe_cards))
 def test_spirit_and_goblin_cost_filters_actual_effects(self):
  for p in (0,1):
   b=self.board(m.GREED,'one',p);self.assertEqual(b.objects['spirit0']['zone'],'graveyard');self.assertEqual(b.life[p],24);self.assertEqual(b.life[1-p],16);self.assertEqual(b.objects['wrong']['zone'],'battlefield');self.assertEqual(b.objects['foreign']['zone'],'battlefield')
   b=self.board(m.GREED,'wrong_subtype',p);self.assertEqual(b.life[p],22);self.assertEqual(b.life[1-p],18)
   b=self.board(m.FODDER,'own_target',p);self.assertEqual(b.objects['payer']['zone'],'graveyard');self.assertEqual(b.pump['victim'],(-5,-5));self.assertEqual(b.life[p],15);self.assertEqual(b.minus,{})
 def test_real_exile_count_and_skeletal_draw_loss(self):
  for p in (0,1):
   b=self.board(m.PYRE,'two',p);self.assertEqual(len(b.cost_refs),2);self.assertEqual(b.damage['victim'],2);self.assertTrue(all(b.objects[r]['zone']=='exile' for r in b.cost_refs))
   b=self.board(m.MISERY,'foreign_only',p);self.assertEqual(b.life,[20,20]);self.assertTrue(all(b.objects['foreign_grave'+str(i)]['zone']=='graveyard' for i in range(2)))
   b=self.board(m.SCRYING,'two',p);self.assertEqual(b.life[p],18);self.assertEqual(len(b.library[p]),6);self.assertEqual(b.fee(),[2,1,0,0,0,0]);self.assertFalse(any(s[0]=='choose_x' for s in b.steps))
 def test_thrull_counter_has_actual_hexmage_removal_and_owner(self):
  for p in (0,1):
   b=self.board(m.SOUL,'foreign_owner',p);self.assertEqual(b.objects['payer']['zone'],'exile');self.assertEqual(b.objects['payer']['player'],1-p);self.assertEqual(b.pump['returned'],(2,2))
   b=self.board(m.SOUL,'hexmage',p);self.assertTrue(any(s[0]=='cast' and s[1]=='hexmage' for s in b.steps));self.assertTrue(any(s[0]=='activate' and s[1]=='hexmage' for s in b.steps));self.assertEqual(b.objects['hexmage']['zone'],'graveyard');self.assertNotIn('returned',b.pump);self.assertFalse(b.p2)
 def test_temporary_effects_and_paid_trample_are_real(self):
  for p in (0,1):
   b=self.board(m.SURGE,'expiry',p);self.assertEqual(b.pump,{});self.assertTrue(any(s[0]=='advance_turn' for s in b.steps));self.assertEqual(b.objects['payment']['zone'],'graveyard')
   b=self.board(m.TOXIC,'indestructible',p);self.assertEqual(b.life[p],18);self.assertEqual(b.objects['indestructible']['zone'],'graveyard');self.assertEqual(b.objects['own']['zone'],'graveyard')
  b=self.board(m.SURGE,'trample');self.assertEqual(b.life[1],18);self.assertEqual(b.objects['blocker']['zone'],'graveyard');self.assertEqual(b.damage['victim'],1);self.assertTrue(any(s[0]=='combat_damage' for s in b.steps));self.assertNotIn('trample_1',m.variants(dict(csvid=m.SURGE)))
 def test_dragon_reveal_is_optional_real_and_cast_condition_persists(self):
  for p in (0,1):
   b=self.board(m.ROAR,'decline',p);self.assertEqual(b.life[1-p],20);self.assertEqual(b.damage['victim'],3);self.assertTrue(any(s[0]=='choose_zone' and s[5]==-1 for s in b.steps));self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps))
   b=self.board(m.ROAR,'removed_dragon',p);self.assertEqual(b.objects['dragon']['zone'],'hand');self.assertEqual(b.life[1-p],17);self.assertTrue(any(s[0]=='cast_response' and s[1]=='bounce' for s in b.steps))
   b=self.board(m.PREROGATIVE,'reveal',p);self.assertEqual(len(b.library[p]),4);self.assertTrue(any(s[0]=='cast_response' and s[1]=='counter' for s in b.steps));self.assertEqual(b.objects['counter']['zone'],'graveyard')
   b=self.board(m.PREROGATIVE,'none',p);self.assertEqual(len(b.library[p]),8)
 def test_current_power_recheck_and_real_tapped_foreign_land_return(self):
  for p in (0,1):
   b=self.board(m.PRESENCE,'power_changed',p);self.assertEqual(b.objects['victim']['zone'],'battlefield');self.assertEqual(b.pump['victim'],(3,3));self.assertEqual(b.objects['reveal']['zone'],'hand');self.assertTrue(any(s[0]=='cast_response' and s[1]=='growth' for s in b.steps))
   b=self.board(m.FLAMES,'foreign_owner',p);self.assertEqual(b.objects['land']['zone'],'hand');self.assertEqual(b.objects['land']['player'],1-p);self.assertEqual(b.damage['victim'],5)
   b=self.board(m.FLAMES,'tapped',p);self.assertTrue(any(s[0]=='activate' and s[1]=='icy' for s in b.steps));self.assertEqual(b.objects['land']['zone'],'hand')

 def test_source_backed_negative_picker_order_and_automatic_single_blocker(self):
  for p in (0,1):
   b=self.board(m.SURGE,'wrong_color',p);self.assertEqual(self.oracle[b.objects['payment']['name']]['colors'],['U']);self.assertEqual({o['name'] for r,o in b.objects.items() if o['player']==p and o['zone']=='hand'},{'Surge of Strength','Counterspell'});self.assertEqual(b.objects['payment']['zone'],'hand');self.assertEqual(b.pools[p],[0,0,0,1,1,0]);ops=[x[0] for x in b.steps];start=ops.index('observe_search_filters');self.assertEqual(ops[start:start+5],['observe_search_filters','choose_target','choose_zone','cast','assert_stack']);self.assertEqual(b.steps[start+1][1],'victim');self.assertEqual(b.steps[start+2][5],-1);self.assertTrue(any(x[0]=='assert_offered_legal_card' and x[7]==self.rows['Counterspell']['csvid'] and x[5]==0 for x in b.steps));self.assertTrue(any(x[0]=='assert_offered_selection_required' and x[5]==0 for x in b.steps))
   b=self.board(m.PYRE,'no_target',p);self.assertFalse(any(x[0]=='can_cast' for x in b.steps));self.assertTrue(any(x[0]=='cast' and x[1]=='source' and x[5]==0 for x in b.steps));self.assertTrue(any(x[0]=='choose_cancel_target' for x in b.steps));self.assertEqual(b.objects['source']['zone'],'hand');self.assertTrue(all(b.objects[r]['zone']=='graveyard' for r in b.cost_refs));self.assertEqual(b.pools[p],[1,0,0,0,1,0])
  b=self.board(m.SURGE,'trample');a=next(i for i,x in enumerate(b.steps) if x[0]=='advance_combat');z=next(i for i,x in enumerate(b.steps) if x[0]=='combat_damage');self.assertFalse(any(x[0]=='choose_target' for x in b.steps[a+1:z]));self.assertEqual(b.life[1],18);self.assertEqual(b.objects['blocker']['zone'],'graveyard');self.assertEqual(b.damage['victim'],1)
 def test_actual_hand_zone_mask_is_explicitly_enabled_not_unknown(self):
  for p in (0,1):
   b=self.board(m.SURGE,'wrong_color',p);observe=[(i,s) for i,s in enumerate(b.steps) if s[0]=='observe_search_filters'];self.assertEqual(len(observe),1);i,step=observe[0];self.assertEqual(step[5],1);cast=next(j for j,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='source');query=next(j for j,s in enumerate(b.steps) if s[0]=='assert_offered_legal_card');self.assertLess(i,cast);self.assertLess(cast,query);self.assertEqual(b.steps[query][5],0);self.assertEqual(b.steps[query][7],self.rows['Counterspell']['csvid'])
if __name__=='__main__':unittest.main()

