"""Self-contained own-CSVID discovery guards for sparse removal controls."""
from pathlib import Path
from copy import deepcopy
import json,sys,unittest
STAGE=Path(__file__).resolve().parent;ROOT=next(p for p in STAGE.parents if (p/'src/magic/tests/duel/generate_cases.py').exists())
sys.path[:0]=[str(STAGE),str(ROOT/'src/magic/tests/duel')]
import artifact_enchantment_removal_riders_recipes as m
ROWS=ORACLE=None
def setUpModule():
 global ROWS,ORACLE
 from generate_cases import registry
 ROWS={r['name']:r for r in registry() if r['kind']!='internal'};ORACLE=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];m.validate_witnesses(ORACLE,ROWS)
def board(c):
 n=next(n for n,r in m.profiles()['sources'].items() if r['registry']['csvid']==c);k,p=m.CONTROLS[c].rsplit('_',1);b=m.Board(c,n,k,int(p),ROWS,ORACLE);b.run();return b
class RemovalControlGuards(unittest.TestCase):
 def test_exact_whole_normal_sources_and_changed_clause_rejected(self):
  self.assertEqual(set(m.CONTROLS),{490,7893,8609,2333,8647,13053,8162})
  for n,p in m.profiles()['sources'].items():
   self.assertEqual(p,dict(oracle=ORACLE[n],registry=ROWS[n]));self.assertEqual(ORACLE[n]['layout'],'normal');bad=deepcopy(ORACLE[n]);bad['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(bad,p['registry']['csvid'])
 def test_select_only_own_csvid_homes_even_in_installed_full_tree(self):
  from case_files import select_case_files
  homes=select_case_files(STAGE/'data/cases',csvids=sorted(m.CONTROLS));self.assertEqual(len(homes),7)
  for p in homes:
   d=json.loads(p.read_bytes());c=d['csvid'];self.assertIn(c,m.CONTROLS);self.assertEqual(d['recipes'][0]['family'],m.FAMILY);self.assertEqual(d['recipes'][0]['variants'],m.variants({'csvid':c}));m.spec(d['recipes'][0],ORACLE[d['card']])
 def test_all_allocated_witnesses_exactly_pinned(self):
  pinned=set(m.profiles()['sources'])|set(m.profiles()['witnesses'])
  for c in m.CONTROLS:self.assertTrue({o['name'] for o in board(c).objects.values()}<=pinned)
  bad=deepcopy(ROWS);bad['Millstone']['handler']='card_dummy'
  with self.assertRaises(ValueError):m.validate_witnesses(ORACLE,bad)
 def test_real_paid_source_and_no_fabricated_effect_or_history(self):
  forbidden={'set_life','set_counter','destroy','spawn_token','bind_internal_effect','can_cast','require_can_cast','turn_history'}
  for c in m.CONTROLS:
   a,b=board(c),board(c);self.assertEqual((a.setup,a.steps),(b.setup,b.steps));self.assertFalse(forbidden&{s[0] for s in a.steps});self.assertEqual(sum(s[0]=='cast' and s[1]=='source' for s in a.steps),1);self.assertEqual(a.steps[0][4],a.owner);self.assertEqual(a.objects['source']['zone'],'graveyard');self.assertEqual(a.wallet,[[0]*6,[0]*6]);self.assertEqual(a.steps[-1],('assert_stack','','','',0,0,0,0,0))
 def test_exact_independent_fee_vectors(self):
  expected={490:[2,0,0,0,1,0],7893:[1,0,0,0,0,1],8609:[2,0,0,1,0,0],2333:[2,0,0,1,1,0],8647:[2,0,0,0,0,2],13053:[1,0,0,0,1,0],8162:[2,0,0,1,1,0]}
  for c,v in expected.items():self.assertEqual(board(c).cost('source'),v)
  self.assertEqual(ORACLE['Primitive Justice']['mana_cost'],'{1}{R}');self.assertEqual(ORACLE['Shattering Blow']['mana_cost'],'{1}{R/W}')
 def test_x2_printed_mana_value_targets_and_independent_riders(self):
  for c in (m.DETONATE,m.MOLDER):
   b=board(c);self.assertEqual(ORACLE[b.objects['victim']['name']]['cmc'],2);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_x'],[2] if c==m.DETONATE else []);self.assertEqual(b.objects['victim']['zone'],'graveyard')
  self.assertEqual(board(m.DETONATE).life,[20,18]);self.assertEqual(board(m.MOLDER).life,[22,20])
 def test_radiance_has_one_target_and_actual_cross_seat_same_color_sweep(self):
  b=board(m.TRACE);self.assertEqual([s[1] for s in b.steps if s[0]=='choose_target'],['victim']);self.assertEqual(b.objects['shared']['player'],0);self.assertEqual(b.objects['shared']['zone'],'graveyard');self.assertEqual(b.objects['victim']['zone'],'graveyard');self.assertEqual(b.objects['unshared']['zone'],'battlefield');self.assertEqual(b.objects['nonenchantment']['zone'],'battlefield');self.assertEqual(b.life,[20,20])
 def test_additional_green_real_menu_target_and_life(self):
  b=board(m.JUSTICE);actions=[s for s in b.steps if s[0] in ('choose_target','choose_dialog')];self.assertEqual([(s[0],s[1],s[5]) for s in actions],[('choose_target','victim',0),('choose_dialog','',1),('choose_target','other',0)]);self.assertEqual(b.life,[21,20]);self.assertEqual(b.objects['other']['zone'],'graveyard')
 def test_dust_actual_own_main_two_distinct_exile_targets(self):
  b=board(m.DUST);self.assertEqual(b.steps[0][4],0);self.assertEqual([s[1] for s in b.steps if s[0]=='choose_target'],['victim','other']);self.assertEqual([b.objects[r]['zone'] for r in ('victim','other')],['exile','exile']);self.assertEqual([b.owners[r] for r in ('victim','other')],[1,1])
 def test_hybrid_payment_keeps_both_colors_and_exiles_indestructible(self):
  b=board(m.BLOW);self.assertEqual(set(ORACLE[b.name]['colors']),{'R','W'});self.assertIn('Indestructible',ORACLE['Darksteel Relic']['keywords']);self.assertEqual(b.objects['victim']['zone'],'exile');self.assertIn(('assert_card','source','','color',0,48,0,0,0),b.steps);self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps))
 def test_uncounterable_uses_real_human_response_not_AI_willingness(self):
  b=board(m.HAVOC);self.assertEqual((b.owner,b.foe),(1,0));self.assertEqual(b.objects['counter']['player'],0);self.assertEqual([s[1] for s in b.steps if s[0]=='cast_response'],['counter']);self.assertIn(('assert_stack','','','',0,2,0,0,0),b.steps);self.assertEqual(b.objects['counter']['zone'],'graveyard');self.assertEqual(b.objects['victim']['zone'],'graveyard');self.assertEqual(b.owners['victim'],0)

def variant(c,k,p=0):
 n=next(n for n,r in m.profiles()['sources'].items() if r['registry']['csvid']==c);b=m.Board(c,n,k,p,ROWS,ORACLE);b.run();return b
class RemovalMatrixGuards(unittest.TestCase):
 def test_supported185_deterministic_and_original_controls_present(self):
  self.assertEqual(sum(len(m.variants({'csvid':c})) for c in m.CONTROLS),185)
  for c in m.CONTROLS:
   self.assertIn(m.CONTROLS[c],m.variants({'csvid':c}))
   for p in (0,1):
    for k in m.MODES[c][p]:
     a,b=variant(c,k,p),variant(c,k,p);self.assertEqual((a.setup,a.steps),(b.setup,b.steps));self.assertFalse({'set_life','destroy','spawn_token','bind_internal_effect','can_cast'}&{s[0] for s in a.steps})
 def test_x_fee_mana_value_and_buffer_residual_independent(self):
  for c in (m.DETONATE,m.MOLDER):
   for k,mv in (('zero',0),('mv3',3),('indestructible',3)):
    b=variant(c,k);self.assertEqual(ORACLE[b.objects['victim']['name']]['cmc'],mv);self.assertEqual(b.cost('source')[0],mv);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_x'],[mv] if c==m.DETONATE else []);self.assertEqual(b.life[1] if c==m.DETONATE else b.life[0],20-mv if c==m.DETONATE else 20+mv)
   b=variant(c,'buffer');self.assertEqual(b.wallet[0],[1,0,0,0,0,0])
 def test_paid_foreign_controller_damage_and_owner_graves(self):
  b=variant(m.DETONATE,'foreign_owned');self.assertEqual(b.owners['victim'],1);self.assertEqual((b.objects['victim']['player'],b.objects['victim']['zone']),(1,'graveyard'));self.assertEqual(b.life,[18,20]);self.assertEqual(b.objects['theft']['zone'],'graveyard');self.assertEqual([s[1] for s in b.steps if s[0]=='cast'],['theft','source']);self.assertTrue(any(s[0]=='bind_permanent' and s[1]=='victim' and s[4]==0 for s in b.steps))
 def test_real_counter_bounce_and_hexproof_responses(self):
  for c in m.CONTROLS:
   b=variant(c,'protected_response');self.assertEqual([s[1] for s in b.steps if s[0]=='cast_response'],['response']);self.assertEqual(b.objects['response']['name'],'Heroic Intervention');self.assertEqual(b.objects['victim']['zone'],'battlefield');self.assertEqual(b.life,[20,20]);self.assertEqual(b.wallet,[[0]*6,[0]*6])
   b=variant(c,'lost_target');self.assertEqual(b.objects['victim']['zone'],'hand');self.assertTrue(any(s[0]=='bind_hand' and s[1]=='victim' for s in b.steps))
 def test_partial_green_target_loss_still_gains_from_paid_component(self):
  for p in (0,1):
   b=variant(m.JUSTICE,'lost_green',p);self.assertEqual(b.objects['other']['zone'],'hand');self.assertEqual(b.objects['victim']['zone'],'graveyard');self.assertEqual(b.life[p],21);self.assertEqual(b.payments,['green'])
   for k,n in (('base',0),('red_extra',0),('two_green',2),('mixed',1),('indestructible_green',1)):
    b=variant(m.JUSTICE,k,p);self.assertEqual(b.life[p],20+n);self.assertEqual(sum(s[0]=='choose_dialog' for s in b.steps),len(b.payments));self.assertEqual(len(set(b.targets)),len(b.targets))
 def test_dust_main_offturn_optional_and_partial_legal_target(self):
  for p in (0,1):
   b=variant(m.DUST,'offturn',p);self.assertEqual(b.steps[0][4],1-p);self.assertEqual(b.objects['victim']['zone'],'exile');self.assertEqual(b.objects['other']['zone'],'battlefield');self.assertEqual([s[1] for s in b.steps if s[0]=='choose_target'],['victim'])
   b=variant(m.DUST,'decline_second',p);self.assertEqual(sum(s[0]=='choose_cancel_target' for s in b.steps),1);self.assertEqual(b.objects['other']['zone'],'battlefield')
   b=variant(m.DUST,'lost_one',p);self.assertEqual(b.objects['other']['zone'],'hand');self.assertEqual(b.objects['victim']['zone'],'exile')
 def test_same_hybrid_spell_color_under_both_payments_and_protection(self):
  for k in ('hybrid_white','hybrid_red'):
   b=variant(m.BLOW,k);self.assertEqual(set(ORACLE[b.name]['colors']),{'R','W'});self.assertIn(('assert_card','source','','color',0,48,0,0,0),b.steps)
  for k in ('protected_red','protected_white'):
   b=variant(m.BLOW,k);self.assertEqual([s[5] for s in b.steps if s[0]=='cast'],[0]);self.assertFalse(any(s[0]=='choose_target' for s in b.steps))
 def test_actual_regeneration_contrast_and_no_window_intent_receipts(self):
  b=variant(m.HAVOC,'regen_ordinary',1);self.assertEqual(b.objects['jar']['zone'],'graveyard');self.assertEqual(b.objects['victim']['zone'],'battlefield');self.assertEqual(b.tapped['victim'],1);self.assertEqual(b.target_owner,0)
  for c in (m.DETONATE,m.MOLDER):
   for p in (0,1):
    b=variant(c,'no_regen',p);self.assertEqual(b.objects['jar']['zone'],'battlefield');self.assertEqual(b.objects['victim']['zone'],'graveyard');self.assertIn(('assert_unused_choices','','','',0,2,0,0,0),b.steps);self.assertEqual([s[4] for s in b.steps if s[0]=='choose_target'][-1],0)
