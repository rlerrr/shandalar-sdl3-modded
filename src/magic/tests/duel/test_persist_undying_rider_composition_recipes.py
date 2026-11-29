"""Standalone own-CSVID discovery guards, valid in a populated live data tree."""
from pathlib import Path
import copy,json,sys,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if(p/'src/magic/tests/duel/recipes.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import persist_undying_rider_composition_recipes as m
class Guards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data=m.profiles();cls.rows={n:p['registry']for g in('sources','witnesses')for n,p in data[g].items()};cls.oracle={n:p['oracle']for g in('sources','witnesses')for n,p in data[g].items()};cls.cases={}
        for cid,mode,owner in m.CONTROL:
            name=next(n for n,r in cls.rows.items()if r['csvid']==cid);shape=m.classify(cls.oracle[name],cid);v=[f'{mode}_{owner}'];d=dict(family=m.FAMILY,version=2,params=shape,oracle_text=cls.oracle[name]['oracle_text'],variants=v);cls.cases[cid]=m.expand(name,cid,d,shape,v,cls.rows,cls.oracle)[0]
    def test_seven_whole_records_current_registry(self):
        from generate_cases import registry
        rows={r['name']:r for r in registry()if r['kind']=='card'};oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];m.validate_witnesses(oracle,rows);self.assertEqual(set(self.cases),set(m.IDS))
    def test_own_home_selection_ignores_all_foreign_tree_homes(self):
        selected={}
        for c in m.IDS:
            folder=m.PROFILE.parent/'cases/cards'/f'{c//100:03d}';matches=list(folder.glob(f'{c:05d}-*.json'));self.assertEqual(len(matches),1)
            row=json.loads(matches[0].read_bytes());self.assertEqual(row['csvid'],c);self.assertTrue(all(d['family']==m.FAMILY for d in row['recipes']));selected[c]=matches[0]
        self.assertEqual(set(selected),set(m.IDS))
    def test_local_full_Oracle_mutation_guards(self):
        for name,pin in m.profiles()['sources'].items():
            for field in('oracle_text','oracle_id','mana_cost','type_line'):
                record=copy.deepcopy(pin['oracle']);record[field]+=' changed'
                with self.assertRaises(ValueError):m.classify(record,pin['registry']['csvid'])
    def test_primary_callbacks_and_native_rows_unchanged(self):
        from hashlib import sha256
        lines=(ROOT/'src/magic/src/carddata.c').read_text(encoding='utf8').splitlines()
        for pin in m.profiles()['sources'].values():
            audit=pin['source_audit'];p=audit['primary'];self.assertFalse(p['actual_primary_stub']);self.assertEqual(sha256((ROOT/p['path']).read_bytes()).hexdigest(),p['source_sha256']);row=audit['native_characteristic_evidence'];self.assertEqual(lines[row['line']-1],row['row'])
    def test_no_constructed_counter_or_history_setup(self):
        for case in self.cases.values():
            self.assertFalse(any(x.get('state')for x in case['setup']));self.assertFalse({x['op']for x in case['steps']}&{'set_counter','set_keyword','reset_death_history','set_tapped','set_damage'});self.assertEqual(case['steps'][-1],dict(op='assert_unused_choices',value=0))
    def test_actual_legal_own_main_creature_and_sorcery_casts(self):
        for case in self.cases.values():
            setup={x['ref']:x for x in case['setup']};active=None
            for s in case['steps']:
                if s['op']=='turn':active=s['player']
                if s['op']=='cast'and 'Instant'not in self.oracle[setup[s['ref']]['name']]['type_line']:self.assertEqual(setup[s['ref']]['player'],active)
            self.assertFalse(any(s['op']=='can_cast'for s in case['steps']))
    def test_paid_source_cast_each_control(self):
        for c,case in self.cases.items():
            steps=case['steps'];i=next(i for i,s in enumerate(steps)if s['op']=='cast'and s['ref']=='source');owner=next(x['player']for x in case['setup']if x['ref']=='source');wanted=[1,0,0,0,0,1]if c==m.HAZE else __import__('recipes').cost_from_oracle(self.oracle[case['card']]);actual=[next(s['value']for s in reversed(steps[:i])if s['op']=='set_mana'and s['player']==owner and s['color']==k)for k in range(6)];self.assertEqual(actual,wanted)
    def test_typed_white_and_nonhuman_witnesses_are_real_prints(self):
        self.assertEqual(self.oracle['Glory Seeker']['type_line'],'Creature — Human Soldier');self.assertEqual(self.oracle['Glory Seeker']['colors'],['W']);self.assertEqual(self.oracle['Grizzly Bears']['type_line'],'Creature — Bear');self.assertEqual(self.oracle['Glory Seeker']['oracle_text'],'')
    def test_antler_actual2_non_tap_grant_and_artifact(self):
        s=self.cases[m.ANTLER]['steps'];i=next(i for i,x in enumerate(s)if x['op']=='activate');self.assertEqual(next(x['value']for x in reversed(s[:i])if x['op']=='set_mana'and x['color']==0),2);self.assertTrue(any(x['op']=='choose_target'and x['ref']=='receiver'for x in s));self.assertTrue(any(x['op']=='assert_matching_permanents'and x['property']=='artifact'and x['value']==1 for x in s))
    def test_cauldron_any_number_preserved_no_surplus_done(self):
        for c in(m.HAZE,m.SOULS):
            self.assertIn('any number',self.oracle[self.cases[c]['card']]['oracle_text']);self.assertFalse(any(x['op']in('choose_done_target','choose_cancel_target')for x in self.cases[c]['steps']))
    def test_hybrid_whole_wording_not_narrowed_to_white(self):
        self.assertEqual(self.oracle[self.cases[m.HAZE]['card']]['mana_cost'],'{1}{W/B}');self.assertTrue(any('hybrid-B'in gap for gap in m.GAPS));self.assertFalse(any(x['op']=='choose_payment'for x in self.cases[m.HAZE]['steps']))
    def test_fresh_noncreature_cauldron_tap_real(self):
        s=self.cases[m.SOULS]['steps'];i=next(i for i,x in enumerate(s)if x['op']=='activate');self.assertFalse(any(x['op']in('advance_scheduled_turn','advance_turn')for x in s[:i]));self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='tapped'and x['value']==1 for x in s[i:]))
    def test_all_returns_use_real_costs_then_physical_rebind(self):
        for c,case in self.cases.items():
            s=case['steps'];i=next(i for i,x in enumerate(s)if x['op']==('activate_response'if c==m.ARCHMAGE else'cast')and x.get('ref')==('source'if c==m.ARCHMAGE else'kill'));self.assertTrue(any(x['op']=='bind_permanent_copy'for x in s[i:]));self.assertFalse(any(x['op']=='destroy'for x in s))
    def test_returned_minus_or_plus_qualified_ledger(self):
        for c,case in self.cases.items():
            kind='plus1'if c in(m.FLAYER,m.MIKAEUS)else'minus1';self.assertTrue(any(x['op']=='assert_counter'and x['counter_kind']==kind and x['value']==1 for x in case['steps']))
    def test_counter_getters_only_after_entered_or_returned(self):
        for case in self.cases.values():
            field=set();setup={x['ref']:x for x in case['setup']}
            for s in case['steps']:
                if s['op']=='assert_card'and s.get('property')=='in_play'and s['value']==1:field.add(s['ref'])
                if s['op']=='assert_counter':self.assertIn(s['ref'],field)
    def test_archmage_real_spell_parent_and_independent_player_target(self):
        case=self.cases[m.ARCHMAGE];s=case['steps'];self.assertEqual(next(x['name']for x in case['setup']if x['ref']=='parent'),'Shock');self.assertTrue(any(x['op']=='choose_player'and x['value']==1 for x in s));self.assertTrue(any(x['op']=='announce_spell'and x['ref']=='parent'for x in s));self.assertTrue(any(x['op']=='activate_response'and x['ref']=='source'for x in s));self.assertTrue(any(x['op']=='resolve_response'for x in s));self.assertFalse(any(x['op']=='choose_target'for x in s))
    def test_kelpie_exact_real_library_draw(self):
        case=self.cases[m.KELPIE];s=case['steps'];self.assertEqual(next(x['name']for x in case['setup']if x['zone']=='library'),'Forest');self.assertTrue(any(x['op']=='assert_zone_multiplicity'and x['zone']=='hand'and x['index']==self.rows['Forest']['csvid']and x['value']==1 for x in s));self.assertTrue(any(x['op']=='assert_zone'and x['zone']=='library'and x['value']==0 for x in s))
    def test_flayer_real_target_before_death_settlement_and_carrier(self):
        s=self.cases[m.FLAYER]['steps'];i=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='kill');j=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='settle');self.assertTrue(any(x['op']=='choose_player'and x['value']==1 for x in s[i:j]));self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='power'and x['value']==5 for x in s[j:]));self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='toughness'and x['value']==3 for x in s[j:]));self.assertTrue(any(x['op']=='assert_life'and x['player']==1 and x['value']==15 for x in s[j:]));self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='damage'and x['value']==2 for x in s[j:]))
    def test_mikaeus_static_other_owned_nonhuman_and_human_exclusion(self):
        s=self.cases[m.MIKAEUS]['steps'];self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='receiver'and x.get('property')=='power'and x['value']==3 for x in s));self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='receiver'and x.get('property')=='power'and x['value']==4 for x in s));self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='human'and x.get('property')=='power'and x['value']==2 for x in s));self.assertFalse(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='power'and x['value']!=5 for x in s))
    def test_schemas_and_no_unsupported_internal_getters(self):
        from generate_cases import OPS,PROPERTIES,validate_counter_observation
        for case in self.cases.values():
            for s in case['steps']:
                self.assertIn(s['op'],OPS)
                if s['op']=='assert_card':self.assertIn(s['property'],PROPERTIES)
                if s['op']=='assert_counter':validate_counter_observation(s)
    def test_explicit_original_unsupported_intents(self):
        self.assertTrue(any('AI' in g and'policy'in g for g in m.GAPS));self.assertTrue(any('zero'in g and'ANY NUMBER'in g for g in m.GAPS));self.assertTrue(any('Foreign-controller'in g for g in m.GAPS));self.assertTrue(any('Think Twice'in g for g in m.GAPS));self.assertTrue(m.PROFILE.is_relative_to(HERE))

class MatrixGuards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=m.profiles();cls.rows={n:x['registry']for g in('sources','witnesses')for n,x in p[g].items()};cls.oracle={n:x['oracle']for g in('sources','witnesses')for n,x in p[g].items()};cls.cases={}
        for name,pin in p['sources'].items():
            c=pin['registry']['csvid'];s=m.classify(cls.oracle[name],c);v=m.variants(s);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=cls.oracle[name]['oracle_text'],variants=v)
            for case in m.expand(name,c,d,s,v,cls.rows,cls.oracle):cls.cases[case['name']]=case
    def case(self,c,mode,p=0):return self.cases[m.label(c,mode,p)]
    def test_supported_full_declared_variant_scope_unique(self):
        self.assertEqual(len(self.cases),sum(len(m.variants(m.classify(x['oracle'],x['registry']['csvid'])))for x in m.profiles()['sources'].values()));self.assertEqual(len(m.FRESH_CONTROL),7)
        for c,mode,p in m.FRESH_CONTROL:self.assertIn(m.label(c,mode,p),self.cases)
    def test_real_counter_eligibility_boundary_then_actual_second_death(self):
        for cid in m.IDS:
            s=self.case(cid,'counter_present')['steps'];i=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='kill');kind='plus1'if cid in(m.FLAYER,m.MIKAEUS)else'minus1';self.assertTrue(any(x['op']=='assert_counter'and x['counter_kind']==kind and x['value']==1 for x in s[:i]));self.assertFalse(any(x['op']=='bind_permanent_copy'for x in s[i:]))
    def test_granted_counter_tests_apply_a_new_grant_to_new_object(self):
        for cid in(m.ANTLER,m.HAZE,m.SOULS):
            for mode in('second_death','counter_cleared'):
                s=self.case(cid,mode)['steps'];i=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='kill2');self.assertGreaterEqual(sum(x['op']==('cast'if cid==m.HAZE else'activate')and x.get('ref')in('source','source2')for x in s[:i]),2)
    def test_opposing_hexmage_real_turn_paid_cost_sacrifice(self):
        for cid in m.IDS:
            c=self.case(cid,'counter_cleared');setup={x['ref']:x for x in c['setup']};self.assertEqual(setup['remover']['player'],1-setup['source']['player']);s=c['steps'];i=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='remover');self.assertTrue(any(x['op']=='advance_scheduled_turn'for x in s[:i]));self.assertTrue(any(x['op']=='activate'and x['ref']=='remover'for x in s[i:]));self.assertTrue(any(x['op']=='bind_permanent_copy'for x in s[i:]))
    def test_temporary_grant_expires_on_real_scheduled_boundary(self):
        for cid in(m.ANTLER,m.HAZE,m.SOULS):
            s=self.case(cid,'next_turn_death')['steps'];i=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='kill');self.assertTrue(any(x['op']=='advance_scheduled_turn'for x in s[:i]));self.assertFalse(any(x['op']=='bind_permanent_copy'for x in s[i:]))
    def test_granted_reentry_does_not_copy_old_object_ability(self):
        for cid in(m.ANTLER,m.HAZE,m.SOULS):
            s=self.case(cid,'reentry')['steps'];i=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='kill2');self.assertTrue(any(x['op']=='bind_hand_copy'and x['ref']=='receiver'for x in s[:i]));self.assertFalse(any(x['op']=='bind_permanent_copy'for x in s[i:]))
    def test_control_transfer_actual_cast_owner_and_new_controller_binds(self):
        for cid in m.IDS:
            c=self.case(cid,'owner_return');s=c['steps'];setup={x['ref']:x for x in c['setup']};self.assertEqual(setup['control']['name'],'Control Magic');self.assertTrue(any(x['op']=='cast'and x['ref']=='control'for x in s));self.assertGreaterEqual(sum(x['op']=='bind_permanent_copy'for x in s),2);r='receiver'if cid in(m.ANTLER,m.HAZE,m.SOULS,m.MIKAEUS)else'source';self.assertEqual([x['player']for x in s if x['op']=='bind_permanent_copy'and x['ref']==r][-1],setup[r]['player'])
    def test_bounce_and_exile_are_not_death_returns(self):
        for cid in m.IDS:
            for mode in('bounce_no_death','exile_no_death'):
                s=self.case(cid,mode)['steps'];op='bounce'if mode.startswith('bounce')else'exile';i=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']==op);self.assertFalse(any(x['op']=='bind_permanent_copy'for x in s[i:]));self.assertFalse(any(x['op']=='destroy'for x in s))
    def test_antler_snapshot_typed_target_contract_not_global_can(self):
        s=self.case(m.ANTLER,'typed_probe')['steps'];self.assertEqual([(x['other'],x['value'])for x in s if x['op']=='probe_activation_target'],[('receiver',1),('extra',0),('noncreature',0)])
    def test_both_actual_hybrid_colors(self):
        c=self.case(m.HAZE,'hybrid_black');s=c['steps'];i=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='source');owner=next(x['player']for x in c['setup']if x['ref']=='source');self.assertEqual([next(x['value']for x in reversed(s[:i])if x['op']=='set_mana'and x['player']==owner and x['color']==k)for k in range(6)],[1,1,0,0,0,0]);self.assertFalse(any(x['op']=='choose_payment'for x in s))
    def test_actual_multi_target_and_early_done_only_with_remainder(self):
        for cid in(m.HAZE,m.SOULS):
            multi=self.case(cid,'multi_target');self.assertEqual(next(x['player']for x in multi['setup']if x['ref']=='extra'),1-next(x['player']for x in multi['setup']if x['ref']=='source'));s=multi['steps'];self.assertFalse(any(x['op']=='choose_done_target'for x in s));self.assertEqual(sum(x['op']=='choose_target'and x['ref']=='extra'for x in s),2)
            s=self.case(cid,'early_done')['steps'];self.assertEqual(sum(x['op']=='choose_cancel_target'for x in s),1);self.assertFalse(any(x['op']=='choose_done_target'for x in s));self.assertFalse(any(x['op']=='choose_target'and x['ref']=='extra'for x in s[:next(i for i,x in enumerate(s)if x['op']=='choose_cancel_target')]))
    def test_zero_target_actual_action_and_fatal_physical_prefix_guard(self):
        for cid in(m.HAZE,m.SOULS):
            s=self.case(cid,'zero_targets')['steps'];self.assertFalse(any(x['op']in('choose_target','choose_done_target','can_cast','require_can_activate')for x in s));self.assertTrue(any(x['op']=='require_card'for x in s))
    def test_haze_real_spell_parent_response_and_independent_legal_target(self):
        for mode in('target_left_response','one_target_removed'):
            s=self.case(m.HAZE,mode)['steps'];self.assertTrue(any(x['op']=='announce_spell'and x['ref']=='source'for x in s));self.assertTrue(any(x['op']=='cast_response'and x['ref']=='bounce'for x in s));self.assertTrue(any(x['op']=='resolve_response'for x in s));self.assertTrue(any(x['op']=='bind_hand_copy'and x['ref']=='receiver'for x in s))
    def test_archmage_opposing_threatening_spell_and_no_ai_own_spell_inference(self):
        self.assertNotIn(m.label(m.ARCHMAGE,'counter_and_persist',1),self.cases);self.assertNotIn(m.label(m.ARCHMAGE,'replay',1),self.cases)
        c=self.case(m.ARCHMAGE,'opposing_parent',1);setup={x['ref']:x for x in c['setup']};self.assertEqual(setup['parent']['player'],0);self.assertTrue(any(x['op']=='choose_player'and x['player']==0 and x['value']==1 for x in c['steps']));self.assertTrue(any(x['op']=='activate_response'and x['value']==1 for x in c['steps']))
    def test_creature_spell_is_not_counterspell_eligible(self):
        s=self.case(m.ARCHMAGE,'creature_parent')['steps'];self.assertTrue(any(x['op']=='activate_response'and x['ref']=='source'and x['value']==0 for x in s));self.assertFalse(any(x['op']=='resolve_response'for x in s))
    def test_flying_ground_reach_flyer_death_return(self):
        for mode,legal in(('flying_ground',0),('flying_reach',1),('flying_flyer',1)):
            s=self.case(m.ARCHMAGE,mode)['steps'];self.assertEqual([x['value']for x in s if x['op']=='block'],[legal])
        s=self.case(m.ARCHMAGE,'flying_reach')['steps'];self.assertTrue(any(x['op']=='bind_permanent_copy'and x['ref']=='source'for x in s))
    def test_kelpie_real_grave_and_normal_casts(self):
        for mode in('grave_cast','grave_cast_foe'):
            c=self.case(m.KELPIE,mode);self.assertEqual(next(x['zone']for x in c['setup']if x['ref']=='flash'),'graveyard');self.assertTrue(any(x['op']=='cast_graveyard'and x['value']==1 for x in c['steps']));self.assertFalse(any(x['op']=='choose_dialog'for x in c['steps']));self.assertEqual(sum(x['op']=='prepare_graveyard_abilities'for x in c['steps']),1)
        s=self.case(m.KELPIE,'hand_cast')['steps'];self.assertTrue(any(x['op']=='cast'and x['ref']=='flash'for x in s));self.assertFalse(any(x['op']=='cast_graveyard'for x in s))
    def test_noncreature_grave_entry_vs_flayer_creature_filter(self):
        for cid in(m.KELPIE,m.FLAYER):
            c=self.case(cid,'other_noncreature');setup={x['ref']:x for x in c['setup']};self.assertEqual(setup['visitor']['name'],'Darksteel Relic');self.assertEqual(setup['visitor']['zone'],'graveyard');self.assertEqual(setup['restore']['name'],'Argivian Restoration');self.assertTrue(any(x['op']=='choose_zone_card'and x['value']==self.rows['Darksteel Relic']['csvid']for x in c['steps']))
        self.assertFalse(any(x['op']=='choose_player'for x in self.case(m.FLAYER,'other_noncreature')['steps']))
    def test_flayer_power2_actual_return2_5_and_surviving_carrier(self):
        self.assertEqual(self.oracle['Armored Cancrix']['toughness'],'5');s=self.case(m.FLAYER,'other_creature')['steps'];i=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='settle');self.assertTrue(any(x['op']=='assert_life'and x['player']==1 and x['value']==18 for x in s[i:]));self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='visitor'and x.get('property')=='damage'and x['value']==2 for x in s[i:]))
    def test_mikaeus_human_and_other_scope_typed_actual_damage(self):
        for mode,human in(('human_noncombat',1),('human_other_player',1),('human_to_creature',1),('nonhuman_damage',0),('human_combat',1),('prevented_human',1)):
            s=self.case(m.MIKAEUS,mode)['steps'];self.assertTrue(any(x['op']=='assert_matching_permanents'and x['property']=='subtype_Human'and x['value']==human for x in s));self.assertTrue(any(x['op']=='cast'and x['ref']=='pinger'for x in s));self.assertTrue(any(x['op']=='require_card'and x['ref']=='source'and x['value']==1 for x in s))
        self.assertTrue(any(x['op']=='cast'and x['ref']=='prevent'for x in self.case(m.MIKAEUS,'prevented_human')['steps']))
    def test_intimidate_actual_black_artifact_or_other_color(self):
        for mode,allowed in(('intimidate_color',0),('intimidate_black',1),('intimidate_artifact',1)):self.assertEqual([x['value']for x in self.case(m.MIKAEUS,mode)['steps']if x['op']=='block'],[allowed])
    def test_all_new_successful_sorcery_creature_enchantment_casts_legal(self):
        for c in self.cases.values():
            setup={x['ref']:x for x in c['setup']};active=None
            for x in c['steps']:
                if x['op']=='turn':active=x['player']
                if x['op']=='advance_scheduled_turn':active=x['value']
                if x['op']in('cast','cast_response')and x['value']==1 and'Instant'not in self.oracle[setup[x['ref']]['name']]['type_line']:self.assertEqual(setup[x['ref']]['player'],active,(c['name'],x))
    def test_actual_snapshot_replay_and_no_synthetic_setters(self):
        for cid in m.IDS:
            s=self.case(cid,'replay')['steps'];self.assertTrue(any(x['op']=='capture'for x in s));self.assertTrue(any(x['op']=='ai_roundtrip'for x in s));self.assertTrue(any(x['op']=='assert_recorded_state'for x in s))
        for c in self.cases.values():self.assertFalse({x['op']for x in c['steps']}&{'set_counter','set_keyword','set_tapped','set_damage','reset_death_history'});self.assertFalse(any(x.get('state')for x in c['setup']))
    def test_current_ops_counter_and_untap_schemas(self):
        from generate_cases import OPS,PROPERTIES,validate_counter_observation,validate_untap_step
        for c in self.cases.values():
            for x in c['steps']:
                self.assertIn(x['op'],OPS)
                if x['op']in('assert_card','require_card'):self.assertIn(x['property'],PROPERTIES)
                if x['op']=='assert_counter':validate_counter_observation(x)
                if x['op']=='untap_step':validate_untap_step(x)
    def test_souls_source_bounce_targets_actual_artifact_legally(self):
        c=self.case(m.SOULS,'source_left');self.assertEqual(next(x['name']for x in c['setup']if x['ref']=='bounce'),'Boomerang');self.assertIn('target permanent',self.oracle['Boomerang']['oracle_text'].lower())
    def test_flayer_owner_return_fatal_guard_precedes_unused_check(self):
        for owner in(0,1):
            s=self.case(m.FLAYER,'owner_return',owner)['steps'];i=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='kill');b=next(j for j,x in enumerate(s[i:],i)if x['op']=='bind_permanent_copy'and x['ref']=='source');u=next(j for j,x in enumerate(s[i:],i)if x['op']=='assert_unused_choices');self.assertLess(b,u);self.assertTrue(any(x['op']=='choose_player'for x in s[i:b]));self.assertTrue(any(x['op']=='cast'and x['ref']=='settle'for x in s[b:]))

if __name__=='__main__':unittest.main()
