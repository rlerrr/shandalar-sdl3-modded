"""Normal-discovery guards for paid control transfer and original physical owner."""
from pathlib import Path
from copy import deepcopy
import json,sys,unittest
S=Path(__file__).resolve().parent;R=next(p for p in S.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(S),str(R/'src/magic/tests/duel')]
import permanent_control_exchange_spells_recipes as m
ROWS=ORACLE=None
def setUpModule():
 global ROWS,ORACLE
 from generate_cases import registry
 ROWS={r['name']:r for r in registry() if r['kind']!='internal'};ORACLE=json.loads((R/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];m.validate_witnesses(ORACLE,ROWS)
def board(c,p=0):
 n=next(n for n,x in m.profiles()['sources'].items() if x['registry']['csvid']==c);b=m.Board(c,n,m.CONTROLS[c][:-2],p,ROWS,ORACLE);b.run();return b
class TransferGuards(unittest.TestCase):
 def test_eight_exact_whole_normal_sources_and_held_follower(self):
  self.assertEqual(set(m.PILOT_IDS),{4117,2562,12625,14623,16515,693,5526,13631});self.assertEqual(set(m.MODES),set(m.PILOT_IDS)|{16125});self.assertEqual(len(m.profiles()['sources']),9)
  for n,x in m.profiles()['sources'].items():self.assertEqual(x,dict(oracle=ORACLE[n],registry=ROWS[n]));self.assertEqual(x['oracle']['layout'],'normal')
 def test_all_oracle_clauses_and_ownership_contract_guarded(self):
  for c in m.MODES:
   n=board(c).name;o=deepcopy(ORACLE[n]);o['oracle_text']=o['oracle_text'].replace('control','own')
   with self.assertRaises(ValueError):m.classify(o,c)
 def test_source_and_witness_registry_mutation_rejected(self):
  for n in ('Donate','Boomerang','Hill Giant','Darksteel Relic'):
   rows=deepcopy(ROWS);rows[n]['csvid']=-1
   with self.assertRaises(ValueError):m.validate_witnesses(ORACLE,rows)
 def test_duplicate_unknown_variant_rejected(self):
  o=ORACLE['Donate'];s=m.classify(o,m.DONATE);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=o['oracle_text'],variants=['donate_0']*2)
  with self.assertRaises(ValueError):m.spec(d,o)
  d['variants']=['unoffered_0']
  with self.assertRaises(ValueError):m.spec(d,o)
 def test_exact_calibrated_early_catalog_and_explicit_ai_holds(self):
  self.assertEqual(sum(len(v) for seats in m.EARLY_MODES.values() for v in seats.values()),14)
  self.assertEqual(m.EARLY_MODES[m.CULTURAL][1],());self.assertEqual(m.MODES[m.SWITCH][1],())
  for c in m.PILOT_IDS:
   for p in (0,1):self.assertTrue(set(m.EARLY_MODES[c][p])<=set(m.MODES[c][p]))
 def test_clear_both_default_pools_before_printed_cost(self):
  for c in m.MODES:
   b=board(c);self.assertTrue(all(('set_mana','','','',p,0,0,0,k) in b.steps[:16] for p in (0,1) for k in range(6)));self.assertEqual(b.wallet,[m.ZERO,m.ZERO])
 def test_real_paid_source_and_boomerang_casts_no_fake_control_setter(self):
  for c in m.MODES:
   b=board(c);self.assertEqual([(x[1],x[5]) for x in b.steps if x[0]=='cast'],[('source',1),('bounce',1)]);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['bounce']['zone'],'graveyard');self.assertFalse(any(x[0] in ('set_control','set_owner','set_counter','bind_internal_effect','can_target_creature') for x in b.steps))
 def test_transfer_rebind_preserves_tap_before_real_owner_return(self):
  for c in m.MODES:
   for p in (0,1) if c not in (m.CULTURAL,m.SWITCH) else (0,):
    b=board(c,p);bind=next(i for i,x in enumerate(b.steps) if x[0]=='bind_permanent' and x[1]=='first');self.assertEqual(b.steps[bind][4],1-p);later=b.steps[bind:];self.assertTrue(any(x[0]=='assert_card' and x[1]=='first' and x[3]=='tapped' and x[5]==1 for x in later));self.assertEqual(b.owners['first'],p);self.assertEqual(b.objects['first']['player'],p);self.assertEqual(b.objects['first']['zone'],'hand');self.assertTrue(any(x[0]=='bind_hand' and x[1]=='first' and x[4]==p for x in later))
 def test_typed_targets_and_real_shared_artifact_type(self):
  self.assertIn('Land',ORACLE[board(m.POLITICAL).objects['first']['name']]['type_line']);b=board(m.SHIFT);self.assertEqual(b.objects['first']['name'],'Ornithopter');self.assertEqual(b.objects['second']['name'],'Darksteel Relic');self.assertIn('Artifact',ORACLE['Ornithopter']['type_line'])
 def test_donation_player_before_permanent_and_no_phantom_juxtapose_player(self):
  b=board(m.DONATE);pick=[x for x in b.steps if x[0] in ('choose_target','choose_player')];self.assertEqual([(x[0],x[1],x[5]) for x in pick[:2]],[('choose_player','',1),('choose_target','first',0)]);self.assertFalse(any(x[0]=='choose_player' for x in board(m.JUXT).steps))
 def test_cultural_actual_resolution_picks_without_exhausted_done(self):
  b=board(m.CULTURAL);cast=next(i for i,x in enumerate(b.steps) if x[0]=='cast');picks=[(i,x[1],x[4]) for i,x in enumerate(b.steps) if x[0]=='choose_target'];self.assertEqual([(r,p) for i,r,p in picks[:2]],[('first',0),('second',0)]);self.assertTrue(all(i>cast for i,r,p in picks[:2]));self.assertFalse(any(x[0]=='choose_done_target' for x in b.steps))
 def test_order_chooser_roles_before_both_transfers(self):
  for p in (0,1):
   b=board(m.ORDER,p);picks=[x for x in b.steps if x[0]=='choose_target'];self.assertEqual([(x[1],x[4]) for x in picks[:2]],[('second',p),('first',1-p)]);self.assertFalse(any(x[0]=='choose_dialog' for x in b.steps))
 def test_juxtapose_both_categories_transfer(self):
  for p in (0,1):
   b=board(m.JUXT,p);self.assertEqual(b.objects['own_art']['player'],1-p);self.assertEqual(b.objects['foe_art']['player'],p);self.assertEqual(b.owners['own_art'],p);self.assertEqual(b.owners['foe_art'],1-p)
 def test_successful_sorceries_have_actual_main_turn_and_stable_order(self):
  for c in m.MODES:
   for p in (0,1) if c not in (m.CULTURAL,m.SWITCH) else (0,):
    a=board(c,p);b=board(c,p);self.assertEqual((a.setup,a.steps),(b.setup,b.steps));self.assertEqual(a.steps[0][0],'turn');self.assertEqual(a.steps[0][4],p);self.assertFalse(any(x[0]=='advance_turn' for x in a.steps))

 def test_cultural_only_one_positive_resolution_and_real_guard_boundaries(self):
  self.assertEqual(m.MODES[m.CULTURAL][0],('one_pair','players_shroud','countered','short'))
  self.assertEqual(m.MODES[m.CULTURAL][1],('players_shroud','countered','short'))
  for p in (0,1):
   for mode in m.MODES[m.CULTURAL][p]:
    if mode=='one_pair':continue
    b=self.matrix_board(m.CULTURAL,mode,p);self.assertFalse(any(x[0]=='choose_target' for x in b.steps));self.assertFalse(any(x[0]=='bind_permanent' for x in b.steps))
 def matrix_board(self,c,mode,p):
  n=next(n for n,x in m.profiles()['sources'].items() if x['registry']['csvid']==c);b=m.Board(c,n,mode,p,ROWS,ORACLE);b.run();return b
 def test_foreign_owner_from_real_paid_confiscate_not_seeded_ownership_change(self):
  for p in (0,1):
   b=self.matrix_board(m.DONATE,'foreign_owned',p);self.assertEqual([x[1] for x in b.steps if x[0]=='cast'],['theft','source','bounce']);self.assertEqual(b.owners['first'],1-p);self.assertEqual(b.objects['first']['zone'],'hand');self.assertEqual(b.objects['first']['player'],1-p);self.assertEqual(b.objects['theft']['zone'],'graveyard')
 def test_real_response_bounce_prevents_both_halves_of_exchange(self):
  for c in (m.POLITICAL,m.SWITCH,m.SHIFT,m.SHREWD):
   for mode,r in [('target_bounced','first')]+([] if c==m.SWITCH else [('second_bounced','second')]):
    b=self.matrix_board(c,mode,0);self.assertTrue(any(x[0]=='cast_response' and x[1]=='answer' for x in b.steps));self.assertEqual(b.objects[r]['zone'],'hand');other='first' if r=='second' else 'second';self.assertEqual(b.objects[other]['player'],b.owners[other]);self.assertFalse(any(x[0]=='bind_permanent' for x in b.steps))
 def test_distinct_typed_pairs_and_shifting_human_same_controller_intent(self):
  for mode in ('creature_pair','land_pair','enchantment_pair','same_controller','foreign_pair'):
   b=self.matrix_board(m.SHIFT,mode,0);self.assertEqual([x[1] for x in b.steps if x[0]=='choose_target'][:2],['first','second']);self.assertIn('source',[x[1] for x in b.steps if x[0]=='cast'])
  self.assertNotIn('same_controller',m.MODES[m.SHIFT][1]);self.assertNotIn('foreign_pair',m.MODES[m.SHIFT][1])
 def test_order_one_sided_and_hexproof_are_nontargeted_real_selections(self):
  for p in (0,1):
   for mode in ('first_missing','second_missing','no_creatures','hexproof'):
    b=self.matrix_board(m.ORDER,mode,p);picks=[x for x in b.steps if x[0]=='choose_target'];self.assertEqual(len(picks),0 if mode=='no_creatures' else 3 if mode=='hexproof' else 2)
    if mode=='hexproof':self.assertTrue(all('Hexproof' in ORACLE[b.objects[r]['name']]['keywords'] for r in ('first','second')))
 def test_actual_cleanup_control_persists_without_untap(self):
  for c in (m.DONATE,m.POLITICAL,m.SWITCH,m.SHIFT,m.SHREWD,m.JUXT,m.ORDER):
   b=self.matrix_board(c,'cleanup',0);self.assertEqual(sum(x[0]=='advance_turn' for x in b.steps),1);cut=next(i for i,x in enumerate(b.steps) if x[0]=='advance_turn');self.assertTrue(any(x[0]=='assert_card' and x[1]=='first' and x[3]=='tapped' and x[5]==1 for x in b.steps[cut:]));self.assertFalse(any(x[0]=='untap_step' for x in b.steps))
 def test_replay_real_capture_restore_and_short_mana_not_unpaid_effect(self):
  for c in (m.DONATE,m.POLITICAL,m.SWITCH,m.SHIFT,m.SHREWD,m.JUXT,m.ORDER):
   b=self.matrix_board(c,'replay',0);self.assertEqual(sum(x[0]=='restore' for x in b.steps),1);self.assertEqual(sum(x[0]=='capture' for x in b.steps),1)
   short=self.matrix_board(c,'short',0);self.assertEqual([(x[1],x[5]) for x in short.steps if x[0]=='cast'],[('source',0)]);self.assertEqual(short.objects['source']['zone'],'hand')
 def test_every_full_variant_is_deterministic_with_legal_sorcery_turn(self):
  for c in m.MODES:
   for p in (0,1):
    for mode in m.MODES[c][p]:
     a=self.matrix_board(c,mode,p);b=self.matrix_board(c,mode,p);self.assertEqual((a.setup,a.steps),(b.setup,b.steps));turn=p
     for x in a.steps:
      if x[0]=='turn':turn=x[4]
      elif x[0]=='advance_turn':turn=1-turn
      elif x[0]=='restore':turn=p
      elif x[0]=='cast' and x[5] and 'Sorcery' in ORACLE[a.objects[x[1]]['name']]['type_line']:self.assertEqual(turn,p)

 def test_hexproof_owner_probe_is_real_spell_owned_and_cast_by_current_controller(self):
  for p in (0,1):
   b=self.matrix_board(m.ORDER,'hexproof',p);self.assertEqual(b.owners['bounce'],1-p);self.assertEqual(next(x[1] for x in b.setup if x[0]=='bounce'),1-p)
   last=next(x for x in reversed(b.steps) if x[0]=='choose_target');self.assertEqual((last[1],last[4]),('first',1-p));self.assertEqual(b.objects['first']['player'],p);self.assertEqual(b.objects['first']['zone'],'hand')
 def test_foreign_owned_aura_falls_to_its_owner_grave_after_real_host_bounce(self):
  for p in (0,1):
   b=self.matrix_board(m.DONATE,'foreign_owned',p);self.assertEqual(b.objects['first']['player'],1-p);self.assertEqual(b.objects['first']['zone'],'hand');self.assertEqual(b.owners['theft'],p);self.assertEqual(b.objects['theft']['player'],p);self.assertEqual(b.objects['theft']['zone'],'graveyard')
   tail=b.steps[next(i for i,x in enumerate(b.steps) if x[0]=='bind_hand' and x[1]=='first'):];self.assertFalse(any(x[0]=='assert_card' and x[1]=='theft' and x[3]=='in_play' and x[5]==1 for x in tail))

 def test_follower_printed_red_fee_implicit_opponent_and_one_real_permanent(self):
  b=board(m.OFFERING);self.assertEqual(b.cost('source'),[2,0,0,0,1,0]);self.assertFalse(any(x[0]=='choose_player' for x in b.steps));self.assertEqual([x[1] for x in b.steps if x[0]=='choose_target'],['first','first']);self.assertEqual(b.objects['first']['zone'],'hand');self.assertEqual(b.objects['first']['player'],0);self.assertEqual(sum(len(v) for v in m.MODES[m.OFFERING].values()),30)

 def test_actual_red_vs_blue_paid_protection_contrasts_without_invalid_picker(self):
  for p in (0,1):
   red=self.matrix_board(m.OFFERING,'red_protection',p);self.assertEqual([(x[1],x[5]) for x in red.steps if x[0]=='cast'],[('source',0),('comparison',1),('bounce',1)]);self.assertEqual(red.objects['first']['name'],'Voice of Law');self.assertEqual(red.objects['source']['zone'],'hand');self.assertEqual(red.objects['comparison']['zone'],'graveyard');self.assertEqual(red.objects['first']['player'],p)
   blue=self.matrix_board(m.OFFERING,'blue_protection',p);self.assertEqual([(x[1],x[5]) for x in blue.steps if x[0]=='cast'],[('comparison',0),('source',1)]);self.assertEqual(blue.objects['first']['name'],'Voice of Reason');self.assertEqual(blue.objects['first']['player'],1-p);self.assertEqual(blue.objects['first']['zone'],'battlefield');self.assertFalse(any(x[0]=='choose_player' for x in blue.steps))
 def test_follower_own_hexproof_owner_probe_uses_current_controller(self):
  for p in (0,1):
   b=self.matrix_board(m.OFFERING,'own_hexproof',p);self.assertEqual(b.owners['bounce'],1-p);self.assertEqual(b.objects['first']['zone'],'hand');self.assertEqual(b.objects['first']['player'],p);self.assertEqual([x[4] for x in b.steps if x[0]=='choose_target'],[p,1-p])
 def test_actual_red_missing_pip_and_controller_shroud_negative_boundaries(self):
  for p in (0,1):
   for mode in ('short','players_shroud','no_owned_permanent'):
    b=self.matrix_board(m.OFFERING,mode,p);self.assertEqual([(x[1],x[5]) for x in b.steps if x[0]=='cast'],[('source',0)]);self.assertEqual(b.objects['source']['zone'],'hand');self.assertFalse(any(x[0] in ('choose_target','choose_player') for x in b.steps))
   b=self.matrix_board(m.OFFERING,'players_shroud',p);self.assertIn('foe_mask',b.objects);self.assertNotIn('own_mask',b.objects)
 def test_follower_lifecycle_sorcery_main_then_later_real_instant(self):
  for p in (0,1):
   b=self.matrix_board(m.OFFERING,'cleanup',p);self.assertEqual(sum(x[0]=='advance_turn' for x in b.steps),1);cut=next(i for i,x in enumerate(b.steps) if x[0]=='advance_turn');self.assertTrue(any(x[0]=='cast' and x[1]=='bounce' for x in b.steps[cut:]));self.assertFalse(any(x[0]=='cast' and x[1]=='source' for x in b.steps[cut:]))
