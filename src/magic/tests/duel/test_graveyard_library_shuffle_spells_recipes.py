"""Self-contained ordinary-discovery guards for real shuffle and trigger contracts."""
from pathlib import Path
import sys,json,copy,unittest
sys.dont_write_bytecode=True
R=next(p for p in Path(__file__).resolve().parents if(p/'src/magic/tests/duel/generate_cases.py').is_file());D=R/'src/magic/tests/duel'
if str(D) not in sys.path:sys.path.append(str(D))
import graveyard_library_shuffle_spells_recipes as m
class GraveShuffleContracts(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'};cls.o=json.loads((m.PROFILE.parent/'oracle.json').read_bytes())['cards']
 def case(self,cid,v):
  n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==cid);p=m.classify(self.o[n],cid);d=dict(family=m.FAMILY,version=2,params=p,oracle_text=self.o[n]['oracle_text']);return m.expand(n,cid,d,p,[v],self.rows,self.o)[0]
 def last(self,c,op,**kw):return [s['value'] for s in c['steps'] if s['op']==op and all(s.get(k)==v for k,v in kw.items())][-1]
 def zone(self,c,n,pl,z,v):self.assertEqual(v,self.last(c,'assert_zone_multiplicity',player=pl,zone=z,index=self.rows[n]['csvid']))
 def test_whole_normal_record_and_primary_pins_fail_closed(self):
  m.validate_witnesses(self.o,self.rows)
  for n in m.profiles()['sources']:
   o=copy.deepcopy(self.o[n]);o['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(o)
  rows=copy.deepcopy(self.rows);rows['Morality Shift']['handler']='card_dummy'
  with self.assertRaises(ValueError):m.validate_witnesses(self.o,rows)
 def test_independent_printed_funding_and_real_legal_main(self):
  costs={5802:[0,0,0,1,0,0],2979:[1,0,0,1,0,0],7903:[3,0,1,0,0,0],12134:[7,0,0,0,0,1],3022:[1,0,1,0,0,0],5978:[5,2,0,0,0,0]}
  for cid,cost in costs.items():
   for seat in (0,1):
    c=self.case(cid,'effect_'+str(seat));cast=c['steps'].index(dict(op='cast',ref='source',value=1));self.assertIn(dict(op='turn',player=seat,value=0),c['steps'][:cast])
    for color,amount in enumerate(cost):self.assertIn(dict(op='set_mana',player=seat,color=color,value=amount),c['steps'][14:cast])
 def test_real_target_player_before_caster_grave_selectors(self):
  c=self.case(5802,'effect_0');steps=c['steps'];first=next(i for i,s in enumerate(steps) if s['op']=='choose_player');grave=next(i for i,s in enumerate(steps) if s['op']=='choose_zone_card');self.assertLess(first,grave);self.assertEqual(1,steps[first]['value']);self.assertEqual(4,sum(s['op']=='choose_zone_card' for s in steps));self.zone(c,'Nameless Inversion',1,'library',1);self.zone(c,'Nameless Inversion',0,'graveyard',1)
 def test_zero_target_still_has_live_player_and_shuffle_instruction(self):
  for cid in (5802,2979):
   c=self.case(cid,'zero_0');self.assertIn(dict(op='choose_optional_zone',player=0,value=self.rows['Forest']['csvid']),c['steps']);self.assertEqual(1,self.last(c,'assert_shuffle_count',player=1));self.zone(c,'Grizzly Bears',1,'graveyard',1)
 def test_blessing_draws_for_caster_not_grave_owner(self):
  c=self.case(2979,'effect_0');self.zone(c,'Plains',0,'hand',1);self.assertEqual(0,self.last(c,'assert_zone',player=1,zone='hand'));self.assertEqual(1,self.last(c,'assert_shuffle_count',player=1));self.zone(c,"Gaea's Blessing",0,'graveyard',1)
 def test_self_cantrip_uses_homogeneous_lawful_draw_endpoint(self):
  c=self.case(2979,'self_0');self.zone(c,'Forest',0,'hand',1);self.zone(c,'Forest',0,'library',4);self.assertFalse(any(s['op']=='assert_zone_card' and s['player']==0 for s in c['steps']))
 def test_genuine_mill_trigger_source_is_library_not_fake_callback(self):
  for seat in (0,1):
   c=self.case(2979,'mill_'+str(seat));self.assertEqual('library',next(s['zone'] for s in c['setup'] if s['ref']=='source'));self.assertIn(dict(op='cast',ref='mill_spell',value=1),c['steps']);self.assertFalse(any(s['op']=='cast' and s['ref']=='source' for s in c['steps']));self.zone(c,"Gaea's Blessing",seat,'library',1);self.zone(c,'Tome Scour',seat,'library',1);self.assertEqual(0,self.last(c,'assert_zone',player=seat,zone='graveyard'));self.assertEqual(1,self.last(c,'assert_shuffle_count',player=seat))
 def test_nonlibrary_discard_does_not_trigger_blessing(self):
  c=self.case(2979,'discard_0');self.assertIn(dict(op='cast',ref='discard_spell',value=1),c['steps']);self.zone(c,"Gaea's Blessing",0,'graveyard',1);self.assertEqual(0,self.last(c,'assert_shuffle_count',player=0));self.assertIn(dict(op='discard_policy',value=1),c['steps'])
 def test_both_players_full_multisets_and_empty_shuffles(self):
  c=self.case(7903,'empty_0')
  for pl in (0,1):self.assertEqual(1,self.last(c,'assert_shuffle_count',player=pl))
  c=self.case(7903,'duplicates_0')
  for pl in (0,1):self.zone(c,'Forest',pl,'library',5);self.zone(c,'Grizzly Bears',pl,'library',1)
 def test_life_counts_cards_not_creatures_and_excludes_pending_source(self):
  c=self.case(12134,'many_0');self.assertEqual(30,self.last(c,'assert_life',player=0));self.assertEqual(20,self.last(c,'assert_life',player=1));self.zone(c,"Archangel's Light",0,'graveyard',1)
 def test_paradigm_exiles_old_library_and_recycles_old_grave(self):
  c=self.case(3022,'effect_0');self.zone(c,'Plains',0,'exile',1);self.zone(c,'Nameless Inversion',0,'library',1);self.zone(c,'Grizzly Bears',0,'library',1);self.zone(c,'Paradigm Shift',0,'graveyard',1)
  with self.assertRaises(ValueError):self.case(3022,'empty_grave_0')
 def test_exchange_is_not_merge_and_retains_source_after_shuffle(self):
  c=self.case(5978,'effect_0');self.zone(c,'Plains',0,'graveyard',1);self.zone(c,'Nameless Inversion',0,'library',1);self.zone(c,'Morality Shift',0,'graveyard',1);self.assertEqual(3,self.last(c,'assert_zone',player=0,zone='library'));self.assertEqual(4,self.last(c,'assert_zone',player=0,zone='graveyard'))
 def test_countered_and_snapshot_have_real_response_and_no_forged_state(self):
  forbidden={'set_counter','set_card_state','set_phase','create_legacy','reset_death_history'}
  for cid in m.KINDS:
   c=self.case(cid,'countered_0');self.assertIn(dict(op='cast_response',ref='response',value=1),c['steps']);self.assertEqual(0,self.last(c,'assert_shuffle_count',player=0));self.assertEqual(0,self.last(c,'assert_shuffle_count',player=1));self.assertEqual('assert_recorded_state',self.case(cid,'replay_0')['steps'][-1]['op'])
   for v in m.variants(m.classify(next(o for n,o in self.o.items() if n in m.profiles()['sources'] and m.profiles()['sources'][n]['registry']['csvid']==cid))):self.assertFalse(any(s['op'] in forbidden for s in self.case(cid,v)['steps']))
 def test_measured_human_mill_reveal_ACK_only(self):
  c=self.case(2979,'mill_0');steps=c['steps'];resolve=next(i for i,s in enumerate(steps) if s['op']=='resolve');self.assertEqual(dict(op='choose_dialog',player=0,value=0),steps[resolve-1]);self.assertFalse(any(s['op']=='choose_dialog' for s in self.case(2979,'mill_1')['steps']));self.zone(c,'Tome Scour',0,'library',1)
 def test_followers_preserve_actual_cost_type_and_owner_draw(self):
  for cid,cost,instant in ((6233,[2,0,1,0,0,0],False),(14950,[3,0,1,0,0,0],True),(19579,[2,0,1,0,0,0],False)):
   c=self.case(cid,'effect_0');n=c['card'];self.assertEqual(instant,m.classify(self.o[n])['instant']);self.assertEqual(cost,m.classify(self.o[n])['normal_mana']);self.zone(c,'Nameless Inversion',1,'library',1);self.zone(c,n,0,'graveyard',1);self.assertEqual(1,self.last(c,'assert_shuffle_count',player=1));self.assertEqual(int(cid!=6233),self.last(c,'assert_zone',player=0,zone='hand'))
 def test_all_targets_illegal_via_real_player_shroud_is_not_partial_fizzle(self):
  for cid in m.FOLLOWER_KINDS:
   for seat in (0,1):
    c=self.case(cid,'player_shroud_'+str(seat));self.assertIn(dict(op='cast_response',ref='protection',value=1),c['steps']);self.assertIn(dict(op='resolve_response'),c['steps']);self.assertEqual(0,self.last(c,'assert_shuffle_count',player=1-seat));self.assertEqual(0,self.last(c,'assert_zone',player=seat,zone='hand'));self.zone(c,'Gilded Light',1-seat,'graveyard',1);self.zone(c,'Nameless Inversion',1-seat,'graveyard',1)
 def test_clear_sorcery_has_no_offturn_alias_and_learn_has_real_instant(self):
  with self.assertRaises(ValueError):self.case(19579,'offturn_0')
  c=self.case(14950,'offturn_0');cast=c['steps'].index(dict(op='cast',ref='source',value=1));self.assertIn(dict(op='turn',player=1,value=0),c['steps'][:cast])
if __name__=='__main__':unittest.main()
