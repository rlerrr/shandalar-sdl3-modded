"""Standalone discovery checks for source-qualified Monstrosity fixtures."""
from pathlib import Path
import copy,json,sys,unittest
STAGE=Path(__file__).resolve().parent
ROOT=next(p for p in STAGE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file())
sys.path[:0]=[str(STAGE),str(ROOT/'src/magic/tests/duel')]
import monstrous_activation_rider_composition_recipes as m

class MonstrousGuards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from generate_cases import registry
        cls.rows={r['name']:r for r in registry() if r['kind']!='internal'}
        cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];cls.cases=[]
        for n,pin in m.profiles()['sources'].items():
            s=m.classify(cls.oracle[n],pin['registry']['csvid']);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=cls.oracle[n]['oracle_text'],variants=m.variants(s))
            cls.cases+=m.expand(n,s['csvid'],d,s,d['variants'],cls.rows,cls.oracle)
    def test_exact_whole_source_and_witnesses(self):
        m.validate_witnesses(self.oracle,self.rows)
        for n,pin in m.profiles()['sources'].items():
            bad=copy.deepcopy(self.oracle[n]);bad['oracle_text']+='\nHaste'
            with self.assertRaises(ValueError):m.classify(bad,pin['registry']['csvid'])
    def test_registry_mutation_rejected(self):
        rows=copy.deepcopy(self.rows);rows['Twiddle']['handler']='card_dummy'
        with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,rows)
    def test_full_mode_both_seats(self):
        names={c['name'] for c in self.cases};self.assertEqual(len(names),sum(len(m.variants({'csvid':cid})) for cid in m.MODES))
        for cid,modes in m.MODES.items():
            for mode in modes:
                for p in (0,1):
                    if f'{mode}_{p}' in m.HELD_VARIANTS.get(cid,()):self.assertNotIn(m.label(cid,mode,p),names)
                    else:self.assertIn(m.label(cid,mode,p),names)
    def test_no_constructed_tokens_counters_or_state(self):
        for c in self.cases:
            self.assertFalse(any(s['name']=='Hydra' or s.get('state') for s in c['setup']))
            self.assertFalse(any(s['op'] in ('set_counter','set_card','set_power','set_tapped','set_card_available','reset_death_history') for s in c['steps']))
    def test_unsupported_response_drafts_are_held_not_executed(self):
        self.assertEqual(sum(len(v) for v in m.HELD_VARIANTS.values()),8)
        for c in self.cases:
            self.assertNotIn('_source_bounced_pending_',c['name']);self.assertNotIn('_two_pending_',c['name'])
    def test_ember_shortage_is_unavailable_red(self):
        for c in self.cases:
            if f'_{m.EMBER}_short_mana_' not in c['name']:continue
            p=int(c['name'].rsplit('_',1)[1]);pool=[0]*6
            for s in c['steps']:
                if s['op']=='set_mana' and s['player']==p:pool[s['color']]=s['value']
                if s['op']=='cast' and s.get('ref')=='source':break
            self.assertEqual(pool,[2,0,0,0,1,0])
            self.assertEqual(sum(x['player']==p and x['name']=='Forest' and x['zone']=='battlefield' for x in c['setup']),3)
    def test_domestic_single_x_and_three_green(self):
        n='Domesticated Hydra';b=m.Board(self.rows[n],'x_zero',0,self.rows,self.oracle)
        for x in (0,1,2,3):self.assertEqual(b.fee(x),[x,0,0,3,0,0])
        for c in self.cases:
            if f'_{m.DOMESTIC}_' not in c['name']:continue
            for i,x in enumerate(c['steps']):
                if x['op']=='activate' and x.get('ref')=='source' and x['value']==1:self.assertEqual(c['steps'][i-1]['op'],'choose_x')
    def test_domestic_trample_uses_returned_blocker(self):
        for c in self.cases:
            if f'_{m.DOMESTIC}_' not in c['name']:continue
            seq=c['steps']
            for i,x in enumerate(seq):
                if x['op']=='combat_damage':
                    a=max(j for j in range(i) if seq[j]['op']=='advance_combat')
                    self.assertTrue(any(s['op']=='cast' and s.get('ref')=='return_blocker' for s in seq[a:i]))
    def test_copied_slime_really_activates_before_new_copy(self):
        for c in self.cases:
            if f'_{m.SLIME}_copy_activation_' not in c['name'] and f'_{m.SLIME}_copy_survives_source_' not in c['name']:continue
            seq=c['steps'];a=next(i for i,s in enumerate(seq) if s['op']=='activate' and s.get('ref')=='copy0')
            self.assertTrue(any(s['op']=='assert_counter' and s.get('ref')=='copy0' and s['value']==0 for s in seq[:a]))
            self.assertTrue(any(s['op']=='bind_permanent_copy' and s.get('ref')=='copy1' for s in seq[a+1:]))
            self.assertTrue(any(s['op']=='assert_counter' and s.get('ref')=='copy1' and s['value']==0 for s in seq[a+1:]))
    def test_copy_token_matcher_follows_actual_natural_return(self):
        for c in self.cases:
            if f'_{m.SLIME}_' not in c['name']:continue
            seq=c['steps'];returned=False
            for s in seq:
                if s['op']=='cast' and s.get('ref')=='return_original':returned=True
                if s['op']=='assert_matching_permanents' and s.get('property')=='token':self.assertTrue(returned)
    def test_actual_paid_primary_cast(self):
        for c in self.cases:self.assertTrue(any(s['op']=='cast' and s.get('ref')=='source' for s in c['steps']))
    def test_x_choices_use_real_doubled_fee(self):
        for cid in (m.BROOD,m.POLUK):
            name=next(n for n,p in m.profiles()['sources'].items() if p['registry']['csvid']==cid)
            b=m.Board(self.rows[name],m.DEFAULT[cid],0,self.rows,self.oracle)
            for x in (0,1,2,3):self.assertEqual(b.fee(x),[2*x,0,0,1,0,0])
        for c in self.cases:
            if f'_{m.BROOD}_' in c['name'] or f'_{m.POLUK}_' in c['name']:
                for i,s in enumerate(c['steps']):
                    if s['op'] in ('activate','activate_response') and s.get('ref')=='source' and s['value']==1:
                        self.assertEqual(c['steps'][i-1]['op'],'choose_x')
    def test_variable_repeat_no_unoffered_x(self):
        for c in self.cases:
            if '_repeat_admission_' not in c['name']:continue
            seq=c['steps'];last=max(i for i,s in enumerate(seq) if s['op']=='require_can_activate')
            self.assertEqual(seq[last]['value'],1);self.assertFalse(any(s['op']=='choose_x' for s in seq[last+1:]))
    def test_fixed_repeat_retains_legal_action(self):
        for c in self.cases:
            if '_repeat_action_' not in c['name']:continue
            acts=[s for s in c['steps'] if s['op']=='activate' and s.get('ref')=='source']
            self.assertGreaterEqual(len(acts),2);self.assertTrue(all(s['value']==1 for s in acts))
    def test_sacrifice_chooser_is_actual_human(self):
        for c in self.cases:
            if f'_{m.EMBER}_' not in c['name']:continue
            for s in c['steps']:
                if s['op']=='choose_target' and s.get('ref','').startswith('land'):self.assertEqual(s['player'],0)
    def test_response_actions_have_real_pending_spell_parent(self):
        for c in self.cases:
            for s in c['steps']:
                if s['op']=='cast_response':self.assertEqual(s['ref'],'counter')
                self.assertNotEqual(s['op'],'activate_response')
    def test_damage_settlement_is_actual_paid_damage(self):
        for c in self.cases:
            if f'_{m.POLUK}_' not in c['name']:continue
            for i,s in enumerate(c['steps']):
                if s['op']=='cast' and s.get('ref')=='settle_damage':
                    self.assertTrue(any(x['op']=='choose_target' and x.get('ref')=='source' for x in c['steps'][max(0,i-4):i]))
    def test_kraken_at_most_four_distinct_real_picks(self):
        for c in self.cases:
            if f'_{m.KRAKEN}_' not in c['name']:continue
            choices=[s['ref'] for s in c['steps'] if s['op']=='choose_target' and s.get('ref','').startswith('target')]
            # Later real Twiddle/Unsummon repeats the same ref legitimately;
            # initial group ends at its first actual resolve after activation.
            seq=c['steps'];a=next((i for i,s in enumerate(seq) if s['op']=='activate' and s.get('ref')=='source' and s.get('value')==1),None)
            if a is None:continue
            b=next(i for i in range(a+1,len(seq)) if seq[i]['op']=='resolve')
            picks=[s['ref'] for s in seq[a:b] if s['op']=='choose_target']
            self.assertLessEqual(len(picks),4);self.assertEqual(len(picks),len(set(picks)))
    def test_multi_block_closes_real_damage_lifecycle(self):
        for c in self.cases:
            phase=None
            for s in c['steps']:
                if s['op']=='begin_attackers':self.assertIsNone(phase);phase='declare'
                elif s['op']=='advance_combat':self.assertEqual(phase,'declare');phase='damage'
                elif s['op']=='combat_damage':self.assertEqual(phase,'damage');phase='end'
                elif s['op']=='end_combat':self.assertEqual(phase,'end');phase=None
            self.assertIsNone(phase)
            if '_multi_two_' in c['name'] or '_multi_three_' in c['name']:
                seq=c['steps'];a=next(i for i,s in enumerate(seq) if s['op']=='advance_combat');b=next(i for i,s in enumerate(seq) if s['op']=='combat_damage')
                self.assertTrue(any(s['op']=='cast' and s.get('ref')=='evacuate' for s in seq[a:b]))
    def test_original_land_mana_has_real_spend(self):
        for c in self.cases:
            if '_original_mana_' not in c['name']:continue
            seq=c['steps'];a=next(i for i,s in enumerate(seq) if s['op']=='activate' and s.get('ref')=='land');b=next(i for i in range(a+1,len(seq)) if seq[i]['op']=='cast' and seq[i].get('ref')=='spend')
            self.assertFalse(any(s['op']=='set_mana' for s in seq[a:b]))
    def test_replay_restores_exact_actions(self):
        for c in self.cases:
            if '_replay_' not in c['name']:continue
            ops=[s['op'] for s in c['steps']]
            for op in ('capture','record_state','ai_roundtrip','restore','assert_recorded_state'):self.assertIn(op,ops)
    def test_real_turn_untap_schema(self):
        for c in self.cases:
            for s in c['steps']:
                if s['op']=='untap_step':self.assertEqual(set(s),{'op','player'})

if __name__=='__main__':unittest.main()
