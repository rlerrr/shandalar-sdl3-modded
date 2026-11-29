import copy
import unittest
import activated_pump_mana_self_recipes as model


class PumpGuards(unittest.TestCase):
    def board(self, csvid, mode, seat=0):
        pins=model.profiles();all_pins={**pins['sources'],**pins['witnesses']}
        rows={n:p['registry'] for n,p in all_pins.items()};oracle={n:p['oracle'] for n,p in all_pins.items()}
        name=next(n for n,p in pins['sources'].items() if p['registry']['csvid']==csvid)
        b=model.Board(csvid,name,mode,seat,rows,oracle);b.run();return b

    def test_whole_oracle_and_signed_hybrid_cost(self):
        record=model.profiles()['sources']['Frostburn Weird']['oracle']
        shape=model.classify(record,12726)
        self.assertEqual(shape['pump'],dict(delta=[1,-1],mana=[0,0,1,0,0,0],printed_cost='{U/R}'))
        for key,val in (('oracle_text',record['oracle_text']+'\n'),('power','2'),('mana_cost','{2}')):
            altered=dict(record,**{key:val})
            with self.assertRaises(ValueError):model.classify(altered,12726)

    def test_exact_schema_and_variant_domain(self):
        r=model.profiles()['sources']['Pavel Maliki']['oracle'];shape=model.classify(r,739)
        d=dict(family=model.FAMILY,version=2,params=shape,oracle_text=r['oracle_text'],variants=['paid_0'])
        model.spec(d,r)
        for key,val in (('version',True),('version',2.0),('family','other'),('variants',[]),('variants',['paid_0','paid_0']),('variants',['unknown_0'])):
            with self.assertRaises(ValueError):model.spec(dict(d,**{key:val}),r)

    def test_dracoplasm_real_entry_sacrifice(self):
        b=self.board(3124,'pump')
        self.assertEqual(b.objects['sac']['zone'],'graveyard')
        self.assertEqual(b.base,[1,1])
        casts=[i for i,s in enumerate(b.steps) if s[0]=='cast']
        choice=next(i for i,s in enumerate(b.steps) if s[0]=='choose_target' and s[1]=='sac')
        resolution=next(i for i,s in enumerate(b.steps) if s[0]=='resolve')
        self.assertLess(casts[0],choice);self.assertLess(choice,resolution)

    def test_formidable_exact_eight_has_no_mana_provider(self):
        b=self.board(14848,'pump')
        self.assertEqual(sum(int(b.oracle[o['name']]['power']) for o in b.objects.values() if o['player']==0 and o['zone']=='battlefield'),8)
        self.assertEqual(b.objects['one_power']['name'],'Goblin Tinkerer')
        below=self.board(14848,'below')
        self.assertEqual(sum(int(below.oracle[o['name']]['power']) for o in below.objects.values() if o['player']==0 and o['zone']=='battlefield'),7)

    def test_energy_from_real_entry_and_attack_not_setter(self):
        b=self.board(16656,'trample')
        self.assertFalse(any(s[0].startswith('set_') and 'energy' in s[0] for s in b.steps))
        self.assertEqual(b.energy,3)
        self.assertIn(('assert_energy','','','',0,3,0,0,0),b.steps)

    def test_improvise_paid_discount_and_two_actual_own_targets(self):
        b=self.board(16706,'improvise')
        chosen=[s[1] for s in b.steps if s[0]=='choose_target']
        self.assertEqual(chosen,['artifact_0','artifact_1'])
        self.assertTrue(all(b.objects[r]['player']==0 for r in chosen))
        self.assertIn(('assert_card','foreign_artifact','','tapped',0,0,0,0,0),b.steps)

    def test_totem_real_residual_is_spent_not_erased(self):
        b=self.board(8502,'skip')
        self.assertEqual(sum(s[0]=='cast' and s[1]=='residual_spell' for s in b.steps),1)
        self.assertEqual([s[5] for s in b.steps if s[0]=='advance_scheduled_turn'],[1,1,0])

    def test_new_replay_modes_have_actual_snapshot_operations(self):
        for csvid in model.FOLLOWERS:
            if 'replay' not in model.MODES[csvid]:continue
            b=self.board(csvid,'replay')
            self.assertEqual(sum(s[0]=='capture' for s in b.steps),1,csvid)
            self.assertEqual(sum(s[0]=='restore' for s in b.steps),1,csvid)


if __name__=='__main__':unittest.main()
