"""Focused whole-card, payment and lifecycle guards for eight pilots."""
import copy,json,unittest
from pathlib import Path
import combat_declaration_state_resources_recipes as m
from generate_cases import registry

class TestCombatDeclarationStateResources(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root=next(p for p in Path(__file__).resolve().parents if (p/'src/magic/tests/duel/data/oracle.json').is_file())
        cls.oracle=json.loads((root/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards']
        cls.rows={r['name']:r for r in registry() if r['kind']!='internal'}
    def board(self,c,mode,p=0):
        n=next(n for n,v in m.profiles()['sources'].items() if v['registry']['csvid']==c)
        b=m.Board(self.rows[n],mode,p,self.rows,self.oracle);b.run();return b
    def test_whole_primary_and_real_token_pins(self):
        m.validate_witnesses(self.oracle,self.rows);self.assertEqual(len(m.profiles()['sources']),49)
        for n,x in m.profiles()['sources'].items():
            for field in ('oracle_text','mana_cost','type_line'):
                changed=copy.deepcopy(x['oracle']);changed[field]+=' changed'
                with self.assertRaises(ValueError):m.classify(changed,x['registry']['csvid'])
        for n,x in m.profiles()['native_tokens'].items():
            self.assertNotIn('oracle',x);self.assertEqual(x['registry']['csvid'],m.NATIVE_TOKENS[n]['csvid'])
            self.assertIn('create',x['producer_oracle']['oracle_text'].lower())
        self.assertEqual(m.NATIVE_TOKENS['Cat Soldier']['color'],1<<5)
    def test_all_cases_paid_and_complete_combat_no_token_setup(self):
        count=0
        for n,x in m.profiles()['sources'].items():
            c=x['registry']['csvid']
            if c not in m.PILOT_IDS:continue
            for v in m.variants(m.classify(self.oracle[n],c)):
                mode,p=v.rsplit('_',1);b=self.board(c,mode,int(p));count+=1
                casts=[s for s in b.steps if s[0]=='cast' and s[1]=='source'];self.assertEqual(len(casts),1);self.assertEqual(casts[0][5],int(mode!='short_mana'))
                self.assertFalse({self.rows[t]['csvid'] for t in m.NATIVE_TOKENS}&{s[3] for s in b.setup})
                self.assertFalse(any(s[0] in ('set_life','ai_turns') for s in b.steps))
                phase=None
                for s in b.steps:
                    if s[0]=='begin_attackers':self.assertIsNone(phase);phase='attack'
                    elif s[0]=='finish_attackers':self.assertEqual(phase,'attack');phase='declare'
                    elif s[0]=='begin_blockers':self.assertEqual(phase,'declare');phase='block'
                    elif s[0]=='advance_combat':self.assertEqual(phase,'block');phase='ready'
                    elif s[0]=='combat_damage':self.assertEqual(phase,'ready');phase='damage'
                    elif s[0]=='end_combat':self.assertEqual(phase,'damage');phase=None
                    elif s[0]=='assert_card' and s[3]=='blocked':self.assertIn(phase,('ready','damage'))
                self.assertIsNone(phase)
                if mode=='replay':self.assertEqual(sum(s[0]=='restore' for s in b.steps),1);self.assertEqual(sum(s[0]=='ai_roundtrip' for s in b.steps),1)
        self.assertEqual(count,117)
    def test_ordeal_threshold_and_independent_sacrifice(self):
        for p in (0,1):
            b=self.board(m.ORDEAL,'threshold',p);self.assertEqual(b.counter['host'],3);self.assertEqual(b.cards['source'][2],m.GRAVE);self.assertEqual(b.life[p],30);self.assertEqual(b.entities['host']['power'],5)
            b=self.board(m.ORDEAL,'one_attack',p);self.assertEqual(b.counter['host'],1);self.assertEqual(b.cards['source'][2],m.FIELD);self.assertEqual(b.life[p],20)
            b=self.board(m.ORDEAL,'sacrifice_early',p);self.assertEqual(b.counter['host'],0);self.assertEqual(b.life[p],30);self.assertTrue(any(s[0]=='activate' and s[1]=='auratog' for s in b.steps))
            self.assertEqual(sum(s[0]=='choose_target' and s[1]=='source' for s in b.steps),int(p==0))
            b=self.board(m.ORDEAL,'destroyed',p);self.assertEqual(b.life[p],20);self.assertEqual(b.cards['source'][2],m.GRAVE)
    def test_real_mana_spending_and_vigilant_tokens(self):
        for p in (0,1):
            b=self.board(m.RADHA,'attack_spend',p);self.assertEqual(b.life[1-p],14);self.assertEqual(b.pools[p],list(m.ZERO));self.assertEqual(sum(s[0]=='cast' and s[1].startswith('shock') for s in b.steps),2)
            b=self.board(m.RADHA,'tap_green',p);self.assertEqual(b.cards['fog'][2],m.GRAVE);self.assertEqual(b.pools[p],list(m.ZERO));self.assertEqual(b.entities['source']['tapped'],1)
            b=self.board(m.BRIMAZ,'token_vigilance',p);self.assertEqual(len(b.tokens),2);self.assertEqual(b.entities['source']['tapped'],0);self.assertEqual(b.entities['token0']['tapped'],0);self.assertEqual(b.life[1-p],11)
            self.assertTrue(any(s[0]=='attack' and s[1]=='token0' and s[5]==1 for s in b.steps))
    def test_actual_blocking_and_owner_departure_boundaries(self):
        for p in (0,1):
            b=self.board(m.BASALT,'blocked',p);self.assertEqual(b.cards['enemy'][2],m.GRAVE);self.assertEqual(len(b.tokens),1);self.assertEqual(next(iter(b.tokens.values()))['owner'],1-p)
            end=next(i for i,s in enumerate(b.steps) if s[0]=='end_combat');bind=next(i for i,s in enumerate(b.steps) if s[0]=='bind_permanent_copy');self.assertGreater(bind,end)
            b=self.board(m.BASALT,'blocker_bounced',p);self.assertEqual(b.cards['enemy'][2],m.HAND);self.assertFalse(b.tokens)
            b=self.board(m.TEARS,'source_bounced',p);self.assertEqual(b.cards['source'][2],m.HAND);self.assertEqual(b.cards['enemy'][2],m.HAND)
            b=self.board(m.VERTIGO,'vigilance',p);taps=[s[5] for s in b.steps if s[0]=='assert_card' and s[1]=='enemy' and s[3]=='tapped'];self.assertIn(1,taps);self.assertEqual(taps[-1],0)
            self.assertGreaterEqual(sum(s[0]=='untap_step' and s[4]==1-p for s in b.steps),3)
    def test_subtype_change_has_independent_coat_and_attack_receipts(self):
        for p in (0,1):
            b=self.board(m.AGELESS,'coat_subtypes',p);self.assertTrue(b.changed);self.assertEqual(b.cards['enemy'][2],m.GRAVE);self.assertEqual(b.entities['source']['power'],5);self.assertEqual(b.entities['wall']['toughness'],8);self.assertEqual(b.entities['bird']['power'],2)
            self.assertTrue(any(s[0]=='cast' and s[1]=='coat' for s in b.steps));self.assertTrue(any(s[0]=='attack' and s[1]=='source' and s[5]==1 for s in b.steps))
            b=self.board(m.AGELESS,'unblocked',p);self.assertFalse(b.changed);self.assertTrue(any(s[0]=='attack' and s[1]=='source' and s[5]==0 for s in b.steps))
    def test_curse_group_scope_and_hand_identity(self):
        for p in (0,1):
            for mode in ('one','two'):
                b=self.board(m.CHAOS,mode,p);self.assertEqual(b.cards['discard'][2],m.GRAVE);self.assertEqual(b.cards['deck0'][2],m.HAND);self.assertEqual(len(b.deck),3)
                self.assertEqual(sum(s[0]=='choose_zone_card' for s in b.steps),1)
                choice=next(i for i,s in enumerate(b.steps) if s[0]=='choose_zone_card')
                finish=next(i for i,s in enumerate(b.steps) if s[0]=='finish_attackers')
                self.assertLess(choice,finish);self.assertEqual(b.steps[choice][4],p)
                self.assertEqual(b.steps[choice][5],self.rows['Plains']['csvid'])
                self.assertEqual(sum(s[0]=='choose_trigger_source' for s in b.steps),int(p==0))
            b=self.board(m.CHAOS,'wrong_player',p);self.assertEqual(b.cards['discard'][2],m.HAND);self.assertEqual(len(b.deck),4);self.assertFalse(any(s[0]=='choose_zone_card' for s in b.steps))
        b=self.board(m.CHAOS,'decline',0);self.assertEqual(b.cards['discard'][2],m.HAND);self.assertFalse(any(s[0] in ('choose_zone_card','choose_trigger_source') for s in b.steps))

    def test_all_successful_flying_blocks_have_a_legal_blocker(self):
        for n,x in m.profiles()['sources'].items():
            for v in m.variants(m.classify(self.oracle[n],x['registry']['csvid'])):
                mode,p=v.rsplit('_',1);b=self.board(x['registry']['csvid'],mode,int(p))
                for s in b.steps:
                    if s[0]!='block' or s[5]!=1:continue
                    blocker,attacker=s[1],s[2]
                    attacker_keywords=self.oracle[b.cards[attacker][0]].get('keywords',[])
                    blocker_keywords=self.oracle[b.cards[blocker][0]].get('keywords',[])
                    if 'Flying' in attacker_keywords:self.assertTrue({'Flying','Reach'} & set(blocker_keywords),(n,v,blocker,attacker))

    def test_all_followers_use_real_source_and_complete_phases(self):
        for c in m.FOLLOW_MODES:
            n=next(n for n,x in m.profiles()['sources'].items() if x['registry']['csvid']==c)
            for v in m.variants(m.classify(self.oracle[n],c)):
                mode,p=v.rsplit('_',1);b=self.board(c,mode,int(p))
                casts=[s for s in b.steps if s[0]=='cast' and s[1]=='source'];self.assertEqual(len(casts),1);self.assertEqual(casts[0][5],int(mode!='short_mana'))
                self.assertFalse(any(s[0] in ('set_life','ai_turns') for s in b.steps));self.assertFalse(any(f & 32 for r,p,z,i,f in b.setup))
                phase=None
                for s in b.steps:
                    if s[0]=='begin_attackers':self.assertIsNone(phase);phase='attack'
                    elif s[0]=='finish_attackers':self.assertEqual(phase,'attack');phase='declare'
                    elif s[0]=='begin_blockers':self.assertEqual(phase,'declare');phase='block'
                    elif s[0]=='advance_combat':self.assertEqual(phase,'block');phase='ready'
                    elif s[0]=='combat_damage':self.assertEqual(phase,'ready');phase='damage'
                    elif s[0]=='end_combat':self.assertEqual(phase,'damage');phase=None
                self.assertIsNone(phase)
    def test_thresholds_rewards_and_real_resource_spend(self):
        for p in (0,1):
            b=self.board(m.ASCEND,'seven',p);self.assertEqual(b.resource['source'],7);self.assertEqual(b.entities['raider0']['power'],5);self.assertEqual(b.life[1-p],20);self.assertEqual(b.cards['fog'][2],m.GRAVE)
            b=self.board(m.REPOSITORY,'spend_green',p);self.assertEqual(b.resource['source'],1);self.assertEqual(b.cards['fog'][2],m.GRAVE);self.assertEqual(b.pools[p],list(m.ZERO))
            b=self.board(m.THASSA,'sacrifice_early',p);self.assertEqual(b.cards['source'][2],m.GRAVE);self.assertEqual(b.cards['deck0'][2],m.HAND);self.assertEqual(b.cards['deck1'][2],m.HAND)
            b=self.board(m.NYLEA,'sacrifice_early',p);self.assertEqual(b.shuffle,1);self.assertEqual(b.cards['search0'][2],m.FIELD);self.assertEqual(b.entities['search0']['tapped'],1)
            b=self.board(m.NYLEA,'decline_search',p);self.assertEqual(b.shuffle,1);self.assertEqual(b.cards['search0'][2],m.LIBRARY)
            b=self.board(m.DROMOKA,'two_dragons',p);self.assertEqual(b.counter['small'],2);self.assertEqual(b.counter['ally'],2)
    def test_deferred_effects_movement_and_permanent_restrictions(self):
        for p in (0,1):
            b=self.board(m.AUTHORITY,'three',p);self.assertEqual(b.cards['enemy'][2],m.GRAVE);self.assertEqual(b.counter['host'],1)
            b=self.board(m.AUTHORITY,'indestructible',p);self.assertEqual(b.cards['enemy'][2],m.FIELD);self.assertEqual(b.counter.get('host',0),0)
            b=self.board(m.VENOM,'wall',p);self.assertEqual(b.cards['enemy'][2],m.FIELD)
            b=self.board(m.SPORES,'blocked',p);self.assertEqual(b.fungus_left,0);self.assertGreaterEqual(sum(s[0]=='upkeep_step' and s[4]==1-p for s in b.steps),5)
            b=self.board(m.ENTRANCER,'owner_return',p);self.assertEqual(b.cards['enemy'][1:], [1-p,m.HAND])
            b=self.board(m.WURM,'trample_after',p);self.assertTrue(b.lost_defender);self.assertEqual(b.life[1-p],16)
    def test_real_tokens_and_scope_never_invent_attacks(self):
        for p in (0,1):
            b=self.board(m.GEIST,'attack',p);self.assertEqual(b.cards['token0'][2],5);self.assertEqual(b.life[1-p],14)
            b=self.board(m.MOCKERY,'foreign_host',p);self.assertEqual(b.tokens['token0']['owner'],p);self.assertEqual(b.cards['token0'][2],5)
            b=self.board(m.KAZUUL,'two',p);self.assertEqual(len(b.tokens),2)
            b=self.board(m.KAZUUL,'pay',p);self.assertFalse(b.tokens);self.assertEqual(b.pools[1-p],list(m.ZERO))
            b=self.board(m.PRIDE,'token_attack',p);self.assertEqual(len(b.tokens),1);self.assertEqual(b.pools[p][5],1)
            b=self.board(m.UTVARA,'two_dragons',p);self.assertEqual(len(b.tokens),2);self.assertFalse(any(s[0]=='assert_card' and s[1].startswith('token') and s[3]=='attacking' and s[5]==1 for s in b.steps))

    def test_real_short_mana_excludes_available_seeded_providers(self):
        for c in m.DRAGONS|{m.DWYNEN,m.ASYLUM}:
            for p in (0,1):
                b=self.board(c,'short_mana',p)
                providers=[r for r,(n,s,z) in b.cards.items() if s==p and z==m.FIELD and n in ('Llanowar Elves','Forest')]
                self.assertTrue(providers)
                for r in providers:
                    self.assertEqual(b.entities[r]['tapped'],1);self.assertTrue(next(x[4] for x in b.setup if x[0]==r)&1)
                self.assertEqual([s[5] for s in b.steps if s[0]=='cast' and s[1]=='source'],[0])
    def test_upkeep_preparation_and_required_cast_transport(self):
        for p in (0,1):
            b=self.board(m.SPORES,'blocked',p)
            for i,s in enumerate(b.steps):
                if s[0]=='upkeep_step':
                    u=max(j for j in range(i) if b.steps[j][0]=='untap_step');self.assertEqual(b.steps[u][4],1-p)
                    self.assertFalse(any(t[0] in ('turn','advance_turn') for t in b.steps[u+1:i]))
            b=self.board(m.ASYLUM,'own_targets',p);queries=[m.operation(s)['value'] for s in b.steps if s[0]=='require_can_cast'];self.assertEqual(queries,[0,1]);self.assertEqual(b.cards['land'][2],m.GRAVE)
    def test_paid_priority_and_all_original_reward_receipts(self):
        for p in (0,1):
            for mode in ('spend_green','sacrifice_other'):
                b=self.board(m.LANNERY,mode,p);fog=next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='fog');pump=[i for i,s in enumerate(b.steps) if s[0:4]==('assert_card','source','','power') and s[5]==3]
                self.assertEqual(len(pump),2);self.assertTrue(all(i>fog for i in pump));self.assertEqual(b.pools[p],list(m.ZERO))
            b=self.board(m.PURPHOROS,'threshold',p);self.assertEqual(b.life[1-p],5);self.assertEqual(b.counter['host'],3);self.assertEqual(b.entities['host']['tapped'],1)
            self.assertTrue(any(s[0]=='cast' and s[1]=='settle_spell' for s in b.steps));self.assertEqual(b.cards['settle_spell'][2],m.GRAVE)
        b=self.board(m.MAGEMARK,'two_blockers',0);advance=next(i for i,s in enumerate(b.steps) if s[0]=='advance_combat');bounce=next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='block_bounce');damage=next(i for i,s in enumerate(b.steps) if s[0]=='combat_damage');self.assertLess(advance,bounce);self.assertLess(bounce,damage)
    def test_copy_observer_never_calls_original_host_a_token(self):
        for p in (0,1):
            b=self.board(m.MOCKERY,'own_host',p);cid=self.rows['Armored Cancrix']['csvid']
            self.assertFalse(any(s[0]=='assert_matching_permanents' and s[3]=='token' and s[7]==cid for s in b.steps))
            self.assertTrue(any(s[0]=='bind_permanent_copy' and s[1]=='token0' and s[7]==1 for s in b.steps));self.assertEqual(b.cards['token0'][2],5)

    def test_real_shock_surviving_host_preserves_distinct_damage_receipts(self):
        for p in (0,1):
            b=self.board(m.PURPHOROS,'threshold',p)
            self.assertEqual(b.cards['settle_spell'][0],'Shock');self.assertEqual(b.cards['settle_spell'][2],m.GRAVE)
            self.assertEqual(b.counter['host'],3);self.assertEqual(b.cards['host'][2],m.FIELD);self.assertEqual(b.entities['host']['power'],5)
            self.assertEqual(b.entities['host']['tapped'],1);self.assertEqual(b.life[1-p],5)
            cast=next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='settle_spell')
            target=next(s for s in b.steps[:cast][::-1] if s[0]=='choose_target');self.assertEqual(target[1],'host');self.assertEqual(target[4],p)
            mana=[s for s in b.steps[:cast] if s[0]=='set_mana' and s[4]==p][-6:];self.assertEqual([s[5] for s in mana],[0,0,0,0,1,0])
            self.assertTrue(any(s[0:4]==('assert_card','host','','damage') and s[5]==2 for s in b.steps[cast:]))
            self.assertTrue(any(s[0]=='assert_life' and s[4]==1-p and s[5]==10 for s in b.steps[cast:]))
            self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps[cast:]))

if __name__=='__main__':unittest.main()
