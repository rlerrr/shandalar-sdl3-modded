"""Installed ordinary discovery uses only local pinned profile records."""
from pathlib import Path
from copy import deepcopy
import sys,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import dash_creature_payment_riders_recipes as m
class DashContracts(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  p=m.profiles();cls.o={n:v['oracle'] for n,v in (p['sources']|p['witnesses']).items()};cls.rows={n:v['registry'] for n,v in (p['sources']|p['witnesses']).items()};cls.names={r['csvid']:n for n,r in cls.rows.items()}
 def board(self,c):return m.trial(c,self.names[c],'dash_0',self.rows,self.o)
 def test_exact_whole_record_version_and_scope(self):
  m.validate_witnesses(self.o,self.rows)
  for c in m.SOURCES:
   r=self.o[self.names[c]];s=m.classify(r,c);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=r['oracle_text'],variants=m.variants(s));m.spec(d,r)
   for v in (True,2.0,'2'):
    with self.assertRaises(ValueError):m.spec(dict(d,version=v),r)
   for f in ('mana_cost','oracle_text','keywords','power'):
    bad=deepcopy(r);bad[f]='changed' if isinstance(bad[f],str) else ['changed']
    with self.assertRaises(ValueError):m.classify(bad,c)
   with self.assertRaises(ValueError):m.require_variants(s,['invented_0'])
 def test_witness_identity_drift_rejected(self):
  rows=deepcopy(self.rows);rows['Grizzly Bears']['csvid']+=1
  with self.assertRaises(ValueError):m.validate_witnesses(self.o,rows)
 def test_actual_dash_fee_and_residual_vs_printed_cost(self):
  for c in m.SOURCES:
   b=self.board(c);s=m.classify(self.o[self.names[c]],c);cast=next(i for i,x in enumerate(b.steps) if x[0]=='cast');wallet={x[8]:x[5] for x in b.steps[:cast] if x[0]=='set_mana' and x[4]==0};self.assertEqual([wallet[i] for i in range(6)],[max(a,d) for a,d in zip(s['payment'],s['dash_payment'])]);self.assertEqual([x[5] for x in b.steps if x[0]=='choose_dialog'],[0]);self.assertTrue(any(x[0]=='turn' and x[4]==0 for x in b.steps[:cast]))
 def test_fresh_real_attack_and_physical_next_end_owner_return(self):
  for c in m.SOURCES:
   b=self.board(c);self.assertEqual(b.objects['source']['zone'],'hand');self.assertEqual(b.true_owner['source'],0);self.assertTrue(any(x[0]=='attack' and x[1]=='source' and x[5]==1 for x in b.steps));self.assertTrue(any(x[0]=='advance_turn' for x in b.steps));self.assertFalse({x[0] for x in b.steps}&{'set_life','set_tapped','add_counter','bind_internal_effect','set_x_value'})
 def test_Shamaan_entry_and_Forerunners_count_derive_from_printed_records(self):
  b=self.board(m.SHAMAN);self.assertEqual(b.life[1],16);self.assertTrue(any(x[0]=='assert_card' and x[1]=='source' and x[3]=='power' and x[5]==4 for x in b.steps));self.assertEqual(b.pumps,{})
  b=self.board(m.FORERUNNERS);self.assertEqual(b.life[1],18);self.assertTrue(any(x[0]=='assert_card' and x[1]=='source' and x[3]=='power' and x[5]==2 for x in b.steps));self.assertEqual(self.o[self.names[m.FORERUNNERS]]['power'],'*')
 def test_pending_raw_zone_hand_instance_and_logical_hand_zero(self):
  for c in m.SOURCES:
   b=self.board(c);self.assertTrue(any(x[0]=='require_card' and x[1]=='source' and x[3]=='in_hand' and x[5]==0 for x in b.steps));self.assertTrue(any(x[0]=='assert_zone_multiplicity' and x[7]==c and x[6]==0 and x[5]==1 for x in b.steps))


class DashMatrixContracts(unittest.TestCase):
 setUpClass=DashContracts.__dict__['setUpClass']
 def board(self,c,m,p=0):return m0.trial(c,self.names[c],m+'_'+str(p),self.rows,self.o)
 def test_all_variants_construct_without_synthetic_actions(self):
  for c in m.SOURCES:
   for v in m.variants(dict(csvid=c)):
    b=m.trial(c,self.names[c],v,self.rows,self.o);self.assertTrue(b.steps);self.assertFalse({s[0] for s in b.steps}&{'set_life','set_tapped','add_counter','bind_internal_effect','set_x_value'})
 def test_normal_real_cost_no_fresh_Haste_and_no_owner_return(self):
  for c in m.SOURCES:
   b=self.board(c,'normal');self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertTrue(any(s[0]=='attack' and s[1]=='source' and s[5]==0 for s in b.steps));self.assertEqual(sum(s[0]=='choose_dialog' for s in b.steps),int(c not in (m.SHAMAN,m.ZURGO)))
 def test_actual_short_wrong_color_and_countered_cost_paths(self):
  for c in m.SOURCES:
   for mode in ('short','wrong_color'):
    b=self.board(c,mode);self.assertEqual(b.objects['source']['zone'],'hand');self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps))
   b=self.board(c,'counter');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['answer']['zone'],'graveyard');self.assertTrue(any(s[0]=='cast_response' for s in b.steps))
 def test_Donate_real_controller_change_keeps_true_owner_and_return(self):
  for c in m.SOURCES:
   b=self.board(c,'owner_return');self.assertEqual(b.objects['source']['player'],b.owner);self.assertEqual(b.true_owner['source'],b.owner);self.assertEqual(b.objects['source']['zone'],'hand');self.assertEqual(b.objects['gift']['zone'],'graveyard');self.assertTrue(any(s[0]=='bind_permanent_copy' and s[1]=='source' and s[4]==b.foe for s in b.steps))
 def test_whole_entry_count_and_block_restriction_riders(self):
  for mode in ('own_entry','repeat_entry'):
   b=self.board(m.SHAMAN,mode);self.assertTrue(any(s[0]=='assert_card' and s[1]=='entrant' and s[3]=='power' and s[5]==4 for s in b.steps));self.assertEqual(b.pumps,{})
  b=self.board(m.SHAMAN,'foe_entry');self.assertFalse(any(s[0]=='assert_card' and s[1]=='entrant' and s[3]=='power' and s[5]==4 for s in b.steps))
  b=self.board(m.FORERUNNERS,'own_count');self.assertTrue(any(s[0]=='assert_card' and s[1]=='source' and s[3]=='power' and s[5]==3 for s in b.steps));self.assertEqual(self.board(m.FORERUNNERS,'trample').life[1],19)
  for c,mode,value in ((m.IMP,'ground_block',0),(m.IMP,'air_block',1),(m.IMP,'cannot_block',0),(m.ZURGO,'block_one',1),(m.ZURGO,'block_two',0)):self.assertTrue(any(s[0]=='block' and s[5]==value for s in self.board(c,mode).steps))
 def test_real_Warbringers_reduce_only_own_Dash_generic_and_stack_to_floor(self):
  for mode,fee in (('discount',[1,1,0,0,0,0]),('two_discounts',[0,1,0,0,0,0])):
   b=self.board(m.WARBRINGER,mode);i=next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='dasher');wallet={s[8]:s[5] for s in b.steps[:i] if s[0]=='set_mana' and s[4]==0};self.assertEqual([wallet[c] for c in range(6)],fee);self.assertEqual(b.objects['dasher']['zone'],'hand')
  for mode in ('foe_discount','discount_removed'):self.assertEqual(self.board(m.WARBRINGER,mode).objects['dasher']['zone'],'hand')
  b=self.board(m.WARBRINGER,'normal_not_discounted');self.assertEqual(b.objects['dasher']['zone'],'battlefield')
 def test_real_recast_and_snapshot_restore(self):
  for c in m.SOURCES:
   b=self.board(c,'recast');self.assertEqual(sum(s[0]=='cast' and s[1]=='source' for s in b.steps),2);self.assertTrue(any(s[0]=='bind_hand_copy' for s in b.steps));b=self.board(c,'snapshot');self.assertEqual(b.steps[0][0],'capture');self.assertEqual(b.steps[-1][0],'assert_recorded_state')
m0=m


class ActualFixtureCorrectionContracts(unittest.TestCase):
 setUpClass=DashContracts.__dict__['setUpClass']
 board=DashMatrixContracts.board
 def test_new_bear_ordinal_fresh_entry_untapped_and_real_second_turn(self):
  for mode in ('own_entry','repeat_entry'):
   b=self.board(m.SHAMAN,mode);self.assertTrue(any(s[0]=='bind_permanent_copy' and s[1]=='entrant' and s[7]==1 for s in b.steps))
  for c in m.SOURCES:
   b=self.board(c,'recast');self.assertEqual(b.steps[887][0:4],('assert_card','source','','tapped'));self.assertEqual(b.steps[887][5],0);self.assertEqual(sum(s[0]=='advance_scheduled_turn' for s in b.steps),int(c==m.FORERUNNERS))
