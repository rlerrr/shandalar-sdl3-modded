"""Whole-record and native grant protocol guards, without engine execution."""
import copy
import json
from pathlib import Path
import unittest
import activated_pump_granted_composition_recipes as m
from generate_cases import registry

class Guards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.oracle=json.loads(m.PROFILE.with_name('oracle.json').read_bytes())['cards']
        cls.rows={r['name']:r for r in registry() if r['kind']!='internal'}

    def declaration(self,name):
        r=self.oracle[name];cid=self.rows[name]['csvid'];shape=m.classify(r,cid)
        return dict(family=m.FAMILY,version=2,params=shape,oracle_text=r['oracle_text'],variants=m.variants(shape))

    def scene(self,cid,mode,actor=0):
        name=next(n for n,p in m.pins()['sources'].items() if p['registry']['csvid']==cid)
        s=m.Scene(self.rows[name],actor,mode,self.rows,self.oracle);s.play();return s

    def test_exact_fourteen_full_records(self):
        self.assertEqual(len(m.pins()['sources']),14)
        self.assertEqual({p['registry']['csvid'] for p in m.pins()['sources'].values()},set(m.MODES))
        m.validate_witnesses(self.oracle,self.rows)

    def test_reject_changed_source_oracle(self):
        for name in m.pins()['sources']:
            d=self.declaration(name)
            for field in ('oracle_text','mana_cost','type_line'):
                bad=copy.deepcopy(self.oracle[name]);bad[field]+=' altered'
                with self.assertRaises(ValueError):m.spec(d,bad)

    def test_reject_wrong_cost_and_variant(self):
        for name in m.pins()['sources']:
            d=self.declaration(name);m.spec(d,self.oracle[name])
            d['params']['cost'][0]+=1
            with self.assertRaises(ValueError):m.spec(d,self.oracle[name])
            d=self.declaration(name);d['variants']=['invented_0']
            with self.assertRaises(ValueError):m.spec(d,self.oracle[name])

    def test_reject_witness_identity_drift(self):
        bad=copy.deepcopy(self.oracle);bad['Dragon']['power']='3'
        with self.assertRaises(ValueError):m.validate_witnesses(bad,self.rows)
        bad=copy.deepcopy(self.rows);bad['Sliver Construct']['csvid']+=1
        with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,bad)

    def test_corrected_source_recast_binding(self):
        for actor in (0,1):
            s=self.scene(m.ARMOR,'source_recast',actor)
            self.assertEqual(s.steps[86],('bind_hand','source','','',actor,m.ARMOR,0,-1,0))
            self.assertEqual(s.steps[87][:2],('cast','source'))
            self.assertEqual(sum(x[0]=='require_card' for x in s.steps),1)

    def test_real_linked_controller_and_cost(self):
        for cid in (m.BARBED,m.SPECTRAL):
            for actor in (0,1):
                s=self.scene(cid,'enemy_sliver',actor)
                actions=[x for x in s.steps if 'linked_legacy' in x[0]]
                self.assertTrue(actions);self.assertTrue(all(x[4]==1-actor and x[7]==1 for x in actions))
                self.assertTrue(any(x[0]=='set_mana' and x[4]==1-actor and x[5]==2 for x in s.steps))

    def test_real_land_cast_and_variable_fee(self):
        for actor in (0,1):
            s=self.scene(m.LAVACLAW,'attack',actor)
            self.assertEqual(sum(x[:2]==('play_land','source') for x in s.steps),1)
            self.assertFalse(any(x[:2]==('cast','source') for x in s.steps))
            self.assertEqual([x[5] for x in s.steps if x[0]=='choose_x'],[3])
            self.assertTrue(any(x[:2]==('attack','source') for x in s.steps))

    def test_trigger_token_and_tap_are_real(self):
        s=self.scene(m.BROOD,'attach')
        self.assertFalse(any(x[3]==18719 for x in s.setup))
        self.assertTrue(any(x[0]=='bind_permanent_copy' and x[5]==18719 for x in s.steps))
        s=self.scene(m.MANTLE,'sick')
        self.assertTrue(any(x[:2]==('cast','host') for x in s.steps))
        self.assertTrue(any(x[:2]==('cast','twiddle') for x in s.steps))
        self.assertFalse(any(x[0].startswith('set_') and x[0]!='set_mana' for x in s.steps))

    def test_dragonrage_counts_actual_attackers(self):
        for n,mode in ((0,'zero'),(1,'one'),(2,'two')):
            s=self.scene(m.DRAGONRAGE,mode)
            self.assertEqual(sum(x[0]=='attack' for x in s.steps),n)
            self.assertTrue(any(x[0]=='assert_mana' and x[4]==0 and x[5]==n and x[8]==4 for x in s.steps))
            self.assertTrue(any(x[0]=='can_activate_granted_legacy' and x[1]=='bench' and x[5]==0 for x in s.steps))

    def test_whole_conditional_rider_combat(self):
        s=self.scene(m.FLARING,'trample')
        self.assertTrue(any(x[0]=='block' and x[1]=='blocker' and x[5]==1 for x in s.steps))
        self.assertEqual(s.life[1],16)
        self.assertEqual(s.cards['blocker'][2],'graveyard')
        s=self.scene(m.SCOURGE,'foreign_dual')
        self.assertEqual(s.cards['host'][1],1);self.assertEqual(s.life[1],24)


    def test_single_land_selector(self):
        for actor in (0,1):
            for mode in ('animate_tapped','attack','elemental','pump_three','pump_zero'):
                s=self.scene(m.LAVACLAW,mode,actor)
                index,= [i for i,x in enumerate(s.steps) if x[:2]==('activate','land_probe')]
                self.assertEqual(s.steps[index-1],('choose_target','source','','',actor,0,0,0,0))
                self.assertNotEqual(s.steps[index-2][0], 'choose_target')

    def test_ai_sacrifice_has_unique_actual_cost(self):
        for mode in ('foreign_host','host_cost','other_cost','tapped_cost_foil'):
            s=self.scene(m.BETROTHED,mode,1)
            selected='host' if mode=='host_cost' else 'bench' if mode=='tapped_cost_foil' else 'cost'
            eligible=[x[0] for x in s.setup if x[1]==1 and x[0] in ('host','cost','bench') and not x[4]&1]
            self.assertEqual(eligible,[selected])
            # Exactly the Aura's actual cast target remains; AI cost selection
            # has no invented host target input.
            self.assertEqual(sum(x[0]=='choose_target' for x in s.steps),1)

if __name__=='__main__':unittest.main()
