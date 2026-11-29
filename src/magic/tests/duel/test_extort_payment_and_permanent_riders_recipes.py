"""Source-local profile and ordinary unittest-discovery gameplay guards."""
from pathlib import Path
import sys,json,copy,unittest
sys.dont_write_bytecode=True
R=next(p for p in Path(__file__).resolve().parents if(p/'src/magic/tests/duel/generate_cases.py').is_file());D=R/'src/magic/tests/duel'
if str(D) not in sys.path:sys.path.append(str(D))
import extort_payment_and_permanent_riders_recipes as m
class ExtortRiderControls(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'};cls.o=json.loads((m.PROFILE.parent/'oracle.json').read_bytes())['cards']
 def case(self,cid):
  n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==cid);p=m.classify(self.o[n],cid);d=dict(family=m.FAMILY,version=2,params=p,oracle_text=self.o[n]['oracle_text']);return m.expand(n,cid,d,p,[m.CONTROLS[cid]],self.rows,self.o)[0]
 def variant(self,cid,v):
  n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==cid);p=m.classify(self.o[n],cid);d=dict(family=m.FAMILY,version=2,params=p,oracle_text=self.o[n]['oracle_text']);return m.expand(n,cid,d,p,[v],self.rows,self.o)[0]
 def test_whole_record_registry_and_primary_are_closed(self):
  m.validate_witnesses(self.o,self.rows)
  for n in m.profiles()['sources']:
   x=copy.deepcopy(self.o[n]);x['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(x)
  r=copy.deepcopy(self.rows);r['Crypt Ghast']['handler']='card_dummy'
  with self.assertRaises(ValueError):m.validate_witnesses(self.o,r)
 def test_actual_paid_source_main_then_distinct_extort_witness(self):
  for cid in m.KINDS:
   c=self.case(cid);s=c['steps'];self.assertIn(dict(op='turn',player=0,value=0),s);self.assertIn(dict(op='cast',ref='source',value=1),s);self.assertIn(dict(op='cast',ref='witness',value=1),s);self.assertIn(dict(op='choose_trigger_source',player=0,ref='source'),s);self.assertFalse(any(x['op']=='choose_payment' for x in s))
 def test_exact_life_transfer_is_not_damage_or_draw(self):
  for cid in m.KINDS:
   s=self.case(cid)['steps'];gain=2 if cid==13193 else 1
   self.assertIn(dict(op='assert_life',player=0,value=20+gain),s);self.assertIn(dict(op='assert_life',player=1,value=20-gain),s);self.assertFalse(any(x['op'] in ('damage','draw') for x in s))
 def test_blind_actual_opponent_entry_not_synthetic_tap(self):
  s=self.case(12895)['steps'];self.assertIn(dict(op='turn',player=1,value=0),s);self.assertIn(dict(op='cast',ref='opponent_entry',value=1),s);self.assertEqual(1,[x['value'] for x in s if x['op']=='assert_card' and x.get('ref')=='opponent_entry' and x.get('property')=='tapped'][-1]);self.assertFalse(any(x['op']=='tap' for x in s))
 def test_crypt_actual_swamp_tap_adds_two_black_without_extort(self):
  s=self.case(12917)['steps'];i=s.index(dict(op='activate',ref='swamp',value=1));self.assertIn(dict(op='assert_mana',player=0,color=1,value=2),s[i:]);self.assertIn(dict(op='assert_card',ref='swamp',property='tapped',value=1),s[i:]);self.assertFalse(any(x['op']=='choose_trigger_source' for x in s[i:]))
 def test_thrull_real_charge_entry_then_ready_tap_life_remove(self):
  s=self.case(13081)['steps'];self.assertLess(s.index(dict(op='cast',ref='node',value=1)),s.index(dict(op='cast',ref='source',value=1)));self.assertEqual(2,sum(x['op']=='advance_scheduled_turn' for x in s));self.assertEqual(2,sum(x['op']=='untap_step' for x in s));i=s.index(dict(op='activate',ref='source',value=1));self.assertIn(dict(op='assert_life',player=0,value=19),s[i:]);self.assertIn(dict(op='assert_counter',ref='node',counter_kind='charge',value=5),s[i:]);self.assertIn(dict(op='choose_dialog',player=0,value=0),s[i:])
 def test_pontiff_independent_own_creature_grants_second_fee(self):
  c=self.case(13193);self.assertIn(dict(name='Grizzly Bears',ref='team',player=0,zone='battlefield'),c['setup']);self.assertIn(dict(op='set_mana',player=0,color=1,value=2),c['steps']);self.assertIn(dict(op='assert_life',player=1,value=18),c['steps'])
 def test_no_history_counter_callback_or_keyword_forgery(self):
  for cid in m.KINDS:
   c=self.case(cid);self.assertTrue(all(x['op'] not in {'set_counter','set_card_state','create_legacy','set_phase','reset_death_history','dispatch_event'} for x in c['steps']));self.assertTrue(all('state' not in x for x in c['setup']))
 def test_full_white_both_color_and_decline_follow_actual_protocol(self):
  for cid in m.KINDS:
   white=self.variant(cid,'white_0')['steps'];self.assertIn(dict(op='set_mana',player=0,color=5,value=2 if cid==13193 else 1),white)
   both=self.variant(cid,'both_colors_0')['steps'];self.assertEqual(2 if cid==13193 else 1,sum(s['op']=='choose_payment' and s['value']==16 for s in both))
   decline=self.variant(cid,'decline_0')['steps'];self.assertFalse(any(s['op']=='choose_trigger_source' for s in decline));self.assertIn(dict(op='assert_life',player=0,value=20),decline)
 def test_crypt_insufficient_fee_and_wrong_color_have_no_ready_mana_source(self):
  for v in ('unaffordable_0','wrong_fee_0','source_wrong_color_1'):
   c=self.variant(12917,v);self.assertIn('tapped',next(s['state'] for s in c['setup'] if s['ref']=='swamp'))
 def test_real_counterspell_then_parent_no_entry_extort_stays(self):
  for cid in m.KINDS:
   s=self.variant(cid,'countered_0')['steps'];self.assertIn(dict(op='cast_response',ref='response',value=1),s);self.assertIn(dict(op='resolve_response'),s);self.assertFalse(any(x['op']=='choose_target' for x in s));self.assertIn(dict(op='assert_life',player=1,value=18 if cid==13193 else 19),s)
 def test_true_opposing_cast_starts_in_opposing_hand(self):
  for cid in m.KINDS:
   c=self.variant(cid,'foe_cast_0');self.assertEqual(1,next(s['player'] for s in c['setup'] if s['ref']=='witness'));self.assertFalse(any(s['op']=='choose_trigger_source' for s in c['steps']));self.assertIn(dict(op='assert_life',player=0,value=20),c['steps'])
 def test_blind_artifact_land_and_wrong_types_use_real_actions(self):
  s=self.variant(12895,'artifact_land_0')['steps'];self.assertIn(dict(op='play_land',ref='artifact_land',value=1),s);self.assertIn(dict(op='assert_card',ref='artifact_land',property='tapped',value=1),s)
  s=self.variant(12895,'other_types_0')['steps'];self.assertIn(dict(op='cast',ref='other_enchantment',value=1),s);self.assertIn(dict(op='assert_card',ref='other_land',property='tapped',value=0),s)
 def test_thrull_real_plus_counter_and_legal_counterless_zero_removal(self):
  s=self.variant(13081,'plus1_0')['steps'];self.assertLess(s.index(dict(op='cast',ref='armament',value=1)),s.index(dict(op='cast',ref='source',value=1)));self.assertEqual([1,1,0],[x['value'] for x in s if x['op']=='assert_card' and x.get('ref')=='node' and x.get('property')=='plus1_counters'])
  s=self.variant(13081,'counterless_0')['steps'];self.assertIn(dict(op='activate',ref='source',value=1),s);self.assertFalse(any(x['op']=='choose_dialog' for x in s))
 def test_pontiff_intrinsic_multiple_and_dynamic_team_pay_separately(self):
  for v,n in (('alone_0',1),('intrinsic_0',3),('two_pontiffs_0',6),('one_fee_0',1)):
   s=self.variant(13193,v)['steps'];self.assertIn(dict(op='assert_life',player=0,value=20+n),s)
  s=self.variant(13193,'new_team_0')['steps'];self.assertIn(dict(op='cast',ref='new_team',value=1),s);self.assertIn(dict(op='cast',ref='second_witness',value=1),s);self.assertIn(dict(op='assert_life',player=1,value=13),s)
 def test_replay_and_every_matrix_has_legal_source_turn_no_forgery(self):
  for cid in m.KINDS:
   self.assertEqual('assert_recorded_state',self.variant(cid,'replay_0')['steps'][-1]['op'])
   n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==cid)
   for v in m.variants(m.classify(self.o[n],cid)):
    s=self.variant(cid,v)['steps'];self.assertIn(dict(op='turn',player=int(v[-1]),value=0),s);self.assertFalse(any(x['op'] in {'set_counter','set_card_state','create_legacy','dispatch_event'} for x in s))
 def test_captured_countered_fee_is_already_paid_during_response(self):
  for cid in m.KINDS:
   s=self.variant(cid,'countered_0')['steps'];i=s.index(dict(op='cast_response',ref='response',value=1));j=s.index(dict(op='resolve_response'));self.assertIn(dict(op='assert_mana',player=0,color=1,value=0),s[i:j]);self.assertFalse(any(x['op']=='assert_mana' and x.get('player')==0 and x.get('color')==1 and x['value']!=0 for x in s[i:j]))
 def test_captured_opponent_artifact_enters_tapped_and_AI_counter_dialog(self):
  s=self.variant(12895,'foe_cast_0')['steps'];self.assertEqual([1,1],[x['value'] for x in s if x['op']=='assert_card' and x.get('ref')=='witness' and x.get('property')=='tapped'])
  s=self.variant(13081,'effect_1')['steps'];self.assertIn(dict(op='choose_dialog',player=1,value=0),s)
if __name__=='__main__':unittest.main()
