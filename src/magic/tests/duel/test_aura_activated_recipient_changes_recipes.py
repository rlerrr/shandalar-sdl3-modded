"""Self-contained source-relative discovery guards for the five paid controls."""
from pathlib import Path
from copy import deepcopy
import json,sys,unittest
sys.dont_write_bytecode=True
ROOT=next(p for p in Path(__file__).resolve().parents if(p/'src/magic/tests/duel').is_dir())
sys.path[:0]=[str(Path(__file__).resolve().parent),str(ROOT/'src/magic/tests/duel')]
import aura_activated_recipient_changes_recipes as m
class AuraActivatedRecipientControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        d=m.profiles();pins=d['sources']|d['witnesses'];cls.oracle={n:v['oracle']for n,v in pins.items()};cls.rows={n:v['registry']for n,v in pins.items()};cls.names={v['registry']['csvid']:n for n,v in d['sources'].items()}
    def board(self,cid):
        b=m.Board(self.rows[self.names[cid]],0,m.SCENES[cid],self.rows,self.oracle);b.run();return b
    def test_exact_five_whole_records_and_strict_declarations(self):
        self.assertEqual(set(m.MODES),{12144,1651,617,7966,1807});self.assertFalse(m.CONTROL_ONLY);m.validate_witnesses(self.oracle,self.rows)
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
    def test_Burden_real_foreign_recipient_and_repeat_legal_offturn(self):
        b=self.board(m.BURDEN);self.assertEqual(b.objects['host']['player'],1);self.assertEqual(b.objects['source']['player'],0);self.assertTrue(b.tapped['host']);self.assertEqual(b.active,1)
        self.assertEqual(sum(s==dict(op='activate',ref='source',value=1)for s in b.steps),2);self.assertIn(dict(op='require_can_activate',ref='host',value=1),b.steps);self.assertFalse(any(s['op']=='choose_target'and i>next(j for j,x in enumerate(b.steps)if x==dict(op='cast',ref='source',value=1))for i,s in enumerate(b.steps)))
    def test_Torture_counters_are_permanent_not_source_dependent(self):
        b=self.board(m.TORTURE);self.assertEqual(b.minus,2);self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(1,1));self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertFalse(b.tapped['host']);self.assertEqual(b.active,1)
        self.assertEqual({s['counter_kind']for s in b.steps if s['op']=='assert_counter'},{'minus1'});self.assertIn(dict(op='assert_counter',ref='host',counter_kind='minus1',value=2),b.steps)
    def test_Dream_nonempty_multicolor_uses_real_loop_and_indefinite_effect(self):
        b=self.board(m.DREAM);self.assertEqual([s['value']for s in b.steps if s['op']=='choose_dialog'],[3,1,5]);self.assertEqual(b.color,20);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(2,2));self.assertIn(dict(op='require_can_activate',ref='source',value=0),b.steps);self.assertIn(dict(op='cleanup'),b.steps)
        self.assertEqual(b.steps[-1],dict(op='assert_card',ref='host',property='color',value=20))
    def test_Stasis_move_changes_actual_untap_receiver(self):
        b=self.board(m.STASIS);self.assertEqual(b.attached['source'],'alternate');self.assertFalse(b.tapped['host']);self.assertTrue(b.tapped['alternate']);self.assertEqual(b.life,[20,17]);self.assertEqual(sum(s==dict(op='activate',ref='host',value=1)for s in b.steps),1);self.assertEqual(sum(s==dict(op='activate',ref='alternate',value=1)for s in b.steps),2)
        self.assertIn(dict(op='choose_target',ref='alternate',player=0),b.steps);self.assertIn(dict(op='require_can_activate',ref='alternate',value=0),b.steps)
    def test_Merseine_binds_unique_actual_legacy_after_paid_entry(self):
        b=self.board(m.MERSEINE);binding=dict(op='bind_internal_effect',ref='legacy',player=0,value=902);self.assertEqual(sum(s==binding for s in b.steps),3);i=b.steps.index(binding);self.assertLess(next(j for j,s in enumerate(b.steps)if s==dict(op='cast',ref='source',value=1)),i)
        self.assertFalse(any(o['name']=='static host effect'for o in b.objects.values()));self.assertFalse(any(s['op']=='assert_counter'for s in b.steps));self.assertEqual(sum(s==dict(op='activate',ref='legacy',value=1)for s in b.steps),3)
    def test_Merseine_printed_recipient_fee_not_Aura_fee_and_removal_effect(self):
        b=self.board(m.MERSEINE);self.assertEqual(self.oracle['Grizzly Bears']['mana_cost'],'{1}{G}');self.assertEqual(b.net,0);self.assertFalse(b.tapped['host']);self.assertEqual(b.life,[20,20])
        for i,s in enumerate(b.steps):
            if s==dict(op='require_can_activate',ref='legacy',value=1):
                funds={x['color']:x['value']for x in b.steps[i-7:i]if x['op']=='set_mana'};self.assertEqual(funds,{0:1,1:0,2:0,3:1,4:0,5:0});self.assertEqual(b.steps[i+1],dict(op='activate',ref='legacy',value=1));self.assertIn(dict(op='assert_stack',value=1),b.steps[i+2:i+8])
    def test_limits_are_explicit_not_inferred_knowns(self):
        g=' '.join(m.GAPS);self.assertIn('not complete card acceptance',g);self.assertIn('no observed Native/Wasm',g);self.assertIn('no supported net counter getter',g);self.assertIn('indefinite',g);self.assertIn('Foreign nonmana execution',g);self.assertIn('zero counters',g)
class AuraFullMatrix(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        d=m.profiles();pins=d['sources']|d['witnesses'];cls.oracle={n:v['oracle']for n,v in pins.items()};cls.rows={n:v['registry']for n,v in pins.items()};cls.names={v['registry']['csvid']:n for n,v in d['sources'].items()}
    def board(self,cid,mode):
        b=m.Board(self.rows[self.names[cid]],0,mode,self.rows,self.oracle);b.run();return b
    def test_every_variant_runs_and_only_real_resource_actions(self):
        for cid in m.MODES:
            modes=m.variants(m.classify(self.oracle[self.names[cid]],cid));self.assertEqual(len(modes),len(set(modes)))
            for variant in modes:
                mode,seat=variant.rsplit('_',1);b=self.board(cid,mode)
                self.assertFalse(any(s['op']in('set_counter','set_life','set_history','set_color','set_tapped','set_attachment','can_target_creature','activate_granted_mana')for s in b.steps))
                self.assertTrue(all(s.get('counter_kind')=='minus1'for s in b.steps if s['op']=='assert_counter'))
    def test_new_controls_have_distinct_whole_rule_effects(self):
        self.assertTrue(self.board(m.BURDEN,'shroud_recipient').tapped['host'] is False)
        self.assertEqual(self.board(m.TORTURE,'lethal_counters').objects['host']['zone'],'graveyard')
        self.assertEqual(self.board(m.DREAM,'next_turn_recolor').color,4)
        b=self.board(m.STASIS,'move_foreign');self.assertEqual(b.objects['alternate']['player'],1);self.assertEqual(b.attached['source'],'alternate');self.assertTrue(b.tapped['alternate']);self.assertFalse(b.tapped['host'])
        b=self.board(m.MERSEINE,'free_cost');self.assertEqual(b.objects['host']['name'],'Memnite');self.assertFalse(b.tapped['host']);self.assertEqual(b.net,0)
    def test_short_fees_do_not_forge_effects_or_consume_foe_funds(self):
        for cid,mode in((m.BURDEN,'short_ability'),(m.TORTURE,'short_black'),(m.TORTURE,'short_generic'),(m.STASIS,'short_blue'),(m.STASIS,'short_generic'),(m.MERSEINE,'short_green'),(m.MERSEINE,'short_generic')):
            b=self.board(cid,mode);self.assertFalse(any(s['op']=='activate'for s in b.steps));self.assertIn(dict(op='require_can_activate',ref='legacy'if cid==m.MERSEINE else'source',value=0),b.steps)
        for cid in(m.BURDEN,m.TORTURE,m.STASIS,m.MERSEINE):
            b=self.board(cid,'foreign_funds');self.assertTrue(any(b.mana[1]));self.assertEqual(b.mana[0],m.ZERO)
    def test_counter_and_target_loss_use_real_parent_spell_bridge(self):
        for cid in m.MODES:
            for mode in('countered','target_lost'):
                b=self.board(cid,mode);self.assertIn(dict(op='cast_response',ref='counter'if mode=='countered'else'bounce',value=1),b.steps);self.assertIn(dict(op='resolve_response'),b.steps);self.assertEqual(b.objects['source']['zone'],'graveyard')
                if mode=='target_lost':self.assertEqual(b.objects['host']['zone'],'hand');self.assertFalse(any(s['op']=='assert_counter'and s.get('value')==-1 for s in b.steps))
    def test_Merseine_uses_actual_host_actor_and_typed_printed_cost(self):
        b=self.board(m.MERSEINE,'foreign_host');self.assertEqual(b.objects['host']['player'],1);self.assertEqual([s['player']for s in b.steps if s['op']=='bind_internal_effect'],[1,1,1]);self.assertEqual(b.net,0);self.assertFalse(b.tapped['host'])
        b=self.board(m.MERSEINE,'printed_red_cost');self.assertEqual(b.objects['host']['name'],'Hill Giant');self.assertEqual(self.oracle['Hill Giant']['mana_cost'],'{3}{R}');self.assertEqual(b.net,0)
    def test_no_specialty_counter_or_post_death_ref_observer(self):
        for cid in m.MODES:
            b=self.board(cid,'host_dies');self.assertFalse(b.live('host'));self.assertEqual(b.objects['source']['zone'],'graveyard')
            last_cast=max(i for i,s in enumerate(b.steps)if s['op']=='cast');self.assertFalse(any(s['op']in('assert_counter','assert_card','require_card')and s.get('ref')=='host'for s in b.steps[last_cast+1:]))
    def test_Dream_nonempty_choices_latest_effect_and_real_cleanup(self):
        b=self.board(m.DREAM,'all_colors');self.assertEqual(b.color,62);self.assertEqual([s['value']for s in b.steps if s['op']=='choose_dialog'],[0,1,2,3,4])
        b=self.board(m.DREAM,'next_turn_recolor');self.assertEqual(b.color,4);self.assertEqual([s['value']for s in b.steps if s['op']=='choose_dialog'],[3,5,1,5]);self.assertIn(dict(op='cleanup'),b.steps);self.assertEqual(b.active,1)
    def test_replay_is_distinct_paid_source_object(self):
        for cid in m.MODES:
            b=self.board(cid,'replay');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['source2']['zone'],'battlefield');self.assertIn(dict(op='cast',ref='source2',value=1),b.steps)
    def test_ability_response_is_real_ordinary_Instant_not_spell_only_bridge(self):
        b=self.board(m.STASIS,'move_target_lost');self.assertIn(dict(op='cast',ref='bounce',value=1),b.steps);self.assertFalse(any(s['op']=='cast_response'for s in b.steps));self.assertEqual(b.objects['alternate']['zone'],'hand');self.assertEqual(b.attached['source'],'host')
if __name__=='__main__':unittest.main()
