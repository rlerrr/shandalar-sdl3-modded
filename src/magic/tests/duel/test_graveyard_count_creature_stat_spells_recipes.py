"""Self-contained source/fixture guards; select only own homes in full tree."""
from pathlib import Path
from copy import deepcopy
import json,sys,unittest
STAGE=Path(__file__).resolve().parent;ROOT=next(p for p in STAGE.parents if (p/'src/magic/tests/duel/generate_cases.py').exists())
sys.path[:0]=[str(STAGE),str(ROOT/'src/magic/tests/duel')]
import graveyard_count_creature_stat_spells_recipes as m
ROWS=ORACLE=None
def setUpModule():
 global ROWS,ORACLE
 from generate_cases import registry
 ROWS={r['name']:r for r in registry() if r['kind']!='internal'};ORACLE=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];m.validate_witnesses(ORACLE,ROWS)
def board(c):
 n=next(n for n,r in m.profiles()['sources'].items() if r['registry']['csvid']==c);k,p=m.CONTROLS[c].rsplit('_',1);b=m.Board(c,n,k,int(p),ROWS,ORACLE);b.run();return b
class GraveyardStatControls(unittest.TestCase):
 def test_exact_whole_oracle_and_changed_clause_rejected(self):
  self.assertEqual(set(m.CONTROLS),{5625,8399,8446,2617})
  for n,p in m.profiles()['sources'].items():
   self.assertEqual(p,dict(oracle=ORACLE[n],registry=ROWS[n]));bad=deepcopy(ORACLE[n]);bad['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(bad,p['registry']['csvid'])
 def test_self_contained_own_csvid_home_discovery(self):
  from case_files import select_case_files
  homes=select_case_files(STAGE/'data/cases',csvids=sorted(m.CONTROLS));self.assertEqual(len(homes),4)
  for p in homes:
   d=json.loads(p.read_bytes());self.assertIn(d['csvid'],m.CONTROLS);m.spec(d['recipes'][0],ORACLE[d['card']])
 def test_all_witness_records_pinned_and_bad_native_identity_rejected(self):
  pinned=set(m.profiles()['sources'])|set(m.profiles()['witnesses'])
  for c in m.CONTROLS:self.assertTrue({o['name'] for o in board(c).objects.values()}<=pinned)
  bad=deepcopy(ROWS);bad['Wolf']['csvid']=-1
  with self.assertRaises(ValueError):m.validate_witnesses(ORACLE,bad)
 def test_paid_actions_no_synthetic_census_effect_or_token(self):
  forbidden={'set_life','destroy','set_counter','spawn_token','bind_internal_effect','can_cast','require_can_cast'}
  fees={m.BURST:[1,0,0,1,0,0],m.CRY:[1,0,0,0,0,1],m.CALL:[2,0,0,1,0,0],m.SHRIEK:[0,1,0,0,0,0]}
  for c,fee in fees.items():
   a,b=board(c),board(c);self.assertEqual((a.setup,a.steps),(b.setup,b.steps));self.assertFalse(forbidden&{s[0] for s in a.steps});self.assertEqual(a.cost('source'),fee);self.assertEqual(sum(s[0]=='cast' and s[1]=='source' for s in a.steps),1);self.assertEqual(a.wallet,[[0]*6,[0]*6]);self.assertEqual(a.objects['source']['zone'],'graveyard')
 def test_burst_both_named_graves_snapshot_and_real_cleanup(self):
  b=board(m.BURST);self.assertEqual([x[1:4] for x in b.setup if x[0] in ('grave_own','grave_enemy')],[(0,3,5625),(1,3,5625)]);self.assertIn(('assert_card','target','','power',0,7,0,0,0),b.steps);self.assertEqual(sum(s[0]=='cleanup' for s in b.steps),1);self.assertIn(('assert_card','target','','power',0,2,0,0,0),b.steps)
 def test_cry_team_only_snapshot_excludes_new_source_grave(self):
  b=board(m.CRY);self.assertIn(('assert_card','target','','power',0,5,0,0,0),b.steps);self.assertIn(('assert_card','own_second','','toughness',0,6,0,0,0),b.steps);self.assertIn(('assert_card','enemy','','power',0,2,0,0,0),b.steps);self.assertFalse(any(s[0]=='choose_target' for s in b.steps))
 def test_real_wolf_source_base_override_not_generic_template(self):
  b=board(m.CALL);self.assertFalse(any(x[3]==18856 for x in b.setup));self.assertEqual(ROWS['Wolf']['csvid'],18856);self.assertEqual(ORACLE['Wolf']['layout'],'token');self.assertIn('1/1 green Wolf',ORACLE['Sound the Call']['oracle_text']);self.assertEqual(ORACLE['Wolf']['power'],'2');self.assertIn(('bind_permanent','wolf','','',0,18856,0,-1,0),b.steps);self.assertIn(('assert_card','wolf','','power',0,4,0,0,0),b.steps)
 def test_wolf_actual_color_token_subtype_and_survives_cleanup(self):
  b=board(m.CALL)
  for prop,val in [('token',1),('color',8),('subtype_Wolf',1)]:self.assertIn(('assert_matching_permanents','','',prop,0,val,0,18856,0),b.steps)
  last_cleanup=next(i for i,s in enumerate(b.steps) if s[0]=='cleanup');self.assertTrue(any(s==('assert_card','wolf','','power',0,4,0,0,0) for s in b.steps[last_cleanup:]));self.assertEqual(b.objects['wolf']['zone'],'battlefield')
 def test_soulshriek_own_creature_count_power_only_and_actual_next_end(self):
  b=board(m.SHRIEK);self.assertIn(('assert_card','target','','power',0,4,0,0,0),b.steps);self.assertIn(('assert_card','target','','toughness',0,2,0,0,0),b.steps);end=next(i for i,s in enumerate(b.steps) if s[0]=='advance_turn');self.assertEqual(b.objects['target']['zone'],'graveyard');self.assertFalse(any(s[0]=='assert_card' and s[1]=='target' for s in b.steps[end:]));self.assertFalse(any(s[0]=='cleanup' for s in b.steps))

def matrix(c,k,p=0,run=True):
 n=next(n for n,r in m.profiles()['sources'].items() if r['registry']['csvid']==c);b=m.Board(c,n,k,p,ROWS,ORACLE)
 if run:b.run()
 return b
class FullGraveyardStatGuards(unittest.TestCase):
 def test_unique_full_scope_and_no_generic_shortage_for_black_only_cost(self):
  self.assertEqual(sum(len(m.variants({'csvid':c})) for c in m.CONTROLS),64)
  for c in m.CONTROLS:self.assertEqual(len(m.variants({'csvid':c})),len(set(m.variants({'csvid':c}))));self.assertIn('zero_count_1',m.variants({'csvid':c}))
  self.assertNotIn('short_generic_0',m.variants({'csvid':m.SHRIEK}))
 def test_all_generated_actions_witnesses_and_public_mandatory_actor1(self):
  pinned=set(m.profiles()['sources'])|set(m.profiles()['witnesses']);forbidden={'destroy','set_life','set_counter','spawn_token','bind_internal_effect','can_cast','require_can_cast'}
  for c in m.CONTROLS:
   for v in m.variants({'csvid':c}):
    k,p=v.rsplit('_',1);b=matrix(c,k,int(p));self.assertTrue({o['name'] for o in b.objects.values()}<=pinned);self.assertFalse(forbidden&{s[0] for s in b.steps});self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps))
 def test_own_opponent_and_wrong_zone_census_independent_of_effect(self):
  for c in m.CONTROLS:
   self.assertEqual(matrix(c,'zero_count',run=False).census(),0);self.assertEqual(matrix(c,'wrong_zones',run=False).census(),0);self.assertEqual(matrix(c,'own_only',run=False).census(),2);self.assertEqual(matrix(c,'foe_only',run=False).census(),0 if c==m.SHRIEK else 2)
  b=matrix(m.BURST,'farmhand_alias',run=False);self.assertEqual(b.census(),2);self.assertIn('count it as a card named Muscle Burst',ORACLE['Diligent Farmhand']['oracle_text'])
 def test_real_reclaim_and_death_before_after_snapshot_boundaries(self):
  for c in m.CONTROLS:
   a=matrix(c,'count_before');b=matrix(c,'count_after')
   self.assertEqual([s[1] for s in a.steps if s[0]=='cast_response'],['answer']);self.assertEqual([s[1] for s in b.steps if s[0]=='cast'],['source','answer'])
   if c!=m.SHRIEK:self.assertEqual(a.library[0][0],'grave_own0');self.assertEqual(b.library[0][0],'grave_own0')
   else:self.assertEqual(a.objects['donor']['zone'],'graveyard');self.assertEqual(b.objects['donor']['zone'],'graveyard')
  self.assertIn(('assert_card','target','','power',0,6,0,0,0),matrix(m.BURST,'count_before').steps);self.assertIn(('assert_card','target','','power',0,7,0,0,0),matrix(m.BURST,'count_after').steps)
 def test_countered_and_bounced_leave_no_token_pump_or_delayed_sacrifice(self):
  for c in m.CONTROLS:
   b=matrix(c,'countered');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual([s[1] for s in b.steps if s[0]=='cast_response'],['counter'])
   if c==m.SHRIEK:self.assertEqual(b.objects['target']['zone'],'battlefield')
   if c==m.CALL:self.assertFalse(any(o['name']=='Wolf' for o in b.objects.values()))
  for c in (m.BURST,m.SHRIEK):
   b=matrix(c,'target_bounced');self.assertEqual(b.objects['target']['zone'],'hand');self.assertTrue(any(s[0]=='bind_hand' and s[1]=='target' for s in b.steps))
 def test_team_snapshot_affected_set_does_not_include_later_creature(self):
  b=matrix(m.CRY,'late_creature');self.assertEqual([s[1] for s in b.steps if s[0]=='cast'],['source','later']);self.assertNotIn('later',b.affected);self.assertIn(('assert_card','later','','power',0,2,0,0,0),b.steps)
  b=matrix(m.CRY,'shroud_team');self.assertIn('Shroud',ORACLE['Deadly Insect']['keywords']);self.assertFalse(any(s[0]=='choose_target' for s in b.steps))
 def test_actual_wolf_repeat_no_ordinal_guess_and_real_death_ceases(self):
  b=matrix(m.CALL,'repeat');self.assertEqual([s[1] for s in b.steps if s[0]=='cast'],['source','second']);self.assertEqual(sum(s[0]=='bind_permanent' and s[5]==18856 for s in b.steps),1);self.assertIn(('assert_matching_permanents','','','power',0,5,0,18856,0),b.steps)
  b=matrix(m.CALL,'token_destroyed');self.assertFalse(any(o['name']=='Wolf' for o in b.objects.values()));self.assertIn(('assert_zone_multiplicity','','','',0,0,3,18856,0),b.steps)
 def test_real_elixir_and_crypt_change_continuous_grave_census(self):
  b=matrix(m.CALL,'elixir_recycle');self.assertEqual(b.life,[25,20]);self.assertEqual(b.objects['elixir']['zone'],'library');self.assertEqual(b.shuffles,[1,0]);self.assertEqual(b.census(),1);self.assertIn(('assert_matching_permanents','','','power',0,2,0,18856,0),b.steps);self.assertIn(('activate','elixir','','',0,1,0,0,0),b.steps)
  b=matrix(m.CALL,'foe_grave_exiled');self.assertEqual(b.objects['grave_enemy0']['zone'],'exile');self.assertEqual(b.objects['crypt']['zone'],'graveyard');self.assertEqual(b.census(),2);self.assertIn(('choose_player','','','',0,1,0,0,0),b.steps)
 def test_soul_zero_still_sacrifices_foreign_target_denial_and_borrowed_owner(self):
  b=matrix(m.SHRIEK,'zero_count');self.assertIn(('assert_card','target','','power',0,2,0,0,0),b.steps);self.assertEqual(b.objects['target']['zone'],'graveyard')
  b=matrix(m.SHRIEK,'foreign_only');self.assertIn(('cast','source','','',0,0,0,0,0),b.steps);self.assertEqual(b.objects['source']['zone'],'hand')
  b=matrix(m.SHRIEK,'borrowed_target');self.assertEqual(b.owners['target'],1);self.assertEqual((b.objects['target']['player'],b.objects['target']['zone']),(1,'graveyard'));self.assertEqual(b.objects['theft']['zone'],'graveyard');self.assertEqual([s[1] for s in b.steps if s[0]=='cast'],['theft','source'])
 def test_buffer_receipt_before_explicit_end_pool_clear_and_replay(self):
  for c in m.CONTROLS:
   b=matrix(c,'buffer');self.assertEqual(b.wallet,[[0]*6,[0]*6]);self.assertTrue(any(s[0]=='assert_mana' and s[4:6]==(0,1) and s[8]==0 for s in b.steps));b=matrix(c,'replay');ops=[s[0] for s in b.steps];self.assertEqual(ops.count('cast'),2);self.assertIn('capture',ops);self.assertIn('restore',ops);self.assertEqual(ops[-1],'assert_recorded_state')
