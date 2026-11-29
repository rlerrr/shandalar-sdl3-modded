"""Self-contained printed-symbol scope and paid-action guards."""
from pathlib import Path
from copy import deepcopy
import sys,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import devotion_chroma_public_scaling_recipes as m
class ManaSymbolControls(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  p=m.profiles();cls.o={n:v['oracle'] for n,v in (p['sources']|p['witnesses']).items()};cls.rows={n:v['registry'] for n,v in (p['sources']|p['witnesses']).items()};cls.names={r['csvid']:n for n,r in cls.rows.items()}
 def board(self,c):return m.trial(c,self.names[c],m.VARIANTS[c][0],self.rows,self.o)
 def budget(self,b):
  pool=[[0]*6,[0]*6]
  for s in b.steps:
   if s[0]=='set_mana':pool[s[4]][s[8]]=s[5]
   if s[0]=='cast' and s[1]=='source':return list(pool[b.owner])
 def test_whole_records_and_strict_declaration(self):
  m.validate_witnesses(self.o,self.rows)
  for c in m.SOURCES:
   r=self.o[self.names[c]];shape=m.classify(r,c);d=dict(family=m.FAMILY,version=2,params=shape,oracle_text=r['oracle_text'],variants=m.variants(shape));m.spec(d,r)
   for bad in (True,2.0,'2'):
    with self.assertRaises(ValueError):m.spec(dict(d,version=bad),r)
   for k in ('oracle_text','mana_cost','keywords','type_line'):
    changed=deepcopy(r);changed[k]='drift' if isinstance(changed[k],str) else ['drift']
    with self.assertRaises(ValueError):m.classify(changed,c)
  rows=deepcopy(self.rows);rows['Runeclaw Bear']['csvid']+=1
  with self.assertRaises(ValueError):m.validate_witnesses(self.o,rows)
 def test_six_distinct_whole_source_scopes(self):
  self.assertEqual(len(m.SOURCES),6);self.assertEqual(sum(map(len,m.CONTROL_VARIANTS.values())),6);self.assertEqual(len({m.classify(self.o[self.names[c]],c)['model'] for c in m.SOURCES}),6)
  for c in m.SOURCES:
   with self.assertRaises(ValueError):m.require_variants(dict(csvid=c),['invented_0'])
  for c in (m.CRUX,m.STALKER):self.assertEqual(self.o[self.names[c]]['power'],'*')
 def test_symbols_are_printed_color_pips_not_card_count_or_MV(self):
  self.assertEqual(m.mana_symbols(self.o['Underworld Dreams'],'B'),3);self.assertEqual(m.mana_symbols(self.o['Greater Good'],'G'),2);self.assertEqual(m.mana_symbols(self.o['Murder'],'B'),2);self.assertEqual(m.mana_symbols(self.o['White Knight'],'W'),2);self.assertEqual(m.mana_symbols(self.o['Forest'],'G'),0)
  self.assertEqual(m.mana_symbols(self.o['Walking Corpse'],'W'),0)
 def test_Titan_generic_discount_preserves_one_black_and_pending_exclusion(self):
  b=self.board(m.TITAN);self.assertEqual(self.budget(b),[2,1,0,0,0,0]);self.assertEqual(b.symbols('B',0),5);self.assertEqual(b.stats('source'),[4,5]);self.assertEqual(b.objects['pips']['name'],'Underworld Dreams');self.assertEqual(b.pools,[list(m.ZERO),list(m.ZERO)])
 def test_Primalcrux_includes_own_six_G_and_real_Trample_receipts(self):
  b=self.board(m.CRUX);self.assertEqual(self.budget(b),[0,0,0,6,0,0]);self.assertEqual(b.stats('source'),[7,7]);self.assertEqual(b.life,[20,15]);self.assertEqual(b.damage['source'],2);self.assertEqual(b.objects['guard']['zone'],'graveyard');self.assertTrue(b.tapped['source']);self.assertTrue(any(s[0]=='block' and s[1]=='guard' and s[5]==1 for s in b.steps));self.assertEqual([s[5] for s in b.steps if s[0]=='advance_scheduled_turn'],[1,0])
 def test_Umbra_uses_only_owned_grave_symbols(self):
  b=self.board(m.STALKER);self.assertEqual(self.budget(b),[4,3,0,0,0,0]);self.assertEqual(b.symbols('B',0,'graveyard'),3);self.assertEqual(b.symbols('B',1,'graveyard'),3);self.assertEqual(b.stats('source'),[3,3]);self.assertEqual(b.objects['source']['zone'],'battlefield')
 def test_Light_is_per_creature_symbols_and_own_controller_only(self):
  b=self.board(m.LIGHT);self.assertEqual(self.budget(b),[2,0,0,0,0,2]);self.assertEqual(b.stats('white'),[4,4]);self.assertEqual(b.stats('black'),[2,2]);self.assertEqual(b.stats('foreign_white'),[2,2]);self.assertEqual(b.symbols('W',0),4)
 def test_Aspect_paid_pump_legal_combat_and_cleanup_expiry(self):
  b=self.board(m.ASPECT);self.assertEqual(self.budget(b),[0,0,0,1,0,0]);self.assertEqual(b.symbols('G',0),2);self.assertEqual(b.stats('target'),[2,2]);self.assertEqual(b.objects['target']['zone'],'battlefield');self.assertEqual(b.objects['guard']['zone'],'graveyard');self.assertEqual(b.damage,{});self.assertEqual(b.pt_boost,{});self.assertEqual(b.life,[20,20]);self.assertTrue(any(s[0]=='assert_card' and s[1]=='target' and s[3]=='power' and s[5]==4 for s in b.steps));self.assertTrue(any(s[0]=='assert_card' and s[1]=='target' and s[3]=='damage' and s[5]==3 for s in b.steps));self.assertEqual(sum(s[0]=='cleanup' for s in b.steps),1)
  self.assertLess(next(i for i,s in enumerate(b.steps) if s[0]=='advance_scheduled_turn'),next(i for i,s in enumerate(b.steps) if s[0]=='cast'))
 def test_Skyreaping_noncreature_pips_and_bilateral_Flying_only_damage(self):
  b=self.board(m.SKY);self.assertEqual(self.budget(b),[1,0,0,1,0,0]);self.assertEqual(b.symbols('G',0),3);self.assertEqual(b.symbols('G',1),1);self.assertTrue(all(b.objects[r]['zone']=='graveyard' for r in ('own_air','foe_air','source')));self.assertTrue(all(b.objects[r]['zone']=='battlefield' for r in ('ground','foe_ground')));self.assertEqual(b.life,[20,20]);self.assertEqual(b.objects['survivor']['zone'],'battlefield');self.assertEqual(b.damage['survivor'],3);self.assertEqual(b.stats('survivor'),[4,4]);self.assertEqual(self.o['Phantom Monster']['toughness'],'3');self.assertFalse(any(s[0] in ('choose_target','choose_player') for s in b.steps))
 def test_real_pending_hand_receipts_and_no_synthetic_fields(self):
  forbidden={'can_cast','set_life','set_tapped','set_x_value','set_card_available','add_counter','reset_death_history','bind_internal_effect'}
  for c in m.SOURCES:
   b=self.board(c);self.assertFalse({s[0] for s in b.steps}&forbidden);self.assertTrue(any(s[0]=='require_card' and s[1]=='source' and s[3]=='in_hand' and s[5]==0 for s in b.steps));self.assertTrue(any(s[0]=='assert_zone_multiplicity' and s[6]==0 and s[7]==c and s[5]==1 for s in b.steps));self.assertEqual(b.pools,[list(m.ZERO),list(m.ZERO)])

 def matrix(self,c,mode,p=0):return m.trial(c,self.names[c],mode+'_'+str(p),self.rows,self.o)
 def amount_seen(self,b,ref,prop,value):return any(s[0]=='assert_card' and s[1]==ref and s[3]==prop and s[5]==value for s in b.steps)
 def test_full_ninety_scope_and_actual_failed_wallets(self):
  self.assertEqual(sum(map(len,m.VARIANTS.values())),90)
  for c in m.SOURCES:
   for mode in ('short','wrong_color'):
    b=self.matrix(c,mode);self.assertEqual(b.objects['source']['zone'],'hand');self.assertTrue(any(s[0]=='cast' and s[1]=='source' and s[5]==0 for s in b.steps));self.assertFalse(any(s[0]=='announce_spell' for s in b.steps))
 def test_Titan_zero_partial_floor_scopes_and_real_transitions(self):
  for mode in ('six','excess'):self.assertEqual(self.budget(self.matrix(m.TITAN,mode)),[0,1,0,0,0,0])
  for mode in ('foe_only','grave_only','hand_only','base'):self.assertEqual(self.budget(self.matrix(m.TITAN,mode)),[6,1,0,0,0,0])
  self.assertEqual(self.budget(self.matrix(m.TITAN,'added_pips')),[2,1,0,0,0,0]);self.assertEqual(self.budget(self.matrix(m.TITAN,'removed_pips')),[5,1,0,0,0,0]);self.assertEqual(self.budget(self.matrix(m.TITAN,'color_change')),[2,1,0,0,0,0])
  self.assertEqual(self.budget(self.matrix(m.TITAN,'reduced',1)),[2,1,0,0,0,0])
 def test_characteristic_PT_uses_live_public_zone_and_actual_movement(self):
  expected={'base':6,'many_pips':12,'foe_only':6,'grave_only':6,'added_pips':10,'removed_pips':6,'color_change':7,'double_source':13,'put_not_cast':7}
  for mode,pt in expected.items():self.assertEqual(self.matrix(m.CRUX,mode).stats('source'),[pt,pt])
  b=self.matrix(m.CRUX,'double_source');self.assertEqual(b.stats('second_source'),[13,13]);self.assertTrue(any(s[0]=='bind_permanent_copy' and s[1]=='second_source' and s[7]==1 for s in b.steps))
  for mode,pt in {'base':1,'noncreature':6,'generic':2,'duplicate':4,'added_pips':5,'removed_pips':1}.items():self.assertEqual(self.matrix(m.STALKER,mode).stats('source'),[pt,pt])
 def test_zero_toughness_uses_physical_death_not_unsupported_getter(self):
  for mode in ('empty','foe_only','dies_after_remove'):
   b=self.matrix(m.STALKER,mode);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertFalse(any(s[0]=='assert_card' and s[1]=='source' and s[3] in ('power','toughness') and s[5]<0 for s in b.steps));self.assertTrue(any(s[0]=='assert_zone_multiplicity' and s[4]==0 and s[6]==3 and s[7]==m.STALKER and s[5]==1 for s in b.steps))
  b=self.matrix(m.STALKER,'dies_after_remove');self.assertTrue(any(s[0]=='activate' and s[1]=='ooze' and s[5]==1 for s in b.steps));self.assertEqual(b.objects['grave0']['zone'],'exile');self.assertEqual(b.life,[20,20])
 def test_Light_individual_symbols_duplicates_real_control_and_color(self):
  b=self.matrix(m.LIGHT,'pips');self.assertEqual(b.stats('white'),[4,4]);self.assertEqual(b.stats('one'),[1,5]);self.assertEqual(b.stats('zero'),[0,2])
  self.assertEqual(self.matrix(m.LIGHT,'double_source').stats('white'),[6,6]);self.assertEqual(self.matrix(m.LIGHT,'removed_source').stats('white'),[2,2]);self.assertEqual(self.matrix(m.LIGHT,'added_creature').stats('change'),[1,5])
  b=self.matrix(m.LIGHT,'foreign_control');self.assertEqual(b.objects['white']['player'],1);self.assertEqual(b.true_owner['white'],0);self.assertEqual(b.stats('white'),[2,2]);self.assertTrue(any(s[0]=='activate' and s[1]=='trader' and s[5]==1 for s in b.steps))
  b=self.matrix(m.LIGHT,'color_change');self.assertEqual(b.objects['change']['name'],'Purelace');self.assertEqual(b.stats('green'),[2,2]);self.assertTrue(self.amount_seen(b,'green','color',32));self.assertIn('becomes white',self.o['Purelace']['oracle_text'])
 def test_real_spell_responses_snapshot_resolution_amount_and_fizzle(self):
  for mode,pt in (('removed_pips_response',3),('added_pips_response',6),('many',8),('foe_target',4),('color_change',5)):
   b=self.matrix(m.ASPECT,mode);self.assertTrue(self.amount_seen(b,'target','power',pt));self.assertEqual(b.pt_boost,{})
  b=self.matrix(m.ASPECT,'target_left');self.assertEqual(b.objects['target']['zone'],'hand');self.assertFalse(self.amount_seen(b,'target','power',5));self.assertTrue(any(s[0]=='cast_response' for s in b.steps))
  for c in (m.ASPECT,m.SKY):
   for mode in ('removed_pips_response','added_pips_response'):
    b=self.matrix(c,mode);self.assertTrue(any(s[0]=='cast_response' and s[1]=='answer' for s in b.steps));self.assertTrue(any(s[0]=='resolve_response' for s in b.steps))
 def test_Sky_zero_nonlethal_lethal_resolution_shroud_and_cleanup(self):
  for mode,amount in (('base',0),('one',1),('two',2),('foe_only',0),('removed_pips_response',1),('color_change',3)):
   b=self.matrix(m.SKY,mode);self.assertTrue(self.amount_seen(b,'survivor','damage',amount));self.assertEqual(b.damage,{});self.assertEqual(b.life,[20,20])
  for mode in ('four','added_pips_response'):self.assertEqual(self.matrix(m.SKY,mode).objects['survivor']['zone'],'graveyard')
  b=self.matrix(m.SKY,'shroud');self.assertEqual(b.objects['shroud_air']['zone'],'battlefield');self.assertTrue(self.amount_seen(b,'shroud_air','damage',3));self.assertTrue(self.amount_seen(b,'ground','damage',0))
 def test_real_replay_and_no_fabricated_public_fields_in_full_scope(self):
  forbidden={'can_cast','set_life','set_tapped','set_x_value','set_card_available','add_counter','reset_death_history','bind_internal_effect'}
  for c in m.SOURCES:
   b=self.matrix(c,'replay');ops=[s[0] for s in b.steps];i=ops.index('record_state');j=ops.index('restore');self.assertEqual(b.steps[1:i],b.steps[j+1:-1])
   for v in m.variants(dict(csvid=c)):
    b=m.trial(c,self.names[c],v,self.rows,self.o);self.assertFalse({s[0] for s in b.steps}&forbidden)
