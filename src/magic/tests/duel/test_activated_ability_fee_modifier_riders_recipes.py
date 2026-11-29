"""Self-contained declaration, real-action and independent activation-fee guards."""
from pathlib import Path
from copy import deepcopy
import sys,json,tempfile,unittest
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import activated_ability_fee_modifier_riders_recipes as m
class ActivationFeeModifiers(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  p=m.profiles();cls.o={n:v['oracle'] for n,v in (p['sources']|p['witnesses']).items()};cls.rows={n:v['registry'] for n,v in (p['sources']|p['witnesses']).items()};cls.names={r['csvid']:n for n,r in cls.rows.items()}
 def board(self,c):return m.trial(c,self.names[c],'paid_0',self.rows,self.o)
 def wallets(self,b,op):
  pool=[list(m.ZERO),list(m.ZERO)];out=[]
  for s in b.steps:
   if s[0]=='set_mana':pool[s[4]][s[8]]=s[5]
   elif s[0]==op:out.append((s[1],list(pool[b.objects[s[1]]['player']])))
  return out
 def test_whole_records_strict_version_and_variants(self):
  m.validate_witnesses(self.o,self.rows)
  for c in m.SOURCES:
   r=self.o[self.names[c]];d=dict(family=m.FAMILY,version=2,params=m.classify(r,c),oracle_text=r['oracle_text'],variants=m.variants(m.classify(r,c)));m.spec(d,r)
   for v in (True,2.0,'2'):
    with self.assertRaises(ValueError):m.spec(dict(d,version=v),r)
   for k in ('oracle_text','mana_cost','type_line','keywords'):
    bad=deepcopy(r);bad[k]='drift' if isinstance(bad[k],str) else ['drift']
    with self.assertRaises(ValueError):m.classify(bad,c)
   with self.assertRaises(ValueError):m.spec(dict(d,variants=['invented_0']),r)
 def test_home_discovery_selects_only_own_declared_CSVIDs(self):
  homes=m.own_homes();self.assertEqual(set(homes),set(m.SOURCES))
  for c,row in homes.items():m.spec(row['recipes'][0],self.o[row['card']])
  with tempfile.TemporaryDirectory(prefix='activation-fee-homes-') as td:
   root=Path(td)
   for c,row in homes.items():
    folder=root/f'{c//100:03d}';folder.mkdir(exist_ok=True);(folder/f'{c:05d}-own.json').write_text(json.dumps(row))
   folder=root/'999';folder.mkdir();(folder/'99999-unrelated.json').write_text('{"csvid":99999,"recipes":[{"family":"unrelated"}]}');self.assertEqual(m.own_homes(root),homes)
 def test_independent_own_bilateral_typed_and_minimum_math(self):
  self.assertEqual(m.ability_fee(m.HEART,[3,0,1,0,0,0],1,0,'Creature'),[2,0,1,0,0,0]);self.assertEqual(m.ability_fee(m.TRAINING,[3,0,1,0,0,0],1,0,'Creature'),[3,0,1,0,0,0]);self.assertEqual(m.ability_fee(m.TRAINING,[2,0,0,0,0,0],0,0,'Artifact Creature'),[1,0,0,0,0,0]);self.assertEqual(m.ability_fee(m.TRAINING,[4,0,0,0,0,0],0,0,'Artifact'),[4,0,0,0,0,0]);self.assertEqual(m.ability_fee(m.POWER,[4,0,0,0,0,0],1,0,'Artifact',enchanted=True),[2,0,0,0,0,0]);self.assertEqual(m.ability_fee(m.POWER,[4,0,0,0,0,0],0,0,'Artifact',enchanted=False),[4,0,0,0,0,0])
 def test_colored_fees_never_reduced_and_zero_not_increased_by_floor(self):
  for c in (m.HEART,m.TRAINING,m.FAMILIAR,m.POWER):
   self.assertEqual(m.ability_fee(c,[0,0,1,0,0,0],0,0,'Artifact Creature',enchanted=True,copies=2),[0,0,1,0,0,0]);self.assertEqual(m.ability_fee(c,m.ZERO,0,0,'Artifact Creature',enchanted=True,copies=2),list(m.ZERO))
  self.assertEqual(m.ability_fee(m.FIELD,m.ZERO,0,0,'Creature',mana=False),[2,0,0,0,0,0]);self.assertEqual(m.ability_fee(m.FIELD,m.ZERO,1,0,'Artifact',mana=True),list(m.ZERO))
 def test_primaries_have_real_printed_paid_spell_casts(self):
  for c in m.SOURCES:
   b=self.board(c);casts=self.wallets(b,'cast');self.assertIn(('source',m.cost_from_oracle(self.o[self.names[c]])),casts);self.assertTrue(any(s[0]=='announce_spell' and s[1]=='source' for s in b.steps));self.assertTrue(any(s[0]=='require_card' and s[1]=='source' and s[3]=='in_hand' and s[5]==0 for s in b.steps))
 def test_heartstone_bilateral_paid_draw_and_floor(self):
  b=self.board(m.HEART);self.assertEqual(self.wallets(b,'activate'),[('mage',[2,0,1,0,0,0]),('foe_mage',[2,0,1,0,0,0]),('construct',[1,0,0,0,0,0])]);self.assertEqual(b.life,[20,18]);self.assertFalse(b.tapped['construct']);self.assertEqual([len(x) for x in b.library],[7,7]);self.assertEqual(b.objects['foe_mage']['player'],1)
 def test_training_own_reduction_foe_normal_and_generic_one_floor(self):
  b=self.board(m.TRAINING);self.assertEqual(self.wallets(b,'activate'),[('mage',[1,0,1,0,0,0]),('foe_mage',[3,0,1,0,0,0]),('construct',[1,0,0,0,0,0])]);self.assertEqual([s[1] for s in b.steps if s[0]=='attack'],['construct']);self.assertEqual([s[1] for s in b.steps if s[0]=='choose_target'],['construct']);self.assertFalse(b.tapped['construct'])
 def test_legal_creature_cast_turns_and_natural_sickness_age(self):
  for c in (m.HEART,m.TRAINING):
   b=self.board(c);self.assertEqual([s[5] for s in b.steps if s[0]=='advance_scheduled_turn'],[1,0]);i=next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='foe_mage');self.assertTrue(any(s[0]=='turn' and s[4]==1 for s in b.steps[:i]));self.assertEqual([s[5] for s in b.steps if s[0]=='end_combat_step'],[0])
 def test_Familiar_actual_permission_is_next_only_with_paid_Adapt(self):
  b=self.board(m.FAMILIAR);self.assertEqual(self.wallets(b,'activate'),[('eel',[0,0,1,0,0,0]),('source',list(m.ZERO)),('eel',[0,0,1,0,0,0]),('eel',[0,0,1,0,0,0])]);self.assertEqual([s[1] for s in b.steps if s[0]=='choose_target'],['eel']);self.assertEqual(b.counters['eel'],4);self.assertTrue(b.tapped['source']);self.assertEqual([s[5] for s in b.steps if s[0]=='advance_scheduled_turn'],[1,0]);self.assertTrue(any(s[0]=='assert_card' and s[1]=='eel' and s[3]=='power' and s[5]==7 for s in b.steps))
 def test_Power_Artifact_two_real_Auras_tap_draw_and_minimum(self):
  b=self.board(m.POWER);self.assertEqual(self.wallets(b,'activate'),[('tome',[2,0,0,0,0,0]),('tome',[1,0,0,0,0,0])]);self.assertEqual([s[1] for s in b.steps if s[0]=='choose_target'],['tome','tome']);self.assertEqual(b.aura_count,2);self.assertTrue(b.tapped['tome']);self.assertTrue(any(s[0]=='bind_permanent_copy' and s[1]=='source2' and s[7]==1 for s in b.steps));self.assertEqual(len(b.library[0]),6);self.assertEqual([b.objects[r]['name'] for r in b.objects if r.startswith('deck_0') and b.objects[r]['zone']=='hand'],['Forest','Island'])
 def test_Field_nonmana_tax_then_true_mana_exemption_without_other_sources(self):
  b=self.board(m.FIELD);self.assertEqual(self.wallets(b,'activate'),[('ping',[2,0,0,0,0,0]),('lotus',list(m.ZERO))]);self.assertEqual(b.life,[20,19]);self.assertEqual(b.pools,[[0,0,3,0,0,0],list(m.ZERO)]);self.assertTrue(b.tapped['ping'] and b.tapped['lotus']);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_color'],[2]);i=next(i for i,s in enumerate(b.steps) if s[0]=='activate' and s[1]=='ping');j=next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='lotus');self.assertLess(i,j)
 def test_success_prerequisite_precedes_each_live_input_to_avoid_unused_tail(self):
  for c in m.SOURCES:
   steps=self.board(c).steps
   for i,s in enumerate(steps):
    if s[0]!='activate':continue
    before=steps[:i];at=max(j for j,v in enumerate(before) if v[0]=='require_can_activate');self.assertEqual(before[at][1],s[1]);self.assertTrue(all(v[0] in ('choose_target','choose_player','choose_color') for v in before[at+1:]))
 def test_pending_raw_multiplicity_and_logical_hand_are_distinct(self):
  for c in m.SOURCES:
   b=self.board(c);self.assertTrue(any(s[0]=='assert_zone_multiplicity' and s[6]==0 and s[7]==c and s[5]>=1 for s in b.steps));self.assertTrue(any(s[0]=='require_card' and s[1]=='source' and s[3]=='in_hand' and s[5]==0 for s in b.steps))
 def test_no_runtime_flag_history_counter_or_attachment_fabrication(self):
  forbidden={'set_life','set_tapped','add_counter','set_card_available','bind_internal_effect','reset_death_history','can_cast'}
  for c in m.SOURCES:self.assertFalse({s[0] for s in self.board(c).steps}&forbidden)
 def test_public_transport_explicit_combat_expectation_and_witness_drift(self):
  for c in (m.HEART,m.TRAINING):
   n=self.names[c];d=m.own_homes()[c]['recipes'][0];case=m.expand(n,c,d,m.spec(d,self.o[n]),m.variants(m.classify(self.o[n],c)),self.rows,self.o)[0];self.assertEqual([v for v in case['steps'] if v['op']=='end_combat_step'],[dict(op='end_combat_step',value=0)])
  rows=deepcopy(self.rows);rows['Skitter Eel']['handler']='card_dummy'
  with self.assertRaises(ValueError):m.validate_witnesses(self.o,rows)
 def test_exact_five_controls_and_explicit_limits(self):
  self.assertEqual(len(m.SOURCES),5);self.assertEqual(sum(map(len,m.VARIANTS.values())),132);self.assertTrue(any('loyalty' in x for x in m.GAPS));self.assertTrue(any('AI' in x for x in m.GAPS))
 def matrix(self,c,v):return m.trial(c,self.names[c],v,self.rows,self.o)
 def test_full_matrix_exact_source_scope_and_new_conditions(self):
  self.assertEqual(sum(map(len,m.VARIANTS.values())),132)
  for c in (m.HEART,m.TRAINING,m.FAMILIAR,m.FIELD):
   for mode in ('existing','new','opponent','short','wrong_color','artifact','enchantment','removed','countered'):self.assertTrue(all(f'{mode}_{a}' in m.VARIANTS[c] for a in (0,1)))
  self.assertTrue(all(v.endswith('_0') for v in m.VARIANTS[m.POWER]));self.assertTrue(all('adapt_'+v+'_0' in m.VARIANTS[m.FAMILIAR] for v in ('no_permission','expired','new_object','foe_target','tapped')))
 def test_after_entry_and_opponent_scope_fee_receipts(self):
  expected={m.HEART:[2,0,1,0,0,0],m.TRAINING:[3,0,1,0,0,0],m.FAMILIAR:[3,0,1,0,0,0],m.FIELD:[5,0,1,0,0,0]}
  for c,price in expected.items():
   b=self.matrix(c,'opponent_0');self.assertEqual(self.wallets(b,'activate')[-1],('test',price));self.assertEqual(b.objects['test']['player'],1);self.assertNotEqual(b.current,b.owner)
   b=self.matrix(c,'new_0');self.assertLess(next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='source'),next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='test'))
 def test_short_and_wrong_color_queries_preserve_physical_state_then_real_payment(self):
  for c in m.SOURCES:
   for mode in ('short','wrong_color'):
    b=self.matrix(c,mode+'_0');self.assertTrue(any(s[0]=='can_activate' and s[1]=='test' and s[5]==0 for s in b.steps));self.assertTrue(any(s[0]=='activate' and s[1]=='test' and s[5]==1 for s in b.steps));self.assertFalse(any(s[0]=='can_cast' for s in b.steps))
 def test_noncreature_and_enchantment_types_have_independent_fees(self):
  for c in (m.HEART,m.TRAINING,m.FAMILIAR,m.FIELD):
   a=self.matrix(c,'artifact_0');e=self.matrix(c,'enchantment_0');self.assertEqual(self.wallets(a,'activate')[-1][1],[6 if c==m.FIELD else 4,0,0,0,0,0]);self.assertEqual(self.wallets(e,'activate')[-1][1],[2 if c==m.FIELD else 0,1,0,0,0,0]);self.assertEqual(e.life[0],18)
 def test_live_provider_bounce_counter_and_replay_use_actual_actions(self):
  for c in m.SOURCES:
   removed=self.matrix(c,'removed_0');counter=self.matrix(c,'countered_0');replay=self.matrix(c,'replay_0');self.assertEqual(removed.objects['source']['zone'],'hand');self.assertEqual(counter.objects['source']['zone'],'graveyard');self.assertTrue(any(s[0]=='cast_response' and s[1]=='answer' for s in counter.steps));self.assertEqual(sum(s[0]=='cast' and s[1]=='source' for s in replay.steps),2);self.assertTrue(any(s[0]=='bind_hand_copy' and s[1]=='source' for s in replay.steps))
 def test_pending_activation_responses_never_use_spell_parent_bridge(self):
  for c in m.SOURCES:
   b=self.matrix(c,'response_0');self.assertTrue(any(s[0]=='cast' and s[1]=='bounce' and s[5]==1 for s in b.steps));self.assertFalse(any(s[0] in ('cast_response','resolve_response') for s in b.steps));self.assertTrue(any(s[0]=='assert_stack' and s[5]==2 for s in b.steps));self.assertEqual(b.objects['source']['zone'],'hand');self.assertEqual(len(b.library[0]),6)
 def test_reanimation_is_actual_paid_grave_selection_without_source_flag_writes(self):
  for c in (m.HEART,m.TRAINING,m.FAMILIAR,m.FIELD):
   b=self.matrix(c,'reanimated_0');self.assertEqual(b.objects['test']['zone'],'battlefield');self.assertEqual(b.objects['raise']['zone'],'graveyard');self.assertTrue(any(s[0]=='choose_zone_card' and s[5]==self.rows['Azure Mage']['csvid'] for s in b.steps));self.assertFalse(any(s[0]=='cast' and s[1]=='test' for s in b.steps))
 def test_adapt_permission_expiration_new_object_and_foreign_target(self):
  no=self.matrix(m.FAMILIAR,'adapt_no_permission_0');expired=self.matrix(m.FAMILIAR,'adapt_expired_0');new=self.matrix(m.FAMILIAR,'adapt_new_object_0');foe=self.matrix(m.FAMILIAR,'adapt_foe_target_0');tapped=self.matrix(m.FAMILIAR,'adapt_tapped_0');self.assertEqual(no.counters['test'],2);self.assertEqual(expired.counters['test'],2);self.assertEqual(new.counters['test'],1);self.assertEqual(new.counters['source'],1);self.assertEqual(foe.objects['test']['player'],1);self.assertEqual(foe.counters['test'],4);self.assertTrue(any(s[0]=='can_activate' and s[1]=='source' and s[5]==0 for s in tapped.steps));self.assertEqual(tapped.counters['test'],4)
 def test_Power_only_actual_host_and_all_target_lifecycle_cases(self):
  foreign=self.matrix(m.POWER,'foreign_host_0');unaffected=self.matrix(m.POWER,'unaffected_0');left=self.matrix(m.POWER,'host_left_0');fizzle=self.matrix(m.POWER,'fizzle_0');illegal=self.matrix(m.POWER,'no_artifact_0');self.assertEqual(foreign.objects['test']['player'],1);self.assertEqual(self.wallets(foreign,'activate')[-1][1],[2,0,0,0,0,0]);self.assertEqual([p for r,p in self.wallets(unaffected,'activate')],[[4,0,0,0,0,0],[2,0,0,0,0,0]]);self.assertEqual(left.objects['source']['zone'],'graveyard');self.assertEqual(self.wallets(left,'activate')[-1][1],[4,0,0,0,0,0]);self.assertEqual([fizzle.objects[r]['zone'] for r in ('source','test','answer')],['graveyard']*3);self.assertEqual(illegal.objects['source']['zone'],'hand');self.assertFalse(any(s[0]=='choose_target' for s in illegal.steps))
 def test_real_stacking_and_distinct_tax_reduction_prices(self):
  expected={m.HEART:[1,0,1,0,0,0],m.TRAINING:[0,0,1,0,0,0],m.FAMILIAR:[0,0,1,0,0,0],m.FIELD:[7,0,1,0,0,0],m.POWER:[1,0,0,0,0,0]};combo={m.HEART:[0,0,1,0,0,0],m.TRAINING:[0,0,1,0,0,0],m.FAMILIAR:[0,0,1,0,0,0],m.FIELD:[3,0,1,0,0,0],m.POWER:[4,0,0,0,0,0]}
  for c,pay in expected.items():
   b=self.matrix(c,'stacked_0');self.assertEqual(self.wallets(b,'activate')[-1][1],pay);self.assertTrue(any(s[0]=='bind_permanent_copy' and s[1]=='source2' and s[7]==1 for s in b.steps));b=self.matrix(c,'combined_0');self.assertEqual(self.wallets(b,'activate')[-1][1],combo[c])
 def test_Field_real_loyalty_and_land_tax_have_human_qualified_input(self):
  b=self.matrix(m.FIELD,'loyalty_0');hints=[s for s in b.steps if s[0]=='choose_activation_mode'];self.assertEqual([(s[1],s[3],s[4]) for s in hints],[('test','Both players draw',0)]);self.assertEqual(sum(s[0]=='require_activation_mode' and s[5]==1 for s in b.steps),1);self.assertFalse(any(s[0]=='can_activate' and s[1]=='test' and s[5]==0 for s in b.steps));self.assertEqual(b.loyalty['test'],5);self.assertEqual([len(x) for x in b.library],[7,7]);self.assertEqual(self.wallets(b,'activate')[-1][1],[2,0,0,0,0,0]);b=self.matrix(m.FIELD,'land_nonmana_0');self.assertTrue(any(s[0]=='play_land' and s[1]=='test' and s[5]==1 for s in b.steps));self.assertEqual(self.wallets(b,'activate')[-1][1],[2,0,0,0,0,0]);self.assertFalse(b.tapped['attacker']);self.assertEqual(b.life,[20,20])
 def test_full_scope_has_no_synthetic_or_unsupported_direct_state_observers(self):
  forbidden={'set_life','set_tapped','add_counter','set_card_available','bind_internal_effect','reset_death_history','can_cast'}
  for c in m.SOURCES:
   for v in m.variants(dict(csvid=c)):
    b=m.trial(c,self.names[c],v,self.rows,self.o);self.assertFalse({s[0] for s in b.steps}&forbidden,(c,v))
if __name__=='__main__':unittest.main()
