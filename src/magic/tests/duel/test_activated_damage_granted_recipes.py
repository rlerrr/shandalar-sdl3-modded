"""Pinned whole-card grammar and real cost/actor/conditional boundaries."""
import copy
import json
import unittest
import activated_damage_granted_recipes as m
from generate_cases import registry

class Guards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.oracle=json.loads(m.PROFILE.with_name('oracle.json').read_bytes())['cards']
        cls.rows={x['name']:x for x in registry() if x['kind']!='internal'}
    def scene(self,cid,mode,actor=0):
        name=next(n for n,p in m.pins()['sources'].items() if p['registry']['csvid']==cid)
        s=m.Scene(self.rows[name],actor,mode,self.rows,self.oracle);s.play();return s
    def declaration(self,name):
        record=self.oracle[name];shape=m.classify(record,self.rows[name]['csvid'])
        return dict(family=m.FAMILY,version=2,params=shape,oracle_text=record['oracle_text'],variants=m.variants(shape))
    def test_full_fifteen_sources_and_calibrated_gaps(self):
        self.assertEqual(len(m.pins()['sources']),15);m.validate_witnesses(self.oracle,self.rows)
        self.assertEqual({x['registry']['csvid'] for x in m.pins()['sources'].values()},set(m.MODES))
        self.assertEqual(m.pins()['native_effects']['global_902']['registry']['csvid'],902)
        for cid,gaps in m.pins()['calibrated_gap_strings'].items():self.assertEqual(m.GAPS.get(int(cid),[]),gaps)
    def test_whole_record_mutation_rejected(self):
        for name in m.pins()['sources']:
            d=self.declaration(name)
            for field in ('oracle_text','mana_cost','type_line'):
                bad=copy.deepcopy(self.oracle[name]);bad[field]+=' changed'
                with self.assertRaises(ValueError):m.spec(d,bad)
    def test_parameter_and_variant_mutation_rejected(self):
        for name in m.pins()['sources']:
            d=self.declaration(name);m.spec(d,self.oracle[name]);d['params']['cost'][0]+=1
            with self.assertRaises(ValueError):m.spec(d,self.oracle[name])
            d=self.declaration(name);d['variants']*=2
            with self.assertRaises(ValueError):m.spec(d,self.oracle[name])
    def test_witness_identity_mutation_rejected(self):
        o=copy.deepcopy(self.oracle);o['Chameleon Colossus']['keywords']=[]
        with self.assertRaises(ValueError):m.validate_witnesses(o,self.rows)
        r=copy.deepcopy(self.rows);r['static host effect']['csvid']+=1
        with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,r)
    def test_actual_counter_lifecycle(self):
        s=self.scene(m.FIREHEART,'counter_removed')
        self.assertTrue(any(x[:2]==('activate','hexmage') for x in s.steps))
        self.assertTrue(any(x[0]=='assert_counter' and x[3]=='blaze' and x[5]==0 for x in s.steps))
        self.assertFalse(any(x[0].startswith('set_') and x[0]!='set_mana' for x in s.steps))
    def test_global_is_native_not_manufactured(self):
        for cid in (m.FUSILLADE,m.VOLLEY):
            s=self.scene(cid,'player')
            self.assertFalse(any(x[3] in (902,903) for x in s.setup))
            i,=[i for i,x in enumerate(s.steps) if x[0]=='bind_internal_effect']
            self.assertEqual(s.steps[i][4:6],(0,902))
            self.assertTrue(any(x[:2]==('cast','source') for x in s.steps[:i]))
            self.assertEqual(s.cards['source'][2],'graveyard')
    def test_psionic_cost_and_self_rider(self):
        s=self.scene(m.PSIONIC,'survive_self')
        self.assertTrue(any(x[:2]==('cast','growth') for x in s.steps))
        self.assertTrue(any(x[:2]==('assert_card','activator') and x[3]=='damage' and x[5]==3 for x in s.steps))
        self.assertTrue(any(x[0]=='activate_linked_legacy' and x[7]==1 for x in s.steps))
    def test_arrows_isolates_equip_and_prevention(self):
        for mode in ('sick','short_fee','prevented'):
            s=self.scene(m.ARROWS,mode)
            battle=next(i for i,x in enumerate(s.steps) if x[0]=='begin_blockers')
            query=next(i for i,x in enumerate(s.steps) if x[:2]==('can_activate','source'))
            self.assertLess(battle,query)
        s=self.scene(m.ARROWS,'prevented')
        self.assertTrue(any(x[:2]==('cast','passage') for x in s.steps))
        self.assertTrue(any(x[:2]==('assert_card','victim') and x[3]=='tapped' and x[5]==0 for x in s.steps))
    def test_torch_actual_sacrifice_and_block_qualifiers(self):
        s=self.scene(m.TORCH,'player');self.assertEqual(s.cards['source'][2],'graveyard')
        for mode,expected in (('vampire',0),('zombie',0),('ground',1)):
            s=self.scene(m.TORCH,mode)
            self.assertEqual([x[5] for x in s.steps if x[0]=='block'],[expected])
    def test_werewolf_mode_uses_pinned_changeling(self):
        self.assertIn('Changeling',self.oracle['Chameleon Colossus']['keywords'])
        s=self.scene(m.QUIVER,'wolf_three')
        self.assertTrue(any(x[0]=='choose_dialog' and x[5]==2 for x in s.steps))
        self.assertTrue(any(x[0]=='require_card' and x[3]=='damage' and x[5]==3 for x in s.steps))
    def test_titan_foreign_and_nonhuman_scope(self):
        s=self.scene(m.TITAN,'enemy_only')
        self.assertNotIn('human',s.cards);self.assertEqual(s.cards['enemy_human'][1],1)
        self.assertEqual([x[5] for x in s.steps if x[:2]==('can_activate','source')],[0])
        s=self.scene(m.TITAN,'wrong_color')
        self.assertTrue(any(x[0]=='assert_mana' and x[8]==5 and x[5]==1 for x in s.steps))

if __name__=='__main__':unittest.main()
