"""Focused whole-record, payment and genuine combat/lifecycle model guards."""
from copy import deepcopy
import unittest
import equipment_static_combat_conditions_recipes as m

class EquipmentConditions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=m.profiles();cls.oracle={n:v['oracle']for n,v in(p['sources']|p['witnesses']).items()};cls.rows={n:v['registry']for n,v in(p['sources']|p['witnesses']).items()}
        cls.names={v['registry']['csvid']:n for n,v in p['sources'].items()}
    def board(self,cid,mode='equip',p=0):
        b=m.Board(self.rows[self.names[cid]],p,mode,self.rows,self.oracle);b.run();return b
    def declaration(self,cid):
        r=self.oracle[self.names[cid]];shape=m.classify(r,cid)
        return dict(family=m.FAMILY,version=2,params=shape,variants=m.variants(shape),oracle_text=r['oracle_text'])
    def test_exact_pilot_population(self):
        self.assertEqual(m.PILOT_IDS,{12305,11896,11768,12068,11243,6827,6831,11079});self.assertEqual(len(m.MODES),20);m.validate_witnesses(self.oracle,self.rows)
    def test_complete_Oracle_and_witness_pin(self):
        r=deepcopy(self.oracle[self.names[m.CLEAVER]]);r['oracle_text']=r['oracle_text'].replace('Human','Angel')
        with self.assertRaises(ValueError):m.spec(self.declaration(m.CLEAVER),r)
        o=deepcopy(self.oracle);o['Wall of Wood']['power']='1'
        with self.assertRaises(ValueError):m.validate_witnesses(o,self.rows)
    def test_exact_JSON_types_and_variants(self):
        c=m.HELM;r=self.oracle[self.names[c]]
        for change in({'version':2.0},{'version':True},{'family':'other'},{'params':dict(csvid=c,printed_cost=r['mana_cost'],equip_generic=1.0)},
                       {'params':dict(csvid=float(c),printed_cost=r['mana_cost'],equip_generic=1)},{'variants':[]},{'variants':['equip_0','equip_0']},{'variants':['unknown_0']}):
            d=self.declaration(c);d.update(change)
            with self.assertRaises(ValueError):m.spec(d,r)
    def test_every_case_clears_seeded_pools_and_uses_actual_cast(self):
        for c in m.MODES:
            for v in m.variants(dict(csvid=c)):
                mode,p=v.rsplit('_',1);b=self.board(c,mode,int(p))
                self.assertEqual([x['value']for x in b.steps[2:8]],[0]*6);self.assertEqual([x['value']for x in b.steps[9:15]],[0]*6)
                self.assertTrue(any(x['op']=='cast'and x.get('ref')=='source'and x['value']==int(mode!='unfunded')for x in b.steps))
                self.assertFalse(any(x['op']in('require_can_cast','set_counter','set_history','set_card_state')for x in b.steps))
    def test_short_means_no_available_mana_sources(self):
        for c in m.MODES:
            for p in(0,1):
                b=self.board(c,'short_equip',p)
                for o in b.objects.values():
                    if o['player']==p and o['zone']=='battlefield':
                        self.assertNotIn('Land',self.oracle[o['name']]['type_line']);self.assertNotIn('Add {',self.oracle[o['name']]['oracle_text'])
                self.assertEqual(b.mana[p],[m.EQUIP[c]-1,0,0,0,0,0]);self.assertIsNone(b.equipped)
    def test_equip_pays_and_can_move(self):
        for c in m.MODES:
            b=self.board(c);self.assertEqual(b.equipped,'host');self.assertEqual(b.mana,[[0]*6,[0]*6])
            self.assertTrue(any(s['op']=='activate'and s['ref']=='source'and s['value']==1 for s in b.steps))
            b=self.board(c,'move');self.assertEqual(b.equipped,'other');self.assertEqual(b.bonus('host'),[0,0])
    def test_arms_additive_shared_enum_traits_and_flying(self):
        b=self.board(m.ARMS);checks=[s for s in b.steps if s['op']=='assert_matching_permanents']
        self.assertTrue(any(s['property']=='color'and s['value']==40 for s in checks));self.assertTrue(any(s['property']=='subtype_Angel'and s['value']==1 for s in checks))
        self.assertTrue(any(s['property']=='subtype_Bear'and s['value']==1 for s in checks))
        self.assertEqual(self.board(m.ARMS,'flying').life,[20,16]);self.assertEqual(self.board(m.ARMS,'lost_flying').life,[20,20])
    def test_lifelink_is_conditional_and_damage_caused(self):
        self.assertEqual(self.board(m.CLEAVER,'human_hit').life,[24,16]);self.assertEqual(self.board(m.CLEAVER,'nonhuman_hit').life,[20,15])
        self.assertEqual(self.board(m.CLEAVER,'fresh').life,[20,20])
    def test_legendary_hexproof_uses_actual_actor_spell_refs(self):
        b=self.board(m.HELM,'legendary');queries=[(s['ref'],s['value'])for s in b.steps if s['op']=='can_target_creature']
        self.assertIn(('foe_probe',0),queries);self.assertIn(('own_probe',1),queries)
        b=self.board(m.HELM,'lost_hexproof');self.assertEqual([(s['ref'],s['value'])for s in b.steps if s['op']=='can_target_creature'][-2:],[('own_probe',1),('foe_probe',1)])
        b=self.board(m.HELM,'self_buff');self.assertEqual(b.objects['growth']['zone'],'graveyard');self.assertEqual(b.temp,{})
    def test_first_strike_human_and_nonhuman_real_damage(self):
        for mode in('first_strike','nonhuman'):
            b=self.board(m.PITCHFORK,mode);self.assertEqual(b.objects['away']['zone'],'graveyard')
            self.assertTrue(any(s['op']=='assert_card'and s.get('ref')=='host'and s.get('property')=='damage'and s['value']==0 for s in b.steps))
        self.assertEqual(self.board(m.PITCHFORK).bonus('host'),[1,1]);self.assertEqual(self.board(m.PITCHFORK,'nonhuman').bonus('host'),[0,0])
    def test_capacity_commits_declaration_without_positive_power_allocation(self):
        b=self.board(m.CIRCLET,'capacity');self.assertEqual(self.oracle[b.objects['host']['name']]['power'],'0')
        self.assertFalse(any(s['op']=='combat_damage'for s in b.steps))
        self.assertTrue(any(s['op']=='assert_card'and s.get('property')=='blocking_count'and s['value']==2 for s in b.steps))
        b=self.board(m.CIRCLET,'repeat_capacity');self.assertEqual(sum(s['op']=='combat_damage'for s in b.steps),1)
        self.assertEqual(sum(s['op']=='begin_attackers'for s in b.steps),2)
    def test_max_one_wrapper_rejects_second_and_retains_legal_first(self):
        b=self.board(m.HORNS,'overblocked');blocks=[s for s in b.steps if s['op']=='block'];self.assertEqual([s['value']for s in blocks],[1,0])
        self.assertTrue(any(s['op']=='assert_card'and s.get('ref')=='host'and s.get('property')=='blocked'and s['value']==1 for s in b.steps))
        self.assertEqual(b.life,[20,15]);self.assertEqual(b.objects['away']['zone'],'graveyard');self.assertEqual(b.objects['away2']['zone'],'battlefield')
        self.assertEqual(self.board(m.HORNS,'single_block').life,[20,15])
    def test_no_untap_is_real_step_scoped_and_removable(self):
        self.assertTrue(self.board(m.GAUNTLETS,'skip_untap').tapped['host'])
        self.assertFalse(self.board(m.GAUNTLETS,'free_untap').tapped['host'])
        self.assertFalse(self.board(m.GAUNTLETS,'removed_untap').tapped['host'])
        self.assertFalse(self.board(m.GAUNTLETS,'moved_untap').tapped['host'])
    def test_defender_permission_does_not_forge_attack_or_haste(self):
        self.assertEqual(self.board(m.CHARIOT,'attack').life,[20,18]);self.assertEqual(self.board(m.CHARIOT,'nonwall_defender').life,[20,18])
        self.assertEqual(self.board(m.CHARIOT,'bare_defender').life,[20,20]);self.assertEqual(self.board(m.CHARIOT,'fresh').life,[20,20])
        self.assertTrue(any(s['op']=='attack'and s['value']==0 for s in self.board(m.CHARIOT,'remove').steps))
    def test_conditional_vigilance_is_observed_in_actual_attack(self):
        self.assertFalse(self.board(m.BRACERS,'human_hit').tapped['host']);self.assertFalse(self.board(m.BRACERS,'angel').tapped['host'])
        self.assertTrue(self.board(m.BRACERS,'nonhuman_hit').tapped['host'])
        self.assertFalse(self.board(m.CENSER,'nonhuman_hit').tapped['host'])
    def test_human_bonus_boundaries_and_tenza_independent_conditions(self):
        for cid,human,other in((m.MATTOCK,[2,2],[1,1]),(m.DAGGER,[3,0],[2,0]),(m.CENSER,[2,1],[1,1])):
            self.assertEqual(self.board(cid,'human_hit').bonus('host'),human);self.assertEqual(self.board(cid,'nonhuman_hit').bonus('host'),other)
        self.assertEqual(self.board(m.TENZA).bonus('host'),[1,1]);self.assertEqual(self.board(m.TENZA,'legendary').bonus('host'),[3,3])
        self.assertEqual(self.board(m.TENZA,'red').life,[20,19]);self.assertEqual(self.board(m.TENZA,'redlegendary').life,[20,16])
    def test_cannot_block_and_removal_use_real_declarations(self):
        for mode,want in(('cannot_block',0),('removed_block',1)):
            b=self.board(m.CARAPACE,mode);self.assertTrue(any(s['op']=='block'and s['value']==want for s in b.steps))
    def test_evasion_predicates_cover_color_artifact_wall_and_flying(self):
        for cid,mode,want in((m.HOOD,'offcolor',0),(m.HOOD,'shared_color',1),(m.HOOD,'artifact',1),
                            (m.PROWLER,'wall',1),(m.PROWLER,'nonwall_defender',0),(m.STAFF,'flying_blocker',0),(m.STAFF,'reach_blocker',1)):
            b=self.board(cid,mode);self.assertTrue(any(s['op']=='block'and s['value']==want for s in b.steps))
    def test_vanguard_reuses_real_additional_block_transport(self):
        b=self.board(m.VANGUARD,'repeat_capacity');self.assertEqual(b.bonus('host'),[0,3])
        self.assertEqual(sum(s['op']=='begin_attackers'for s in b.steps),2)
        self.assertTrue(any(s['op']=='assert_card'and s.get('property')=='blocking_count'and s['value']==2 for s in b.steps))
    def test_shroud_queries_and_nonbasic_landwalk_scope(self):
        b=self.board(m.CLOAK,'ground_blocker');qs=[(s['ref'],s['value'])for s in b.steps if s['op']=='can_target_creature']
        self.assertIn(('own_probe',0),qs);self.assertIn(('foe_probe',0),qs)
        for mode,want in(('basic',1),('nonbasic',0),('basic_types',0),('own_only',1),('removed_land',1)):
            b=self.board(m.BOOTS,mode);self.assertTrue(any(s['op']=='block'and s['value']==want for s in b.steps))
    def test_seeded_enters_tapped_land_is_observed_until_real_untap(self):
        for p in(0,1):
            for mode,ref in(('nonbasic','defland'),('own_only','ownland'),('removed_land','defland')):
                b=self.board(m.BOOTS,mode,p);observations=[s['value']for s in b.steps if s['op']=='assert_card'and s.get('ref')==ref and s.get('property')=='tapped']
                self.assertEqual(observations[:2],[1,1])
                self.assertFalse(any('state'in s for s in b.setup))
            self.assertEqual(self.board(m.BOOTS,'basic_types',p).oracle['Tropical Island']['type_line'],'Land — Forest Island')
    def test_actual_turn_readiness_and_replay(self):
        for c in m.MODES:
            b=self.board(c,'replay');self.assertEqual(sum(s['op']=='restore'for s in b.steps),1)
            self.assertTrue(any(s['op']=='assert_recorded_state'for s in b.steps))
            for v in m.variants(dict(csvid=c)):
                mode,p=v.rsplit('_',1);s=self.board(c,mode,int(p)).steps
                for i,x in enumerate(s):
                    if x['op']=='untap_step':self.assertEqual(s[i-1],dict(op='advance_turn'));self.assertEqual(set(x),{'op','player'})

if __name__=='__main__':unittest.main()
