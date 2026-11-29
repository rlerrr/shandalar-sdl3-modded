"""Installed self-contained ordinary-discovery guards for four actual controls."""
from pathlib import Path
from copy import deepcopy
import json,sys,unittest
sys.dont_write_bytecode=True
ROOT=next(p for p in Path(__file__).resolve().parents if(p/'src/magic/tests/duel').is_dir())
sys.path[:0]=[str(Path(__file__).resolve().parent),str(ROOT/'src/magic/tests/duel')]
import aura_token_and_delayed_lifecycle_receipts_recipes as m
class AuraTokenLifecycleControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        d=m.profiles();pins=d['sources']|d['witnesses'];cls.oracle={n:v['oracle']for n,v in pins.items()};cls.rows={n:v['registry']for n,v in pins.items()};cls.names={v['registry']['csvid']:n for n,v in d['sources'].items()}
    def board(self,cid):
        b=m.Board(self.rows[self.names[cid]],0,m.SCENES[cid],self.rows,self.oracle);b.run();return b
    def test_exact_whole_records_declarations_and_own_homes(self):
        self.assertEqual(set(m.MODES),{9522,11051,7846,17327});m.validate_witnesses(self.oracle,self.rows)
        for cid,n in self.names.items():
            o=self.oracle[n];shape=m.classify(o,cid);d=dict(family=m.FAMILY,version=2,params=shape,variants=m.variants(shape),oracle_text=o['oracle_text']);m.spec(d,o)
            for delta in({'version':True},{'version':2.0},{'params':dict(shape,csvid=True)},{'variants':['invented_0']}):
                x=deepcopy(d);x.update(delta)
                with self.assertRaises(ValueError):m.spec(x,o)
            homes=list((m.PROFILE.parent/f'cases/cards/{cid//100:03d}').glob(f'{cid:05d}-*.json'));self.assertEqual(len(homes),1)
            h=json.loads(homes[0].read_text(encoding='utf8'));self.assertEqual(h['csvid'],cid);m.spec(h['recipes'][0],o)
    def test_current_Oracle_registry_pins(self):
        import generate_cases
        oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_text(encoding='utf8'))['cards'];rows={r['name']:r for r in generate_cases.registry()if r['kind']!='internal'}
        for n in self.oracle:self.assertEqual(self.oracle[n],oracle[n]);self.assertEqual(self.rows[n],rows[n])
    def test_actual_aging_clear_wallets_no_synthetic_actions(self):
        prohibited={'set_life','set_counter','set_history','set_color','set_tapped','set_attachment','can_target_creature','activate_granted_mana'}
        for cid in m.MODES:
            b=self.board(cid);self.assertEqual([(s['player'],s['color'],s['value'])for s in b.steps[:16]if s['op']=='set_mana'],[(p,c,0)for p in(0,1)for c in range(6)])
            self.assertEqual([s['value']for s in b.steps if s['op']=='advance_scheduled_turn'][:2],[1,0]);self.assertEqual(b.mana,[m.ZERO,m.ZERO]);self.assertFalse(any(s['op']in prohibited for s in b.steps));self.assertIn(dict(op='cast',ref='source',value=1),b.steps)
    def test_provider_activation_cost_and_recipient_tap(self):
        for cid in(m.MASTERY,m.TWIN,m.FLICKER):
            b=self.board(cid);i=b.steps.index(dict(op='activate',ref='source',value=1));self.assertEqual(b.steps[i-1],dict(op='require_can_activate',ref='source',value=1))
            pending=next(j for j in range(i+1,len(b.steps))if b.steps[j]['op']=='resolve');self.assertIn(dict(op='assert_stack',value=1),b.steps[i:pending]);self.assertIn(dict(op='assert_card',ref='host',property='tapped',value=int(cid!=m.FLICKER)),b.steps[i:pending])
            self.assertFalse(b.tapped['source'])
    def test_Master_creator_traits_haste_damage_and_exile(self):
        b=self.board(m.MASTERY);self.assertEqual(b.life,[20,18]);self.assertEqual([s['ref']for s in b.steps if s['op']=='attack'],['elemental0','elemental1']);self.assertEqual(b.tokens['elemental0']['power'],1)
        self.assertTrue(all(b.objects[r]['zone']=='ceased'for r in('elemental0','elemental1')));self.assertTrue(b.live('host')and b.live('source'));self.assertTrue(b.tapped['host'])
        self.assertIn(dict(op='assert_matching_permanents',player=0,index=18726,property='subtype_Elemental',value=1),b.steps);self.assertIn(dict(op='assert_matching_permanents',player=0,index=18726,property='color',value=16),b.steps)
        self.assertEqual([s['op']for s in b.steps if s['op']=='choose_player'],[]);self.assertEqual(sum(s['op']=='activate'for s in b.steps),1)
    def test_Twin_copy_group_isolated_by_real_paid_bounce(self):
        b=self.board(m.TWIN);self.assertEqual(b.life,[20,18]);self.assertEqual(b.objects['host']['zone'],'hand');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['copy']['zone'],'ceased')
        self.assertIn(dict(op='bind_permanent_copy',ref='copy',player=0,index=1,value=106),b.steps)
        i=b.steps.index(dict(op='cast',ref='bounce',value=1));j=b.steps.index(dict(op='assert_matching_permanents',player=0,index=106,property='token',value=1));self.assertLess(i,j);self.assertEqual([s['ref']for s in b.steps if s['op']=='attack'],['copy'])
    def test_Flicker_three_physical_cards_paid_fee_and_fresh_return(self):
        b=self.board(m.FLICKER);self.assertEqual(b.life,[20,20]);self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(3,4));self.assertTrue(all(b.live(r)for r in('host','old_aura','source')))
        self.assertEqual([s['ref']for s in b.steps if s['op']=='bind_permanent'],['host','old_aura','source']);self.assertIn(dict(op='assert_zone',player=0,zone='exile',value=3),b.steps);self.assertFalse(b.tapped['host'])
        i=b.steps.index(dict(op='activate',ref='source',value=1));funds={s['color']:s['value']for s in b.steps[i-9:i]if s['op']=='set_mana'};self.assertEqual(funds,{0:2,1:0,2:0,3:0,4:0,5:2})
    def test_Shadow_real_haste_attack_then_owner_upkeep_and_reveal(self):
        b=self.board(m.SHADOW);self.assertEqual(b.life,[20,15]);self.assertEqual(b.objects['host']['zone'],'graveyard');self.assertTrue(b.live('library0_2')and b.live('source'));self.assertEqual(b.attached['source'],'library0_2')
        self.assertEqual([s['ref']for s in b.steps if s['op']=='attack'],['host','library0_2']);self.assertIn(dict(op='cast',ref='host',value=1),b.steps)
        self.assertEqual([s for s in b.steps if s['op']=='choose_zone'],[dict(op='choose_zone',player=0,value=-1),dict(op='choose_zone',player=1,value=-1)])
        self.assertEqual([s['value']for s in b.steps if s['op']=='assert_offered_card'],[91,91,110]);self.assertEqual([s['value']for s in b.steps if s['op']=='assert_zone_card'],[239,91,91])
        self.assertEqual([s['value']for s in b.steps if s['op']=='advance_scheduled_turn'],[1,0,1,0]);self.assertEqual(sum(s['op']=='upkeep_step'and s['player']==0 for s in b.steps),2)
    def test_live_token_properties_use_supported_matching_scope(self):
        for cid in m.MODES:
            b=self.board(cid);self.assertFalse(any(s['op']=='assert_card'and s.get('property')in('token','haste','subtype_Elemental','subtype_Bear')for s in b.steps));self.assertFalse(any(s.get('property')=='sick'for s in b.steps))
        self.assertIn('metadata only',' '.join(m.GAPS));self.assertIn('after the end step',' '.join(m.GAPS));self.assertFalse(m.CONTROL_ONLY)
    def test_distinct_whole_matrix_no_repeated_Shadow_failure(self):
        self.assertEqual(sum(len(v)for v in m.MODES.values()),39)
        self.assertEqual(m.variants(m.classify(self.oracle['Shifting Shadow'],m.SHADOW))[0],m.SCENES[m.SHADOW]+'_0')
        for cid,modes in m.MODES.items():
            self.assertEqual(len(set(modes)),len(modes))
            for mode in modes:
                b=m.Board(self.rows[self.names[cid]],0,mode,self.rows,self.oracle);b.run();self.assertGreater(len(b.steps),80)
                self.assertFalse(any(s['op']in('set_counter','set_life','set_history','set_tapped','set_attachment','activate_granted_mana')for s in b.steps))
    def matrix(self,cid,mode):
        b=m.Board(self.rows[self.names[cid]],0,mode,self.rows,self.oracle);b.run();return b
    def test_independent_mastery_power_at_resolution_and_last_information(self):
        b=self.matrix(m.MASTERY,'power_at_resolution');self.assertEqual(len(b.tokens),5);self.assertEqual(b.life,[20,15]);self.assertEqual(b.buff,{})
        i=b.steps.index(dict(op='activate',ref='source',value=1));j=b.steps.index(dict(op='cast',ref='growth',value=1));self.assertLess(i,j);self.assertIn(dict(op='assert_stack',value=2),b.steps[i:j+8])
        b=self.matrix(m.MASTERY,'host_removed_pending');self.assertEqual(b.objects['host']['zone'],'hand');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(len(b.tokens),2);self.assertEqual(b.life,[20,18])
        b=self.matrix(m.MASTERY,'zero_power');self.assertEqual(len(b.tokens),0);self.assertEqual(b.life,[20,20])
    def test_copy_printed_values_exclude_real_pump_and_counters(self):
        b=self.matrix(m.TWIN,'growth_not_copied');self.assertEqual(len(b.tokens),1);t=next(iter(b.tokens));self.assertEqual(b.tokens[t]['power'],2);self.assertEqual(b.life,[20,18])
        b=self.matrix(m.TWIN,'counter_not_copied');self.assertEqual(b.plus['host'],1);self.assertIn(dict(op='assert_counter',ref='host',counter_kind='plus1',value=1),b.steps);self.assertIn(dict(op='assert_counter',ref='made0',counter_kind='plus1',value=0),b.steps)
        b=self.matrix(m.TWIN,'printed_pinger_copy');self.assertEqual(b.life,[20,19]);self.assertIn(dict(op='activate',ref='made0',value=1),b.steps)
    def test_flicker_owner_return_and_token_false_condition(self):
        b=self.matrix(m.FLICKER,'foreign_owner_return');self.assertEqual(b.objects['host']['owner'],1);self.assertEqual(b.objects['host']['player'],1);self.assertEqual(b.objects['source']['player'],0);self.assertEqual(b.objects['old_aura']['player'],0);self.assertTrue(b.live('host'));self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(3,4));self.assertIn(dict(op='cast',ref='borrow',value=1),b.steps)
        b=self.matrix(m.FLICKER,'token_host_no_return');self.assertEqual(b.objects['host']['zone'],'ceased');self.assertEqual(b.objects['source']['zone'],'exile');self.assertTrue(b.live('other_soldier'));self.assertIn(dict(op='cast',ref='alarm',value=1),b.steps)
        for mode in('short_white','short_generic'):
            b=self.matrix(m.FLICKER,mode);self.assertIn(dict(op='require_can_activate',ref='source',value=0),b.steps);self.assertFalse(any(s['op']=='activate'for s in b.steps))
    def test_Shadow_indestructible_and_nontrigger_contrasts_are_distinct(self):
        for mode in('indestructible_replacement','creature_top_replacement'):
            b=self.matrix(m.SHADOW,mode);self.assertTrue(b.live('host'));self.assertEqual(b.objects['host']['name'],'Darksteel Myr');self.assertEqual(b.life,[20,17]);self.assertTrue(b.live('source'));self.assertEqual(sum(s['op']=='choose_zone'for s in b.steps),2)
        for mode in('nonowner_upkeep','source_removed_before_upkeep','host_bounce_before_upkeep'):
            b=self.matrix(m.SHADOW,mode);self.assertFalse(any(s['op']=='choose_zone'for s in b.steps));self.assertEqual(sum(o['zone']=='library'and o['player']==0 for o in b.objects.values()),4)
    def test_foreign_admission_has_fatal_guard_before_any_target_intent(self):
        b=self.matrix(m.TWIN,'foreign_admission');i=b.steps.index(dict(op='require_can_cast',ref='source',value=1));self.assertEqual(b.objects['host']['owner'],1);self.assertEqual(b.steps[i+1],dict(op='choose_target',ref='host',player=0));self.assertFalse(any(s['op']=='activate'for s in b.steps))
if __name__=='__main__':unittest.main()
