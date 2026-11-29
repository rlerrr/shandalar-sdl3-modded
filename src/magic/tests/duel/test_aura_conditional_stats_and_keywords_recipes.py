"""Self-contained discovery guards for whole conditional Aura fixtures."""
from copy import deepcopy
from pathlib import Path
import sys,unittest
sys.dont_write_bytecode=True
ROOT=next(p for p in Path(__file__).resolve().parents if(p/'src/magic/tests/duel').is_dir())
sys.path.insert(0,str(ROOT/'src/magic/tests/duel'))
sys.path.insert(0,str(Path(__file__).resolve().parent))
import aura_conditional_stats_and_keywords_recipes as m

class ConditionalAuras(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=m.profiles();cls.oracle={n:v['oracle']for n,v in(p['sources']|p['witnesses']).items()};cls.rows={n:v['registry']for n,v in(p['sources']|p['witnesses']).items()}
        cls.names={v['registry']['csvid']:n for n,v in p['sources'].items()}
    def board(self,cid,mode='own',p=0):
        b=m.Board(self.rows[self.names[cid]],p,mode,self.rows,self.oracle);b.run();return b
    def declaration(self,cid):
        r=self.oracle[self.names[cid]];shape=m.classify(r,cid)
        return dict(family=m.FAMILY,version=2,params=shape,variants=m.variants(shape),oracle_text=r['oracle_text'])
    def test_exact_calibrated_eight_and_sixteen_followers(self):
        self.assertEqual(set(m.PILOT_IDS),{8912,9534,14575,11889,4383,8742,9469,12129})
        self.assertEqual(len(m.FOLLOWER_IDS),16);self.assertEqual(set(m.MODES),m.PILOT_IDS|m.FOLLOWER_IDS);m.validate_witnesses(self.oracle,self.rows)
    def test_complete_Oracle_and_witness_pins(self):
        r=deepcopy(self.oracle[self.names[m.CORONET]]);r['oracle_text']=r['oracle_text'].replace('with another Aura attached to it','')
        with self.assertRaises(ValueError):m.spec(self.declaration(m.CORONET),r)
        o=deepcopy(self.oracle);o['Squire']['type_line']='Creature — Bear'
        with self.assertRaises(ValueError):m.validate_witnesses(o,self.rows)
    def test_strict_JSON_declaration_and_variants(self):
        c=m.FISTS;r=self.oracle[self.names[c]]
        for change in({'version':True},{'version':2.0},{'family':'other'}, {'params':dict(csvid=float(c),printed_cost=r['mana_cost'],model=m.MODELS[c])},
                       {'variants':[]},{'variants':['own_0','own_0']},{'variants':['unknown_0']}):
            d=self.declaration(c);d.update(change)
            with self.assertRaises(ValueError):m.spec(d,r)
    def test_both_seeded_pools_cleared_before_real_actions(self):
        for c in m.MODES:
            for v in m.variants(dict(csvid=c)):
                mode,p=v.rsplit('_',1);b=self.board(c,mode,int(p))
                pools=[s for s in b.steps[:16]if s['op']=='set_mana']
                self.assertEqual([(s['player'],s['color'],s['value'])for s in pools],[(p,k,0)for p in(0,1)for k in range(6)])
                self.assertFalse(any(s['op']in('require_can_cast','set_counter','set_history','set_card_state','set_life')for s in b.steps))
    def test_negatives_have_no_available_mana_producers(self):
        for c in m.MODES:
            for mode in('unfunded','short','wrong_color'):
                b=self.board(c,mode)
                self.assertIn(dict(op='cast',ref='source',value=0),b.steps)
                for o in b.objects.values():
                    if o['player']==0 and o['zone']=='battlefield':
                        self.assertNotIn('Land',self.oracle[o['name']]['type_line']);self.assertNotIn('Add {',self.oracle[o['name']]['oracle_text'])
    def test_no_unqualified_forced_cast_or_unoffered_choice(self):
        b=self.board(m.CORONET,'unqualified');self.assertIn(dict(op='can_cast',ref='source',value=0),b.steps)
        self.assertFalse(any(s['op']=='cast'for s in b.steps));self.assertFalse(any(s['op']=='choose_target'for s in b.steps))
        for c in m.MODES:
            for v in m.variants(dict(csvid=c)):
                mode,p=v.rsplit('_',1);b=self.board(c,mode,int(p))
                if mode!='unqualified':self.assertFalse(any(s['op']=='can_cast'for s in b.steps))
    def test_all_positives_really_cast_source(self):
        for c in m.MODES:
            for v in m.variants(dict(csvid=c)):
                mode,p=v.rsplit('_',1);b=self.board(c,mode,int(p))
                if mode in('unqualified','unfunded','short','wrong_color'):continue
                self.assertTrue(any(s['op']=='cast'and s.get('ref')=='source'and s['value']==1 for s in b.steps))
                self.assertTrue(any(s['op']=='assert_stack'and s.get('value')==1 for s in b.steps))
    def test_coronet_prequalification_paid_and_last_support_removal(self):
        b=self.board(m.CORONET);casts=[s['ref']for s in b.steps if s['op']=='cast'];self.assertEqual(casts[:2],['support','source'])
        self.assertEqual(b.stat('host','power'),7);self.assertEqual(b.stat('host','toughness'),8)
        b=self.board(m.CORONET,'support_removed');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.stat('host','power'),3)
        b=self.board(m.CORONET,'two_supports');self.assertEqual(b.objects['source']['zone'],'battlefield');self.assertEqual(b.stat('host','power'),8)
    def test_coronet_lifelink_belongs_to_actual_host_controller(self):
        self.assertEqual(self.board(m.CORONET,'lifelink').life,[27,13]);self.assertEqual(self.board(m.CORONET,'foreign_lifelink').life,[13,27])
        b=self.board(m.CORONET,'first_strike');self.assertEqual(b.objects['away']['zone'],'graveyard');self.assertEqual(b.marks.get('host',0),0)
        self.assertFalse(self.board(m.CORONET,'vigilance').tapped['host'])
    def test_printed_hybrid_options_and_color_effect_independence(self):
        self.assertEqual(self.board(m.FISTS,'own').price('source'),[1,1,0,0,0,0])
        self.assertEqual(self.board(m.FISTS,'pay_red').price('source'),[1,0,0,0,1,0])
        for mode,bonus,keys in(('black',[1,1],{'Wither'}),('red',[1,1],{'First strike'}),('both',[2,2],{'Wither','First strike'}),('neither',[0,0],set())):
            b=self.board(m.FISTS,mode);self.assertEqual(b.bonus('host'),bonus);self.assertEqual(b.keywords('host')&{'Wither','First strike'},keys)
    def test_fists_persistent_wither_and_real_recolor(self):
        b=self.board(m.FISTS,'wither_persists');self.assertEqual(b.minus['away'],3);self.assertEqual(b.marks,{})
        b=self.board(m.FISTS,'both_first_strike');self.assertEqual(b.objects['away']['zone'],'graveyard');self.assertEqual(b.marks.get('host',0),0)
        b=self.board(m.FISTS,'recolor');self.assertEqual(b.objects['lace']['zone'],'graveyard');self.assertEqual(b.colors['host'],{'R'});self.assertEqual(b.minus.get('away',0),0);self.assertEqual(b.marks['away'],3)
    def test_runemark_uses_Aura_controller_and_any_permanent(self):
        for mode,active in(('own',True),('white_flag',True),('noncreature_flag',True),('foreign_flag',False),('other_color',False),('no_flag',False),('foreign_host_color',False)):
            b=self.board(m.JESKAI,mode);self.assertEqual(b.condition(),active)
        b=self.board(m.JESKAI,'condition_added');self.assertEqual(b.objects['flag']['zone'],'battlefield');self.assertTrue(b.condition())
        b=self.board(m.JESKAI,'condition_removed');self.assertEqual(b.objects['flag']['zone'],'hand');self.assertFalse(b.condition())
    def test_real_flying_and_reach_block_contrasts(self):
        for c in(m.JESKAI,m.ASCENSION):
            if c==m.JESKAI:
                b=self.board(c,'white_flag');self.assertEqual([s['value']for s in b.steps if s['op']=='block'],[0])
            else:
                b=self.board(c,'ground_block');self.assertEqual([s['value']for s in b.steps if s['op']=='block'],[0])
            for mode in('reach_blocker','flying_blocker'):
                b=self.board(c,mode);self.assertEqual([s['value']for s in b.steps if s['op']=='block'],[1])
    def test_Human_bonus_and_nonhuman_actual_combat_restriction(self):
        self.assertEqual(self.board(m.BONDS).bonus('host'),[2,2])
        b=self.board(m.BONDS,'nonhuman_attack');self.assertEqual(b.bonus('host'),[0,0]);self.assertIn(dict(op='attack',ref='host',value=0),b.steps)
        b=self.board(m.BONDS,'nonhuman_block');self.assertIn(dict(op='block',ref='host',other='away',value=0),b.steps);self.assertEqual(b.life,[17,20])
        self.assertEqual(self.board(m.BONDS,'foreign_nonhuman').life,[20,20]);self.assertEqual(self.board(m.BONDS,'removed_restriction').life,[20,18])
    def test_mask_counts_other_enchantments_globally_not_artifacts(self):
        for mode,bonus in(('source_only',0),('foreign_enchantment',2),('two_enchantments',4),('enchantment_creature',2),('artifact_not_enchantment',0),('other_aura',2),('foreign_aura',2)):
            b=self.board(m.MASK,mode);self.assertEqual(b.bonus('host'),[bonus,bonus])
        self.assertEqual(self.board(m.MASK,'enter_enchantment').bonus('host'),[2,2]);self.assertEqual(self.board(m.MASK,'remove_enchantment').bonus('host'),[0,0])
    def test_guise_counts_Auras_on_actual_recipient_not_Equipment(self):
        self.assertEqual(self.board(m.GUISE,'source_only').stat('host','power'),5)
        self.assertEqual(self.board(m.GUISE,'extra_own_aura').stat('host','power'),8);self.assertEqual(self.board(m.GUISE,'extra_foreign_aura').stat('host','toughness'),9)
        self.assertEqual(self.board(m.GUISE,'aura_on_other').stat('host','power'),5);self.assertEqual(self.board(m.GUISE,'nonAura_enchantment').stat('host','power'),5)
        b=self.board(m.GUISE,'equipment_not_aura');self.assertEqual(b.stat('host','power'),7);self.assertEqual(b.stat('host','toughness'),5)
        self.assertFalse(self.board(m.GUISE,'vigilance').tapped['host']);self.assertTrue(self.board(m.GUISE,'removed_vigilance').tapped['host'])
    def test_ascension_Plains_is_owned_subtype_not_Basic(self):
        for mode,count in(('no_plains',0),('two_plains',2),('foreign_plains',0),('nonbasic_plains',1),('wrong_basic',0)):
            b=self.board(m.ASCENSION,mode);self.assertEqual(b.bonus('host'),[count,count])
        b=self.board(m.ASCENSION,'add_plains');self.assertIn(dict(op='play_land',ref='land',value=1),b.steps);self.assertEqual(b.bonus('host'),[1,1])
        self.assertEqual(self.board(m.ASCENSION,'remove_plains').bonus('host'),[0,0])
    def test_wreath_counts_own_creature_cards_and_real_death(self):
        for mode,count in(('own',1),('no_grave',0),('two_creatures',2),('foreign_grave',0),('noncreature_grave',0),('artifact_creature',1),('creature_dies',1),('foreign_creature_dies',0)):
            b=self.board(m.WREATH,mode);self.assertEqual(b.bonus('host'),[count,count])
        b=self.board(m.WREATH,'creature_dies');self.assertEqual(b.objects['other']['zone'],'graveyard');self.assertEqual(b.objects['murder']['zone'],'graveyard')
    def test_real_turn_provenance_and_snapshot(self):
        for c in m.MODES:
            b=self.board(c,'replay');self.assertEqual(sum(s['op']=='restore'for s in b.steps),1);self.assertIn(dict(op='assert_recorded_state'),b.steps)
            for v in m.variants(dict(csvid=c)):
                mode,p=v.rsplit('_',1);s=self.board(c,mode,int(p)).steps
                for i,x in enumerate(s):
                    if x['op']=='untap_step':self.assertEqual(s[i-1],dict(op='advance_turn'));self.assertEqual(set(x),{'op','player'})
    def test_no_dead_or_graveyard_slot_is_inspected(self):
        for c in m.MODES:
            b=self.board(c,'leave_host');self.assertEqual(b.objects['host']['zone'],'hand');self.assertEqual(b.objects['source']['zone'],'graveyard')
            tail=b.steps[max(i for i,s in enumerate(b.steps)if s['op']=='cast')+1:]
            self.assertFalse(any(s['op']=='assert_card'and s.get('ref')in('host','source')for s in tail))
    def test_alpha_counts_other_creatures_globally_once(self):
        for mode,n in(('own_shared',1),('foreign_shared',1),('shared_both_sides',2),('multiple_types_once',1),('noncreature_kindred',0)):
            b=self.board(m.ALPHA,mode);self.assertEqual(b.bonus('host'),[2*n,2*n])
        b=self.board(m.ALPHA,'noncreature_kindred');self.assertFalse(any(s['op']=='begin_attackers'for s in b.steps))
        self.assertEqual(self.board(m.ALPHA,'enter_shared').bonus('host'),[2,2]);self.assertEqual(self.board(m.ALPHA,'remove_shared').bonus('host'),[0,0])
    def test_blessing_counts_distinct_observed_recipient_colors(self):
        for mode,n in(('own',1),('colorless',0),('two_colors',2),('five_colors',5),('colorless_to_blue',1),('two_to_blue',1)):
            b=self.board(m.BLESSING,mode);self.assertEqual(b.bonus('host'),[n,n])
        self.assertEqual(self.board(m.BLESSING,'five_colors').stat('host','power'),13)
        b=self.board(m.BLESSING,'two_to_blue');self.assertEqual(b.objects['lace']['zone'],'graveyard');self.assertEqual(b.colors['host'],{'U'})
    def test_ethereal_counts_self_and_own_enchantments_only(self):
        for mode,n in(('source_only',1),('own',2),('foreign_enchantment',1),('two_enchantments',3),('enter_enchantment',2),('remove_enchantment',1)):
            self.assertEqual(self.board(m.ETHEREAL,mode).bonus('host'),[n,n])
        b=self.board(m.ETHEREAL,'first_strike');self.assertEqual(b.objects['away']['zone'],'graveyard');self.assertEqual(b.marks.get('host',0),0)
        b=self.board(m.ETHEREAL,'removed_first_strike');self.assertEqual(b.objects['host']['zone'],'graveyard');self.assertEqual(b.objects['away']['zone'],'graveyard')
    def test_nyx_enchantment_branch_and_real_zero_toughness(self):
        self.assertEqual(self.board(m.NYX,'enchantment').bonus('host'),[2,2]);self.assertEqual(self.board(m.NYX,'non_enchantment').bonus('host'),[-2,-2])
        b=self.board(m.NYX,'lethal');self.assertEqual(b.objects['host']['zone'],'graveyard');self.assertEqual(b.objects['source']['zone'],'graveyard')
        self.assertEqual(self.board(m.NYX,'foreign_enchantment').objects['host']['player'],1)
    def test_gambit_uses_recipient_controller_company_and_actual_block(self):
        for mode,legal in(('off_color',0),('artifact_blocker',1),('shared_color',1),('non_solo',1),('company_added',1),('company_removed',0),('foreign_owner_company',0),('foreign_host_company',1)):
            b=self.board(m.GAMBIT,mode);self.assertEqual([s['value']for s in b.steps if s['op']=='block'],[legal])
        self.assertEqual(self.board(m.GAMBIT,'foreign_owner_company').life,[16,20]);self.assertEqual(self.board(m.GAMBIT,'foreign_host_company').life,[20,20])
    def test_quag_counts_owned_Swamps_and_actual_land_changes(self):
        for mode,n in(('no_swamps',0),('own',1),('two_swamps',2),('foreign_swamps',0),('nonbasic_swamp',1),('wrong_basic',0),('add_swamp',1),('remove_swamp',0)):
            self.assertEqual(self.board(m.QUAG,mode).bonus('host'),[-n,-n])
        b=self.board(m.QUAG,'lethal');self.assertEqual(b.objects['host']['zone'],'graveyard');self.assertEqual(b.objects['source']['zone'],'graveyard')
        self.assertIn(dict(op='play_land',ref='land',value=1),self.board(m.QUAG,'add_swamp').steps)
    def test_followers_pay_both_full_printed_hybrid_alternatives(self):
        for c,a,b in((m.RUNES,[4,0,0,0,1,0],[4,0,0,1,0,0]),(m.OVERSOUL,[2,0,0,1,0,0],[2,0,0,0,0,1]),(m.STEEL,[2,0,0,0,0,1],[2,0,1,0,0,0])):
            self.assertEqual(self.board(c).price('source'),a);self.assertEqual(self.board(c,'pay_other').price('source'),b)
    def test_runes_true_double_strike_and_single_blocker_trample(self):
        self.assertEqual(self.board(m.RUNES,'unblocked_double').life,[20,12]);self.assertEqual(self.board(m.RUNES,'blocked_double').life,[20,20])
        self.assertEqual(self.board(m.RUNES,'green_trample').life,[20,14]);self.assertEqual(self.board(m.RUNES,'both_trample').life,[20,6])
        b=self.board(m.RUNES,'recolor');self.assertEqual(b.colors['host'],{'U'});self.assertEqual(b.life,[20,14]);self.assertNotIn('Double strike',b.keywords('host'))
    def test_serra_signed_stats_recolor_and_lethal_are_Oracle_derived(self):
        for mode,pair in(('white',[1,2]),('nonwhite',[-2,-1]),('colorless',[-2,-1]),('recolor_white',[1,2]),('recolor_nonwhite',[-2,-1])):
            self.assertEqual(self.board(m.SERRA,mode).bonus('host'),pair)
        b=self.board(m.SERRA,'lethal');self.assertEqual(b.objects['host']['zone'],'graveyard');self.assertEqual(b.objects['source']['zone'],'graveyard')
        self.assertEqual(self.board(m.SERRA,'recolor_nonwhite').stat('host','power'),0)
    def test_oversoul_indestructible_destroy_damage_and_zero_toughness(self):
        for mode,zone in(('green_destroy','battlefield'),('both_destroy','battlefield'),('white_destroy','graveyard'),('removed_indestructible','graveyard'),('green_color_lost','graveyard'),('zero_toughness','graveyard')):
            self.assertEqual(self.board(m.OVERSOUL,mode).objects['host']['zone'],zone)
        b=self.board(m.OVERSOUL,'green_combat');self.assertEqual(b.marks['host'],7);self.assertEqual(b.objects['host']['zone'],'battlefield')
        b=self.board(m.OVERSOUL,'zero_toughness');self.assertEqual(b.objects['grasp']['zone'],'graveyard')
        self.assertTrue(any(s['op']=='cast'and s.get('ref')=='grasp'for s in b.steps));self.assertFalse(any(s['op']=='reset_death_history'for s in b.steps))
    def test_steel_lifelink_ownership_noncombat_and_actual_unblockable(self):
        self.assertEqual(self.board(m.STEEL,'white_lifelink').life,[23,17]);self.assertEqual(self.board(m.STEEL,'foreign_lifelink').life,[17,23])
        self.assertEqual(self.board(m.STEEL,'noncombat_lifelink').life,[23,17]);self.assertEqual(self.board(m.STEEL,'white_blockable').life,[23,20])
        for mode in('blue_unblockable','both_unblockable'):
            self.assertEqual([s['value']for s in self.board(m.STEEL,mode).steps if s['op']=='block'],[0])
    def test_taste_uses_Aura_controller_hand_and_real_spell_or_draw(self):
        for mode,n in(('empty_hand',4),('held_card',2),('foreign_hand',4),('cast_last_card',4),('draw_refill',2)):
            self.assertEqual(self.board(m.TASTE,mode).bonus('host'),[n,0])
        b=self.board(m.TASTE,'cast_last_card');self.assertEqual(b.objects['hit']['zone'],'graveyard');self.assertEqual(b.life,[20,18])
        b=self.board(m.TASTE,'draw_refill');self.assertEqual(b.objects['library0_0']['zone'],'hand')
        i=next(i for i,s in enumerate(b.steps)if s['op']=='draw_step');self.assertEqual(b.steps[i],dict(op='draw_step',player=0));self.assertTrue(any(s['op']=='upkeep_step'for s in b.steps[:i]))
    def test_way_real_Guildgate_entry_and_Aura_owner_scope(self):
        self.assertTrue(self.board(m.WAY).tapped['land']);self.assertFalse(self.board(m.WAY,'no_gate').condition());self.assertFalse(self.board(m.WAY,'foreign_gate').condition())
        b=self.board(m.WAY,'add_gate');self.assertIn(dict(op='play_land',ref='land',value=1),b.steps);self.assertTrue(b.condition())
        self.assertFalse(self.board(m.WAY,'remove_gate').condition());self.assertEqual(self.board(m.WAY,'foreign_host_gate').life,[15,20])
    def test_runemarks_OR_colors_and_noncreature_permanents(self):
        for c in m.RUNEMARKS:
            for mode,active in(('first_flag',True),('second_flag',True),('both_flags',True),('foreign_flag',False),('other_color',False),('no_flag',False),('noncreature_flag',True),('condition_added',True),('condition_removed',False)):
                b=self.board(c,mode);self.assertEqual(b.condition(),active)
    def test_runemark_vigilance_first_strike_deathtouch_trample_actual_receipts(self):
        self.assertFalse(self.board(m.ABZAN,'effect').tapped['host']);self.assertTrue(self.board(m.ABZAN,'no_flag').tapped['host'])
        self.assertEqual(self.board(m.MARDU,'effect').marks.get('host',0),0);self.assertEqual(self.board(m.MARDU,'no_flag').marks['host'],3)
        self.assertEqual(self.board(m.SULTAI,'effect').objects['away']['zone'],'graveyard');self.assertEqual(self.board(m.SULTAI,'no_flag').objects['away']['zone'],'battlefield')
        b=self.board(m.SULTAI,'one_damage');self.assertEqual(b.stat('host','power'),1);self.assertEqual(b.objects['away']['zone'],'graveyard');self.assertEqual(b.objects['weakness']['zone'],'battlefield')
        self.assertEqual(self.board(m.TEMUR,'effect').life,[20,18]);self.assertEqual(self.board(m.TEMUR,'no_flag').life,[20,20])

if __name__=='__main__':unittest.main()
