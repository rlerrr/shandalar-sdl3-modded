"""Independent Oracle, ownership, fee and real-action guards for the bounce pilot."""
from copy import deepcopy
import unittest
import activated_bounce_transitions_recipes as m
class Guards(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'}
  cls.oracle={n:p['oracle'] for group in ('sources','witnesses') for n,p in m.pins()[group].items()}
 def scene(self,cid,mode,p=0):
  n=next(n for n,r in self.rows.items() if r['csvid']==cid)
  s=m.Scene(self.rows[n],p,mode,self.rows,self.oracle);s.play();return s
 def test_whole_oracle_mutation_rejected(self):
  for n,p in m.pins()['sources'].items():
   record=deepcopy(p['oracle']);record['oracle_text']+=' Draw a card.'
   with self.assertRaises(ValueError):m.shape(record,p['registry']['csvid'])
 def test_registry_mutation_rejected(self):
  rows=deepcopy(self.rows);rows['Seal of Removal']['handler']='manalinkeh_card_dummy'
  with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,rows)
 def test_cost_mutation_rejected(self):
  for n,p in m.pins()['sources'].items():
   d=dict(family=m.FAMILY,version=2,oracle_text=p['oracle']['oracle_text'],params=m.shape(p['oracle'],p['registry']['csvid']),variants=m.variants(dict(csvid=p['registry']['csvid'])))
   d['params']['cost']=[9]*6
   with self.assertRaises(ValueError):m.spec(d,p['oracle'])
 def test_real_source_costs_and_no_mock_state(self):
  for cid in m.MODES:
   for mode,p in m.mode_seats(cid):
    s=self.scene(cid,mode,p)
    self.assertTrue(any(v[:2]==('play_land' if 'Land' in self.oracle[s.name]['type_line'] else 'cast','source') for v in s.steps))
    self.assertFalse(any(v[0].startswith('set_') and v[0]!='set_mana' for v in s.steps))
    self.assertNotIn('destroy',[v[0] for v in s.steps])
 def test_serialize_every_typed_step(self):
  for cid in m.MODES:
   for mode,p in m.mode_seats(cid):
    s=self.scene(cid,mode,p);shaped=list(m.shaped_steps(s.steps));self.assertEqual(len(shaped),len(s.steps))
    for raw,step in zip(s.steps,shaped):
     if raw[0] in ('require_card','require_can_activate','require_activation_mode','discard_policy'):self.assertEqual(step['value'],raw[5])
 def test_seal_sacrificed_before_return(self):
  for p in (0,1):
   s=self.scene(m.SEAL,'enemy',p);self.assertEqual(s.cards['source'][2],'graveyard');self.assertEqual(s.cards['target'][1:],(1-p,'hand'))
   a=next(i for i,v in enumerate(s.steps) if v[:2]==('activate','source'))
   r=next(i for i in range(a,len(s.steps)) if s.steps[i][0]=='resolve')
   self.assertTrue(any(v[:2]==('require_card','target') and v[3]=='in_play' for v in s.steps[a:r]))
 def test_foreign_target_returns_original_owner(self):
  for cid in (m.SEAL,m.BOUNCER,m.ROUTES):
   for p in (0,1):
    s=self.scene(cid,'foreign_owner',p);self.assertEqual(s.cards['target'][1:],(1-p,'hand'))
    self.assertEqual(s.cards['steal'][1:],(p,'graveyard'))
    self.assertTrue(any(v[:2]==('cast','steal') for v in s.steps))
 def test_foreign_source_returns_original_owner(self):
  for p in (0,1):
   s=self.scene(m.SPIRIT,'foreign_source',p);self.assertEqual(s.cards['source'][1:],(p,'hand'))
   self.assertEqual(s.cards['steal'][1:],(1-p,'graveyard'))
   cast=next(i for i,v in enumerate(s.steps) if v[:2]==('cast','steal'))
   self.assertEqual([v[4] for v in s.steps[:cast] if v[0]=='turn'][-1],1-p)
 def test_printed_lab_fee_independent(self):
  for p in (0,1):
   s=self.scene(m.LAB,'printed_fee',p)
   self.assertIn(('set_mana','','','',p,1,0,0,0),s.steps)
   self.assertIn(('set_mana','','','',p,1,0,0,2),s.steps)
   self.assertFalse(any(v[0]=='set_mana' and v[4]==p and v[8]==0 and v[5]>1 for v in s.steps))
   self.assertTrue(any(v[0]=='require_activation_mode' and v[5]==1 for v in s.steps))
 def test_discard_is_paid_before_draw(self):
  for p in (0,1):
   s=self.scene(m.ROUTES,'draw',p);self.assertEqual(s.cards['discard'][2],'graveyard');self.assertEqual(s.cards['own_top'][2],'hand')
   self.assertEqual(sum(v[0]=='choose_zone_card' for v in s.steps),1)
 def test_shard_choices_not_ai_strategy(self):
  self.assertEqual([p for mode,p in m.mode_seats(m.SHARD) if mode=='paid_tax'],[0])
  paid=self.scene(m.SHARD,'paid_tax');declined=self.scene(m.SHARD,'declined_tax')
  self.assertEqual(paid.cards['target'][2],'battlefield');self.assertEqual(declined.cards['target'][2],'hand')
  self.assertTrue(any(v[0]=='choose_dialog' and v[5]==0 for v in paid.steps))
  self.assertTrue(any(v[0]=='choose_dialog' and v[5]==1 for v in declined.steps))
 def test_tapped_is_actual_paid_icy(self):
  for cid in (m.SPIRIT,m.SHARD,m.BOUNCER,m.LAB):
   s=self.scene(cid,'tapped');self.assertTrue(any(v[:2]==('cast','tapper') for v in s.steps))
   self.assertTrue(any(v[:2]==('activate','tapper') for v in s.steps));self.assertEqual(s.cards['tapper'][2],'battlefield')
 def test_sickness_does_not_restrict_spirit_zero_cost(self):
  s=self.scene(m.SPIRIT,'return');self.assertFalse(any(v[0]=='advance_turn' for v in s.steps));self.assertEqual(s.cards['source'][2],'hand')
 def test_source_mana_and_normal_recast_are_real(self):
  lab=self.scene(m.LAB,'mana');self.assertTrue(any(v[:2]==('activate','source') for v in lab.steps))
  spirit=self.scene(m.SPIRIT,'recast');self.assertTrue(any(v[:2]==('cast','again') for v in spirit.steps))

 def test_spirit_resolution_has_no_recovered_debug_dialog(self):
  for cid,mode in ((m.SPIRIT,'return'),(m.SPIRIT,'tapped'),(m.SPIRIT,'recast'),(m.SPIRIT,'foreign_source')):
   s=self.scene(cid,mode,0 if mode=='foreign_source' else 1)
   self.assertEqual(sum(v[0]=='choose_dialog' and v[4]==1 and v[5]==0 for v in s.steps),0)
 def test_short_fee_has_no_ready_producer(self):
  for p in (0,1):
   s=self.scene(m.ROUTES,'short_fee',p)
   self.assertIn(('target',p,1,164,1),s.setup)
   self.assertFalse(any(v[0]=='set_mana' and v[5] for v in s.steps[30:]))

class CompositionGuards(unittest.TestCase):
 setUpClass=Guards.__dict__['setUpClass']
 scene=Guards.scene
 def test_exact_full_population(self):
  self.assertEqual(len(m.MODES),33)
  self.assertEqual(len(m.ORIGINAL),6)
  self.assertEqual(set(p['registry']['csvid'] for p in m.pins()['sources'].values()),set(m.MODES))
 def test_nonmana_sacrifices_are_real(self):
  for cid in (m.BARRIN,m.ORB):
   for p in (0,1):
    s=self.scene(cid,'self_cost',p);self.assertEqual(s.cards['source'][2],'graveyard');self.assertEqual(s.cards['target'][1:],(1-p,'hand'))
    a=next(i for i,v in enumerate(s.steps) if v[:2]==('activate','source'))
    r=next(i for i in range(a,len(s.steps)) if s.steps[i][0]=='resolve')
    self.assertTrue(any(v[0]=='assert_zone_multiplicity' and v[6]==3 for v in s.steps[a:r]))
 def test_foreign_island_returns_to_original_owner_as_cost(self):
  for p in (0,1):
   s=self.scene(m.SHORE,'foreign_island',p);self.assertEqual(s.cards['first'][1:],(1-p,'hand'));self.assertEqual(s.cards['second'][1:],(p,'hand'))
   self.assertEqual(s.cards['steal'][2],'graveyard');self.assertEqual(s.id('second'),2101)
 def test_sunburst_uses_real_colored_cast(self):
  for p in (0,1):
   s=self.scene(m.CRUSHER,'three_colors',p)
   self.assertEqual(sum(v[0]=='choose_mana' for v in s.steps),9 if p==0 else 0)
   self.assertTrue(any(v[:2]==('assert_card','source') and v[3]=='plus1_counters' and v[5]==3 for v in s.steps))
   self.assertFalse(any('counter' in v[0] and v[0]!='assert_counter' for v in s.steps))
 def test_real_response_has_real_spell_parent(self):
  for cid in (m.DARTING,m.MASTERMIND):
   for p in (0,1):
    s=self.scene(cid,'response',p);ops=[v[:2] for v in s.steps]
    self.assertLess(ops.index(('announce_spell','removal')),ops.index(('activate_response','source')))
    self.assertEqual(s.cards['source'][1:],(p,'hand'));self.assertEqual(s.cards['removal'][1:],(1-p,'graveyard'))
 def test_global_sliver_cost_actor_and_native_link(self):
  for p in (0,1):
   s=self.scene(m.HIBERNATION,'enemy_sliver',p)
   self.assertEqual(s.life[1-p],18);self.assertEqual(s.life[p],20)
   self.assertIn(('activate_linked_legacy','source','','',1-p,1,0,1,0),s.steps)
   self.assertEqual(s.cards['ally'][1:],(1-p,'hand'))
 def test_grant_expiry_uses_actual_cleanup(self):
  for cid in (m.KNACK,m.HELIX):
   s=self.scene(cid,'expiry');self.assertEqual(s.cards['source'][2],'graveyard')
   self.assertTrue(any(v[0]=='cleanup' for v in s.steps))
   self.assertEqual([v[5] for v in s.steps if v[0]=='can_activate_granted_legacy'],[1,0])
 def test_grandeur_cost_and_all_four_destinations(self):
  for p in (0,1):
   s=self.scene(m.LINESSA,'grandeur',p);self.assertEqual(s.cards['duplicate'][2],'graveyard')
   for ref in ('creature','artifact','enchantment','land'):self.assertEqual(s.cards[ref][1:],(1-p,'hand'))
 def test_time_elemental_true_block_and_attack_delayed_sacrifice(self):
  for mode in ('attack','block'):
   for p in (0,1):
    s=self.scene(m.TIME,mode,p);self.assertEqual(s.life[p],15);self.assertEqual(s.cards['source'][2],'graveyard')
    self.assertTrue(any(v[0]=='end_combat_step' for v in s.steps))
    self.assertFalse(any(v[0]=='end_combat' for v in s.steps))
    if mode=='block':self.assertIn(('block','source','attacker','',0,1,0,0,0),s.steps)
 def test_snow_boundary_and_controller(self):
  a=self.scene(m.HEIDAR,'four_snow');b=self.scene(m.HEIDAR,'three_snow');c=self.scene(m.HEIDAR,'foe_snow')
  self.assertEqual(sum(v[3]==2101 for v in a.setup),4);self.assertEqual(sum(v[3]==2101 for v in b.setup),3)
  self.assertTrue(all(v[1]==1 for v in c.setup if v[3]==2101))
  self.assertEqual(b.cards['target'][2],'battlefield');self.assertEqual(c.cards['target'][2],'battlefield')
 def test_cascade_strict_threshold_and_random_bottom(self):
  for p in (0,1):
   s=self.scene(m.HORN,'cascade_threshold',p);self.assertEqual(s.cards['child'][2],'battlefield');self.assertEqual(s.cards['equal_mv'][2],'library')
   self.assertEqual(s.zones[p]['library'][0],'suffix');self.assertTrue(s.unordered_bottom)
   lib=[v for v in s.steps if v[0]=='assert_zone_card' and v[4]==p and v[6]==2]
   self.assertEqual([v[7] for v in lib],[0])
 def test_explicit_gaps_do_not_become_false_claims(self):
  self.assertIn('X=0',' '.join(m.GAPS[m.ALEXI]))
  self.assertTrue('effect.player != host.player' in ' '.join(m.GAPS[m.HELIX]))

class RuntimeFixtureGuards(unittest.TestCase):
 setUpClass=Guards.__dict__['setUpClass']
 scene=Guards.scene
 def test_mastermind_foreign_owner_is_really_foreign_before_control(self):
  for p in (0,1):
   s=self.scene(m.MASTERMIND,'foreign_owner',p)
   self.assertIn(('target',1-p,1,110,0),s.setup)
   self.assertEqual(s.cards['target'][1:],(1-p,'hand'))
   self.assertEqual(s.cards['steal'][1:],(p,'graveyard'))
   cast=next(i for i,v in enumerate(s.steps) if v[:2]==('cast','steal'))
   self.assertEqual([v[4] for v in s.steps[:cast] if v[0]=='turn'][-1],p)
 def test_oboro_ai_real_mana_without_unoffered_menu_intent(self):
  s=self.scene(m.OBORO,'mana',1)
  self.assertFalse(any(v[0] in ('choose_activation_mode','require_activation_mode') for v in s.steps))
  self.assertTrue(any(v[:2]==('activate','source') for v in s.steps))
  self.assertIn(('assert_mana','','','',1,1,0,0,2),s.steps)
  self.assertTrue(any(v[:2]==('assert_card','source') and v[3]=='tapped' and v[5]==1 for v in s.steps))
  human=self.scene(m.OBORO,'mana',0)
  self.assertTrue(any(v[0]=='choose_activation_mode' for v in human.steps))

if __name__=='__main__':unittest.main()
