"""Meaningful identity, Oracle-timing, ownership and cost-order guards."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest
ROOT=next(p for p in Path(__file__).resolve().parents if (p/'src/magic/tests/duel').is_dir())
sys.path.append(str(ROOT/'src/magic/tests/duel'))
import activated_graveyard_reanimation_recipes as m

class OracleGuards(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'}
  cls.oracle={name:pin['oracle'] for group in ('sources','witnesses') for name,pin in m.pins()[group].items()}
 def scene(self,cid,mode,actor=0):
  name=next(n for n,p in m.pins()['sources'].items() if p['registry']['csvid']==cid)
  s=m.Scene(self.rows[name],actor,mode,self.rows,self.oracle);s.play();return s
 def test_whole_oracle_mutation_rejected(self):
  for name,pin in m.pins()['sources'].items():
   original=pin['oracle'];changed=deepcopy(original);changed['oracle_text']+=' Additional clause.'
   with self.assertRaises(ValueError):m.shape(changed,pin['registry']['csvid'])
 def test_registry_mutation_rejected(self):
  rows=deepcopy(self.rows);rows['Reassembling Skeleton']['handler']='manalinkeh_card_dummy'
  with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,rows)
 def test_cage_denies_return_not_activation(self):
  for p in (0,1):
   s=self.scene(m.SKELETON,'cage',p)
   self.assertIn(('require_can_activate_graveyard','source','','',0,1,0,0,0),s.steps)
   self.assertEqual(s.cards['source'][2],'graveyard')
   self.assertFalse(any(v[0]=='bind_permanent' for v in s.steps))
 def test_pending_return_not_removed_as_cost(self):
  s=self.scene(m.SKELETON,'paid_return');i=next(i for i,v in enumerate(s.steps) if v[:2]==('activate_graveyard','source'))
  end=next(i for i in range(i+1,len(s.steps)) if s.steps[i][0]=='resolve')
  self.assertTrue(any(v[0]=='assert_zone_card' and v[5]==11165 and v[6]==3 for v in s.steps[i:end]))
 def test_sedris_never_uses_wrong_battlefield_proxy(self):
  for p in (0,1):
   s=self.scene(m.SEDRIS,'haste_attack',p)
   self.assertFalse(any(v[:2]==('activate','source') for v in s.steps))
   gate=next(i for i,v in enumerate(s.steps) if v[:2]==('require_can_activate_graveyard','target'))
   self.assertTrue(all(v[0] not in ('choose_dialog','activate_graveyard') for v in s.steps[:gate]))
   self.assertNotIn('unearth',self.oracle['Hill Giant']['oracle_text'].lower())
 def test_forecast_once_retains_second_legal_target(self):
  s=self.scene(m.REBIRTH,'forecast_once');self.assertEqual(s.cards['second'][2],'graveyard')
  self.assertEqual(self.oracle['Raging Goblin']['mana_cost'],'{R}')
  self.assertTrue(any(v[:2]==('can_activate_hand','source') and v[5]==0 for v in s.steps))
 def test_emblem_requires_accrued_real_loyalty(self):
  s=self.scene(m.DARETTI,'emblem_artifact');self.assertEqual(sum(v[0]=='advance_turn' for v in s.steps),8)
  self.assertEqual([v[3] for v in s.steps if v[0]=='choose_activation_mode'],['Discard & draw']*4+['Emblem'])
  self.assertFalse(any(v[0].startswith('set_') and v[0]!='set_mana' for v in s.steps))
 def test_foreign_nightmare_returns_original_owner_hand(self):
  s=self.scene(m.NIGHTMARE,'borrowed_source');self.assertEqual(s.cards['source'][1:],(s.actor,'hand'))
  self.assertTrue(any(v[:2]==('cast','steal') for v in s.steps))
  self.assertTrue(any(v[:2]==('activate','borrowed') for v in s.steps))
 def test_nonzero_grave_position_preserved(self):
  s=self.scene(m.NECRO,'grave_position');self.assertEqual(s.setup[-1][0],'target')
  self.assertTrue(any(v[0]=='assert_zone_card' and v[5]==s.rows['Hill Giant']['csvid'] and v[7]==1 for v in s.steps))
 def test_sorcery_denials_are_real_combat_windows(self):
  for cid in (m.NIGHTMARE,m.SEDRIS):
   for actor in (0,1):
    s=self.scene(cid,'sorcery_denied',actor)
    gate=next(i for i,v in enumerate(s.steps) if v[0] in ('require_can_activate','require_can_activate_graveyard'))
    before=[v[0] for v in s.steps[:gate]];after=[v[0] for v in s.steps[gate:]]
    self.assertIn('advance_combat',before);self.assertNotIn('combat_damage',before)
    self.assertNotIn('end_combat',before);self.assertIn('combat_damage',after);self.assertIn('end_combat',after)
 def test_reanimated_sacrifice_uses_live_bound_alias(self):
  s=self.scene(m.NIGHTMARE,'repeat',0)
  self.assertIn(('choose_target','returned','','',0,0,0,0,0),s.steps)
  self.assertFalse(any(v[:2]==('choose_target','target') for v in s.steps))
 def test_all_actual_modes_have_typed_serialization(self):
  for cid in m.MODES:
   for mode,p in m.mode_seats(cid):
    s=self.scene(cid,mode,p);shaped=list(m.shaped_steps(s.steps));self.assertEqual(len(shaped),len(s.steps))
    for raw,step in zip(s.steps,shaped):
     if raw[0] in ('require_can_activate_graveyard','activate_graveyard','require_can_activate_hand','activate_hand','require_can_activate','require_card'):
      self.assertEqual(step['value'],raw[5])
class NovelCompositionGuards(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  OracleGuards.setUpClass();cls.rows=OracleGuards.rows;cls.oracle=OracleGuards.oracle
 def scene(self,cid,mode,p=0):
  name=next(n for n,pin in m.pins()['sources'].items() if pin['registry']['csvid']==cid)
  s=m.Scene(self.rows[name],p,mode,self.rows,self.oracle);s.play();return s
 def test_rats_unique_discard_policy_has_no_duplicate_plan(self):
  for p in (0,1):
   s=self.scene(m.NOREST,'discarded',p);cast=next(i for i,v in enumerate(s.steps) if v[:2]==('cast','discard'))
   self.assertTrue(any(v[0]=='discard_policy' and v[5]==1 for v in s.steps[:cast]))
   self.assertFalse(any(v[0]=='choose_zone_card' for v in s.steps));self.assertEqual(s.cards['victim'][2],'graveyard')
 def test_whiteclay_Q_uses_real_tapped_source(self):
  s=self.scene(m.ORDER,'return');attack=next(i for i,v in enumerate(s.steps) if v[:2]==('attack','source'))
  ability=next(i for i,v in enumerate(s.steps) if v[:2]==('activate','source'))
  self.assertLess(attack,ability);self.assertTrue(any(v[:4]==('assert_card','source','','tapped') and v[5]==0 for v in s.steps[ability:]))
 def test_champion_X_zero_still_pays_and_taps(self):
  s=self.scene(m.STRAY,'zero');self.assertIn(('assert_card','source','','tapped',0,1,0,0,0),s.steps)
  self.assertFalse(any(v[0]=='choose_target' for v in s.steps));self.assertTrue(any(v[0]=='assert_mana' and v[5]==0 for v in s.steps))
 def test_sekki_spirits_are_really_created_not_seeded(self):
  s=self.scene(m.SEKKI,'sacrifice_eight');self.assertFalse(any(v[3]==self.rows['Spirit']['csvid'] for v in s.setup))
  self.assertEqual(sum(v[0]=='cast' and v[1] in ('shock','bolt_0','bolt_1') for v in s.steps),3)
  self.assertEqual(sum(v[0]=='bind_permanent_copy' for v in s.steps),8)
 def test_sorin_ultimate_accrues_three_actual_token_modes(self):
  s=self.scene(m.SORIN,'ultimate_three');labels=[v[3] for v in s.steps if v[0]=='choose_activation_mode']
  self.assertEqual(labels,['Generate a Vampire']*3+['Kill permanents']);self.assertEqual(sum(v[0]=='advance_turn' for v in s.steps),6)
  self.assertTrue(any(v[:2]==('cast','ownership_probe') for v in s.steps))
 def test_explicit_top_library_gap_is_not_a_live_known(self):
  self.assertNotIn('grave_top',m.MODES[m.STRAY]);self.assertTrue(any('GA_PUT_ON_TOP_OF_DECK' in s for s in m.GAPS[m.STRAY]))
 def test_discretionary_automated_X_is_held(self):
  self.assertIn(('aura',0),list(m.mode_seats(m.SHRIKE)));self.assertNotIn(('aura',1),list(m.mode_seats(m.SHRIKE)))
  self.assertIn(('plus_nonland',0),list(m.mode_seats(m.WINDGRACE)));self.assertNotIn(('plus_nonland',1),list(m.mode_seats(m.WINDGRACE)))
class UpkeepAndRaidFixtureGuards(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  OracleGuards.setUpClass();cls.rows=OracleGuards.rows;cls.oracle=OracleGuards.oracle
 def scene(self,cid,mode,p=0):
  name=next(n for n,pin in m.pins()['sources'].items() if pin['registry']['csvid']==cid)
  s=m.Scene(self.rows[name],p,mode,self.rows,self.oracle);s.play();return s
 def test_raid_engine_exists_before_actual_declarations(self):
  for mode in ('raid_return','opponent_raid'):
   for p in (0,1):
    s=self.scene(m.CHAMPION,mode,p);prepared=next(i for i,v in enumerate(s.steps) if v[0]=='prepare_graveyard_abilities');attack=next(i for i,v in enumerate(s.steps) if v[0]=='begin_attackers')
    self.assertLess(prepared,attack)
 def test_cumulative_upkeep_uses_ready_sources_not_floats(self):
  for mode in ('upkeep_paid','upkeep_declined'):
   for p in (0,1):
    s=self.scene(m.DREAMS,mode,p);upkeep=next(i for i,v in enumerate(s.steps) if v[0]=='upkeep_step')
    untap=max(i for i,v in enumerate(s.steps[:upkeep]) if v[0]=='untap_step')
    self.assertFalse(any(v[0]=='set_mana' and v[5]>0 for v in s.steps[untap:upkeep]))
    self.assertEqual(sum(v[0].startswith('upkeep_mana_') for v in s.setup),2)
 def test_legacy_upkeep_protocol_has_registration_and_real_payments(self):
  for cid,mode,p in [(m.PHOENIX,'metalcraft',p) for p in (0,1)]+[(m.NIM,'upkeep_return',p) for p in (0,1)]+[(m.NIM,'self_sacrifice',1),(m.NECROSAVANT,'return_upkeep',1)]:
   s=self.scene(cid,mode,p);upkeep=next(i for i,v in enumerate(s.steps) if v[0]=='upkeep_step');registered=next(i for i,v in enumerate(s.steps) if v[0]=='prepare_graveyard_abilities')
   self.assertLess(registered,upkeep);self.assertFalse(any(v[0]=='activate_graveyard' for v in s.steps))
   self.assertTrue(any(v[0]=='choose_dialog' and v[5]==0 for v in s.steps[:upkeep]))
class DeferredNimTargetGuards(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  OracleGuards.setUpClass();cls.rows=OracleGuards.rows;cls.oracle=OracleGuards.oracle
 def test_actual_prompt_deferred_identity_not_future_binding(self):
  s=m.Scene(self.rows['Nim Devourer'],0,'self_sacrifice',self.rows,self.oracle);s.play()
  target=('choose_target_card','','','',0,6744,0,0,0);self.assertEqual(s.steps.count(target),1)
  choice=s.steps.index(target);upkeep=next(i for i,v in enumerate(s.steps) if v[0]=='upkeep_step')
  self.assertLess(choice,upkeep);self.assertFalse(any(v[0].startswith('bind_') for v in s.steps))
  self.assertEqual(s.cards['source'][2],'graveyard');self.assertEqual(sum(v[0]=='choose_mana_source' for v in s.steps),2)
 def test_deferred_schema_typed_identity_and_seats(self):
  from generate_cases import validate_deferred_target_choice
  valid=dict(op='choose_target_card',player=0,index=0,value=6744)
  validate_deferred_target_choice(valid,{6744})
  for change in (dict(player=True),dict(index=2),dict(value=-1),dict(ref='source')):
   with self.assertRaises(ValueError):validate_deferred_target_choice(dict(valid,**change),{6744})
class NimLegalSacrificeRuntimeGuard(unittest.TestCase):
 def test_real_entry_witness_precedes_legal_self_sacrifice(self):
  OracleGuards.setUpClass();s=m.Scene(OracleGuards.rows['Nim Devourer'],1,'upkeep_return',OracleGuards.rows,OracleGuards.oracle);s.play()
  refs=[r[0] for r in s.setup];self.assertGreater(refs.index('entry_witness'),refs.index('cost'))
  self.assertEqual(s.oracle["Ajani's Welcome"]['type_line'],'Enchantment')
  self.assertEqual(s.cards['source'][2],'graveyard');self.assertEqual(s.cards['cost'][2],'battlefield');self.assertEqual(s.life[1],21)
  self.assertFalse(any(v[0]=='choose_target' and v[4]==1 for v in s.steps))
if __name__=='__main__':unittest.main()
