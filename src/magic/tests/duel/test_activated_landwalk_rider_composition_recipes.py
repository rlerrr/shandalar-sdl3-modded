"""Ordinary local-profile discovery guards; no injected test globals."""
from pathlib import Path
import copy,json,sys,unittest
H=Path(__file__).resolve().parent;ROOT=next(p for p in H.parents if(p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(H),str(ROOT/'src/magic/tests/duel')]
import activated_landwalk_rider_composition_recipes as m
class Guards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from generate_cases import registry
        cls.rows={r['name']:r for r in registry()if r['kind']!='internal'};cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];cls.cases={}
        for cid,mode,p in m.CONTROL:
            n=next(n for n,r in cls.rows.items()if r['csvid']==cid);s=m.classify(cls.oracle[n],cid);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=cls.oracle[n]['oracle_text'],variants=[f'{mode}_{p}']);cls.cases[cid]=m.expand(n,cid,d,s,d['variants'],cls.rows,cls.oracle)[0]
    def test_seven_whole_primary_controls(self):
        m.validate_witnesses(self.oracle,self.rows);self.assertEqual(len(self.cases),7);self.assertEqual(len(m.profiles()['sources']),8);self.assertEqual(len({cid for cid,mode,p in m.CONTROL}),7)
    def test_whole_record_mutations_rejected(self):
        for n,pin in m.profiles()['sources'].items():
            for field in('oracle_text','mana_cost','power','toughness','type_line'):
                r=copy.deepcopy(pin['oracle']);r[field]+=' changed'
                with self.assertRaises(ValueError):m.classify(r,pin['registry']['csvid'])
    def test_intrinsic_dwarf_and_true_snow_witnesses(self):
        self.assertEqual(self.oracle['Dwarven Trader']['type_line'],'Creature — Dwarf');self.assertEqual(self.oracle['Dwarven Trader']['mana_cost'],'{R}');self.assertEqual(self.oracle['Dwarven Trader']['oracle_text'],'');self.assertEqual(self.oracle['Snow-Covered Forest']['type_line'],'Basic Snow Land — Forest')
        o=copy.deepcopy(self.oracle);o['Snow-Covered Forest']['type_line']='Basic Land — Forest'
        with self.assertRaises(ValueError):m.validate_witnesses(o,self.rows)
    def test_paid_casts_on_actual_own_main_and_maturity(self):
        for c in self.cases.values():
            setup={x['ref']:x for x in c['setup']};active=None;first=None
            for i,x in enumerate(c['steps']):
                if x['op']=='turn':active=x['player']
                if x['op']=='advance_scheduled_turn':active=x['value']
                if x['op']=='cast':self.assertEqual(setup[x['ref']]['player'],active)
                if x['op']=='activate'and first is None:first=i
            self.assertEqual(sum(x['op']=='advance_scheduled_turn'for x in c['steps'][:first]),2)
            self.assertFalse(any(x['op']=='can_cast'for x in c['steps']))
    def test_activation_fees_exact_pips_not_overfunded(self):
        for cid,fee in((m.MERFOLK,(0,0,1,0,0,0)),(m.IVY,(0,0,0,0,0,0)),(m.PONY,(1,0,0,0,1,0)),(m.HAG,(0,0,0,4,0,0)),(m.VELDRANE,(1,2,0,0,0,0)),(m.SLUG,(5,0,0,0,0,0)),(m.GUIDES,(2,0,0,0,1,0))):
            s=self.cases[cid]['steps'];i=next(i for i,x in enumerate(s)if x['op']=='activate');pool=[next(x['value']for x in reversed(s[:i])if x['op']=='set_mana'and x['player']==next(y['player']for y in self.cases[cid]['setup']if y['ref']=='source')and x['color']==color)for color in range(6)];self.assertEqual(pool,list(fee))
    def test_self_effects_have_no_unoffered_target(self):
        for cid in(m.MERFOLK,m.VELDRANE,m.SLUG):self.assertFalse(any(x['op']=='choose_target'for x in self.cases[cid]['steps']))
    def test_real_targeted_tap_actions(self):
        for cid in(m.IVY,m.PONY,m.HAG,m.GUIDES):
            c=self.cases[cid];s=c['steps'];self.assertEqual(sum(x['op']=='choose_target'and x['ref']=='ally'for x in s),1);self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='tapped'and x['value']==1 for x in s));self.assertTrue(any(x['op']=='cast'and x['ref']=='ally'for x in s))
        self.assertEqual(next(x['name']for x in self.cases[m.PONY]['setup']if x['ref']=='ally'),'Dwarven Trader')
    def test_hag_actual_named_grant_not_internal_mode(self):
        s=self.cases[m.HAG]['steps'];self.assertTrue(any(x['op']=='choose_activation_mode'and x['mode_label']=='Grant Forestwalk'and x['fallback_color']==3 and x['allow_auto_nonmana']is False for x in s));self.assertTrue(any(x['op']=='require_activation_mode'and x['value']==1 for x in s));self.assertFalse(any(x['op']=='assert_card'and x.get('property')=='info_slot'for x in s));self.assertIn('loses forestwalk',self.oracle['Scarwood Hag']['oracle_text'])
    def test_veldrane_true_negative_modifier_and_cleanup(self):
        c=self.cases[m.VELDRANE];s=c['steps'];i=next(i for i,x in enumerate(s)if x['op']=='activate');j=next(i for i,x in enumerate(s)if x['op']=='cleanup');self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='power'and x['value']==2 for x in s[i:j]));self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='toughness'and x['value']==5 for x in s[i:j]));self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='power'and x['value']==5 for x in s[j:]));self.assertTrue(any(x['op']=='assert_life'and x['player']==0 and x['value']==18 for x in s[i:]))
    def test_slug_no_immediate_grant_real_later_combat(self):
        s=self.cases[m.SLUG]['steps'];self.assertEqual([x['value']for x in s if x['op']=='block'],[1,0]);self.assertEqual(sum(x['op']=='combat_damage'for x in s),2);i=next(i for i,x in enumerate(s)if x['op']=='upkeep_step');self.assertLess(next(j for j,x in enumerate(s)if x['op']=='combat_damage'),i);self.assertTrue(any(x['op']=='assert_life'and x['player']==1 and x['value']==19 for x in s[i:]))
    def test_slug_next_own_not_opposing_upkeep_and_actual_menu(self):
        s=self.cases[m.SLUG]['steps'];self.assertEqual([x['player']for x in s if x['op']=='upkeep_step'],[1,0]);choices=[(i,x)for i,x in enumerate(s)if x['op']=='choose_dialog'];self.assertEqual(len(choices),1);i,x=choices[0];self.assertEqual(x,dict(op='choose_dialog',player=0,value=2));self.assertEqual(s[i+1],dict(op='upkeep_step',player=0));self.assertFalse(any(x['op']=='choose_color'for x in s))
    def test_prepared_upkeep_and_zero_pools(self):
        s=self.cases[m.SLUG]['steps']
        for i,x in enumerate(s):
            if x['op']!='upkeep_step':continue
            last=next(y for y in reversed(s[:i])if y['op']in('untap_step','turn'));self.assertEqual(last['op'],'untap_step')
            for p in(0,1):
                for color in range(6):self.assertEqual(next(y['value']for y in reversed(s[:i])if y['op']=='set_mana'and y['player']==p and y['color']==color),0)
    def test_guides_real_color_choice_and_owner_hand_return(self):
        c=self.cases[m.GUIDES];s=c['steps'];self.assertEqual([x for x in s if x['op']=='choose_color'],[dict(op='choose_color',player=1,value=3)]);self.assertEqual(next(x['name']for x in c['setup']if x['ref']=='land'),'Snow-Covered Forest');i=max(i for i,x in enumerate(s)if x['op']=='advance_scheduled_turn');self.assertTrue(any(x['op']=='bind_hand'and x['ref']=='ally'and x['player']==1 and x['value']==self.rows['Grizzly Bears']['csvid']for x in s[i:]));self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='ally'and x.get('property')=='in_hand'and x['value']==1 for x in s[i:]))
    def test_guides_any_land_type_kept_and_nonbasic_intent_held(self):
        r=self.oracle['Barbarian Guides'];self.assertIn('Choose a land type.',r['oracle_text']);self.assertNotIn('Choose a basic land type.',r['oracle_text']);self.assertIn('any_land_type',m.classify(r,m.GUIDES)['mechanism']);self.assertTrue(any('nonbasic'in x and'Desert'in x for x in m.GAPS[m.GUIDES]));r=copy.deepcopy(r);r['oracle_text']=r['oracle_text'].replace('Choose a land type.','Choose a basic land type.')
        with self.assertRaises(ValueError):m.classify(r,m.GUIDES)
    def test_no_fabricated_state_and_consumed_actual_choices(self):
        for c in self.cases.values():
            ops={x['op']for x in c['steps']};self.assertFalse(ops&{'set_counter','set_keyword','set_tapped','set_damage','reset_death_history'});self.assertFalse(any(x.get('state')for x in c['setup']));self.assertEqual(c['steps'][-1],dict(op='assert_unused_choices',value=0))
    def test_local_profile_and_distinct_valid_declarations(self):
        self.assertTrue(m.PROFILE.is_relative_to(H));r=self.oracle['Giant Slug'];shape=m.classify(r,m.SLUG);d=dict(family=m.FAMILY,version=2,params=shape,oracle_text=r['oracle_text'],variants=['fake_immediate_forestwalk_0'])
        with self.assertRaises(ValueError):m.spec(d,r)
class MatrixGuards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from generate_cases import registry
        cls.rows={r['name']:r for r in registry()if r['kind']!='internal'};cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];cls.cases={}
        for cid in m.PILOT_IDS:
            n=next(n for n,r in cls.rows.items()if r['csvid']==cid);s=m.classify(cls.oracle[n],cid);v=m.variants(s);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=cls.oracle[n]['oracle_text'],variants=v)
            for c in m.expand(n,cid,d,s,v,cls.rows,cls.oracle):cls.cases[c['name']]=c
    def case(self,cid,mode,p=0):return self.cases[m.label(cid,mode,p)]
    def test_full_distinct_both_seat_matrix(self):
        self.assertEqual(len(self.cases),sum(len(m.MODES[c])*2 for c in m.PILOT_IDS))
        for cid in m.PILOT_IDS:
            modes=m.MODES[cid]
            for mode in modes:
                for p in(0,1):self.assertIn(m.label(cid,mode,p),self.cases)
    def test_all_creature_casts_are_actual_own_main(self):
        for c in self.cases.values():
            setup={x['ref']:x for x in c['setup']};active=None;captured=None
            for x in c['steps']:
                if x['op']=='turn':active=x['player']
                if x['op']=='advance_scheduled_turn':active=x['value']
                if x['op']=='capture':captured=active
                if x['op']=='restore':active=captured
                if x['op']=='cast'and'Creature'in self.oracle[setup[x['ref']]['name']]['type_line']:self.assertEqual(setup[x['ref']]['player'],active,c['name'])
    def test_fresh_tap_rejected_no_unoffered_selector(self):
        for cid in(m.IVY,m.PONY,m.HAG,m.GUIDES):
            c=self.case(cid,'fresh');s=c['steps'];self.assertTrue(any(x['op']=='require_can_activate'and x['value']==0 for x in s));self.assertFalse(any(x['op']in('choose_target','choose_activation_mode','choose_color')for x in s));self.assertEqual(sum(x['op']=='advance_scheduled_turn'for x in s),0)
        for cid in(m.MERFOLK,m.VELDRANE,m.SLUG):self.assertTrue(any(x['op']=='activate'and x['value']==1 for x in self.case(cid,'fresh')['steps']))
    def test_real_free_hag_removal_and_multiple_walks(self):
        for mode,blocked in(('remove_intrinsic',1),('remove_granted',1),('remove_preserve_swamp',0)):
            c=self.case(m.HAG,mode);s=c['steps'];self.assertTrue(any(x['op']=='choose_activation_mode'and x['mode_label']=='Remove forestwalk'for x in s));self.assertTrue(any(x['op']=='block'and x['value']==blocked for x in s))
            if mode!='remove_intrinsic':self.assertEqual(sum(x['op']=='activate'for x in s),2);self.assertTrue(any(x['op']=='cast'and x['ref']=='twiddle0'for x in s))
        self.assertEqual([x['value']for x in self.case(m.HAG,'remove_expiry')['steps']if x['op']=='block'],[1,0])
    def test_veldrane_signed_repeated_power_not_counters(self):
        c=self.case(m.VELDRANE,'repeat_negative');s=c['steps'];self.assertEqual(sum(x['op']=='activate'for x in s),2);self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='power'and x['value']==-1 for x in s));self.assertTrue(any(x['op']=='assert_life'and x['player']==1 and x['value']==20 for x in s));self.assertFalse(any(x['op']=='assert_counter'for x in s))
    def test_slug_all_five_actual_delayed_choices(self):
        mapping=[('slug_swamp',0),('slug_island',1),('next_own_upkeep',2),('slug_mountain',3),('slug_plains',4)]
        for mode,choice in mapping:
            for p in(0,1):
                s=self.case(m.SLUG,mode,p)['steps'];self.assertEqual([x['value']for x in s if x['op']=='choose_dialog'],[choice]);self.assertEqual([x['player']for x in s if x['op']=='upkeep_step'][-2:],[1-p,p]);self.assertFalse(any(x['op']=='choose_color'for x in s))
        s=self.case(m.SLUG,'two_payments')['steps'];self.assertEqual(sum(x['op']=='activate'for x in s),2);self.assertEqual([x['value']for x in s if x['op']=='choose_dialog'],[2,2])
    def test_guides_five_snow_choices_hold_any_nonbasic(self):
        mapping=[('snow_swamp',1),('snow_island',2),('snow_forest_owner_return',3),('snow_mountain',4),('snow_plains',5)]
        for mode,color in mapping:
            for p in(0,1):
                c=self.case(m.GUIDES,mode,p);self.assertEqual([x['value']for x in c['steps']if x['op']=='choose_color'],[color]);self.assertTrue(next(x['name']for x in c['setup']if x['ref']=='land').startswith('Snow-Covered '))
        self.assertIn('Choose a land type.',self.oracle['Barbarian Guides']['oracle_text']);self.assertTrue(any('Desert'in x for x in m.MATRIX_GAPS));self.assertFalse(any(x['op']in('set_counter','set_keyword')for c in self.cases.values()for x in c['steps']))
    def test_source_exit_and_nonattacking_other_end_return(self):
        for mode in('source_left','no_attack_return','opponent_end'):
            c=self.case(m.GUIDES,mode);s=c['steps'];self.assertTrue(any(x['op']=='bind_hand'and x['ref']=='ally'and x['player']==0 for x in s))
            if mode=='source_left':self.assertTrue(any(x['op']=='cast'and x['ref']=='kill_source'for x in s));self.assertTrue(any(x['op']=='assert_zone_multiplicity'and x['zone']=='graveyard'and x['index']==m.GUIDES and x['value']==1 for x in s))
            else:self.assertFalse(any(x['op']=='attack'for x in s))
    def test_block_completion_before_actual_grant(self):
        for cid in(m.MERFOLK,m.IVY,m.PONY,m.HAG,m.VELDRANE,m.GUIDES):
            s=self.case(cid,'after_block')['steps'];block=next(i for i,x in enumerate(s)if x['op']=='advance_combat');action=next(i for i,x in enumerate(s)if x['op']=='activate');damage=next(i for i,x in enumerate(s)if x['op']=='combat_damage');self.assertLess(block,action);self.assertLess(action,damage);self.assertEqual([x['value']for x in s if x['op']=='block'],[1])
    def test_reentry_actual_identity_replay_and_no_synthetic_ops(self):
        for cid in m.PILOT_IDS:
            c=self.case(cid,'reentry');s=c['steps'];self.assertTrue(any(x['op']=='bind_hand'for x in s));self.assertTrue(any(x['op']=='block'and x['value']==1 for x in s))
            c=self.case(cid,'replay');self.assertTrue({'capture','record_state','ai_roundtrip','restore','assert_recorded_state'}<={x['op']for x in c['steps']})
        for c in self.cases.values():
            self.assertEqual(c['steps'][-1],dict(op='assert_unused_choices',value=0));self.assertFalse({x['op']for x in c['steps']}&{'set_counter','set_keyword','set_tapped','set_damage','reset_death_history'})

class FollowerGuards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from generate_cases import registry
        cls.rows={r['name']:r for r in registry()if r['kind']!='internal'};cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];n='Weatherseed Elf';s=m.classify(cls.oracle[n],m.ELF);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=cls.oracle[n]['oracle_text'],variants=['target_forestwalk_0']);cls.case=m.expand(n,m.ELF,d,s,d['variants'],cls.rows,cls.oracle)[0]
    def test_exact_shared_rules_callback_independent_source_scalars(self):
        a,b=self.oracle['Ivy Dancer'],self.oracle['Weatherseed Elf'];self.assertEqual(a['oracle_text'],b['oracle_text']);self.assertEqual(self.rows['Ivy Dancer']['handler'],self.rows['Weatherseed Elf']['handler']);self.assertEqual((b['mana_cost'],b['power'],b['toughness'],b['type_line']),('{G}','1','1','Creature — Elf'))
    def test_actual_G_cast_T_target_and_scheduled_maturity(self):
        c=self.case;s=c['steps'];self.assertEqual([x['ref']for x in s if x['op']=='cast'],['source','ally']);self.assertEqual(sum(x['op']=='advance_scheduled_turn'for x in s),2);self.assertEqual([x['ref']for x in s if x['op']=='choose_target'],['ally']);self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='tapped'and x['value']==1 for x in s))
    def test_real_defending_Forest_actual_ground_block_rejection(self):
        c=self.case;setup={x['ref']:x for x in c['setup']};self.assertEqual((setup['land']['name'],setup['land']['player']),('Forest',1));self.assertEqual(setup['ground']['name'],'Kraken Hatchling');self.assertTrue(any(x['op']=='block'and x['value']==0 for x in c['steps']));self.assertTrue(any(x['op']=='assert_life'and x['player']==1 and x['value']==18 for x in c['steps']))
    def test_only_one_follower_control_whole_oracle_guarded(self):
        self.assertEqual(m.FOLLOW_CONTROL,[(4085,'target_forestwalk',0)]);r=copy.deepcopy(self.oracle['Weatherseed Elf']);r['oracle_text']=r['oracle_text'].replace('Target creature','Target creature you control')
        with self.assertRaises(ValueError):m.classify(r,m.ELF)

class FollowerMatrixGuards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from generate_cases import registry
        cls.rows={r['name']:r for r in registry()if r['kind']!='internal'};cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];n='Weatherseed Elf';s=m.classify(cls.oracle[n],m.ELF);v=m.variants(s);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=cls.oracle[n]['oracle_text'],variants=v);cls.cases={x['name']:x for x in m.expand(n,m.ELF,d,s,v,cls.rows,cls.oracle)}
    def case(self,mode,p=0):return self.cases[m.label(m.ELF,mode,p)]
    def test_full_exact_scalar_matrix_both_seats(self):
        self.assertEqual(m.MODES[m.ELF],m.MODES[m.IVY]);self.assertEqual(len(self.cases),36)
        for mode in m.MODES[m.ELF]:
            for p in(0,1):self.assertIn(m.label(m.ELF,mode,p),self.cases)
    def test_fresh_and_tapped_T_reject_without_unoffered_targets(self):
        for mode in('fresh','tapped'):
            for p in(0,1):
                s=self.case(mode,p)['steps'];self.assertTrue(any(x['op']=='require_can_activate'and x['value']==0 for x in s));self.assertFalse(any(x['op']=='choose_target'and x['ref']=='ally'for x in s))
    def test_any_controller_target_and_native_noncreature_probe(self):
        for p in(0,1):
            c=self.case('opponent_target',p);self.assertEqual(next(x['player']for x in c['setup']if x['ref']=='ally'),1-p);self.assertTrue(any(x['op']=='choose_target'and x['ref']=='ally'and x['player']==p for x in c['steps']));self.assertTrue(any(x['op']=='assert_life'and x['player']==p and x['value']==18 for x in c['steps']));self.assertTrue(any(x['op']=='probe_activation_target'and x['value']==0 for x in self.case('noncreature_probe',p)['steps']))
    def test_real_removal_reentry_cleanup_replay_and_G_source(self):
        for p in(0,1):
            self.assertTrue(any(x['op']=='cast'and x['ref']=='kill_source'for x in self.case('source_left',p)['steps']));self.assertTrue(any(x['op']=='bind_hand'and x['ref']=='ally'for x in self.case('reentry',p)['steps']));self.assertTrue(any(x['op']=='block'and x['value']==1 for x in self.case('expiry',p)['steps']));self.assertTrue({'capture','record_state','ai_roundtrip','restore','assert_recorded_state'}<={x['op']for x in self.case('replay',p)['steps']})
            s=self.case('target_forestwalk',p)['steps'];i=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='source');self.assertEqual(next(x['value']for x in reversed(s[:i])if x['op']=='set_mana'and x['player']==p and x['color']==3),1);self.assertEqual(next(x['value']for x in reversed(s[:i])if x['op']=='set_mana'and x['player']==p and x['color']==0),0)

if __name__=='__main__':unittest.main()
