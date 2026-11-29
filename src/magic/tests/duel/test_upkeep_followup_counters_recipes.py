from copy import deepcopy
import unittest
import upkeep_followup_counters_recipes as recipe


class UpkeepFollowUpCountersTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        records=recipe.profiles()['sources']|recipe.profiles()['witnesses']
        cls.oracle,cls.rows=({name:p[k] for name,p in records.items()} for k in ('oracle','registry'))

    def render(self,name,variant):
        record,row=self.oracle[name],self.rows[name]
        shape=recipe.classify(record,row['csvid'])
        home=dict(family=recipe.FAMILY,version=2,params=shape,oracle_text=record['oracle_text'],variants=[variant])
        checked=recipe.spec(home,record)
        return home,recipe.expand(name,row['csvid'],home,checked,[variant],self.rows,self.oracle)[0]

    def test_full_oracle_and_exact_json_types(self):
        name='Ebon Praetor'
        home,_=self.render(name,'thrull_0')
        for wrong in (dict(home,version=2.0),dict(home,params=dict(home['params'],csvid=1769.0)),
                      dict(home,variants=['thrull_0','thrull_0'])):
            with self.assertRaises(ValueError):
                recipe.spec(wrong,self.oracle[name])
        with self.assertRaises(ValueError):
            recipe.spec(home,dict(self.oracle[name],oracle_text=self.oracle[name]['oracle_text'][:-1]))

    def test_complete_witness_pins(self):
        recipe.validate_witnesses(self.oracle,self.rows)
        records=deepcopy(self.oracle)
        records['Ancient Brontodon']['power']='8'
        with self.assertRaises(ValueError):
            recipe.validate_witnesses(records,self.rows)

    def test_all_primaries_render_both_seats(self):
        for name,p in recipe.profiles()['sources'].items():
            shape=recipe.classify(p['oracle'],p['registry']['csvid'])
            for seat in (0,1):
                variant=next(v for v in recipe.variants(shape) if v.endswith(f'_{seat}'))
                _,data=self.render(name,variant)
                self.assertEqual(data['setup'][0]['player'],seat)
                self.assertEqual(sum(a['op']=='cast' and a.get('ref')=='source' for a in data['steps']),1)

    def test_praetor_uses_actual_ai_sacrifice_policy(self):
        for mode in ('thrull','nonthrull','once_reset'):
            data=self.render('Ebon Praetor',mode+'_1')[1]
            self.assertFalse(any(a['op']=='choose_target' for a in data['steps']))
            if mode=='nonthrull':
                self.assertFalse(any(c['ref']=='thrull' for c in data['setup']))
                self.assertTrue(any(a['op']=='assert_card' and a.get('property')=='power'
                                    and a['value']==5 for a in data['steps']))

    def test_real_control_and_counter_response_paths(self):
        control=self.render("Legacy's Allure",'two_0')[1]['steps']
        self.assertTrue(any(a['op']=='bind_permanent_copy' and a['ref']=='gained' for a in control))
        refrain=self.render('Lilting Refrain','paid_1')[1]['steps']
        parent=next(i for i,a in enumerate(refrain) if a['op']=='announce_spell')
        respond=next(i for i,a in enumerate(refrain) if a['op']=='activate_response')
        self.assertLess(parent,respond)
        self.assertTrue(any(a['op']=='choose_dialog' and a['player']==0 and a['value']==0
                            for a in refrain[respond:]))

    def test_aria_win_requires_actual_paid_permanent_counters(self):
        steps=self.render("Mayael's Aria",'win_0')[1]['steps']
        self.assertEqual(sum(a['op']=='cast' and a.get('ref','').startswith('growth_') for a in steps),8)
        self.assertEqual([a['value'] for a in steps if a['op']=='assert_counter' and a['ref']=='big'],[8])
        self.assertEqual([a['value'] for a in steps if a['op']=='advance_scheduled_turn'],[-1])

    def test_pious_foreign_name_and_mind_exact_draw_scale(self):
        kitsune=self.render('Pious Kitsune','foreign_name_0')[1]['steps']
        self.assertEqual([a['value'] for a in kitsune if a['op']=='assert_life' and a['player']==0][-1],26)
        unbound=self.render('Mind Unbound','growth_1')[1]['steps']
        self.assertEqual([a['value'] for a in unbound if a['op']=='assert_counter' and a['counter_kind']=='lore'],[1,2,3])


class Wave9NativeFixtureRegressionTest(unittest.TestCase):
    setUpClass=classmethod(UpkeepFollowUpCountersTest.setUpClass.__func__)
    render=UpkeepFollowUpCountersTest.render
    def test_normal_removal_cast_runs_above_control_activation(self):
        for seat in (0,1):
            actions=self.render("Legacy's Allure",f'loss_{seat}')[1]['steps']
            cast=next(i for i,a in enumerate(actions) if a['op']=='cast' and a.get('ref')=='removal')
            ability=next(i for i,a in enumerate(actions) if a['op']=='activate')
            self.assertGreater(cast,ability)
            self.assertFalse(any(a['op']=='cast_response' for a in actions))
            self.assertEqual(next(a['value'] for a in actions[cast:] if a['op']=='assert_stack'),2)

    def test_upkeep_wither_and_automatic_stack_selection(self):
        actions=self.render('Midnight Banshee','combat_0')[1]['steps']
        self.assertEqual([a['value'] for a in actions if a['op']=='assert_counter' and a['ref']=='blocker'],[6])
        for name in ('zero','paid','unpaid'):
            steps=self.render('Lilting Refrain',name+'_1')[1]['steps']
            self.assertFalse(any(a['op']=='choose_target' and a['ref']=='spell' for a in steps))
        living=self.render('Living Artifact','opposing_damage_0')[1]['steps']
        self.assertFalse(any(a['op']=='choose_trigger' for a in living))
