"""Self-contained discovery guards for the local whole-record control model."""
from pathlib import Path
import copy,json,sys,unittest
HERE=Path(__file__).resolve().parent
ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file())
sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import conditional_attack_permission_riders_recipes as m

class Guards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from generate_cases import registry
        cls.rows={r['name']:r for r in registry()if r['kind']!='internal'};cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];cls.cases={}
        for cid,mode,p in m.CONTROL:
            n=next(n for n,r in cls.rows.items()if r['csvid']==cid);s=m.classify(cls.oracle[n],cid);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=cls.oracle[n]['oracle_text'],variants=[f'{mode}_{p}'])
            cls.cases[cid]=m.expand(n,cid,d,s,d['variants'],cls.rows,cls.oracle)[0]
    def test_exact_eight_whole_sources(self):
        m.validate_witnesses(self.oracle,self.rows);self.assertEqual(len(self.cases),8);self.assertEqual(len({c for c,mode,p in m.CONTROL}),8);self.assertEqual(len(m.profiles()['sources']),9)
    def test_whole_oracle_mutation_rejected(self):
        for n,pin in m.profiles()['sources'].items():
            for f in('oracle_text','mana_cost','power','toughness','type_line'):
                r=copy.deepcopy(pin['oracle']);r[f]+=' changed'
                with self.assertRaises(ValueError):m.classify(r,pin['registry']['csvid'])
    def test_witness_mutation_rejected(self):
        o=copy.deepcopy(self.oracle);o['Scaled Wurm']['power']='5'
        with self.assertRaises(ValueError):m.validate_witnesses(o,self.rows)
    def test_legal_main_and_source_payment(self):
        for cid,c in self.cases.items():
            setup={x['ref']:x for x in c['setup']};active=None
            for s in c['steps']:
                if s['op']=='turn':active=s['player']
                if s['op']=='cast':self.assertEqual(setup[s['ref']]['player'],active)
            self.assertFalse(any(s['op']=='can_cast'for s in c['steps']))
            self.assertEqual(sum(s['op']=='advance_scheduled_turn'for s in c['steps']),0 if cid==m.RIVER else 2)
    def test_damage_is_real_and_current_turn(self):
        c=self.cases[m.GOBLIN];s=c['steps'];lastturn=max(i for i,x in enumerate(s)if x['op']=='advance_scheduled_turn');cast=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='damage_spell');attack=next(i for i,x in enumerate(s)if x['op']=='attack')
        self.assertLess(lastturn,cast);self.assertLess(cast,attack);self.assertTrue(any(x['op']=='assert_life'and x['value']==16 for x in s));self.assertTrue(any(x['op']=='choose_player'and x['value']==1 for x in s))
    def test_creature_count_qualifier_is_cast(self):
        c=self.cases[m.GOON];self.assertEqual(next(x['name']for x in c['setup']if x['ref']=='qualifier'),'Ornithopter');self.assertTrue(any(x['op']=='cast'and x['ref']=='qualifier'for x in c['steps']));self.assertTrue(any(x['op']=='assert_life'and x['value']==14 for x in c['steps']))
    def test_okk_greater_actual_declarant(self):
        c=self.cases[m.OKK];self.assertEqual([x['ref']for x in c['steps']if x['op']=='attack'],['qualifier','source']);self.assertEqual(self.oracle['Scaled Wurm']['power'],'7');self.assertTrue(any(x['op']=='assert_life'and x['value']==9 for x in c['steps']))
    def test_falcon_real_soldier_and_flying(self):
        c=self.cases[m.FALCON];self.assertIn('Soldier',self.oracle['Elite Vanguard']['type_line']);self.assertTrue(any(x['op']=='cast'and x['ref']=='qualifier'for x in c['steps']));self.assertTrue(any(x['op']=='block'and x['ref']=='ground'and x['value']==0 for x in c['steps']))
    def test_octopus_opposing_paid_enchantment(self):
        c=self.cases[m.OCTOPUS];self.assertEqual(next(x['player']for x in c['setup']if x['ref']=='enchantment'),1);self.assertTrue(any(x['op']=='cast'and x['ref']=='enchantment'for x in c['steps']));self.assertTrue(any(x['op']=='assert_life'and x['value']==15 for x in c['steps']))
    def test_seven_actual_owned_grave_cards(self):
        c=self.cases[m.TERROR];grave=[x for x in c['setup']if x['zone']=='graveyard'];self.assertEqual(len(grave),7);self.assertTrue(all(x['player']==1 and x['name']=='Forest'for x in grave));self.assertTrue(any(x['op']=='assert_life'and x['value']==14 for x in c['steps']))
    def test_cycling_discard_cost_and_exact_draw(self):
        c=self.cases[m.RIVER];s=c['steps'];self.assertFalse(any(x['op']=='cast'for x in s));self.assertEqual(sum(x['op']=='activate_hand'for x in s),1);self.assertEqual(sum(x['op']=='choose_dialog'for x in s),1);self.assertTrue(any(x['op']=='assert_zone_multiplicity'and x['zone']=='graveyard'and x['index']==m.RIVER and x['value']==1 for x in s));self.assertTrue(any(x['op']=='bind_hand'and x['ref']=='drawn'for x in s));self.assertTrue(any(x['op']=='assert_zone'and x['zone']=='library'and x['value']==0 for x in s))
    def test_global_five_islands_and_landwalk(self):
        c=self.cases[m.HARBOR];lands=[x for x in c['setup']if x['name']=='Island'];self.assertEqual(len(lands),5);self.assertEqual({x['player']for x in lands},{0,1});self.assertTrue(any(x['op']=='block'and x['value']==0 for x in c['steps']));self.assertTrue(any(x['op']=='assert_life'and x['value']==15 for x in c['steps']))
    def test_no_synthetic_inputs_and_consumed_choices(self):
        for c in self.cases.values():
            ops={x['op']for x in c['steps']};self.assertFalse(ops&{'set_counter','set_damage','set_tapped','set_keyword','reset_death_history'});self.assertFalse(any(x.get('state')for x in c['setup']));self.assertEqual(c['steps'][-1],dict(op='assert_unused_choices',value=0))
    def test_local_profile_and_invalid_variants(self):
        self.assertTrue(m.PROFILE.is_relative_to(HERE));n='River Serpent';s=m.classify(self.oracle[n],m.RIVER);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=self.oracle[n]['oracle_text'],variants=['fake_history_0'])
        with self.assertRaises(ValueError):m.spec(d,self.oracle[n])

class MatrixGuards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from generate_cases import registry
        cls.rows={r['name']:r for r in registry()if r['kind']!='internal'};cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];cls.cases={}
        for c in m.PILOT_IDS:
            n=next(n for n,r in cls.rows.items()if r['csvid']==c);shape=m.classify(cls.oracle[n],c);v=m.variants(shape);d=dict(family=m.FAMILY,version=2,params=shape,oracle_text=cls.oracle[n]['oracle_text'],variants=v)
            for x in m.expand(n,c,d,shape,v,cls.rows,cls.oracle):cls.cases[x['name']]=x
    def case(self,c,mode,p=0):return self.cases[m.label(c,mode,p)]
    def test_all_scenes_both_seats(self):
        self.assertEqual(len(self.cases),sum(2*len(m.MODES[c])for c in m.PILOT_IDS))
        for c in m.PILOT_IDS:
            modes=m.MODES[c]
            for mode in modes:
                for p in(0,1):self.assertIn(m.label(c,mode,p),self.cases)
    def test_fresh_sources_have_no_intervening_turn_and_cannot_attack(self):
        for cid in m.PILOT_IDS:
            c=self.case(cid,'fresh');self.assertFalse(any(x['op']=='advance_scheduled_turn'for x in c['steps']));self.assertTrue(any(x['op']=='attack'and x['ref']=='source'and x['value']==0 for x in c['steps']))
    def test_all_casts_actual_legal_active_main_or_response(self):
        for c in self.cases.values():
            setup={x['ref']:x for x in c['setup']};active=None
            for s in c['steps']:
                if s['op']=='turn':active=s['player']
                if s['op']=='advance_scheduled_turn':active=s['value']
                if s['op']=='cast':
                    n=setup[s['ref']]['name']
                    if any(t in self.oracle[n]['type_line']for t in('Creature','Artifact','Enchantment')):self.assertEqual(active,setup[s['ref']]['player'],c['name'])
    def test_original_okk_transport_and_independent_blockers(self):
        c=self.case(m.OKK,'block_open');s=c['steps'];self.assertEqual([(x['ref'],x['other'])for x in s if x['op']=='block'],[('qualifier','ground'),('source','second_attacker')]);self.assertEqual(sum(x['op']=='combat_damage'for x in s),1)
        c=self.case(m.OKK,'equal_power');self.assertTrue(any(x['op']=='attack'and x['ref']=='source'and x['value']==0 for x in c['steps']))
    def test_life_loss_prevention_and_prior_turn_distinct(self):
        c=self.case(m.GOBLIN,'life_loss');self.assertEqual(next(x['name']for x in c['setup']if x['ref']=='damage_spell'),'Bump in the Night');self.assertFalse(any(x['op']=='choose_player'for x in c['steps']))
        c=self.case(m.GOBLIN,'prevented');self.assertTrue(any(x['op']=='cast_response'and x['ref']=='prevention'for x in c['steps']));self.assertTrue(any(x['op']=='attack'and x['value']==0 for x in c['steps']))
        c=self.case(m.GOBLIN,'prior_turn');s=c['steps'];i=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='damage_spell');self.assertEqual(sum(x['op']=='advance_scheduled_turn'for x in s[i:]),2)
    def test_octopus_attacker_aura_is_opponent_host(self):
        c=self.case(m.OCTOPUS,'attacker_aura');setup={x['ref']:x for x in c['setup']};self.assertEqual(setup['aura']['player'],0);self.assertEqual(setup['host']['player'],1);self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='host'and x.get('property')=='toughness'and x['value']==4 for x in c['steps']))
    def test_threshold_addition_is_real_paid_draw_spell(self):
        for cid,prior in((m.TERROR,6),(m.RIVER,4)):
            c=self.case(cid,'grave_transition');self.assertEqual(sum(x['zone']=='graveyard'for x in c['setup']),prior);self.assertTrue(any(x['op']=='cast'and x['ref']=='transition'for x in c['steps']));self.assertTrue(any(x['op']=='assert_zone'and x['zone']=='graveyard'and x['value']==prior+1 for x in c['steps']))
    def test_reentry_fresh_and_countered_costs(self):
        for cid in m.PILOT_IDS:
            c=self.case(cid,'reentry');s=c['steps'];self.assertEqual(sum(x['op']=='cast'and x['ref']=='source'for x in s),2);self.assertTrue(any(x['op']=='bind_hand'and x['ref']=='source'for x in s));self.assertTrue(any(x['op']=='attack'and x['ref']=='source'and x['value']==0 for x in s))
            c=self.case(cid,'countered');self.assertTrue(any(x['op']=='cast_response'and x['ref']=='counter'for x in c['steps']));self.assertFalse(any(x['op']=='choose_target'for x in c['steps']))
    def test_harbor_last_island_and_replay_and_no_synthetic_input(self):
        c=self.case(m.HARBOR,'after_last_defending_island');s=c['steps'];self.assertTrue(any(x['op']=='block'and x['value']==1 for x in s));self.assertTrue(any(x['op']=='assert_card'and x.get('ref')=='source'and x.get('property')=='attacking'and x['value']==1 for x in s))
        for c in self.cases.values():
            ops={x['op']for x in c['steps']};self.assertFalse(ops&{'set_counter','set_damage','set_tapped','set_keyword','reset_death_history'});self.assertEqual(c['steps'][-1],dict(op='assert_unused_choices',value=0))
            if '_replay_'in c['name']:self.assertTrue({'capture','record_state','ai_roundtrip','restore','assert_recorded_state'}<=ops)

class FollowerGuards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from generate_cases import registry
        cls.rows={r['name']:r for r in registry()if r['kind']!='internal'};cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];cls.cases=[]
        n='Mogg Toady';shape=m.classify(cls.oracle[n],m.MOGG);d=dict(family=m.FAMILY,version=2,params=shape,oracle_text=cls.oracle[n]['oracle_text'],variants=['own_more_0'])
        cls.cases=m.expand(n,m.MOGG,d,shape,d['variants'],cls.rows,cls.oracle)
    def test_same_whole_rules_and_substantive_callback_distinct_scalars(self):
        a,b=self.oracle['Goblin Goon'],self.oracle['Mogg Toady'];self.assertEqual(a['oracle_text'],b['oracle_text']);self.assertIn("can't block",b['oracle_text']);self.assertEqual(self.rows['Mogg Toady']['handler'],self.rows['Goblin Goon']['handler']);self.assertEqual((b['mana_cost'],b['power'],b['toughness']),('{1}{R}','2','2'))
    def test_actual_paid_source_and_zero_cost_qualifier(self):
        c=self.cases[0];s=c['steps'];self.assertEqual([x['ref']for x in s if x['op']=='cast'],['source','qualifier']);self.assertTrue(any(x['op']=='set_mana'and x['color']==0 and x['value']==1 for x in s));self.assertTrue(any(x['op']=='set_mana'and x['color']==4 and x['value']==1 for x in s));self.assertTrue(any(x['op']=='assert_life'and x['player']==1 and x['value']==18 for x in s))
    def test_strict_count_positive_has_two_owned_one_defending(self):
        c=self.cases[0];setup={x['ref']:x for x in c['setup']};self.assertEqual(setup['source']['player'],0);self.assertEqual(setup['qualifier']['name'],'Ornithopter');self.assertEqual(setup['qualifier']['player'],0);self.assertEqual(setup['ground']['name'],'Hill Giant');self.assertEqual(setup['ground']['player'],1);self.assertEqual(sum(x['op']=='advance_scheduled_turn'for x in c['steps']),2)
    def test_only_one_control_variant_is_enrolled_and_whole_pin_rejects(self):
        self.assertEqual(m.FOLLOW_CONTROL,[(4719,'own_more',0)]);r=copy.deepcopy(self.oracle['Mogg Toady']);r['oracle_text']=r['oracle_text'].splitlines()[0]
        with self.assertRaises(ValueError):m.classify(r,m.MOGG)

class FollowerMatrixGuards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from generate_cases import registry
        cls.rows={r['name']:r for r in registry()if r['kind']!='internal'};cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];n='Mogg Toady';s=m.classify(cls.oracle[n],m.MOGG);variants=m.variants(s);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=cls.oracle[n]['oracle_text'],variants=variants)
        cls.cases={x['name']:x for x in m.expand(n,m.MOGG,d,s,variants,cls.rows,cls.oracle)}
    def case(self,mode,p):return self.cases[m.label(m.MOGG,mode,p)]
    def test_complete_both_seat_scalar_matrix(self):
        self.assertEqual(m.MODES[m.MOGG],m.MODES[m.GOON]);self.assertEqual(len(self.cases),32)
        for p in(0,1):
            for mode in m.MODES[m.MOGG]:self.assertIn(m.label(m.MOGG,mode,p),self.cases)
    def test_real_block_positive_and_equal_count_negative(self):
        for p in(0,1):
            for mode,allowed in(('block_open',1),('block_unqualified',0)):
                c=self.case(mode,p);s=c['steps'];self.assertTrue(any(x['op']=='block'and x['ref']=='source'and x['value']==allowed for x in s));self.assertEqual(sum(x['op']=='combat_damage'for x in s),1)
                if allowed:
                    self.assertTrue(any(x['op']=='assert_zone_multiplicity'and x['zone']=='graveyard'and x['index']==m.MOGG and x['value']==1 for x in s))
    def test_actual_count_contrasts_attack_denial(self):
        for p in(0,1):
            for mode in('unqualified','equal_count','foe_more','noncreature','qualifier_removed'):
                self.assertTrue(any(x['op']=='attack'and x['ref']=='source'and x['value']==0 for x in self.case(mode,p)['steps']))
            self.assertTrue(any(x['op']=='attack'and x['ref']=='source'and x['value']==1 for x in self.case('tapped_qualifier',p)['steps']))
    def test_actual_removal_after_declaration_retains_attack(self):
        for p in(0,1):
            c=self.case('after_attack',p);s=c['steps'];i=next(i for i,x in enumerate(s)if x['op']=='finish_attackers');j=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='return');self.assertLess(i,j);self.assertTrue(any(x['op']=='assert_life'and x['player']==1-p and x['value']==18 for x in s[j:]))
    def test_actual_follower_identity_reentry_and_replay(self):
        for p in(0,1):
            c=self.case('reentry',p);self.assertTrue(any(x['op']=='bind_hand'and x['ref']=='source'and x['value']==4719 for x in c['steps']));self.assertFalse(any(x['op']=='bind_hand'and x['ref']=='source'and x['value']==6392 for x in c['steps']));self.assertEqual(sum(x['op']=='cast'and x['ref']=='source'for x in c['steps']),2)
            c=self.case('replay',p);self.assertTrue({'capture','record_state','ai_roundtrip','restore','assert_recorded_state'}<={x['op']for x in c['steps']})

if __name__=='__main__':unittest.main()
