"""Ordinary discovery guards for early real-cast animation/base controls."""
from pathlib import Path
from copy import deepcopy
import sys,unittest
sys.dont_write_bytecode=True
ROOT=next(p for p in Path(__file__).resolve().parents if(p/'src/magic/tests/duel').is_dir())
sys.path[:0]=[str(Path(__file__).resolve().parent),str(ROOT/'src/magic/tests/duel')]
import aura_base_stats_and_animation_recipes as m
class AnimationControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=m.profiles();pins=p['sources']|p['witnesses'];cls.oracle={n:v['oracle']for n,v in pins.items()};cls.rows={n:v['registry']for n,v in pins.items()};cls.names={v['registry']['csvid']:n for n,v in p['sources'].items()}
    def board(self,cid):
        v=m.CONTROL_VARIANTS[cid][0];mode,p=v.rsplit('_',1);b=m.Board(self.rows[self.names[cid]],int(p),mode,self.rows,self.oracle);b.run();return b
    def declaration(self,cid):
        r=self.oracle[self.names[cid]];shape=m.classify(r,cid);return dict(family=m.FAMILY,version=2,params=shape,variants=m.variants(shape),oracle_text=r['oracle_text'])
    def test_exact_whole_Oracle_scope(self):
        self.assertEqual(set(m.MODES),{7470,7471,7473,13260,14094,16812,13613,18386,7475,14989,16948,17755});m.validate_witnesses(self.oracle,self.rows)
        r=deepcopy(self.oracle[self.names[m.MUTATION]]);r['oracle_text']=r['oracle_text'].replace('0/1','1/1')
        with self.assertRaises(ValueError):m.spec(self.declaration(m.MUTATION),r)
    def test_exact_JSON_and_distinct_supported_variants(self):
        cid=m.CEDARS;r=self.oracle[self.names[cid]]
        for change in({'version':2.0},{'version':True},{'family':'other'},{'variants':[]},{'variants':['animate_0','animate_0']},{'variants':['foreign_fake_actor_0']}):
            d=self.declaration(cid);d.update(change)
            with self.assertRaises(ValueError):m.spec(d,r)
        d=self.declaration(cid);d['params']['base'][0]=4.0
        with self.assertRaises(ValueError):m.spec(d,r)
    def test_independent_witness_printed_stats(self):
        o=deepcopy(self.oracle);o['Grizzly Bears']['power']='3'
        with self.assertRaises(ValueError):m.validate_witnesses(o,self.rows)
    def test_all_sources_paid_on_real_own_main_and_wallets_zeroed(self):
        for cid in m.MODES:
            b=self.board(cid);self.assertEqual(b.steps[0],dict(op='turn',player=b.owner,value=0))
            self.assertEqual([(x['player'],x['color'],x['value'])for x in b.steps[:16]if x['op']=='set_mana'],[(p,k,0)for p in(0,1)for k in range(6)])
            self.assertIn(dict(op='cast',ref='source',value=1),b.steps)
            self.assertFalse(any(x['op']in('set_life','set_counter','set_card_state','set_color','set_history','bind_internal_effect','activate_granted_mana','require_can_cast')for x in b.steps))
    def test_Genju_has_no_creature_animation_before_real_paid_resolution(self):
        for cid in m.GENJU:
            b=self.board(cid);ss=b.steps;a=next(i for i,x in enumerate(ss)if x['op']=='activate'and x.get('ref')=='source');z=next(i for i in range(a+1,len(ss))if ss[i]['op']=='resolve')
            self.assertFalse(any(x['op']=='assert_card'and x.get('ref')=='host'and x.get('property')in('power','toughness')for x in ss[:z]))
            self.assertIn(dict(op='require_can_activate',ref='source',value=1),ss[:a]);self.assertTrue(b.animated);self.assertEqual(b.mana,[[0]*6,[0]*6])
            self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),m.BASE[cid])
    def test_Genju_exact_independent_colors_and_Spirit_observer(self):
        for cid,color in((m.CEDARS,{'G'}),(m.FALLS,{'U'}),(m.FIELDS,{'W'})):
            b=self.board(cid);self.assertEqual(b.colors('host'),color)
            self.assertTrue(any(x['op']=='assert_matching_permanents'and x.get('property')=='subtype_Spirit'and x['value']==1 for x in b.steps))
    def test_fresh_Awaken_uses_actual_land_play_before_Aura_and_attack(self):
        b=self.board(m.AWAKEN);ss=b.steps;p=next(i for i,x in enumerate(ss)if x['op']=='play_land');c=next(i for i,x in enumerate(ss)if x['op']=='cast'and x.get('ref')=='source');a=next(i for i,x in enumerate(ss)if x['op']=='attack')
        self.assertLess(p,c);self.assertLess(c,a);self.assertFalse(any(x['op']=='advance_turn'for x in ss));self.assertEqual(b.life[b.foe],13)
        self.assertEqual(b.colors('host'),{'R'});self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(7,7))
    def test_Flying_and_damage_life_are_actual_combat_receipts(self):
        b=self.board(m.FALLS);self.assertEqual([x['value']for x in b.steps if x['op']=='block'],[0]);self.assertEqual(b.life[b.foe],17)
        b=self.board(m.FIELDS);self.assertEqual(b.life[b.owner],22);self.assertEqual(b.life[b.foe],18)
    def test_artifact_animation_and_disabling_base_parameters(self):
        for cid in(m.ENSOUL,m.TOUCH):
            b=self.board(cid);self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(5,5));self.assertTrue(b.artifact('host'));self.assertTrue(b.creature('host'))
        b=self.board(m.MUTATION);self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(0,1));self.assertTrue(b.artifact('host'))
        b=self.board(m.FREEZE);self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(0,4));self.assertEqual(b.colors('host'),{'R','U'});self.assertEqual([x['value']for x in b.steps if x['op']=='attack'],[0])
    def test_actual_phase_provenance_and_no_fake_type_aliases(self):
        for cid in m.MODES:
            b=self.board(cid)
            for i,x in enumerate(b.steps):
                if x['op']=='untap_step':self.assertEqual(b.steps[i-1],dict(op='advance_turn'))
                if x['op']=='upkeep_step':self.assertEqual(b.steps[i-1],dict(op='untap_step',player=x['player']))
                if x['op']=='require_card'and x.get('property')=='csvid':self.assertIn(x['value'],{v['csvid']for v in self.rows.values()})
class BroadAnimationRules(AnimationControls):
    def scene(self,cid,mode,p=0):
        b=m.Board(self.rows[self.names[cid]],p,mode,self.rows,self.oracle);b.run();return b
    def test_real_age_before_persistent_ordinary_actions(self):
        for cid in m.MODES:
            b=self.scene(cid,'remove_aura');s=b.steps
            self.assertGreaterEqual(sum(x['op']=='advance_turn'for x in s),2)
            self.assertEqual([x['ref']for x in s if x['op']=='cast'],['source','removal'])
            self.assertEqual(b.objects['source']['zone'],'graveyard')
            self.assertEqual(b.objects['host']['zone'],'battlefield')
    def test_actual_cost_short_uses_real_tapped_producer_and_no_target_intent(self):
        for cid in m.MODES:
            b=self.scene(cid,'source_short');s=b.steps;c=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='source')
            self.assertEqual(s[c]['value'],0);self.assertTrue(b.tapped['host'])
            tw=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='twiddle')
            self.assertLess(tw,c);self.assertTrue(any(x['op']=='resolve'for x in s[tw:c]))
            self.assertFalse(any(x['op']=='choose_target'for x in s[tw+1:c]))
            self.assertEqual(sum(b.mana[b.owner]),sum(b.price('source'))-1)
    def test_real_pending_target_probes_are_bound_to_paid_stack(self):
        for cid in m.MODES:
            b=self.scene(cid,'target_scope');s=b.steps;cast=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='source');resolve=next(i for i in range(cast+1,len(s))if s[i]['op']=='resolve')
            probes=[x for x in s[cast+1:resolve]if x['op']=='can_target_creature']
            if cid in(*m.GENJU,m.AWAKEN,m.ENSOUL,m.TOUCH):
                self.assertEqual(probes,[])
                self.assertEqual(b.setup[next(i for i,x in enumerate(b.setup)if x['ref']=='host')]['zone'],'hand')
                guard=next(i for i,x in enumerate(s)if x['op']=='require_can_cast'and x['ref']=='source')
                self.assertEqual(s[guard]['value'],0);self.assertLess(guard,cast)
                creation=next(i for i,x in enumerate(s)if x['op']in('play_land','cast')and x.get('ref')=='host')
                self.assertLess(guard,creation);self.assertLess(creation,cast)
                self.assertEqual(s[cast-1],dict(op='choose_target',ref='host',player=b.owner))
            else:self.assertEqual([(x['other'],x['value'])for x in probes],[('host',1),('wrong_type',0)])
            self.assertEqual(b.objects['source']['zone'],'battlefield')
    def test_printed_Genju_expiry_has_actual_next_own_turn_attack_denial(self):
        for cid in m.GENJU:
            b=self.scene(cid,'expiry');self.assertEqual([x['value']for x in b.steps if x['op']=='attack'],[1,0])
            self.assertFalse(b.animated);self.assertEqual(b.objects['host']['zone'],'battlefield')
            b=self.scene(cid,'removed_animation');self.assertEqual([x['value']for x in b.steps if x['op']=='attack'],[1,0]);self.assertEqual(b.objects['source']['zone'],'graveyard')
    def test_Genju_fresh_is_not_haste_but_Awaken_is(self):
        for cid in m.GENJU:
            b=self.scene(cid,'fresh_denied');self.assertEqual([x['value']for x in b.steps if x['op']=='attack'],[0]);self.assertTrue(any(x['op']=='play_land'for x in b.steps));self.assertFalse(any(x['op']=='advance_turn'for x in b.steps))
        self.assertEqual(self.board(m.AWAKEN).life[0],13)
    def test_real_optional_death_return_and_nondeath_contrasts(self):
        for cid in m.GENJU:
            for mode in('return_land','return_animated','foreign_return'):
                b=self.scene(cid,mode);self.assertEqual(b.objects['source']['zone'],'hand');self.assertEqual(b.objects['host']['zone'],'graveyard')
                self.assertEqual([x['value']for x in b.steps if x['op']=='choose_dialog'],[0])
            b=self.scene(cid,'return_decline');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual([x['value']for x in b.steps if x['op']=='choose_dialog'],[1])
            self.assertIn('return_decline_0',m.variants(m.classify(self.oracle[self.names[cid]],cid)));self.assertNotIn('return_decline_1',m.variants(m.classify(self.oracle[self.names[cid]],cid)))
            b=self.scene(cid,'bounce_no_return');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertFalse(any(x['op']=='choose_dialog'for x in b.steps))
    def test_fields_life_is_recipient_owned_actual_damage_not_Aura_owned(self):
        b=self.scene(m.FIELDS,'life_foreign');self.assertEqual(b.objects['host']['player'],1);self.assertEqual(b.life,[18,22])
        b=self.scene(m.FIELDS,'life_twice');self.assertEqual(b.life,[24,18]);self.assertEqual(sum(x['op']=='activate'and x.get('ref')=='source'for x in b.steps),2)
        b=self.scene(m.FIELDS,'life_prevented');self.assertEqual(b.life,[20,20]);self.assertTrue(any(x['op']=='cast'and x['ref']=='fog'for x in b.steps))
    def test_base_effect_keeps_actual_counter_and_temporary_pump_additive(self):
        for cid in m.MODES:
            b=self.scene(cid,'growth');self.assertTrue(any(x['op']=='assert_card'and x.get('property')=='power'and x['value']==m.BASE[cid][0]+3 for x in b.steps))
            self.assertTrue(any(x['op']=='require_can_cast'and x['ref']=='growth'for x in b.steps));self.assertTrue(any(x['op']=='advance_turn'for x in b.steps))
            b=self.scene(cid,'minus_counter');self.assertEqual(b.minus['host'],1);self.assertTrue(any(x['op']=='activate'and x['ref']=='fume'for x in b.steps))
            self.assertEqual(b.objects['host']['zone'],'graveyard'if cid in(m.MUTATION,m.SPIRES,m.FOWL)else'battlefield')
    def test_independent_Giant_Wall_and_enchantment_type_receipts(self):
        b=self.scene(m.AWAKEN,'giant_type');self.assertEqual(b.stat('behemoth','power'),8)
        b=self.scene(m.FREEZE,'wall_type');self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(1,4))
        b=self.scene(m.MUTATION,'loses_enchantment');self.assertEqual(b.stat('other','power'),4)
        b=self.scene(m.FREEZE,'retains_enchantment');self.assertEqual(b.stat('other','power'),5)
        self.assertFalse(any(x.get('property')in('subtype_Giant','subtype_Wall','is_enchantment')for cid,mode in((m.AWAKEN,'giant_type'),(m.FREEZE,'wall_type'),(m.MUTATION,'loses_enchantment'))for x in self.scene(cid,mode).steps))
    def test_actual_indestructible_vs_zero_toughness_and_ability_restoration(self):
        b=self.scene(m.MUTATION,'indestructible');self.assertEqual(b.objects['host']['zone'],'battlefield');self.assertEqual(b.objects['other']['zone'],'graveyard')
        b=self.scene(m.MUTATION,'minus_counter');self.assertEqual(b.objects['host']['zone'],'graveyard')
        for cid in(m.MUTATION,m.FREEZE):
            b=self.scene(cid,'removed_ability');self.assertEqual(b.life[b.foe],19);self.assertTrue(b.tapped['host']);self.assertEqual([x['value']for x in b.steps if x['op']=='can_activate'and x.get('ref')=='host'][-2:],[1,0])
    def test_touch_return_owner_distinct_from_Aura_owner_and_nondeath(self):
        b=self.scene(m.TOUCH,'foreign_dies_returns');self.assertEqual(b.objects['host']['player'],1);self.assertEqual(b.objects['host']['zone'],'hand');self.assertEqual(b.objects['source']['player'],0);self.assertEqual(b.objects['source']['zone'],'graveyard')
        b=self.scene(m.TOUCH,'exile_not_death');self.assertEqual(b.objects['host']['zone'],'exile');self.assertEqual(b.life[0],25)
    def test_sole_legal_host_guard_before_actual_growth_selector(self):
        for cid in m.MODES:
            b=self.scene(cid,'growth');self.assertEqual(b.objects['other']['zone'],'hand');self.assertEqual(b.objects['away']['zone'],'hand')
            s=b.steps;guard=next(i for i,x in enumerate(s)if x['op']=='require_can_cast'and x['ref']=='growth');self.assertEqual(s[guard+1],dict(op='choose_target',ref='host',player=b.owner))
    def test_replay_repeats_real_cast_and_real_Genju_activation(self):
        for cid in m.MODES:
            b=self.scene(cid,'replay');self.assertEqual(sum(x['op']=='cast'and x['ref']=='source'for x in b.steps),2);self.assertEqual(sum(x['op']=='restore'for x in b.steps),1)
            self.assertEqual(sum(x['op']=='activate'and x.get('ref')=='source'for x in b.steps),2 if cid in m.GENJU else 0)
    def test_native_color_indexes_are_shared_and_exact(self):
        for cid,c in((m.CEDARS,'G'),(m.FALLS,'U'),(m.FIELDS,'W')):
            for seat in(0,1):
                b=self.scene(cid,'mana_retained',seat);self.assertEqual(b.mana[seat][m.COLORS[c]],1)
                self.assertEqual(sum(b.mana[seat]),1)
    def test_released_followers_keep_full_pinned_identity_and_scope(self):
        for cid in(m.SPIRES,m.REDUCE,m.WRAPPINGS,m.FOWL):
            record=self.oracle[self.names[cid]];m.spec(self.declaration(cid),record)
        self.assertEqual(self.rows[self.names[m.REDUCE]]['handler'],self.rows[self.names[m.WRAPPINGS]]['handler'])
        self.assertEqual(m.BASE[m.SPIRES],(6,1));self.assertEqual(m.BASE[m.FOWL],(1,1))
    def test_numeric_followers_preserve_native_abilities_and_Bird_disables(self):
        for cid in(m.REDUCE,m.WRAPPINGS):
            b=self.scene(cid,'ability_retained');self.assertEqual(b.life[b.foe],19);self.assertTrue(b.tapped['host']);self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(0,2))
        b=self.scene(m.FOWL,'lost_ability');self.assertEqual([x['value']for x in b.steps if x['op']=='can_activate'and x.get('ref')=='host'][-1],0)
        self.assertTrue(any(x.get('property')=='subtype_Bird'and x['value']==1 for x in b.steps))
    def test_follower_Flying_loss_and_actual_Aura_removal_restore_combat(self):
        b=self.scene(m.FOWL,'loses_flying');self.assertEqual([x['value']for x in b.steps if x['op']=='block'],[1]);self.assertEqual(b.objects['host']['zone'],'graveyard')
        b=self.scene(m.FOWL,'restored_flying');self.assertEqual([x['value']for x in b.steps if x['op']=='block'],[0]);self.assertEqual(b.life[b.foe],19)
    def test_Spires_real_red_mana_and_real_zero_toughness_death(self):
        b=self.scene(m.SPIRES,'mana_retained');self.assertEqual(b.mana[b.owner][m.COLORS['R']],1)
        b=self.scene(m.SPIRES,'minus_counter');self.assertEqual(b.objects['host']['zone'],'graveyard');self.assertEqual(b.objects['source']['zone'],'hand')
        self.assertEqual([x['value']for x in b.steps if x['op']=='choose_dialog'],[0])
if __name__=='__main__':unittest.main()
