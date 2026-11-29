"""Focused whole-record and meaningful payment/effect lifecycle guards."""
from copy import deepcopy
import unittest
import alternate_payment_spell_riders_recipes as m
class AlternateContracts(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  p=m.profiles();cls.oracle={n:v['oracle'] for n,v in (p['sources']|p['witnesses']).items()};cls.rows={n:v['registry'] for n,v in (p['sources']|p['witnesses']).items()};cls.names={r['csvid']:n for n,r in cls.rows.items()}
 def board(self,cid,mode='alternative',p=0):return m.trial(cid,self.names[cid],mode+'_'+str(p),self.rows,self.oracle)
 def test_whole_record_and_strict_version(self):
  for n,p in m.profiles()['sources'].items():
   s=m.classify(p['oracle'],p['registry']['csvid']);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=p['oracle']['oracle_text'],variants=m.variants(s));m.spec(d,p['oracle'])
   for version in (True,2.0,'2'):
    with self.assertRaises(ValueError):m.spec(dict(d,version=version),p['oracle'])
   for field in ('oracle_text','type_line','mana_cost','keywords'):
    bad=deepcopy(p['oracle']);bad[field]=['wrong'] if field=='keywords' else 'wrong'
    with self.assertRaises(ValueError):m.classify(bad,p['registry']['csvid'])
 def test_full_witnesses_and_variants_fail_closed(self):
  m.validate_witnesses(self.oracle,self.rows)
  bad=deepcopy(self.rows);bad['Island']['csvid']+=1
  with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,bad)
  for cid in m.SOURCES:
   s=dict(csvid=cid)
   with self.assertRaises(ValueError):m.require_variants(s,m.variants(s)[:-1])
 def test_real_discard_paid_and_nonbasic_plains(self):
  for p in (0,1):
   b=self.board(m.ABOLISH,p=p);self.assertEqual(b.objects['payment']['zone'],'graveyard');self.assertEqual(b.objects['victim']['zone'],'graveyard');self.assertEqual(b.life,[20,20])
   b=self.board(m.ABOLISH,'dual_pitch',p);self.assertEqual(b.objects['payment']['name'],'Tundra');self.assertEqual(b.objects['payment']['zone'],'graveyard')
   b=self.board(m.ABOLISH,'paid',p);self.assertNotIn('payment',b.objects);self.assertEqual(b.pools,[list(m.ZERO),list(m.ZERO)])
 def test_return_cost_ownership_tapped_and_real_draw(self):
  for p in (0,1):
   b=self.board(m.GUSH,'foreign_owner',p);self.assertEqual(b.objects['island0']['player'],1-p);self.assertEqual(b.objects['island0']['zone'],'hand');self.assertEqual(len(b.library[p]),6)
   b=self.board(m.GUSH,'tapped_islands',p);self.assertEqual(sum(s[0]=='activate' for s in b.steps),2);self.assertTrue(all(b.objects[r]['zone']=='hand' for r in ('island0','island1')))
 def test_life_costs_and_independent_actual_effects(self):
  for p in (0,1):
   b=self.board(m.INVIGORATE,p=p);self.assertEqual(b.life[1-p],23);self.assertEqual(b.boost['victim'],(4,4))
   b=self.board(m.SNUFF,p=p);self.assertEqual(b.life[p],16);self.assertEqual(b.objects['victim']['zone'],'graveyard')
   b=self.board(m.SNUFF,'indestructible',p);self.assertEqual(b.objects['victim']['zone'],'battlefield');self.assertEqual(b.life[p],16)
 def test_real_pitch_counter_multiplicity_and_partial_revalidation(self):
  b=self.board(m.CONTAGION);self.assertEqual(b.objects['payment']['zone'],'exile');self.assertEqual(b.life[0],19);self.assertEqual(b.loss_counters,{'victim0':1,'victim1':1})
  b=self.board(m.CONTAGION,'paid_same');self.assertEqual(b.loss_counters,{'victim0':2});self.assertTrue(any(s[0]=='advance_turn' for s in b.steps))
  b=self.board(m.CONTAGION,'partial_invalid');self.assertEqual(b.objects['victim1']['zone'],'hand');self.assertEqual(b.loss_counters,{'victim0':1});self.assertTrue(any(s[0]=='cast_response' for s in b.steps))
 def test_variable_x_is_paid_or_real_pitched_card_mana_value(self):
  for mode,gain in [('alternative',2),('pitch_eight',8),('paid_three',3),('paid_zero',0)]:
   b=self.board(m.NOURISH,mode);self.assertEqual(b.life[0],20+gain)
   if mode.startswith('paid_'):self.assertTrue(any(s[0]=='choose_x' and s[5]==gain for s in b.steps));self.assertNotIn('payment',b.objects)
   else:self.assertEqual(b.objects['payment']['zone'],'exile')
 def test_actual_tap_cost_all_packets_and_expiry(self):
  b=self.board(m.SIVVI);self.assertTrue(b.tapped['tap_cost']);self.assertEqual(b.life[0],14);self.assertEqual(b.damage.get('victim',0),0);self.assertEqual(b.objects['victim']['zone'],'battlefield')
  b=self.board(m.SIVVI,'cleanup');self.assertEqual(b.damage['victim'],1);self.assertEqual(b.life[0],14);self.assertTrue(any(s[0]=='advance_turn' for s in b.steps))
  b=self.board(m.SIVVI,'tapped_cost');self.assertTrue(any(s[0]=='activate' and s[1]=='icy' for s in b.steps));self.assertEqual(b.objects['source']['zone'],'hand')
 def test_trap_uses_real_gain_owner_and_turn_boundaries(self):
  for p in (0,1):
   b=self.board(m.NEEDLE,p=p);self.assertEqual(b.life[p],25);self.assertEqual(b.life[1-p],19);self.assertEqual(b.objects['heal']['zone'],'graveyard');self.assertTrue(any(s[0]=='cast' and s[1]=='heal' for s in b.steps))
   b=self.board(m.NEEDLE,'own_gain',p);self.assertEqual(b.objects['source']['zone'],'hand');self.assertEqual(b.life[p],24)
   b=self.board(m.NEEDLE,'prior_turn',p);self.assertTrue(any(s[0]=='advance_turn' for s in b.steps));self.assertEqual(b.objects['source']['zone'],'hand')
 def test_countering_preserves_actual_costs_without_effect(self):
  for cid in m.PILOT_IDS:
   b=self.board(cid,'countered',1);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['counter']['zone'],'graveyard');self.assertTrue(any(s[0]=='announce_spell' for s in b.steps));self.assertTrue(any(s[0]=='cast_response' for s in b.steps));self.assertTrue(any(s[0]=='resolve_response' for s in b.steps))
   if cid in (m.CONTAGION,m.NOURISH):self.assertEqual(b.objects['payment']['zone'],'exile')
 def test_fizzle_keeps_paid_discard_and_real_bounce(self):
  b=self.board(m.ABOLISH,'fizzle');self.assertEqual(b.objects['payment']['zone'],'graveyard');self.assertEqual(b.objects['victim']['zone'],'hand');self.assertEqual(b.objects['source']['zone'],'graveyard')
 def test_no_fabricated_histories_and_real_replay(self):
  for cid in m.SOURCES:
   b=self.board(cid,m.MODES[cid][0]);ops=[s[0] for s in b.steps];self.assertFalse(set(ops)&{'set_life','add_counter','reset_death_history','set_tapped'});self.assertEqual(ops[0],'capture');self.assertEqual(ops[-1],'assert_recorded_state');self.assertTrue(all(s[5]==0 for s in b.steps if s[0]=='assert_unused_choices'))
 def test_actual_offered_alternate_payment_menus(self):
  for cid in (m.INVIGORATE,m.SNUFF,m.SIVVI):
   for p in (0,1):
    b=self.board(cid,p=p);self.assertTrue(any(s[0]=='choose_dialog' and s[4]==p and s[5]==0 for s in b.steps));b=self.board(cid,'paid',p);self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps))

 def test_counterspell_only_parent_auto_target_and_tapped_cost_geometry(self):
  for cid in m.PILOT_IDS:
   for p in (0,1):
    b=self.board(cid,'countered',p);self.assertFalse(any(s[0]=='choose_target' and s[1]=='source' for s in b.steps))
  for p in (0,1):
   b=self.board(m.SIVVI,'tapped_cost',p);self.assertEqual(b.objects['victim']['player'],1-p);self.assertTrue(b.tapped['tap_cost']);self.assertFalse(any('Creature' in self.oracle[o['name']]['type_line'] and o['player']==p and o['zone']=='battlefield' and not b.tapped[r] for r,o in b.objects.items()))

 def test_followers_real_histories_and_source_scope(self):
  for p in (0,1):
   b=self.board(m.BALOTH,'two_artifacts',p);self.assertEqual(sum(s[0]=='cast' and s[1].startswith('history') for s in b.steps),2);self.assertEqual(len(b.dynamic),1)
   b=self.board(m.COBRA,'alternative',p);self.assertEqual(b.objects['victim']['zone'],'graveyard');self.assertEqual(len(b.dynamic),4)
   b=self.board(m.SCORN,'countered_white',p);self.assertEqual(b.objects['history0']['zone'],'graveyard');self.assertEqual(b.objects['own_enchant']['zone'],'graveyard');self.assertTrue(any(s[0]=='announce_spell' and s[1]=='history0' for s in b.steps))
 def test_actual_combat_declaration_and_noncombat_damage(self):
  b=self.board(m.ARROW);self.assertEqual(len(b.attackers),4);self.assertEqual(sum(o['zone']=='graveyard' and r.startswith('attacker') for r,o in b.objects.items()),2);self.assertEqual(b.life[0],16)
  b=self.board(m.LETHARGY,'own_attackers');self.assertEqual(b.life[1],17);self.assertTrue(any(s[0]=='attack' for s in b.steps))
  b=self.board(m.INFERNO,'noncombat_two');self.assertEqual(b.life[0],18);self.assertEqual(sum(s[0]=='activate' and s[1].startswith('pinger') for s in b.steps),2);self.assertEqual(b.objects['victim']['zone'],'graveyard')
 def test_real_entries_and_lands_not_synthetic_traps(self):
  b=self.board(m.WHIPLASH,'token_entries');self.assertTrue(any(s[0]=='cast' and s[1]=='history' for s in b.steps));self.assertTrue(all(b.objects[r]['zone']=='gone' for r in b.dynamic))
  b=self.board(m.LAVABALL);self.assertTrue(any(s[0]=='play_land' for s in b.steps));self.assertTrue(any(s[0]=='cast' and s[1]=='ramp' for s in b.steps));self.assertEqual(b.shuffles[1],1);self.assertEqual(b.damage['wall'],4)
 def test_real_selection_and_optional_forced_bottom_boundary(self):
  b=self.board(m.SUMMONING);self.assertTrue(any(s[0]=='cast_response' for s in b.steps));self.assertTrue(any(s[0]=='choose_optional_zone' for s in b.steps));self.assertEqual([b.objects[r]['name'] for r in b.library[0]],['Mountain']+['Forest']*6)
  b=self.board(m.LANDGRANT,'nonbasic');self.assertEqual(sum(o['name']=='Savannah' and o['zone']=='hand' for o in b.objects.values()),1);self.assertEqual(b.shuffles[0],1);self.assertFalse(b.ordered[0])
 def test_protection_and_real_pending_damage(self):
  b=self.board(m.MANTRA);self.assertTrue(any(s[0]=='choose_color' and s[5]==4 for s in b.steps));self.assertTrue(any(s[0]=='cast' and s[1]=='sweep' for s in b.steps));self.assertTrue(any(s[0]=='can_target_creature' and s[5]==0 for s in b.steps))
  b=self.board(m.ORIM,'multi_packet');self.assertEqual(b.life[0],20);self.assertTrue(b.tapped['tap_cost']);self.assertTrue(any(s[0]=='choose_damage_player' for s in b.steps))
  b=self.board(m.SCARS,'exhausted');self.assertEqual(b.extra_tough['victim'],7);self.assertEqual(b.damage,{});self.assertTrue(any(s[0]=='advance_turn' for s in b.steps))
  b=self.board(m.SHINING,'multi_packet');self.assertEqual(b.life[1],17);self.assertEqual(sum(s[0]=='activate' and s[1]=='pinger' for s in b.steps),3)
 def test_true_pending_target_and_uncounterable_exile(self):
  b=self.board(m.MINDBREAK,'uncounterable');self.assertEqual(b.objects['parent']['name'],'Terra Stomper');self.assertEqual(b.objects['parent']['zone'],'exile');self.assertTrue(any(s[0]=='cast_response' and s[1]=='source' for s in b.steps))
  b=self.board(m.DISRUPTING,'pitch_filter',1);self.assertEqual(b.objects['pitch']['zone'],'hand');self.assertEqual(b.objects['pitch_spare']['zone'],'exile');self.assertEqual(b.objects['parent']['zone'],'battlefield');self.assertTrue(any(s[0]=='assert_offered_legal_card' for s in b.steps))

 def test_mantra_wrong_color_and_real_salve_mode(self):
  for p in (0,1):
   b=self.board(m.MANTRA,'wrong_pitch',p);self.assertEqual(b.objects['pitch']['name'],'Dark Ritual');self.assertEqual(self.oracle['Dark Ritual']['colors'],['B']);self.assertEqual(b.objects['source']['zone'],'hand')
   for mode in ('alternative','two_white','countered_white','prior_turn'):
    b=self.board(m.SCORN,mode,p)
    for i,s in enumerate(b.steps):
     if s[0]=='choose_player' and s[4]==p:self.assertEqual(b.steps[i-1],('choose_dialog','','','',p,1,0,0,0))
 def test_played_and_searched_forest_have_distinct_real_ordinals(self):
  for p in (0,1):
   for mode in ('alternative','own_entries'):
    b=self.board(m.LAVABALL,mode,p);actor=b.land_actor;self.assertEqual(b.copy_ordinals['land0'],0);self.assertEqual(b.copy_ordinals[b.land_second],1);self.assertFalse(b.tapped['land0']);self.assertTrue(b.tapped[b.land_second]);self.assertTrue(any(s[0]=='play_land' for s in b.steps));self.assertTrue(any(s[0]=='cast' and s[1]=='ramp' for s in b.steps))

if __name__=='__main__':unittest.main()
