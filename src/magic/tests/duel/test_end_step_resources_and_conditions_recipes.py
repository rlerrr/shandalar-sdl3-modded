"""Focused contract and real-action regressions for the eight end-step pilots."""
from copy import deepcopy
import unittest
import end_step_resources_and_conditions_recipes as m

class EndStepContract(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  p=m.profiles();cls.oracle={n:r['oracle'] for n,r in (p['sources']|p['witnesses']).items()};cls.rows={n:r['registry'] for n,r in (p['sources']|p['witnesses']).items()};cls.names={r['csvid']:n for n,r in cls.rows.items()}
 def board(self,cid,mode,seat=0):return m.trial(cid,self.names[cid],mode+'_'+str(seat),self.rows,self.oracle)
 def test_whole_record_and_integer_version(self):
  for n,p in m.profiles()['sources'].items():
   shape=m.classify(p['oracle'],p['registry']['csvid']);d=dict(family=m.FAMILY,version=2,params=shape,oracle_text=p['oracle']['oracle_text'],variants=m.variants(shape));m.spec(d,p['oracle'])
   for version in (True,2.0,'2'):
    bad=dict(d,version=version)
    with self.assertRaises(ValueError):m.spec(bad,p['oracle'])
   for key in ('oracle_text','mana_cost','type_line','keywords'):
    bad=deepcopy(p['oracle']);bad[key]=list(bad.get(key,[]))+['mutation'] if key=='keywords' else 'changed'
    with self.assertRaises(ValueError):m.classify(bad,p['registry']['csvid'])
 def test_witness_identity_is_exact(self):
  m.validate_witnesses(self.oracle,self.rows);bad=deepcopy(self.rows);bad['Demon']['csvid']+=1
  with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,bad)
 def test_temporary_power_qualifies_before_real_cleanup(self):
  b=self.board(m.DRUM,'temporary5');ops=[s[0] for s in b.steps];end=ops.index('advance_turn');self.assertIn('choose_trigger_source',ops[:end]);self.assertIn('choose_dialog',ops[:end]);self.assertEqual(sum(o['name']=='Forest' and o['zone']=='hand' for o in b.objects.values()),1)
  self.assertEqual(b.boost,{});self.assertNotIn('cleanup',ops);self.assertNotIn('reset_death_history',ops)
 def test_real_loss_and_healing_not_net_loss(self):
  b=self.board(m.SYGG,'healed',1);self.assertEqual(b.life[b.foe],22);self.assertEqual(len(b.library[b.owner]),15);self.assertEqual(sum(s[0]=='cast' for s in b.steps),3)
  b=self.board(m.SYGG,'nondamage3',1);self.assertEqual(len(b.library[b.owner]),15);self.assertTrue(any(o['name']=='Bump in the Night' and o['zone']=='graveyard' for o in b.objects.values()))
 def test_land_mana_is_really_spent_before_turn(self):
  for color in ('black','blue','green','red','white'):
   b=self.board(m.GLIMMER,'mana_'+color,1);self.assertEqual(b.pools,[list(m.ZERO),list(m.ZERO)]);self.assertEqual(b.objects['spend']['zone'],'graveyard');self.assertTrue(b.tapped['source']);self.assertEqual(sum(s[0]=='activate' for s in b.steps),1)
 def test_true_owner_shuffle_and_real_offturn_permission(self):
  b=self.board(m.BLITZ,'foreign_owner',1);self.assertEqual(b.objects['source']['player'],0);self.assertEqual(b.objects['source']['zone'],'library');self.assertEqual(b.shuffles,[1,0])
  b=self.board(m.BLITZ,'opponent_end');ops=[s[0] for s in b.steps];self.assertEqual(sum(o['name']=='Leyline of Anticipation' and o['zone']=='battlefield' for o in b.objects.values()),1);self.assertLess(ops.index('advance_turn'),next(i for i,s in enumerate(b.steps) if s[0]=='activate' and s[1]=='flash'));self.assertTrue(any(s[0]=='choose_zone_card' and s[5]==m.BLITZ for s in b.steps))
  b=self.board(m.GLIMMER,'foreign_owner',1);self.assertEqual(b.objects['source']['player'],0);self.assertEqual(b.objects['source']['zone'],'graveyard')
 def test_unique_hybrid_payment_has_no_unoffered_dialog(self):
  for mode,pool in [('damage3',[0,0,2,0,0,0]),('hybrid_black',[0,2,0,0,0,0]),('hybrid_mixed',[0,1,1,0,0,0])]:
   b=self.board(m.SYGG,mode);self.assertFalse(any(s[0]=='choose_payment' for s in b.steps));cast=next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='source');self.assertEqual([s[5] for s in b.steps[cast-7:cast-1]],pool);self.assertTrue(any(s[0]=='assert_mana' and s[4]==0 and s[5]==0 for s in b.steps[cast+1:cast+8]))
 def test_optional_human_and_ai_allocation_are_narrow(self):
  self.assertNotIn('decline_1',m.variants(dict(csvid=m.SYGG)));self.assertNotIn('trample_1',m.variants(dict(csvid=m.BLITZ)))
  b=self.board(m.BLITZ,'trample');self.assertEqual(sum(s[0]=='choose_target' and s[1].startswith('blocker') for s in b.steps),7);self.assertEqual(b.life[b.foe],17)
 def test_snapshot_replays_real_actions(self):
  b=self.board(m.ADVOCATE,'own');ops=[s[0] for s in b.steps];self.assertEqual(ops[0],'capture');self.assertEqual(ops[-1],'assert_recorded_state');record=ops.index('record_state');restore=ops.index('restore');self.assertEqual(b.steps[1:record],b.steps[restore+1:-1])

class ExpansionContract(unittest.TestCase):
 setUpClass=classmethod(EndStepContract.setUpClass.__func__)
 board=EndStepContract.board
 def test_short_cast_has_no_own_land_to_cover_generic_shortage(self):
  for cid in (m.MONSOON,m.TROUBLESOME):
   for seat in (0,1):
    b=self.board(cid,'cast_short',seat);self.assertFalse(any(o['zone']=='battlefield' and o['player']==seat and 'Land' in b.oracle[o['name']]['type_line'] for o in b.objects.values()));self.assertTrue(any(s[0]=='cast' and s[1]=='source' and s[5]==0 for s in b.steps));self.assertEqual(b.objects['source']['zone'],'hand')
 def test_corrected_protocols_and_real_flying_geometry(self):
  b=self.board(m.SIRE,'both',1);self.assertEqual([s[4] for s in b.steps if s[0]=='choose_zone_card'],[0,0])
  b=self.board(m.SHRIEKER,'trample');self.assertTrue(all('Flying' in b.oracle[b.objects[r]['name']]['keywords'] for r in ('block0','block1')))
  b=self.board(m.HELLION,'block',1);self.assertNotIn('Flying',b.oracle[b.objects['enemy']['name']]['keywords'])
  b=self.board(m.IMPATIENCE,'countered',1);self.assertFalse(any(s[0]=='choose_target' and s[1]=='spell' for s in b.steps));self.assertTrue(any(s[0]=='cast_response' for s in b.steps))
  b=self.board(m.FIRESTOKER,'walker',1);self.assertEqual(b.objects['walker']['zone'],'battlefield');self.assertTrue(any(s[0]=='choose_target' and s[1]=='walker' for s in b.steps))
 def test_all_primaries_and_declared_variants(self):
  self.assertEqual(len(m.SOURCES),40);self.assertEqual(len(m.PILOT_IDS),8)
  for n,p in m.profiles()['sources'].items():
   self.assertNotEqual(p['registry']['handler'],'card_dummy');self.assertEqual(p['oracle']['layout'],'normal');shape=m.classify(p['oracle'],p['registry']['csvid']);self.assertTrue(m.variants(shape))
 def test_unique_bolster_and_real_declaration(self):
  b=self.board(m.GENERAL,'three',1);self.assertEqual(b.counters['least'],3);self.assertEqual(sum(s[0]=='attack' for s in b.steps),3);self.assertFalse(any(s[0]=='choose_target' for s in b.steps));self.assertEqual(b.life,[20,20])
 def test_counter_threshold_comes_from_real_land_entry(self):
  b=self.board(m.TRUMPETER,'land_counter');self.assertEqual(b.counters['source'],1);self.assertEqual(b.counters['counter_land'],1);self.assertTrue(any(s[0]=='play_land' and s[1]=='counter_land' for s in b.steps));self.assertFalse(any(s[0]=='add_counter' for s in b.steps))
 def test_special_counters_have_real_removal_controls(self):
  for cid in (m.RESISTANCE,m.CINDER,m.SERPENT):
   b=self.board(cid,'remove_counters',1);self.assertEqual(b.objects['hexmage']['zone'],'graveyard');self.assertTrue(any(s[0]=='activate' and s[1]=='hexmage' for s in b.steps));self.assertEqual(b.extra.get('source',(0,0)),(0,0))
 def test_feed_uses_precleanup_toughness_and_real_sacrifice(self):
  b=self.board(m.FEED,'boosted',1);self.assertEqual(len(b.token_stats),5);self.assertEqual(b.objects['victim']['zone'],'graveyard');self.assertFalse(any(s[0]=='choose_target' and s[1]=='victim' for s in b.steps[b.steps.index(next(s for s in b.steps if s[0]=='cast' and s[1]=='growth'))+1:]));self.assertTrue(all(v==(2,2) for v in b.token_stats.values()))
 def test_x_entry_cost_and_actual_expiry(self):
  b=self.board(m.SERPENT,'x2',1);self.assertEqual(b.extra['source'],(2,0));self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertTrue(any(s[0]=='choose_x' and s[5]==2 for s in b.steps));self.assertTrue(any(s[0]=='assert_card' and s[1]=='source' and s[3]=='power' and s[5]==4 for s in b.steps))
 def test_lifelink_creates_angel_with_true_keyword_combat(self):
  b=self.board(m.ANGEL,'activate_combat',1);self.assertEqual(b.life[b.owner],25);self.assertEqual(list(b.token_stats.values()),[(4,4)]);self.assertEqual(next(iter(b.token_keys.values()))['keys'],{'Flying','Vigilance'});self.assertTrue(any(s[0]=='block' and s[1]=='ground' and s[5]==0 for s in b.steps))
 def test_permission_expiry_and_other_horse_scope(self):
  b=self.board(m.DESPAIR,'removed_gain');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.life[b.foe],25)
  b=self.board(m.SUNMARE,'source_unprotected');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['horse']['zone'],'graveyard')
 def test_ludevic_loss_is_source_controller_relative(self):
  b=self.board(m.LUDEVIC,'own_loss',1);self.assertEqual(len(b.library[b.owner]),16)
  b=self.board(m.LUDEVIC,'opponent_end',1);self.assertEqual(len(b.library[b.foe]),15)
 def test_depravity_air_block_has_a_live_retained_blocker(self):
  b=self.board(m.DEPRAVITY,'flight',1);self.assertEqual(b.objects['ground']['zone'],'battlefield');self.assertTrue(any(s[0]=='block' and s[1]=='ground' and s[5]==0 for s in b.steps))

if __name__=='__main__':unittest.main()
