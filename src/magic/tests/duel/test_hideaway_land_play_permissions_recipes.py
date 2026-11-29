"""Ordinary self-contained discovery guards for five paid Hideaway controls."""
from pathlib import Path
from copy import deepcopy
import json,sys,unittest
STAGE=Path(__file__).resolve().parent;ROOT=next(p for p in STAGE.parents if (p/'src/magic/tests/duel/generate_cases.py').exists());sys.path[:0]=[str(STAGE),str(ROOT/'src/magic/tests/duel')]
import hideaway_land_play_permissions_recipes as m
ROWS=ORACLE=None
def setUpModule():
 global ROWS,ORACLE
 from generate_cases import registry
 ROWS={r['name']:r for r in registry() if r['kind']!='internal'};ORACLE=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];m.validate_witnesses(ORACLE,ROWS)
def board(c):
 n=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==c);b=m.Board(c,n,'free_creature',0,ROWS,ORACLE);b.run();return b
class HideawayControlGuards(unittest.TestCase):
 def test_exact_five_whole_normal_records(self):
  self.assertEqual(set(m.CONTROLS),{9174,9215,9255,9267,9312})
  for n,p in m.profiles()['sources'].items():self.assertEqual(p,dict(oracle=ORACLE[n],registry=ROWS[n]));self.assertEqual(p['oracle']['layout'],'normal');self.assertEqual(p['oracle']['type_line'],'Land');self.assertIn('random order',p['oracle']['oracle_text'])
 def test_whole_record_guard_and_explicit_variant(self):
  for c in m.CONTROLS:
   b=board(c);o=deepcopy(ORACLE[b.name]);o['oracle_text']=o['oracle_text'].replace('random order','any order')
   with self.assertRaises(ValueError):m.classify(o,c)
   o=ORACLE[b.name];d=dict(family=m.FAMILY,version=2,params=m.classify(o,c),oracle_text=o['oracle_text'],variants=['free_creature_1'])
   with self.assertRaises(ValueError):m.spec(d,o)
 def test_exact_paid_ready_witness_guard(self):
  rows=deepcopy(ROWS);rows['Unbender Tine']['handler']='card_dummy'
  with self.assertRaises(ValueError):m.validate_witnesses(ORACLE,rows)
 def test_deterministic_no_fabricated_effect_or_history(self):
  for c in m.CONTROLS:
   a,b=board(c),board(c);self.assertEqual((a.setup,a.steps),(b.setup,b.steps));self.assertFalse(any(s[0] in ('set_life','set_counter','spawn_token','bind_internal_effect','turn_history','can_activate','require_can_activate','can_cast','require_can_cast') for s in a.steps));self.assertEqual(sum(s[0]=='turn' for s in a.steps),1);self.assertFalse(any(s[0] in ('cleanup','advance_turn','advance_scheduled_turn','draw_step','upkeep_step') for s in a.steps))
 def test_initial_wallets_clear_and_land_actually_played(self):
  for c in m.CONTROLS:
   b=board(c);i=next(i for i,s in enumerate(b.steps) if s[0]=='play_land');self.assertEqual(sum(s[0]=='play_land' and s[1]=='source' for s in b.steps),1);self.assertFalse(any(s[0]=='cast' and s[1]=='source' for s in b.steps));self.assertEqual(b.cost('source'),[0]*6)
   for p in (0,1):
    for color in range(6):self.assertIn(('set_mana','','','',p,0,0,0,color),b.steps[:i])
 def test_actual_etb_top4_selection_and_homogeneous_bottom(self):
  for c in m.CONTROLS:
   b=board(c);initial=[s for s in b.setup if s[1]==0 and s[2]==2];self.assertEqual([s[3] for s in initial],[ROWS['Hill Giant']['csvid']]+[ROWS['Forest']['csvid']]*3);i=next(i for i,s in enumerate(b.steps) if s[0]=='play_land');self.assertEqual([s[5] for s in b.steps[:i] if s[0]=='choose_zone'],[0,0,0]);self.assertEqual(len(b.library[0]),3)
 def test_entry_tapped_then_paid_tine_actual_tap_and_untap(self):
  for c in m.CONTROLS:
   b=board(c);self.assertEqual(b.cost('ready'),[2,0,1,0,0,1]);self.assertEqual(sum(s[0]=='cast' and s[1]=='ready' for s in b.steps),1);self.assertEqual([s[1] for s in b.steps if s[0]=='choose_target'],['source']);self.assertIn(('require_card','source','','tapped',0,1,0,0,0),b.steps);self.assertIn(('require_card','ready','','tapped',0,1,0,0,0),b.steps);self.assertIn(('require_card','source','','tapped',0,0,0,0,0),b.steps)
 def test_real_named_play_mode_and_exact_colored_fee(self):
  for c,color in m.COLOR.items():
   b=board(c);i=next(i for i,s in enumerate(b.steps) if s[0]=='choose_activation_mode');self.assertEqual(b.steps[i][3],'Play the exiled card');self.assertEqual(b.steps[i][8],color);self.assertEqual(b.steps[i+1][:2],('activate','source'));self.assertEqual(b.steps[i+2],('require_activation_mode','','','',0,1,0,0,0));self.assertEqual([s[5] for s in b.steps[i:] if s[0]=='choose_zone'],[0]);self.assertEqual(b.wallet,[[0]*6,[0]*6])
 def test_free_real_creature_rebound_no_direct_exile_cast_api(self):
  for c in m.CONTROLS:
   b=board(c);self.assertEqual(b.objects['hidden']['zone'],'battlefield');self.assertEqual(b.objects['hidden']['player'],0);self.assertTrue(any(s[0]=='bind_permanent' and s[1]=='hidden' and s[5]==ROWS['Hill Giant']['csvid'] for s in b.steps));self.assertFalse(any(s[0]=='cast' and s[1]=='hidden' for s in b.steps));self.assertEqual(b.steps[-1],('assert_stack','','','',0,0,0,0,0))
 def test_hollow_actual_hands_empty(self):
  b=board(m.HOLLOW);self.assertFalse(any(o['zone']=='hand' for o in b.objects.values()));self.assertTrue(all(('assert_zone','','','',p,0,0,0,0) in b.steps for p in (0,1)))
 def test_bridge_printed_total_power_ten(self):
  b=board(m.BRIDGE);self.assertEqual(sum(int(ORACLE[b.objects[r]['name']]['power']) for r in ('power6','power2a','power2b')),10);self.assertTrue(all(b.objects[r]['player']==0 for r in ('power6','power2a','power2b')))
 def test_isle_real_library_sizes_after_exile(self):
  b=board(m.ISLE);self.assertEqual([len(x) for x in b.library],[3,4]);self.assertIn(('assert_zone','','','',0,3,2,0,0),b.steps)
 def test_knoll_actual_three_paid_damage_spells_seven(self):
  b=board(m.KNOLL);self.assertEqual([s[1] for s in b.steps if s[0]=='cast' and s[1]!='ready'],['bolt','shock0','shock1']);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_player'],[1,1,1]);self.assertEqual(b.life,[20,13]);self.assertEqual([b.objects[r]['zone'] for r in ('bolt','shock0','shock1')],['graveyard']*3)
 def test_heights_three_real_distinct_attackers_settled(self):
  b=board(m.HEIGHTS);self.assertEqual([s[1] for s in b.steps if s[0]=='attack'],['attacker0','attacker1','attacker2']);self.assertEqual(b.life,[20,17]);self.assertEqual(sum(s[0]=='combat_damage' for s in b.steps),1);self.assertEqual(sum(s[0]=='end_combat' for s in b.steps),1);self.assertTrue(all(b.tapped[f'attacker{i}']==1 for i in range(3)))

def variant(c,k,p=0):
 n=next(n for n,x in m.profiles()['sources'].items() if x['registry']['csvid']==c);b=m.Board(c,n,k,p,ROWS,ORACLE);b.run();return b
class HideawayMatrixGuards(unittest.TestCase):
 def test_exact110_deterministic_real_cases_and_AI_holds(self):
  self.assertEqual(sum(len(m.variants({'csvid':c})) for c in m.CONTROLS),110)
  for c in m.CONTROLS:
   self.assertNotIn('free_creature',m.MODES[c][1]);self.assertNotIn('decline',m.MODES[c][1])
   for p in (0,1):
    for k in m.MODES[c][p]:
     a,b=variant(c,k,p),variant(c,k,p);self.assertEqual((a.setup,a.steps),(b.setup,b.steps));self.assertFalse(any(s[0] in ('set_life','set_counter','spawn_token','bind_internal_effect','require_can_activate','can_activate') for s in a.steps));self.assertEqual([x for x in a.steps if x[0]=='assert_stack'][-1],('assert_stack','','','',0,0,0,0,0))
 def test_false_and_gained_preserve_legal_paid_mode_before_resolution_intents(self):
  for c in m.CONTROLS:
   for p in (0,1):
    b=variant(c,'condition_false',p);i=next(i for i,s in enumerate(b.steps) if s[0]=='choose_activation_mode');self.assertEqual(b.steps[i+1][5],1);self.assertEqual(b.steps[i+2][0],'require_activation_mode');self.assertEqual(b.steps[i+2][5],1);self.assertFalse(any(s[0]=='choose_zone' for s in b.steps[i+3:]));self.assertEqual(b.objects['hidden']['zone'],'exile')
  for c in (m.HOLLOW,m.BRIDGE,m.ISLE,m.KNOLL):
   b=variant(c,'condition_gained');i=next(i for i,s in enumerate(b.steps) if s[0]=='require_activation_mode');self.assertTrue(any(s[0]=='choose_priority' and s[1]=='change' for s in b.steps[i+1:]));self.assertEqual(b.objects['hidden']['zone'],'battlefield')
 def test_condition_physical_false_and_gained_ledgers(self):
  self.assertEqual(variant(m.HOLLOW,'condition_false').objects['extra']['zone'],'hand');self.assertEqual(variant(m.HOLLOW,'condition_gained').objects['extra']['zone'],'graveyard');self.assertEqual([len(x) for x in variant(m.ISLE,'condition_false').library],[21,21]);self.assertEqual([len(x) for x in variant(m.ISLE,'condition_gained').library],[19,21]);self.assertEqual(variant(m.KNOLL,'condition_false').life,[20,14]);self.assertEqual(variant(m.KNOLL,'condition_gained').life,[20,13]);self.assertEqual(variant(m.HEIGHTS,'condition_false').life,[20,18]);self.assertIn(('assert_card','power3','','power',0,6,0,0,0),variant(m.BRIDGE,'condition_gained').steps)
 def test_land_and_offturn_via_real_Atlas_without_fake_phase(self):
  for c in m.CONTROLS:
   b=variant(c,'free_land');self.assertTrue(any(s[0]=='activate' and s[1]=='atlas' for s in b.steps));self.assertFalse(any(s[0]=='play_land' and s[1]=='source' for s in b.steps));self.assertEqual(b.objects['hidden']['name'],'Forest');self.assertEqual(b.objects['hidden']['zone'],'battlefield')
   if c!=m.HOLLOW:self.assertTrue(any(s[0]=='play_land' and s[1]=='probe_land' and s[5]==0 for s in b.steps))
   for k in ('land_used','land_offturn'):
    b=variant(c,k);self.assertEqual(b.objects['hidden']['zone'],'exile')
   b=variant(c,'offturn');self.assertEqual(b.steps[0][4],1);self.assertFalse(any(s[0]=='turn' for s in b.steps[1:]));self.assertFalse(any(s[0]=='cast' and s[1]=='ready' for s in b.steps))
   if c==m.HEIGHTS:self.assertFalse(any(s[0]=='attack' for s in b.steps));self.assertEqual(b.objects['hidden']['zone'],'exile')
 def test_target_loss_priority_is_after_actual_free_card_target(self):
  for c in m.CONTROLS:
   b=variant(c,'target_lost');i=next(i for i,s in enumerate(b.steps) if s[0]=='require_activation_mode');tail=b.steps[i:];j=next(i for i,s in enumerate(tail) if s[0]=='choose_zone');self.assertEqual([s[0] for s in tail[j:j+4]],['choose_zone','choose_target','choose_priority','choose_target']);self.assertEqual(b.objects['victim']['zone'],'graveyard');self.assertEqual(b.objects['hidden']['zone'],'graveyard')
 def test_mana_retained_pools_decline_short_and_empty(self):
  for c,color in m.COLOR.items():
   self.assertEqual(variant(c,'mana').wallet[0][color],3);b=variant(c,'wrong_color_mana');self.assertEqual((b.wallet[0][0],b.wallet[0][color]),(1,1));b=variant(c,'decline');self.assertEqual([s[5] for s in b.steps if s[0]=='choose_zone'][-1],-1);self.assertEqual(b.objects['hidden']['zone'],'exile');self.assertEqual(len(variant(c,'short_library').library[0]),0);b=variant(c,'empty');self.assertNotIn('hidden',b.objects);self.assertFalse(any(s[0]=='choose_zone' for s in b.steps))
 def test_foreign_source_link_owner_rebind_and_real_kill(self):
  b=variant(m.ISLE,'foreign_link');self.assertEqual(next(s[1] for s in b.setup if s[0]=='source'),1);self.assertEqual(next(s[1] for s in b.setup if s[0]=='hidden'),1);self.assertEqual(b.owners['source'],1);self.assertEqual(b.objects['source']['player'],0);self.assertEqual((b.objects['hidden']['player'],b.objects['hidden']['zone']),(1,'graveyard'));self.assertTrue(any(s[0]=='bind_permanent' and s[1]=='source' and s[4]==0 for s in b.steps));self.assertTrue(any(s[0]=='activate' and s[1]=='owner_kill' for s in b.steps))
 def test_replay_real_entry_and_source_loss_inputs(self):
  for c in m.CONTROLS:
   b=variant(c,'replay');self.assertEqual([s[0] for s in b.steps if s[0] in ('capture','record_state','ai_roundtrip','restore','assert_recorded_state')],['capture','record_state','ai_roundtrip','restore','assert_recorded_state']);self.assertEqual(sum(s[0]=='play_land' and s[1]=='source' for s in b.steps),2);b=variant(c,'source_lost');self.assertEqual(b.objects['response']['name'],'Dwarven Blastminer');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['hidden']['zone'],'battlefield');self.assertEqual(b.wallet,[[0]*6,[0]*6])

class HideawayLinkedInputGuards(unittest.TestCase):
 def test_only_source_loss_uses_exact_original_card_or_actual_empty_notice(self):
  for c in m.CONTROLS:
   for p in (0,1):
    for k in m.MODES[c][p]:
     b=variant(c,k,p);special=[s for s in b.steps if s[0]=='choose_exiled_card_or_notice']
     self.assertEqual(len(special),int(k=='source_lost'))
     if special:
      self.assertEqual(special[0],('choose_exiled_card_or_notice','','No Card cards have been exiled by Air Elemental.','Card cards exiled by '+b.name,0,110,0,0,0))
      i=b.steps.index(special[0]);self.assertEqual(b.steps[i+1][0],'resolve');self.assertEqual(b.steps[i-1][:2],('choose_target','source'))
 def test_exact_production_schema_rejects_unqualified_input(self):
  from generate_cases import validate_exiled_card_or_notice
  valid=dict(op='choose_exiled_card_or_notice',player=0,value=110,zone_prompt='Card cards exiled by Howltooth Hollow',empty_notice='No Card cards have been exiled by Air Elemental.')
  validate_exiled_card_or_notice(valid,{110})
  for field,value in [('player',2),('value',-1),('empty_notice','Anything'),('zone_prompt','')]:
   bad=dict(valid);bad[field]=value
   with self.assertRaises(ValueError):validate_exiled_card_or_notice(bad,{110})
