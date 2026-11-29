"""Self-contained discovery guards; select only declared source homes in a full tree."""
from pathlib import Path
from copy import deepcopy
from shutil import copy2
import sys,json,tempfile,unittest
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import qualified_spell_cost_reducer_riders_recipes as m
class QualifiedReducers(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  p=m.profiles();cls.o={n:v['oracle'] for n,v in (p['sources']|p['witnesses']).items()};cls.rows={n:v['registry'] for n,v in (p['sources']|p['witnesses']).items()};cls.names={r['csvid']:n for n,r in cls.rows.items()}
 def board(self,c):return m.trial(c,self.names[c],'paid_0',self.rows,self.o)
 def wallets(self,b):
  pool=[list(m.ZERO),list(m.ZERO)];out={}
  for s in b.steps:
   if s[0]=='set_mana':pool[s[4]][s[8]]=s[5]
   elif s[0]=='cast':out[s[1]]=list(pool[b.objects[s[1]]['player']])
  return out
 def test_own_declared_homes_are_selected_from_full_tree(self):
  homes=m.own_homes();self.assertEqual(set(homes),set(m.SOURCES))
  for c,row in homes.items():m.spec(row['recipes'][0],self.o[row['card']]);self.assertEqual(row['recipes'][0]['variants'],m.variants(m.classify(self.o[row['card']],c)))
 def test_unrelated_full_tree_homes_never_change_family_scope(self):
  homes=m.own_homes()
  with tempfile.TemporaryDirectory(prefix='qualified-reducer-homes-') as td:
   root=Path(td)
   for c,row in homes.items():
    folder=root/f'{c//100:03d}';folder.mkdir(exist_ok=True);(folder/f'{c:05d}-own.json').write_text(json.dumps(row))
   extra=root/'999';extra.mkdir();(extra/'99999-unrelated.json').write_text('{"version":1,"csvid":99999,"recipes":[{"family":"unrelated"}]}');self.assertEqual(m.own_homes(root),homes)
 def test_whole_record_strict_version_params_and_variants(self):
  m.validate_witnesses(self.o,self.rows)
  for c in m.SOURCES:
   r=self.o[self.names[c]];shape=m.classify(r,c);d=dict(family=m.FAMILY,version=2,params=shape,oracle_text=r['oracle_text'],variants=m.variants(shape));m.spec(d,r)
   for v in (True,2.0,'2'):
    with self.assertRaises(ValueError):m.spec(dict(d,version=v),r)
   for k in ('oracle_text','mana_cost','type_line','keywords'):
    bad=deepcopy(r);bad[k]='drift' if isinstance(bad[k],str) else ['drift']
    with self.assertRaises(ValueError):m.classify(bad,c)
   with self.assertRaises(ValueError):m.spec(dict(d,variants=['invented_0']),r)
 def test_all_six_sources_are_actually_paid_and_announced_first(self):
  expected={m.OMEN:[3,0,0,1,0,0],m.KEY:[3,0,0,0,0,0],m.ARBITER:[2,0,1,0,0,1],m.DANITHA:[2,0,0,0,0,1],m.FAMILIAR:[4,0,0,0,0,0],m.OATH:[0,0,0,1,0,1]}
  for c in m.SOURCES:
   b=self.board(c);self.assertEqual([s[1] for s in b.steps if s[0]=='cast'][0],'source');self.assertEqual(self.wallets(b)['source'],expected[c]);self.assertTrue(any(s[0]=='require_card' and s[1]=='source' and s[3]=='in_hand' and s[5]==0 for s in b.steps));self.assertEqual(b.pools,[list(m.ZERO),list(m.ZERO)])
 def test_pending_raw_count_is_one_while_logical_hand_is_zero(self):
  for c in m.SOURCES:
   b=self.board(c);self.assertTrue(any(s[0]=='assert_zone_multiplicity' and s[6]==0 and s[7]==c and s[5]==1 for s in b.steps));self.assertTrue(any(s[0]=='require_card' and s[1]=='source' and s[3]=='in_hand' and s[5]==0 for s in b.steps))
 def test_omen_discount_follows_real_age_attack_and_Main2(self):
  b=self.board(m.OMEN);self.assertEqual([s[5] for s in b.steps if s[0]=='advance_scheduled_turn'],[1,0]);self.assertEqual([s[1] for s in b.steps if s[0]=='attack'],['source']);self.assertTrue(b.tapped['source']);self.assertEqual(b.life[1],17);self.assertEqual(self.wallets(b)['probe'],[1,0,0,0,1,0]);self.assertTrue(any(s[0]=='end_combat_step' and s[5]==0 for s in b.steps))
 def test_cloud_type_dialog_is_actual_resolve_choice_and_artifact_fee(self):
  b=self.board(m.KEY);i=next(i for i,s in enumerate(b.steps) if s[0]=='choose_dialog');self.assertEqual(b.steps[i][5],4);self.assertEqual(b.steps[i-1][:2],('announce_spell','source'));self.assertEqual(b.steps[i+1][0],'resolve');self.assertEqual(self.wallets(b)['probe'],[3,0,0,0,0,0])
 def test_arbiter_independent_color_discounts_and_actual_foe_tax(self):
  b=self.board(m.ARBITER);fees=self.wallets(b);self.assertEqual(fees['probe'],[1,0,1,0,0,1]);self.assertEqual(fees['foe_spell'],[1,0,0,0,1,0]);self.assertEqual(b.life,[19,20]);self.assertEqual([b.objects[r]['name'] for r in b.objects if r.startswith('deck_0') and b.objects[r]['zone']=='hand'],['Forest','Island'])
 def test_danitha_both_spell_scopes_and_three_actual_combat_riders(self):
  b=self.board(m.DANITHA);fees=self.wallets(b);self.assertEqual(fees['aura'],[0,0,0,0,0,1]);self.assertEqual(fees['equipment'],list(m.ZERO));self.assertEqual(b.life,[22,20]);self.assertFalse(b.tapped['source']);self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertEqual(b.objects['blocker']['zone'],'graveyard');self.assertEqual(b.damage.get('source',0),0);self.assertEqual(set(self.o[self.names[m.DANITHA]]['keywords']),{'First strike','Vigilance','Lifelink'})
 def test_familiar_three_historic_categories_and_Flying_receipts(self):
  b=self.board(m.FAMILIAR);fees=self.wallets(b);self.assertEqual(fees['artifact'],[3,0,0,0,0,0]);self.assertEqual(fees['legend'],[0,0,2,0,0,0]);self.assertEqual(fees['saga'],[0,0,0,0,0,2]);self.assertEqual(self.o['History of Benalia']['layout'],'saga');self.assertTrue(any(s[0]=='cast_response' and s[1]=='answer' and s[5]==1 for s in b.steps));self.assertEqual(b.objects['saga']['zone'],'graveyard');self.assertEqual([(s[1],s[5]) for s in b.steps if s[0]=='block'],[('ground',0),('reach',1)]);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.damage['reach'],2)
 def test_oath_ETB_counters_own_only_and_paid_Planeswalker(self):
  b=self.board(m.OATH);self.assertEqual([b.counters[r] for r in ('ally','other','enemy')],[1,1,0]);self.assertEqual(self.wallets(b)['probe'],[0,0,2,0,0,0]);self.assertTrue(any(s[0]=='assert_counter' and s[1]=='enemy' and s[3]=='plus1' and s[5]==0 for s in b.steps));self.assertTrue(any(s[0]=='assert_counter' and s[1]=='probe' and s[3]=='loyalty' and s[5]==3 for s in b.steps))
 def test_independent_predicates_and_colored_floor(self):
  self.assertEqual(m.fee(m.OMEN,self.o['Hill Giant'],0,0,tapped=False),[3,0,0,0,1,0]);self.assertEqual(m.fee(m.OMEN,self.o['Hill Giant'],1,0,tapped=True),[3,0,0,0,1,0]);self.assertEqual(m.fee(m.KEY,self.o['Cloudblazer'],0,0,choice='Artifact'),[3,0,1,0,0,1]);self.assertEqual(m.fee(m.DANITHA,self.o['Jace Beleren'],0,0),[1,0,2,0,0,0]);self.assertEqual(m.fee(m.OATH,self.o['Icy Manipulator'],0,0),[4,0,0,0,0,0])
  for c in m.SOURCES:self.assertEqual(m.fee(c,self.o['Pacifism'],0,0)[5],1)
 def test_witness_drift_and_saga_normalization_are_rejected(self):
  rows=deepcopy(self.rows);rows['Counterspell']['handler']='card_dummy'
  with self.assertRaises(ValueError):m.validate_witnesses(self.o,rows)
  o=deepcopy(self.o);o['History of Benalia']['layout']='normal'
  with self.assertRaises(ValueError):m.validate_witnesses(o,self.rows)
 def test_no_fabricated_state_history_or_availability(self):
  forbidden={'set_life','set_tapped','add_counter','set_card_available','reset_death_history','bind_internal_effect','can_cast'}
  for c in m.SOURCES:self.assertFalse({s[0] for s in self.board(c).steps}&forbidden)
 def test_explicit_control_scope_and_holds(self):
  self.assertEqual(len(m.SOURCES),6);self.assertEqual(sum(map(len,m.VARIANTS.values())),146);self.assertTrue(m.GAPS);self.assertTrue(any('Saga' in x for x in m.GAPS));self.assertTrue(any('AI' in x for x in m.GAPS))
 def test_public_transport_preserves_explicit_normal_Main2_combat_boundary(self):
  homes=m.own_homes()
  for c in (m.OMEN,m.DANITHA,m.FAMILIAR):
   n=self.names[c];d=homes[c]['recipes'][0];case=m.expand(n,c,d,m.spec(d,self.o[n]),m.variants(m.classify(self.o[n],c)),self.rows,self.o)[0];edges=[v for v in case['steps'] if v['op']=='end_combat_step'];self.assertEqual(len(edges),1);self.assertEqual(edges[0],dict(op='end_combat_step',value=0))
 def matrix(self,c,v):return m.trial(c,self.names[c],v,self.rows,self.o)
 def test_new_typed_scope_and_both_actor_matrix_is_exact(self):
  for c in m.SOURCES:
   for name in ('short','wrong_color','opponent','unrelated','removed','countered'):
    self.assertTrue(all(f'{name}_{a}' in m.VARIANTS[c] for a in (0,1)))
  self.assertEqual(len(set(v for v in m.VARIANTS[m.KEY] if v in [f'{t}_{p}' for t in ('creature','enchantment','sorcery','instant') for p in (0,1)])),8)
 def test_all_negative_fee_cases_stop_at_actual_rejected_cast(self):
  for c in m.SOURCES:
   for mode in ('short','wrong_color'):
    for a in (0,1):
     b=self.matrix(c,f'{mode}_{a}');self.assertEqual([s[5] for s in b.steps if s[0]=='cast'][-1],0);self.assertEqual(b.objects['test']['zone'],'hand');self.assertFalse(any(s[0]=='can_cast' for s in b.steps));self.assertEqual(b.steps[-1][0] in ('assert_card','assert_counter','assert_zone_card'),True)
 def test_removed_source_preserves_discount_reject_then_full_payment(self):
  for c in m.SOURCES:
   b=self.matrix(c,'removed_0');self.assertEqual(b.objects['source']['zone'],'hand');self.assertEqual([s[5] for s in b.steps if s[0]=='cast' and s[1]=='test'],[0,1]);self.assertTrue(any(s[0]=='bind_hand_copy' and s[1]=='source' for s in b.steps))
 def test_countered_provider_never_queues_unreached_entry_type_choice(self):
  for c in m.SOURCES:
   b=self.matrix(c,'countered_0');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertTrue(any(s[0]=='cast_response' and s[1]=='answer' for s in b.steps));self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps));self.assertEqual(b.oath_entered,False)
 def test_cloud_five_real_choices_and_intersection(self):
  expected={'creature':0,'enchantment':1,'sorcery':2,'instant':3,'artifact_creature':4,'creature_artifact':0}
  for mode,dialog in expected.items():
   b=self.matrix(m.KEY,mode+'_0');self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[dialog]);self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertEqual(b.pools,[list(m.ZERO),list(m.ZERO)])
 def test_omen_actual_untap_restores_undiscounted_fee(self):
  b=self.matrix(m.OMEN,'untap_restore_0');self.assertFalse(b.tapped['source']);self.assertEqual([s[5] for s in b.steps if s[0]=='cast' and s[1]=='test'],[0,1]);self.assertEqual([s[5] for s in b.steps if s[0]=='advance_scheduled_turn'],[1,0,1,0])
 def test_nonlegendary_stacking_pays_discounted_second_provider_and_test(self):
  for c in (m.KEY,m.FAMILIAR):
   b=self.matrix(c,'stacked_0');fees=self.wallets(b);self.assertEqual(fees['duplicate'][0],2 if c==m.KEY else 3);self.assertEqual(fees['test'],[2,0,0,0,0,0]);self.assertTrue(any(s[0]=='bind_permanent_copy' and s[1]=='duplicate' and s[7]==1 for s in b.steps))
 def test_distinct_providers_combine_without_legend_duplicate(self):
  expected={m.ARBITER:[0,0,1,0,0,1],m.DANITHA:[0,0,0,0,0,1],m.FAMILIAR:[2,0,0,0,0,0],m.OATH:[1,0,0,0,0,2]}
  for c,cost in expected.items():
   b=self.matrix(c,'combined_0');self.assertEqual(self.wallets(b)['test'],cost);self.assertNotEqual(b.objects['secondary']['name'],b.name)
 def test_historic_overlap_is_single_discount_not_one_per_category(self):
  b=self.matrix(m.FAMILIAR,'both_historic_0');self.assertEqual(b.objects['test']['name'],'Memnarch');self.assertEqual(self.wallets(b)['test'],[6,0,0,0,0,0]);self.assertIn('Legendary Artifact Creature',self.o['Memnarch']['type_line'])
 def test_replay_recovers_source_rebinds_new_permanents_and_repeats_Oath_ETB(self):
  for c in m.SOURCES:
   b=self.matrix(c,'replay_0');self.assertEqual(sum(s[0]=='cast' and s[1]=='source' for s in b.steps),2);self.assertTrue(any(s[0]=='bind_hand_copy' and s[1]=='source' for s in b.steps))
   if c!=m.OATH:self.assertTrue(any(s[0]=='bind_permanent_copy' and s[1]=='test2' and s[7]==1 for s in b.steps))
  b=self.matrix(m.OATH,'replay_0');self.assertEqual([b.counters[r] for r in ('ally','other','enemy')],[2,2,0]);self.assertEqual(b.objects['test2']['name'],'Gideon Jura')
 def test_later_and_opponent_creatures_do_not_get_Oath_entry_counters(self):
  for mode in ('late','foe_creature'):
   b=self.matrix(m.OATH,mode+'_0');self.assertEqual(b.counters['test'],0);self.assertEqual(b.counters['ally'],1);self.assertTrue(any(s[0]=='bind_permanent_copy' and s[1]=='test' and s[7]==int(mode=='late') for s in b.steps))
  b=self.matrix(m.OATH,'artifact_excluded_0');self.assertTrue(any(s[0]=='assert_counter' and s[1]=='unaffected_artifact' and s[3]=='plus1' and s[5]==0 for s in b.steps))
 def test_lands_and_actual_response_tax_use_supported_transports(self):
  b=self.matrix(m.ARBITER,'land_0');self.assertEqual(b.objects['test']['name'],'Forest');self.assertTrue(any(s[0]=='play_land' and s[1]=='test' and s[5]==1 for s in b.steps));self.assertNotEqual(b.current,b.owner)
  b=self.matrix(m.ARBITER,'taxed_response_0');self.assertTrue(any(s[0]=='cast_response' and s[1]=='answer' and s[5]==1 for s in b.steps));self.assertEqual(b.objects['test']['zone'],'graveyard');self.assertEqual(b.life,[20,20])
if __name__=='__main__':unittest.main()
