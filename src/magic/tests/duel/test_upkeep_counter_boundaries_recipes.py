from copy import deepcopy
import unittest
import upkeep_counter_boundaries_recipes as recipe


class UpkeepCounterBoundariesContracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        entries=recipe.profiles()['sources']|recipe.profiles()['witnesses']
        cls.oracle={name:p['oracle'] for name,p in entries.items()}
        cls.rows={name:p['registry'] for name,p in entries.items()}

    def render(self,name,variant):
        row,record=self.rows[name],self.oracle[name]
        shape=recipe.classify(record,row['csvid'])
        declaration=dict(family=recipe.FAMILY,version=2,params=shape,oracle_text=record['oracle_text'],variants=[variant])
        checked=recipe.spec(declaration,record)
        return declaration,recipe.expand(name,row['csvid'],declaration,checked,[variant],self.rows,self.oracle)[0]

    def test_exact_whole_record_and_parameter_types(self):
        declaration,_=self.render('Primal Cocoon','own_upkeeps_0')
        record=self.oracle['Primal Cocoon']
        for bad in (dict(declaration,version=2.0),dict(declaration,params=dict(declaration['params'],csvid=11161.0)),
                    dict(declaration,variants=['own_upkeeps_0','own_upkeeps_0'])):
            with self.assertRaises(ValueError): recipe.spec(bad,record)
        for field in ('oracle_text','mana_cost','type_line'):
            with self.assertRaises(ValueError): recipe.spec(declaration,dict(record,**{field:record[field]+'!'}))

    def test_complete_witness_record_pins(self):
        recipe.validate_witnesses(self.oracle,self.rows)
        changed=deepcopy(self.oracle)
        changed['Uthden Troll']['oracle_text']+='!'
        with self.assertRaises(ValueError): recipe.validate_witnesses(changed,self.rows)

    def test_mana_allocator_has_exact_typed_shape(self):
        _,data=self.render('Rogue Skycaptain','paid_0')
        intents=[a for a in data['steps'] if a['op']=='choose_mana_source']
        self.assertEqual(intents,[dict(op='choose_mana_source',ref='pay_0'),dict(op='choose_mana_source',ref='pay_1')])
        for intent in intents: self.assertEqual(set(intent),{'op','ref'})
        for a in data['steps']:
            if a['op']=='set_mana': self.assertLessEqual(a['value'],3)

    def test_unsupported_ai_dice_are_not_fabricated(self):
        for name in ('Inhumaniac','Temp of the Damned'):
            shape=recipe.classify(self.oracle[name],self.rows[name]['csvid'])
            seat1=[v for v in recipe.variants(shape) if v.endswith('_1')]
            self.assertEqual(seat1,['opposing_upkeep_1','countered_1'])
            self.assertIn('Seat1',recipe.GAPS[shape['csvid']][0])

    def test_independent_rng_arithmetic_and_permanent_counter_reset(self):
        def die(seed):
            x=seed
            x=(x^(x<<13))&0xffffffff
            x=(x^(x>>17))&0xffffffff
            x=(x^(x<<5))&0xffffffff
            return (x&0x7fffffff)%6+1
        self.assertEqual([die(s) for s in (2,9002,48,97)],[1,3,6,2])
        _,reset=self.render('Inhumaniac','roll_reset_0')
        self.assertEqual(reset['seed'],2)
        self.assertTrue(any(a['op']=='cast' and a.get('ref')=='counter_seed' for a in reset['steps']))
        self.assertEqual([a['value'] for a in reset['steps'] if a['op']=='assert_counter' and a.get('ref')=='source'],[1,0])

    def test_all_primaries_use_real_cast_and_upkeep(self):
        for name,pin in recipe.profiles()['sources'].items():
            shape=recipe.classify(pin['oracle'],pin['registry']['csvid'])
            for variant in recipe.variants(shape):
                _,data=self.render(name,variant)
                self.assertEqual(sum(a['op']=='cast' and a.get('ref')=='source' for a in data['steps']),0 if variant.startswith('other_controller') else 1)
                self.assertTrue(all('state' not in c or not c['state'] for c in data['setup']))
                if not variant.startswith(('countered','other_controller','zero','no_mana','prevention')):
                    self.assertTrue(any(a['op']=='upkeep_step' for a in data['steps']),name+' '+variant)

    def test_cocoon_block_receipt_follows_real_declaration(self):
        _,data=self.render('Primal Cocoon','block_sacrifice_1')
        steps=data['steps']
        declaration=next(i for i,a in enumerate(steps) if a['op']=='advance_combat')
        receipt=next(i for i,a in enumerate(steps) if a['op']=='assert_zone_multiplicity' and a.get('index')==11161 and a.get('zone')=='graveyard')
        damage=next(i for i,a in enumerate(steps) if a['op']=='combat_damage')
        self.assertLess(declaration,receipt)
        self.assertLess(receipt,damage)


if __name__=='__main__': unittest.main()
