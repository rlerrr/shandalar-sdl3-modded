"""Self-contained ordinary discovery; exactly this family's source homes."""
from pathlib import Path
import copy,json,sys,unittest
sys.dont_write_bytecode=True
ROOT=next(p for p in Path(__file__).resolve().parents if(p/'src/magic/tests/duel').is_dir());LIVE=ROOT/'src/magic/tests/duel'
if str(LIVE) not in sys.path:sys.path.append(str(LIVE))
import single_target_fixed_damage_riders_recipes as m
class BurnRiderControls(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.o=json.loads((m.PROFILE.parent/'oracle.json').read_bytes())['cards'];cls.rows={r['name']:r for r in registry() if r['kind']!='internal'}
 def case(self,cid):
  n=next(n for n,pin in m.profiles()['sources'].items() if pin['registry']['csvid']==cid);p=m.classify(self.o[n],cid);d=dict(family=m.FAMILY,version=2,params=p,oracle_text=self.o[n]['oracle_text']);return m.expand(n,cid,d,p,['effect_0'],self.rows,self.o)[0]
 def test_full_Oracle_source_and_witness_pins(self):m.validate_witnesses(self.o,self.rows);self.assertEqual(15,len(m.KINDS));self.assertIn(6936,m.KINDS)
 def test_any_changed_clause_rejected(self):
  for pin in m.profiles()['sources'].values():
   for text in ('',pin['oracle']['oracle_text']+' Draw a card.'):
    o=copy.deepcopy(pin['oracle']);o['oracle_text']=text
    with self.assertRaises(ValueError):m.classify(o)
 def test_own_source_homes_not_sparse_tree_total(self):
  seen=set();root=m.PROFILE.parent/'cases/cards'
  for cid in m.KINDS:
   found=list((root/f'{cid//100:03d}').glob(f'{cid:05d}-*.json'));self.assertEqual(1,len(found));h=json.loads(found[0].read_bytes());self.assertEqual(cid,h['csvid']);self.assertNotIn(cid,seen);seen.add(cid);d=h['recipes'][0];self.assertEqual(m.FAMILY,m.spec(d,self.o[h['card']])['family']);self.assertEqual(m.variants(m.classify(self.o[h['card']],cid)),d['variants']);d['params']=dict(d['params'],amount=99)
   with self.assertRaises(ValueError):m.spec(d,self.o[h['card']])
  self.assertEqual(set(m.KINDS),seen)
 def test_real_cast_source_identity_and_exact_fee_receipts(self):
  for cid in m.KINDS:
   c=self.case(cid);s=c['steps'];self.assertIn(dict(op='cast',ref='source',value=1),s);self.assertIn(dict(op='require_card',ref='source',property='in_hand',value=0),s);self.assertIn(dict(op='assert_stack',value=1),s);self.assertEqual(0,[x['value'] for x in s if x['op']=='assert_stack'][-1]);self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='library' if cid==7014 else 'graveyard',index=cid,value=1),s)
 def test_actual_combat_not_seeded_attack_state(self):
  c=self.case(12884);s=c['steps'];self.assertEqual([1],[x['value'] for x in s if x['op']=='advance_scheduled_turn']);self.assertIn(dict(op='attack',ref='victim',value=1),s);self.assertLess(s.index(dict(op='begin_blockers')),s.index(dict(op='cast',ref='source',value=1)));self.assertLess(s.index(dict(op='combat_damage')),s.index(dict(op='end_combat')));self.assertIn(dict(op='assert_card',ref='victim',property='damage',value=4),s);self.assertFalse(any('attacking' in x.get('state',[]) for x in c['setup']))
 def test_twobrid_printed_MV6_is_separate_from_paid_RRR(self):
  c=self.case(1416);p=m.classify(self.o[c['card']],1416);s=c['steps'];self.assertEqual(6,p['printed_mana_value']);self.assertEqual([0,0,0,0,3,0],p['normal_mana']);self.assertEqual(4,len(p['payment_options']));self.assertEqual('Disdainful Stroke',next(x['name'] for x in c['setup'] if x['ref']=='mv_response'));self.assertIn(dict(op='cast',ref='source_mv',value=1),s);self.assertIn(dict(op='cast_response',ref='mv_response',value=1),s);self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='graveyard',index=1416,value=2),s)
 def test_Phyrexian_life_is_real_payment_not_missing_red(self):
  c=self.case(11613);p=m.classify(self.o[c['card']],11613);self.assertEqual([0]*6,p['normal_mana']);self.assertEqual(2,p['control_life_payment']);self.assertIn(dict(op='choose_number',player=0,value=1),c['steps']);self.assertIn(dict(op='assert_life',player=0,value=18),c['steps']);self.assertEqual(2,len(p['payment_options']))
 def test_wither_and_counter_spell_have_different_damage(self):
  s=self.case(9848)['steps'];self.assertIn(dict(op='assert_card',ref='victim',property='minus1_counters',value=3),s);self.assertIn(dict(op='assert_card',ref='victim',property='damage',value=0),s);self.assertIn(dict(op='assert_card',ref='victim',property='power',value=-1),s);self.assertIn(dict(op='require_card',ref='victim',property='in_play',value=1),s)
  s=self.case(9636)['steps'];self.assertIn(dict(op='assert_card',ref='victim',property='minus1_counters',value=1),s);self.assertIn(dict(op='assert_card',ref='victim',property='damage',value=1),s);self.assertIn(dict(op='assert_card',ref='victim',property='toughness',value=4),s)
 def test_delayed_death_is_real_later_paid_destruction(self):
  c=self.case(13799);s=c['steps'];self.assertEqual('Murder',next(x['name'] for x in c['setup'] if x['ref']=='death_spell'));self.assertLess(s.index(dict(op='assert_card',ref='victim',property='damage',value=2)),s.index(dict(op='cast',ref='death_spell',value=1)));self.assertIn(dict(op='assert_life',player=1,value=17),s);self.assertIn(dict(op='assert_zone_multiplicity',player=1,zone='graveyard',index=self.rows['Armored Cancrix']['csvid'],value=1),s)
 def test_grave_exile_covers_whole_controller_grave(self):
  s=self.case(14238)['steps'];self.assertIn(dict(op='assert_zone',player=1,zone='graveyard',value=0),s);self.assertIn(dict(op='assert_zone',player=1,zone='exile',value=3),s)
  for n in ('Forest','Grizzly Bears','Scaled Wurm'):self.assertIn(dict(op='assert_zone_multiplicity',player=1,zone='exile',index=self.rows[n]['csvid'],value=1),s)
 def test_source_shuffle_requires_membership_not_random_order(self):
  s=self.case(7014)['steps'];self.assertIn(dict(op='assert_shuffle_count',player=0,value=1),s);self.assertIn(dict(op='assert_zone',player=0,zone='library',value=4),s);self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='graveyard',index=7014,value=0),s);tail=s[s.index(dict(op='announce_spell',ref='source')):];self.assertFalse(any(x['op']=='assert_zone_card' and x['player']==0 for x in tail))
 def test_no_forced_callbacks_or_inferred_knowns(self):
  forbidden={'set_life','dispatch_event','create_legacy','set_counter','reset_death_history','require_can_cast','choose_trigger','choose_done_target'}
  for cid in m.KINDS:self.assertFalse(forbidden&{x['op'] for x in self.case(cid)['steps']})
  self.assertGreaterEqual(len(m.GAPS),8)

class AdditionalBurnControls(unittest.TestCase):
 setUpClass=classmethod(BurnRiderControls.setUpClass.__func__)
 case=BurnRiderControls.case
 def test_Pulse_returns_after_real_damage_and_second_cast_does_not(self):
  s=self.case(6936)['steps'];self.assertEqual(2,sum(x['op']=='cast' and x['ref']=='source' for x in s));self.assertIn(dict(op='assert_life',player=0,value=13),s);self.assertIn(dict(op='assert_life',player=1,value=16),s);self.assertIn(dict(op='assert_life',player=1,value=12),s);self.assertIn(dict(op='bind_hand_copy',ref='source',player=0,index=0,value=6936),s)
 def test_Fire_real_attacker_auto_target_and_separate_self_damage(self):
  s=self.case(319)['steps'];self.assertIn(dict(op='attack',ref='victim',value=1),s);self.assertFalse(any(x['op']=='choose_player' for x in s));self.assertIn(dict(op='assert_life',player=0,value=16),s);self.assertIn(dict(op='assert_life',player=1,value=16),s);self.assertIn(dict(op='assert_life',player=0,value=9),s)
 def test_mastery_physical_own_Instants_and_Dragon_absence_damage(self):
  c=self.case(15129);graves=[x for x in c['setup'] if x['zone']=='graveyard'];self.assertEqual(2,len(graves));self.assertTrue(all(x['player']==0 and 'Instant' in self.o[x['name']]['type_line'] for x in graves));self.assertIn(dict(op='assert_card',ref='victim',property='damage',value=3),c['steps']);self.assertIn(dict(op='assert_life',player=0,value=18),self.case(15003)['steps'])
 def test_Vertigo_real_flying_loss_and_expiry(self):
  c=self.case(2145);s=c['steps'];self.assertEqual('Shivan Dragon',next(x['name'] for x in c['setup'] if x['ref']=='victim'));self.assertEqual([1,0],[x['value'] for x in s if x['op']=='block']);self.assertEqual(2,sum(x['op']=='combat_damage' for x in s));self.assertIn(dict(op='cleanup'),s);self.assertIn(dict(op='assert_life',player=0,value=15),s)
 def test_Arcane_and_Kindred_source_types_are_not_erased(self):
  self.assertEqual('Sorcery — Arcane',m.classify(self.o['Lava Spike'],1290)['printed_type']);self.assertEqual('Kindred Instant — Goblin',m.classify(self.o['Tarfire'],9282)['printed_type']);s=self.case(1290)['steps'];self.assertIn(dict(op='choose_player',player=0,value=1),s);self.assertIn(dict(op='assert_life',player=1,value=17),s)
 def test_actual_Goyf_entry_independently_observes_two_grave_types(self):
  s=self.case(9282)['steps'];self.assertIn(dict(op='cast',ref='type_observer',value=1),s);self.assertIn(dict(op='assert_card',ref='type_observer',property='power',value=0),s);self.assertIn(dict(op='assert_card',ref='type_observer',property='toughness',value=1),s);self.assertIn(dict(op='assert_card',ref='type_observer',property='power',value=2),s);self.assertIn(dict(op='assert_card',ref='type_observer',property='toughness',value=3),s);self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='graveyard',index=9282,value=1),s)

class FullBurnMatrix(unittest.TestCase):
 setUpClass=classmethod(BurnRiderControls.setUpClass.__func__)
 def case(self,cid,v):
  n=next(n for n,pin in m.profiles()['sources'].items() if pin['registry']['csvid']==cid);p=m.classify(self.o[n],cid);d=dict(family=m.FAMILY,version=2,params=p,oracle_text=self.o[n]['oracle_text']);return m.expand(n,cid,d,p,[v],self.rows,self.o)[0]
 def test_printed_payment_options_are_real_exact_budgets(self):
  for v,cost in [('generic_six_0',[6,0,0,0,0,0]),('mixed_one_0',[2,0,0,0,2,0]),('mixed_two_0',[4,0,0,0,1,0])]:
   s=self.case(1416,v)['steps'];i=next(i for i,x in enumerate(s) if x['op']=='cast' and x['ref']=='source');last=[x for x in s[:i] if x['op']=='set_mana'][-6:];self.assertEqual(cost,[x['value'] for x in last])
  self.assertIn(dict(op='choose_number',player=0,value=0),self.case(11613,'red_fee_0')['steps'])
 def test_source_specific_negative_admission_only_no_illegal_picker(self):
  for cid,v in [(12884,'no_combat_guard_0'),(2145,'no_flying_guard_0'),(319,'no_attack_guard_0'),(319,'last_turn_guard_0')]:
   s=self.case(cid,v)['steps'];self.assertIn(dict(op='require_can_cast',ref='source',value=0),s);self.assertFalse(any(x['op']=='cast' and x['ref']=='source' for x in s));self.assertFalse(any(x['op'].startswith('choose_') for x in s))
 def test_counter_damage_and_real_plus_counter_cancellation(self):
  s=self.case(9848,'plus_cancel_0')['steps'];self.assertIn(dict(op='cast',ref='counter_prelude',value=1),s);self.assertIn(dict(op='assert_card',ref='victim',property='minus1_counters',value=2),s);self.assertIn(dict(op='assert_card',ref='victim',property='plus1_counters',value=0),s)
  s=self.case(9636,'prevention_0')['steps'];self.assertIn(dict(op='assert_card',ref='victim',property='damage',value=0),s);self.assertIn(dict(op='assert_card',ref='victim',property='minus1_counters',value=1),s)
 def test_Masteries_use_actual_response_and_duplicate_cards_count(self):
  s=self.case(15129,'threshold_response_0')['steps'];self.assertIn(dict(op='cast_response',ref='response',value=1),s);self.assertIn(dict(op='assert_card',ref='victim',property='damage',value=3),s);self.assertIn(dict(op='assert_card',ref='untargeted',property='power',value=6),s)
  self.assertIn(dict(op='assert_card',ref='victim',property='damage',value=2),self.case(15129,'zero_grave_0')['steps']);c=self.case(15129,'duplicate_instants_0');self.assertEqual(['Giant Growth']*2,[x['name'] for x in c['setup'] if x['zone']=='graveyard'])
 def test_typed_Kindred_and_foreign_lethal_grave_receipts(self):
  c=self.case(9282,'foreign_lethal_0');s=c['steps'];self.assertEqual('Grizzly Bears',next(x['name'] for x in c['setup'] if x['ref']=='victim'));self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='graveyard',index=self.rows['Grizzly Bears']['csvid'],value=1),s);self.assertIn(dict(op='assert_card',ref='type_observer',property='power',value=3),s)
 def test_Pulse_strict_equality_and_Sark_lethal_marked_Dragon(self):
  s=self.case(6936,'equal_0')['steps'];self.assertEqual(2,sum(x['op']=='combat_damage' for x in s));self.assertEqual([16,16],[[x['value'] for x in s if x['op']=='assert_life' and x['player']==p][-1] for p in (0,1)]);self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='graveyard',index=6936,value=1),s)
  s=self.case(15003,'last_Dragon_target_0')['steps'];self.assertEqual(20,[x['value'] for x in s if x['op']=='assert_life' and x['player']==0][-1]);self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='graveyard',index=self.rows['Shivan Dragon']['csvid'],value=1),s)
 def test_qualified_Burn_crash_not_multiplied_and_expiry_is_real(self):
  for v in m.variants(m.classify(self.o['Burn Away'],14238)):
   if v=='effect_0':continue
   c=self.case(14238,v)
   if v.startswith(('survive','replay','expiry')):self.assertEqual('Enormous Baloth',next(x['name'] for x in c['setup'] if x['ref']=='victim'))
   self.assertFalse(any(x['op']=='cast' and x.get('ref')=='death_spell' for x in c['steps']) and not v.startswith('expiry'))
  s=self.case(14238,'expiry_0')['steps'];self.assertLess(s.index(dict(op='cleanup')),s.index(dict(op='cast',ref='death_spell',value=1)));self.assertIn(dict(op='advance_scheduled_turn',value=1),s)
 def test_all_declared_variants_deterministic_legal_inputs_and_replay(self):
  bad={'set_life','set_counter','dispatch_event','create_legacy','reset_death_history','choose_done_target','choose_cancel_target'}
  for cid in m.KINDS:
   n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==cid)
   vs=m.variants(m.classify(self.o[n],cid));self.assertEqual(len(vs),len(set(vs)))
   for v in vs:
    s=self.case(cid,v)['steps'];self.assertFalse(bad&{x['op'] for x in s})
    if v=='unfunded_0':self.assertFalse(any(x['op'].startswith('choose_') for x in s))
    if v=='replay_0':self.assertTrue({'capture','restore','ai_roundtrip','assert_recorded_state'}<={x['op'] for x in s})


if __name__=='__main__':unittest.main()
