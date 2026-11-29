"""Ordinary discovery guards, selecting only this family's own CSVID homes."""
from pathlib import Path
import json,sys,copy,unittest
sys.dont_write_bytecode=True
ROOT=next(p for p in Path(__file__).resolve().parents if(p/'src/magic/tests/duel').is_dir());LIVE=ROOT/'src/magic/tests/duel'
if str(LIVE) not in sys.path:sys.path.append(str(LIVE))
import fixed_multi_recipient_damage_spells_recipes as m
class FixedDamageControls(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.o=json.loads((m.PROFILE.parent/'oracle.json').read_bytes())['cards'];cls.rows={r['name']:r for r in registry() if r['kind']!='internal'}
 def case(self,cid):
  n=next(n for n,pin in m.profiles()['sources'].items() if pin['registry']['csvid']==cid);p=m.classify(self.o[n],cid);d=dict(family=m.FAMILY,version=2,params=p,oracle_text=self.o[n]['oracle_text']);return m.expand(n,cid,d,p,['effect_0'],self.rows,self.o)[0]
 def test_whole_Oracle_and_witnesses_pinned(self):m.validate_witnesses(self.o,self.rows);self.assertEqual(6,len(m.KINDS))
 def test_changed_Oracle_clause_rejected(self):
  for pin in m.profiles()['sources'].values():
   o=copy.deepcopy(pin['oracle']);o['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(o)
 def test_exact_family_homes_only_in_full_repository(self):
  seen=set();homes=[];root=m.PROFILE.parent/'cases/cards'
  for cid in sorted(m.KINDS):
   found=list((root/f'{cid//100:03d}').glob(f'{cid:05d}-*.json'));self.assertEqual(1,len(found),cid);h=json.loads(found[0].read_bytes());self.assertEqual(cid,h['csvid']);self.assertNotIn(cid,seen);seen.add(cid);homes+=found;d=h['recipes'][0];self.assertEqual(m.FAMILY,m.spec(d,self.o[h['card']])['family']);self.assertEqual(m.variants(m.classify(self.o[h['card']],cid)),d['variants']);d['params']=dict(d['params'],normal_mana=[0]*6)
   with self.assertRaises(ValueError):m.spec(d,self.o[h['card']])
  self.assertEqual(set(m.KINDS),seen);self.assertEqual(6,len(homes))
 def test_actual_paid_own_main_and_source_grave(self):
  for cid in m.KINDS:
   s=self.case(cid)['steps'];self.assertIn(dict(op='turn',player=0,value=0),s);self.assertIn(dict(op='cast',ref='source',value=1),s);self.assertIn(dict(op='require_card',ref='source',property='in_hand',value=0),s);self.assertIn(dict(op='assert_stack',value=1),s);self.assertEqual(0,[x['value'] for x in s if x['op']=='assert_stack'][-1]);self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='graveyard',index=cid,value=1),s)
 def test_Arc_and_Cone_mandatory_distinct_target_order(self):
  for cid,expected in ((11198,[('choose_target','victim'),('choose_player',1)]),(2957,[('choose_target','victim'),('choose_target','second'),('choose_player',1)])):
   c=self.case(cid);p=m.classify(self.o[c['card']],cid);self.assertTrue(p['distinct_targets']);choices=[(x['op'],x.get('ref',x.get('value'))) for x in c['steps'] if x['op'] in ('choose_target','choose_player')];self.assertEqual(expected,choices);self.assertEqual(len(expected),p['mandatory_target_count'])
 def test_mixed_target_order_follows_actual_callback(self):
  for cid in (4525,16724):self.assertEqual(['choose_target','choose_player'],[x['op'] for x in self.case(cid)['steps'] if x['op'] in ('choose_target','choose_player')])
  self.assertEqual(['choose_player','choose_target'],[x['op'] for x in self.case(13197)['steps'] if x['op'] in ('choose_target','choose_player')])
 def test_independent_fixed_damage_and_player_receipts(self):
  for cid,damage,life in ((11198,2,19),(2957,1,17),(4525,2,18),(13197,3,17),(16724,3,18),(7463,1,19)):
   s=self.case(cid)['steps'];self.assertIn(dict(op='assert_card',ref='victim',property='damage',value=damage),s);self.assertIn(dict(op='assert_life',player=1,value=life),s)
  self.assertIn(dict(op='assert_card',ref='second',property='damage',value=2),self.case(2957)['steps'])
 def test_FirstVolley_Arcane_and_derived_controller_not_second_target(self):
  c=self.case(7463);p=m.classify(self.o[c['card']],7463);self.assertIn('Arcane',p['printed_type']);self.assertEqual(1,p['mandatory_target_count']);self.assertEqual(1,sum(x['op']=='choose_target' for x in c['steps']));self.assertFalse(any(x['op']=='choose_player' for x in c['steps']));self.assertIn(dict(op='assert_life',player=1,value=19),c['steps'])
 def test_no_guessed_ui_or_forged_state(self):
  forbidden={'set_life','set_counter','set_card_state','dispatch_event','create_legacy','reset_death_history','choose_trigger','choose_done_target','choose_cancel_target'}
  for cid in m.KINDS:self.assertFalse(forbidden&{x['op'] for x in self.case(cid)['steps']})
  self.assertGreaterEqual(len(m.GAPS),7)

class FixedDamageMatrix(unittest.TestCase):
 @classmethod
 def setUpClass(cls):FixedDamageControls.setUpClass.__func__(cls)
 def matrix(self,cid,v):
  n=next(n for n,pin in m.profiles()['sources'].items() if pin['registry']['csvid']==cid);p=m.classify(self.o[n],cid);d=dict(family=m.FAMILY,version=2,params=p,oracle_text=self.o[n]['oracle_text']);return m.expand(n,cid,d,p,[v],self.rows,self.o)[0]
 def test_partial_targets_keep_their_printed_amounts(self):
  s=self.matrix(11198,'second_removed_0')['steps'];self.assertIn(dict(op='cast_response',ref='response',value=1),s);self.assertIn(dict(op='choose_target',player=0,ref='second'),s);self.assertIn(dict(op='assert_card',ref='victim',property='damage',value=2),s)
  for cid,life in ((11198,19),(2957,17),(4525,18),(13197,17),(16724,18),(7463,20)):
   s=self.matrix(cid,'creature_removed_0')['steps'];self.assertIn(dict(op='assert_life',player=1,value=life),s);self.assertIn(dict(op='assert_zone_multiplicity',player=1,zone='hand',index=self.rows['Armored Cancrix' if cid in (2957,13197,16724) else 'Hill Giant']['csvid'],value=1),s)
 def test_real_player_shroud_does_not_protect_from_nontargeted_controller_damage(self):
  for cid,damage,life in ((11198,2,20),(2957,1,20),(4525,2,20),(13197,3,20),(16724,3,20),(7463,1,19)):
   s=self.matrix(cid,'player_shroud_0')['steps'];self.assertIn(dict(op='cast_response',ref='response',value=1),s);self.assertIn(dict(op='assert_card',ref='victim',property='damage',value=damage),s);self.assertIn(dict(op='assert_life',player=1,value=life),s)
 def test_live_planeswalker_guard_and_lethal_zones(self):
  for cid in (11198,2957,4525,16724):
   s=self.matrix(cid,'walker_0')['steps'];self.assertIn(dict(op='cast',ref='walker',value=1),s);last=max(i for i,x in enumerate(s) if x['op']=='assert_counter' and x.get('ref')=='walker');self.assertEqual(dict(op='require_card',ref='walker',property='in_play',value=1),s[last-1])
  for cid,v in ((13197,'walker_0'),(2957,'players_and_walker_0')):
   s=self.matrix(cid,v)['steps'];resolve=max(i for i,x in enumerate(s) if x['op']=='resolve');self.assertFalse(any(x['op']=='assert_counter' and x.get('ref')=='walker' for x in s[resolve:]));self.assertTrue(any(x['op']=='assert_zone_multiplicity' and x.get('zone')=='graveyard' and x.get('index')==self.rows['Jace Beleren']['csvid'] and x['value']==1 for x in s[resolve:]))
 def test_all_illegal_legal_prefix_is_actual_response_not_bad_target_queue(self):
  for cid,count in ((11198,2),(2957,3)):
   s=self.matrix(cid,'all_illegal_0')['steps'];self.assertEqual(count,sum(x['op']=='choose_target' for x in s));self.assertIn(dict(op='cast_response',ref='response',value=1),s);self.assertIn(dict(op='resolve_response'),s)
 def test_source_and_controller_survive_lethal_target_without_fake_lifelink_getter(self):
  s=self.matrix(7463,'foreign_lethal_0')['steps'];self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='graveyard',index=self.rows['Elite Vanguard']['csvid'],value=1),s);self.assertIn(dict(op='assert_life',player=1,value=19),s)
  s=self.matrix(7463,'lifelink_recipient_0')['steps'];self.assertIn(dict(op='combat_damage'),s);self.assertIn(dict(op='assert_life',player=1,value=22),s);self.assertIn(dict(op='assert_life',player=1,value=21),s);self.assertFalse(any(x.get('property')=='lifelink' for x in s))
 def test_fee_negative_sends_no_source_target_intents(self):
  for cid in m.KINDS:
   for v in ('unfunded_0','wrong_color_1'):
    s=self.matrix(cid,v)['steps'];cast=s.index(dict(op='cast',ref='source',value=0));start=max(i for i,x in enumerate(s[:cast]) if x['op']=='refresh');self.assertFalse(any(x['op'] in ('choose_target','choose_player') for x in s[start:cast]));self.assertIn(dict(op='require_card',ref='source',property='in_hand',value=1),s)
 def test_cleanup_combat_and_snapshot_replay_use_real_actions(self):
  for cid in m.KINDS:
   self.assertIn(dict(op='cleanup'),self.matrix(cid,'cleanup_0')['steps']);self.assertIn(dict(op='combat_damage'),self.matrix(cid,'combat_0')['steps']);s=self.matrix(cid,'replay_0')['steps'];self.assertIn(dict(op='capture'),s);self.assertIn(dict(op='restore'),s);self.assertEqual(dict(op='assert_recorded_state'),s[-1])
 def test_every_declared_matrix_path_is_supported_and_no_sentinels_or_fake_state(self):
  forbidden={'set_life','set_counter','set_card_state','dispatch_event','create_legacy','reset_death_history','choose_trigger','choose_done_target','choose_cancel_target'}
  for cid in m.KINDS:
   n=next(n for n,pin in m.profiles()['sources'].items() if pin['registry']['csvid']==cid)
   for v in m.variants(m.classify(self.o[n],cid)):
    s=self.matrix(cid,v)['steps'];self.assertFalse(forbidden&{x['op'] for x in s});self.assertFalse(any(x['op']=='assert_counter' and x['value']<0 for x in s),(cid,v))

if __name__=='__main__':unittest.main()
