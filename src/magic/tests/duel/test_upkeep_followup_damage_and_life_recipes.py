"""Guard independent Oracle conditions and real upkeep fixture state."""

from copy import deepcopy
import unittest

import upkeep_followup_damage_and_life_recipes as model


class UpkeepFollowupDamageLifeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pins=model.profiles()['sources']|model.profiles()['witnesses']
        cls.oracle={name:pin['oracle'] for name,pin in pins.items()}
        cls.rows={name:pin['registry'] for name,pin in pins.items()}
        cls.names={r['csvid']:name for name,r in cls.rows.items()}

    def board(self,csvid,mode,seat=0):
        board=model.Board(csvid,self.names[csvid],mode,seat,self.rows,self.oracle)
        board.run()
        return board

    def test_full_oracle_and_variant_rejection(self):
        record=self.oracle[self.names[model.BARGHEST]]
        shape=model.classify(record,model.BARGHEST)
        declaration=dict(family=model.FAMILY,version=2,params=shape,oracle_text=record['oracle_text'],
                         variants=['both_empty_0'])
        self.assertEqual(model.spec(declaration,record)['csvid'],model.BARGHEST)
        changed=deepcopy(record)
        changed['oracle_text']=changed['oracle_text'].replace('opponent','player')
        with self.assertRaises(ValueError):
            model.spec(declaration,changed)
        with self.assertRaises(ValueError):
            model.spec(dict(declaration,variants=['both_empty_0']*2),record)

    def test_idol_actual_creature_cost_precedes_control_transfer(self):
        board=self.board(model.IDOL,'transfer',1)
        self.assertEqual(board.objects['offering']['zone'],'graveyard')
        self.assertEqual(board.objects['source']['player'],0)
        self.assertEqual(board.life,[18,18])
        activate=next(i for i,s in enumerate(board.steps) if s[0]=='activate')
        self.assertTrue(any(s[0]=='assert_zone_multiplicity' and s[5]==1 and s[6]==3
                            for s in board.steps[activate+1:activate+5]))

    def test_allergy_counts_nontoken_color_and_pays_two_real_islands(self):
        board=self.board(model.ALLERGY,'tokens')
        self.assertEqual(board.life,[20,18])
        self.assertEqual([board.objects[f'fee_{i}']['zone'] for i in range(2)],['graveyard']*2)
        self.assertTrue(all(board.objects[f'token_{i}']['zone']=='battlefield' for i in range(2)))

    def test_quest_requires_real_discard_before_upkeep_threshold(self):
        one=self.board(model.QUEST,'one_empty',1)
        two=self.board(model.QUEST,'two_empty',1)
        held=self.board(model.QUEST,'two_nonempty',1)
        self.assertEqual(one.life,[20,20])
        self.assertEqual(two.life,[15,20])
        self.assertEqual(held.life,[20,20])
        self.assertEqual(two.objects['discard_spell']['zone'],'graveyard')
        self.assertEqual([two.objects[f'discard_{i}']['zone'] for i in range(2)],['graveyard']*2)

    def test_valley_replacement_is_owner_scoped_and_land_threshold_correct(self):
        board=self.board(model.VALLEY,'replacement',1)
        self.assertEqual(board.objects['old']['zone'],'graveyard')
        self.assertEqual(board.objects['enemy_copy']['zone'],'battlefield')
        self.assertEqual(board.life,[21,21])
        self.assertEqual(self.board(model.VALLEY,'four').life,[20,20])

    def test_oloro_cost_and_draw_expected_from_controller_life_gain(self):
        board=self.board(model.OLORO,'paid_self_gain')
        self.assertEqual(board.life,[28,19])
        self.assertEqual(board.objects['library_0_0']['zone'],'hand')
        self.assertEqual(sum(s[0]=='choose_dialog' for s in board.steps),1)
        self.assertTrue(any(s[0]=='assert_unused_choices' for s in board.steps))

    def test_tar_requires_sorcery_timing_and_sacrifice_payment(self):
        off=self.board(model.TAR,'offturn')
        sacrifice=self.board(model.TAR,'sacrifice')
        self.assertIn(('can_activate','source','','',0,0,0,0,0),off.steps)
        self.assertEqual(sacrifice.objects['source']['zone'],'graveyard')
        self.assertEqual(sacrifice.objects['victim']['zone'],'graveyard')


if __name__=='__main__':
    unittest.main()
