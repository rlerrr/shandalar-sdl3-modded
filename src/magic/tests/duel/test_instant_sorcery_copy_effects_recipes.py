"""Self-contained normal discovery guards for paid copy-spell controls."""
from pathlib import Path
from copy import deepcopy
import json,sys,unittest
S=Path(__file__).resolve().parent;R=next(p for p in S.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(S),str(R/'src/magic/tests/duel')]
import instant_sorcery_copy_effects_recipes as m
ROWS=ORACLE=None
def setUpModule():
 global ROWS,ORACLE
 from generate_cases import registry
 ROWS={r['name']:r for r in registry() if r['kind']!='internal'};ORACLE=json.loads((R/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];m.validate_witnesses(ORACLE,ROWS)
def board(c,p=0,mode=None):
 n=next(n for n,x in m.profiles()['sources'].items() if x['registry']['csvid']==c);b=m.Board(c,n,mode or m.MODES[c][p][0],p,ROWS,ORACLE);b.run();return b
class CopyControlGuards(unittest.TestCase):
 def test_five_whole_normal_sources_seven_controls_no_follower(self):
  self.assertEqual(set(m.MODES),{92,1271,11167,14058,18580,18908});self.assertGreater(sum(len(m.variants({'csvid':c})) for c in m.MODES),90);self.assertEqual(m.profiles()['sources']['Reverberate']['registry']['handler'],m.profiles()['sources']['Twincast']['registry']['handler'])
  for n,x in m.profiles()['sources'].items():self.assertEqual(x,dict(oracle=ORACLE[n],registry=ROWS[n]));self.assertEqual(x['oracle']['layout'],'normal')
 def test_whole_oracle_and_witness_guards(self):
  for c in m.MODES:
   o=deepcopy(ORACLE[board(c).name]);o['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(o,c)
  rows=deepcopy(ROWS);rows['Voice of Law']['csvid']=-1
  with self.assertRaises(ValueError):m.validate_witnesses(ORACLE,rows)
 def test_duplicate_or_unoffered_variants_rejected(self):
  o=ORACLE['Fork'];d=dict(family=m.FAMILY,version=2,params=m.classify(o,m.FORK),oracle_text=o['oracle_text'],variants=['red_copy_protection_0']*2)
  with self.assertRaises(ValueError):m.spec(d,o)
  d['variants']=['forced_die_1']
  with self.assertRaises(ValueError):m.spec(d,o)
 def test_wallets_clear_and_real_source_paid_once(self):
  for c in m.MODES:
   for p in (0,1):
    if not m.MODES[c][p]:continue
    b=board(c,p);self.assertTrue(all(('set_mana','','','',q,0,0,0,k) in b.steps[:16] for q in (0,1) for k in range(6)));self.assertEqual(sum(x[0] in ('cast','cast_response') and x[1]=='source' for x in b.steps),1)
 def test_fork_independent_two_x_payment_and_legal_same_land_targets(self):
  b=board(m.FORK);self.assertEqual(b.cost('parent'),[2,0,3,0,0,0]);self.assertEqual(b.cost('source'),[0,0,0,0,2,0]);self.assertEqual([x[1] for x in b.steps if x[0]=='choose_target'],['mountain0','mountain1']*2);self.assertFalse(any(x[0] in ('choose_x','choose_done_target','choose_cancel_target') for x in b.steps));self.assertTrue(all(s[4]==1 for s in b.setup if s[0].startswith('mountain')))
 def test_fork_gameplay_color_witness_and_full_damage_ledger(self):
  b=board(m.FORK);self.assertEqual(ROWS['Voice of Law']['csvid'],1659);self.assertEqual((ORACLE['Voice of Law']['power'],ORACLE['Voice of Law']['toughness']),('2','2'));self.assertIn('protection from red',ORACLE['Voice of Law']['oracle_text']);self.assertEqual(b.objects['protected']['zone'],'battlefield');self.assertEqual(b.life,[18,18]);self.assertEqual([b.objects[r]['zone'] for r in ('mountain0','mountain1')],['graveyard']*2);self.assertFalse(any(s[0] in ('bind_internal_effect','set_counter','set_life','spawn_token') for s in b.steps));self.assertNotIn('carrier',b.objects)
 def test_copier_parent_auto_binding_no_surplus_target_selector(self):
  for c in (m.TWIN,m.VOTE):
   b=board(c);self.assertFalse(any(x[0]=='choose_target' for x in b.steps));self.assertTrue(any(x[0]=='cast_response' and x[1]=='source' for x in b.steps));self.assertTrue(any(x[0]=='assert_stack' and x[5]==2 for x in b.steps))
 def test_twincast_retarget_controller_and_physical_owners(self):
  b=board(m.TWIN);self.assertEqual([(x[4],x[5]) for x in b.steps if x[0]=='choose_player'],[(1,0),(0,1)]);self.assertEqual(b.life,[18,18]);self.assertEqual(b.objects['source']['player'],0);self.assertEqual(b.objects['parent']['player'],1);self.assertEqual(b.objects['parent']['zone'],'graveyard')
 def test_untargeted_copy_offturn_instant_after_legal_sorcery(self):
  b=board(m.TWIN,1);self.assertEqual(b.current,0);self.assertEqual(b.objects['parent']['name'],'Divination');self.assertFalse(any(s[0] in ('choose_target','choose_player','choose_dialog') for s in b.steps));self.assertEqual([len(x) for x in b.library],[2,2]);self.assertEqual(sum(o['zone']=='hand' and o['player']==0 for o in b.objects.values()),2);self.assertEqual(sum(o['zone']=='hand' and o['player']==1 for o in b.objects.values()),2)
 def test_real_ballots_order_and_no_arbitrary_ai_policy(self):
  for p,k,ballots in [(0,'denial',[(0,0),(1,0)]),(1,'tie_copy',[(1,0),(0,1)])]:
   b=board(m.VOTE,p,k);self.assertEqual([(s[4],s[5]) for s in b.steps if s[0]=='choose_dialog'],ballots);self.assertEqual(b.life,[20,20] if k=='denial' else [18,18]);self.assertEqual(b.objects['parent']['zone'],'graveyard')
 def test_trigger_copy_choice_is_after_paid_guard_before_announcement(self):
  for c in (m.BONUS,m.DOUBLE):
   b=board(c);cast=next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='parent');guard=next(i for i in range(cast+1,len(b.steps)) if b.steps[i][0]=='require_card');announce=next(i for i in range(cast+1,len(b.steps)) if b.steps[i][0]=='announce_spell');choices=[i for i in range(guard,announce) if b.steps[i][0]=='choose_player'];self.assertEqual(len(choices),1)
 def test_bonus_both_actual_casters_and_doublecast_consumed_once(self):
  b=board(m.BONUS);self.assertEqual(b.life,[16,16]);self.assertEqual([(s[4],s[5]) for s in b.steps if s[0]=='choose_player'],[(0,1),(0,1),(1,0),(1,0)])
  b=board(m.DOUBLE);self.assertEqual(b.life,[20,13]);self.assertEqual(b.objects['second']['name'],'Lava Spike');self.assertEqual(sum(s[0]=='choose_player' for s in b.steps),3)
 def test_fresh_serialization_and_no_fabricated_copy_refs(self):
  for c in m.MODES:
   for p in (0,1):
    if not m.MODES[c][p]:continue
    a,b=board(c,p),board(c,p);self.assertEqual((a.setup,a.steps),(b.setup,b.steps));self.assertFalse(any('copy' in r for r in a.objects));self.assertFalse(any(s[0] in ('bind_internal_effect','spawn_token','set_life','set_counter') for s in a.steps))
 def test_parent_is_pending_until_copier_cast_and_final_stack_is_empty(self):
  for c in (m.FORK,m.TWIN,m.VOTE):
   for p in (0,1):
    if not m.MODES[c][p]:continue
    b=board(c,p);start=next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='parent');end=next(i for i,s in enumerate(b.steps) if s[0]=='cast_response' and s[1]=='source');self.assertTrue(all(s[5]==1 for s in b.steps[start:end] if s[0]=='assert_stack'));self.assertEqual(b.steps[-1],('assert_stack','','','',0,0,0,0,0))

def variant(c,k,p=0):return board(c,p,k)
class CopyMatrixGuards(unittest.TestCase):
 def test_all_new_variants_are_deterministic_real_actions(self):
  for c in m.MODES:
   for p in (0,1):
    for k in m.MODES[c][p]:
     a,b=variant(c,k,p),variant(c,k,p);self.assertEqual((a.setup,a.steps),(b.setup,b.steps));self.assertFalse(any(s[0] in ('set_counter','set_life','spawn_token','bind_internal_effect') for s in a.steps));self.assertTrue(any(s[0] in ('cast','cast_response') and s[1]=='source' for s in a.steps))
 def test_parent_type_rejection_has_no_unoffered_resolution_inputs(self):
  for c in (m.FORK,m.TWIN,m.VOTE):
   for k in ('creature_parent','artifact_parent'):
    b=variant(c,k);self.assertTrue(any(s[0]=='cast_response' and s[1]=='source' and s[5]==0 for s in b.steps));self.assertFalse(any(s[0] in ('choose_player','choose_dialog','choose_target') for s in b.steps));self.assertEqual(b.objects['parent']['zone'],'battlefield')
 def test_real_short_color_accounts_all_usable_permanents(self):
  for c in m.MODES:
   b=variant(c,'short_color');self.assertFalse(any(o['zone']=='battlefield' and 'Land' in ORACLE[o['name']]['type_line'] for o in b.objects.values()));self.assertTrue(any(s[0] in ('cast','cast_response') and s[1]=='source' and s[5]==0 for s in b.steps));self.assertEqual(b.objects['source']['zone'],'hand')
 def test_same_new_and_copied_x_physical_effect_ledgers(self):
  for c in (m.FORK,m.TWIN):
   self.assertEqual(variant(c,'same_target').life,[20,16]);self.assertEqual(variant(c,'retarget').life,[18,18])
  b=variant(m.TWIN,'copied_X');self.assertEqual(b.cost('parent'),[2,0,3,0,0,0]);self.assertEqual(b.life,[18,18]);self.assertEqual(b.objects['protected']['zone'],'graveyard');self.assertFalse(any(s[0]=='choose_x' for s in b.steps))
 def test_target_bounce_above_copier_keeps_real_owner_and_copied_retarget(self):
  for c in (m.FORK,m.TWIN,m.VOTE):
   for p in (0,1):
    b=variant(c,'victim_bounced',p);self.assertFalse(any(s[0]=='cast_response' and s[1]=='answer' for s in b.steps));self.assertTrue(any(s[0]=='choose_priority' and s[1]=='answer' and s[4]==0 for s in b.steps));self.assertEqual(b.objects['answer']['player'],0);self.assertEqual(b.objects['victim']['zone'],'hand');self.assertEqual(b.objects['victim']['player'],1-p);self.assertEqual(b.life[1-p],18);self.assertTrue(any(s[0]=='bind_hand' and s[1]=='victim' and s[4]==1-p for s in b.steps))
 def test_countered_copier_has_no_copy_or_ballot_choice(self):
  for c in (m.FORK,m.TWIN,m.VOTE):
   b=variant(c,'countered');self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps));self.assertEqual(sum(s[0]=='choose_player' for s in b.steps),1);self.assertEqual(b.life,[20,18]);self.assertEqual(b.objects['counter']['zone'],'graveyard')
 def test_both_votes_each_tie_and_duplication_keep_actual_order(self):
  for k,vs,life in [('denial',[0,0],[20,20]),('duplication',[1,1],[20,16]),('tie_caster_dup',[1,0],[20,16]),('tie_opponent_dup',[0,1],[20,16])]:
   b=variant(m.VOTE,k);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],vs);self.assertEqual(b.life,life)
 def test_layered_source_is_itself_a_qualifying_spell(self):
  b=variant(m.BONUS,'layered');self.assertEqual(b.life,[20,12]);self.assertEqual(sum(s[0]=='choose_player' for s in b.steps),4)
  b=variant(m.DOUBLE,'layered');self.assertEqual(b.life,[20,14]);self.assertEqual(sum(s[0]=='choose_player' for s in b.steps),3)
 def test_foreign_cast_scope_and_nonqualifying_creature_do_not_consume(self):
  self.assertEqual(variant(m.BONUS,'foreign_first').life,[16,16]);self.assertEqual(variant(m.DOUBLE,'foreign_first').life,[18,16])
  for c in (m.BONUS,m.DOUBLE):
   b=variant(c,'nonqualifying');self.assertEqual(b.objects['qualifier']['zone'],'battlefield');self.assertEqual(b.life,[20,16]);self.assertEqual(sum(s[0]=='choose_player' for s in b.steps),2)
 def test_expiry_uses_actual_turns_and_no_late_copy_selector(self):
  for c in (m.BONUS,m.DOUBLE):
   b=variant(c,'expiry');self.assertEqual(sum(s[0]=='advance_turn' for s in b.steps),2);self.assertEqual(b.current,b.owner);self.assertEqual(b.life,[20,18]);self.assertEqual(sum(s[0]=='choose_player' for s in b.steps),1)
 def test_countered_delayed_source_creates_no_permission(self):
  for c in (m.BONUS,m.DOUBLE):
   b=variant(c,'source_countered');self.assertEqual(b.life,[20,18]);self.assertEqual(b.objects['counter']['zone'],'graveyard');self.assertEqual(sum(s[0]=='choose_player' for s in b.steps),1)
 def test_replay_restores_same_paid_parent_source_and_trigger_scene(self):
  for c in m.MODES:
   b=variant(c,'replay');ops=[s[0] for s in b.steps];self.assertEqual([x for x in ops if x in ('capture','record_state','ai_roundtrip','restore','assert_recorded_state')],['capture','record_state','ai_roundtrip','restore','assert_recorded_state']);self.assertEqual(sum(s[0] in ('cast','cast_response') and s[1]=='source' for s in b.steps),2)

class CorrectedTransportGuards(unittest.TestCase):
 def test_rejected_copier_retains_its_unspent_exact_pool(self):
  for c in (m.FORK,m.TWIN,m.VOTE):
   for p in (0,1):
    for k in ('no_parent','artifact_parent','creature_parent','short_color'):
     b=variant(c,k,p);i=next(i for i,s in enumerate(b.steps) if s[0] in ('cast','cast_response') and s[1]=='source');pool=b.cost('source') if k!='short_color' else [sum(b.cost('source')),0,0,0,0,0]
     self.assertEqual(b.steps[i+2:i+8],[('assert_mana','','','',p,v,0,0,color) for color,v in enumerate(pool)])
 def test_bounce_priority_precedes_copy_ballots_and_retarge_selection(self):
  for c in (m.FORK,m.TWIN,m.VOTE):
   for p in (0,1):
    b=variant(c,'victim_bounced',p);i=next(i for i,s in enumerate(b.steps) if s[0]=='choose_priority');self.assertEqual(b.steps[i+1][:5],('choose_target','victim','','',0));self.assertTrue(any(s[0]=='resolve_response' for s in b.steps[i+2:]));self.assertEqual(b.wallet,[[0]*6,[0]*6]);self.assertEqual(b.life[1-p],18)

class ReverberateFollowerGuards(unittest.TestCase):
 def test_red_source_keeps_original_blue_copy_gameplay(self):
  for p in (0,1):
   b=variant(m.REVERB,'original_color_protection',p);self.assertEqual(b.cost('source'),[0,0,0,0,2,0]);self.assertEqual(b.cost('parent'),[2,0,3,0,0,0]);self.assertEqual(b.objects['protected']['zone'],'graveyard');self.assertEqual(b.objects['protected']['player'],p);self.assertEqual([s[1] for s in b.steps if s[0]=='choose_target'],['mountain0','mountain1']*2);self.assertEqual(b.life,[18,18]);self.assertEqual(b.wallet,[[0]*6,[0]*6]);self.assertFalse(any(s[0] in ('set_life','set_counter','bind_internal_effect','spawn_token','cleanup') for s in b.steps));self.assertNotIn('carrier',b.objects)
 def test_all_reverberate_modes_both_seats_keep_real_paid_contract(self):
  for p in (0,1):
   for k in m.MODES[m.REVERB][p]:
    b=variant(m.REVERB,k,p);self.assertEqual(b.csvid,m.REVERB);self.assertTrue(any(s[0] in ('cast','cast_response') and s[1]=='source' for s in b.steps));self.assertEqual([x for x in b.steps if x[0]=='assert_stack'][-1],('assert_stack','','','',0,0,0,0,0))
