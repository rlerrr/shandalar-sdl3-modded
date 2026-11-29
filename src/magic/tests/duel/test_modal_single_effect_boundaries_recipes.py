"""Normal discovery loads all required data independently; no injected globals."""
from pathlib import Path
from copy import deepcopy
import json,sys,unittest
STAGE=Path(__file__).resolve().parent
ROOT=next(p for p in STAGE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file())
sys.path[:0]=[str(STAGE),str(ROOT/'src/magic/tests/duel')]
import modal_single_effect_boundaries_recipes as m
ROWS=ORACLE=None
def setUpModule():
 global ROWS,ORACLE
 from generate_cases import registry
 ROWS={r['name']:r for r in registry() if r['kind']!='internal'};ORACLE=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];m.validate_witnesses(ORACLE,ROWS)
def board(c,mode='replay',p=0):
 n=next(n for n,v in m.profiles()['sources'].items() if v['registry']['csvid']==c);return m.Board(c,n,mode,p,ROWS,ORACLE)
class Guards(unittest.TestCase):
 def test_exact_reserved_seven(self):self.assertEqual(set(m.MODES),{560,2465,5289,7805,8076,8784,18050})
 def test_full_oracle_mutation_rejected(self):
  o=deepcopy(ORACLE['Fury Charm']);o['oracle_text']=o['oracle_text'].replace('two time counters','one time counter')
  with self.assertRaises(ValueError):m.classify(o,m.FURY)
 def test_witness_registry_change_rejected(self):
  bad=deepcopy(ROWS);bad['Shock']['csvid']=-1
  with self.assertRaises(ValueError):m.validate_witnesses(ORACLE,bad)
 def test_exact_x_and_colored_fees(self):
  self.assertEqual(board(m.POTION,'gain_own').payment(),[2,0,0,0,0,2]);self.assertEqual(board(m.ENERGY,'damage_foe').payment(),[2,0,0,0,1,1]);self.assertEqual(board(m.INVOKE,'draw').payment(),[2,0,2,0,1,0]);self.assertEqual(board(m.POTION,'xzero').payment(),[0,0,0,0,0,2])
 def test_actual_source_pools_both_cleared(self):
  b=board(m.CONSULT,'draw_own');b.run();self.assertTrue(all(('set_mana','','','',p,0,0,0,c) in b.steps[:16] for p in (0,1) for c in range(6)))
 def test_ai_potion_has_no_unoffered_mode_dialog(self):
  b=board(m.POTION,'gain_own',1);b.run();self.assertFalse(any(x[0]=='choose_dialog' for x in b.steps));self.assertEqual(b.life[1],22);self.assertNotIn('proactive_1',m.variants({'csvid':m.POTION}))
 def test_proactive_admission_has_no_dependent_fabricated_packet(self):
  for c in (m.POTION,m.RITH):
   b=board(c,'proactive');b.run();self.assertEqual([x[0] for x in b.steps[-3:]],['cast','assert_unused_choices','assert_choices_consumed']);self.assertEqual(b.steps[-3][5],1);self.assertFalse(any(x[0].startswith('choose_damage') or x[0]=='activate' for x in b.steps))
 def test_reactive_prevention_uses_real_damage_priority(self):
  b=board(m.POTION,'prevent_player');b.run();ops=[x[0] for x in b.steps];self.assertLess(ops.index('cast'),ops.index('choose_priority'));self.assertIn('choose_damage_player',ops);self.assertEqual(b.objects['hit']['zone'],'graveyard');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.life,[20,20])
 def test_carry_uses_two_distinct_real_sources(self):
  b=board(m.POTION,'carry');b.run();self.assertEqual([x[1] for x in b.steps if x[0]=='activate'],['pinger','pinger2']);self.assertEqual(b.life,[20,20]);self.assertFalse(any('set_counter' in x[0] for x in b.steps))
 def test_rith_reuses_same_physical_source_with_paid_untap(self):
  b=board(m.RITH,'same_source');b.run();self.assertEqual([x[1] for x in b.steps if x[0]=='activate'],['pinger','pinger']);self.assertIn(('cast','untap','','',0,1,0,0,0),b.steps);self.assertEqual(b.objects['untap']['zone'],'graveyard');self.assertEqual(b.life,[20,20])
 def test_independent_source_and_cleanup_do_not_get_prevented(self):
  for c,mode in ((m.RITH,'other_source'),(m.RITH,'expiry'),(m.POTION,'expiry')):
   b=board(c,mode);b.run();self.assertEqual(b.life[0],19)
 def test_tokens_derive_from_actual_creator(self):
  b=board(m.RITH,'tokens');b.run();self.assertEqual(len(b.token_meta),3);self.assertTrue(all(v==dict(power=1,toughness=1,color=8) for v in b.token_meta.values()));self.assertIn('three 1/1 green Saproling',ORACLE["Rith's Charm"]['oracle_text'])
 def test_vanishing_is_real_paid_entry_not_seeded_counters(self):
  b=board(m.FURY,'time');b.run();self.assertEqual([x[1] for x in b.steps if x[0]=='cast'],['timer','source']);self.assertEqual([x[5] for x in b.steps if x[0]=='assert_counter' and x[3]=='time'],[3,1]);self.assertFalse(any(x[0].startswith('set_counter') for x in b.steps))
 def test_countered_modes_have_no_resolution_input(self):
  for c in m.MODES:
   b=board(c,'countered');b.run();self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['counter']['zone'],'graveyard');self.assertFalse(any(x[0].startswith('choose_damage') or x[0]=='choose_zone_card' for x in b.steps))
 def test_exhaustion_has_exact_terminal_last_operation(self):
  for c,seat in ((m.CONSULT,1),(m.INVOKE,0)):
   b=board(c,'short_library');b.run();self.assertEqual(b.steps[-1],('resolve_duel_result','','','',0,seat,0,0,0));self.assertEqual(len(b.library[seat]),1)
 def test_odd_even_noncreatures_stay_and_hyphenated_name_is_odd(self):
  for mode in ('odd','even'):
   b=board(m.ODD,mode);b.run()
   for seat in (0,1):
    for r in ('artifact','enchantment','land','gate','shield'):self.assertEqual(b.objects[r+str(seat)]['zone'],'battlefield')
    self.assertEqual(b.objects[('odd' if mode=='odd' else 'even')+str(seat)]['zone'],'graveyard')
  self.assertEqual(len('Sage of Lat-Nam'.split()),3)
 def test_short_x_removes_required_color_not_optional_x(self):
  for c in (m.POTION,m.ENERGY,m.INVOKE):
   b=board(c,'short');b.run();self.assertFalse(any(x[0]=='choose_x' for x in b.steps));self.assertEqual(b.objects['source']['zone'],'hand')
 def test_capability_holds_are_explicit(self):
  self.assertIn('Suspended-card target is held',' '.join(m.GAPS[m.FURY]));self.assertIn('Proactive selected-mode admission',' '.join(m.GAPS[m.POTION]))
 def test_replay_restores_actual_paid_action(self):
  b=board(m.ENERGY);b.run();ops=[x[0] for x in b.steps];self.assertEqual(ops.count('cast'),2);self.assertTrue(all(k in ops for k in ('capture','restore','record_state','ai_roundtrip','assert_recorded_state')))
 def test_profile_whole_source_matches_live_records(self):
  self.assertEqual(len(m.profiles()['sources']),7);m.validate_witnesses(ORACLE,ROWS)
 def test_twiddle_untap_is_real_resolution_menu_for_both_actors(self):
  for p in (0,1):
   b=board(m.RITH,'same_source',p);b.run();i=next(i for i,x in enumerate(b.steps) if x[0]=='cast' and x[1]=='untap');j=next(j for j in range(i+1,len(b.steps)) if b.steps[j][0]=='resolve');menus=[x for x in b.steps[i:j] if x[0]=='choose_dialog'];self.assertEqual(menus,[('choose_dialog','','','',1-p,1,0,0,0)])
 def test_terminal_drafts_supported_by_model_but_not_enrolled(self):
  for c in (m.CONSULT,m.INVOKE):
   paths=list((STAGE/'data/cases/cards').rglob(f'{c:05d}-*.json'));self.assertEqual(len(paths),1);home=json.loads(paths[0].read_bytes());selected=home['recipes'][0]['variants'];self.assertFalse(any(v.startswith('short_library_') for v in selected));self.assertIn('short_library_0',m.variants({'csvid':c}));b=board(c,'short_library');b.run();self.assertEqual(b.steps[-1][0],'resolve_duel_result')
