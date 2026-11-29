"""Focused semantic and strict declaration guards for the private entry pilot."""
from copy import deepcopy
import unittest
import entry_stat_counter_rewards_recipes as m


class EntryRewardGuards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data=m.profiles()
        cls.oracle={n:p['oracle'] for n,p in (data['sources']|data['witnesses']).items()}
        cls.rows={n:p['registry'] for n,p in (data['sources']|data['witnesses']).items()}
        cls.names={p['registry']['csvid']:n for n,p in data['sources'].items()}

    def board(self,cid,mode='own_entry',seat=0):
        b=m.Board(self.rows[self.names[cid]],seat,mode,self.rows,self.oracle);b.run();return b

    def declaration(self,cid):
        o=self.oracle[self.names[cid]];shape=m.classify(o,cid)
        return dict(family=m.FAMILY,version=2,params=shape,variants=m.variants(shape),oracle_text=o['oracle_text'])

    def test_exact_population_and_witness_pins(self):
        self.assertEqual(len(m.EXTRA),31);m.validate_witnesses(self.oracle,self.rows)
        changed=deepcopy(self.oracle);changed['Grizzly Bears']['power']='3'
        with self.assertRaises(ValueError):m.validate_witnesses(changed,self.rows)

    def test_full_oracle_is_immutable(self):
        cid=m.LAMBHOLT;changed=deepcopy(self.oracle[self.names[cid]])
        changed['oracle_text']=changed['oracle_text'].split('\n')[-1]
        with self.assertRaises(ValueError):m.spec(self.declaration(cid),changed)

    def test_exact_family_and_json_number_types(self):
        cid=m.KARSTODERM;o=self.oracle[self.names[cid]]
        for change in ({'family':'other'},{'version':2.0},{'version':True},{'params':{'csvid':float(cid),'printed_cost':o['mana_cost']}}):
            d=self.declaration(cid);d.update(change)
            with self.assertRaises(ValueError):m.spec(d,o)

    def test_duplicate_and_unsupported_variants_fail_closed(self):
        cid=m.IVY;o=self.oracle[self.names[cid]]
        for chosen in ([],['own_entry_0','own_entry_0'],['self_decline_1']):
            d=self.declaration(cid);d['variants']=chosen
            with self.assertRaises(ValueError):m.spec(d,o)

    def test_no_counter_setters_or_synthetic_history(self):
        for cid in m.EXTRA:
            b=self.board(cid)
            self.assertFalse(any(s['op'] in ('set_counter','set_history','set_card_counter') for s in b.steps))
            casts=[s for s in b.steps if s['op']=='cast' and s['ref']=='source']
            self.assertEqual(len(casts),1);self.assertEqual(casts[0]['value'],1)

    def test_both_seats_clear_all_seeded_mana_before_cast(self):
        for seat in (0,1):
            b=self.board(m.CRUSADE,seat=seat);first=next(i for i,s in enumerate(b.steps) if s['op']=='cast')
            cleared={(s['player'],s['color']) for s in b.steps[:first] if s['op']=='set_mana' and s['value']==0}
            self.assertEqual(cleared,{(p,c) for p in (0,1) for c in range(6)})

    def test_karstoderm_five_real_artifact_entries_remove_source(self):
        for seat in (0,1):
            b=self.board(m.KARSTODERM,'five_artifacts',seat)
            refs=[s['ref'] for s in b.steps if s['op']=='cast']
            self.assertEqual(refs,['source','first','second','artifact3','artifact4','artifact5'])
            self.assertEqual(b.objects['source']['counters'],0);self.assertEqual(b.objects['source']['zone'],'graveyard')

    def test_lambholt_strict_power_block_boundary(self):
        for mode,allowed in (('block_lower',0),('block_equal',1),('block_greater',1),('block_source_gone',1),('power_shift',0)):
            for seat in (0,1):
                b=self.board(m.LAMBHOLT,mode,seat)
                self.assertEqual([s['value'] for s in b.steps if s['op']=='block'],[allowed])
                self.assertTrue(any(s['op']=='combat_damage' for s in b.steps))

    def test_ivy_new_entrant_uses_real_deferred_selector(self):
        b=self.board(m.IVY,'new_target',1)
        pick,=[s for s in b.steps if s['op']=='choose_target_card']
        self.assertEqual(set(pick),{'op','player','index','value'})
        self.assertEqual(pick['value'],self.rows['Elvish Mystic']['csvid'])
        self.assertEqual(b.objects['first']['counters'],1)
        self.assertEqual(b.objects['source']['counters'],0)

    def test_crusade_includes_entrant_not_enemy_and_survives_source_loss(self):
        b=self.board(m.CRUSADE,'source_gone')
        self.assertEqual([b.objects[r]['counters'] for r in ('home','first','second','away')],[1,1,0,0])
        self.assertEqual(b.objects['source']['zone'],'graveyard')

    def test_juniper_does_not_trigger_on_itself(self):
        b=self.board(m.JUNIPER,'source_only');self.assertEqual(b.objects['source']['counters'],0)
        b=self.board(m.JUNIPER,'own_entry')
        self.assertEqual([b.objects[r]['counters'] for r in ('source','first','home','away')],[1,1,0,0])

    def test_sigil_uses_both_stats_and_actual_continuous_anthem(self):
        for mode,expected in (('own_entry',2),('one_two',0),('two_one',0),('anthem_gate',0)):
            b=self.board(m.SIGIL,mode)
            self.assertEqual(b.objects['first']['counters'],expected)
            if mode=='anthem_gate':self.assertTrue(any(s['op']=='cast' and s['ref']=='anthem' for s in b.steps))

    def test_optional_human_decline_and_printed_haste_are_independent(self):
        b=self.board(m.AKOUM,'self_decline');self.assertEqual(b.pt('source'),[1,1])
        b=self.board(m.AKOUM,'fresh_haste')
        self.assertTrue(any(s['op']=='attack' and s['ref']=='source' and s['value']==1 for s in b.steps))
        self.assertEqual(b.life[1],18)
        self.assertNotIn('self_decline_1',m.variants({'csvid':m.AKOUM}))

    def test_mimic_base_is_fixed_after_entrant_changes_and_true_expiry(self):
        b=self.board(m.MIMIC,'new_base')
        self.assertEqual(b.pt('source'),[2,1]);self.assertEqual(b.pt('first'),[4,6])
        self.assertTrue(any(s['op']=='cleanup' for s in b.steps))
        self.assertTrue(any(s['op']=='assert_card' and s.get('ref')=='source' and s.get('property')=='toughness' and s['value']==6 for s in b.steps))
        self.assertTrue(any(s['op']=='assert_card' and s.get('ref')=='first' and s.get('property')=='toughness' and s['value']==9 for s in b.steps))

    def test_replay_restores_actual_capture_before_second_paid_entry(self):
        b=self.board(m.JUNIPER,'replay')
        self.assertEqual([s['op'] for s in b.steps if s['op'] in ('capture','record_state','restore','assert_recorded_state')],
                         ['capture','record_state','restore','assert_recorded_state'])
        self.assertEqual(b.objects['source']['counters'],1)


    def test_every_replay_restore_has_prior_actual_capture(self):
        for cid in m.EXTRA:
            for seat in (0,1):
                b=self.board(cid,'replay',seat);ops=[s['op'] for s in b.steps]
                self.assertEqual(ops.count('capture'),1)
                self.assertLess(ops.index('capture'),ops.index('record_state'))
                self.assertLess(ops.index('record_state'),ops.index('restore'))
                self.assertLess(ops.index('restore'),ops.index('assert_recorded_state'))

    def test_follower_population_is_exactly_the_23_reserved_cards(self):
        self.assertEqual(set(m.FOLLOWER_EXTRAS),set(m.EXTRA)-m.PILOT_IDS)
        self.assertEqual(len(m.FOLLOWER_EXTRAS),23)

    def test_global_elf_counter_and_own_human_counter_have_different_scope(self):
        b=self.board(6129,'opposing_entry');self.assertEqual(b.objects['source']['counters'],1)
        b=self.board(11900,'opposing_entry');self.assertEqual(b.objects['source']['counters'],0)

    def test_team_temporary_pump_includes_new_entrant_only_after_entry(self):
        b=self.board(12383,'two_entries')
        self.assertEqual([b.pt(r) for r in ('source','home','first','second','away')],[[4,4],[4,4],[4,4],[3,3],[2,2]])

    def test_hamlet_scale_uses_real_anthem_entrant_power(self):
        b=self.board(9162,'anthem_scale')
        self.assertEqual(b.objects['source']['counters'],6);self.assertEqual(b.pt('source'),[13,13])
        self.assertEqual(b.pt('first'),[6,5])

    def test_mighty_threshold_changes_through_real_continuous_bonus(self):
        b=self.board(10014,'nonmatching');self.assertEqual(b.objects['first']['counters'],0)
        b=self.board(10014,'anthem_threshold');self.assertEqual(b.objects['first']['counters'],2)
        self.assertEqual(b.pt('first'),[7,7])

    def test_anafenza_real_paid_token_is_excluded_and_has_exact_traits(self):
        b=self.board(14668,'token_excluded')
        self.assertEqual([b.objects[r]['counters'] for r in ('source','home','token')],[0,0,0])
        self.assertFalse(any(s['name']=='Squirrel' for s in b.setup))
        self.assertTrue(any(s['op']=='cast' and s['ref']=='sprout' and s['value']==1 for s in b.steps))
        self.assertTrue(any(s['op']=='bind_permanent_copy' and s['ref']=='token' for s in b.steps))

    def test_anafenza_later_weak_creature_is_actual_new_minimum(self):
        b=self.board(14668,'weak_later')
        self.assertEqual([b.objects[r]['counters'] for r in ('source','home','first','weak')],[0,1,0,1])

    def test_oath_decline_uses_actual_selector_not_fake_optional_trigger(self):
        b=self.board(13319,'decline')
        self.assertEqual(b.objects['home']['counters'],0)
        self.assertEqual(len([s for s in b.steps if s['op']=='choose_optional_target']),2)
        self.assertFalse(any(s['op'] in ('choose_trigger','choose_trigger_source') for s in b.steps))

    def test_noxious_applies_to_present_nonzombies_on_both_seats(self):
        b=self.board(6420,'two_entries')
        self.assertEqual(b.objects['away']['zone'],'graveyard')
        self.assertEqual(b.pt('home'),[-1,1]);self.assertEqual(b.pt('first'),[2,2])
        self.assertEqual(b.pt('second'),[2,2])

    def test_kavu_global_trample_and_source_removal_use_real_combat(self):
        for seat in (0,1):
            b=self.board(5025,'trample_opponent',seat);self.assertEqual(b.life[seat],19)
            b=self.board(5025,'trample_after_removal',seat);self.assertEqual(b.life[1-seat],20)
            self.assertTrue(any(s['op']=='combat_damage' for s in b.steps))


if __name__=='__main__':unittest.main()
