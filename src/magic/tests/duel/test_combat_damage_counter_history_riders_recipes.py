"""Self-contained ordinary discovery guards; only source-relative profile data."""
from pathlib import Path
import json,copy,sys,unittest
S=Path(__file__).resolve().parent;ROOT=next(p for p in S.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(S),str(ROOT/'src/magic/tests/duel')]
import combat_damage_counter_history_riders_recipes as m
class Guards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from generate_cases import registry
        cls.rows={r['name']:r for r in registry()if r['kind']!='internal'};cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];cls.cases=[]
        for cid in m.MODES:
            name=next(n for n,x in cls.rows.items()if x['csvid']==cid);s=m.classify(cls.oracle[name],cid);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=cls.oracle[name]['oracle_text'],variants=m.variants(s));cls.cases+=m.expand(name,cid,d,s,d['variants'],cls.rows,cls.oracle)
    def test_exact_seven_whole_primaries(self):m.validate_witnesses(self.oracle,self.rows);self.assertEqual(len(self.cases),197);self.assertEqual(len(m.profiles()['sources']),8)
    def test_mutated_whole_record_is_rejected(self):
        for n,x in m.profiles()['sources'].items():
            r=copy.deepcopy(x['oracle']);r['oracle_text']+=' Flying'
            with self.assertRaises(ValueError):m.classify(r,x['registry']['csvid'])
    def test_real_legal_main_paid_casts(self):
        for c in self.cases:
            owner=next(x['player']for x in c['setup']if x['ref']=='source');active=None
            for s in c['steps']:
                if s['op']=='turn':active=s['player']
                if s['op']=='cast'and s.get('ref')in ('source','vampire','other')and s['value']==1:self.assertEqual(active,next(x['player']for x in c['setup']if x['ref']==s['ref']))
    def test_no_synthetic_history_flags_or_tokens(self):
        for c in self.cases:
            self.assertFalse(any(x.get('state')for x in c['setup']));self.assertFalse(any(x['op']in ('set_counter','set_tapped','set_power','set_card_available','set_trap','set_renowned')for x in c['steps']))
    def test_actual_paid_damage_precedes_bloodthirst_source(self):
        for c in [x for x in self.cases if x['name'] in {m.label(c,mode,p)for c,mode,p in m.CONTROL}]:
            if c['card']in ('Bloodlord of Vaasgoth','Lurking Crocodile','Petrified Wood-Kin','Skarrgan Pit-Skulk'):
                s=c['steps'];self.assertLess(next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='hit'),next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='source'));self.assertTrue(any(x['op']=='assert_life'and x['value']==18 for x in s))
    def test_counter_observer_only_after_actual_resolve(self):
        for c in self.cases:
            s=c['steps']
            if 'short_fee'in c['name']:continue
            first=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='source');r=next(i for i,x in enumerate(s[first:],first)if x['op']in ('resolve','resolve_response'));self.assertFalse(any(x['op']=='assert_counter'for x in s[:r]))
    def test_complete_combat_and_scheduled_aging(self):
        for c in self.cases:
            s=c['steps'];ops=[x['op']for x in s]
            if 'combat_damage'in ops:self.assertGreaterEqual(ops.count('advance_scheduled_turn'),2);self.assertLess(ops.index('advance_combat'),ops.index('combat_damage'));self.assertLess(ops.index('combat_damage'),ops.index('end_combat'))
    def test_actual_vampire_spell_grant(self):
        s=next(c['steps']for c in self.cases if c['card']=='Bloodlord of Vaasgoth');self.assertTrue(any(x['op']=='cast'and x['ref']=='vampire'for x in s));self.assertTrue(any(x['op']=='assert_counter'and x['ref']=='vampire'and x['value']==3 for x in s))
    def test_actual_renown_equipment_choice_and_shuffle(self):
        s=next(c['steps']for c in self.cases if c['card']=='Relic Seeker');self.assertTrue(any(x['op']=='choose_trigger'for x in s));self.assertTrue(any(x['op']=='choose_zone_card'and x['value']==self.rows['Bonesplitter']['csvid']for x in s));self.assertTrue(any(x['op']=='assert_shuffle_count'and x['value']==1 for x in s))
    def test_mandatory_wardens_draw_is_physical(self):
        s=next(c['steps']for c in self.cases if c['card']=='Valeron Wardens');self.assertTrue(any(x['op']=='assert_zone_multiplicity'and x['zone']=='hand'and x['index']==self.rows['Forest']['csvid']and x['value']==1 for x in s));self.assertTrue(any(x['op']=='assert_counter'and x['value']==2 for x in s))
    def test_no_stale_or_unused_protocol_and_plus1_only(self):
        for c in self.cases:
            self.assertEqual(c['steps'][-1],dict(op='assert_unused_choices',value=0));self.assertTrue(all(x['counter_kind']=='plus1'for x in c['steps']if x['op']=='assert_counter'))
    def case(self,c,mode,p=0):return next(x for x in self.cases if x['name']==m.label(c,mode,p))
    def test_prior_turn_uses_scheduled_history_and_real_later_cast(self):
        for cid in (m.LORD,m.CROC,m.WOOD,m.SKULK):
            ops=[x['op']for x in self.case(cid,'prior_turn')['steps']];self.assertEqual(ops.count('advance_scheduled_turn'),2);self.assertNotIn('advance_turn',ops)
            self.assertTrue(any(x['op']=='assert_counter'and x['ref']=='source'and x['value']==0 for x in self.case(cid,'prior_turn')['steps']))
    def test_physical_opponent_scope_and_actual_enemy_cast(self):
        c=self.case(m.LORD,'enemy_vampire');s=c['steps'];self.assertEqual(next(x['player']for x in c['setup']if x['ref']=='vampire'),1);self.assertTrue(any(x['op']=='cast'and x['ref']=='foreign_hit'for x in s));self.assertTrue(any(x['op']=='assert_counter'and x['ref']=='vampire'and x['value']==0 for x in s))
    def test_noncombat_source_is_real_souls_fire(self):
        for cid in (m.GOBLIN,m.RELIC,m.WARDENS):
            c=self.case(cid,'noncombat');s=c['steps'];self.assertTrue(any(x['name']=="Soul's Fire"for x in c['setup']));self.assertNotIn('combat_damage',[x['op']for x in s]);self.assertTrue(any(x['op']=='assert_counter'and x['value']==0 for x in s))
    def test_protection_cannot_counter_and_real_sorcery_reentry(self):
        self.assertTrue(any(x['op']=='cast_response'for x in self.case(m.WOOD,'uncounterable')['steps']))
        for mode,n in [('protection_instant','Volcanic Fallout'),('sorcery_damage','Pyroclasm'),('recast','Eye of Nowhere')]:self.assertTrue(any(x['name']==n for x in self.case(m.WOOD,mode)['setup']))
    def test_basic_nonbasic_and_own_island_are_distinct(self):
        for mode,n,p in [('island_basic','Island',1),('island_nonbasic','Underground Sea',1),('own_island','Island',0)]:self.assertTrue(any(x['ref']=='walk_land'and x['name']==n and x['player']==p for x in self.case(m.CROC,mode)['setup']))
    def test_real_counter_reset_after_physical_recast(self):
        for cid in (m.CROC,m.WOOD,m.SKULK,m.GOBLIN,m.RELIC,m.WARDENS):
            s=self.case(cid,'recast')['steps'];self.assertTrue(any(x['op']=='bind_hand'and x['ref']=='source'for x in s));self.assertEqual(sum(x['op']=='cast'and x['ref']=='source'for x in s),2)
    def test_menace_before_after_and_pair_use_real_declarations(self):
        for mode,allowed in [('menace_before',1),('menace_single',0),('menace_pair',1)]:self.assertTrue(any(x['op']=='block'and x['value']==allowed for x in self.case(m.GOBLIN,mode)['steps']))
        self.assertEqual(sum(x['op']=='block'for x in self.case(m.GOBLIN,'menace_pair')['steps']),2)
    def test_decline_is_human_only_not_forced_ai_policy(self):self.assertIn('decline_0',m.variants(dict(csvid=m.RELIC)));self.assertNotIn('decline_1',m.variants(dict(csvid=m.RELIC)))
    def test_replay_reexecutes_actual_source_cast(self):
        for cid in m.MODES:
            s=self.case(cid,'replay')['steps'];i=next(i for i,x in enumerate(s)if x['op']=='capture');self.assertGreaterEqual(sum(x['op']=='cast'and x['ref']=='source'for x in s[i:]),2);self.assertTrue(any(x['op']=='assert_recorded_state'for x in s))
    def test_wardens_other_and_foreign_actual_renown(self):
        for mode,p in [('other_own',0),('other_foe',1)]:
            c=self.case(m.WARDENS,mode);self.assertEqual(next(x['player']for x in c['setup']if x['ref']=='other'),p);self.assertTrue(any(x['op']=='attack'and x['ref']=='other'for x in c['steps']))
    def test_measured_human_allocations_and_presearch_optional_pass(self):
        s=self.case(m.GOBLIN,'menace_pair')['steps'];self.assertEqual([x['ref']for x in s if x['op']=='choose_target'],['enemy','second'])
        for r in ('enemy','second'):self.assertTrue(any(x['op']=='assert_card'and x.get('ref')==r and x.get('property')=='damage'and x['value']==1 for x in s))
        s=self.case(m.RELIC,'decline')['steps'];self.assertFalse(any(x['op']in ('choose_trigger','choose_zone_card','choose_optional_zone')for x in s));self.assertTrue(any(x['op']=='choose_priority'and x['value']==-2 for x in s));self.assertTrue(all(x['value']==0 for x in s if x['op']=='assert_shuffle_count'))
    def test_independent_wurm_full_identity_and_no_invented_trample(self):
        pin=m.profiles()['sources']['Battering Wurm'];self.assertEqual(pin['registry']['csvid'],8022);self.assertEqual(pin['registry']['handler'],m.profiles()['sources']['Skarrgan Pit-Skulk']['registry']['handler']);self.assertEqual((pin['oracle']['power'],pin['oracle']['toughness'],pin['oracle']['mana_cost']),('4','3','{6}{G}'));self.assertNotIn('Trample',pin['oracle']['keywords'])
    def test_wurm_real_paid_entry_and_counter_stats(self):
        s=self.case(m.WURM,'lower_block')['steps'];self.assertTrue(any(x['op']=='assert_counter'and x['ref']=='source'and x['value']==1 for x in s));self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='power'and x['value']==5 for x in s));self.assertTrue(any(x['op']=='block'and x['value']==0 for x in s))
    def test_wurm_blockers_use_actual_equal_and_higher_power(self):
        for mode,n in [('equal_block','Spined Wurm'),('higher_block','Craw Wurm'),('dynamic_power','Craw Wurm')]:self.assertTrue(any(x['ref']=='enemy'and x['name']==n for x in self.case(m.WURM,mode)['setup']))
if __name__=='__main__':unittest.main()



