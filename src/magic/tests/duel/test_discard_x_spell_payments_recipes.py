"""Ordinary-discovery guards; all records are loaded from the sealed profile."""
from pathlib import Path
from copy import deepcopy
import sys,unittest
HERE=Path(__file__).resolve().parent
ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file())
sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import discard_x_spell_payments_recipes as m
class DiscardXContracts(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  pin=m.profiles();cls.oracle={n:v['oracle'] for n,v in (pin['sources']|pin['witnesses']).items()};cls.rows={n:v['registry'] for n,v in (pin['sources']|pin['witnesses']).items()};cls.rows.update({n:v['registry'] for n,v in pin['runtime_tokens'].items()});cls.names={r['csvid']:n for n,r in cls.rows.items()}
 def board(self,cid,mode=None,p=0):return m.trial(cid,self.names[cid],(mode or m.MODES[cid][0])+'_'+str(p),self.rows,self.oracle)
 def test_whole_record_versions_and_mutations(self):
  for n,pin in m.profiles()['sources'].items():
   cid=pin['registry']['csvid'];s=m.classify(pin['oracle'],cid);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=pin['oracle']['oracle_text'],variants=m.variants(s));m.spec(d,pin['oracle'])
   for version in (True,2.0,'2'):
    with self.assertRaises(ValueError):m.spec(dict(d,version=version),pin['oracle'])
   for field in ('oracle_text','mana_cost','keywords','type_line'):
    bad=deepcopy(pin['oracle']);bad[field]=['Unprinted'] if field=='keywords' else 'changed'
    with self.assertRaises(ValueError):m.classify(bad,cid)
 def test_exact_sources_witnesses_and_active_variants(self):
  m.validate_witnesses(self.oracle,self.rows);bad=deepcopy(self.rows);bad['Elemental']['csvid']+=1
  with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,bad)
  self.assertEqual(sum(len(m.variants(dict(csvid=c))) for c in m.PILOT_IDS),81)
  for c in m.SOURCES:
   with self.assertRaises(ValueError):m.require_variants(dict(csvid=c),m.variants(dict(csvid=c))[:-1])
 def test_firestorm_damage_is_x_to_every_distinct_target_not_divided(self):
  for p in (0,1):
   b=self.board(m.FIRE,'two',p);self.assertEqual(b.life[1-p],18);self.assertEqual(b.damage['victim'],2);self.assertTrue(all(b.objects[r]['zone']=='graveyard' for r in b.pay_refs));self.assertEqual(b.fee(),[0,0,0,0,1,0])
   b=self.board(m.FIRE,'both_players',p);self.assertEqual(b.life,[18,18])
   b=self.board(m.FIRE,'walker',p);self.assertEqual(b.loyalty['walker'],2)
 def test_stop_is_actual_done_and_spare_identity_is_human_only(self):
  b=self.board(m.FIRE,'stop_one');self.assertEqual(b.objects['payment0']['zone'],'graveyard');self.assertEqual(b.objects['payment1']['zone'],'hand');self.assertEqual(b.life[1],19);self.assertTrue(any(s[0]=='choose_done_target' for s in b.steps));self.assertNotIn('stop_one_1',m.variants(dict(csvid=m.FIRE)))
 def test_nostalgic_targets_preexist_discard_then_return_and_exile(self):
  for p in (0,1):
   b=self.board(m.NOST,'two',p);self.assertTrue(all(b.objects[r]['zone']=='hand' for r in ('old_creature','old_land')));self.assertTrue(all(b.objects[r]['zone']=='graveyard' for r in b.pay_refs));self.assertEqual(b.objects['source']['zone'],'exile');self.assertFalse(any(s[0]=='choose_x' for s in b.steps))
   b=self.board(m.NOST,'stop_one',p);self.assertEqual(b.objects['old_land']['zone'],'graveyard');self.assertEqual(b.objects['payment1']['zone'],'hand');self.assertTrue(any(s[0]=='choose_zone' and s[5]==-1 for s in b.steps))
 def test_real_responses_invalidate_only_the_affected_target(self):
  for p in (0,1):
   b=self.board(m.FIRE,'partial_invalid',p);self.assertEqual(b.objects['victim']['zone'],'hand');self.assertEqual(b.life[1-p],18);self.assertTrue(any(s[0]=='cast_response' and s[1]=='bounce' for s in b.steps))
   b=self.board(m.NOST,'all_invalid',p);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertTrue(all(b.objects[r]['zone']=='exile' for r in ('old_creature','old_land',*b.pay_refs)));self.assertTrue(any(s[0]=='activate_response' and s[1]=='crypt' for s in b.steps))
 def test_vengeful_requires_actual_attacks_and_rechecks_attacking(self):
  for p in (0,1):
   b=self.board(m.VENG,'two',p);self.assertTrue(all(b.objects[r]['zone']=='exile' for r in b.attacked));self.assertEqual(sum(s[0]=='attack' for s in b.steps),2);self.assertTrue(any(s[0]=='finish_attackers' for s in b.steps))
   b=self.board(m.VENG,'nonattacker_survives',p);self.assertEqual(b.objects['nonattacker']['zone'],'battlefield')
   b=self.board(m.VENG,'target_bounced',p);self.assertEqual(b.objects['attacker0']['zone'],'hand');self.assertTrue(any(s[0]=='cast_response' and s[1]=='bounce' for s in b.steps))
 def test_scorched_land_cost_and_generic_x_are_separate_paid_resources(self):
  for p in (0,1):
   b=self.board(m.EARTH,'two',p);self.assertEqual(b.fee(),[2,0,0,0,1,0]);self.assertTrue(all(b.objects[r]['zone']=='graveyard' for r in (*b.targets,*b.pay_refs)));self.assertFalse(any(s[0]=='choose_x' for s in b.steps))
   b=self.board(m.EARTH,'wrong_type',p);self.assertEqual(b.objects['not_land']['zone'],'hand');self.assertTrue(any(s[0]=='observe_search_filters' and s[5]==1 for s in b.steps));self.assertEqual({s[7]:s[5] for s in b.steps if s[0]=='assert_offered_legal_card'},{self.rows['Forest']['csvid']:1,self.rows['Spellbook']['csvid']:0})
   b=self.board(m.EARTH,'indestructible',p);self.assertEqual(b.objects['land0']['zone'],'battlefield')
 def test_sickening_damage_all_players_creatures_and_prevention(self):
  for p in (0,1):
   b=self.board(m.SICK,'two',p);self.assertEqual(b.life,[18,18]);self.assertEqual(b.objects['own']['zone'],'graveyard');self.assertEqual(b.objects['foe_small']['zone'],'graveyard');self.assertEqual(b.damage['wall'],2);self.assertTrue(any(s[0]=='choose_number' and s[5]==2 for s in b.steps))
   b=self.board(m.SICK,'prevented',p);self.assertEqual(b.life[p],18);self.assertEqual(b.life[1-p],19)
   b=self.board(m.SICK,'indestructible',p);self.assertEqual(b.objects['indestructible']['zone'],'battlefield');self.assertEqual(b.damage['indestructible'],2)
 def test_nahiri_sum_is_mana_value_and_held_target_count_not_normalized(self):
  for p in (0,1):
   b=self.board(m.WRATH,'sum',p);self.assertEqual(b.amount,10);self.assertEqual(b.objects['wall']['zone'],'graveyard');self.assertEqual(b.objects['walker']['zone'],'graveyard');self.assertNotIn('walker',b.loyalty)
   b=self.board(m.WRATH,'zero_mv',p);self.assertEqual(b.amount,0);self.assertEqual(b.damage['wall'],0)
   b=self.board(m.WRATH,'types',p);self.assertEqual(b.amount,3);self.assertEqual(b.objects['own']['zone'],'graveyard');self.assertEqual(b.objects['indestructible']['zone'],'battlefield');self.assertEqual(b.damage['indestructible'],3)
  self.assertTrue(any('Discard2 with only1' in s for s in m.GAPS[str(m.WRATH)]));self.assertFalse(any('fewer_targets' in v for v in m.variants(dict(csvid=m.WRATH))))
 def test_countering_never_refunds_additional_costs(self):
  for cid in m.SOURCES:
   for p in (0,1):
    b=self.board(cid,'countered',p);self.assertTrue(all(b.objects[r]['zone']=='graveyard' for r in b.pay_refs));self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['counter']['zone'],'graveyard');self.assertEqual(b.life,[20,20]);self.assertTrue(any(s[0]=='resolve_response' for s in b.steps))
 def test_zero_legality_boundaries_do_not_invent_parent_resolution(self):
  for cid,mode in ((m.EARTH,'zero'),(m.VENG,'zero_no_attack'),(m.WRATH,'zero_boundary')):
   for p in (0,1):
    b=self.board(cid,mode,p);self.assertEqual(b.objects['source']['zone'],'pending');self.assertTrue(any(s[0]=='cast' and s[5]==1 for s in b.steps));self.assertFalse(any(s[0] in ('announce_spell','resolve','resolve_response') for s in b.steps))
 def test_real_replay_no_state_or_history_injection(self):
  for cid in m.SOURCES:
   b=self.board(cid);self.assertEqual(b.steps[0][0],'capture');self.assertEqual(b.steps[-1][0],'assert_recorded_state');self.assertFalse({s[0] for s in b.steps}&{'add_counter','set_life','set_tapped','reset_death_history'});self.assertTrue(all(s[5]==0 for s in b.steps if s[0]=='assert_unused_choices'))
 def test_pending_source_raw_hand_one_logical_hand_zero(self):
  for cid in m.SOURCES:
   for p in (0,1):
    b=self.board(cid,p=p);i=next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='source');j=next(j for j,s in enumerate(b.steps[i+1:],i+1) if s[0]=='announce_spell');paid=b.steps[i+1:j];self.assertTrue(any(s[0]=='assert_card' and s[1]=='source' and s[3]=='in_hand' and s[5]==0 for s in paid));self.assertEqual([s[5] for s in paid if s[0]=='assert_zone_multiplicity' and s[4]==p and s[6]==0 and s[7]==cid],[1])
 def test_restless_typed_own_graveyard_and_real_zero_discard(self):
  for p in (0,1):
   b=self.board(m.REST,'two',p);self.assertEqual(b.objects['old_creature']['zone'],'hand');self.assertEqual(b.objects['old_second']['zone'],'hand');self.assertEqual(b.objects['old_land']['zone'],'graveyard');self.assertEqual(b.objects['foreign_creature']['zone'],'graveyard');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.fee(),[0,1,0,0,0,0]);self.assertTrue(all(b.objects[r]['zone']=='graveyard' for r in b.pay_refs))
   b=self.board(m.REST,'wrong_type',p);self.assertEqual(b.x,0);self.assertEqual(b.objects['payment0']['zone'],'hand');self.assertFalse(any(s[0]=='choose_zone_card' for s in b.steps));self.assertEqual(b.objects['foreign_creature']['zone'],'graveyard')
   b=self.board(m.REST,'all_invalid',p);self.assertEqual(b.objects['old_creature']['zone'],'exile');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['foreign_creature']['zone'],'graveyard')
 def test_turbulent_nonlands_actual_done_and_owner_destination(self):
  for p in (0,1):
   b=self.board(m.TURB,'two',p);self.assertEqual(b.objects['victim']['zone'],'hand');self.assertEqual(b.objects['artifact']['zone'],'hand');self.assertEqual(b.objects['land']['zone'],'battlefield');self.assertEqual(b.fee(),[0,0,2,0,0,0])
   b=self.board(m.TURB,'foreign_owner',p);self.assertEqual(b.objects['victim']['player'],p);self.assertEqual(b.true_owner['victim'],p);self.assertEqual(next(s[4] for s in b.setup if s[0]=='victim'),16)
   b=self.board(m.TURB,'walker',p);self.assertEqual(b.objects['victim']['zone'],'hand');self.assertNotIn('victim',b.loyalty)
   b=self.board(m.TURB,'stop_zero',p);self.assertEqual(b.objects['payment0']['zone'],'hand');self.assertEqual(b.objects['victim']['zone'],'battlefield');self.assertTrue(any(s[0]=='choose_done_target' for s in b.steps));self.assertEqual(b.objects['source']['zone'],'graveyard')
 def test_exact_followers_do_not_expand_held_requests(self):
  self.assertEqual(set(m.SOURCES)-m.PILOT_IDS,{5871,5894});self.assertEqual(sum(len(m.variants(dict(csvid=c))) for c in (m.REST,m.TURB)),30)
  for p in (0,1):
   b=self.board(m.TURB,'zero',p);self.assertEqual(b.objects['source']['zone'],'pending');self.assertFalse(any(s[0] in ('announce_spell','resolve','choose_target') for s in b.steps))
if __name__=='__main__':unittest.main()
