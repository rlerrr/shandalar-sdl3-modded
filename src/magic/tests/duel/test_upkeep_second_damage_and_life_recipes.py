"""Focused costs, thresholds, source history and full Oracle guards."""

from copy import deepcopy
import unittest
import upkeep_second_damage_and_life_recipes as model


class UpkeepSecondDamageLifeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pins=model.profiles()['sources']|model.profiles()['witnesses']
        cls.oracle={n:p['oracle'] for n,p in pins.items()}
        cls.rows={n:p['registry'] for n,p in pins.items()}
        cls.names={p['csvid']:n for n,p in cls.rows.items()}

    def board(self,csvid,mode,seat=0):
        board=model.Board(csvid,self.names[csvid],mode,seat,self.rows,self.oracle)
        board.run()
        return board

    def test_rejects_changed_entire_primary_and_duplicate(self):
        card=self.oracle[self.names[model.ENDURANCE]]
        shape=model.classify(card,model.ENDURANCE)
        declaration=dict(family=model.FAMILY,version=2,params=shape,oracle_text=card['oracle_text'],variants=['fifty_0'])
        self.assertEqual(model.spec(declaration,card)['csvid'],model.ENDURANCE)
        changed=deepcopy(card)
        changed['oracle_text']=changed['oracle_text'].replace('50','49')
        with self.assertRaises(ValueError):model.spec(declaration,changed)
        with self.assertRaises(ValueError):model.spec(dict(declaration,variants=['fifty_0']*2),card)

    def test_fallen_recast_uses_actual_named_hand_reference(self):
        board=self.board(model.FALLEN,'bounce_return',1)
        cast=[i for i,s in enumerate(board.steps) if s[0]=='cast' and s[1]=='source']
        self.assertEqual(board.steps[cast[1]-1],('bind_hand','source','','',1,372,0,-1,0))

    def test_horde_dash_actual_payment_haste_and_owner_return(self):
        board=self.board(model.HORDE,'dash',1)
        self.assertIn(('set_mana','','','',1,2,0,0,1),board.steps)
        self.assertIn(('choose_dialog','','','',1,0,0,0,0),board.steps)
        self.assertIn(('assert_card','source','','sick',0,0,0,0,0),board.steps)
        self.assertEqual(board.objects['source']['zone'],'hand')
        self.assertEqual(board.life,[15,20])

    def test_fair_printed_four_cost_and_modal_receipt_order(self):
        four=self.board(model.FAIR,'search_four')
        plenty=self.board(model.FAIR,'search_five',1)
        for board in (four,plenty):
            at=next(i for i,s in enumerate(board.steps) if s[0]=='choose_activation_mode')
            self.assertEqual(board.steps[at][3],'Tutor artifact')
            self.assertEqual([s[0] for s in board.steps[at:at+3]],['choose_activation_mode','activate','require_activation_mode'])
            self.assertEqual(board.objects['source']['zone'],'graveyard')
            self.assertEqual(board.objects[f'library_{board.owner}_0']['zone'],'hand')

    def test_prophet_blessing_persists_after_real_removal(self):
        board=self.board(model.PROPHET,'retained',1)
        self.assertEqual(board.objects['permanent_0']['zone'],'graveyard')
        self.assertEqual(board.objects['library_1_0']['zone'],'hand')
        self.assertEqual(board.life,[15,25])

    def test_white_multicolor_still_qualifies_and_colorless_does_not(self):
        self.assertEqual(self.board(model.ZEALOTS,'multicolor_white').life,[21,20])
        self.assertEqual(self.board(model.ZEALOTS,'colorless').life,[20,20])

    def test_vampire_exact_opposing_ten_boundary_after_real_damage(self):
        board=self.board(model.LACERATOR,'cross_to_ten',1)
        self.assertEqual(board.life,[10,19])
        self.assertEqual(board.objects['shock']['zone'],'graveyard')


if __name__=='__main__':unittest.main()
