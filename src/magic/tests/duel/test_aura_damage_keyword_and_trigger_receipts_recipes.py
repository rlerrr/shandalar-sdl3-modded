"""Self-contained source-relative discovery guards for the five paid controls."""
from pathlib import Path
from copy import deepcopy
import json,sys,unittest
sys.dont_write_bytecode=True
ROOT=next(p for p in Path(__file__).resolve().parents if(p/'src/magic/tests/duel').is_dir())
sys.path[:0]=[str(Path(__file__).resolve().parent),str(ROOT/'src/magic/tests/duel')]
import aura_damage_keyword_and_trigger_receipts_recipes as m
class AuraDamageKeywordControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        d=m.profiles();pins=d['sources']|d['witnesses'];cls.oracle={n:v['oracle']for n,v in pins.items()};cls.rows={n:v['registry']for n,v in pins.items()};cls.names={v['registry']['csvid']:n for n,v in d['sources'].items()}
    def board(self,cid):
        b=m.Board(self.rows[self.names[cid]],0,m.SCENES[cid],self.rows,self.oracle);b.run();return b
    def test_exact_five_whole_records_and_strict_declarations(self):
        self.assertEqual(set(m.MODES),{11495,12957,4190,4422,14182});self.assertFalse(m.CONTROL_ONLY);m.validate_witnesses(self.oracle,self.rows)
        for cid,n in self.names.items():
            o=self.oracle[n];shape=m.classify(o,cid);d=dict(family=m.FAMILY,version=2,params=shape,variants=m.variants(shape),oracle_text=o['oracle_text']);m.spec(d,o)
            for change in({'version':True},{'version':2.0},{'params':dict(shape,csvid=True)},{'variants':['made_up_0']}):
                x=deepcopy(d);x.update(change)
                with self.assertRaises(ValueError):m.spec(x,o)
            x=deepcopy(o);x['oracle_text']+=' changed'
            with self.assertRaises(ValueError):m.spec(d,x)
    def test_home_selection_is_own_CSVIDs_not_entire_tree(self):
        for cid,n in self.names.items():
            homes=list((m.PROFILE.parent/f'cases/cards/{cid//100:03d}').glob(f'{cid:05d}-*.json'));self.assertEqual(len(homes),1);h=json.loads(homes[0].read_text(encoding='utf8'));self.assertEqual(h['csvid'],cid);self.assertEqual(h['card'],n);self.assertEqual(len(h['recipes']),1);m.spec(h['recipes'][0],self.oracle[n])
    def test_current_utf8_Oracle_and_registry_are_exact(self):
        import generate_cases
        oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_text(encoding='utf8'))['cards'];rows={r['name']:r for r in generate_cases.registry()if r['kind']!='internal'}
        for n in self.oracle:self.assertEqual(self.oracle[n],oracle[n]);self.assertEqual(self.rows[n],rows[n])
    def test_initial_wallets_clear_and_aging_is_actual(self):
        for cid in m.MODES:
            b=self.board(cid);self.assertEqual([(s['player'],s['color'],s['value'])for s in b.steps[:16]if s['op']=='set_mana'],[(p,c,0)for p in(0,1)for c in range(6)])
            self.assertEqual([s['value']for s in b.steps if s['op']=='advance_scheduled_turn'][:2],[1,0]);self.assertEqual(b.mana,[m.ZERO,m.ZERO]);self.assertIn(dict(op='cast',ref='source',value=1),b.steps)
            self.assertFalse(any(s['op']in('set_counter','set_life','set_history','set_color','set_tapped','set_attachment','can_target_creature','activate_granted_mana')for s in b.steps))
    def test_infect_two_forms_and_real_source_loss(self):
        b=self.board(m.PHYRESIS);self.assertEqual(b.poison,[0,1]);self.assertEqual(b.life,[20,19]);self.assertEqual(b.minus['victim'],1);self.assertEqual(b.marks['victim'],0);self.assertEqual((b.stat('victim','power'),b.stat('victim','toughness')),(2,2));self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertTrue(b.tapped['host'])
        self.assertEqual(sum(s==dict(op='activate',ref='host',value=1)for s in b.steps),3);self.assertEqual([s['value']for s in b.steps if s['op']=='choose_dialog'],[1,1])
    def test_hybrid_uniquely_payable_wallet_and_flying_lifelink(self):
        b=self.board(m.GIFT);i=b.steps.index(dict(op='cast',ref='source',value=1));funds={x['color']:x['value']for x in b.steps[i-8:i]if x['op']=='set_mana'and x['player']==0};self.assertEqual(funds,{0:1,1:0,2:0,3:0,4:0,5:2});self.assertEqual(self.oracle[self.names[m.GIFT]]['mana_cost'],'{1}{W/B}{W/B}')
        self.assertIn(dict(op='block',ref='blocker',other='host',value=0),b.steps);self.assertEqual(b.life,[23,17]);self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(2,2));self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertTrue(b.tapped['host']);self.assertFalse(any(s['op']=='choose_dialog'for s in b.steps))
    def test_Sigil_negative_creature_damage_then_mandatory_player_bounce(self):
        b=self.board(m.SIGIL);self.assertEqual(b.marks['away'],1);self.assertTrue(b.live('away'));self.assertEqual(b.objects['victim']['zone'],'hand');self.assertEqual(b.objects['victim']['owner'],1);self.assertEqual(b.life,[20,19]);self.assertTrue(b.live('source'))
        self.assertEqual(sum(s==dict(op='choose_target',ref='victim',player=0)for s in b.steps),1);self.assertIn(dict(op='choose_player',player=0,value=1),b.steps)
        acts=[i for i,s in enumerate(b.steps)if s==dict(op='activate',ref='host',value=1)];self.assertEqual(len(acts),2);q=b.steps.index(dict(op='choose_target',ref='victim',player=0));self.assertGreater(q,acts[-1]);self.assertEqual(next(s['op']for s in b.steps[q+1:]),'resolve')
    def test_Charisma_actual_control_rebind_cleanup_and_source_return(self):
        b=self.board(m.CHARISMA);self.assertEqual(b.objects['victim']['owner'],1);self.assertEqual(b.objects['victim']['player'],1);self.assertEqual(b.objects['victim']['zone'],'battlefield');self.assertEqual(b.marks['victim'],0);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertFalse(b.tapped['host'])
        self.assertEqual([s['player']for s in b.steps if s['op']=='bind_permanent'],[0,1]);self.assertEqual([s['value']for s in b.steps if s['op']=='bind_permanent'],[110,110]);self.assertIn(dict(op='cleanup'),b.steps);self.assertEqual([s['value']for s in b.steps if s['op']=='advance_scheduled_turn'],[1,0,1,0])
        a=b.steps.index(dict(op='cast',ref='remove',value=1));r=b.steps.index(dict(op='bind_permanent',ref='victim',player=1,value=110));self.assertLess(a,r)
    def test_Ward_existing_Aura_bonus_native_color_probes_and_colorless_damage(self):
        b=self.board(m.WARD);self.assertTrue(b.live('source')and b.live('old_aura'));self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(5,6));self.assertEqual(b.marks['host'],1);self.assertEqual(b.life,[20,20]);self.assertEqual(b.objects['red']['zone'],'graveyard');self.assertTrue(b.tapped['rod'])
        self.assertEqual([(s['ref'],s['other'],s['value'],s['index'])for s in b.steps if s['op']=='probe_activation_target'],[('red','away',1,-1),('red','host',0,-1),('blue','away',1,-1),('blue','host',0,-1)])
        self.assertIn(dict(op='block',ref='host',other='red',value=1),b.steps);self.assertIn(dict(op='cast',ref='rod',value=1),b.steps);self.assertIn(dict(op='activate',ref='rod',value=1),b.steps)
    def test_combat_and_probe_receipts_do_not_use_raw_keyword_aliases(self):
        for cid in m.MODES:
            b=self.board(cid);self.assertFalse(any(s.get('property')in('infect','flying','lifelink','protection','is_basic','is_land')for s in b.steps));self.assertFalse(any(s['op']=='can_target_creature'for s in b.steps))
        b=self.board(m.WARD)
        for r in('red','blue'):
            i=b.steps.index(dict(op='probe_activation_target',ref=r,other='away',index=-1,value=1));self.assertEqual(b.steps[i-1],dict(op='require_can_activate',ref=r,value=1))
    def test_typed_counter_getters_are_supported_and_live_only(self):
        for cid in m.MODES:
            b=self.board(cid);self.assertTrue(all(s['counter_kind']=='minus1'and s['value']>=0 for s in b.steps if s['op']=='assert_counter'))
        b=self.board(m.WARD);death=b.steps.index(dict(op='combat_damage'));self.assertFalse(any(s.get('ref')=='red'and s['op']in('require_card','assert_card','assert_counter')for s in b.steps[death+1:]))
    def test_scope_and_unqualified_intents_remain_explicit(self):
        g=' '.join(m.GAPS);self.assertIn('not complete card acceptance',g);self.assertIn('no observed Native/Wasm',g);self.assertIn('uniquely payable',g);self.assertIn('unsupported sentinel-1',g);self.assertIn('physical',g);self.assertIn('Full matrices',g)
class AuraWholeMatrix(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        d=m.profiles();pins=d['sources']|d['witnesses'];cls.oracle={n:v['oracle']for n,v in pins.items()};cls.rows={n:v['registry']for n,v in pins.items()};cls.names={v['registry']['csvid']:n for n,v in d['sources'].items()}
    def board(self,cid,mode):
        b=m.Board(self.rows[self.names[cid]],0,mode,self.rows,self.oracle);b.run();return b
    def test_all_full_variants_are_distinct_and_use_real_actions(self):
        total=0
        for cid in m.MODES:
            variants=m.variants(m.classify(self.oracle[self.names[cid]],cid));self.assertEqual(len(variants),len(set(variants)));total+=len(variants)
            for v in variants:
                mode,seat=v.rsplit('_',1);b=self.board(cid,mode);self.assertFalse(any(s['op']in('set_poison','set_counter','set_life','set_history','set_color','set_tapped','set_controller','set_attachment','can_target_creature','activate_granted_mana')for s in b.steps));self.assertTrue(all(s['counter_kind']in('minus1','plus1')and s['value']>=0 for s in b.steps if s['op']=='assert_counter'))
        self.assertEqual(total,65)
    def test_new_controls_have_actual_combat_actor_owner_scope(self):
        b=self.board(m.PHYRESIS,'combat_creature');self.assertEqual(b.minus['victim'],2);self.assertEqual(b.objects['host']['zone'],'graveyard');self.assertEqual(b.marks['victim'],0);self.assertEqual((b.stat('victim','power'),b.stat('victim','toughness')),(1,1))
        b=self.board(m.SIGIL,'owner_not_controller');self.assertEqual(b.objects['victim']['owner'],1);self.assertEqual(b.objects['victim']['zone'],'hand');self.assertEqual(b.objects['victim']['player'],1);self.assertEqual(b.objects['theft']['zone'],'graveyard');self.assertEqual(b.life,[19,20])
        b=self.board(m.CHARISMA,'foreign_host');self.assertEqual(b.objects['host']['player'],1);self.assertEqual(b.objects['victim']['owner'],1);self.assertEqual(b.objects['victim']['player'],0);self.assertEqual(b.marks['victim'],1)
    def test_hybrid_all_supported_distributions_and_honest_residue(self):
        for mode,fee in(('black_payment',[1,2,0,0,0,0]),('mixed_payment',[1,1,0,0,0,1]),('options_payment',[1,2,0,0,0,2])):
            b=self.board(m.GIFT,mode);self.assertEqual(b.source_fee(),fee);self.assertEqual(b.life,[23,17]);self.assertEqual(b.mana,[m.ZERO,m.ZERO])
            modes=[s['value']for s in b.steps if s['op']=='choose_dialog'];self.assertEqual(modes,[1]if mode=='options_payment'else[])
        b=self.board(m.GIFT,'options_payment');self.assertIn(dict(op='assert_mana',player=0,color=5,value=2),b.steps);self.assertEqual(self.oracle[self.names[m.GIFT]]['mana_cost'],'{1}{W/B}{W/B}')
    def test_infect_real_counter_cancel_growth_and_damage_forms(self):
        b=self.board(m.PHYRESIS,'counter_cancel');self.assertEqual(b.plus['victim'],0);self.assertEqual(b.minus['victim'],0);self.assertEqual(b.marks['victim'],0);self.assertIn(dict(op='cast',ref='boost',value=1),b.steps);self.assertIn(dict(op='assert_counter',ref='victim',counter_kind='plus1',value=1),b.steps)
        b=self.board(m.PHYRESIS,'power_count');self.assertEqual(b.poison,[0,5]);self.assertEqual(b.growth['host'],0);self.assertEqual(b.stat('host','power'),2);self.assertIn(dict(op='cleanup'),b.steps)
        b=self.board(m.PHYRESIS,'foreign_host');self.assertEqual(b.objects['host']['player'],1);self.assertEqual(b.poison,[1,0]);self.assertEqual(b.life,[20,20])
    def test_prevention_and_life_loss_are_not_actual_damage_rewards(self):
        for cid in(m.PHYRESIS,m.GIFT):
            b=self.board(cid,'prevented_combat');self.assertEqual(b.life,[20,20]);self.assertEqual(b.poison,[0,0]);self.assertIn(dict(op='cast',ref='fog',value=1),b.steps)
        for cid in(m.PHYRESIS,m.SIGIL,m.CHARISMA):
            b=self.board(cid,'life_loss');self.assertEqual(b.life,[20,18]);self.assertEqual(b.poison,[0,0]);self.assertEqual(sum(o['zone']=='hand'and o['player']==1 for o in b.objects.values()),2);self.assertTrue(b.live('victim'))
    def test_lifelink_uses_actual_fixed_damage_and_recipient_controller(self):
        b=self.board(m.GIFT,'noncombat_player');self.assertEqual(b.stat('host','power'),2);self.assertEqual(b.life,[21,19])
        b=self.board(m.GIFT,'noncombat_creature');self.assertEqual(b.life,[21,20]);self.assertEqual(b.marks['victim'],1)
        b=self.board(m.GIFT,'foreign_host');self.assertEqual(b.objects['host']['player'],1);self.assertEqual(b.life,[19,21]);self.assertEqual(b.objects['source']['player'],0)
        b=self.board(m.GIFT,'reach_blocker');self.assertEqual(b.life,[23,20]);self.assertEqual(b.marks['host'],2);self.assertEqual(b.marks['blocker'],3);self.assertTrue(b.live('host')and b.live('blocker'))
    def test_Sigil_bounded_repeats_no_target_and_physical_role(self):
        b=self.board(m.SIGIL,'twice');self.assertEqual(b.life,[20,18]);self.assertEqual(b.objects['victim']['zone'],'hand');self.assertEqual(b.objects['victim2']['zone'],'hand');self.assertEqual(sum(s['op']=='choose_target'and s.get('ref')in('victim','victim2')for s in b.steps),2)
        b=self.board(m.SIGIL,'no_target');self.assertNotIn('victim',b.objects);self.assertEqual(b.life,[20,19]);self.assertFalse(any(s['op']=='choose_target'and s.get('ref')=='victim'for s in b.steps))
        b=self.board(m.SIGIL,'foreign_host');self.assertEqual(b.objects['host']['player'],1);self.assertEqual(b.life,[19,20]);self.assertEqual(b.objects['victim']['zone'],'hand');self.assertEqual(b.objects['victim']['owner'],0)
    def test_counter_target_loss_and_real_distinct_source_replay(self):
        for cid in m.MODES:
            for mode in('countered','target_lost'):
                b=self.board(cid,mode);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertIn(dict(op='resolve_response'),b.steps);self.assertIn(dict(op='cast_response',ref='counter'if mode=='countered'else'bounce',value=1),b.steps)
        for cid in(m.PHYRESIS,m.GIFT,m.SIGIL,m.CHARISMA):
            b=self.board(cid,'replay');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['source2']['zone'],'battlefield');self.assertIn(dict(op='cast',ref='source2',value=1),b.steps)
    def test_Ward_is_bounded_and_has_fatal_admission_before_prospective_tail(self):
        self.assertEqual(len(m.EXTRA[m.WARD]),5);b=self.board(m.WARD,'all_color_blocks');a=b.steps.index(dict(op='require_card',ref='source',property='in_play',value=1));c=b.steps.index(dict(op='begin_attackers'));self.assertLess(a,c)
        rejects=[s['ref']for s in b.steps if s['op']=='block'and s['value']==0];self.assertEqual(rejects,['white','blue','black','red','green']);self.assertIn(dict(op='block',ref='colorless',other='host',value=1),b.steps);self.assertEqual(b.marks['host'],1);self.assertEqual(b.objects['colorless']['zone'],'graveyard')
if __name__=='__main__':unittest.main()
