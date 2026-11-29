"""Private source guards only; ordinary discovery, no generated archives/runtimes."""
from pathlib import Path
from copy import deepcopy
import json,sys,unittest
STAGE=Path(__file__).resolve().parent
ROOT=next(p for p in STAGE.parents if (p/'src/magic/tests/duel/generate_cases.py').exists())
sys.path[:0]=[str(STAGE),str(ROOT/'src/magic/tests/duel')]
import hand_to_library_transition_spells_recipes as m
ROWS=ORACLE=None
def setUpModule():
 global ROWS,ORACLE
 from generate_cases import registry
 ROWS={r['name']:r for r in registry() if r['kind']!='internal'}
 ORACLE=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards']
 m.validate_witnesses(ORACLE,ROWS)
def board(c):
 n=next(n for n,r in m.profiles()['sources'].items() if r['registry']['csvid']==c)
 b=m.Board(c,n,m.CONTROLS[c].rsplit('_',1)[0],0,ROWS,ORACLE);b.run();return b
class HandLibraryDraftGuards(unittest.TestCase):
 def test_exact_four_whole_normal_cards_and_mutation_rejected(self):
  self.assertEqual(set(m.CONTROLS),{2926,2125,6177,16173})
  for n,p in m.profiles()['sources'].items():
   self.assertEqual(p,dict(oracle=ORACLE[n],registry=ROWS[n]));self.assertEqual(p['oracle']['layout'],'normal')
   bad=deepcopy(ORACLE[n]);bad['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(bad,p['registry']['csvid'])
 def test_explicit_current_draft_variant_guard(self):
  for n,p in m.profiles()['sources'].items():
   c=p['registry']['csvid'];o=ORACLE[n];d=dict(family=m.FAMILY,version=2,oracle_text=o['oracle_text'],params=m.classify(o,c),variants=m.variants({'csvid':c}))
   m.spec(d,o);d['variants']=['invented_1']
   with self.assertRaises(ValueError):m.spec(d,o)
 def test_source_paid_exact_costs_and_wallet_reset(self):
  expected={2926:[2,2,0,0,0,0],2125:[3,0,0,2,0,0],6177:[3,2,0,0,0,0],16173:[2,1,0,0,0,0]}
  for c,fee in expected.items():
   b=board(c);self.assertEqual(b.cost('source'),fee);self.assertEqual(b.wallet,[[0]*6,[0]*6]);self.assertEqual(sum(s[0]=='cast' and s[1]=='source' for s in b.steps),1);self.assertEqual(b.objects['source']['zone'],'graveyard')
 def test_actual_caster_versus_target_chooser_roles(self):
  expected={2926:[0,0],2125:[1,1,1],6177:[0,0],16173:[1]}
  for c,players in expected.items():
   b=board(c);self.assertEqual([s[4] for s in b.steps if s[0]=='choose_zone_card'],players)
   self.assertEqual([s[5] for s in b.steps if s[0]=='choose_player'],[1] if c in (m.MEMORIES,m.GROWTH) else [])
 def test_selected_push_order_and_untouched_suffix(self):
  for c,expected in ((m.MEMORIES,['Mountain','Forest','Mountain','Grizzly Bears']),(m.GROWTH,['Mountain','Island','Forest','Mountain','Grizzly Bears']),(m.QUESTIONS,['Island','Mountain','Grizzly Bears'])):
   b=board(c);self.assertEqual([b.objects[r]['name'] for r in b.library[1]],expected);self.assertEqual([b.objects[r]['name'] for r in b.library[0]],['Island','Forest']);self.assertEqual(b.shuffles,[0,0])
 def test_exchange_search_identity_shuffle_not_fixed_order(self):
  b=board(m.GAMES);self.assertEqual({b.objects[r]['name'] for r in b.selected},{'Grizzly Bears','Forest'});self.assertTrue(all(b.objects[r]['zone']=='hand' and b.owners[r]==1 for r in b.selected));self.assertEqual(sorted(b.objects[r]['name'] for r in b.library[1]),['Island','Mountain']);self.assertEqual(b.shuffles,[0,1]);self.assertEqual(b.ordered,[True,False]);self.assertEqual([s[1] for s in b.steps if s[0]=='bind_hand'],b.selected)
 def test_life_loss_is_exact_independent_rider(self):
  for c in m.CONTROLS:self.assertEqual(board(c).life,[20,17] if c==m.QUESTIONS else [20,20])
 def test_no_synthetic_history_or_direct_zone_move_actions(self):
  forbidden={'set_life','set_counter','spawn_token','bind_internal_effect','destroy','play_land','can_cast','require_can_cast','turn_history','advance_turn'}
  for c in m.CONTROLS:
   a,b=board(c),board(c);self.assertEqual((a.setup,a.steps),(b.setup,b.steps));self.assertFalse(forbidden & {s[0] for s in a.steps});self.assertEqual(sum(s[0]=='turn' for s in a.steps),1);self.assertEqual(a.steps[-1],('assert_stack','','','',0,0,0,0,0));self.assertEqual([s[0] for s in a.steps].count('resolve'),1)

def variant(c,k,p=0):
 n=next(n for n,r in m.profiles()['sources'].items() if r['registry']['csvid']==c);b=m.Board(c,n,k,p,ROWS,ORACLE);b.run();return b
class HandLibraryMatrixGuards(unittest.TestCase):
 def test_exact99_deterministic_supported_cases(self):
  self.assertEqual(sum(len(m.variants({'csvid':c})) for c in m.CONTROLS),99)
  for c in m.CONTROLS:
   for p in (0,1):
    for k in m.MODES[c][p]:
     a,b=variant(c,k,p),variant(c,k,p);self.assertEqual((a.setup,a.steps),(b.setup,b.steps));self.assertEqual(a.steps[0],('turn','','','',p,0,0,0,0));self.assertFalse({'set_life','destroy','spawn_token','bind_internal_effect','can_cast'} & {s[0] for s in a.steps})
 def test_hand_shortage_is_available_quantity_not_target_restriction(self):
  for c in (m.MEMORIES,m.GROWTH,m.QUESTIONS):
   for p in (0,1):
    for k,n in (('one',1),('empty',0)):
     b=variant(c,k,p);self.assertEqual(len(b.selected),n);self.assertEqual(sum(s[0]=='choose_zone_card' for s in b.steps),n);self.assertTrue(all(b.objects[r]['zone']=='library' for r in b.selected));self.assertEqual(b.life[p],20);self.assertEqual(b.life[1-p],17 if c==m.QUESTIONS else 20)
 def test_self_target_selection_excludes_real_pending_source(self):
  for c in (m.MEMORIES,m.GROWTH):
   for p in (0,1):
    b=variant(c,'self',p);self.assertEqual(b.target,p);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_player'],[p]);self.assertNotIn('source',b.selected);self.assertTrue(all(b.owners[r]==p for r in b.selected));self.assertEqual([s[4] for s in b.steps if s[0]=='choose_zone_card'],[p]*len(b.selected))
 def test_counter_and_actual_late_shroud_queue_no_effect_selections(self):
  for c in m.CONTROLS:
   for p in (0,1):
    for k,r in (('countered','counter'),('late_shroud','shield')):
     b=variant(c,k,p);self.assertFalse(any(s[0]=='choose_zone_card' for s in b.steps));self.assertEqual([s[1] for s in b.steps if s[0]=='cast_response'],[r]);self.assertIn(('assert_stack','','','',0,2,0,0,0),b.steps);self.assertEqual(b.life,[20,20]);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects[r]['zone'],'graveyard')
 def test_failed_admission_is_clean_no_queued_choice_and_no_usable_land(self):
  for c in m.CONTROLS:
   for p in (0,1):
    for k in ('short_generic','wrong_color','protected'):
     b=variant(c,k,p);self.assertFalse(any(s[0] in ('choose_player','choose_zone_card','resolve') for s in b.steps));self.assertEqual([s[5] for s in b.steps if s[0]=='cast'],[0]);self.assertEqual(b.objects['source']['zone'],'hand');self.assertFalse(any(o['zone']=='battlefield' and 'Land' in ORACLE[o['name']]['type_line'] for o in b.objects.values()))
     if k=='protected':self.assertEqual(sum(o['name']=='Ivory Mask' for o in b.objects.values()),2 if c in (m.MEMORIES,m.GROWTH) else 1)
 def test_head_games_card_conservation_and_AI_homogeneity(self):
  self.assertNotIn('choose_other',m.MODES[m.GAMES][1])
  for p in (0,1):
   for k in ('exchange','one','empty','three_hand','short_library'):
    b=variant(m.GAMES,k,p);hand=[r for r in b.objects if r.startswith('hand')];self.assertEqual(len(b.selected),len(hand));self.assertEqual(b.shuffles[1-p],1);self.assertFalse(b.ordered[1-p]);self.assertEqual(sum(o['zone']=='hand' and o['player']==1-p for o in b.objects.values()),len(hand))
    if p==1:self.assertEqual({o['name'] for r,o in b.objects.items() if r.startswith('hand') or r.startswith(f'deck{1-p}_')},{'Forest'})
    if k=='short_library':self.assertEqual(b.library[1-p],[])
 def test_snapshot_replay_contains_two_real_paid_attempts(self):
  for c in m.CONTROLS:
   for p in (0,1):
    b=variant(c,'replay',p);self.assertEqual([s[0] for s in b.steps if s[0] in ('capture','record_state','ai_roundtrip','restore','assert_recorded_state')],['capture','record_state','ai_roundtrip','restore','assert_recorded_state']);self.assertEqual(sum(s[0]=='cast' and s[1]=='source' for s in b.steps),2)
