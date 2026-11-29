"""Contract guards for whole Oracle and causal spellcast fixture boundaries."""
import copy
import json
import unittest

import spellcast_value_riders_recipes as model


class SpellcastContracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from generate_cases import registry
        cls.rows = {r['name']: r for r in registry() if r['kind'] != 'internal'}
        cls.oracle = json.loads((model.PROFILE.parent/'oracle.json').read_text(encoding='utf8'))['cards']

    def case(self, csvid, variant):
        name = next(n for n, pin in model.profiles()['sources'].items() if pin['registry']['csvid'] == csvid)
        params = model.classify(self.oracle[name], csvid)
        decl = dict(family=model.FAMILY, version=2, params=params, oracle_text=self.oracle[name]['oracle_text'], variants=[variant])
        model.spec(decl, self.oracle[name])
        return model.expand(name, csvid, decl, params, [variant], self.rows, self.oracle)[0]

    def test_whole_oracle_and_registry_fail_closed(self):
        model.validate_witnesses(self.oracle, self.rows)
        name = 'Paradise Plume'
        changed = copy.deepcopy(self.oracle[name]); changed['oracle_text'] = changed['oracle_text'].split('\n')[0]
        with self.assertRaises(ValueError): model.classify(changed)
        changed = copy.deepcopy(self.oracle[name]); changed['mana_cost'] = '{0}'
        with self.assertRaises(ValueError): model.classify(changed)
        changed_rows = copy.deepcopy(self.rows); changed_rows[name]['handler'] = 'card_dummy'
        with self.assertRaises(ValueError): model.validate_witnesses(self.oracle, changed_rows)

    def test_pending_parent_counter_uses_real_announcement(self):
        for csvid in model.ROLES:
            for seat in (0, 1):
                steps = self.case(csvid, f'countered_{seat}')['steps']
                announce = next(i for i,s in enumerate(steps) if s['op']=='announce_spell')
                counter = next(i for i,s in enumerate(steps) if s['op']=='cast_response')
                self.assertLess(announce, counter)
                self.assertIn(dict(op='resolve_response'), steps[counter:])
                self.assertTrue(any(s['op']=='assert_stack' and s['value']==2 for s in steps[counter:]))

    def test_shroud_and_changeling_are_real_characteristics(self):
        for seat in (0, 1):
            shroud = self.case(1227, f'shroud_{seat}')['steps']
            self.assertIn(dict(op='can_target_creature',ref='probe',other='source',value=0), shroud)
            self.assertIn(dict(op='can_target_creature',ref='probe',other='ally',value=1), shroud)
            changeling = self.case(9447, f'changeling_{seat}')
            self.assertEqual({'Goblin King','Lord of Atlantis'}, {c['name'] for c in changeling['setup'] if c['ref'].endswith('_lord')})
            self.assertIn(dict(op='assert_card',ref='source',property='power',value=4), changeling['steps'])
            for subtype in ('Goblin','Merfolk','Elf'):
                self.assertTrue(any(s['op']=='assert_matching_permanents' and s['property']=='subtype_'+subtype and s['value']==1 for s in changeling['steps']))

    def test_trigger_recipient_and_artifact_negative_are_independent(self):
        for seat in (0, 1):
            case = self.case(2583, f'own_noncreature_{seat}')
            self.assertIn(dict(op='choose_target',player=1-seat,ref='own_artifact'), case['steps'])
            self.assertIn(dict(op='assert_zone',player=seat,zone='library',value=6), case['steps'][-100:])
            self.assertIn(dict(op='assert_zone_multiplicity',player=seat,zone='hand',index=self.rows['Darksteel Relic']['csvid'],value=1),case['steps'])

    def test_exact_payment_and_cancel_retains_cost_pool(self):
        paid = self.case(11245,'own_0')['steps']
        cancel = self.case(11245,'payment_cancel_0')['steps']
        empty = self.case(11245,'unfunded_0')['steps']
        self.assertIn(dict(op='choose_cancel_mana',player=0), cancel)
        self.assertNotIn(dict(op='choose_cancel_mana',player=0), paid)
        self.assertIn(dict(op='assert_life',player=1,value=19), paid)
        self.assertNotIn(dict(op='assert_life',player=1,value=19), cancel)
        self.assertNotIn(dict(op='assert_life',player=1,value=19), empty)
        self.assertIn(dict(op='assert_mana',player=0,color=3,value=1), cancel[-100:])
        self.assertNotIn(dict(op='assert_mana',player=0,color=0,value=1), cancel[-100:])

    def test_real_aging_and_combat_for_second_spell(self):
        for seat in (0,1):
            steps = self.case(12984,f'unblockable_{seat}')['steps']
            self.assertEqual(2,sum(s['op']=='advance_turn' for s in steps))
            self.assertEqual(2,sum(s['op']=='announce_spell' for s in steps))
            self.assertIn(dict(op='block',ref='foe_creature',other='source',value=0),steps)
            self.assertIn(dict(op='combat_damage'),steps)
            self.assertIn(dict(op='assert_life',player=1-seat,value=17),steps)

    def test_printed_color_mana_and_both_twiddle_choices(self):
        for seat in (0,1):
            steps = self.case(8624,f'mana_{seat}')['steps']
            self.assertIn(dict(op='choose_color',player=seat,value=3),steps)
            self.assertIn(dict(op='activate',ref='source',value=1),steps)
            self.assertIn(dict(op='assert_mana',player=seat,color=3,value=1),steps)
            for variant,value in (('own',0),('untap',1)):
                seq = self.case(1458,f'{variant}_{seat}')['steps']
                self.assertIn(dict(op='choose_dialog',player=seat,value=value),seq)

    def test_replay_and_variant_scope(self):
        for csvid in model.ROLES:
            case = self.case(csvid,'replay_1')
            ops = [s['op'] for s in case['steps']]
            self.assertEqual(1,ops.count('capture'))
            self.assertEqual(1,ops.count('restore'))
            self.assertEqual('assert_recorded_state',ops[-1])
            name = case['card']; params=model.classify(self.oracle[name],csvid)
            with self.assertRaises(ValueError): model.check_variants(params,['invented_0'])

    def test_actual_live_optional_source_then_inner_draw_dialog(self):
        self.assertNotIn(dict(op='choose_trigger_source',ref='source',player=0),self.case(1227,'own_0')['steps'])
        for csvid,variant in ((8624,'mana_0'),(2583,'player_0'),
                             (13264,'own_0'),(11245,'payment_cancel_0'),(9447,'opponent_0')):
            seq = self.case(csvid,variant)['steps']
            intent = seq.index(dict(op='choose_trigger_source',ref='source',player=0))
            announce = next(i for i,s in enumerate(seq) if s['op']=='announce_spell')
            self.assertLess(intent,announce)
        self.assertNotIn(dict(op='choose_trigger_source',ref='source',player=0),self.case(11245,'unfunded_0')['steps'])
        for seat in (0,1):
            seq = self.case(2583,f'player_{seat}')['steps']
            self.assertIn(dict(op='choose_dialog',player=seat,value=0),seq)
            seq = self.case(2583,f'own_noncreature_{seat}')['steps']
            announce = next(i for i,s in enumerate(seq) if s['op']=='announce_spell')
            self.assertEqual(seq[announce+1],dict(op='assert_unused_choices',value=1+int(seat==0)))

    def test_real_prevention_distinguishes_life_loss(self):
        case=self.case(16422,'loss_prevention_0');seq=case['steps']
        self.assertIn('Safe Passage',{c['name'] for c in case['setup']})
        self.assertIn(dict(op='cast',ref='damage_control',value=1),seq)
        self.assertIn(dict(op='choose_target',ref='foe_creature',player=0),seq)
        self.assertIn(dict(op='assert_life',player=1,value=16),seq)
        self.assertNotIn(dict(op='assert_card',ref='foe_creature',property='damage',value=2),seq)

    def test_kindred_and_real_forest_are_distinct_events(self):
        case=self.case(9071,'kindred_1')
        self.assertIn('Kindred',self.oracle['Rootgrapple']['type_line'])
        self.assertIn(dict(op='cast',ref='witness',value=1),case['steps'])
        self.assertIn(dict(op='choose_target',ref='own_artifact',player=1),case['steps'])
        self.assertIn(dict(op='play_land',ref='land',value=1),self.case(9071,'forest_1')['steps'])

    def test_purraj_attacking_and_defending_damage(self):
        attack=self.case(2570,'combat_0')['steps'];defend=self.case(2570,'defend_0')['steps']
        self.assertIn(dict(op='attack',ref='source',value=1),attack)
        self.assertIn(dict(op='block',ref='source',other='foe_creature',value=1),defend)
        self.assertIn(dict(op='assert_card',ref='source',property='damage',value=3),defend)
        self.assertNotIn(dict(op='assert_card',ref='source',property='damage',value=3),attack)

    def test_aura_stat_and_real_removal_and_produced_mana_spend(self):
        seq=self.case(10972,'remove_aura_1')['steps']
        self.assertIn(dict(op='choose_target',ref='witness',player=0),seq)
        self.assertIn(dict(op='cast',ref='removal',value=1),seq)
        self.assertIn(dict(op='assert_card',ref='source',property='power',value=3),seq)
        self.assertIn(dict(op='assert_card',ref='source',property='toughness',value=6),seq)
        seq=self.case(6805,'spend_0')['steps']
        spend=seq.index(dict(op='cast',ref='spend',value=1))
        announce=next(i for i,s in enumerate(seq) if s['op']=='announce_spell')
        self.assertFalse(any(s['op']=='set_mana' for s in seq[announce:spend]))

    def test_loot_is_independent_of_ai_card_preference(self):
        case=self.case(11348,'repeated_1')
        self.assertEqual({"Traveler's Amulet"},{c['name'] for c in case['setup'] if c['zone']=='library'})
        seq=case['steps'];second=seq.index(dict(op='cast',ref='second',value=1))
        bind=dict(op='bind_hand_copy',ref='second',player=1,index=0,value=self.rows["Traveler's Amulet"]['csvid'])
        self.assertIn(bind,seq[:second])


if __name__ == '__main__':
    unittest.main()
