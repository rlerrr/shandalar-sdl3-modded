from pathlib import Path
from copy import deepcopy
import sys,json,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import sacrifice_exile_resource_costs_recipes as m
class Guards(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'};cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards']
 def boards(self):
  for n,pin in m.profiles()['sources'].items():
   for p in (0,1):
    b=m.Board(pin['registry']['csvid'],n,'paid_cost',p,self.rows,self.oracle);b.run();yield b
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
 def test_actual_source_entry_and_no_synthetic_resources(self):
  for b in self.boards():self.assertEqual(sum(s[0]=='play_land' for s in b.steps),int(b.csvid!=17000));self.assertEqual(sum(s[0]=='cast' and s[1]=='source' for s in b.steps),int(b.csvid==17000));self.assertFalse({s[0] for s in b.steps}&{'set_life','gain_life','deal_damage','set_counter','destroy','spawn_token'})
 def test_produced_mana_is_really_spent_without_refunding(self):
  for b in self.boards():
   if b.csvid!=17217:a=next(i for i,s in enumerate(b.steps) if s[0]=='activate');self.assertFalse(any(s[0]=='set_mana' for s in b.steps[a:]));self.assertTrue(any(s[0]=='cast' and s[1]=='spender' for s in b.steps));self.assertEqual(b.wallet[b.owner],[0]*6)
 def test_creature_costs_have_distinct_correct_destinations(self):
  for b in self.boards():
   if b.csvid in (307,3854):self.assertEqual(b.objects['fodder']['zone'],'exile' if b.csvid==307 else 'graveyard')
 def test_city_uses_real_next_untap_and_retains_storage(self):
  for b in self.boards():
   if b.csvid==307:self.assertEqual(sum(s[0]=='untap_step' for s in b.steps),2);self.assertTrue(any(s[0]=='assert_counter' and s[3]=='storage' and s[5]==1 for s in b.steps))
 def test_ground_exiles_the_sacrificed_source_and_both_graveyards(self):
  for b in self.boards():
   if b.csvid==17217:self.assertTrue(all(o['zone']=='exile' for r,o in b.objects.items() if r=='source' or r.startswith('grave')));self.assertFalse(any(o['zone']=='graveyard' for o in b.objects.values()))

 def test_pyramid_threshold_is_three_real_paid_uses(self):
  for p in (0,1):
   b=m.Board(17000,'Pyramid of the Pantheon','brick_three',p,self.rows,self.oracle);b.run();self.assertEqual(sum(s[0]=='activate' for s in b.steps),4);self.assertEqual(sum(s[0]=='untap_step' for s in b.steps),6);self.assertEqual(b.life[1-p],14)
 def test_pyramid_three_red_is_spent_and_reserve_is_preserved(self):
  for p in (0,1):
   b=m.Board(17000,'Pyramid of the Pantheon','brick_three',p,self.rows,self.oracle);b.run();self.assertEqual(b.wallet[p],[3,0,0,0,0,0]);i=next(i for i,s in enumerate(b.steps) if s[0]=='choose_activation_mode' and s[3]=='Get 3 mana');self.assertFalse(any(s[0]=='set_mana' for s in b.steps[i:]));self.assertEqual(b.objects['triple_spender']['zone'],'battlefield')

 def matrices(self):
  for n,pin in m.profiles()['sources'].items():
   for v in m.variants({'csvid':pin['registry']['csvid']}):
    k,p=v.rsplit('_',1);b=m.Board(pin['registry']['csvid'],n,k,int(p),self.rows,self.oracle);b.run();yield b
 def test_tax_exempts_both_mana_sources(self):
  for b in self.matrices():
   if b.mode=='tax' and b.csvid==3854:self.assertEqual(b.wallet[b.owner],[0,2,0,0,0,0])
   if b.mode=='tax' and b.csvid==17000:self.assertEqual(b.wallet[b.owner],[0,0,0,0,1,0])
 def test_two_storage_is_two_actual_creature_exile_costs(self):
  for b in self.matrices():
   if b.mode=='two_storage':self.assertEqual(b.storage,2);self.assertTrue(all(b.objects[r]['zone']=='exile' for r in ('fodder','fodder2')));self.assertEqual(b.objects['spender']['zone'],'battlefield');self.assertEqual(b.wallet[b.owner],[0]*6)
 def test_grounds_countered_effect_preserves_all_graveyards(self):
  for b in self.matrices():
   if b.csvid==17217 and b.mode=='ability_countered':self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertTrue(all(o['zone']=='graveyard' for r,o in b.objects.items() if r.startswith('grave')))
 def test_shrouded_cost_is_not_target_restriction(self):
  for b in self.matrices():
   if b.mode=='shroud_cost':self.assertEqual(b.objects['fodder']['name'],'Blastoderm');self.assertEqual(b.objects['fodder']['zone'],'exile' if b.csvid==307 else 'graveyard')
 def test_one_mana_pyramid_denial_is_conditional_and_keeps_fee(self):
  for b in self.matrices():
   if b.mode=='one_mana_denied':self.assertEqual(b.wallet[b.owner],[1,0,0,0,0,0]);self.assertEqual(b.tapped['source'],0);self.assertTrue(any(s[0]=='activate' and s[5]==0 for s in b.steps));self.assertTrue(any(s[0]=='require_activation_mode' and s[5]==0 for s in b.steps))
 def test_reset_threshold_comes_from_bounce_and_real_recast(self):
  for b in self.matrices():
   if b.mode=='reset_bricks':self.assertEqual(sum(s[0]=='cast' and s[1]=='source' for s in b.steps),2);self.assertEqual(b.bricks,1);self.assertEqual(b.wallet[b.owner],[1,0,0,0,1,0])
 def test_response_spell_counts_pending_parent_ability(self):
  for b in self.matrices():
   if b.mode in ('ability_countered','source_bounced_pending','source_bounced_other_desert','grave_added_pending'):
    i=next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='answer');j=next(i for i,s in enumerate(b.steps[i:],i) if s[0]=='assert_stack');self.assertEqual(b.steps[j][5],2)

 def test_city_mana_does_not_exile_or_add_storage(self):
  for b in self.matrices():
   if b.mode=='mana_with_creature':self.assertEqual(b.storage,0);self.assertEqual(b.objects['fodder']['zone'],'battlefield');self.assertEqual(b.wallet[b.owner],[0]*6)

 def test_ai_color_picker_is_not_a_named_ability_menu(self):
  for b in self.matrices():
   if b.csvid==17000 and b.owner==1 and b.mode not in ('tax','one_mana_denied'):
    activations=0
    for s in b.steps:
     if s[0]=='choose_activation_mode':self.assertGreaterEqual(activations,3)
     if s[0]=='activate':activations+=1
