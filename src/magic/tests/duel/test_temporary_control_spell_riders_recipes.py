"""Normal-discovery guards; all data loaded from this installed module's pins."""
from pathlib import Path
from copy import deepcopy
import json,sys,unittest
S=Path(__file__).resolve().parent;R=next(p for p in S.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(S),str(R/'src/magic/tests/duel')]
import temporary_control_spell_riders_recipes as m
ROWS=ORACLE=None
def setUpModule():
 global ROWS,ORACLE
 from generate_cases import registry
 ROWS={r['name']:r for r in registry() if r['kind']!='internal'};ORACLE=json.loads((R/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];m.validate_witnesses(ORACLE,ROWS)
def board(c,p=0):
 n=next(n for n,x in m.profiles()['sources'].items() if x['registry']['csvid']==c);b=m.Board(c,n,m.CONTROLS[c][:-2],p,ROWS,ORACLE);b.run();return b
class TemporaryControlGuards(unittest.TestCase):
 def test_seven_whole_normal_sources_eight_controls(self):
  self.assertEqual(set(m.MODES),{11557,613,10347,8732,16738,17991,14455});self.assertGreater(sum(len(m.variants({'csvid':c})) for c in m.MODES),100)
  for n,x in m.profiles()['sources'].items():self.assertEqual(x,dict(oracle=ORACLE[n],registry=ROWS[n]));self.assertEqual(x['oracle']['layout'],'normal')
 def test_whole_oracle_and_witness_drift_rejected(self):
  for c in m.MODES:
   o=deepcopy(ORACLE[board(c).name]);o['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(o,c)
  rows=deepcopy(ROWS);rows['Grizzly Bears']['csvid']=-1
  with self.assertRaises(ValueError):m.validate_witnesses(ORACLE,rows)
 def test_duplicate_or_unoffered_variants_rejected(self):
  o=ORACLE['Disharmony'];d=dict(family=m.FAMILY,version=2,params=m.classify(o,m.DISH),oracle_text=o['oracle_text'],variants=['attacking_0']*2)
  with self.assertRaises(ValueError):m.spec(d,o)
  d['variants']=['invented_1']
  with self.assertRaises(ValueError):m.spec(d,o)
 def test_default_wallets_clear_and_actual_sorcery_turn(self):
  for c in m.MODES:
   for p in (0,1) if c==m.HAMMER else (0,):
    b=board(c,p);self.assertEqual(b.steps[0][4],1-p if c in (m.DISH,m.WILL) else p);self.assertTrue(all(('set_mana','','','',s,0,0,0,k) in b.steps[:16] for s in (0,1) for k in range(6)))
 def test_phyrexian_real_generic_red_life(self):
  b=board(m.ACT);self.assertEqual(b.cost('source'),[3,0,0,0,1,0]);self.assertEqual(b.life[0],18);self.assertEqual([x[5] for x in b.steps if x[0]=='choose_number'],[1]);self.assertTrue(any(x[0]=='attack' and x[1]=='first' and x[5]==1 for x in b.steps))
 def test_disharmony_real_attacker_before_cast_and_no_haste_claim(self):
  b=board(m.DISH);a=next(i for i,x in enumerate(b.steps) if x[0]=='attack');c=next(i for i,x in enumerate(b.steps) if x[0]=='cast');self.assertLess(a,c);self.assertEqual(b.life,[20,20]);self.assertIn(('assert_card','first','','attacking',0,0,0,0,0),b.steps);self.assertNotIn('haste',ORACLE['Disharmony']['oracle_text'].lower())
 def test_hybrid_exact_blue_black_and_delayed_owner_sacrifice(self):
  b=board(m.SLAVE);self.assertEqual(b.cost('source'),[3,1,1,0,0,0]);self.assertFalse(any(x[0]=='choose_dialog' for x in b.steps));self.assertEqual(b.objects['first']['zone'],'graveyard');self.assertEqual(b.objects['first']['player'],b.owners['first']);self.assertTrue(any(x[0]=='cleanup' for x in b.steps))
 def test_split_second_real_response_not_raw_query(self):
  b=board(m.WORD);self.assertIn(('cast_response','probe','','',0,0,0,0,0),b.steps);self.assertFalse(any(x[0] in ('can_cast','can_target_creature') for x in b.steps));self.assertTrue(any(x[0]=='assert_zone_multiplicity' and x[5]==1 and x[4]==1 for x in b.steps))
 def test_free_mv_two_actual_zone_selection_after_cast(self):
  b=board(m.KARI);self.assertEqual(int(ORACLE['Grizzly Bears']['cmc']),2);c=next(i for i,x in enumerate(b.steps) if x[0]=='cast');z=next(i for i,x in enumerate(b.steps) if x[0]=='choose_zone_card');self.assertLess(c,z);self.assertEqual(b.objects['free']['zone'],'battlefield');self.assertEqual(b.wallet[0],list(m.ZERO));self.assertEqual([x[1] for x in b.steps if x[0]=='cast'],['source'])
 def test_real_die_both_seats_no_info_ack_or_die_setter(self):
  for p in (0,1):
   b=board(m.HAMMER,p);self.assertTrue(1<=m.die_result()<=6);self.assertEqual(b.life[1-p],18-m.die_result());self.assertEqual(b.stats('first'),(2,2));self.assertFalse(any(x[0] in ('choose_dialog','choose_number','set_counter') for x in b.steps))
 def test_mandatory_block_uses_native_event_picker_and_real_damage(self):
  b=board(m.WILL);self.assertEqual([x[1] for x in b.steps if x[0]=='choose_target'],['first','second','third','attacker']);self.assertFalse(any(x[0]=='block' for x in b.steps));self.assertIn(('assert_card','first','','blocking_count',0,1,0,0,0),b.steps);self.assertEqual(b.objects['first']['zone'],'graveyard');self.assertEqual(b.life,[20,20])
 def test_no_injected_state_and_reproducible_serialization(self):
  for c in m.MODES:
   a,b=board(c),board(c);self.assertEqual((a.setup,a.steps),(b.setup,b.steps));self.assertFalse(any(x[0] in ('bind_internal_effect','set_counter','spawn_token','set_life') for x in a.steps));self.assertEqual(a.owners['first'],1)

def variant(c,k,p=0):
 n=next(n for n,x in m.profiles()['sources'].items() if x['registry']['csvid']==c);b=m.Board(c,n,k,p,ROWS,ORACLE);b.run();return b
class MatrixGuards(unittest.TestCase):
 def test_all_variants_have_real_payment_and_stable_serialization(self):
  for c in m.MODES:
   for v in m.variants({'csvid':c}):
    k,p=v.rsplit('_',1);a,b=variant(c,k,int(p)),variant(c,k,int(p));self.assertEqual((a.setup,a.steps),(b.setup,b.steps));self.assertTrue(any(s[0]=='cast' and s[1]=='source' for s in a.steps));self.assertFalse(any(s[0] in ('set_counter','set_life','bind_internal_effect','spawn_token') for s in a.steps))
 def test_distinct_phyrexian_vectors_preserve_generic_and_real_life(self):
  for p in (0,1):
   for k,fee,life in [('mana_only',[3,0,0,0,2,0],20),('all_life',[3,0,0,0,0,0],16)]:
    b=variant(m.ACT,k,p);self.assertEqual(b.cost('source'),fee);self.assertEqual(b.life[p],life)
 def test_short_generic_counts_all_usable_sources(self):
  for c in m.MODES:
   for p in (0,1):
    if 'short_generic' not in m.EXTRA[c][p]:continue
    b=variant(c,'short_generic',p);self.assertFalse(any('Land' in ORACLE[o['name']]['type_line'] and o['zone']=='battlefield' for o in b.objects.values()));self.assertTrue(any(s[0]=='cast' and s[1]=='source' and s[5]==0 for s in b.steps));self.assertFalse(any(s[0] in ('choose_target','choose_number') for s in b.steps))
 def test_hybrid_two_vectors_and_black_requirement(self):
  self.assertEqual(variant(m.SLAVE,'red_hybrid').cost('source'),[3,1,0,0,1,0]);b=variant(m.SLAVE,'short_black');self.assertTrue(any(s[0]=='set_mana' and s[4]==0 and s[8]==1 and s[5]==0 for s in b.steps));self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps))
 def test_owner_bounce_preserves_actual_original_hand_and_rebind(self):
  for c in m.MODES:
   if c==m.WILL:continue
   for p in (0,1):
    b=variant(c,'owner_bounce',p);self.assertEqual(b.objects['first']['zone'],'hand');self.assertEqual(b.objects['first']['player'],1-p);self.assertEqual(b.owners['first'],1-p);self.assertTrue(any(s[0]=='bind_hand' and s[1]=='first' and s[4]==1-p for s in b.steps))
 def test_disharmony_real_timing_and_empty_attacker_negatives(self):
  for k in ('main_denied','late_denied','empty_combat'):
   b=variant(m.DISH,k);self.assertTrue(any(s[0]=='cast' and s[5]==0 for s in b.steps));self.assertFalse(any(s[0]=='choose_target' for s in b.steps))
 def test_word_real_mana_exception_and_separate_nonmana_prohibition(self):
  b=variant(m.WORD,'mana_allowed');self.assertTrue(any(s[0]=='activate_response' and s[5]==1 for s in b.steps));self.assertIn(('assert_mana','','','',1,2,0,0,0),b.steps)
  b=variant(m.WORD,'activation_block');self.assertTrue(any(s[0]=='activate_response' and s[5]==0 for s in b.steps));self.assertIn(('require_card','probe','','tapped',0,0,0,0,0),b.steps)
 def test_kari_optional_human_and_ai_no_hand_only(self):
  for k in ('decline','free_zero','no_eligible','empty_hand'):
   b=variant(m.KARI,k);self.assertEqual([s[0] for s in b.steps if s[0] in ('choose_optional_zone','choose_zone_card')],['choose_optional_zone'] if k in ('decline','no_eligible') else ['choose_zone_card'] if k=='free_zero' else [])
  self.assertEqual([(k,s[0]) for k in m.EXTRA[m.KARI][1] for s in variant(m.KARI,k,1).steps if s[0] in ('choose_optional_zone','choose_zone_card')],[('owner_bounce','choose_optional_zone')])
 def test_vehicle_uses_real_free_creature_and_real_crew_not_animation_setter(self):
  b=variant(m.KARI,'vehicle');self.assertEqual(b.objects['first']['name'],'Sky Skiff');self.assertEqual(b.objects['free']['name'],'Grizzly Bears');self.assertTrue(any(s[0]=='activate' and s[1]=='first' for s in b.steps));self.assertTrue(any(s[0]=='attack' and s[1]=='first' for s in b.steps));self.assertEqual(b.tapped['free'],1)
 def test_mandatory_blocks_have_actual_recipient_roles_and_no_manual_block(self):
  for p in (0,1):
   b=variant(m.WILL,'recipient_enemy',p);self.assertEqual(b.current,p);self.assertTrue(any(s[0]=='choose_target' and s[1]=='attacker' and s[4]==1-p for s in b.steps));self.assertFalse(any(s[0]=='block' for s in b.steps));self.assertEqual(b.objects['first']['player'],p)
 def test_zero_creatures_uses_true_targetless_subset_and_attacking_exclusion(self):
  b=variant(m.WILL,'zero_creatures');self.assertFalse(any(s[0]=='choose_target' for s in b.steps));self.assertTrue(any(s[0]=='attack' and s[1]=='attacker' for s in b.steps));self.assertEqual(b.life,[16,20])
 def test_replay_restores_real_rng_and_identical_paid_scene(self):
  for c in m.MODES:
   b=variant(c,'replay');ops=[s[0] for s in b.steps];self.assertEqual([x for x in ops if x in ('capture','restore','record_state','assert_recorded_state','ai_roundtrip')],['capture','record_state','ai_roundtrip','restore','assert_recorded_state']);self.assertEqual(sum(x=='cast' and s[1]=='source' for x,s in zip(ops,b.steps)),2)
 def test_actual_zero_target_offer_cancel_is_before_cast_without_fizzle_mode(self):
  for p in (0,1):
   b=variant(m.WILL,'zero_creatures',p);ops=[s[0] for s in b.steps];self.assertEqual(ops.count('choose_cancel_target'),1);self.assertLess(ops.index('choose_player'),ops.index('choose_cancel_target'));self.assertLess(ops.index('choose_cancel_target'),ops.index('cast'));self.assertTrue(any(s[0]=='cast' and s[5]==1 for s in b.steps));self.assertEqual(b.life[p],16)
 def test_actual_optional_hand_offer_declines_without_spending_retained_bounce(self):
  for p in (0,1):
   b=variant(m.KARI,'owner_bounce',p);self.assertEqual([s[0] for s in b.steps if s[0]=='choose_optional_zone'],['choose_optional_zone']);self.assertTrue(any(s[0]=='cast' and s[1]=='answer' and s[5]==1 for s in b.steps));self.assertEqual(b.objects['first']['player'],1-p);self.assertEqual(b.objects['first']['zone'],'hand')
