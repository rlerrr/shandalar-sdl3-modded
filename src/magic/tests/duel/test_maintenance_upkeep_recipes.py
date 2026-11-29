"""Focused guards for the new upkeep payment and rider composition."""

from copy import deepcopy
import json
import unittest

import maintenance_upkeep_recipes as m


class MaintenanceGuards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pins=m.profiles()
        cls.oracle={name:pin['oracle'] for name,pin in (pins['sources']|pins['witnesses']).items()}
        cls.rows={name:pin['registry'] for name,pin in (pins['sources']|pins['witnesses']).items()}
        cls.names={pin['registry']['csvid']:name for name,pin in pins['sources'].items()}

    def board(self,csvid,mode,seat=0):
        return m.trial(csvid,self.names[csvid],f'{mode}_{seat}',self.rows,self.oracle)

    def test_whole_record_and_strict_version(self):
        m.validate_witnesses(self.oracle,self.rows)
        name=self.names[m.MINION]
        record=self.oracle[name]
        shape=m.classify(record,m.MINION)
        d=dict(family=m.FAMILY,version=2,params=shape,oracle_text=record['oracle_text'],variants=['paid_0'])
        m.spec(d,record)
        for version in (True,2.0,'2'):
            with self.assertRaises(ValueError):m.spec(dict(d,version=version),record)
        changed=deepcopy(record)
        changed['oracle_text']=changed['oracle_text'].split('\n')[0]
        with self.assertRaises(ValueError):m.spec(d,changed)

    def test_all_twenty_and_both_seats(self):
        self.assertEqual(len(m.SOURCES),20)
        self.assertEqual(set(m.MODES),set(m.SOURCES))
        for csvid in m.SOURCES:
            variants=m.variants(dict(csvid=csvid))
            self.assertEqual(len(variants),2*len(m.MODES[csvid]))
            for variant in variants:
                board=m.trial(csvid,self.names[csvid],variant,self.rows,self.oracle)
                self.assertTrue(board.steps)
                self.assertEqual(len({x[0] for x in board.setup}),len(board.setup))

    def test_corrected_pilots_keep_real_history_and_conservation(self):
        board=self.board(m.GITROG,'extra_lands')
        self.assertFalse(any(x[0]=='foe_land' for x in board.setup))
        plays=[x for x in board.steps if x[0]=='play_land']
        self.assertEqual([x[5] for x in plays],[1,1,0])
        for second in plays[1:]:
            index=board.steps.index(second)
            self.assertEqual(board.steps[index-1][0],'refresh')
        mogis=self.board(m.MOGIS,'threshold',1)
        self.assertEqual(mogis.objects['seventh']['zone'],'graveyard')
        self.assertFalse(mogis.incarnate)

    def test_payment_uses_real_lands_after_upkeep_boundary(self):
        for csvid in m.FEES:
            board=self.board(csvid,'paid')
            ops=[x[0] for x in board.steps]
            self.assertIn('choose_mana_source',ops)
            index=next(i for i,x in enumerate(board.steps) if x[0]=='upkeep_step' and x[4]==0)
            before=board.steps[:index]
            last_untap=max(i for i,x in enumerate(before) if x[0]=='untap_step')
            self.assertFalse(any(x[0]=='set_mana' and x[5] for x in before[last_untap+1:]))
            if csvid!=m.GLACIERS:
                self.assertEqual([board.objects[x]['name'] for x in board.fee_refs],list(m.FEES[csvid]))

    def test_real_noncombat_and_source_attribution(self):
        for csvid in (m.BOLAS,m.PIT):
            board=self.board(csvid,'noncombat',1)
            self.assertEqual(board.objects['gift']['zone'],'battlefield')
            self.assertTrue(any(x[0]=='cast' and x[1]=='gift' and x[5]==1 for x in board.steps))
            self.assertTrue(any(x[0]=='activate' and x[1]=='gift' for x in board.steps))
            self.assertTrue(any(x[0]=='assert_card' and x[1]=='source' and x[3]=='tapped' and x[5]==1 for x in board.steps))
        self.assertEqual(self.board(m.BOLAS,'self_damage').objects['hand_0']['zone'],'hand')
        self.assertEqual(self.board(m.PIT,'noncombat').objects['victim']['zone'],'exile')

    def test_typed_and_owner_land_receipts(self):
        foreign=self.board(m.WATERSPOUT,'foreign_owner',1)
        self.assertEqual(next(x for x in foreign.setup if x[0]=='island')[4],16)
        self.assertEqual(foreign.objects['island']['player'],0)
        self.assertEqual(foreign.objects['island']['zone'],'hand')
        tapped=self.board(m.WATERSPOUT,'tapped')
        self.assertEqual(next(x for x in tapped.setup if x[0]=='island')[4],1)
        self.assertTrue(any(x[0]=='untap_step' for x in tapped.steps))
        self.assertFalse(any(x[0]=='choose_target' and x[1]=='island' for x in tapped.steps))
        for csvid in (m.THELON,m.TOURACH):
            counter=self.board(csvid,'entry_counter')
            self.assertTrue(any(x[0]=='play_land' for x in counter.steps))
            self.assertTrue(any(x[0]=='assert_card' and x[3]=='minus1_counters' and x[5]==1 for x in counter.steps))

    def test_end_step_and_token_are_real_actions(self):
        witch=self.board(m.WITCH,'end_step')
        self.assertTrue(any(x[0]=='begin_required_attackers' for x in witch.steps))
        self.assertTrue(any(x[0]=='attack' and x[1]=='attacker' for x in witch.steps))
        self.assertTrue(any(x[0]=='activate' and x[1]=='tapped' for x in witch.steps))
        self.assertEqual(witch.objects['idle']['zone'],'graveyard')
        for ref in ('defender','fresh','tapped','attacker'):
            self.assertEqual(witch.objects[ref]['zone'],'battlefield')
        mesa=self.board(m.MESA,'token_paid',1)
        self.assertEqual(sum(x[0]=='activate' and x[1]=='source' for x in mesa.steps),2)
        self.assertEqual(sum(x['name']==m.PEGASUS for x in mesa.objects.values()),1)
        self.assertEqual(mesa.objects['source']['zone'],'battlefield')


if __name__=='__main__':unittest.main()
