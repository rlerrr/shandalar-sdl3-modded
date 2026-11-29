"""Focused whole-card and real-action contracts for the transaction pilot."""
import copy,json,unittest
import spellcast_resource_transactions_recipes as model

class TransactionContracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from generate_cases import registry
        cls.rows={r['name']:r for r in registry() if r['kind']!='internal'}
        cls.oracle=json.loads((model.PROFILE.parent/'oracle.json').read_bytes())['cards']
    def case(self,cid,variant):
        name=next(n for n,p in model.profiles()['sources'].items() if p['registry']['csvid']==cid)
        shape=model.classify(self.oracle[name],cid)
        decl=dict(family=model.FAMILY,version=2,params=shape,oracle_text=self.oracle[name]['oracle_text'],variants=[variant])
        model.spec(decl,self.oracle[name])
        return model.expand(name,cid,decl,shape,[variant],self.rows,self.oracle)[0]
    def test_whole_oracle_and_production_identity(self):
        model.validate_witnesses(self.oracle,self.rows)
        for name,pin in model.profiles()['sources'].items():
            changed=copy.deepcopy(self.oracle[name]);changed['oracle_text']+=' Additional ability.'
            with self.assertRaises(ValueError):model.classify(changed)
        changed=copy.deepcopy(self.rows);changed['Dovescape']['handler']='card_dummy'
        with self.assertRaises(ValueError):model.validate_witnesses(self.oracle,changed)
    def test_chalice_has_real_x_payment_and_no_ai_preference_claim(self):
        seq=self.case(6630,'match_0')['steps']
        self.assertIn(dict(op='choose_x',player=0,value=2),seq)
        self.assertIn(dict(op='assert_counter',ref='source',counter_kind='charge',value=2),seq)
        seq=self.case(6630,'zero_1')['steps']
        self.assertFalse(any(s['op']=='choose_x' for s in seq))
        self.assertIn(dict(op='assert_counter',ref='source',counter_kind='charge',value=0),seq)
        shape=model.classify(self.oracle['Chalice of the Void'],6630)
        with self.assertRaises(ValueError):model.check_variants(shape,['match_1'])
    def test_actual_cycling_uses_existing_native_provider_and_response(self):
        case=self.case(6506,'cycle_counter_0');seq=case['steps']
        self.assertNotIn('Rules Engine',{c['name'] for c in case['setup']})
        bind=dict(op='bind_internal_effect',ref='hand_proxy',player=0,value=24922)
        self.assertIn(bind,seq)
        start=seq.index(bind)
        self.assertEqual(seq[start+1:start+4],[dict(op='choose_dialog',player=0,value=1),dict(op='choose_dialog',player=0,value=0),dict(op='activate_response',ref='hand_proxy',value=1)])
        self.assertIn(dict(op='resolve_response'),seq)
        self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='graveyard',index=6506,value=1),seq)
        shape=model.classify(self.oracle['Decree of Silence'],6506)
        with self.assertRaises(ValueError):model.check_variants(shape,['cycle_counter_1'])
    def test_aether_any_permanent_and_real_payer(self):
        case=self.case(4667,'sacrifice_artifact_1')
        eligible=[c for c in case['setup'] if c['player']==0 and c['zone']=='battlefield']
        self.assertEqual(["Traveler's Amulet"],[c['name'] for c in eligible])
        self.assertIn(dict(op='choose_target',ref='fodder',player=0),case['steps'])
        self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='graveyard',index=self.rows["Traveler's Amulet"]['csvid'],value=1),case['steps'])
    def test_dove_tokens_are_real_created_white_blue_birds(self):
        seq=self.case(8198,'flying_1')['steps']
        announce=next(i for i,s in enumerate(seq) if s['op']=='announce_spell')
        bound=next(i for i,s in enumerate(seq) if s['op']=='bind_permanent_copy')
        self.assertGreater(bound,announce)
        self.assertIn(dict(op='assert_matching_permanents',player=1,index=18696,property='color',value=36),seq)
        self.assertTrue(any(s['op']=='block' and s['value']==0 for s in seq))
        self.assertEqual(2,sum(s['op']=='advance_turn' for s in seq))
    def test_standstill_correct_beneficiary_and_one_shot(self):
        seq=self.case(5716,'no_repeat_0')['steps']
        self.assertEqual(2,sum(s['op']=='announce_spell' for s in seq))
        self.assertIn(dict(op='assert_zone',player=1,zone='library',value=5),seq)
        self.assertNotIn(dict(op='assert_zone',player=1,zone='library',value=2),seq)
        self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='graveyard',index=5716,value=1),seq)
    def test_lavinia_global_gate_is_actual_cast_and_zero_is_real(self):
        seq=self.case(19670,'forbidden_noncreature_0')['steps']
        self.assertIn(dict(op='cast',ref='witness',value=0),seq)
        self.assertFalse(any(s['op'] in ('can_cast','require_can_cast') for s in seq))
        seq=self.case(19670,'zero_creature_1')['steps']
        self.assertIn(dict(op='cast',ref='witness',value=1),seq)
        self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='graveyard',index=self.rows['Memnite']['csvid'],value=1),seq)
    def test_imprint_is_real_exile_and_quandary_choice_is_caster_owned(self):
        seq=self.case(6811,'color_0')['steps']
        self.assertIn(dict(op='choose_zone_card',player=0,value=self.rows['Giant Growth']['csvid']),seq)
        self.assertIn(dict(op='assert_zone_multiplicity',player=1,zone='exile',index=self.rows['Giant Growth']['csvid'],value=1),seq)
        seq=self.case(11329,'discard_1')['steps']
        self.assertIn(dict(op='choose_dialog',player=0,value=1),seq)
        self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='graveyard',index=self.rows['Forest']['csvid'],value=1),seq)
    def test_replay_and_all_variant_sets(self):
        for cid in model.ROLES:
            seq=self.case(cid,'replay_0')['steps']
            self.assertEqual(1,sum(s['op']=='capture' for s in seq))
            self.assertEqual('assert_recorded_state',seq[-1]['op'])
            name=next(n for n,p in model.profiles()['sources'].items() if p['registry']['csvid']==cid)
            values=model.variants(model.classify(self.oracle[name],cid))
            self.assertEqual(len(values),len(set(values)))

if __name__=='__main__':unittest.main()

class ExpansionContracts(unittest.TestCase):
    setUpClass=classmethod(TransactionContracts.setUpClass.__func__)
    case=TransactionContracts.case
    def test_all38_complete_primary_pins_and_variant_gates(self):
        self.assertEqual(38,len(model.ROLES));model.validate_witnesses(self.oracle,self.rows)
        for name,pin in model.profiles()['sources'].items():
            shape=model.classify(self.oracle[name],pin['registry']['csvid'])
            with self.assertRaises(ValueError):model.check_variants(shape,['invented_0'])
            altered=copy.deepcopy(self.oracle[name]);altered['mana_cost']='{0}'
            with self.assertRaises(ValueError):model.classify(altered)
    def test_shrine_count_is_all_graveyards_and_duplicates(self):
        case=self.case(5551,'opponent_two_0');grave=[c for c in case['setup'] if c['zone']=='graveyard']
        self.assertEqual([(0,'Grizzly Bears'),(1,'Grizzly Bears')],[(c['player'],c['name']) for c in grave])
        self.assertIn(dict(op='assert_life',player=1,value=16),case['steps'])
        case=self.case(5475,'own_one_1')
        self.assertIn(dict(op='assert_life',player=1,value=21),case['steps'])
    def test_damage_prevention_does_not_convert_loss_to_damage(self):
        damage=self.case(2111,'damage_guard_0')['steps'];loss=self.case(11622,'damage_guard_0')['steps']
        self.assertIn(dict(op='assert_life',player=1,value=19),damage)
        self.assertIn(dict(op='assert_life',player=1,value=18),loss)
    def test_optional_reveal_uses_real_live_offer_and_ack(self):
        seq=self.case(8352,'match_0')['steps'];i=seq.index(dict(op='choose_trigger_source',ref='source',player=0))
        self.assertEqual(seq[i+1],dict(op='choose_dialog',player=0,value=0))
        seq=self.case(8352,'decline_0')['steps']
        self.assertFalse(any(s['op']=='choose_trigger_source' for s in seq))
        self.assertIn(dict(op='assert_zone_multiplicity',player=1,zone='battlefield',index=self.rows['Grizzly Bears']['csvid'],value=1),seq)
    def test_real_graveyard_spell_uses_printed_flashback_and_exile(self):
        case=self.case(12654,'grave_opponent_1');seq=case['steps']
        self.assertIn(dict(op='prepare_graveyard_abilities'),seq)
        self.assertIn(dict(op='cast_graveyard',ref='witness',value=1),seq)
        self.assertIn(dict(op='assert_life',player=0,value=17),seq)
        self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='exile',index=self.rows['Think Twice']['csvid'],value=1),seq)
    def test_renown_requires_actual_combat_not_counter_seeding(self):
        seq=self.case(15210,'renowned_1')['steps'];d=next(i for i,s in enumerate(seq) if s['op']=='combat_damage')
        a=next(i for i,s in enumerate(seq) if s['op']=='cast' and s.get('ref')=='witness')
        self.assertLess(d,a)
        self.assertIn(dict(op='assert_counter',ref='source',counter_kind='plus1',value=1),seq)
        self.assertFalse(any('set_counter' in s['op'] for s in seq))
        self.assertIn(dict(op='assert_life',player=0,value=16),seq)
    def test_ruric_real_required_attack_vigilance_and_reach(self):
        seq=self.case(13213,'required_vigilance_0')['steps']
        self.assertIn(dict(op='begin_required_attackers'),seq)
        self.assertIn(dict(op='can_finish_attackers',value=0),seq)
        self.assertIn(dict(op='assert_card',ref='source',property='tapped',value=0),seq)
        seq=self.case(13213,'reach_1')['steps']
        self.assertIn(dict(op='block',ref='source',other='flyer',value=1),seq)
    def test_borrowed_land_real_control_and_owner_return(self):
        case=self.case(3509,'borrowed_land_0');seq=case['steps']
        self.assertIn(dict(op='cast',ref='donate',value=1),seq)
        self.assertIn(dict(op='choose_player',player=0,value=1),seq)
        self.assertIn(dict(op='choose_target',ref='land',player=1),seq)
        self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='hand',index=self.rows['Forest']['csvid'],value=1),seq)
    def test_squirrel_characteristics_from_actual_creator_and_combat(self):
        case=self.case(5633,'token_combat_0');seq=case['steps']
        self.assertNotIn('Squirrel',[c['name'] for c in case['setup']])
        self.assertIn(dict(op='assert_matching_permanents',player=1,index=self.rows['Squirrel']['csvid'],property='color',value=8),seq)
        self.assertIn(dict(op='attack',ref='squirrel_1_0',value=1),seq)
        self.assertIn(dict(op='assert_life',player=0,value=19),seq)


class StudyPaymentContract(unittest.TestCase):
    setUpClass=classmethod(TransactionContracts.setUpClass.__func__)
    case=TransactionContracts.case
    def test_actual_zero_pool_payment_cancel_before_announce(self):
        seq=self.case(4877,'opponent_1')['steps']
        cast=seq.index(dict(op='cast',ref='witness',value=1))
        cancel=seq.index(dict(op='choose_cancel_mana',player=0))
        announce=seq.index(dict(op='announce_spell',ref='witness'))
        self.assertLess(cast,cancel);self.assertLess(cancel,announce)
        self.assertIn(dict(op='assert_zone',player=1,zone='library',value=7),seq)
        self.assertFalse(any(s['op']=='choose_cancel_mana' for s in self.case(4877,'pay_1')['steps']))
        self.assertFalse(any(s['op']=='choose_cancel_mana' for s in self.case(4877,'own_spell_1')['steps']))


class FinalFixtureContracts(unittest.TestCase):
    setUpClass=classmethod(TransactionContracts.setUpClass.__func__)
    case=TransactionContracts.case
    def test_unfunded_human_fee_cancel_is_real_and_only_when_offered(self):
        for cid in (11622,2111):
            seq=self.case(cid,'opponent_1')['steps']
            self.assertIn(dict(op='choose_cancel_mana',player=0),seq)
            self.assertLess(seq.index(dict(op='choose_cancel_mana',player=0)),seq.index(dict(op='announce_spell',ref='witness')))
            self.assertFalse(any(s['op']=='choose_cancel_mana' for s in self.case(cid,'pay_1')['steps']))
    def test_invoke_zero_mana_value_can_pay_zero(self):
        seq=self.case(685,'colorless_0')['steps']
        self.assertIn(dict(op='assert_zone_multiplicity',player=1,zone='battlefield',index=self.rows['Memnite']['csvid'],value=1),seq)
        self.assertNotIn(dict(op='assert_zone_multiplicity',player=1,zone='graveyard',index=self.rows['Memnite']['csvid'],value=1),seq)
    def test_presence_held_boundary_expectations_remain_original(self):
        seq=self.case(746,'opponent_0')['steps']
        self.assertIn(dict(op='cast',ref='witness',value=1),seq)
        self.assertFalse(any(s['op']=='cast' and s.get('ref')=='witness' and s['value']==0 for s in seq))
