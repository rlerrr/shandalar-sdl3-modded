"""Focused model/pin/lifecycle regressions for the private eight-card pilot."""
import copy,json,unittest
from pathlib import Path
import attack_block_value_riders_recipes as m
from generate_cases import registry

class TestCombatValuePilot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root=next(p for p in Path(__file__).resolve().parents if (p/'src/magic/tests/duel/data/oracle.json').is_file())
        cls.oracle=json.loads((root/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards']
        cls.rows={r['name']:r for r in registry() if r['kind']!='internal'}
    def board(self,c,mode,p=0):
        name=next(n for n,x in m.profiles()['sources'].items() if x['registry']['csvid']==c)
        b=m.Board(self.rows[name],mode,p,self.rows,self.oracle);b.run();return b
    def test_whole_records_and_grammar_fail_closed(self):
        m.validate_witnesses(self.oracle,self.rows);self.assertEqual(len(m.profiles()['sources']),37)
        for name,pin in m.profiles()['sources'].items():
            c=pin['registry']['csvid'];shape=m.classify(self.oracle[name],c);self.assertGreater(len(m.variants(shape)),0)
            for field in ('oracle_text','mana_cost','type_line'):
                changed=copy.deepcopy(self.oracle[name]);changed[field]+=' changed'
                with self.assertRaises(ValueError):m.classify(changed,c)
    def test_all_models_have_paid_source_and_complete_combat(self):
        count=0
        for c,modes in {c:m.MODES[c] for c in m.PILOT_IDS}.items():
            for mode in modes:
                for seat in (0,1):
                    b=self.board(c,mode,seat);count+=1
                    casts=[s for s in b.steps if s[0]=='cast' and s[1]=='source'];self.assertEqual(len(casts),1)
                    self.assertEqual(casts[0][5],int(mode!='short_mana'))
                    self.assertFalse(any(s[0] in ('set_life','ai_turns') for s in b.steps))
                    phase=None
                    for s in b.steps:
                        if s[0]=='begin_attackers':self.assertIsNone(phase);phase='attack'
                        elif s[0]=='finish_attackers':self.assertEqual(phase,'attack');phase='before_blocks'
                        elif s[0]=='begin_blockers':self.assertEqual(phase,'before_blocks');phase='blocks'
                        elif s[0]=='advance_combat':self.assertEqual(phase,'blocks');phase='damage_ready'
                        elif s[0]=='combat_damage':self.assertEqual(phase,'damage_ready');phase='damage'
                        elif s[0]=='end_combat':self.assertEqual(phase,'damage');phase=None
                        elif s[0]=='assert_card' and s[3]=='blocked':self.assertIn(phase,('damage_ready','damage'))
                    self.assertIsNone(phase)
                    if mode=='replay':self.assertEqual(sum(s[0]=='capture' for s in b.steps),1);self.assertEqual(sum(s[0]=='restore' for s in b.steps),1)
        self.assertEqual(count,128)
    def test_optional_queues_and_exact_library_prefix(self):
        for p in (0,1):
            b=self.board(m.MOTH,'decline',p);dialog=next(i for i,s in enumerate(b.steps) if s[0]=='choose_dialog');advance=next(i for i,s in enumerate(b.steps) if s[0]=='advance_combat');self.assertLess(dialog,advance);self.assertEqual(b.life[p],20)
            for mode,draws in (('one',2),('two',4),('decline',0),('reequip',2),('unequipped',0)):
                b=self.board(m.LENS,mode,p);self.assertEqual(sum(z==m.HAND and n in m.DECK for n,who,z in b.cards.values() if who==p),draws)
                self.assertEqual(b.deck,[f'deck{i}' for i in range(draws,16)])
                self.assertEqual(sum(s[0]=='activate' and s[1]=='source' for s in b.steps),0 if mode=='unequipped' else 2 if mode=='reequip' else 1)
    def test_permanent_counter_and_end_combat_exchange_boundary(self):
        for p in (0,1):
            b=self.board(m.SPIDER,'flyer',p);end=next(i for i,s in enumerate(b.steps) if s[0]=='end_combat')
            before=[s[5] for s in b.steps[:end] if s[0]=='assert_counter' and s[1]=='source'];after=[s[5] for s in b.steps[end:] if s[0]=='assert_counter' and s[1]=='source'];self.assertEqual(before[-1],0);self.assertEqual(after[0],1)
            self.assertEqual(b.entities['source']['power'],2)
            b=self.board(m.MASTER,'exchange',p);end=next(i for i,s in enumerate(b.steps) if s[0]=='end_combat');clean=next(i for i,s in enumerate(b.steps) if s[0]=='cleanup')
            observed=[s[5] for s in b.steps[end:clean] if s[0]=='assert_card' and s[1]=='source' and s[3]=='power'];self.assertEqual(observed,[0])
            b=self.board(m.SPIDER,'two_combats',p);self.assertEqual(b.counters['source'],2)
    def test_real_haste_and_double_strike_combat_receipts(self):
        for p in (0,1):
            b=self.board(m.WARCALLER,'fresh_source',p);self.assertTrue(any(s[0]=='attack' and s[1]=='source' and s[5]==1 for s in b.steps));self.assertEqual(b.life[1-p],16)
            b=self.board(m.WARCALLER,'non_minotaur',p);self.assertTrue(any(s[0]=='attack' and s[1]=='ally' and s[5]==0 for s in b.steps))
            b=self.board(m.RAFIQ,'solo_ally',p);self.assertEqual(b.life[1-p],14);self.assertEqual(b.entities['ally']['power'],2)
            b=self.board(m.RAFIQ,'two',p);self.assertEqual(b.life[1-p],15)

    def test_haste_observer_and_exchange_modifier_layers(self):
        for p in (0,1):
            b=self.board(m.WARCALLER,'fresh_ally',p)
            self.assertIn('source',b.fresh);self.assertIn('minotaur',b.fresh)
            self.assertEqual(b.entities['source']['sick'],0);self.assertEqual(b.entities['minotaur']['sick'],0)
            b=self.board(m.WARCALLER,'source_removed',p);self.assertIn('minotaur',b.fresh);self.assertEqual(b.entities['minotaur']['sick'],1)
            b=self.board(m.MASTER,'end_combat',p);end=next(i for i,s in enumerate(b.steps) if s[0]=='end_combat');clean=next(i for i,s in enumerate(b.steps) if s[0]=='cleanup')
            powers=[s[5] for s in b.steps[:end] if s[0]=='assert_card' and s[1]=='enemy' and s[3]=='power'];self.assertEqual(powers[-1],3)
            self.assertEqual(b.cards['source'][2],m.GRAVE)
            self.assertEqual([s[5] for s in b.steps[end:clean] if s[0]=='assert_card' and s[1]=='enemy' and s[3]=='power'],[5])
            b=self.board(m.MASTER,'own_power_changed',p);self.assertEqual(b.cards['enemy'][2],m.GRAVE)

    def test_all_followers_paid_whole_combat_and_no_synthetic_history(self):
        count=0
        for cid in m.FOLLOW_MODES:
            name=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==cid)
            for variant in m.variants(m.classify(self.oracle[name],cid)):
                mode,p=variant.rsplit('_',1);p=int(p);b=self.board(cid,mode,p);count+=1
                self.assertEqual(len({r for r,who,z,i,f in b.setup}),len(b.setup))
                source=[s for s in b.steps if s[0]=='cast' and s[1]=='source'];self.assertEqual(len(source),1);self.assertEqual(source[0][5],int(mode!='short_mana'))
                self.assertFalse(any(s[0] in ('set_life','ai_turns') for s in b.steps))
                if cid!=m.HEIR:self.assertFalse(any(s[0]=='activate' and s[1]=='source' for s in b.steps))
                phase=None
                for s in b.steps:
                    if s[0]=='begin_attackers':self.assertIsNone(phase);phase='attack'
                    elif s[0]=='finish_attackers':self.assertEqual(phase,'attack');phase='before_blocks'
                    elif s[0]=='begin_blockers':self.assertEqual(phase,'before_blocks');phase='block'
                    elif s[0]=='advance_combat':self.assertEqual(phase,'block');phase='ready'
                    elif s[0]=='combat_damage':self.assertEqual(phase,'ready');phase='damage'
                    elif s[0]=='end_combat':self.assertEqual(phase,'damage');phase=None
                self.assertIsNone(phase)
        self.assertEqual(count,sum(len(m.variants(m.classify(self.oracle[n],p['registry']['csvid']))) for n,p in m.profiles()['sources'].items() if p['registry']['csvid'] not in m.PILOT_IDS))
    def test_new_rider_receipts_are_independent_and_complete(self):
        for p in (0,1):
            b=self.board(m.LAIR,'two',p);self.assertEqual(b.cards['enemy1'][2],m.HAND);self.assertEqual(b.cards['enemy0'][2],m.GRAVE);self.assertEqual(b.cards['source'][2],m.FIELD);self.assertEqual(b.entities['source']['damage'],0)
            self.assertTrue(any(s[0]=='assert_card' and s[1]=='source' and s[3]=='blocking_count' and s[5]==2 for s in b.steps))
            b=self.board(m.GLEAM,'two_combats',p);self.assertEqual(b.counters['ally'],2);self.assertEqual(b.entities['ally']['power'],4)
            b=self.board(m.ANIMOSITY,'changeling',p);begin=next(i for i,s in enumerate(b.steps) if s[0]=='finish_attackers');end=next(i for i,s in enumerate(b.steps) if s[0]=='cleanup')
            for ref,want in (('ally',3),('goblin',2),('changeling',3)):
                self.assertTrue(any(s[0]=='assert_card' and s[1]==ref and s[3]=='power' and s[5]==want for s in b.steps[begin:end]))
            b=self.board(m.CHIEFTAIN,'other_indestructible',p);self.assertEqual(b.cards['ally'][2],m.GRAVE);self.assertEqual(b.cards['after_murder'][2],m.GRAVE)
            self.assertTrue(any(s[0]=='assert_card' and s[1]=='ally' and s[3]=='damage' and s[5]==2 for s in b.steps))
            b=self.board(m.PATH,'recover',p);self.assertEqual(b.life[p],20);self.assertEqual(b.entities['ally']['power'],3)
            self.assertFalse('decline_1' in m.variants(m.classify(self.oracle['Perimeter Captain'],m.CAPTAIN)))

    def test_heir_no_unoffered_menu_and_actual_pending_may_response(self):
        for p in (0,1):
            for mode in ('blocked','decline','replay'):
                b=self.board(m.HEIR,mode,p)
                self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps))
                queries=[s for s in b.steps if s[0]=='require_can_activate' and s[1]=='source']
                self.assertEqual(len(queries),0 if mode=='decline' else 2 if mode=='replay' else 1)
                self.assertTrue(all(s[5]==1 for s in queries))
                actions=[i for i,s in enumerate(b.steps) if s[0]=='activate' and s[1]=='source']
                self.assertEqual(len(actions),len(queries))
                if actions:self.assertLess(next(i for i,s in enumerate(b.steps) if s[0]=='advance_combat'),actions[0])
                self.assertEqual(sum(z==m.HAND for n,who,z in b.cards.values() if who==p),0 if mode=='decline' else 3)

    def test_unsettled_damage_window_and_legal_departed_source_attacks(self):
        for p in (0,1):
            for cid in (m.STRAIN,m.HEAT):
                b=self.board(cid,'one',p);damage=next(i for i,s in enumerate(b.steps) if s[0]=='combat_damage')
                early=[s[5] for s in b.steps[:damage] if s[0]=='assert_life' and s[4]==1-p];late=[s[5] for s in b.steps[damage:] if s[0]=='assert_life' and s[4]==1-p]
                self.assertEqual(early[-1],20);self.assertTrue(late and all(x==19 for x in late))
                self.assertTrue(any(s[0]=='bind_internal_effect' and s[5]==901 for s in b.steps[:damage]))
                self.assertTrue(any(s[0]=='assert_card' and s[1]=='pending_damage' and s[3]=='in_play' and s[5]==0 for s in b.steps[damage:]))
                self.assertFalse(any(csvid==901 for ref,who,z,csvid,flags in b.setup))
                b=self.board(cid,'two',p);self.assertEqual(b.life[1-p],18);self.assertFalse(any(s[0]=='bind_internal_effect' for s in b.steps))
            for cid,attackers in ((m.AGRUS,{'red','white'}),(m.STONEBROW,{'ally'})):
                b=self.board(cid,'source_removed',p);self.assertEqual(b.cards['source'][2],m.HAND)
                self.assertEqual({s[1] for s in b.steps if s[0]=='attack'},attackers)

if __name__=='__main__':unittest.main()
