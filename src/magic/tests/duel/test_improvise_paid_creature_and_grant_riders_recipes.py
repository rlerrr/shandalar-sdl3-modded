"""Ordinary installed discovery, source-relative pinned data only."""
from pathlib import Path
from copy import deepcopy
import sys,unittest
HERE=Path(__file__).resolve().parent
ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file())
sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import improvise_paid_creature_and_grant_riders_recipes as m
class ImproviseContracts(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  p=m.profiles();cls.oracle={n:v['oracle'] for n,v in (p['sources']|p['witnesses']).items()};cls.rows={n:v['registry'] for n,v in (p['sources']|p['witnesses']).items()};cls.names={v['csvid']:n for n,v in cls.rows.items()}
 def board(self,c):return m.trial(c,self.names[c],'paid_0',self.rows,self.oracle)
 def test_complete_whole_records_and_parameters(self):
  m.validate_witnesses(self.oracle,self.rows)
  for c in m.SOURCES:
   r=self.oracle[self.names[c]];s=m.classify(r,c);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=r['oracle_text'],variants=m.variants(s));m.spec(d,r)
   for v in (True,2.0,'2'):
    with self.assertRaises(ValueError):m.spec(dict(d,version=v),r)
   for f in ('mana_cost','oracle_text','keywords'):
    changed=deepcopy(r);changed[f]='changed' if isinstance(changed[f],str) else ['changed']
    with self.assertRaises(ValueError):m.classify(changed,c)
 def test_scope_and_witness_drift_fail_closed(self):
  for c in m.SOURCES:
   with self.assertRaises(ValueError):m.require_variants(dict(csvid=c),['invented_0'])
  rows=deepcopy(self.rows);rows['Spellbook']['csvid']+=1
  with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,rows)
 def test_actual_paid_main_entry_and_artifact_taps(self):
  for c in m.SOURCES:
   b=self.board(c);self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertEqual(b.pools,[list(m.ZERO)]*2);self.assertTrue(all(b.tapped['artifact'+str(i)] for i in range(2)));self.assertFalse(b.tapped['foe_artifact']);self.assertFalse(b.tapped['nonartifact']);self.assertTrue(any(s[0]=='turn' and s[4]==0 for s in b.steps));self.assertFalse({s[0] for s in b.steps}&{'set_tapped','add_counter','set_life','set_x_value','bind_internal_effect'})
 def test_generic_discount_never_pays_colored_requirements(self):
  for c in m.SOURCES:
   if c==m.STATUARY:continue
   b=self.board(c);cast=next(i for i,s in enumerate(b.steps) if s[0]=='cast');wallet={s[8]:s[5] for s in b.steps[:cast] if s[0]=='set_mana' and s[4]==0};cost=b.cost('source');self.assertEqual([wallet[i] for i in range(6)],[cost[0]-2,*cost[1:]])
 def test_Statuary_is_really_paid_before_own_nonartifact_grant(self):
  b=self.board(m.STATUARY);self.assertEqual([s[1] for s in b.steps if s[0]=='cast'],['source','granted']);self.assertEqual([s[1] for s in b.steps if s[0]=='choose_target'],['artifact0','artifact1','source']);self.assertEqual(b.objects['granted']['zone'],'battlefield');self.assertTrue(b.tapped['source']);self.assertEqual(self.oracle['Hill Giant']['mana_cost'],'{3}{R}')
 def test_pending_source_raw_hand_instance_and_logical_hand_zero(self):
  for c in m.SOURCES:
   b=self.board(c);self.assertTrue(any(s[0]=='assert_card' and s[1]=='source' and s[3]=='in_hand' and s[5]==0 for s in b.steps));self.assertTrue(any(s[0]=='assert_zone_multiplicity' and s[4]==0 and s[6]==0 and s[7]==c and s[5]==1 for s in b.steps))


class ImproviseMatrixContracts(unittest.TestCase):
 setUpClass=ImproviseContracts.__dict__['setUpClass']
 def board(self,c,mode,p=0):return m.trial(c,self.names[c],mode+'_'+str(p),self.rows,self.oracle)
 def test_all_whole_variants_construct_with_no_fabricated_effects(self):
  for c in m.SOURCES:
   for v in m.variants(dict(csvid=c)):
    b=m.trial(c,self.names[c],v,self.rows,self.oracle);self.assertTrue(b.steps);self.assertFalse({s[0] for s in b.steps}&{'set_tapped','add_counter','set_life','set_x_value','bind_internal_effect'})
 def test_all_underfunded_and_illegal_payers_reject_physically(self):
  for c in m.SOURCES:
   for mode in ('short','tapped_artifacts','foe_artifacts','nonartifacts'):
    b=self.board(c,mode);r='granted' if c==m.STATUARY else 'source';self.assertEqual(b.objects[r]['zone'],'hand');self.assertTrue(any(s[0]=='cast' and s[1]==r and s[5]==0 for s in b.steps));self.assertEqual(sum(s[0]=='choose_dialog' for s in b.steps),0)
 def test_countered_source_still_paid_all_artifact_taps(self):
  for c in m.SOURCES:
   b=self.board(c,'counter');r='granted' if c==m.STATUARY else 'source';self.assertEqual(b.objects[r]['zone'],'graveyard');self.assertEqual(b.objects['answer']['zone'],'graveyard');self.assertTrue(b.tapped['artifact0'] and b.tapped['artifact1'])
 def test_actual_normal_fee_and_generic_floor_retain_colors(self):
  for c in m.SOURCES:
   b=self.board(c,'normal');self.assertFalse(b.tapped['artifact0']);self.assertTrue(any(s[0]=='choose_dialog' and s[5]==1 for s in b.steps))
   if c==m.STATUARY:continue
   b=self.board(c,'floor');self.assertEqual(sum(s[0]=='choose_target' for s in b.steps),b.cost('source')[0]);self.assertEqual(b.pools[0],list(m.ZERO));self.assertFalse(b.tapped['artifact6'])
 def test_fresh_sick_artifact_can_improvise_without_its_tap_ability(self):
  for c in m.SOURCES:
   if c==m.STATUARY:continue
   b=self.board(c,'fresh_artifact');self.assertEqual([s[1] for s in b.steps if s[0]=='cast'],['artifact1','source']);self.assertTrue(any(s[0]=='assert_card' and s[1]=='artifact1' and s[3]=='sick' and s[5]==1 for s in b.steps));self.assertTrue(b.tapped['artifact1'])
 def test_Haste_Trample_Fen_scope_Flying_and_Menace_actual_combat(self):
  self.assertEqual(self.board(m.GIANT,'fresh_combat').life[1],16);self.assertEqual(self.board(m.GIANT,'trample').life[1],18)
  for c,mode in ((m.FEN,'artifact_block'),(m.RAIDERS,'ground_block')):self.assertTrue(any(s[0]=='block' and s[5]==0 for s in self.board(c,mode).steps))
  for mode,blocked in (('menace_single',0),('menace_two',1)):
   b=self.board(m.BRAWLER,mode);self.assertTrue(any(s[0]=='assert_card' and s[1]=='source' and s[3]=='blocked' and s[5]==blocked for s in b.steps));self.assertFalse(any(s[0]=='combat_damage' for s in b.steps))
 def test_Statuary_own_nonartifact_only_and_real_removal(self):
  for mode in ('artifact_negative','opponent_negative','source_removed'):
   b=self.board(m.STATUARY,mode);self.assertEqual(b.objects['granted']['zone'],'hand')
   if mode=='artifact_negative':self.assertIn('Artifact',self.oracle[b.objects['granted']['name']]['type_line'])
   elif mode=='opponent_negative':self.assertEqual(b.objects['granted']['player'],1)
   else:self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['remove']['zone'],'graveyard')

class MenaceBoundaryCorrectionContracts(unittest.TestCase):
 setUpClass=ImproviseContracts.__dict__['setUpClass']
 board=ImproviseMatrixContracts.board
 def test_single_possible_defender_is_rejected_before_final_boundary(self):
  b=self.board(m.BRAWLER,'menace_single');self.assertEqual([s[5] for s in b.steps if s[0]=='block'],[0]);self.assertTrue(any(s[0]=='assert_card' and s[1]=='source' and s[3]=='blocked' and s[5]==0 for s in b.steps))
  b=self.board(m.BRAWLER,'menace_two');self.assertEqual([s[5] for s in b.steps if s[0]=='block'],[1,1])
