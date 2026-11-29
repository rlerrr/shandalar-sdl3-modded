"""Self-contained ordinary discovery checks for private provider controls."""
from pathlib import Path
from copy import deepcopy
import json,sys,unittest
STAGE=Path(__file__).resolve().parent;ROOT=next(p for p in STAGE.parents if (p/'src/magic/tests/duel/generate_cases.py').exists());sys.path[:0]=[str(STAGE),str(ROOT/'src/magic/tests/duel')]
import activated_spell_copy_providers_recipes as m
ROWS=ORACLE=None
def setUpModule():
 global ROWS,ORACLE
 from generate_cases import registry
 ROWS={r['name']:r for r in registry() if r['kind']!='internal'};ORACLE=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];m.validate_witnesses(ORACLE,ROWS)
def board(c):
 n=next(n for n,x in m.profiles()['sources'].items() if x['registry']['csvid']==c);k,p=m.CONTROLS[c].rsplit('_',1);b=m.Board(c,n,k,int(p),ROWS,ORACLE);b.run();return b
class ProviderControlGuards(unittest.TestCase):
 def test_exact_five_normal_primary_records(self):
  self.assertEqual(set(m.CONTROLS),{8078,9825,12358,13483,9432})
  for n,p in m.profiles()['sources'].items():self.assertEqual(p,dict(oracle=ORACLE[n],registry=ROWS[n]));self.assertEqual(p['oracle']['layout'],'normal')
 def test_whole_record_guard_and_explicit_variants(self):
  for c in m.CONTROLS:
   b=board(c);o=deepcopy(ORACLE[b.name]);o['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(o,c)
   o=ORACLE[b.name];d=dict(family=m.FAMILY,version=2,params=m.classify(o,c),oracle_text=o['oracle_text'],variants=[m.CONTROLS[c]]*2)
   with self.assertRaises(ValueError):m.spec(d,o)
 def test_changed_witness_guard(self):
  rows=deepcopy(ROWS);rows['Fugitive Wizard']['csvid']=-1
  with self.assertRaises(ValueError):m.validate_witnesses(ORACLE,rows)
 def test_deterministic_real_paid_action_no_fabricated_state(self):
  for c in m.CONTROLS:
   a,b=board(c),board(c);self.assertEqual((a.setup,a.steps),(b.setup,b.steps));self.assertEqual(sum(s[0]=='cast' and s[1]=='source' for s in a.steps),1);self.assertEqual(sum(s[0]=='activate_response' for s in a.steps),1);self.assertFalse(any(s[0] in ('spawn_token','set_life','set_counter','bind_internal_effect','require_can_cast','can_cast','require_can_activate') for s in a.steps));self.assertEqual(a.wallet,[[0]*6,[0]*6])
 def test_both_seeded_wallets_cleared_before_any_action(self):
  for c in m.CONTROLS:
   b=board(c);first=next(i for i,s in enumerate(b.steps) if s[0]=='cast')
   for p in (0,1):
    for color in range(6):self.assertIn(('set_mana','','','',p,0,0,0,color),b.steps[:first])
 def test_pending_parent_one_before_action_final_zero(self):
  for c in m.CONTROLS:
   b=board(c);i=next(i for i,s in enumerate(b.steps) if s[0]=='announce_spell' and s[1]=='parent');j=next(i for i,s in enumerate(b.steps) if s[0]=='activate_response');self.assertTrue(all(s[5]==1 for s in b.steps[i:j] if s[0]=='assert_stack'));self.assertIn(('assert_stack','','','',0,2,0,0,0),b.steps[j:]);self.assertEqual(b.steps[-1],('assert_stack','','','',0,0,0,0,0))
 def test_no_unoffered_parent_target_only_actual_copy_player(self):
  for c in (m.GUILD,m.SHEEN,m.CHARLATAN):
   b=board(c);self.assertFalse(any(s[0]=='choose_target' for s in b.steps));self.assertEqual(sum(s[0]=='choose_player' for s in b.steps),2)
 def test_actual_fees_from_independent_printed_modes(self):
  for c,cast,action in [(m.GUILD,[0,0,0,0,2,0],[2,0,1,0,0,0]),(m.SHEEN,[1,0,2,0,0,0],[1,0,2,0,0,0]),(m.DUAL,[1,0,0,0,1,0],[0,0,0,0,1,0]),(m.CHARLATAN,[2,0,1,0,0,0],[2,0,1,0,0,0]),(m.TRACER,[1,0,2,0,0,0],[1,0,1,0,0,0])]:
   b=board(c);self.assertEqual(b.cost('source'),cast);self.assertEqual(b.fee(),action)
 def test_sheen_original_and_copy_distinct_controllers_life(self):
  b=board(m.SHEEN);self.assertEqual(b.objects['parent']['player'],1);self.assertEqual([(s[4],s[5]) for s in b.steps if s[0]=='choose_player'],[(1,0),(0,1)]);self.assertEqual(b.life,[18,18]);self.assertEqual(b.objects['parent']['zone'],'graveyard')
 def test_real_maturity_and_aura_host_context(self):
  for c,r in ((m.DUAL,'host'),(m.CHARLATAN,'source')):
   b=board(c);self.assertEqual(sum(s[0]=='advance_turn' for s in b.steps),2);self.assertIn(('require_card',r,'','sick',0,0,0,0,0),b.steps);self.assertIn(('require_card',r,'','tapped',0,1,0,0,0),b.steps)
  b=board(m.DUAL);self.assertEqual([s[1] for s in b.steps if s[0]=='choose_target'],['host']);self.assertEqual(b.tapped['host'],1);self.assertEqual(b.tapped['source'],0)
 def test_two_actual_paid_fresh_wizards_pay_distinct_costs(self):
  b=board(m.TRACER);self.assertEqual([s[1] for s in b.steps if s[0]=='choose_target'],['source','wizard']);self.assertTrue(any(s[0]=='cast' and s[1]=='wizard' for s in b.steps));self.assertIn(('assert_card','source','','sick',0,1,0,0,0),b.steps);self.assertIn(('assert_card','wizard','','sick',0,1,0,0,0),b.steps);self.assertEqual((b.tapped['source'],b.tapped['wizard']),(1,1));self.assertFalse(any(s[0]=='advance_turn' for s in b.steps))
 def test_own_parent_results_and_physical_source_survive(self):
  for c in (m.GUILD,m.DUAL,m.CHARLATAN,m.TRACER):
   b=board(c);self.assertEqual(b.life,[20,16]);self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertEqual(b.objects['parent']['zone'],'graveyard');self.assertEqual(b.objects['source']['player'],0)

def variant(c,k,p=0):
 n=next(n for n,x in m.profiles()['sources'].items() if x['registry']['csvid']==c);b=m.Board(c,n,k,p,ROWS,ORACLE);b.run();return b
class ProviderMatrixGuards(unittest.TestCase):
 def test_exact_one_hundred_matrix_and_no_extra_sources(self):self.assertEqual(sum(len(m.variants({'csvid':c})) for c in m.CONTROLS),100)
 def test_every_board_deterministic_and_physical_actions(self):
  for c in m.MODES:
   for p in (0,1):
    for k in m.MODES[c]:
     a,b=variant(c,k,p),variant(c,k,p);self.assertEqual((a.setup,a.steps),(b.setup,b.steps));self.assertTrue(any(s[0]=='cast' and s[1]=='source' for s in a.steps));self.assertFalse(any(s[0] in ('set_life','set_counter','spawn_token','bind_internal_effect','require_can_activate','can_activate') for s in a.steps))
 def test_guildmage_separate_types_costs_and_mv_two(self):
  b=variant(m.GUILD,'sorcery');self.assertEqual(b.fee(),[2,0,0,0,1,0]);self.assertEqual(b.objects['parent']['name'],'Lava Spike');self.assertEqual(b.life,[20,14]);b=variant(m.GUILD,'mv_two');self.assertEqual(ORACLE[b.objects['parent']['name']]['cmc'],2);self.assertEqual(b.life,[20,14]);b=variant(m.GUILD,'above_mv');self.assertEqual(ORACLE[b.objects['parent']['name']]['cmc'],3);self.assertTrue(b.denied());self.assertEqual(len(b.library[0]),2)
 def test_unique_hybrid_exact_vectors(self):
  for c,k,fee in [(m.GUILD,'hybrid_blue',[0,0,2,0,0,0]),(m.GUILD,'hybrid_mixed',[0,0,1,0,1,0]),(m.SHEEN,'hybrid_red',[1,0,0,0,2,0]),(m.SHEEN,'hybrid_mixed',[1,0,1,0,1,0])]:
   b=variant(c,k);self.assertEqual(b.cost('source'),fee);self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps))
 def test_sheen_target_you_scope_and_original_effect(self):
  self.assertEqual(variant(m.SHEEN,'own_target').life,[18,18]);self.assertEqual(variant(m.SHEEN,'not_you').life,[20,18]);b=variant(m.SHEEN,'creature_target');self.assertEqual(b.objects['victim']['zone'],'graveyard');self.assertEqual(b.life,[20,20]);b=variant(m.SHEEN,'untargeted');self.assertEqual(len(b.library[1]),2);self.assertEqual(b.current,1)
 def test_charlatan_foreign_controller_not_source_controller(self):
  for p in (0,1):
   b=variant(m.CHARLATAN,'foreign',p);self.assertEqual(b.objects['parent']['player'],1-p);self.assertEqual([s[4] for s in b.steps if s[0]=='choose_player'],[1-p,1-p]);self.assertEqual(b.life[p],16);b=variant(m.CHARLATAN,'foreign_draw',p);self.assertEqual(len(b.library[1-p]),0);self.assertEqual(len(b.library[p]),4);self.assertEqual(b.current,1-p);self.assertFalse(any(s[0]=='choose_player' for s in b.steps))
 def test_copied_x_actual_numeric_choice_and_independent_fee(self):
  for p in (0,1):
   b=variant(m.CHARLATAN,'copied_X',p);self.assertEqual(b.cost('parent'),[1,0,0,0,1,0]);self.assertEqual([(s[4],s[5]) for s in b.steps if s[0]=='choose_x'],[(p,1)]);self.assertEqual(b.life[1-p],18);self.assertEqual(b.objects['parent']['name'],'Disintegrate')
 def test_tap_symbol_freshness_and_actual_repeat_denial(self):
  for c,k,r in [(m.DUAL,'fresh_host','host'),(m.CHARLATAN,'fresh_source','source')]:
   b=variant(c,k);self.assertFalse(any(s[0]=='advance_turn' for s in b.steps));self.assertTrue(any(s[0]=='activate_response' and s[5]==0 for s in b.steps));self.assertIn(('require_card',r,'','tapped',0,0,0,0,0),b.steps)
  for c in (m.DUAL,m.CHARLATAN):
   b=variant(c,'repeat_tapped');self.assertEqual([s[5] for s in b.steps if s[0]=='activate_response'],[1,0]);self.assertEqual(b.life,[20,14]);self.assertEqual(b.objects['second']['zone'],'graveyard')
 def test_cost_excludes_enemy_nonwizard_tapped(self):
  for k in ('enemy_wizard','nonwizard','tapped_wizard'):
   b=variant(m.TRACER,k);self.assertTrue(b.denied());self.assertFalse(any(s[0]=='choose_target' for s in b.steps));self.assertEqual(b.life,[20,18]);self.assertEqual(b.wallet[0],b.fee());self.assertEqual(sum(s[0]=='activate_response' and s[5]==0 for s in b.steps),1)
 def test_source_removal_real_priority_paid_untargeted_copy(self):
  for c in (m.GUILD,m.DUAL,m.CHARLATAN,m.TRACER):
   for p in (0,1):
    b=variant(c,'source_removed',p);self.assertEqual(b.objects['parent']['name'],"Night's Whisper");self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.life[p],16);self.assertEqual(len(b.library[p]),0);self.assertTrue(any(s[0]=='choose_priority' and s[1]=='answer' and s[4]==0 for s in b.steps));self.assertFalse(any(s[0]=='cast_response' and s[1]=='answer' for s in b.steps));self.assertEqual(b.wallet,[[0]*6,[0]*6])
 def test_host_return_aura_fate_and_independent_ability(self):
  for p in (0,1):
   b=variant(m.DUAL,'host_removed',p);self.assertEqual(b.objects['host']['zone'],'hand');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.life[p],16);self.assertEqual(len(b.library[p]),0);self.assertTrue(any(s[0]=='bind_hand' and s[1]=='host' and s[4]==p for s in b.steps))
 def test_strong_bounced_target_keeps_copy_retarget_and_original_fizzle(self):
  for p in (0,1):
   b=variant(m.CHARLATAN,'victim_bounced',p);self.assertEqual(b.objects['victim']['zone'],'hand');self.assertEqual(b.life[1-p],18);self.assertEqual(b.objects['answer']['player'],0);self.assertEqual(b.wallet,[[0]*6,[0]*6])
 def test_denied_fee_vectors_not_normalized(self):
  for c in m.CONTROLS:
   b=variant(c,'short_color');self.assertEqual(b.wallet[0],[sum(b.fee()),0,0,0,0,0]);self.assertFalse(any(s[0]=='choose_target' for s in b.steps if s[1] not in ('host',)))
 def test_replay_duplicates_same_real_actions_and_state(self):
  for c in m.CONTROLS:
   b=variant(c,'replay');self.assertEqual([s[0] for s in b.steps if s[0] in ('capture','record_state','ai_roundtrip','restore','assert_recorded_state')],['capture','record_state','ai_roundtrip','restore','assert_recorded_state']);self.assertEqual(sum(s[0]=='cast' and s[1]=='source' for s in b.steps),2)
