"""Self-contained source-only Surge guards; no production build or engine execution."""
from pathlib import Path
from copy import deepcopy
import sys,unittest
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import surge_spell_history_payments_recipes as m
class SurgeSourceDraft(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  p=m.profiles();cls.o={n:v['oracle'] for n,v in (p['sources']|p['witnesses']).items()};cls.rows={n:v['registry'] for n,v in (p['sources']|p['witnesses']).items()};cls.names={r['csvid']:n for n,r in cls.rows.items()}
 def board(self,c):return m.trial(c,self.names[c],'surge_0',self.rows,self.o)
 def test_whole_records_and_strict_recipe_declarations(self):
  m.validate_witnesses(self.o,self.rows)
  for c in m.SOURCES:
   r=self.o[self.names[c]];s=m.classify(r,c);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=r['oracle_text'],variants=m.variants(s));m.spec(d,r)
   for v in (True,2.0,'2'):
    with self.assertRaises(ValueError):m.spec(dict(d,version=v),r)
   for k in ('oracle_text','mana_cost','type_line','keywords'):
    bad=deepcopy(r);bad[k]='drift' if isinstance(bad[k],str) else ['drift']
    with self.assertRaises(ValueError):m.classify(bad,c)
 def test_printed_normal_and_reduced_costs_and_X_multipliers(self):
  expected={m.ANALYSIS:('{3}{U}','{2}{U}',0,0),m.MEMBRANE:('{2}{U}','{U}',0,0),m.TITANS:('{X}{X}{R}','{X}{R}',2,1),m.FREERUNNER:('{3}{R}','{1}{R}',0,0),m.AVENGER:('{4}{U}','{2}{U}',0,0)}
  for c,v in expected.items():
   s=m.classify(self.o[self.names[c]],c);self.assertEqual((s['printed_cost'],s['surge_cost'],s['normal_x_count'],s['surge_x_count']),v)
 def test_paid_Shock_physically_precedes_all_Surge_sources(self):
  for c in m.SOURCES:
   b=self.board(c);casts=[(i,s) for i,s in enumerate(b.steps) if s[0]=='cast'];self.assertEqual([s[1] for i,s in casts],['history','source']);self.assertEqual(b.objects['history']['zone'],'graveyard');self.assertLess(next(i for i,s in enumerate(b.steps) if s[0]=='announce_spell' and s[1]=='history'),casts[1][0]);self.assertTrue(any(s[0]=='assert_life' and s[4]==1 and s[5]==18 for s in b.steps[:casts[1][0]]))
 def test_fixed_reduced_only_wallet_does_not_guess_unoffered_menu(self):
  for c in (m.ANALYSIS,m.MEMBRANE,m.FREERUNNER,m.AVENGER):
   b=self.board(c);self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps));pool=[[0]*6,[0]*6];fees={}
   for s in b.steps:
    if s[0]=='set_mana':pool[s[4]][s[8]]=s[5]
    elif s[0]=='cast':fees[s[1]]=list(pool[0])
   self.assertEqual(fees['history'],[0,0,0,0,1,0]);self.assertEqual(fees['source'],m.classify(self.o[self.names[c]],c)['surge_base'])
 def test_Fall_actual_dialog_X2_and_two_distinct_targets(self):
  b=self.board(m.TITANS);self.assertEqual([(s[0],s[1],s[5]) for s in b.steps if s[0] in ('choose_dialog','choose_x','choose_target')],[('choose_dialog','',0),('choose_x','',2),('choose_target','damage_target',0)]);self.assertEqual(b.life,[20,16]);self.assertEqual(b.objects['damage_target']['zone'],'graveyard');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.pools,[list(m.ZERO),list(m.ZERO)])
 def test_draw_two_known_physical_cards_and_owner(self):
  b=self.board(m.ANALYSIS);self.assertEqual([o['name'] for o in b.objects.values() if o['player']==0 and o['zone']=='hand'],['Forest','Island']);self.assertEqual([b.objects[r]['name'] for r in b.library[0]],['Mountain','Plains','Forest','Island','Mountain','Plains']);self.assertEqual(len(b.library[1]),8)
 def test_Aura_lock_uses_real_attacks_scheduled_turn_and_independent_untap(self):
  b=self.board(m.MEMBRANE);self.assertEqual([s[1] for s in b.steps if s[0]=='attack'],['host','independent']);self.assertEqual([s[5] for s in b.steps if s[0]=='advance_scheduled_turn'],[1,0,1,0]);self.assertTrue(b.tapped['host']);self.assertFalse(b.tapped['independent']);self.assertEqual(b.life,[20,14]);self.assertEqual(b.objects['source']['zone'],'battlefield')
 def test_Menace_real_two_blocks_with_choice_independent_survivor_counts(self):
  b=self.board(m.FREERUNNER);self.assertIn('Menace',self.o[self.names[m.FREERUNNER]]['keywords']);self.assertEqual([(s[1],s[5]) for s in b.steps if s[0]=='block'],[('guard0',1),('guard1',1)]);self.assertEqual(b.ignored_refs,{'guard0','guard1'});self.assertEqual(sum(o['name']=='Grizzly Bears' and o['zone']=='graveyard' for o in b.objects.values()),1);self.assertEqual(sum(o['name']=='Grizzly Bears' and o['zone']=='battlefield' for o in b.objects.values()),1);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.life,[20,18])
 def test_Flying_ground_rejection_Reach_block_and_exact_damage(self):
  b=self.board(m.AVENGER);self.assertIn('Flying',self.o[self.names[m.AVENGER]]['keywords']);self.assertIn('Reach',self.o['Giant Spider']['keywords']);self.assertEqual([(s[1],s[5]) for s in b.steps if s[0]=='block'],[('ground',0),('reach',1)]);self.assertEqual(b.damage,dict(source=2,reach=3));self.assertEqual(b.life,[20,18]);self.assertEqual(b.objects['source']['zone'],'battlefield')
 def test_pending_raw_source_count_one_is_distinct_from_logical_hand_zero(self):
  for c in m.SOURCES:
   b=self.board(c);self.assertTrue(any(s[0]=='require_card' and s[1]=='source' and s[3]=='in_hand' and s[5]==0 for s in b.steps));self.assertTrue(any(s[0]=='assert_zone_multiplicity' and s[6]==0 and s[7]==c and s[5]==1 for s in b.steps))
 def test_no_synthetic_native_history_stats_or_tapped_fields(self):
  forbidden={'set_life','set_tapped','set_card_available','add_counter','reset_death_history','set_x_value','bind_internal_effect','can_cast'}
  for c in m.SOURCES:
   b=self.board(c);self.assertFalse({s[0] for s in b.steps}&forbidden);self.assertTrue(any(s[0]=='turn' and s[4]==0 for s in b.steps));self.assertEqual(b.pools,[list(m.ZERO),list(m.ZERO)])
 def test_exact_five_control_scope_and_witness_drift_rejected(self):
  self.assertEqual(len(m.SOURCES),5);self.assertEqual(sum(map(len,m.VARIANTS.values())),96)
  for c in m.SOURCES:
   with self.assertRaises(ValueError):m.require_variants(dict(csvid=c),['invented_0'])
  rows=deepcopy(self.rows);rows['Shock']['handler']='card_dummy'
  with self.assertRaises(ValueError):m.validate_witnesses(self.o,rows)

 def test_human_multiblock_damage_queues_three_actual_point_assignments(self):
  b=self.board(m.FREERUNNER);i=next(i for i,s in enumerate(b.steps) if s[0]=='combat_damage');self.assertEqual([s[0] for s in b.steps[i-4:i]],['advance_combat','choose_target','choose_target','choose_target']);self.assertEqual([(s[1],s[4]) for s in b.steps[i-3:i]],[('guard0',0)]*3)
  for c in m.SOURCES:
   if c!=m.FREERUNNER:self.assertFalse(any(s[0]=='choose_target' and s[1]=='guard0' for s in self.board(c).steps))

 def matrix(self,c,v):return m.trial(c,self.names[c],v,self.rows,self.o)
 def test_foe_history_is_real_opponent_paid_cast_not_own_history(self):
  for c in m.SOURCES:
   b=self.matrix(c,'foe_history_0');self.assertEqual(b.true_owner['history'],1);self.assertEqual(next(s[1] for s in b.setup if s[0]=='history'),1);self.assertEqual(b.life[0],18);casts=[s for s in b.steps if s[0]=='cast'];self.assertEqual(casts[0][1],'history');self.assertEqual(casts[1][5],int(c==m.TITANS))
 def test_expired_history_runs_actual_two_scheduled_turns(self):
  for c in m.SOURCES:
   b=self.matrix(c,'expired_0');self.assertEqual([s[5] for s in b.steps if s[0]=='advance_scheduled_turn'],[1,0]);self.assertEqual([s[5] for s in b.steps if s[0]=='cast'][-1],int(c==m.TITANS))
 def test_countered_prior_spell_still_counts_real_announcement(self):
  for c in m.SOURCES:
   b=self.matrix(c,'countered_history_0');self.assertTrue(any(s[0]=='cast_response' and s[1]=='answer' for s in b.steps));self.assertEqual(b.objects['answer']['zone'],'graveyard');self.assertEqual(b.objects['history']['zone'],'graveyard');self.assertEqual(b.life[1],18 if c==m.TITANS else 20);self.assertEqual([s[1] for s in b.steps if s[0]=='cast'],['history','source'])
 def test_wrong_colored_fee_uses_actual_reject_and_unchanged_physical_source(self):
  for c in m.SOURCES:
   for a in (0,1):
    b=self.matrix(c,f'wrong_color_{a}');self.assertEqual(b.objects['source']['zone'],'hand');self.assertEqual([s[5] for s in b.steps if s[0]=='cast'][-1],0);self.assertFalse(any(s[0]=='can_cast' for s in b.steps));self.assertFalse(any(s[0] in ('choose_dialog','choose_x') for s in b.steps));self.assertEqual(sum(b.pools[a][1:]),0)
 def test_full_wallet_choice_pays_normal_or_retains_exact_surge_difference(self):
  for c in m.SOURCES:
   normal=self.matrix(c,'choose_normal_0');surge=self.matrix(c,'choose_surge_0');self.assertEqual([s[5] for s in normal.steps if s[0]=='choose_dialog'],[1]);self.assertEqual([s[5] for s in surge.steps if s[0]=='choose_dialog'],[0]);shape=m.classify(self.o[self.names[c]],c);difference=shape['base'][0]-shape['surge_base'][0]+2*(shape['normal_x_count']-shape['surge_x_count']);self.assertEqual(normal.pools[0],list(m.ZERO));self.assertEqual(surge.pools[0],[difference,0,0,0,0,0])
 def test_physical_recovery_rebind_and_two_real_paid_source_casts(self):
  for c in m.SOURCES:
   b=self.matrix(c,'replay_0');self.assertEqual([s[1] for s in b.steps if s[0]=='cast'],['history','source','recover','source']);self.assertTrue(any(s[0]=='bind_hand_copy' and s[1]=='source' for s in b.steps));self.assertEqual(b.objects['recover']['zone'],'graveyard');self.assertEqual(b.pools[0],list(m.ZERO))
 def test_real_creature_spell_history_qualifies_without_instant_damage(self):
  for c in m.SOURCES:
   b=self.matrix(c,'creature_history_0');self.assertEqual(b.objects['history_creature']['zone'],'battlefield');self.assertEqual(b.objects['history']['zone'],'hand');self.assertEqual(b.life[1],18 if c==m.TITANS else 20)
 def test_Titans_up_to_two_Xzero_and_real_partial_revalidation(self):
  zero=self.matrix(m.TITANS,'zero_targets_0');one=self.matrix(m.TITANS,'one_target_0');x=self.matrix(m.TITANS,'zero_X_0');part=self.matrix(m.TITANS,'partial_0');self.assertEqual(sum(s[0]=='choose_done_target' for s in zero.steps),1);self.assertEqual(sum(s[0]=='choose_done_target' for s in one.steps),1);self.assertEqual([s[5] for s in x.steps if s[0]=='choose_x'],[0]);self.assertEqual(zero.life[1],18);self.assertEqual(x.life[1],18);self.assertEqual(one.life[1],16);self.assertEqual(part.objects['damage_target']['zone'],'hand');self.assertEqual(part.life[1],16);self.assertTrue(any(s[0]=='cast_response' and s[1]=='bounce' for s in part.steps))
 def test_Aura_removed_fizzled_and_foe_controlled_host_use_real_actions(self):
  removed=self.matrix(m.MEMBRANE,'removed_0');fizzle=self.matrix(m.MEMBRANE,'fizzle_0');foe=self.matrix(m.MEMBRANE,'foe_host_0');self.assertEqual(removed.objects['source']['zone'],'graveyard');self.assertFalse(removed.tapped['host']);self.assertEqual(fizzle.objects['host']['zone'],'hand');self.assertEqual(fizzle.objects['source']['zone'],'graveyard');self.assertEqual(foe.true_owner['host'],1);self.assertTrue(foe.tapped['host']);self.assertEqual(foe.life[0],18)
