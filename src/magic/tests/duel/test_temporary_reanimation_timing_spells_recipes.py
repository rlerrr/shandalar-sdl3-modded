"""Self-contained ordinary-discovery guards for six actual temporary returns."""
from pathlib import Path
import sys,json,copy,unittest
sys.dont_write_bytecode=True
R=next(p for p in Path(__file__).resolve().parents if(p/'src/magic/tests/duel/generate_cases.py').is_file());D=R/'src/magic/tests/duel'
if str(D) not in sys.path:sys.path.append(str(D))
import temporary_reanimation_timing_spells_recipes as m
class TemporaryReturnControls(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'};cls.o=json.loads((m.PROFILE.parent/'oracle.json').read_bytes())['cards']
 def case(self,cid):
  n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==cid);p=m.classify(self.o[n],cid);d=dict(family=m.FAMILY,version=2,params=p,oracle_text=self.o[n]['oracle_text']);return m.expand(n,cid,d,p,[m.CONTROLS[cid]],self.rows,self.o)[0]
 def variant(self,cid,v):
  n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==cid);p=m.classify(self.o[n],cid);d=dict(family=m.FAMILY,version=2,params=p,oracle_text=self.o[n]['oracle_text']);return m.expand(n,cid,d,p,[v],self.rows,self.o)[0]
 def test_complete_normal_registry_and_Oracle_fail_closed(self):
  m.validate_witnesses(self.o,self.rows)
  for n in m.profiles()['sources']:
   x=copy.deepcopy(self.o[n]);x['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(x)
 def test_actual_fixed_and_phyrexian_paid_casts(self):
  for cid in m.KINDS:
   s=self.case(cid)['steps'];self.assertIn(dict(op='cast',ref='source',value=1),s);self.assertIn(dict(op='require_card',ref='source',property='in_hand',value=0),s)
   for i,n in enumerate(m.DUE[cid]):self.assertIn(dict(op='set_mana',player=0,color=i,value=n),s)
  s=self.case(11661)['steps'];self.assertIn(dict(op='choose_number',player=0,value=0),s);self.assertEqual([dict(op='choose_x',player=0,value=0)],[x for x in s if x['op']=='choose_x']);self.assertLess(s.index(dict(op='choose_x',player=0,value=0)),s.index(dict(op='choose_zone_card',player=0,value=self.rows['Fyndhorn Elves']['csvid'])))
 def test_top_creature_is_not_targeted_and_skips_Kindred(self):
  c=self.case(2605);self.assertEqual(['buried','first','noncreature','kindred'],[x['ref'] for x in c['setup'] if x['zone']=='graveyard']);self.assertFalse(any(x['op']=='choose_zone_card' for x in c['steps']));self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='graveyard',index=self.rows['Grizzly Bears']['csvid'],value=1),c['steps'])
 def test_actual_fresh_haste_tap_actions_and_real_delayed_exile(self):
  for cid in (2605,11455,11661,4960):
   c=self.case(cid);s=c['steps'];self.assertIn(dict(op='activate',ref='first',value=1),s);self.assertFalse(any(x['op']=='attack' and x.get('ref')=='first' for x in s));self.assertIn(dict(op='advance_scheduled_turn',value=1),s)
 def test_genuine_combat_before_restricted_casts_no_late_attackers(self):
  for cid,player in ((14497,1),(4960,0)):
   s=self.case(cid)['steps'];i=s.index(dict(op='cast',ref='source',value=1));self.assertIn(dict(op='turn',player=player,value=0),s[:i]);self.assertLess(s.index(dict(op='finish_attackers')),i);self.assertGreater(s.index(dict(op='begin_blockers')),i);self.assertIn(dict(op='combat_damage'),s)
  s=self.case(14497)['steps'];self.assertIn(dict(op='block',ref='first',other='attacker',value=1),s);self.assertIn(dict(op='assert_card',ref='first',property='sick',value=1),s)
 def test_distinct_cauldron_bounce_and_sacrifice_destinations(self):
  s=self.case(4960)['steps'];self.assertIn(dict(op='activate',ref='second',value=1),s);self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='hand',index=self.rows['Fyndhorn Elves']['csvid'],value=1),s);self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='graveyard',index=self.rows['Elvish Mystic']['csvid'],value=1),s)
 def test_encore_foreign_owner_replacement_and_delayed_exile_separate(self):
  c=self.case(11455);s=c['steps'];self.assertEqual(1,next(x['player'] for x in c['setup'] if x['ref']=='first'));self.assertIn(dict(op='cast',ref='removal',value=1),s);self.assertIn(dict(op='cast',ref='source_copy',value=1),s)
  for n in ('Fyndhorn Elves','Elvish Mystic'):self.assertIn(dict(op='assert_zone_multiplicity',player=1,zone='exile',index=self.rows[n]['csvid'],value=1),s)
 def test_rescue_actual_cost_then_foe_and_owner_upkeep(self):
  s=self.case(13534)['steps'];i=s.index(dict(op='announce_spell',ref='source'));self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='graveyard',index=self.rows['Runeclaw Bear']['csvid'],value=1),s[:i]);self.assertEqual([1,0],[x['player'] for x in s if x['op']=='upkeep_step']);self.assertIn(dict(op='can_activate',ref='first',value=0),s);self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='exile',index=13534,value=1),s)
 def test_no_grave_slot_properties_or_history_forgery(self):
  for cid in m.KINDS:
   c=self.case(cid);graves={x['ref'] for x in c['setup'] if x['zone']=='graveyard'};bound=set()
   for s in c['steps']:
    self.assertNotIn(s['op'],{'set_counter','set_card_state','dispatch_event','create_legacy','reset_death_history'})
    if s['op']=='bind_permanent':bound.add(s['ref'])
    if s['op'] in ('assert_card','require_card','activate') and s.get('ref') in graves:self.assertIn(s['ref'],bound)
 def test_printed_human_life_and_different_target_MV_payments(self):
  for v,n,fee in (('life_0','Fyndhorn Elves',1),('zero_0','Memnite',0),('x_two_0','Grizzly Bears',2)):
   c=self.variant(11661,v);s=c['steps'];self.assertIn(dict(op='choose_x',player=0,value=0),s);self.assertIn(dict(op='choose_zone_card',player=0,value=self.rows[n]['csvid']),s);self.assertIn(dict(op='set_mana',player=0,color=0,value=fee),s);self.assertIn(dict(op='choose_number',player=0,value=int(v=='life_0')),s)
  s=self.variant(11661,'life_0')['steps'];self.assertIn(dict(op='assert_life',player=0,value=18),s)
 def test_actual_human_grave_cancel_does_not_queue_followup_payment(self):
  s=self.variant(11661,'cancel_0')['steps'];self.assertIn(dict(op='cast',ref='source',value=0),s);self.assertIn(dict(op='choose_optional_zone',player=0,value=self.rows['Fyndhorn Elves']['csvid']),s);self.assertFalse(any(x['op']=='choose_number' for x in s));self.assertIn(dict(op='require_card',ref='source',property='in_hand',value=1),s)
 def test_countered_retains_cost_no_return_and_real_counterspell(self):
  for cid in m.KINDS:
   s=self.variant(cid,'countered_0')['steps'];self.assertIn(dict(op='cast_response',ref='response',value=1),s);self.assertFalse(any(x['op']=='bind_permanent' and x.get('ref')=='first' for x in s));self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='graveyard',index=cid,value=1),s)
 def test_grave_removed_has_real_crypt_and_no_return_suffix(self):
  for cid in m.KINDS:
   s=self.variant(cid,'grave_removed_0')['steps'];self.assertIn(dict(op='activate_response',ref='crypt',value=1),s);self.assertFalse(any(x['op']=='bind_permanent' and x.get('ref')=='first' for x in s))
 def test_bounce_recast_is_new_object_no_old_haste_or_exile(self):
  for cid in (2605,11661):
   s=self.variant(cid,'recast_fresh_0')['steps'];self.assertIn(dict(op='bind_hand',ref='first',player=0,value=self.rows['Fyndhorn Elves']['csvid']),s);self.assertIn(dict(op='cast',ref='first',value=1),s);self.assertIn(dict(op='can_activate',ref='first',value=0),s);self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='battlefield',index=self.rows['Fyndhorn Elves']['csvid'],value=1),s)
 def test_shallow_actual_new_top_from_real_response_death(self):
  s=self.variant(2605,'top_changed_0')['steps'];self.assertIn(dict(op='cast_response',ref='response',value=1),s);self.assertIn(dict(op='choose_target',player=0,ref='top'),s);self.assertIn(dict(op='bind_permanent',ref='top',player=0,value=self.rows['Runeclaw Bear']['csvid']),s);self.assertFalse(any(x['op']=='bind_permanent' and x.get('ref')=='first' for x in s))
 def test_own_upkeep_actual_borrowed_cost_and_counter_reset(self):
  c=self.variant(13534,'borrowed_cost_0');self.assertIn('opponent_owned',next(x['state'] for x in c['setup'] if x['ref']=='fodder'));self.assertIn(dict(op='assert_zone_multiplicity',player=1,zone='graveyard',index=self.rows['Runeclaw Bear']['csvid'],value=1),c['steps'])
  s=self.variant(13534,'reset_cost_0')['steps'];self.assertIn(dict(op='cast',ref='armament',value=1),s);self.assertIn(dict(op='cast',ref='shock',value=1),s);self.assertEqual([1,0],[x['value'] for x in s if x['op']=='assert_card' and x.get('ref')=='fodder' and x.get('property')=='plus1_counters'])
 def test_actual_token_cost_not_seeded_and_no_future_token_return(self):
  c=self.variant(13534,'token_cost_0');s=c['steps'];self.assertFalse(any('token' in x.get('state',[]) for x in c['setup']));self.assertIn(dict(op='cast',ref='token_spell',value=1),s);self.assertIn(dict(op='choose_target',player=0,ref='soldier_0'),s);self.assertFalse(any(x['op']=='bind_permanent' and x.get('ref')=='soldier_0' for x in s));self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='graveyard',index=self.rows['Soldier']['csvid'],value=0),s)
 def test_human_hand_decline_and_independent_AI_no_hand_scope(self):
  s=self.variant(4960,'decline_hand_0')['steps'];self.assertIn(dict(op='choose_optional_zone',player=0,value=self.rows['Elvish Mystic']['csvid']),s)
  c=self.variant(4960,'no_hand_1');self.assertFalse(any(x['ref']=='second' for x in c['setup']));self.assertNotIn('effect_1',m.variants(m.classify(self.o['Cauldron Dance'])))
 def test_every_matrix_fresh_grave_binding_and_no_fake_history(self):
  for cid in m.KINDS:
   self.assertEqual('assert_recorded_state',self.variant(cid,'replay_0')['steps'][-1]['op']);n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==cid)
   for v in m.variants(m.classify(self.o[n],cid)):
    c=self.variant(cid,v);graves={x['ref'] for x in c['setup'] if x['zone']=='graveyard'};bound=set()
    for s in c['steps']:
     self.assertNotIn(s['op'],{'set_counter','set_card_state','create_legacy','dispatch_event','reset_death_history'})
     if s['op']=='bind_permanent':bound.add(s['ref'])
     if s['op'] in ('assert_card','activate','attack','block') and s.get('ref') in graves:self.assertIn(s['ref'],bound)
if __name__=='__main__':unittest.main()
