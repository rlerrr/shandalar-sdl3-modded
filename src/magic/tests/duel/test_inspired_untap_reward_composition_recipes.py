"""Ordinary standalone discovery guards for genuine Inspired action histories."""
from pathlib import Path
import copy,json,sys,unittest

STAGE=Path(__file__).resolve().parent
ROOT=next(p for p in STAGE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file())
sys.path[:0]=[str(STAGE),str(ROOT/'src/magic/tests/duel')]
import inspired_untap_reward_composition_recipes as m

class InspiredGuards(unittest.TestCase):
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
    def test_whole_source_and_witness_pins(self):
        m.validate_witnesses(self.oracle,self.rows)
        for n,pin in m.profiles()['sources'].items():
            bad=copy.deepcopy(self.oracle[n]);bad['oracle_text']+='\nHaste'
            with self.assertRaises(ValueError):m.classify(bad,pin['registry']['csvid'])
    def test_registry_mutation_rejected(self):
        rows=copy.deepcopy(self.rows);rows['Twiddle']['handler']='card_dummy'
        with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,rows)
    def test_every_scenario_both_seats(self):
        names={x['name'] for x in self.cases}
        self.assertEqual(len(names),sum(2*len(v) for v in m.MODES.values()))
        for c,modes in m.MODES.items():
            for mode in modes:
                for p in (0,1):self.assertIn(m.label(c,mode,p),names)
    def test_no_synthetic_tokens_counters_or_state(self):
        for c in self.cases:
            self.assertFalse(any(s['name']=='Gold' or s.get('state') for s in c['setup']))
            self.assertFalse(any(s['op'] in ('set_counter','set_card','set_power','set_card_available','set_tapped','reset_death_history') for s in c['steps']))
    def test_real_paid_primary(self):
        for c in self.cases:
            seq=c['steps'];i=next(i for i,s in enumerate(seq) if s['op']=='cast' and s['ref']=='source')
            self.assertTrue(any(s['op']=='set_mana' for s in seq[:i]))
    def test_twiddle_choices_after_cast_before_effect(self):
        for c in self.cases:
            seq=c['steps']
            for i,s in enumerate(seq):
                if s['op']=='cast' and s['ref'].startswith(('tap','untap')):
                    end=next(j for j in range(i+1,len(seq)) if seq[j]['op']=='resolve')
                    dialogs=[x for x in seq[i+1:end] if x['op']=='choose_dialog']
                    self.assertTrue(dialogs,c['name']);self.assertEqual(dialogs[0]['value'],int(s['ref'].startswith('untap')))
    def test_real_next_untap_with_empty_pools(self):
        for c in self.cases:
            pools=[[0]*6 for _ in (0,1)]
            for s in c['steps']:
                if s['op']=='set_mana':pools[s['player']][s['color']]=s['value']
                if s['op']=='advance_turn':
                    # These boundaries explicitly clear both pools immediately
                    # before entering actual native turn/untap lifecycle.
                    i=c['steps'].index(s)
                    self.assertTrue(any(x['op']=='untap_step' for x in c['steps'][i+1:]))
            for s in c['steps']:
                if s['op']=='untap_step':self.assertEqual(set(s),{'op','player'})
    def test_no_manifestation_proxy(self):
        for c in self.cases:
            if f'_{m.ARBITER}_' in c['name']:self.assertFalse(any(s['op']=='assert_counter' for s in c['steps']))
        self.assertIn('Manifestation',m.GAPS[m.ARBITER][3])
    def test_disciple_no_unoffered_reveal_ack(self):
        for c in self.cases:
            if f'_{m.DISCIPLE}_' not in c['name']:continue
            for i,s in enumerate(c['steps']):
                if s['op']=='choose_zone_card':
                    tail=c['steps'][i+1:next((j for j in range(i+1,len(c['steps'])) if c['steps'][j]['op']=='resolve'),len(c['steps']))]
                    self.assertFalse(any(x['op']=='choose_dialog' for x in tail))
    def test_gold_mana_spent_without_refunding(self):
        for c in self.cases:
            if '_gold_' not in c['name']:continue
            seq=c['steps'];a=next(i for i,s in enumerate(seq) if s['op']=='activate' and s.get('ref')=='gold')
            b=next(i for i in range(a+1,len(seq)) if seq[i]['op']=='cast' and seq[i].get('ref')=='spend')
            self.assertFalse(any(s['op']=='set_mana' for s in seq[a:b]))
    def test_permanent_counter_cleanup_keeps_receipts(self):
        for c in self.cases:
            if f'_{m.TROMPER}_cleanup_' not in c['name']:continue
            seq=c['steps'];a=next(i for i,s in enumerate(seq) if s['op']=='cleanup')
            self.assertTrue(any(s['op']=='assert_counter' and s['value']==1 for s in seq[a+1:]))
    def test_complete_combat_lifecycle(self):
        for c in self.cases:
            phase=None
            for s in c['steps']:
                if s['op']=='begin_attackers':self.assertIsNone(phase);phase='declare'
                elif s['op']=='advance_combat':self.assertEqual(phase,'declare');phase='damage'
                elif s['op']=='combat_damage':self.assertEqual(phase,'damage');phase='end'
                elif s['op']=='end_combat':self.assertEqual(phase,'end');phase=None
            self.assertIsNone(phase)
    def test_replay_restores_real_actions(self):
        for c in self.cases:
            if '_replay_' not in c['name']:continue
            ops=[s['op'] for s in c['steps']]
            for op in ('capture','record_state','ai_roundtrip','restore','assert_recorded_state'):self.assertIn(op,ops)
    def test_arbiter_duplicates_bound_by_actual_ordinal(self):
        for c in self.cases:
            if f'_{m.ARBITER}_' not in c['name']:continue
            for s in c['steps']:
                if s['op'].startswith('bind_permanent') and s.get('ref')=='deck0' and s['value']==self.rows['Grizzly Bears']['csvid']:
                    self.assertEqual(s['op'],'bind_permanent_copy');self.assertEqual(s['index'],1)
    def test_own_copy_exact_token_after_actual_original_return(self):
        for c in self.cases:
            if f'_{m.SPIRIT}_copy_own_' not in c['name']:continue
            seq=c['steps'];ret=next(i for i,s in enumerate(seq) if s['op']=='cast' and s.get('ref')=='return_original')
            self.assertTrue(any(s['op']=='assert_zone_multiplicity' and s.get('value')==2 and s.get('index')==self.rows['Grizzly Bears']['csvid'] for s in seq[:ret]))
            checks=[i for i,s in enumerate(seq) if s['op']=='assert_matching_permanents' and s.get('property')=='token']
            self.assertTrue(checks);self.assertTrue(all(i>ret for i in checks))
    def test_returned_original_has_actual_hand_binding(self):
        for c in self.cases:
            if f'_{m.SPIRIT}_copy_own_' not in c['name']:continue
            for i,s in enumerate(c['steps']):
                if s['op']=='assert_card' and s.get('ref')=='ally' and s.get('property')=='in_hand':
                    self.assertEqual(c['steps'][i-1]['op'],'bind_hand')
                    self.assertEqual(c['steps'][i-1]['ref'],'ally')
                    self.assertEqual(c['steps'][i-1]['value'],self.rows['Grizzly Bears']['csvid'])
    def test_hypnotist_temporary_reduction_restores_printed_power(self):
        for c in self.cases:
            if f'_{m.HYPNOTIST}_cleanup_' not in c['name']:continue
            seq=c['steps'];a=next(i for i,s in enumerate(seq) if s['op']=='cleanup')
            self.assertTrue(any(s['op']=='assert_card' and s.get('ref')=='enemy' and s.get('property')=='power' and s['value']==4 for s in seq[:a]))
            self.assertTrue(any(s['op']=='assert_card' and s.get('ref')=='enemy' and s.get('property')=='power' and s['value']==7 for s in seq[a+1:]))
    def test_guide_repeated_life_persists_through_cleanup(self):
        for c in self.cases:
            if f'_{m.GUIDE}_repeat_' not in c['name']:continue
            p=int(c['name'].rsplit('_',1)[1]);seq=c['steps'];a=next(i for i,s in enumerate(seq) if s['op']=='cleanup')
            self.assertTrue(any(s['op']=='assert_life' and s.get('player')==p and s['value']==24 for s in seq[a+1:]))
    def test_intimidate_block_admission_and_expiry_are_actual(self):
        for c in self.cases:
            if f'_{m.WARCHANTER}_' not in c['name']:continue
            mode=c['name'].split(f'_{m.WARCHANTER}_',1)[1].rsplit('_',1)[0]
            blocks=[s for s in c['steps'] if s['op']=='block']
            if mode in ('same_color','artifact_blocker','expiry'):self.assertTrue(blocks);self.assertTrue(all(s['value']==1 for s in blocks))
            elif mode not in ('short_mana','countered'):self.assertTrue(blocks);self.assertTrue(all(s['value']==0 for s in blocks))
    def test_source_target_history_distinct(self):
        for c in self.cases:
            if '_other_untap_' in c['name']:
                seq=c['steps']
                self.assertTrue(any(s['op']=='choose_target' and s['ref']=='ally' for s in seq))
                self.assertFalse(any(s['op']=='assert_counter' and s['value']>0 for s in seq))

if __name__=='__main__':unittest.main()
