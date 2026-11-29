"""Self-contained source-relative whole record and real-payment guards."""
from pathlib import Path
from copy import deepcopy
import unittest,sys
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import hand_nonmana_creature_alternative_payments_recipes as m
class HandCreatureAlternativeContracts(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  p=m.profiles();cls.o={n:v['oracle'] for n,v in (p['sources']|p['witnesses']).items()};cls.rows={n:v['registry'] for n,v in (p['sources']|p['witnesses']).items()};cls.names={r['csvid']:n for n,r in cls.rows.items()}
 def board(self,c):return m.trial(c,self.names[c],'alternative_0',self.rows,self.o)
 def test_exact_whole_source_header_and_version(self):
  m.validate_witnesses(self.o,self.rows)
  for c in m.SOURCES:
   r=self.o[self.names[c]];shape=m.classify(r,c);d=dict(family=m.FAMILY,version=2,params=shape,oracle_text=r['oracle_text'],variants=m.variants(shape));m.spec(d,r)
   for v in (True,2.0,'2'):
    with self.assertRaises(ValueError):m.spec(dict(d,version=v),r)
   for field in ('mana_cost','power','oracle_text','keywords'):
    bad=deepcopy(r);bad[field]='changed' if isinstance(bad[field],str) else ['changed']
    with self.assertRaises(ValueError):m.classify(bad,c)
 def test_exact_scope_and_witness_identity(self):
  for c in m.SOURCES:
   with self.assertRaises(ValueError):m.require_variants(dict(csvid=c),['invented_0'])
  rows=deepcopy(self.rows);rows['Forest']['csvid']+=1
  with self.assertRaises(ValueError):m.validate_witnesses(self.o,rows)
 def test_actual_hand_exile_typed_green_cards_and_variable_land_PT(self):
  b=self.board(m.RIDER);self.assertTrue(all(b.objects[r]['zone']=='exile' for r in ('pitch0','pitch1')));self.assertEqual(b.pt('source'),(3,3));self.assertEqual(b.pools[0],b.cost('source'));self.assertEqual([s[5] for s in b.steps if s[0]=='choose_zone_card'],[self.rows['Grizzly Bears']['csvid'],self.rows['Giant Growth']['csvid']]);self.assertEqual(self.o['Forest']['colors'],[])
 def test_three_real_black_sacrifices_and_additional_six_life(self):
  for c in (m.DELRAICH,m.DEMON):
   b=self.board(c);self.assertEqual([s[1] for s in b.steps if s[0]=='choose_target'],['payer0','payer1','payer2']);self.assertTrue(all(b.objects['payer'+str(i)]['zone']=='graveyard' for i in range(3)));self.assertEqual(self.o['Walking Corpse']['colors'],['B']);self.assertEqual(self.o['Walking Corpse']['oracle_text'],'');self.assertEqual(b.life,[14 if c==m.DEMON else 20,20]);self.assertEqual(b.pools[0],b.cost('source'))
 def test_Zahid_real_tap_separate_exact_three_U(self):
  b=self.board(m.ZAHID);self.assertEqual(b.objects['payer']['zone'],'battlefield');self.assertTrue(b.tapped['payer']);self.assertEqual(b.pools[0],[1,0,1,0,0,0]);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[1]);self.assertEqual(self.o[self.names[m.ZAHID]]['mana_cost'],'{4}{U}{U}')
 def test_real_main_cast_pending_and_entry_no_synthetic_effects(self):
  for c in m.SOURCES:
   b=self.board(c);self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertTrue(any(s[0]=='turn' and s[4]==0 for s in b.steps));self.assertTrue(any(s[0]=='require_card' and s[1]=='source' and s[3]=='in_hand' and s[5]==0 for s in b.steps));self.assertTrue(any(s[0]=='assert_zone_multiplicity' and s[7]==c and s[6]==0 and s[5]==1 for s in b.steps));self.assertFalse({s[0] for s in b.steps}&{'set_life','set_tapped','add_counter','bind_internal_effect','set_x_value'})


class FullAlternativeMatrixContracts(unittest.TestCase):
 setUpClass=HandCreatureAlternativeContracts.__dict__['setUpClass']
 def board(self,c,mode,p=0):return m.trial(c,self.names[c],mode+'_'+str(p),self.rows,self.o)
 def test_all_complete_variants_construct_and_keep_actual_actions(self):
  for c in m.SOURCES:
   for v in m.variants(dict(csvid=c)):
    b=m.trial(c,self.names[c],v,self.rows,self.o);self.assertTrue(b.steps);self.assertFalse({s[0] for s in b.steps}&{'set_life','set_tapped','add_counter','bind_internal_effect','set_x_value'})
 def test_paid_normal_keeps_alternative_resources_and_life(self):
  for c in m.SOURCES:
   for actor in (0,1):
    b=self.board(c,'normal',actor);self.assertEqual(b.pools[actor],list(m.ZERO));self.assertEqual(b.life,[20,20])
    if c==m.RIDER:self.assertTrue(all(b.objects[r]['zone']=='hand' for r in ('pitch0','pitch1')))
    elif c in (m.DELRAICH,m.DEMON):self.assertTrue(all(b.objects['payer'+str(i)]['zone']=='battlefield' for i in range(3)))
    else:self.assertFalse(b.tapped['payer'])
 def test_actor1_uses_actual_automatic_BF_cost_choices_only(self):
  for c in m.SOURCES:
   b=self.board(c,'alternative',1)
   if c in (m.DELRAICH,m.DEMON,m.ZAHID):self.assertFalse(any(s[0]=='choose_target' for s in b.steps))
   else:self.assertEqual(sum(s[0]=='choose_zone_card' for s in b.steps),2)
 def test_true_short_budget_and_cancel_leave_resources_unchanged(self):
  for c in m.SOURCES:
   for mode in ('short','wrong_color'):
    b=self.board(c,mode);self.assertEqual(b.objects['source']['zone'],'hand');self.assertTrue(b.tapped['land0'] and b.tapped['land1']);self.assertFalse(any(s[0] in ('choose_dialog','choose_target','choose_zone_card') for s in b.steps))
   b=self.board(c,'cancel');self.assertEqual(b.objects['source']['zone'],'hand');self.assertEqual(b.life,[20,20]);self.assertEqual(b.pools[0],b.cost('source'))
 def test_countered_costs_and_foreign_owned_payers_are_real(self):
  for c in m.SOURCES:
   b=self.board(c,'counter');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['answer']['zone'],'graveyard');self.assertTrue(any(s[0]=='cast_response' for s in b.steps))
  for c in (m.DELRAICH,m.DEMON):
   b=self.board(c,'foreign_payers');self.assertTrue(all(b.objects['payer'+str(i)]['zone']=='graveyard' and b.objects['payer'+str(i)]['player']==1 for i in range(3)))
  b=self.board(m.ZAHID,'foreign_payer');self.assertEqual(b.true_owner['payer'],1);self.assertEqual(b.objects['payer']['player'],0);self.assertTrue(b.tapped['payer'])
 def test_printed_land_count_and_actual_control_change(self):
  for mode,pt in (('own_land',(4,4)),('foe_land',(3,3)),('remove_land',(2,2)),('foreign_land',(3,3)),('control_change',(2,2))):
   b=self.board(m.RIDER,mode);self.assertEqual(b.pt('source'),pt)
  b=self.board(m.RIDER,'multicolor');self.assertEqual(b.objects['pitch0']['zone'],'exile');self.assertIn('G',self.o['Raging Kavu']['colors'])
 def test_printed_Flying_Trample_no_Haste_and_real_fresh_artifact(self):
  self.assertEqual(self.board(m.DELRAICH,'trample').life[1],16);self.assertEqual(self.board(m.DEMON,'trample').life[1],15)
  for c in (m.DEMON,m.ZAHID):self.assertTrue(any(s[0]=='block' and s[5]==0 for s in self.board(c,'flight_ground').steps))
  for c in m.SOURCES:self.assertTrue(any(s[0]=='attack' and s[5]==0 for s in self.board(c,'fresh_attack').steps))
  b=self.board(m.ZAHID,'fresh_artifact');self.assertEqual([s[1] for s in b.steps if s[0]=='cast'],['payer','source']);self.assertTrue(any(s[0]=='assert_card' and s[1]=='payer' and s[3]=='sick' and s[5]==1 for s in b.steps));self.assertTrue(b.tapped['payer'])
 def test_replay_restores_actual_costs_and_same_riders(self):
  for c in m.SOURCES:
   b=self.board(c,'replay');self.assertEqual(b.steps[0][0],'capture');self.assertEqual(b.steps[-1][0],'assert_recorded_state')
