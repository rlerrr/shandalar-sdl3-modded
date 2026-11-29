"""Independent payment, whole-record and combat-lifecycle fixture guards."""
import copy,json,unittest
from pathlib import Path
from generate_cases import registry
import combat_keyword_trigger_composition_recipes as m

class TestCombatKeywordTriggerComposition(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root=next(p for p in Path(__file__).resolve().parents if (p/'src/magic/tests/duel/data/oracle.json').is_file())
        cls.oracle=json.loads((root/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];cls.rows={r['name']:r for r in registry() if r['kind']!='internal'}
    def board(self,c,mode,p=0):
        name=next(n for n,x in m.profiles()['sources'].items() if x['registry']['csvid']==c)
        b=m.Board(self.rows[name],mode,p,self.rows,self.oracle);b.run();return b
    def test_whole_record_and_native_token_pin_reject_mutation(self):
        m.validate_witnesses(self.oracle,self.rows);self.assertEqual(len(m.profiles()['sources']),12)
        for n,x in m.profiles()['sources'].items():
            for field in ('oracle_text','mana_cost','type_line'):
                record=copy.deepcopy(x['oracle']);record[field]+=' changed'
                with self.assertRaises(ValueError):m.classify(record,x['registry']['csvid'])
        changed=copy.deepcopy(self.oracle);changed['Raise the Alarm']['oracle_text']='Create three tokens.'
        with self.assertRaises(ValueError):m.validate_witnesses(changed,self.rows)
    def test_all_cases_real_costs_phase_lifecycle_and_replay(self):
        count=0
        for name,x in m.profiles()['sources'].items():
            c=x['registry']['csvid']
            if c not in m.PILOT_MODES:continue
            for v in m.variants(m.classify(self.oracle[name],c)):
                mode,p=v.rsplit('_',1);b=self.board(c,mode,int(p));count+=1;phase=None
                self.assertTrue(all(s[4]==0 for s in b.setup));self.assertFalse(any(s['op'] in ('set_counter','set_life','ai_turns') for s in b.steps))
                first=next(s for s in b.steps if s['op'] in ('cast','play_land') and s['ref']=='source')
                self.assertEqual(first['value'],int(mode!='short_mana'))
                for s in b.steps:
                    op=s['op']
                    if op in ('begin_attackers','begin_required_attackers'):self.assertIsNone(phase);phase='attack'
                    elif op=='can_finish_attackers':self.assertEqual(phase,'attack')
                    elif op=='finish_attackers':self.assertEqual(phase,'attack');phase='declared'
                    elif op=='begin_blockers':self.assertEqual(phase,'declared');phase='block'
                    elif op=='advance_combat':self.assertEqual(phase,'block');phase='ready'
                    elif op=='combat_damage':self.assertEqual(phase,'ready');phase='damage'
                    elif op=='end_combat':self.assertEqual(phase,'damage');phase=None
                    elif op=='assert_card' and s['property']=='blocked':self.assertIn(phase,('ready','damage'))
                    elif op=='untap_step':self.assertEqual(set(s),{'op','player'})
                self.assertIsNone(phase)
                if mode=='replay':self.assertEqual(sum(s['op']=='restore' for s in b.steps),1);self.assertEqual(sum(s['op']=='ai_roundtrip' for s in b.steps),1)
        self.assertEqual(count,136)
    def test_land_exalted_slot_and_actual_colorless_spend(self):
        for p in (0,1):
            b=self.board(m.CATHEDRAL,'solo',p);self.assertEqual(b.life[1-p],17);self.assertEqual(b.entities['source']['tapped'],1)
            b=self.board(m.CATHEDRAL,'two',p);self.assertEqual(b.life[1-p],15)
            b=self.board(m.CATHEDRAL,'foe_attack',p);self.assertEqual(b.life[p],18)
            b=self.board(m.CATHEDRAL,'land_slot',p);self.assertEqual(b.cards['extra_land'][2],m.HAND)
            b=self.board(m.CATHEDRAL,'mana',p);self.assertEqual(b.cards['spend'][2],m.FIELD);self.assertEqual(b.pools[p],list(m.ZERO));self.assertEqual(sum(s['op']=='activate' for s in b.steps),1)
    def test_archangel_instance_count_flying_and_source_removal(self):
        for p in (0,1):
            b=self.board(m.ARCHANGEL,'solo',p);self.assertEqual(b.life[1-p],15)
            b=self.board(m.ARCHANGEL,'two_sources',p);self.assertEqual(b.life[1-p],10);self.assertTrue(any(s['op']=='bind_permanent_copy' and s['index']==1 for s in b.steps))
            b=self.board(m.ARCHANGEL,'two_attackers',p);self.assertEqual(b.life[1-p],18)
            b=self.board(m.ARCHANGEL,'source_removed',p);self.assertEqual(b.life[1-p],18);self.assertEqual(b.cards['source'][2],m.HAND)
            b=self.board(m.ARCHANGEL,'flying',p);self.assertEqual(b.life[1-p],13);self.assertTrue(any(s['op']=='block' and s['value']==0 for s in b.steps))
    def test_bushido_dynamic_counts_required_attacks_and_alternative_payment(self):
        for p in (0,1):
            b=self.board(m.FUMIKO,'blocking_three',p);self.assertEqual(b.life[p],16);self.assertEqual(b.cards['enemy'][2],m.GRAVE)
            self.assertTrue(any(s['op']=='begin_required_attackers' for s in b.steps));self.assertTrue(any(s['op']=='can_finish_attackers' and s['value']==0 for s in b.steps))
            b=self.board(m.FUMIKO,'required_exclusions',p);self.assertTrue(any(s['op']=='attack' and s['ref']=='fresh' and s['value']==0 for s in b.steps))
            b=self.board(m.FUMIKO,'owner_not_required',p);self.assertEqual(b.entities['source']['sick'],0);self.assertEqual(b.entities['source']['tapped'],0);self.assertEqual(b.life[1-p],18);self.assertNotIn('source',b.attackers)
            b=self.board(m.KENTARO,'generic_samurai',p);self.assertEqual(b.cards['samurai'][2],m.FIELD);self.assertEqual(b.pools[p],list(m.ZERO))
            i=next(i for i,s in enumerate(b.steps) if s['op']=='activate');self.assertEqual(b.steps[i-1]['op'],'choose_zone_card');self.assertEqual(b.steps[i-1]['value'],7194)
            b=self.board(m.KENTARO,'printed_samurai',p);self.assertTrue(any(s['op']=='cast' and s['ref']=='samurai' for s in b.steps));self.assertFalse(any(s['op']=='activate' for s in b.steps))
    def test_battlefield_permanent_replacement_excludes_library_cards(self):
        for p in (0,1):
            for mode,ref in [('own_destroy','ally'),('foe_destroy','enemy'),('source_destroy','source'),('artifact_destroy','artifact')]:
                b=self.board(m.PALE,mode,p);self.assertEqual(b.cards[ref][2],m.EXILE)
            for mode in ('mill_permanent','mill_spell'):
                b=self.board(m.PALE,mode,p);self.assertEqual(b.cards['top'][2],m.GRAVE);self.assertEqual(b.cards['next'][2],m.GRAVE);self.assertEqual(b.cards['source'][2],m.FIELD)
    def test_chosen_color_actual_paid_destroy_and_precise_flanking(self):
        for p in (0,1):
            b=self.board(m.PENTARCH,'destroy_creature',p);self.assertEqual(b.cards['enemy'][2],m.GRAVE);self.assertEqual(b.entities['source']['tapped'],1)
            b=self.board(m.PENTARCH,'destroy_enchantment',p);self.assertEqual(b.cards['enchantment'][2],m.GRAVE);self.assertEqual(b.cards['enemy'][2],m.FIELD)
            b=self.board(m.PENTARCH,'wrong_color_target',p);self.assertTrue(any(s['op']=='probe_activation_target' and s['value']==0 for s in b.steps));self.assertFalse(any(s['op']=='activate' for s in b.steps))
            b=self.board(m.PENTARCH,'flanking',p);self.assertEqual(b.entities['source']['damage'],0)
            b=self.board(m.PENTARCH,'enemy_flanking',p);self.assertEqual(b.cards['enemy'][2],m.GRAVE)
    def test_poisonous_is_per_instance_combat_only_and_battalion_real_tokens(self):
        for p in (0,1):
            b=self.board(m.VIRULENT,'own_hit',p);self.assertEqual(b.poison[1-p],1);self.assertEqual(b.life[1-p],18)
            b=self.board(m.VIRULENT,'high_power',p);self.assertEqual(b.poison[1-p],1);self.assertEqual(b.life[1-p],15)
            b=self.board(m.VIRULENT,'two_sources',p);self.assertEqual(b.poison[1-p],2)
            b=self.board(m.VIRULENT,'noncombat',p);self.assertEqual(b.poison[1-p],0);self.assertEqual(b.life[1-p],19);self.assertEqual(sum(s['op']=='activate' for s in b.steps),2)
            b=self.board(m.LOYALIST,'two',p);self.assertEqual(b.life[1-p],17)
            b=self.board(m.LOYALIST,'trample',p);self.assertEqual(b.life[1-p],15);self.assertEqual(b.cards['enemy'][2],m.GRAVE)
            b=self.board(m.LOYALIST,'fresh',p);self.assertTrue(any(s['op']=='attack' and s['ref']=='source' and s['value']==1 for s in b.steps))
            b=self.board(m.LOYALIST,'token_block',p);self.assertEqual(len(b.tokens),2);self.assertTrue(any(s['op']=='cast' and s['ref']=='raise' for s in b.steps));self.assertTrue(any(s['op']=='block' and s['ref']=='token0' and s['value']==0 for s in b.steps))
            self.assertFalse(any(s[3]==18822 for s in b.setup))

    def follow(self,c,mode,p=0):
        name=next(n for n,x in m.profiles()['sources'].items() if x['registry']['csvid']==c)
        b=m.FollowBoard(self.rows[name],mode,p,self.rows,self.oracle);b.run();return b
    def test_followers_real_casts_complete_combats_and_distinct_scope(self):
        count=0
        for c,modes in m.FOLLOW_MODES.items():
            for mode in modes:
                for p in (0,1):
                    b=self.follow(c,mode,p);count+=1;phase=None
                    self.assertTrue(all(s[4]==0 for s in b.setup));self.assertFalse(any(s['op'] in ('set_life','set_counter','ai_turns') for s in b.steps))
                    self.assertEqual([s['value'] for s in b.steps if s['op']=='cast' and s['ref']=='source'],[int(mode!='short_mana')])
                    for s in b.steps:
                        op=s['op']
                        if op=='begin_attackers':self.assertIsNone(phase);phase='attack'
                        elif op=='finish_attackers':self.assertEqual(phase,'attack');phase='declared'
                        elif op=='begin_blockers':self.assertEqual(phase,'declared');phase='block'
                        elif op=='advance_combat':self.assertEqual(phase,'block');phase='ready'
                        elif op=='combat_damage':self.assertEqual(phase,'ready');phase='damage'
                        elif op=='end_combat':self.assertEqual(phase,'damage');phase=None
                        elif op=='assert_card' and s['property']=='blocked':self.assertIn(phase,('ready','damage'))
                        elif op=='untap_step':self.assertEqual(set(s),{'op','player'})
                    self.assertIsNone(phase)
        self.assertEqual(count,72)
    def test_hatamoto_two_independent_types_vigilance_and_bushido(self):
        for p in (0,1):
            b=self.follow(m.HATAMOTO,'legendary_samurai',p);self.assertEqual(b.stats('source'),(2,4));self.assertEqual(b.cards['support'][2],m.FIELD)
            for mode in ('nonlegendary_samurai','legendary_other','foreign_support'):
                b=self.follow(m.HATAMOTO,mode,p);self.assertEqual(b.stats('source'),(1,2))
            b=self.follow(m.HATAMOTO,'vigilance',p);self.assertEqual(b.entities['source']['tapped'],0);self.assertEqual(b.life[1-p],18)
            b=self.follow(m.HATAMOTO,'bushido',p);self.assertEqual(b.cards['source'][2],m.FIELD);self.assertEqual(b.stats('source'),(1,2))
            self.assertTrue(any(s['op']=='assert_card' and s['ref']=='source' and s['property']=='toughness' and s['value']==3 for s in b.steps))
            b=self.follow(m.HATAMOTO,'support_removed',p);self.assertEqual(b.stats('source'),(1,2));self.assertEqual(b.cards['support'][2],m.HAND)
    def test_takeno_actual_bushido_initialization_magnitude_and_own_other_scope(self):
        for p in (0,1):
            for mode,expected in [('bushido_one',(2,2)),('bushido_five',(8,8)),('enemy_samurai',(1,1)),('other_type',(2,2))]:
                b=self.follow(m.TAKENO,mode,p);self.assertEqual(b.stats('support'),expected);self.assertEqual(b.stats('source'),(3,3));self.assertTrue(any(s['op']=='cast' and s['ref']=='support' for s in b.steps))
                setup=next(s for s in b.setup if s[0]=='support');self.assertEqual(setup[2],m.HAND)
            b=self.follow(m.TAKENO,'combat',p);self.assertEqual(b.stats('support'),(2,2));self.assertEqual(b.cards['support'][2],m.FIELD)
            self.assertTrue(any(s['op']=='assert_card' and s['ref']=='support' and s['property']=='power' and s['value']==3 for s in b.steps))
            b=self.follow(m.TAKENO,'source_excluded',p);self.assertEqual(b.life[1-p],17)
            b=self.follow(m.TAKENO,'source_removed',p);self.assertEqual(b.cards['source'][2],m.HAND);self.assertEqual(b.stats('support'),(1,1));self.assertEqual(b.life[1-p],19)
    def test_frenzy_all_controllers_multiple_instances_and_expiry(self):
        for p in (0,1):
            b=self.follow(m.FRENZY,'own_unblocked',p);self.assertEqual(b.life[1-p],17);self.assertEqual(b.stats('ally'),(2,2))
            b=self.follow(m.FRENZY,'foe_unblocked',p);self.assertEqual(b.life[p],17)
            b=self.follow(m.FRENZY,'two_sources',p);self.assertEqual(b.life[1-p],16);self.assertEqual(sum(s['op']=='cast' and s['ref']=='second_source' for s in b.steps),1)
            b=self.follow(m.FRENZY,'own_blocked',p);self.assertEqual(b.life[1-p],20);self.assertEqual(b.cards['ally'][2],m.GRAVE)
            for mode in ('non_sliver','source_removed'):
                b=self.follow(m.FRENZY,mode,p);self.assertEqual(b.life[1-p],18)
            b=self.follow(m.FRENZY,'expiry',p);self.assertEqual(b.life[1-p],17);self.assertEqual(b.cards['ally'][2],m.GRAVE)
    def test_tajic_requires_source_and_three_attackers_indestructible_not_exile(self):
        for p in (0,1):
            for mode,life in [('two',16),('three',8),('source_not_attacking',15),('expiry',6)]:
                b=self.follow(m.TAJIC,mode,p);self.assertEqual(b.life[1-p],life);self.assertEqual(b.stats('source'),(2,2))
            b=self.follow(m.TAJIC,'destroy',p);self.assertEqual(b.cards['source'][2],m.FIELD);self.assertEqual(b.cards['kill'][2],m.GRAVE)
            b=self.follow(m.TAJIC,'combat_indestructible',p);self.assertEqual(b.cards['source'][2],m.FIELD)
            self.assertTrue(any(s['op']=='assert_card' and s['ref']=='source' and s['property']=='damage' and s['value']==2 for s in b.steps))
            b=self.follow(m.TAJIC,'exile',p);self.assertEqual(b.cards['source'][2],m.EXILE);self.assertEqual(b.life[p],22)
