"""Standalone guards for the four diagnostic paid-effect controls."""
from pathlib import Path
import copy,json,sys,unittest
S=Path(__file__).resolve().parent;ROOT=next(p for p in S.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(S),str(ROOT/'src/magic/tests/duel')]
import spent_color_counter_composition_recipes as m
class Guards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from generate_cases import registry
        cls.rows={r['name']:r for r in registry()if r['kind']!='internal'};cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];cls.cases=[]
        for cid in m.MODES:
            name=next(n for n,v in cls.rows.items()if v['csvid']==cid);s=m.classify(cls.oracle[name],cid);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=cls.oracle[name]['oracle_text'],variants=m.variants(s));cls.cases+=m.expand(name,cid,d,s,d['variants'],cls.rows,cls.oracle)
    def test_whole_pins_and_mutations(self):
        m.validate_witnesses(self.oracle,self.rows)
        for n,p in m.profiles()['sources'].items():
            o=copy.deepcopy(self.oracle[n]);o['oracle_text']+='\nFlying'
            with self.assertRaises(ValueError):m.classify(o,p['registry']['csvid'])
    def test_only_four_control_cards(self):self.assertEqual(len(self.cases),176);self.assertEqual({c['card']for c in self.cases},set(m.profiles()['sources']))
    def test_real_paid_own_main_casts(self):
        for c in self.cases:
            s=c['steps'];owner=next(x['player']for x in c['setup']if x['ref']=='source');self.assertEqual(s[0],dict(op='turn',player=owner,value=0));self.assertTrue(any(x['op']=='cast'and x.get('ref')=='source'and x['value']==(0 if 'short_fee' in c['name'] else 1) for x in s))
    def test_no_synthetic_counters_or_tokens(self):
        for c in self.cases:self.assertFalse(any(x.get('state')for x in c['setup']));self.assertFalse(any(x['op']in ('set_counter','set_tapped','set_card_available','set_power')for x in c['steps']))
    def test_human_payment_is_typed_and_x_real(self):
        for c in [x for x in self.cases if x['name'] in {m.label(a,b,p) for a,b,p in m.CONTROL}]:
            owner=next(x['player']for x in c['setup']if x['ref']=='source');s=c['steps'];i=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='source')
            self.assertEqual(sum(x['op']=='choose_mana'for x in s[:i]),2 if owner==0 and c['card']!='Engineered Explosives'else 0)
            if c['card']=='Engineered Explosives':self.assertTrue(any(x['op']=='choose_x'and x['value']==2 for x in s[:i]))
    def test_no_hand_counter_sentinel(self):
        for c in self.cases:
            s=c['steps'];r=next((i for i,x in enumerate(s)if x['op']in ('resolve','resolve_response')),len(s))
            self.assertFalse(any(x['op']=='assert_counter'for x in s[:r]))
    def test_effects_are_real_activations_and_spend(self):
        prism=next(c for c in self.cases if c['card']=='Pentad Prism');s=prism['steps'];a=next(i for i,x in enumerate(s)if x['op']=='activate');b=next(i for i,x in enumerate(s)if x['op']=='cast'and x.get('ref')=='spend');self.assertLess(a,b);self.assertFalse(any(x['op']=='set_mana'for x in s[a:b]))
        for c in [x for x in self.cases if x['name'] in {m.label(a,b,p) for a,b,p in m.CONTROL}]:
            if c['card']!='Skyreach Manta':self.assertTrue(any(x['op']=='activate'and x['ref']=='source'for x in c['steps']))
    def test_complete_combat_and_strict_untap(self):
        c=next(c for c in self.cases if c['card']=='Skyreach Manta');s=c['steps'];ops=[x['op']for x in s]
        self.assertLess(ops.index('advance_combat'),ops.index('combat_damage'));self.assertLess(ops.index('combat_damage'),ops.index('end_combat'))
        self.assertEqual(sum(x['op']=='advance_turn'for x in s),2)
        for x in s:
            if x['op']=='untap_step':self.assertEqual(set(x),{'op','player'})
        for c in self.cases:self.assertEqual(c['steps'][-1],dict(op='assert_unused_choices',value=0))
    def test_ee_x_auto_payment_has_no_unoffered_clicks(self):
        c=next(c for c in self.cases if c['card']=='Engineered Explosives');self.assertFalse(any(x['op']=='choose_mana'for x in c['steps']));self.assertTrue(any(x['op']=='choose_x'and x['value']==2 for x in c['steps']))
    def case(self,c,mode,p=0):return next(x for x in self.cases if x['name']==m.label(c,mode,p))
    def test_real_countered_payment_and_stack_response(self):
        for cid in m.MODES:
            s=self.case(cid,'countered')['steps'];ops=[x['op']for x in s]
            self.assertLess(ops.index('cast'),ops.index('cast_response'));self.assertIn('resolve_response',ops)
            self.assertTrue(any(x['op']=='assert_zone_multiplicity' and x['zone']=='graveyard' and x['index']==cid and x['value']==1 for x in s))
    def test_all_colored_prism_mana_is_actually_spent(self):
        for mode,color in [('mana_black',1),('mana_blue',2),('mana_green',3),('mana_red',4),('mana_white',5)]:
            for p in (0,1):
                s=self.case(m.PRISM,mode,p)['steps'];a=next(i for i,x in enumerate(s)if x['op']=='activate');b=next(i for i,x in enumerate(s)if x['op']=='cast'and x.get('ref')=='spend')
                self.assertTrue(any(x['op']=='choose_color'and x['value']==color for x in s[:a]));self.assertLess(a,b)
                self.assertFalse(any(x['op']=='set_mana'for x in s[a:b]));self.assertFalse(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('field')=='tapped'and x['value']==1 for x in s))
    def test_actual_zero_manta_dies_and_color_quantity_is_not_count(self):
        for p in (0,1):
            s=self.case(m.MANTA,'colorless',p)['steps'];self.assertTrue(any(x['op']=='assert_zone_multiplicity'and x['zone']=='graveyard' and x['index']==m.MANTA and x['value']==1 for x in s))
            s=self.case(m.MANTA,'repeated',p)['steps'];self.assertTrue(any(x['op']=='assert_counter'and x['counter_kind']=='plus1'and x['value']==1 for x in s))
    def test_actual_return_rebind_and_recast(self):
        for cid,mode,target in [(m.BRACERS,'host_leaves','ally'),(m.BRACERS,'source_leaves','source'),(m.MANTA,'recast','source')]:
            s=self.case(cid,mode)['steps'];self.assertTrue(any(x['op']=='bind_hand'and x['ref']==target for x in s))
        self.assertEqual(sum(x['op']=='cast'and x.get('ref')=='source'for x in self.case(m.MANTA,'recast')['steps']),2)
    def test_equip_retargets_actual_own_creature(self):
        c=self.case(m.BRACERS,'reequip');s=c['steps'];self.assertEqual([x['ref']for x in s if x['op']=='choose_target'],['ally','second_host'])
        self.assertEqual(next(x['player']for x in c['setup']if x['ref']=='second_host'),0)
    def test_cleanup_retains_permanent_entry_counters(self):
        for cid in (m.BRACERS,m.MANTA):
            s=self.case(cid,'cleanup')['steps'];i=next(i for i,x in enumerate(s)if x['op']=='cleanup');self.assertTrue(any(x['op']=='assert_counter'and x['value']in (4,5)for x in s[i:]))
    def test_replay_is_real_snapshot_tail(self):
        for cid in m.MODES:
            ops=[x['op']for x in self.case(cid,'replay')['steps']];self.assertLess(ops.index('capture'),ops.index('record_state'));self.assertLess(ops.index('ai_roundtrip'),ops.index('restore'));self.assertIn('assert_recorded_state',ops)
    def test_exhausted_prism_has_no_activation_admission(self):
        s=self.case(m.PRISM,'exhaust')['steps'];self.assertEqual(sum(x['op']=='activate'for x in s),2);self.assertTrue(any(x['op']=='require_can_activate'and x['value']==0 for x in s))
    def test_every_successful_source_cast_follows_real_own_main(self):
        for c in self.cases:
            owner=next(x['player']for x in c['setup']if x['ref']=='source');active=None
            for x in c['steps']:
                if x['op']=='turn':active=x['player']
                if x['op']=='cast'and x['ref']=='source'and x['value']==1:self.assertEqual(active,owner)
    def test_all_eight_physical_primaries_and_old_values(self):
        self.assertEqual(set(m.MODES),{7046,7096,7099,7122,7134,15443,15459,15490});self.assertEqual(len(m.FOLLOWER_CONTROL),4)
        import hashlib
        old_names={'sources': ('Engineered Explosives', 'Opaline Bracers', 'Pentad Prism', 'Skyreach Manta'), 'witnesses': ('Counterspell', 'Dark Ritual', 'Darksteel Myr', 'Darksteel Relic', 'Disperse', 'Fog', 'Forest', 'Giant Spider', 'Grizzly Bears', 'Hill Giant', 'Mind Stone', 'Seal of Cleansing', 'Shock', 'Silence', 'Unsummon')}
        current={group:{name:m.profiles()[group][name] for name in records} for group,records in old_names.items()}
        canonical=json.dumps(current,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
        self.assertEqual(hashlib.sha256(canonical).hexdigest(),'33643469c0de1827bef686671e9d9e9198847811d111043ba8702929c5ff53ab')
    def test_myr_is_not_flying_and_real_zero_counter_death(self):
        for p in (0,1):
            self.assertTrue(any(x['op']=='block'and x['value']==1 for x in self.case(m.MYR,'ground_block',p)['steps']))
            self.assertTrue(any(x['op']=='assert_zone_multiplicity'and x['zone']=='graveyard'and x['index']==m.MYR and x['value']==1 for x in self.case(m.MYR,'colorless',p)['steps']))
    def test_real_elf_x_and_mandatory_colors(self):
        for mode,x,n in [('x_zero',0,2),('three_colors',1,3),('five_colors',3,5),('generic_colorless',3,2)]:
            for p in (0,1):
                s=self.case(m.ELF,mode,p)['steps'];self.assertTrue(any(y['op']=='choose_x'and y['value']==x for y in s));self.assertFalse(any(y['op']=='choose_mana'for y in s));self.assertTrue(any(y['op']=='assert_counter'and y['value']==n for y in s))
    def test_fixed_colored_pips_excluded_from_human_generic_choices(self):
        for cid,mode,color,n in [(m.STALWART,'one_color',3,2),(m.WANDERER,'one_color',3,3),(m.MYR,'one_color',1,3)]:
            s=self.case(cid,mode)['steps'];self.assertEqual([x['color']for x in s if x['op']=='choose_mana'],[color]*n)
    def test_wanderer_real_vigilance_and_trample_damage(self):
        for p in (0,1):
            c=self.case(m.WANDERER,'trample',p);s=c['steps'];i=next(i for i,x in enumerate(s)if x['op']=='attack');j=next(i for i,x in enumerate(s)if x['op']=='combat_damage')
            self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='tapped'and x['value']==0 for x in s[i:j]))
            self.assertTrue(any(x['op']=='assert_life'and x['player']==1-p and x['value']==17 for x in s[j:]))
    def test_all_follower_counter_observers_are_plus1(self):
        for c in self.cases:
            if any(c['name'].startswith(m.PREFIX+'_'+str(cid)+'_')for cid in m.FOLLOWERS):
                self.assertTrue(all(x['counter_kind']=='plus1'for x in c['steps']if x['op']=='assert_counter'))
    def test_actual_single_x_and_fixed_pip_source_payment(self):
        for c in self.cases:
            if c['card']!='Skyrider Elf' or 'short_fee' in c['name']:continue
            xs=[x['value']for x in c['steps']if x['op']=='choose_x'];self.assertEqual(len(xs),2 if '_recast_' in c['name']else 1)
            has_real_pips=any(x['ref']=='fixed_blue'for x in c['setup']);owner=next(x['player']for x in c['setup']if x['ref']=='source')
            choices=[x['ref']for x in c['steps']if x['op']=='choose_mana_source'];self.assertEqual(choices,['fixed_blue','fixed_green']if has_real_pips and owner==0 else [])
            if has_real_pips:
                for r,n in [('fixed_blue','Island'),('fixed_green','Forest')]:
                    self.assertTrue(any(x['ref']==r and x['name']==n and x['zone']=='battlefield'and x['player']==owner for x in c['setup']))
                    self.assertTrue(any(x['op']=='assert_card'and x.get('ref')==r and x.get('property')=='tapped'and x['value']==1 for x in c['steps']))
    def test_unblocked_vigilance_has_no_unintended_legal_block(self):
        for p in (0,1):
            s=self.case(m.WANDERER,'vigilance',p)['steps'];ops=[x['op']for x in s]
            self.assertNotIn('block',ops);self.assertLess(ops.index('advance_combat'),ops.index('combat_damage'));self.assertLess(ops.index('combat_damage'),ops.index('end_combat'))
            self.assertTrue(any(x['op']=='assert_life'and x['player']==1-p and x['value']==14 for x in s))
        self.assertTrue(any(x['op']=='block'and x['value']==0 for x in self.case(m.ELF,'flying_ground')['steps']))
if __name__=='__main__':unittest.main()




