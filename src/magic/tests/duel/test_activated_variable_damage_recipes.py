"""Focused real-action source/choice contracts; no duel binary is invoked."""
import copy
import json
from pathlib import Path
import unittest
from generate_cases import ROOT,registry
import activated_variable_damage_recipes as m

class ActivatedVariableDamageGuards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards']
        cls.rows={r['name']:r for r in registry() if r['kind']!='internal'}

    def test_complete_pins_and_changed_clause_rejection(self):
        self.assertEqual(len(m.profiles()['sources']),27)
        m.validate_witnesses(self.oracle,self.rows)
        self.assertEqual(m.profiles()['native_effects']['activated_legacy_rows'],[r for r in registry() if r['csvid']==902])
        for name,pin in m.profiles()['sources'].items():
            changed=copy.deepcopy(self.oracle[name]);changed['oracle_text']+='\nA changed rider.'
            with self.assertRaises(ValueError):m.classify(changed,pin['registry']['csvid'])

    def test_paid_paths_and_canonical_untap_transport(self):
        count=0
        for name,pin in m.profiles()['sources'].items():
            cid=pin['registry']['csvid']
            for mode in m.MODES[cid]:
                for seat in (0,1):
                    b=m.Board(self.rows[name],mode,seat,self.rows,self.oracle);b.run();count+=1
                    self.assertTrue(any(s[:2]==('cast','source') and s[5]==1 for s in b.steps))
                    self.assertTrue(all(flags==0 for _,_,_,_,flags in b.setup))
                    self.assertTrue(all(s[5]==0 for s in b.steps if s[0]=='untap_step'))
                    if cid==m.MINE and seat==1 and mode not in ('zero','short_charge'):
                        self.assertEqual(b.setup[0][1],0)
                        self.assertTrue(any(s[:2]==('cast','donate') for s in b.steps))
                    if cid==m.FLAILER:
                        cast=next(i for i,s in enumerate(b.steps) if s[:2]==('cast','source'))
                        choices=[s for s in b.steps[:cast] if s[0]=='choose_dialog']
                        self.assertEqual(len(choices),1)
                    if cid==m.SLAUGHTER:
                        bind=next(i for i,s in enumerate(b.steps) if s[0]=='bind_internal_effect')
                        self.assertEqual(b.steps[bind][5],902)
                        self.assertTrue(any(s[:2]==('cast','source') for s in b.steps[:bind]))
        self.assertEqual(count,sum(2*len(v) for v in m.MODES.values()))

    def test_global_provider_negatives_and_ai_sacrifice_fixture(self):
        for mode in ('colored_illegal','foreign_illegal'):
            for seat in (0,1):
                b=m.Board(self.rows['Gruesome Slaughter'],mode,seat,self.rows,self.oracle);b.run()
                self.assertNotIn('golem',b.cards);self.assertNotIn('devoid',b.cards)
                self.assertEqual('foreign_golem' in b.cards,mode=='foreign_illegal')
                if mode=='foreign_illegal':self.assertEqual(b.cards['foreign_golem'][1],1-seat)
                self.assertEqual(b.cards['ally'][0],m.WURM)
                self.assertFalse(any(s[0]=='probe_activation_target' for s in b.steps))
                self.assertTrue(any(s[:2]==('require_can_activate','grant') and s[5]==0 for s in b.steps))
        b=m.Board(self.rows['Sarkhan the Mad'],'sac_own',1,self.rows,self.oracle);b.run()
        self.assertEqual(b.cards['ally'][0],m.BEAR)
        self.assertEqual(b.cards['sacrifice'][0],m.MYR)
        self.assertTrue(any(s[:2]==('choose_target','sacrifice') for s in b.steps))
        self.assertEqual(b.cards['sacrifice'][2],m.GRAVE)

    def test_no_synthetic_mechanic_operations(self):
        self.assertEqual(set(m.MODES),{p['registry']['csvid'] for p in m.profiles()['sources'].values()})
        self.assertNotIn('set_counter',m.OPS)
        self.assertNotIn('set_power',m.OPS)
        self.assertNotIn(m.TOKEN,m.profiles()['sources'])

    def test_new_paid_costs_and_whole_rider_boundaries(self):
        for cid in set(m.MODES)-m.PILOT_IDS:
            name=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==cid)
            for mode in m.MODES[cid]:
                for seat in (0,1):
                    b=m.Board(self.rows[name],mode,seat,self.rows,self.oracle);b.run()
                    self.assertTrue(any(s[:2]==('cast','source') and s[5]==1 for s in b.steps))
                    self.assertTrue(any(s[0]=='set_mana' for s in b.steps))
                    self.assertTrue(all(s[5]==0 for s in b.steps if s[0]=='untap_step'))
                    if cid==m.KILNMOUTH:
                        cast=next(i for i,s in enumerate(b.steps) if s[:2]==('cast','source'))
                        after=b.steps[cast+1:]
                        self.assertEqual(sum(s[0]=='choose_dialog' for s in after),1 if seat==0 else 0)
                        self.assertTrue(any(s[:2]==('assert_card','source') and s[3]=='plus1_counters' for s in b.steps))
                    if cid==m.TIBALT and mode=='hand_damage':
                        choices=[i for i,s in enumerate(b.steps) if s[0]=='choose_activation_mode']
                        self.assertEqual(len(choices),3)
                        self.assertEqual(sum(s[0]=='advance_turn' for s in b.steps[choices[-2]:choices[-1]]),2)
                    if cid==m.BENBEN and mode in ('mixed_mountains','replay'):
                        self.assertTrue(any(s[:2]==('cast','tap_spell') for s in b.steps))
                        self.assertFalse(any(s[:2]==('activate','mountain') for s in b.steps))
                    if cid==m.SLING and mode in ('attacker','blocker','replay'):
                        self.assertTrue(any(s[:2]==('choose_target','cost_creature') for s in b.steps))
                    if cid in (m.SUPPLICANT,m.FIERY) and mode!='wrong_color':
                        self.assertEqual(sum(s[:2]==('choose_target','fodder') for s in b.steps),(2 if mode=='replay' else 1) if seat==0 else 0)
                    if mode=='replay':
                        cut=next(i for i,s in enumerate(b.steps) if s[0]=='capture')+1
                        end=next(i for i,s in enumerate(b.steps) if s[0]=='record_state')
                        restored=next(i for i,s in enumerate(b.steps) if s[0]=='restore')
                        self.assertEqual(b.steps[cut:end],b.steps[restored+1:-1])

    def test_native_fixture_boundaries(self):
        for seat in (0,1):
            b=m.Board(self.rows['Tibalt, the Fiend-Blooded'],'mass_control',seat,self.rows,self.oracle);b.run()
            self.assertEqual(b.entities['enemy']['sick'],1)
            self.assertEqual(b.entities['fresh_enemy']['sick'],1)
            for card in ('Goblin Tinkerer','Viashino Heretic'):
                b=m.Board(self.rows[card],'zero_value',seat,self.rows,self.oracle);b.run()
                self.assertIn('Indestructible',self.oracle[b.cards['artifact'][0]]['keywords'])
                self.assertEqual(b.cards['artifact'][2],m.FIELD)
            for mode in ('mixed_mountains','replay'):
                b=m.Board(self.rows['Ben-Ben, Akki Hermit'],mode,seat,self.rows,self.oracle);b.run()
                self.assertEqual(b.cards['nonbasic_mountain'][0],'Badlands')
            b=m.Board(self.rows['Unerring Sling'],'blocker',seat,self.rows,self.oracle);b.run()
            blocked=next(i for i,s in enumerate(b.steps) if s[0]=='block')
            advance=next(i for i,s in enumerate(b.steps) if s[0]=='advance_combat')
            activate=next(i for i,s in enumerate(b.steps) if s[:2]==('activate','source'))
            damage=next(i for i,s in enumerate(b.steps) if s[0]=='combat_damage')
            self.assertLess(blocked,advance);self.assertLess(advance,activate);self.assertLess(activate,damage)

if __name__=='__main__':unittest.main()
