"""Self-contained discovery guards using only own homes and local pinned data."""
from pathlib import Path
import copy,json,sys,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if(p/'src/magic/tests/duel/recipes.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import team_evasion_scope_composition_recipes as m

class Guards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=m.profiles();cls.rows={n:x['registry']for g in('sources','witnesses')for n,x in p[g].items()};cls.oracle={n:x['oracle']for g in('sources','witnesses')for n,x in p[g].items()};cls.cases={}
        for c,mode,owner in m.CONTROL:
            n=next(n for n,r in cls.rows.items()if r['csvid']==c);s=m.classify(cls.oracle[n],c);v=[f'{mode}_{owner}'];d=dict(family=m.FAMILY,version=2,params=s,oracle_text=cls.oracle[n]['oracle_text'],variants=v);cls.cases[c]=m.expand(n,c,d,s,v,cls.rows,cls.oracle)[0]
    def test_six_whole_records_current_registry(self):
        from generate_cases import registry
        rows={r['name']:r for r in registry()if r['kind']=='card'};oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];m.validate_witnesses(oracle,rows);self.assertEqual(set(self.cases),set(m.IDS))
    def test_own_homes_only_in_populated_tree(self):
        for c in m.IDS:
            paths=list((m.PROFILE.parent/'cases/cards'/f'{c//100:03d}').glob(f'{c:05d}-*.json'));self.assertEqual(len(paths),1);d=json.loads(paths[0].read_bytes());self.assertEqual(d['csvid'],c);self.assertTrue(all(x['family']==m.FAMILY for x in d['recipes']))
    def test_whole_Oracle_mutations_rejected(self):
        for n,p in m.profiles()['sources'].items():
            for field in('oracle_text','oracle_id','mana_cost','type_line','power','toughness'):
                r=copy.deepcopy(p['oracle']);r[field]+=' changed'
                with self.assertRaises(ValueError):m.classify(r,p['registry']['csvid'])
    def test_witnesses_are_exact_whole_records(self):
        r=copy.deepcopy(self.oracle);r['Sliver Construct']['type_line']='Artifact Creature — Golem'
        with self.assertRaises(ValueError):m.validate_witnesses(r,self.rows)
    def test_primary_sources_substantive_and_pinned(self):
        from hashlib import sha256
        for p in m.profiles()['sources'].values():
            a=p['source_audit']['primary'];self.assertFalse(a['actual_primary_stub']);self.assertGreater(len(a['body']),300);self.assertEqual(sha256((ROOT/a['path']).read_bytes()).hexdigest(),a['source_sha256'])
    def test_no_flags_history_or_created_witnesses(self):
        forbidden={'reset_death_history','set_counter','set_keyword','set_tapped','set_damage','destroy'}
        for case in self.cases.values():
            self.assertFalse(any(s.get('state')for s in case['setup']));self.assertFalse({s['op']for s in case['steps']}&forbidden)
    def test_actual_source_and_ally_casts_are_paid(self):
        from recipes import cost_from_oracle
        for case in self.cases.values():
            setup={s['ref']:s for s in case['setup']};steps=case['steps']
            for ref in('source','ally'):
                i=next(i for i,s in enumerate(steps)if s['op']=='cast'and s['ref']==ref);p=setup[ref]['player'];fee=cost_from_oracle(self.oracle[setup[ref]['name']]);fund=[next(s['value']for s in reversed(steps[:i])if s['op']=='set_mana'and s['player']==p and s['color']==k)for k in range(6)];self.assertEqual(fund,fee)
    def test_every_creature_cast_on_actual_own_main(self):
        for case in self.cases.values():
            setup={s['ref']:s for s in case['setup']};active=None
            for s in case['steps']:
                if s['op']=='turn':active=s['player']
                if s['op']=='cast'and 'Instant'not in self.oracle[setup[s['ref']]['name']]['type_line']:self.assertEqual(active,setup[s['ref']]['player'])
            self.assertFalse(any(s['op']=='can_cast'for s in case['steps']))
    def test_actual_scheduled_maturity_not_sick_flag_edit(self):
        for case in self.cases.values():
            steps=case['steps'];i=next(i for i,s in enumerate(steps)if s['op']=='cast'and s['ref']=='ally');j=next(i for i,s in enumerate(steps)if s['op']=='attack');self.assertEqual(sum(s['op']=='advance_scheduled_turn'for s in steps[i:j]),2)
    def test_native_declaration_completed_before_damage(self):
        for case in self.cases.values():
            s=case['steps'];ops=[x['op']for x in s];self.assertLess(ops.index('finish_attackers'),ops.index('begin_blockers'));self.assertLess(ops.index('advance_combat'),ops.index('combat_damage'));self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='ally'and x.get('property')=='blocked'and x['value']==0 for x in s[ops.index('advance_combat'):ops.index('combat_damage')]))
    def test_no_unforced_AI_damage_allocation(self):
        for case in self.cases.values():
            self.assertEqual(sum(s['op']=='block'for s in case['steps']),1);self.assertTrue(all(s['value']==0 for s in case['steps']if s['op']=='block'));self.assertFalse(any(s['op']in('choose_target','choose_number','choose_damage_target')for s in case['steps']if s.get('ref')!='ally'))
    def test_menace_positive_power_and_only_one_real_blocker(self):
        for c in(m.BOGGART,m.BELLIGERENT):
            case=self.cases[c];ally=next(s['name']for s in case['setup']if s['ref']=='ally');self.assertGreater(int(self.oracle[ally]['power']),0);self.assertEqual([s['name']for s in case['setup']if s['zone']=='battlefield'],['Glory Seeker'])
    def test_goblin_OR_elemental_scope_not_intersection(self):
        text=self.oracle[self.cases[m.BOGGART]['card']]['oracle_text'];self.assertIn('Goblins you control and Elementals you control',text);self.assertEqual(next(s['name']for s in self.cases[m.BOGGART]['setup']if s['ref']=='ally'),'Goblin Piker')
    def test_sliver_global_vs_owned_scope_is_distinct(self):
        b=self.cases[m.BELLIGERENT];s=self.cases[m.SHIFTING];self.assertIn('you control',self.oracle[b['card']]['oracle_text']);self.assertNotIn('you control',self.oracle[s['card']]['oracle_text']);bp={x['ref']:x['player']for x in b['setup']};sp={x['ref']:x['player']for x in s['setup']};self.assertEqual(bp['source'],bp['ally']);self.assertNotEqual(sp['source'],sp['ally'])
    def test_true_typed_and_color_witnesses(self):
        self.assertEqual(self.oracle['Sliver Construct']['type_line'],'Artifact Creature — Sliver Construct');self.assertEqual(self.oracle['Grizzly Bears']['colors'],['G']);self.assertEqual(self.oracle['Glory Seeker']['colors'],['W']);self.assertEqual(self.oracle['Glory Seeker']['oracle_text'],'')
    def test_horsemanship_granted_not_intrinsic(self):
        case=self.cases[m.SUN];self.assertEqual(next(s['name']for s in case['setup']if s['ref']=='ally'),'Grizzly Bears');self.assertEqual(self.oracle['Grizzly Bears']['oracle_text'],'');self.assertIn('Creatures you control have horsemanship',self.oracle[case['card']]['oracle_text'])
    def test_vela_real_bounce_after_combat_and_new_hand_binding(self):
        s=self.cases[m.VELA]['steps'];i=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='return');self.assertTrue(any(x['op']=='end_combat'for x in s[:i]));self.assertTrue(any(x['op']=='choose_target'and x['ref']=='ally'for x in s[:i]));self.assertTrue(any(x['op']=='bind_hand'and x['ref']=='ally'for x in s[i:]));self.assertTrue(any(x['op']=='assert_life'and x['player']==0 and x['value']==17 for x in s[i:]));self.assertTrue(any(x['op']=='assert_zone_multiplicity'and x['player']==1 and x['zone']=='hand'and x['index']==self.rows['Grizzly Bears']['csvid']and x['value']==1 for x in s[i:]))
    def test_supported_schema_and_final_choices_zero(self):
        from generate_cases import OPS,PROPERTIES
        for case in self.cases.values():
            self.assertEqual(case['steps'][-1],dict(op='assert_unused_choices',value=0))
            for s in case['steps']:
                self.assertIn(s['op'],OPS)
                if s['op']=='assert_card':self.assertIn(s['property'],PROPERTIES)
    def test_self_contained_local_profiles_and_holds(self):
        self.assertTrue(m.PROFILE.is_relative_to(HERE));self.assertTrue(all(any('Zero-power'in g for g in m.GAPS[c])for c in m.IDS));self.assertTrue(any('partial blocker'in g for g in m.GAPS[m.BOGGART]));self.assertEqual({p for c,v,p in m.CONTROL},{0,1})

class MatrixGuards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=m.profiles();cls.rows={n:x['registry']for g in('sources','witnesses')for n,x in p[g].items()};cls.oracle={n:x['oracle']for g in('sources','witnesses')for n,x in p[g].items()};cls.cases={}
        for c in m.IDS:
            n=next(n for n,r in cls.rows.items()if r['csvid']==c);s=m.classify(cls.oracle[n],c);v=m.variants(s);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=cls.oracle[n]['oracle_text'],variants=v)
            for case in m.expand(n,c,d,s,v,cls.rows,cls.oracle):cls.cases[case['name']]=case
    def case(self,c,mode,p=0):return self.cases[m.label(c,mode,p)]
    def test_complete_mirrored_six_card_scope(self):
        self.assertEqual(len(self.cases),sum(2*len(m.MODES[c])for c in m.IDS));self.assertEqual(len(m.FRESH_CONTROL),6)
        for c,mode,p in m.FRESH_CONTROL:self.assertIn(m.label(c,mode,p),self.cases)
    def test_all_casts_use_actual_legal_main_or_instant(self):
        for case in self.cases.values():
            setup={s['ref']:s for s in case['setup']};active=None
            for s in case['steps']:
                if s['op']=='turn':active=s['player']
                if s['op']=='cast'and 'Instant'not in self.oracle[setup[s['ref']]['name']]['type_line']:self.assertEqual(active,setup[s['ref']]['player'],case['name'])
    def test_no_synthetic_state_and_all_steps_supported(self):
        from generate_cases import OPS,PROPERTIES
        for case in self.cases.values():
            self.assertFalse(any(s.get('state')for s in case['setup']));self.assertEqual(case['steps'][-1],dict(op='assert_unused_choices',value=0))
            for s in case['steps']:
                self.assertIn(s['op'],OPS)
                if s['op']=='assert_card':self.assertIn(s['property'],PROPERTIES)
            self.assertFalse({s['op']for s in case['steps']}&{'destroy','reset_death_history','set_counter','set_keyword','set_damage'})
    def test_positive_power_attackers_only(self):
        for case in self.cases.values():
            setup={s['ref']:s for s in case['setup']}
            for s in case['steps']:
                if s['op']=='attack':self.assertGreater(int(self.oracle[setup[s['ref']]['name']]['power']),0)
    def test_menace_one_of_two_requires_final_group_check(self):
        for c in(m.BOGGART,m.BELLIGERENT):
            for p in(0,1):
                s=self.case(c,'one_of_two',p)['steps'];i=next(i for i,x in enumerate(s)if x['op']=='advance_combat');self.assertTrue(any(x['op']=='block'and x['value']==1 for x in s[:i]));self.assertTrue(any(x['op']=='assert_card'and x.get('property')=='blocked'and x['value']==0 for x in s[i:]));self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='blocker'and x.get('property')=='blocking_count'and x['value']==0 for x in s[i:]))
    def test_two_block_group_then_actual_paid_attacker_bounce(self):
        for c in(m.BOGGART,m.BELLIGERENT):
            for p in(0,1):
                s=self.case(c,'two_blockers',p)['steps'];i=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='return');j=next(i for i,x in enumerate(s)if x['op']=='combat_damage');self.assertLess(i,j);self.assertEqual(sum(x['op']=='block'and x['value']==1 for x in s[:i]),2);self.assertTrue(any(x['op']=='assert_card'and x.get('property')=='blocked'and x['value']==1 for x in s[:i]));self.assertTrue(any(x['op']=='bind_hand'and x['ref']=='ally'for x in s[i:j]));self.assertFalse(any(x['op']=='choose_number'for x in s))
    def test_independent_goblin_and_positive_elemental_OR(self):
        case=self.case(m.BOGGART,'elemental_menace');ally=next(x['name']for x in case['setup']if x['ref']=='ally');self.assertEqual(ally,'Earth Elemental');self.assertGreater(int(self.oracle[ally]['power']),0);self.assertNotIn('Goblin',self.oracle[ally]['type_line']);self.assertTrue(any(s['op']=='block'and s['value']==0 for s in case['steps']))
    def test_intimidate_shared_color_and_artifact_exceptions(self):
        for c in(m.TANGLE,m.VELA):
            for mode,wanted in [('same_color_block',1),('artifact_block',1),('multicolor_shared',1),('multicolor_different',0)]:
                self.assertEqual([s['value']for s in self.case(c,mode)['steps']if s['op']=='block'],[wanted])
        self.assertEqual([s['value']for s in self.case(m.VELA,'source_blue_block')['steps']if s['op']=='block'],[1]);self.assertEqual([s['value']for s in self.case(m.VELA,'source_black_block')['steps']if s['op']=='block'],[1])
    def test_global_sliver_and_horse_defender_exceptions(self):
        for c,mode in[(m.SHIFTING,'sliver_blocker'),(m.SUN,'horse_blocker')]:self.assertEqual([s['value']for s in self.case(c,mode)['steps']if s['op']=='block'],[1])
        self.assertEqual([s['value']for s in self.case(m.SHIFTING,'artifact_blocker')['steps']if s['op']=='block'],[0]);self.assertEqual([s['value']for s in self.case(m.SUN,'flying_only')['steps']if s['op']=='block'],[0])
    def test_actual_control_change_preserves_original_owner(self):
        for c in m.IDS:
            for p in(0,1):
                s=self.case(c,'control_return',p)['steps'];self.assertTrue(any(x['op']=='bind_permanent_copy'and x['ref']=='source'and x['player']==1-p for x in s));self.assertTrue(any(x['op']=='bind_hand'and x['ref']=='source'and x['player']==p for x in s));self.assertEqual([x['value']for x in s if x['op']=='block'],[1])
    def test_transformed_internal_identity_not_physical_rename(self):
        for c in m.IDS:
            s=self.case(c,'source_blanked')['steps'];i=next(i for i,x in enumerate(s)if x['op']=='can_target_creature');self.assertEqual(s[i]['value'],0);self.assertFalse(any(x['op']=='assert_zone_multiplicity'and x['zone']=='battlefield'and x['player']==0 and x['index']==c for x in s[i:]));self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='in_play'and x['value']==1 for x in s[i:]))
    def test_removed_after_complete_legal_block_stays_blocked(self):
        for c in(m.TANGLE,m.SHIFTING,m.SUN,m.VELA):
            s=self.case(c,'removed_after_block')['steps'];i=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='return');self.assertTrue(any(x['op']=='assert_card'and x.get('property')=='blocked'and x['value']==1 for x in s[:i]));self.assertTrue(any(x['op']=='assert_card'and x.get('property')=='blocked'and x['value']==1 for x in s[i:]))
    def test_vela_actual_departure_and_typed_negatives(self):
        for mode,life in [('own_creature_death',19),('own_creature_exile',19),('other_player_creature',20),('own_noncreature',20),('simultaneous_two',18),('prevented_loss',19)]:
            self.assertTrue(any(s['op']=='assert_life'and s['player']==1 and s['value']==life for s in self.case(m.VELA,mode)['steps']),mode)
        self.assertTrue(any(s['op']=='cast'and s['ref']=='prevention'for s in self.case(m.VELA,'prevented_loss')['steps']))
    def test_counterspell_has_real_pending_source_spell(self):
        for c in m.IDS:
            s=self.case(c,'countered')['steps'];i=next(i for i,x in enumerate(s)if x['op']=='cast_response');self.assertTrue(any(x['op']=='announce_spell'and x['ref']=='source'for x in s[:i]));self.assertTrue(any(x['op']=='resolve_response'for x in s[i:]))
    def test_true_replay_without_input_oracle_setters(self):
        for c in m.IDS:
            ops=[s['op']for s in self.case(c,'replay')['steps']];self.assertIn('capture',ops);self.assertIn('ai_roundtrip',ops);self.assertIn('restore',ops);self.assertIn('assert_recorded_state',ops)

if __name__=='__main__':unittest.main()
