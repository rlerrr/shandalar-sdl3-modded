"""Self-contained whole-Oracle and actual native-menu transport guards."""
from pathlib import Path
from copy import deepcopy
import sys,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import self_zone_creature_cast_payments_recipes as m
class SelfZoneControls(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  p=m.profiles();cls.o={n:v['oracle'] for n,v in (p['sources']|p['witnesses']).items()};cls.rows={n:v['registry'] for n,v in (p['sources']|p['witnesses']).items()};cls.rows.update({v['registry']['name']:v['registry'] for v in p['runtime_effects'].values()});cls.names={r['csvid']:n for n,r in cls.rows.items()}
 def board(self,c,mode='grave',actor=0):return m.trial(c,self.names[c],mode+'_'+str(actor),self.rows,self.o)
 def test_exact_whole_source_and_strict_declaration(self):
  m.validate_witnesses(self.o,self.rows)
  for c in m.SOURCES:
   r=self.o[self.names[c]];s=m.classify(r,c);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=r['oracle_text'],variants=m.variants(s));m.spec(d,r)
   for v in (True,2.0,'2'):
    with self.assertRaises(ValueError):m.spec(dict(d,version=v),r)
   for k in ('mana_cost','oracle_text','power','keywords'):
    bad=deepcopy(r);bad[k]='changed' if isinstance(bad[k],str) else ['changed']
    with self.assertRaises(ValueError):m.classify(bad,c)
 def test_complete_sparse_scope_and_witness_drift(self):
  self.assertEqual(sum(len(v) for v in m.CONTROL_VARIANTS.values()),8)
  for c in m.SOURCES:
   with self.assertRaises(ValueError):m.require_variants(dict(csvid=c),['invented_0'])
  rows=deepcopy(self.rows);rows['Walking Corpse']['csvid']+=1
  with self.assertRaises(ValueError):m.validate_witnesses(self.o,rows)
 def test_actual_Runtime_RulesEngine_not_spell_only_wrapper(self):
  for c in m.SOURCES:
   for v in m.CONTROL_VARIANTS[c]:
    b=m.trial(c,self.names[c],v,self.rows,self.o);self.assertTrue(any(s[0]=='prepare_graveyard_abilities' for s in b.steps));self.assertTrue(any(s[0]=='bind_internal_effect' and s[1]=='rules' and s[5]==24922 for s in b.steps));self.assertTrue(any(s[0]=='require_can_activate' and s[1]=='rules' and s[5]==1 for s in b.steps));self.assertFalse(any(s[0]=='cast_graveyard' for s in b.steps));self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[1])
 def test_Phoenix_fixed_five_colors_and_printed_cast_draw(self):
  b=self.board(m.PHOENIX);self.assertEqual(m.classify(self.o[self.names[m.PHOENIX]],m.PHOENIX)['grave_fee'],[0,1,1,1,1,1]);self.assertEqual(b.counters['source'],2);self.assertEqual(len(b.library[0]),3);self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertTrue(any(s[0]=='assert_counter' and s[1]=='source' and s[3]=='plus1' and s[5]==2 for s in b.steps));self.assertEqual(self.o['Secrets of the Dead']['oracle_text'],'Whenever you cast a spell from your graveyard, draw a card.')
 def test_sacrifice_cost_human_and_automatic_seats(self):
  for p in (0,1):
   b=self.board(m.SCOURGE,actor=p);self.assertEqual(m.classify(self.o[b.name],m.SCOURGE)['grave_fee'],[0,2,0,0,0,0]);self.assertTrue(all(b.objects['payer'+str(i)]['zone']=='graveyard' for i in range(2)));self.assertEqual([s[1] for s in b.steps if s[0]=='choose_target'],['payer0','payer1'] if p==0 else []);self.assertEqual(len(b.library[p]),3)
 def test_qualifier_is_controlled_permanent_and_cost_stays_printed(self):
  b=self.board(m.CRAWLER);self.assertEqual(b.objects['qualifier']['name'],'Walking Corpse');self.assertIn('Zombie',self.o['Walking Corpse']['type_line']);self.assertEqual(b.cost('source'),[0,1,0,0,0,0]);self.assertEqual(b.objects['qualifier']['zone'],'battlefield')
  b=self.board(m.PROWLER);self.assertEqual(b.objects['qualifier']['name'],'Phyrexian Reclamation');self.assertEqual(self.o['Phyrexian Reclamation']['colors'],['B']);self.assertIn('Enchantment',self.o['Phyrexian Reclamation']['type_line']);self.assertEqual(b.cost('source'),[2,0,1,0,0,0])
 def test_exile_comes_from_actual_paid_targeting_and_no_extra_copy(self):
  for c in (m.SQUEE,m.ETERNAL):
   b=self.board(c,'exile',1 if c==m.ETERNAL else 0);self.assertEqual(sum(r[3]==c for r in b.setup),1);self.assertEqual([s[1] for s in b.steps if s[0]=='cast'],['observer','source','exiler']);self.assertEqual(b.objects['exiler']['zone'],'graveyard');self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertEqual(len(b.library[0]),4);self.assertEqual(b.life[0],22 if c==m.SQUEE else 20)
 def test_no_synthetic_fees_flags_history_or_unsupported_counter_reads(self):
  for c in m.SOURCES:
   for v in m.CONTROL_VARIANTS[c]:
    b=m.trial(c,self.names[c],v,self.rows,self.o);self.assertFalse({s[0] for s in b.steps}&{'set_life','set_tapped','add_counter','set_card_available','set_x_value'});self.assertEqual(b.pools,[list(m.ZERO),list(m.ZERO)]);self.assertEqual([s[1] for s in b.steps if s[0]=='bind_internal_effect'],['rules']);self.assertTrue(m.GAPS)

class SelfZoneMatrix(unittest.TestCase):
 setUpClass=SelfZoneControls.__dict__['setUpClass']
 def board(self,c,m0,actor=0):return m.trial(c,self.names[c],m0+'_'+str(actor),self.rows,self.o)
 def test_all_declared_variants_construct(self):
  for c in m.SOURCES:
   for v in m.variants(dict(csvid=c)):
    b=m.trial(c,self.names[c],v,self.rows,self.o);self.assertTrue(b.steps);self.assertFalse({s[0] for s in b.steps}&{'set_life','set_tapped','add_counter','set_card_available','set_x_value'})
 def test_ordinary_hand_cost_does_not_require_grave_qualifiers(self):
  for c in m.SOURCES:
   for p in (0,1):
    b=self.board(c,'hand',p);self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertEqual(b.counters['source'],0);self.assertEqual(len(b.library[p]),4);self.assertFalse(any(s[0]=='activate' for s in b.steps));self.assertNotIn('qualifier',b.objects)
 def test_short_color_and_real_cancel_do_not_spend_costs(self):
  for c in m.SOURCES:
   p=1 if c==m.ETERNAL else 0
   b=self.board(c,'short',p);self.assertNotEqual(b.objects['source']['zone'],'battlefield');self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps))
   b=self.board(c,'cancel',p);self.assertNotEqual(b.objects['source']['zone'],'battlefield');self.assertTrue(any(s[0]=='choose_dialog' and s[5]==0 for s in b.steps));self.assertEqual(b.pools[p],b.fee())
 def test_sacrifice_type_color_and_true_owner_are_independent(self):
  b=self.board(m.SCOURGE,'mixed_payers');self.assertEqual(b.objects['payer1']['name'],'Grizzly Bears');self.assertTrue(all(b.objects['payer'+str(i)]['zone']=='graveyard' for i in range(2)))
  b=self.board(m.SCOURGE,'foreign_payers');self.assertTrue(all(b.objects['payer'+str(i)]['player']==1 for i in range(2)));self.assertTrue(all(s[4]==16 for s in b.setup if s[0].startswith('payer')))
  for mode in ('one_payer','noncreature_payer','foe_payers','normal_fee_grave'):self.assertEqual(self.board(m.SCOURGE,mode).objects['source']['zone'],'graveyard')
 def test_qualifier_zone_control_and_real_removal(self):
  for c in (m.CRAWLER,m.PROWLER):
   for mode in ('no_qualifier','foe_qualifier','removed_qualifier'):self.assertEqual(self.board(c,mode).objects['source']['zone'],'graveyard')
  b=self.board(m.PROWLER,'green_permanent');self.assertEqual(b.objects['qualifier']['name'],'Fecundity');self.assertIn('Enchantment',self.o['Fecundity']['type_line']);self.assertEqual(b.objects['source']['zone'],'battlefield')
  b=self.board(m.PROWLER,'colorless_land');self.assertEqual(b.objects['qualifier']['name'],'Forest');self.assertEqual(self.o['Forest']['colors'],[])
 def test_whole_printed_combat_riders_use_real_turns(self):
  for c in (m.PHOENIX,m.SCOURGE):
   b=self.board(c,'flying');self.assertEqual(b.life[1],16 if c==m.PHOENIX else 14);self.assertEqual(sum(s[0]=='advance_scheduled_turn' for s in b.steps),2)
  for c in (m.CRAWLER,m.PROWLER):self.assertTrue(any(s[0]=='block' and s[1]=='source' and s[5]==0 for s in self.board(c,'cannot_block').steps))
  self.assertEqual(self.board(m.PROWLER,'unblockable').life[1],18)
 def test_entry_is_not_cast_and_exile_recast_keeps_origin_distinct(self):
  for c in (m.PHOENIX,m.SCOURGE):
   b=self.board(c,'put_not_cast');self.assertEqual(len(b.library[0]),4);self.assertEqual(b.counters['source'],0);self.assertTrue(any(s[0]=='choose_zone_card' and s[5]==c for s in b.steps))
  b=self.board(m.SQUEE,'recast');self.assertEqual(len(b.library[0]),3);self.assertEqual(b.life[0],22);self.assertEqual(b.objects['source']['zone'],'battlefield')
  b=self.board(m.ETERNAL,'own_target');self.assertEqual(b.bonus,3);self.assertEqual(b.objects['source']['zone'],'battlefield')
 def test_real_opponent_ability_and_replay(self):
  b=self.board(m.ETERNAL,'opponent_ability',1);self.assertTrue(any(s[0]=='activate' and s[1]=='pinger' for s in b.steps));self.assertTrue(b.tapped['pinger']);self.assertEqual(b.life,[20,20]);self.assertEqual(b.objects['source']['zone'],'battlefield')
  for c in m.SOURCES:
   b=self.board(c,'replay',1 if c==m.ETERNAL else 0);self.assertEqual(b.steps[0][0],'capture');self.assertEqual(b.steps[-1][0],'assert_recorded_state')
