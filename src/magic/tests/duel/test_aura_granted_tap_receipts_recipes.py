"""Normal-discovery guards for actual recipient costs, timing and lifetime."""
from copy import deepcopy
from pathlib import Path
import sys,unittest
sys.dont_write_bytecode=True
ROOT=next(p for p in Path(__file__).resolve().parents if(p/'src/magic/tests/duel').is_dir())
sys.path[:0]=[str(Path(__file__).resolve().parent),str(ROOT/'src/magic/tests/duel')]
import aura_granted_tap_receipts_recipes as m
class GrantedTaps(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=m.profiles();pins=p['sources']|p['witnesses'];cls.oracle={n:v['oracle']for n,v in pins.items()};cls.rows={n:v['registry']for n,v in pins.items()};cls.names={v['registry']['csvid']:n for n,v in p['sources'].items()}
    def board(self,cid,mode='paid',p=0):
        b=m.Board(self.rows[self.names[cid]],p,mode,self.rows,self.oracle);b.run();return b
    def declaration(self,cid):
        r=self.oracle[self.names[cid]];shape=m.classify(r,cid)
        return dict(family=m.FAMILY,version=2,params=shape,variants=m.variants(shape),oracle_text=r['oracle_text'])
    def test_exact_scope_whole_Oracle_and_registry(self):
        self.assertEqual(set(m.MODES),{5504,13680,12922,13696,12418,12791,13066,12861,13082});m.validate_witnesses(self.oracle,self.rows)
        r=deepcopy(self.oracle[self.names[m.SKY]]);r['oracle_text']=r['oracle_text'].replace('Activate only as a sorcery.','')
        with self.assertRaises(ValueError):m.spec(self.declaration(m.SKY),r)
    def test_closed_JSON_types_and_distinct_variants(self):
        cid=m.CLAIM;r=self.oracle[self.names[cid]]
        for patch in({'version':2.0},{'version':True},{'family':'other'},{'variants':[]},{'variants':['paid_0','paid_0']},{'variants':['foreign_execute_0']}):
            d=self.declaration(cid);d.update(patch)
            with self.assertRaises(ValueError):m.spec(d,r)
        d=self.declaration(cid);d['params']['csvid']=float(cid)
        with self.assertRaises(ValueError):m.spec(d,r)
    def test_witness_stats_and_costs_are_pinned(self):
        o=deepcopy(self.oracle);o['Spined Wurm']['power']='6'
        with self.assertRaises(ValueError):m.validate_witnesses(o,self.rows)
    def test_all_cases_clear_both_pools_and_never_forge_state(self):
        for cid in m.MODES:
            for v in m.variants(dict(csvid=cid)):
                mode,p=v.rsplit('_',1);b=self.board(cid,mode,int(p))
                self.assertEqual([(x['player'],x['color'],x['value'])for x in b.steps[:17]if x['op']=='set_mana'],[(p,k,0)for p in(0,1)for k in range(6)])
                self.assertFalse(any(x['op']in('set_life','set_counter','set_card_state','set_history','set_color','reset_death_history','ai_turns','activate_granted_mana','activate_granted_legacy','bind_internal_effect')for x in b.steps))
    def test_guard_before_any_activation_target_intent(self):
        for cid in m.MODES:
            b=self.board(cid);ss=b.steps;g=next(i for i,x in enumerate(ss)if x['op']=='require_can_activate')
            a=next(i for i in range(g+1,len(ss))if ss[i]['op']=='activate'and ss[i].get('ref')=='source')
            self.assertEqual(any(x['op']in('choose_target','choose_player')for x in ss[g+1:a]),b.target()is not None)
            self.assertEqual(ss[g]['value'],1);self.assertLess(g,a)
            self.assertTrue(any(x['op']=='require_card'and x.get('ref')=='source'for x in ss[:g]))
    def test_foreign_attachment_is_not_foreign_execution(self):
        for cid in m.MODES:
            for p in(0,1):
                b=self.board(cid,'foreign_attachment',p);ss=b.steps;g=next(i for i,x in enumerate(ss)if x['op']=='require_can_cast')
                chosen=next(i for i,x in enumerate(ss)if x['op']=='choose_target');self.assertLess(g,chosen)
                self.assertEqual(b.objects['host']['player'],1-p);self.assertFalse(any(x['op']in('activate','can_activate','require_can_activate')for x in ss))
                if cid in m.LANDS:self.assertFalse(any(o['player']==p and o['zone']=='battlefield'and'Land'in self.oracle[o['name']]['type_line']for o in b.objects.values()))
                if cid==m.INTENT:self.assertFalse(any(o['player']==p and o['zone']=='battlefield'and'Creature'in self.oracle[o['name']]['type_line']for o in b.objects.values()))
    def test_short_source_land_is_really_tapped_first(self):
        for cid in m.MODES:
            b=self.board(cid,'source_short');ss=b.steps;source=next(i for i,x in enumerate(ss)if x['op']=='cast'and x.get('ref')=='source')
            self.assertEqual(ss[source]['value'],0)
            if cid in m.LANDS:
                tap=next(i for i,x in enumerate(ss)if x['op']=='cast'and x.get('ref')=='tap');self.assertLess(tap,source);self.assertTrue(b.tapped['host']);self.assertEqual(b.objects['tap']['zone'],'graveyard')
    def test_host_not_Aura_pays_tap_and_fee_before_resolution(self):
        for cid in m.MODES:
            b=self.board(cid);ss=b.steps;a=next(i for i,x in enumerate(ss)if x['op']=='activate'and x.get('ref')=='source');z=next(i for i in range(a+1,len(ss))if ss[i]['op']=='resolve')
            self.assertIn(dict(op='assert_card',ref='host',property='tapped',value=1),ss[a:z]);self.assertIn(dict(op='assert_card',ref='source',property='tapped',value=0),ss[a:z])
            self.assertEqual(b.fee(),[1,1,0,0,0,0]if cid==m.CLAIM else[0,0,0,0,1,0]if cid==m.STORM else[0]*6)
    def test_loss_of_life_is_not_damage_and_can_target_self(self):
        for p in(0,1):
            b=self.board(m.TAR,'self_player',p);self.assertEqual(b.life[p],17);self.assertEqual(b.life[1-p],20)
            b=self.board(m.TAR,'prevented_life_loss',p);self.assertEqual(b.life[1-p],17);self.assertEqual(b.objects['armor']['zone'],'battlefield')
            b=self.board(m.CLAIM,'paid',p);self.assertEqual(b.life[1-p],18)
    def test_fresh_creature_readiness_comes_from_real_paid_cast(self):
        for cid in(m.CLAIM,m.STORM,m.INTENT):
            b=self.board(cid,'fresh_sick');ss=b.steps
            self.assertIn(dict(op='cast',ref='host',value=1),ss);self.assertIn(dict(op='can_activate',ref='source',value=0),ss)
            self.assertFalse(any(x['op']=='advance_turn'for x in ss))
    def test_tapped_recipient_and_empty_resources_have_no_fake_activation(self):
        for cid in m.MODES:
            b=self.board(cid,'already_tapped');self.assertTrue(b.tapped['host']);self.assertIn(dict(op='can_activate',ref='source',value=0),b.steps)
            self.assertFalse(any(x['op']=='activate'and x.get('ref')=='source'for x in b.steps))
        for cid,mode in((m.CLAIM,'fee_empty'),(m.CLAIM,'fee_wrong'),(m.CLAIM,'fee_short'),(m.STORM,'fee_empty'),(m.STORM,'fee_wrong'),(m.STORM,'no_card')):
            b=self.board(cid,mode);self.assertIn(dict(op='can_activate',ref='source',value=0),b.steps)
    def test_discard_is_cost_and_draw_is_resolved_effect(self):
        b=self.board(m.STORM);ss=b.steps;a=next(i for i,x in enumerate(ss)if x['op']=='activate'and x.get('ref')=='source');z=next(i for i in range(a+1,len(ss))if ss[i]['op']=='resolve')
        self.assertIn(dict(op='assert_zone',player=0,zone='graveyard',value=1),ss[a:z]);self.assertIn(dict(op='assert_zone',player=0,zone='library',value=8),ss[a:z])
        self.assertEqual(b.objects['fodder']['zone'],'graveyard');self.assertEqual(b.objects['library0_0']['zone'],'hand')
    def test_life_is_cost_before_draw_and_bounded_twice(self):
        b=self.board(m.CONNECTIONS);ss=b.steps;a=next(i for i,x in enumerate(ss)if x['op']=='activate'and x.get('ref')=='source');z=next(i for i in range(a+1,len(ss))if ss[i]['op']=='resolve')
        self.assertIn(dict(op='assert_life',player=0,value=19),ss[a:z]);self.assertIn(dict(op='assert_zone',player=0,zone='library',value=8),ss[a:z])
        b=self.board(m.CONNECTIONS,'untap_repeat');self.assertEqual(b.life,[18,20]);self.assertEqual(b.objects['library0_1']['zone'],'hand')
    def test_targeted_tap_scope_and_response_departure(self):
        b=self.board(m.PULPIT);self.assertTrue(b.tapped['away']);self.assertFalse(b.tapped['unit'])
        b=self.board(m.PULPIT,'own_creature');self.assertTrue(b.tapped['unit']);self.assertFalse(b.tapped['away'])
        for cid in(m.PULPIT,m.INTENT,m.FURY,m.SKY):
            b=self.board(cid,'target_leaves');target=b.target();self.assertEqual(b.objects[target]['zone'],'hand');self.assertIsNone(b.effect)
            self.assertTrue(any(x['op']=='assert_stack'and x.get('value',0)==2 for x in b.steps));self.assertFalse(any(x['op']in('announce_spell','cast_response','resolve_response')for x in b.steps))
    def test_cannot_block_scope_expiry_and_independent_duration(self):
        for mode,want in(('paid',0),('expiry',1),('remove_after_resolution',0)):
            b=self.board(m.INTENT,mode);self.assertEqual([x['value']for x in b.steps if x['op']=='block'],[want])
        b=self.board(m.INTENT,'other_blocker');self.assertEqual([x['value']for x in b.steps if x['op']=='block'],[0,1])
    def test_Haste_real_fresh_creature_and_nonrecipient_contrast(self):
        b=self.board(m.FURY);ss=b.steps;a=next(i for i,x in enumerate(ss)if x['op']=='activate'and x.get('ref')=='source');c=next(i for i,x in enumerate(ss)if x['op']=='cast'and x.get('ref')=='unit')
        self.assertLess(c,a);self.assertFalse(any(x['op']=='advance_turn'for x in ss[:a]));self.assertEqual(b.life,[20,15])
        b=self.board(m.FURY,'other_creature');self.assertEqual([x['value']for x in b.steps if x['op']=='attack'],[0,1])
    def test_Haste_expiry_uses_real_control_and_untap_before_attack_denial(self):
        for p in(0,1):
            b=self.board(m.FURY,'expiry',p);self.assertEqual(b.objects['unit']['player'],1-p);self.assertEqual(b.objects['steal']['zone'],'battlefield');self.assertEqual(b.objects['steal_untap']['zone'],'graveyard')
            self.assertEqual([x['value']for x in b.steps if x['op']=='attack'],[1,0]);self.assertTrue(any(x['op']=='bind_permanent'and x['player']==1-p for x in b.steps))
    def test_Flying_uses_real_blockers_and_turn_expiry(self):
        for mode,want in(('paid',0),('reach_blocker',1),('flying_blocker',1),('expiry',1)):
            self.assertEqual([x['value']for x in self.board(m.SKY,mode).steps if x['op']=='block'],[want])
    def test_Skygames_phase_queries_have_actual_turn_and_pending_spell(self):
        b=self.board(m.SKY,'opponent_turn');self.assertEqual(b.active,1);self.assertIn(dict(op='can_activate',ref='source',value=0),b.steps)
        b=self.board(m.SKY,'stack_timing');ss=b.steps;c=next(i for i,x in enumerate(ss)if x['op']=='cast'and x.get('ref')=='instant');q=next(i for i in range(c+1,len(ss))if ss[i]['op']=='can_activate');z=next(i for i in range(q+1,len(ss))if ss[i]['op']=='resolve');self.assertLess(c,q);self.assertLess(q,z)
    def test_real_untaps_and_replay_keep_resources_reversible(self):
        for cid in m.MODES:
            b=self.board(cid,'replay');self.assertEqual(sum(x['op']=='capture'for x in b.steps),1);self.assertEqual(sum(x['op']=='restore'for x in b.steps),1)
            b=self.board(cid,'untap_repeat');self.assertEqual(sum(x['op']=='activate'and x.get('ref')=='source'for x in b.steps),2)
    def test_source_and_host_departure_use_physical_zone_receipts(self):
        for cid in m.MODES:
            b=self.board(cid,'host_leaves');self.assertEqual(b.objects['host']['zone'],'hand');self.assertEqual(b.objects['source']['zone'],'graveyard')
            b=self.board(cid,'remove_aura');self.assertEqual(b.objects['source']['zone'],'graveyard')
            if cid in m.LANDS:self.assertEqual(b.objects['growth']['zone'],'graveyard');self.assertEqual(b.temp['other'],[3,3])
    def test_actual_turn_wrapper_provenance(self):
        for cid in m.MODES:
            for v in m.variants(dict(csvid=cid)):
                mode,p=v.rsplit('_',1);b=self.board(cid,mode,int(p))
                for i,x in enumerate(b.steps):
                    if x['op']=='untap_step':self.assertEqual(b.steps[i-1],dict(op='advance_turn'))
                    if x['op']=='upkeep_step':self.assertEqual(b.steps[i-1],dict(op='untap_step',player=x['player']))
    def test_Tin_is_exact_land_host_zero_mana_discard_draw_composition(self):
        self.assertEqual(m.MODES[m.TIN],(*m.COMMON,'no_card'))
        for p in(0,1):
            b=self.board(m.TIN,'paid',p);self.assertEqual(b.objects['host']['name'],'Forest');self.assertTrue(b.tapped['host']);self.assertEqual(b.fee(),[0]*6)
            self.assertEqual(b.objects['fodder']['zone'],'graveyard');self.assertEqual(b.objects[f'library{p}_0']['zone'],'hand')
            b=self.board(m.TIN,'no_card',p);self.assertIn(dict(op='can_activate',ref='source',value=0),b.steps)
            b=self.board(m.TIN,'untap_repeat',p);self.assertEqual(b.objects[f'library{p}_1']['zone'],'hand')
            self.assertEqual(sum(x['op']=='activate'and x.get('ref')=='source'for x in b.steps),2)
if __name__=='__main__':unittest.main()
