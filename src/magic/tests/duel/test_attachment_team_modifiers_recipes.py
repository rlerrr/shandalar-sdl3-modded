"""Self-contained ordinary discovery guards for sparse actual team controls."""
from pathlib import Path
from copy import deepcopy
import sys,unittest
sys.dont_write_bytecode=True
ROOT=next(p for p in Path(__file__).resolve().parents if(p/'src/magic/tests/duel').is_dir())
sys.path[:0]=[str(Path(__file__).resolve().parent),str(ROOT/'src/magic/tests/duel')]
import attachment_team_modifiers_recipes as m
class TeamControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data=m.profiles();pins=data['sources']|data['witnesses'];cls.oracle={n:v['oracle']for n,v in pins.items()};cls.rows={n:v['registry']for n,v in pins.items()};cls.names={v['registry']['csvid']:n for n,v in data['sources'].items()}
    def board(self,cid):
        b=m.Board(self.rows[self.names[cid]],m.ACTORS[cid],m.SCENES[cid],self.rows,self.oracle);b.run();return b
    def test_eight_whole_normal_substantive_primary_pins(self):
        self.assertEqual(set(m.MODES),{8050,8074,8093,6098,6100,8920,329,7288});m.validate_witnesses(self.oracle,self.rows)
        o=deepcopy(self.oracle[self.names[m.NECRO]]);shape=m.classify(o,m.NECRO);d=dict(family=m.FAMILY,version=2,params=shape,variants=m.variants(shape),oracle_text=o['oracle_text']);o['oracle_text']+=' Changed replacement.'
        with self.assertRaises(ValueError):m.spec(d,o)
    def test_strict_versions_and_variants(self):
        o=self.oracle[self.names[m.BANNER]];shape=m.classify(o,m.BANNER);d=dict(family=m.FAMILY,version=2,params=shape,variants=m.variants(shape),oracle_text=o['oracle_text'])
        for changes in({'version':True},{'version':2.0},{'variants':[]},{'variants':['fake_0']},{'family':'other'}):
            x=deepcopy(d);x.update(changes)
            with self.assertRaises(ValueError):m.spec(x,o)
        self.assertGreater(sum(len(m.variants(m.classify(self.oracle[n],cid)))for cid,n in self.names.items()),100)
    def test_real_wallets_and_turns_no_fake_properties(self):
        for cid in m.MODES:
            s=self.board(cid).steps
            self.assertEqual([(x['player'],x['color'],x['value'])for x in s[:16]if x['op']=='set_mana'],[(p,c,0)for p in(0,1)for c in range(6)])
            self.assertFalse(any(x['op']in('set_card_state','set_counter','set_history','set_attachment','set_life','set_color','can_target_creature')for x in s))
            self.assertFalse(any(x.get('property','')in('is_basic','is_legendary','has_haste','first_strike','protection')for x in s));self.assertGreaterEqual(sum(x['op']=='advance_scheduled_turn'for x in s),2)
    def test_Fencer_boolean_enchanted_membership_and_first_strike(self):
        b=self.board(m.FENCER);self.assertEqual((b.stat('host','power'),b.stat('member','power'),b.stat('member','toughness'),b.stat('bare','power'),b.stat('foreign','power')),(3,3,5,2,3))
        self.assertEqual(b.objects['blocker']['zone'],'graveyard');self.assertEqual(b.marks.get('host',0),0);self.assertEqual(b.life,[20,20]);self.assertEqual(b.objects['foreign_holy']['player'],b.foe)
    def test_Infiltrator_rejected_nondefender_then_legal_Defender(self):
        b=self.board(m.INFILTRATOR);self.assertIn(dict(op='block',ref='blocker',other='host',value=0),b.steps);self.assertIn(dict(op='block',ref='wall',other='host',value=1),b.steps);self.assertEqual(b.marks['wall'],3)
    def test_Necro_true_replacement_has_no_dies_life_delta(self):
        b=self.board(m.NECRO);self.assertEqual(b.objects['host']['zone'],'hand');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.life,[20,20]);self.assertTrue(b.live('death_observer'))
        self.assertIn(dict(op='cast',ref='murder',value=1),b.steps);self.assertFalse(any(x['op']=='destroy'for x in b.steps))
    def test_Crown_cost_before_real_resolution_and_real_expiry(self):
        for cid in(m.AWE,m.SUSPICION):
            b=self.board(cid);s=b.steps;i=next(i for i,x in enumerate(s)if x['op']=='activate'and x['ref']=='source');j=next(i for i,x in enumerate(s[i+1:],i+1)if x['op']=='resolve')
            self.assertIn(dict(op='assert_stack',value=1),s[i+1:j]);self.assertFalse(any(x['op']=='assert_counter'or x.get('ref')=='source'and x['op']in('assert_card','require_card')for x in s[i+1:]));self.assertFalse(b.crown_active)
        b=self.board(m.SUSPICION);self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(2,2));self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='foreign_member'and x.get('property')=='power'and x['value']==4 for x in b.steps))
    def test_Crown_actual_red_prevention_then_expired_lethal_packet(self):
        b=self.board(m.AWE);self.assertEqual([b.objects[r]['zone']for r in('red1','red2','host','member','foreign_member','unrelated')],['graveyard']*6);self.assertEqual(b.life,[20,20])
    def test_Emblem_fresh_tap_and_attack_without_extra_age(self):
        b=self.board(m.EMBLEM);s=b.steps;i=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='pinger');j=next(i for i,x in enumerate(s)if x['op']=='activate'and x['ref']=='pinger')
        self.assertFalse(any(x['op']=='advance_scheduled_turn'for x in s[i:j]));self.assertTrue(b.tapped['pinger']);self.assertTrue(b.tapped['fresh']);self.assertEqual(b.life[b.foe],17);self.assertIn(dict(op='attack',ref='fresh',value=1),s)
    def test_Caves_printed_Basic_land_and_both_player_Goblins(self):
        b=self.board(m.CAVES);self.assertEqual(b.objects['land']['name'],'Mountain');self.assertIn('Basic',self.oracle['Mountain']['type_line']);self.assertEqual((b.stat('member','toughness'),b.stat('foreign_member','toughness'),b.stat('bare','toughness')),(3,3,2))
    def test_actual_nonG_generic_human_transport_without_refill(self):
        b=self.board(m.CAVES);s=b.steps;i=next(i for i,x in enumerate(s)if x['op']=='activate'and x['ref']=='land');j=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='spender')
        self.assertEqual(s[j-1],dict(op='choose_mana',player=0,color=m.COLORS['R']));self.assertFalse(any(x['op']=='set_mana'for x in s[i+1:j]));self.assertEqual(b.mana[0],[0]*6);self.assertTrue(b.tapped['land'])
    def test_Banner_actual_untargeted_cast_paid_legendary_equip_and_host_bonus(self):
        b=self.board(m.BANNER);s=b.steps;i=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='source');self.assertFalse(any(x['op']=='choose_target'for x in s[:i]));self.assertEqual(b.equipped,'host')
        self.assertEqual([(b.stat(r,'power'),b.stat(r,'toughness'))for r in('host','color_only','type_only','both','neither')],[(4,4),(3,2),(3,3),(4,4),(2,1)])
    def matrix(self,cid,mode,p=0):
        b=m.Board(self.rows[self.names[cid]],p,mode,self.rows,self.oracle);b.run();return b
    def test_matrix_no_synthetic_observers(self):
        for cid in m.MODES:
            for variant in m.variants(m.classify(self.oracle[self.names[cid]],cid)):
                mode,p=variant.rsplit('_',1);b=self.matrix(cid,mode,int(p));self.assertTrue(b.steps)
                self.assertFalse(any(x['op']in('set_counter','set_history','set_attachment','set_color','set_card_state','set_life','can_target_creature')for x in b.steps))
                self.assertFalse(any(x.get('property','')in('is_basic','is_legendary','has_haste','has_first_strike','protection')for x in b.steps))
    def test_replacement_vs_equipment_or_foreign_death_and_exile(self):
        b=self.matrix(m.NECRO,'other_enchanted');self.assertEqual(b.objects['bare']['zone'],'hand');self.assertEqual(b.life,[20,20]);self.assertTrue(b.live('source'))
        b=self.matrix(m.NECRO,'equipment_not_aura');self.assertEqual(b.objects['bare']['zone'],'graveyard');self.assertEqual(b.life,[21,19]);self.assertTrue(b.live('equipment'))
        b=self.matrix(m.NECRO,'foreign_die');self.assertEqual(b.objects['foreign']['zone'],'graveyard');self.assertEqual(b.life,[20,20])
        b=self.matrix(m.NECRO,'exile_host');self.assertEqual(b.objects['host']['zone'],'exile');self.assertEqual(b.life,[23,20])
    def test_Crown_black_response_and_late_snapshot(self):
        b=self.matrix(m.AWE,'black_response');self.assertIn(dict(op='activate_response',ref='source',value=1),b.steps);self.assertEqual(b.objects['black']['zone'],'graveyard');self.assertTrue(b.live('member'))
        b=self.matrix(m.SUSPICION,'late_match');self.assertTrue(any(x.get('ref')=='late'and x.get('property')=='power'and x.get('value')==2 for x in b.steps));self.assertTrue(any(x.get('ref')=='host'and x.get('property')=='power'and x.get('value')==4 for x in b.steps))
        b=self.matrix(m.AWE,'late_match');self.assertEqual(b.objects['late']['zone'],'graveyard');self.assertTrue(b.live('member'))
    def test_removed_haste_and_foreign_fresh_scope(self):
        b=self.matrix(m.EMBLEM,'removed_haste');self.assertIn(dict(op='require_can_activate',ref='pinger',value=0),b.steps);self.assertIn(dict(op='attack',ref='fresh',value=0),b.steps);self.assertEqual(b.life,[20,20])
        b=self.matrix(m.EMBLEM,'foreign_fresh');self.assertIn(dict(op='require_can_activate',ref='foreign_pinger',value=0),b.steps)
    def test_Caves_basic_and_controller_conditions(self):
        for mode,name in(('not_mountain','Island'),('nonbasic_mountain','Taiga')):
            b=self.matrix(m.CAVES,mode);self.assertEqual(b.objects['land']['name'],name);self.assertEqual(b.stat('member','toughness'),1);self.assertEqual(b.stat('foreign_member','toughness'),1)
        b=self.matrix(m.CAVES,'foreign_mountain');self.assertEqual(b.objects['land']['player'],1);self.assertEqual(b.stat('member','toughness'),3)
    def test_Banner_source_legend_controller_query_and_paid_move(self):
        for mode,target in(('legend_boundary','color_only'),('foreign_legend','second')):
            b=self.matrix(m.BANNER,mode);self.assertIn(dict(op='probe_activation_target',ref='source',other=target,value=0,index=-1),b.steps)
        b=self.matrix(m.BANNER,'move_equipment');self.assertEqual(b.equipped,'second');self.assertEqual((b.stat('second','power'),b.stat('second','toughness')),(4,5));self.assertEqual(b.stat('host','power'),2)
    def test_actual_counterspell_and_short(self):
        for cid in m.MODES:
            b=self.matrix(cid,'countered');self.assertIn(dict(op='cast_response',ref='counter',value=1),b.steps);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.mana,[[0]*6,[0]*6])
            b=self.matrix(cid,'short');self.assertIn(dict(op='cast',ref='source',value=0),b.steps);self.assertEqual(b.objects['source']['zone'],'hand')
    def test_snapshot_actual_replay(self):
        for cid in m.MODES:
            b=self.matrix(cid,'replay');s=b.steps;i=next(i for i,x in enumerate(s)if x['op']=='capture');j=next(i for i,x in enumerate(s)if x['op']=='restore');self.assertEqual(s[i+1:j],s[j+1:]);self.assertEqual(i,16)
    def test_no_surplus_counterspell_target_intent(self):
        for cid in m.MODES:
            for p in(0,1):
                b=self.matrix(cid,'countered',p);s=b.steps;i=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='source');j=next(i for i,x in enumerate(s)if x['op']=='cast_response');self.assertFalse(any(x['op']=='choose_target'for x in s[i+1:j]));self.assertEqual(b.objects['counter']['zone'],'graveyard')
    def test_Emblem_foreign_only_admission_then_real_own_host(self):
        for p in(0,1):
            b=self.matrix(m.EMBLEM,'foreign_host',p);s=b.steps;self.assertIn(dict(op='require_can_cast',ref='source',value=0),s);self.assertIn(dict(op='cast',ref='source',value=0),s);self.assertEqual(b.attached['source'],'host');self.assertIn(dict(op='cast',ref='host',value=1),s);self.assertEqual(b.life[1-p],17)
if __name__=='__main__':unittest.main()
