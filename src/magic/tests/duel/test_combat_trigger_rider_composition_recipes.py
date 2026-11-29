"""Focused independent whole-card and legal combat fixture invariants."""
import copy,json,unittest
from pathlib import Path
import combat_trigger_rider_composition_recipes as m
from generate_cases import registry

class TestCombatTriggerRiderComposition(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root=next(p for p in Path(__file__).resolve().parents if (p/'src/magic/tests/duel/data/oracle.json').is_file())
        cls.oracle=json.loads((root/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];cls.rows={r['name']:r for r in registry() if r['kind']!='internal'}
    def board(self,c,mode,p=0):
        n=next(n for n,x in m.profiles()['sources'].items() if x['registry']['csvid']==c)
        b=m.Board(self.rows[n],mode,p,self.rows,self.oracle);b.run();return b
    def test_whole_oracle_registry_and_producer_pins(self):
        m.validate_witnesses(self.oracle,self.rows);self.assertEqual(len(m.profiles()['sources']),30)
        for n,x in m.profiles()['sources'].items():
            for k in ('oracle_text','mana_cost','type_line'):
                r=copy.deepcopy(x['oracle']);r[k]+=' changed'
                with self.assertRaises(ValueError):m.classify(r,x['registry']['csvid'])
        t=m.profiles()['native_tokens']['Cat Soldier'];self.assertNotIn('oracle',t);self.assertEqual(t['derived_expectations']['color'],32)
    def test_complete_combat_paid_entry_and_replay_all_variants(self):
        count=0
        for c,modes in m.PILOT_MODES.items():
            for mode in modes:
                for p in (0,1):
                    b=self.board(c,mode,p);count+=1;phase=None
                    self.assertTrue(all(s[4]==0 for s in b.setup));self.assertNotIn(18706,[s[3] for s in b.setup])
                    self.assertFalse(any(s['op'] in ('set_life','ai_turns','set_counter') for s in b.steps))
                    self.assertEqual([s['value'] for s in b.steps if s['op']=='cast' and s['ref']=='source'][0],int(mode!='short_mana'))
                    for s in b.steps:
                        op=s['op']
                        if op=='begin_attackers':self.assertIsNone(phase);phase='attack'
                        elif op=='finish_attackers':self.assertEqual(phase,'attack');phase='declared'
                        elif op=='begin_blockers':self.assertEqual(phase,'declared');phase='block'
                        elif op=='advance_combat':self.assertEqual(phase,'block');phase='ready'
                        elif op=='combat_damage':self.assertEqual(phase,'ready');phase='damage'
                        elif op=='end_combat':self.assertEqual(phase,'damage');phase=None
                        elif op=='assert_card' and s['property']=='blocked':self.assertIn(phase,('ready','damage'))
                    self.assertIsNone(phase)
                    if mode=='replay':
                        self.assertEqual(sum(s['op']=='restore' for s in b.steps),1);self.assertEqual(sum(s['op']=='ai_roundtrip' for s in b.steps),1)
        self.assertEqual(count,136)
    def test_targeted_block_damage_and_optional_decline(self):
        for p in (0,1):
            b=self.board(m.ELITE,'other_attacker',p);self.assertEqual(b.entities['other_enemy']['damage'],0) # cleanup occurred
            self.assertEqual(b.life[p],18);self.assertEqual(b.cards['enemy'][2],m.FIELD)
            b=self.board(m.WOLVERINE,'creature',p);self.assertEqual(b.cards['enemy'][2],m.FIELD)
            self.assertTrue(any(s==dict(op='assert_card',ref='enemy',property='damage',value=2) for s in b.steps))
            b=self.board(m.WOLVERINE,'decline',p);self.assertEqual(b.life[1-p],20)
            self.assertTrue(any(s['op']=='choose_optional_target' for s in b.steps));self.assertTrue(any(s['op']=='assert_forced_target_choices' and s['value']==0 for s in b.steps))
            b=self.board(m.WOLVERINE,'walker',p);self.assertEqual(b.loyalty['walker'],2)
            for mode in ('player','source_removed','replay'):
                b=self.board(m.WOLVERINE,mode,p);self.assertEqual(b.life[1-p],19)
                self.assertEqual(b.cards['enemy'][2],m.FIELD)
                self.assertTrue(any(s==dict(op='assert_card',ref='enemy',property='damage',value=int(mode!='source_removed')) for s in b.steps))
    def test_global_declared_count_excludes_real_born_attacker(self):
        for p in (0,1):
            b=self.board(m.LIGHTMINE,'born_attacking',p);self.assertEqual(b.life[1-p],16);self.assertEqual(b.cards['cat'][2],m.FIELD)
            self.assertTrue(any(s==dict(op='assert_card',ref='brimaz',property='damage',value=1) for s in b.steps))
            self.assertTrue(any(s['op']=='bind_permanent_copy' and s['value']==18706 for s in b.steps))
            b=self.board(m.LIGHTMINE,'lethal',p);self.assertEqual(b.cards['second'][2],m.GRAVE);self.assertEqual(b.cards['host'][2],m.FIELD);self.assertEqual(b.life[1-p],18)
            self.assertEqual(sum(s['op']=='cast' and s['ref']=='settle' for s in b.steps),1)
    def test_actual_protection_fees_and_cleanup(self):
        for p in (0,1):
            b=self.board(m.JARETH,'multiple',p);self.assertEqual(sum(s['op']=='activate' for s in b.steps),2);self.assertEqual([s['value'] for s in b.steps if s['op']=='choose_color'],[4,2]);self.assertFalse(b.protection)
            probes=[s for s in b.steps if s['op']=='can_target_creature'];self.assertEqual([s['value'] for s in probes[:5]],[1,0,1,0,1]);self.assertEqual([s['value'] for s in probes[-5:]],[1]*5)
            b=self.board(m.JARETH,'protection_red',p);self.assertEqual(b.cards['enemy'][2],m.GRAVE)
            self.assertTrue(any(s==dict(op='assert_card',ref='source',property='damage',value=0) for s in b.steps));self.assertEqual(b.stats('source'),(4,7))
    def test_equipment_and_trample_are_paid_and_temporary(self):
        for p in (0,1):
            b=self.board(m.BLADE,'mixed',p);self.assertEqual(b.cards['enemy'][2],m.HAND);self.assertEqual(b.cards['other_enemy'][2],m.GRAVE);self.assertEqual(b.stats('ally'),(3,3));self.assertFalse(b.deathtouch)
            b=self.board(m.BLADE,'colored',p);self.assertEqual(b.cards['enemy'][2],m.FIELD)
            b=self.board(m.ALPHA,'grant_trample',p);self.assertEqual(b.life[1-p],19);self.assertEqual(b.cards['enemy'][2],m.GRAVE)
            b=self.board(m.ALPHA,'two_blockers',p);self.assertEqual(b.cards['other_enemy'][2],m.HAND)
            self.assertTrue(any(s==dict(op='assert_card',ref='ally',property='power',value=3) for s in b.steps));self.assertFalse(any(s==dict(op='assert_card',ref='ally',property='power',value=4) for s in b.steps))
            b=self.board(m.ALPHA,'foe_blocked',p);self.assertNotIn('Defender',self.oracle[b.cards['enemy'][0]].get('keywords',[]))
            self.assertEqual(b.cards['enemy'][0],'Armored Cancrix');self.assertFalse(any(s==dict(op='assert_card',ref='enemy',property='power',value=3) for s in b.steps))
    def test_ice_is_only_real_entry_and_real_block_progression(self):
        for p in (0,1):
            b=self.board(m.WOOLLY,'three_blocks',p);self.assertEqual(b.ice,0);self.assertEqual(b.life[1-p],13);self.assertEqual(b.cards['enemy'][2],m.FIELD);self.assertEqual(b.cards['enemy2'][2],m.FIELD);self.assertEqual(b.cards['enemy3'][2],m.GRAVE)
            self.assertEqual(sum(s['op']=='block' and s['ref']=='source' for s in b.steps),3)
            b=self.board(m.WOOLLY,'reentered',p);self.assertEqual(b.ice,1);self.assertEqual(sum(s['op']=='cast' and s['ref']=='source' for s in b.steps),2);self.assertEqual(b.life[1-p],20)
            self.assertFalse(any(s['op']=='assert_counter' for s in b.steps))
    def test_guardian_finite_blocks_have_real_return_before_damage(self):
        for p in (0,1):
            b=self.board(m.GUARDIAN,'three',p);self.assertEqual(b.cards['enemy2'][2],m.HAND);self.assertEqual(b.cards['enemy3'][2],m.HAND);self.assertEqual(b.cards['enemy'][2],m.GRAVE);self.assertEqual(b.stats('source'),(3,3))
            ready=next(i for i,s in enumerate(b.steps) if s['op']=='advance_combat');damage=next(i for i,s in enumerate(b.steps) if s['op']=='combat_damage')
            returned=[i for i,s in enumerate(b.steps) if s['op']=='cast' and s['ref'].startswith('bounce')];self.assertEqual(len(returned),2);self.assertTrue(all(ready<i<damage for i in returned))
            self.assertTrue(any(s==dict(op='assert_card',ref='source',property='power',value=6) for s in b.steps))

    def follow(self,c,mode,p=0):
        n=next(n for n,x in m.profiles()['sources'].items() if x['registry']['csvid']==c)
        b=m.FollowBoard(self.rows[n],mode,p,self.rows,self.oracle);b.run();return b
    def test_followers_are_paid_legal_complete_and_no_counter_setters(self):
        seen=0
        for c in m.FOLLOW_MODES:
            n=next(n for n,x in m.profiles()['sources'].items() if x['registry']['csvid']==c)
            for v in m.variants(m.classify(self.oracle[n],c)):
                mode,p=v.rsplit('_',1);b=self.follow(c,mode,int(p));seen+=1;phase=None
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
        self.assertGreater(seen,250)
    def test_animation_champion_and_actual_owner_return(self):
        for p in (0,1):
            b=self.follow(m.KARN,'animate_foreign',p);self.assertEqual(b.cards['artifact'][1],1-p);self.assertFalse(b.animated)
            eligibility=[s['value'] for s in b.steps if s['op']=='can_target_creature' and s.get('other')=='artifact'];self.assertEqual(eligibility[0],0);self.assertIn(1,eligibility);self.assertEqual(eligibility[-1],0)
            b=self.follow(m.KARN,'animate_zero',p);self.assertEqual(b.cards['artifact'][2],m.GRAVE)
            b=self.follow(m.ASH,'source_return',p);self.assertEqual(b.cards['source'][2],m.HAND);self.assertEqual(b.cards['champion'][2],m.FIELD)
            for mode in ('blocked','self_trample','champion_treefolk','source_return','replay'):
                b=self.follow(m.ASH,mode,p);self.assertTrue(any(s==dict(op='choose_target',ref='champion',player=p) for s in b.steps))
            b=self.follow(m.ASH,'no_support',p);self.assertEqual(b.cards['source'][2],m.GRAVE);self.assertFalse(any(s['op']=='choose_target' for s in b.steps))
    def test_first_strike_is_not_simultaneous_and_withering_persists(self):
        for p in (0,1):
            paid=self.follow(m.SLUG,'paid_attack',p);unpaid=self.follow(m.SLUG,'unfunded_attack',p)
            self.assertTrue(any(s==dict(op='assert_card',ref='source',property='damage',value=0) for s in paid.steps))
            self.assertTrue(any(s==dict(op='assert_card',ref='source',property='damage',value=2) for s in unpaid.steps))
            b=self.follow(m.WURM,'attacking',p);self.assertEqual(b.minus['source'],2);self.assertEqual(b.stats('source'),(7,7))
            b=self.follow(m.WURM,'remove_counters',p);self.assertEqual(b.minus['source'],0);self.assertEqual(b.life[1-p],13)
            b=self.follow(m.WURM,'other_hits',p);self.assertEqual(b.minus['source'],2)
    def test_real_search_and_attacking_entry_choices(self):
        for p in (0,1):
            b=self.follow(m.ZUR,'search',p);self.assertEqual(b.cards['found'][2],m.FIELD);self.assertEqual(b.cards['invalid_predicate'][2],m.LIBRARY);self.assertEqual(b.shuffles,1)
            b=self.follow(m.SOVEREIGNS,'ally_alone',p);self.assertEqual(b.attached,'ally');self.assertEqual(b.stats('ally'),(3,4));self.assertEqual(b.life[1-p],16)
            b=self.follow(m.KAALIA,'demon',p);self.assertEqual(b.cards['found'][2],m.FIELD);self.assertEqual(b.entities['found']['tapped'],1)
            b=self.follow(m.KAALIA,'dragon',p);self.assertEqual(b.entities['found']['tapped'],1);self.assertEqual(b.entities['found']['sick'],0)
            for mode in ('black','white','mixed'):
                b=self.follow(m.ALESHA,mode,p);self.assertEqual(b.cards['found'][2],m.FIELD);self.assertEqual(b.entities['found']['tapped'],1);self.assertEqual(b.pools[p],list(m.ZERO))
                bindings=[s for s in b.steps if s['op'] in ('bind_permanent','bind_permanent_copy') and s['ref']=='found']
                self.assertEqual(bindings[0]['op'],'bind_permanent' if mode=='mixed' else 'bind_permanent_copy')
                if mode!='mixed':self.assertEqual(bindings[0]['index'],1)
            b=self.follow(m.AETHER,'replace',p);self.assertTrue(any(s==dict(op='bind_permanent_copy',ref='replacement',player=p,value=self.rows['Grizzly Bears']['csvid'],index=1) for s in b.steps))
            b=self.follow(m.ALESHA,'wrong_power',p);self.assertEqual(b.cards['found'][2],m.GRAVE)
    def test_printed_noncombat_clauses_and_real_dash_cleanup(self):
        for p in (0,1):
            b=self.follow(m.SHARK,'no_own_island',p);self.assertEqual(b.cards['source'][2],m.GRAVE)
            b=self.follow(m.SHARK,'lose_island',p);self.assertEqual(b.cards['source'][2],m.GRAVE);self.assertEqual(b.cards['own_island'][2],m.HAND)
            b=self.follow(m.SAPLING,'creature',p);self.assertEqual(b.life[p],23);self.assertEqual(b.cards['top'][2],m.HAND)
            b=self.follow(m.KOLAGHAN,'dash',p);self.assertEqual(b.cards['source'][2],m.HAND);self.assertEqual(b.life[1-p],15)
            b=self.follow(m.KOLAGHAN,'flying',p);self.assertNotIn('Flying',self.oracle[b.cards['enemy'][0]].get('keywords',[]));self.assertEqual(b.cards['enemy'][0],'Armored Cancrix')
            b=self.follow(m.ANTHEM,'hellbent',p);self.assertEqual(b.life[p],18);self.assertEqual(b.life[1-p],12)
            b=self.follow(m.GORE,'power_four_cost',p);self.assertEqual(b.cards['high'][2],m.FIELD);self.assertEqual(b.pools[p],list(m.ZERO))
            b=self.follow(m.MANTLE,'blocked',p);self.assertEqual(b.cards['host'][2],m.GRAVE);self.assertEqual(b.cards['source'][2],m.GRAVE)
            for mode in ('alone','replay'):
                b=self.follow(m.ZHANG,mode,p);self.assertNotIn('Horsemanship',self.oracle[b.cards['enemy'][0]].get('keywords',[]))
    def test_ulamog_exact_twenty_and_retained_library_tail(self):
        for p in (0,1):
            b=self.follow(m.ULAMOG,'twenty',p)
            self.assertEqual(sum(r.startswith('deck') and s[2]==m.EXILE for r,s in b.cards.items()),20)
            self.assertEqual([s[0] for r,s in b.cards.items() if r.startswith('deck') and s[2]==m.LIBRARY],['Swamp','Forest','Island'])
            self.assertEqual(b.cards['enemy'][2],m.EXILE);self.assertEqual(b.cards['exile_artifact'][2],m.EXILE)
            b=self.follow(m.ULAMOG,'short_deck',p);self.assertFalse(any(r.startswith('deck') and s[2]==m.LIBRARY for r,s in b.cards.items()))
