"""Ordinary-discovery guards use only installed profile and own card homes."""
from copy import deepcopy
from pathlib import Path
import json,sys,tempfile,unittest
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import miracle_first_draw_spell_payments_recipes as m
class MiracleControls(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  p=m.profiles();cls.o={n:v['oracle'] for n,v in (p['sources']|p['witnesses']).items()};cls.rows={n:v['registry'] for n,v in (p['sources']|p['witnesses']).items()};cls.names={v['csvid']:n for n,v in cls.rows.items()}
 def board(self,c):return m.trial(c,self.names[c],'paid_0',self.rows,self.o)
 def wallet(self,b,ref):
  pools=[list(m.ZERO),list(m.ZERO)]
  for s in b.steps:
   if s[0]=='set_mana':pools[s[4]][s[8]]=s[5]
   elif s[0]=='cast' and s[1]==ref:return list(pools[b.objects[ref]['player']])
  self.fail(ref+' not actually cast')
 def test_full_record_and_strict_recipe_shape(self):
  m.validate_witnesses(self.o,self.rows)
  for c in m.SOURCES:
   n=self.names[c];r=self.o[n];d=dict(family=m.FAMILY,version=2,params=m.classify(r,c),oracle_text=r['oracle_text'],variants=m.variants(m.classify(r,c)));m.spec(d,r)
   for k in ('oracle_text','mana_cost','type_line','keywords'):
    bad=deepcopy(r);bad[k]='drift' if isinstance(bad[k],str) else ['drift']
    with self.assertRaises(ValueError):m.classify(bad,c)
   for v in (True,2.0,'2'):
    with self.assertRaises(ValueError):m.spec(dict(d,version=v),r)
   with self.assertRaises(ValueError):m.spec(dict(d,variants=['invented_0']),r)
 def test_own_homes_from_full_tree_excludes_decoy_cards(self):
  homes=m.own_homes();self.assertEqual(set(homes),set(m.SOURCES))
  with tempfile.TemporaryDirectory(prefix='miracle-own-homes-') as td:
   root=Path(td)
   for c,row in homes.items():
    folder=root/f'{c//100:03d}';folder.mkdir(exist_ok=True);(folder/f'{c:05d}-own.json').write_text(json.dumps(row))
   folder=root/'999';folder.mkdir();(folder/'99999-decoy.json').write_text('{"csvid":99999,"recipes":[{"family":"unrelated"}]}');self.assertEqual(m.own_homes(root),homes)
 def test_exact_five_substantive_controls(self):
  self.assertEqual(len(m.SOURCES),5);self.assertGreater(sum(len(v) for v in m.VARIANTS.values()),5)
  for c in m.SOURCES:self.assertIn('Miracle',self.o[self.names[c]]['keywords'])
 def test_normal_X1_prices_are_independent_printed_costs(self):
  expected={m.BONFIRE:[2,0,0,0,1,0],m.REVENGE:[4,0,0,2,0,0],m.MASTERY:[5,0,2,0,0,0],m.TERMINUS:[4,0,0,0,0,2],m.ENTREAT:[2,3,0,0,0,0]}
  for c,pool in expected.items():self.assertEqual(self.wallet(self.board(c),'source'),pool)
 def test_real_draw_spell_leaves_exact_Miracle_fee(self):
  fees={m.BONFIRE:[1,0,0,0,1,0],m.REVENGE:[0,0,0,1,0,0],m.MASTERY:[1,0,1,0,0,0],m.TERMINUS:[0,0,0,0,0,1],m.ENTREAT:[1,2,0,0,0,0]}
  for c,fee in fees.items():
   b=self.board(c);budget=list(fee);budget[2]+=1;self.assertEqual(self.wallet(b,'draw_spell'),budget);self.assertEqual(b.objects['draw_spell']['name'],'Reach Through Mists');self.assertEqual(b.pools,[list(m.ZERO),list(m.ZERO)])
 def test_actual_Miracle_offer_and_targets_follow_real_pending_draw_spell(self):
  for c in m.SOURCES:
   b=self.board(c);i=next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='draw_spell');j=next(i for i in range(i,len(b.steps)) if b.steps[i][0]=='choose_dialog');k=next(i for i in range(j,len(b.steps)) if b.steps[i][0]=='resolve');self.assertLess(i,j);self.assertLess(j,k);self.assertEqual(b.steps[j][5],0);self.assertFalse(any(s[0]=='cast' and s[1]=='miracle' for s in b.steps))
 def test_first_draw_history_is_actual_and_never_seeded(self):
  for c in m.SOURCES:
   b=self.board(c);i=next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='draw_spell');self.assertFalse(any(s[0] in ('draw_step','activate_hand','cast_graveyard') for s in b.steps[:i]));self.assertGreaterEqual(sum(s[0]=='advance_scheduled_turn' for s in b.steps[:i]),2);self.assertEqual(b.library[0][0],'forest_0_0')
 def test_X_input_contract_differs_normal_and_count_driven_Miracle(self):
  bonfire=self.board(m.BONFIRE);self.assertEqual([s[5] for s in bonfire.steps if s[0]=='choose_x'],[2,1]);entreat=self.board(m.ENTREAT);self.assertEqual([s[5] for s in entreat.steps if s[0]=='choose_x'],[1]);self.assertEqual([s[5] for s in entreat.steps if s[0]=='choose_zone_card'],[self.rows['Grizzly Bears']['csvid'],self.rows['Hill Giant']['csvid']])
 def test_Bonfire_player_and_corresponding_creature_damage(self):
  b=self.board(m.BONFIRE);self.assertEqual(b.life,[20,18]);self.assertEqual(b.damage['foe'],2);self.assertNotIn('own',b.damage);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_player'],[1,1]);self.assertEqual([b.objects[r]['zone'] for r in ('source','miracle')],['graveyard','graveyard'])
 def test_Revenge_uses_real_compulsory_block_trigger_not_manual_block(self):
  b=self.board(m.REVENGE);self.assertEqual(sum(s[0]=='begin_blockers' for s in b.steps),2);self.assertFalse(any(s[0]=='block' for s in b.steps));self.assertEqual([(s[1],s[4]) for s in b.steps if s[0]=='choose_target' and s[4]==-1],[('blocker',-1),('blocker2',-1)]);self.assertEqual([s[5] for s in b.steps if s[0]=='assert_card' and s[3]=='blocking_count'],[1,1])
 def test_Revenge_trample_damage_and_cleanup_are_printed(self):
  b=self.board(m.REVENGE);self.assertEqual(b.life,[20,8]);self.assertEqual([b.objects[r]['zone'] for r in ('blocker','blocker2')],['graveyard','graveyard']);self.assertEqual(b.bump,{});self.assertEqual(b.damage,{});power=[s[5] for s in b.steps if s[0]=='assert_card' and s[1]=='own' and s[3]=='power'];self.assertIn(8,power);self.assertEqual(power[-1],2)
 def test_Mastery_real_extra_turns_and_both_sources_exile(self):
  b=self.board(m.MASTERY);self.assertEqual([s[5] for s in b.steps if s[0]=='advance_scheduled_turn'],[1,0,0,1,0,0,1]);self.assertEqual([b.objects[r]['zone'] for r in ('source','miracle')],['exile','exile']);self.assertEqual(b.current,1)
 def test_Terminus_preserves_owner_bottom_order_and_noncreature(self):
  b=self.board(m.TERMINUS);self.assertEqual([b.objects[r]['name'] for r in b.library[0]],['Forest','Forest','Grizzly Bears','Hill Giant']);self.assertEqual([b.objects[r]['name'] for r in b.library[1]],['Forest','Forest','Grizzly Bears']);self.assertEqual(b.objects['artifact']['zone'],'battlefield');self.assertEqual(b.objects['foe']['player'],1);self.assertEqual([b.objects[r]['zone'] for r in ('source','miracle')],['graveyard','graveyard'])
 def test_Entreat_reanimates_distinct_actual_graveyard_targets(self):
  b=self.board(m.ENTREAT);self.assertEqual([b.objects[r]['zone'] for r in ('first','second')],['battlefield','battlefield']);self.assertEqual([s[1] for s in b.steps if s[0]=='bind_permanent_copy'],['first','second']);self.assertEqual(b.shuffles,[0,0]);self.assertEqual(b.life,[20,20])
 def test_pending_raw_hand_multiplicity_is_separate_from_logical_hand(self):
  for c in m.SOURCES:
   b=self.board(c);self.assertTrue(any(s[0]=='require_card' and s[1]=='source' and s[3]=='in_hand' and s[5]==0 for s in b.steps));self.assertTrue(any(s[0]=='assert_zone_multiplicity' and s[6]==0 and s[7]==c and s[5]==1 for s in b.steps))
 def test_no_unexposed_Miracle_ref_or_flags_are_asserted(self):
  forbidden={'set_life','set_tapped','set_card_available','add_counter','bind_internal_effect','reset_death_history','can_cast','cast_response'}
  for c in m.SOURCES:
   b=self.board(c);self.assertFalse({s[0] for s in b.steps}&forbidden);self.assertFalse(any(s[0] in ('require_card','assert_card','can_cast','cast') and s[1]=='miracle' for s in b.steps));self.assertTrue(all(s[5]==0 for s in b.steps if s[0]=='assert_unused_choices'))
 def test_full_witness_handler_drift_rejected(self):
  rows=deepcopy(self.rows);rows['Reach Through Mists']['handler']='card_dummy'
  with self.assertRaises(ValueError):m.validate_witnesses(self.o,rows)
 def test_precise_nonclaim_holds_are_retained(self):
  self.assertTrue(any('wildcard' in s and 'authority' in s for s in m.GAPS));self.assertTrue(any('unexposed' in s for s in m.GAPS));self.assertTrue(any('larger-X' in s for s in m.GAPS));self.assertTrue(any('no draw_step' in s for s in m.GAPS))
 def test_Bonfire_normal_raw_XX_budget_is_scaled_but_Oracle_X_stays_one(self):
  b=self.board(m.BONFIRE);choices=[s for s in b.steps if s[0]=='choose_x'];self.assertEqual([s[5] for s in choices],[2,1]);self.assertEqual(self.wallet(b,'source'),[2,0,0,0,1,0]);self.assertEqual(self.wallet(b,'draw_spell'),[1,0,1,0,1,0]);self.assertEqual(b.life,[20,18]);self.assertEqual(b.damage['foe'],2);self.assertEqual(b.pools,[list(m.ZERO),list(m.ZERO)])
 def test_all_full_variants_build_and_pin_complete_Oracle(self):
  homes=m.own_homes()
  for c in m.SOURCES:
   n=self.names[c];d=homes[c]['recipes'][0];m.spec(d,self.o[n]);self.assertIn('normal_1',d['variants']);self.assertIn('miracle_1',d['variants']);self.assertIn('second_draw_0',d['variants'])
   for v in d['variants']:
    b=m.trial(c,n,v,self.rows,self.o);self.assertTrue(b.steps);self.assertFalse({s[0] for s in b.steps}&{'set_life','set_tapped','add_counter','reset_death_history','bind_internal_effect','can_cast'})
 def test_X0_X2_keep_native_input_scale_and_actual_printed_budgets(self):
  for mode,x,raw in [('normal_x0_0',0,0),('normal_x2_0',2,4),('miracle_x0_0',0,0),('miracle_x2_0',2,2)]:
   b=m.trial(m.BONFIRE,self.names[m.BONFIRE],mode,self.rows,self.o);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_x'],[raw]);self.assertEqual(b.life[1],20-x);self.assertEqual(b.damage['foe'],x)
  for mode in ('normal_x2_0','miracle_x2_0'):
   b=m.trial(m.ENTREAT,self.names[m.ENTREAT],mode,self.rows,self.o);self.assertEqual(len([s for s in b.steps if s[0]=='choose_zone_card']),2);self.assertEqual([b.objects[r]['zone'] for r in ('first','second')],['battlefield','battlefield'])
 def test_second_draw_has_no_offer_but_next_turn_reset_has_real_offer(self):
  for c in m.SOURCES:
   second=m.trial(c,self.names[c],'second_draw_0',self.rows,self.o);reset=m.trial(c,self.names[c],'next_turn_reset_0',self.rows,self.o);self.assertFalse(any(s[0]=='choose_dialog' for s in second.steps));self.assertEqual(second.objects['miracle']['zone'],'hand');self.assertTrue(any(s[0]=='choose_dialog' and s[5]==0 for s in reset.steps));self.assertEqual(reset.objects['miracle']['zone'],'exile' if c==m.MASTERY else 'graveyard');self.assertEqual(sum(s[0]=='cast' for s in reset.steps),2);self.assertGreaterEqual(sum(s[0]=='advance_scheduled_turn' for s in reset.steps),4)
 def test_pass_then_normal_rebinds_drawn_copy_and_pays_full_price(self):
  for c in m.SOURCES:
   b=m.trial(c,self.names[c],'pass_then_normal_0',self.rows,self.o);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[1]);i=next(i for i,s in enumerate(b.steps) if s[0]=='bind_hand_copy' and s[1]=='miracle');j=next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='miracle');self.assertLess(i,j);self.assertEqual(self.wallet(b,'miracle'),m.classify(self.o[self.names[c]],c)['normal_X1']);self.assertEqual(b.objects['source']['zone'],'hand')
 def test_normal_responses_have_actual_announced_parent_and_no_counter_hint(self):
  for c in m.SOURCES:
   b=m.trial(c,self.names[c],'normal_counter_0',self.rows,self.o);i=next(i for i,s in enumerate(b.steps) if s[0]=='announce_spell');j=next(i for i,s in enumerate(b.steps) if s[0]=='cast_response');self.assertLess(i,j);self.assertFalse(any(s[0]=='choose_target' for s in b.steps[i:j]));self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['answer']['zone'],'graveyard')
 def test_Terminus_actual_Donate_preserves_true_owner_and_bottom_suffix(self):
  b=m.trial(m.TERMINUS,self.names[m.TERMINUS],'normal_owner_0',self.rows,self.o);self.assertTrue(any(s[0]=='cast' and s[1]=='donate' for s in b.steps));self.assertTrue(any(s[0]=='choose_player' and s[5]==1 for s in b.steps));self.assertEqual((b.objects['own']['player'],b.objects['own']['zone']),(0,'library'));self.assertEqual((b.objects['foe']['player'],b.objects['foe']['zone']),(1,'library'));self.assertEqual(b.library[0][-1],'own');self.assertEqual(b.library[1][-1],'foe');self.assertEqual(b.objects['artifact']['zone'],'battlefield')
 def test_Lure_eligibility_and_opponent_turn_extra_turn_sequence(self):
  b=m.trial(m.REVENGE,self.names[m.REVENGE],'normal_lure_eligible_0',self.rows,self.o);self.assertFalse(any(s[0]=='block' for s in b.steps));self.assertTrue(any(s[0]=='choose_target' and s[1]=='spider' and s[4]==-1 for s in b.steps));self.assertTrue(any(s[0]=='assert_card' and s[1]=='blocker' and s[3]=='blocking_count' and s[5]==0 for s in b.steps));self.assertEqual(b.life[1],16);self.assertEqual(b.objects['spider']['zone'],'graveyard');b=m.trial(m.MASTERY,self.names[m.MASTERY],'opponent_turn_0',self.rows,self.o);self.assertEqual([s[5] for s in b.steps if s[0]=='advance_scheduled_turn'],[1,0,1,0,0,1]);self.assertEqual(b.objects['miracle']['zone'],'exile')
 def test_held_history_drafts_are_not_enrolled_or_rewritten(self):
  self.assertEqual(sum(len(v) for v in m.VARIANTS.values()),87)
  for c in m.SOURCES:
   self.assertNotIn('next_turn_reset_0',m.VARIANTS[c]);self.assertEqual(m.trial(c,self.names[c],'next_turn_reset_0',self.rows,self.o).objects['miracle']['zone'],'exile' if c==m.MASTERY else 'graveyard')
  self.assertNotIn('miracle_repeat_0',m.VARIANTS[m.MASTERY])
 def test_offered_filter_queries_only_actual_own_graveyard_members(self):
  for v in ('normal_filter_0','miracle_filter_0'):
   b=m.trial(m.ENTREAT,self.names[m.ENTREAT],v,self.rows,self.o);self.assertEqual({s[7] for s in b.steps if s[0]=='assert_offered_legal_card'},{self.rows[n]['csvid'] for n in ('Grizzly Bears','Forest','Spellbook')});self.assertEqual(b.objects['foreign']['zone'],'graveyard');self.assertEqual(b.objects['foreign']['player'],1)
 def test_opponent_extra_tail_preserves_real_scheduler_provenance(self):
  b=m.trial(m.MASTERY,self.names[m.MASTERY],'opponent_turn_0',self.rows,self.o);i=next(i for i,s in enumerate(b.steps) if s[0]=='choose_dialog');self.assertFalse(any(s[0] in ('turn','untap_step') for s in b.steps[i:]));self.assertEqual([s[5] for s in b.steps if s[0]=='advance_scheduled_turn'],[1,0,1,0,0,1])
 def test_empty_own_graveyard_X0_stays_legal_with_BBB(self):
  b=m.trial(m.ENTREAT,self.names[m.ENTREAT],'normal_zero_empty_0',self.rows,self.o);self.assertEqual(self.wallet(b,'source'),[0,3,0,0,0,0]);self.assertFalse(any(s[0] in ('choose_x','choose_zone_card') for s in b.steps));self.assertTrue(any(s[0]=='cast' and s[1]=='source' and s[5]==1 for s in b.steps))
 def test_opponents_creature_cannot_increase_entreat_x(self):
  b=m.trial(m.ENTREAT,self.names[m.ENTREAT],'normal_foe_only_0',self.rows,self.o)
  self.assertEqual(self.wallet(b,'source'),[2,3,0,0,0,0])
  self.assertEqual(b.pools[0],[2,0,0,0,0,0])
  self.assertEqual(b.objects['foreign']['zone'],'graveyard')
  self.assertEqual(b.objects['source']['zone'],'graveyard')
  self.assertFalse(any(s[0]=='choose_zone_card' for s in b.steps))
if __name__=='__main__':unittest.main()
