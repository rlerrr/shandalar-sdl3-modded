"""Normal-discovery guards for real control, ownership and printed riders."""
from copy import deepcopy
from pathlib import Path
import sys,unittest
sys.dont_write_bytecode=True
ROOT=next(p for p in Path(__file__).resolve().parents if(p/'src/magic/tests/duel').is_dir())
sys.path[:0]=[str(Path(__file__).resolve().parent),str(ROOT/'src/magic/tests/duel')]
import aura_control_and_recipient_riders_recipes as m
class ControlAuras(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        d=m.profiles();pins=d['sources']|d['witnesses'];cls.oracle={n:v['oracle']for n,v in pins.items()};cls.rows={n:v['registry']for n,v in pins.items()}
        cls.rows.update({v['name']:v for v in d['representations'].values()});cls.names={v['registry']['csvid']:n for n,v in d['sources'].items()}
    def board(self,cid,mode='steal',p=0):
        b=m.Board(self.rows[self.names[cid]],p,mode,self.rows,self.oracle);b.run();return b
    def declaration(self,cid):
        r=self.oracle[self.names[cid]];shape=m.classify(r,cid)
        return dict(family=m.FAMILY,version=2,params=shape,variants=m.variants(shape),oracle_text=r['oracle_text'])
    def test_exact_ten_and_registered_Morph_representation(self):
        self.assertEqual(set(m.MODES),{1325,234,10446,7578,11433,12475,7827,14939,1560,5653});m.validate_witnesses(self.oracle,self.rows)
        self.assertEqual(m.profiles()['representations']['face_down']['csvid'],13252)
        self.assertNotIn(9037,m.MODES);self.assertNotIn(18429,m.MODES)
    def test_whole_Oracle_and_independent_witness_record_guards(self):
        r=deepcopy(self.oracle[self.names[m.DREAM]]);r['oracle_text']=r['oracle_text'].replace('untapped','tapped')
        with self.assertRaises(ValueError):m.spec(self.declaration(m.DREAM),r)
        o=deepcopy(self.oracle);o['Giant Spider']['toughness']='5'
        with self.assertRaises(ValueError):m.validate_witnesses(o,self.rows)
        rs=deepcopy(self.rows);rs['Face-Down Creature']['csvid']=13253
        with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,rs)
    def test_strict_JSON_schema(self):
        cid=m.THREADS;r=self.oracle[self.names[cid]]
        for patch in({'version':2.0},{'version':True},{'family':'other'},{'params':dict(csvid=float(cid),printed_cost=r['mana_cost'],model=m.MODELS[cid])},{'variants':[]},{'variants':['steal_0','steal_0']},{'variants':['unknown_0']}):
            d=self.declaration(cid);d.update(patch)
            with self.assertRaises(ValueError):m.spec(d,r)
    def test_every_case_clears_wallets_and_never_forges_control_or_history(self):
        for cid in m.MODES:
            for v in m.variants(dict(csvid=cid)):
                mode,p=v.rsplit('_',1);b=self.board(cid,mode,int(p));ss=b.steps
                self.assertEqual([(x['player'],x['color'],x['value'])for x in ss[:16]if x['op']=='set_mana'],[(p,k,0)for p in(0,1)for k in range(6)])
                self.assertFalse(any(x['op']in('set_life','set_counter','set_card_state','set_history','reset_death_history','ai_turns','ai_roundtrip','can_cast','require_can_cast')for x in ss))
    def test_control_uses_real_paid_source_then_actual_destination_binding(self):
        for cid in m.MODES:
            for p in(0,1):
                b=self.board(cid,p=p);self.assertEqual(b.owners['host'],1-p);self.assertEqual(b.objects['host']['player'],p)
                binds=[x for x in b.steps if x['op']=='bind_permanent'];self.assertEqual(binds[-1]['ref'],'host');self.assertEqual(binds[-1]['player'],p)
                i=next(i for i,x in enumerate(b.steps)if x['op']=='cast'and x.get('ref')=='source');j=next(i for i in range(i+1,len(b.steps))if b.steps[i]['op']=='bind_permanent')
                self.assertTrue(any(x['op']=='resolve'for x in b.steps[i:j]))
    def test_same_controller_target_and_source_removal_preserve_owner(self):
        for cid in m.MODES:
            b=self.board(cid,'own');self.assertEqual(b.owners['host'],0);self.assertEqual(b.objects['host']['player'],0);self.assertFalse(any(x['op']=='bind_permanent'for x in b.steps))
            b=self.board(cid,'remove_aura');self.assertEqual(b.objects['host']['player'],1);self.assertEqual(b.owners['host'],1);self.assertEqual(b.objects['source']['zone'],'graveyard')
            self.assertEqual([(x['ref'],x['player'])for x in b.steps if x['op']=='bind_permanent'],[('host',0),('host',1)])
    def test_real_death_and_bounce_go_to_original_owner_not_controller(self):
        for cid in m.MODES:
            for mode,zone in(('host_bounce','hand'),('host_destroyed','graveyard')):
                b=self.board(cid,mode);self.assertEqual(b.objects['host']['zone'],zone);self.assertEqual(b.objects['host']['player'],1);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['source']['player'],0)
                i=max(i for i,x in enumerate(b.steps)if x['op']=='cast');self.assertFalse(any(x['op']=='assert_card'and x.get('ref')in('host','source')for x in b.steps[i+1:]))
    def test_sick_attack_rejection_and_real_new_turn_age(self):
        for cid in(m.MIND,m.THREADS,m.PERSUASION):
            b=self.board(cid,'new_control_sick');self.assertIn(dict(op='attack',ref='host',value=0),b.steps)
            b=self.board(cid,'aged_attack');self.assertIn(dict(op='attack',ref='host',value=1),b.steps);self.assertEqual(b.life[1],20-b.stat('host','power'))
        b=self.board(m.MIND,'own_aged_attack');self.assertIn(dict(op='attack',ref='host',value=1),b.steps)
        self.assertFalse(any(x['op']=='assert_card'and x.get('property')=='sick'for x in b.steps))
    def test_actual_native_land_mana_uses_current_wallet_and_release(self):
        b=self.board(m.ANNEX,'native_mana');self.assertEqual(b.mana,[[0,0,0,0,1,0],[0]*6]);self.assertEqual(b.objects['host']['player'],0)
        b=self.board(m.ANNEX,'release_mana');self.assertEqual(b.mana,[[0]*6,[0,0,0,0,1,0]]);self.assertEqual(b.objects['host']['player'],1)
    def test_noncreature_artifact_tap_activation_and_real_counter_cost(self):
        b=self.board(m.STEAL,'artifact_ability');self.assertTrue(b.tapped['host']);self.assertEqual(b.objects['library1_0']['zone'],'graveyard');self.assertEqual(b.objects['library1_1']['zone'],'graveyard');self.assertEqual(b.mana,[[0]*6,[0]*6])
        b=self.board(m.STEAL,'nontap_ability');self.assertEqual(b.plus['host'],2);self.assertEqual(b.marks['other'],1);self.assertFalse(b.tapped['host']);self.assertEqual(b.stat('host','power'),3)
    def test_no_legal_target_negatives_are_actual_funded_casts_without_illegal_plans(self):
        for cid,mode in((m.THREADS,'too_large'),(m.DREAM,'untapped_rejected')):
            b=self.board(cid,mode);self.assertIn(dict(op='cast',ref='source',value=0),b.steps);self.assertEqual(b.mana[0],b.price('source'))
            self.assertFalse(any(x['op']=='choose_target'for x in b.steps));self.assertEqual(b.objects['source']['zone'],'hand')
    def test_Threads_actual_face_down_and_paid_face_up_moves_back_after_threshold(self):
        b=self.board(m.THREADS,'mana_value_boundary');self.assertFalse(b.hidden);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['host']['player'],1)
        casts=[x for x in b.steps if x['op']=='cast'];self.assertEqual([x['ref']for x in casts][:2],['host','source'])
        self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='host'and x.get('property')=='csvid'and x['value']==13252 for x in b.steps))
        binds=[x for x in b.steps if x['op']=='bind_permanent'];self.assertEqual([(x['player'],x['value'])for x in binds],[(0,13252),(1,self.rows['Hystrodon']['csvid'])])
        i=next(i for i,x in enumerate(b.steps)if x['op']=='activate'and x.get('ref')=='host');j=next(j for j in range(i+1,len(b.steps))if b.steps[j]['op']=='bind_permanent');self.assertFalse(any(x['op']=='assert_card'for x in b.steps[i+1:j]))
    def test_infect_unblocked_and_noncombat_damage_leave_life_unchanged(self):
        for mode in('unblocked','noncombat_player'):
            b=self.board(m.INFECT,mode);self.assertEqual(b.poison,[0,3]);self.assertEqual(b.life,[20,20])
        b=self.board(m.INFECT,'noncombat_creature');self.assertEqual(b.minus['away'],3);self.assertEqual((b.stat('away','power'),b.stat('away','toughness')),(2,1));self.assertEqual(b.marks.get('away',0),0)
    def test_infect_blocked_counters_and_original_owner_death(self):
        b=self.board(m.INFECT,'blocked');self.assertEqual(b.minus['away'],3);self.assertEqual(b.objects['host']['zone'],'graveyard');self.assertEqual(b.objects['host']['player'],1)
        self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual((b.stat('away','power'),b.stat('away','toughness')),(2,1))
    def test_infect_prevention_and_expiry_are_real_paid_actions(self):
        b=self.board(m.INFECT,'prevented');self.assertEqual(b.objects['fog']['zone'],'graveyard');self.assertEqual(b.poison,[0,0]);self.assertEqual(b.life,[20,20])
        b=self.board(m.INFECT,'removed_infect');self.assertEqual(b.objects['fire']['player'],1);self.assertEqual(b.poison,[0,0]);self.assertEqual(b.life,[17,20]);self.assertEqual(b.objects['source']['zone'],'graveyard')
    def test_Spirit_flying_blockers_stats_and_removal(self):
        b=self.board(m.SPIRIT,'ground_block');self.assertEqual([x['value']for x in b.steps if x['op']=='block'],[0]);self.assertEqual(b.life,[20,15]);self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(5,5))
        for mode in('reach_block','flying_block'):
            b=self.board(m.SPIRIT,mode);self.assertEqual([x['value']for x in b.steps if x['op']=='block'],[1]);self.assertEqual(b.life,[20,20])
        b=self.board(m.SPIRIT,'removed_flying');self.assertEqual([x['value']for x in b.steps if x['op']=='block'],[1]);self.assertEqual(b.objects['host']['player'],1);self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(3,3))
    def test_Dream_cast_time_tap_and_later_untap_do_not_detach(self):
        for mode in('steal','artifact_subject','land_subject'):
            b=self.board(m.DREAM,mode);self.assertTrue(b.tapped['host']);self.assertEqual(b.objects['host']['player'],0)
            self.assertLess(next(i for i,x in enumerate(b.steps)if x['op']=='cast'and x.get('ref')=='tap'),next(i for i,x in enumerate(b.steps)if x['op']=='cast'and x.get('ref')=='source'))
        b=self.board(m.DREAM,'later_untap');self.assertFalse(b.tapped['host']);self.assertTrue(b.live('source'));self.assertEqual(b.objects['host']['player'],0)
    def test_Dream_actual_paid_untap_response_keeps_legal_parent_control(self):
        b=self.board(m.DREAM,'untapped_response');self.assertFalse(b.tapped['host']);self.assertTrue(b.live('source'));self.assertEqual(b.objects['host']['player'],0)
        self.assertTrue(any(x['op']=='announce_spell'and x.get('ref')=='source'for x in b.steps));self.assertTrue(any(x['op']=='cast_response'and x.get('ref')=='untap'for x in b.steps));self.assertTrue(any(x['op']=='resolve_response'for x in b.steps))
    def test_Gains_real_foreign_entry_moves_Aura_and_releases_old_subject(self):
        b=self.board(m.GAINS,'opponent_entry');self.assertEqual(b.attached,'follow1');self.assertEqual(b.objects['follow1']['player'],0);self.assertEqual(b.objects['host']['player'],1)
        self.assertEqual([(x['ref'],x['player'])for x in b.steps if x['op']=='bind_permanent'],[('host',0),('host',1),('follow1',0)])
        b=self.board(m.GAINS,'two_entries');self.assertEqual(b.attached,'follow2');self.assertEqual(b.objects['host']['player'],1);self.assertEqual(b.objects['follow1']['player'],1);self.assertEqual(b.objects['follow2']['player'],0)
    def test_Gains_own_and_noncreature_entry_do_not_retarget(self):
        for mode in('own_entry','noncreature_entry'):
            b=self.board(m.GAINS,mode);self.assertEqual(b.attached,'host');self.assertEqual(b.objects['host']['player'],0)
        b=self.board(m.GAINS,'shroud_entry');self.assertEqual(b.attached,'follow1');self.assertEqual(b.objects['follow1']['name'],'Deadly Insect');self.assertEqual(b.objects['follow1']['player'],0)
        self.assertFalse(any(x['op']=='choose_target'and x.get('ref')=='follow1'for x in b.steps))
    def test_every_replay_snapshots_real_control_and_rebinding(self):
        for cid in m.MODES:
            b=self.board(cid,'replay');self.assertEqual(sum(x['op']=='capture'for x in b.steps),1);self.assertEqual(sum(x['op']=='restore'for x in b.steps),1)
            self.assertEqual(b.objects['host']['player'],1);self.assertEqual(b.objects['source']['zone'],'graveyard')
            self.assertEqual([x['player']for x in b.steps if x['op']=='bind_permanent'],[0,1,1])
    def test_true_untap_upkeep_readiness_and_no_raw_sickness_claims(self):
        for cid in m.MODES:
            for v in m.variants(dict(csvid=cid)):
                mode,p=v.rsplit('_',1);b=self.board(cid,mode,int(p))
                for i,x in enumerate(b.steps):
                    if x['op']=='untap_step':self.assertEqual(b.steps[i-1],dict(op='advance_turn'))
                    if x['op']=='upkeep_step':self.assertEqual(b.steps[i-1],dict(op='untap_step',player=x['player']))
                self.assertFalse(any(x['op']=='assert_card'and x.get('property')=='sick'for x in b.steps))
    def test_shared_callback_followers_retain_exact_card_identity_and_cost(self):
        a=self.board(m.CONQUER,'native_mana');self.assertEqual(a.price('source'),[3,0,0,0,2,0]);self.assertEqual(a.objects['host']['name'],'Mountain');self.assertEqual(a.mana,[[0,0,0,0,1,0],[0]*6])
        b=self.board(m.PERSUASION,'aged_attack');self.assertEqual(b.price('source'),[3,0,2,0,0,0]);self.assertEqual(b.objects['host']['name'],'Hill Giant');self.assertEqual(b.life,[20,17])
        self.assertEqual(m.MODES[m.CONQUER],m.MODES[m.ANNEX]);self.assertEqual(m.MODES[m.PERSUASION],m.MODES[m.MIND])
if __name__=='__main__':unittest.main()
