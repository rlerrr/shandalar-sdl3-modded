"""Standalone discovery guards of draft contracts; never build an archive."""
from pathlib import Path
import copy,json,sys,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if(p/'src/magic/tests/duel/recipes.py').is_file())
sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import unleash_combat_rider_composition_recipes as m

class DraftGuards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=m.profiles();cls.rows={n:x['registry']for g in('sources','witnesses')for n,x in p[g].items()};cls.oracle={n:x['oracle']for g in('sources','witnesses')for n,x in p[g].items()};cls.cases={}
        for n,pin in p['sources'].items():
            c=pin['registry']['csvid'];s=m.classify(cls.oracle[n],c);v=m.variants(s);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=cls.oracle[n]['oracle_text'],variants=v)
            for case in m.expand(n,c,d,s,v,cls.rows,cls.oracle):cls.cases[case['name']]=case
    def case(self,c,mode,p=0):return self.cases[m.label(c,mode,p)]
    def test_exact_seven_source_scope_both_seats(self):
        m.validate_witnesses(self.oracle,self.rows);self.assertEqual(set(m.IDS),{p['registry']['csvid']for p in m.profiles()['sources'].values()});self.assertEqual(len(self.cases),sum(len(v)*2 for v in m.MODES.values()));self.assertEqual(len(m.CONTROL),7)
    def test_current_whole_source_witnesses(self):
        from generate_cases import registry
        rows={r['name']:r for r in registry()if r['kind']=='card'};oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];m.validate_witnesses(oracle,rows)
    def test_substantive_primary_and_intrinsic_rows_still_pinned(self):
        from hashlib import sha256
        proposal=dict(records=[x['source_audit']for x in m.profiles()['sources'].values()]);lines=(ROOT/'src/magic/src/carddata.c').read_text(encoding='utf8').splitlines()
        for row in proposal['records']:
            a=row['primary'];self.assertFalse(a['actual_primary_stub']);self.assertEqual(sha256((ROOT/a['path']).read_bytes()).hexdigest(),a['source_sha256']);self.assertIn('unleash(',a['body']);native=row['native_characteristic_evidence'];self.assertEqual(lines[native['line']-1],native['row'])
    def test_steps_only_current_schema_operations(self):
        from generate_cases import OPS,PROPERTIES,validate_untap_step,validate_counter_observation
        for c in self.cases.values():
            for x in c['steps']:
                self.assertIn(x['op'],OPS)
                if x['op']=='assert_card':self.assertIn(x['property'],PROPERTIES)
                if x['op']=='untap_step':validate_untap_step(x)
                if x['op']=='assert_counter':validate_counter_observation(x)
    def test_whole_record_guard_rejects_extra_clause_or_scalar_change(self):
        for n,p in m.profiles()['sources'].items():
            for field in('oracle_text','mana_cost','power','toughness','type_line','oracle_id'):
                r=copy.deepcopy(p['oracle']);r[field]+=' changed'
                with self.assertRaises(ValueError):m.classify(r,p['registry']['csvid'])
    def test_exact_complete_keywords_and_intrinsic_scalars(self):
        self.assertEqual(self.oracle['Bloodfray Giant']['power'],'4');self.assertEqual(self.oracle['Armored Cancrix']['toughness'],'5')
        self.assertIn('First strike',self.oracle['Carnival Hellsteed']['keywords']);self.assertIn('has trample as long as',self.oracle['Chaos Imps']['oracle_text']);self.assertIn('Each other creature you control',self.oracle['Exava, Rakdos Blood Witch']['oracle_text'])
    def test_every_setup_unmodified_no_fake_mechanic(self):
        for c in self.cases.values():
            self.assertFalse(any(x.get('state')for x in c['setup']));self.assertFalse({x['op']for x in c['steps']}&{'set_counter','set_keyword','set_damage','set_tapped','reset_death_history'});self.assertEqual(c['steps'][-1],dict(op='assert_unused_choices',value=0))
    def test_only_actual_source_cast_entry_dialog(self):
        for cid in m.IDS:
            for mode,choice in(('accept',0),('decline',1)):
                s=self.case(cid,mode)['steps'];dialogs=[x for x in s if x['op']=='choose_dialog'];self.assertEqual(dialogs,[dict(op='choose_dialog',player=0,value=choice)]);self.assertTrue(any(x['op']=='cast'and x['ref']=='source'for x in s))
    def test_live_counter_receipts_not_fixture_counters(self):
        for cid in m.IDS:
            for mode,count in(('accept',1),('decline',0)):
                self.assertTrue(any(x['op']=='assert_counter'and x.get('ref')=='source'and x['counter_kind']=='plus1'and x['value']==count for x in self.case(cid,mode)['steps']))
    def test_real_external_counter_spells_and_sacrifices(self):
        for cid in m.IDS:
            self.assertTrue(any(x['op']=='cast'and x['ref']=='growth'for x in self.case(cid,'external_counter')['steps']));self.assertTrue(any(x['op']=='activate'and x['ref']=='remover'for x in self.case(cid,'clear_block')['steps']));self.assertTrue(any(x['op']=='activate'and x['ref']=='minus_source'for x in self.case(cid,'minus_only_block')['steps']))
    def test_declined_plus_counter_not_minus_counter_or_temporary_power_blocks(self):
        for cid in m.IDS:
            for mode,allowed in(('block_accept',0),('block_decline',1),('clear_block',1),('external_counter',0),('minus_only_block',1),('temporary_power_block',1)):
                self.assertEqual([x['value']for x in self.case(cid,mode)['steps']if x['op']=='block'],[allowed])
    def test_temporary_power_is_paid_after_real_opposing_turn(self):
        for cid in m.IDS:
            s=self.case(cid,'temporary_power_block')['steps'];i=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='temporary');self.assertTrue(any(x['op']=='advance_scheduled_turn'for x in s[:i]));self.assertTrue(any(x['op']=='cleanup'for x in s[i:]))
    def test_piper_paid_actual_activation_entry_choice_and_bind(self):
        for cid in m.IDS:
            for mode,choice in(('piper_accept',0),('piper_decline',1)):
                s=self.case(cid,mode)['steps'];self.assertFalse(any(x['op']=='cast'and x['ref']=='source'for x in s));i=next(i for i,x in enumerate(s)if x['op']=='activate'and x['ref']=='piper');self.assertEqual(sum(x['op']=='advance_scheduled_turn'for x in s[:i]),2);self.assertTrue(any(x['op']=='choose_zone_card'and x['value']==cid for x in s[i:]));self.assertTrue(any(x['op']=='choose_dialog'and x['value']==choice for x in s[i:]));self.assertTrue(any(x['op']=='bind_permanent_copy'and x['ref']=='source'for x in s[i:]))
    def test_raw_sick_is_never_a_haste_bit_expectation(self):
        for c in self.cases.values():self.assertFalse(any(x['op']=='assert_card'and x.get('property')=='sick'for x in c['steps']))
        for cid in(m.HELLSTEED,m.EXAVA):
            s=self.case(cid,'rider_control')['steps'];i=next(i for i,x in enumerate(s)if x['op']=='attack'and x['ref']=='source');self.assertFalse(any(x['op']=='advance_scheduled_turn'for x in s[:i]))
    def test_flying_real_ground_denial_and_reach_positive(self):
        for cid in(m.IMPS,m.DRAKE):self.assertTrue(any(x['op']=='block'and x['ref']=='ground'and x['value']==0 for x in self.case(cid,'rider_control')['steps']))
        self.assertTrue(any(x['op']=='block'and x['ref']=='blocker'and x['value']==1 for x in self.case(m.IMPS,'rider_control')['steps']))
    def test_first_strike_lethal_normal_return_witness(self):
        for cid in(m.HELLSTEED,m.THUG,m.EXAVA):
            s=self.case(cid,'rider_control')['steps'];i=next(i for i,x in enumerate(s)if x['op']=='combat_damage');self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='damage'and x['value']==0 for x in s[i:]));self.assertTrue(any(x['op']=='assert_zone_multiplicity'and x['zone']=='graveyard'and x['value']==1 for x in s[i:]))
    def test_deathtouch_uses_actual_positive_damage_below_toughness(self):
        c=self.case(m.ASSASSIN,'rider_control');self.assertEqual(next(x['name']for x in c['setup']if x['ref']=='blocker'),'Armored Cancrix');s=c['steps'];i=next(i for i,x in enumerate(s)if x['op']=='combat_damage');self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='damage'and x['value']==2 for x in s[i:]));self.assertTrue(any(x['op']=='assert_zone_multiplicity'and x['index']==self.rows['Armored Cancrix']['csvid']and x['zone']=='graveyard'and x['value']==1 for x in s[i:]))
    def test_exava_fresh_other_own_counter_and_zero_contrasts(self):
        for mode,allowed in(('rider_control',1),('team_zero_counter',0),('team_counter_removed',0),('team_source_removed',0),('opposing_counter',0)):
            self.assertEqual([x['value']for x in self.case(m.EXAVA,mode)['steps']if x['op']=='attack'and x['ref']=='ally'],[allowed])
    def test_reentry_real_return_hand_bind_and_new_choice(self):
        for cid in m.IDS:
            s=self.case(cid,'reentry')['steps'];self.assertEqual([x['value']for x in s if x['op']=='choose_dialog'],[0,1]);self.assertTrue(any(x['op']=='cast'and x['ref']=='bounce'for x in s));self.assertTrue(any(x['op']=='bind_hand_copy'and x['ref']=='source'for x in s))
    def test_countered_normal_spell_parent_only(self):
        for cid in m.IDS:
            s=self.case(cid,'countered')['steps'];self.assertTrue(any(x['op']=='announce_spell'and x['ref']=='source'for x in s));self.assertTrue(any(x['op']=='cast_response'and x['ref']=='counter'for x in s));self.assertFalse(any(x['op']=='activate_response'for x in s))
    def test_short_fee_no_unoffered_dialog(self):
        for cid in m.IDS:
            for mode in('short_fee','wrong_color'):
                s=self.case(cid,mode)['steps'];self.assertFalse(any(x['op']=='choose_dialog'for x in s));self.assertTrue(any(x['op']=='cast'and x['ref']=='source'and x['value']==0 for x in s))
    def test_all_successful_creature_casts_on_legal_owned_main(self):
        for c in self.cases.values():
            setup={x['ref']:x for x in c['setup']};active=None
            for x in c['steps']:
                if x['op']=='turn':active=x['player']
                if x['op']=='advance_scheduled_turn':active=x['value']
                if x['op']=='cast'and x['value']==1 and 'Creature'in self.oracle[setup[x['ref']]['name']]['type_line']:self.assertEqual(setup[x['ref']]['player'],active)
    def test_explicit_capability_holds_self_contained(self):
        self.assertTrue(any('Trample'in x for x in m.GAPS));self.assertTrue(any('self-exclusion'in x for x in m.GAPS));self.assertTrue(any('multiplayer'in x for x in m.GAPS));self.assertTrue(m.PROFILE.is_relative_to(HERE))


if __name__=='__main__':unittest.main()
