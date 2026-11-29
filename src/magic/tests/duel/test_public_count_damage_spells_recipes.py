"""Local-data ordinary discovery guards for six actual counted-damage controls."""
from pathlib import Path
import json,sys,unittest,copy
sys.dont_write_bytecode=True
R=next(p for p in Path(__file__).resolve().parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());D=R/'src/magic/tests/duel'
if str(D) not in sys.path:sys.path.append(str(D))
import public_count_damage_spells_recipes as m
class PublicCountControls(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'};cls.o=json.loads((m.PROFILE.parent/'oracle.json').read_bytes())['cards']
 def source(self,cid):return next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==cid)
 def case(self,cid):
  n=self.source(cid);p=m.classify(self.o[n],cid);d=dict(family=m.FAMILY,version=2,params=p,oracle_text=self.o[n]['oracle_text']);return m.expand(n,cid,d,p,m.variants(p),self.rows,self.o)[0]
 def matrix(self,cid,v):
  n=self.source(cid);p=m.classify(self.o[n],cid);d=dict(family=m.FAMILY,version=2,params=p,oracle_text=self.o[n]['oracle_text']);return m.expand(n,cid,d,p,[v],self.rows,self.o)[0]
 def test_full_exact_Oracle_and_registry_mutations_rejected(self):
  m.validate_witnesses(self.o,self.rows)
  for cid in m.KINDS:
   o=copy.deepcopy(self.o[self.source(cid)]);o['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(o)
  rows=copy.deepcopy(self.rows);rows['Gaze of Adamaro']['handler']='card_dummy'
  with self.assertRaises(ValueError):m.validate_witnesses(self.o,rows)
 def test_actual_paid_turn_chooser_and_no_invented_X_or_splice_menu(self):
  for cid,v in m.CONTROLS.items():
   c=self.case(cid);s=c['steps'];p=int(v[-1]);self.assertIn(dict(op='turn',player=p,value=0),s);self.assertIn(dict(op='cast',ref='source',value=1),s);self.assertIn(dict(op='require_card',ref='source',property='in_hand',value=0),s)
   choice=dict(op='choose_player',player=p,value=1-p) if cid in (11674,7643,1164) else dict(op='choose_target',player=p,ref='victim');self.assertIn(choice,s);self.assertFalse(any(x['op'] in ('choose_x','choose_number','choose_dialog','require_can_cast') for x in s))
 def test_distinct_count_scope_and_damage_are_Oracle_derived(self):
  for cid,expected in ((5567,4),(16104,3),(7494,2),(16573,5)):
   s=self.case(cid)['steps'];self.assertEqual(expected,[x['value'] for x in s if x['op']=='assert_card' and x.get('ref')=='victim' and x.get('property')=='damage'][-1])
  for cid in (11674,7643,1164):self.assertIn(dict(op='assert_life',player=1-int(m.CONTROLS[cid][-1]),value=18),self.case(cid)['steps'])
 def test_named_graves_both_vs_own_and_current_stack_source_exclusion(self):
  for cid,expected in ((5567,[0,1]),(16104,[1,0,0])):
   c=self.case(cid);n=self.source(cid);self.assertEqual(expected,[x['player'] for x in c['setup'] if x['name']==n and x['zone']=='graveyard']);self.assertEqual(1,len([x for x in c['setup'] if x['name']==n and x['zone']=='hand']))
 def test_Arcane_is_type_not_keyword_and_opponent_or_nonArcane_ignored(self):
  c=self.case(7494);self.assertIn('Arcane',self.o['Reach Through Mists']['type_line']);self.assertNotIn('Arcane',self.o['Lightning Bolt']['type_line']);self.assertEqual(2,len([x for x in c['setup'] if x['name']=='Reach Through Mists' and x['player']==0]));self.assertTrue(any(x['name']=='Reach Through Mists' and x['player']==1 for x in c['setup']))
 def test_artifact_creature_and_exact_zone_owner_scope(self):
  for cid in (11674,16573):
   c=self.case(cid);self.assertIn('Artifact Creature',self.o['Memnite']['type_line']);self.assertTrue(any(x['name']=='Memnite' for x in c['setup']));self.assertTrue(any(x['name']=='Sol Ring' and x['player']!=int(m.CONTROLS[cid][-1]) for x in c['setup']))
  c=self.case(16573);self.assertEqual('Fortress Crab',next(x['name'] for x in c['setup'] if x['ref']=='victim'));self.assertIn(dict(op='assert_card',ref='victim',property='toughness',value=6),c['steps'])
 def test_hand_count_targets_other_player_without_counting_source(self):
  c=self.case(7643);self.assertEqual([0,0],[x['player'] for x in c['setup'] if x['name']=='Forest' and x['zone']=='hand']);self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='hand',index=self.rows['Forest']['csvid'],value=2),c['steps']);self.assertIn(dict(op='assert_life',player=1,value=20),c['steps'])
 def test_no_fake_type_history_counter_callback_or_life_effect(self):
  for cid in m.KINDS:
   c=self.case(cid);self.assertFalse(any(x['op'] in ('dispatch_event','create_legacy','set_counter','set_card_state','set_life','reset_death_history') for x in c['steps']));self.assertTrue(all(not(x['op']=='assert_card' and x.get('property','').startswith('subtype_')) for x in c['steps']))
 def test_qualifying_zero_and_opponent_only_scopes_keep_printed_base(self):
  for cid,amount in ((5567,2),(16104,2),(7494,0),(16573,3)):
   s=self.matrix(cid,'zero_0')['steps'];self.assertEqual(amount,[x['value'] for x in s if x['op']=='assert_card' and x.get('ref')=='victim' and x.get('property')=='damage'][-1])
  for cid in (11674,7643,1164):self.assertIn(dict(op='assert_life',player=1,value=20),self.matrix(cid,'zero_0')['steps'])
  for cid,amount in ((5567,3),(16104,2),(7494,0)):
   self.assertIn(dict(op='assert_card',ref='victim',property='damage',value=amount),self.matrix(cid,'opponent_only_0')['steps'])
 def test_count_down_real_Crypt_or_paid_spell_changes_independent_input(self):
  for cid,amount in ((5567,3),(16104,2),(7494,0),(16573,4)):
   s=self.matrix(cid,'count_down_0')['steps'];self.assertIn(dict(op='assert_card',ref='victim',property='damage',value=amount),s);self.assertTrue(any(x['op'] in ('activate_response','cast_response') for x in s));self.assertIn(dict(op='resolve_response'),s)
  self.assertIn(dict(op='assert_life',player=1,value=20),self.matrix(11674,'count_down_0')['steps'])
  s=self.matrix(7643,'count_down_0')['steps'];self.assertIn(dict(op='assert_life',player=0,value=17),s);self.assertIn(dict(op='assert_life',player=1,value=18),s)
 def test_count_up_is_actual_draw_or_destroy_response(self):
  s=self.matrix(7494,'count_up_0')['steps'];self.assertIn(dict(op='assert_card',ref='victim',property='damage',value=3),s);self.assertIn(dict(op='assert_zone',player=0,zone='library',value=2),s)
  s=self.matrix(11674,'count_up_0')['steps'];self.assertIn(dict(op='assert_life',player=1,value=17),s);self.assertIn(dict(op='choose_target',player=0,ref='additional_artifact'),s)
  s=self.matrix(7643,'count_up_0')['steps'];self.assertIn(dict(op='choose_player',player=0,value=1),s);self.assertIn(dict(op='assert_life',player=1,value=15),s);self.assertIn(dict(op='assert_zone',player=1,zone='hand',value=5),s)
  for cid in (7494,11674,7643):self.assertIn(dict(op='cast_response',ref='response',value=1),self.matrix(cid,'count_up_0')['steps'])
 def test_prevention_never_adds_life_or_fabricates_damage_window(self):
  for cid in m.KINDS:
   s=self.matrix(cid,'prevention_0')['steps'];self.assertIn(dict(op='cast_response',ref='response',value=1),s)
   for p in (0,1):self.assertIn(dict(op='assert_life',player=p,value=20),s)
   if cid not in (11674,7643,1164):self.assertEqual(0,[x['value'] for x in s if x['op']=='assert_card' and x.get('ref')=='victim' and x.get('property')=='damage'][-1])
 def test_actual_departure_and_hexproof_fizzle_without_stale_refs(self):
  for cid in (5567,16104,7494,16573):
   for v in ('target_removed_0','target_hexproof_0'):
    s=self.matrix(cid,v)['steps'];self.assertIn(dict(op='cast_response',ref='response',value=1),s)
    if v=='target_removed_0':
     cut=s.index(dict(op='resolve_response'));self.assertFalse(any(x['op']=='assert_card' and x.get('ref')=='victim' for x in s[cut+1:]))
    else:self.assertEqual(0,[x['value'] for x in s if x['op']=='assert_card' and x.get('ref')=='victim' and x.get('property')=='damage'][-1])
 def test_walker_target_is_paid_new_entry_on_real_returned_main(self):
  for cid in (5567,7494,11674):
   s=self.matrix(cid,'walker_0')['steps'];self.assertIn(dict(op='cast',ref='victim',value=1),s);self.assertIn(dict(op='advance_scheduled_turn',value=0),s);self.assertIn(dict(op='assert_counter',ref='victim',counter_kind='loyalty',value=1),s)
 def test_real_second_named_source_changes_grave_count_and_physical_victim(self):
  for cid in (5567,16104):
   s=self.matrix(cid,'repeat_0')['steps'];self.assertIn(dict(op='bind_hand_copy',ref='source_copy',player=0,index=0,value=cid),s);self.assertIn(dict(op='choose_target',player=0,ref='second_victim'),s);self.assertIn(dict(op='cast',ref='source_copy',value=1),s)
  self.assertIn(dict(op='assert_zone_multiplicity',player=1,zone='graveyard',index=self.rows['Armored Cancrix']['csvid'],value=1),self.matrix(5567,'repeat_0')['steps'])
  self.assertIn(dict(op='assert_card',ref='second_victim',property='damage',value=4),self.matrix(16104,'repeat_0')['steps'])
 def test_borrowed_artifact_counts_controller_and_own_player_count_excludes_stack(self):
  c=self.matrix(16573,'borrowed_artifact_0');self.assertIn(dict(name='Memnite',ref='artifact_creature',player=0,zone='battlefield',state=['opponent_owned']),c['setup']);self.assertIn(dict(op='assert_card',ref='victim',property='damage',value=5),c['steps'])
  s=self.matrix(7643,'own_target_0')['steps'];self.assertIn(dict(op='choose_player',player=0,value=0),s);self.assertIn(dict(op='assert_life',player=0,value=18),s)
 def test_every_matrix_variant_has_real_action_fresh_replay_and_no_shortcut(self):
  for cid in m.KINDS:
   p=m.classify(self.o[self.source(cid)])
   for v in m.matrix_variants(p):
    c=self.matrix(cid,v);s=c['steps'];self.assertFalse(any(x['op'] in ('dispatch_event','create_legacy','set_counter','set_life','reset_death_history') for x in s));self.assertTrue(any(x['op']=='cast' and x.get('ref')=='source' for x in s))
   s=self.matrix(cid,'replay_0')['steps'];self.assertEqual(s[-1],dict(op='assert_recorded_state'));self.assertIn(dict(op='restore'),s)
 def test_followers_keep_both_graves_and_exact_3R_hand_target_fee(self):
  c=self.case(3183);self.assertIn(dict(op='assert_card',ref='victim',property='damage',value=4),c['steps']);self.assertEqual([0,1],[x['player'] for x in c['setup'] if x['name']=='Kindle' and x['zone']=='graveyard'])
  c=self.case(1164);self.assertIn(dict(op='choose_player',player=0,value=1),c['steps']);self.assertIn(dict(op='assert_life',player=1,value=18),c['steps']);p=m.classify(self.o['Sudden Impact']);self.assertEqual([3,0,0,0,1,0],p['mana']);self.assertEqual('player',p['target_scope'])
 def test_follower_response_compositions_preserve_live_grave_and_hand_changes(self):
  self.assertIn(dict(op='assert_card',ref='victim',property='damage',value=3),self.matrix(3183,'count_down_0')['steps']);self.assertIn(dict(op='assert_life',player=1,value=15),self.matrix(1164,'count_up_0')['steps'])
if __name__=='__main__':unittest.main()
