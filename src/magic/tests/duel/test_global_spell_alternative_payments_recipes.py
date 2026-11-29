"""Source-relative whole records and authentic sparse payment contracts."""
from pathlib import Path
from copy import deepcopy
import sys,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import global_spell_alternative_payments_recipes as m
class GlobalPaymentControls(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  p=m.profiles();cls.o={n:v['oracle'] for n,v in (p['sources']|p['witnesses']).items()};cls.rows={n:v['registry'] for n,v in (p['sources']|p['witnesses']).items()};cls.names={r['csvid']:n for n,r in cls.rows.items()}
 def board(self,c,p=0):return m.trial(c,self.names[c],('bilateral' if c in (m.ALUREN,m.DREAM) else 'paid')+'_'+str(p),self.rows,self.o)
 def test_whole_source_header_and_strict_version(self):
  m.validate_witnesses(self.o,self.rows)
  for c in m.SOURCES:
   r=self.o[self.names[c]];s=m.classify(r,c);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=r['oracle_text'],variants=m.variants(s));m.spec(d,r)
   for v in (True,2.0,'2'):
    with self.assertRaises(ValueError):m.spec(dict(d,version=v),r)
   for k in ('mana_cost','oracle_text','keywords'):
    bad=deepcopy(r);bad[k]='changed' if isinstance(bad[k],str) else ['changed']
    with self.assertRaises(ValueError):m.classify(bad,c)
 def test_exact_scope_and_whole_witness_identity(self):
  self.assertEqual(sum(len(v) for v in m.CONTROL_VARIANTS.values()),8)
  for c in m.SOURCES:
   with self.assertRaises(ValueError):m.require_variants(dict(csvid=c),['invented_0'])
  rows=deepcopy(self.rows);rows['Scaled Wurm']['csvid']+=1
  with self.assertRaises(ValueError):m.validate_witnesses(self.o,rows)
 def test_source_really_paid_before_grant(self):
  for c in m.SOURCES:
   b=self.board(c);ops=b.steps;cast=next(i for i,s in enumerate(ops) if s[0]=='cast' and s[1]=='source');self.assertTrue(any(s[0]=='turn' and s[4]==0 for s in ops[:cast]));self.assertTrue(any(s[0]=='require_card' and s[1]=='source' and s[3]=='in_hand' and s[5]==0 for s in ops));self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertEqual(b.pools,[list(m.ZERO),list(m.ZERO)])
 def test_five_colors_and_actual_AI_policy_admission(self):
  for c in (m.FIST,m.JODAH):
   for p in (0,1):
    b=self.board(c,p);self.assertEqual(b.objects['spell']['name'],'Scaled Wurm');self.assertEqual(b.cost('spell'),[7,0,0,1,0,0]);self.assertEqual(sum(m.WUBRG),5);self.assertTrue(any(s[0]=='choose_zone_card' and s[4]==p and s[5]==self.rows['Scaled Wurm']['csvid'] for s in b.steps))
 def test_bilateral_uses_actual_live_link_not_fabricated_grant(self):
  for c in (m.ALUREN,m.DREAM):
   b=self.board(c);self.assertTrue(any(s[0]=='can_activate_linked_legacy' and s[1]=='source' and s[4]==1 and s[7]==0 for s in b.steps));self.assertTrue(any(s[0]=='activate_linked_legacy' and s[1]=='source' and s[4]==1 and s[7]==0 for s in b.steps));self.assertEqual(b.objects['foe_spell']['zone'],'battlefield')
   from generate_cases import validate_linked_legacy_action
   for s in b.steps:
    if s[0] in ('can_activate_linked_legacy','activate_linked_legacy'):validate_linked_legacy_action(m.transport(s,{}))
 def test_distinct_actual_discard_and_zero_cost_zombie(self):
  b=self.board(m.DREAM);self.assertTrue(all(b.objects[r]['zone']=='graveyard' for r in ('discard','foe_discard')));self.assertEqual(sum(s[0]=='choose_zone_card' for s in b.steps),4);self.assertEqual(self.o['Giant Growth']['colors'],['G'])
  b=self.board(m.ROOF);self.assertEqual(b.objects['spell']['name'],'Walking Corpse');self.assertEqual(b.cost('spell'),[1,1,0,0,0,0]);self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps))
 def test_pending_raw_source_count_is_one_logical_hand_zero(self):
  for c in m.SOURCES:
   b=self.board(c);self.assertTrue(any(s[0]=='require_card' and s[1]=='source' and s[3]=='in_hand' and s[5]==0 for s in b.steps));self.assertTrue(any(s[0]=='assert_zone_multiplicity' and s[7]==c and s[6]==0 and s[5]==1 for s in b.steps))
 def test_no_synthetic_history_or_child_reannouncement(self):
  for c in m.SOURCES:
   b=self.board(c);self.assertFalse({s[0] for s in b.steps}&{'set_life','set_tapped','add_counter','bind_internal_effect','set_x_value'});self.assertEqual([s[1] for s in b.steps if s[0]=='announce_spell'],['source']);self.assertTrue(m.GAPS)

class GlobalPaymentMatrix(unittest.TestCase):
 setUpClass=GlobalPaymentControls.__dict__['setUpClass']
 def board(self,c,mode,p=0):return m.trial(c,self.names[c],mode+'_'+str(p),self.rows,self.o)
 def test_complete_matrix_constructs_without_injected_effects(self):
  self.assertEqual(sum(len(m.variants(dict(csvid=c))) for c in m.SOURCES),80)
  for c in m.SOURCES:
   for v in m.variants(dict(csvid=c)):
    b=m.trial(c,self.names[c],v,self.rows,self.o);self.assertTrue(b.steps);self.assertFalse({s[0] for s in b.steps}&{'set_life','set_tapped','add_counter','bind_internal_effect','set_x_value'})
 def test_independent_full_price_cast_precedes_provider(self):
  for c in m.SOURCES:
   b=self.board(c,'normal');self.assertEqual([s[1] for s in b.steps if s[0]=='cast'],['spell','source']);self.assertEqual(b.objects['spell']['zone'],'battlefield');self.assertEqual(b.pools,[list(m.ZERO),list(m.ZERO)])
 def test_missing_color_has_no_fabricated_offer_or_fee(self):
  for c in (m.FIST,m.JODAH):
   for p in (0,1):
    b=self.board(c,'wrong_color',p);self.assertEqual(b.pools[p],[1,1,1,0,1,1]);self.assertEqual(b.objects['spell']['zone'],'hand');self.assertFalse(any(s[0]=='choose_zone_card' for s in b.steps))
 def test_controller_scope_uses_real_foe_cast_rejection(self):
  for c in (m.FIST,m.JODAH,m.ROOF,m.OMNI):
   b=self.board(c,'opponent');self.assertTrue(any(s[0]=='cast' and s[1]=='foe_spell' and s[5]==0 for s in b.steps));self.assertEqual(b.objects['foe_spell']['zone'],'hand')
 def test_removal_and_multiple_sources_preserve_physical_identity(self):
  for c in m.SOURCES:
   b=self.board(c,'remove');self.assertEqual(b.objects['source']['zone'],'hand' if c==m.JODAH else 'graveyard');self.assertEqual(b.objects['spell']['zone'],'battlefield')
   b=self.board(c,'two_sources');self.assertTrue(all(b.objects[r]['zone']=='battlefield' for r in ('source','second','spell')))
   if c==m.DREAM:self.assertEqual(b.objects['discard']['zone'],'graveyard');self.assertEqual(sum(s[0]=='choose_zone_card' and s[5]==self.rows['Giant Growth']['csvid'] for s in b.steps),1)
 def test_real_target_Kicker_and_shared_color_costs(self):
  for c in (m.FIST,m.JODAH,m.OMNI,m.DREAM):
   b=self.board(c,'target');self.assertEqual(b.buffs['target'],3);self.assertEqual(b.objects['spell']['zone'],'graveyard');self.assertTrue(any(s[0]=='choose_target' and s[1]=='target' for s in b.steps))
  b=self.board(m.OMNI,'additional');self.assertEqual(b.objects['target']['zone'],'hand');self.assertEqual(len(b.library[0]),3);self.assertTrue(any(s[0]=='choose_dialog' and s[5]==0 for s in b.steps))
  b=self.board(m.DREAM,'multicolor');self.assertEqual(b.objects['discard']['zone'],'graveyard');self.assertIn('G',self.o['Raging Kavu']['colors']);self.assertEqual(self.o['Forest']['colors'],[])
 def test_pending_parent_timing_Flying_and_replay_are_real(self):
  for c in (m.FIST,m.JODAH,m.OMNI,m.ALUREN,m.DREAM):
   b=self.board(c,'flash' if c==m.ALUREN else 'offturn_instant');self.assertTrue(any(s[0]=='activate_response' for s in b.steps));self.assertEqual(b.objects['parent']['zone'],'graveyard');self.assertEqual(len(b.library[1]),3)
  b=self.board(m.JODAH,'flight');self.assertEqual(b.life[1],16);self.assertEqual(sum(s[0]=='advance_scheduled_turn' for s in b.steps),2)
  for c in m.SOURCES:
   b=self.board(c,'replay');self.assertEqual(b.steps[0][0],'capture');self.assertEqual(b.steps[-1][0],'assert_recorded_state')
 def test_provider_counter_and_other_zone_Flashback_keep_real_fees(self):
  for c in m.SOURCES:
   b=self.board(c,'counter_provider');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['answer']['zone'],'graveyard');self.assertEqual(b.objects['spell']['zone'],'hand');self.assertTrue(any(s[0]=='cast_response' for s in b.steps))
  b=self.board(m.OMNI,'flashback');self.assertEqual(b.objects['grave_spell']['zone'],'exile');self.assertEqual(len(b.library[0]),3);self.assertTrue(any(s[0]=='cast_graveyard' for s in b.steps));self.assertEqual(self.o['Think Twice']['mana_cost'],'{1}{U}')
