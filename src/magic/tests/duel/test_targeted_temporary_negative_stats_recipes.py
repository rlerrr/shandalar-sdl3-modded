"""Family-scoped installed-data guards; no sibling packet dependencies."""
from pathlib import Path
import json,sys,copy,unittest
sys.dont_write_bytecode=True
ROOT=next(p for p in Path(__file__).resolve().parents if(p/'src/magic/tests/duel').is_dir());LIVE=ROOT/'src/magic/tests/duel'
if str(LIVE) not in sys.path:sys.path.append(str(LIVE))
import targeted_temporary_negative_stats_recipes as m
class NegativeStatControls(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.o=json.loads((m.PROFILE.parent/'oracle.json').read_bytes())['cards'];cls.rows={r['name']:r for r in registry() if r['kind']!='internal'}
 def case(self,cid):
  n=next(n for n,pin in m.profiles()['sources'].items() if pin['registry']['csvid']==cid);p=m.classify(self.o[n],cid);d=dict(family=m.FAMILY,version=2,params=p,oracle_text=self.o[n]['oracle_text']);return m.expand(n,cid,d,p,['effect_0'],self.rows,self.o)[0]
 def test_whole_pinned_source_witnesses(self):m.validate_witnesses(self.o,self.rows);self.assertEqual(5,len(m.KINDS))
 def test_changed_Oracle_clause_rejected(self):
  for pin in m.profiles()['sources'].values():
   o=copy.deepcopy(pin['oracle']);o['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(o)
 def test_exact_family_homes_only_in_full_repository(self):
  homes=[];seen=set();root=m.PROFILE.parent/'cases/cards'
  for cid in sorted(m.KINDS):
   matches=list((root/f'{cid//100:03d}').glob(f'{cid:05d}-*.json'));self.assertEqual(1,len(matches),cid);h=json.loads(matches[0].read_bytes());self.assertEqual(cid,h['csvid']);self.assertNotIn(cid,seen);seen.add(cid);homes+=matches;d=h['recipes'][0];self.assertEqual(m.FAMILY,m.spec(d,self.o[h['card']])['family']);self.assertEqual(m.variants(m.classify(self.o[h['card']],cid)),d['variants']);d['params']=dict(d['params'],control_mana=[0]*6)
   with self.assertRaises(ValueError):m.spec(d,self.o[h['card']])
  self.assertEqual(set(m.KINDS),seen);self.assertEqual(5,len(homes))
 def test_actual_source_cast_targets_and_stack(self):
  for cid in m.KINDS:
   s=self.case(cid)['steps'];self.assertIn(dict(op='cast',ref='source',value=1),s);self.assertIn(dict(op='choose_target',player=0,ref='victim'),s);self.assertIn(dict(op='require_card',ref='source',property='in_hand',value=0),s);self.assertEqual(0,[x['value'] for x in s if x['op']=='assert_stack'][-1])
 def test_Agony_ordered_distinct_survivor_axes(self):
  s=self.case(9909)['steps'];targets=[x['ref'] for x in s if x['op']=='choose_target'];self.assertEqual(['victim','second'],targets)
  for ref,prop,value in (('victim','power',0),('victim','toughness',3),('second','power',2),('second','toughness',2)):self.assertIn(dict(op='assert_card',ref=ref,property=prop,value=value),s)
 def test_actual_core_X_before_target_and_printed_fee(self):
  s=self.case(12340)['steps'];self.assertLess(s.index(dict(op='choose_x',player=0,value=2)),s.index(dict(op='choose_target',player=0,ref='victim')));self.assertIn(dict(op='set_mana',player=0,color=0,value=2),s);self.assertIn(dict(op='set_mana',player=0,color=1,value=1),s);self.assertIn(dict(op='assert_card',ref='victim',property='toughness',value=1),s)
 def test_Phyrexian_payment_is_real_number_life_and_generic(self):
  s=self.case(11592)['steps'];self.assertLess(s.index(dict(op='choose_number',player=0,value=2)),s.index(dict(op='choose_target',player=0,ref='victim')));self.assertIn(dict(op='set_mana',player=0,color=0,value=1),s);self.assertIn(dict(op='assert_life',player=0,value=16),s);self.assertIn(dict(op='assert_card',ref='victim',property='power',value=2),s);self.assertIn(dict(op='assert_card',ref='victim',property='toughness',value=1),s)
 def test_Faerie_exact_single_witness_and_physical_draw(self):
  c=self.case(9233);self.assertEqual(1,sum(x['name']=='Faerie Miscreant' for x in c['setup']));self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='hand',index=self.rows['Forest']['csvid'],value=1),c['steps']);self.assertIn(dict(op='assert_zone',player=0,zone='library',value=2),c['steps'])
 def test_opposing_team_scope_preserves_own_stats(self):
  s=self.case(12602)['steps'];self.assertIn(dict(op='assert_zone_multiplicity',player=1,zone='graveyard',index=self.rows['Grizzly Bears']['csvid'],value=1),s);self.assertIn(dict(op='assert_card',ref='team_other',property='power',value=3),s);self.assertIn(dict(op='assert_card',ref='own_control',property='power',value=3),s)
 def test_no_negative_getter_or_forged_inputs(self):
  banned={'set_life','set_counter','set_card_state','dispatch_event','create_legacy','reset_death_history','choose_trigger'}
  for cid in m.KINDS:
   s=self.case(cid)['steps'];self.assertFalse(banned&{x['op'] for x in s});self.assertFalse(any(x['op'] in ('assert_card','require_card') and x.get('property') in ('power','toughness') and x['value']<0 for x in s))
  self.assertGreaterEqual(len(m.GAPS),8)

class NegativeStatMatrix(unittest.TestCase):
 @classmethod
 def setUpClass(cls):NegativeStatControls.setUpClass.__func__(cls)
 def matrix(self,cid,v):
  n=next(n for n,pin in m.profiles()['sources'].items() if pin['registry']['csvid']==cid);p=m.classify(self.o[n],cid);d=dict(family=m.FAMILY,version=2,params=p,oracle_text=self.o[n]['oracle_text']);return m.expand(n,cid,d,p,[v],self.rows,self.o)[0]
 def test_Agony_same_object_and_independent_partial_effect(self):
  s=self.matrix(9909,'same_sba_0')['steps'];self.assertEqual(['victim','victim'],[x['ref'] for x in s if x['op']=='choose_target']);self.assertIn(dict(op='assert_zone_multiplicity',player=1,zone='graveyard',index=self.rows['Grizzly Bears']['csvid'],value=1),s)
  s=self.matrix(9909,'second_removed_0')['steps'];self.assertIn(dict(op='cast_response',ref='response',value=1),s);self.assertIn(dict(op='assert_card',ref='victim',property='power',value=0),s);self.assertIn(dict(op='assert_zone_multiplicity',player=1,zone='hand',index=self.rows['Armored Cancrix']['csvid'],value=1),s)
 def test_real_X_zero_and_indestructible_SBA(self):
  s=self.matrix(12340,'X_zero_0')['steps'];self.assertIn(dict(op='choose_x',player=0,value=0),s);self.assertIn(dict(op='assert_card',ref='victim',property='power',value=3),s)
  s=self.matrix(12340,'indestructible_sba_0')['steps'];self.assertIn(dict(op='choose_x',player=0,value=3),s);self.assertIn(dict(op='assert_zone_multiplicity',player=1,zone='graveyard',index=self.rows['Darksteel Sentinel']['csvid'],value=1),s)
 def test_Phyrexian_mixed_and_voluntary_resource_receipts(self):
  s=self.matrix(11592,'mixed_life_0')['steps'];self.assertIn(dict(op='choose_number',player=0,value=1),s);self.assertIn(dict(op='assert_life',player=0,value=18),s);self.assertIn(dict(op='set_mana',player=0,color=1,value=1),s)
  s=self.matrix(11592,'voluntary_life_0')['steps'];self.assertIn(dict(op='choose_number',player=0,value=2),s);self.assertIn(dict(op='assert_life',player=0,value=16),s);self.assertIn(dict(op='assert_mana',player=0,color=1,value=2),s)
  self.assertNotIn('effect_1',m.variants(m.classify(self.o['Dismember'],11592)))
 def test_Faerie_source_is_not_counted_from_stack(self):
  for variant in ('no_Faerie_0','foe_Faerie_0'):
   s=self.matrix(9233,variant)['steps'];self.assertNotIn(dict(op='assert_zone_multiplicity',player=0,zone='hand',index=self.rows['Forest']['csvid'],value=1),s)
  s=self.matrix(9233,'noncreature_Faerie_0')['steps'];self.assertIn(dict(op='cast',ref='kindred',value=1),s);self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='hand',index=self.rows['Forest']['csvid'],value=1),s)
 def test_self_Faerie_SBA_occurs_after_printed_draw(self):
  s=self.matrix(9233,'self_qualifier_0')['steps'];self.assertIn(dict(op='choose_target',player=0,ref='qualifier'),s);self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='graveyard',index=self.rows['Faerie Miscreant']['csvid'],value=1),s);self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='hand',index=self.rows['Forest']['csvid'],value=1),s)
 def test_Public_surviving_target_exclusion_and_late_creature(self):
  s=self.matrix(12602,'target_indestructible_0')['steps'];self.assertIn(dict(op='assert_card',ref='victim',property='power',value=3),s);self.assertIn(dict(op='assert_card',ref='team_other',property='power',value=3),s)
  s=self.matrix(12602,'new_entry_0')['steps'];self.assertLess(s.index(dict(op='turn',player=1,value=0)),s.index(dict(op='cast',ref='source',value=1)));self.assertIn(dict(op='cast',ref='newcomer',value=1),s);self.assertIn(dict(op='assert_card',ref='newcomer',property='power',value=3),s)
 def test_cleanup_combat_and_replay_are_actual_actions(self):
  for cid in m.KINDS:
   self.assertIn(dict(op='cleanup'),self.matrix(cid,'cleanup_0')['steps']);s=self.matrix(cid,'combat_0')['steps'];self.assertIn(dict(op='combat_damage'),s);self.assertIn(dict(op='advance_scheduled_turn',value=0),s);s=self.matrix(cid,'replay_0')['steps'];self.assertIn(dict(op='capture'),s);self.assertIn(dict(op='restore'),s);self.assertEqual(dict(op='assert_recorded_state'),s[-1])
 def test_every_novel_live_stat_is_nonnegative_and_no_forged_ops(self):
  banned={'set_life','set_counter','set_card_state','dispatch_event','create_legacy','reset_death_history','choose_trigger'}
  for cid in m.KINDS:
   n=next(n for n,pin in m.profiles()['sources'].items() if pin['registry']['csvid']==cid)
   for v in m.variants(m.classify(self.o[n],cid)):
    c=self.matrix(cid,v);s=c['steps'];self.assertFalse(banned&{x['op'] for x in s});self.assertFalse(any(x['op'] in ('assert_card','require_card') and x.get('property') in ('power','toughness') and x['value']<0 for x in s),(cid,v))

if __name__=='__main__':unittest.main()
