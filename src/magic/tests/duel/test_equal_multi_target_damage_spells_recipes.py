"""Installed/sparse ordinary discovery checks; own CSVID homes only."""
from pathlib import Path
import copy,json,sys,unittest
sys.dont_write_bytecode=True
ROOT=next(p for p in Path(__file__).resolve().parents if(p/'src/magic/tests/duel').is_dir());LIVE=ROOT/'src/magic/tests/duel'
if str(LIVE) not in sys.path:sys.path.append(str(LIVE))
import equal_multi_target_damage_spells_recipes as m
class EqualDamageControls(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.o=json.loads((m.PROFILE.parent/'oracle.json').read_bytes())['cards'];cls.rows={r['name']:r for r in registry() if r['kind']!='internal'}
 def case(self,cid):
  n=next(n for n,pin in m.profiles()['sources'].items() if pin['registry']['csvid']==cid);p=m.classify(self.o[n],cid);d=dict(family=m.FAMILY,version=2,params=p,oracle_text=self.o[n]['oracle_text']);return m.expand(n,cid,d,p,['effect_0'],self.rows,self.o)[0]
 def test_whole_Oracle_and_witnesses(self):m.validate_witnesses(self.o,self.rows);self.assertEqual(6,len(m.KINDS));self.assertIn(16386,m.KINDS)
 def test_extra_or_missing_printed_clause_rejected(self):
  for pin in m.profiles()['sources'].values():
   for text in (pin['oracle']['oracle_text']+' Draw a card.',''):
    o=copy.deepcopy(pin['oracle']);o['oracle_text']=text
    with self.assertRaises(ValueError):m.classify(o)
 def test_own_homes_exact_even_in_full_tree(self):
  seen=set();root=m.PROFILE.parent/'cases/cards'
  for cid in m.KINDS:
   found=list((root/f'{cid//100:03d}').glob(f'{cid:05d}-*.json'));self.assertEqual(1,len(found));h=json.loads(found[0].read_bytes());self.assertEqual(cid,h['csvid']);self.assertNotIn(cid,seen);seen.add(cid);d=h['recipes'][0];self.assertEqual(m.FAMILY,m.spec(d,self.o[h['card']])['family']);self.assertEqual(m.variants(m.classify(self.o[h['card']],cid)),d['variants']);d['params']=dict(d['params'],damage=99)
   with self.assertRaises(ValueError):m.spec(d,self.o[h['card']])
  self.assertEqual(set(m.KINDS),seen)
 def test_paid_own_main_exact_source_lifecycle(self):
  for cid in m.KINDS:
   s=self.case(cid)['steps'];self.assertIn(dict(op='turn',player=0,value=0),s);self.assertIn(dict(op='cast',ref='source',value=1),s);self.assertIn(dict(op='require_card',ref='source',property='in_hand',value=0),s);self.assertIn(dict(op='assert_stack',value=1),s);self.assertEqual(0,[x['value'] for x in s if x['op']=='assert_stack'][-1]);self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='graveyard',index=cid,value=1),s)
 def test_pinnacle_mandatory_two_distinct_any_targets(self):
  c=self.case(13785);p=m.classify(self.o[c['card']],13785);self.assertEqual('any',p['target_type']);self.assertEqual(2,p['minimum_targets']);self.assertTrue(p['distinct_targets']);self.assertEqual(['first','second'],[x['ref'] for x in c['steps'] if x['op']=='choose_target']);self.assertIn(dict(op='assert_card',ref='first',property='damage',value=3),c['steps']);self.assertIn(dict(op='assert_card',ref='second',property='damage',value=3),c['steps'])
 def test_dual_one_target_native_optional_cancel(self):
  c=self.case(15794);p=m.classify(self.o[c['card']],15794);self.assertEqual(0,p['minimum_targets']);self.assertIn(dict(op='choose_optional_target',player=0,ref='second'),c['steps']);self.assertEqual(['first'],[x['ref'] for x in c['steps'] if x['op']=='choose_target']);self.assertIn(dict(op='assert_card',ref='first',property='damage',value=1),c['steps']);self.assertEqual(0,[x['value'] for x in c['steps'] if x['op']=='assert_card' and x.get('ref')=='second' and x.get('property')=='damage'][-1])
 def test_cannot_block_actual_targeted_denials_untargeted_control(self):
  for cid,n in ((15683,2),(11082,3)):
   c=self.case(cid);s=c['steps'];self.assertEqual(n,sum(x['op']=='choose_target' for x in s));blocks=[x for x in s if x['op']=='block'];self.assertEqual(n+1,len(blocks));self.assertEqual([0]*n+[1],[x['value'] for x in blocks]);self.assertEqual('untargeted',blocks[-1]['ref']);self.assertIn(dict(op='combat_damage'),s);self.assertLess(s.index(dict(op='combat_damage')),s.index(dict(op='end_combat')));self.assertEqual([1,0],[x['value'] for x in s if x['op']=='advance_scheduled_turn']);self.assertIn(dict(op='assert_card',ref='attacker',property='damage',value=2),s)
 def test_hellbent_real_cast_removes_only_hand_card_then_destroys_five_toughness(self):
  c=self.case(8308);self.assertEqual(['source'],[x['ref'] for x in c['setup'] if x['player']==0 and x['zone']=='hand']);self.assertEqual(['Armored Cancrix','Armored Cancrix'],[x['name'] for x in c['setup'] if x['ref'] in ('first','second')]);self.assertIn(dict(op='assert_zone_multiplicity',player=1,zone='graveyard',index=self.rows['Armored Cancrix']['csvid'],value=2),c['steps']);self.assertIn(dict(op='assert_zone',player=0,zone='hand',value=0),c['steps'])
 def test_no_forced_illegal_or_synthetic_inputs(self):
  forbidden={'set_life','set_counter','set_card_state','dispatch_event','create_legacy','reset_death_history','choose_trigger','choose_done_target','choose_cancel_target','require_can_cast'}
  for cid in m.KINDS:self.assertFalse(forbidden&{x['op'] for x in self.case(cid)['steps']})
  self.assertGreaterEqual(len(m.GAPS),7)

class EqualDamageMatrix(unittest.TestCase):
 setUpClass=classmethod(EqualDamageControls.setUpClass.__func__)
 def case(self,cid,v='effect_0'):
  n=next(n for n,pin in m.profiles()['sources'].items() if pin['registry']['csvid']==cid);p=m.classify(self.o[n],cid);d=dict(family=m.FAMILY,version=2,params=p,oracle_text=self.o[n]['oracle_text']);return m.expand(n,cid,d,p,[v],self.rows,self.o)[0]
 def test_numeric_follower_is_whole_paid_two_target_source(self):
  c=self.case(16386);p=m.classify(self.o[c['card']],16386);self.assertEqual([3,0,0,0,1,0],p['normal_mana']);self.assertEqual(2,p['damage']);self.assertEqual('any',p['target_type']);self.assertEqual(['first','second'],[x['ref'] for x in c['steps'] if x['op']=='choose_target'])
 def test_optional_zero_one_and_no_creature_contracts(self):
  for cid in (15794,15683,11082):
   s=self.case(cid,'zero_0')['steps'];self.assertIn(dict(op='choose_optional_target',player=0,ref='first'),s);self.assertFalse(any(x['op']=='choose_target' for x in s));z=self.case(cid,'no_creatures_0');self.assertFalse(any(x['op'].startswith('choose_') for x in z['steps']));self.assertIn(dict(op='cast',ref='source',value=1),z['steps'])
  self.assertIn(dict(op='choose_optional_target',player=0,ref='third'),self.case(11082,'two_0')['steps'])
 def test_resolution_hand_boundary_is_actual_draw_not_seed(self):
  c=self.case(8308,'hand_response_0');s=c['steps'];self.assertEqual(['source'],[x['ref'] for x in c['setup'] if x['player']==0 and x['zone']=='hand']);self.assertIn(dict(op='choose_player',player=1,value=0),s);self.assertIn(dict(op='cast_response',ref='response',value=1),s);self.assertEqual(2,sum(x['op']=='bind_hand_copy' for x in s));self.assertIn(dict(op='assert_zone',player=0,zone='hand',value=2),s);self.assertIn(dict(op='assert_card',ref='first',property='damage',value=2),s)
 def test_prevention_does_not_remove_restriction_or_hellbent_destroy(self):
  for cid in (15683,11082):
   s=self.case(cid,'prevented_blocks_0')['steps'];self.assertIn(dict(op='cast_response',ref='response',value=1),s);self.assertGreater(sum(x['op']=='block' and x['value']==0 for x in s),1);self.assertIn(dict(op='assert_card',ref='first',property='damage',value=0),s)
  s=self.case(8308,'prevention_0')['steps'];self.assertIn(dict(op='assert_zone_multiplicity',player=1,zone='graveyard',index=self.rows['Armored Cancrix']['csvid'],value=2),s)
 def test_expiry_and_fresh_flash_object_use_real_actions(self):
  for cid in (15683,11082):
   s=self.case(cid,'expiry_0')['steps'];self.assertEqual(2,sum(x['op']=='combat_damage' for x in s));self.assertIn(dict(op='cleanup'),s);self.assertIn(dict(op='block',ref='first',other='attacker',value=1),s)
   c=self.case(cid,'new_object_0');s=c['steps'];self.assertEqual('Darksteel Sentinel',next(x['name'] for x in c['setup'] if x['ref']=='first'));self.assertIn(dict(op='bind_hand_copy',ref='first',player=1,index=0,value=self.rows['Darksteel Sentinel']['csvid']),s);self.assertIn(dict(op='cast',ref='first',value=1),s);self.assertIn(dict(op='block',ref='first',other='attacker',value=1),s)
 def test_live_walker_and_physical_dead_walker(self):
  s=self.case(16386,'walker_0')['steps'];self.assertIn(dict(op='require_card',ref='walker',property='in_play',value=1),s);self.assertIn(dict(op='assert_counter',ref='walker',counter_kind='loyalty',value=1),s)
  c=self.case(13785,'walker_0');self.assertIn(dict(op='assert_zone_multiplicity',player=1,zone='graveyard',index=self.rows['Jace Beleren']['csvid'],value=1),c['steps']);self.assertFalse(any(x['op']=='assert_counter' and x['value']<0 for x in c['steps']))
 def test_no_protocol_or_forged_state_across_all_variants(self):
  for cid in m.KINDS:
   n=next(n for n,pin in m.profiles()['sources'].items() if pin['registry']['csvid']==cid)
   for v in m.variants(m.classify(self.o[n],cid)):
    s=self.case(cid,v)['steps'];self.assertFalse({'set_life','reset_death_history','create_legacy','choose_done_target','choose_cancel_target','dispatch_event'}&{x['op'] for x in s})
    if v.startswith(('unfunded','wrong_color')):self.assertFalse(any(x['op'].startswith('choose_') for x in s))
    if v.startswith('replay'):self.assertTrue({'capture','restore','ai_roundtrip','assert_recorded_state'}<={x['op'] for x in s})


class InputCorrections(unittest.TestCase):
 setUpClass=classmethod(EqualDamageControls.setUpClass.__func__)
 case=EqualDamageMatrix.case
 def test_safe_passage_also_prevents_later_untargeted_combat_damage(self):
  for cid in (15683,11082):
   s=self.case(cid,'prevented_blocks_0')['steps'];self.assertEqual(0,[x['value'] for x in s if x['op']=='assert_card' and x.get('ref')=='untargeted' and x.get('property')=='damage'][-1]);self.assertIn(dict(op='assert_card',ref='attacker',property='damage',value=2),s);self.assertIn(dict(op='block',ref='untargeted',other='attacker',value=1),s);self.assertTrue(any(x['op']=='block' and x['value']==0 for x in s))
 def test_furious_actor1_supplies_both_actual_picker_passes(self):
  s=self.case(16386,'effect_1')['steps'];self.assertEqual(['first','second','first','second'],[x['ref'] for x in s if x['op']=='choose_target']);self.assertEqual([1]*4,[x['player'] for x in s if x['op']=='choose_target']);self.assertEqual(2,m.classify(self.o['Furious Reprisal'],16386)['maximum_targets'])

if __name__=='__main__':unittest.main()
