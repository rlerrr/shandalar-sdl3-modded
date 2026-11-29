"""Self-contained ordinary discovery and own-CSVID-home guards."""
from pathlib import Path
from copy import deepcopy
import json,sys,unittest
STAGE=Path(__file__).resolve().parent;ROOT=next(p for p in STAGE.parents if (p/'src/magic/tests/duel/generate_cases.py').exists())
sys.path[:0]=[str(STAGE),str(ROOT/'src/magic/tests/duel')]
import mass_removal_search_riders_recipes as m
ROWS=ORACLE=None
def setUpModule():
 global ROWS,ORACLE
 from generate_cases import registry
 ROWS={r['name']:r for r in registry() if r['kind']!='internal'};ORACLE=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];m.validate_witnesses(ORACLE,ROWS)
def board(c):
 n=next(n for n,r in m.profiles()['sources'].items() if r['registry']['csvid']==c);k,p=m.CONTROLS[c].rsplit('_',1);b=m.Board(c,n,k,int(p),ROWS,ORACLE);b.run();return b
class RemovalSearchControls(unittest.TestCase):
 def test_whole_oracle_exact_and_changed_clause_rejected(self):
  self.assertEqual(set(m.CONTROLS),{13619,14499,11629,17520})
  for n,p in m.profiles()['sources'].items():
   self.assertEqual(p,dict(oracle=ORACLE[n],registry=ROWS[n]));bad=deepcopy(ORACLE[n]);bad['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(bad,p['registry']['csvid'])
 def test_installed_scope_selects_only_own_homes(self):
  from case_files import select_case_files
  homes=select_case_files(STAGE/'data/cases',csvids=sorted(m.CONTROLS));self.assertEqual(len(homes),4)
  for p in homes:
   d=json.loads(p.read_bytes());self.assertIn(d['csvid'],m.CONTROLS);m.spec(d['recipes'][0],ORACLE[d['card']])
 def test_exact_witness_guard_and_all_used_cards_pinned(self):
  pinned=set(m.profiles()['sources'])|set(m.profiles()['witnesses'])
  for c in m.CONTROLS:self.assertTrue({o['name'] for o in board(c).objects.values()}<=pinned)
  bad=deepcopy(ROWS);bad['Forest']['handler']='dummy'
  with self.assertRaises(ValueError):m.validate_witnesses(ORACLE,bad)
 def test_one_real_paid_cast_no_synthetic_removal_or_history(self):
  forbidden={'destroy','set_life','set_counter','spawn_token','bind_internal_effect','can_cast','require_can_cast'}
  for c in m.CONTROLS:
   a,b=board(c),board(c);self.assertEqual((a.setup,a.steps),(b.setup,b.steps));self.assertFalse(forbidden&{s[0] for s in a.steps});self.assertEqual(sum(s[0]=='cast' and s[1]=='source' for s in a.steps),1);self.assertEqual(a.wallet,[[0]*6,[0]*6]);self.assertEqual(a.objects['source']['zone'],'graveyard');self.assertEqual(a.steps[-1],('assert_stack','','','',0,0,0,0,0))
 def test_printed_fees_and_real_chooser_roles(self):
  expected={m.ASHES:[3,0,0,0,1,0],m.WAVE:[5,0,0,2,0,0],m.FINALE:[4,2,0,0,0,0],m.SETTLE:[2,0,0,0,0,2]}
  for c,v in expected.items():
   b=board(c);self.assertEqual(b.cost('source'),v);self.assertEqual({s[4] for s in b.steps if s[0] in ('choose_zone_card','choose_dialog')},{0});self.assertFalse(any(s[0]=='choose_x' for s in b.steps))
 def test_ashes_basic_nonbasic_and_untapped_replacement(self):
  b=board(m.ASHES);self.assertNotIn('Basic',ORACLE["Mishra's Factory"]['type_line']);self.assertIn('Basic',ORACLE['Island']['type_line']);self.assertEqual(b.objects['nonbasic']['zone'],'graveyard');self.assertEqual(b.objects['basic']['zone'],'battlefield');self.assertEqual((b.objects['found']['player'],b.tapped['found']),(0,0));self.assertEqual(b.shuffles,[1,0])
 def test_wave_sacrifices_indestructible_and_all_three_categories(self):
  b=board(m.WAVE);self.assertIn('Indestructible',ORACLE['Darksteel Relic']['keywords']);self.assertTrue(all(b.objects[r]['zone']=='graveyard' for r in ('nonbasic','artifact','enchantment')));self.assertTrue(all(b.objects[r]['zone']=='battlefield' for r in ('basic','survivor')));self.assertEqual(b.tapped['found'],1);self.assertEqual(b.shuffles,[1,0])
 def test_finale_caster_search_opponent_owner_grave_and_one_shuffle(self):
  b=board(m.FINALE);self.assertEqual(b.owner,0);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_zone_card'],[ROWS[n]['csvid'] for n in ('Grizzly Bears','Hill Giant','Armored Cancrix')]);self.assertTrue(all(b.objects[r]['zone']=='graveyard' and b.objects[r]['player']==1 for r in ('found0','found1','found2')));self.assertEqual(b.library[1],['unselected']);self.assertEqual(b.shuffles,[0,1]);self.assertFalse(any(s[0]=='choose_player' for s in b.steps))
 def test_settle_real_attacking_prefix_and_defender_paid_instant(self):
  b=board(m.SETTLE);ops=[s[0] for s in b.steps];self.assertEqual(b.steps[0][4],0);self.assertEqual(b.owner,1);self.assertLess(ops.index('begin_attackers'),ops.index('attack'));self.assertLess(ops.index('finish_attackers'),ops.index('cast'));self.assertEqual([s[5] for s in b.steps if s[0]=='choose_player'],[0]);self.assertEqual(b.objects['attacker']['zone'],'exile');self.assertEqual(b.objects['nonattacker']['zone'],'battlefield');self.assertEqual(b.tapped['found'],1);self.assertEqual(b.shuffles,[1,0])

def matrix(c,k,p):
 n=next(n for n,r in m.profiles()['sources'].items() if r['registry']['csvid']==c);b=m.Board(c,n,k,p,ROWS,ORACLE);b.run();return b
class FullRemovalSearchGuards(unittest.TestCase):
 def test_scope_unique_and_control_models_remain_exact(self):
  self.assertEqual(sum(len(m.variants({'csvid':c})) for c in m.CONTROLS),82)
  for c in m.CONTROLS:
   self.assertEqual(len(m.variants({'csvid':c})),len(set(m.variants({'csvid':c}))));self.assertIsInstance(board(c),m._ControlBoard)
 def test_all_matrix_choices_and_actual_actions_are_bounded(self):
  forbidden={'set_life','destroy','set_counter','spawn_token','bind_internal_effect','can_cast','require_can_cast'}
  for c in m.CONTROLS:
   for v in m.variants({'csvid':c}):
    k,p=v.rsplit('_',1);b=matrix(c,k,int(p));self.assertFalse(forbidden&{s[0] for s in b.steps});self.assertTrue(all(s[4]==0 for s in b.steps if s[0] in ('choose_zone_card','choose_optional_zone','choose_dialog')))
 def test_countered_scenes_queue_no_resolution_search_intents(self):
  for c in m.CONTROLS:
   for p in (0,1):
    b=matrix(c,'countered',p);self.assertEqual([s[1] for s in b.steps if s[0]=='cast_response'],['counter']);self.assertFalse(any(s[0] in ('choose_zone_card','choose_optional_zone','choose_dialog') for s in b.steps));self.assertEqual(b.shuffles,[0,0]);self.assertEqual(b.objects['source']['zone'],'graveyard')
 def test_shortage_uses_all_usable_sources_and_admission_guards(self):
  for c in m.CONTROLS:
   for p in (0,1):
    for k in ('short_color','short_generic'):
     b=matrix(c,k,p);self.assertIn(('cast','source','','',0,0,0,0,0),b.steps);self.assertIn(('require_card','source','','in_hand',0,1,0,0,0),b.steps);self.assertFalse(any(s[0].startswith('choose_') for s in b.steps));self.assertEqual(b.objects['source']['zone'],'hand')
     for ref,o in b.objects.items():
      if o['zone']=='battlefield' and 'Land' in ORACLE[o['name']]['type_line']:self.assertEqual(b.tapped[ref],1)
 def test_destroy_count_indestructible_and_sacrifice_overlap(self):
  for p in (0,1):
   a=matrix(m.ASHES,'indestructible',p);w=matrix(m.WAVE,'artifact_land',p)
   self.assertEqual(a.objects['protected_land']['zone'],'battlefield');self.assertEqual(a.objects['nonbasic']['zone'],'graveyard');self.assertEqual(a.tapped['found'],0);self.assertEqual(w.objects['nonbasic']['name'],'Darksteel Citadel');self.assertEqual(w.objects['nonbasic']['zone'],'graveyard');self.assertEqual(w.tapped['found'],1)
 def test_explicit_decline_and_fewer_basic_cards(self):
  for c in (m.ASHES,m.WAVE):
   for p in (0,1):
    b=matrix(c,'decline',p);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[1]);self.assertFalse(any(s[0]=='choose_zone_card' for s in b.steps));self.assertEqual(b.shuffles,[0,0]);self.assertEqual(b.objects['found']['zone'],'library')
    b=matrix(c,'fewer_basics',p);self.assertEqual(sum(s[0]=='choose_zone_card' for s in b.steps),1);self.assertEqual(len([r for r in ('nonbasic','other_land') if b.objects[r]['zone']=='graveyard']),2);self.assertEqual(b.library[0],[])
 def test_actual_paid_land_borrow_and_owner_controller_replacement(self):
  b=matrix(m.ASHES,'borrowed_land',1);self.assertEqual([s[1] for s in b.steps if s[0]=='cast'],['theft','source']);self.assertEqual(b.owners['nonbasic'],1);self.assertEqual((b.objects['nonbasic']['player'],b.objects['nonbasic']['zone']),(1,'graveyard'));self.assertEqual((b.objects['found']['player'],b.objects['found']['zone']),(0,'battlefield'));self.assertEqual(b.objects['theft']['zone'],'graveyard')
 def test_actual_bounce_then_only_remaining_nonbasic_replacement(self):
  for p in (0,1):
   b=matrix(m.ASHES,'lost_land',p);self.assertEqual(b.objects['nonbasic']['zone'],'hand');self.assertEqual(b.objects['other_land']['zone'],'graveyard');self.assertEqual(sum(s[0]=='choose_zone_card' for s in b.steps),1);self.assertTrue(any(s[0]=='bind_hand' and s[1]=='nonbasic' for s in b.steps))
 def test_finale_zero_up_to_one_short_and_protected_actual_admission(self):
  b=matrix(m.FINALE,'search_none',0);self.assertTrue(any(s[0]=='choose_optional_zone' for s in b.steps));self.assertEqual(b.shuffles,[0,1]);self.assertEqual(len(b.library[1]),4)
  b=matrix(m.FINALE,'one_creature',0);self.assertEqual([s[0] for s in b.steps if s[0] in ('choose_zone_card','choose_optional_zone')],['choose_zone_card','choose_optional_zone']);self.assertEqual(len(b.library[1]),1)
  b=matrix(m.FINALE,'short_library',0);self.assertEqual(len(b.library[1]),0)
  for p in (0,1):
   b=matrix(m.FINALE,'protected_opponent',p);self.assertEqual(b.objects['ward']['player'],1-p);self.assertIn(('cast','source','','',0,0,0,0,0),b.steps);self.assertFalse(any(s[0].startswith('choose_') for s in b.steps))
 def test_settle_vigilance_indestructible_and_late_target_legality(self):
  for p in (0,1):
   b=matrix(m.SETTLE,'vigilant',p);self.assertIn('Vigilance',ORACLE['Serra Angel']['keywords']);self.assertIn(('assert_card','attacker','','tapped',0,0,0,0,0),b.steps);self.assertEqual(b.objects['attacker']['zone'],'exile')
   b=matrix(m.SETTLE,'indestructible',p);self.assertEqual(b.objects['attacker']['zone'],'exile')
   b=matrix(m.SETTLE,'late_shroud',p);self.assertEqual(b.objects['answer']['name'],'Gilded Light');self.assertEqual(b.objects['attacker']['zone'],'battlefield');self.assertEqual(b.objects['found']['zone'],'library');self.assertEqual(b.shuffles,[0,0]);self.assertFalse(any(s[0]=='bind_permanent' and s[1]=='found' for s in b.steps))
 def test_replay_has_two_identical_scene_bodies(self):
  for c in m.CONTROLS:
   b=matrix(c,'replay',0);ops=[s[0] for s in b.steps];self.assertIn('capture',ops);self.assertIn('restore',ops);self.assertEqual(ops.count('cast'),2);self.assertEqual(ops[-1],'assert_recorded_state')

class MeasuredExtraMenuGuard(unittest.TestCase):
 def test_actual_wave_artifact_only_human_menu_acknowledged_by_pass(self):
  self.assertEqual([s[5] for s in matrix(m.WAVE,'artifact_only',0).steps if s[0]=='choose_dialog'],[1])
  self.assertFalse(any(s[0] in ('choose_dialog','choose_zone_card') for s in matrix(m.WAVE,'artifact_only',1).steps))
  for p in (0,1):self.assertEqual(matrix(m.WAVE,'artifact_only',p).shuffles,[0,0])
