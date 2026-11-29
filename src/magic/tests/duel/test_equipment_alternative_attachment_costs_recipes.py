"""Ordinary source-relative discovery guards for real Equipment control costs."""
from pathlib import Path
from copy import deepcopy
import sys,unittest
sys.dont_write_bytecode=True
ROOT=next(p for p in Path(__file__).resolve().parents if(p/'src/magic/tests/duel').is_dir())
sys.path[:0]=[str(Path(__file__).resolve().parent),str(ROOT/'src/magic/tests/duel')]
import equipment_alternative_attachment_costs_recipes as m
class EquipmentCostControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=m.profiles();pins=p['sources']|p['witnesses'];cls.oracle={n:v['oracle']for n,v in pins.items()};cls.rows={n:v['registry']for n,v in pins.items()};cls.names={v['registry']['csvid']:n for n,v in p['sources'].items()}
    def board(self,cid):
        mode,p=m.CONTROL_VARIANTS[cid][0].rsplit('_',1);b=m.Board(self.rows[self.names[cid]],int(p),mode,self.rows,self.oracle);b.run();return b
    def test_whole_Oracle_and_exact_population(self):
        self.assertEqual(set(m.MODES),{7033,7094,11927,6743,10065,15896,18355,7070,7124});m.validate_witnesses(self.oracle,self.rows)
        o=deepcopy(self.oracle[self.names[m.LASH]]);shape=m.classify(o,m.LASH);d=dict(family=m.FAMILY,version=2,params=shape,variants=m.variants(shape),oracle_text=o['oracle_text']);o['oracle_text']+=' Different rule.'
        with self.assertRaises(ValueError):m.spec(d,o)
    def test_typed_shape_and_variant_rejection(self):
        o=self.oracle[self.names[m.AXE]];shape=m.classify(o,m.AXE);d=dict(family=m.FAMILY,version=2,params=shape,variants=m.variants(shape),oracle_text=o['oracle_text'])
        for edit in({'version':True},{'version':2.0},{'variants':[]},{'variants':['fake_0']},{'family':'other'}):
            x=deepcopy(d);x.update(edit)
            with self.assertRaises(ValueError):m.spec(x,o)
    def test_zero_wallets_real_paid_casts_and_no_setter_shortcuts(self):
        for cid in m.MODES:
            b=self.board(cid);s=b.steps;self.assertEqual([(x['player'],x['color'],x['value'])for x in s[:16]if x['op']=='set_mana'],[(p,k,0)for p in(0,1)for k in range(6)])
            self.assertIn(dict(op='cast',ref='source',value=1),s);self.assertIn(dict(op='activate',ref='source',value=1),s);self.assertEqual(b.equipped,'host')
            self.assertFalse(any(x['op']in('set_life','set_counter','set_history','set_card_state','set_color','set_attachment','can_cast','require_can_cast')for x in s))
    def test_colored_offturn_attach_uses_real_turn_and_exact_wallet(self):
        for cid,color in((m.PLATING,m.COLORS['B']),(m.SUIT,m.COLORS['U'])):
            b=self.board(cid);s=b.steps;i=next(i for i,x in enumerate(s)if x['op']=='activate');self.assertTrue(any(x['op']=='advance_scheduled_turn'for x in s[:i]));self.assertEqual(b.active,b.foe)
            self.assertTrue(any(x['op']=='set_mana'and x['player']==b.owner and x['color']==color and x['value']==2 for x in s[:i]));self.assertEqual([x for x in s if x['op']=='choose_dialog'],[dict(op='choose_dialog',player=1,value=1)]if cid==m.SUIT else[])
    def test_sacrifice_cost_is_real_and_pre_resolution(self):
        b=self.board(m.HAUBERK);s=b.steps;i=next(i for i,x in enumerate(s)if x['op']=='activate');self.assertEqual(s[i-2:i],[dict(op='choose_target',ref='fodder',player=0),dict(op='choose_target',ref='host',player=0)])
        self.assertEqual(b.objects['fodder']['zone'],'graveyard');self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(6,4))
    def test_life_cost_and_nonbasic_Swamp_independent_count(self):
        b=self.board(m.LASH);self.assertEqual(b.life,[20,17]);self.assertEqual(b.objects['land2']['name'],'Badlands');self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(5,5))
    def test_charge_entry_then_cost_before_attachment(self):
        b=self.board(m.SIGIL);s=b.steps;self.assertEqual(b.charges,2);self.assertEqual([x['value']for x in s if x['op']=='choose_x'],[0,3])
        a=next(i for i,x in enumerate(s)if x['op']=='cast');first=next(i for i,x in enumerate(s)if x['op']=='assert_counter'and x['ref']=='source');self.assertGreater(first,a)
        i=next(i for i,x in enumerate(s)if x['op']=='activate');resolve=next(i for i,x in enumerate(s[i+1:],i+1)if x['op']=='resolve');self.assertIn(dict(op='assert_counter',ref='source',counter_kind='charge',value=2),s[i:resolve]);self.assertEqual(b.stat('host','power'),4)
    def test_discard_is_actual_cost_and_full_stat_rider(self):
        b=self.board(m.AXE);self.assertEqual(b.objects['discard']['zone'],'graveyard');self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(4,4));self.assertIn(dict(op='choose_zone_card',player=0,value=self.rows['Forest']['csvid']),b.steps)
    def test_legendary_discount_and_owner_land_scope(self):
        b=self.board(m.BLADE);self.assertIn('Legendary',b.oracle[b.objects['host']['name']]['type_line']);self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(5,5));self.assertTrue(any(x['op']=='set_mana'and x['player']==1 and x['color']==0 and x['value']==3 for x in b.steps))
    def test_shroud_has_before_after_real_native_target_queries(self):
        b=self.board(m.SUIT);self.assertEqual([x['value']for x in b.steps if x['op']=='can_target_creature'],[1,1,0,0])
    def test_artifact_cast_has_no_inherited_Aura_target_plan(self):
        for cid in m.MODES:
            s=self.board(cid).steps;i=next(i for i,x in enumerate(s)if x['op']=='cast')
            self.assertFalse(any(x['op']=='choose_target'for x in s[:i]))
    def test_only_observed_hosted_AI_dialogs_are_queued(self):
        for cid in m.MODES:
            b=self.board(cid);dialogs=[x for x in b.steps if x['op']=='choose_dialog'];self.assertEqual(dialogs,[dict(op='choose_dialog',player=1,value=1)]if cid in(m.SUIT,m.BLADE)else[])
    def test_initial_life_precedes_resource_changes(self):
        for cid in m.MODES:
            s=self.board(cid).steps;i=next(i for i,x in enumerate(s)if x['op']=='cast')
            for p in(0,1):self.assertIn(dict(op='assert_life',player=p,value=20),s[:i])
class EquipmentFullMatrix(EquipmentCostControls):
    def scene(self,cid,mode,p=0):
        b=m.Board(self.rows[self.names[cid]],p,mode,self.rows,self.oracle);b.run();return b
    def test_all_scoped_variants_are_schema_action_models_without_setters(self):
        for cid in m.MODES:
            for variant in m.variants(m.classify(self.oracle[self.names[cid]],cid)):
                mode,p=variant.rsplit('_',1);b=self.scene(cid,mode,int(p))
                self.assertFalse(any(x['op']in('set_life','set_counter','set_card_state','set_color','set_history','set_attachment','require_can_cast')for x in b.steps))
    def test_actual_actor_specific_Sigil_X_path(self):
        for p,expected in((0,[0,3]),(1,[3])):
            b=self.scene(m.SIGIL,'charge_equip',p);self.assertEqual([s['value']for s in b.steps if s['op']=='choose_x'],expected);self.assertEqual(b.charges,2)
    def test_Blackblade_move_pays_normal7_for_nonlegendary_other(self):
        for p in(0,1):
            b=self.scene(m.BLADE,'move',p);self.assertNotIn('Legendary',b.oracle[b.objects['other']['name']]['type_line']);self.assertIn(dict(op='set_mana',player=p,color=0,value=7),b.steps);self.assertEqual(b.equipped,'other')
            self.assertIn(dict(op='choose_dialog',player=p,value=0),b.steps)
        b=self.scene(m.BLADE,'nonlegendary7',0);self.assertFalse(any(s['op']=='choose_dialog'for s in b.steps))
    def test_AI_Axe_removal_is_drawn_after_unique_resource_cost(self):
        b=self.scene(m.AXE,'remove',1);setup={s['ref']:s for s in b.setup};self.assertEqual(setup['removal']['zone'],'library')
        ownlibs=[s['ref']for s in b.setup if s['player']==1 and s['zone']=='library'];self.assertEqual(ownlibs[0],'removal')
        acts=[s['ref']for s in b.steps if s['op']=='activate'];self.assertEqual(acts,['source','draw_tome']);self.assertTrue(b.tapped['draw_tome']);self.assertEqual(b.objects['removal']['zone'],'graveyard');self.assertEqual(b.objects['discard']['zone'],'graveyard');self.assertEqual(b.stat('host','power'),2)
        self.assertTrue(any(s['op']=='bind_hand'and s['ref']=='removal'for s in b.steps))
    def test_normal_and_instant_costs_are_distinct(self):
        for cid in(m.PLATING,m.SUIT):
            b=self.scene(cid,'normal_equip',1);self.assertEqual(b.active,1);self.assertIn(dict(op='choose_dialog',player=1,value=0),b.steps)
            b=self.scene(cid,'instant_attach',0);self.assertEqual(b.active,1)
    def test_AI_sacrifice_has_paid_protected_recipient_and_no_forced_cost_choice(self):
        b=self.scene(m.HAUBERK,'sacrifice_equip',1);self.assertTrue(b.suit_on);self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(8,6));self.assertEqual(b.objects['fodder']['zone'],'graveyard')
        self.assertFalse(any(x['op']=='choose_target'and x['ref']=='fodder'for x in b.steps));self.assertTrue(any(x['op']=='cast'and x['ref']=='suit'for x in b.steps))
    def test_response_cast_above_activation_uses_ordinary_legal_Instant(self):
        for mode in('target_lost','source_lost'):
            b=self.scene(m.SIGIL,mode);self.assertFalse(any(x['op']=='cast_response'for x in b.steps));self.assertEqual(b.charges,2);self.assertIsNone(b.equipped)
    def test_life_boundaries_come_from_real_damage(self):
        b=self.scene(m.LASH,'low_life');self.assertEqual(b.life[0],1);self.assertEqual(len(b.damage_history),4)
        b=self.scene(m.LASH,'insufficient_life');self.assertEqual(b.life[0],2);self.assertIsNone(b.equipped);self.assertTrue(any(x['op']=='can_activate'and x['value']==0 for x in b.steps))
    def test_Sigil_remaining_charge_and_zero_boundary(self):
        for mode,x,power in(('x_one',1,2),('x_five',5,6)):
            b=self.scene(m.SIGIL,mode,1);self.assertEqual(b.charges,x-1);self.assertEqual(b.stat('host','power'),power)
        b=self.scene(m.SIGIL,'x_zero');self.assertEqual(b.charges,0);self.assertIsNone(b.equipped)
        b=self.scene(m.SIGIL,'second_spent');self.assertEqual(b.charges,0)
    def test_no_arbitrary_AI_discard_identity(self):
        b=self.scene(m.AXE,'move',1);self.assertFalse(any(x['op']=='choose_zone_card'for x in b.steps));self.assertEqual([o['name']for o in b.objects.values()if o['zone']=='graveyard'],['Forest','Forest'])
    def test_all_positive_noninstant_casts_on_actual_own_main(self):
        for cid in m.MODES:
            for variant in m.variants(m.classify(self.oracle[self.names[cid]],cid)):
                mode,p=variant.rsplit('_',1);b=self.scene(cid,mode,int(p));active=b.owner;captured=None
                players={s['ref']:s['player']for s in b.setup}
                for s in b.steps:
                    if s['op']=='turn':active=s['player']
                    elif s['op']=='advance_scheduled_turn':active=s['value']
                    elif s['op']=='capture':captured=active
                    elif s['op']=='restore':active=captured
                    elif s['op']=='cast'and s.get('value')==1:
                        typ=b.oracle[b.objects[s['ref']]['name']]['type_line']
                        if any(k in typ for k in('Sorcery','Artifact','Enchantment','Creature'))and'Instant'not in typ:self.assertEqual(players[s['ref']],active,(cid,variant,s))
class FollowerControls(EquipmentCostControls):
    def test_both_seats_actual_colored_attach_and_native_AI_dialog(self):
        for cid,color in((m.HORNED,m.COLORS['G']),(m.SPARRING,m.COLORS['R'])):
            for p in(0,1):
                b=m.Board(self.rows[self.names[cid]],p,'blocked_trample'if cid==m.HORNED else'first_strike',self.rows,self.oracle);b.run()
                self.assertTrue(any(s['op']=='set_mana'and s['player']==p and s['color']==color and s['value']==2 for s in b.steps));self.assertEqual([s for s in b.steps if s['op']=='choose_dialog'],[dict(op='choose_dialog',player=1,value=1)]if p==1 else[])
    def test_Horned_real_blocked_then_blocker_bounce_proves_trample(self):
        b=self.board(m.HORNED);self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(3,3));self.assertEqual(b.life,[20,17]);self.assertEqual(b.objects['foreign_creature']['zone'],'hand');self.assertEqual(b.objects['bounce']['zone'],'graveyard')
        self.assertEqual(len([s for s in b.steps if s['op']=='assert_card'and s.get('property')=='blocked'and s.get('value')==1]),2)
    def test_Sparring_first_strike_kills_equal_blocker_before_return_damage(self):
        b=self.board(m.SPARRING);self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(2,2));self.assertEqual(b.life,[20,20]);self.assertEqual(b.objects['foreign_creature']['zone'],'graveyard');self.assertEqual(b.objects['host']['zone'],'battlefield');self.assertIn(dict(op='assert_card',ref='host',property='damage',value=0),b.steps)
class FollowerFullMatrix(EquipmentCostControls):
    def scene(self,cid,mode,p=0):
        b=m.Board(self.rows[self.names[cid]],p,mode,self.rows,self.oracle);b.run();return b
    def test_normal_equip1_and_colored_response_are_real_distinct_costs(self):
        for cid,color in((m.HORNED,m.COLORS['G']),(m.SPARRING,m.COLORS['R'])):
            for p in(0,1):
                b=self.scene(cid,'combat_normal',p);self.assertTrue(any(s['op']=='set_mana'and s['player']==p and s['color']==0 and s['value']==1 for s in b.steps));self.assertEqual([s for s in b.steps if s['op']=='choose_dialog'],[dict(op='choose_dialog',player=1,value=0)]if p==1 else[])
                b=self.scene(cid,'response_attach',p);self.assertTrue(any(s['op']=='activate_response'for s in b.steps));self.assertTrue(any(s['op']=='set_mana'and s['player']==p and s['color']==color and s['value']==2 for s in b.steps));self.assertEqual(b.temp,{})
    def test_removed_or_bare_Trample_cannot_hit_through_removed_blocker(self):
        for mode in('bare_blocked','removed_combat'):
            b=self.scene(m.HORNED,mode);self.assertEqual(b.life,[20,20]);self.assertEqual(b.objects['host']['zone'],'battlefield');self.assertEqual(b.stat('host','power'),2)
    def test_first_strike_moves_and_is_lost_from_old_or_removed_host(self):
        b=self.scene(m.SPARRING,'move');self.assertEqual(b.objects['other']['zone'],'battlefield');self.assertEqual(b.objects['foreign_creature']['zone'],'graveyard')
        for mode in('bare_blocked','removed_combat','moved_host_combat'):
            b=self.scene(m.SPARRING,mode);self.assertEqual(b.objects['host']['zone'],'graveyard');self.assertEqual(b.objects['foreign_creature']['zone'],'graveyard')
    def test_follower_replay_is_actual_snapshot_and_cost_retained_on_loss(self):
        for cid in(m.HORNED,m.SPARRING):
            b=self.scene(cid,'replay');self.assertTrue(any(s['op']=='capture'for s in b.steps));self.assertTrue(any(s['op']=='restore'for s in b.steps));self.assertEqual(b.equipped,'host')
            for mode in('target_lost','source_lost'):
                b=self.scene(cid,mode);self.assertEqual(b.mana[b.owner],[0]*6);self.assertIsNone(b.equipped);self.assertFalse(any(s['op']=='cast_response'for s in b.steps))
if __name__=='__main__':unittest.main()



