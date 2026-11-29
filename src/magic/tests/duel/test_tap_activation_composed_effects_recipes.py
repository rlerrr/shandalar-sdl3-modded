from pathlib import Path
from copy import deepcopy
import sys,json,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import tap_activation_composed_effects_recipes as m
class Guards(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'};cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards']
 def boards(self):
  for n,pin in m.profiles()['sources'].items():
   for p in (0,1):
    b=m.Board(pin['registry']['csvid'],n,'tap',p,self.rows,self.oracle);b.run();yield b
 def test_whole_oracle_required(self):
  for n,p in m.profiles()['sources'].items():
   m.classify(self.oracle[n],p['registry']['csvid']);o=deepcopy(self.oracle[n]);o['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(o,p['registry']['csvid'])
 def test_witness_rebinding_rejected(self):
  r=deepcopy(self.rows);r['Grizzly Bears']['csvid']=-1
  with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,r)
 def test_declarations_complete(self):
  for n,p in m.profiles()['sources'].items():
   c=p['registry']['csvid'];d=json.loads(next((HERE/'data/cases/cards'/f'{c//100:03}').glob(f'{c:05}-*.json')).read_bytes())['recipes'][0];m.spec(d,self.oracle[n]);d['variants'].pop()
   with self.assertRaises(ValueError):m.spec(d,self.oracle[n])
 def test_real_source_cast_and_no_synthetic_effects(self):
  for b in self.boards():self.assertEqual(sum(s[0]=='cast' and s[1]=='source' for s in b.steps),1);self.assertFalse({s[0] for s in b.steps}&{'set_life','gain_life','deal_damage','set_counter','tap','untap','destroy','spawn_token'})
 def test_actual_creature_maturity(self):
  for b in self.boards():self.assertGreaterEqual(sum(s[0]=='untap_step' for s in b.steps),2 if b.csvid in (1350,5129) else 0)
 def test_both_colored_modes_pay_and_have_distinct_effects(self):
  for b in self.boards():
   if b.csvid in (1350,5129):self.assertEqual(sum(s[0]=='require_activation_mode' for s in b.steps),2)
   if b.csvid==1350:self.assertEqual(b.life[b.foe],19);self.assertEqual(b.life[b.owner],20)
   if b.csvid==5129:self.assertEqual(b.objects['target']['zone'],'graveyard');self.assertTrue(any(s[0]=='activate' and s[1]=='carrier' for s in b.steps))
 def test_complete_crown_set_gains_control_instead_of_tapping(self):
  for b in self.boards():
   if b.csvid==11794:self.assertEqual(b.objects['target']['player'],b.owner);self.assertEqual(b.owners['target'],b.foe);self.assertEqual(b.tapped['target'],0)
 def test_vat_doubles_real_counter_and_expires_without_untapping(self):
  for b in self.boards():
   if b.csvid==8205:self.assertEqual(b.counters,4);self.assertEqual(b.tapped['target'],1);self.assertEqual(sum(s[0]=='activate_granted_legacy' and s[5]==1 for s in b.steps),2);self.assertTrue(any(s[0]=='cleanup' for s in b.steps));self.assertTrue(any(s[0]=='activate_granted_legacy' and s[5]==0 for s in b.steps))

 def matrices(self):
  for n,pin in m.profiles()['sources'].items():
   for v in m.variants({'csvid':pin['registry']['csvid']}):
    k,p=v.rsplit('_',1);b=m.Board(pin['registry']['csvid'],n,k,int(p),self.rows,self.oracle);b.run();yield b
 def test_crown_only_needs_the_two_other_named_artifacts(self):
  for b in self.matrices():
   if b.csvid==11794 and b.mode=='source_bounced_pending':self.assertTrue(b.set_complete());self.assertEqual(b.objects['source']['zone'],'hand');self.assertEqual(b.objects['target']['player'],b.owner)
 def test_partial_or_opposing_sets_tap_instead(self):
  for b in self.matrices():
   if b.mode in ('no_set','only_scepter','only_throne','foreign_set','loss_set_pending'):self.assertEqual(b.objects['target']['player'],b.foe);self.assertEqual(b.tapped['target'],1)
 def test_vat_foreign_recipient_pays_its_own_granted_fee(self):
  for b in self.matrices():
   if b.mode=='foreign_grant':self.assertEqual(b.objects['target']['player'],b.foe);self.assertTrue(any(s[0]=='set_mana' and s[4]==b.foe and s[8]==0 and s[5]==2 for s in b.steps))
 def test_granted_permission_does_not_exist_before_resolution(self):
  for b in self.matrices():
   if b.mode=='no_double_before_resolve':a=next(i for i,s in enumerate(b.steps) if s[0]=='activate');g=next(i for i,s in enumerate(b.steps) if s[0]=='activate_granted_legacy');r=next(i for i,s in enumerate(b.steps[a:],a) if s[0]=='resolve');self.assertLess(g,r);self.assertEqual(b.steps[g][5],0)
 def test_assassin_has_real_tapped_and_indestructible_contrasts(self):
  for b in self.matrices():
   if b.mode=='indestructible':self.assertEqual(b.objects['target']['name'],'Darksteel Colossus');self.assertEqual(b.objects['target']['zone'],'battlefield');self.assertEqual(b.tapped['target'],1)
   if b.mode=='destroy':self.assertEqual(b.objects['target']['zone'],'graveyard')
 def test_expiry_and_denials_do_not_spend_the_granted_fee(self):
  for b in self.matrices():
   if b.mode in ('expiry','grant_wrong_color','grant_insufficient'):self.assertEqual(b.counters,1);self.assertGreater(sum(b.wallet[b.objects['target']['player']]),0);self.assertTrue(any(s[0]=='activate_granted_legacy' and s[5]==0 for s in b.steps))

 def test_paid_response_includes_the_pending_ability(self):
  for b in self.matrices():
   if b.mode in ('source_bounced_pending','target_bounced_pending','ability_countered','destroy_target_bounced','loss_set_pending','loss_ability_countered'):
    i=next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='answer');j=next(j for j,s in enumerate(b.steps[i:],i) if s[0]=='assert_stack');self.assertEqual(b.steps[j][5],2)
