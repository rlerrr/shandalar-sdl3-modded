"""Meaningful identity and input/lifecycle guards for activated damage."""
import copy
import json
import unittest
from pathlib import Path
from generate_cases import registry
import activated_damage_tap_costs_recipes as m

class ActivatedDamageTapCostsGuards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows={r['name']:r for r in registry() if r['kind']!='internal'}
        cls.oracle=json.loads(Path(m.__file__).with_name('data').joinpath('oracle.json').read_bytes())['cards']

    def test_whole_records_and_distinct_primary_identity(self):
        self.assertEqual(len(m.profiles()['sources']),36)
        m.validate_witnesses(self.oracle,self.rows)
        for name,pin in m.profiles()['sources'].items():
            record=copy.deepcopy(pin['oracle']);record['oracle_text']+='\nChanged clause.'
            with self.assertRaises(ValueError):m.classify(record,pin['registry']['csvid'])
        self.assertNotIn(m.TOKEN,m.profiles()['sources'])

    def test_real_sources_complete_combat_and_hand_costs(self):
        total=0
        for name,pin in m.profiles()['sources'].items():
            cid=pin['registry']['csvid'];shape=m.classify(pin['oracle'],cid)
            for variant in m.variants(shape):
                mode,seat=variant.rsplit('_',1);seat=int(seat)
                b=(m.FollowBoard if cid in m.FOLLOW_MODES else m.Board)(self.rows[name],mode,seat,self.rows,self.oracle);b.run()
                self.assertEqual(b.setup[0][:3],('source',seat,m.HAND))
                self.assertTrue(all(flags==0 for _,_,_,_,flags in b.setup))
                combat=[]
                for s in b.steps:
                    if s[0]=='begin_required_attackers':combat=['begin_attackers']
                    elif s[0] in ('begin_attackers','finish_attackers','begin_blockers','advance_combat','combat_damage','end_combat'):combat.append(s[0])
                    if s[0]=='end_combat':
                        self.assertEqual(combat,['begin_attackers','finish_attackers','begin_blockers','advance_combat','combat_damage','end_combat'],(name,variant));combat=[]
                self.assertFalse(combat,(name,variant))
                if mode.startswith('channel_'):
                    self.assertFalse(any(s[:2]==('cast','source') for s in b.steps))
                    self.assertTrue(any(s[:2]==('activate_hand','source') and s[5]==1 for s in b.steps))
                else:self.assertTrue(any(s[:2]==('cast','source') and s[5]==1 for s in b.steps))
                if cid==m.KEEPER and mode=='life_changes':
                    self.assertTrue(any(s[:2]==('cast','life_spell') for s in b.steps))
                    self.assertFalse(any(s[0]=='choose_player' for s in b.steps))
                if cid==m.SEER and mode=='auto_none':self.assertFalse(any(r.startswith('red_') for r in b.cards))
                if cid==m.SEA and mode=='blocker':
                    end=next(i for i,s in enumerate(b.steps) if s[0]=='end_combat')
                    self.assertTrue(any(s[:2]==('assert_card','enemy') and s[3]=='damage' and s[5]==5 for s in b.steps[end:]))
                total+=1
        self.assertEqual(total,443)

    def test_source_cost_and_printed_mode_boundaries(self):
        self.assertEqual(m.HUMAN_ONLY,{(m.SEER,'manual_decline')})
        for cid in (m.NIGHT,m.THORN,m.SHADOW,m.TURRET,m.HUNTER):
            self.assertGreaterEqual(len(m.ALL_MODES[cid]),6)
        self.assertIn('next_untap',m.ALL_MODES[m.SNIPER])
        self.assertIn('shaman_return',m.ALL_MODES[m.CRAFTER])
        self.assertIn('first_strike',m.ALL_MODES[m.ZADA])
        self.assertEqual(m.operation(('untap_step','','','',1,1,0,0,0)),{'op':'untap_step','player':1})


    def test_calibrated_hand_menu_and_pending_stack(self):
        for name,pin in m.profiles()['sources'].items():
            cid=pin['registry']['csvid']
            if cid not in (m.ARASHI,m.JIWARI,m.RAIDER,m.HUNTER):continue
            for variant in m.variants(m.classify(pin['oracle'],cid)):
                mode,seat=variant.rsplit('_',1);seat=int(seat)
                if not mode.startswith('channel_') and not (cid==m.HUNTER and mode in ('pending_damage','bounce_foreign')):continue
                b=m.FollowBoard(self.rows[name],mode,seat,self.rows,self.oracle);b.run()
                if mode.startswith('channel_'):
                    i=next(i for i,s in enumerate(b.steps) if s[0]=='activate_hand')
                    choices=[s for s in b.steps[:i] if s[0] in ('choose_dialog','choose_x','choose_target')]
                    self.assertEqual(choices[0][0],'choose_dialog');self.assertEqual(choices[0][4:6],(seat,1))
                elif mode=='pending_damage':
                    i=next(i for i,s in enumerate(b.steps) if s[:2]==('activate','source'))
                    end=next(j for j in range(i+1,len(b.steps)) if b.steps[j][0]=='resolve')
                    self.assertTrue(all(s[5]==1 for s in b.steps[i:end] if s[0]=='assert_stack'))
                elif seat==1:
                    i=next(i for i,s in enumerate(b.steps) if s[:2]==('cast','source'))
                    self.assertTrue(any(s[0]=='set_life' and s[4:6]==(1,12) for s in b.steps[:i]))

if __name__=='__main__':unittest.main()
