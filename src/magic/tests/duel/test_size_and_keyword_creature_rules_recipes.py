from pathlib import Path
from copy import deepcopy
import sys,json,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import size_and_keyword_creature_rules_recipes as m
class Guards(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'};cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards']
 def boards(self):
  for n,pin in m.profiles()['sources'].items():
   for k in ('condition','count_changed'):
    for p in (0,1):b=m.Board(pin['registry']['csvid'],n,k,p,self.rows,self.oracle);b.run();yield b
 def test_whole_oracle_required(self):
  for n,p in m.profiles()['sources'].items():
   m.classify(self.oracle[n],p['registry']['csvid']);o=deepcopy(self.oracle[n]);o['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.classify(o,p['registry']['csvid'])
 def test_witness_rebinding_rejected(self):
  r=deepcopy(self.rows);r['Forest']['csvid']=-1
  with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,r)
 def test_declarations_complete(self):
  for n,p in m.profiles()['sources'].items():
   c=p['registry']['csvid'];d=json.loads(next((HERE/'data/cases/cards'/f'{c//100:03}').glob(f'{c:05}-*.json')).read_bytes())['recipes'][0];m.spec(d,self.oracle[n]);d['variants'].pop()
   with self.assertRaises(ValueError):m.spec(d,self.oracle[n])




 def test_independent_count_sizes(self):
  before={5046:(3,3),8470:(2,3),13559:(3,3),4045:(6,6),10872:(5,5),16142:(3,3),15714:(6,6),19632:(4,4)};after={5046:(2,2),8470:(1,3),13559:(4,3),4045:(5,5),10872:(4,4),16142:(4,4),15714:(5,5),19632:(3,3)}
  for b in self.boards():self.assertEqual(b.stats(),(before if b.mode=='condition' else after)[b.csvid])
 def test_real_trample_and_threshold_keywords(self):
  for b in self.boards():
   if b.csvid==19632:self.assertEqual(b.trample(),b.mode=='condition');self.assertEqual(b.vigilance(),b.mode=='condition');self.assertEqual(b.life[b.foe],16 if b.mode=='condition' else 20)
   if b.csvid in (5046,8470,13559,15714):self.assertEqual(b.objects['blocker']['zone'],'graveyard');self.assertEqual(b.life[b.foe],20-b.stats()[0])
 def test_real_aura_attachments_and_equal_power_combat(self):
  for b in self.boards():
   if b.csvid==10872:self.assertEqual(b.objects['source']['zone'],'battlefield' if b.mode=='condition' else 'graveyard');self.assertEqual(b.objects['foreign_aura']['player'],b.foe);self.assertTrue(any(s[0]=='block' and s[1]=='ground' and s[5]==int(b.mode=='count_changed') for s in b.steps))
 def test_vigilance_is_observed_as_untapped_after_attack(self):
  for b in self.boards():
   if b.vigilance():self.assertEqual(b.tapped['source'],0);self.assertTrue(any(s[0]=='attack' and s[1]=='source' and s[5]==1 for s in b.steps))

 def matrix_boards(self):
  for n,pin in m.profiles()['sources'].items():
   for k in m.MATRIX_MODES[pin['registry']['csvid']]:
    for p in (0,1):b=m.Board(pin['registry']['csvid'],n,k,p,self.rows,self.oracle);b.run();yield b
 def test_no_synthetic_rules_state(self):
  for b in self.matrix_boards():self.assertFalse({s[0] for s in b.steps}&{'set_power','set_toughness','set_type','set_color','set_counter','set_tapped','set_life','gain_life','lose_life','deal_damage','destroy','attach','set_special_flags'})
 def test_zero_counts_preserve_independent_fixed_terms(self):
  for b in self.matrix_boards():
   if b.mode=='zero':self.assertEqual(b.stats(),{5046:(0,0),8470:(0,3),13559:(0,3),4045:(3,3),10872:(2,2),16142:(1,1),15714:(4,4),19632:(2,2)}[b.csvid])
 def test_zero_molimo_dies_without_binding_missing_source(self):
  for b in self.matrix_boards():
   if b.csvid==5046 and b.mode=='zero':self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertFalse(any(s[0]=='bind_permanent' and s[1]=='source' for s in b.steps))
 def test_real_aura_hosts_leave_battlefield_with_auras(self):
  for b in self.matrix_boards():
   if b.csvid==10872 and b.mode=='source_exiled':self.assertEqual(b.objects['own_aura']['zone'],'graveyard');self.assertEqual(b.objects['foreign_aura']['zone'],'graveyard');self.assertEqual(b.objects['growth']['zone'],'battlefield')
 def test_later_land_type_does_not_change_original_name_or_basic_supertype(self):
  for b in self.matrix_boards():
   if b.mode=='land_type_change':self.assertEqual(b.land_overrides,{});self.assertEqual(b.objects['own0']['name'],{5046:'Forest',8470:'Taiga',15714:'Wastes',19632:'Azorius Guildgate'}[b.csvid]);self.assertEqual(b.stats(),{5046:(3,3),8470:(2,3),15714:(6,6),19632:(4,4)}[b.csvid])
 def test_true_colorless_shortage_uses_only_green_mana_and_tapped_sources(self):
  for b in self.matrix_boards():
   if b.mode=='short_colorless':self.assertEqual(b.wallet[b.owner],[0,0,0,5,0,0]);self.assertEqual(b.objects['source']['zone'],'hand');self.assertTrue(all(b.tapped[r] for r,o in b.objects.items() if o['player']==b.owner and o['zone']=='battlefield' and b.land(r)))
 def test_creature_tokens_and_animated_lands_do_not_add_grave_creature_cards(self):
  for b in self.matrix_boards():
   if b.csvid==16142 and b.mode in ('token_dies','animated_land_dies'):self.assertEqual(b.stats(),(3,3))
 def test_transient_copy_does_not_add_third_grave_card(self):
  for b in self.matrix_boards():
   if b.mode=='spell_copy':self.assertEqual(b.stats(),(4,3));self.assertEqual(b.life[b.foe],16);self.assertTrue(any(s[0]=='cast_response' for s in b.steps))
 def test_kindred_instant_is_not_a_creature_card(self):
  for b in self.matrix_boards():
   if b.mode=='kindred_instant':self.assertEqual(b.stats(),(3,3));self.assertEqual(b.objects['kindred']['name'],'Nameless Inversion')
 def test_flying_token_contract_comes_from_creator_not_shared_color(self):
  for b in self.matrix_boards():
   if b.mode=='tokens':self.assertEqual(b.csvid,4045);self.assertEqual(b.stats(),(8,8));self.assertTrue(all(v['color']==32 for v in b.token_meta.values()))
 def test_two_gate_vigilance_leaves_source_available_to_defend(self):
  for b in self.matrix_boards():
   if b.csvid==19632 and b.mode=='defend_after_attack':self.assertEqual(b.tapped['source'],0);self.assertEqual(b.source_damage,3);self.assertEqual(b.objects['ground']['zone'],'graveyard');self.assertEqual(b.life[b.owner],20)
 def test_one_gate_attacker_taps_and_cannot_defend(self):
  for b in self.matrix_boards():
   if b.mode=='one_gate_defend':self.assertEqual(b.tapped['source'],1);self.assertEqual(b.life[b.owner],17);self.assertTrue(any(s[0]=='block' and s[1]=='source' and s[5]==0 for s in b.steps))
 def test_stolen_ram_uses_new_controllers_one_gate_and_loses_trample(self):
  for b in self.matrix_boards():
   if b.mode=='control_combat':self.assertEqual(b.life,[20,20]);self.assertEqual(b.tapped['source'],1);self.assertEqual(b.stats(),(4,4));self.assertEqual(b.objects['source']['player'],b.owner)
 def test_gnarlid_flash_aura_preserves_equal_power_to_lower_power_boundary(self):
  for b in self.matrix_boards():
   if b.mode=='aura_add_before_block':self.assertNotIn('growth',b.objects);self.assertEqual(b.stats(),(5,5));self.assertEqual(b.life[b.foe],15);self.assertEqual(b.objects['foreign_aura']['zone'],'battlefield')
 def test_gnarlid_humility_loss_keeps_real_growth_in_same_turn(self):
  for b in self.matrix_boards():
   if b.csvid==10872 and b.mode=='keyword_lost':i=next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='post_blank_pump');self.assertFalse(any(s[0]=='advance_turn' for s in b.steps[i:]));self.assertEqual(b.stats(),(4,4));self.assertEqual(b.source_damage,2);self.assertEqual(b.life[b.foe],20)

 def test_forced_discard_exhausts_all_one_or_two_card_hands(self):
  for b in self.matrix_boards():
   if b.mode=='discard':self.assertFalse(any(o['zone']=='hand' and o['player']==b.owner for o in b.objects.values()));self.assertEqual(b.stats(),(4,3) if b.csvid==13559 else (4,4))
 def test_flying_removed_has_actual_legal_ground_block_contrast(self):
  for b in self.matrix_boards():
   if b.mode=='flying_removed':self.assertEqual(b.stats(),(5,5));self.assertTrue(any(s[0]=='block' and s[1]=='ground' and s[2]=='own0' and s[5]==1 for s in b.steps));self.assertTrue(any(s[0]=='assert_card' and s[1]=='own0' and s[3]=='damage' and s[5]==3 for s in b.steps))
