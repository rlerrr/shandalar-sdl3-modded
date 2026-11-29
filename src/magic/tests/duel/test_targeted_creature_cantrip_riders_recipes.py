"""Ordinary discovery against staged pins and immutable gameplay helper APIs."""
from pathlib import Path
import sys,json,copy,unittest
sys.dont_write_bytecode=True
ROOT=next(p for p in Path(__file__).resolve().parents if(p/'src/magic/tests/duel/generate_cases.py').is_file());LIVE=ROOT/'src/magic/tests/duel'
if str(LIVE) not in sys.path:sys.path.append(str(LIVE))
import targeted_creature_cantrip_riders_recipes as m
class CantripContracts(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'};cls.o=json.loads((m.PROFILE.parent/'oracle.json').read_bytes())['cards']
 def case(self,cid,v):
  n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==cid);p=m.classify(self.o[n],cid);d=dict(family=m.FAMILY,version=2,params=p,oracle_text=self.o[n]['oracle_text']);m.spec(d,self.o[n]);return m.expand(n,cid,d,p,[v],self.rows,self.o)[0]
 def has(self,c,op,**v):return dict(op=op,**v) in c['steps']
 def last(self,c,op,**v):
  found=[s for s in c['steps'] if s['op']==op and all(s.get(k)==x for k,x in v.items())];self.assertTrue(found,(op,v));return found[-1]['value']
 def pt(self,c,r,p,t):self.assertEqual(p,self.last(c,'assert_card',ref=r,property='power'));self.assertEqual(t,self.last(c,'assert_card',ref=r,property='toughness'))
 def zone(self,c,n,p,z,num):self.assertEqual(num,self.last(c,'assert_zone_multiplicity',player=p,zone=z,index=self.rows[n]['csvid']))
 def test_whole_record_and_registry_fail_closed(self):
  m.validate_witnesses(self.o,self.rows)
  for n in m.profiles()['sources']:
   o=copy.deepcopy(self.o[n]);o['oracle_text']+=' You gain 1 life.'
   with self.assertRaises(ValueError):m.classify(o)
  r=copy.deepcopy(self.rows);r['Snakeform']['handler']='card_dummy'
  with self.assertRaises(ValueError):m.validate_witnesses(self.o,r)
 def test_shape_and_selected_case_mutation_rejected(self):
  p=m.classify(self.o['Shadow Rift']);d=dict(family=m.FAMILY,version=2,params=dict(p,draw=2),oracle_text=self.o['Shadow Rift']['oracle_text'])
  with self.assertRaises(ValueError):m.spec(d,self.o['Shadow Rift'])
  with self.assertRaises(ValueError):self.case(9872,'empty_library_0')
 def test_actual_cast_target_and_draw_identity_every_source(self):
  for cid in m.KINDS:
   c=self.case(cid,'effect_0');self.assertTrue(self.has(c,'cast',ref='source',value=1));self.assertTrue(self.has(c,'choose_target',player=0,ref='first'));self.zone(c,'Plains',0,'hand',1);self.assertEqual(2,self.last(c,'assert_zone',player=0,zone='library'));self.assertEqual(3,self.last(c,'assert_zone',player=1,zone='library'));self.assertFalse(any(s['op']=='draw' for s in c['steps']))
 def test_invalid_target_and_countered_do_not_draw(self):
  for cid in m.KINDS:
   for mode in ('removed','countered','hexproof'):
    c=self.case(cid,mode+'_0');self.assertEqual(3,self.last(c,'assert_zone',player=0,zone='library'));self.assertTrue(self.has(c,'cast_response',ref='response',value=1))
 def test_draw_caster_not_creature_controller_and_owner(self):
  for cid in m.KINDS:
   c=self.case(cid,'opponent_target_0');self.assertEqual(1,next(x['player'] for x in c['setup'] if x['ref']=='first'));self.zone(c,'Plains',0,'hand',1);self.assertEqual(0,self.last(c,'assert_zone',player=1,zone='hand'))
   c=self.case(cid,'foreign_1');self.assertIn('opponent_owned',next(x for x in c['setup'] if x['ref']=='first')['state']);self.zone(c,'Plains',1,'hand',1)
 def test_infection_actual_permanent_minus_counter_and_zero_toughness_draw(self):
  c=self.case(11286,'effect_0');self.assertEqual(1,self.last(c,'assert_counter',ref='first',counter_kind='minus1'));self.pt(c,'first',1,1)
  for mode,n in (('zero_toughness','Memnite'),('indestructible','Darksteel Myr')):
   c=self.case(11286,mode+'_0');self.zone(c,n,0,'graveyard',1);self.zone(c,'Plains',0,'hand',1)
 def test_counter_cancellation_cleanup_and_repeat_are_real_actions(self):
  c=self.case(11286,'plusminus_cancel_0');self.assertTrue(self.has(c,'cast',ref='prelude',value=1));self.assertEqual(0,self.last(c,'assert_counter',ref='first',counter_kind='minus1'));self.assertEqual(0,self.last(c,'assert_card',ref='first',property='plus1_counters'));self.pt(c,'first',2,2)
  c=self.case(11286,'counter_persists_0');self.assertTrue(self.has(c,'cleanup'));self.assertEqual(1,self.last(c,'assert_counter',ref='first',counter_kind='minus1'));self.pt(c,'first',1,1)
  c=self.case(11286,'repeat_0');self.assertTrue(self.has(c,'cast',ref='again',value=1));self.zone(c,'Plains',0,'hand',1);self.zone(c,'Mountain',0,'hand',1);self.zone(c,'Grizzly Bears',0,'graveyard',1)
 def test_source_counter_does_not_follow_recast_new_object(self):
  c=self.case(11286,'recast_0');self.assertTrue(self.has(c,'bind_hand_copy',ref='returned',player=0,index=0,value=self.rows['Grizzly Bears']['csvid']));self.pt(c,'returned',2,2);self.assertEqual(0,self.last(c,'assert_counter',ref='returned',counter_kind='minus1'));self.assertTrue(self.has(c,'attack',ref='returned',value=0))
 def test_shadow_actual_attack_defense_and_shadow_blocker_compatibility(self):
  c=self.case(3274,'ground_attack_0');self.assertTrue(self.has(c,'block',ref='blocker',other='first',value=0));self.assertEqual(18,self.last(c,'assert_life',player=1))
  c=self.case(3274,'normal_defend_0');self.assertTrue(self.has(c,'block',ref='first',other='enemy',value=0));self.assertEqual(17,self.last(c,'assert_life',player=0))
  c=self.case(3274,'shadow_defend_1');self.assertTrue(self.has(c,'block',ref='first',other='enemy',value=1));self.zone(c,'Soltari Foot Soldier',0,'graveyard',1)
 def test_shadow_expiry_and_late_real_haste_creature(self):
  c=self.case(3274,'expiry_0');self.assertTrue(self.has(c,'block',ref='blocker',other='first',value=1));self.zone(c,'Grizzly Bears',0,'graveyard',1)
  c=self.case(3274,'late_entry_0');self.assertTrue(self.has(c,'cast',ref='late',value=1));self.assertTrue(self.has(c,'attack',ref='late',value=1));self.assertTrue(self.has(c,'block',ref='blocker',other='late',value=1));self.assertEqual(20,self.last(c,'assert_life',player=1))
 def test_snake_actual_type_color_base_stats_and_lost_flying(self):
  c=self.case(9872,'flying_loss_0');self.pt(c,'first',1,1);self.assertTrue(self.has(c,'assert_card',ref='first',property='color',value=8));self.assertTrue(self.has(c,'assert_matching_permanents',player=0,index=0,property='subtype_Snake',value=1));self.assertTrue(self.has(c,'assert_matching_permanents',player=0,index=0,property='subtype_Elemental',value=0));self.assertTrue(self.has(c,'block',ref='blocker',other='first',value=1))
 def test_snake_activated_ability_loss_and_cleanup_restoration(self):
  for seat in (0,1):
   c=self.case(9872,'ability_loss_'+str(seat));values=[s['value'] for s in c['steps'] if s['op']=='can_activate' and s['ref']=='first'];self.assertEqual([1,0,1],values)
 def test_snake_real_counter_and_boost_layers_not_raw_stat_setters(self):
  c=self.case(9872,'counter_layer_0');self.assertTrue(self.has(c,'assert_card',ref='first',property='power',value=2));self.pt(c,'first',5,5);self.assertTrue(self.has(c,'cast',ref='prelude',value=1))
  for mode in ('growth_before','growth_after'):
   c=self.case(9872,mode+'_0');self.assertTrue(self.has(c,'assert_card',ref='first',property='power',value=4));self.pt(c,'first',4,4)
 def test_snake_hybrid_real_mono_green_blue_costs_and_expiry(self):
  for v,color in (('blue_0',2),('green_1',3)):
   c=self.case(9872,v);self.assertTrue(self.has(c,'set_mana',player=int(v[-1]),color=0,value=2));self.assertTrue(self.has(c,'set_mana',player=int(v[-1]),color=color,value=1));self.assertFalse(any(s['op']=='choose_dialog' for s in c['steps']))
  c=self.case(9872,'expiry_0');self.pt(c,'first',4,4);self.assertTrue(self.has(c,'assert_card',ref='first',property='color',value=4));self.assertTrue(self.has(c,'block',ref='blocker',other='first',value=0))
 def test_artifact_protection_blocks_colorless_and_colored_artifact_creatures(self):
  for mode in ('artifact_block','colored_artifact_block'):
   c=self.case(11380,mode+'_0');self.assertTrue(self.has(c,'block',ref='blocker',other='first',value=0));self.assertEqual(18,self.last(c,'assert_life',player=1))
 def test_artifact_combat_damage_prevented_and_nonartifact_damage_unchanged(self):
  c=self.case(11380,'artifact_damage_0');self.assertTrue(self.has(c,'block',ref='first',other='enemy',value=1));self.assertEqual(0,self.last(c,'assert_card',ref='first',property='damage'));self.zone(c,'Memnite',1,'graveyard',1)
  c=self.case(11380,'nonartifact_damage_0');self.zone(c,'Grizzly Bears',0,'graveyard',1);self.assertEqual(2,self.last(c,'assert_card',ref='enemy',property='damage'))
 def test_real_paid_artifact_target_predicate_and_equipment_detachment(self):
  c=self.case(11380,'artifact_target_0');self.assertTrue(self.has(c,'cast',ref='artifact_source',value=1));self.assertEqual(0,self.last(c,'can_target_creature',ref='artifact_source',other='first'));self.assertEqual(1,self.last(c,'can_target_creature',ref='artifact_source',other='other'))
  c=self.case(11380,'detach_0');self.assertTrue(self.has(c,'cast',ref='equipment',value=1));self.assertTrue(self.has(c,'activate',ref='equipment',value=1));self.assertTrue(self.has(c,'assert_card',ref='first',property='power',value=4));self.pt(c,'first',2,2);self.zone(c,'Bonesplitter',0,'battlefield',1);self.assertEqual(0,self.last(c,'can_target_creature',ref='equipment',other='first'))
 def test_last_card_draw_and_actual_scheduled_turns_are_bounded(self):
  for cid in m.KINDS:
   c=self.case(cid,'one_card_0');self.assertEqual(0,self.last(c,'assert_zone',player=0,zone='library'));self.zone(c,'Plains',0,'hand',1)
  c=self.case(3274,'expiry_0');self.assertTrue(any(s['op']=='advance_scheduled_turn' for s in c['steps']));self.assertFalse(any(s['op']=='advance_turn' for s in c['steps']))
 def test_actual_counter_replay_and_no_forged_history_or_counters(self):
  for cid in m.KINDS:
   c=self.case(cid,'replay_0');self.assertEqual('assert_recorded_state',c['steps'][-1]['op']);self.assertFalse(any(s['op'] in ('set_counter','set_card_state','reset_death_history','set_storm_count') for s in c['steps']))
   c=self.case(cid,'countered_0');self.assertTrue(self.has(c,'cast_response',ref='response',value=1));self.assertEqual(3,self.last(c,'assert_zone',player=0,zone='library'))
if __name__=='__main__':unittest.main()
