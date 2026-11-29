"""Focused Oracle/declaration and real-action lifecycle guards."""
from copy import deepcopy
import unittest
import entry_attachment_tap_and_token_rewards_recipes as m

class EntryRewards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=m.profiles();cls.oracle={n:v['oracle']for n,v in(p['sources']|p['witnesses']).items()}
        cls.rows={n:v['registry']for n,v in(p['sources']|p['witnesses']).items()}
        cls.names={v['registry']['csvid']:n for n,v in p['sources'].items()}
    def board(self,cid,mode='entry',p=0):
        b=m.Board(self.rows[self.names[cid]],p,mode,self.rows,self.oracle);b.run();return b
    def declaration(self,cid):
        record=self.oracle[self.names[cid]];shape=m.classify(record,cid)
        return dict(family=m.FAMILY,version=2,params=shape,variants=m.variants(shape),oracle_text=record['oracle_text'])
    def test_exact_pilot_population_and_profiles(self):
        self.assertEqual(m.PILOT_IDS,{7547,16417,17299,1063,12325,14124,6895,7737});self.assertEqual(len(m.MODES),18)
        m.validate_witnesses(self.oracle,self.rows)
    def test_whole_Oracle_mutation_rejected(self):
        r=deepcopy(self.oracle[self.names[m.HAMMER]]);r['oracle_text']=r['oracle_text'].replace('indestructible','flying')
        with self.assertRaises(ValueError):m.spec(self.declaration(m.HAMMER),r)
    def test_strict_schema_types_and_family(self):
        cid=m.KITE;record=self.oracle[self.names[cid]]
        for change in({'version':2.0},{'version':True},{'family':'other'},{'params':dict(csvid=float(cid),printed_cost=record['mana_cost'])},
                       {'variants':[]},{'variants':['entry_0','entry_0']},{'variants':['unknown_0']}):
            d=self.declaration(cid);d.update(change)
            with self.assertRaises(ValueError):m.spec(d,record)
    def test_changed_witness_rejected(self):
        r=deepcopy(self.rows);r['Twiddle']['handler']='card_dummy'
        with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,r)
    def test_all_variants_have_actual_cast_and_initial_zero_pools(self):
        for cid in m.MODES:
            for v in m.variants(dict(csvid=cid)):
                mode,p=v.rsplit('_',1);b=self.board(cid,mode,int(p));s=b.steps
                self.assertEqual([x['value']for x in s[2:8]],[0]*6)
                self.assertEqual([x['value']for x in s[9:15]],[0]*6)
                self.assertTrue(any(x['op']=='cast'and x.get('ref')=='source'and x['value']==int(mode!='unfunded')for x in s))
                self.assertFalse(any(x['op']in('set_card_state','set_counter','set_history')for x in s))
    def test_warclub_actual_move_and_normal_fee(self):
        b=self.board(m.WARCLUB,'two_entries');self.assertEqual(b.attachments['source'],'second')
        self.assertEqual(b.bonus('first'),[0,0]);self.assertEqual(b.bonus('second'),[2,1])
        b=self.board(m.WARCLUB,'equip');self.assertEqual(b.attachments['source'],'home')
        self.assertTrue(any(s['op']=='activate'and s['ref']=='source'for s in b.steps))
    def test_goggles_optional_human_and_actual_both_seat_equip(self):
        self.assertEqual(self.board(m.GOGGLES,'entry').attachments['source'],'first')
        self.assertEqual(self.board(m.GOGGLES,'decline').attachments,{})
        self.assertNotIn('entry_1',m.variants(dict(csvid=m.GOGGLES)))
        for p in(0,1):self.assertEqual(self.board(m.GOGGLES,'equip',p).bonus('home'),[1,2])
    def test_hammer_transfers_the_entering_equipment_and_indestructible_receipt(self):
        b=self.board(m.HAMMER,'another_equipment');self.assertEqual(b.attachments,dict(source='home',extra='other'))
        b=self.board(m.HAMMER,'indestructible');self.assertEqual(b.objects['home']['zone'],'battlefield')
        self.assertTrue(any(s['op']=='cast'and s['ref']=='murder'for s in b.steps))
        b=self.board(m.HAMMER,'decline');self.assertEqual(b.attachments,{})
    def test_alarm_real_untap_and_live_creature_restriction(self):
        b=self.board(m.ALARM,'own_untap');self.assertTrue(b.tapped['home']);self.assertTrue(b.tapped['away']);self.assertFalse(b.tapped['foeland'])
        self.assertEqual(sum(s['op']=='untap_step'for s in b.steps),2)
        b=self.board(m.ALARM,'remove');self.assertFalse(b.tapped['home']);self.assertFalse(b.tapped['away'])
        b=self.board(m.ALARM,'entry');self.assertFalse(b.tapped['home']);self.assertFalse(b.tapped['away'])
    def test_captain_actual_paid_tap_reset_and_optional_no_action(self):
        b=self.board(m.CAPTAIN,'repeat_activation');self.assertEqual(sum(s['op']=='activate'and s['ref']=='source'for s in b.steps),2)
        self.assertTrue(b.tapped['source']);self.assertFalse(b.tapped['away']);self.assertEqual(b.mana,[[0]*6,[0]*6])
        b=self.board(m.CAPTAIN,'decline_ability');self.assertTrue(b.tapped['source']);self.assertFalse(b.tapped['away'])
        self.assertTrue(any(s['op']=='choose_dialog'and s['value']==2 for s in b.steps))
    def test_kite_self_other_scope_and_actual_flying_damage(self):
        b=self.board(m.KITE);self.assertTrue(b.tapped['away'])
        b=self.board(m.KITE,'opposing_entry');self.assertFalse(b.tapped['away'])
        b=self.board(m.KITE,'flying');self.assertEqual(b.life,[20,17])
        self.assertTrue(any(s['op']=='block'and s['value']==0 for s in b.steps))
        b=self.board(m.KITE,'reach');self.assertEqual(b.life,[20,20]);self.assertTrue(any(s['op']=='assert_card'and s.get('property')=='damage'and s['value']==3 for s in b.steps))
    def test_tokens_real_recipients_types_and_no_recursion(self):
        for cid,name in((m.CHAMBER,'Myr'),(m.SEED,'Snake')):
            b=self.board(cid,'opposing_entry');self.assertEqual(b.token_number[(1,name)],1);self.assertEqual(b.token_number[(0,name)],0)
            self.assertTrue(any(s['op']=='assert_matching_permanents'and s['property']=='subtype_'+name and s['value']==1 for s in b.steps))
        self.assertEqual(self.board(m.CHAMBER,'tapped').token_number[0,'Myr'],0)
        self.assertEqual(self.board(m.CHAMBER,'token_entry').token_number[0,'Myr'],0)
    def test_seed_real_land_allowance_and_atlas_second_entry(self):
        b=self.board(m.SEED,'two_entries');self.assertEqual(b.token_number[0,'Snake'],2)
        self.assertEqual(sum(s['op']=='play_land'for s in b.steps),1)
        self.assertTrue(any(s['op']=='activate'and s['ref']=='atlas'for s in b.steps));self.assertTrue(b.tapped['atlas'])
    def test_countered_source_still_tests_real_entrant_without_rewards(self):
        for cid in m.MODES:
            b=self.board(cid,'countered');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['first']['zone'],'battlefield')
            self.assertEqual(b.attachments,{});self.assertEqual(sum(b.token_number.values()),0)
    def test_replay_restores_actual_actions_and_ledger(self):
        for cid in m.MODES:
            mode='replay';b=self.board(cid,mode)
            self.assertEqual(sum(s['op']=='capture'for s in b.steps),1);self.assertEqual(sum(s['op']=='restore'for s in b.steps),1)
            self.assertTrue(any(s['op']=='assert_recorded_state'for s in b.steps))
    def test_unaffordable_means_no_untapped_mana_source(self):
        for p in(0,1):
            for cid,mode in((m.CAPTAIN,'short_ability'),(m.WARCLUB,'short_equip'),(m.GOGGLES,'short_equip'),(m.HAMMER,'short_equip'),(m.GOGGLES,'unfunded')):
                b=self.board(cid,mode,p);self.assertTrue(b.tapped['land']);self.assertEqual(b.objects['twiddle2']['zone'],'graveyard')
                steps=b.steps;paid=next(i for i,s in enumerate(steps)if s['op']=='cast'and s.get('ref')=='twiddle2')
                attempt=next(i for i,s in enumerate(steps[paid+1:],paid+1)if(s['op']=='can_activate'and s.get('ref')=='source')or(s['op']=='cast'and s.get('ref')=='source'))
                self.assertTrue(any(s['op']=='assert_card'and s.get('ref')=='land'and s.get('property')=='tapped'and s['value']==1 for s in steps[paid:attempt]))
                self.assertTrue(any(s['op']=='choose_dialog'and s['player']==p and s['value']==0 for s in steps[paid:attempt]))
                self.assertEqual(steps[attempt]['value'],0)
    def test_follower_attachment_uses_type_and_real_decline(self):
        self.assertEqual(self.board(m.HERO).bonus('first'),[3,2]);self.assertEqual(self.board(m.HERO,'nonmatching').bonus('first'),[0,0])
        for cid in(m.SAI,m.RIG):
            self.assertEqual(self.board(cid,'two_entries').attachments['source'],'second');self.assertEqual(self.board(cid,'decline').attachments,{})
    def test_amulet_actual_tapped_entry_and_real_mana(self):
        self.assertFalse(self.board(m.AMULET).tapped['first']);self.assertTrue(self.board(m.AMULET,'opposing_entry').tapped['first'])
        self.assertFalse(self.board(m.AMULET,'tapped_creature').tapped['first'])
        b=self.board(m.AMULET,'mana');self.assertEqual(b.mana[0],[0,0,0,0,1,0]);self.assertTrue(b.tapped['first'])
    def test_global_untap_sources_and_printed_may(self):
        self.assertTrue(self.board(m.GOLEM,'own_untap').tapped['source'])
        self.assertFalse(self.board(m.GOLEM,'opposing_entry').tapped['source'])
        self.assertTrue(self.board(m.GOLEM,'decline').tapped['source'])
        self.assertFalse(self.board(m.GUARD,'token_entry').tapped['source'])
    def test_follower_target_color_and_permanent_scope(self):
        self.assertTrue(self.board(m.COURT).tapped['away']);self.assertFalse(self.board(m.COURT,'nonwhite').tapped['away'])
        self.assertTrue(self.board(m.LUMEN,'land_target').tapped['foeland']);self.assertTrue(self.board(m.LUMEN,'own_target').tapped['home'])
        self.assertFalse(self.board(m.LUMEN,'decline').tapped['away'])
    def test_tectonic_real_land_then_real_untap(self):
        b=self.board(m.TECTONIC);self.assertTrue(b.tapped['land']);self.assertTrue(b.tapped['land2']);self.assertTrue(b.tapped['first']);self.assertFalse(b.tapped['foeland'])
        b=self.board(m.TECTONIC,'next_untap');self.assertFalse(b.tapped['land']);self.assertFalse(b.tapped['first'])
    def test_hivemaster_entrant_controller_and_token_exclusion(self):
        b=self.board(m.HIVEMASTER,'opposing_entry');self.assertEqual(b.token_number[0,'Insect'],1);self.assertEqual(b.token_number[1,'Insect'],0)
        b=self.board(m.HIVEMASTER,'token_entry');self.assertEqual(b.token_number[0,'Elf Warrior'],1);self.assertEqual(b.token_number[0,'Insect'],0)
        b=self.board(m.HIVEMASTER,'token_combat');self.assertTrue(any(s['op']=='block'and s['value']==1 for s in b.steps));self.assertEqual(b.life,[20,20])
    def test_every_untap_follows_real_advance_with_exact_schema(self):
        for cid in m.MODES:
            for v in m.variants(dict(csvid=cid)):
                mode,p=v.rsplit('_',1);s=self.board(cid,mode,int(p)).steps
                for i,x in enumerate(s):
                    if x['op']=='untap_step':self.assertEqual(s[i-1],dict(op='advance_turn'));self.assertEqual(set(x),{'op','player'})

if __name__=='__main__':unittest.main()
