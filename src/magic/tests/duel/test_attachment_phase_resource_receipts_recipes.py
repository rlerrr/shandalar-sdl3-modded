"""Self-contained discovery guards for actual Aura phase-resource controls."""
from pathlib import Path
from copy import deepcopy
import sys,unittest
sys.dont_write_bytecode=True
ROOT=next(p for p in Path(__file__).resolve().parents if(p/'src/magic/tests/duel').is_dir())
sys.path[:0]=[str(Path(__file__).resolve().parent),str(ROOT/'src/magic/tests/duel')]
import attachment_phase_resource_receipts_recipes as m

class PhaseResourceControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        d=m.profiles();pins=d['sources']|d['witnesses'];cls.oracle={n:v['oracle']for n,v in pins.items()};cls.rows={n:v['registry']for n,v in pins.items()};cls.names={v['registry']['csvid']:n for n,v in d['sources'].items()}
    def board(self,cid):
        b=m.Board(self.rows[self.names[cid]],m.ACTORS[cid],m.SCENES[cid],self.rows,self.oracle);b.run();return b
    def test_exact_eight_whole_normal_sources(self):
        m.validate_witnesses(self.oracle,self.rows);self.assertEqual(set(m.MODES),{314,79,12331,8719,12862,11915,12829,16877})
        self.assertEqual(sum(len(m.CONTROL_VARIANTS[cid])for cid in self.names),8)
        o=deepcopy(self.oracle[self.names[m.EROSION]]);o['oracle_text']+=' Changed.';s=m.classify(o,m.EROSION)
        with self.assertRaises(ValueError):m.spec(dict(family=m.FAMILY,version=2,params=s,variants=m.variants(s),oracle_text=o['oracle_text']),o)
    def test_strict_declaration_types(self):
        o=self.oracle[self.names[m.TITHE]];s=m.classify(o,m.TITHE);d=dict(family=m.FAMILY,version=2,params=s,variants=m.variants(s),oracle_text=o['oracle_text']);m.spec(d,o)
        for delta in({'version':True},{'version':2.0},{'params':dict(s,csvid=True)},{'variants':[]},{'variants':['invented_0']}):
            x=deepcopy(d);x.update(delta)
            with self.assertRaises(ValueError):m.spec(x,o)
    def test_real_empty_wallets_and_phase_sequences(self):
        forbidden={'set_counter','set_card_state','set_history','set_attachment','set_life','set_color','set_tapped','can_target_creature'}
        for cid in m.MODES:
            b=self.board(cid);s=b.steps
            self.assertEqual([(x['player'],x['color'],x['value'])for x in s[:16]if x['op']=='set_mana'],[(p,c,0)for p in(0,1)for c in range(6)])
            self.assertFalse(any(x['op']in forbidden for x in s))
            visits=[i for i,x in enumerate(s)if x['op']=='advance_scheduled_turn']
            for i in visits:
                p=s[i]['value'];self.assertEqual(s[i+1],dict(op='untap_step',player=p));j=next(j for j in range(i+2,len(s))if s[j]['op']=='upkeep_step')
                self.assertEqual(s[j]['player'],p);self.assertFalse(any(x['op']=='set_mana'for x in s[i:j]))
            self.assertEqual(b.mana,[m.ZERO,m.ZERO]);self.assertFalse(any(x.get('property')in('is_basic','is_land','is_snow')for x in s))
    def test_erosion_real_life_payment_choice(self):
        b=self.board(m.EROSION);self.assertEqual(b.life,[19,20]);self.assertTrue(b.live('host'));self.assertFalse(b.tapped['host'])
        self.assertIn(dict(op='choose_dialog',player=0,value=1),b.steps)
        self.assertFalse(any(x['op']=='choose_mana_source'for x in b.steps))
    def test_farmstead_actual_WW_sources_and_optional_trigger(self):
        b=self.board(m.FARMSTEAD);s=b.steps;self.assertEqual(b.life,[21,20]);self.assertTrue(b.tapped['host']and b.tapped['pay2'])
        i=next(i for i,x in enumerate(s)if x['op']=='choose_trigger_source')
        self.assertEqual(s[i:i+3],[dict(op='choose_trigger_source',ref='source',player=0),dict(op='choose_mana_source',ref='host'),dict(op='choose_mana_source',ref='pay2')])
        self.assertEqual(self.oracle[b.objects['host']['name']]['name'],'Plains')
    def test_authority_only_own_upkeep_real_Human(self):
        b=self.board(m.AUTHORITY);self.assertEqual(b.token_count,1);self.assertEqual(b.objects['token0']['player'],1);self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(2,2))
        binding=next(i for i,x in enumerate(b.steps)if x['op']=='bind_permanent_copy');last=next(x for x in reversed(b.steps[:binding])if x['op']=='upkeep_step');self.assertEqual(last['player'],1)
    def test_embrace_each_real_upkeep_and_printed_plus_three(self):
        b=self.board(m.EMBRACE);self.assertEqual(b.token_count,2);self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(5,5))
        self.assertEqual([x['index']for x in b.steps if x['op']=='bind_permanent_copy'],[0,1]);self.assertTrue(all(b.objects[f'token{i}']['player']==0 for i in range(2)))
    def test_producer_derived_live_token_traits_no_seeded_tokens(self):
        for cid,name in((m.AUTHORITY,'Human'),(m.EMBRACE,'Saproling')):
            b=self.board(cid);tokenid,color,subtype=m.TOKEN_SPECS[name]
            self.assertFalse(any(x['name']==name for x in b.setup))
            self.assertEqual(self.rows[name]['csvid'],tokenid)
            for prop,value in(('token',1),('power',1),('toughness',1),('color',color),('subtype_'+subtype,1)):
                self.assertIn(dict(op='assert_matching_permanents',player=b.owner,index=tokenid,property=prop,value=value),b.steps)
    def test_urban_actual_mana_spent_before_other_player_untap(self):
        b=self.board(m.URBAN);s=b.steps;i=next(i for i,x in enumerate(s)if x==dict(op='activate',ref='host',value=1));j=next(i for i,x in enumerate(s)if x==dict(op='cast',ref='spender',value=1))
        self.assertFalse(any(x['op']=='set_mana'for x in s[i:]));self.assertTrue(any(x==dict(op='assert_mana',player=1,color=m.COLORS['G'],value=1)for x in s[i:j]));self.assertEqual(b.objects['spender']['zone'],'graveyard');self.assertFalse(b.tapped['host']);self.assertEqual(b.active,0)
    def test_oblivion_actual_two_homogeneous_grave_choices(self):
        b=self.board(m.OBLIVION);self.assertEqual(b.enchanted_player,0);self.assertEqual([b.objects[r]['zone']for r in('grave0','grave1')],['exile','exile'])
        self.assertEqual([x for x in b.steps if x['op']=='choose_zone_card'],[dict(op='choose_zone_card',player=0,value=106)]*2);self.assertEqual(b.life,[20,20])
    def test_tithe_mana_value_two_paid_by_real_lands(self):
        b=self.board(m.TITHE);self.assertEqual(self.oracle['Grizzly Bears']['mana_cost'],'{1}{G}');self.assertTrue(b.tapped['pay1']and b.tapped['pay2']);self.assertTrue(b.live('host')and b.live('source'));self.assertEqual(b.life,[20,20])
        self.assertEqual([x['ref']for x in b.steps if x['op']=='choose_mana_source'],['pay1','pay2']);self.assertFalse(any(x['op']=='choose_trigger_source'for x in b.steps))
    def test_reality_actual_unique_human_sacrifice_preserves_life(self):
        b=self.board(m.REALITY);self.assertEqual(b.owner,1);self.assertEqual(b.enchanted_player,0);self.assertEqual(b.objects['victim']['zone'],'graveyard');self.assertEqual(b.life,[20,20]);self.assertTrue(b.live('source'))
        self.assertIn(dict(op='choose_target',ref='victim',player=0),b.steps);self.assertFalse(any(x['op']in('destroy','sacrifice','set_life')for x in b.steps))
    def test_scope_holds_remain_truthful(self):
        text=' '.join(m.GAPS);self.assertIn('Diagnostic one-control-per-card',text);self.assertIn('foreign',text);self.assertIn('zero-fee',text);self.assertIn('AI',text)
        for cid in m.MODES:self.assertTrue(set(m.CONTROL_VARIANTS[cid])<=set(m.variants(m.classify(self.oracle[self.names[cid]],cid))))
    def scene(self,cid,mode,p=0):
        b=m.Board(self.rows[self.names[cid]],p,mode,self.rows,self.oracle);b.run();return b
    def test_matrix_all_variants_start_empty_and_keep_phase_payment_contract(self):
        count=0
        for cid,name in self.names.items():
            variants=m.variants(m.classify(self.oracle[name],cid));self.assertEqual(len(variants),len(set(variants)))
            for variant in variants:
                mode,p=variant.rsplit('_',1);b=self.scene(cid,mode,int(p));count+=1
                self.assertEqual([(x['player'],x['color'],x['value'])for x in b.steps[:16]if x['op']=='set_mana'],[(p,c,0)for p in(0,1)for c in range(6)])
                self.assertFalse(any(x['op']in('set_counter','set_life','set_history','set_card_state','set_tapped','set_attachment')for x in b.steps))
                for i,x in enumerate(b.steps):
                    if x['op']=='untap_step':
                        j=next(j for j in range(i+1,len(b.steps))if b.steps[j]['op']=='upkeep_step')
                        self.assertFalse(any(a['op']=='set_mana'for a in b.steps[i:j]))
        self.assertEqual(count,189)
    def test_erosion_mana_life_and_destroy_are_distinct(self):
        mana=self.scene(m.EROSION,'mana_payment');life=self.scene(m.EROSION,'repeat_life');decline=self.scene(m.EROSION,'decline');ind=self.scene(m.EROSION,'decline_indestructible')
        self.assertTrue(mana.tapped['host']);self.assertEqual(mana.life,[20,20]);self.assertEqual(life.life,[18,20])
        self.assertEqual((decline.objects['host']['zone'],decline.objects['source']['zone']),('graveyard','graveyard'))
        self.assertTrue(ind.live('host')and ind.live('source'));self.assertIn('indestructible',self.oracle['Darksteel Citadel']['oracle_text'].lower())
        foreign=self.scene(m.EROSION,'foreign_life',1);self.assertEqual(foreign.life,[19,20]);self.assertEqual(foreign.objects['host']['player'],0)
    def test_optional_human_payments_do_not_force_AI_policy(self):
        for cid in(m.EROSION,m.FARMSTEAD):
            self.assertNotIn('replay_1',m.variants(m.classify(self.oracle[self.names[cid]],cid)))
        decline=self.scene(m.FARMSTEAD,'decline');self.assertFalse(any(x['op']=='choose_trigger_source'for x in decline.steps));self.assertEqual(decline.life,[20,20]);self.assertFalse(decline.tapped['host']or decline.tapped['pay2'])
        for mode in('one_white','wrong_color'):
            for p in(0,1):
                b=self.scene(m.FARMSTEAD,mode,p);self.assertEqual(b.life,[20,20]);self.assertFalse(any(x['op']=='choose_trigger_source'for x in b.steps))
        paid=self.scene(m.FARMSTEAD,'repeat_white');self.assertEqual(paid.life,[22,20]);self.assertEqual(sum(x['op']=='choose_mana_source'for x in paid.steps),4)
    def test_foreign_tokens_belong_to_host_and_repeated_counts(self):
        for cid in(m.AUTHORITY,m.EMBRACE):
            for p in(0,1):
                b=self.scene(cid,'foreign_host',p);self.assertEqual(b.objects['host']['player'],1-p)
                self.assertTrue(all(o['player']==1-p for r,o in b.objects.items()if r.startswith('token')))
                two=self.scene(cid,'two_sources',p);self.assertEqual(two.token_count,2 if cid==m.AUTHORITY else 4)
                repeat=self.scene(cid,'repeat',p);self.assertEqual(repeat.token_count,2 if cid==m.AUTHORITY else 4)
    def test_source_loss_keeps_prior_tokens_and_removes_only_static_bonus(self):
        for cid in(m.AUTHORITY,m.EMBRACE):
            b=self.scene(cid,'source_after_upkeep');self.assertEqual(b.token_count,1 if cid==m.AUTHORITY else 2);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(2,2))
            self.assertTrue(all(o['zone']=='battlefield'for r,o in b.objects.items()if r.startswith('token')))
    def test_urban_foreign_untap_relative_to_host_not_Aura(self):
        for p in(0,1):
            b=self.scene(m.URBAN,'foreign_host',p);self.assertEqual(b.objects['host']['player'],1-p);self.assertEqual(b.objects['spender']['player'],1-p);self.assertFalse(b.tapped['host']);self.assertEqual(b.active,p)
            i=next(i for i,x in enumerate(b.steps)if x==dict(op='activate',ref='host',value=1));self.assertFalse(any(x['op']=='set_mana'for x in b.steps[i:]))
            repeat=self.scene(m.URBAN,'repeat_mana',p);self.assertEqual(sum(x==dict(op='activate',ref='host',value=1)for x in repeat.steps),2);self.assertEqual(repeat.objects['spender2']['zone'],'graveyard')
    def test_grave_boundary_exact_count_and_independent_other_player(self):
        for mode,n in(('grave_zero',0),('grave_one',1),('exile_two',2),('grave_three',2),('repeat',3)):
            b=self.scene(m.OBLIVION,mode,0);self.assertEqual(sum(o['zone']=='exile'for o in b.objects.values()),n)
        b=self.scene(m.OBLIVION,'opposing_grave',1);self.assertEqual([b.objects[r]['zone']for r in('untouched0','untouched1')],['graveyard','graveyard'])
        b=self.scene(m.OBLIVION,'grave_from_death');self.assertEqual(b.objects['victim']['zone'],'exile');self.assertEqual(b.objects['murder']['zone'],'graveyard');self.assertIn(dict(op='cast',ref='murder',value=1),b.steps)
    def test_tithe_independent_mana_values_and_sacrifice_not_destroy(self):
        for mode,n in(('artifact_one',1),('zero_value',0),('indestructible_short',3),('planeswalker_short',5)):
            b=self.scene(m.TITHE,mode);self.assertEqual(b.tithe_fee(),n)
            if mode in('indestructible_short','planeswalker_short'):self.assertEqual(b.objects['host']['zone'],'graveyard');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertFalse(any(b.tapped[r]for r in b.pay_refs))
            else:self.assertTrue(b.live('host')and b.live('source'))
        b=self.scene(m.TITHE,'planeswalker_short');self.assertIn(dict(op='cast',ref='host',value=1),b.steps)
        b=self.scene(m.TITHE,'decline');self.assertIn(dict(op='choose_cancel_mana',player=0),b.steps);self.assertEqual(b.objects['host']['zone'],'graveyard');self.assertEqual(b.life,[20,20])
    def test_reality_actual_PW_indestructible_and_irrelevant_permanent_paths(self):
        for mode in('planeswalker','indestructible'):
            b=self.scene(m.REALITY,mode,1);self.assertEqual(b.objects['victim']['zone'],'graveyard');self.assertEqual(b.life,[20,20])
        pw=self.scene(m.REALITY,'planeswalker',1);self.assertIn(dict(op='cast',ref='victim',value=1),pw.steps)
        for mode in('no_victim','artifact_only','land_only'):
            b=self.scene(m.REALITY,mode,1);self.assertEqual(b.life,[15,20]);self.assertFalse(any(x.get('ref')=='victim'and x['op']=='choose_target'for x in b.steps))
        repeat=self.scene(m.REALITY,'repeat',1);self.assertEqual(repeat.life,[15,20]);self.assertEqual(repeat.objects['victim']['zone'],'graveyard')
    def test_real_counter_target_loss_and_replay_physical_rebind(self):
        for cid in m.MODES:
            b=self.scene(cid,'countered');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['counter']['zone'],'graveyard');self.assertIn(dict(op='cast_response',ref='counter',value=1),b.steps)
            self.assertFalse(any(x['op']=='choose_target'and x.get('ref')=='source'for x in b.steps))
            replay=self.scene(cid,'replay');self.assertIn(dict(op='bind_hand_copy',ref='source',player=0,index=0,value=cid),replay.steps);self.assertEqual(sum(x==dict(op='cast',ref='source',value=1)for x in replay.steps),2)
            if cid not in(m.OBLIVION,m.REALITY):
                lost=self.scene(cid,'target_lost');self.assertEqual(lost.objects['host']['zone'],'hand');self.assertEqual(lost.objects['source']['zone'],'graveyard')
    def test_actual_wrong_type_and_unpayable_colored_cost_boundaries(self):
        for cid in m.MODES:
            b=self.scene(cid,'short');self.assertEqual(b.objects['source']['zone'],'hand');self.assertIn(dict(op='cast',ref='source',value=0),b.steps);self.assertFalse(any(x['op']=='choose_target'for x in b.steps))
            if cid not in(m.OBLIVION,m.REALITY):
                b=self.scene(cid,'wrong_type');self.assertIn(dict(op='require_can_cast',ref='source',value=0),b.steps);self.assertIn(dict(op='cast',ref='source',value=0),b.steps);self.assertEqual(b.objects['source']['zone'],'hand')
    def test_Farmstead_wrong_type_has_no_surviving_legal_land(self):
        for p in(0,1):
            b=self.scene(m.FARMSTEAD,'wrong_type',p);self.assertNotIn('pay2',b.objects)
            self.assertFalse(any('Land'in self.oracle[o['name']]['type_line']for o in b.objects.values()if o['zone']=='battlefield'))
            self.assertIn(dict(op='cast',ref='source',value=0),b.steps);self.assertEqual(b.mana[p],[0,0,0,0,0,3])
    def test_scripted_grave_selector_tracks_actual_player_even_player_one(self):
        for mode,n in(('exile_two',2),('grave_one',1),('grave_three',2),('repeat',3),('grave_from_death',1),('opposing_grave',2),('replay',2)):
            b=self.scene(m.OBLIVION,mode,0);choices=[x for x in b.steps if x['op']=='choose_zone_card'];self.assertEqual(choices,[dict(op='choose_zone_card',player=1,value=106)]*n)
        b=self.scene(m.OBLIVION,'self_player',1);self.assertEqual([x for x in b.steps if x['op']=='choose_zone_card'],[dict(op='choose_zone_card',player=1,value=106)]*2)

if __name__=='__main__':unittest.main()
