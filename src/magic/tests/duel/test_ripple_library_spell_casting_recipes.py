"""Self-contained whole-record, real library-cast and input-order regression guards."""
from pathlib import Path
from copy import deepcopy
import sys,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import ripple_library_spell_casting_recipes as m
class RippleControls(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  p=m.profiles();cls.o={n:v['oracle'] for n,v in (p['sources']|p['witnesses']).items()};cls.rows={n:v['registry'] for n,v in (p['sources']|p['witnesses']).items()};cls.names={r['csvid']:n for n,r in cls.rows.items()}
 def board(self,c):return m.trial(c,self.names[c],m.VARIANTS[c][0],self.rows,self.o)
 def test_exact_whole_Oracle_and_typed_declarations(self):
  m.validate_witnesses(self.o,self.rows)
  for c in m.SOURCES:
   r=self.o[self.names[c]];shape=m.classify(r,c);d=dict(family=m.FAMILY,version=2,params=shape,oracle_text=r['oracle_text'],variants=m.variants(shape));m.spec(d,r)
   for bad in (True,2.0,'2'):
    with self.assertRaises(ValueError):m.spec(dict(d,version=bad),r)
   for k in ('oracle_text','mana_cost','type_line','keywords'):
    changed=deepcopy(r);changed[k]='drift' if isinstance(changed[k],str) else ['drift']
    with self.assertRaises(ValueError):m.classify(changed,c)
 def test_six_distinct_contracts_and_strict_variants(self):
  self.assertEqual(len(m.SOURCES),6);self.assertEqual(sum(map(len,m.CONTROL_VARIANTS.values())),6);self.assertEqual(len({m.classify(self.o[self.names[c]],c)['model'] for c in m.SOURCES}),6)
  for c in m.SOURCES:
   with self.assertRaises(ValueError):m.require_variants(dict(csvid=c),['invented_0'])
  rows=deepcopy(self.rows);rows['Forest']['csvid']+=1
  with self.assertRaises(ValueError):m.validate_witnesses(self.o,rows)
 def test_real_same_name_library_card_and_no_token_substitute(self):
  for c in m.SOURCES:
   b=self.board(c);copy=next(s for s in b.setup if s[0]=='copy');self.assertEqual(copy[2],2);self.assertEqual(copy[3],self.rows['Lightning Bolt']['csvid'] if c==m.STONE else c);self.assertEqual(copy[4],0)
   self.assertEqual([b.objects[r]['name'] for r in b.library[0]],['Forest','Island','Mountain']);self.assertEqual(b.shuffles,[0,0]);self.assertEqual(b.objects['copy']['zone'],'battlefield' if c in (m.MIGHT,m.SENTINELS) else 'graveyard')
 def test_actual_information_and_mandatory_bottom_order(self):
  for c in m.SOURCES:
   b=self.board(c);plan=[(s[0],s[4],s[5]) for s in b.steps if s[0] in ('choose_zone','choose_dialog','choose_zone_card')]
   self.assertEqual(plan,[('choose_zone',0,0),('choose_dialog',0,0),('choose_zone',0,0)]+[('choose_zone_card',0,self.rows[n]['csvid']) for n in ('Forest','Island','Forest','Island')]);self.assertFalse(any(s[0]=='choose_optional_zone' for s in b.steps))
 def test_original_printed_payment_free_child_and_pending_hand_receipts(self):
  for c in m.SOURCES:
   b=self.board(c);pool=[[0]*6,[0]*6];casts=[]
   for s in b.steps:
    if s[0]=='set_mana':pool[s[4]][s[8]]=s[5]
    elif s[0]=='cast':casts.append((s[1],list(pool[0])))
   expected=[('source',m.cost_from_oracle(self.o[self.names[c]]))]
   if c==m.STONE:expected.append(('carrier',m.cost_from_oracle(self.o['Lightning Bolt'])))
   self.assertEqual(casts,expected);self.assertEqual(b.pools,[list(m.ZERO),list(m.ZERO)]);self.assertTrue(any(s[0]=='require_card' and s[3]=='in_hand' and s[5]==0 for s in b.steps));self.assertTrue(any(s[0]=='assert_zone_multiplicity' and s[6]==0 and s[7]==c and s[5]==1 for s in b.steps))
 def test_bounce_two_real_foreign_owner_permanents(self):
  b=self.board(m.AETHER);self.assertTrue(all(b.objects[r]['zone']=='hand' and b.objects[r]['player']==1 and b.true_owner[r]==1 for r in ('parent_target','child_target')));self.assertEqual(b.life,[20,20]);self.assertEqual([s[1] for s in b.steps if s[0]=='choose_target'],['parent_target','child_target'])
 def test_discard_interchangeable_opposing_cards_and_damage(self):
  b=self.board(m.DEMENTIA);self.assertTrue(all(b.objects[r]['zone']=='graveyard' and b.objects[r]['player']==1 and b.objects[r]['name']=='Forest' for r in ('discard0','discard1')));self.assertEqual(b.life,[20,20]);self.assertFalse(any(s[0]=='choose_zone_card' and s[4]==1 for s in b.steps))
  b=self.board(m.FLAME);self.assertEqual(b.life,[20,16]);self.assertFalse(any(s[0]=='assert_life' and s[4]==1 and s[5]==18 for s in b.steps));self.assertTrue(any(s[0]=='assert_life' and s[4]==1 and s[5]==16 for s in b.steps));self.assertEqual(b.objects['source']['zone'],'graveyard')
 def test_actual_Aura_targets_and_additive_printed_stats(self):
  b=self.board(m.MIGHT);self.assertEqual(b.attachments,dict(copy='host',source='host'));self.assertEqual(b.stats('host'),[6,6]);self.assertTrue(all(b.objects[r]['zone']=='battlefield' for r in ('source','copy','host')));self.assertTrue(any(s[0]=='assert_card' and s[1]=='host' and s[3]=='power' and s[5]==4 for s in b.steps));self.assertEqual([s[1] for s in b.steps if s[0]=='choose_target'],['host','host'])
 def test_printed_First_strike_real_aged_combat(self):
  b=self.board(m.SENTINELS);self.assertIn('First strike',self.o[self.names[m.SENTINELS]]['keywords']);self.assertEqual(b.stats('source'),[2,1]);self.assertEqual(b.objects['guard']['zone'],'graveyard');self.assertEqual(b.damage['source'],0);self.assertEqual(b.life,[20,20]);self.assertEqual([s[5] for s in b.steps if s[0]=='advance_scheduled_turn'],[1,0]);self.assertTrue(any(s[0]=='block' and s[1]=='guard' and s[2]=='source' for s in b.steps))
 def test_Stone_real_source_then_carrier_announcement_no_synthetic_state(self):
  b=self.board(m.STONE);self.assertEqual(b.life,[20,14]);self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertEqual(b.objects['carrier']['zone'],'graveyard');self.assertEqual([s[1] for s in b.steps if s[0]=='announce_spell'],['source','carrier']);self.assertTrue(any(s[0]=='assert_life' and s[4]==1 and s[5]==17 for s in b.steps))
  for c in m.SOURCES:
   b=self.board(c);forbidden={'set_life','set_tapped','add_counter','set_card_available','set_x_value','cast_response','bind_internal_effect','create_token','can_cast'};self.assertFalse({s[0] for s in b.steps}&forbidden)

 def test_noncreature_intrinsic_transport_uses_real_unsplit_resolution(self):
  for c in (m.AETHER,m.DEMENTIA,m.FLAME,m.MIGHT):
   b=self.board(c);self.assertFalse(any(s[0]=='announce_spell' for s in b.steps));self.assertTrue(any(s[0]=='resolve' for s in b.steps));self.assertTrue(any(s[0]=='assert_stack' and s[5]==1 for s in b.steps));self.assertEqual(sum(s[0]=='cast' for s in b.steps),1)
  self.assertEqual(sum(s[0]=='announce_spell' for s in self.board(m.SENTINELS).steps),1)
  self.assertEqual(sum(s[0]=='announce_spell' for s in self.board(m.STONE).steps),2)

 def test_Flame_avoids_unsettled_damage_pause_and_keeps_total_effect(self):
  b=self.board(m.FLAME);resolve=next(i for i,s in enumerate(b.steps) if s[0]=='resolve');self.assertTrue(any(s[0]=='assert_stack' and s[5]==1 for s in b.steps[:resolve]));self.assertFalse(any(s[0]=='assert_life' and s[4]==1 for s in b.steps[next(i for i,s in enumerate(b.steps) if s[0]=='cast'):resolve]));self.assertTrue(any(s[0]=='assert_life' and s[4]==1 and s[5]==16 for s in b.steps[resolve:]));self.assertEqual(sum(o['name']=='Surging Flame' and o['zone']=='graveyard' for o in b.objects.values()),2)

 def variant(self,c,v):return m.trial(c,self.names[c],v,self.rows,self.o)
 def test_full_bounded_matrix_and_preserved_control_scope(self):
  self.assertEqual(sum(map(len,m.VARIANTS.values())),72)
  for c in m.SOURCES:
   self.assertEqual(m.VARIANTS[c][0],m.CONTROL_VARIANTS[c][0]);self.assertEqual(len(set(m.VARIANTS[c])),len(m.VARIANTS[c]))
   for v in m.VARIANTS[c]:
    b=self.variant(c,v);self.assertFalse({'set_life','set_tapped','add_counter','set_card_available','bind_internal_effect'}&{s[0] for s in b.steps});self.assertTrue(any(s[0]=='cast' for s in b.steps))
 def test_short_and_wrong_color_use_actual_cast_rejection(self):
  for c in m.SOURCES:
   for v in ('short_0',)+(() if c==m.STONE else ('wrong_color_0',)):
    b=self.variant(c,v);self.assertEqual(b.objects['source']['zone'],'hand');self.assertEqual(b.life,[20,20]);self.assertEqual([s[5] for s in b.steps if s[0]=='cast'],[0]);self.assertFalse(any(s[0].startswith('choose_') for s in b.steps));self.assertEqual(b.objects['copy']['zone'],'library');self.assertEqual(sum(b.pools[0]),sum(m.cost_from_oracle(self.o[self.names[c]]))-(v=='short_0'))
 def test_Pass_retains_real_matching_library_card_and_bottom_order(self):
  for c in m.SOURCES:
   b=self.variant(c,'decline_0');self.assertFalse(b.child);self.assertEqual(b.objects['copy']['zone'],'library');self.assertEqual(b.library[0][0],'copy');self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[1]);self.assertEqual(sum(s[0]=='choose_zone_card' for s in b.steps),3)
 def test_library_size_zero_one_and_four_are_genuine_physical_inputs(self):
  for c in m.SOURCES:
   empty=self.variant(c,'empty_library_0');self.assertEqual(empty.library[0],[]);self.assertFalse(any(s[0] in ('choose_zone','choose_zone_card','choose_dialog') for s in empty.steps))
   one=self.variant(c,'one_match_0');self.assertTrue(one.child);self.assertEqual(one.library[0],[]);self.assertEqual(sum(s[0]=='choose_zone' for s in one.steps),1);self.assertFalse(any(s[0]=='choose_zone_card' for s in one.steps))
   small=self.variant(c,'small_library_0');self.assertEqual([small.objects[r]['name'] for r in small.library[0]],['Forest']);self.assertEqual(sum(s[0]=='choose_zone' for s in small.steps),1);self.assertFalse(any(s[0]=='choose_zone_card' for s in small.steps))
 def test_actor1_no_match_has_actual_main_turn_and_headless_information_actor(self):
  for c in m.SOURCES:
   b=self.variant(c,'no_match_1');self.assertEqual(b.owner,1);self.assertTrue(any(s[0]=='turn' and s[4]==1 for s in b.steps));self.assertEqual([s[4] for s in b.steps if s[0]=='choose_zone'],[0]);self.assertEqual({s[4] for s in b.steps if s[0]=='choose_zone_card'},({0,1} if c==m.DEMENTIA else {1}));self.assertFalse(b.child);self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps))
 def test_return_owner_and_independent_Aura_targets_and_loss(self):
  b=self.variant(m.AETHER,'foreign_owner_0');self.assertTrue(all(b.objects[r]['player']==1 and b.objects[r]['zone']=='hand' and b.true_owner[r]==1 for r in ('parent_target','child_target')))
  b=self.variant(m.AETHER,'own_target_0');self.assertTrue(all(b.objects[r]['player']==0 and b.objects[r]['zone']=='hand' for r in ('parent_target','child_target')))
  b=self.variant(m.MIGHT,'foe_host_0');self.assertEqual(b.objects['host']['player'],1);self.assertEqual(b.stats('host'),[6,6])
  b=self.variant(m.MIGHT,'distinct_hosts_0');self.assertEqual(b.stats('host'),[4,4]);self.assertEqual(b.stats('child_host'),[4,4])
  b=self.variant(m.MIGHT,'remove_aura_0');self.assertEqual(b.stats('host'),[4,4]);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['copy']['zone'],'battlefield')
  b=self.variant(m.MIGHT,'remove_host_0');self.assertEqual(b.objects['host']['zone'],'hand');self.assertTrue(all(b.objects[r]['zone']=='graveyard' for r in ('source','copy')))
 def test_granted_owned_spell_scope_removal_and_nonspell_land(self):
  for v in ('remove_provider_0','foreign_cast_0','land_play_0'):
   b=self.variant(m.STONE,v);self.assertFalse(b.child);self.assertEqual(b.objects['copy']['zone'],'library');self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps));self.assertEqual(sum(s[0]=='choose_zone' for s in b.steps),int(v=='remove_provider_0'));self.assertEqual(sum(s[0]=='choose_zone_card' for s in b.steps),3*int(v=='remove_provider_0'))
  b=self.variant(m.STONE,'land_play_0');self.assertEqual(b.objects['carrier']['zone'],'battlefield');self.assertTrue(any(s[0]=='play_land' and s[1]=='carrier' for s in b.steps))
  b=self.variant(m.STONE,'creature_carrier_0');self.assertTrue(b.child);self.assertEqual(b.stats('carrier'),[2,2]);self.assertEqual(b.objects['copy']['zone'],'battlefield')
  b=self.variant(m.STONE,'opposing_provider_0');self.assertTrue(b.child);self.assertEqual(b.life,[20,14]);self.assertEqual(b.objects['other_provider']['player'],1)
 def test_counter_retains_child_and_final_damage_and_discard_effects(self):
  for c in (m.SENTINELS,m.STONE):
   b=self.variant(c,'counter_0');self.assertEqual(b.objects[b.carrier]['zone'],'graveyard');self.assertEqual(b.objects['copy']['zone'],'battlefield' if c==m.SENTINELS else 'graveyard');self.assertEqual(b.life,[20,20] if c==m.SENTINELS else [20,17]);self.assertTrue(any(s[0]=='cast_response' for s in b.steps))
  b=self.variant(m.FLAME,'creature_lethal_0');self.assertEqual(b.objects['damage_target']['zone'],'graveyard');self.assertEqual(b.life,[20,20])
  b=self.variant(m.FLAME,'surviving_targets_0');self.assertEqual(b.damage,dict(child_target=2,parent_target=2));self.assertTrue(all(b.objects[r]['zone']=='battlefield' for r in ('child_target','parent_target')))
  b=self.variant(m.FLAME,'self_damage_0');self.assertEqual(b.life,[16,20])
  b=self.variant(m.DEMENTIA,'self_target_0');self.assertEqual(b.discarded,2);self.assertEqual(sum(s[0]=='choose_zone_card' and s[5]==self.rows['Forest']['csvid'] for s in b.steps),4)
  b=self.variant(m.DEMENTIA,'empty_hand_0');self.assertEqual(b.discarded,0);self.assertTrue(b.child)

 def test_Stone_removal_spell_itself_gets_Ripple_before_source_dies(self):
  b=self.variant(m.STONE,'remove_provider_0');start=next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='removal');end=next(i for i in range(start,len(b.steps)) if b.steps[i][0]=='resolve');choices=[(s[0],s[4],s[5]) for s in b.steps[start:end] if s[0].startswith('choose_')];self.assertEqual(choices,[('choose_zone',0,0)]+[('choose_zone_card',0,self.rows[n]['csvid']) for n in ('Lightning Bolt','Forest','Island')]);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['copy']['zone'],'library');self.assertEqual(b.objects['removal']['zone'],'graveyard');self.assertEqual(b.life,[20,17]);self.assertFalse(b.child)
