"""Focused whole-Oracle, payment, source-scope and damage-lifecycle guards."""
from copy import deepcopy
import unittest
import combat_damage_resource_riders_recipes as m
class Guards(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'}
  cls.oracle={n:p['oracle'] for group in ('sources','witnesses') for n,p in m.pins()[group].items()}
 def scene(self,cid,mode,p=0):
  n=next(n for n,x in m.pins()['sources'].items() if x['registry']['csvid']==cid)
  s=m.Scene(self.rows[n],p,mode,self.rows,self.oracle);s.play();return s
 def test_whole_oracle_not_just_name(self):
  for n,p in m.pins()['sources'].items():
   r=deepcopy(p['oracle']);r['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.shape(r,p['registry']['csvid'])
 def test_registry_mutation_rejected(self):
  rows=deepcopy(self.rows);rows['Dragon Mage']['handler']='manalinkeh_card_dummy'
  with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,rows)
 def test_exact_cost_version_and_variant(self):
  for n,p in m.pins()['sources'].items():
   s=m.shape(p['oracle'],p['registry']['csvid']);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=p['oracle']['oracle_text'],variants=m.variants(s))
   m.spec(d,p['oracle'])
   bad=deepcopy(d);bad['params']['cost']=[0]*6
   with self.assertRaises(ValueError):m.spec(bad,p['oracle'])
   bad=deepcopy(d);bad['variants']+=bad['variants'][:1]
   with self.assertRaises(ValueError):m.spec(bad,p['oracle'])
 def test_all_sources_paid_no_synthetic_state_or_events(self):
  for cid in m.MODES:
   for mode,p in m.mode_seats(cid):
    s=self.scene(cid,mode,p)
    self.assertTrue(any(v[:2]==('cast','source') and v[5]==1 for v in s.steps))
    self.assertFalse(any(v[0].startswith('set_') and v[0]!='set_mana' for v in s.steps))
    self.assertFalse(any(v[0] in ('destroy','reset_death_history') for v in s.steps))
 def test_all_raw_steps_serialize_exactly(self):
  for cid in m.MODES:
   for mode,p in m.mode_seats(cid):
    s=self.scene(cid,mode,p);steps=list(m.shaped_steps(s.steps));self.assertEqual(len(steps),len(s.steps))
    for raw,step in zip(s.steps,steps):
     if raw[0] in ('require_card','require_can_activate','discard_policy'):self.assertEqual(step['value'],raw[5])
     if raw[0] in ('choose_target','choose_player','choose_optional_target','choose_cancel_mana'):self.assertEqual(step['player'],raw[4])
 def test_noble_purpose_applies_to_creature_combat_damage(self):
  for p in (0,1):
   s=self.scene(m.PURPOSE,'creature_hit',p);self.assertEqual(s.life[p],23);self.assertEqual(s.life[1-p],20)
   self.assertTrue(any(v[:2]==('assert_card','blocker') and v[3]=='damage' and v[5]==3 for v in s.steps))
 def test_noble_controller_and_noncombat_negatives_are_not_vacuous(self):
  for p in (0,1):
   non=self.scene(m.PURPOSE,'noncombat',p);self.assertEqual(non.life[p],20);self.assertEqual(non.life[1-p],17)
   self.assertEqual(non.cards['fire'][2],'graveyard')
   other=self.scene(m.PURPOSE,'opposing_hit',p);self.assertEqual(other.life[p],17);self.assertEqual(other.life[1-p],20)
 def test_multiple_real_attackers_sum_damage(self):
  s=self.scene(m.PURPOSE,'multiple_hits');self.assertEqual(s.life,[25,15]);self.assertEqual(sum(v[0]=='attack' for v in s.steps),2)
 def test_wheel_exact_seven_and_preserved_suffix(self):
  for mode in ('wheel','empty_hands','unequal_hands','flying_ground'):
   for p in (0,1):
    s=self.scene(m.DRAGON,mode,p)
    for who in (0,1):
     self.assertEqual(len(s.zones[who]['hand']),7);self.assertEqual(len(s.zones[who]['library']),1)
     self.assertEqual(s.cards[s.zones[who]['library'][0]][0],'Spellbook')
    self.assertEqual(s.life[1-p],15)
 def test_flying_rejects_ground_block_but_reach_blocks(self):
  for p in (0,1):
   fly=self.scene(m.DRAGON,'flying_ground',p);block=self.scene(m.DRAGON,'blocked',p)
   self.assertTrue(any(v[0]=='block' and v[5]==0 for v in fly.steps));self.assertTrue(any(v[0]=='block' and v[5]==1 for v in block.steps))
   self.assertEqual(block.life[1-p],20);self.assertEqual(block.cards['blocker'][2],'graveyard')
 def test_aura_foreign_host_controller_gets_double_life(self):
  for p in (0,1):
   s=self.scene(m.MANTLE,'foreign_host',p);self.assertEqual(s.cards['source'][1],p);self.assertEqual(s.cards['host'][1],1-p)
   self.assertEqual(s.life[p],14);self.assertEqual(s.life[1-p],40)
 def test_provider_removal_retains_real_damage_but_loses_rider(self):
  for cid in (m.PURPOSE,m.MANTLE):
   s=self.scene(cid,'removed');self.assertEqual(s.cards['source'][2],'graveyard');self.assertEqual(s.life,[20,17])
   self.assertTrue(any(v[:2]==('cast','remove') for v in s.steps))
 def test_vorosh_fee_funded_at_actual_combat_window(self):
  s=self.scene(m.VOROSH,'paid')
  damage=next(i for i,v in enumerate(s.steps) if v[0]=='combat_damage');advance=max(i for i,v in enumerate(s.steps[:damage]) if v[0]=='advance_combat')
  self.assertTrue(any(v[0]=='set_mana' and v[8]==3 and v[5]==1 for v in s.steps[advance:damage]))
  self.assertEqual(s.life[1],14);self.assertTrue(any(v[3]=='plus1_counters' and v[5]==6 for v in s.steps))
 def test_optional_decline_is_actual_cancel_with_ready_producers(self):
  s=self.scene(m.VOROSH,'declined');self.assertEqual([p for mode,p in m.mode_seats(m.VOROSH) if mode=='declined'],[0])
  self.assertEqual(sum(s.cards[r][0]=='Wastes' for r in s.cards),2)
  self.assertTrue(any(v[0]=='choose_cancel_mana' for v in s.steps));self.assertEqual(s.life[1],14)
 def test_vorosh_repeat_uses_real_counters_and_turns(self):
  s=self.scene(m.VOROSH,'repeat');self.assertEqual(s.life[1],2)
  self.assertTrue(any(v[0]=='advance_turn' for v in s.steps));self.assertTrue(any(v[3]=='plus1_counters' and v[5]==12 for v in s.steps))
 def test_wither_not_marked_damage_and_player_discard_count(self):
  for p in (0,1):
   contact=self.scene(m.NEEDLE,'wither_contact',p);self.assertEqual(contact.cards['source'][2],'graveyard')
   self.assertTrue(any(v[:2]==('assert_card','blocker') and v[3]=='minus1_counters' and v[5]==1 for v in contact.steps))
   short=self.scene(m.NEEDLE,'short_hand',p);self.assertEqual(short.life[1-p],16);self.assertEqual(len(short.zones[1-p]['hand']),0);self.assertEqual(len(short.zones[1-p]['graveyard']),3)
 def test_rogue_entry_and_nonrogue_counter_are_real(self):
  for p in (0,1):
   a=self.scene(m.BLACKGUARD,'rogue_entry',p);b=self.scene(m.BLACKGUARD,'countered_nonrogue',p)
   self.assertEqual(a.cards['entrant'][0],'Prickly Boggart');self.assertTrue(any(v[:2]==('cast','entrant') for v in a.steps))
   self.assertEqual(b.cards['growth'][0],'Hunger of the Howlpack');self.assertTrue(any(v[:2]==('cast','growth') for v in b.steps))
   self.assertEqual(len(a.zones[1-p]['graveyard']),1);self.assertEqual(len(b.zones[1-p]['graveyard']),1)
 def test_opposing_countered_rogue_does_not_discard(self):
  for p in (0,1):
   s=self.scene(m.BLACKGUARD,'opposing_rogue',p);self.assertEqual(s.life[p],18)
   self.assertEqual(len(s.zones[p]['hand']),2);self.assertEqual(len(s.zones[p]['graveyard']),0)
 def test_untap_target_was_really_tapped_without_mana_production(self):
  for mode in ('own_land','foe_land','own_creature','foe_creature'):
   s=self.scene(m.COMPANION,mode)
   self.assertTrue(any(v[:2]==('cast','tapper') for v in s.steps));self.assertTrue(any(v[:2]==('activate','tapper') for v in s.steps))
   self.assertTrue(any(v[:2]==('assert_card','target') and v[3]=='tapped' and v[5]==0 for v in s.steps))
 def test_noncombat_optional_offer_probe_is_explicit_and_nonfatal(self):
  for p in (0,1):
   s=self.scene(m.COMPANION,'noncombat',p);self.assertTrue(any(v[0]=='choose_optional_target' and v[4]==p for v in s.steps))
   self.assertTrue(any(v[0]=='assert_unused_choices' and v[5]==1 for v in s.steps));self.assertEqual(s.life[1-p],17)
 def test_double_strike_counter_changes_second_damage(self):
  for p in (0,1):
   s=self.scene(m.BLADEMASTER,'unblocked',p);self.assertEqual(s.life[1-p],17)
   self.assertTrue(any(v[3]=='plus1_counters' and v[5]==2 for v in s.steps))
   pumped=self.scene(m.BLADEMASTER,'pump_cleanup',p);self.assertEqual(pumped.life[1-p],11)
   self.assertTrue(any(v[0]=='cleanup' for v in pumped.steps))
 def test_first_strike_lethal_has_no_return_damage(self):
  for p in (0,1):
   s=self.scene(m.BLADEMASTER,'first_strike_kills',p);self.assertEqual(s.cards['blocker'][2],'graveyard');self.assertEqual(s.life[1-p],20)
   self.assertTrue(any(v[:2]==('assert_card','source') and v[3]=='damage' and v[5]==0 for v in s.steps))
if __name__=='__main__':unittest.main()

class ExpansionGuards(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'}
  cls.oracle={n:p['oracle'] for group in ('sources','witnesses') for n,p in m.pins()[group].items()}
 def scene(self,cid,mode,p=0):
  n=next(n for n,x in m.pins()['sources'].items() if x['registry']['csvid']==cid)
  s=m.Scene(self.rows[n],p,mode,self.rows,self.oracle);s.play();return s
 def test_exact_fifty_and_original_eight(self):
  self.assertEqual(len(m.MODES),50);self.assertEqual(m.ORIGINAL,{967,6512,10519,8878,9830,9402,16950,12229})
 def test_all_new_steps_schema_intents(self):
  for cid in m.MODES.keys()-m.ORIGINAL:
   for mode,p in m.mode_seats(cid):
    s=self.scene(cid,mode,p)
    for raw,step in zip(s.steps,m.shaped_steps(s.steps)):
     if raw[0]=='choose_mana':self.assertEqual(step,dict(op='choose_mana',player=raw[4],color=raw[8]))
     if raw[0]=='choose_x':self.assertEqual(step,dict(op='choose_x',player=raw[4],value=raw[5]))
     if raw[0]=='assert_energy':self.assertEqual(step['player'],raw[4]);self.assertEqual(step['value'],raw[5])
 def test_foreign_aura_returns_to_provider_owner(self):
  for p in (0,1):
   s=self.scene(7909,'foreign_host',p);self.assertEqual(s.cards['host'][1],1-p);self.assertEqual(s.cards['return'],('Grizzly Bears',p,'hand'));self.assertEqual(s.life[p],17)
 def test_swamp_is_owned_and_not_foe(self):
  for mode in ('own_swamp','foe_swamp','no_swamp'):
   s=self.scene(10833,mode);self.assertEqual(len(s.zones[1]['hand']),1 if mode=='own_swamp' else 2)
 def test_colored_fee_reveal_keeps_colorless_and_other_color(self):
  for cid in (4970,4975):
   s=self.scene(cid,'paid')
   self.assertTrue(any(x[0]=='choose_color' and x[5]==3 for x in s.steps));self.assertEqual(s.cards['foil'][2],'hand');self.assertEqual(s.cards['land'][2],'hand')
   if cid==4970:
    self.assertTrue(all(s.cards[r][2]=='graveyard' for r in ('green','green2','dual')))
   else:self.assertEqual(s.life[1],11)
 def test_invasion_color_counts_both_boards_and_source(self):
  s=self.scene(5094,'paid');self.assertEqual(sum(v[0]=='Saproling' for v in s.cards.values()),3)
  s=self.scene(5159,'paid');self.assertEqual(s.life[0],23)
 def test_freeze_blocker_is_a_legal_attacker(self):
  for cid in (6550,7274,7338):
   s=self.scene(cid,'block_contact');self.assertEqual(s.cards['target'][0],'Phyrexian Walker')
   self.assertNotIn('Defender',self.oracle['Phyrexian Walker']['keywords'])
   self.assertEqual(sum(v[0]=='untap_step' and v[4]==1 for v in s.steps),4)
   self.assertTrue(any(v[:2]==('assert_card','target') and v[3]=='tapped' and v[5]==0 for v in s.steps))
 def test_generated_mana_is_not_refilled_after_damage(self):
  for mode in ('retain_spend','multiple'):
   s=self.scene(7548,mode);i=next(i for i,v in enumerate(s.steps) if v[0]=='combat_damage')
   self.assertFalse(any(v[0]=='set_mana' for v in s.steps[i:]));self.assertTrue(any(v[:2]==('cast','spend0') and v[5]==1 for v in s.steps[i:]))
 def test_tokens_are_created_not_seeded(self):
  for cid,mode,name in ((5094,'paid','Saproling'),(7926,'own_host','Saproling'),(8047,'two_lands','Sand'),(17336,'cat_dragon','Cat Dragon'),(13232,'retaliation','Spirit')):
   s=self.scene(cid,mode);tid=self.rows[name]['csvid'];self.assertFalse(any(r[3]==tid for r in s.setup));self.assertTrue(any(x[0]=='assert_matching_permanents' and x[7]==tid and x[3]=='token' for x in s.steps))
 def test_empty_hand_draw_versus_random_discard(self):
  a=self.scene(18548,'discard');b=self.scene(18548,'empty_draw');self.assertEqual(a.cards['own_top'][2],'library');self.assertEqual(b.cards['own_top'][2],'hand');self.assertEqual(len(a.zones[1]['graveyard']),1)
 def test_quest_acquired_before_real_counter_sacrifice(self):
  s=self.scene(10641,'counter_and_activate');combat=next(i for i,x in enumerate(s.steps) if x[0]=='combat_damage');activation=next(i for i,x in enumerate(s.steps) if x[:2]==('activate','source'));self.assertLess(combat,activation);self.assertEqual(s.cards['source'][2],'graveyard');self.assertTrue(any(x[:2]==('assert_card','recipient') and x[3]=='plus1_counters' and x[5]==4 for x in s.steps))
 def test_first_strike_updates_attacking_team_only(self):
  s=self.scene(15312,'team_first_strike');self.assertEqual(s.life[1],14)
  self.assertTrue(any(x[:2]==('assert_card','other') and x[3]=='plus1_counters' and x[5]==1 for x in s.steps));self.assertTrue(any(x[:2]==('assert_card','idle') and x[3]=='plus1_counters' and x[5]==0 for x in s.steps))
 def test_white_and_multicolor_spared_by_oros(self):
  s=self.scene(8817,'paid');self.assertEqual(s.cards['green'][2],'graveyard');self.assertEqual(s.cards['foe'][2],'graveyard');self.assertEqual(s.cards['white'][2],'battlefield');self.assertEqual(s.cards['dual'][2],'battlefield')
 def test_grove_creature_count_ignores_foe_and_land(self):
  a=self.scene(15141,'two_creatures');b=self.scene(15141,'foe_only');self.assertEqual(a.life[1],17);self.assertEqual(b.life[1],19)
 def test_saskia_as_enters_selection_is_after_paid_cast(self):
  for p in (0,1):
   s=self.scene(16626,'chosen_self',p);i=next(i for i,x in enumerate(s.steps) if x[:2]==('cast','source'));j=next(i for i,x in enumerate(s.steps) if x[0]=='choose_player');self.assertLess(i,j);self.assertEqual(s.life,[17,17])
 def test_dynamic_hand_count_and_casting_cost_change(self):
  s=self.scene(12093,'noncombat');self.assertTrue(any(x[:2]==('assert_card','source') and x[3]=='power' and x[5]==3 for x in s.steps));self.assertTrue(any(x[:2]==('assert_card','source') and x[3]=='power' and x[5]==2 for x in s.steps))
 def test_independent_flying_and_first_strike(self):
  for cid in (6398,8817,11733,12093,15312,18548):
   s=self.scene(cid,'flying_ground');self.assertTrue(any(x[0]=='block' and x[5]==0 for x in s.steps))
  for mode in ('self_first_strike','tribal_first_strike'):
   s=self.scene(16975,mode);self.assertEqual(s.cards['blocker'][2],'graveyard');self.assertEqual(s.life,[20,20])
 def test_all_decline_modes_are_real_options(self):
  for cid in m.HUMAN_DECLINES:
   self.assertEqual([p for mode,p in m.mode_seats(cid) if mode=='declined'],[0])
  for cid in (4970,4975,5094,5159,14344):
   s=self.scene(cid,'declined',1);self.assertTrue(any(x[0]=='choose_dialog' and x[4]==1 and x[5]==1 for x in s.steps))

class NativeFixtureGuards(unittest.TestCase):
 setUpClass=ExpansionGuards.__dict__['setUpClass']
 scene=ExpansionGuards.scene
 def test_own_aura_denial_uses_real_cast_guard(self):
  for cid in (13886,13934):
   for p in (0,1):
    s=self.scene(cid,'own_only_legality',p)
    self.assertTrue(any(x[0]=='require_can_cast' and x[5]==0 for x in s.steps))
    self.assertFalse(any(x[0]=='can_target_creature' for x in s.steps))
    self.assertTrue(any(x[:2]==('cast','host') and x[5]==1 for x in s.steps))
 def test_wasitora_trample_uses_real_reach_blocker(self):
  for p in (0,1):
   s=self.scene(17336,'trample',p);self.assertEqual(s.cards['blocker'][0],'Giant Spider')
   self.assertIn('Reach',self.oracle['Giant Spider']['keywords']);self.assertEqual(s.life[1-p],19)

class CapabilityBoundaryGuard(unittest.TestCase):
 def test_only_unsupported_scamp_actor_is_not_enrolled(self):
  self.assertEqual([p for mode,p in m.mode_seats(11603) if mode=='sacrifice'],[0])
  self.assertEqual([p for mode,p in m.mode_seats(11603) if mode=='noncombat'],[0,1])
  self.assertEqual(m.pins()['capability_gaps']['Furnace Scamp']['omitted_variants'],['sacrifice_1'])
