"""Self-contained normal discovery guards for eight real acquisition controls."""
from pathlib import Path
from copy import deepcopy
import json,sys,unittest
S=Path(__file__).resolve().parent;R=next(p for p in S.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(S),str(R/'src/magic/tests/duel')]
import permanent_control_acquisition_spells_recipes as m
ROWS=ORACLE=None
def setUpModule():
 global ROWS,ORACLE
 from generate_cases import registry
 ROWS={r['name']:r for r in registry() if r['kind']!='internal'};ORACLE=json.loads((R/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];m.validate_witnesses(ORACLE,ROWS)
def board(c,p=0):
 n=next(n for n,x in m.profiles()['sources'].items() if x['registry']['csvid']==c);b=m.Board(c,n,m.CONTROLS[c][:-2],p,ROWS,ORACLE);b.run();return b
class AcquisitionGuards(unittest.TestCase):
 def test_six_whole_normal_sources_eight_controls_and_actor_holds(self):
  self.assertEqual(set(m.MODES),{4685,17408,19675,15321,16323,16609});self.assertEqual(sum(len(v) for seats in m.EARLY.values() for v in seats.values()),8)
  for n,x in m.profiles()['sources'].items():self.assertEqual(x,dict(oracle=ORACLE[n],registry=ROWS[n]));self.assertEqual(x['oracle']['layout'],'normal')
  self.assertEqual(m.MODES[m.MASS][1],());self.assertEqual(set(m.MODES[m.COUP][1]),{'countered','short_blue','protected_blue'})
 def test_whole_oracle_and_actual_melody_handler_guard(self):
  for c in m.MODES:
   n=board(c).name;o=deepcopy(ORACLE[n]);o['oracle_text']=o['oracle_text'].replace('control','own')
   with self.assertRaises(ValueError):m.classify(o,c)
  self.assertEqual(ROWS['Entrancing Melody']['handler'],'manalinkeh_card_dominate');self.assertEqual(ROWS['Dominate']['handler'],'manalinkeh_card_dominate')
 def test_witness_registry_and_duplicate_variant_rejected(self):
  rows=deepcopy(ROWS);rows['Vulshok Morningstar']['csvid']=-1
  with self.assertRaises(ValueError):m.validate_witnesses(ORACLE,rows)
  o=ORACLE['Dominate'];d=dict(family=m.FAMILY,version=2,params=m.classify(o,m.DOMINATE),oracle_text=o['oracle_text'],variants=['mv2_0']*2)
  with self.assertRaises(ValueError):m.spec(d,o)
 def test_target_derived_or_helper_x_fee_and_large_buffer_residual_are_independent(self):
  for c,generic,left in ((m.DOMINATE,3,9),(m.MELODY,2,10),(m.MASS,4,8)):
   b=board(c);self.assertEqual(b.cost('source')[0],generic);self.assertEqual(b.pool()[0],12);self.assertEqual(b.wallet[0][0],left);self.assertEqual([x[5] for x in b.steps if x[0]=='choose_x'],[2] if c==m.MASS else [])
 def test_both_default_mana_pools_clear_before_actual_source_payment(self):
  for c in m.MODES:
   b=board(c);self.assertTrue(all(('set_mana','','','',p,0,0,0,k) in b.steps[:16] for p in (0,1) for k in range(6)));self.assertEqual([(x[1],x[5]) for x in b.steps if x[0]=='cast'],[('source',1)])
 def test_fixed_converge_payment_one_color_and_live_power_boundary(self):
  for p in (0,1):
   b=board(m.EXERT,p);self.assertEqual(b.pool(),[4,0,1,0,0,0]);self.assertEqual(b.objects['first']['name'],'Sage of Lat-Nam');self.assertEqual(b.stats('first')[0],1);self.assertEqual(b.objects['first']['player'],p);self.assertFalse(any(x[0]=='choose_mana' for x in b.steps))
 def test_coup_full_energy_number_is_after_successful_cast_before_resolution(self):
  b=board(m.COUP);cast=next(i for i,x in enumerate(b.steps) if x[0]=='cast');guard=next(i for i,x in enumerate(b.steps) if x[0]=='require_card');number=next(i for i,x in enumerate(b.steps) if x[0]=='choose_number');resolve=next(i for i,x in enumerate(b.steps) if x[0]=='resolve');self.assertTrue(cast<guard<number<resolve);self.assertEqual(b.steps[number][5],2);self.assertEqual(b.energy,[2,0]);self.assertFalse(any(x[0]=='set_energy' for x in b.steps))
 def test_real_generated_germ_is_not_a_seeded_or_spawned_substitute(self):
  for p in (0,1):
   b=board(m.GRIP,p);self.assertFalse(any(x[0]=='germ' for x in b.setup));self.assertEqual(ROWS[m.GERM]['csvid'],18741);self.assertEqual(b.stats('germ'),(2,2));self.assertTrue(any(x[0]=='assert_matching_permanents' and x[3]=='token' and x[5]==1 for x in b.steps));self.assertTrue(any(x[0]=='assert_matching_permanents' and x[3]=='subtype_Phyrexian' and x[5]==1 for x in b.steps));self.assertFalse(any(x[0] in ('spawn_token','bind_internal_effect','set_counter') for x in b.steps))
 def test_real_typed_target_rebinding_and_unchanged_owner_tap(self):
  for c in m.MODES:
   b=board(c);self.assertEqual(b.owners['first'],1);self.assertEqual(b.objects['first']['player'],0);self.assertEqual(b.tapped['first'],1);self.assertTrue(any(x[0]=='bind_permanent' and x[1]=='first' and x[4]==0 for x in b.steps));self.assertFalse(any(x[0]=='can_target_creature' for x in b.steps))
 def test_mass_two_distinct_actual_targets_no_done(self):
  b=board(m.MASS);self.assertEqual([x[1] for x in b.steps if x[0]=='choose_target'],['first','second']);self.assertFalse(any(x[0]=='choose_done_target' for x in b.steps));self.assertEqual(b.objects['first']['player'],0);self.assertEqual(b.objects['second']['player'],0)
 def test_ordinary_sorcery_turn_and_deterministic_serialization(self):
  for c in m.MODES:
   for p in (0,1) if c in (m.EXERT,m.GRIP) else (0,):
    a=board(c,p);b=board(c,p);self.assertEqual((a.setup,a.steps),(b.setup,b.steps));self.assertEqual(a.steps[0][0],'turn');self.assertEqual(a.steps[0][4],p);self.assertFalse(any(x[0]=='advance_turn' for x in a.steps))

 def test_fixed_core_cost_metadata_and_only_existing_mass_helper_numeric_intent(self):
  text=(R/'src/magic/src/carddata.c').read_text()
  for n,cost in [('Dominate','{ 2, 1, 0 }'),('Entrancing Melody','{ 2, 0, 0 }'),('Mass Manipulation','{ 4, 0, 0 }')]:
   line=next(s for s in text.splitlines() if '"'+n+'"' in s);self.assertIn(cost,line)
  for c in (m.DOMINATE,m.MELODY,m.MASS):
   b=board(c);self.assertEqual([x[5] for x in b.steps if x[0]=='choose_x'],[2] if c==m.MASS else []);self.assertEqual([x[1] for x in b.steps if x[0]=='choose_target'],['first','second'] if c==m.MASS else ['first'])

 def full_board(self,c,mode,p=0):
  n=next(n for n,x in m.profiles()['sources'].items() if x['registry']['csvid']==c);b=m.Board(c,n,mode,p,ROWS,ORACLE);b.run();return b
 def test_derived_mv_costs_no_unoffered_core_x_or_independent_mismatch(self):
  for c,base in ((m.DOMINATE,1),(m.MELODY,0)):
   for mode,mv in (('mv0',0),('mv1',1),('mv4',4)):
    b=self.full_board(c,mode);self.assertEqual(b.x,mv);self.assertEqual(b.cost('source')[0],base+mv);self.assertFalse(any(x[0]=='choose_x' for x in b.steps));self.assertEqual(b.owners['first'],1)
  self.assertNotIn('short_generic',m.MODES[m.MELODY][0])
 def test_real_fixed_color_payment_vectors_and_resolution_power(self):
  for p in (0,1):
   for mode,colors,controller in (('five_colors',5,p),('four_colors',4,1-p),('repeated_blue',1,1-p)):
    b=self.full_board(m.EXERT,mode,p);self.assertEqual(sum(b.pool()),5);self.assertEqual(sum(v>0 for v in b.pool()[1:]),colors);self.assertEqual(b.colors,colors);self.assertEqual(b.objects['first']['zone'],'hand')
    self.assertEqual(sum(x[0]=='choose_mana' for x in b.steps),4 if p==0 else 0)
   grown=self.full_board(m.EXERT,'power_grown',p);reduced=self.full_board(m.EXERT,'power_reduced',p);self.assertTrue(any(x[0]=='cast_response' and x[1]=='answer' for x in grown.steps));self.assertTrue(any(x[0]=='cast_response' and x[1]=='answer' for x in reduced.steps))
 def test_real_energy_battery_full_payment_and_explicit_human_decline(self):
  b=self.full_board(m.COUP,'pay_five');self.assertEqual([x[1] for x in b.steps if x[0]=='cast'],['battery','source','return']);self.assertEqual(b.energy,[1,0]);self.assertEqual(b.objects['battery']['zone'],'battlefield')
  for mode in ('decline','insufficient_energy'):
   b=self.full_board(m.COUP,mode);self.assertEqual([x[5] for x in b.steps if x[0]=='choose_number'],[0]);self.assertEqual(b.energy,[4,0])
 def test_no_resolution_choices_after_counter_or_target_lost(self):
  for mode in ('countered','target_bounced'):
   b=self.full_board(m.COUP,mode);self.assertFalse(any(x[0]=='choose_number' for x in b.steps));self.assertEqual(b.energy,[0,0])
 def test_mass_uses_exactly_one_helper_x_and_real_paid_planeswalker(self):
  for mode in m.MODES[m.MASS][0]:
   b=self.full_board(m.MASS,mode);xs=[x[5] for x in b.steps if x[0]=='choose_x'];self.assertEqual(xs,[] if mode=='short_blue' else [2,2] if mode=='replay' else [0] if mode in ('zero_X','empty_zero') else [2])
  b=self.full_board(m.MASS,'mixed_planeswalker');self.assertEqual([x[1] for x in b.steps if x[0]=='cast'],['walker','source','return']);self.assertEqual(sum(x[0]=='advance_turn' for x in b.steps),1);self.assertEqual(b.objects['walker']['player'],0);self.assertEqual(b.owners['walker'],1)
 def test_mass_real_partial_and_all_target_loss(self):
  partial=self.full_board(m.MASS,'lost_first');self.assertEqual(partial.objects['first']['zone'],'hand');self.assertEqual(partial.objects['second']['player'],1);self.assertEqual(partial.objects['second']['zone'],'hand');self.assertTrue(any(x[0]=='bind_permanent' and x[1]=='second' and x[4]==0 for x in partial.steps))
  allgone=self.full_board(m.MASS,'lost_all');self.assertEqual(allgone.objects['first']['zone'],'hand');self.assertEqual(allgone.objects['second']['zone'],'hand');self.assertEqual(allgone.objects['first']['player'],1);self.assertEqual(allgone.objects['second']['player'],1)
 def test_germ_true_zero_toughness_ceases_and_equipment_owner_stays(self):
  for p in (0,1):
   for mode in ('bonesplitter','equipment_bounced','equipment_destroyed'):
    b=self.full_board(m.GRIP,mode,p);self.assertEqual(b.objects['germ']['zone'],'gone');self.assertEqual(b.owners['germ'],p);self.assertFalse(any(x[0]=='germ' for x in b.setup));self.assertTrue(any(x[0]=='assert_zone_multiplicity' and x[7]==18741 and x[5]==0 for x in b.steps))
   b=self.full_board(m.GRIP,'equipment_bounced',p);self.assertEqual(b.objects['first']['zone'],'hand');self.assertEqual(b.objects['first']['player'],1-p)
 def test_real_equipment_costs_before_prior_host_and_new_host_attachment(self):
  b=self.full_board(m.GRIP,'prior_host',1);self.assertEqual(b.steps[0][4],0);self.assertEqual(sum(x[0]=='activate' for x in b.steps),1);self.assertEqual(sum(x[0]=='advance_turn' for x in b.steps),1);self.assertEqual(b.stats('host'),(2,2));self.assertEqual(b.stats('germ'),(2,2))
  b=self.full_board(m.GRIP,'reequip',0);self.assertEqual(b.stats('host'),(4,4));self.assertEqual(b.objects['germ']['zone'],'gone');self.assertTrue(any(x[0]=='activate' and x[1]=='first' and x[5]==1 for x in b.steps))
 def test_every_actual_noninstant_cast_has_real_active_seat_and_no_fake_probes(self):
  for c in m.MODES:
   for p in (0,1):
    for mode in m.MODES[c][p]:
     b=self.full_board(c,mode,p);turn=None;captured=None
     for x in b.steps:
      if x[0]=='turn':turn=x[4]
      elif x[0]=='advance_turn':turn=1-turn
      elif x[0]=='capture':captured=turn
      elif x[0]=='restore':turn=captured
      elif x[0]=='cast' and x[5] and 'Instant' not in ORACLE[b.objects[x[1]]['name']]['type_line']:self.assertEqual(turn,b.owners[x[1]],(c,mode,x))
     self.assertFalse(any(x[0] in ('set_energy','set_counter','set_control','set_life','bind_internal_effect','can_target_creature') for x in b.steps))
