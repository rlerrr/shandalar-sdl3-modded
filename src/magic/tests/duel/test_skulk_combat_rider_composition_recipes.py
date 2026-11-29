"""Self-contained ordinary discovery guards; local whole-record profile only."""
from pathlib import Path
import copy,json,sys,unittest
S=Path(__file__).resolve().parent;ROOT=next(p for p in S.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(S),str(ROOT/'src/magic/tests/duel')]
import skulk_combat_rider_composition_recipes as m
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
    def test_four_whole_pinned_sources(self):m.validate_witnesses(self.oracle,self.rows);self.assertEqual(set(m.MODES),{15813,15824,15927,16228});self.assertEqual(len(self.cases),4)
    def test_changed_source_printed_clause_rejected(self):
        for n,x in m.profiles()['sources'].items():
            r=copy.deepcopy(x['oracle']);r['oracle_text']+=' Flying'
            with self.assertRaises(ValueError):m.classify(r,x['registry']['csvid'])
    def test_distinct_alias_cost_and_stats(self):
        f=m.classify(self.oracle['Farbog Revenant'],m.FARBOG);v=m.classify(self.oracle['Vampire Cutthroat'],m.CUTTHROAT);self.assertEqual((f['mana_cost'],f['power'],f['toughness']),('{2}{B}',1,3));self.assertEqual((v['mana_cost'],v['power'],v['toughness']),('{B}',1,1));self.assertEqual(self.rows['Farbog Revenant']['handler'],self.rows['Vampire Cutthroat']['handler'])
    def test_source_is_actually_paid_in_legal_main(self):
        for c in self.cases:
            owner=next(x['player']for x in c['setup']if x['ref']=='source');self.assertEqual(c['steps'][0],dict(op='turn',player=owner,value=0));self.assertTrue(any(x['op']=='cast'and x['ref']=='source'and x['value']==1 for x in c['steps']));self.assertFalse(any(x['op']=='can_cast'for x in c['steps']))
    def test_actual_scheduled_aging_and_complete_combat(self):
        for c in self.cases:
            s=c['steps'];ops=[x['op']for x in s];self.assertEqual(ops.count('advance_scheduled_turn'),2);self.assertEqual(ops.count('untap_step'),2);self.assertLess(ops.index('cast'),ops.index('advance_scheduled_turn'));self.assertLess(ops.index('advance_combat'),ops.index('combat_damage'));self.assertLess(ops.index('combat_damage'),ops.index('end_combat'))
    def test_greater_power_actual_block_rejection(self):
        for c in self.cases:
            if c['card']=='Rancid Rats':continue
            self.assertEqual(next(x['name']for x in c['setup']if x['ref']=='blocker'),'Hill Giant');self.assertTrue(any(x['op']=='block'and x['value']==0 for x in c['steps']))
    def test_lifelink_from_actual_unblocked_damage(self):
        for c in self.cases:
            if c['card']not in('Farbog Revenant','Vampire Cutthroat'):continue
            p=next(x['player']for x in c['setup']if x['ref']=='source');self.assertTrue(any(x['op']=='assert_life'and x['player']==p and x['value']==21 for x in c['steps']));self.assertTrue(any(x['op']=='assert_life'and x['player']==1-p and x['value']==19 for x in c['steps']))
    def test_deathtouch_high_toughness_low_power_blocker(self):
        c=next(c for c in self.cases if c['card']=='Rancid Rats');self.assertEqual((self.oracle['Yoked Ox']['power'],self.oracle['Yoked Ox']['toughness']),('0','4'));self.assertTrue(any(x['op']=='block'and x['value']==1 for x in c['steps']));self.assertTrue(any(x['op']=='assert_zone_multiplicity'and x['zone']=='graveyard'and x['index']==self.rows['Yoked Ox']['csvid']and x['value']==1 for x in c['steps']));self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='in_play'and x['value']==1 for x in c['steps']))
    def test_both_seats_and_no_injected_keyword_history(self):
        self.assertEqual({p for c,mode,p in m.CONTROL},{0,1})
        for c in self.cases:self.assertFalse(any(x.get('state')for x in c['setup']));self.assertFalse(any(x['op']in('set_keyword','set_counter','set_trap','set_tapped')for x in c['steps']))
    def test_exact_consumed_choices_and_source_relative_profile(self):
        self.assertTrue(m.PROFILE.is_relative_to(S))
        for c in self.cases:self.assertEqual(c['steps'][-1],dict(op='assert_unused_choices',value=0))
    def test_full_scope_120_distinct_cases(self):self.assertEqual(len(self.allcases),120);self.assertEqual(len({c['name']for c in self.allcases}),120)
    def test_actual_equal_lower_and_greater_power_boundaries(self):
        for cid in m.MODES:
            for p in(0,1):
                self.assertTrue(any(x['op']=='block'and x['value']==1 for x in self.case(cid,'equal_power',p)['steps']))
                self.assertTrue(any(x['op']=='block'and x['value']==0 for x in self.case(cid,'greater_power',p)['steps']))
                self.assertTrue(any(x['op']=='block'and x['value']==1 for x in self.case(cid,'deathtouch'if cid==m.RATS else 'lower_power',p)['steps']))
    def test_real_source_power_growth_changes_admission(self):
        for cid in m.MODES:
            c=self.case(cid,'source_growth');s=c['steps'];self.assertTrue(any(x['op']=='cast'and x['ref']=='growth'and x['value']==1 for x in s));self.assertTrue(any(x['op']=='choose_target'and x['ref']=='source'for x in s));self.assertTrue(any(x['op']=='block'and x['value']==1 for x in s));self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='power'and x['value']==int(self.oracle[c['card']]['power'])+3 for x in s))
    def test_before_and_after_completed_block_are_distinct(self):
        for cid in m.MODES:
            s=self.case(cid,'blocker_growth')['steps'];self.assertLess(next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='growth'),next(i for i,x in enumerate(s)if x['op']=='block'));self.assertTrue(any(x['op']=='block'and x['value']==0 for x in s))
            s=self.case(cid,'blocker_growth_after')['steps'];self.assertGreater(next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='growth'),next(i for i,x in enumerate(s)if x['op']=='advance_combat'));self.assertTrue(any(x['op']=='block'and x['value']==1 for x in s));self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='blocked'and x['value']==1 for x in s))
    def test_temporary_growth_real_cleanup_no_counter(self):
        for cid in m.MODES:
            c=self.case(cid,'source_growth');s=c['steps'];self.assertEqual(sum(x['op']=='advance_scheduled_turn'for x in s),4);self.assertFalse(any(x['op']=='assert_counter'for x in s));self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='power'and x['value']==int(self.oracle[c['card']]['power'])for x in s))
    def test_skulk_does_not_restrict_defensive_block(self):
        for cid in m.MODES:
            for p in(0,1):
                s=self.case(cid,'source_defends',p)['steps'];self.assertTrue(any(x['op']=='block'and x['ref']=='source'and x['other']=='blocker'and x['value']==1 for x in s));self.assertTrue(any(x['op']=='advance_scheduled_turn'and x['value']==1-p for x in s))
    def test_other_attacker_receives_no_skulk_or_rider(self):
        for cid in m.MODES:
            s=self.case(cid,'other_attacker')['steps'];self.assertTrue(any(x['op']=='attack'and x['ref']=='ally'for x in s));self.assertTrue(any(x['op']=='block'and x['value']==1 for x in s));self.assertFalse(any(x['op']=='assert_life'and x['player']==0 and x['value']>20 for x in s))
    def test_real_fog_prevents_damage_and_printed_rewards(self):
        for cid in m.MODES:
            s=self.case(cid,'prevented')['steps'];self.assertTrue(any(x['op']=='cast'and x['ref']=='fog'and x['value']==1 for x in s));self.assertFalse(any(x['op']=='assert_life'and x['value']>20 for x in s));self.assertFalse(any(x['op']=='assert_zone_multiplicity'and x['zone']=='graveyard'and x['index']==self.rows['Yoked Ox']['csvid']and x['value']>0 for x in s))
    def test_real_noncombat_spell_has_two_source_qualified_targets(self):
        for cid in m.MODES:
            c=self.case(cid,'noncombat');s=c['steps'];self.assertEqual([x['ref']for x in s if x['op']=='choose_target'],['source','blocker']);self.assertTrue(any(x['op']=='cast'and x['ref']=='bite'and x['value']==1 for x in s));self.assertFalse(any(x['op']=='combat_damage'for x in s));self.assertFalse(any(x['op']in('damage','deal_damage','set_damage')for x in s))
    def test_actual_source_and_target_bounce_responses_rebind(self):
        for cid in m.MODES:
            for mode,target in(('bite_source_bounced','source'),('bite_target_bounced','blocker')):
                s=self.case(cid,mode)['steps'];self.assertTrue(any(x['op']=='announce_spell'and x['ref']=='bite'for x in s));self.assertTrue(any(x['op']=='cast_response'and x['ref']=='bounce'and x['value']==1 for x in s));self.assertTrue(any(x['op']=='bind_hand'and x['ref']==target for x in s));self.assertFalse(any(x['op']=='assert_life'and x['value']>20 for x in s))
    def test_replay_reexecutes_paid_declared_history(self):
        for cid in m.MODES:
            s=self.case(cid,'replay')['steps'];self.assertEqual(sum(x['op']=='cast'and x['ref']=='source'for x in s),2);self.assertEqual(sum(x['op']=='cast'and x['ref']=='growth'for x in s),2);self.assertTrue(any(x['op']=='ai_roundtrip'for x in s));self.assertTrue(any(x['op']=='assert_recorded_state'for x in s))
    def test_full_matrix_legal_positive_timing_and_no_setters(self):
        for c in self.allcases:
            active=None;owner=next(x['player']for x in c['setup']if x['ref']=='source')
            for x in c['steps']:
                if x['op']=='turn':active=x['player']
                if x['op']=='cast'and x['value']==1 and x['ref']in('source','bite'):self.assertEqual(active,owner)
            self.assertFalse(any(x.get('state')for x in c['setup']));self.assertFalse(any(x['op']in('set_keyword','set_counter','set_trap','set_tapped','set_damage')for x in c['steps']));self.assertEqual(c['steps'][-1],dict(op='assert_unused_choices',value=0))
if __name__=='__main__':unittest.main()
