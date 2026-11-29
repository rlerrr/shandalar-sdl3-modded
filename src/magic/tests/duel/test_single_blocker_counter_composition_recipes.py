"""Standalone ordinary discovery guards using local pinned profile data."""
from pathlib import Path
import copy,json,sys,unittest
S=Path(__file__).resolve().parent;ROOT=next(p for p in S.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(S),str(ROOT/'src/magic/tests/duel')]
import single_blocker_counter_composition_recipes as m
class Guards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from generate_cases import registry
        cls.rows={r['name']:r for r in registry()if r['kind']!='internal'};cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];cls.cases=[]
        for cid,mode,p in m.CONTROL:
            n=next(n for n,r in cls.rows.items()if r['csvid']==cid);shape=m.classify(cls.oracle[n],cid);d=dict(family=m.FAMILY,version=2,params=shape,oracle_text=cls.oracle[n]['oracle_text'],variants=[f'{mode}_{p}']);cls.cases+=m.expand(n,cid,d,shape,d['variants'],cls.rows,cls.oracle)
        cls.allcases=[]
        for cid in m.MODES:
            n=next(n for n,r in cls.rows.items()if r['csvid']==cid);shape=m.classify(cls.oracle[n],cid);d=dict(family=m.FAMILY,version=2,params=shape,oracle_text=cls.oracle[n]['oracle_text'],variants=m.variants(shape));cls.allcases+=m.expand(n,cid,d,shape,d['variants'],cls.rows,cls.oracle)
    def case(self,c,mode,p=0):return next(x for x in self.allcases if x['name']==m.label(c,mode,p))
    def test_four_pinned_sources_eight_controls(self):m.validate_witnesses(self.oracle,self.rows);self.assertEqual(set(m.MODES),{3099,14522,18890,18942});self.assertEqual(len(self.cases),8)
    def test_mutated_printed_source_rejected(self):
        for n,x in m.profiles()['sources'].items():
            r=copy.deepcopy(x['oracle']);r['oracle_text']+=' Haste'
            with self.assertRaises(ValueError):m.classify(r,x['registry']['csvid'])
    def test_shared_rhino_callback_own_fees_stats(self):
        r=m.classify(self.oracle['Charging Rhino'],m.RHINO);b=m.classify(self.oracle['Bristling Boar'],m.BOAR);self.assertEqual((r['mana_cost'],r['power'],r['toughness']),('{3}{G}{G}',4,4));self.assertEqual((b['mana_cost'],b['power'],b['toughness']),('{3}{G}',4,3));self.assertEqual(self.rows['Charging Rhino']['handler'],self.rows['Bristling Boar']['handler'])
    def test_actual_legal_source_cast_and_scheduled_age(self):
        for c in self.cases:
            p=next(x['player']for x in c['setup']if x['ref']=='source');self.assertEqual(c['steps'][0],dict(op='turn',player=p,value=0));self.assertTrue(any(x['op']=='cast'and x['ref']=='source'and x['value']==1 for x in c['steps']));self.assertEqual(sum(x['op']=='advance_scheduled_turn'for x in c['steps']),2);self.assertFalse(any(x['op']=='can_cast'for x in c['steps']))
    def test_actual_counter_gain_and_untap_for_krushok(self):
        for c in self.cases:
            if c['card']!='Battlefront Krushok':continue
            s=c['steps'];self.assertTrue(any(x['op']=='cast'and x['ref']=='tap'for x in s));self.assertTrue(any(x['op']=='cast'and x['ref']=='counter_spell'for x in s));self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='ally'and x.get('property')=='tapped'and x['value']==1 for x in s));self.assertTrue(any(x['op']=='assert_counter'and x['ref']=='ally'and x['value']==1 for x in s));self.assertTrue(any(x['op']=='block'and x['ref']=='second'and x['value']==0 for x in s));self.assertTrue(any(x['op']=='block'and x['ref']=='ally_second'and x['value']==0 for x in s))
    def test_hydra_real_single_x_three_and_entry_counters(self):
        for c in self.cases:
            if c['card']!='Hungering Hydra':continue
            s=c['steps'];self.assertEqual([x['value']for x in s if x['op']=='choose_x'],[3]);self.assertTrue(any(x['op']=='assert_counter'and x['ref']=='source'and x['value']==3 for x in s));self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='power'and x['value']==3 for x in s))
    def test_hydra_finalization_is_not_immediate_rejection_claim(self):
        for c in self.cases:
            if 'cap_finalization'not in c['name']:continue
            s=c['steps'];self.assertTrue(any(x['op']=='block'and x['ref']=='second'and x['value']==1 for x in s));cut=next(i for i,x in enumerate(s)if x['op']=='advance_combat');self.assertTrue(any(x['op']=='assert_card'and x.get('property')=='blocking_count'and x['value']==0 for x in s[cut:]));self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='blocked'and x['value']==0 for x in s[cut:]))
    def test_hydra_real_surviving_two_damage_adds_two(self):
        for c in self.cases:
            if 'damage_growth'not in c['name']:continue
            s=c['steps'];self.assertTrue(any(x['op']=='cast'and x['ref']=='shock'and x['value']==1 for x in s));self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='damage'and x['value']==2 for x in s));self.assertTrue(any(x['op']=='assert_counter'and x['ref']=='source'and x['value']==5 for x in s));self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='toughness'and x['value']==5 for x in s))
    def test_both_seats_for_new_input_paths(self):
        for cid,mode in((m.KRUSHOK,'counter_grant'),(m.HYDRA,'cap_finalization'),(m.HYDRA,'damage_growth')):self.assertEqual({p for c,mm,p in m.CONTROL if c==cid and mm==mode},{0,1})
    def test_complete_combat_and_no_synthetic_inputs(self):
        for c in self.cases:
            ops=[x['op']for x in c['steps']];self.assertLess(ops.index('advance_combat'),ops.index('combat_damage'));self.assertLess(ops.index('combat_damage'),ops.index('end_combat'));self.assertFalse(any(x.get('state')for x in c['setup']));self.assertFalse(any(x in('set_counter','set_keyword','set_damage','set_trap','set_tapped')for x in ops))
    def test_profiles_local_and_exact_choices_consumed(self):
        self.assertTrue(m.PROFILE.is_relative_to(S))
        for c in self.cases:self.assertEqual(c['steps'][-1],dict(op='assert_unused_choices',value=0))
    def test_full_scope84_and_supported_both_seats(self):self.assertEqual(len(self.allcases),84);self.assertEqual(len({c['name']for c in self.allcases}),84)
    def test_simple_self_caps_and_unblocked_are_real(self):
        for cid in(m.RHINO,m.BOAR):
            for owner in(0,1):
                self.assertTrue(any(x['op']=='block'and x['ref']=='second'and x['value']==0 for x in self.case(cid,'single_cap',owner)['steps']))
                self.assertFalse(any(x['op']=='block'for x in self.case(cid,'unblocked',owner)['steps']))
    def test_other_attackers_two_legal_blocks_and_honest_ai_marks(self):
        for cid in(m.RHINO,m.BOAR):
            for owner in(0,1):
                s=self.case(cid,'other_attacker',owner)['steps'];self.assertTrue(any(x['op']=='block'and x['ref']=='second'and x['value']==1 for x in s));targets=[x for x in s if x['op']=='choose_target'];self.assertEqual(len(targets),2 if owner==0 else 0)
    def test_counterless_and_foreign_recipients_not_granted(self):
        for owner in(0,1):
            for mode in('counterless_ally','foreign_counter'):
                c=self.case(m.KRUSHOK,mode,owner);s=c['steps'];self.assertTrue(any(x['op']=='block'and x['ref']=='second'and x['value']==1 for x in s))
                if mode=='foreign_counter':self.assertEqual(next(x['player']for x in c['setup']if x['ref']=='ally'),1-owner);self.assertTrue(any(x['op']=='assert_counter'and x['ref']=='ally'and x['value']==1 for x in s))
    def test_grant_departure_keeps_actual_counter(self):
        for owner in(0,1):
            s=self.case(m.KRUSHOK,'grant_removed',owner)['steps'];self.assertTrue(any(x['op']=='bind_hand'and x['ref']=='source'for x in s));self.assertTrue(any(x['op']=='assert_counter'and x['ref']=='ally'and x['value']==1 for x in s));self.assertTrue(any(x['op']=='block'and x['ref']=='second'and x['value']==1 for x in s))
    def test_counter_loss_is_real_new_creature_object(self):
        s=self.case(m.KRUSHOK,'counter_reentry')['steps'];self.assertTrue(any(x['op']=='bind_hand'and x['ref']=='ally'for x in s));self.assertTrue(any(x['op']=='cast'and x['ref']=='ally'and x['value']==1 for x in s));self.assertTrue(any(x['op']=='assert_counter'and x['ref']=='ally'and x['value']==0 for x in s));self.assertTrue(any(x['op']=='block'and x['ref']=='second'and x['value']==1 for x in s))
    def test_hydra_zero_and_lethal_use_zone_not_retired_counter(self):
        for mode in('x_zero','lethal_damage'):
            s=self.case(m.HYDRA,mode)['steps'];self.assertTrue(any(x['op']=='assert_zone_multiplicity'and x['zone']=='graveyard'and x['index']==m.HYDRA and x['value']==1 for x in s))
            self.assertFalse(any(x['op']=='assert_counter'and x['ref']=='source'and x['value']<0 for x in s))
        self.assertEqual([x['value']for x in self.case(m.HYDRA,'x_zero')['steps']if x['op']=='choose_x'],[0])
    def test_hydra_amount_prevention_cleanup_and_target_scope(self):
        s=self.case(m.HYDRA,'two_hits')['steps'];self.assertTrue(any(x['op']=='assert_counter'and x['ref']=='source'and x['value']==7 for x in s))
        s=self.case(m.HYDRA,'prevented_combat')['steps'];self.assertTrue(any(x['op']=='cast'and x['ref']=='fog'for x in s));self.assertFalse(any(x['op']=='assert_counter'and x['ref']=='source'and x['value']>3 for x in s))
        s=self.case(m.HYDRA,'other_damaged')['steps'];self.assertTrue(any(x['op']=='choose_target'and x['ref']=='ally'for x in s));self.assertFalse(any(x['op']=='assert_counter'and x['ref']=='source'and x['value']>3 for x in s))
        s=self.case(m.HYDRA,'damage_cleanup')['steps'];self.assertEqual(sum(x['op']=='advance_scheduled_turn'for x in s),4);self.assertTrue(any(x['op']=='assert_counter'and x['ref']=='source'and x['value']==5 for x in s));self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='damage'and x['value']==0 for x in s))
    def test_reentry_fresh_fields_and_actual_new_x(self):
        for cid in m.MODES:
            s=self.case(cid,'reentry')['steps'];self.assertTrue(any(x['op']=='bind_hand'and x['ref']=='source'for x in s));self.assertEqual(sum(x['op']=='cast'and x['ref']=='source'for x in s),2)
        self.assertEqual([x['value']for x in self.case(m.HYDRA,'reentry')['steps']if x['op']=='choose_x'],[3,1])
    def test_real_counter_response_and_required_color_shortage(self):
        for cid in m.MODES:
            s=self.case(cid,'countered')['steps'];self.assertTrue(any(x['op']=='announce_spell'and x['ref']=='source'for x in s));self.assertTrue(any(x['op']=='cast_response'and x['ref']=='counter'for x in s))
            s=self.case(cid,'short_fee')['steps'];self.assertTrue(any(x['op']=='cast'and x['ref']=='source'and x['value']==0 for x in s));self.assertFalse(any(x['op']=='choose_x'for x in s))
    def test_replay_and_every_positive_creature_cast_timing(self):
        for cid in m.MODES:
            s=self.case(cid,'replay')['steps'];self.assertEqual(sum(x['op']=='cast'and x['ref']=='source'for x in s),2);self.assertTrue(any(x['op']=='ai_roundtrip'for x in s));self.assertTrue(any(x['op']=='assert_recorded_state'for x in s))
        for c in self.allcases:
            active=None;owners={x['ref']:x['player']for x in c['setup']}
            for x in c['steps']:
                if x['op']=='turn':active=x['player']
                if x['op']=='cast'and x['value']==1 and x['ref']in('source','ally'):self.assertEqual(active,owners[x['ref']])
            self.assertFalse(any(x.get('state')for x in c['setup']));self.assertFalse(any(x['op']in('set_counter','set_keyword','set_damage','set_trap','set_tapped')for x in c['steps']));self.assertEqual(c['steps'][-1],dict(op='assert_unused_choices',value=0))
if __name__=='__main__':unittest.main()
