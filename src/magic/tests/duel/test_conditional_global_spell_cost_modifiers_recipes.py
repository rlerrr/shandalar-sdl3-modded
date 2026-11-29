"""Self-contained whole-record and actual paid global-provider guards."""
from pathlib import Path
from copy import deepcopy
import unittest,sys
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import conditional_global_spell_cost_modifiers_recipes as m
class GlobalCostControls(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  p=m.profiles();cls.o={n:v['oracle'] for n,v in (p['sources']|p['witnesses']).items()};cls.rows={n:v['registry'] for n,v in (p['sources']|p['witnesses']).items()};cls.names={r['csvid']:n for n,r in cls.rows.items()}
 def board(self,c,p=0):
  label={m.GRID:'taxed',m.SPHERE:'floor',m.CONDUIT:'first',m.SEAL:'colors'}[c];return m.trial(c,self.names[c],label+'_'+str(p),self.rows,self.o)
 def budgets(self,b):
  pools=[[0]*6,[0]*6];out={}
  for s in b.steps:
   if s[0]=='set_mana':pools[s[4]][s[8]]=s[5]
   if s[0]=='cast':out[s[1]]=list(pools[b.objects[s[1]]['player']])
  return out
 def test_exact_whole_source_and_header(self):
  m.validate_witnesses(self.o,self.rows)
  for c in m.SOURCES:
   r=self.o[self.names[c]];s=m.classify(r,c);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=r['oracle_text'],variants=m.variants(s));m.spec(d,r)
   for bad in (True,2.0,'2'):
    with self.assertRaises(ValueError):m.spec(dict(d,version=bad),r)
   for field in ('mana_cost','type_line','oracle_text','keywords'):
    changed=deepcopy(r);changed[field]='drift' if isinstance(changed[field],str) else ['drift']
    with self.assertRaises(ValueError):m.classify(changed,c)
 def test_complete_six_control_scope(self):
  self.assertEqual(sum(map(len,m.CONTROL_VARIANTS.values())),6);self.assertEqual(set(m.SOURCES),{1012,6983,15299,15540});self.assertEqual(m.CONTROL_VARIANTS[m.SEAL],('colors_0',));self.assertEqual(m.CONTROL_VARIANTS[m.CONDUIT],('first_0',))
  for c in m.SOURCES:
   with self.assertRaises(ValueError):m.require_variants(dict(csvid=c),['invented_0'])
 def test_witness_identity_is_guarded_independently(self):
  rows=deepcopy(self.rows);rows['Lightning Bolt']['csvid']+=1
  with self.assertRaises(ValueError):m.validate_witnesses(self.o,rows)
  oracle=deepcopy(self.o);oracle['Assault Zeppelid']['mana_cost']='{1}{G}{U}'
  with self.assertRaises(ValueError):m.validate_witnesses(oracle,self.rows)
 def test_source_has_real_paid_cast_and_pending_raw_hand_receipts(self):
  for c in m.SOURCES:
   b=self.board(c);self.assertEqual(self.budgets(b)['source'],m.classify(self.o[self.names[c]],c)['base']);self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertTrue(any(s[0]=='require_card' and s[1]=='source' and s[3]=='in_hand' and s[5]==0 for s in b.steps));self.assertTrue(any(s[0]=='assert_zone_multiplicity' and s[6]==0 and s[7]==c and s[5]==1 for s in b.steps))
 def test_Grid_taxes_actual_other_payer_but_not_own_turn(self):
  for p in (0,1):
   b=self.board(m.GRID,p);budgets=self.budgets(b);self.assertEqual(budgets['taxed'],[3,0,0,0,1,0]);self.assertEqual(budgets['own_turn'],[0,0,0,0,1,0]);self.assertEqual(b.objects['taxed']['player'],1-p);self.assertEqual(b.objects['own_turn']['player'],p);self.assertEqual(b.life,[17,17]);self.assertEqual(b.pools,[list(m.ZERO),list(m.ZERO)]);self.assertTrue(all('Instant' in self.o[b.objects[r]['name']]['type_line'] for r in ('taxed','own_turn')))
 def test_Sphere_floor_three_is_not_plus_three_and_keeps_colors(self):
  for p in (0,1):
   b=self.board(m.SPHERE,p);budgets=self.budgets(b);self.assertEqual(budgets['cheap'],[2,0,0,0,1,0]);self.assertEqual(budgets['three'],[2,0,1,0,0,0]);self.assertEqual(b.life[1-p],17);self.assertEqual(len([o for o in b.objects.values() if o['zone']=='hand' and o['player']==p]),2);self.assertEqual(b.pools,[list(m.ZERO),list(m.ZERO)])
 def test_Conduit_cast_tutor_uses_real_offer_shuffle_and_top_identity(self):
  b=self.board(m.CONDUIT);self.assertEqual(b.shuffles,[1,0]);self.assertEqual(b.top[0],'search_0');self.assertFalse(b.ordered[0]);self.assertEqual(b.library[0][0],'search_0');self.assertEqual(b.objects['search_0']['name'],'Myr Enforcer');self.assertEqual(self.o['Myr Enforcer']['cmc'],7);self.assertFalse(self.o['Myr Enforcer']['colors']);self.assertIn('Creature',self.o['Myr Enforcer']['type_line']);self.assertTrue(any(s[0]=='choose_zone_card' and s[4]==0 and s[5]==self.rows['Myr Enforcer']['csvid'] for s in b.steps));self.assertTrue(any(s[0]=='choose_dialog' and s[4]==0 and s[5]==0 for s in b.steps));self.assertEqual(self.o[b.name]['power'],'5')
 def test_Conduit_first_then_second_uses_real_new_turn_and_casts(self):
  b=self.board(m.CONDUIT);budgets=self.budgets(b);self.assertEqual(budgets['first'],[1,0,0,0,1,0]);self.assertEqual(budgets['second'],[2,0,0,2,0,0]);self.assertEqual([s[5] for s in b.steps if s[0]=='advance_scheduled_turn'],[1,0]);self.assertEqual([s[1] for s in b.steps if s[0]=='cast'],['source','first','second']);self.assertEqual(b.objects['first']['zone'],'battlefield');self.assertEqual(b.objects['second']['zone'],'battlefield');self.assertEqual(b.pools,[list(m.ZERO),list(m.ZERO)])
 def test_Seal_uses_two_actual_distinct_Human_colors_and_independent_fees(self):
  b=self.board(m.SEAL);self.assertEqual([(s[4],s[5]) for s in b.steps if s[0]=='choose_color'],[(0,m.COLORS['G']),(0,m.COLORS['U'])]);self.assertEqual(self.o['Assault Zeppelid']['mana_cost'],'{2}{G}{U}');self.assertEqual(self.o['Assault Zeppelid']['power'],'3');self.assertEqual(self.budgets(b)['two_colors'],[0,0,1,1,0,0]);self.assertEqual(self.budgets(b)['one_color'],[0,0,0,1,0,0]);self.assertEqual(b.pools,[list(m.ZERO),list(m.ZERO)])
 def test_no_fabricated_cost_history_color_or_preliminary_admission(self):
  forbidden={'can_cast','set_life','set_tapped','set_x_value','set_card_available','add_counter','reset_death_history','bind_internal_effect','bind_linked_legacy'}
  for c in m.SOURCES:
   for v in m.variants(dict(csvid=c)):
    b=m.trial(c,self.names[c],v,self.rows,self.o);self.assertFalse({s[0] for s in b.steps}&forbidden);self.assertTrue(all(s[5]==1 or (s[1]=='probe' and v.rsplit('_',1)[0] in ('short','wrong_color')) for s in b.steps if s[0]=='cast'))
  self.assertIn('AI',' '.join(m.GAPS))

 def matrix(self,c,mode,p=0):return m.trial(c,self.names[c],mode+'_'+str(p),self.rows,self.o)
 def test_new_exact_scope_and_real_failed_budget_guards(self):
  self.assertEqual(sum(map(len,m.VARIANTS.values())),65)
  for c in m.SOURCES:
   for mode in ('short','wrong_color'):
    b=self.matrix(c,mode);self.assertEqual(b.objects['probe']['zone'],'hand');self.assertTrue(any(s[0]=='cast' and s[1]=='probe' and s[5]==0 for s in b.steps));self.assertTrue(any(s[0]=='require_card' and s[1]=='probe' and s[3]=='in_hand' and s[5]==1 for s in b.steps));self.assertFalse(any(s[0]=='announce_spell' and s[1]=='probe' for s in b.steps))
 def test_removed_provider_fee_and_child_normal_fee_are_independent(self):
  removal={m.GRID:[1,0,0,1,0,0],m.SPHERE:[2,0,0,1,0,0],m.CONDUIT:[1,2,0,0,0,0],m.SEAL:[0,0,0,1,0,0]};normal={m.GRID:[0,0,0,0,1,0],m.SPHERE:[0,0,0,0,1,0],m.CONDUIT:[3,0,0,0,1,0],m.SEAL:[2,0,1,1,0,0]}
  for c in m.SOURCES:
   b=self.matrix(c,'remove');self.assertEqual(b.objects['source']['zone'],'graveyard');budgets=self.budgets(b);self.assertEqual(budgets['removal'],removal[c]);self.assertEqual(budgets['probe'],normal[c])
 def test_multiple_provider_scope_and_floor(self):
  expected={m.GRID:[6,0,0,0,1,0],m.SPHERE:[2,0,0,0,1,0],m.CONDUIT:[0,0,0,0,1,0],m.SEAL:[1,0,1,1,0,0]}
  for c in m.SOURCES:
   b=self.matrix(c,'two_sources');self.assertEqual(self.budgets(b)['probe'],expected[c]);self.assertTrue(all(b.objects[r]['zone']=='battlefield' for r in ('source','second_source')));self.assertTrue(any(s[0]=='bind_permanent_copy' and s[1]=='second_source' and s[7]==1 for s in b.steps))
 def test_Grid_real_caster_turn_land_and_counter_boundaries(self):
  b=self.matrix(m.GRID,'foe_turn');self.assertEqual(self.budgets(b)['probe'],[3,0,0,0,1,0]);self.assertEqual(b.current,1);self.assertEqual(b.objects['probe']['player'],0)
  b=self.matrix(m.GRID,'opponent_normal');self.assertEqual(self.budgets(b)['probe'],[0,0,0,0,1,0]);self.assertEqual(b.objects['probe']['player'],1)
  b=self.matrix(m.GRID,'land');self.assertEqual(b.objects['land']['zone'],'battlefield');self.assertTrue(any(s[0]=='play_land' and s[1]=='land' and s[5]==1 for s in b.steps));self.assertFalse(any(s[0]=='cast' and s[1]=='probe' for s in b.steps))
  b=self.matrix(m.GRID,'counter_probe');self.assertEqual(self.budgets(b)['probe'],[3,0,0,0,1,0]);self.assertEqual(b.life,[20,20]);self.assertEqual(b.objects['probe']['zone'],'graveyard');self.assertTrue(any(s[0]=='cast_response' for s in b.steps))
 def test_Sphere_real_tap_untap_and_independent_floor_edges(self):
  expected={'zero':[3,0,0,0,0,0],'colored_three':[0,0,0,3,0,0],'above_floor':[3,0,0,0,1,0],'tap':[0,0,0,0,1,0],'untap_floor':[2,0,0,0,1,0]}
  for mode,fee in expected.items():self.assertEqual(self.budgets(self.matrix(m.SPHERE,mode))['probe'],fee)
  b=self.matrix(m.SPHERE,'tap');self.assertTrue(b.tapped['source']);self.assertTrue(b.tapped['tapper']);self.assertEqual(self.budgets(b)['tapper'],[3,0,0,0,0,0]);self.assertTrue(any(s[0]=='activate' and s[1]=='tapper' and s[5]==1 for s in b.steps))
  b=self.matrix(m.SPHERE,'untap_floor');self.assertFalse(b.tapped['source']);self.assertEqual([s[5] for s in b.steps if s[0]=='advance_scheduled_turn'],[1,0])
 def test_Conduit_real_history_tutor_filters_and_noncast_entry(self):
  self.assertEqual(self.budgets(self.matrix(m.CONDUIT,'same_turn'))['probe'],[3,0,0,0,1,0]);self.assertEqual(self.budgets(self.matrix(m.CONDUIT,'noncreature_first'))['probe'],[1,0,0,0,1,0])
  b=self.matrix(m.CONDUIT,'counter_first');self.assertEqual(self.budgets(b)['after_counter'],[2,0,0,2,0,0]);self.assertEqual(b.objects['probe']['zone'],'graveyard');self.assertEqual(b.history_count[0],2)
  for mode,shuffles in (('decline',0),('fail_to_find',1),('no_match',1)):
   b=self.matrix(m.CONDUIT,mode);self.assertEqual(b.shuffles[0],shuffles)
  b=self.matrix(m.CONDUIT,'filter');self.assertEqual(b.objects[b.top[0]]['name'],"Ulamog's Crusher");self.assertEqual(sum(s[0]=='assert_offered_legal_card' for s in b.steps),6)
  b=self.matrix(m.CONDUIT,'put_not_cast');self.assertEqual(b.shuffles,[0,0]);self.assertEqual([s[1] for s in b.steps if s[0]=='cast'],['raiser','probe']);self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps));self.assertEqual(self.budgets(b)['probe'],[1,0,0,0,1,0])
 def test_Seal_color_count_ownership_and_actual_target_effect(self):
  expected={'one_chosen':[1,0,0,2,0,0],'one_of_two':[0,0,0,1,1,0],'unrelated':[3,0,0,0,1,0],'colorless':[2,0,0,0,0,0],'floor':[0,0,0,1,0,0],'other_pair':[2,0,1,1,0,0],'opponent':[2,0,1,1,0,0],'target_spell':[0,0,1,0,0,0]}
  for mode,fee in expected.items():self.assertEqual(self.budgets(self.matrix(m.SEAL,mode))['probe'],fee)
  b=self.matrix(m.SEAL,'other_pair');self.assertEqual([s[5] for s in b.steps if s[0]=='choose_color'],[m.COLORS['B'],m.COLORS['W']]);b=self.matrix(m.SEAL,'target_spell');self.assertEqual(b.objects['victim']['zone'],'hand');self.assertEqual(b.objects['victim']['player'],1)
