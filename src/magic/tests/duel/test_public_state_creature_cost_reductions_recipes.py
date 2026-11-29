"""Self-contained whole-record and actual paid-discount controls."""
from pathlib import Path
from copy import deepcopy
import sys,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import public_state_creature_cost_reductions_recipes as m
class PublicStateControls(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  p=m.profiles();cls.o={n:v['oracle'] for n,v in (p['sources']|p['witnesses']).items()};cls.rows={n:v['registry'] for n,v in (p['sources']|p['witnesses']).items()};cls.names={r['csvid']:n for n,r in cls.rows.items()}
 def board(self,c,p=0):return m.trial(c,self.names[c],'reduced_'+str(p),self.rows,self.o)
 def test_whole_source_and_strict_recipe_header(self):
  m.validate_witnesses(self.o,self.rows)
  for c in m.SOURCES:
   r=self.o[self.names[c]];s=m.classify(r,c);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=r['oracle_text'],variants=m.variants(s));m.spec(d,r)
   for v in (True,2.0,'2'):
    with self.assertRaises(ValueError):m.spec(dict(d,version=v),r)
   for k in ('mana_cost','oracle_text','power','keywords'):
    bad=deepcopy(r);bad[k]='changed' if isinstance(bad[k],str) else ['changed']
    with self.assertRaises(ValueError):m.classify(bad,c)
 def test_exact_seven_control_scope_and_witness_identity(self):
  self.assertEqual(sum(len(m.CONTROL_VARIANTS[c]) for c in m.SOURCES),7)
  for c in m.SOURCES:
   with self.assertRaises(ValueError):m.require_variants(dict(csvid=c),['invented_0'])
  rows=deepcopy(self.rows);rows['Walking Corpse']['csvid']+=1
  with self.assertRaises(ValueError):m.validate_witnesses(self.o,rows)
 def test_Hope_actual_seventeen_damage_and_both_payer_seats(self):
  self.assertEqual(self.o['Shock']['oracle_text'],'Shock deals 2 damage to any target.');self.assertEqual(self.o['Lightning Bolt']['oracle_text'],'Lightning Bolt deals 3 damage to any target.')
  for p in (0,1):
   b=self.board(m.HOPE,p);self.assertEqual(b.life[p],3);self.assertEqual(b.life[1-p],20);self.assertEqual([s[1] for s in b.steps if s[0]=='cast'],['bolt0','bolt1','bolt2','bolt3','bolt4','shock','source']);self.assertTrue(all(s[4]==0 and s[5]==p for s in b.steps if s[0]=='choose_player'));self.assertTrue(all(b.objects[r]['zone']=='graveyard' for r in ('bolt0','bolt1','bolt2','bolt3','bolt4','shock')))
 def test_Might_counts_relative_live_creatures_not_pending_source(self):
  b=self.board(m.MIGHT);self.assertEqual(sum('Creature' in self.o[o['name']]['type_line'] and o['player']==1 and o['zone']=='battlefield' for o in b.objects.values()),4);self.assertEqual(sum(o['player']==0 and o['zone']=='battlefield' for o in b.objects.values()),1);self.assertTrue(all(s[2]==1 for s in b.setup if s[0].startswith('enemy')))
 def test_Will_actual_opponent_hand_is_empty(self):
  b=self.board(m.WILL);self.assertFalse(any(s[1]==1 and s[2]==0 for s in b.setup));self.assertTrue(any(s[0]=='assert_zone' and s[4]==1 and s[6]==0 and s[5]==0 for s in b.steps))
 def test_Woe_both_graves_and_owned_typed_count_reducers(self):
  b=self.board(m.WOE);self.assertEqual(sum(s[2]==3 and s[1]==0 for s in b.setup),5);self.assertEqual(sum(s[2]==3 and s[1]==1 for s in b.setup),5)
  b=self.board(m.TREE);self.assertEqual(sum(s[2]==3 for s in b.setup),7);self.assertEqual(self.o[b.name]['power'],'10')
  b=self.board(m.SERPENT);records=[self.o[n] for n in ('Giant Growth','Divination')];self.assertTrue('Instant' in records[0]['type_line'] and 'Sorcery' in records[1]['type_line']);self.assertEqual(sum(s[2]==3 for s in b.setup),5);self.assertEqual(sum(s[2]==3 and s[3]==self.rows['Giant Growth']['csvid'] for s in b.setup),3)
 def test_discount_keeps_independent_colored_requirements(self):
  expected={m.HOPE:[0,0,0,0,0,2],m.MIGHT:[0,0,0,2,0,0],m.WILL:[0,0,2,0,0,0],m.WOE:[0,2,0,0,0,0],m.TREE:[0,0,0,1,0,0],m.SERPENT:[0,0,2,0,0,0]}
  for c in m.SOURCES:
   s=m.classify(self.o[self.names[c]],c);self.assertEqual(s['reduced_control_fee'],expected[c]);self.assertEqual(s['base'][1:],expected[c][1:]);b=self.board(c);self.assertEqual(b.pools,[list(m.ZERO),list(m.ZERO)]);self.assertEqual(b.objects['source']['zone'],'battlefield')
 def test_real_cast_boundary_and_no_fabricated_counts_or_history(self):
  for c in m.SOURCES:
   b=self.board(c);self.assertTrue(any(s[0]=='require_card' and s[1]=='source' and s[3]=='in_hand' and s[5]==0 for s in b.steps));self.assertTrue(any(s[0]=='assert_zone_multiplicity' and s[6]==0 and s[7]==c and s[5]==1 for s in b.steps));self.assertFalse({s[0] for s in b.steps}&{'set_life','set_tapped','add_counter','set_card_available','set_x_value','reset_death_history','bind_internal_effect'});self.assertTrue(m.GAPS)

 def matrix(self,c,mode,p=0):return m.trial(c,self.names[c],mode+'_'+str(p),self.rows,self.o)
 def test_threshold_edges_preserve_printed_colored_fee(self):
  for c in m.SOURCES:
   b=self.matrix(c,'boundary');fee=b.actual_fee();base=m.classify(self.o[self.names[c]],c)['base'];self.assertEqual(fee[1:],base[1:]);self.assertEqual(fee[0],1 if c in (m.TREE,m.SERPENT) else 6)
   b=self.matrix(c,'normal');self.assertEqual(b.actual_fee(),base)
 def test_failed_payment_keeps_real_hand_and_exact_wallet(self):
  for c in m.SOURCES:
   for mode in ('short','wrong_color'):
    b=self.matrix(c,mode);self.assertEqual(b.objects['source']['zone'],'hand');self.assertTrue(any(s[0]=='cast' and s[1]=='source' and s[5]==0 for s in b.steps));self.assertTrue(any(s[0]=='require_card' and s[1]=='source' and s[3]=='in_hand' and s[5]==1 for s in b.steps));self.assertFalse(any(s[0]=='announce_spell' and s[1]=='source' for s in b.steps))
 def test_owned_grave_type_zone_and_floor_are_independent(self):
  for c in (m.TREE,m.SERPENT):
   base=m.classify(self.o[self.names[c]],c)['base']
   for mode in ('foe_grave','other_zone'):self.assertEqual(self.matrix(c,mode).actual_fee(),base)
   self.assertEqual(self.matrix(c,'excess').actual_fee()[0],0)
   b=self.matrix(c,'boundary');decoy=b.objects['nonqualifier'];self.assertEqual(decoy['zone'],'graveyard');self.assertNotIn('Creature' if c==m.TREE else 'Instant',self.o[decoy['name']]['type_line'])
 def test_actual_paid_state_transition_changes_source_price(self):
  for c in (m.TREE,m.SERPENT):
   gain=self.matrix(c,'gain_discount');self.assertEqual(gain.actual_fee()[0],0)
   loss=self.matrix(c,'lose_discount');self.assertEqual(loss.actual_fee()[0],1)
   op='cast' if c==m.TREE else 'activate';self.assertTrue(any(s[0]==op and s[1]=='change' and s[5]==1 for s in loss.steps));self.assertLess(next(i for i,s in enumerate(loss.steps) if s[0]==op and s[1]=='change'),next(i for i,s in enumerate(loss.steps) if s[0]=='cast' and s[1]=='source'))
  b=self.matrix(m.MIGHT,'lose_discount');self.assertEqual(b.actual_fee()[0],6);self.assertEqual(b.objects['enemy0']['zone'],'graveyard')
  self.assertEqual(self.matrix(m.WILL,'gain_discount').actual_fee()[0],0);self.assertEqual(self.matrix(m.WILL,'lose_discount').actual_fee()[0],6)
 def test_real_combat_legality_damage_and_multiblock(self):
  for c in (m.HOPE,m.WILL):
   b=self.matrix(c,'flying');self.assertEqual(b.life[1],20-int(self.o[self.names[c]]['power']));self.assertTrue(any(s[0]=='block' and s[5]==0 for s in b.steps))
   b=self.matrix(c,'air_block');self.assertEqual(b.objects['guard']['zone'],'graveyard');self.assertEqual(b.damage['source'],2)
  b=self.matrix(m.MIGHT,'trample');self.assertEqual(b.life[1],14);self.assertEqual(b.damage['source'],2)
  b=self.matrix(m.HOPE,'multiblock');self.assertEqual(sum(s[0]=='block' and s[1]=='source' and s[5]==1 for s in b.steps),2);self.assertFalse(any(s[0]=='combat_damage' for s in b.steps));self.assertTrue(any(s[0]=='assert_card' and s[3]=='blocking_count' and s[5]==2 for s in b.steps))
  self.assertEqual(self.matrix(m.WOE,'fear_green').objects['guard']['zone'],'battlefield')
  for mode in ('fear_black','fear_artifact'):self.assertEqual(self.matrix(m.WOE,mode).objects['guard']['zone'],'graveyard')
 def test_Woe_real_tap_target_resolution_and_paid_shield(self):
  for mode in ('destroy','own_destroy','tapped'):
   b=self.matrix(m.WOE,mode);self.assertTrue(b.tapped['source']);self.assertEqual(b.objects['victim']['zone'],'graveyard');self.assertTrue(any(s[0]=='assert_stack' and s[5]==1 for s in b.steps))
  b=self.matrix(m.WOE,'target_left');self.assertEqual(b.objects['victim']['zone'],'hand');self.assertTrue(any(s[0]=='cast' and s[1]=='answer' for s in b.steps));self.assertTrue(any(s[0]=='assert_stack' and s[5]==2 for s in b.steps))
  b=self.matrix(m.WOE,'fresh');self.assertFalse(b.tapped['source']);self.assertTrue(any(s[0]=='can_activate' and s[5]==0 for s in b.steps))
  b=self.matrix(m.WOE,'no_regeneration',1);self.assertEqual(b.objects['shield']['player'],0);self.assertEqual(b.objects['shield']['zone'],'graveyard');self.assertEqual(b.objects['victim']['zone'],'graveyard');self.assertEqual(self.o['Wrap in Vigor']['oracle_text'],'Regenerate each creature you control.');self.assertFalse(any(s[0]=='choose_regeneration' for s in b.steps))
 def test_counter_and_actual_replay_preserve_source_and_cost(self):
  for c in m.SOURCES:
   b=self.matrix(c,'counter');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['answer']['zone'],'graveyard');self.assertTrue(any(s[0]=='cast_response' for s in b.steps));self.assertEqual(b.pools,[list(m.ZERO),list(m.ZERO)])
   b=self.matrix(c,'replay');ops=[s[0] for s in b.steps];self.assertEqual(ops[0],'capture');self.assertEqual(ops[-1],'assert_recorded_state');i=ops.index('record_state');j=ops.index('restore');self.assertEqual(b.steps[1:i],b.steps[j+1:-1])
 def test_new_scope_has_no_synthetic_public_state_or_admission_oracle(self):
  forbidden={'set_life','set_tapped','add_counter','set_card_available','set_x_value','reset_death_history','bind_internal_effect','can_cast'}
  for c in m.SOURCES:
   for v in m.variants(dict(csvid=c)):
    if v in m.CONTROL_VARIANTS[c]:continue
    b=m.trial(c,self.names[c],v,self.rows,self.o);self.assertFalse({s[0] for s in b.steps}&forbidden)
  self.assertIn('arbitrary', ' '.join(m.MATRIX_GAPS).lower())

 def test_ability_parent_response_uses_real_existing_transport(self):
  for p in (0,1):
   b=self.matrix(m.WOE,'target_left',p);self.assertFalse(any(s[0] in ('cast_response','resolve_response') for s in b.steps));self.assertEqual(b.objects['victim']['zone'],'hand');self.assertEqual(b.objects['answer']['zone'],'graveyard');self.assertEqual(b.pools,[list(m.ZERO),list(m.ZERO)])
   after=next(i for i,s in enumerate(b.steps) if s[0]=='activate' and s[1]=='source')
   tail=b.steps[after+1:]
   self.assertEqual(sum(s[0]=='choose_priority' and s[1]=='answer' and s[4]==0 for s in tail),int(p==1));self.assertEqual(sum(s[0]=='cast' and s[1]=='answer' for s in tail),int(p==0));self.assertEqual(sum(s[0]=='choose_target' and s[1]=='victim' and s[4]==1-p for s in tail),1)
   if p==1:self.assertLess(next(i for i,s in enumerate(tail) if s[0]=='choose_priority'),next(i for i,s in enumerate(tail) if s[0]=='choose_target'))
