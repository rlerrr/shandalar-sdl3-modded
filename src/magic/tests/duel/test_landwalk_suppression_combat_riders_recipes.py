"""Ordinary discovery guards, local whole profiles and production helper imports."""
from pathlib import Path
import copy,json,sys,unittest
S=Path(__file__).resolve().parent;ROOT=next(p for p in S.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(S),str(ROOT/'src/magic/tests/duel')]
import landwalk_suppression_combat_riders_recipes as m
class Guards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from generate_cases import registry
        cls.rows={r['name']:r for r in registry()if r['kind']!='internal'};cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];cls.cases=[]
        for c,mode,p in m.CONTROL:
            n=next(n for n,x in cls.rows.items()if x['csvid']==c);shape=m.classify(cls.oracle[n],c);d=dict(family=m.FAMILY,version=2,params=shape,oracle_text=cls.oracle[n]['oracle_text'],variants=[f'{mode}_{p}']);cls.cases+=m.expand(n,c,d,shape,d['variants'],cls.rows,cls.oracle)
        cls.allcases=[]
        for cid in m.PILOT_IDS:
            n=next(n for n,r in cls.rows.items()if r['csvid']==cid);shape=m.classify(cls.oracle[n],cid);d=dict(family=m.FAMILY,version=2,params=shape,oracle_text=cls.oracle[n]['oracle_text'],variants=m.variants(shape));cls.allcases+=m.expand(n,cid,d,shape,d['variants'],cls.rows,cls.oracle)
    def case(self,c,mode,p=0):return next(x for x in self.allcases if x['name']==m.label(c,mode,p))
    def test_exact_six_whole_sources(self):m.validate_witnesses(self.oracle,self.rows);self.assertEqual(len(self.cases),6);self.assertEqual(set(m.MODEL),{602,610,656,659,718,753,828,832,2117})
    def test_changed_printed_clause_rejected(self):
        for n,x in m.profiles()['sources'].items():
            r=copy.deepcopy(x['oracle']);r['oracle_text']+=' Flying'
            with self.assertRaises(ValueError):m.classify(r,x['registry']['csvid'])
    def test_real_paid_legal_main_source(self):
        for c in self.cases:
            owner=next(x['player']for x in c['setup']if x['ref']=='source');self.assertEqual(c['steps'][0],dict(op='turn',player=owner,value=0));self.assertTrue(any(x['op']=='cast'and x['ref']=='source'and x['value']==1 for x in c['steps']));self.assertFalse(any(x['op']=='can_cast'for x in c['steps']))
    def test_real_matching_lands_and_intrinsic_walkers(self):
        for c in self.cases:
            cid=self.rows[c['card']]['csvid'];walker,land=m.WALKERS[cid];self.assertEqual(next(x['name']for x in c['setup']if x['ref']=='walker'),walker);self.assertEqual(next(x['name']for x in c['setup']if x['ref']=='matching_land'),land);self.assertTrue(any('walk'in k.lower()for k in self.oracle[walker]['keywords']))
    def test_staff_nonbasic_clause_is_actual(self):
        c=next(c for c in self.cases if c['card']=='Staff of the Ages');self.assertTrue(any(x['name']=='Dryad Sophisticate'for x in c['setup']));self.assertTrue(any(x['name']=='Ancient Tomb'for x in c['setup']))
    def test_real_block_admission_and_completed_combat(self):
        for c in self.cases:
            s=c['steps'];ops=[x['op']for x in s];self.assertTrue(any(x['op']=='block'and x['value']==1 for x in s));self.assertLess(ops.index('advance_combat'),ops.index('combat_damage'));self.assertLess(ops.index('combat_damage'),ops.index('end_combat'));self.assertTrue(any(x['op']=='assert_card'and x.get('property')=='blocked'and x['value']==1 for x in s))
    def test_three_printed_first_strike_riders(self):
        for c in self.cases:
            if self.rows[c['card']]['csvid']not in m.FIRST:continue
            s=c['steps'];self.assertEqual(sum(x['op']=='combat_damage'for x in s),2);self.assertEqual(sum(x['op']=='advance_scheduled_turn'for x in s),2);self.assertTrue(any(x['op']=='attack'and x['ref']=='source'and x['value']==0 for x in s));self.assertTrue(any(x['op']=='attack'and x['ref']=='source'and x['value']==1 for x in s));self.assertTrue(any(x['op']=='assert_zone_multiplicity'and x['zone']=='graveyard'and x['index']==self.rows['Hill Giant']['csvid']and x['value']==1 for x in s))
    def test_no_synthetic_landwalk_or_history(self):
        for c in self.cases:self.assertFalse(any(x.get('state')for x in c['setup']));self.assertFalse(any(x['op']in ('set_counter','set_keyword','set_tapped','set_trap')for x in c['steps']))
    def test_static_witness_identity_honest_and_local(self):
        self.assertEqual(m.profiles()['witnesses']['Goblin Mountaineer']['registry']['handler'],'card_dummy');self.assertTrue(m.PROFILE.is_relative_to(S));self.assertNotIn('card_dummy',{x['registry']['handler']for x in m.profiles()['sources'].values()})
    def test_all_choices_consumed(self):
        for c in self.cases:self.assertEqual(c['steps'][-1],dict(op='assert_unused_choices',value=0))
    def test_bounded_full_six_matrix(self):self.assertEqual(len(self.allcases),212);self.assertEqual({x['card']for x in self.allcases},{x['card']for x in self.cases})
    def test_opposite_attacker_is_actual_controller_and_turn(self):
        for cid in m.PILOT_IDS:
            for p in (0,1):
                c=self.case(cid,'source_opposes',p);self.assertEqual(next(x['player']for x in c['setup']if x['ref']=='walker'),1-p);self.assertEqual(next(x['player']for x in c['setup']if x['ref']=='matching_land'),p);self.assertTrue(any(x['op']=='advance_scheduled_turn'and x['value']==1-p for x in c['steps']))
    def test_typed_nonbasic_and_absent_defending_land(self):
        for cid in m.PILOT_IDS:
            c=self.case(cid,'typed_nonbasic');n=next(x['name']for x in c['setup']if x['ref']=='matching_land');self.assertNotIn('Basic',self.oracle[n]['type_line'])
            c=self.case(cid,'attacker_land');self.assertEqual(next(x['player']for x in c['setup']if x['ref']=='matching_land'),0);self.assertFalse(any(x['op']=='cast'and x['ref']=='source'for x in c['steps']));self.assertTrue(any(x['op']=='block'and x['value']==1 for x in c['steps']))
    def test_two_intrinsic_walks_one_remains(self):
        self.assertIn('Swampwalk',self.oracle['Stalker Hag']['keywords']);self.assertIn('Forestwalk',self.oracle['Stalker Hag']['keywords'])
        for cid in m.PILOT_IDS:
            c=self.case(cid,'multiple_walks');self.assertEqual(next(x['name']for x in c['setup']if x['ref']=='walker'),'Stalker Hag');self.assertEqual({x['name']for x in c['setup']if x['ref']in('matching_land','second_land')},{'Forest','Swamp'});self.assertTrue(any(x['op']=='block'and x['value']==int(cid==m.STAFF)for x in c['steps']))
    def test_real_source_loss_and_after_block_boundary(self):
        for cid in m.PILOT_IDS:
            c=self.case(cid,'source_removed');self.assertTrue(any(x['op']=='cast'and x['ref']=='removal'and x['value']==1 for x in c['steps']));self.assertTrue(any(x['op']=='block'and x['value']==0 for x in c['steps']))
            s=self.case(cid,'removed_after_block')['steps'];self.assertLess(next(i for i,x in enumerate(s)if x['op']=='advance_combat'),next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='removal'));self.assertTrue(any(x['op']=='block'and x['value']==1 for x in s))
    def test_actual_source_to_forest_aura(self):
        for cid in m.PILOT_IDS:
            c=self.case(cid,'source_blank');self.assertTrue(any(x['name']=='Song of the Dryads'for x in c['setup']));self.assertTrue(any(x['op']=='choose_target'and x['ref']=='source'for x in c['steps']));self.assertTrue(any(x['op']=='cast'and x['ref']=='blank'and x['value']==1 for x in c['steps']));self.assertTrue(any(x['op']=='block'and x['value']==0 for x in c['steps']))
    def test_staff_five_basic_and_legendary(self):
        for w in m.WALKS:
            c=self.case(m.STAFF,'staff_'+w);self.assertEqual(next(x['name']for x in c['setup']if x['ref']=='walker'),m.WALKS[w][0]);self.assertTrue(any(x['op']=='block'and x['value']==1 for x in c['steps']))
        c=self.case(m.STAFF,'legendary_walk');self.assertTrue(any(x['name']=='Livonya Silone'for x in c['setup']));self.assertTrue(any(x['name']=='Pendelhaven'for x in c['setup']))
    def test_magnus_both_types_and_independent_flying(self):
        c=self.case(m.MAGNUS,'forest_matching');self.assertTrue(any(x['name']=='Shanodin Dryads'for x in c['setup']));self.assertTrue(any(x['op']=='block'and x['value']==1 for x in c['steps']))
        for cid in m.PILOT_IDS:self.assertTrue(any(x['op']=='block'and x['value']==0 for x in self.case(cid,'flying')['steps']))
    def test_permanent_next_turns_and_replay(self):
        for cid in m.PILOT_IDS:
            self.assertEqual(sum(x['op']=='advance_scheduled_turn'for x in self.case(cid,'next_turn')['steps']),2)
            s=self.case(cid,'replay')['steps'];self.assertEqual(sum(x['op']=='cast'and x['ref']=='source'for x in s),2);self.assertTrue(any(x['op']=='capture'for x in s));self.assertTrue(any(x['op']=='restore'for x in s));self.assertTrue(any(x['op']=='assert_recorded_state'for x in s))
    def test_all_matrix_controls_are_legal_and_setter_free(self):
        for c in self.allcases:
            active=None;owner=next(x['player']for x in c['setup']if x['ref']=='source')
            for x in c['steps']:
                if x['op']=='turn':active=x['player']
                if x['op']=='cast'and x['value']==1 and x['ref']in('source','blank'):self.assertEqual(active,owner)
            self.assertEqual(c['steps'][-1],dict(op='assert_unused_choices',value=0));self.assertFalse(any(x.get('state')for x in c['setup']));self.assertFalse(any(x['op']in('set_counter','set_keyword','set_trap','set_tapped')for x in c['steps']))
    def test_song_uses_physical_ref_and_aggregate_not_transformed_name_id(self):
        for cid in m.PILOT_IDS:
            for owner in (0,1):
                c=self.case(cid,'source_blank',owner);steps=c['steps'];cut=next(i for i,x in enumerate(steps)if x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='color'and x['value']==0)
                tail=steps[cut:];self.assertFalse(any(x['op']=='assert_zone_multiplicity'and x['player']==owner and x['zone']=='battlefield'and x['index']in(cid,91)for x in tail))
                self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='in_play'and x['value']==1 for x in tail));self.assertTrue(any(x['op']=='assert_zone'and x['player']==owner and x['zone']=='battlefield'and x['value']==3 for x in tail));self.assertTrue(any(x['op']=='block'and x['value']==0 for x in tail))
    def test_song_keeps_independent_physical_identity_model(self):
        for cid in m.PILOT_IDS:
            n=next(n for n,r in self.rows.items()if r['csvid']==cid);b=m.MatrixBoard(self.rows[n],'source_blank',0,self.rows,self.oracle);b.run();self.assertEqual(b.cards['source'],[n,0,m.FIELD]);self.assertEqual(b.cards['blank'],['Song of the Dryads',0,m.FIELD]);self.assertEqual(b.life[1],20-int(self.oracle[m.WALKERS[cid][0]]['power']))
    def test_exact_scalar_followers_and_local_whole_records(self):
        self.assertEqual(set(m.FOLLOWERS),{659,753,828});self.assertEqual(m.MODEL[m.WALL],('plainswalk',));self.assertEqual(m.MODEL[m.QUAGMIRE],('swampwalk',));self.assertEqual(m.MODEL[m.UNDERTOW],('islandwalk',))
        for cid in m.FOLLOWERS:
            n=next(n for n,r in self.rows.items()if r['csvid']==cid);self.assertEqual(m.profiles()['sources'][n]['oracle'],self.oracle[n])
    def test_three_novel_paid_matching_land_controls(self):
        for cid,mode,p in m.FOLLOW_CONTROL:
            n=next(n for n,r in self.rows.items()if r['csvid']==cid);shape=m.classify(self.oracle[n],cid);d=dict(family=m.FAMILY,version=2,params=shape,oracle_text=self.oracle[n]['oracle_text'],variants=[f'{mode}_{p}']);c=m.expand(n,cid,d,shape,d['variants'],self.rows,self.oracle)[0]
            self.assertEqual(c['steps'][0],dict(op='turn',player=p,value=0));self.assertTrue(any(x['op']=='cast'and x['ref']=='source'and x['value']==1 for x in c['steps']));self.assertTrue(any(x['op']=='block'and x['value']==1 for x in c['steps']));self.assertTrue(any(x['op']=='combat_damage'for x in c['steps']));self.assertEqual(c['steps'][-1],dict(op='assert_unused_choices',value=0))
    def test_full_followers_ninety_distinct_cases(self):
        cases=[]
        for cid in m.FOLLOWERS:
            n=next(n for n,r in self.rows.items()if r['csvid']==cid);shape=m.classify(self.oracle[n],cid);d=dict(family=m.FAMILY,version=2,params=shape,oracle_text=self.oracle[n]['oracle_text'],variants=m.variants(shape));cases+=m.expand(n,cid,d,shape,d['variants'],self.rows,self.oracle)
        self.assertEqual(len(cases),90);self.assertEqual(len({c['name']for c in cases}),90)
        for c in cases:self.assertEqual(c['steps'][-1],dict(op='assert_unused_choices',value=0));self.assertFalse(any(x.get('state')for x in c['setup']))
    def test_followers_wrong_walk_opposing_scope_and_forest_observer(self):
        for cid in m.FOLLOWERS:
            n=next(n for n,r in self.rows.items()if r['csvid']==cid)
            for owner in (0,1):
                for mode in ('wrong_walk','source_opposes','source_blank','multiple_walks'):
                    shape=m.classify(self.oracle[n],cid);d=dict(family=m.FAMILY,version=2,params=shape,oracle_text=self.oracle[n]['oracle_text'],variants=[f'{mode}_{owner}']);c=m.expand(n,cid,d,shape,d['variants'],self.rows,self.oracle)[0]
                    self.assertTrue(any(x['op']=='cast'and x['ref']=='source'and x['value']==1 for x in c['steps']));self.assertTrue(any(x['op']=='block'and x['value']==int(mode=='source_opposes')for x in c['steps']))
                    if mode=='source_opposes':self.assertEqual(next(x['player']for x in c['setup']if x['ref']=='walker'),1-owner)
                    if mode=='source_blank':self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='color'and x['value']==0 for x in c['steps']))
if __name__=='__main__':unittest.main()
