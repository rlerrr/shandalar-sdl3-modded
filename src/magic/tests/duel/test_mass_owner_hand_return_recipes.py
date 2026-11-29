"""Ordinary discovery guards; direct staged/live profiles, no injected data."""
from pathlib import Path
import sys,json,copy,unittest
sys.dont_write_bytecode=True
ROOT=next(p for p in Path(__file__).resolve().parents if (p/'src/magic/tests/duel/generate_cases.py').is_file())
LIVE=ROOT/'src/magic/tests/duel'
if str(LIVE) not in sys.path:sys.path.append(str(LIVE))
import mass_owner_hand_return_recipes as m
class ReturnContracts(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'};cls.o=json.loads((m.PROFILE.parent/'oracle.json').read_bytes())['cards']
 def case(self,cid,v):
  name=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==cid);p=m.classify(self.o[name],cid);d=dict(family=m.FAMILY,version=2,params=p,oracle_text=self.o[name]['oracle_text']);m.spec(d,self.o[name]);return m.expand(name,cid,d,p,[v],self.rows,self.o)[0]
 def has(self,c,op,**v):
  seq=c['steps']
  if op.startswith('assert_'):seq=seq[max((i for i,s in enumerate(seq) if s['op'] in ('resolve','resolve_response','cleanup')),default=-1)+1:]
  return dict(op=op,**v) in seq
 def zone(self,c,n,p,z,value):self.assertTrue(self.has(c,'assert_zone_multiplicity',player=p,zone=z,index=self.rows[n]['csvid'],value=value),(n,p,z,value))
 def test_whole_oracle_identity_and_primary_mutations_reject(self):
  m.validate_witnesses(self.o,self.rows)
  for name in m.profiles()['sources']:
   bad=copy.deepcopy(self.o[name]);bad['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(bad)
  rows=copy.deepcopy(self.rows);rows['Worldpurge']['handler']='card_dummy'
  with self.assertRaises(ValueError):m.validate_witnesses(self.o,rows)
 def test_unsupported_choice_branches_and_cost_mutation_fail_closed(self):
  for cid in (5188,15114,9727):
   with self.assertRaises(ValueError):self.case(cid,'normal_1')
  p=m.classify(self.o['Soulquake']);d=dict(family=m.FAMILY,version=2,params=dict(p,normal_mana=[0]*6),oracle_text=self.o['Soulquake']['oracle_text'])
  with self.assertRaises(ValueError):m.spec(d,self.o['Soulquake'])
 def test_wash_actual_resolution_color_and_all_permanent_types(self):
  c=self.case(5188,'normal_0');self.zone(c,'Hill Giant',1,'hand',1);self.zone(c,'Fervor',0,'hand',1);self.zone(c,'Spellbook',0,'battlefield',1);self.zone(c,'Forest',0,'battlefield',1)
  seq=c['steps'];self.assertLess(seq.index(dict(op='cast',ref='source',value=1)),seq.index(dict(op='choose_color',player=0,value=4)))
  c=self.case(5188,'green_0');self.zone(c,'Sterling Grove',0,'hand',1);self.zone(c,'Forest',0,'battlefield',1)
 def test_real_aura_and_equip_aftermath_for_different_scope(self):
  c=self.case(5188,'attached_0');self.assertTrue(self.has(c,'cast',ref='aura',value=1));self.assertTrue(self.has(c,'activate',ref='equipment',value=1));self.zone(c,'Holy Strength',1,'hand',1);self.zone(c,'Bonesplitter',0,'battlefield',1);self.zone(c,'Grizzly Bears',0,'battlefield',1)
  c=self.case(10349,'attached_0');self.zone(c,'Holy Strength',1,'graveyard',1);self.zone(c,'Bonesplitter',0,'battlefield',1)
 def test_all_four_real_sea_exceptions_and_changeling(self):
  c=self.case(13831,'sea_0')
  for n,pl in [('Kraken Hatchling',0),('Segovian Leviathan',1),('Lorthos, the Tidemaker',0),('Harbor Serpent',1)]:self.zone(c,n,pl,'battlefield',1)
  self.zone(c,'Grizzly Bears',0,'hand',1);self.assertFalse(any(s.get('property') in ('subtype_Kraken','subtype_Octopus') for s in c['steps']))
  self.zone(self.case(13831,'changeling_1'),'Amoeboid Changeling',0,'battlefield',1)
 def test_soulquake_both_graves_noncreature_and_owner_destinations(self):
  c=self.case(10349,'normal_0');self.zone(c,'Grizzly Bears',0,'hand',2);self.zone(c,'Hill Giant',1,'hand',2)
  for p in (0,1):self.zone(c,'Forest',p,'graveyard',1);self.zone(c,'Nameless Inversion',p,'graveyard',1)
  c=self.case(10349,'foreign_1');self.zone(c,'Grizzly Bears',0,'hand',2);self.zone(c,'Grizzly Bears',1,'hand',1)
 def test_engulf_own_island_type_and_toughness_equality(self):
  c=self.case(15802,'normal_0');self.zone(c,'Grizzly Bears',0,'hand',1);self.zone(c,'Hill Giant',1,'battlefield',1);self.zone(c,'Dazzling Ramparts',1,'battlefield',1)
  c=self.case(15802,'zero_islands_0');self.zone(c,'Grizzly Bears',0,'battlefield',1)
  c=self.case(15802,'dual_island_1');self.zone(c,'Grizzly Bears',1,'hand',1);self.zone(c,'Tropical Island',1,'battlefield',1)
 def test_real_toughness_and_land_responses_change_resolution_eligibility(self):
  c=self.case(15802,'toughness_response_0');self.assertTrue(self.has(c,'cast_response',ref='response',value=1));self.assertTrue(self.has(c,'assert_card',ref='first',property='toughness',value=5));self.zone(c,'Grizzly Bears',0,'battlefield',1)
  c=self.case(15802,'land_response_0');self.zone(c,'Grizzly Bears',0,'battlefield',1);self.zone(c,'Island',0,'hand',1)
 def test_surge_real_paid_history_and_opponent_only_cast_same_turn(self):
  c=self.case(15578,'surge_0');seq=c['steps'];a=seq.index(dict(op='cast',ref='prelude',value=1));b=seq.index(dict(op='cast',ref='source',value=1));self.assertLess(a,b);self.assertIn(dict(op='announce_spell',ref='prelude'),seq[a:b]);self.assertIn(dict(op='set_mana',player=0,color=0,value=3),seq[:b]);self.zone(c,'Octopus',0,'battlefield',1)
  c=self.case(15578,'foe_cast_0');self.assertEqual(1,next(x['player'] for x in c['setup'] if x['ref']=='prelude'));self.assertFalse(any(s['op']=='advance_turn' for s in c['steps']));self.assertFalse(any(s.get('ref')=='octopus' for s in c['steps']))
 def test_normal_surge_option_and_prior_countered_spell(self):
  c=self.case(15578,'surge_normal_0');self.assertTrue(self.has(c,'choose_dialog',player=0,value=1));self.assertFalse(any(s.get('ref')=='octopus' for s in c['steps']))
  c=self.case(15578,'surge_choice_0');self.assertTrue(self.has(c,'choose_dialog',player=0,value=0));self.assertTrue(self.has(c,'assert_mana',player=0,color=0,value=1))
  c=self.case(15578,'prior_countered_0');self.assertTrue(self.has(c,'cast_response',ref='prelude_counter',value=1));self.zone(c,'Sol Ring',0,'graveyard',1);self.zone(c,'Octopus',0,'battlefield',1)
 def test_octopus_type_uses_actual_calibratable_wave_and_physical_control(self):
  c=self.case(15578,'token_type_0');self.assertTrue(self.has(c,'cast',ref='real_octopus',value=1));self.assertTrue(self.has(c,'cast',ref='type_wave',value=1));self.zone(c,'Lorthos, the Tidemaker',0,'battlefield',1);self.zone(c,'Octopus',0,'battlefield',1);self.assertTrue(self.has(c,'assert_card',ref='octopus',property='power',value=8));self.assertTrue(self.has(c,'assert_matching_permanents',player=0,index=self.rows['Octopus']['csvid'],property='color',value=4))
 def test_actual_x_zero_and_counters_do_not_change_mana_value(self):
  for mode,x in [('x0',0),('x1',1),('x4',4)]:self.assertTrue(self.has(self.case(15114,mode+'_0'),'choose_x',player=0,value=x))
  c=self.case(15114,'counters_0');self.assertTrue(self.has(c,'cast',ref='counter_spell',value=1));self.assertTrue(self.has(c,'choose_x',player=0,value=0));self.zone(c,'Memnite',0,'hand',1);self.zone(c,'Darksteel Citadel',1,'battlefield',1)
 def test_world_actual_optional_keep_and_library_multisets(self):
  c=self.case(9727,'keep1_0');self.assertTrue(self.has(c,'choose_zone_card',player=0,value=self.rows['Grizzly Bears']['csvid']));self.assertTrue(self.has(c,'assert_zone',player=0,zone='hand',value=1));self.assertTrue(self.has(c,'assert_zone',player=0,zone='library',value=13));self.assertTrue(self.has(c,'assert_shuffle_count',player=0,value=1));self.assertFalse(any(s['op']=='choose_optional_zone' and s['player']==1 for s in c['steps']))
  c=self.case(9727,'keep7_0');self.assertTrue(self.has(c,'assert_zone',player=0,zone='hand',value=7));self.assertTrue(self.has(c,'assert_zone',player=0,zone='library',value=7))
 def test_world_real_hybrid_payment_and_mana_loss_not_burn(self):
  c=self.case(9727,'white_payment_0');i=next(i for i,s in enumerate(c['steps']) if s==dict(op='cast',ref='source',value=1));self.assertIn(dict(op='set_mana',player=0,color=5,value=4),c['steps'][:i])
  c=self.case(9727,'excess_mana_0');self.assertTrue(self.has(c,'assert_life',player=0,value=20));self.assertTrue(self.has(c,'assert_life',player=1,value=20));self.assertTrue(self.has(c,'assert_mana',player=1,color=3,value=0));self.assertIn(dict(op='assert_mana_total',player=0,value=2),c['steps'])
 def test_actual_tokens_cease_without_death_or_hand_cards(self):
  c=self.case(13831,'tokens_0');self.assertTrue(self.has(c,'cast',ref='tokens_spell',value=1));self.assertTrue(self.has(c,'assert_zone',player=0,zone='hand',value=2));self.assertTrue(self.has(c,'assert_zone',player=0,zone='graveyard',value=2));self.assertFalse(any(s.get('ref','').startswith('soldier_') and s['op']=='assert_card' for s in c['steps'][max(i for i,s in enumerate(c['steps']) if s['op']=='resolve')+1:]))
  c=self.case(9727,'opponent_tokens_0');self.zone(c,'Raise the Alarm',1,'graveyard',1);self.assertTrue(self.has(c,'assert_zone',player=1,zone='hand',value=0))
 def test_counsel_real_return_exile_and_true_cleanup_no_other_spellbook(self):
  c=self.case(11508,'no_max_0');self.assertFalse(any(s['name']=='Spellbook' and s['zone']=='battlefield' for s in c['setup']));self.zone(c,'Praetor\'s Counsel',0,'exile',1);self.assertTrue(self.has(c,'assert_zone',player=0,zone='hand',value=10));self.assertEqual(2,sum(s['op']=='advance_turn' for s in c['steps']));self.assertTrue(self.has(c,'discard_policy',value=1));self.assertFalse(any(s['op']=='set_max_hand_size' for s in c['steps']))
  c=self.case(11508,'opponent_limit_0');self.zone(c,'Grizzly Bears',1,'graveyard',5);self.assertTrue(self.has(c,'assert_zone',player=1,zone='hand',value=7))
 def test_recast_binds_unique_real_card_and_new_object_has_no_old_counters(self):
  c=self.case(13831,'recast_0');self.assertEqual('Wind Drake',next(x['name'] for x in c['setup'] if x['ref']=='first'));self.assertTrue(self.has(c,'bind_hand_copy',ref='recast',player=0,index=0,value=self.rows['Wind Drake']['csvid']));self.assertTrue(self.has(c,'assert_card',ref='recast',property='plus1_counters',value=0));self.assertTrue(self.has(c,'attack',ref='recast',value=0))
 def test_snapshot_and_actual_actions_no_synthetic_rules_state(self):
  for cid in m.KINDS:
   c=self.case(cid,'replay_0');self.assertEqual('assert_recorded_state',c['steps'][-1]['op']);self.assertEqual(1,sum(s['op']=='capture' for s in c['steps']));self.assertFalse(any(s['op'] in ('set_counter','set_card_state','set_storm_count','reset_death_history','transform') for s in c['steps']))
 def test_choice_encodings_match_actual_driver_contract(self):
  c=self.case(5188,'green_0');choices=[s for s in c['steps'] if s['op']=='choose_color'];self.assertEqual([dict(op='choose_color',player=0,value=3)],choices)
  for mode in ('surge','token_type'):
   c=self.case(15578,mode+'_0');seq=c['steps'];a=seq.index(dict(op='choose_dialog',player=0,value=0));b=seq.index(dict(op='cast',ref='source',value=1));self.assertLess(a,b)
  c=self.case(9727,'keep1_0');self.assertEqual(1,sum(s['op']=='choose_zone_card' for s in c['steps']));self.assertEqual([dict(op='choose_optional_zone',player=0,value=self.rows['Darksteel Citadel']['csvid'])],[s for s in c['steps'] if s['op']=='choose_optional_zone'])
  c=self.case(9727,'keep7_0');self.assertEqual(7,sum(s['op']=='choose_zone_card' for s in c['steps']));self.assertFalse(any(s['op']=='choose_optional_zone' for s in c['steps']))
 def test_prior_countered_menu_is_not_offered_and_blue_token_uses_color_mask(self):
  c=self.case(15578,'prior_countered_0');self.assertFalse(any(s['op']=='choose_dialog' for s in c['steps']));self.zone(c,'Octopus',0,'battlefield',1)
  for mode in ('surge','surge_choice','prior_countered','token_type'):
   colors=[s['value'] for s in self.case(15578,mode+'_0')['steps'] if s['op']=='assert_matching_permanents' and s.get('property')=='color' and s.get('index')==self.rows['Octopus']['csvid']]
   self.assertTrue(colors);self.assertEqual({4},set(colors))
 def test_counsel_opponent_cap_uses_real_discard_with_no_autonomous_actions(self):
  c=self.case(11508,'opponent_limit_0');self.assertEqual([dict(op='ai_turns',value=2)],[s for s in c['steps'] if s['op']=='ai_turns'])
  self.assertFalse(any(s['zone']=='battlefield' for s in c['setup']))
  self.assertEqual({'Grizzly Bears'},{s['name'] for s in c['setup'] if s['ref']!='source'})
  self.assertTrue(self.has(c,'assert_zone',player=0,zone='hand',value=11));self.zone(c,'Grizzly Bears',1,'graveyard',5);self.assertTrue(self.has(c,'assert_zone',player=1,zone='hand',value=7))
 def test_coastal_whole_Oracle_and_true_single_opponent_discount(self):
  self.assertEqual('{6}{U}',self.o['Coastal Breach']['mana_cost']);self.assertIn('each opponent',self.o['Coastal Breach']['oracle_text'])
  for seat in (0,1):
   c=self.case(16594,'normal_'+str(seat));seq=c['steps'];i=seq.index(dict(op='cast',ref='source',value=1));self.assertIn(dict(op='set_mana',player=seat,color=0,value=5),seq[:i]);self.assertIn(dict(op='set_mana',player=seat,color=2,value=1),seq[:i]);self.zone(c,'Forest',seat,'battlefield',1);self.zone(c,'Darksteel Citadel',1-seat,'battlefield',1);self.zone(c,'Hill Giant',1-seat,'hand',1);self.zone(c,'Primal Rage',1-seat,'hand',1);self.zone(c,'Spellbook',seat,'hand',1)
  c=self.case(16594,'full_budget_0');self.assertIn(dict(op='set_mana',player=0,color=0,value=6),c['steps']);self.assertTrue(self.has(c,'assert_mana',player=0,color=0,value=1))
  c=self.case(16594,'one_short_1');self.assertIn(dict(op='cast',ref='source',value=0),c['steps']);self.zone(c,'Coastal Breach',1,'hand',1)
 def test_coastal_actual_owner_token_attachment_and_recast_boundaries(self):
  c=self.case(16594,'foreign_0');self.zone(c,'Grizzly Bears',1,'hand',1);self.zone(c,'Grizzly Bears',0,'battlefield',0)
  c=self.case(16594,'tokens_1');self.zone(c,'Soldier',1,'battlefield',0);self.zone(c,'Raise the Alarm',1,'graveyard',1)
  c=self.case(16594,'attached_0');self.zone(c,'Holy Strength',1,'hand',1);self.zone(c,'Bonesplitter',0,'hand',1)
  c=self.case(16594,'recast_0');self.assertTrue(self.has(c,'bind_hand_copy',ref='recast',player=0,index=0,value=self.rows['Wind Drake']['csvid']));self.assertTrue(self.has(c,'attack',ref='recast',value=0))
if __name__=='__main__':unittest.main()
