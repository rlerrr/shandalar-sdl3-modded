"""Independent Oracle boundaries and lawful input-plan guards for mass damage."""
import copy,json,unittest
import fixed_cost_mass_damage_recipes as m
class MassDamageContracts(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'};cls.o=json.loads((m.PROFILE.parent/'oracle.json').read_bytes())['cards']
 def case(self,cid,v):
  name=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==cid);p=m.classify(self.o[name],cid);d=dict(family=m.FAMILY,version=2,params=p,oracle_text=self.o[name]['oracle_text']);return m.expand(name,cid,d,p,[v],self.rows,self.o)[0]
 def has(self,c,op,**kw):
  seq=c['steps']
  if op.startswith('assert_'):
   cut=max((i for i,step in enumerate(seq) if step['op'] in ('resolve','resolve_response','cleanup')),default=-1);seq=seq[cut+1:]
  return dict(op=op,**kw) in seq
 def zone(self,c,n,player,zone,value):self.assertTrue(self.has(c,'assert_zone_multiplicity',player=player,zone=zone,index=self.rows[n]['csvid'],value=value),(n,zone,value))
 def test_whole_oracle_registry_and_rider_mutations_rejected(self):
  m.validate_witnesses(self.o,self.rows)
  for n in m.profiles()['sources']:
   bad=copy.deepcopy(self.o[n]);bad['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(bad)
  rows=copy.deepcopy(self.rows);rows['Radiant Flames']['handler']='card_dummy'
  with self.assertRaises(ValueError):m.validate_witnesses(self.o,rows)
 def test_schema_variants_and_foreign_identity_fail_closed(self):
  p=m.classify(self.o['Needle Storm']);d=dict(family=m.FAMILY,version=2,params=dict(p,mana=[0]*6),oracle_text=self.o['Needle Storm']['oracle_text'])
  with self.assertRaises(ValueError):m.spec(d,self.o['Needle Storm'])
  with self.assertRaises(ValueError):self.case(3215,'invented_0')
  with self.assertRaises(ValueError):m.classify(self.o['Needle Storm'],8690)
 def test_flying_and_ground_negative_scope(self):
  c=self.case(3215,'mixed_0');self.zone(c,'Wind Drake',0,'graveyard',1)
  self.assertTrue(self.has(c,'assert_card',ref='enemy_giant',property='damage',value=0))
  c=self.case(3215,'ground_only_1');self.assertTrue(self.has(c,'assert_card',ref='enemy_giant',property='damage',value=0))
 def test_cast_phase_damage_and_real_phase_actions(self):
  for v,life in [('mixed_0',17),('offturn_0',18),('combat_0',18),('second_main_0',17)]:
   c=self.case(8690,v);self.assertTrue(self.has(c,'assert_life',player=0,value=life));self.assertTrue(self.has(c,'assert_life',player=1,value=life))
  self.assertTrue(self.has(self.case(8690,'combat_0'),'begin_attackers'))
  self.assertTrue(self.has(self.case(8690,'second_main_0'),'end_combat_step',value=0))
 def test_pirate_exclusion_is_real_typed_witness(self):
  c=self.case(17414,'pirates_only_0');self.assertEqual(2,sum(e['name']=='Rishadan Airship' for e in c['setup']))
  for r in ('own_pirate','enemy_pirate'):self.assertTrue(self.has(c,'assert_card',ref=r,property='damage',value=0))
  self.assertFalse(any(s.get('property')=='subtype_Pirate' for s in c['steps']))
 def test_pirate_receipts_are_post_resolution_not_initial_board(self):
  for owner in (0,1):
   c=self.case(17414,'mixed_'+str(owner));seq=c['steps'];cut=max(i for i,s in enumerate(seq) if s['op']=='resolve')
   for ref in ('own_pirate','enemy_pirate'):
    self.assertIn(dict(op='assert_card',ref=ref,property='damage',value=0),seq[cut+1:])
   for actor in (0,1):
    self.assertIn(dict(op='assert_zone_multiplicity',player=actor,zone='battlefield',index=4573,value=1),seq[cut+1:])
   self.assertIn(dict(op='assert_card',ref='own_wall',property='damage',value=2),seq[cut+1:])
 def test_discount_counts_all_creatures_and_preserves_red_floor(self):
  for v,generic in [('count0_0',8),('mixed_0',4),('count8_0',0),('count9_0',0)]:
   c=self.case(11884,v);a=next(i for i,s in enumerate(c['steps']) if s==dict(op='cast',ref='source',value=1));self.assertIn(dict(op='set_mana',player=0,color=0,value=generic),c['steps'][:a]);self.assertIn(dict(op='set_mana',player=0,color=4,value=1),c['steps'][:a])
  self.assertTrue(self.has(self.case(11884,'short_red_0'),'cast',ref='source',value=0))
 def test_thirteen_damage_keeps_indestructible_but_red_protection_prevents(self):
  c=self.case(11884,'guarded_0');self.assertTrue(self.has(c,'assert_card',ref='indestructible_0',property='damage',value=13));self.assertTrue(self.has(c,'assert_card',ref='protected_1',property='damage',value=0))
  self.zone(c,'Deadly Insect',0,'graveyard',1);self.zone(c,'Slippery Bogle',1,'graveyard',1)
 def test_resolution_count_changes_from_actual_token_spell_and_bounce(self):
  c=self.case(10742,'gain_tokens_0');self.assertTrue(self.has(c,'cast_response',ref='response',value=1));self.assertTrue(self.has(c,'assert_card',ref='own_wall',property='damage',value=6));self.assertTrue(self.has(c,'resolve_response'))
  c=self.case(10742,'lose_creature_0');self.zone(c,'Hill Giant',1,'hand',1);self.assertTrue(self.has(c,'assert_card',ref='own_wall',property='damage',value=3))
 def test_converge_actual_payment_colors_and_generic_choice_intents(self):
  for v,damage in [('one_color_0',1),('two_colors_0',2),('three_colors_0',3)]:
   c=self.case(15407,v);self.assertTrue(self.has(c,'assert_card',ref='own_wall',property='damage',value=damage));self.assertEqual(2,sum(s['op']=='choose_mana' for s in c['steps']))
  self.assertFalse(any(s['op']=='choose_mana' for s in self.case(15407,'three_colors_1')['steps']))
 def test_target_team_player_and_real_paid_planeswalker(self):
  c=self.case(12550,'mixed_0');self.assertTrue(self.has(c,'choose_player',player=0,value=1));self.assertTrue(self.has(c,'assert_life',player=1,value=16));self.assertTrue(self.has(c,'assert_card',ref='own_wall',property='damage',value=0));self.assertTrue(self.has(c,'assert_card',ref='enemy_giant',property='damage',value=1))
  c=self.case(12550,'walker_1');self.assertTrue(self.has(c,'cast',ref='walker',value=1));self.assertTrue(self.has(c,'choose_target',ref='walker',player=1));self.zone(c,'Jace Beleren',0,'graveyard',1);self.assertFalse(self.has(c,'assert_life',player=0,value=16))
 def test_fizzle_retains_parent_payment_without_team_damage(self):
  c=self.case(12550,'walker_bounced_0');self.assertTrue(self.has(c,'announce_spell',ref='source'));self.assertTrue(self.has(c,'cast_response',ref='response',value=1));self.zone(c,'Jace Beleren',1,'hand',1);self.assertTrue(self.has(c,'assert_card',ref='enemy_giant',property='damage',value=0))
 def test_each_player_nonbasic_count_not_basic_land_types_or_global_count(self):
  c=self.case(3538,'mixed_0');self.assertTrue(self.has(c,'assert_life',player=0,value=16));self.assertTrue(self.has(c,'assert_life',player=1,value=18))
  for pl in (0,1):self.assertTrue(self.has(self.case(3538,'basics_only_0'),'assert_life',player=pl,value=20))
  c=self.case(3538,'land_bounced_0');self.assertTrue(self.has(c,'assert_life',player=0,value=18));self.zone(c,'Taiga',0,'hand',1)
 def test_counter_is_unique_native_parent_and_real_response_drains(self):
  for cid in m.KINDS:
   c=self.case(cid,'countered_0');seq=c['steps'];a=seq.index(dict(op='announce_spell',ref='source'));b=seq.index(dict(op='cast_response',ref='response',value=1));self.assertLess(a,b);self.assertFalse(any(s['op']=='choose_target' and s.get('ref')=='source' for s in seq));self.assertIn(dict(op='resolve_response'),seq);self.assertIn(dict(op='assert_stack',value=0),seq[b:])
 def test_cleanup_and_snapshot_reexecute_real_damage(self):
  c=self.case(10742,'cleanup_0');i=c['steps'].index(dict(op='cleanup'));self.assertIn(dict(op='assert_card',ref='own_wall',property='damage',value=0),c['steps'][i:])
  c=self.case(3538,'replay_1');self.assertEqual(1,sum(s['op']=='capture' for s in c['steps']));self.assertEqual('assert_recorded_state',c['steps'][-1]['op']);self.assertEqual(2,sum(s['op']=='resolve' for s in c['steps']))
 def test_real_action_only_and_no_noninstance_property_receipts(self):
  for cid in m.KINDS:
   c=self.case(cid,'other_zones_0');self.assertFalse(any(s['op'] in ('set_counter','set_card_state','reset_death_history','transform') for s in c['steps']));seeded={x['ref'] for x in c['setup'] if x['zone'] in ('library','graveyard','exile')};self.assertFalse(any(s['op'] in ('assert_card','require_card') and s.get('ref') in seeded for s in c['steps']))
 def test_gate_scope_own_count_not_enemy_or_dual_land(self):
  for variant,amount in [('gate0_0',0),('gate1_0',1),('gate2_0',2),('opponent_gates_0',0),('gate_bounced_0',1)]:
   c=self.case(19633,variant);self.assertTrue(self.has(c,'assert_card',ref='own_wall',property='damage',value=amount))
  c=self.case(19633,'gate_bounced_0');self.assertTrue(self.has(c,'cast_response',ref='response',value=1));self.zone(c,'Azorius Guildgate',0,'hand',1)
 def test_acidic_soil_each_players_all_lands_not_nonbasic_only(self):
  c=self.case(3689,'mixed_0');self.assertTrue(self.has(c,'assert_life',player=0,value=18));self.assertTrue(self.has(c,'assert_life',player=1,value=19))
  c=self.case(3689,'basics_only_1');self.assertTrue(self.has(c,'assert_life',player=1,value=18));self.assertTrue(self.has(c,'assert_life',player=0,value=19))
  c=self.case(3689,'opponent_lands_1');self.assertTrue(self.has(c,'assert_life',player=1,value=20));self.assertTrue(self.has(c,'assert_life',player=0,value=17))
 def test_incite_rebellion_uses_separate_resolution_counts(self):
  c=self.case(14467,'asymmetric_0');self.assertTrue(self.has(c,'assert_life',player=0,value=18));self.assertTrue(self.has(c,'assert_life',player=1,value=17));self.assertTrue(self.has(c,'assert_card',ref='own_wall',property='damage',value=2));self.zone(c,'Hill Giant',1,'graveyard',1)
  c=self.case(14467,'lose_creature_0');self.assertTrue(self.has(c,'assert_life',player=1,value=19));self.assertTrue(self.has(c,'assert_card',ref='enemy_bear',property='damage',value=1))
  c=self.case(14467,'gain_tokens_1');self.assertTrue(self.has(c,'cast_response',ref='response',value=1));self.assertTrue(self.has(c,'assert_life',player=1,value=18));self.assertTrue(self.has(c,'assert_life',player=0,value=16))
 def test_flame_wave_four_team_damage_and_own_controller_boundary(self):
  c=self.case(3367,'mixed_0');self.assertTrue(self.has(c,'choose_player',player=0,value=1));self.assertTrue(self.has(c,'assert_life',player=1,value=16));self.zone(c,'Hill Giant',1,'graveyard',1);self.assertTrue(self.has(c,'assert_card',ref='own_wall',property='damage',value=0))
  c=self.case(3367,'own_walker_1');self.assertTrue(self.has(c,'cast',ref='walker',value=1));self.zone(c,'Jace Beleren',1,'graveyard',1);self.assertTrue(self.has(c,'assert_card',ref='own_wall',property='damage',value=4));self.assertTrue(self.has(c,'assert_life',player=1,value=20))
if __name__=='__main__':unittest.main()
