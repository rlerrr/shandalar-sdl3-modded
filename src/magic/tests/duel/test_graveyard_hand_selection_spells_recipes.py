"""Ordinary discovery guards for whole clauses and actual input boundaries."""
from pathlib import Path
import sys,json,copy,unittest
sys.dont_write_bytecode=True
ROOT=next(p for p in Path(__file__).resolve().parents if(p/'src/magic/tests/duel/generate_cases.py').is_file());LIVE=ROOT/'src/magic/tests/duel'
if str(LIVE) not in sys.path:sys.path.append(str(LIVE))
import graveyard_hand_selection_spells_recipes as m
class GraveSelectionContracts(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'};cls.o=json.loads((m.PROFILE.parent/'oracle.json').read_bytes())['cards']
 def case(self,cid,v):
  n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==cid);p=m.classify(self.o[n],cid);d=dict(family=m.FAMILY,version=2,params=p,oracle_text=self.o[n]['oracle_text']);return m.expand(n,cid,d,p,[v],self.rows,self.o)[0]
 def last(self,c,op,**kw):return [s['value'] for s in c['steps'] if s['op']==op and all(s.get(k)==v for k,v in kw.items())][-1]
 def zone(self,c,n,pl,z,v):self.assertEqual(v,self.last(c,'assert_zone_multiplicity',player=pl,zone=z,index=self.rows[n]['csvid']))
 def test_whole_Oracle_and_registry_fail_closed(self):
  m.validate_witnesses(self.o,self.rows)
  for n in m.profiles()['sources']:
   o=copy.deepcopy(self.o[n]);o['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(o)
  r=copy.deepcopy(self.rows);r['Recall']['handler']='card_dummy'
  with self.assertRaises(ValueError):m.validate_witnesses(self.o,r)
 def test_exact_printed_payments_and_duel_undaunted(self):
  expected={7001:[4,0,0,1,0,0],6047:[3,1,0,0,0,0],3810:[2,2,0,0,0,0],764:[2,0,1,0,0,0],10371:[4,0,0,1,1,0],15944:[4,0,0,2,0,0],16627:[5,0,0,1,0,0],17011:[3,0,1,0,0,0]}
  for cid,due in expected.items():
   c=self.case(cid,'effect_0');cast=next(i for i,s in enumerate(c['steps']) if s==dict(op='cast',ref='source',value=1))
   for i,n in enumerate(due):self.assertIn(dict(op='set_mana',player=0,color=i,value=n),c['steps'][14:cast])
 def test_recall_XXU_discard_is_effect_and_actual_short_hand(self):
  c=self.case(764,'x_two_0');cast=next(i for i,s in enumerate(c['steps']) if s['op']=='cast');policy=next(i for i,s in enumerate(c['steps']) if s['op']=='discard_policy');self.assertLess(cast,policy);self.assertIn(dict(op='choose_x',player=0,value=2),c['steps']);self.zone(c,'Forest',0,'graveyard',1);self.zone(c,'Shock',0,'graveyard',1)
  c=self.case(764,'short_hand_0');self.zone(c,'Grizzly Bears',0,'hand',1);self.zone(c,'Hill Giant',0,'graveyard',1)
  with self.assertRaises(ValueError):self.case(764,'effect_1')
 def test_actual_subtype_picker_and_typed_kindred_negative(self):
  c=self.case(6047,'kindred_0');self.assertIn(dict(op='choose_target',player=0,ref='type_bear'),c['steps']);self.zone(c,'Nameless Inversion',0,'graveyard',1);self.zone(c,'Grizzly Bears',0,'hand',1)
 def test_multicolor_one_card_not_twice(self):
  c=self.case(7001,'multicolor_0');self.assertEqual(1,sum(s==dict(op='choose_zone_card',player=0,value=self.rows['Putrefy']['csvid']) for s in c['steps']));self.zone(c,'Putrefy',0,'hand',1);self.zone(c,"All Suns' Dawn",0,'exile',1)
 def test_each_player_returns_their_actual_discarded_cards(self):
  c=self.case(3810,'effect_1')
  for pl in (0,1):self.zone(c,'Forest',pl,'hand',1);self.zone(c,'Shock',pl,'hand',1);self.zone(c,'Hill Giant',pl,'graveyard',1)
 def test_distinct_MV_and_source_bottom_beyond_prefix(self):
  c=self.case(15944,'effect_0');self.zone(c,'Counterspell',0,'graveyard',1);self.zone(c,'Grizzly Bears',0,'hand',1);self.assertIn(dict(op='assert_zone_card',player=0,zone='library',index=3,value=15944),c['steps'])
 def test_seeds_any_card_no_discard_and_exile(self):
  c=self.case(16627,'two_0');self.zone(c,'Forest',0,'hand',1);self.zone(c,'Grizzly Bears',0,'hand',1);self.zone(c,'Seeds of Renewal',0,'exile',1)
 def test_cycling_is_real_registered_ability_filter(self):
  c=self.case(17011,'filter_0')
  for n,v in (('Barren Moor',1),('Forest',0)):self.assertIn(dict(op='assert_offered_legal_card',index=self.rows[n]['csvid'],value=v),c['steps'])
 def test_rebirth_uses_MV_not_power_and_partial_real_response(self):
  c=self.case(10371,'effect_0');self.assertEqual(4,self.last(c,'assert_card',ref='victim',property='damage'));self.assertEqual(2,self.last(c,'assert_card',ref='victim',property='power'))
  c=self.case(10371,'target_removed_0');self.assertIn(dict(op='cast_response',ref='bounce',value=1),c['steps']);self.zone(c,'Hill Giant',0,'hand',1);self.zone(c,'Armored Cancrix',1,'hand',1)
  c=self.case(10371,'grave_removed_0');self.assertIn(dict(op='activate_response',ref='crypt',value=1),c['steps']);self.zone(c,'Hill Giant',0,'exile',1);self.zone(c,'Vengeful Rebirth',0,'exile',1)
 def test_snapshot_and_recast_bind_new_hand_objects(self):
  for cid in m.KINDS:
   c=self.case(cid,'replay_0');self.assertEqual('assert_recorded_state',c['steps'][-1]['op'])
   if cid!=17011:self.assertIn('bind_hand_copy',[s['op'] for s in self.case(cid,'recast_0')['steps']])
 def test_legal_AI_main_before_Sorcery_cast_and_actual_discard_policy(self):
  for cid in m.KINDS:
   if cid==764:continue
   c=self.case(cid,'effect_1');turn=c['steps'].index(dict(op='turn',player=1,value=0));cast=c['steps'].index(dict(op='cast',ref='source',value=1));self.assertLess(turn,cast)
  for v in ('effect_0','effect_1','one_0','zero_0','recast_0','replay_0'):
   c=self.case(3810,v);resolve=next(i for i,s in enumerate(c['steps']) if s['op']=='resolve');policy=next(i for i,s in enumerate(c['steps']) if s['op']=='discard_policy');self.assertLess(policy,resolve)
 def test_no_forged_states_or_stale_grave_instance_assertions(self):
  forbidden={'set_counter','set_card_state','create_legacy','set_phase','reset_death_history'}
  for cid in m.KINDS:
   for v in m.variants(m.classify(next(o for n,o in self.o.items() if n in m.profiles()['sources'] and m.profiles()['sources'][n]['registry']['csvid']==cid))):
    c=self.case(cid,v);self.assertFalse(any(s['op'] in forbidden for s in c['steps']));self.assertFalse(any(s['op'] in ('assert_card','require_card') and s.get('ref','').startswith(('g0','g1','g2','g3')) for s in c['steps']))
 def test_empty_returns_all_four_each_owner_and_not_kindred_instant(self):
  c=self.case(7834,'four_0')
  for pl in (0,1):
   for n in ('Grizzly Bears','Hill Giant','Runeclaw Bear','Ashcoat Bear'):self.zone(c,n,pl,'hand',1)
   self.zone(c,'Nameless Inversion',pl,'graveyard',1);self.zone(c,'Forest',pl,'graveyard',1)
  self.assertFalse(any(s['op'].startswith('choose_') for s in c['steps']))
 def test_random_result_conserves_every_candidate_without_fitted_distribution(self):
  for v in ('effect_0','effect_1','duplicates_0'):
   c=self.case(12009,v);p=int(v[-1]);self.assertEqual(2,self.last(c,'assert_zone',player=p,zone='hand'));self.assertTrue(any(s['op']=='assert_hand_graveyard_total' for s in c['steps']));self.assertFalse(any(s['op'] in ('choose_zone_card','choose_number') for s in c['steps']))
  c=self.case(12009,'one_0');self.assertEqual(1,self.last(c,'assert_zone',player=0,zone='hand'))
 def test_cruel_kindred_actual_intent_and_real_regeneration_contrast(self):
  c=self.case(6103,'kindred_0');self.assertIn(dict(op='choose_zone_card',player=0,value=self.rows['Nameless Inversion']['csvid']),c['steps']);self.assertIn(dict(op='assert_unused_choices',value=0),c['steps']);self.zone(c,'Nameless Inversion',0,'hand',1)
  c=self.case(6103,'regen_control_0');self.assertIn(dict(op='cast',ref='control',value=1),c['steps']);self.assertEqual(2,sum(s['op']=='choose_regeneration' for s in c['steps']));self.assertIn(dict(op='assert_unused_choices',value=1),c['steps']);self.zone(c,'River Boa',1,'graveyard',1)
 def test_morgue_power_and_foul_toughness_are_not_MV(self):
  c=self.case(13182,'effect_0');self.assertEqual(3,self.last(c,'assert_card',ref='victim',property='damage'))
  c=self.case(13182,'lethal_0');self.zone(c,'Grizzly Bears',1,'graveyard',1)
  c=self.case(14917,'effect_0');self.assertEqual(-1,self.last(c,'assert_card',ref='victim',property='power'));self.assertEqual(2,self.last(c,'assert_card',ref='victim',property='toughness'))
  c=self.case(14917,'expiry_0');self.assertEqual(2,self.last(c,'assert_card',ref='victim',property='power'));self.assertEqual(5,self.last(c,'assert_card',ref='victim',property='toughness'));self.assertIn(dict(op='cleanup'),c['steps'])
 def test_volcanic_all_opposing_creatures_indestructible_and_X_in_grave(self):
  c=self.case(15062,'effect_0');self.zone(c,'Grizzly Bears',0,'battlefield',1);self.zone(c,'Grizzly Bears',1,'graveyard',1);self.zone(c,'Darksteel Myr',1,'battlefield',1);self.assertEqual(3,self.last(c,'assert_card',ref='victim',property='damage'));self.assertEqual(3,self.last(c,'assert_card',ref='indestructible_enemy',property='damage'));self.zone(c,'Volcanic Vision',0,'exile',1)
  c=self.case(15062,'x_grave_0');self.assertEqual(1,self.last(c,'assert_card',ref='victim',property='damage'))
class MorgueCancellationContracts(unittest.TestCase):
 setUpClass=classmethod(GraveSelectionContracts.setUpClass.__func__)
 case=GraveSelectionContracts.case
 last=GraveSelectionContracts.last
 zone=GraveSelectionContracts.zone
 def test_required_grave_cancel_is_actual_safe_input_and_refund(self):
  for variant,targetop in (('cancel_grave_0','choose_target'),('cancel_grave_player_0','choose_player')):
   seat=0;c=self.case(13182,variant);steps=c['steps'];cast=steps.index(dict(op='cast',ref='source',value=0));self.assertEqual(targetop,steps[cast-2]['op']);self.assertEqual('choose_optional_zone',steps[cast-1]['op']);self.assertEqual(dict(op='require_card',ref='source',property='in_hand',value=1),steps[-1]);self.assertFalse(any(s['op'] in ('announce_spell','resolve','assert_unused_choices') for s in steps));self.zone(c,'Hill Giant',seat,'graveyard',1);self.zone(c,'Morgue Burst',seat,'hand',1)
   for color,amount in enumerate((4,1,0,0,1,0)):self.assertEqual(amount,self.last(c,'assert_mana',player=seat,color=color))
if __name__=='__main__':unittest.main()
