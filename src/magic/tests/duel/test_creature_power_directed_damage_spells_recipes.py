"""Self-contained ordinary discovery of exact records, real cost/target/damage controls."""
from pathlib import Path
from copy import deepcopy
import json,sys,unittest
S=Path(__file__).resolve().parent;R=next(p for p in S.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(S),str(R/'src/magic/tests/duel')]
import creature_power_directed_damage_spells_recipes as m
ROWS=ORACLE=None
def setUpModule():
 global ROWS,ORACLE
 from generate_cases import registry
 ROWS={r['name']:r for r in registry() if r['kind']!='internal'};ORACLE=json.loads((R/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];m.validate_witnesses(ORACLE,ROWS)
def board(c):
 n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==c);b=m.Board(c,n,(m.CONTROLS[c] if c in m.CONTROLS else m.FOLLOWER_CONTROLS[c])[:-2],0,ROWS,ORACLE);b.run();return b
class DirectedDamageGuards(unittest.TestCase):
 def test_only_six_released_pilots_whole_normal_records(self):
  self.assertEqual(set(m.MODES),{10071,13702,11411,15049,16457,15095,18657});self.assertEqual(len(m.profiles()['sources']),7)
  for n,p in m.profiles()['sources'].items():self.assertEqual(p,dict(oracle=ORACLE[n],registry=ROWS[n]));self.assertEqual(p['oracle']['layout'],'normal')
 def test_whole_oracle_damage_source_and_rider_mutation_rejected(self):
  for c in m.MODES:
   n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==c);o=deepcopy(ORACLE[n]);o['oracle_text']=o['oracle_text'].replace('Target creature you control',n).replace('target creature you control',n)
   with self.assertRaises(ValueError):m.classify(o,c)
 def test_witness_full_oracle_registry_pin(self):
  for n in ('Grizzly Bears','Armored Cancrix','Air Elemental','Siege Mastodon','Hill Giant'):
   rs=deepcopy(ROWS);rs[n]['csvid']=-1
   with self.assertRaises(ValueError):m.validate_witnesses(ORACLE,rs)
 def test_duplicate_or_unknown_variant_source_swap_rejected(self):
  o=ORACLE["Soul's Fire"];d=dict(family=m.FAMILY,version=2,params=m.classify(o,m.FIRE),oracle_text=o['oracle_text'],variants=['creature_survivor_0']*2)
  with self.assertRaises(ValueError):m.spec(d,o)
  with self.assertRaises(ValueError):m.classify(ORACLE['Tail Slash'],m.FIRE)
 def test_paid_spell_has_real_source_then_recipient_order(self):
  for c in m.MODES:
   b=board(c);self.assertEqual([x[1] for x in b.steps if x[0]=='choose_target'],['dealer'] if c==m.IGNITION else ['dealer','victim']);self.assertEqual([x[1] for x in b.steps if x[0]=='cast'],['source']);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.wallet,[m.ZERO,m.ZERO])
 def test_default_both_seat_pools_are_cleared_before_actual_costs(self):
  for c in m.MODES:
   b=board(c);self.assertTrue(all(('set_mana','','','',p,0,0,0,k) in b.steps[:16] for p in (0,1) for k in range(6)))
 def test_one_way_current_creature_power_damage_and_survivors(self):
  for c in m.MODES:
   b=board(c);self.assertEqual(b.damage['dealer'],0);self.assertEqual(b.damage['victim'],2);self.assertEqual(b.objects['dealer']['zone'],'battlefield');self.assertEqual(b.objects['victim']['zone'],'battlefield');self.assertEqual(b.stats('dealer')[0],2)
 def test_wing_control_uses_actual_printed_flying_survivor(self):
  b=board(m.WING);self.assertEqual(b.objects['victim']['name'],'Air Elemental');self.assertIn('Flying',ORACLE['Air Elemental']['keywords']);self.assertEqual(b.stats('victim'),(4,4));self.assertEqual(b.damage['victim'],2)
 def test_ignition_group_untargeted_source_exclusion_and_own_life(self):
  b=board(m.IGNITION);self.assertEqual(b.damage,{'dealer':0,'victim':2,'friendly':2});self.assertEqual(b.life,[20,18]);self.assertEqual(b.objects['artifact']['zone'],'battlefield');self.assertEqual([x[1] for x in b.steps if x[0]=='choose_target'],['dealer'])
 def test_nature_actual_mature_vigilance_attack_and_noncombat_no_trample_claim(self):
  b=board(m.WAY);self.assertEqual([x[5] for x in b.steps if x[0]=='attack'],[1]);self.assertEqual(b.tapped['dealer'],0);self.assertEqual(b.life,[20,18]);self.assertTrue(any(x[0]=='end_combat' for x in b.steps));self.assertFalse(any(x[0]=='block' for x in b.steps));self.assertIn('Trample',m.GAPS[m.WAY][-1])
 def test_no_fake_settlement_generic_probe_or_injected_damage(self):
  for c in m.MODES:
   a=board(c);b=board(c);self.assertEqual((a.setup,a.steps),(b.setup,b.steps));self.assertFalse(any(x[0] in ('set_counter','set_life','set_poison','set_energy','can_target_creature','bind_internal_effect','choose_mode') for x in a.steps));self.assertFalse(any(o['name']=='Shock' for o in a.objects.values()))
 def test_successful_sorceries_are_on_actual_own_main_turn(self):
  for c in m.MODES:
   b=board(c);turn=0
   for x in b.steps:
    if x[0]=='turn':turn=x[4]
    if x[0]=='advance_turn':turn=1-turn
    if x[0]=='cast' and x[5]==1 and 'Sorcery' in ORACLE[b.objects[x[1]]['name']]['type_line']:self.assertEqual(turn,b.owner)
 def test_full_catalog_mirrored_except_explicit_human_own_only_hammer(self):
  self.assertEqual(sum(len(v) for c,x in m.MODES.items() if c in m.PILOT_IDS for v in x.values()),175)
  for c,v in ((c,m.MODES[c]) for c in m.PILOT_IDS):self.assertEqual(tuple(x for x in v[0] if x!='own_only'),v[1]);self.assertIn('replay',v[0]);self.assertIn('no_owned',v[0])
  self.assertIn('own_only',m.MODES[m.HAMMER][0]);self.assertNotIn('own_only',m.MODES[m.HAMMER][1])
 def test_all_matrix_serialization_is_deterministic_and_ordinary_casts_on_valid_turns(self):
  for c in m.MODES:
   n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==c)
   for v in m.variants({'csvid':c}):
    mode,seat=v.rsplit('_',1);args=(c,n,mode,int(seat),ROWS,ORACLE);a=m.Board(*args);a.run();b=m.Board(*args);b.run();self.assertEqual((a.setup,a.steps),(b.setup,b.steps));turn=int(seat)
    for x in a.steps:
     if x[0]=='capture':captured_turn=turn
     if x[0]=='restore':turn=captured_turn
     if x[0]=='turn':turn=x[4]
     if x[0]=='advance_turn':turn=1-turn
     if x[0] in ('cast','cast_response') and x[5]==1 and any(t in ORACLE[a.objects[x[1]]['name']]['type_line'] for t in ('Creature','Enchantment','Artifact','Sorcery','Planeswalker')):self.assertEqual(turn,a.owners[x[1]],(c,v,x))
     self.assertNotIn(x[0],('set_life','set_counter','set_energy','set_poison','can_target_creature','bind_internal_effect','choose_mode'))
 def test_actual_lifelink_and_deathtouch_attribution_have_independent_receipts(self):
  for c in m.PILOT_IDS:
   n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==c);b=m.Board(c,n,'lifelink',0,ROWS,ORACLE);b.run();self.assertEqual(b.life[0],26 if c==m.IGNITION else 22);self.assertEqual(b.objects['dealer']['name'],'Child of Night');d=m.Board(c,n,'deathtouch',0,ROWS,ORACLE);d.run();self.assertEqual(d.objects['victim']['zone'],'graveyard');self.assertEqual(d.objects['dealer']['zone'],'battlefield');self.assertEqual(d.damage['dealer'],0)
 def test_protection_checks_legal_spell_color_but_prevents_real_dealer_color(self):
  for c in m.PILOT_IDS:
   n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==c);b=m.Board(c,n,'protection_from_dealer',0,ROWS,ORACLE);b.run();self.assertEqual(b.damage['victim'],0);self.assertEqual(b.objects['victim']['zone'],'battlefield');self.assertEqual(b.objects['victim']['name'],'Voice of Law' if c in (m.WING,m.WAY) else 'Spectral Lynx')
 def test_soul_planeswalker_is_really_paid_then_damaged_not_seeded_loyalty(self):
  b=m.Board(m.FIRE,"Soul's Fire",'planeswalker',0,ROWS,ORACLE);b.run();self.assertEqual([x[1] for x in b.steps if x[0]=='cast'],['victim','source']);self.assertEqual(b.objects['victim']['name'],'Jace Beleren');self.assertEqual(b.loyalty['victim'],1);self.assertTrue(any(x[0]=='assert_counter' and x[1]=='victim' and x[3]=='loyalty' and x[5]==3 for x in b.steps));self.assertFalse(any(x[0]=='set_counter' for x in b.steps))
 def test_nature_real_blocked_trample_and_cleanup_vigilance_expiry(self):
  a=m.Board(m.WAY,"Nature's Way",'trample_block',0,ROWS,ORACLE);a.run();self.assertEqual(a.damage['blocker'],1);self.assertEqual(a.life,[20,19]);self.assertEqual(a.tapped['dealer'],0);self.assertEqual(a.damage['dealer'],0)
  b=m.Board(m.WAY,"Nature's Way",'expiry',0,ROWS,ORACLE);b.run();self.assertEqual(b.damage['blocker'],2);self.assertEqual(b.life,[20,20]);self.assertEqual(b.tapped['dealer'],1);self.assertFalse(b.nature_granted);self.assertEqual([x[5] for x in b.steps if x[0]=='block'],[1])
 def test_partial_target_loss_retains_nature_keyword_but_source_loss_stops_it(self):
  a=m.Board(m.WAY,"Nature's Way",'victim_bounced',0,ROWS,ORACLE);a.run();self.assertEqual(a.objects['victim']['zone'],'hand');self.assertEqual(a.life,[20,18]);self.assertEqual(a.tapped['dealer'],0)
  b=m.Board(m.WAY,"Nature's Way",'source_bounced',0,ROWS,ORACLE);b.run();self.assertEqual(b.objects['dealer']['zone'],'hand');self.assertFalse(b.nature_granted);self.assertEqual(b.life,[20,20])
 def test_offturn_parent_uses_real_stack_two_then_full_response_drain(self):
  b=m.Board(m.FIRE,"Soul's Fire",'offturn_response',0,ROWS,ORACLE);b.run();self.assertEqual(b.objects['parent']['zone'],'battlefield');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.damage['victim'],2);self.assertTrue(any(x[0]=='assert_stack' and x[5]==2 for x in b.steps));self.assertEqual([x[1] for x in b.steps if x[0]=='cast_response'],['source'])
 def test_exact_alias_follower_keeps_printed_green_sorcery_fee(self):
  b=board(m.INSTINCT);self.assertEqual(b.cost('source'),[1,0,0,1,0,0]);self.assertEqual(ORACLE['Aggressive Instinct']['type_line'],'Sorcery');self.assertEqual([x[1] for x in b.steps if x[0]=='choose_target'],['dealer','victim']);self.assertEqual(b.damage,{'dealer':0,'victim':2});self.assertEqual(b.wallet,[m.ZERO,m.ZERO]);self.assertEqual(ROWS['Aggressive Instinct']['handler'],ROWS['Tail Slash']['handler'])
 def test_follower_complete_mirrored_catalog_holds_offturn_sorcery_intent(self):
  self.assertEqual(sum(len(v) for v in m.FOLLOWER_MODES[m.INSTINCT].values()),28);self.assertEqual(m.FOLLOWER_MODES[m.INSTINCT][0],m.FOLLOWER_MODES[m.INSTINCT][1]);self.assertNotIn('offturn_response',m.FOLLOWER_MATRIX)
 def test_green_alias_protection_uses_red_dealer_and_legally_targetable_pro_red(self):
  b=m.Board(m.INSTINCT,'Aggressive Instinct','protection_from_dealer',0,ROWS,ORACLE);b.run();self.assertEqual(b.objects['dealer']['name'],'Hill Giant');self.assertEqual(b.objects['victim']['name'],'Voice of Law');self.assertEqual(b.damage['victim'],0);self.assertEqual(b.objects['victim']['zone'],'battlefield');self.assertEqual(ORACLE['Aggressive Instinct']['colors'],['G']);self.assertEqual(ORACLE['Hill Giant']['colors'],['R'])
 def test_alias_source_loss_and_enemy_hexproof_assert_actual_zero_damage(self):
  for mode in ('source_bounced','recipient_hexproof'):
   b=m.Board(m.INSTINCT,'Aggressive Instinct',mode,0,ROWS,ORACLE);b.run();self.assertTrue(any(x[0]=='assert_card' and x[1]=='victim' and x[3]=='damage' and x[5]==0 for x in b.steps));self.assertEqual(b.objects['victim']['zone'],'battlefield')
 def test_alias_lifelink_deathtouch_and_replay_keep_actual_source_attributes(self):
  a=m.Board(m.INSTINCT,'Aggressive Instinct','lifelink',0,ROWS,ORACLE);a.run();self.assertEqual(a.life,[22,20]);d=m.Board(m.INSTINCT,'Aggressive Instinct','deathtouch',0,ROWS,ORACLE);d.run();self.assertEqual(d.objects['victim']['zone'],'graveyard');r=m.Board(m.INSTINCT,'Aggressive Instinct','replay',0,ROWS,ORACLE);r.run();self.assertEqual([x[0] for x in r.steps].count('restore'),1)
