"""Ordinary discovery guards, using only local pinned profile data."""
from pathlib import Path
import copy,json,sys,unittest
S=Path(__file__).resolve().parent;ROOT=next(p for p in S.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(S),str(ROOT/'src/magic/tests/duel')]
import conditional_attack_block_composition_recipes as m

class Guards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from generate_cases import registry
        cls.rows={r['name']:r for r in registry()if r['kind']!='internal'};cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];cls.cases=[]
        for cid,mode,p in m.CONTROL:
            n=next(n for n,r in cls.rows.items()if r['csvid']==cid);shape=m.classify(cls.oracle[n],cid);d=dict(family=m.FAMILY,version=2,params=shape,oracle_text=cls.oracle[n]['oracle_text'],variants=[f'{mode}_{p}']);cls.cases+=m.expand(n,cid,d,shape,d['variants'],cls.rows,cls.oracle)
    def test_five_whole_sources_eight_controls(self):m.validate_witnesses(self.oracle,self.rows);self.assertEqual(set(m.MODES),{9075,12371,11544,16150,17006});self.assertEqual(len(self.cases),8)
    def test_mutated_whole_primary_rejected(self):
        for n,pin in m.profiles()['sources'].items():
            for field in('oracle_text','mana_cost','power','toughness','type_line'):
                r=copy.deepcopy(pin['oracle']);r[field]+=' changed'
                with self.assertRaises(ValueError):m.classify(r,pin['registry']['csvid'])
    def test_wurm_printed_seven_six_cannot_be_guessed(self):
        self.assertEqual((self.oracle['Scaled Wurm']['power'],self.oracle['Scaled Wurm']['toughness']),('7','6'));o=copy.deepcopy(self.oracle);o['Scaled Wurm']['toughness']='5'
        with self.assertRaises(ValueError):m.validate_witnesses(o,self.rows)
    def test_legal_own_main_paid_casts_and_real_aging(self):
        for c in self.cases:
            setup={x['ref']:x for x in c['setup']};p=setup['source']['player'];self.assertEqual(c['steps'][0],dict(op='turn',player=p,value=0));self.assertEqual(sum(x['op']=='advance_scheduled_turn'for x in c['steps']),2)
            self.assertFalse(any(x['op']=='can_cast'for x in c['steps']));self.assertTrue(any(x['op']=='cast'and x['ref']=='source'and x['value']==1 for x in c['steps']))
            for x in c['steps']:
                if x['op']=='cast':self.assertEqual(setup[x['ref']]['player'],p)
    def test_actual_owned_giant_qualifier(self):
        for c in self.cases:
            if c['card']!='Blind-Spot Giant':continue
            self.assertEqual(next(x['name']for x in c['setup']if x['ref']=='qualifier'),'Hill Giant');self.assertTrue(any(x['op']=='cast'and x['ref']=='qualifier'for x in c['steps']));self.assertTrue(any(x['op']=='assert_life'and x['value']==16 for x in c['steps']))
    def test_soulbond_actual_offered_accept_and_flying(self):
        for c in self.cases:
            if c['card']!='Flowering Lumberknot':continue
            p=next(x['player']for x in c['setup']if x['ref']=='source');s=c['steps'];self.assertTrue(any(x['op']=='cast'and x['ref']=='partner'for x in s));self.assertEqual(sum(x['op']=='choose_trigger'for x in s),int(p==0));self.assertEqual(sum(x['op']=='choose_target'and x['ref']=='source'for x in s),1);self.assertTrue(any(x['op']=='block'and x['ref']=='ground'and x['value']==0 for x in s));self.assertTrue(any(x['op']=='assert_life'and x['value']==15 for x in s))
    def test_equipment_real_cast_equip_and_boost(self):
        for c in self.cases:
            if c['card']!='Training Drone':continue
            s=c['steps'];self.assertTrue(any(x['op']=='cast'and x['ref']=='equipment'for x in s));self.assertTrue(any(x['op']=='activate'and x['ref']=='equipment'and x['value']==1 for x in s));self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='power'and x['value']==6 for x in s));self.assertTrue(any(x['op']=='assert_life'and x['value']==14 for x in s))
    def test_empty_hand_is_actual_complete_setup_and_resolved_cast(self):
        for c in self.cases:
            if c['card']!='Lupine Prototype':continue
            p=next(x['player']for x in c['setup']if x['ref']=='source');self.assertEqual([x['ref']for x in c['setup']if x['player']==p and x['zone']=='hand'],['source']);self.assertEqual([x['name']for x in c['setup']if x['player']==1-p],['Forest']);s=c['steps'];i=next(i for i,x in enumerate(s)if x['op']=='cast');j=next(i for i,x in enumerate(s[i:],i)if x['op']=='resolve');self.assertTrue(any(x['op']=='assert_zone'and x['player']==p and x['zone']=='hand'and x['value']==0 for x in s[j:]))
    def test_rhonas_real_two_green_cost_and_ally_four_power(self):
        for c in self.cases:
            if c['card']!='Rhonas the Indomitable':continue
            s=c['steps'];i=next(i for i,x in enumerate(s)if x['op']=='activate');self.assertTrue(any(x['op']=='choose_target'and x['ref']=='ally'for x in s[:i]));self.assertTrue(any(x['op']=='set_mana'and x.get('color')==0 and x['value']==2 for x in s[:i]));self.assertTrue(any(x['op']=='set_mana'and x.get('color')==3 and x['value']==1 for x in s[:i]));self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='ally'and x.get('property')=='power'and x['value']==4 for x in s[i:]));self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='ally'and x.get('property')=='toughness'and x['value']==2 for x in s[i:]))
    def test_rhonas_both_keywords_independently_consumed_by_actual_combat(self):
        for c in self.cases:
            if c['card']!='Rhonas the Indomitable':continue
            self.assertEqual(next(x['name']for x in c['setup']if x['ref']=='enemy'),'Scaled Wurm');s=c['steps'];i=next(i for i,x in enumerate(s)if x['op']=='combat_damage');j=next(i for i,x in enumerate(s)if x['op']=='cleanup');self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='damage'and x['value']==7 for x in s[i:j]));self.assertTrue(any(x['op']=='assert_zone_multiplicity'and x['zone']=='graveyard'and x['index']==2085 and x['value']==1 for x in s[i:]));self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='ally'and x.get('property')=='power'and x['value']==2 for x in s[j:]));self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='damage'and x['value']==0 for x in s[j:]))
    def test_real_combat_no_synthetic_inputs_and_consumed_choices(self):
        for c in self.cases:
            ops=[x['op']for x in c['steps']];self.assertLess(ops.index('finish_attackers'),ops.index('advance_combat'));self.assertLess(ops.index('advance_combat'),ops.index('combat_damage'));self.assertFalse(set(ops)&{'set_counter','set_keyword','set_tapped','set_damage','reset_death_history'});self.assertFalse(any(x.get('state')for x in c['setup']));self.assertEqual(c['steps'][-1],dict(op='assert_unused_choices',value=0))
    def test_local_profile_supported_seat_scope_and_invalid_variant(self):
        self.assertTrue(m.PROFILE.is_relative_to(S))
        for cid in(m.LUMBER,m.DRONE,m.RHONAS):self.assertEqual({p for c,mode,p in m.CONTROL if c==cid},{0,1})
        r=self.oracle['Training Drone'];shape=m.classify(r,m.DRONE);d=dict(family=m.FAMILY,version=2,params=shape,oracle_text=r['oracle_text'],variants=['fake_attachment_0'])
        with self.assertRaises(ValueError):m.spec(d,r)

class MatrixGuards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from generate_cases import registry
        cls.rows={r['name']:r for r in registry()if r['kind']!='internal'};cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];cls.cases=[]
        for cid in m.MODES:
            n=next(n for n,r in cls.rows.items()if r['csvid']==cid);shape=m.classify(cls.oracle[n],cid);v=m.variants(shape);d=dict(family=m.FAMILY,version=2,params=shape,oracle_text=cls.oracle[n]['oracle_text'],variants=v);cls.cases+=m.expand(n,cid,d,shape,v,cls.rows,cls.oracle)
    def test_exact_full_scope(self):
        self.assertEqual(len(self.cases),210)
        for cid in m.MODES:
            for mode in m.MODES[cid]:self.assertEqual(sum(c['name']==m.label(cid,mode,p)for c in self.cases for p in(0,1)),2)
    def test_all_permanent_casts_use_their_actual_turn(self):
        for c in self.cases:
            setup={x['ref']:x for x in c['setup']};active=None
            for x in c['steps']:
                if x['op']=='turn':active=x['player']
                if x['op']=='cast'and any(t in self.oracle[setup[x['ref']]['name']]['type_line']for t in('Creature','Artifact','Enchantment')):self.assertEqual(active,setup[x['ref']]['player'],c['name'])
    def test_both_block_legality_values_and_completed_boundaries(self):
        for cid in m.MODES:
            for mode,answer in(('block_unqualified',0),('block_qualified',1),('block_after_loss',0),('removed_after_block',1)):
                cases=[c for c in self.cases if c['name'].startswith(m.PREFIX+'_'+str(cid)+'_'+mode+'_')]
                self.assertEqual(len(cases),2)
                for c in cases:self.assertTrue(any(x['op']=='block'and x['ref']=='source'and x['value']==answer for x in c['steps']))
    def test_zone_reentry_uses_real_hand_rebind_before_recast(self):
        for c in self.cases:
            if not any('_'+v+'_'in c['name']for v in('source_reentry','giant_reentry','partner_reentry','equipment_reentry')):continue
            s=c['steps'];r='source'if'_source_reentry_'in c['name']else'qualifier'if'_giant_reentry_'in c['name']else'partner'if'_partner_reentry_'in c['name']else'equipment';casts=[i for i,x in enumerate(s)if x['op']=='cast'and x['ref']==r];self.assertEqual(len(casts),2);self.assertTrue(any(x['op']=='bind_hand'and x['ref']==r for x in s[casts[0]:casts[1]]))
    def test_soulbond_current_ability_loss_is_independently_visible(self):
        for c in self.cases:
            if not any('_'+v+'_'in c['name']for v in('partner_blanked','blank_expiry')):continue
            self.assertEqual(next(x['name']for x in c['setup']if x['ref']=='partner'),'Geist Trappers');s=c['steps'];self.assertTrue(any(x['op']=='cast'and x['ref']=='frog'for x in s));self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='partner'and x.get('property')=='toughness'and x['value']==1 for x in s));self.assertTrue(any(x['op']=='assert_matching_permanents'and x.get('property')=='subtype_Frog'and x['value']==1 for x in s));self.assertTrue(any(x['op']=='attack'and x['ref']=='source'and x['value']==0 for x in s))
    def test_foreign_equipment_uses_two_real_spell_targets(self):
        for c in self.cases:
            if '_foreign_equipment_'not in c['name']:continue
            setup={x['ref']:x for x in c['setup']};self.assertNotEqual(setup['source']['player'],setup['equipment']['player']);s=c['steps'];i=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='attach');self.assertEqual([x['ref']for x in s[:i]if x['op']=='choose_target'][-2:],['equipment','source']);self.assertFalse(any(x['op']=='activate'and x['ref']=='equipment'for x in s))
    def test_lupine_real_hand_changes_not_fake_zero(self):
        for c in self.cases:
            if '_ordinary_draw_'in c['name']:
                s=c['steps'];ops=[x['op']for x in s];self.assertLess(ops.index('upkeep_step'),ops.index('draw_step'));self.assertTrue(any(x['op']=='assert_zone'and x['zone']=='hand'and x['value']==1 for x in s[ops.index('draw_step'):]));self.assertTrue(any(x['op']=='attack'and x['ref']=='source'and x['value']==0 for x in s))
            if c['card']=='Lupine Prototype'and any('_'+v+'_'in c['name']for v in('condition_removed','block_after_loss','removed_after_attack','removed_after_block')):self.assertEqual(sum(x['zone']=='library'for x in c['setup']),3);self.assertTrue(any(x['op']=='cast'and x['ref']=='draw_spell'for x in c['steps']))
    def test_postdeclaration_loss_keeps_original_assignment(self):
        for c in self.cases:
            s=c['steps']
            if '_removed_after_attack_'in c['name']:
                a=next(i for i,x in enumerate(s)if x['op']=='finish_attackers');b=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']in('remove_condition','draw_spell'));self.assertLess(a,b);self.assertTrue(any(x['op']=='assert_card'and x.get('property')=='attacking'and x['value']==1 for x in s[b:]))
            if '_removed_after_block_'in c['name']:
                a=next(i for i,x in enumerate(s)if x['op']=='advance_combat');b=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']in('remove_condition','draw_spell'));self.assertLess(a,b);self.assertTrue(any(x['op']=='assert_card'and x.get('property')=='blocking_count'and x['value']==1 for x in s[b:]))
    def test_pending_ability_response_matches_calibrated_transport(self):
        for c in self.cases:
            if not any('_'+v+'_'in c['name']for v in('target_left','source_left')):continue
            p=next(x['player']for x in c['setup']if x['ref']=='source');s=c['steps'];self.assertFalse(any(x['op']=='cast_response'for x in s));self.assertTrue(any(x['op']==('cast'if p==0 else'choose_priority')and x['ref']=='answer'for x in s));self.assertTrue(any(x['op']=='bind_hand'and x['player']==p for x in s));self.assertTrue(any(x['op']=='activate'and x['value']==1 for x in s))
    def test_trample_uses_single_blocker_path_without_unoffered_points(self):
        for c in self.cases:
            if not any('_'+v+'_'in c['name']for v in('trample','trample_expiry','repeat_pump')):continue
            s=c['steps'];self.assertFalse(any(x['op']in('choose_damage_player','choose_damage_target')for x in s));self.assertTrue(any(x['op']=='block'and x['ref']=='blocker0'and x['value']==1 for x in s))
            if '_trample_expiry_'in c['name']:self.assertEqual(sum(x['op']=='combat_damage'for x in s),2);self.assertTrue(any(x['op']=='assert_life'and x['player']==1 and x['value']==17 for x in s))
    def test_only_self_target_scene_has_no_other_battlefield_creature(self):
        for c in self.cases:
            if '_self_only_'not in c['name']:continue
            self.assertEqual([x for x in c['setup']if x['zone']=='battlefield'],[]);self.assertFalse(any(x['op']=='choose_target'for x in c['steps']));self.assertTrue(any(x['op']=='activate'and x['value']==0 for x in c['steps']))
    def test_no_synthetic_flags_and_replay_is_complete(self):
        for c in self.cases:
            ops=[x['op']for x in c['steps']];self.assertFalse(set(ops)&{'set_counter','set_keyword','set_tapped','set_damage','reset_death_history'});self.assertEqual(c['steps'][-1],dict(op='assert_unused_choices',value=0))
            if '_replay_'in c['name']:
                for op in('capture','record_state','ai_roundtrip','restore','assert_recorded_state'):self.assertEqual(ops.count(op),1)

if __name__=='__main__':unittest.main()
