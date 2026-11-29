"""Self-contained normal unittest discovery; source/witness records are pinned."""
from pathlib import Path
from copy import deepcopy
import sys,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import splice_arcane_spell_payments_recipes as m
class SpliceContracts(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  p=m.profiles();cls.oracle={n:v['oracle'] for n,v in (p['sources']|p['witnesses']).items()};cls.rows={n:v['registry'] for n,v in (p['sources']|p['witnesses']).items()};cls.rows.update({n:v['registry'] for n,v in p['runtime_tokens'].items()});cls.names={r['csvid']:n for n,r in cls.rows.items()}
 def board(self,c,mode='splice',p=0):return m.trial(c,self.names[c],mode+'_'+str(p),self.rows,self.oracle)
 def test_whole_record_and_strict_versions(self):
  for n,p in m.profiles()['sources'].items():
   cid=p['registry']['csvid'];s=m.classify(p['oracle'],cid);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=p['oracle']['oracle_text'],variants=m.variants(s));m.spec(d,p['oracle'])
   for v in (True,2.0,'2'):
    with self.assertRaises(ValueError):m.spec(dict(d,version=v),p['oracle'])
   for field in ('mana_cost','oracle_text','keywords','colors'):
    bad=deepcopy(p['oracle']);bad[field]=['bad'] if field in ('keywords','colors') else 'changed'
    with self.assertRaises(ValueError):m.classify(bad,cid)
 def test_bindings_scope_and_AI_positive_hold(self):
  m.validate_witnesses(self.oracle,self.rows);self.assertEqual(sum(len(m.variants(dict(csvid=c))) for c in sorted(m.PILOT_IDS)),55)
  for c in m.SOURCES:
   v=m.variants(dict(csvid=c));self.assertIn('normal_1',v);self.assertNotIn('splice_1',v)
   with self.assertRaises(ValueError):m.require_variants(dict(csvid=c),v+['splice_1'])
  bad=deepcopy(self.rows);bad['Elemental']['csvid']+=1
  with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,bad)
 def test_real_human_menu_and_retained_card_carrier_context(self):
  for c in m.SOURCES:
   b=self.board(c);self.assertEqual(b.objects['source']['zone'],'hand');self.assertEqual(b.objects['carrier']['zone'],'graveyard');self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[1,1]);self.assertTrue(any(s[0]=='cast' and s[1]=='carrier' for s in b.steps));self.assertFalse(any(s[0]=='cast' and s[1]=='source' for s in b.steps));self.assertTrue(all(s[5]==0 for s in b.steps if s[0]=='assert_unused_choices'))
 def test_normal_casts_have_no_unoffered_splice_plan(self):
  for c in m.SOURCES:
   for p in (0,1):
    b=self.board(c,'normal',p);self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps));self.assertFalse(b.spliced);self.assertTrue(any(s[0]=='cast' and s[1]=='source' for s in b.steps))
 def test_mana_costs_are_independent_and_missing_is_not_zero(self):
  expected={m.BREATH:([0,0,0,0,0,1],[0,0,0,0,0,1]),m.VORTEX:([1,0,1,0,0,0],[3,0,1,0,0,0]),m.EVER:(None,[1,0,1,0,0,0]),m.RAY:([1,0,0,0,1,0],[1,0,0,0,1,0]),m.GORYO:([1,1,0,0,0,0],[2,1,0,0,0,0]),m.WHISPER:([1,2,0,0,0,0],[0]*6),m.BREACH:([4,0,0,0,1,0],[2,0,0,0,2,0]),m.TORRENT:([3,0,0,0,1,0],[0]*6)}
  for c,pair in expected.items():s=m.classify(self.oracle[self.names[c]],c);self.assertEqual((s['normal_payment'],s['splice_payment']),pair)
  for p in (0,1):
   b=self.board(m.EVER,'normal',p);self.assertEqual(b.objects['source']['zone'],'hand');self.assertTrue(any(s[0]=='cast' and s[5]==0 for s in b.steps));self.assertFalse(any(s[0]=='announce_spell' for s in b.steps))
 def test_decline_uses_actual_done_and_retains_extra_mana(self):
  for c in m.SOURCES:
   b=self.board(c,'decline');self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[0]);self.assertEqual(b.objects['source']['zone'],'hand');self.assertEqual(len(b.library[0]),5);self.assertEqual(b.pools[0],m.classify(self.oracle[self.names[c]],c)['splice_payment'])
 def test_countered_carrier_suppresses_all_effects_without_refunding(self):
  for c in m.SOURCES:
   b=self.board(c,'counter');self.assertEqual(b.objects['source']['zone'],'hand');self.assertEqual(b.objects['carrier']['zone'],'graveyard');self.assertEqual(b.objects['counter']['zone'],'graveyard');self.assertEqual(len(b.library[0]),6);self.assertTrue(any(s[0]=='resolve_response' for s in b.steps));self.assertFalse(any(s[0]=='choose_color' for s in b.steps))
 def test_real_exile_four_cost_and_typed_short_offer(self):
  b=self.board(m.WHISPER);self.assertEqual(len(b.cost_refs),4);self.assertTrue(all(b.objects[r]['zone']=='exile' for r in b.cost_refs));self.assertEqual(b.objects['target']['zone'],'graveyard')
  b=self.board(m.WHISPER,'counter');self.assertTrue(all(b.objects[r]['zone']=='exile' for r in b.cost_refs));self.assertEqual(b.objects['target']['zone'],'battlefield')
  b=self.board(m.WHISPER,'short_cost');self.assertFalse(b.accepted);self.assertTrue(all(b.objects[r]['zone']=='graveyard' for r in b.cost_refs));self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps));self.assertEqual(b.objects['foreign_cost']['zone'],'graveyard')
  b=self.board(m.WHISPER,'no_swamp');self.assertEqual(b.objects['swamp']['player'],1);self.assertEqual(b.objects['target']['zone'],'battlefield');self.assertTrue(all(b.objects[r]['zone']=='exile' for r in b.cost_refs))
 def test_actual_tapped_nonbasic_Mountain_sacrifice_and_owner(self):
  b=self.board(m.TORRENT,'nonbasic');self.assertTrue(any(s[0]=='activate' and s[1]=='icy' for s in b.steps));self.assertEqual(b.objects['cost0']['name'],'Volcanic Island');self.assertEqual(b.objects['cost0']['zone'],'graveyard');self.assertEqual(b.objects['cost0']['player'],1);self.assertTrue(b.tapped['cost0']);self.assertEqual(b.damage['target'],4)
  b=self.board(m.TORRENT,'short_cost');self.assertEqual(b.objects['cost1']['name'],'Forest');self.assertTrue(all(b.objects[r]['zone']=='battlefield' for r in b.cost_refs));self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps));self.assertEqual(b.objects['foreign_cost']['zone'],'battlefield')
 def test_blue_carrier_red_text_and_any_target_damage(self):
  b=self.board(m.RAY,'carrier_color');self.assertEqual(b.objects['target']['name'],'Silver Knight');self.assertEqual(b.objects['target']['zone'],'graveyard');self.assertEqual(b.damage['target'],2);self.assertEqual(len(b.library[0]),5)
  b=self.board(m.RAY,'walker');self.assertEqual(b.loyalty['target'],1)
  b=self.board(m.RAY,'normal');self.assertEqual(b.life[1],18)
 def test_protection_has_real_global_damage_and_real_expiry(self):
  b=self.board(m.BREATH);self.assertTrue(b.protected);self.assertEqual(b.damage['target'],0);self.assertEqual(b.life,[18,18]);self.assertEqual(b.objects['unprotected']['zone'],'graveyard');self.assertTrue(any(s[0]=='choose_color' and s[5]==4 for s in b.steps))
  b=self.board(m.BREATH,'expiry');self.assertFalse(b.protected);self.assertEqual(b.damage['target'],2);self.assertTrue(any(s[0]=='upkeep_step' for s in b.steps))
 def test_whole_carrier_all_targets_invalid_never_draws(self):
  for c in (m.VORTEX,m.RAY):
   b=self.board(c,'fizzle');self.assertEqual(len(b.library[0]),6);self.assertEqual(b.objects['target']['zone'],'hand');self.assertEqual(b.objects['source']['zone'],'hand');self.assertEqual(b.objects['bounce']['zone'],'graveyard')
 def test_actual_reanimate_or_put_haste_and_distinct_next_end(self):
  for c in (m.GORYO,m.BREACH):
   b=self.board(c);self.assertTrue(any(s[0]=='bind_permanent_copy' and s[1]=='target' for s in b.steps));self.assertTrue(any(s[0]=='attack' and s[1]=='target' and s[5]==1 for s in b.steps));self.assertTrue(any(s[0]=='advance_turn' for s in b.steps));self.assertEqual(b.objects['target']['zone'],'exile' if c==m.GORYO else 'graveyard')
  b=self.board(m.GORYO,'departure');self.assertEqual(b.objects['target']['zone'],'hand')
  b=self.board(m.BREACH,'indestructible');self.assertEqual(b.objects['target']['name'],'Darksteel Myr');self.assertEqual(b.objects['target']['zone'],'graveyard');self.assertEqual(b.life,[20,20])
  b=self.board(m.BREACH,'put_decline');self.assertEqual(b.objects['target']['zone'],'hand');self.assertTrue(any(s[0]=='choose_zone' and s[5]==-1 for s in b.steps))
 def test_real_paid_put_not_cast_observer_and_nonarcane_control(self):
  b=self.board(m.BREACH);self.assertEqual(b.objects['observer']['zone'],'battlefield');self.assertTrue(any(s[0]=='cast' and s[1]=='observer' for s in b.steps));self.assertFalse(any(s[0]=='cast' and s[1]=='target' for s in b.steps));self.assertEqual(len(b.library[0]),5)
  b=self.board(m.EVER,'nonarcane');self.assertEqual(b.objects['carrier']['name'],'Ancestral Recall');self.assertEqual(len(b.library[0]),3);self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps))
 def test_pending_source_card_and_actual_replay_no_injected_state(self):
  for c in m.SOURCES:
   b=self.board(c);self.assertEqual(b.steps[0][0],'capture');self.assertEqual(b.steps[-1][0],'assert_recorded_state');self.assertFalse({s[0] for s in b.steps}&{'set_tapped','set_life','add_counter','reset_death_history'});self.assertTrue(any(s[0]=='assert_card' and s[1]=='source' and s[3]=='in_hand' and s[5]==1 for s in b.steps));self.assertTrue(any(s[0]=='assert_card' and s[1]=='carrier' and s[3]=='in_hand' and s[5]==0 for s in b.steps))
 def test_independently_pinned_stat_baseline_and_exact_follower_fees(self):
  self.assertEqual((self.oracle['Armored Cancrix']['power'],self.oracle['Armored Cancrix']['toughness']),('2','5'));self.assertEqual(set(m.SOURCES)-m.PILOT_IDS,{7286,7394})
  a=m.classify(self.oracle[self.names[m.MIGHT]],m.MIGHT);b=m.classify(self.oracle[self.names[m.INVERSION]],m.INVERSION);self.assertEqual(a['normal_payment'],[0,0,0,1,0,0]);self.assertEqual(a['splice_payment'],[0,0,0,1,0,0]);self.assertEqual(b['normal_payment'],[2,0,0,0,1,0]);self.assertEqual(b['splice_payment'],[1,0,0,0,1,0])
  for c in (m.MIGHT,m.INVERSION):self.assertEqual(len(m.variants(dict(csvid=c))),9);self.assertNotIn('splice_1',m.variants(dict(csvid=c)))
 def test_real_stat_effect_owner_scope_and_paid_layering(self):
  a=self.board(m.MIGHT);b=self.board(m.INVERSION);self.assertEqual(a.pump,{'target':(2,2)});self.assertTrue(b.swapped)
  self.assertTrue(any(s[0]=='assert_card' and s[1]=='target' and s[3]=='power' and s[5]==4 for s in a.steps));self.assertTrue(any(s[0]=='assert_card' and s[1]=='target' and s[3]=='toughness' and s[5]==7 for s in a.steps));self.assertTrue(any(s[0]=='assert_card' and s[1]=='target' and s[3]=='power' and s[5]==5 for s in b.steps));self.assertTrue(any(s[0]=='assert_card' and s[1]=='target' and s[3]=='toughness' and s[5]==2 for s in b.steps))
  for c in (m.MIGHT,m.INVERSION):
   b=self.board(c,'foe_target');self.assertEqual(b.objects['target']['player'],1);self.assertTrue(any(s[0]=='choose_target' and s[1]=='target' and s[4]==0 for s in b.steps));b=self.board(c,'layer');self.assertTrue(any(s[0]=='cast' and s[1]=='growth' for s in b.steps));self.assertEqual(b.objects['growth']['zone'],'graveyard');b=self.board(c,'expiry');self.assertFalse(b.swapped);self.assertEqual(b.pump,{})
 def test_real_simultaneous_combat_uses_printed_two_five(self):
  a=self.board(m.MIGHT,'combat');b=self.board(m.INVERSION,'combat');self.assertEqual(a.objects['target']['zone'],'battlefield');self.assertEqual(a.damage['target'],2);self.assertEqual(a.objects['blocker']['zone'],'graveyard');self.assertEqual(b.objects['target']['zone'],'graveyard');self.assertEqual(b.objects['blocker']['zone'],'graveyard');self.assertEqual(a.life,[20,20]);self.assertEqual(b.life,[20,20]);self.assertTrue(any(s[0]=='combat_damage' for s in a.steps));self.assertTrue(any(s[0]=='block' and s[5]==1 for s in b.steps))
if __name__=='__main__':unittest.main()
