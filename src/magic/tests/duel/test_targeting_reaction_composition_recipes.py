"""Ordinary discovery guards for targeting-reaction action and Oracle contracts."""
from pathlib import Path
import copy,json,sys,unittest
STAGE=Path(__file__).resolve().parent
ROOT=next(p for p in STAGE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file())
sys.path[:0]=[str(STAGE),str(ROOT/'src/magic/tests/duel')]
import targeting_reaction_composition_recipes as m
class TargetingGuards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from generate_cases import registry
        cls.rows={r['name']:r for r in registry()if r['kind']!='internal'}
        cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];cls.cases=[]
        for n,p in m.profiles()['sources'].items():
            s=m.classify(cls.oracle[n],p['registry']['csvid']);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=cls.oracle[n]['oracle_text'],variants=m.variants(s))
            cls.cases+=m.expand(n,s['csvid'],d,s,d['variants'],cls.rows,cls.oracle)
        cls.byname={c['name']:c for c in cls.cases}
    def case(self,c,mode,p=0):return self.byname[m.label(c,mode,p)]
    def test_whole_source_records(self):
        m.validate_witnesses(self.oracle,self.rows)
        for n,p in m.profiles()['sources'].items():
            bad=copy.deepcopy(self.oracle[n]);bad['oracle_text']+='\nFlying'
            with self.assertRaises(ValueError):m.classify(bad,p['registry']['csvid'])
    def test_witness_registry_mutation(self):
        r=copy.deepcopy(self.rows);r['Twiddle']['handler']='card_dummy'
        with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,r)
    def test_exact_supported_scope(self):
        self.assertEqual(len(self.cases),343)
        for c,modes in m.MODES.items():
            for mode in modes:
                for p in (0,1):self.assertEqual(m.label(c,mode,p)in self.byname,not(p==1 and mode in ('decline','enchanted_one','enchanted_none')))
    def test_no_state_counter_token_callback_fixtures(self):
        for c in self.cases:
            self.assertFalse(any(x.get('state')for x in c['setup']))
            self.assertFalse(any(x['op']in ('set_counter','set_tapped','set_power','reset_death_history','set_card_available')for x in c['steps']))
    def test_real_source_cast_and_payment(self):
        for c in self.cases:
            s=c['steps'];i=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='source');self.assertTrue(any(x['op']=='set_mana'for x in s[:i]))
    def test_real_cast_before_announce(self):
        for c in self.cases:
            s=c['steps']
            for i,x in enumerate(s):
                if x['op']=='announce_spell':self.assertTrue(any(y['op']=='cast'and y.get('ref')==x['ref']for y in s[:i]))
    def test_ability_uses_paid_aged_provider(self):
        for c in self.cases:
            s=c['steps']
            for i,x in enumerate(s):
                if x['op']=='activate'and x['ref']=='pinger':
                    cast=next(j for j,y in enumerate(s[:i])if y['op']=='cast'and y.get('ref')=='pinger');self.assertEqual(sum(y['op']=='advance_turn'for y in s[cast:i]),2)
    def test_real_targeting_seat_scope(self):
        for p in (0,1):
            c=self.case(m.DARU,'source_foe',p);self.assertEqual(next(x['player']for x in c['setup']if x['ref']=='trigger0'),1-p)
            c=self.case(m.DARU,'source_own',p);self.assertEqual(next(x['player']for x in c['setup']if x['ref']=='trigger0'),p)
    def test_own_cleric_and_foreign_cleric(self):
        for mode,ref,p in [('ally_cleric','ally',0),('enemy_cleric','enemy',1)]:
            self.assertTrue(any(x['ref']==ref and x['name']=='Soulmender'and x['player']==p for x in self.case(m.DARU,mode)['setup']))
    def test_wild_enchantment_and_typed_negatives(self):
        s=self.case(m.WILD,'aura')['steps'];self.assertTrue(any(x['op']=='cast'and x.get('ref')=='trigger0'for x in s))
        self.assertFalse(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')in ('power','toughness','sick')for x in s))
        c=self.case(m.WILD,'aura');self.assertEqual(next(x['name']for x in c['setup']if x['ref']=='trigger0'),'Holy Strength')
    def test_hybrid_exact_pools(self):
        for mode,pool in [('foe_spell',(1,3,0,0,0,0)),('hybrid_red',(1,0,0,0,3,0)),('hybrid_mixed',(1,2,0,0,1,0))]:
            b=m.Board(self.rows['Ashenmoor Liege'],mode,0,self.rows,self.oracle);self.assertEqual(tuple(b.fee()),pool)
            self.assertFalse(any(s['op']=='choose_payment'for s in self.case(m.LIEGE,mode)['steps']))
    def test_raynes_genuine_human_draw_choices(self):
        for mode,value in [('enchanted_two',2),('enchanted_one',1),('enchanted_none',0)]:
            s=self.case(m.RAYNE,mode)['steps'];self.assertTrue(any(x['op']=='choose_number'and x['player']==0 and x['value']==value for x in s));self.assertTrue(any(x['op']=='choose_trigger_source'for x in s))
        s=self.case(m.RAYNE,'enchanted_two',1)['steps'];self.assertFalse(any(x['op']=='choose_number'for x in s))
    def test_raynes_aura_really_cast_and_library_stocked(self):
        c=self.case(m.RAYNE,'enchanted_two',1);self.assertEqual(sum(x['zone']=='library'for x in c['setup']),24)
        s=c['steps'];a=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='enchant');b=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='trigger0');self.assertLess(a,b)
    def test_horobi_indestructible_and_fizzle(self):
        c=self.case(m.HOROBI,'indestructible');self.assertTrue(any(x['ref']=='ally'and x['name']=='Darksteel Myr'for x in c['setup']))
        s=self.case(m.HOROBI,'self_target')['steps'];self.assertTrue(any(x['op']=='choose_target'and x['ref']=='source'for x in s))
    def test_actual_aura_primary_target_and_stats(self):
        s=self.case(m.ARMOR,'host_own_spell')['steps'];i=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='source')
        self.assertTrue(any(x['op']=='choose_target'and x['ref']=='ally'for x in s[:i]));self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='ally'and x.get('property')=='power'and x['value']==6 for x in s))
    def test_gomazoa_real_player_target(self):
        c=self.case(m.GOMAZOA,'own_player');s=c['steps'];self.assertTrue(any(x['op']=='choose_player'and x['value']==0 for x in s))
        self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='tapped'and x['value']==1 for x in s));self.assertTrue(any(x['op']=='choose_trigger_source'for x in s))
        s=self.case(m.GOMAZOA,'ordinary_untap')['steps'];self.assertEqual(sum(x['op']=='untap_step'for x in s),2)
    def test_first_target_has_two_real_spells(self):
        s=self.case(m.GLASS,'second')['steps'];self.assertEqual(sum(x['op']=='cast'and x.get('ref','').startswith('trigger')for x in s),2)
        self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='power'and x['value']==7 for x in s))
    def test_complete_real_combat_and_untap_schemas(self):
        for c in self.cases:
            phase=None
            for x in c['steps']:
                if x['op']=='begin_attackers':self.assertIsNone(phase);phase='declare'
                elif x['op']=='advance_combat':self.assertEqual(phase,'declare');phase='damage'
                elif x['op']=='combat_damage':self.assertEqual(phase,'damage');phase='end'
                elif x['op']=='end_combat':self.assertEqual(phase,'end');phase=None
                elif x['op']=='untap_step':self.assertEqual(set(x),{'op','player'})
            self.assertIsNone(phase)
    def test_temporary_bonuses_and_replay(self):
        for cid in m.MODES:
            seq=self.case(cid,'replay')['steps']
            for op in ('capture','restore','record_state','ai_roundtrip','assert_recorded_state'):self.assertTrue(any(x['op']==op for x in seq))
        for cid in (m.DARU,m.WILD,m.ARMOR):self.assertTrue(any(x['op']=='cleanup'for x in self.case(cid,'expiry')['steps']))
    def test_explicit_holds_and_zero_residual(self):
        for c in self.cases:
            self.assertTrue(c['_recipe']['untested_components']);self.assertEqual(c['steps'][-1],dict(op='assert_unused_choices',value=0))
            self.assertFalse(any(x['op']in ('assert_card_name','assert_attachment')for x in c['steps']))
    def test_aura_target_uses_legal_nonland_return(self):
        for p in (0,1):
            c=self.case(m.ARMOR,'aura_target',p);self.assertEqual(next(x['name']for x in c['setup']if x['ref']=='trigger0'),'Disperse')
            self.assertTrue(any(x['op']=='choose_target'and x.get('ref')=='source'for x in c['steps']))
    def test_after_source_return_later_target_is_live_ally(self):
        for p in (0,1):
            seq=self.case(m.LIEGE,'source_removed',p)['steps'];i=next(i for i,x in enumerate(seq)if x['op']=='cast'and x['ref']=='remove')
            self.assertTrue(any(x['op']=='choose_target'and x['ref']=='ally'for x in seq[i:]))

    def test_shared_handler_preserves_actual_flying_card(self):
        self.assertEqual(self.rows['Angelic Protector']['handler'],self.rows['Task Force']['handler'])
        self.assertIn('Flying',m.profiles()['sources']['Angelic Protector']['oracle']['keywords'])
        self.assertTrue(any(x['op']=='block'and x['value']==0 for x in self.case(m.ANGEL,'flying_ground')['steps']))
    def test_opaline_actual_optional_spell_draw(self):
        c=self.case(m.OPALINE,'own_target');self.assertTrue(any(x['name']=='Metallic Sliver'and x['ref']=='ally'for x in c['setup']))
        self.assertTrue(any(x['op']=='choose_trigger_source'for x in c['steps']))
        self.assertFalse(any(x['op']=='choose_trigger_source'for x in self.case(m.OPALINE,'ability')['steps']))
    def test_runtime_wolf_has_whole_source_pin(self):
        self.assertEqual(m.profiles()['native_tokens']['Wolf']['producer_oracle'],self.oracle['Silverfur Partisan'])
        c=self.case(m.SILVERFUR,'source_spell');self.assertFalse(any(x['name']=='Wolf'for x in c['setup']))
        self.assertTrue(any(x['op']=='bind_permanent_copy'and x['ref']=='wolf0'for x in c['steps']))
    def test_real_werewolf_and_changeling_predicates(self):
        for mode,name in [('own_werewolf','Lesser Werewolf'),('changeling','Woodland Changeling')]:
            self.assertTrue(any(x['name']==name and x['ref']=='ally'for x in self.case(m.SILVERFUR,mode)['setup']))
    def test_prison_lock_starts_after_real_host_attack(self):
        seq=self.case(m.PRISON,'own_untap')['steps'];i=next(i for i,x in enumerate(seq)if x['op']=='attack'and x['ref']=='ally')
        self.assertTrue(any(x['op']=='combat_damage'for x in seq[i:]));self.assertGreaterEqual(sum(x['op']=='untap_step'for x in seq[i:]),2)
        self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='ally'and x.get('property')=='tapped'and x['value']==1 for x in seq[i:]))
    def test_kira_independent_two_creatures(self):
        seq=self.case(m.KIRA,'two_creatures')['steps'];self.assertTrue(any(x['op']=='choose_target'and x['ref']=='ally'for x in seq));self.assertTrue(any(x['op']=='choose_target'and x['ref']=='source'for x in seq))
        self.assertEqual(sum(x['op']=='cast'and x.get('ref','').startswith('trigger')for x in seq),2)

    def test_kira_uses_ordinary_resolution_for_early_countered_object(self):
        for mode in ('self_first','ally_first','foe_first','second','two_creatures','next_turn','replay'):
            for p in (0,1):
                seq=self.case(m.KIRA,mode,p)['steps'];self.assertFalse(any(x['op']=='announce_spell'and x.get('ref','').startswith('trigger')for x in seq))
                self.assertTrue(any(x['op']=='cast'and x.get('ref','').startswith('trigger')for x in seq));self.assertTrue(any(x['op']=='resolve'for x in seq))
    def test_kira_countered_preserves_rule_grave_expectation(self):
        for p in (0,1):
            seq=self.case(m.KIRA,'countered',p)['steps'];self.assertFalse(any(x['op']=='resolve_response'for x in seq))
            self.assertTrue(any(x['op']=='assert_zone_multiplicity'and x['player']==p and x['zone']=='graveyard'and x['index']==m.KIRA and x['value']==1 for x in seq))
    def test_other_cards_keep_explicit_announcements(self):
        seq=self.case(m.OPALINE,'own_target')['steps'];self.assertTrue(any(x['op']=='announce_spell'and x.get('ref')=='trigger0'for x in seq))

if __name__=='__main__':unittest.main()
