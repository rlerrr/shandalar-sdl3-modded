"""Ordinary discovery guards; profiles and model are source-relative, no OUT peers."""
from pathlib import Path
from copy import deepcopy
import sys,unittest
sys.dont_write_bytecode=True
ROOT=next(p for p in Path(__file__).resolve().parents if(p/'src/magic/tests/duel').is_dir())
sys.path[:0]=[str(Path(__file__).resolve().parent),str(ROOT/'src/magic/tests/duel')]
import aura_life_and_card_trigger_receipts_recipes as m
class TriggerAuraControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=m.profiles();pins=p['sources']|p['witnesses'];cls.oracle={n:v['oracle']for n,v in pins.items()};cls.rows={n:v['registry']for n,v in pins.items()};cls.names={v['registry']['csvid']:n for n,v in p['sources'].items()}
    def board(self,cid):
        mode,seat=m.CONTROL_VARIANTS[cid][0].rsplit('_',1);b=m.Board(self.rows[self.names[cid]],int(seat),mode,self.rows,self.oracle);b.run();return b
    def declaration(self,cid):
        r=self.oracle[self.names[cid]];shape=m.classify(r,cid);return dict(family=m.FAMILY,version=2,params=shape,variants=m.variants(shape),oracle_text=r['oracle_text'])
    def test_exact_whole_Oracle_and_population(self):
        self.assertEqual(set(m.MODES),{12936,14557,11710,13817,18377,11648,190,11919,1916,932,12160});m.validate_witnesses(self.oracle,self.rows)
        r=deepcopy(self.oracle[self.names[m.HARVEST]]);r['oracle_text']=r['oracle_text'].replace('6','5')
        with self.assertRaises(ValueError):m.spec(self.declaration(m.HARVEST),r)
    def test_exact_types_and_variant_guards(self):
        r=self.oracle[self.names[m.WISH]]
        for edit in({'version':2.0},{'version':True},{'family':'wrong'},{'variants':[]},{'variants':['dies_0','dies_0']},{'variants':['fake_history_0']}):
            d=self.declaration(m.WISH);d.update(edit)
            with self.assertRaises(ValueError):m.spec(d,r)
        d=self.declaration(m.WISH);d['params']['csvid']=float(m.WISH)
        with self.assertRaises(ValueError):m.spec(d,r)
    def test_witness_Oracle_not_runtime_output_defines_LKI(self):
        o=deepcopy(self.oracle);o['Hill Giant']['power']='4'
        with self.assertRaises(ValueError):m.validate_witnesses(o,self.rows)
        b=self.board(m.WISH);self.assertEqual(b.life,[23,17]);self.assertEqual(b.objects['host']['zone'],'graveyard')
        b=self.board(m.FRUIT);self.assertEqual(b.life,[20,22]);self.assertEqual([o['name']for o in b.objects.values()if o['zone']=='hand'and o['player']==1],['Forest','Island'])
    def test_real_paid_own_main_and_all_seeded_wallets_zero(self):
        for cid in m.MODES:
            b=self.board(cid);s=b.steps;self.assertEqual(s[0],dict(op='turn',player=b.owner,value=0))
            self.assertEqual([(x['player'],x['color'],x['value'])for x in s[:16]if x['op']=='set_mana'],[(p,k,0)for p in(0,1)for k in range(6)])
            self.assertIn(dict(op='cast',ref='source',value=1),s);self.assertFalse(any(x['op']in('set_life','set_counter','set_history','set_card_state','set_color','activate_granted_mana')for x in s))
            self.assertEqual(b.mana,[[0]*6,[0]*6])
    def test_dying_target_queue_is_after_actual_spell_cast_before_resolve(self):
        b=self.board(m.WISH);s=b.steps;c=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='kill');target=next(i for i in range(c+1,len(s))if s[i]['op']=='choose_player');resolve=next(i for i in range(c+1,len(s))if s[i]['op']=='resolve')
        self.assertLess(c,target);self.assertLess(target,resolve);self.assertEqual(s[target],dict(op='choose_player',player=0,value=1))
    def test_artifact_death_reward_is_fixed6_to_Aura_controller(self):
        b=self.board(m.HARVEST);self.assertEqual(b.life,[26,20]);self.assertEqual(b.objects['host']['name'],'Sol Ring');self.assertEqual(b.objects['host']['zone'],'graveyard');self.assertEqual(b.objects['source']['zone'],'graveyard')
        self.assertTrue(any(x['op']=='cast'and x['ref']=='kill'for x in b.steps))
    def test_Salve_actual_mode_and_permanent_counter_gain(self):
        b=self.board(m.SUNBOND);self.assertEqual(b.plus['host'],3);self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(5,5));self.assertEqual(b.life,[20,23])
        s=b.steps;heal=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='heal');self.assertIn(dict(op='choose_dialog',player=1,value=1),s[:heal]);self.assertTrue(any(x['op']=='assert_counter'and x.get('ref')=='host'and x.get('value')==3 for x in s[heal:]))
    def test_historic_artifact_leave_draw_and_untargeted_types_not_guessed(self):
        b=self.board(m.WARD);self.assertEqual(b.objects['host']['zone'],'hand');self.assertEqual(b.objects['source']['zone'],'graveyard')
        self.assertEqual([o['name']for o in b.objects.values()if o['zone']=='hand'and o['player']==0],['Sol Ring','Forest','Island'])
        self.assertFalse(any(x.get('property')in('is_historic','is_legendary','subtype_Saga')for x in b.steps))
    def test_real_phase_sequence_and_Dose_loss_not_damage(self):
        b=self.board(m.DOSE);self.assertEqual(b.life,[20,19]);self.assertTrue(b.tapped['host']);self.assertEqual(b.damage_history,[])
        for cid in m.MODES:
            s=self.board(cid).steps
            for i,x in enumerate(s):
                if x['op']=='untap_step':self.assertEqual(s[i-1],dict(op='advance_turn'))
                if x['op']=='upkeep_step':
                    last=max(j for j in range(i)if s[j]['op']=='untap_step');self.assertEqual(s[last]['player'],x['player']);self.assertTrue(all(y['op'].startswith('choose_')for y in s[last+1:i]))
    def test_Power_Leak_zero_pool_actual_Aura_chain_not_bare_seeded_Aura(self):
        b=self.board(m.LEAK);self.assertEqual(b.owner,1);self.assertEqual(b.life,[20,18]);self.assertEqual((b.stat('recipient','power'),b.stat('recipient','toughness')),(3,4))
        self.assertEqual([x['ref']for x in b.steps if x['op']=='cast'],['host','source']);self.assertEqual(next(x for x in b.setup if x['ref']=='host')['zone'],'hand')
    def test_Curse_actual_player_cast_and_owner_selected_upkeep_damage(self):
        b=self.board(m.PIERCED);self.assertEqual(b.enchanted_player,1);self.assertEqual(b.life,[20,19]);self.assertNotIn('host',b.objects)
        self.assertEqual([x for x in b.steps if x['op']=='choose_player'],[dict(op='choose_player',player=0,value=1),dict(op='choose_player',player=0,value=1)])
        self.assertTrue(any(x['op']=='upkeep_step'and x['player']==1 for x in b.steps))
class CompleteTriggerRules(unittest.TestCase):
    setUpClass=classmethod(TriggerAuraControls.setUpClass.__func__)
    def scene(self,cid,mode,p=0):
        b=m.Board(self.rows[self.names[cid]],p,mode,self.rows,self.oracle);b.run();return b
    def test_real_LKI_growth_and_exact_card_order(self):
        b=self.scene(m.WISH,'growth_lki');self.assertEqual(b.life,[26,14]);self.assertTrue(any(x['op']=='cast'and x['ref']=='growth'for x in b.steps))
        b=self.scene(m.FRUIT,'growth_lki');self.assertEqual(b.life,[25,20]);self.assertEqual([o['name']for o in b.objects.values()if o['zone']=='hand'and o['player']==0],['Forest','Island','Mountain','Plains','Swamp'])
        b=self.scene(m.FRUIT,'big_toughness');self.assertEqual(b.life,[26,20])
    def test_foreign_recipient_rewards_stay_with_Aura_controller(self):
        b=self.scene(m.FRUIT,'foreign');self.assertEqual(b.objects['host']['player'],1);self.assertEqual(b.life,[22,20]);self.assertEqual(sum(o['zone']=='hand'and o['player']==0 for o in b.objects.values()),2)
        b=self.scene(m.HARVEST,'foreign');self.assertEqual(b.life,[26,20]);self.assertEqual(b.objects['host']['player'],1)
    def test_Sunbond_granted_trigger_belongs_to_actual_recipient(self):
        b=self.scene(m.SUNBOND,'foreign_gain');self.assertEqual(b.life,[20,23]);self.assertEqual(b.plus['host'],3);self.assertEqual(b.objects['host']['player'],1)
        b=self.scene(m.SUNBOND,'aura_owner_gain');self.assertEqual(b.life,[23,20]);self.assertEqual(b.plus.get('host',0),0)
        b=self.scene(m.SUNBOND,'second_gain');self.assertEqual((b.life[0],b.plus['host']),(26,6))
        b=self.scene(m.SUNBOND,'remove_keeps');self.assertEqual((b.life[0],b.plus['host']),(26,3));self.assertEqual(b.objects['source']['zone'],'graveyard')
    def test_loss_damage_and_countered_gain_do_not_create_counters(self):
        for mode in('life_loss','damage_only'):
            b=self.scene(m.SUNBOND,mode);self.assertEqual(b.life,[18,20]);self.assertEqual(b.plus.get('host',0),0)
        b=self.scene(m.SUNBOND,'countered_heal');self.assertEqual(b.life,[20,20]);self.assertEqual(b.plus.get('host',0),0);self.assertEqual(b.objects['counter']['zone'],'graveyard')
        b=self.scene(m.SUNBOND,'combat');self.assertEqual(b.life,[23,15]);self.assertTrue(any(x['op']=='combat_damage'for x in b.steps))
    def test_Ward_historic_disjunction_and_real_safe_Saga_entry(self):
        for mode in('legendary_leave','saga_leave'):
            b=self.scene(m.WARD,mode);self.assertEqual(b.objects['host']['zone'],'hand');self.assertEqual(sum(o['zone']=='hand'and o['name']in('Forest','Island')for o in b.objects.values()),2)
        b=self.scene(m.WARD,'saga_leave');self.assertEqual(b.saga_lore,1);self.assertTrue(any(x['op']=='cast'and x['ref']=='host'for x in b.steps))
        self.assertFalse(any(x['zone']=='battlefield'and 'Land'in self.oracle[x['name']]['type_line']for x in b.setup))
        self.assertTrue(any(x['op']=='assert_counter'and x.get('counter_kind')=='lore'and x['value']==1 for x in b.steps))
        b=self.scene(m.WARD,'nonhistoric_leave');self.assertFalse(any(o['zone']=='hand'and o['name']=='Forest'for o in b.objects.values()))
    def test_actual_hexproof_source_admission_scope_not_generic_Aura_probe(self):
        b=self.scene(m.WARD,'hexproof');self.assertIn(dict(op='require_can_cast',ref='enemy_kill',value=0),b.steps)
        self.assertEqual([r for r,o in b.objects.items()if o['zone']=='battlefield'and 'Creature'in self.oracle[o['name']]['type_line']],['host'])
        self.assertFalse(any(x['op']=='can_target_creature'for x in b.steps))
        b=self.scene(m.WARD,'removed_hexproof');self.assertIn(dict(op='require_can_cast',ref='enemy_kill',value=1),b.steps)
    def test_foreign_hexproof_leaves_via_real_untargeted_destruction(self):
        b=self.scene(m.WARD,'foreign_leave');self.assertEqual(b.objects['host']['player'],1);self.assertEqual(b.objects['host']['zone'],'graveyard')
        cast=next(i for i,x in enumerate(b.steps)if x['op']=='cast'and x['ref']=='wipe');self.assertFalse(any(x['op']=='choose_target'and x.get('ref')=='host'for x in b.steps[cast-1:cast]))
        self.assertEqual(sum(o['zone']=='hand'and o['player']==0 for o in b.objects.values()),3)
    def test_Dose_actual_turn_scope_external_untap_and_life_loss(self):
        b=self.scene(m.DOSE,'foreign_upkeep');self.assertEqual(b.life,[20,19]);self.assertTrue(b.tapped['host'])
        b=self.scene(m.DOSE,'other_upkeep');self.assertEqual(b.life,[20,20]);self.assertTrue(b.tapped['host'])
        b=self.scene(m.DOSE,'external_untap');self.assertEqual(b.life,[19,20]);self.assertFalse(b.tapped['host'])
        b=self.scene(m.DOSE,'prevention_loss');self.assertEqual(b.life,[19,20]);self.assertEqual(b.damage_history,[])
    def test_Dose_real_mana_is_spent_without_refilling_the_produced_pool(self):
        b=self.scene(m.DOSE,'artifact_mana');s=b.steps;act=next(i for i,x in enumerate(s)if x['op']=='activate'and x['ref']=='host');cast=next(i for i in range(act+1,len(s))if s[i]['op']=='cast'and s[i]['ref']=='millstone')
        self.assertFalse(any(x['op']=='set_mana'for x in s[act+1:cast]));self.assertEqual(b.mana,[[0]*6,[0]*6]);self.assertTrue(b.tapped['host']);self.assertIn(dict(op='can_activate',ref='host',value=0),s)
    def test_Leak_real_human_upkeep_payments_and_damage_floor(self):
        for n,life in((1,19),(2,20),(3,20)):
            b=self.scene(m.LEAK,'pay'+str(n));self.assertEqual(b.life,[life,20]);self.assertEqual(sum(b.tapped['pay'+str(i)]for i in range(3)),n)
            self.assertEqual(sum(x['op']=='choose_mana_source'for x in b.steps),n);self.assertIn(dict(op='choose_x',player=0,value=n),b.steps)
            self.assertEqual(b.mana,[[0]*6,[0]*6])
        self.assertNotIn('pay2_1',m.variants(m.classify(self.oracle[self.names[m.LEAK]],m.LEAK)))
    def test_Curse_printed_PW_alternative_real_cast_and_loyalty_damage(self):
        b=self.scene(m.PIERCED,'planeswalker');self.assertEqual(b.loyalty,2);self.assertEqual(b.life,[20,20]);self.assertTrue(any(x['op']=='cast'and x['ref']=='walker'for x in b.steps));self.assertTrue(any(x['op']=='choose_target'and x['ref']=='walker'for x in b.steps))
        b=self.scene(m.PIERCED,'own_player');self.assertEqual(b.life,[19,20])
        b=self.scene(m.PIERCED,'other_upkeep');self.assertEqual(b.life,[20,20])
        b=self.scene(m.PIERCED,'prevented_player');self.assertEqual(b.life,[20,20])
    def test_noninstant_casts_on_actual_own_main_and_no_fake_counter_history(self):
        for cid in m.MODES:
            for variant in m.variants(m.classify(self.oracle[self.names[cid]],cid)):
                mode,p=variant.rsplit('_',1);b=self.scene(cid,mode,int(p));active=b.owner
                for x in b.steps:
                    if x['op']=='turn':active=x['player']
                    if x['op']=='cast'and x['value']==1:
                        ref=x['ref'];record=self.oracle[b.objects[ref]['name']]
                        if 'Instant'not in record['type_line']:self.assertEqual(active,b.objects[ref]['player'],(cid,variant,ref))
                    self.assertNotIn(x['op'],('set_counter','set_history','set_card_state','set_life','set_color','activate_granted_mana'))
    def test_real_replay_and_sacrifice_cost_remain_separate_from_virtual_effects(self):
        for cid in m.MODES:
            b=self.scene(cid,'replay');self.assertEqual(sum(x['op']=='restore'for x in b.steps),1);self.assertEqual(sum(x['op']=='capture'for x in b.steps),1)
        b=self.scene(m.HARVEST,'sacrifice');self.assertEqual(b.life,[27,20]);self.assertEqual(b.objects['host']['zone'],'graveyard');self.assertEqual(b.objects['claw']['zone'],'battlefield')
    def test_released_Minions_reuse_real_mana_payment_receipts(self):
        for n,life in((1,19),(2,20),(3,20)):
            b=self.scene(m.MINION,'pay'+str(n));self.assertEqual(b.life,[life,20]);self.assertEqual(sum(b.tapped['pay'+str(i)]for i in range(3)),n)
            self.assertEqual(sum(x['op']=='choose_mana_source'for x in b.steps),n)
        b=self.scene(m.MINION,'foreign');self.assertEqual(b.objects['host']['player'],1);self.assertEqual(b.life,[20,18])
    def test_CurseArtifact_real_upkeep_chooser_and_sacrifice(self):
        b=self.scene(m.ARTIFACT_CURSE,'take_damage');self.assertEqual(b.life,[18,20]);self.assertEqual([x['value']for x in b.steps if x['op']=='choose_dialog'],[0])
        b=self.scene(m.ARTIFACT_CURSE,'sacrifice');self.assertEqual(b.life,[20,20]);self.assertEqual(b.objects['host']['zone'],'graveyard');self.assertEqual(b.objects['source']['zone'],'graveyard')
        b=self.scene(m.ARTIFACT_CURSE,'indestructible_sac');self.assertEqual(b.objects['host']['name'],'Darksteel Relic');self.assertTrue(any(x['op']=='cast'and x['ref']=='test_destroy'for x in b.steps));self.assertEqual(b.objects['host']['zone'],'graveyard')
        b=self.scene(m.ARTIFACT_CURSE,'foreign');self.assertEqual(b.life,[20,18]);self.assertIn(dict(op='choose_dialog',player=1,value=0),b.steps)
    def test_Thirst_count_uses_attachments_across_all_controllers(self):
        for mode,n in(('one',1),('two',2),('three',3),('other_player_curse',1),('foreign_controller',2),('remove_one',1)):
            b=self.scene(m.THIRST,mode);self.assertEqual(b.life,[20,20-n])
            self.assertEqual(sum(x['op']=='cast'and x['ref']=='source'for x in b.steps),1)
        b=self.scene(m.THIRST,'foreign_controller');self.assertEqual(b.objects['count0']['player'],1);self.assertEqual(b.curse_targets['count0'],1)
        b=self.scene(m.THIRST,'other_upkeep');self.assertEqual(b.life,[20,20])
    def test_Thirst_passive_witness_side_effect_is_independently_pinned(self):
        b=self.scene(m.THIRST,'three');self.assertEqual(b.stat('away','power'),5);self.assertEqual(b.stat('away','toughness'),4)
        b=self.scene(m.THIRST,'other_player_curse');self.assertEqual(b.stat('other','power'),4);self.assertEqual(b.stat('away','power'),7)
        self.assertTrue(all(self.oracle[b.objects[r]['name']]['oracle_text'].endswith('get -1/-1.')for r in b.curse_targets))
if __name__=='__main__':unittest.main()
