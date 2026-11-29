"""Standalone discovery checks of real damage-reward fixture contracts."""
from pathlib import Path
import copy,json,sys,unittest
STAGE=Path(__file__).resolve().parent
ROOT=next(p for p in STAGE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file())
sys.path[:0]=[str(STAGE),str(ROOT/'src/magic/tests/duel')]
import damage_received_reward_composition_recipes as m

class DamageRewardGuards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from generate_cases import registry
        cls.rows={r['name']:r for r in registry() if r['kind']!='internal'}
        cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards']
        cls.cases=[]
        for n,pin in m.profiles()['sources'].items():
            s=m.classify(cls.oracle[n],pin['registry']['csvid'])
            d=dict(family=m.FAMILY,version=2,params=s,oracle_text=cls.oracle[n]['oracle_text'],variants=m.variants(s))
            cls.cases+=m.expand(n,s['csvid'],d,s,d['variants'],cls.rows,cls.oracle)
        cls.byname={c['name']:c for c in cls.cases}
    def case(self,c,mode,p=0):return self.byname[m.label(c,mode,p)]
    def test_whole_source_oracle(self):
        m.validate_witnesses(self.oracle,self.rows)
        for n,pin in m.profiles()['sources'].items():
            bad=copy.deepcopy(self.oracle[n]);bad['oracle_text']+='\nHaste'
            with self.assertRaises(ValueError):m.classify(bad,pin['registry']['csvid'])
    def test_witness_registry_mutation_rejected(self):
        rows=copy.deepcopy(self.rows);rows['Shock']['handler']='card_dummy'
        with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,rows)
    def test_runtime_native_tokens_have_real_producers(self):
        self.assertEqual(set(m.profiles()['native_tokens']),{'Insect','Soldier'})
        self.assertEqual(m.profiles()['native_tokens']['Insect']['producer_oracle'],self.oracle['Hornet Nest'])
        self.assertEqual(m.profiles()['copies']['Polyraptor']['producer_oracle'],self.oracle['Polyraptor'])
    def test_supported_seats_and_holds(self):
        self.assertEqual(len(self.cases),305)
        for c,modes in m.MODES.items():
            for mode in modes:
                for p in (0,1):
                    self.assertEqual(m.label(c,mode,p) in self.byname,not(mode=='decline' and p==1))
    def test_no_synthetic_damage_tokens_or_counter_setup(self):
        for c in self.cases:
            self.assertFalse(any(x.get('state') or x['name'] in m.TOKEN_SPECS for x in c['setup']))
            self.assertFalse(any(x['op'] in ('set_counter','set_card','set_tapped','set_power','reset_death_history') for x in c['steps']))
    def test_sources_are_paid_real_casts(self):
        for c in self.cases:
            if '_provider_absent_' in c['name']:continue
            i=next(i for i,s in enumerate(c['steps']) if s['op']=='cast' and s['ref']=='source')
            self.assertTrue(any(s['op']=='set_mana' for s in c['steps'][:i]))
    def test_rite_is_real_enchantment(self):
        for c in self.cases:
            if f'_{m.RITE}_' not in c['name']:continue
            self.assertFalse(any(s['op']=='assert_card' and s.get('ref')=='source' and s.get('property') in ('power','toughness','sick') for s in c['steps']))
        self.assertIn('Enchantment',m.profiles()['sources']['Rite of Passage']['oracle']['type_line'])
    def test_optional_human_source_qualified(self):
        for cid in (m.SPROUT,m.PRIEST):
            s=self.case(cid,'accept' if cid==m.SPROUT else 'destroy_creature')['steps']
            self.assertTrue(any(x['op']=='choose_trigger_source' and x['player']==0 for x in s))
            s=self.case(cid,'decline')['steps']
            self.assertFalse(any(x['op']=='choose_trigger_source' for x in s))
    def test_actual_foreign_damage_actor(self):
        for cid in m.MODES:
            for p in (0,1):
                c=self.case(cid,'foe_damage',p)
                self.assertEqual(next(x['player'] for x in c['setup'] if x['ref']=='hit0'),1-p)
                self.assertTrue(any(x['op']=='cast' and x.get('ref')=='hit0' and x['value']==1 for x in c['steps']))
    def test_survival_growth_is_paid_before_damage(self):
        for cid,mode in ((m.SPROUT,'accept'),(m.HORNET,'grown_two'),(m.PRIEST,'destroy_creature'),(m.SIEGE,'grown_two')):
            s=self.case(cid,mode)['steps'];g=next(i for i,x in enumerate(s) if x['op']=='cast' and x.get('ref')=='grow');h=next(i for i,x in enumerate(s) if x['op']=='cast' and x.get('ref')=='hit0')
            self.assertLess(g,h)
    def test_one_damage_uses_aged_real_pinger(self):
        for cid,mode in ((m.SIEGE,'ping_one'),(m.HORNET,'one'),(m.POLY,'one')):
            s=self.case(cid,mode)['steps'];i=next(i for i,x in enumerate(s) if x['op']=='activate' and x.get('ref')=='pinger')
            self.assertEqual(sum(x['op']=='advance_turn' for x in s[:i]),2)
            self.assertTrue(any(x['op']=='cast' and x.get('ref')=='pinger' for x in s[:i]))
    def test_prevention_is_actual_spell(self):
        for cid in m.MODES:
            s=self.case(cid,'prevented')['steps']
            self.assertTrue(any(x['op']=='cast' and x.get('ref')=='prevent' for x in s))
            self.assertFalse(any(x['op']=='choose_trigger_source' for x in s))
    def test_original_is_really_returned_before_copy_token_assert(self):
        for cid,mode in ((m.POLY,'two'),(m.SPROUT,'accept')):
            s=self.case(cid,mode)['steps'];i=next(i for i,x in enumerate(s) if x['op']=='cast' and x.get('ref')=='return_natural')
            self.assertFalse(any(x['op']=='assert_matching_permanents' and x.get('index')==cid for x in s[:i]))
            self.assertTrue(any(x['op']=='assert_matching_permanents' and x.get('property')=='token' for x in s[i:]))
    def test_sacrifice_actual_chooser_only(self):
        for p in (0,1):
            s=self.case(m.SILVER,'creature',p)['steps']
            choices=[x for x in s if x['op']=='choose_target' and x.get('ref')=='fodder']
            self.assertEqual(len(choices),int(p==1))
            if choices:self.assertEqual(choices[0]['player'],0)
    def test_linked_return_has_actual_source_departure(self):
        s=self.case(m.TRAP,'source_bounce')['steps'];i=next(i for i,x in enumerate(s) if x['op']=='cast' and x.get('ref')=='return_source')
        self.assertTrue(any(x['op']=='bind_permanent' and x.get('ref')=='victim0' for x in s[i:]))
        s=self.case(m.RITE,'source_removed')['setup'];self.assertEqual(next(x['name'] for x in s if x['ref']=='return_source'),'Disperse')
    def test_completed_combat_and_untap_schemas(self):
        for c in self.cases:
            phase=None
            for s in c['steps']:
                if s['op']=='begin_attackers':self.assertIsNone(phase);phase='declaration'
                elif s['op']=='advance_combat':self.assertEqual(phase,'declaration');phase='damage'
                elif s['op']=='combat_damage':self.assertEqual(phase,'damage');phase='end'
                elif s['op']=='end_combat':self.assertEqual(phase,'end');phase=None
                elif s['op']=='untap_step':self.assertEqual(set(s),{'op','player'})
            self.assertIsNone(phase)
    def test_replay_preserves_actual_actions(self):
        for cid in m.MODES:
            s=self.case(cid,'replay')['steps']
            for op in ('capture','record_state','ai_roundtrip','restore','assert_recorded_state'):self.assertTrue(any(x['op']==op for x in s))
            self.assertEqual(sum(x['op']=='cast' and x.get('ref')=='hit0' for x in s),2)
    def test_observer_gaps_and_zero_residual(self):
        for c in self.cases:
            self.assertTrue(c['_recipe']['untested_components'])
            self.assertFalse(any(x['op']=='assert_card_name' for x in c['steps']))
            self.assertEqual(c['steps'][-1],dict(op='assert_unused_choices',value=0))

    def test_draw_amount_is_one_card_per_episode(self):
        for mode,wanted in [('two',1),('three',1),('repeat',2)]:
            seq=self.case(m.RIPJAW,mode)['steps']
            binds={x['ref'] for x in seq if x['op']=='bind_hand' and x['ref'].startswith('deck')}
            self.assertEqual(len(binds),wanted)
    def test_drawn_fog_is_rebound_before_spending(self):
        seq=self.case(m.RIPJAW,'draw_spend')['steps'];i=next(i for i,x in enumerate(seq) if x['op']=='cast' and x.get('ref')=='deck0')
        self.assertTrue(any(x['op']=='bind_hand' and x['ref']=='deck0' for x in seq[:i]))
    def test_ants_optional_and_ground_combat(self):
        seq=self.case(m.ANTS,'two')['steps'];self.assertTrue(any(x['op']=='choose_trigger_source' for x in seq))
        seq=self.case(m.ANTS,'decline')['steps'];self.assertFalse(any(x['op']=='choose_trigger_source' for x in seq))
        seq=self.case(m.ANTS,'ground_block')['steps'];self.assertTrue(any(x['op']=='block' and x['value']==1 for x in seq))
    def test_wall_real_block_and_life_cleanup(self):
        seq=self.case(m.HOPE,'block')['steps'];self.assertTrue(any(x['op']=='block' and x['ref']=='source' and x['value']==1 for x in seq))
        seq=self.case(m.HOPE,'cleanup')['steps'];i=next(i for i,x in enumerate(seq) if x['op']=='cleanup')
        self.assertTrue(any(x['op']=='assert_life' and x['player']==0 and x['value']==22 for x in seq[i:]))
    def test_sliver_recipients_are_real_typed_cards(self):
        for mode,ref,name,owner in [('own_sliver','ally','Metallic Sliver',0),('enemy_sliver','enemy','Metallic Sliver',1),('changeling','ally','Woodland Changeling',0)]:
            c=self.case(m.FUNGUS,mode);self.assertTrue(any(x['ref']==ref and x['name']==name and x['player']==owner for x in c['setup']))
            self.assertTrue(any(x['op']=='assert_counter' and x['ref']==ref and x['value']==1 for x in c['steps']))
    def test_second_provider_paid_and_one_really_removed(self):
        seq=self.case(m.FUNGUS,'two_providers')['steps'];self.assertTrue(any(x['op']=='cast' and x['ref']=='provider2' and x['value']==1 for x in seq))
        self.assertTrue(any(x['op']=='assert_counter' and x['ref']=='ally' and x['value']==2 for x in seq))
        seq=self.case(m.FUNGUS,'one_removed')['steps'];i=next(i for i,x in enumerate(seq) if x['op']=='cast' and x['ref']=='return_source')
        self.assertTrue(any(x['op']=='cast' and x['ref']=='hit0' for x in seq[i:]))

if __name__=='__main__':unittest.main()
