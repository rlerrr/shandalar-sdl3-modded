"""Self-contained discovery guards for real paid attack/block attachment controls."""
from pathlib import Path
from copy import deepcopy
import sys,unittest
sys.dont_write_bytecode=True
ROOT=next(p for p in Path(__file__).resolve().parents if(p/'src/magic/tests/duel').is_dir())
sys.path[:0]=[str(Path(__file__).resolve().parent),str(ROOT/'src/magic/tests/duel')]
import attachment_attack_and_block_requirements_recipes as m
class RequirementControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        d=m.profiles();pins=d['sources']|d['witnesses'];cls.oracle={n:v['oracle']for n,v in pins.items()};cls.rows={n:v['registry']for n,v in pins.items()};cls.names={v['registry']['csvid']:n for n,v in d['sources'].items()}
    def board(self,cid):
        b=m.Board(self.rows[self.names[cid]],m.ACTORS[cid],m.SCENES[cid],self.rows,self.oracle);b.run();return b
    def test_six_whole_sources_one_control_follower(self):
        m.validate_witnesses(self.oracle,self.rows);self.assertEqual(set(m.MODES),{11953,12490,1917,1983,2214,12389});self.assertIn(12389,m.MODES);self.assertGreater(sum(len(m.variants(m.classify(self.oracle[n],cid)))for cid,n in self.names.items()),100)
        o=deepcopy(self.oracle[self.names[m.CURSE]]);s=m.classify(o,m.CURSE);d=dict(family=m.FAMILY,version=2,params=s,variants=m.variants(s),oracle_text=o['oracle_text']);o['oracle_text']+=' Changed boundary.'
        with self.assertRaises(ValueError):m.spec(d,o)
    def test_strict_schema_version_and_distinct_variants(self):
        o=self.oracle[self.names[m.FUROR]];s=m.classify(o,m.FUROR);d=dict(family=m.FAMILY,version=2,params=s,variants=m.variants(s),oracle_text=o['oracle_text']);m.spec(d,o)
        for delta in({'version':True},{'version':2.0},{'params':dict(s,csvid=True)},{'variants':['not_qualified_0']},{'variants':[]}):
            x=deepcopy(d);x.update(delta)
            with self.assertRaises(ValueError):m.spec(x,o)
    def test_actual_empty_wallets_turns_and_no_synthetic_flags(self):
        for cid in m.MODES:
            s=self.board(cid).steps;self.assertEqual([(x['player'],x['color'],x['value'])for x in s[:16]if x['op']=='set_mana'],[(p,c,0)for p in(0,1)for c in range(6)])
            self.assertFalse(any(x['op']in('set_card_state','set_counter','set_history','set_attachment','set_life','set_color','can_target_creature')for x in s));self.assertFalse(any(x.get('property','')in('has_menace','must_attack','is_Human','has_haste')for x in s));self.assertGreaterEqual(sum(x['op']=='advance_scheduled_turn'for x in s),2)
    def test_real_required_Done_checks_before_and_after_host_only(self):
        for cid in(m.FUROR,m.TRIDENT):
            b=self.board(cid);s=b.steps;self.assertIn(dict(op='begin_required_attackers'),s);self.assertEqual([x['value']for x in s if x['op']=='can_finish_attackers'],[0,1]);self.assertIn(dict(op='attack',ref='host',value=1),s);self.assertFalse(any(x['op']=='attack'and x.get('ref')=='companion'for x in s));self.assertFalse(b.tapped['companion'])
    def test_Furor_stats_real_unblocked_damage(self):
        b=self.board(m.FUROR);self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(4,4));self.assertTrue(b.tapped['host']);self.assertEqual(b.life[b.foe],16)
    def test_Artifact_untargeted_cast_and_actual_equip_three_cost(self):
        b=self.board(m.TRIDENT);s=b.steps;i=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='source');self.assertFalse(any(x['op']=='choose_target'for x in s[:i]));self.assertFalse(any(x['op']=='require_can_cast'for x in s));self.assertEqual(b.equipped,'host');self.assertEqual(b.stat('host','power'),5);self.assertEqual(b.life[b.foe],15)
        self.assertIn(dict(op='set_mana',player=1,color=0,value=3),s);self.assertIn(dict(op='choose_target',ref='host',player=1),s);self.assertIn(dict(op='activate',ref='source',value=1),s)
    def test_attack_alone_rejects_other_actual_declaration(self):
        b=self.board(m.ERRANTRY);s=b.steps;i=next(i for i,x in enumerate(s)if x['op']=='attack'and x['ref']=='host');self.assertEqual(s[i+1],dict(op='attack',ref='companion',value=0));self.assertFalse(b.tapped['companion']);self.assertEqual(b.life[b.foe],15);self.assertEqual(b.stat('host','power'),5)
    def test_menace_is_final_group_not_tentative_first_block(self):
        b=self.board(m.VISAGE);s=b.steps;self.assertEqual([x['value']for x in s if x['op']=='assert_card'and x.get('ref')=='host'and x.get('property')=='blocked'],[0,1]);self.assertEqual(sum(x['op']=='block'for x in s),3)
        self.assertEqual([x['value']for x in s if x['op']=='assert_card'and x.get('ref')=='blocker0'and x.get('property')=='blocking_count'],[0,1]);self.assertEqual([x['value']for x in s if x['op']=='assert_card'and x.get('ref')=='blocker1'and x.get('property')=='blocking_count'],[0,1]);self.assertEqual(b.life[b.foe],17)
    def test_paid_Shrink_is_real_and_no_positive_split_damage_claim(self):
        b=self.board(m.VISAGE);self.assertEqual(self.oracle['Shrink']['oracle_text'],"Target creature gets -5/-0 until end of turn.");self.assertIn(dict(op='cast',ref='shrink',value=1),b.steps);self.assertEqual(b.objects['shrink']['zone'],'graveyard');self.assertEqual(b.stat('host','power'),-2);self.assertEqual(b.marks['host'],2);self.assertTrue(b.live('blocker0'));self.assertTrue(b.live('blocker1'));self.assertTrue(any('does not prove positive-power' in x for x in m.GAPS))
    def test_Ironclaw_threshold_rejection_precedes_successful_block(self):
        b=self.board(m.CURSE);s=b.steps;i=next(i for i,x in enumerate(s)if x['op']=='block');self.assertEqual(s[i:i+2],[dict(op='block',ref='host',other='equal',value=0),dict(op='block',ref='host',other='below',value=1)]);self.assertEqual(b.stat('host','toughness'),2);self.assertEqual(b.objects['below']['zone'],'graveyard');self.assertTrue(b.live('equal'));self.assertEqual(b.marks['host'],1);self.assertEqual(b.life[b.owner],18)
    def matrix(self,cid,mode,p=0):
        b=m.Board(self.rows[self.names[cid]],p,mode,self.rows,self.oracle);b.run();return b
    def test_matrix_no_synthetic_or_unsupported_raw_observers(self):
        for cid in m.MODES:
            for variant in m.variants(m.classify(self.oracle[self.names[cid]],cid)):
                mode,p=variant.rsplit('_',1);b=self.matrix(cid,mode,int(p));self.assertTrue(b.steps)
                self.assertFalse(any(x['op']in('set_card_state','set_counter','set_history','set_attachment','set_life','set_color','can_target_creature')for x in b.steps))
                self.assertFalse(any(x.get('property','')in('has_menace','must_attack','is_Human','has_haste')for x in b.steps))
    def test_actual_tapped_and_newly_cast_unable_requirements(self):
        for cid in(m.FUROR,m.TRIDENT):
            for mode in('tapped_unable','fresh_sick'):
                b=self.matrix(cid,mode);self.assertIn(dict(op='can_finish_attackers',value=1),b.steps);self.assertIn(dict(op='attack',ref='host',value=0),b.steps)
                self.assertEqual(b.life,[20,20])
            b=self.matrix(cid,'tapped_unable');self.assertIn(dict(op='choose_dialog',player=0,value=0),b.steps);self.assertTrue(b.tapped['host']);self.assertEqual(b.objects['tap']['zone'],'graveyard')
            b=self.matrix(cid,'fresh_sick');self.assertIn(dict(op='cast',ref='host',value=1),b.steps)
    def test_other_attack_cannot_replace_mandatory_host_and_next_turn(self):
        for cid,life in((m.FUROR,15),(m.TRIDENT,14)):
            b=self.matrix(cid,'companion_only');self.assertEqual([x['value']for x in b.steps if x['op']=='can_finish_attackers'],[0,0,1]);self.assertEqual(b.life[1],life)
        b=self.matrix(m.FUROR,'next_owner_turn');self.assertEqual(b.life[1],12);self.assertEqual(sum(x['op']=='begin_required_attackers'for x in b.steps),2)
        b=self.matrix(m.FUROR,'foreign_host');self.assertEqual(b.objects['host']['player'],1);self.assertEqual(b.life,[16,20])
    def test_real_equipment_move_and_short_fee(self):
        b=self.matrix(m.TRIDENT,'move_equipment');self.assertEqual(b.equipped,'companion');self.assertEqual(b.stat('host','power'),2);self.assertEqual(b.stat('companion','power'),4);self.assertFalse(b.tapped['host']);self.assertEqual(b.life[1],16)
        b=self.matrix(m.TRIDENT,'short_equip');self.assertIn(dict(op='activate',ref='source',value=0),b.steps);self.assertEqual(b.mana[0],[2,0,0,0,0,0])
    def test_Errantry_inverse_order_other_group_and_removal(self):
        b=self.matrix(m.ERRANTRY,'other_first');self.assertEqual(b.life[1],19);self.assertFalse(b.tapped['host']);self.assertIn(dict(op='attack',ref='host',value=0),b.steps)
        b=self.matrix(m.ERRANTRY,'host_omitted');self.assertEqual(b.life[1],17);self.assertFalse(b.tapped['host']);self.assertIn(dict(op='attack',ref='other',value=1),b.steps)
        b=self.matrix(m.ERRANTRY,'source_removed');self.assertEqual(b.life[1],17);self.assertTrue(b.tapped['host']);self.assertTrue(b.tapped['companion'])
    def test_Menace_completed_groups_source_removal_and_true_cleanup(self):
        b=self.matrix(m.VISAGE,'two_zero');self.assertEqual(b.marks['host'],2);self.assertEqual(b.life[1],20);self.assertEqual(b.stat('host','power'),-2)
        b=self.matrix(m.VISAGE,'source_removed_one');self.assertEqual(b.objects['blocker0']['zone'],'graveyard');self.assertEqual(b.marks['host'],1);self.assertEqual(b.life[1],20)
        b=self.matrix(m.VISAGE,'shrink_cleanup');self.assertFalse(b.shrunk);self.assertEqual(b.stat('host','power'),3);self.assertEqual(b.life[1],17);self.assertEqual(b.marks.get('host',0),0)
        b=self.matrix(m.VISAGE,'foreign_host');self.assertEqual(b.life,[17,20])
    def test_Ironclaw_actual_growth_thresholds_and_foreign_controller(self):
        b=self.matrix(m.CURSE,'above_boundary');self.assertEqual(b.life[0],17);self.assertEqual(b.marks['host'],1)
        b=self.matrix(m.CURSE,'grow_host');self.assertEqual(b.objects['equal']['zone'],'graveyard');self.assertEqual(b.life[0],20);self.assertEqual(b.stat('host','toughness'),2);self.assertEqual(b.marks.get('host',0),0)
        b=self.matrix(m.CURSE,'grow_attacker');self.assertEqual(b.life[0],14);self.assertTrue(b.live('below'));self.assertTrue(b.live('equal'))
        b=self.matrix(m.CURSE,'foreign_host');self.assertEqual(b.objects['host']['player'],1);self.assertEqual(b.life,[20,18])
    def test_counterspell_context_and_real_target_loss(self):
        for cid in m.MODES:
            b=self.matrix(cid,'countered');s=b.steps;i=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='source');j=next(i for i,x in enumerate(s)if x['op']=='cast_response');self.assertFalse(any(x['op']=='choose_target'for x in s[i+1:j]));self.assertEqual(b.objects['counter']['zone'],'graveyard')
            if cid!=m.TRIDENT:
                b=self.matrix(cid,'target_lost');self.assertEqual(b.objects['host']['zone'],'hand');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertIn(dict(op='cast_response',ref='bounce',value=1),b.steps)
    def test_replay_full_real_history_and_no_follower(self):
        self.assertIn(12389,m.MODES)
        for cid in m.MODES:
            b=self.matrix(cid,'replay');s=b.steps;i=next(i for i,x in enumerate(s)if x['op']=='capture');j=next(i for i,x in enumerate(s)if x['op']=='restore');self.assertEqual(s[i+1:j],s[j+1:])
    def test_Guise_exact_paid_signed_stat_control_not_cant_block(self):
        b=self.board(m.GUISE);self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(3,1));self.assertEqual(b.owner,1);self.assertEqual(b.life[b.foe],17);self.assertEqual([x['value']for x in b.steps if x['op']=='can_finish_attackers'],[0,1])
        self.assertNotIn("can't block",self.oracle[self.names[m.GUISE]]['oracle_text']);self.assertEqual(m.variants(m.classify(self.oracle[self.names[m.GUISE]],m.GUISE))[0],'required_attack_1');self.assertEqual(len(m.variants(m.classify(self.oracle[self.names[m.GUISE]],m.GUISE))),28)
        self.assertEqual(self.oracle[self.names[m.GUISE]]['mana_cost'],'{R}');self.assertIn(dict(op='set_mana',player=1,color=4,value=1),b.steps)
    def test_Guise_per_seat_foreign_signed_stats_and_cleanup(self):
        for p in(0,1):
            b=self.matrix(m.GUISE,'foreign_host',p);self.assertEqual(b.objects['host']['player'],1-p);self.assertEqual(b.stat('host','power'),3);self.assertEqual(b.stat('host','toughness'),1);self.assertEqual(b.life[p],17)
            b=self.matrix(m.GUISE,'next_owner_turn',p);self.assertEqual(b.life[1-p],14);self.assertEqual(sum(x['op']=='begin_required_attackers'for x in b.steps),2)
            b=self.matrix(m.GUISE,'source_removed',p);self.assertEqual(b.stat('host','power'),2);self.assertEqual(b.stat('host','toughness'),2);self.assertIn(dict(op='can_finish_attackers',value=1),b.steps)
    def test_Guise_must_attack_does_not_prevent_normal_block(self):
        for p in(0,1):
            b=self.matrix(m.GUISE,'normal_block',p);s=b.steps;i=next(i for i,x in enumerate(s)if x['op']=='cast'and x.get('ref')=='untap');self.assertTrue(any(x['op']=='begin_required_attackers'for x in s[:i]));self.assertIn(dict(op='choose_dialog',player=p,value=1),s[i:]);self.assertIn(dict(op='block',ref='host',other='block_attacker',value=1),s)
            self.assertEqual(b.life[p],20);self.assertEqual(b.life[1-p],17);self.assertEqual([b.objects[r]['zone']for r in('host','source','block_attacker','untap')],['graveyard']*4)
    def test_Guise_lethal_minus_one_toughness_uses_actual_resolution(self):
        for p in(0,1):
            b=self.matrix(m.GUISE,'lethal_toughness',p);self.assertEqual(b.objects['host']['name'],'Merfolk of the Pearl Trident');self.assertEqual(b.objects['host']['zone'],'graveyard');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertFalse(any(x['op']=='attack'for x in b.steps));self.assertIn(dict(op='cast',ref='source',value=1),b.steps)
if __name__=='__main__':unittest.main()
