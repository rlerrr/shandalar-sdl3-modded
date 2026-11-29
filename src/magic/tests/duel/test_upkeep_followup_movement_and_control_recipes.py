"""Guard whole Oracle identity, real upkeep costs, and movement receipts."""

from copy import deepcopy
import unittest

import upkeep_followup_movement_and_control_recipes as model


class MovementAndControlTests(unittest.TestCase):
    def setUp(self):
        all_pins = model.pins()['sources'] | model.pins()['witnesses']
        self.oracle = {name: row['oracle'] for name, row in all_pins.items()}
        self.rows = {name: row['registry'] for name, row in all_pins.items()}

    def scene(self, cid, mode, actor):
        row, = (r for r in self.rows.values() if r['csvid'] == cid)
        result = model.Scene(row, actor, mode, self.rows, self.oracle)
        result.play()
        return result

    def test_whole_oracle_and_declared_modes(self):
        self.assertEqual((len(model.MODES),len(model.ORIGINAL)),(18,4))
        for item in model.pins()['sources'].values():
            record, cid = item['oracle'], item['registry']['csvid']
            shape = model.classify(record,cid)
            declaration = dict(family=model.FAMILY,version=2,params=shape,
                               oracle_text=record['oracle_text'],variants=model.variants(shape))
            self.assertEqual(model.spec(declaration,record)['csvid'],cid)
            changed = deepcopy(record)
            changed['oracle_text'] += '\nDraw a card.'
            with self.assertRaises(ValueError):
                model.spec(declaration,changed)

    def test_no_fabricated_upkeep_or_control(self):
        for cid in model.MODES:
            for mode, actor in model.mode_seats(cid):
                scene = self.scene(cid,mode,actor)
                self.assertEqual(scene.steps[0][0],'turn')
                self.assertIn(('cast','source'),[r[:2] for r in scene.steps])
                self.assertFalse([r for r in scene.steps if r[0].startswith('set_') and r[0] != 'set_mana'])
                for i, row in enumerate(scene.steps):
                    if row[0] == 'upkeep_step':
                        earlier = [r[0] for r in scene.steps[:i]]
                        self.assertIn('advance_turn',earlier)
                        self.assertIn('untap_step',earlier)

    def test_phase_choice_and_token_exclusion(self):
        for actor in (0,1):
            scene = self.scene(model.REALM,'non_aura',actor)
            self.assertIn(('choose_dialog','','','',1-actor,3,0,0,0),scene.steps)
            self.assertIn(('assert_card','token','','in_play',0,1,0,0,0),scene.steps)
            self.assertIn(('assert_card','source','','in_play',0,0,0,0,0),scene.steps)

    def test_token_and_graveyard_boundary(self):
        for actor in (0,1):
            scene = self.scene(model.ASSEMBLY,'five_tokens',actor)
            self.assertEqual(len([r for r in scene.steps if r[0] == 'bind_permanent_copy']),5)
            self.assertEqual(scene.zones[actor]['hand'],['source'])
            self.assertEqual(scene.rows['Thopter']['csvid'],18837)
            scene = self.scene(model.WALL,'recount',actor)
            self.assertEqual([r[5] for r in scene.steps if r[:4] == ('assert_card','source','','toughness')],
                             [1,1,3,3,3,3,2])

    def test_real_mana_retention_and_spending(self):
        for actor in (0,1):
            scene = self.scene(model.SHIZUKO,'retain_and_spend',actor)
            self.assertEqual(len([r for r in scene.steps if r[0] == 'cast']),7)
            end = next(i for i,r in enumerate(scene.steps) if r[0] == 'end_combat_step')
            self.assertTrue(any(r[0] == 'assert_mana' and r[4:6] == (actor,3) and r[8] == 3
                                for r in scene.steps[end+1:]))

    def test_expiry_and_permanent_scope(self):
        for actor in (0,1):
            scene = self.scene(model.RED,'expiry',actor)
            self.assertIn('victim',scene.zones[1-actor]['battlefield'])
            self.assertNotIn('victim',scene.zones[actor]['battlefield'])
            scene = self.scene(model.SANCTUARY,'foreign_target',actor)
            self.assertEqual([r[5] for r in scene.steps if r[:4] == ('assert_card','target','','power')],[3,8,3])
            self.assertIn('Partner',self.oracle['Ravos, Soultender']['oracle_text'])
            self.assertTrue(model.GAPS[model.RAVOS])
            self.assertTrue(model.GAPS[model.ADVISOR])


    def test_reanimate_graveyard_owner_precedes_card(self):
        for actor in (0,1):
            scene = self.scene(model.WALL,'recount',actor)
            index = next(i for i,row in enumerate(scene.steps) if row[:2] == ('cast','recover'))
            self.assertEqual(scene.steps[index-2:index], [
                ('choose_player','','','',actor,actor,0,0,0),
                ('choose_zone_card','','','',actor,self.rows['Grizzly Bears']['csvid'],0,0,0),
            ])
            self.assertEqual(scene.life[actor],18)
            self.assertEqual(scene.zones[actor]['graveyard'],['grave_1','noncreature','recover'])

if __name__ == '__main__':
    unittest.main()
