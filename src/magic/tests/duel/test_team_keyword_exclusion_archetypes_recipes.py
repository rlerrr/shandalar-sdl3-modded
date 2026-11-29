"""Source-local discovery guards; own five homes only in a populated tree."""
from pathlib import Path
import copy,json,sys,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if(p/'src/magic/tests/duel/recipes.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import team_keyword_exclusion_archetypes_recipes as m
class Guards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=m.profiles();cls.rows={n:x['registry']for g in('sources','witnesses')for n,x in p[g].items()};cls.oracle={n:x['oracle']for g in('sources','witnesses')for n,x in p[g].items()};cls.cases={}
        for c,v,p in m.CONTROL:
            n=next(n for n,r in cls.rows.items()if r['csvid']==c);s=m.classify(cls.oracle[n],c);variants=[f'{v}_{p}'];d=dict(family=m.FAMILY,version=2,params=s,oracle_text=cls.oracle[n]['oracle_text'],variants=variants);cls.cases[c]=m.expand(n,c,d,s,variants,cls.rows,cls.oracle)[0]
    def test_five_whole_current_records(self):
        from generate_cases import registry
        rows={r['name']:r for r in registry()if r['kind']=='card'};oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];m.validate_witnesses(oracle,rows);self.assertEqual(set(self.cases),set(m.IDS))
    def test_own_CSVID_homes_only(self):
        for c in m.IDS:
            paths=list((m.PROFILE.parent/'cases/cards'/f'{c//100:03d}').glob(f'{c:05d}-*.json'));self.assertEqual(len(paths),1);home=json.loads(paths[0].read_bytes());self.assertEqual(home['csvid'],c);self.assertTrue(all(x['family']==m.FAMILY for x in home['recipes']))
    def test_whole_Oracle_mutations_rejected(self):
        for n,p in m.profiles()['sources'].items():
            for field in('oracle_text','oracle_id','mana_cost','type_line','power','toughness'):
                r=copy.deepcopy(p['oracle']);r[field]+=' changed'
                with self.assertRaises(ValueError):m.classify(r,p['registry']['csvid'])
    def test_substantive_active_primary_pins(self):
        from hashlib import sha256
        for x in m.profiles()['sources'].values():
            a=x['source_audit']['primary'];self.assertFalse(a['actual_primary_stub']);self.assertIn('archetype(player, event,',a['body']);self.assertEqual(sha256((ROOT/a['path']).read_bytes()).hexdigest(),a['source_sha256'])
    def test_whole_team_grant_loss_and_cannot_gain_words(self):
        for c,case in self.cases.items():
            t=self.oracle[case['card']]['oracle_text'];self.assertIn('Creatures you control have '+m.KEYWORD[c],t);self.assertIn('Creatures your opponents control lose '+m.KEYWORD[c],t);self.assertIn("can't have or gain "+m.KEYWORD[c],t)
    def test_no_manufactured_keyword_state_or_history(self):
        for case in self.cases.values():
            self.assertFalse(any(x.get('state')for x in case['setup']));self.assertFalse({x['op']for x in case['steps']}&{'destroy','set_keyword','set_player_bits','reset_death_history','set_counter','set_tapped','set_damage'})
    def test_all_successful_noninstant_casts_own_main(self):
        for case in self.cases.values():
            setup={x['ref']:x for x in case['setup']};active=None
            for s in case['steps']:
                if s['op']=='turn':active=s['player']
                if s['op']=='cast'and'Instant'not in self.oracle[setup[s['ref']]['name']]['type_line']:self.assertEqual(setup[s['ref']]['player'],active)
            self.assertFalse(any(x['op']=='can_cast'for x in case['steps']))
    def test_paid_source_and_witness_fees_exact(self):
        from recipes import cost_from_oracle
        for case in self.cases.values():
            setup={x['ref']:x for x in case['setup']};steps=case['steps']
            for i,s in enumerate(steps):
                if s['op']!='cast':continue
                row=setup[s['ref']];p=row['player'];pool=[next(x['value']for x in reversed(steps[:i])if x['op']=='set_mana'and x['player']==p and x['color']==k)for k in range(6)];self.assertEqual(pool,cost_from_oracle(self.oracle[row['name']]))
    def test_real_scheduled_maturity_for_declared_creatures(self):
        for c,case in self.cases.items():
            if c==m.ENDURANCE:continue
            self.assertTrue(any(x['op']=='advance_scheduled_turn'for x in case['steps']));self.assertTrue(any(x['op']=='finish_attackers'for x in case['steps']));self.assertTrue(any(x['op']=='advance_combat'for x in case['steps']))
    def test_natural_opposing_keyword_witnesses_are_normal(self):
        for n,word in[("Garruk's Companion",'Trample'),('Youthful Knight','First strike'),('Sacred Wolf','Hexproof'),('Giant Scorpion','Deathtouch'),('Scryb Sprites','Flying')]:self.assertEqual(self.oracle[n]['layout'],'normal');self.assertIn(word,self.oracle[n]['oracle_text'])
    def test_trample_two_real_blocker_returns_and_forced_totals(self):
        s=self.cases[m.AGGRESSION]['steps'];self.assertEqual(sum(x['op']=='combat_damage'for x in s),2);self.assertEqual(sum(x['op']=='bind_hand'for x in s),2);self.assertTrue(any(x['op']=='assert_life'and x['player']==1 and x['value']==18 for x in s));self.assertFalse(any(x['op']=='choose_player'for x in s));self.assertEqual(sum(x['op']=='assert_card'and x.get('property')=='blocked'and x['value']==1 for x in s),4)
    def test_first_strike_survives_opposing_printed_first_strike(self):
        case=self.cases[m.COURAGE];self.assertEqual(next(x['name']for x in case['setup']if x['ref']=='enemy'),'Youthful Knight');s=case['steps'];i=next(i for i,x in enumerate(s)if x['op']=='combat_damage');self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='ally'and x.get('property')=='damage'and x['value']==0 for x in s[i:]));self.assertTrue(any(x['op']=='assert_zone_multiplicity'and x['zone']=='graveyard'and x['index']==self.rows['Youthful Knight']['csvid']and x['value']==1 for x in s[i:]))
    def test_deathtouch_two_hits_both_sublethal_without_keywords(self):
        self.assertEqual((self.oracle['Archetype of Finality']['power'],self.oracle['Archetype of Finality']['toughness']),('2','3'));self.assertEqual((self.oracle['Giant Scorpion']['power'],self.oracle['Giant Scorpion']['toughness']),('1','3'));s=self.cases[m.FINALITY]['steps'];i=next(i for i,x in enumerate(s)if x['op']=='combat_damage');self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='damage'and x['value']==1 for x in s[i:]))
    def test_flying_rejects_opposing_natural_flyer(self):
        self.assertEqual(next(x['name']for x in self.cases[m.IMAGINATION]['setup']if x['ref']=='enemy'),'Scryb Sprites');self.assertEqual([x['value']for x in self.cases[m.IMAGINATION]['steps']if x['op']=='block'],[0])
    def test_hexproof_exact_plain_target_contract_and_actual_spell(self):
        s=self.cases[m.ENDURANCE]['steps'];self.assertEqual(self.oracle['Giant Growth']['oracle_text'],'Target creature gets +3/+3 until end of turn.');probes=[(x['ref'],x['other'],x['value'])for x in s if x['op']=='can_target_creature'];self.assertIn(('probe_other','ally',0),probes);self.assertIn(('probe_own','ally',1),probes);self.assertIn(('probe_own','enemy',1),probes);self.assertTrue(any(x['op']=='cast'and x['ref']=='probe_own'for x in s));self.assertFalse(any(x['op']=='cast'and x['ref']=='probe_other'for x in s))
    def test_growth_independent_modifier_and_cleanup(self):
        s=self.cases[m.ENDURANCE]['steps'];self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='enemy'and x.get('property')=='power'and x['value']==6 for x in s));i=next(i for i,x in enumerate(s)if x['op']=='cleanup');self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='enemy'and x.get('property')=='power'and x['value']==3 for x in s[i:]))
    def test_all_future_probe_cards_predeclared_with_correct_seats(self):
        setup={x['ref']:x for x in self.cases[m.ENDURANCE]['setup']};self.assertEqual([setup[x]['player']for x in('probe_own','probe_other','probe_spare')],[0,1,0]);self.assertTrue(all(setup[x]['zone']=='hand'for x in('probe_own','probe_other','probe_spare')))
    def test_original_holds_no_prospective_known_from_comment(self):
        self.assertTrue(m.PROFILE.is_relative_to(HERE));self.assertTrue(all(any('No prospective Known'in g for g in m.GAPS[c])for c in m.IDS));self.assertTrue(all(any('No arbitrary AI'in g for g in m.GAPS[c])for c in m.IDS));self.assertEqual({p for c,v,p in m.CONTROL},{0,1})
    def test_all_step_schemas_and_final_no_unused(self):
        from generate_cases import OPS,PROPERTIES
        for case in self.cases.values():
            self.assertEqual(case['steps'][-1],dict(op='assert_unused_choices',value=0))
            for s in case['steps']:
                self.assertIn(s['op'],OPS)
                if s['op']=='assert_card':self.assertIn(s['property'],PROPERTIES)

class MatrixGuards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        profile=m.profiles();cls.rows={n:x['registry']for g in('sources','witnesses')for n,x in profile[g].items()};cls.oracle={n:x['oracle']for g in('sources','witnesses')for n,x in profile[g].items()};cls.cases=[]
        for c in m.IDS:
            n=next(n for n,r in cls.rows.items()if r['csvid']==c);s=m.classify(cls.oracle[n],c);vs=m.variants(s);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=cls.oracle[n]['oracle_text'],variants=vs);cls.cases+=m.expand(n,c,d,s,vs,cls.rows,cls.oracle)
    def test_bounded_matrix_and_distinct_labels(self):
        self.assertEqual(len(self.cases),168);self.assertEqual(len({x['name']for x in self.cases}),168)
    def test_all_new_keyword_grants_are_real_paid_spells(self):
        for c in self.cases:
            if not any(x in c['name']for x in('_later_gain_','_friendly_gain_','_grant_before_source_','_replay_')):continue
            grant=next(x for x in c['setup']if x['ref']=='grant');self.assertIn(grant['name'],set(m.GRANT.values()));self.assertTrue(any(x['op']=='cast'and x['ref']=='grant'and x['value']==1 for x in c['steps']))
    def test_later_grants_follow_actual_entry(self):
        for c in self.cases:
            if'_later_gain_'not in c['name']:continue
            s=c['steps'];self.assertLess(next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='source'),next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='grant'))
    def test_control_changes_target_only_legal_nonhexproof_sources(self):
        scenes=[c for c in self.cases if'_source_control_'in c['name']];self.assertEqual(len(scenes),8)
        for c in scenes:
            self.assertNotEqual(c['card'],'Archetype of Endurance');self.assertTrue(any(x['op']=='bind_permanent_copy'and x['ref']=='source'for x in c['steps']));self.assertTrue(any(x['op']=='cast'and x['ref']=='control'for x in c['steps']))
    def test_owner_returns_physically_rebound_before_reentry(self):
        for c in self.cases:
            if not any(x in c['name']for x in('_source_reentry_','_recipient_reentry_')):continue
            r='ally'if'_recipient_reentry_'in c['name']else'source';s=c['steps'];bind=next(i for i,x in enumerate(s)if x['op']=='bind_hand'and x['ref']==r);self.assertTrue(any(x['op']=='cast'and x['ref']==r for x in s[bind+1:]))
    def test_Armored_Cancrix_printed_two_five(self):
        r=self.oracle['Armored Cancrix'];self.assertEqual((r['power'],r['toughness']),('2','5'))
        for c in self.cases:
            if'Touch of Moonglove'not in [x['name']for x in c['setup']]or'_friendly_gain_'in c['name']:continue
            self.assertEqual(next(x['name']for x in c['setup']if x['ref']=='ally'),'Armored Cancrix')
    def test_source_blank_retains_actual_zero_one_and_cleanup_restoration(self):
        for c in self.cases:
            if'_blank_expiry_'not in c['name']:continue
            s=c['steps'];self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='power'and x['value']==0 for x in s));self.assertTrue(any(x['op']=='cleanup'for x in s))
    def test_short_fee_is_real_colored_shortage_and_no_tail(self):
        for c in self.cases:
            if'_short_fee_'not in c['name']:continue
            casts=[x for x in c['steps']if x['op']=='cast'];self.assertEqual(casts,[dict(op='cast',ref='source',value=0)]);self.assertFalse(any(x['op']=='combat_damage'for x in c['steps']))
    def test_replay_has_real_restore_and_same_recorded_result(self):
        for c in self.cases:
            if'_replay_'not in c['name']:continue
            ops=[x['op']for x in c['steps']];self.assertEqual(ops.count('restore'),1);self.assertEqual(ops.count('capture'),1);self.assertEqual(ops.count('assert_recorded_state'),1)
    def test_matrix_all_noninstant_casts_use_actual_controller_main(self):
        for c in self.cases:
            refs={x['ref']:x for x in c['setup']};active=None
            for x in c['steps']:
                if x['op']=='turn':active=x['player']
                if x['op']=='cast'and x['value']==1 and'Instant'not in self.oracle[refs[x['ref']]['name']]['type_line']:self.assertEqual(refs[x['ref']]['player'],active)
    def test_matrix_no_setters_hidden_getters_or_unoffered_intent(self):
        from generate_cases import OPS
        for c in self.cases:
            self.assertTrue(all(not x.get('state')for x in c['setup']));self.assertFalse({x['op']for x in c['steps']}&{'destroy','set_keyword','set_player_bits','set_counter','set_tapped','set_damage','can_cast'});self.assertTrue(all(x['op']in OPS for x in c['steps']));self.assertEqual(c['steps'][-1],dict(op='assert_unused_choices',value=0))
    def test_original_unsupported_intents_remain_explicit(self):
        text=' '.join(m.MATRIX_GAPS);self.assertIn('same-turn post-prevented-grant',text);self.assertIn('voluntary transfer',text);self.assertIn('multiplayer',text);self.assertIn('No arbitrary AI',text)

    def test_postcleanup_combat_requires_real_next_scheduled_own_main(self):
        scenes=[c for c in self.cases if '_blank_expiry_'in c['name']and c['card']!='Archetype of Endurance'];self.assertEqual(len(scenes),8)
        for c in scenes:
            s=c['steps'];cleanup=next(i for i,x in enumerate(s)if x['op']=='cleanup');combat=next(i for i,x in enumerate(s)if x['op']=='begin_attackers');path=s[cleanup:combat]
            self.assertEqual(sum(x['op']=='advance_scheduled_turn'for x in path),2);self.assertEqual(sum(x['op']=='untap_step'for x in path),2);self.assertEqual([x for x in path if x['op']=='turn'][-1]['player'],next(x['player']for x in c['setup']if x['ref']=='ally'))

if __name__=='__main__':unittest.main()
