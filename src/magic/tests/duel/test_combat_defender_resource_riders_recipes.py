"""Independent fixture, paid-action and whole-Oracle pilot invariants."""
import copy,json,unittest
from pathlib import Path
import combat_defender_resource_riders_recipes as m
from generate_cases import registry
class TestCombatDefenderResourceRiders(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root=next(p for p in Path(__file__).resolve().parents if (p/'src/magic/tests/duel/data/oracle.json').is_file())
        cls.oracle=json.loads((root/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];cls.rows={r['name']:r for r in registry() if r['kind']!='internal'}
    def board(self,c,mode,p=0):
        n=next(n for n,x in m.profiles()['sources'].items() if x['registry']['csvid']==c);b=m.Board(self.rows[n],mode,p,self.rows,self.oracle);b.run();return b
    def test_complete_whole_oracle_registry(self):
        m.validate_witnesses(self.oracle,self.rows);self.assertEqual(len(m.profiles()['sources']),13)
        for n,x in m.profiles()['sources'].items():
            for k in ('oracle_text','mana_cost','type_line'):
                r=copy.deepcopy(x['oracle']);r[k]+=' changed'
                with self.assertRaises(ValueError):m.classify(r,x['registry']['csvid'])
    def test_all_cases_real_payment_phases_replay_no_synthetic_state(self):
        count=0
        for n,x in m.profiles()['sources'].items():
            c=x['registry']['csvid']
            if c not in m.PILOT_MODES:continue
            for v in m.variants(m.classify(self.oracle[n],c)):
                mode,p=v.rsplit('_',1);b=self.board(c,mode,int(p));count+=1;phase=None
                self.assertTrue(all(s[4]==0 for s in b.setup));self.assertFalse(any(s['op'] in ('set_life','ai_turns','set_counter') for s in b.steps))
                self.assertEqual([s['value'] for s in b.steps if s['op']=='cast' and s['ref']=='source'][0],int(mode!='short_mana'))
                for s in b.steps:
                    op=s['op']
                    if op in ('begin_attackers','begin_required_attackers'):self.assertIsNone(phase);phase='attack'
                    elif op=='finish_attackers':self.assertEqual(phase,'attack');phase='declared'
                    elif op=='begin_blockers':self.assertEqual(phase,'declared');phase='block'
                    elif op=='advance_combat':self.assertEqual(phase,'block');phase='ready'
                    elif op=='combat_damage':self.assertEqual(phase,'ready');phase='damage'
                    elif op=='end_combat':self.assertEqual(phase,'damage');phase=None
                    elif op=='assert_card' and s['property']=='blocked':self.assertIn(phase,('ready','damage'))
                self.assertIsNone(phase)
                if mode=='replay':self.assertEqual(sum(s['op']=='restore' for s in b.steps),1);self.assertEqual(sum(s['op']=='ai_roundtrip' for s in b.steps),1)
        self.assertEqual(count,135)
    def test_meglonoth_power_recipient_and_vigilance_trample(self):
        for p in (0,1):
            b=self.board(m.MEGLONOTH,'blocking',p);self.assertEqual(b.life[1-p],14);self.assertEqual(b.cards['enemy'][2],m.GRAVE)
            b=self.board(m.MEGLONOTH,'power_changed',p);self.assertEqual(b.life[1-p],11);self.assertTrue(any(s['op']=='cast' and s['ref']=='grow' for s in b.steps))
            b=self.board(m.MEGLONOTH,'trample',p);self.assertEqual(b.life[1-p],19);self.assertEqual(b.entities['source']['tapped'],0)
            b=self.board(m.MEGLONOTH,'other_block',p);self.assertEqual(b.life[1-p],20)
            b=self.board(m.MEGLONOTH,'source_removed',p);self.assertEqual(b.cards['source'][2],m.HAND);self.assertEqual(b.life[1-p],14)
    def test_lorthos_real_eight_payment_target_cap_and_source_independent_locks(self):
        for p in (0,1):
            b=self.board(m.LORTHOS,'eight',p);self.assertEqual(len(b.targets),8);self.assertEqual(len(set(b.targets)),8);self.assertFalse(any(b.locks.values()))
            ready=next(i for i,s in enumerate(b.steps) if s['op']=='finish_attackers');choices=[s for s in b.steps[:ready] if s['op']=='choose_target'];self.assertEqual(len(choices),8)
            self.assertFalse(any(s['op']=='choose_done_target' for s in b.steps))
            b=self.board(m.LORTHOS,'zero',p);self.assertEqual(b.targets,[]);self.assertTrue(any(s['op']=='choose_done_target' for s in b.steps));self.assertEqual(b.pools[p],list(m.ZERO))
            b=self.board(m.LORTHOS,'source_removed',p);self.assertEqual(b.cards['source'][2],m.HAND)
            for r in ('ally','foe_land'):
                taps=[s['value'] for s in b.steps if s['op']=='assert_card' and s['ref']==r and s['property']=='tapped'];self.assertIn(1,taps);self.assertEqual(taps[-1],0)
    def test_forest_type_exact_order_and_optional_draw_per_attacker(self):
        for p in (0,1):
            b=self.board(m.WOODS,'two',p);self.assertEqual(b.attackers,[]);self.assertEqual(b.life[p],20);self.assertEqual([b.cards[r][0] for r in b.deck],['Island','Mountain','Forest','Taiga'])
            b=self.board(m.WOODS,'nonbasic',p);self.assertEqual(b.life[p],20);self.assertIn('Forest',self.oracle['Taiga']['type_line'])
            b=self.board(m.WOODS,'nonforest',p);self.assertEqual(b.life[p],18)
            b=self.board(m.ISPERIA,'two',p);self.assertEqual(sum(z==m.HAND and who==p for n,who,z in b.cards.values()),2);self.assertEqual(len(b.deck),2)
        b=self.board(m.ISPERIA,'decline',0);self.assertEqual(len(b.deck),4);self.assertFalse(any(s['op']=='choose_trigger_source' for s in b.steps))
    def test_permanent_guardian_change_and_real_reentry_reset(self):
        for p in (0,1):
            b=self.board(m.GUARDIAN,'unlock',p);self.assertTrue(b.unlocked);self.assertEqual(b.life[1-p],18);self.assertTrue(any(s['op']=='attack' and s['ref']=='source' and s['value']==1 for s in b.steps))
            untap=next(i for i,s in enumerate(b.steps) if s['op']=='cast' and s['ref']=='untap_spell');blocking=next(i for i,s in enumerate(b.steps[untap:],untap) if s['op']=='block' and s['ref']=='enemy');self.assertLess(untap,blocking)
            self.assertTrue(any(s==dict(op='choose_dialog',player=1-p,value=1) for s in b.steps[untap:blocking]))
            b=self.board(m.GUARDIAN,'source_return',p);self.assertFalse(b.unlocked);self.assertEqual(sum(s['op']=='cast' and s['ref']=='source' for s in b.steps),2)
            b=self.board(m.GUARDIAN,'defender',p);self.assertEqual(b.entities['source']['sick'],0);self.assertTrue(any(s['op']=='attack' and s['ref']=='source' and s['value']==0 for s in b.steps))
    def test_anafenza_counter_owner_replacement_and_real_mill(self):
        for p in (0,1):
            b=self.board(m.ANAFENZA,'attack_tapped',p);self.assertEqual(b.counter['ally'],1);self.assertEqual(b.stats('ally'),(3,3))
            b=self.board(m.ANAFENZA,'no_other_tapped',p);self.assertFalse(b.counter)
            b=self.board(m.ANAFENZA,'borrowed_death',p);self.assertEqual(b.owners['enemy'],1-p);self.assertEqual(b.cards['enemy'][2],m.EXILE);self.assertEqual(b.cards['borrow'][2],m.GRAVE)
            b=self.board(m.ANAFENZA,'own_death',p);self.assertEqual(b.cards['ally'][2],m.GRAVE)
            b=self.board(m.ANAFENZA,'mill_creature',p);self.assertEqual(b.cards['top'][2],m.EXILE);self.assertEqual(b.cards['next'][2],m.GRAVE);self.assertTrue(any(s['op']=='activate' and s['ref']=='miller' for s in b.steps))
            b=self.board(m.ANAFENZA,'source_removed',p);self.assertEqual(b.cards['enemy'][2],m.GRAVE)
    def test_real_crown_owner_return_and_required_attack_counter_scope(self):
        for p in (0,1):
            b=self.board(m.CROWN,'transfer',p);self.assertEqual(b.cards['source'][2],m.HAND);self.assertEqual(b.cards['source'][1],p);self.assertEqual(b.life[1-p],16);self.assertEqual(b.life[p],18)
            b=self.board(m.CROWN,'owner_forbidden',p);self.assertTrue(any(s['op']=='can_activate' and s['ref']=='source' and s['value']==1 for s in b.steps));self.assertEqual(b.cards['source'][1],p)
            for mode in ('transfer','owner_forbidden','replay'):
                b=self.board(m.CROWN,mode,p);self.assertFalse(any(s['op']=='choose_player' for s in b.steps));self.assertTrue(any(s['op']=='activate' and s['ref']=='source' and s['value']==1 for s in b.steps))
            b=self.board(m.THANTIS,'opponent_two',p);self.assertEqual(b.counter['source'],2);self.assertEqual(b.stats('source'),(7,7))
            b=self.board(m.THANTIS,'own_vigilance',p);self.assertEqual(b.entities['source']['tapped'],0);self.assertEqual(b.life[1-p],10)
            b=self.board(m.THANTIS,'required_exclusions',p);self.assertTrue(any(s['op']=='begin_required_attackers' for s in b.steps));self.assertTrue(any(s['op']=='can_finish_attackers' and s['value']==0 for s in b.steps))

    def follow(self,c,mode,p=0):
        n=next(n for n,x in m.profiles()['sources'].items() if x['registry']['csvid']==c);b=m.FollowBoard(self.rows[n],mode,p,self.rows,self.oracle);b.run();return b
    def test_followers_real_paid_entry_complete_combat_and_exact_scope(self):
        count=0
        for c,modes in m.FOLLOW_MODES.items():
            for mode in modes:
                for p in (0,1):
                    b=self.follow(c,mode,p);count+=1;phase=None
                    self.assertTrue(all(s[4]==0 for s in b.setup));self.assertFalse(any(s['op'] in ('set_life','ai_turns','set_counter') for s in b.steps))
                    self.assertEqual([s['value'] for s in b.steps if s['op']=='cast' and s['ref']=='source'],[int(mode!='short_mana')])
                    for s in b.steps:
                        op=s['op']
                        if op=='begin_attackers':self.assertIsNone(phase);phase='attack'
                        elif op=='finish_attackers':self.assertEqual(phase,'attack');phase='declared'
                        elif op=='begin_blockers':self.assertEqual(phase,'declared');phase='block'
                        elif op=='advance_combat':self.assertEqual(phase,'block');phase='ready'
                        elif op=='combat_damage':self.assertEqual(phase,'ready');phase='damage'
                        elif op=='end_combat':self.assertEqual(phase,'damage');phase=None
                    self.assertIsNone(phase)
        self.assertEqual(count,80)
    def test_life_loss_is_distinct_from_real_combat_prevention(self):
        for p in (0,1):
            b=self.follow(m.BLOOD,'two',p);self.assertEqual(b.life[p],15);self.assertEqual(b.life[1-p],18)
            b=self.follow(m.BLOOD,'fogged',p);self.assertEqual(b.life[p],20);self.assertEqual(b.life[1-p],19);self.assertEqual(b.cards['fog'][2],m.GRAVE);self.assertEqual(b.pools[p],list(m.ZERO))
            b=self.follow(m.BLOOD,'creature_removed',p);self.assertEqual(b.cards['enemy'][2],m.HAND);self.assertEqual(b.life[p],20);self.assertEqual(b.life[1-p],19)
            b=self.follow(m.BLOOD,'own_attack',p);self.assertEqual(b.life[p],20);self.assertEqual(b.life[1-p],18)
    def test_dragon_earns_threshold_and_loses_real_counters(self):
        for p in (0,1):
            b=self.follow(m.DRAGON,'four_then_five',p);self.assertEqual(b.counter['source'],5);self.assertEqual(b.stats('source'),(8,8));self.assertEqual(b.life[1-p],12)
            values=[s['value'] for s in b.steps if s['op']=='assert_counter' and s['ref']=='source'];self.assertIn(4,values);self.assertIn(5,values)
            self.assertTrue(any(s['op']=='attack' and s['ref']=='source' and s['value']==0 for s in b.steps))
            b=self.follow(m.DRAGON,'flying',p);self.assertTrue(any(s==dict(op='block',ref='source',other='enemy',value=1) for s in b.steps));self.assertTrue(any(s==dict(op='block',ref='ground_wall',other='source',value=0) for s in b.steps))
            b=self.follow(m.DRAGON,'counter_removed',p);self.assertEqual(b.counter['source'],0);self.assertEqual(b.cards['hexmage'][2],m.GRAVE);self.assertEqual(b.stats('source'),(3,3))
            act=next(i for i,s in enumerate(b.steps) if s['op']=='activate' and s['ref']=='hexmage');end=max(i for i,s in enumerate(b.steps[:act]) if s['op']=='end_combat');self.assertFalse(any(s['op']=='cleanup' for s in b.steps[end:act]))
    def test_typed_optional_destroy_and_temporary_attack_scope(self):
        for p in (0,1):
            for mode in ('artifact','enchantment'):
                b=self.follow(m.RUST,mode,p);self.assertEqual(b.cards['victim'][2],m.GRAVE)
            for mode in ('decline','no_target','unblocked','other_attacker'):
                b=self.follow(m.RUST,mode,p);self.assertEqual(b.cards['victim'][2],m.FIELD)
            b=self.follow(m.RUST,'decline',p);self.assertTrue(any(s['op']=='choose_optional_target' for s in b.steps));self.assertTrue(any(s['op']=='assert_forced_target_choices' and s['value']==0 for s in b.steps))
            b=self.follow(m.GAHIJI,'group',p);self.assertEqual(b.life[1-p],10);self.assertEqual(b.stats('source'),(4,4));self.assertEqual(b.stats('ally'),(2,2))
            b=self.follow(m.GAHIJI,'expiry',p);self.assertEqual(b.cards['source'][2],m.HAND);self.assertEqual(b.life[1-p],14)
            b=self.follow(m.GAHIJI,'opposing_attack',p);self.assertEqual(b.life[p],18)
    def test_watcher_once_per_declaration_and_source_departure(self):
        for p in (0,1):
            b=self.follow(m.WATCH,'two',p);self.assertEqual(len(b.deck),2);self.assertEqual(sum(z==m.HAND and who==p for n,who,z in b.cards.values()),1)
            b=self.follow(m.WATCH,'repeat',p);self.assertEqual(len(b.deck),1);self.assertEqual(b.life[p],16)
            b=self.follow(m.WATCH,'source_removed',p);self.assertEqual(b.cards['source'][2],m.HAND);self.assertEqual(len(b.deck),2)
            b=self.follow(m.WATCH,'own_attack',p);self.assertEqual(len(b.deck),3)
