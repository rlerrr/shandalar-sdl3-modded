"""Focused Oracle guards and actual payment/damage/attachment input invariants."""
from copy import deepcopy
import unittest
import equipment_attachment_and_damage_riders_recipes as m

class EquipmentDamageRiders(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=m.profiles();cls.oracle={n:v['oracle']for n,v in(p['sources']|p['witnesses']).items()};cls.rows={n:v['registry']for n,v in(p['sources']|p['witnesses']).items()}
        cls.names={v['registry']['csvid']:n for n,v in p['sources'].items()}
    def board(self,cid,mode='equip',p=0):
        b=m.Board(self.rows[self.names[cid]],p,mode,self.rows,self.oracle);b.run();return b
    def declaration(self,cid):
        r=self.oracle[self.names[cid]];shape=m.classify(r,cid)
        return dict(family=m.FAMILY,version=2,params=shape,variants=m.variants(shape),oracle_text=r['oracle_text'])
    def test_exact_calibrated_eight_and_six_followers(self):
        self.assertEqual(set(m.PILOT_IDS),{9481,7213,10442,7919,11989,7063,7704,14274})
        self.assertEqual(set(m.FOLLOWER_IDS),{14113,11272,14920,6954,12059,15691});self.assertEqual(set(m.MODES),m.PILOT_IDS|m.FOLLOWER_IDS);m.validate_witnesses(self.oracle,self.rows)
    def test_whole_Oracle_and_witness_identity(self):
        r=deepcopy(self.oracle[self.names[m.KABUTO]]);r['oracle_text']=r['oracle_text'].replace('combat damage','damage')
        with self.assertRaises(ValueError):m.spec(self.declaration(m.KABUTO),r)
        o=deepcopy(self.oracle);o['Wall of Stone']['toughness']='7'
        with self.assertRaises(ValueError):m.validate_witnesses(o,self.rows)
    def test_strict_types_family_variants(self):
        c=m.WARGEAR;r=self.oracle[self.names[c]]
        for change in({'version':2.0},{'version':True},{'family':'other'},{'params':dict(csvid=c,printed_cost=r['mana_cost'],equip_generic=0.0)},
                       {'params':dict(csvid=float(c),printed_cost=r['mana_cost'],equip_generic=0)}, {'variants':[]},{'variants':['equip_0','equip_0']},{'variants':['unknown_0']}):
            d=self.declaration(c);d.update(change)
            with self.assertRaises(ValueError):m.spec(d,r)
    def test_clear_both_default_pools_and_no_forged_state(self):
        for c in m.MODES:
            for v in m.variants(dict(csvid=c)):
                mode,p=v.rsplit('_',1);b=self.board(c,mode,int(p))
                pools=[s for s in b.steps[:16]if s['op']=='set_mana']
                self.assertEqual([(s['player'],s['color'],s['value'])for s in pools],[(p,k,0)for p in(0,1)for k in range(6)])
                self.assertTrue(any(s['op']=='cast'and s.get('ref')=='source'and s['value']==int(mode!='unfunded')for s in b.steps))
                self.assertFalse(any(s['op']in('require_can_cast','set_counter','set_history','set_card_state','set_life')for s in b.steps))
    def test_short_has_no_available_mana_sources(self):
        for c in m.MODES:
            if c==m.WARGEAR:continue
            b=self.board(c,'short_equip')
            for o in b.objects.values():
                if o['player']==0 and o['zone']=='battlefield':
                    self.assertNotIn('Land',self.oracle[o['name']]['type_line']);self.assertNotIn('Add {',self.oracle[o['name']]['oracle_text'])
            self.assertEqual(b.mana[0],[m.EQUIP[c]-1,0,0,0,0,0]);self.assertIsNone(b.equipped)
    def test_no_ETB_or_tapped_witness_assumptions(self):
        for c in m.MODES:
            b=self.board(c)
            for r,o in b.objects.items():
                if o['zone']=='battlefield'and r!='source':
                    text=self.oracle[o['name']]['oracle_text']
                    self.assertNotIn('enters',text);self.assertFalse(b.tapped[r])
    def test_actual_paid_equip_and_foreign_selector(self):
        for c in m.MODES:
            b=self.board(c);self.assertEqual(b.equipped,'host');self.assertEqual(b.mana,[[0]*6,[0]*6])
            b=self.board(c,'foreign_target',1)
            self.assertIn(dict(op='probe_activation_target',ref='source',other='away',index=-1,value=0),b.steps)
    def test_zero_equip_is_payable_and_never_negative(self):
        self.assertNotIn('short_equip',m.MODES[m.WARGEAR]);b=self.board(m.WARGEAR)
        self.assertTrue(any(s['op']=='activate'and s.get('ref')=='source'and s['value']==1 for s in b.steps))
        self.assertTrue(all(s['value']>=0 for s in b.steps if s['op']=='set_mana'))
    def test_wither_is_persistent_creature_counters_not_player_poison(self):
        b=self.board(m.SICKLE,'wither_persists');self.assertEqual(b.minus['away'],4);self.assertEqual(b.marks,{})
        self.assertEqual(b.stat('away','toughness'),4);self.assertGreaterEqual(sum(s['op']=='advance_turn'for s in b.steps),4)
        self.assertEqual(self.board(m.SICKLE,'player_hit').life,[20,16]);self.assertEqual(self.board(m.SICKLE,'source_noncombat').minus['away'],4)
    def test_shroud_queries_real_own_and_foe_refs(self):
        b=self.board(m.KABUTO);self.assertEqual([(s['ref'],s['value'])for s in b.steps if s['op']=='can_target_creature'][-2:],[('own_probe',0),('foe_probe',0)])
        b=self.board(m.KABUTO,'remove');self.assertEqual([(s['ref'],s['value'])for s in b.steps if s['op']=='can_target_creature'][-2:],[('own_probe',1),('foe_probe',1)])
    def test_combat_and_noncombat_prevention_are_distinct(self):
        self.assertEqual(self.board(m.KABUTO,'incoming_combat').marks.get('host',0),0)
        self.assertEqual(self.board(m.KABUTO,'removed_combat').marks.get('host',0),1)
        self.assertEqual(self.board(m.KABUTO,'noncombat').marks.get('host'),2)
        self.assertEqual(self.board(m.MAGEBANE,'noncombat').marks.get('host',0),0)
        self.assertEqual(self.board(m.MAGEBANE,'other_noncombat').marks['other'],2)
        self.assertEqual(self.board(m.MAGEBANE,'incoming_combat').marks['host'],3)
    def test_magebane_removal_restores_real_flying_block_legality(self):
        a=self.board(m.MAGEBANE,'ground_block');b=self.board(m.MAGEBANE,'removed_flying')
        self.assertEqual([s['value']for s in a.steps if s['op']=='block'],[1]);self.assertEqual([s['value']for s in b.steps if s['op']=='block'],[0])
        self.assertEqual(b.life,[20,19])
    def test_pariah_recipient_and_packet_accumulation(self):
        b=self.board(m.PARIAH,'second_packet');self.assertEqual(b.life,[20,20]);self.assertEqual(b.marks['host'],4)
        self.assertEqual(self.board(m.PARIAH,'foreign_player').life,[20,18]);self.assertEqual(self.board(m.PARIAH,'removed_redirect').life,[18,20])
        b=self.board(m.PARIAH,'incoming_combat',1);self.assertEqual(b.life,[20,20]);self.assertEqual(b.marks['host'],1)
    def test_flail_doubles_combat_both_directions_only(self):
        self.assertEqual(self.board(m.FLAIL,'player_hit').life,[20,14]);self.assertEqual(self.board(m.FLAIL,'outgoing_blocked').marks['host'],2)
        self.assertEqual(self.board(m.FLAIL,'incoming_combat').marks['host'],2);self.assertEqual(self.board(m.FLAIL,'noncombat').marks['host'],2)
        self.assertEqual(self.board(m.FLAIL,'source_noncombat').life,[20,17])
    def test_unattach_sacrifice_with_real_source_removal_and_indestructible(self):
        for mode in('move','remove','bounce','indestructible_sacrifice'):
            b=self.board(m.WARGEAR,mode);self.assertEqual(b.objects['host']['zone'],'graveyard')
            if mode=='indestructible_sacrifice':self.assertTrue(b.plate);self.assertEqual(b.objects['plate']['zone'],'battlefield')
        self.assertEqual(self.board(m.WARGEAR,'bounce').objects['source']['zone'],'hand')
    def test_threshold_uses_actual_growth_then_shrink_and_turn_cleanup(self):
        b=self.board(m.NAGINATA,'below_threshold');self.assertIsNone(b.equipped)
        b=self.board(m.NAGINATA,'growth_enable');self.assertEqual(b.objects['growth']['zone'],'graveyard');self.assertEqual(b.stat('host','power'),5)
        b=self.board(m.NAGINATA,'lost_threshold');self.assertEqual(b.objects['shrink']['zone'],'graveyard');self.assertEqual(b.stat('host','power'),3);self.assertIsNone(b.equipped)
        self.assertEqual(self.board(m.NAGINATA,'trample').life,[20,16])
    def test_ghostfire_pays_for_actual_chosen_target(self):
        for mode,fee in(('colorless_discount',1),('colored_with_colorless',3)):
            b=self.board(m.GHOSTFIRE,mode);at=next(i for i,s in enumerate(b.steps)if s['op']=='activate'and s.get('ref')=='source')
            funds=[s['value']for s in b.steps[:at]if s['op']=='set_mana'and s['player']==0 and s['color']==0]
            self.assertEqual(funds[-1],fee);self.assertEqual(b.mana[0],[0]*6)
    def test_lost_target_responds_to_activation_via_normal_cast(self):
        for c in m.MODES:
            b=self.board(c,'target_lost');self.assertEqual(b.objects['host']['zone'],'hand');self.assertIsNone(b.equipped)
            self.assertIn(dict(op='assert_stack',value=2),b.steps);self.assertFalse(any(s['op']=='cast_response'for s in b.steps))
    def test_actual_turn_provenance_and_snapshot_replay(self):
        for c in m.MODES:
            b=self.board(c,'replay');self.assertEqual(sum(s['op']=='restore'for s in b.steps),1)
            self.assertIn(dict(op='assert_recorded_state'),b.steps)
            for v in m.variants(dict(csvid=c)):
                mode,p=v.rsplit('_',1);s=self.board(c,mode,int(p)).steps
                for i,x in enumerate(s):
                    if x['op']=='untap_step':self.assertEqual(s[i-1],dict(op='advance_turn'));self.assertEqual(set(x),{'op','player'})
    def test_hot_soup_real_block_and_damage_destruction(self):
        b=self.board(m.SOUP,'player_hit');self.assertEqual([s['value']for s in b.steps if s['op']=='block'],[0]);self.assertEqual(b.life,[20,17])
        self.assertEqual(self.board(m.SOUP,'damaged').objects['host']['zone'],'graveyard')
        self.assertEqual(self.board(m.SOUP,'other_damaged').objects['host']['zone'],'battlefield')
        b=self.board(m.SOUP,'other_damaged');self.assertEqual(b.marks['other'],2);self.assertEqual(b.objects['other']['zone'],'battlefield')
        b=self.board(m.SOUP,'indestructible');self.assertTrue(b.plate);self.assertEqual(b.marks['host'],2);self.assertEqual(b.objects['host']['zone'],'battlefield')
    def test_hot_soup_prevention_uses_actual_paid_calibrated_armor(self):
        b=self.board(m.SOUP,'prevented');self.assertTrue(b.armor);self.assertEqual(b.stat('host','toughness'),7);self.assertEqual(b.marks.get('host',0),0)
        self.assertEqual(b.objects['armor']['zone'],'battlefield');self.assertEqual(b.objects['host']['zone'],'battlefield')
        self.assertTrue(any(s['op']=='activate'and s.get('ref')=='armor'and s['value']==1 for s in b.steps))
    def test_exoskeleton_infect_damage_scope_and_sacrifice(self):
        b=self.board(m.EXOSKELETON,'player_hit');self.assertEqual(b.life,[20,20]);self.assertEqual(b.poison,[0,5])
        b=self.board(m.EXOSKELETON,'wither_persists');self.assertEqual(b.minus['away'],5);self.assertEqual(b.stat('away','toughness'),3)
        self.assertEqual(self.board(m.EXOSKELETON,'infect_noncombat').poison,[0,5]);self.assertEqual(self.board(m.EXOSKELETON,'normal_other').life,[20,17])
        for mode in('move','remove','bounce','indestructible_sacrifice'):
            self.assertEqual(self.board(m.EXOSKELETON,mode).objects['host']['zone'],'graveyard')
    def test_gate_smasher_checks_toughness_without_its_power_bonus(self):
        self.assertIsNone(self.board(m.SMASHER,'below_threshold').equipped)
        b=self.board(m.SMASHER,'growth_enable');self.assertIsNone(b.equipped);self.assertEqual(b.stat('host','toughness'),3);self.assertEqual(b.stat('host','power'),3)
        b=self.board(m.SMASHER,'lost_threshold');self.assertIsNone(b.equipped);self.assertEqual(b.objects['weaken']['zone'],'graveyard');self.assertEqual(b.stat('host','power'),5)
        self.assertEqual(self.board(m.SMASHER,'trample').life,[20,14])
    def test_shield_protects_all_printed_names_and_both_controllers(self):
        for mode in('named_own','named_foreign'):
            b=self.board(m.SHIELD,mode,1);self.assertEqual(b.objects['sword']['zone'],'battlefield');self.assertEqual(b.objects['helm']['zone'],'battlefield')
            self.assertEqual(b.objects['destroy_artifact']['zone'],'graveyard');self.assertEqual(b.objects['destroy_helm']['zone'],'graveyard')
            self.assertEqual(b.objects['sword']['player'],0 if mode=='named_foreign'else 1)
        self.assertEqual(self.board(m.SHIELD,'unnamed').objects['unnamed']['zone'],'graveyard')
        self.assertEqual(self.board(m.SHIELD,'self_indestructible').objects['source']['zone'],'battlefield')
        b=self.board(m.SHIELD,'named_after_removal');self.assertEqual(b.objects['source']['zone'],'hand');self.assertEqual(b.objects['sword']['zone'],'graveyard')
    def test_shield_recipient_destroy_lethal_and_removal(self):
        self.assertEqual(self.board(m.SHIELD,'recipient_destroy').objects['host']['zone'],'battlefield')
        self.assertEqual(self.board(m.SHIELD,'other_destroy').objects['other']['zone'],'graveyard')
        b=self.board(m.SHIELD,'recipient_lethal');self.assertEqual(b.marks['host'],7);self.assertEqual(b.objects['host']['zone'],'battlefield')
        self.assertEqual(self.board(m.SHIELD,'removed_recipient').objects['host']['zone'],'graveyard')
    def test_pike_own_spell_count_actual_cast_and_first_strike(self):
        self.assertEqual(self.board(m.PIKE,'grave_spells').stat('host','power'),5)
        self.assertEqual(self.board(m.PIKE,'grave_nontypes').stat('host','power'),3);self.assertEqual(self.board(m.PIKE,'foe_spells').stat('host','power'),3)
        b=self.board(m.PIKE,'cast_adds_spell');self.assertEqual(b.stat('host','power'),4);self.assertEqual(b.objects['growth']['zone'],'graveyard');self.assertEqual(b.temp,{})
        b=self.board(m.PIKE,'first_strike');self.assertEqual(b.objects['away']['zone'],'graveyard');self.assertEqual(b.marks.get('host',0),0)
        b=self.board(m.PIKE,'removed_first_strike');self.assertEqual(b.objects['host']['zone'],'graveyard');self.assertEqual(b.objects['away']['zone'],'graveyard')
    def test_masterwork_counts_other_own_shared_creature_once(self):
        for mode,boost in(('one_shared',1),('two_shared',2),('no_shared',0),('foe_only',0),('multitype_once',1),('self_only',0)):
            b=self.board(m.MASTERWORK,mode);self.assertEqual(b.bonus('host'),[boost,boost])
        b=self.board(m.MASTERWORK,'enter_shared');self.assertEqual(b.bonus('host'),[1,1]);self.assertTrue(any(s['op']=='cast'and s.get('ref')=='ally'for s in b.steps))
        b=self.board(m.MASTERWORK,'remove_shared');self.assertEqual(b.bonus('host'),[0,0]);self.assertEqual(b.objects['ally']['zone'],'hand')

if __name__=='__main__':unittest.main()
