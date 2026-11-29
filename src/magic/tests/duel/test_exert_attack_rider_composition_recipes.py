"""Self-contained discovery guards for real exert actions and lawful fixtures."""
from pathlib import Path
import copy,json,sys,unittest
ROOT=next(p for p in Path(__file__).resolve().parents if (p/'src/magic/tests/duel/data/oracle.json').is_file())
sys.path[:0]=[str(Path(__file__).parent),str(ROOT/'src/magic/tests/duel')]
from generate_cases import registry
import exert_attack_rider_composition_recipes as m

class TestExertAttackRiderComposition(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];cls.rows={r['name']:r for r in registry() if r['kind']!='internal'}
    def board(self,c,mode,p=0):
        n=next(n for n,x in m.profiles()['sources'].items() if x['registry']['csvid']==c);b=m.Board(self.rows[n],mode,p,self.rows,self.oracle);b.run();return b
    def test_whole_source_witness_pins_reject_mutation(self):
        m.validate_witnesses(self.oracle,self.rows);self.assertEqual(len(m.profiles()['sources']),16)
        for n,x in m.profiles()['sources'].items():
            for field in ('oracle_text','mana_cost','type_line','keywords'):
                record=copy.deepcopy(x['oracle']);record[field]=[] if field=='keywords' else record[field]+' changed'
                with self.assertRaises(ValueError):m.classify(record,x['registry']['csvid'])
        changed=copy.deepcopy(self.rows);changed['Twiddle']['handler']='wrong_handler'
        with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,changed)
    def test_all_supported_cases_real_casts_phase_history_no_setters(self):
        count=0
        for n,x in m.profiles()['sources'].items():
            c=x['registry']['csvid']
            if c not in m.PILOT_MODES:continue
            for variant in m.variants(m.classify(self.oracle[n],c)):
                mode,p=variant.rsplit('_',1);b=self.board(c,mode,int(p));count+=1;phase=None
                self.assertTrue(all(s[4]==0 for s in b.setup));self.assertFalse(any(s['op'] in ('set_life','set_counter','ai_turns') for s in b.steps))
                self.assertEqual([s['value'] for s in b.steps if s['op']=='cast' and s['ref']=='source'],[int(mode!='short_mana')])
                if int(p)==1:self.assertFalse(any(s['op']=='choose_trigger_source' for s in b.steps))
                for s in b.steps:
                    op=s['op']
                    if op=='begin_attackers':self.assertIsNone(phase);phase='attack'
                    elif op=='attack':self.assertEqual(phase,'attack')
                    elif op=='finish_attackers':self.assertEqual(phase,'attack');phase='declared'
                    elif op=='begin_blockers':self.assertEqual(phase,'declared');phase='block'
                    elif op=='advance_combat':self.assertEqual(phase,'block');phase='ready'
                    elif op=='combat_damage':self.assertEqual(phase,'ready');phase='damage'
                    elif op=='end_combat':self.assertEqual(phase,'damage');phase=None
                    elif op=='end_combat_step':self.assertEqual(phase,'damage');phase='attack' if s['value'] else None
                    elif op=='untap_step':self.assertEqual(set(s),{'op','player'});self.assertIsNone(phase)
                    elif op=='assert_card' and s['property']=='blocked':self.assertIn(phase,('ready','damage'))
                self.assertIsNone(phase)
                if mode=='replay':self.assertEqual(sum(s['op']=='restore' for s in b.steps),1);self.assertEqual(sum(s['op']=='ai_roundtrip' for s in b.steps),1)
        self.assertEqual(count,109)
    def test_real_next_own_untap_skipped_once_then_normal(self):
        for c in m.PILOT_MODES:
            for p in (0,1):
                b=self.board(c,'exert',p);start=next(i for i,s in enumerate(b.steps) if s['op']=='finish_attackers')
                after=[i for i,s in enumerate(b.steps) if i>start and s['op']=='untap_step' and s['player']==p];self.assertGreaterEqual(len(after),2)
                def tap_after(i):return next(s['value'] for s in b.steps[i:] if s['op']=='assert_card' and s['ref']=='source' and s['property']=='tapped')
                self.assertEqual([tap_after(i) for i in after[:2]],[1,0]);self.assertEqual(b.entities['source']['tapped'],0)
        b=self.board(m.GUST,'external_untap');self.assertEqual([s['value'] for s in b.steps if s['op']=='choose_dialog'],[1,0]);self.assertEqual(sum(s['op']=='cast' and s['ref'] in ('untap','tap_again') for s in b.steps),2)
    def test_optional_source_admission_and_haste_target_restriction(self):
        for c in m.PILOT_MODES:
            b=self.board(c,'decline');self.assertFalse(any(s['op']=='choose_trigger_source' for s in b.steps));self.assertEqual(b.entities['source']['tapped'],0)
        for p in (0,1):
            b=self.board(m.CRASHER,'fresh',p);first=next(i for i,s in enumerate(b.steps) if s['op']=='attack' and s['ref']=='source');self.assertFalse(any(s['op']=='advance_turn' for s in b.steps[:first]));self.assertEqual(b.life[1-p],17)
            self.assertTrue(any(s['op']=='block' and s['ref']=='enemy' and s['value']==0 for s in b.steps))
            b=self.board(m.CRASHER,'target_scope',p);self.assertTrue(any(s['op']=='choose_target' and s['ref']=='ally' for s in b.steps));self.assertEqual(b.cards['source'][2],m.GRAVE)
            b=self.board(m.CRASHER,'expiry',p);self.assertTrue(any(s['op']=='block' and s['ref']=='enemy' and s['other']=='ally' and s['value']==1 for s in b.steps))
    def test_independent_stats_damage_lifelink_and_flying_deathtouch(self):
        for p in (0,1):
            b=self.board(m.INITIATE,'exert',p);self.assertEqual(b.life[p],24);self.assertEqual(b.life[1-p],16);self.assertEqual(b.stats('source'),(3,1))
            b=self.board(m.INITIATE,'combat',p);self.assertEqual(b.life[p],24);self.assertEqual(b.life[1-p],20);self.assertEqual(b.cards['source'][2],m.FIELD)
            b=self.board(m.GUST,'ground',p);self.assertEqual(b.life[1-p],17);self.assertTrue(any(s['op']=='block' and s['value']==0 for s in b.steps))
            b=self.board(m.GUST,'reach',p);self.assertEqual(b.life[1-p],20);self.assertEqual(b.cards['source'][2],m.FIELD)
            b=self.board(m.BITTER,'deathtouch',p);self.assertEqual(b.cards['enemy'][2],m.GRAVE);self.assertEqual(b.cards['source'][2],m.FIELD);self.assertEqual(b.life[1-p],20)
    def test_actual_grave_return_mana_value_and_controller_scope(self):
        for p in (0,1):
            b=self.board(m.CROP,'exert',p);self.assertEqual(b.cards['return_card'][2],m.FIELD);self.assertEqual(b.cards['expensive'][2],m.GRAVE);self.assertEqual(b.cards['not_creature'][2],m.GRAVE)
            self.assertFalse(any(s['op']=='cast' and s['ref']=='return_card' for s in b.steps));self.assertTrue(any(s['op']=='bind_permanent_copy' and s['ref']=='return_card' for s in b.steps))
            b=self.board(m.CROP,'mv_zero',p);self.assertTrue(any(s['op']=='bind_permanent_copy' and s['ref']=='return_card' and s['index']==1 for s in b.steps))
            b=self.board(m.CROP,'opponent_only',p);self.assertEqual(b.cards['foreign_grave'][2],m.GRAVE);self.assertFalse(any(s['op']=='choose_zone_card' for s in b.steps))
    def test_scavenger_real_unique_discard_draw_and_explicit_global_hold(self):
        for p in (0,1):
            b=self.board(m.SCAVENGER,'exert',p);self.assertEqual(b.discarded,['discard']);self.assertEqual(b.cards['discard'][2],m.GRAVE);self.assertEqual(b.cards['deck0'][2],m.HAND);self.assertEqual(len(b.deck),1)
            b=self.board(m.SCAVENGER,'repeat',p);self.assertEqual(b.discarded,['discard','deck0']);self.assertEqual(b.cards['deck1'][2],m.HAND);self.assertEqual(len(b.deck),0)
            b=self.board(m.SCAVENGER,'opponent_attack',p);self.assertEqual(b.cards['discard'][2],m.HAND);self.assertEqual(len(b.deck),2)
        b=self.board(m.SCAVENGER,'loot_decline');self.assertEqual(b.cards['discard'][2],m.HAND);self.assertEqual(len(b.deck),2)
        self.assertFalse(any(v.startswith('other_exert') for v in m.variants(m.classify(self.oracle['Battlefield Scavenger'],m.SCAVENGER))))
        self.assertTrue(any('unexecuted draft/API hold' in x for x in m.GAPS[m.SCAVENGER]))
    def test_actual_extra_combat_once_per_turn_and_real_untap(self):
        for p in (0,1):
            b=self.board(m.CELEBRANT,'exert',p);self.assertEqual([s['value'] for s in b.steps if s['op']=='end_combat_step'],[1,0]);self.assertEqual(b.life[1-p],16)
            b=self.board(m.CELEBRANT,'second_no_reward',p);self.assertEqual([s['value'] for s in b.steps if s['op']=='end_combat_step'],[1,0]);self.assertEqual(b.life[1-p],12)
            self.assertTrue(any(s['op']=='cast' and s['ref']=='untap_source' for s in b.steps));self.assertEqual(sum(s['op']=='choose_trigger_source' for s in b.steps),int(p==0))
            b=self.board(m.CELEBRANT,'next_turn',p);self.assertEqual([s['value'] for s in b.steps if s['op']=='end_combat_step'],[1,0,1,0]);self.assertEqual(b.life[1-p],12)
    def test_rhonas_real_hand_entry_without_spell_payment(self):
        for p in (0,1):
            b=self.board(m.RHONAS,'exert',p);self.assertEqual(b.cards['put'][2],m.FIELD);self.assertEqual(b.put_count,1);self.assertEqual(b.cards['not_creature'][2],m.HAND);self.assertFalse(any(s['op']=='cast' and s['ref']=='put' for s in b.steps))
            b=self.board(m.RHONAS,'source_removed',p);self.assertEqual(b.cards['source'][2],m.HAND);self.assertEqual(b.cards['put'][2],m.FIELD)
            b=self.board(m.RHONAS,'noncreature_only',p);self.assertEqual(b.put_count,0);self.assertFalse(any(s['op']=='choose_zone_card' for s in b.steps))
        b=self.board(m.RHONAS,'put_decline');self.assertEqual(b.cards['put'][2],m.HAND);self.assertEqual(b.put_count,0)

    def follow(self,c,mode,p=0):
        n=next(n for n,x in m.profiles()['sources'].items() if x['registry']['csvid']==c);b=m.FollowBoard(self.rows[n],mode,p,self.rows,self.oracle);b.run();return b
    def enrolled(self,c):
        paths=list((m.PROFILE.parent/'cases/cards').glob(f'*/{c:05d}-*.json'));self.assertEqual(len(paths),1)
        document=json.loads(paths[0].read_bytes());entries=[r for r in document['recipes'] if r['family']==m.FAMILY];self.assertEqual(len(entries),1)
        return entries[0]['variants']
    def test_followers_real_costs_complete_combat_and_no_state_injection(self):
        count=0
        for n,x in m.profiles()['sources'].items():
            c=x['registry']['csvid']
            if c not in m.FOLLOW_MODES:continue
            for variant in self.enrolled(c):
                mode,p=variant.rsplit('_',1);b=self.follow(c,mode,int(p));count+=1;phase=None
                self.assertTrue(all(s[4]==0 for s in b.setup));self.assertFalse(any(s['op'] in ('set_life','set_counter','ai_turns') for s in b.steps))
                self.assertEqual([s['value'] for s in b.steps if s['op']=='cast' and s['ref']=='source'],[int(mode!='short_mana')])
                if int(p)==1:self.assertFalse(any(s['op']=='choose_trigger_source' for s in b.steps))
                for s in b.steps:
                    op=s['op']
                    if op=='begin_attackers':self.assertIsNone(phase);phase='attack'
                    elif op=='finish_attackers':self.assertEqual(phase,'attack');phase='declared'
                    elif op=='begin_blockers':self.assertEqual(phase,'declared');phase='block'
                    elif op=='advance_combat':self.assertEqual(phase,'block');phase='ready'
                    elif op=='combat_damage':self.assertEqual(phase,'ready');phase='damage'
                    elif op=='end_combat':self.assertEqual(phase,'damage');phase=None
                    elif op=='untap_step':self.assertEqual(set(s),{'op','player'});self.assertIsNone(phase)
                self.assertIsNone(phase)
        self.assertEqual(count,108)
    def test_champion_untaps_only_other_own_creatures_after_real_taps(self):
        for p in (0,1):
            b=self.follow(m.CHAMPION,'group',p);self.assertEqual(b.life[1-p],16)
            end=next(i for i,s in enumerate(b.steps) if s['op']=='finish_attackers');start=next(i for i,s in enumerate(b.steps[end:],end) if s['op']=='combat_damage')
            def receipt(r):return [s['value'] for s in b.steps[end:start] if s['op']=='assert_card' and s['ref']==r and s['property']=='tapped']
            self.assertTrue(all(v==0 for v in receipt('ally')));self.assertTrue(all(v==0 for v in receipt('resting')))
            self.assertTrue(all(v==1 for v in receipt('source')));self.assertTrue(all(v==1 for v in receipt('enemy')));self.assertTrue(all(v==1 for v in receipt('artifact')))
            self.assertEqual(sum(s['op']=='cast' and s['ref'].startswith('tap_') for s in b.steps),3)
            b=self.follow(m.CHAMPION,'source_departure',p);self.assertEqual(b.cards['source'][2],m.HAND)
    def test_menace_two_blockers_and_first_strike_without_allocation_policy(self):
        for p in (0,1):
            b=self.follow(m.MINOTAUR,'two_blockers',p);self.assertEqual(b.cards['enemy'][2],m.HAND);self.assertEqual(b.cards['other_blocker'][2],m.GRAVE);self.assertEqual(b.cards['source'][2],m.FIELD)
            i=next(i for i,s in enumerate(b.steps) if s['op']=='cast' and s['ref']=='bounce');self.assertEqual(sum(s['op']=='block' and s['value']==1 for s in b.steps[:i]),2)
            self.assertTrue(any(s['op']=='advance_combat' for s in b.steps[:i]));self.assertFalse(any(s['op']=='combat_damage' for s in b.steps[:i]))
            b=self.follow(m.SPEAR,'first_strike',p);self.assertEqual(b.cards['source'][2],m.FIELD);self.assertEqual(b.cards['enemy'][2],m.GRAVE)
            b=self.follow(m.BRAWLER,'combat',p);self.assertEqual(b.cards['source'][2],m.FIELD);self.assertEqual(b.cards['enemy'][2],m.GRAVE);self.assertEqual(b.stats('source'),(3,2))
        b=self.follow(m.SPEAR,'normal_combat');self.assertEqual(b.cards['source'][2],m.GRAVE);self.assertEqual(b.cards['enemy'][2],m.GRAVE)
        b=self.follow(m.SPEAR,'expiry');self.assertEqual(b.cards['source'][2],m.GRAVE)
    def test_glorybringer_actual_damage_boundary_target_scope_and_haste(self):
        for p in (0,1):
            b=self.follow(m.GLORY,'fresh',p);first=next(i for i,s in enumerate(b.steps) if s['op']=='attack' and s['ref']=='source');self.assertFalse(any(s['op']=='advance_turn' for s in b.steps[:first]));self.assertEqual(b.life[1-p],16)
            declared=next(i for i,s in enumerate(b.steps) if s['op']=='finish_attackers');dealt=next(i for i,s in enumerate(b.steps) if s['op']=='combat_damage')
            self.assertFalse(any(s['op']=='assert_card' and s['ref']=='enemy' and s['property']=='damage' for s in b.steps[declared:dealt]))
            self.assertTrue(any(s['op']=='assert_card' and s['ref']=='enemy' and s['property']=='damage' and s['value']==4 for s in b.steps[dealt:]));self.assertEqual(b.cards['enemy'][2],m.FIELD)
            for mode in ('dragon_only','no_opposing_creature'):
                if p==1:
                    self.assertNotIn(f'{mode}_1',self.enrolled(m.GLORY));continue
                b=self.follow(m.GLORY,mode,p);self.assertFalse(any(s['op']=='choose_target' for s in b.steps));self.assertEqual(b.life[1-p],16)
                declared=next(i for i,s in enumerate(b.steps) if s['op']=='finish_attackers');untap=next(i for i,s in enumerate(b.steps) if i>declared and s['op']=='untap_step' and s['player']==p)
                self.assertEqual(next(s['value'] for s in b.steps[untap:] if s['op']=='assert_card' and s['ref']=='source' and s['property']=='tapped'),1)
    def test_printed_trample_team_scope_and_exact_repeated_draw(self):
        for p in (0,1):
            b=self.follow(m.ENTANGLER,'trample',p);self.assertEqual(b.life[1-p],17);self.assertEqual(b.cards['enemy'][2],m.HAND);self.assertEqual(b.stats('source'),(2,1));self.assertTrue(any(s['op']=='assert_card' and s['ref']=='source' and s['property']=='blocked' and s['value']==1 for s in b.steps))
            b=self.follow(m.ELITE,'group',p);self.assertEqual(b.life[1-p],16);self.assertEqual(b.stats('resting'),(2,2))
            self.assertTrue(any(s['op']=='assert_card' and s['ref']=='resting' and s['property']=='power' and s['value']==3 for s in b.steps))
            b=self.follow(m.ELITE,'defensive_flying',p);self.assertEqual(b.cards['source'][2],m.FIELD);self.assertEqual(b.cards['enemy'][2],m.GRAVE)
            b=self.follow(m.NAGA,'repeat',p);self.assertEqual(b.life[1-p],16);self.assertEqual(len(b.deck),0);self.assertEqual(b.cards['deck0'][2],m.HAND);self.assertEqual(b.cards['deck1'][2],m.HAND)
        b=self.follow(m.ENTANGLER,'printed_trample');self.assertEqual(b.life[1],18);self.assertEqual(b.cards['source'][2],m.FIELD)

    def test_supported_home_scope_preserves_human_action_and_holds_AI_intent(self):
        total=0
        for n,x in m.profiles()['sources'].items():
            c=x['registry']['csvid'];all_variants=set(m.variants(m.classify(self.oracle[n],c)));selected=set(self.enrolled(c));total+=len(selected)
            expected=all_variants-({'dragon_only_1','no_opposing_creature_1'} if c==m.GLORY else set())
            self.assertEqual(selected,expected)
        self.assertEqual(total,217)
        for mode in ('dragon_only','no_opposing_creature'):
            self.assertIn(f'{mode}_0',self.enrolled(m.GLORY));b=self.follow(m.GLORY,mode,0)
            self.assertEqual(sum(s['op']=='choose_trigger_source' for s in b.steps),1)
            self.assertTrue(any(s['op']=='assert_card' and s['ref']=='source' and s['property']=='tapped' and s['value']==1 for s in b.steps))

if __name__=='__main__':unittest.main()
