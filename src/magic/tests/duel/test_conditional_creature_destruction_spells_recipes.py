"""Ordinary source-local guards; no packet/sibling dependency."""
from pathlib import Path
import sys,json,unittest,copy
sys.dont_write_bytecode=True
ROOT=next(p for p in Path(__file__).resolve().parents if (p/'src/magic/tests/duel').is_dir());LIVE=ROOT/'src/magic/tests/duel'
if str(LIVE) not in sys.path:sys.path.append(str(LIVE))
import conditional_creature_destruction_spells_recipes as m
class ConditionalDestructionControls(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.o=json.loads((m.PROFILE.parent/'oracle.json').read_bytes())['cards'];cls.rows={r['name']:r for r in registry() if r['kind']!='internal'}
 def case(self,cid):
  n=next(n for n,pin in m.profiles()['sources'].items() if pin['registry']['csvid']==cid);p=m.classify(self.o[n],cid);d=dict(family=m.FAMILY,version=2,params=p,oracle_text=self.o[n]['oracle_text']);return m.expand(n,cid,d,p,['effect_0'],self.rows,self.o)[0]
 def test_whole_records_and_witnesses_are_pinned(self):m.validate_witnesses(self.o,self.rows);self.assertEqual(5,len(m.KINDS))
 def test_added_Oracle_clause_is_rejected(self):
  for pin in m.profiles()['sources'].values():
   o=copy.deepcopy(pin['oracle']);o['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(o)
 def test_declarations_are_source_local_and_exact(self):
  homes=[];seen=set();root=m.PROFILE.parent/'cases/cards'
  for cid in sorted(m.KINDS):
   matches=list((root/f'{cid//100:03d}').glob(f'{cid:05d}-*.json'));self.assertEqual(1,len(matches),cid);home=matches[0];h=json.loads(home.read_bytes());self.assertEqual(cid,h['csvid']);self.assertNotIn(cid,seen);seen.add(cid);homes.append(home)
   d=h['recipes'][0];self.assertEqual(m.FAMILY,m.spec(d,self.o[h['card']])['family']);self.assertEqual(m.variants(m.classify(self.o[h['card']],h['csvid'])),d['variants']);d['params']=dict(d['params'],normal_mana=[0]*6)
   with self.assertRaises(ValueError):m.spec(d,self.o[h['card']])
  self.assertEqual(set(m.KINDS),seen);self.assertEqual(5,len(homes))
 def test_all_controls_use_actual_paid_targeted_cast_and_final_stack(self):
  for cid in m.KINDS:
   steps=self.case(cid)['steps'];self.assertIn(dict(op='cast',ref='source',value=1),steps);self.assertIn(dict(op='choose_target',player=0,ref='victim'),steps);self.assertIn(dict(op='require_card',ref='source',property='in_hand',value=0),steps);self.assertIn(dict(op='announce_spell',ref='source'),steps);self.assertEqual(dict(op='assert_choices_consumed'),next(s for s in steps if s['op']=='assert_choices_consumed'));self.assertEqual(0,[s['value'] for s in steps if s['op']=='assert_stack'][-1])
 def test_two_real_Vampires_and_independent_gain4(self):
  c=self.case(10539);self.assertEqual({'Vampire Nighthawk','Sengir Vampire'},{x['name'] for x in c['setup'] if x['ref'].startswith('vampire')});self.assertIn(dict(op='assert_life',player=0,value=24),c['steps'])
 def test_actual_Aura_is_paid_and_attached_before_source(self):
  s=self.case(13884)['steps'];self.assertLess(s.index(dict(op='cast',ref='aura',value=1)),s.index(dict(op='cast',ref='source',value=1)));self.assertIn(dict(op='choose_target',player=0,ref='victim'),s)
 def test_grave_condition_counts_two_real_duplicate_lands(self):
  c=self.case(5571);g=[x for x in c['setup'] if x['zone']=='graveyard'];self.assertEqual(['Forest','Forest'],[x['name'] for x in g]);self.assertTrue(all(x['player']==0 for x in g));self.assertIn(dict(op='assert_zone_multiplicity',player=1,zone='graveyard',index=self.rows['Grizzly Bears']['csvid'],value=1),c['steps'])
 def test_Surge_real_turns_attack_and_legal_instant_window(self):
  s=self.case(15045)['steps'];self.assertEqual([1,0],[x['value'] for x in s if x['op']=='advance_scheduled_turn']);self.assertLess(s.index(dict(op='attack',ref='victim',value=1)),s.index(dict(op='cast',ref='source',value=1)));self.assertIn(dict(op='require_card',ref='victim',property='attacking',value=1),s);self.assertIn(dict(op='turn',player=1,value=0),s);self.assertIn(dict(op='assert_life',player=0,value=22),s)
 def test_Rite_real_counter_then_one_printed_Snake(self):
  c=self.case(14351);s=c['steps'];self.assertFalse(any(x['name']=='Snake' for x in c['setup']));self.assertLess(s.index(dict(op='cast',ref='counter_spell',value=1)),s.index(dict(op='cast',ref='source',value=1)));self.assertIn(dict(op='assert_card',ref='victim',property='plus1_counters',value=1),s);self.assertIn(dict(op='bind_permanent_copy',ref='snake',player=0,index=0,value=18821),s);self.assertIn(dict(op='assert_card',ref='snake',property='color',value=8),s);self.assertIn(dict(op='assert_card',ref='snake',property='power',value=1),s)
 def test_no_forged_flags_callbacks_or_unsupported_Vampire_alias(self):
  banned={'set_counter','set_card_state','dispatch_event','create_legacy','reset_death_history','set_life','choose_trigger'}
  for cid in m.KINDS:
   s=self.case(cid)['steps'];self.assertFalse(banned&{x['op'] for x in s});self.assertFalse(any(x.get('property')=='subtype_Vampire' for x in s))
  self.assertGreaterEqual(len(m.GAPS),7)

class ConditionalMatrixGuards(unittest.TestCase):
 @classmethod
 def setUpClass(cls):ConditionalDestructionControls.setUpClass.__func__(cls)
 def matrix(self,cid,v):
  n=next(n for n,pin in m.profiles()['sources'].items() if pin['registry']['csvid']==cid);p=m.classify(self.o[n],cid);d=dict(family=m.FAMILY,version=2,params=p,oracle_text=self.o[n]['oracle_text']);return m.expand(n,cid,d,p,[v],self.rows,self.o)[0]
 def test_actual_gate_denial_has_no_target_intent(self):
  for v in ('gate_zero_0','gate_one_0','gate_opposing_0'):
   c=self.matrix(10539,v);s=c['steps'];self.assertIn(dict(op='cast',ref='source',value=0),s);self.assertFalse(any(x['op']=='choose_target' for x in s));self.assertIn(dict(op='require_card',ref='source',property='in_hand',value=1),s)
 def test_failed_fee_receipts_preserve_legal_target_board(self):
  for cid in m.KINDS:
   for v in ('unfunded_0','wrong_color_1'):
    s=self.matrix(cid,v)['steps'];cast=s.index(dict(op='cast',ref='source',value=0));start=max(i for i,x in enumerate(s[:cast]) if x['op']=='refresh');self.assertNotIn(dict(op='choose_target',player=int(v[-1]),ref='victim'),s[start:cast]);self.assertNotIn(dict(op='announce_spell',ref='source'),s)
 def test_only_live_gravecard_count_affects_Demise(self):
  dead=dict(op='assert_zone_multiplicity',player=1,zone='graveyard',index=self.rows['Grizzly Bears']['csvid'],value=1)
  for v in ('grave_zero_0','grave_one_0','opposing_graves_0'):self.assertNotIn(dead,self.matrix(5571,v)['steps'])
  s=self.matrix(5571,'grave_up_response_0')['steps'];self.assertIn(dict(op='cast_response',ref='response',value=1),s);self.assertIn(dead,s);self.assertIn(dict(op='assert_mana',player=0,color=1,value=3),s)
 def test_actual_responses_have_settled_parent_and_response(self):
  for cid,v in ((10539,'gate_removed_0'),(13884,'aura_removed_0'),(5571,'toughness_up_response_0'),(14351,'counter_response_0')):
   s=self.matrix(cid,v)['steps'];self.assertIn(dict(op='cast_response',ref='response',value=1),s);self.assertIn(dict(op='resolve_response'),s);self.assertEqual(0,[x['value'] for x in s if x['op']=='assert_stack'][-1])
 def test_real_blocking_scope_and_indestructible_color(self):
  s=self.matrix(15045,'blocking_0')['steps'];self.assertIn(dict(op='block',ref='victim',other='attacker',value=1),s);self.assertIn(dict(op='require_card',ref='victim',property='blocking_count',value=1),s)
  s=self.matrix(15045,'indestructible_0')['steps'];self.assertIn(dict(op='cast',ref='red_spell',value=1),s);self.assertIn(dict(op='assert_card',ref='victim',property='color',value=16),s);self.assertIn(dict(op='assert_life',player=0,value=22),s)
 def test_two_counters_create_only_one_real_Snake(self):
  s=self.matrix(14351,'two_counters_0')['steps'];self.assertIn(dict(op='cast',ref='counter_spell2',value=1),s);self.assertIn(dict(op='assert_card',ref='victim',property='plus1_counters',value=2),s);self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='battlefield',index=18821,value=1),s)
  s=self.matrix(14351,'no_counter_0')['steps'];self.assertFalse(any(x['op']=='bind_permanent_copy' and x.get('value')==18821 for x in s))
 def test_replay_restores_the_real_pending_spell(self):
  for cid in m.KINDS:
   s=self.matrix(cid,'replay_0')['steps'];self.assertIn(dict(op='capture'),s);self.assertIn(dict(op='restore'),s);self.assertIn(dict(op='ai_roundtrip'),s);self.assertEqual(dict(op='assert_recorded_state'),s[-1])
 def test_Fresh_and_mature_token_use_actual_turns(self):
  self.assertIn(dict(op='attack',ref='snake',value=0),self.matrix(14351,'fresh_token_0')['steps']);s=self.matrix(14351,'token_combat_0')['steps'];self.assertIn(dict(op='advance_scheduled_turn',value=0),s);self.assertIn(dict(op='combat_damage'),s);self.assertIn(dict(op='assert_life',player=1,value=19),s)

if __name__=='__main__':unittest.main()
