"""Focused declaration, payment, lifecycle and Oracle-model boundaries."""
from copy import deepcopy
import unittest
import entry_resource_trigger_rewards_recipes as m

class EntryResources(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=m.profiles();cls.oracle={n:v['oracle']for n,v in(p['sources']|p['witnesses']).items()}
        cls.rows={n:v['registry']for n,v in(p['sources']|p['witnesses']).items()}
        cls.names={v['registry']['csvid']:n for n,v in p['sources'].items()}
    def board(self,cid,mode='own_entry',seat=0):
        b=m.Board(self.rows[self.names[cid]],seat,mode,self.rows,self.oracle);b.run();return b
    def declaration(self,cid):
        r=self.oracle[self.names[cid]];s=m.classify(r,cid)
        return dict(family=m.FAMILY,version=2,params=s,variants=m.variants(s),oracle_text=r['oracle_text'])
    def test_complete_population(self):
        self.assertEqual(len(m.EXTRA),49);m.validate_witnesses(self.oracle,self.rows)
    def test_pinned_oracle(self):
        r=deepcopy(self.oracle[self.names[m.GUARDIAN]]);r['oracle_text']=r['oracle_text'].replace('graveyard','hand')
        with self.assertRaises(ValueError):m.spec(self.declaration(m.GUARDIAN),r)
    def test_json_types_family_and_variants(self):
        cid=m.MENTOR;r=self.oracle[self.names[cid]]
        for change in({'family':'other'},{'version':2.0},{'version':True},{'params':dict(csvid=float(cid),printed_cost=r['mana_cost'])},
                      {'variants':[]},{'variants':['own_entry_0','own_entry_0']},{'variants':['decline_1']}):
            d=self.declaration(cid);d.update(change)
            with self.assertRaises(ValueError):m.spec(d,r)
    def test_changed_witness_rejected(self):
        o=deepcopy(self.oracle);o['Squire']['toughness']='9'
        with self.assertRaises(ValueError):m.validate_witnesses(o,self.rows)
    def test_source_uses_real_paid_cast_and_zero_initial_pools(self):
        for cid in m.PILOT_IDS:
            for seat in(0,1):
                b=self.board(cid,seat=seat);cut=next(i for i,s in enumerate(b.steps)if s['op']=='cast')
                self.assertEqual({(s['player'],s['color'])for s in b.steps[:cut]if s['op']=='set_mana'and s['value']==0},
                                 {(p,c)for p in(0,1)for c in range(6)})
                self.assertFalse(any(s['op']in('set_counter','set_history','set_card_property')for s in b.steps))
    def test_chorus_uses_toughness(self):
        self.assertEqual(self.board(m.CHORUS,'toughness_eight').life,[28,20])
        self.assertEqual(self.board(m.CHORUS,'opposing_entry').life,[20,20])
    def test_ankh_actual_land_and_atlas_scope(self):
        for seat in(0,1):
            b=self.board(m.ANKH,'two_entries',seat)
            self.assertEqual(b.life[seat],16)
            self.assertEqual(sum(s['op']=='play_land'for s in b.steps),1)
            self.assertTrue(any(s['op']=='activate'and s['ref']=='atlas'for s in b.steps))
        self.assertEqual(self.board(m.ANKH,'prevented').life,[20,20])
    def test_electro_actual_entrant_damage_attribution(self):
        b=self.board(m.ELECTRO,'lifelink_source');self.assertEqual(b.life,[21,20]);self.assertEqual(b.marked['away'],1)
        b=self.board(m.ELECTRO,'power_five');self.assertEqual(b.marked['away'],5)
        b=self.board(m.ELECTRO,'player_target');self.assertEqual(b.life,[20,19])
    def test_paid_optional_contrasts(self):
        for cid in(m.ELECTRO,m.MENTOR):
            self.assertFalse(self.board(cid,'no_fee').marked)
            b=self.board(cid,'decline');self.assertFalse(any(s['op']=='choose_trigger_source'for s in b.steps))
            self.assertNotIn('decline_1',m.variants(dict(csvid=cid)))
    def test_mentor_power_boundary_and_tokens(self):
        b=self.board(m.MENTOR,'power_three');self.assertEqual(b.objects['library0_0']['zone'],'library')
        b=self.board(m.MENTOR,'token_entry');self.assertEqual(b.objects['library0_0']['zone'],'hand')
        self.assertTrue(any(s['op']=='bind_permanent_copy'for s in b.steps))
    def test_carnival_preserves_generated_mana_and_really_spends_it(self):
        for seat in(0,1):
            b=self.board(m.CARNIVAL,'two_entries',seat);self.assertEqual(b.life[seat],18);self.assertEqual(b.mana[seat][1],2)
            b=self.board(m.CARNIVAL,'spend_black',seat);self.assertEqual(b.mana[seat],m.ZERO)
            self.assertEqual(b.objects['away']['zone'],'graveyard')
            self.assertTrue(any(s['op']=='cast'and s['ref']=='murder'for s in b.steps))
    def test_suture_life_loss_ignores_prevention(self):
        b=self.board(m.SUTURE,'loss_unprevented');self.assertEqual(b.life,[20,19])
        self.assertEqual(b.objects['first']['player'],1)
    def test_murasa_real_ally_count_and_both_creature_targets(self):
        b=self.board(m.MURASA,'two_entries');self.assertEqual(b.marked['away'],9);self.assertEqual(b.objects['away']['zone'],'graveyard')
        b=self.board(m.MURASA,'own_target');self.assertEqual(b.marked['own_victim'],5)
        b=self.board(m.MURASA,'nonmatching');self.assertEqual(b.marked['away'],2)
    def test_guardian_checks_both_name_zones_and_tokens(self):
        for mode in('same_battlefield','same_graveyard','token_entry'):
            self.assertEqual(self.board(m.GUARDIAN,mode).objects['library0_0']['zone'],'library')
        self.assertEqual(self.board(m.GUARDIAN,'foreign_graveyard').objects['library0_0']['zone'],'hand')
    def test_capture_precedes_replay_and_done_schema_is_exact(self):
        for cid in m.PILOT_IDS:
            b=self.board(cid,'replay');ops=[s['op']for s in b.steps]
            self.assertLess(ops.index('capture'),ops.index('record_state'))
            self.assertLess(ops.index('restore'),ops.index('assert_recorded_state'))
            self.assertEqual(ops.count('restore'),1)
            self.assertTrue(all(set(s)=={'op','player'}for s in b.steps if s['op']=='choose_done_target'))

class FollowerRules(EntryResources):
    # Keep inherited pilot checks in the original class only.
    def test_maga_actual_x_and_entry_counters(self):
        for seat in(0,1):
            b=self.board(m.MAGA,'x_one',seat);self.assertEqual(b.life[1-seat],19)
            self.assertTrue(any(s['op']=='choose_x'and s['value']==1 for s in b.steps))
            self.assertTrue(any(s['op']=='assert_counter'and s['ref']=='source'and s['value']==1 for s in b.steps))
    def test_malfegor_counts_all_actual_discards(self):
        for seat in(0,1):
            b=self.board(m.MALFEGOR,'two_cards',seat)
            self.assertEqual([b.objects[r]['zone']for r in('pitch0','pitch1','away','sac2')],['graveyard']*4)
    def test_atarka_divides_five_and_no_enemy_target_is_legal(self):
        b=self.board(m.ATARKA,'split');self.assertEqual([b.marked[r]for r in('away','other_target')],[3,2])
        b=self.board(m.ATARKA,'no_targets');self.assertFalse(any(s['op']=='choose_target'for s in b.steps))
    def test_linvala_independent_comparisons_and_token(self):
        for mode,life,token in(('entry',22,True),('life_only',22,False),('creatures_only',20,True),('tie',20,False)):
            b=self.board(m.LINVALA,mode);self.assertEqual(b.life[0],life);self.assertEqual('angel'in b.objects,token)
    def test_demonlord_independent_library_and_damage(self):
        b=self.board(m.BELZENLOK,'repeat');self.assertEqual(b.life[0],18)
        self.assertEqual([b.objects[f'library0_{i}']['zone']for i in range(4)],['exile','hand','exile','hand'])
    def test_torgaar_real_cost_sacrifices_and_half_starting_life(self):
        b=self.board(m.TORGAAR,'sac_two');self.assertEqual(b.life,[20,10])
        self.assertEqual([b.objects[r]['zone']for r in('home','fuel2')],['graveyard']*2)
        self.assertEqual(len([s for s in b.steps if s['op']=='choose_target']),2)
    def test_azor_real_paid_attack_and_once_next_turn_permission(self):
        b=self.board(m.AZOR,'attack_paid');self.assertEqual(b.life,[22,14])
        self.assertEqual(sum(o['player']==0 and o['zone']=='hand'and r.startswith('library')for r,o in b.objects.items()),2)
        b=self.board(m.AZOR,'next_turn_lock');self.assertEqual(b.objects['foe_spell']['name'],'Divination')
        self.assertTrue(any(s['op']=='cast'and s['ref']=='foe_spell'and s['value']==0 for s in b.steps))
        self.assertFalse(any(s['op']in('can_cast','require_can_cast')for s in b.steps))
    def test_passive_combat_and_haste_expiry_have_real_actions(self):
        b=self.board(m.CAO,'horsemanship_blocker');self.assertTrue(any(s['op']=='block'and s['value']==1 for s in b.steps))
        b=self.board(m.HARVEST,'trample');self.assertEqual(b.life[1],16)
        b=self.board(m.TEMPEST,'expiry');queries=[(s['ref'],s['value'])for s in b.steps if s['op']=='can_activate']
        self.assertEqual(queries,[('grant',1),('foreign_grant',0),('foreign_grant',1)])
        self.assertTrue(any(s['op']=='cast'and s['ref']=='untapper'for s in b.steps))
        self.assertTrue(any(s['op']=='cast'and s['ref']=='steal'for s in b.steps))
        self.assertEqual(b.objects['first']['player'],1)
        self.assertEqual(b.objects['untapper']['player'],1)
        initial_query=next(i for i,s in enumerate(b.steps)if s['op']=='can_activate'and s['ref']=='grant')
        attack=next(i for i,s in enumerate(b.steps)if s['op']=='begin_attackers')
        self.assertLess(initial_query,attack)
        self.assertFalse(any(s['op']=='assert_card'and s.get('ref')=='first'and s.get('property')=='sick'for s in b.steps[:attack]))
        pools=[[0]*6 for _ in(0,1)]
        for s in b.steps:
            if s['op']in('set_mana','assert_mana'):pools[s['player']][s['color']]=s['value']
            elif s['op']=='untap_step':self.assertEqual(pools,[[0]*6,[0]*6])
        b=self.board(m.LAIR,'opposing_entry');self.assertEqual(b.objects['library1_0']['zone'],'hand')
        b=self.board(m.ZOZU,'prevented');self.assertEqual(b.life,[20,20])
    def test_belzenlok_real_informational_acknowledgements(self):
        for p in(0,1):
            for mode,entries in(('entry',1),('repeat',2),('replay',2),('countered',0),('unfunded',0)):
                b=self.board(m.BELZENLOK,mode,p)
                a=[(s['player'],s['value'])for s in b.steps if s['op']=='choose_zone']
                self.assertEqual(a,[(who,-1)for _ in range(entries)for who in(p,1-p)])
                self.assertFalse(any(s['op']=='choose_optional_zone'for s in b.steps))
                if entries:self.assertTrue(any(s['op']=='assert_forced_zone_choices'and s['value']==0 for s in b.steps))
    def test_tishana_maximum_control_has_only_relevant_board_and_bounded_work(self):
        b=self.board(m.TISHANA,'no_maximum',1)
        self.assertNotIn('home',b.objects);self.assertNotIn('away',b.objects)
        self.assertEqual(sum(o['zone']=='hand'and o['player']==1 for o in b.objects.values()),9)
        ix=next(i for i,s in enumerate(b.steps)if s['op']=='ai_turns')
        self.assertEqual(b.steps[ix-1],dict(op='set_budget',value=1000000))
        self.assertTrue(any(s['op']=='assert_zone_multiplicity'and s.get('zone')=='hand'and s.get('value')==8 for s in b.steps[ix+1:]))
    def test_whole_menace_declaration_and_real_zero_damage_cost(self):
        b=self.board(m.FEROCIDON,'menace_one')
        self.assertTrue(any(s['op']=='block'and s['value']==1 for s in b.steps))
        ix=next(i for i,s in enumerate(b.steps)if s['op']=='advance_combat')
        self.assertEqual(b.steps[ix+1],dict(op='assert_card',ref='blocker',property='blocking_count',value=0))
        self.assertEqual(b.life,[19,17])
        b=self.board(m.FEROCIDON,'menace_two')
        self.assertTrue(any(s['op']=='cast'and s['ref']=='reduce'for s in b.steps));self.assertEqual(b.power('source'),-2)
        self.assertEqual(sum(s['op']=='block'and s['value']==1 for s in b.steps),2);self.assertEqual(b.life,[19,20])
    def test_actual_discard_and_life_gain_input_modes(self):
        b=self.board(m.MALFEGOR,'two_cards',0)
        self.assertEqual(len([s for s in b.steps if s['op']=='choose_zone_card']),2)
        b=self.board(m.DIRE,'both_colors',0)
        self.assertEqual([s['value']for s in b.steps if s['op']=='choose_player'],[1,0])
        b=self.board(m.FEROCIDON,'own_gain_denied',0)
        self.assertEqual([s['value']for s in b.steps if s['op']=='choose_dialog'],[1]);self.assertEqual(b.life[0],19)
        b=self.board(m.FLASH,'prevented');self.assertEqual(b.marked.get('first'),0)

# Reuse convenience methods without duplicating the inherited 15 test methods.
for _name in tuple(EntryResources.__dict__):
    if _name.startswith('test_'):setattr(FollowerRules,_name,None)

if __name__=='__main__':unittest.main()
