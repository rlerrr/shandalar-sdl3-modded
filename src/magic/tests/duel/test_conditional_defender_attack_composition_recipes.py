"""Standalone local-profile guards for real conditional Defender controls."""
from pathlib import Path
import copy,json,sys,unittest
S=Path(__file__).resolve().parent;ROOT=next(p for p in S.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(S),str(ROOT/'src/magic/tests/duel')]
import conditional_defender_attack_composition_recipes as m

class Guards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from generate_cases import registry
        cls.rows={r['name']:r for r in registry()if r['kind']!='internal'};cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];cls.cases=[]
        for cid,mode,p in m.CONTROL:
            n=next(n for n,r in cls.rows.items()if r['csvid']==cid);shape=m.classify(cls.oracle[n],cid);d=dict(family=m.FAMILY,version=2,params=shape,oracle_text=cls.oracle[n]['oracle_text'],variants=[f'{mode}_{p}']);cls.cases+=m.expand(n,cid,d,shape,d['variants'],cls.rows,cls.oracle)
    def test_exact_four_sources_both_seats(self):
        m.validate_witnesses(self.oracle,self.rows);self.assertEqual(set(m.MODES),{12782,13784,11532,14921});self.assertEqual(len(self.cases),8)
        for cid in m.MODES:self.assertEqual({p for c,mode,p in m.CONTROL if c==cid},{0,1})
    def test_mutated_whole_source_rejected(self):
        for n,pin in m.profiles()['sources'].items():
            for field in('oracle_text','mana_cost','power','toughness','type_line'):
                r=copy.deepcopy(pin['oracle']);r[field]+=' changed'
                with self.assertRaises(ValueError):m.classify(r,pin['registry']['csvid'])
    def test_mutated_witness_rejected(self):
        o=copy.deepcopy(self.oracle);o['Holy Strength']['oracle_text']='Enchant creature\nEnchanted creature gets +1/+1.'
        with self.assertRaises(ValueError):m.validate_witnesses(o,self.rows)
    def test_actual_paid_main_source_cast_not_preliminary_query(self):
        for c in self.cases:
            p=next(x['player']for x in c['setup']if x['ref']=='source');self.assertEqual(c['steps'][0],dict(op='turn',player=p,value=0));self.assertEqual(sum(x['op']=='cast'and x['ref']=='source'and x['value']==1 for x in c['steps']),1);self.assertFalse(any(x['op']=='can_cast'for x in c['steps']))
    def test_gate_really_played_tapped(self):
        for c in self.cases:
            if c['card']!='Ogre Jailbreaker':continue
            s=c['steps'];self.assertTrue(any(x['op']=='play_land'and x['ref']=='gate'and x['value']==1 for x in s));self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='gate'and x.get('property')=='tapped'and x['value']==1 for x in s));self.assertEqual(next(x['zone']for x in c['setup']if x['ref']=='gate'),'hand')
    def test_real_paid_targeted_aura_and_correct_stats(self):
        for c in self.cases:
            if c['card']!='Pillar of War':continue
            s=c['steps'];self.assertTrue(any(x['op']=='choose_target'and x['ref']=='source'for x in s));self.assertTrue(any(x['op']=='cast'and x['ref']=='aura'for x in s));self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='toughness'and x['value']==5 for x in s));self.assertTrue(any(x['op']=='assert_life'and x['value']==16 for x in s))
    def test_artifact_arrivals_are_real_zero_cost_casts(self):
        for c in self.cases:
            if c['card']!='Spire Serpent':continue
            s=c['steps']
            for r in('artifact0','artifact1','artifact2'):
                self.assertEqual(next(x['zone']for x in c['setup']if x['ref']==r),'hand');self.assertTrue(any(x['op']=='cast'and x['ref']==r and x['value']==1 for x in s))
            for power in(3,5):self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='power'and x['value']==power for x in s))
            self.assertTrue(any(x['op']=='assert_life'and x['value']==15 for x in s))
    def test_formidable_exact_own_total_eight_and_real_green_fee(self):
        for c in self.cases:
            if c['card']!='Glade Watcher':continue
            s=c['steps'];self.assertEqual([x['name']for x in c['setup']if x['ref'].startswith('ally')],['Grizzly Bears','Walking Corpse','Memnite']);self.assertEqual(sum(int(self.oracle[x['name']]['power'])for x in c['setup']if x['ref']=='source'or x['ref'].startswith('ally')),8)
            for r in('ally0','ally1','ally2'):self.assertTrue(any(x['op']=='cast'and x['ref']==r for x in s))
            i=next(i for i,x in enumerate(s)if x['op']=='activate');self.assertTrue(any(x['op']=='set_mana'and x.get('color')==3 and x['value']==1 for x in s[:i]));self.assertTrue(any(x['op']=='assert_mana'and x.get('color')==3 and x['value']==0 for x in s[i:]));self.assertTrue(any(x['op']=='assert_life'and x['value']==17 for x in s))
    def test_two_real_scheduled_turns_before_attack(self):
        for c in self.cases:
            s=c['steps'];i=next(i for i,x in enumerate(s)if x['op']=='attack');self.assertEqual(sum(x['op']=='advance_scheduled_turn'for x in s[:i]),2);self.assertEqual(sum(x['op']=='untap_step'for x in s[:i]),2);self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='sick'and x['value']==0 for x in s[:i]))
    def test_complete_real_combat_and_no_synthetic_states(self):
        for c in self.cases:
            ops=[x['op']for x in c['steps']];self.assertLess(ops.index('finish_attackers'),ops.index('advance_combat'));self.assertLess(ops.index('advance_combat'),ops.index('combat_damage'));self.assertLess(ops.index('combat_damage'),ops.index('end_combat'));self.assertFalse(any(x.get('state')for x in c['setup']));self.assertFalse(set(ops)&{'set_counter','set_keyword','set_tapped','set_damage','reset_death_history'})
    def test_profile_is_local_and_every_choice_consumed(self):
        self.assertTrue(m.PROFILE.is_relative_to(S))
        for c in self.cases:self.assertEqual(c['steps'][-1],dict(op='assert_unused_choices',value=0))
    def test_unknown_variant_and_changed_model_rejected(self):
        n='Glade Watcher';r=self.oracle[n];s=m.classify(r,m.WATCHER);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=r['oracle_text'],variants=['formidable_0']);m.spec(d,r)
        for change in(dict(variants=['made_up_0']),dict(params=dict(s,condition='opponent_power'))):
            with self.assertRaises(ValueError):m.spec(dict(d,**change),r)

class MatrixGuards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from generate_cases import registry
        cls.rows={r['name']:r for r in registry()if r['kind']!='internal'};cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];cls.cases=[]
        for cid in m.MODES:
            n=next(n for n,r in cls.rows.items()if r['csvid']==cid);shape=m.classify(cls.oracle[n],cid);v=m.variants(shape);d=dict(family=m.FAMILY,version=2,params=shape,oracle_text=cls.oracle[n]['oracle_text'],variants=v);cls.cases+=m.expand(n,cid,d,shape,v,cls.rows,cls.oracle)
    def test_exact_full_scope_and_bilateral_modes(self):
        self.assertEqual(len(self.cases),124)
        for cid in m.MODES:
            for mode in m.MODES[cid]:self.assertEqual(sum(c['name']==m.label(cid,mode,p)for c in self.cases for p in(0,1)),2)
    def test_all_permanent_casts_are_actual_own_main(self):
        for c in self.cases:
            setup={x['ref']:x for x in c['setup']};active=None
            for x in c['steps']:
                if x['op']=='turn':active=x['player']
                if x['op']=='cast':
                    s=setup[x['ref']]
                    if any(t in self.oracle[s['name']]['type_line']for t in('Creature','Artifact','Enchantment')):self.assertEqual(active,s['player'],c['name'])
    def test_source_reentry_rebinds_before_real_recast(self):
        for c in self.cases:
            if '_source_reentry_'not in c['name']:continue
            s=c['steps'];casts=[i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='source'];self.assertEqual(len(casts),2);self.assertTrue(any(x['op']=='bind_hand'and x['ref']=='source'for x in s[casts[0]:casts[1]]));self.assertEqual(sum(x['op']=='advance_scheduled_turn'for x in s),4)
    def test_formidable_negative_power_keeps_real_negative_term(self):
        for c in self.cases:
            if '_negative_power_'not in c['name']:continue
            self.assertEqual(next(x['name']for x in c['setup']if x['ref']=='ally2'),'Char-Rumbler');self.assertTrue(any(x['op']=='cast'and x['ref']=='ally2'for x in c['steps']));self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='ally2'and x.get('property')=='power'and x['value']==-1 for x in c['steps']));self.assertTrue(any(x['op']=='activate'and x['value']==0 for x in c['steps']))
    def test_permission_survives_power_loss_but_not_cleanup(self):
        for c in self.cases:
            s=c['steps']
            if '_paid_then_power_lost_'in c['name']:
                a=next(i for i,x in enumerate(s)if x['op']=='activate');b=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='return_condition');d=next(i for i,x in enumerate(s)if x['op']=='attack');self.assertLess(a,b);self.assertLess(b,d);self.assertEqual(s[d]['value'],1)
            if c['card']=='Glade Watcher'and '_next_turn_'in c['name']:
                self.assertEqual([x['value']for x in s if x['op']=='attack'and x['ref']=='source'],[1,0]);self.assertEqual(sum(x['op']=='activate'for x in s),1)
    def test_after_declaration_removal_preserves_attack_and_current_damage(self):
        for c in self.cases:
            if '_removed_after_attack_'not in c['name']:continue
            s=c['steps'];a=next(i for i,x in enumerate(s)if x['op']=='finish_attackers');b=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']in('return_condition','remove_aura'));d=next(i for i,x in enumerate(s)if x['op']=='combat_damage');self.assertLess(a,b);self.assertLess(b,d);self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='attacking'and x['value']==1 for x in s[b:d]))
            if c['card']=='Spire Serpent':self.assertTrue(any(x['op']=='assert_life'and x['value']==17 for x in s[d:]))
    def test_foreign_condition_casts_have_real_foreign_turn(self):
        for c in self.cases:
            if not any('_'+x+'_'in c['name']for x in('foe_gate','foe_aura','foe_artifacts','foe_power')):continue
            p=next(x['player']for x in c['setup']if x['ref']=='source');self.assertEqual([x['player']for x in c['steps']if x['op']=='turn'],[p,1-p,p]);self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='sick'and x['value']==0 for x in c['steps']))
    def test_replay_and_no_fake_permission_inputs(self):
        for c in self.cases:
            ops=[x['op']for x in c['steps']];self.assertFalse(set(ops)&{'set_counter','set_keyword','set_tapped','set_damage','reset_death_history'});self.assertEqual(c['steps'][-1],dict(op='assert_unused_choices',value=0))
            if '_replay_'in c['name']:
                for op in('capture','record_state','ai_roundtrip','restore','assert_recorded_state'):self.assertEqual(ops.count(op),1)

if __name__=='__main__':unittest.main()
