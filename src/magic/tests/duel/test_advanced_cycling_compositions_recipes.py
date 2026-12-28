"""Self-contained whole-record and real-action Cycling composition guards."""
from copy import deepcopy
from pathlib import Path
import json,sys,tempfile,unittest
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import advanced_cycling_compositions_recipes as m
class AdvancedCycling(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  p=m.profiles();cls.o={n:v['oracle'] for n,v in (p['sources']|p['witnesses']).items()};cls.rows={n:v['registry'] for n,v in (p['sources']|p['witnesses']).items()};cls.names={r['csvid']:n for n,r in cls.rows.items()}
 def board(self,c):return m.trial(c,self.names[c],'paid_0',self.rows,self.o)
 def wallets(self,b,op):
  pools=[list(m.ZERO),list(m.ZERO)];out=[]
  for s in b.steps:
   if s[0]=='set_mana':pools[s[4]][s[8]]=s[5]
   elif s[0]==op:out.append((s[1],list(pools[b.objects[s[1]]['player']])))
  return out
 def test_exact_whole_Oracle_and_version(self):
  m.validate_witnesses(self.o,self.rows)
  for c in m.SOURCES:
   n=self.names[c];r=self.o[n];d=dict(family=m.FAMILY,version=2,params=m.classify(r,c),oracle_text=r['oracle_text'],variants=m.variants(m.classify(r,c)));m.spec(d,r)
   for k in ('oracle_text','mana_cost','type_line','keywords'):
    bad=deepcopy(r);bad[k]='drift' if isinstance(bad[k],str) else ['drift']
    with self.assertRaises(ValueError):m.classify(bad,c)
   for v in (True,2.0,'2'):
    with self.assertRaises(ValueError):m.spec(dict(d,version=v),r)
   with self.assertRaises(ValueError):m.spec(dict(d,variants=['invented_0']),r)
 def test_own_homes_select_declared_ids_from_full_tree(self):
  homes=m.own_homes();self.assertEqual(set(homes),set(m.SOURCES))
  with tempfile.TemporaryDirectory(prefix='cycling-own-homes-') as td:
   root=Path(td)
   for c,row in homes.items():
    folder=root/f'{c//100:03d}';folder.mkdir(exist_ok=True);(folder/f'{c:05d}-own.json').write_text(json.dumps(row))
   folder=root/'999';folder.mkdir();(folder/'99999-decoy.json').write_text('{"csvid":99999,"recipes":[{"family":"unrelated"}]}');self.assertEqual(m.own_homes(root),homes)
 def test_eight_controls_and_three_independent_watchers_held(self):
  self.assertEqual(len(m.INITIAL),8);self.assertEqual(len(m.ADDITIONAL),3);self.assertEqual(len(m.SOURCES),11);self.assertGreater(sum(len(v) for v in m.VARIANTS.values()),11);self.assertTrue(any('6053/6186/6199' in s for s in m.GAPS));self.assertTrue(any('not aliases' in s for s in m.GAPS))
 def test_every_source_actually_paid_and_cycle_or_permission_reached(self):
  for c in m.SOURCES:
   b=self.board(c);self.assertIn(('source',m.cost_from_oracle(self.o[self.names[c]])),self.wallets(b,'cast'));self.assertTrue(any(s[0]=='require_card' and s[1]=='source' and s[3]=='in_hand' and s[5]==0 for s in b.steps));self.assertTrue(any(s[0]=='activate_hand' for s in b.steps));self.assertEqual([s[5] for s in b.steps if s[0]=='assert_unused_choices'],[0]*sum(s[0]=='assert_unused_choices' for s in b.steps))
 def test_real_RulesEngine_choice_precedes_actual_hand_activation(self):
  for c in m.SOURCES:
   b=self.board(c)
   for i,s in enumerate(b.steps):
    if s[0]=='activate_hand':
     if c in m.ADDITIONAL:
      j=max(j for j,v in enumerate(b.steps[:i]) if v[0]=='require_can_activate_hand');self.assertEqual(b.steps[j+1][0],'choose_dialog');self.assertEqual(b.steps[j+1][5],1);self.assertTrue(all(v[0] in ('choose_dialog','choose_target','choose_player') for v in b.steps[j+2:i]))
     else:self.assertEqual(b.steps[i-2][0],'require_can_activate_hand');self.assertEqual(b.steps[i-1][0],'choose_dialog');self.assertEqual(b.steps[i-1][5],1)
 def test_exact_colored_and_life_cycle_wallets(self):
  expected={m.DIRGE:[1,1,0,0,0,0],m.TUSKER:[2,0,0,1,0,0],m.SILENCE:[5,0,1,1,0,1],m.MONITOR:[3,0,0,1,0,0],m.HOMING:[3,0,0,0,0,0],m.WRAITH:list(m.ZERO),m.SARC:[0,0,0,0,1,0],m.HOLLOW:[2,0,0,0,0,0]}
  for c,fee in expected.items():self.assertEqual(self.wallets(self.board(c),'activate_hand')[0][1],fee)
  self.assertEqual(self.board(m.WRAITH).life,[18,17])
 def test_Dirge_normal_and_cycle_fear_have_separate_real_combats(self):
  b=self.board(m.DIRGE);self.assertEqual(b.life,[20,16]);self.assertEqual([s[1] for s in b.steps if s[0]=='attack'],['attacker','attacker']);self.assertEqual([s[5] for s in b.steps if s[0]=='block'],[0,0]);self.assertEqual([s[1] for s in b.steps if s[0]=='choose_target'],['attacker']);self.assertEqual([s[5] for s in b.steps if s[0]=='advance_scheduled_turn'],[1,0,1,0])
 def test_Tusker_tutor_shuffle_and_draw_homogeneous_control(self):
  b=self.board(m.TUSKER);self.assertEqual(b.shuffles,[1,0]);self.assertEqual(len(b.library[0]),0);self.assertEqual([o['name'] for o in b.objects.values() if o['player']==0 and o['zone']=='hand'],['Mountain','Mountain']);self.assertTrue(any(s[0]=='assert_card' and s[1]=='source' and s[3]=='power' and s[5]==6 for s in b.steps));self.assertTrue(any('search-before-draw' in x for x in m.GAPS))
 def test_Monitor_Desert_enters_untapped_before_physical_draw(self):
  b=self.board(m.MONITOR);self.assertEqual(b.shuffles,[1,0]);self.assertEqual(len(b.library[0]),0);self.assertEqual(b.objects['deck_0_0']['zone'],'battlefield');self.assertEqual(b.objects['deck_0_1']['zone'],'hand');self.assertFalse(b.tapped['deck_0_0']);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[1,0,0])
 def test_Silence_real_attack_and_one_normal_plus_two_cycle_exiles(self):
  b=self.board(m.SILENCE);self.assertEqual([s[1] for s in b.steps if s[0]=='attack'],['attacker0','attacker1','attacker2']);self.assertEqual([s[1] for s in b.steps if s[0]=='choose_target'],['attacker0','attacker1','attacker2']);self.assertTrue(all(b.objects['attacker'+str(i)]['zone']=='exile' for i in range(3)));self.assertEqual(b.life,[20,20]);self.assertEqual([s[5] for s in b.steps if s[0]=='advance_scheduled_turn'],[1])
 def test_Homing_own_and_real_other_Sliver_hand_activation_no_draw(self):
  b=self.board(m.HOMING);self.assertEqual([s[1] for s in b.steps if s[0]=='activate_hand'],['source2','deck_0_0']);self.assertEqual(b.shuffles,[2,0]);self.assertEqual(b.objects['deck_0_0']['zone'],'graveyard');self.assertEqual(b.objects['deck_0_1']['zone'],'hand');self.assertEqual(b.objects['deck_0_2']['zone'],'library');self.assertEqual(len(b.library[0]),1)
 def test_tutored_Sliver_is_rebound_from_library_pseudoref_before_hand_use(self):
  b=self.board(m.HOMING);binding=[(i,s) for i,s in enumerate(b.steps) if s[0]=='bind_hand_copy' and s[1]=='deck_0_0'];self.assertEqual(len(binding),1);i,s=binding[0];self.assertEqual((s[4],s[5],s[7]),(0,self.rows['Plated Sliver']['csvid'],0));j=next(j for j,s in enumerate(b.steps) if s[0]=='require_can_activate_hand' and s[1]=='deck_0_0');self.assertLess(i,j);self.assertTrue(any(s[0]=='resolve' for s in b.steps[:i]));self.assertEqual(b.objects['source']['zone'],'battlefield')
 def test_Wraith_life_payment_and_real_Swampwalk_attack(self):
  b=self.board(m.WRAITH);self.assertEqual(self.wallets(b,'cast')[0][1],[3,2,0,0,0,0]);self.assertEqual([s[1] for s in b.steps if s[0]=='attack'],['source']);self.assertEqual([s[5] for s in b.steps if s[0]=='block'],[0]);self.assertEqual(b.objects['swamp']['player'],1);self.assertTrue(any('challenge14' in s for s in m.GAPS))
 def test_Sarcophagus_paid_provider_and_grave_cast_then_real_replacement(self):
  b=self.board(m.SARC);self.assertEqual(self.wallets(b,'activate'),[('source',[5,0,0,0,1,0])]);self.assertEqual(b.objects['cycler']['zone'],'exile');self.assertTrue(any(s[0]=='destroy' and s[1]=='cycler' for s in b.steps));self.assertTrue(any(s[0]=='assert_zone_multiplicity' and s[6]==3 and s[7]==self.rows['Desert Cerodon']['csvid'] and s[5]==1 for s in b.steps));self.assertFalse(any(s[0]=='cast_graveyard' for s in b.steps))
 def test_Hollow_actual_cycled_card_once_lowers5_to3(self):
  b=self.board(m.HOLLOW);self.assertEqual(self.wallets(b,'cast'),[('source',[5,0,0,0,0,0]),('source3',[3,0,0,0,0,0])]);self.assertEqual(self.wallets(b,'activate_hand'),[('source2',[2,0,0,0,0,0])]);self.assertEqual([b.objects[r]['zone'] for r in ('source','source2','source3')],['battlefield','graveyard','battlefield']);self.assertTrue(any(s[0]=='bind_permanent_copy' and s[1]=='source3' and s[7]==1 for s in b.steps))
 def test_pending_raw_multiplicity_and_logical_hand_are_distinct(self):
  for c in m.SOURCES:
   b=self.board(c);self.assertTrue(any(s[0]=='require_card' and s[1]=='source' and s[3]=='in_hand' and s[5]==0 for s in b.steps));self.assertTrue(any(s[0]=='assert_zone_multiplicity' and s[6]==0 and s[7]==c and s[5]>=1 for s in b.steps))
 def test_no_forged_flags_counters_history_or_live_driver_changes(self):
  forbidden={'set_life','set_tapped','add_counter','set_card_available','bind_internal_effect','reset_death_history','cast_graveyard','can_cast'}
  for c in m.SOURCES:self.assertFalse({s[0] for s in self.board(c).steps}&forbidden)
 def test_three_independent_watchers_use_real_cycle_dispatch_inputs(self):
  for c in m.ADDITIONAL:
   b=self.board(c);self.assertEqual(self.wallets(b,'activate_hand'),[('cycler',[int(c==m.RIFT),0,0,0,1,0])]);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[1] if c==m.BOON else [1,0]);i=next(i for i,s in enumerate(b.steps) if s[0]=='activate_hand');self.assertTrue(any(s[0]==('choose_player' if c==m.RIFT else 'choose_target') for s in b.steps[:i]));self.assertEqual(b.objects['cycler']['zone'],'graveyard')
 def test_slide_owner_return_boon_counter_and_paid_rift_damage(self):
  slide=self.board(m.SLIDE);self.assertEqual(slide.objects['watched']['zone'],'battlefield');self.assertEqual([s[5] for s in slide.steps if s[0]=='advance_scheduled_turn'],[1]);self.assertTrue(any(s[0]=='assert_zone_multiplicity' and s[6]==4 and s[7]==self.rows['Grizzly Bears']['csvid'] and s[5]==1 for s in slide.steps));self.assertTrue(any(s[0]=='bind_permanent_copy' and s[1]=='watched' for s in slide.steps));boon=self.board(m.BOON);self.assertEqual(boon.counters['watched'],1);self.assertTrue(any(s[0]=='assert_counter' and s[1]=='watched' and s[5]==1 for s in boon.steps));rift=self.board(m.RIFT);self.assertEqual(rift.life,[20,18]);self.assertEqual(rift.pools,[list(m.ZERO),list(m.ZERO)])
 def test_full_declarations_and_all_matrix_variants_are_closed(self):
  homes=m.own_homes()
  for c in m.SOURCES:
   n=self.names[c];d=homes[c]['recipes'][0];self.assertEqual(d['variants'],m.variants(m.classify(self.o[n],c)));m.spec(d,self.o[n]);self.assertIn('normal_1',d['variants']);self.assertIn('cast_short_0',d['variants']);self.assertIn('counter_0',d['variants'])
   for v in d['variants']:
    b=m.trial(c,n,v,self.rows,self.o);self.assertTrue(b.steps);self.assertTrue(b.setup);self.assertFalse({s[0] for s in b.steps}&{'set_life','set_tapped','add_counter','reset_death_history','bind_internal_effect','can_cast'})
 def test_short_cycle_and_wrong_color_never_pay_or_queue_a_target(self):
  for c in m.DIRECT:
   if c==m.WRAITH:continue
   for v in ('short_0','short_1'):
    b=m.trial(c,self.names[c],v,self.rows,self.o);self.assertTrue(any(s[0]=='can_activate_hand' and s[5]==0 for s in b.steps));self.assertFalse(any(s[0] in ('activate_hand','choose_target','choose_zone_card') for s in b.steps));self.assertEqual(b.objects['source']['zone'],'hand')
  b=m.trial(m.WRAITH,self.names[m.WRAITH],'insufficient_life_0',self.rows,self.o);self.assertEqual(b.life[0],1);self.assertEqual(sum(s[0]=='cast' for s in b.steps),7);self.assertFalse(any(s[0]=='activate_hand' for s in b.steps))
 def test_actual_hollow_discard_counts_own_vs_foe_and_real_turn_reset(self):
  for v,fee in [('discard_history_0',3),('two_history_0',1),('three_history_0',0),('foe_discard_0',5),('history_reset_0',5)]:
   b=m.trial(m.HOLLOW,self.names[m.HOLLOW],v,self.rows,self.o);self.assertEqual(self.wallets(b,'cast')[-1],('source',[fee,0,0,0,0,0]));self.assertTrue(any(s[0]=='activate' and s[1]=='outlet' for s in b.steps));self.assertEqual(b.objects['source']['zone'],'battlefield')
  b=m.trial(m.HOLLOW,self.names[m.HOLLOW],'foe_discard_0',self.rows,self.o);i=max(i for i,s in enumerate(b.steps) if s[0]=='advance_scheduled_turn');j=next(i for i,s in enumerate(b.steps) if s[0]=='activate' and s[1]=='outlet');self.assertLess(i,j);self.assertEqual(b.objects['fodder0']['player'],1)
 def test_typed_search_controls_enable_real_offer_mask_observer(self):
  for c,v,n in [(m.TUSKER,'basic_filter_0','Mountain'),(m.MONITOR,'land_filter_0','Desert'),(m.HOMING,'sliver_filter_0','Plated Sliver')]:
   b=m.trial(c,self.names[c],v,self.rows,self.o);i=next(i for i,s in enumerate(b.steps) if s[0]=='observe_search_filters');j=next(i for i,s in enumerate(b.steps) if s[0]=='activate_hand');self.assertLess(i,j);self.assertTrue(any(s[0]=='choose_zone_card' and s[5]==self.rows[n]['csvid'] for s in b.steps));self.assertTrue(any(s[0]=='assert_offered_legal_card' and s[7]==self.rows[n]['csvid'] and s[5]==1 for s in b.steps))
 def test_sarcophagus_physical_replacement_and_foreign_owner_scope(self):
  for v in ('plain_discard_0','death_0','spell_resolve_0'):
   b=m.trial(m.SARC,self.names[m.SARC],v,self.rows,self.o);r='cycle_spell' if v.startswith('spell') else 'cycler';self.assertEqual(b.objects[r]['zone'],'exile');self.assertTrue(any(s[0] in ('activate','destroy','cast') for s in b.steps))
  b=m.trial(m.SARC,self.names[m.SARC],'mill_0',self.rows,self.o);self.assertEqual([b.objects['deck_0_'+str(i)]['name'] for i in range(2)],['Desert Cerodon']*2);self.assertEqual([b.objects['deck_0_'+str(i)]['zone'] for i in range(3)],['exile','exile','hand']);self.assertTrue(any(s[0]=='cast' and s[1]=='mill_spell' for s in b.steps));b=m.trial(m.SARC,self.names[m.SARC],'foreign_card_0',self.rows,self.o);self.assertEqual((b.objects['cycler']['player'],b.objects['cycler']['zone']),(1,'graveyard'))
 def test_global_foreign_cycle_source_fee_and_physical_owner_return(self):
  b=m.trial(m.RIFT,self.names[m.RIFT],'foreign_cycle_0',self.rows,self.o);self.assertEqual(b.objects['cycler']['player'],1);self.assertEqual(b.life,[20,18]);self.assertEqual(b.pools,[list(m.ZERO),list(m.ZERO)]);self.assertTrue(any(s[0]=='set_mana' and s[4]==0 and s[8]==0 and s[5]==1 for s in b.steps));self.assertTrue(any(s[0]=='choose_dialog' and s[4]==0 and s[5]==0 for s in b.steps));b=m.trial(m.SLIDE,self.names[m.SLIDE],'foe_target_0',self.rows,self.o);self.assertEqual((b.objects['watched']['player'],b.objects['watched']['zone']),(1,'battlefield'));self.assertIn('watched',b.unbound);b=m.trial(m.BOON,self.names[m.BOON],'multiple_0',self.rows,self.o);self.assertEqual(b.counters['watched'],2)
 def test_measured_actor1_zone_choices_are_explicit_only_on_reached_paths(self):
  for c,v in [(m.TUSKER,'cycle_1'),(m.MONITOR,'cycle_1'),(m.HOMING,'cycle_1'),(m.HOMING,'grant_1'),(m.HOMING,'grant_foe_0'),(m.SARC,'grave_1')]:
   b=m.trial(c,self.names[c],v,self.rows,self.o);self.assertEqual(len([s for s in b.steps if s[0]=='choose_zone_card' and s[4]==1]),1)
  b=m.trial(m.HOMING,self.names[m.HOMING],'grant_foe_0',self.rows,self.o)
  self.assertEqual((b.objects['deck_1_0']['name'],b.objects['deck_1_0']['zone']),('Winged Sliver','hand'))
 def test_single_block_damage_uses_no_unoffered_allocation_intents(self):
  for c,v in [(m.WRAITH,'no_swamp_0'),(m.DIRGE,'expiry_0'),(m.DIRGE,'fear_black_0'),(m.DIRGE,'fear_artifact_0')]:
   b=m.trial(c,self.names[c],v,self.rows,self.o);a=max(i for i,s in enumerate(b.steps) if s[0]=='begin_blockers');z=next(i for i in range(a,len(b.steps)) if b.steps[i][0]=='combat_damage');self.assertFalse(any(s[0]=='choose_target' for s in b.steps[a:z]));self.assertTrue(any(s[0]=='block' and s[5]==1 for s in b.steps[a:z]))
 def test_repeated_watchers_bind_actual_remaining_interchangeable_hand_copy(self):
  for c in m.ADDITIONAL:
   b=m.trial(c,self.names[c],'repeat_0',self.rows,self.o);i=next(i for i,s in enumerate(b.steps) if s[0]=='bind_hand_copy' and s[1]=='repeat');j=next(i for i,s in enumerate(b.steps) if s[0]=='require_can_activate_hand' and s[1]=='repeat');self.assertLess(i,j);self.assertEqual((b.steps[i][5],b.steps[i][7]),(self.rows['Desert Cerodon']['csvid'],0))
 def test_history_reset_expires_actual_Tribe_boost_without_weakening_fee(self):
  b=m.trial(m.HOLLOW,self.names[m.HOLLOW],'history_reset_0',self.rows,self.o);self.assertEqual(b.delta,{});self.assertEqual(self.wallets(b,'cast')[-1],('source',[5,0,0,0,0,0]));values=[s[5] for s in b.steps if s[0]=='assert_card' and s[1]=='outlet' and s[3]=='toughness'];self.assertEqual(values[-2:],[1,1]);self.assertIn(5,values)
 def test_repeated_Slide_uses_actual_alternating_end_step_boundaries(self):
  b=m.trial(m.SLIDE,self.names[m.SLIDE],'repeat_0',self.rows,self.o);self.assertEqual([s[5] for s in b.steps if s[0]=='advance_scheduled_turn'],[1,0]);self.assertEqual([s[4] for s in b.steps if s[0]=='untap_step'],[1,0]);self.assertEqual(b.objects['watched']['zone'],'battlefield');self.assertEqual(b.objects['watched']['player'],0);self.assertEqual([b.objects[r]['zone'] for r in ('cycler','repeat')],['graveyard','graveyard']);self.assertEqual(len(b.library[0]),1)
if __name__=='__main__':unittest.main()
