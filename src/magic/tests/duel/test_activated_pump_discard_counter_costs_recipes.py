from copy import deepcopy
import unittest
import activated_pump_discard_counter_costs_recipes as recipe


class ActivatedResourcePumpContracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        records=recipe.profiles()['sources']|recipe.profiles()['witnesses']
        cls.oracle={n:p['oracle'] for n,p in records.items()}
        cls.rows={n:p['registry'] for n,p in records.items()}

    def render(self,name,variant):
        row,record=self.rows[name],self.oracle[name]
        shape=recipe.classify(record,row['csvid'])
        declaration=dict(family=recipe.FAMILY,version=2,params=shape,oracle_text=record['oracle_text'],variants=[variant])
        checked=recipe.spec(declaration,record)
        return declaration,recipe.expand(name,row['csvid'],declaration,checked,[variant],self.rows,self.oracle)[0]

    def test_complete_oracle_pins_and_exact_parameter_types(self):
        name='Quillspike';declaration,_=self.render(name,'green_0')
        for bad in (dict(declaration,version=2.0),dict(declaration,params=dict(declaration['params'],csvid=9850.0)),
                    dict(declaration,variants=['green_0','green_0'])):
            with self.assertRaises(ValueError): recipe.spec(bad,self.oracle[name])
        changed=deepcopy(self.oracle);changed[name]['mana_cost']='{2}{B}'
        with self.assertRaises(ValueError): recipe.validate_witnesses(changed,self.rows)
        changed=deepcopy(self.oracle);changed['Void Maw']['oracle_text']+='!'
        with self.assertRaises(ValueError): recipe.validate_witnesses(changed,self.rows)

    def test_all_supported_records_have_real_inputs_and_no_injected_counters(self):
        self.assertEqual(len(recipe.profiles()['sources']),11)
        self.assertNotIn(9002,recipe.MODES)
        for name,p in recipe.profiles()['sources'].items():
            self.assertNotIn(p['registry']['handler'],('card_dummy','NULL',None))
            for variant in recipe.variants(recipe.classify(p['oracle'],p['registry']['csvid'])):
                _,case=self.render(name,variant)
                self.assertTrue(all(not c.get('state') for c in case['setup']))
                self.assertFalse(any(a['op'] in ('set_counter','set_life') for a in case['steps']))
                self.assertTrue(any(a.get('ref')=='source' and a['op'] in ('cast','can_activate_hand','require_can_activate_hand') for a in case['steps']))

    def test_generic_ai_discard_is_not_forced_to_a_physical_identity(self):
        for name,variant in (('Cackling Witch','x_three_1'),('Stromkirk Condemned','offturn_reset_1')):
            _,case=self.render(name,variant)
            self.assertFalse(any(a['op']=='choose_zone_card' for a in case['steps']))
        _,human=self.render('Cackling Witch','x_three_0')
        self.assertTrue(any(a['op']=='choose_zone_card' for a in human['steps']))
        self.assertTrue(any(a['op']=='choose_x' and a['value']==3 for a in human['steps']))

    def test_random_discard_has_one_eligible_card_and_no_inferred_rng(self):
        for seat in (0,1):
            _,case=self.render('Coral Helm','foreign_target_'+str(seat))
            hand=[c['name'] for c in case['setup'] if c['player']==seat and c['zone']=='hand' and c['ref']!='source']
            self.assertEqual(hand,['Forest'])
            self.assertFalse(any(a['op']=='choose_zone_card' for a in case['steps']))
            self.assertTrue(any(a['op']=='choose_target' and a['ref']=='away' for a in case['steps']))

    def test_bloodrush_and_grave_return_use_distinct_actual_payment_inputs(self):
        for seat in (0,1):
            _,case=self.render('Pyrewild Shaman','paid_return_'+str(seat))
            self.assertTrue(any(a['op']=='activate_hand' and a['ref']=='source' for a in case['steps']))
            dialogs=[a['value'] for a in case['steps'] if a['op']=='choose_dialog']
            self.assertEqual(dialogs,[1,0] if seat==0 else [1])
            self.assertEqual(sum(a['op']=='attack' for a in case['steps']),2)
            variants=recipe.variants(recipe.classify(self.oracle['Pyrewild Shaman'],13198))
            self.assertNotIn('decline_return_1',variants)

    def test_end_step_history_and_once_each_turn_have_real_turn_visits(self):
        for seat in (0,1):
            _,vultures=self.render('Osai Vultures','one_turn_'+str(seat))
            self.assertEqual(sum(a['op']=='advance_turn' for a in vultures['steps']),1)
            self.assertFalse(any(a['op']=='cleanup' for a in vultures['steps']))
            self.assertTrue(any(a['op']=='cast' and a['ref']=='burn_first' for a in vultures['steps']))
            _,vampire=self.render('Stromkirk Condemned','offturn_reset_'+str(seat))
            self.assertEqual(sum(a['op']=='activate' and a['ref']=='source' for a in vampire['steps']),2)
            self.assertEqual(sum(a['op']=='advance_turn' for a in vampire['steps']),1)

    def test_void_maw_recalls_actual_linked_card_to_its_owner(self):
        for seat in (0,1):
            _,case=self.render('Void Maw','foreign_card_'+str(seat))
            self.assertEqual(next(c['player'] for c in case['setup'] if c['ref']=='away'),1-seat)
            steps=case['steps'];activation=next(i for i,a in enumerate(steps) if a['op']=='activate')
            before_resolve=next(i for i,a in enumerate(steps[activation:],activation) if a['op']=='resolve')
            self.assertTrue(any(a['op']=='assert_zone_multiplicity' and a['player']==1-seat and a['zone']=='graveyard'
                and a['index']==self.rows['Giant Spider']['csvid'] for a in steps[activation:before_resolve]))
            self.assertEqual(sum(a['op']=='choose_zone_card' for a in steps),int(seat==0))


if __name__=='__main__': unittest.main()


class ExplicitZeroXContract(unittest.TestCase):
    setUpClass=classmethod(ActivatedResourcePumpContracts.setUpClass.__func__)
    render=ActivatedResourcePumpContracts.render

    def test_zero_x_is_actual_human_input_before_payment(self):
        _,human=self.render('Cackling Witch','x_zero_0')
        steps=human['steps']
        x=next(i for i,s in enumerate(steps) if s['op']=='choose_x')
        activation=next(i for i,s in enumerate(steps) if s['op']=='activate')
        self.assertEqual(steps[x]['value'],0)
        self.assertLess(x,activation)
        _,ai=self.render('Cackling Witch','x_zero_1')
        self.assertFalse(any(s['op']=='choose_x' for s in ai['steps']))
