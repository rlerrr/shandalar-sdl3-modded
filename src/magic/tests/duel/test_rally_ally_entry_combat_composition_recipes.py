"""Standalone discovery guards with only local profile and production helpers."""
from pathlib import Path
import json,copy,sys,unittest
S=Path(__file__).resolve().parent;ROOT=next(p for p in S.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(S),str(ROOT/'src/magic/tests/duel')]
import rally_ally_entry_combat_composition_recipes as m
class Guards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from generate_cases import registry
        cls.rows={r['name']:r for r in registry()if r['kind']!='internal'};cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];cls.cases=[]
        for cid in m.MODES:
            name=next(n for n,x in cls.rows.items()if x['csvid']==cid);s=m.classify(cls.oracle[name],cid);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=cls.oracle[name]['oracle_text'],variants=m.variants(s));cls.cases+=m.expand(name,cid,d,s,d['variants'],cls.rows,cls.oracle)
    def test_whole_seven_primary_records(self):m.validate_witnesses(self.oracle,self.rows);self.assertEqual(len(self.cases),284)
    def test_mutated_source_rejected(self):
        for n,x in m.profiles()['sources'].items():
            r=copy.deepcopy(x['oracle']);r['oracle_text']+=' Flying'
            with self.assertRaises(ValueError):m.classify(r,x['registry']['csvid'])
    def test_actual_legal_main_source_and_ally_casts(self):
        for c in self.cases:
            owner=next(x['player']for x in c['setup']if x['ref']=='source');self.assertEqual(c['steps'][0],dict(op='turn',player=owner,value=0));self.assertTrue(any(x['op']=='cast'and x['ref']=='source'and x['value']==(0 if 'short_fee'in c['name']else 1)for x in c['steps']))
    def test_no_constructed_tokens_or_fake_trigger_history(self):
        for c in self.cases:self.assertFalse(any(x.get('state')or x['name']=='Plant'for x in c['setup']));self.assertFalse(any(x['op']in ('set_tapped','set_counter','set_trap','set_power','set_keyword')for x in c['steps']))
    def test_fresh_paid_haste_attacks(self):
        s=next(c['steps']for c in self.cases if c['card']=='Chasm Guide');self.assertLess(next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='ally'),next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='source'));self.assertEqual([x['ref']for x in s if x['op']=='attack'],['source','ally'])
    def test_real_single_blocker_menace(self):self.assertTrue(any(x['op']=='block'and x['value']==0 for c in self.cases if c['card']=='Firemantle Mage'for x in c['steps']))
    def test_actual_optional_trigger_and_paid_plant(self):
        s=next(c['steps']for c in self.cases if c['card']=='Grovetender Druids');self.assertTrue(any(x['op']=='choose_trigger'for x in s));self.assertTrue(any(x['op']=='bind_permanent'and x['ref']=='plant'and x['value']==18803 for x in s));self.assertTrue(any(x['op']=='assert_mana'and x['color']==0 and x['value']==1 for x in s))
    def test_honest_native_token_identity_and_primary_clause(self):
        t=m.profiles()['native_tokens']['Plant'];self.assertNotIn('oracle',t);self.assertEqual(t['producer_oracle'],self.oracle['Grovetender Druids']);self.assertEqual(t['expected'],m.PLANT)
    def test_paid_indestructible_and_opposing_tap(self):
        self.assertTrue(any(x['op']=='cast'and x['ref']=='destroy'for c in self.cases if c['card']=='Hero of Goma Fada'for x in c['steps']));self.assertTrue(any(x['op']=='choose_target'and x['ref']=='enemy'for c in self.cases if c['card']=='Kor Entanglers'for x in c['steps']))
    def test_complete_combat_and_double_damage(self):
        for c in self.cases:
            ops=[x['op']for x in c['steps']]
            if 'combat_damage'in ops:self.assertLess(ops.index('advance_combat'),ops.index('combat_damage'));self.assertLess(ops.index('combat_damage'),ops.index('end_combat'))
        s=next(c['steps']for c in self.cases if c['card']=='Resolute Blademaster');self.assertTrue(any(x['op']=='assert_life'and x['value']==16 for x in s))
    def test_pump_is_current_team_and_all_choices_consumed(self):
        s=next(c['steps']for c in self.cases if c['card']=='Tajuru Beastmaster');self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='ally'and x.get('property')=='power'and x['value']==3 for x in s))
        for c in self.cases:self.assertEqual(c['steps'][-1],dict(op='assert_unused_choices',value=0))
    def case(self,c,mode,p=0):return next(x for x in self.cases if x['name']==m.label(c,mode,p))
    def test_real_other_ally_and_changeling_entries(self):
        for cid in m.MODES:
            for mode,n in [('own_ally','Stonework Puma'),('changeling','Amoeboid Changeling')]:
                c=self.case(cid,mode);self.assertTrue(any(x['ref']=='entry0'and x['name']==n and x['zone']=='hand'for x in c['setup']));self.assertTrue(any(x['op']=='cast'and x['ref']=='entry0'for x in c['steps']))
    def test_late_recipient_and_snapshot_pump(self):
        c=self.case(m.PUMP,'own_ally');self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='entry0'and x.get('property')=='power'and x['value']==3 for x in c['steps']));self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='ally'and x.get('property')=='power'and x['value']==4 for x in c['steps']))
        c=self.case(m.PUMP,'nonally_late');self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='entry0'and x.get('property')=='power'and x['value']==2 for x in c['steps']))
    def test_actual_repeated_token_creation_not_setup(self):
        c=self.case(m.GROVE,'repeat');self.assertEqual(sum(x['op']=='bind_permanent_copy'for x in c['steps']),2);self.assertFalse(any(x['name']=='Plant'for x in c['setup']));self.assertTrue(any(x['op']=='assert_zone_multiplicity'and x['index']==18803 and x['value']==3 for x in c['steps']))
    def test_optional_trigger_pass_and_fee_cancel_are_distinct(self):
        s=self.case(m.GROVE,'decline')['steps'];self.assertTrue(any(x['op']=='choose_priority'and x['value']==-2 for x in s));self.assertFalse(any(x['op']=='choose_trigger'for x in s))
        s=self.case(m.GROVE,'cancel_fee')['steps'];self.assertTrue(any(x['op']=='choose_trigger'for x in s));self.assertTrue(any(x['op']=='choose_cancel_mana'for x in s));self.assertNotIn('decline_1',m.variants(dict(csvid=m.GROVE)))
    def test_real_source_bounce_and_persistent_resolved_gift(self):
        for cid in (m.HASTE,m.MENACE,m.HERO,m.DOUBLE,m.PUMP,m.TAP):
            c=self.case(cid,'source_departed');self.assertTrue(any(x['name']=='Eye of Nowhere'for x in c['setup']));self.assertTrue(any(x['op']=='bind_hand'and x['ref']=='source'for x in c['steps']))
    def test_actual_cleanup_and_untap_history(self):
        for cid,mode in [(m.HASTE,'cleanup_boundary'),(m.MENACE,'expires'),(m.HERO,'expires'),(m.TAP,'untap'),(m.DOUBLE,'expires'),(m.PUMP,'expires')]:self.assertTrue(any(x['op']=='advance_scheduled_turn'for x in self.case(cid,mode)['steps']))
    def test_actual_extra_haste_to_expose_new_recipients(self):
        for cid in (m.MENACE,m.DOUBLE):
            for mode in ('own_ally','changeling'):
                c=self.case(cid,mode);self.assertTrue(any(x['name']=='Expedite'for x in c['setup']));self.assertTrue(any(x['op']=='cast'and x['ref']=='haste_spell'for x in c['steps']));self.assertTrue(any(x['op']=='attack'and x['ref']=='entry0'for x in c['steps']))
    def test_real_human_pair_allocation_inputs(self):
        s=self.case(m.MENACE,'pair')['steps'];self.assertEqual([x['ref']for x in s if x['op']=='choose_target'],['enemy','second']);self.assertEqual(sum(x['op']=='block'for x in s),2)
    def test_empty_and_typed_opposing_tap(self):
        c=self.case(m.TAP,'empty');self.assertFalse(any(x['ref']=='enemy'for x in c['setup']));self.assertFalse(any(x['op']=='choose_target'for x in c['steps']))
        c=self.case(m.TAP,'repeat');self.assertTrue(any(x['op']=='cast'and x['ref']=='ready'for x in c['steps']))
    def test_replay_reexecutes_actual_paid_source(self):
        for cid in m.MODES:
            s=self.case(cid,'replay')['steps'];i=next(i for i,x in enumerate(s)if x['op']=='capture');self.assertEqual(sum(x['op']=='cast'and x['ref']=='source'for x in s[i:]),2);self.assertTrue(any(x['op']=='assert_recorded_state'for x in s))
    def test_all_successful_creature_casts_match_actual_active_seat(self):
        for c in self.cases:
            active=None;controllers={x['ref']:x['player']for x in c['setup']}
            for x in c['steps']:
                if x['op']=='turn':active=x['player']
                if x['op']=='cast'and x['value']==1 and x['ref']in ('source','ally','entry0','entry1','late'):self.assertEqual(active,controllers[x['ref']])
    def test_late_haste_negative_has_no_intrinsic_or_spell_haste(self):
        for owner in (0,1):
            c=self.case(m.HASTE,'nonally_late',owner)
            self.assertEqual(next(x['name']for x in c['setup']if x['ref']=='entry0'),'Grizzly Bears')
            self.assertNotIn('Haste',self.oracle['Grizzly Bears']['keywords'])
            self.assertFalse(any(x['name']=='Expedite'for x in c['setup']))
            self.assertFalse(any(x['op']=='advance_scheduled_turn'for x in c['steps']))
            self.assertTrue(any(x['op']=='attack'and x['ref']=='entry0'and x['value']==0 for x in c['steps']))
        for cid in (m.MENACE,m.DOUBLE):
            self.assertEqual(next(x['name']for x in self.case(cid,'nonally_late')['setup']if x['ref']=='entry0'),'Goblin Chariot')
    def test_five_exact_released_followers(self):
        self.assertEqual(set(m.FOLLOWERS),{15359,15364,15370,15391,15460})
        self.assertEqual(sum(c['card']in ("Kor Bladewhirl","Lantern Scout","Makindi Patrol","Ondu Champion","Tajuru Warcaller")for c in self.cases),120)
    def test_first_strike_actual_equal_blocker_and_expiry(self):
        c=self.case(m.FIRST,'team_first_strike');self.assertEqual(next(x['name']for x in c['setup']if x['ref']=='enemy'),'Grizzly Bears')
        self.assertTrue(any(x['op']=='block'and x['value']==1 for x in c['steps']))
        self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='ally'and x.get('property')=='damage'and x['value']==0 for x in c['steps']))
        self.assertTrue(any(x['op']=='advance_scheduled_turn'for x in self.case(m.FIRST,'expires')['steps']))
    def test_lifelink_uses_damage_and_actual_paid_fog(self):
        for owner in (0,1):
            c=self.case(m.LIFE,'team_lifelink',owner);self.assertTrue(any(x['op']=='assert_life'and x['player']==owner and x['value']==22 for x in c['steps']))
            c=self.case(m.LIFE,'prevented',owner);self.assertTrue(any(x['op']=='cast'and x['ref']=='fog'and x['value']==1 for x in c['steps']));self.assertFalse(any(x['op']=='assert_life'and x['player']==owner and x['value']>20 for x in c['steps']))
    def test_vigilance_attack_then_actual_opponent_attack_block(self):
        c=self.case(m.VIGILANCE,'attack_then_block');s=c['steps'];self.assertEqual(sum(x['op']=='combat_damage'for x in s),2)
        self.assertTrue(any(x['op']=='block'and x['ref']=='ally'and x['other']=='enemy'and x['value']==1 for x in s));self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='ally'and x.get('property')=='tapped'and x['value']==0 for x in s))
    def test_trample_real_lethal_single_blocker_and_spill(self):
        c=self.case(m.TRAMPLE,'team_trample');self.assertEqual(next(x['name']for x in c['setup']if x['ref']=='enemy'),'Elvish Mystic');self.assertTrue(any(x['op']=='assert_life'and x['player']==1 and x['value']==19 for x in c['steps']))
        self.assertTrue(any(x['op']=='assert_zone_multiplicity'and x['zone']=='graveyard' and x['index']==self.rows['Elvish Mystic']['csvid']and x['value']==1 for x in c['steps']))
    def test_true_two_point_temporary_pump_stacks_and_expires(self):
        c=self.case(m.BIGPUMP,'repeat');self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='ally'and x.get('property')=='power'and x['value']==8 for x in c['steps']))
        c=self.case(m.BIGPUMP,'expires');self.assertTrue(any(x['op']=='advance_scheduled_turn'for x in c['steps']));self.assertFalse(any(x['op']=='assert_counter'for x in c['steps']))
if __name__=='__main__':unittest.main()

