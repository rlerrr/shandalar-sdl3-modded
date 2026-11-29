"""Standalone own-home discovery checks, without author sibling dependencies."""
from pathlib import Path
import copy,json,sys,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if(p/'src/magic/tests/duel/recipes.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import conditional_flying_stat_composition_recipes as m
class Guards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=m.profiles();cls.rows={n:x['registry']for g in('sources','witnesses')for n,x in p[g].items()};cls.oracle={n:x['oracle']for g in('sources','witnesses')for n,x in p[g].items()};cls.cases={}
        for c,mode,p in m.CONTROL:
            n=next(n for n,r in cls.rows.items()if r['csvid']==c);s=m.classify(cls.oracle[n],c);v=[f'{mode}_{p}'];d=dict(family=m.FAMILY,version=2,params=s,oracle_text=cls.oracle[n]['oracle_text'],variants=v);cls.cases[c]=m.expand(n,c,d,s,v,cls.rows,cls.oracle)[0]
    def test_eight_whole_current_source_records(self):
        from generate_cases import registry
        rows={x['name']:x for x in registry()if x['kind']=='card'};oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];m.validate_witnesses(oracle,rows);self.assertEqual(set(self.cases),set(m.PILOT_IDS))
    def test_own_CSVID_homes_only_from_populated_tree(self):
        for c in m.IDS:
            p=list((m.PROFILE.parent/'cases/cards'/f'{c//100:03d}').glob(f'{c:05d}-*.json'));self.assertEqual(len(p),1);home=json.loads(p[0].read_bytes());self.assertEqual(home['csvid'],c);self.assertTrue(all(x['family']==m.FAMILY for x in home['recipes']))
    def test_whole_Oracle_mutations_rejected(self):
        for n,p in m.profiles()['sources'].items():
            for field in('oracle_text','oracle_id','mana_cost','type_line','power','toughness'):
                r=copy.deepcopy(p['oracle']);r[field]+=' changed'
                with self.assertRaises(ValueError):m.classify(r,p['registry']['csvid'])
    def test_actual_normal_witness_records_not_token_names(self):
        for p in m.profiles()['witnesses'].values():self.assertEqual(p['oracle']['layout'],'normal');self.assertNotIn('Token',p['oracle']['type_line'])
        self.assertEqual(self.oracle['Scryb Sprites']['mana_cost'],'{G}');self.assertEqual(self.oracle['Wild Griffin']['mana_cost'],'{2}{W}')
    def test_substantive_primary_source_pins(self):
        from hashlib import sha256
        for pin in m.profiles()['sources'].values():
            a=pin['source_audit']['primary'];self.assertFalse(a['actual_primary_stub']);self.assertEqual(sha256((ROOT/a['path']).read_bytes()).hexdigest(),a['source_sha256']);self.assertGreater(len(a['body']),250)
    def test_no_constructed_state_counters_or_callbacks(self):
        for case in self.cases.values():
            self.assertFalse(any(x.get('state')for x in case['setup']));self.assertFalse({x['op']for x in case['steps']}&{'destroy','reset_death_history','set_keyword','set_counter','set_tapped','set_damage'})
    def test_actual_main_turn_for_all_noninstant_casts(self):
        for case in self.cases.values():
            setup={x['ref']:x for x in case['setup']};active=None
            for s in case['steps']:
                if s['op']=='turn':active=s['player']
                if s['op']=='cast'and'Instant'not in self.oracle[setup[s['ref']]['name']]['type_line']:self.assertEqual(active,setup[s['ref']]['player'])
            self.assertFalse(any(s['op']=='can_cast'for s in case['steps']))
    def test_exact_paid_source_fees(self):
        from recipes import cost_from_oracle
        for c,case in self.cases.items():
            steps=case['steps'];i=next(i for i,s in enumerate(steps)if s['op']=='cast'and s['ref']=='source');p=next(x['player']for x in case['setup']if x['ref']=='source');pool=[next(s['value']for s in reversed(steps[:i])if s['op']=='set_mana'and s['player']==p and s['color']==k)for k in range(6)];self.assertEqual(pool,[0,1,1,0,0,0]if c==m.STORMBLADE else cost_from_oracle(self.oracle[case['card']]))
    def test_stormblade_preserves_hybrid_and_all_printed_colors(self):
        rec=self.oracle[self.cases[m.STORMBLADE]['card']];self.assertEqual(rec['mana_cost'],'{W/B}{U}');self.assertEqual(rec['colors'],['B','U','W']);self.assertIn('another multicolored permanent',rec['oracle_text']);self.assertTrue(any(s['op']=='assert_matching_permanents'and s['property']=='color'and s['value']==38 for s in self.cases[m.STORMBLADE]['steps']))
    def test_zero_cost_artifact_is_real_paid_action(self):
        case=self.cases[m.TINKER];self.assertEqual(next(x['name']for x in case['setup']if x['ref']=='qualifier'),'Darksteel Relic');self.assertTrue(any(s['op']=='cast'and s['ref']=='qualifier'for s in case['steps']));self.assertEqual(self.oracle['Darksteel Relic']['mana_cost'],'{0}')
    def test_Faerie_and_Griffin_distinct_printed_scope(self):
        self.assertIn('a Faerie',self.oracle[self.cases[m.BOGGART]['card']]['oracle_text']);self.assertIn('a Griffin creature',self.oracle[self.cases[m.GRIFFIN]['card']]['oracle_text']);self.assertIn('Faerie',self.oracle['Scryb Sprites']['type_line']);self.assertIn('Griffin',self.oracle['Wild Griffin']['type_line']);self.assertTrue(any('PERMANENT'in x for x in m.GAPS[m.BOGGART]))
    def test_independent_conditional_and_witness_PT(self):
        for c,power,tough in[(m.TINKER,2,3),(m.BOGGART,2,3),(m.STORMBLADE,3,2),(m.OSPREY,2,3),(m.GRIFFIN,4,4),(m.APPRENTICE,4,2),(m.LIGHTWALKER,3,2),(m.CORSAIR,2,1)]:
            s=self.cases[c]['steps'];self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='power'and x['value']==power for x in s));self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='toughness'and x['value']==tough for x in s))
    def test_actual_Aura_target_and_independent_modifier(self):
        s=self.cases[m.OSPREY]['steps'];self.assertTrue(any(x['op']=='choose_target'and x['ref']=='source'for x in s));self.assertIn('gets +1/+2',self.oracle['Holy Strength']['oracle_text'])
    def test_real_equip_one_after_real_Equipment_cast(self):
        s=self.cases[m.APPRENTICE]['steps'];i=next(i for i,x in enumerate(s)if x['op']=='activate');self.assertTrue(any(x['op']=='cast'and x['ref']=='qualifier'for x in s[:i]));self.assertTrue(any(x['op']=='choose_target'and x['ref']=='source'for x in s[:i]));self.assertEqual(next(x['value']for x in reversed(s[:i])if x['op']=='set_mana'and x['color']==0),1);self.assertIn('Equip {1}',self.oracle['Bonesplitter']['oracle_text'])
    def test_counter_from_actual_paid_targeted_spell(self):
        case=self.cases[m.LIGHTWALKER];self.assertEqual(next(x['name']for x in case['setup']if x['ref']=='qualifier'),'Hunger of the Howlpack');s=case['steps'];i=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='qualifier');self.assertTrue(any(x['op']=='choose_target'and x['ref']=='source'for x in s[:i]));self.assertTrue(any(x['op']=='assert_counter'and x['counter_kind']=='plus1'and x['value']==1 for x in s[i:]));self.assertFalse(any(x['op']=='destroy'for x in s))
    def test_counter_getter_only_after_entry(self):
        for case in self.cases.values():
            live=False
            for s in case['steps']:
                if s['op']=='assert_card'and s.get('ref')=='source'and s.get('property')=='in_play'and s['value']==1:live=True
                if s['op']=='assert_counter':self.assertTrue(live)
    def test_real_scheduled_source_maturity(self):
        for case in self.cases.values():
            s=case['steps'];i=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='source');j=next(i for i,x in enumerate(s)if x['op']=='attack');self.assertEqual(sum(x['op']=='advance_scheduled_turn'for x in s[i:j]),2)
    def test_actual_completed_combat_no_raw_Flying_getter(self):
        for case in self.cases.values():
            s=case['steps'];ops=[x['op']for x in s];i=ops.index('advance_combat');j=ops.index('combat_damage');self.assertLess(ops.index('finish_attackers'),ops.index('begin_blockers'));self.assertEqual([x['value']for x in s if x['op']=='block'],[0]);self.assertTrue(any(x['op']=='assert_card'and x.get('property')=='blocked'and x['value']==0 for x in s[i:j]));self.assertFalse(any(x.get('property')=='flying'for x in s))
    def test_explicit_local_holds_and_bilateral_controls(self):
        self.assertTrue(m.PROFILE.is_relative_to(HERE));self.assertEqual({p for c,v,p in m.CONTROL},{0,1});self.assertTrue(any('UB and UW'in x for x in m.GAPS[m.STORMBLADE]));self.assertTrue(any('Forced Adaptation'in x for x in m.GAPS[m.LIGHTWALKER]));self.assertTrue(any('defense'in x for x in m.GAPS[m.CORSAIR]))
    def test_step_schema_and_no_unconsumed_input_expectation(self):
        from generate_cases import OPS,PROPERTIES,validate_counter_observation
        for case in self.cases.values():
            self.assertEqual(case['steps'][-1],dict(op='assert_unused_choices',value=0))
            for s in case['steps']:
                self.assertIn(s['op'],OPS)
                if s['op']=='assert_card':self.assertIn(s['property'],PROPERTIES)
                if s['op']=='assert_counter':validate_counter_observation(s)

class MatrixGuards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=m.profiles();cls.rows={n:x['registry']for g in('sources','witnesses')for n,x in p[g].items()};cls.oracle={n:x['oracle']for g in('sources','witnesses')for n,x in p[g].items()};cls.cases={}
        for c in m.IDS:
            n=next(n for n,r in cls.rows.items()if r['csvid']==c);s=m.classify(cls.oracle[n],c);v=m.variants(s);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=cls.oracle[n]['oracle_text'],variants=v)
            for case in m.expand(n,c,d,s,v,cls.rows,cls.oracle):cls.cases[case['name']]=case
    def case(self,c,v,p=0):return self.cases[m.label(c,v,p)]
    def blocks(self,c,v,p=0):return [x['value']for x in self.case(c,v,p)['steps']if x['op']=='block']
    def test_full_eleven_scope_no_duplicate_variants(self):
        self.assertEqual(len(m.IDS),11);self.assertEqual(len(m.FOLLOW_CONTROL),3)
        for c in m.IDS:self.assertEqual(len(m.MODES[c]),len(set(m.MODES[c])))
        self.assertEqual(len(self.cases),2*sum(len(m.MODES[c])for c in m.IDS))
    def test_three_followers_are_exact_native_callback_aliases(self):
        byid={x['registry']['csvid']:x for x in m.profiles()['sources'].values()}
        for c in m.FOLLOWERS:
            a,b=byid[c],byid[m.KIND[c]];self.assertEqual(a['registry']['handler'],b['registry']['handler']);self.assertEqual(a['source_audit']['primary']['callback_sha256'],b['source_audit']['primary']['callback_sha256']);self.assertTrue(a['source_audit']['exact_follower']['same_registered_callback'])
    def test_all_noninstant_casts_on_actual_owner_main(self):
        for case in self.cases.values():
            setup={x['ref']:x for x in case['setup']};active=None
            for s in case['steps']:
                if s['op']=='turn':active=s['player']
                if s['op']=='cast'and'Instant'not in self.oracle[setup[s['ref']]['name']]['type_line']:self.assertEqual(active,setup[s['ref']]['player'],case['name'])
    def test_no_manufactured_states_and_schema_current(self):
        from generate_cases import OPS,PROPERTIES,validate_counter_observation
        for case in self.cases.values():
            self.assertFalse(any(x.get('state')for x in case['setup']));self.assertEqual(case['steps'][-1],dict(op='assert_unused_choices',value=0));self.assertFalse({x['op']for x in case['steps']}&{'destroy','set_counter','reset_death_history','set_keyword','set_damage'})
            for s in case['steps']:
                self.assertIn(s['op'],OPS)
                if s['op']=='assert_card':self.assertIn(s['property'],PROPERTIES)
                if s['op']=='assert_counter':validate_counter_observation(s)
    def test_follower_controls_use_real_costs_and_printed_PT(self):
        for c,mode,p in m.FOLLOW_CONTROL:
            s=self.case(c,mode,p)['steps'];i=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='source');n=self.case(c,mode,p)['card'];wanted=__import__('recipes').cost_from_oracle(self.oracle[n]);pool=[next(x['value']for x in reversed(s[:i])if x['op']=='set_mana'and x['player']==p and x['color']==k)for k in range(6)];self.assertEqual(pool,wanted)
        for c,mode,p,pt in[(m.CUB,'equipped',0,(5,3)),(m.TRAINEE,'enchanted',1,(4,5)),(m.FISH,'attacking',0,(1,1))]:
            for key,value in zip(('power','toughness'),pt):self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')==key and x['value']==value for x in self.case(c,mode,p)['steps']))
    def test_real_Faerie_noncreature_and_multicolor_noncreature(self):
        for c,mode,name in[(m.BOGGART,'faerie_noncreature','Faerie Tauntings'),(m.STORMBLADE,'multicolor_noncreature','Sterling Grove')]:
            case=self.case(c,mode);self.assertEqual(next(x['name']for x in case['setup']if x['ref']=='qualifier'),name);self.assertNotIn('Creature',self.oracle[name]['type_line']);self.assertEqual(self.blocks(c,mode),[0])
    def test_multicolor_source_alone_and_identity_only_do_not_qualify(self):
        self.assertEqual(self.blocks(m.STORMBLADE,'unqualified'),[1]);self.assertEqual(self.blocks(m.STORMBLADE,'color_identity_only'),[1]);self.assertEqual(self.oracle['Selesnya Cluestone']['colors'],[])
    def test_both_hybrid_payment_branches_are_real(self):
        s=self.case(m.STORMBLADE,'payment_UW')['steps'];i=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='source');pool=[next(x['value']for x in reversed(s[:i])if x['op']=='set_mana'and x['player']==0 and x['color']==k)for k in range(6)];self.assertEqual(pool,[0,0,1,0,0,1]);self.assertIn('UB and UW',' '.join(m.MATRIX_GAPS))
    def test_presence_qualifier_wrong_controller_and_type(self):
        for c in m.PRESENCE:
            self.assertEqual(self.blocks(c,'opposing_qualifier'),[1]);self.assertEqual(self.blocks(c,'nonqualifier'),[1])
    def test_equipment_vs_Aura_and_other_host_predicates(self):
        for c in(m.APPRENTICE,m.CUB):
            for v in('unattached','aura_only','qualifier_on_other','short_equip'):self.assertEqual(self.blocks(c,v),[1])
        for c in(m.OSPREY,m.TRAINEE):
            for v in('equipment_only','qualifier_on_other'):self.assertEqual(self.blocks(c,v),[1])
    def test_actual_qualifier_loss_before_and_after_completed_block(self):
        for c in m.IDS:
            if m.KIND[c]==m.CORSAIR:continue
            self.assertEqual(self.blocks(c,'qualifier_removed'),[1]);self.assertEqual(self.blocks(c,'after_attack'),[1]);self.assertEqual(self.blocks(c,'after_block'),[1]);s=self.case(c,'after_block')['steps'];i=next(i for i,x in enumerate(s)if x['op']=='advance_combat');self.assertTrue(any(x['op']=='assert_card'and x.get('property')=='blocked'and x['value']==1 for x in s[i:]))
    def test_control_change_keeps_attachments_and_counters(self):
        for c in m.IDS:
            s=self.case(c,'control_change')['steps'];self.assertTrue(any(x['op']=='bind_permanent_copy'and x['ref']=='source'and x['player']==1 for x in s));self.assertEqual(self.blocks(c,'control_change'),[1]if m.KIND[c]in m.PRESENCE else[0])
    def test_defending_does_not_make_Corsair_or_Fish_fly(self):
        for c in(m.CORSAIR,m.FISH):self.assertEqual(self.blocks(c,'defend_flyer'),[0]);self.assertEqual(self.blocks(c,'defend_ground'),[1]);self.assertEqual(self.blocks(c,'unqualified'),[0])
    def test_actual_fresh_rejection_has_other_legal_declaration(self):
        for c in m.IDS:
            s=self.case(c,'fresh_source')['steps'];self.assertTrue(any(x['op']=='attack'and x['ref']=='source'and x['value']==0 for x in s));self.assertTrue(any(x['op']=='attack'and x['ref']=='other'and x['value']==1 for x in s));self.assertTrue(any(x['op']=='finish_attackers'for x in s))
    def test_counter_removal_and_other_counter_are_real(self):
        self.assertEqual(self.blocks(m.LIGHTWALKER,'other_counter'),[1]);self.assertEqual(self.blocks(m.LIGHTWALKER,'counter_removed'),[1]);s=self.case(m.LIGHTWALKER,'counter_removed')['steps'];self.assertTrue(any(x['op']=='activate'and x['ref']=='remover'for x in s));self.assertTrue(any(x['op']=='assert_counter'and x['counter_kind']=='plus1'and x['value']==0 for x in s))
    def test_real_upkeep_route_follows_untap_and_paid_Aura(self):
        case=self.case(m.LIGHTWALKER,'upkeep_counter');self.assertEqual(next(x['name']for x in case['setup']if x['ref']=='qualifier'),'Forced Adaptation');s=case['steps'];i=next(i for i,x in enumerate(s)if x['op']=='upkeep_step');self.assertTrue(any(x['op']=='untap_step'for x in s[:i]));self.assertTrue(any(x['op']=='cast'and x['ref']=='qualifier'for x in s[:i]));self.assertTrue(any(x['op']=='assert_counter'and x['value']==1 for x in s[i:]))
    def test_real_return_rebind_and_new_object_entry(self):
        for c in m.IDS:
            s=self.case(c,'returned_after_attack')['steps'];self.assertEqual(sum(x['op']=='cast'and x['ref']=='source'for x in s),2);i=next(i for i,x in enumerate(s)if x['op']=='bind_hand'and x['ref']=='source');self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='tapped'and x['value']==0 for x in s[i:]));self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='sick'and x['value']==1 for x in s[i:]))
    def test_no_unentered_counter_reads(self):
        for case in self.cases.values():
            live=False
            for s in case['steps']:
                if s['op']=='assert_card'and s.get('ref')=='source'and s.get('property')=='in_play'and s['value']==1:live=True
                if s['op']=='assert_counter':self.assertTrue(live)
    def test_control_Aura_follows_actual_host_combat_death(self):
        for c in(m.BOGGART,m.STORMBLADE,m.GRIFFIN):
            for p in(0,1):
                steps=self.case(c,'control_change',p)['steps'];j=next(i for i,x in enumerate(steps)if x['op']=='combat_damage');self.assertTrue(any(x['op']=='assert_zone_multiplicity'and x['player']==1-p and x['zone']=='graveyard'and x['index']==44 and x['value']==1 for x in steps[j:]));self.assertFalse(any(x['op']=='assert_card'and x.get('ref')=='control'and x.get('property')=='in_play'and x['value']==1 for x in steps[j:]))
    def test_replay_uses_actual_capture_ai_restore(self):
        for c in m.IDS:
            ops=[x['op']for x in self.case(c,'replay')['steps']];self.assertTrue({'capture','record_state','ai_roundtrip','restore','assert_recorded_state'}<=set(ops))

if __name__=='__main__':unittest.main()
