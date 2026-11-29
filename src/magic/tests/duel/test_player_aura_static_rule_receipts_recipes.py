"""Self-contained ordinary discovery guards for actual player-Aura controls."""
from pathlib import Path
from copy import deepcopy
import sys,unittest
sys.dont_write_bytecode=True
ROOT=next(p for p in Path(__file__).resolve().parents if(p/'src/magic/tests/duel').is_dir())
sys.path[:0]=[str(Path(__file__).resolve().parent),str(ROOT/'src/magic/tests/duel')]
import player_aura_static_rule_receipts_recipes as m
class PlayerAuraControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=m.profiles();pins=p['sources']|p['witnesses'];cls.oracle={n:v['oracle']for n,v in pins.items()};cls.rows={n:v['registry']for n,v in pins.items()};cls.names={v['registry']['csvid']:n for n,v in p['sources'].items()}
    def board(self,cid):
        mode,p=m.CONTROL_VARIANTS[cid][0].rsplit('_',1);b=m.Board(self.rows[self.names[cid]],int(p),mode,self.rows,self.oracle);b.run();return b
    def declaration(self,cid):
        r=self.oracle[self.names[cid]];return dict(family=m.FAMILY,version=2,params=m.classify(r,cid),variants=m.variants(m.classify(r,cid)),oracle_text=r['oracle_text'])
    def test_exact_whole_Oracle_and_source_population(self):
        self.assertEqual(set(m.MODES),{12156,11914,12158,11918,17194});m.validate_witnesses(self.oracle,self.rows)
        o=deepcopy(self.oracle[self.names[m.SPLENDOR]]);o['oracle_text']=o['oracle_text'].replace('loyalty abilities','triggered abilities')
        with self.assertRaises(ValueError):m.spec(self.declaration(m.SPLENDOR),o)
    def test_typed_version_params_and_variants(self):
        o=self.oracle[self.names[m.BLOOD]]
        for edit in({'version':2.0},{'version':True},{'family':'wrong'},{'variants':[]},{'variants':['player_damage_0','player_damage_0']},{'variants':['fake_attack_0']}):
            d=self.declaration(m.BLOOD);d.update(edit)
            with self.assertRaises(ValueError):m.spec(d,o)
        d=self.declaration(m.BLOOD);d['params']['csvid']=float(m.BLOOD)
        with self.assertRaises(ValueError):m.spec(d,o)
    def test_witness_base_is_independent_pinned_Oracle(self):
        o=deepcopy(self.oracle);o['Grizzly Bears']['power']='3'
        with self.assertRaises(ValueError):m.validate_witnesses(o,self.rows)
    def test_real_paid_player_target_and_cleared_seeded_wallets(self):
        for cid in m.MODES:
            b=self.board(cid);s=b.steps;self.assertEqual(s[0],dict(op='turn',player=b.owner,value=0))
            self.assertEqual([(x['player'],x['color'],x['value'])for x in s[:16]if x['op']=='set_mana'],[(p,k,0)for p in(0,1)for k in range(6)])
            source=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='source');self.assertEqual(s[source-1],dict(op='choose_player',player=b.owner,value=b.foe))
            self.assertFalse(any(x['op']in('set_life','set_counter','set_history','set_card_state','set_color','can_cast','require_can_cast','can_target_creature')for x in s))
    def test_initial_life_observed_before_any_resource_effect(self):
        for cid in m.MODES:
            s=self.board(cid).steps;source=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='source')
            for p in(0,1):self.assertIn(dict(op='assert_life',player=p,value=20),s[:source])
    def test_Blood_replacement_actual_paid_Shock(self):
        b=self.board(m.BLOOD);self.assertEqual(b.life,[20,16]);self.assertEqual(b.damage_history[-1]['amount'],4)
        self.assertTrue(any(x['op']=='cast'and x['ref']=='hit'for x in b.steps));self.assertEqual(b.objects['hit']['zone'],'graveyard')
    def test_Hold_applies_to_recipient_not_Aura_controller(self):
        b=self.board(m.HOLD);self.assertEqual(b.owner,1);self.assertEqual(b.enchanted_player,0)
        self.assertEqual((b.stat('subject','power'),b.stat('subject','toughness')),(1,1));self.assertEqual((b.stat('caster_creature','power'),b.stat('caster_creature','toughness')),(5,4))
    def test_Exhaustion_actual_first_and_second_cast_with_real_history(self):
        b=self.board(m.EXHAUST);s=b.steps;casts=[(x['ref'],x['value'])for x in s if x['op']=='cast'];self.assertEqual(casts,[('source',1),('first',1),('second',0)])
        self.assertEqual(b.objects['first']['zone'],'graveyard');self.assertEqual(b.objects['second']['zone'],'hand');self.assertEqual(b.mana[b.enchanted_player],b.price('second'))
        self.assertEqual([o['name']for o in b.objects.values()if o['zone']=='hand'and o['name']in('Forest','Island')],['Forest','Island'])
        self.assertFalse(any(x['op']in('can_cast','require_can_cast')for x in s))
    def test_Nightly_Hunt_uses_real_requirement_and_actual_combat(self):
        b=self.board(m.HUNT);s=b.steps;self.assertEqual([x['value']for x in s if x['op']=='can_finish_attackers'],[0,1]);self.assertTrue(any(x['op']=='begin_required_attackers'for x in s));self.assertTrue(any(x['op']=='combat_damage'for x in s));self.assertEqual(b.life,[18,20]);self.assertTrue(b.tapped['subject'])
    def test_Splendor_actual_targetless_forbidden_activation_not_raw_query(self):
        b=self.board(m.SPLENDOR);s=b.steps;self.assertIn(dict(op='activate',ref='tome',value=0),s);self.assertFalse(any(x['op']=='can_activate'for x in s))
        self.assertEqual(b.mana[b.enchanted_player],[4,0,0,0,0,0]);self.assertFalse(b.tapped['tome']);self.assertEqual((b.stat('subject','power'),b.stat('subject','toughness')),(1,1))
    def test_scheduled_real_turn_untap_upkeep_provenance(self):
        for cid in m.MODES:
            s=self.board(cid).steps
            self.assertFalse(any(x['op']=='advance_turn'for x in s))
            for i,x in enumerate(s):
                if x['op']=='untap_step':self.assertEqual(s[i-1],dict(op='advance_scheduled_turn',value=x['player']))
                if x['op']=='upkeep_step':self.assertEqual(s[i-1],dict(op='untap_step',player=x['player']))
class WholeMatrix(PlayerAuraControls):
    def scene(self,cid,mode,owner=0):
        b=m.Board(self.rows[self.names[cid]],owner,mode,self.rows,self.oracle);b.run();return b
    def test_complete_real_matrix_both_controllers(self):
        for cid,modes in m.MODES.items():
            self.assertGreaterEqual(len(modes),14)
            for p in(0,1):
                for mode in modes:
                    b=self.scene(cid,mode,p)
                    self.assertFalse(any(x['op']in('set_life','set_counter','set_history','set_card_state','set_color','can_cast','require_can_cast','can_target_creature')for x in b.steps))
    def test_actual_countered_cast_and_payment_negatives(self):
        for cid in m.MODES:
            for mode in('unfunded','short','wrong_color'):
                b=self.scene(cid,mode);self.assertEqual(b.objects['source']['zone'],'hand');self.assertIn(dict(op='cast',ref='source',value=0),b.steps)
            b=self.scene(cid,'countered');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertTrue(any(x['op']=='cast_response'for x in b.steps))
    def test_real_mana_and_loyalty_exceptions_not_counter_setters(self):
        b=self.scene(m.SPLENDOR,'mana_exception');s=b.steps;i=next(i for i,x in enumerate(s)if x['op']=='activate'and x['ref']=='ring');j=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='sink')
        self.assertFalse(any(x['op']=='set_mana'for x in s[i+1:j]));self.assertTrue(b.tapped['ring']);self.assertEqual(b.mana[b.foe],[0]*6)
        b=self.scene(m.SPLENDOR,'loyalty_exception');self.assertTrue(any(x['op']=='activate'and x['ref']=='jace'and x['value']==1 for x in b.steps));self.assertIn(dict(op='assert_counter',ref='jace',counter_kind='loyalty',value=5),b.steps)
    def test_response_resolver_drains_parent_without_changing_turn(self):
        for seat in(0,1):
            b=self.scene(m.EXHAUST,'before_entry',seat);s=b.steps
            response=next(i for i,x in enumerate(s)if x['op']=='cast_response')
            resolution=next(i for i,x in enumerate(s)if x['op']=='resolve_response')
            deny=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='second')
            self.assertFalse(any(x['op']in('turn','advance_turn','advance_scheduled_turn','cleanup','untap_step','upkeep_step')for x in s[response:deny]))
            self.assertEqual(next(x for x in s[resolution+1:]if x['op']=='assert_stack'),dict(op='assert_stack',value=0))
            self.assertEqual(b.oracle[b.objects['second']['name']]['type_line'],'Instant')
    def test_self_enchant_cast_is_real_same_turn_history(self):
        for seat in(0,1):
            b=self.scene(m.EXHAUST,'self_player',seat);s=b.steps
            a=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='source');z=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='second')
            self.assertEqual(b.enchanted_player,seat);self.assertEqual(b.objects['second']['player'],seat)
            self.assertFalse(any(x['op']in('advance_turn','advance_scheduled_turn','turn','cleanup')for x in s[a:z]))
    def test_history_contrasts_use_actual_casts_and_real_land(self):
        for mode in('before_entry','countered_first','next_turn','land_not_spell','failed_not_cast','self_player','other_player'):
            b=self.scene(m.EXHAUST,mode);self.assertTrue(any(x['op']=='cast'for x in b.steps))
        self.assertIn(dict(op='play_land',ref='land',value=1),self.scene(m.EXHAUST,'land_not_spell').steps)
        b=self.scene(m.EXHAUST,'before_entry');self.assertLess(next(i for i,x in enumerate(b.steps)if x['op']=='cast_response'),next(i for i,x in enumerate(b.steps)if x['op']=='cast'and x['ref']=='second'))
    def test_required_attack_exemptions_and_haste_are_real_actions(self):
        for mode in('tapped_exempt','fresh_exempt','fresh_haste','defender_exempt','two_eligible','one_omitted'):
            b=self.scene(m.HUNT,mode);self.assertTrue(any(x['op']=='begin_required_attackers'for x in b.steps))
        b=self.scene(m.HUNT,'fresh_exempt');self.assertIn(dict(op='cast',ref='subject',value=1),b.steps);self.assertFalse(any(x['op']=='attack'for x in b.steps))
        b=self.scene(m.HUNT,'fresh_haste');self.assertIn(dict(op='attack',ref='subject',value=1),b.steps)
    def test_damage_double_excludes_life_loss_and_creature(self):
        b=self.scene(m.BLOOD,'life_loss');self.assertEqual(b.life,[20,18]);self.assertEqual(b.damage_history,[])
        b=self.scene(m.BLOOD,'creature_damage');self.assertEqual(b.damage_history[-1]['amount'],2);self.assertEqual(b.life,[20,20])
    def test_self_player_and_real_controller_change(self):
        b=self.scene(m.HOLD,'self_player');self.assertEqual(b.enchanted_player,0);self.assertEqual(b.stat('subject','power'),1)
        b=self.scene(m.HOLD,'change_control');self.assertEqual(b.original_players['subject'],1);self.assertEqual(b.objects['subject']['player'],0);self.assertEqual(b.stat('subject','power'),2);self.assertTrue(any(x['op']=='bind_permanent'for x in b.steps))
if __name__=='__main__':unittest.main()

