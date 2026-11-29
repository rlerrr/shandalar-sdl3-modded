"""Focused whole-Oracle, source transition and lawful action guards."""
import copy,json,unittest
import spellcast_enchantment_animation_recipes as model
class AnimationContracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from generate_cases import registry
        cls.rows={r['name']:r for r in registry() if r['kind']!='internal'}
        cls.oracle=json.loads((model.PROFILE.parent/'oracle.json').read_bytes())['cards']
    def case(self,cid,variant):
        name=next(n for n,p in model.profiles()['sources'].items() if p['registry']['csvid']==cid);shape=model.classify(self.oracle[name],cid)
        decl=dict(family=model.FAMILY,version=2,params=shape,oracle_text=self.oracle[name]['oracle_text'],variants=[variant]);model.spec(decl,self.oracle[name])
        return model.expand(name,cid,decl,shape,[variant],self.rows,self.oracle)[0]
    def test_whole_pin_and_substantive_primary_reject_mutations(self):
        model.validate_witnesses(self.oracle,self.rows)
        for name,pin in model.profiles()['sources'].items():
            changed=copy.deepcopy(self.oracle[name]);changed['oracle_text']+=' Extra ability.'
            with self.assertRaises(ValueError):model.classify(changed)
        changed=copy.deepcopy(self.rows);changed['Hidden Spider']['handler']='card_dummy'
        with self.assertRaises(ValueError):model.validate_witnesses(self.oracle,changed)
        shape=model.classify(self.oracle['Opal Acrolith'])
        with self.assertRaises(ValueError):model.check_variants(shape,['invented_0'])
    def test_cast_trigger_is_independent_of_witness_resolution(self):
        seq=self.case(3794,'witness_countered_0')['steps']
        a=seq.index(dict(op='announce_spell',ref='witness'));b=seq.index(dict(op='cast_response',ref='counter',value=1));self.assertLess(a,b)
        self.assertIn(dict(op='resolve_response'),seq)
        self.assertIn(dict(op='assert_zone_multiplicity',player=1,zone='graveyard',index=self.rows['Seal of Fire']['csvid'],value=1),seq)
        self.assertIn(dict(op='assert_card',ref='source',property='power',value=5),seq)
        self.assertIn(dict(op='can_cast',ref='enchant_probe',value=0),seq)
        self.assertFalse(any(s['op']=='choose_target' for s in seq))
    def test_own_and_wrong_casts_do_not_animate_and_land_is_not_cast(self):
        for cid in model.SHAPES:
            seq=self.case(cid,'own_cast_0')['steps'];self.assertIn(dict(op='can_target_creature',ref='type_probe',other='source',value=0),seq)
            self.assertNotIn(dict(op='assert_card',ref='source',property='power',value=5),seq)
        seq=self.case(3942,'wrong_spell_1')['steps'];self.assertIn(dict(op='play_land',ref='witness',value=1),seq)
        self.assertNotIn(dict(op='announce_spell',ref='witness'),seq)
    def test_sentry_stack_mana_value_and_zero_sba_are_real(self):
        seq=self.case(3942,'mv4_1')['steps'];self.assertIn(dict(op='assert_card',ref='source',property='power',value=4),seq)
        case=self.case(3942,'zero_0');self.assertEqual('Memnite',next(c['name'] for c in case['setup'] if c['ref']=='witness'))
        self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='graveyard',index=3942,value=1),case['steps'])
        seq=self.case(3942,'later_mv_0')['steps'];self.assertEqual(2,sum(s['op']=='cast' and s.get('ref') in ('witness','second') for s in seq))
        self.assertIn(dict(op='assert_card',ref='source',property='power',value=2),seq)
        self.assertNotIn(dict(op='assert_card',ref='source',property='power',value=4),seq)
    def test_acrolith_zero_activation_and_second_real_cast(self):
        seq=self.case(3834,'reset_1')['steps'];a=seq.index(dict(op='activate',ref='source',value=1));b=seq.index(dict(op='cast',ref='second',value=1));self.assertLess(a,b)
        self.assertIn(dict(op='can_target_creature',ref='type_probe',other='source',value=0),seq[a:b])
        self.assertIn(dict(op='assert_card',ref='source',property='power',value=2),seq[b:])
    def test_titan_color_target_damage_and_block_protection(self):
        seq=self.case(3842,'protection_targets_0')['steps']
        for ref,val in (('green_probe',0),('white_probe',0),('type_probe',1)):self.assertIn(dict(op='can_target_creature',ref=ref,other='source',value=val),seq)
        seq=self.case(3842,'protection_damage_0')['steps'];self.assertIn(dict(op='cast',ref='sandstorm',value=1),seq)
        self.assertIn(dict(op='assert_card',ref='ally',property='damage',value=1),seq);self.assertIn(dict(op='assert_card',ref='source',property='damage',value=0),seq)
        seq=self.case(3842,'protection_block_0')['steps'];self.assertIn(dict(op='block',ref='blocker',other='source',value=0),seq)
    def test_titan_subtype_uses_actual_typed_witness_not_unknown_alias(self):
        case=self.case(3842,'typed_0');seq=case['steps'];self.assertEqual('hand',next(c['zone'] for c in case['setup'] if c['ref']=='coat'))
        self.assertIn(dict(op='cast',ref='coat',value=1),seq)
        self.assertIn(dict(op='assert_card',ref='source',property='power',value=5),seq);self.assertIn(dict(op='assert_card',ref='giant',property='power',value=4),seq)
        self.assertFalse(any(s.get('property')=='subtype_Giant' for s in seq))
    def test_reach_trample_and_same_object_age_use_real_combat(self):
        seq=self.case(3801,'reach_0')['steps'];self.assertIn(dict(op='block',ref='source',other='witness',value=1),seq)
        self.assertEqual(3,sum(s['op']=='advance_turn' for s in seq))
        seq=self.case(3795,'trample_1')['steps'];self.assertIn(dict(op='block',ref='blocker',other='source',value=1),seq)
        self.assertIn(dict(op='assert_life',player=0,value=18),seq)
        seq=self.case(3794,'fresh_attack_0')['steps'];self.assertEqual(2,sum(s['op']=='advance_turn' for s in seq));self.assertIn(dict(op='attack',ref='source',value=1),seq)
    def test_in_turn_animation_does_not_create_new_summoning_sickness(self):
        case=self.case(3942,'in_turn_animation_0');seq=case['steps']
        self.assertEqual(2,sum(s['op']=='advance_turn' for s in seq))
        witness=seq.index(dict(op='cast',ref='witness',value=1))
        self.assertEqual(2,sum(s['op']=='advance_turn' for s in seq[:witness]))
        self.assertFalse(any(s['op']=='advance_turn' for s in seq[witness:]))
        self.assertEqual(1,next(c['player'] for c in case['setup'] if c['ref']=='witness'))
        self.assertIn(dict(op='attack',ref='source',value=1),seq[witness:])
        self.assertIn(dict(op='assert_card',ref='target',property='damage',value=2),seq)
        self.assertIn(dict(op='assert_life',player=1,value=19),seq)
    def test_animation_is_not_entry_and_replay_restores_real_event(self):
        seq=self.case(3794,'entry_control_0')['steps'];self.assertNotIn(dict(op='assert_life',player=0,value=21),seq)
        seq=self.case(3801,'entry_control_0')['steps'];self.assertIn(dict(op='assert_life',player=0,value=21),seq);self.assertNotIn(dict(op='assert_life',player=0,value=22),seq)
        seq=self.case(3942,'replay_1')['steps'];self.assertEqual(1,sum(s['op']=='capture' for s in seq));self.assertEqual('assert_recorded_state',seq[-1]['op'])
        for cid in model.SHAPES:
            seq=self.case(cid,'matched_0')['steps'];self.assertFalse(any(s['op'] in ('set_counter','set_card_state','reset_death_history','transform') for s in seq))
if __name__=='__main__':unittest.main()


class RecastReferenceContract(unittest.TestCase):
    setUpClass=classmethod(AnimationContracts.setUpClass.__func__)
    case=AnimationContracts.case
    def test_actual_returned_hand_object_is_rebound_before_recast(self):
        seq=self.case(3842,'recast_0')['steps']
        returned=seq.index(dict(op='bind_hand_copy',ref='source',player=0,index=0,value=3842))
        casts=[i for i,s in enumerate(seq) if s['op']=='cast' and s.get('ref')=='source']
        self.assertEqual(2,len(casts));self.assertLess(casts[0],returned);self.assertLess(returned,casts[1])
        self.assertIn(dict(op='require_card',ref='source',property='csvid',value=3842),seq[returned:casts[1]])
        seq=self.case(3834,'reset_1')['steps']
        self.assertIn(dict(op='require_can_activate',ref='source',value=1),seq)
        self.assertNotIn(dict(op='require_can_activate',ref='source',value=0),seq)

class FollowerContracts(unittest.TestCase):
    setUpClass=classmethod(AnimationContracts.setUpClass.__func__)
    case=AnimationContracts.case
    def test_all11_whole_sources_and_real_instant_trigger(self):
        self.assertEqual(11,len(model.SHAPES));model.validate_witnesses(self.oracle,self.rows)
        case=self.case(4006,'matched_1');seq=case['steps']
        self.assertEqual('Shock',next(c['name'] for c in case['setup'] if c['ref']=='witness'))
        self.assertIn(dict(op='choose_target',ref='target',player=0),seq)
        self.assertIn(dict(op='assert_card',ref='target',property='damage',value=2),seq)
        self.assertIn(dict(op='assert_card',ref='source',property='power',value=4),seq)
    def test_archangel_flying_and_vigilance_are_actual_combat(self):
        seq=self.case(3836,'vigilance_1')['steps'];a=seq.index(dict(op='attack',ref='source',value=1));d=seq.index(dict(op='combat_damage'))
        self.assertIn(dict(op='assert_card',ref='source',property='attacking',value=1),seq[a:d])
        self.assertIn(dict(op='assert_card',ref='source',property='tapped',value=0),seq[a:d])
        self.assertIn(dict(op='block',ref='blocker',other='source',value=0),seq)
        self.assertIn(dict(op='assert_life',player=0,value=15),seq)
    def test_champion_printed_knight_first_strike_and_no_extra_treefolk(self):
        seq=self.case(4028,'first_strike_0')['steps'];fid=model.profiles()['forms']['Opal Champion']['csvid']
        self.assertIn(dict(op='assert_matching_permanents',player=0,index=fid,property='subtype_Knight',value=1),seq)
        self.assertIn(dict(op='assert_matching_permanents',player=0,index=fid,property='subtype_Treefolk',value=0),seq)
        self.assertIn(dict(op='block',ref='blocker',other='source',value=1),seq)
        self.assertIn(dict(op='assert_zone_multiplicity',player=1,zone='graveyard',index=self.rows['Centaur Courser']['csvid'],value=1),seq)
        self.assertIn(dict(op='assert_card',ref='source',property='damage',value=0),seq)
    def test_gargoyle_typed_gameplay_uses_actual_coat_and_abbey(self):
        case=self.case(3840,'typed_0');seq=case['steps']
        self.assertEqual('Abbey Gargoyles',next(c['name'] for c in case['setup'] if c['ref']=='type_ally'))
        self.assertIn(dict(op='cast',ref='coat',value=1),seq)
        self.assertIn(dict(op='assert_card',ref='source',property='power',value=3),seq)
        self.assertIn(dict(op='assert_card',ref='type_ally',property='power',value=4),seq)
        self.assertIn(dict(op='assert_card',ref='type_ally',property='toughness',value=5),seq)
        self.assertFalse(any(s.get('property')=='subtype_Gargoyle' for s in seq))
    def test_actual_flying_blocker_can_kill_bird_without_invalid_refs(self):
        seq=self.case(3939,'flying_blocked_0')['steps']
        self.assertIn(dict(op='block',ref='blocker',other='source',value=1),seq)
        self.assertIn(dict(op='assert_zone_multiplicity',player=0,zone='graveyard',index=3939,value=1),seq)
        self.assertIn(dict(op='assert_card',ref='blocker',property='damage',value=1),seq)
    def test_held_AI_action_original_still_requires_printed_legal_ability(self):
        seq=self.case(3834,'reset_1')['steps']
        self.assertIn(dict(op='require_can_activate',ref='source',value=1),seq)
        self.assertNotIn(dict(op='require_can_activate',ref='source',value=0),seq)
