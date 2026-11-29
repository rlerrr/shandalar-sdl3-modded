"""Self-contained ordinary-discovery and own-CSVID guards for four controls."""
from pathlib import Path
from copy import deepcopy
import json,sys,unittest
STAGE=Path(__file__).resolve().parent;ROOT=next(p for p in STAGE.parents if (p/'src/magic/tests/duel/generate_cases.py').exists())
sys.path[:0]=[str(STAGE),str(ROOT/'src/magic/tests/duel')]
import named_planeswalker_companion_search_spells_recipes as m
ROWS=ORACLE=None
def setUpModule():
 global ROWS,ORACLE
 from generate_cases import registry
 ROWS={r['name']:r for r in registry() if r['kind']!='internal'};ORACLE=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];m.validate_witnesses(ORACLE,ROWS)
def board(c):
 n=next(n for n,r in m.profiles()['sources'].items() if r['registry']['csvid']==c);k,p=m.CONTROLS[c].rsplit('_',1);b=m.Board(c,n,k,int(p),ROWS,ORACLE);b.run();return b
class CompanionControls(unittest.TestCase):
 def test_complete_whole_sources_exact_and_changed_clause_rejected(self):
  self.assertEqual(set(m.CONTROLS),{16433,16563,16810,16959})
  for n,p in m.profiles()['sources'].items():
   self.assertEqual(p,dict(oracle=ORACLE[n],registry=ROWS[n]));bad=deepcopy(ORACLE[n]);bad['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(bad,p['registry']['csvid'])
 def test_scope_selects_own_homes_in_installed_full_tree(self):
  from case_files import select_case_files
  homes=select_case_files(STAGE/'data/cases',csvids=sorted(m.CONTROLS));self.assertEqual(len(homes),4)
  for p in homes:
   d=json.loads(p.read_bytes());self.assertIn(d['csvid'],m.CONTROLS);m.spec(d['recipes'][0],ORACLE[d['card']])
 def test_actual_witnesses_all_exactly_pinned(self):
  pinned=set(m.profiles()['sources'])|set(m.profiles()['witnesses'])
  for c in m.CONTROLS:self.assertTrue({o['name'] for o in board(c).objects.values()}<=pinned)
  bad=deepcopy(ROWS);bad['Chandra, Pyrogenius']['csvid']=-1
  with self.assertRaises(ValueError):m.validate_witnesses(ORACLE,bad)
 def test_one_real_paid_source_and_no_fabricated_primary_effect(self):
  forbidden={'set_life','destroy','set_counter','spawn_token','bind_internal_effect','can_cast','require_can_cast'}
  for c in m.CONTROLS:
   a,b=board(c),board(c);self.assertEqual((a.setup,a.steps),(b.setup,b.steps));self.assertFalse(forbidden&{s[0] for s in a.steps});self.assertEqual(sum(s[0]=='cast' and s[1]=='source' for s in a.steps),1);self.assertEqual(a.steps[0][4],0);self.assertEqual(a.wallet,[[0]*6,[0]*6]);self.assertEqual(a.objects['source']['zone'],'graveyard');self.assertEqual(a.steps[-1],('assert_stack','','','',0,0,0,0,0))
 def test_exact_printed_fees(self):
  expected={m.COMBUSTION:[4,0,0,0,1,0],m.CRESCENDO:[3,0,0,1,0,0],m.BETRAYAL:[3,1,1,0,0,0],m.INFLUENCE:[4,2,0,0,0,0]}
  for c,fee in expected.items():self.assertEqual(board(c).cost('source'),fee)
 def test_real_named_library_selectors_and_hand_rebinding(self):
  expected={m.COMBUSTION:16315,m.CRESCENDO:16461,m.BETRAYAL:16813,m.INFLUENCE:16961}
  for c,id in expected.items():
   b=board(c);self.assertEqual(ROWS[m.COMPANIONS[c]]['csvid'],id);self.assertTrue(any(s[0]=='choose_zone_card' and s[4]==0 and s[5]==id for s in b.steps));self.assertTrue(any(s[0]=='bind_hand' and s[1]=='named' and s[5]==id for s in b.steps));self.assertEqual(b.objects['named']['zone'],'hand');self.assertEqual(b.shuffles,[1,0]);self.assertFalse(any(s[0]=='choose_optional_zone' for s in b.steps))
 def test_six_damage_toughness_seven_and_actual_optional_menu(self):
  b=board(m.COMBUSTION);self.assertEqual((ORACLE['Looming Altisaur']['power'],ORACLE['Looming Altisaur']['toughness']),('1','7'));self.assertEqual(b.objects['victim']['zone'],'battlefield');self.assertIn(('assert_card','victim','','damage',0,6,0,0,0),b.steps);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[0])
 def test_tapped_basic_then_named_nissa_and_one_final_shuffle(self):
  b=board(m.CRESCENDO);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_zone_card'],[91,16461]);self.assertEqual((b.objects['basic']['zone'],b.tapped['basic']),('battlefield',1));self.assertEqual(b.library[0],['remaining']);self.assertEqual(b.shuffles,[1,0])
 def test_destroy_primary_and_opponent_counter_scope(self):
  b=board(m.BETRAYAL);self.assertEqual((b.objects['victim']['player'],b.objects['victim']['zone']),(1,'graveyard'));self.assertEqual([s[1] for s in b.steps if s[0]=='choose_target'],['victim'])
  b=board(m.INFLUENCE);self.assertFalse(any(s[0]=='choose_target' for s in b.steps));self.assertIn(('assert_card','victim','','minus1_counters',0,1,0,0,0),b.steps);self.assertIn(('assert_card','own','','minus1_counters',0,0,0,0,0),b.steps);self.assertIn(('assert_card','noncreature','','minus1_counters',0,0,0,0,0),b.steps)

def matrix(c,k,p=0):
 n=next(n for n,r in m.profiles()['sources'].items() if r['registry']['csvid']==c);b=m.Board(c,n,k,p,ROWS,ORACLE);b.run();return b
class FullCompanionGuards(unittest.TestCase):
 def test_supported_scope_and_unique_variants(self):
  self.assertEqual(sum(len(m.variants({'csvid':c})) for c in m.CONTROLS),69)
  for c in m.CONTROLS:self.assertEqual(len(m.variants({'csvid':c})),len(set(m.variants({'csvid':c}))))
 def test_all_matrix_witnesses_pinned_and_no_synthetic_effect(self):
  pinned=set(m.profiles()['sources'])|set(m.profiles()['witnesses']);forbidden={'set_life','destroy','set_counter','spawn_token','bind_internal_effect','can_cast','require_can_cast'}
  for c in m.CONTROLS:
   for v in m.variants({'csvid':c}):
    k,p=v.rsplit('_',1);b=matrix(c,k,int(p));self.assertTrue({o['name'] for o in b.objects.values()}<=pinned);self.assertFalse(forbidden&{s[0] for s in b.steps});self.assertTrue(all(s[4]==0 for s in b.steps if s[0] in ('choose_zone_card','choose_optional_zone','choose_dialog')))
 def test_real_counter_no_resolution_inputs_and_short_fee_guards(self):
  for c in m.CONTROLS:
   for p in (0,1):
    b=matrix(c,'countered',p);self.assertFalse(any(s[0] in ('choose_zone_card','choose_optional_zone','choose_dialog') for s in b.steps));self.assertEqual(b.shuffles,[0,0]);self.assertEqual([s[1] for s in b.steps if s[0]=='cast_response'],['counter'])
    for k in ('short_color','short_generic'):
     b=matrix(c,k,p);self.assertIn(('cast','source','','',0,0,0,0,0),b.steps);self.assertIn(('require_card','source','','in_hand',0,1,0,0,0),b.steps);self.assertFalse(any(s[0].startswith('choose_') for s in b.steps));self.assertEqual(b.objects['source']['zone'],'hand')
 def test_named_filter_is_read_only_and_never_selects_wrong_card(self):
  for c in m.CONTROLS:
   b=matrix(c,'named_filter');self.assertTrue(any(s[0]=='observe_search_filters' and s[5]==1 for s in b.steps));self.assertEqual([s[5] for s in b.steps if s[0]=='choose_zone_card'],([91] if c==m.CRESCENDO else [])+[ROWS[m.COMPANIONS[c]]['csvid']]);self.assertEqual(sum(s[0]=='assert_offered_legal_card' and s[5]==0 for s in b.steps),2);self.assertEqual(b.objects['wrong_name']['zone'],'library');self.assertEqual(b.objects['wrong_type']['zone'],'library')
 def test_actual_library_search_then_grave_is_not_grave_only_zero_shuffle(self):
  for c in (m.COMBUSTION,m.INFLUENCE):
   b=matrix(c,'grave_after_library');self.assertEqual([s[0] for s in b.steps if s[0] in ('choose_optional_zone','choose_zone_card')],['choose_optional_zone','choose_zone_card']);self.assertEqual(b.objects['named']['zone'],'hand');self.assertEqual(b.shuffles,[1,0])
  b=matrix(m.BETRAYAL,'grave_first');self.assertEqual(b.shuffles,[0,0]);self.assertFalse(any(s[0]=='choose_optional_zone' for s in b.steps))
  b=matrix(m.BETRAYAL,'grave_cancel_library');self.assertEqual(b.objects['grave_duplicate']['zone'],'graveyard');self.assertEqual(b.shuffles,[1,0])
 def test_explicit_chandra_decline_is_distinct_from_failed_entered_search(self):
  b=matrix(m.COMBUSTION,'decline');self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[1]);self.assertFalse(any(s[0] in ('choose_zone_card','choose_optional_zone') for s in b.steps));self.assertEqual(b.shuffles,[0,0]);self.assertEqual(b.objects['named']['zone'],'library')
  for c in m.CONTROLS:
   b=matrix(c,'search_none');self.assertEqual(b.shuffles,[1,0]);self.assertTrue(any(s[0]=='choose_optional_zone' for s in b.steps));self.assertFalse(any(s[0]=='bind_hand' and s[1]=='named' for s in b.steps))
 def test_actual_damage_destroy_and_target_loss_avoid_dead_ref_observers(self):
  b=matrix(m.COMBUSTION,'lethal');self.assertEqual(b.objects['victim']['zone'],'graveyard');self.assertFalse(any(s[0]=='assert_card' and s[1]=='victim' and s[3]=='damage' and s[5]==6 for s in b.steps))
  for c in (m.COMBUSTION,m.BETRAYAL):
   b=matrix(c,'indestructible');self.assertEqual(b.objects['victim']['zone'],'battlefield');self.assertEqual(b.objects['named']['zone'],'hand')
   b=matrix(c,'target_bounced');self.assertEqual(b.objects['victim']['zone'],'hand');self.assertEqual(b.objects['named']['zone'],'library');self.assertFalse(any(s[0] in ('choose_zone_card','choose_dialog') for s in b.steps));self.assertEqual(b.shuffles,[0,0])
 def test_real_controller_transfer_and_zero_toughness_physical_death(self):
  b=matrix(m.INFLUENCE,'borrowed_creature');self.assertEqual([s[1] for s in b.steps if s[0]=='cast'],['theft','source']);self.assertEqual(b.owners['victim'],1);self.assertEqual(b.objects['victim']['player'],0);self.assertEqual(b.foes,['second_foe']);self.assertIn(('assert_card','victim','','minus1_counters',0,0,0,0,0),b.steps)
  for k in ('zero_toughness','shroud_foe'):
   b=matrix(m.INFLUENCE,k);self.assertEqual(b.objects['victim']['zone'],'graveyard');self.assertFalse(any(s[0]=='assert_card' and s[1]=='victim' and s[3]=='minus1_counters' for s in b.steps))
 def test_missing_basic_and_final_empty_library_do_not_invent_grave_intent(self):
  b=matrix(m.CRESCENDO,'missing_basic');self.assertNotIn('basic',b.objects);self.assertEqual([s[0] for s in b.steps if s[0] in ('choose_optional_zone','choose_zone_card')],['choose_optional_zone','choose_zone_card']);self.assertEqual(b.objects['named']['zone'],'hand')
  b=matrix(m.CRESCENDO,'last_basic');self.assertEqual(b.library[0],[]);self.assertEqual(b.tapped['basic'],1)
 def test_buffer_printed_fee_and_exact_replay(self):
  for c in m.CONTROLS:
   b=matrix(c,'buffer');self.assertEqual(b.wallet[0],[1,0,0,0,0,0]);b=matrix(c,'replay');ops=[s[0] for s in b.steps];self.assertEqual(ops.count('cast'),2);self.assertIn('capture',ops);self.assertIn('restore',ops);self.assertEqual(ops[-1],'assert_recorded_state')
