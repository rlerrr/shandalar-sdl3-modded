"""Self-contained normal discovery checks for paid count/type control models."""
from pathlib import Path
from copy import deepcopy
import sys,unittest
sys.dont_write_bytecode=True
ROOT=next(p for p in Path(__file__).resolve().parents if(p/'src/magic/tests/duel').is_dir())
sys.path[:0]=[str(Path(__file__).resolve().parent),str(ROOT/'src/magic/tests/duel')]
import attachment_count_and_type_receipts_recipes as m
class CountControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        d=m.profiles();pins=d['sources']|d['witnesses'];cls.oracle={n:v['oracle']for n,v in pins.items()};cls.rows={n:v['registry']for n,v in pins.items()};cls.names={v['registry']['csvid']:n for n,v in d['sources'].items()}
    def board(self,cid):
        b=m.Board(self.rows[self.names[cid]],m.ACTORS[cid],m.SCENES[cid],self.rows,self.oracle);b.run();return b
    def test_pinned_eight_normal_whole_sources(self):
        m.validate_witnesses(self.oracle,self.rows);self.assertEqual(set(m.MODES),{12921,14923,15805,15854,17894,2105,14172,16595});self.assertGreater(sum(len(m.variants(m.classify(self.oracle[n],cid)))for cid,n in self.names.items()),150)
        o=deepcopy(self.oracle[self.names[m.GLEAM]]);o['oracle_text']+=' Changed counters.';d=dict(family=m.FAMILY,version=2,params=m.classify(o,m.GLEAM),variants=m.variants(m.classify(o,m.GLEAM)),oracle_text=o['oracle_text'])
        with self.assertRaises(ValueError):m.spec(d,o)
    def test_strict_version_parameters_and_variants(self):
        o=self.oracle[self.names[m.WORD]];s=m.classify(o,m.WORD);d=dict(family=m.FAMILY,version=2,params=s,variants=m.variants(s),oracle_text=o['oracle_text']);m.spec(d,o)
        for delta in({'version':True},{'version':2.0},{'params':dict(s,csvid=True)},{'variants':['unknown_0']},{'variants':[]}):
            x=deepcopy(d);x.update(delta)
            with self.assertRaises(ValueError):m.spec(x,o)
    def test_real_empty_wallets_turn_history_no_synthetic_or_raw_alias(self):
        for cid in m.MODES:
            b=self.board(cid);s=b.steps;self.assertEqual([(x['player'],x['color'],x['value'])for x in s[:16]if x['op']=='set_mana'],[(p,c,0)for p in(0,1)for c in range(6)])
            self.assertFalse(any(x['op']in('set_counter','set_card_state','set_history','set_attachment','set_life','set_color','can_target_creature')for x in s))
            self.assertFalse(any(x.get('property','')in('is_basic','is_snow','snow','Human','word_count','has_first_strike','has_trample','has_vigilance')for x in s));self.assertEqual(sum(x['op']=='advance_scheduled_turn'for x in s),2)
    def test_actual_recipient_grave_count_from_paid_Murder(self):
        b=self.board(m.APPROACH);self.assertEqual(b.objects['host']['player'],b.foe);self.assertEqual(b.objects['victim']['zone'],'graveyard');self.assertEqual(b.objects['murder']['zone'],'graveyard');self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(2,2));self.assertIn(dict(op='cast',ref='murder',value=1),b.steps)
    def test_real_counters_excluding_host_and_paid_own_grant(self):
        b=self.board(m.GLEAM);self.assertEqual(b.counters,dict(member=1,host=1,tiny=1));self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(5,5));self.assertTrue(b.tapped['host']);self.assertEqual(b.life[b.foe],16)
        self.assertIn(dict(op='activate',ref='source',value=1),b.steps);self.assertIn(dict(op='assert_counter',ref='tiny',counter_kind='plus1',value=1),b.steps)
        i=next(i for i,x in enumerate(b.steps)if x['op']=='attack');j=next(i for i,x in enumerate(b.steps)if x['op']=='activate'and x.get('ref')=='source');self.assertTrue(any(x==dict(op='assert_card',ref='host',property='tapped',value=0)for x in b.steps[i:j]))
    def test_Common_Bond_two_real_distinct_targets(self):
        s=self.board(m.GLEAM).steps;i=next(i for i,x in enumerate(s)if x.get('ref')=='bond'and x['op']=='cast');self.assertEqual(s[i-2:i],[dict(op='choose_target',ref='member',player=1),dict(op='choose_target',ref='host',player=1)])
    def test_Human_trample_real_block_damage_ledger(self):
        b=self.board(m.SKILL);self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(4,5));self.assertEqual(b.life[b.foe],18);self.assertEqual(b.marks['host'],2);self.assertEqual(b.objects['blocker']['zone'],'graveyard');self.assertIn(dict(op='block',ref='blocker',other='host',value=1),b.steps)
    def test_own_creature_count_Human_first_strike(self):
        b=self.board(m.HOPE);self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(3,4));self.assertEqual(b.marks.get('host',0),0);self.assertEqual(b.objects['blocker']['zone'],'graveyard');self.assertEqual(b.life,[20,20])
    def test_printed_English_name_independent_words(self):
        b=self.board(m.WORD);self.assertEqual(b.objects['host']['name'],'Wall of Stone');self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(3,11));self.assertEqual(self.oracle['Wall of Stone']['name'].split(),['Wall','of','Stone'])
    def test_snow_lands_real_attack_switch_and_floor(self):
        b=self.board(m.SNOW);self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(1,1));self.assertEqual(b.life[b.foe],18);self.assertTrue(b.tapped['host']);self.assertEqual(b.marks.get('host',0),0)
        self.assertTrue(any(x==dict(op='assert_card',ref='host',property='power',value=2)for x in b.steps));self.assertIn('Snow',self.oracle['Snow-Covered Forest']['type_line'])
    def test_creature_count_actual_damage_prevention_not_life(self):
        b=self.board(m.SHIELD);self.assertEqual(b.equipped,'host');self.assertEqual(b.marks['host'],1);self.assertEqual(b.life,[20,20]);self.assertEqual(b.objects['bolt']['zone'],'graveyard');self.assertIn(dict(op='cast',ref='bolt',value=1),b.steps)
    def test_flail_actual_paid_turn_cast_lock_and_color_union(self):
        b=self.board(m.FLAIL);self.assertEqual(b.stat('host','power'),8);self.assertEqual(b.objects['forbidden']['zone'],'hand');self.assertEqual(b.mana[b.foe],[0,0,0,1,0,0]);self.assertIn(dict(op='cast_response',ref='forbidden',value=0),b.steps)
        self.assertFalse(any(x['op']in('require_can_cast','resolve_response')for x in b.steps));self.assertEqual(b.objects['growth']['zone'],'graveyard');self.assertEqual(b.objects['new_color']['zone'],'battlefield')
    def test_nonmana_Gleam_uses_native_same_controller_provider(self):
        b=self.board(m.GLEAM);self.assertFalse(any(x['op']in('can_activate_granted_mana','activate_granted_mana')for x in b.steps));self.assertIn(dict(op='require_can_activate',ref='source',value=1),b.steps);self.assertEqual(b.objects['host']['player'],b.objects['source']['player']);self.assertTrue(any('ordinary nonmana' in x for x in m.GLEAM_GAPS))
    def matrix(self,cid,mode,p=0):
        b=m.Board(self.rows[self.names[cid]],p,mode,self.rows,self.oracle);b.run();return b
    def test_matrix_distinct_legal_actions_and_no_unqualified_observers(self):
        for cid in m.MODES:
            for variant in m.variants(m.classify(self.oracle[self.names[cid]],cid)):
                mode,p=variant.rsplit('_',1);b=self.matrix(cid,mode,int(p));self.assertTrue(b.steps)
                self.assertFalse(any(x['op']in('set_counter','set_card_state','set_history','set_attachment','set_life','set_color','can_target_creature','can_activate_granted_mana','activate_granted_mana')for x in b.steps))
                self.assertFalse(any(x.get('property','')in('is_basic','is_snow','snow','Human','word_count','has_first_strike','has_trample','has_vigilance')for x in b.steps))
    def test_recipient_grave_and_actual_lethal_threshold(self):
        for mode,expected in(('zero_grave',3),('noncreature_grave',3),('own_host',2),('other_controller_grave',3),('extra_creature',1)):
            b=self.matrix(m.APPROACH,mode);self.assertEqual(b.stat('host','toughness'),expected)
        b=self.matrix(m.APPROACH,'lethal_count');self.assertEqual(b.objects['host']['zone'],'graveyard');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertIn(dict(op='cast',ref='second_murder',value=1),b.steps)
    def test_counter_origin_exclusion_removal_and_twice_Bolster(self):
        b=self.matrix(m.GLEAM,'host_counters_only');self.assertEqual(b.stat('host','power'),3);self.assertEqual(b.counters,dict(host=1,foreign=1))
        b=self.matrix(m.GLEAM,'foe_counters');self.assertEqual(b.stat('host','power'),2)
        b=self.matrix(m.GLEAM,'member_removed');self.assertEqual(b.stat('host','power'),3);self.assertEqual(b.objects['member']['zone'],'graveyard')
        b=self.matrix(m.GLEAM,'bolster_twice');self.assertEqual(b.counters['tiny'],2);self.assertEqual(b.stat('host','power'),6);self.assertEqual(sum(x['op']=='activate'and x.get('ref')=='source'for x in b.steps),2)
        b=self.matrix(m.GLEAM,'foreign_recipient');self.assertFalse(any(x['op']=='activate'for x in b.steps));self.assertEqual(b.stat('host','power'),4)
    def test_nonhuman_and_changeling_real_combat(self):
        b=self.matrix(m.SKILL,'nonHuman');self.assertEqual(b.life[1],20);self.assertEqual(b.marks['host'],2)
        b=self.matrix(m.SKILL,'changeling');self.assertEqual(b.life[1],17)
        b=self.matrix(m.SKILL,'removed_combat');self.assertEqual(b.marks['host'],1);self.assertEqual(b.marks['blocker'],1);self.assertTrue(b.live('blocker'))
        b=self.matrix(m.HOPE,'nonHuman');self.assertEqual(b.marks['host'],3)
    def test_real_tokens_are_bound_after_paid_producer_only(self):
        b=self.matrix(m.HOPE,'token_count');self.assertEqual(b.stat('host','power'),5);self.assertEqual(b.stat('host','toughness'),6)
        self.assertFalse(any(x['name']=='Soldier'for x in b.setup));self.assertEqual(sum(x['op']=='bind_permanent_copy'for x in b.steps),2);self.assertEqual(self.oracle['Raise the Alarm']['oracle_text'],'Create two 1/1 white Soldier creature tokens.')
        b=self.matrix(m.HOPE,'late_creature');self.assertEqual(b.stat('host','power'),4)
        b=self.matrix(m.HOPE,'foreign_host');self.assertEqual(b.stat('host','power'),2)
    def test_names_are_independent_pinned_ordinary_words(self):
        for mode,num in(('word_one',1),('word_two',2),('word_five',5)):
            b=self.matrix(m.WORD,mode);name=b.objects['host']['name'];self.assertEqual(b.stat('host','power'),int(self.oracle[name]['power'])+num)
    def test_real_snow_attack_switch_and_temporary_cleanup(self):
        for mode,power,life in(('zero_snow',3,17),('own_only',1,17),('foe_only',3,18),('land_removed',2,18),('more_snow_floor',-1,18)):
            b=self.matrix(m.SNOW,mode);self.assertEqual(b.stat('host','power'),power);self.assertEqual(b.life[1],life)
        b=self.matrix(m.SNOW,'temporary_growth');self.assertEqual(b.temp_boost,0);self.assertEqual(b.stat('host','power'),1);self.assertEqual(b.life[1],15)
        b=self.matrix(m.SNOW,'foreign_host');self.assertEqual(b.stat('host','power'),2)
    def test_prevention_count_packet_and_equipment_recipients(self):
        for mode,damage in(('count_one',2),('count_three',0),('opponent_only',2),('noncreature_count',2),('repeat_packets',2)):
            b=self.matrix(m.SHIELD,mode);self.assertEqual(b.marks['host'],damage)
        b=self.matrix(m.SHIELD,'combat_packet');self.assertEqual(b.marks['host'],0);self.assertEqual(b.objects['foreign']['zone'],'graveyard')
        b=self.matrix(m.SHIELD,'move_equipment');self.assertEqual(b.equipped,'member');self.assertEqual(b.marks['member'],1)
    def test_flail_color_union_and_actual_permitted_turn_windows(self):
        for mode,power in(('duplicate_colors',4),('all_colorless',0),('foreign_colors',4),('ordinary_land_no_color',4),('color_removed',3)):
            b=self.matrix(m.FLAIL,mode);self.assertEqual(b.stat('host','power'),power)
        for mode in('unattached_response','source_removed_lock'):
            b=self.matrix(m.FLAIL,mode);self.assertIn(dict(op='cast_response',ref='forbidden',value=1),b.steps);self.assertEqual(b.objects['forbidden']['zone'],'graveyard');self.assertEqual(b.stat('host','power'),5)
        b=self.matrix(m.FLAIL,'opponent_turn');self.assertEqual(b.active,1);self.assertIn(dict(op='cast',ref='forbidden',value=1),b.steps)
        b=self.matrix(m.FLAIL,m.SCENES[m.FLAIL],0);self.assertEqual(b.stat('host','power'),8)
    def test_counter_uses_native_parent_context_no_surplus_target(self):
        for cid in m.MODES:
            b=self.matrix(cid,'countered');s=b.steps;i=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='source');j=next(i for i,x in enumerate(s)if x['op']=='cast_response');self.assertFalse(any(x['op']=='choose_target'for x in s[i+1:j]));self.assertEqual(b.objects['counter']['zone'],'graveyard')
    def test_replay_actual_history_and_source_target_loss(self):
        for cid in m.MODES:
            b=self.matrix(cid,'replay');s=b.steps;i=next(i for i,x in enumerate(s)if x['op']=='capture');j=next(i for i,x in enumerate(s)if x['op']=='restore');self.assertEqual(s[i+1:j],s[j+1:])
            if cid not in(m.SHIELD,m.FLAIL):
                b=self.matrix(cid,'target_lost');self.assertEqual(b.objects['host']['zone'],'hand');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertIn(dict(op='cast_response',ref='bounce',value=1),b.steps)
if __name__=='__main__':unittest.main()
