"""Normal-discovery guards for Oracle combat arithmetic and legal query windows."""
from copy import deepcopy
from pathlib import Path
import sys,unittest
sys.dont_write_bytecode=True
ROOT=next(p for p in Path(__file__).resolve().parents if(p/'src/magic/tests/duel').is_dir())
sys.path[:0]=[str(Path(__file__).resolve().parent),str(ROOT/'src/magic/tests/duel')]
import aura_combat_keywords_and_evasion_recipes as m
class CombatAuras(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=m.profiles();pins=p['sources']|p['witnesses'];cls.oracle={n:v['oracle']for n,v in pins.items()};cls.rows={n:v['registry']for n,v in pins.items()};cls.names={v['registry']['csvid']:n for n,v in p['sources'].items()}
    def board(self,cid,mode='own',p=0):
        b=m.Board(self.rows[self.names[cid]],p,mode,self.rows,self.oracle);b.run();return b
    def declaration(self,cid):
        r=self.oracle[self.names[cid]];shape=m.classify(r,cid)
        return dict(family=m.FAMILY,version=2,params=shape,variants=m.variants(shape),oracle_text=r['oracle_text'])
    def test_exact_scope_and_whole_Oracle(self):
        self.assertEqual(set(m.MODES),{11188,11977,781,12968,792,12387,12633,15463,11116,418,2017});m.validate_witnesses(self.oracle,self.rows)
        r=deepcopy(self.oracle[self.names[m.COILS]]);r['oracle_text']=r['oracle_text'].replace('-6/-0','-5/-0')
        with self.assertRaises(ValueError):m.spec(self.declaration(m.COILS),r)
        o=deepcopy(self.oracle);o['Sphinx of Magosi']['power']='7'
        with self.assertRaises(ValueError):m.validate_witnesses(o,self.rows)
    def test_closed_JSON_and_distinct_variants(self):
        cid=m.WARD;r=self.oracle[self.names[cid]]
        for patch in({'version':2.0},{'version':True},{'family':'other'},{'params':dict(csvid=float(cid),printed_cost=r['mana_cost'],model=m.MODELS[cid])},{'variants':[]},{'variants':['own_0','own_0']},{'variants':['not_reviewed_0']}):
            d=self.declaration(cid);d.update(patch)
            with self.assertRaises(ValueError):m.spec(d,r)
    def test_every_case_clears_both_wallets_and_never_forges_rules_state(self):
        for cid in m.MODES:
            for v in m.variants(dict(csvid=cid)):
                mode,p=v.rsplit('_',1);b=self.board(cid,mode,int(p));ss=b.steps
                self.assertEqual([(x['player'],x['color'],x['value'])for x in ss[:16]if x['op']=='set_mana'],[(p,k,0)for p in(0,1)for k in range(6)])
                self.assertFalse(any(x['op']in('set_life','set_counter','set_card_state','set_history','reset_death_history','ai_turns','ai_roundtrip','can_cast','require_can_cast')for x in ss))
    def test_actual_paid_source_then_identity_retention_guards_before_dependent_inputs(self):
        for cid in m.MODES:
            b=self.board(cid);i=next(i for i,x in enumerate(b.steps)if x['op']=='cast'and x.get('ref')=='source')
            j=next(i for i in range(i+1,len(b.steps))if b.steps[i]['op']=='require_card')
            self.assertEqual(b.steps[j],dict(op='require_card',ref='source',property='in_play',value=1))
            self.assertEqual(b.steps[j+1],dict(op='require_card',ref='source',property='csvid',value=cid))
            self.assertTrue(any(x['op']=='resolve'for x in b.steps[i:j]))
    def test_Oracle_cost_negatives_have_no_available_own_mana_sources(self):
        for cid in m.MODES:
            for mode in('unfunded','short','wrong_color'):
                b=self.board(cid,mode);self.assertIn(dict(op='cast',ref='source',value=0),b.steps)
                for o in b.objects.values():
                    if o['player']==0 and o['zone']=='battlefield':self.assertNotIn('Land',self.oracle[o['name']]['type_line']);self.assertNotIn('Add {',self.oracle[o['name']]['oracle_text'])
    def test_landwalk_uses_defender_types_not_Basic_supertype(self):
        for mode,want in(('matching_land',0),('typed_dual',0),('wrong_land',1),('attacker_only_land',1),('removed_land',1),('remove_then_block',1),('other_attacker',1)):
            b=self.board(m.VOLCANIC,mode);self.assertEqual([x['value']for x in b.steps if x['op']=='block'],[want])
        b=self.board(m.VOLCANIC,'matching_land');self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(5,5));self.assertEqual(b.life,[20,15])
        self.assertFalse(any(x.get('property')=='is_basic'for x in b.steps))
    def test_intimidate_artifact_or_any_shared_color(self):
        for mode,want in(('same_color',1),('different_color',0),('artifact_blocker',1),('gold_shared',1),('colorless_host',0),('colored_host',1),('remove_then_block',1),('other_attacker',1)):
            self.assertEqual([x['value']for x in self.board(m.INTIMIDATE,mode).steps if x['op']=='block'],[want])
    def test_Seeker_whitelist_differs_from_shared_color(self):
        for mode,want in(('white_blocker',1),('nonwhite_blocker',0),('artifact_blocker',1),('gold_white',1),('red_shared',0),('other_attacker',1),('remove_then_block',1)):
            self.assertEqual([x['value']for x in self.board(m.SEEKER,mode).steps if x['op']=='block'],[want])
    def test_unblockable_does_not_forbid_blocking_incoming_attack(self):
        for mode in('ground_blocker','flying_blocker','artifact_blocker','gold_blocker'):
            b=self.board(m.TRICKS,mode);self.assertEqual([x['value']for x in b.steps if x['op']=='block'],[0]);self.assertEqual(b.life,[20,15])
        self.assertEqual([x['value']for x in self.board(m.TRICKS,'incoming').steps if x['op']=='block'],[1])
        self.assertEqual([x['value']for x in self.board(m.TRICKS,'other_attacker').steps if x['op']=='block'],[1])
    def test_flying_loss_and_removal_restore_only_selected_subject(self):
        for cid in(m.GROUNDED,m.COILS):
            for mode,want in(('ground_block',1),('remove_restores',0),('incoming_flyer',0),('reach_block',1),('other_flyer',0)):
                self.assertEqual([x['value']for x in self.board(cid,mode).steps if x['op']=='block'],[want])
    def test_minus6_uses_independent_nonnegative_printed_arithmetic(self):
        b=self.board(m.COILS,'zero_power');self.assertEqual(self.oracle['Sphinx of Magosi']['power'],'6');self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(0,6));self.assertEqual(b.life,[20,20])
        b=self.board(m.COILS,'nonflyer');self.assertEqual(self.oracle['Scaled Wurm']['power'],'7');self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(1,6))
        self.assertFalse(any(x['op']=='assert_card'and x.get('property')=='power'and x['value']<0 for x in b.steps))
    def test_Guildscorn_actual_source_colors_and_damage_source_not_spell_color(self):
        self.assertEqual([x['value']for x in self.board(m.WARD,'multicolor_blocker').steps if x['op']=='block'],[0])
        for mode in('monocolor_blocker','artifact_blocker'):self.assertEqual([x['value']for x in self.board(m.WARD,mode).steps if x['op']=='block'],[1])
        b=self.board(m.WARD,'gold_damage');self.assertEqual(self.oracle["Soul's Fire"]['colors'],['R']);self.assertEqual(self.oracle['Watchwolf']['colors'],['G','W']);self.assertEqual(b.marks.get('host',0),0)
        b=self.board(m.WARD,'mono_damage');self.assertEqual(b.marks['host'],3);self.assertTrue(b.live('host'))
    def test_multicolor_spell_queries_have_real_pending_legal_other_targets(self):
        b=self.board(m.WARD,'multi_spell_probe');ss=b.steps;i=next(i for i,x in enumerate(ss)if x['op']=='cast'and x.get('ref')=='spell');j=next(j for j in range(i+1,len(ss))if ss[j]['op']=='resolve')
        self.assertEqual([x['ref']for x in ss[:i]if x['op']=='choose_target'][-3:],['other']*3)
        self.assertEqual([(x['other'],x['value'])for x in ss[i:j]if x['op']=='can_target_creature'],[('host',0),('other',1)]);self.assertEqual(b.temp['other'],[3,3])
        b=self.board(m.WARD,'mono_spell_probe');self.assertEqual([x['value']for x in b.steps if x['op']=='can_target_creature'],[1,1])
    def test_Guildscorn_actual_multicolor_ability_and_monocolor_positive(self):
        b=self.board(m.WARD,'multi_ability_probe');self.assertEqual(self.oracle['Razorfin Hunter']['colors'],['R','U']);self.assertEqual([x['value']for x in b.steps if x['op']=='probe_activation_target'],[0,1]);self.assertTrue(b.tapped['pinger']);self.assertEqual(b.marks['other'],1)
        b=self.board(m.WARD,'mono_ability');self.assertEqual([x['value']for x in b.steps if x['op']=='probe_activation_target'],[1,1]);self.assertEqual(b.marks['host'],1)
    def test_protection_detaches_only_multicolor_Aura(self):
        b=self.board(m.WARD,'existing_gold_aura');self.assertEqual(b.objects['gold']['zone'],'graveyard');self.assertTrue(b.live('source'));self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(5,4))
        b=self.board(m.WARD,'existing_mono_aura');self.assertTrue(b.live('mono'));self.assertTrue(b.live('source'));self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(6,6))
    def test_Spectral_uses_actual_native_Pyromancer_to_tap_before_targeting(self):
        b=self.board(m.CLOAK,'untap_restores');ss=b.steps;tap=next(i for i,x in enumerate(ss)if x['op']=='activate'and x.get('ref')=='host');twiddle=next(i for i,x in enumerate(ss)if x['op']=='cast'and x.get('ref')=='untap')
        self.assertLess(tap,twiddle);self.assertEqual(b.objects['host']['name'],'Prodigal Pyromancer');self.assertFalse(b.tapped['host']);self.assertEqual([x['value']for x in ss if x['op']=='can_target_creature'],[0,1]);self.assertEqual(b.marks.get('host',0),0)
        b=self.board(m.CLOAK,'tapped_spell');self.assertEqual([x['value']for x in b.steps if x['op']=='can_target_creature'],[1,1])
    def test_untapped_shroud_actual_spell_and_ability_queries(self):
        for mode in('untapped_spell','foreign_untapped_spell'):
            b=self.board(m.CLOAK,mode);self.assertEqual([x['value']for x in b.steps if x['op']=='can_target_creature'],[0,1])
        b=self.board(m.CLOAK,'opponent_ability');self.assertEqual([x['value']for x in b.steps if x['op']=='probe_activation_target'],[0,1]);self.assertTrue(b.tapped['pinger']);self.assertFalse(b.tapped['host'])
    def test_actual_untap_response_restores_shroud_and_fizzles_old_spell(self):
        b=self.board(m.CLOAK,'spell_fizzles_after_untap');self.assertFalse(b.tapped['host']);self.assertTrue(b.live('host'));self.assertEqual(b.marks.get('host',0),0);self.assertEqual(b.objects['spell']['zone'],'graveyard')
        self.assertTrue(any(x['op']=='announce_spell'and x.get('ref')=='spell'for x in b.steps));self.assertTrue(any(x['op']=='cast_response'and x.get('ref')=='untap'for x in b.steps));self.assertEqual([x['value']for x in b.steps if x['op']=='choose_dialog'],[1])
    def test_shrouded_departure_uses_untargeted_paid_Evacuation(self):
        b=self.board(m.CLOAK,'leave_host');self.assertEqual(b.objects['bounce']['name'],'Evacuation');self.assertEqual(b.price('bounce'),[3,0,2,0,0,0])
        self.assertEqual([x for x in b.steps if x['op']=='choose_target'],[dict(op='choose_target',ref='host',player=0)])
        for r in('host','other','away'):self.assertEqual(b.objects[r]['zone'],'hand')
        self.assertEqual(b.objects['source']['zone'],'graveyard')
    def test_real_phase_readiness_snapshots_and_no_dead_instance_queries(self):
        for cid in m.MODES:
            b=self.board(cid,'replay');self.assertEqual(sum(x['op']=='restore'for x in b.steps),1);self.assertEqual(b.objects['source']['zone'],'graveyard')
            b=self.board(cid,'leave_host');i=max(i for i,x in enumerate(b.steps)if x['op']=='cast');self.assertFalse(any(x['op']=='assert_card'and x.get('ref')in('source','host')for x in b.steps[i+1:]))
            for v in m.variants(dict(csvid=cid)):
                mode,p=v.rsplit('_',1);b=self.board(cid,mode,int(p))
                for i,x in enumerate(b.steps):
                    if x['op']=='untap_step':self.assertEqual(b.steps[i-1],dict(op='advance_turn'))
                    if x['op']=='upkeep_step':self.assertEqual(b.steps[i-1],dict(op='untap_step',player=x['player']))
    def test_followers_have_only_printed_landwalk_without_stat_bonus(self):
        for cid in(m.DRYAD,m.OIL,m.RITE):
            b=self.board(cid,'matching_land');self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(3,3));self.assertEqual(b.life,[20,17])
            self.assertEqual(self.oracle[self.names[cid]]['oracle_text'].count('+2/+2'),0)
            for mode,want in(('matching_land',0),('typed_dual',0),('wrong_land',1),('attacker_only_land',1),('removed_land',1),('remove_then_block',1),('other_attacker',1)):
                b=self.board(cid,mode);self.assertEqual([x['value']for x in b.steps if x['op']=='block'],[want])
                self.assertFalse(any(x.get('property')=='is_basic'for x in b.steps))
    def test_followers_use_real_basic_and_dual_type_witnesses_both_seats(self):
        for cid,land_type in((m.DRYAD,'Forest'),(m.OIL,'Island'),(m.RITE,'Swamp')):
            for p in(0,1):
                for mode in('matching_land','typed_dual','foreign_combat'):
                    b=self.board(cid,mode,p);land=b.objects['land'];host=b.objects['host']
                    self.assertIn(land_type,self.oracle[land['name']]['type_line']);self.assertEqual(land['player'],1-host['player'])
                    self.assertTrue(any(x['op']=='cast'and x.get('ref')=='source'and x['value']==1 for x in b.steps))
    def test_followers_land_removal_and_Aura_removal_are_paid_real_spells(self):
        for cid in(m.DRYAD,m.OIL,m.RITE):
            b=self.board(cid,'removed_land');self.assertEqual(b.objects['land']['zone'],'graveyard');self.assertEqual(b.objects['stone']['zone'],'graveyard')
            self.assertIn(dict(op='choose_target',ref='land',player=0),b.steps)
            self.assertEqual([x['value']for x in b.steps if x['op']=='block'],[1])
            b=self.board(cid,'remove_then_block');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['removal']['zone'],'graveyard')
if __name__=='__main__':unittest.main()
