"""Self-contained draft source/fixture guards, never engine or archive generation."""
from pathlib import Path
from copy import deepcopy
import json,sys,unittest
sys.dont_write_bytecode=True
ROOT=next(p for p in Path(__file__).resolve().parents if(p/'src/magic/tests/duel').is_dir())
sys.path[:0]=[str(Path(__file__).resolve().parent),str(ROOT/'src/magic/tests/duel')]
import aura_damage_protection_and_replacement_recipes as m

class AuraProtectionDraft(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        d=m.profiles();pins=d['sources']|d['witnesses'];cls.oracle={n:v['oracle']for n,v in pins.items()};cls.rows={n:v['registry']for n,v in pins.items()};cls.names={v['registry']['csvid']:n for n,v in d['sources'].items()}
    def board(self,cid):
        b=m.Board(self.rows[self.names[cid]],0,m.SCENES[cid],self.rows,self.oracle);b.run();return b
    def test_whole_six_normal_sources_and_drift_rejection(self):
        self.assertTrue(m.CONTROL_ONLY);m.validate_witnesses(self.oracle,self.rows);self.assertEqual(set(m.MODES),{41,1889,3847,10434,11042,15541})
        for cid,n in self.names.items():
            o=self.oracle[n];shape=m.classify(o,cid);d=dict(family=m.FAMILY,version=2,params=shape,variants=m.variants(shape),oracle_text=o['oracle_text']);m.spec(d,o)
            for change in({'version':True},{'version':2.0},{'params':dict(shape,csvid=True)},{'variants':['made_up_0']}):
                x=deepcopy(d);x.update(change)
                with self.assertRaises(ValueError):m.spec(x,o)
            x=deepcopy(o);x['oracle_text']+=' changed'
            with self.assertRaises(ValueError):m.spec(d,x)
    def test_all_six_home_declarations_are_exact_source_models(self):
        for cid,n in self.names.items():
            homes=list((m.PROFILE.parent/f'cases/cards/{cid//100:03d}').glob(f'{cid:05d}-*.json'));self.assertEqual(len(homes),1);h=json.loads(homes[0].read_text(encoding='utf8'));self.assertEqual(h['card'],n);self.assertEqual(h['csvid'],cid);self.assertEqual(len(h['recipes']),1);m.spec(h['recipes'][0],self.oracle[n])
    def test_current_Oracle_registry_records_match_explicit_utf8(self):
        import generate_cases
        oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_text(encoding='utf8'))['cards'];rows={r['name']:r for r in generate_cases.registry()if r['kind']!='internal'}
        for n in self.oracle:self.assertEqual(self.oracle[n],oracle[n]);self.assertEqual(self.rows[n],rows[n])
    def test_paid_actions_real_aging_no_synthetic_damage_or_keyword_alias(self):
        for cid in m.MODES:
            b=self.board(cid);self.assertEqual([(s['player'],s['color'],s['value'])for s in b.steps[:16]if s['op']=='set_mana'],[(p,c,0)for p in(0,1)for c in range(6)])
            self.assertEqual([s['value']for s in b.steps if s['op']=='advance_scheduled_turn'],[1,0])
            self.assertFalse(any(s['op']in('set_counter','set_life','set_history','set_card_state','set_color','set_tapped','set_attachment','can_target_creature','activate_granted_mana')for s in b.steps))
            self.assertFalse(any(s.get('property')in('is_basic','is_land','indestructible','sleight')for s in b.steps));self.assertEqual(b.mana,[m.ZERO,m.ZERO])
            self.assertIn(dict(op='cast',ref='source',value=1),b.steps)
    def test_Consecrate_existing_Aura_and_destroy_survival(self):
        b=self.board(m.CONSECRATE);self.assertTrue(b.live('host')and b.live('source'));self.assertEqual(b.objects['host']['name'],'Forest');self.assertEqual(b.objects['old_aura']['zone'],'graveyard');self.assertEqual(b.objects['rain']['zone'],'graveyard');self.assertFalse(b.tapped['host']);self.assertEqual(b.life,[20,20])
        self.assertIn(dict(op='cast',ref='old_aura',value=1),b.steps);self.assertIn(dict(op='choose_target',ref='host',player=0),b.steps)
    def test_chromatic_actual_color_damage_and_independent_fee_progression(self):
        b=self.board(m.CHROMATIC);self.assertEqual(b.marks['host'],3);self.assertTrue(b.live('host')and b.live('source'));self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(0,8));self.assertEqual([s['value']for s in b.steps if s['op']=='choose_color'],[4,2,4])
        self.assertEqual(sum(s==dict(op='activate',ref='source',value=1)for s in b.steps),2);self.assertIn(dict(op='require_can_activate',ref='source',value=0),b.steps);self.assertFalse(any(s['op']=='assert_counter'for s in b.steps))
        fees=[]
        for i,s in enumerate(b.steps):
            if s==dict(op='require_can_activate',ref='source',value=1):
                fee=next(x['value']for x in reversed(b.steps[:i])if x['op']=='set_mana'and x['player']==0 and x['color']==0);fees.append(fee)
        self.assertEqual(fees,[1,2])
    def test_Pariah_you_is_Aura_controller_and_life_loss_is_not_damage(self):
        b=self.board(m.PARIAH);self.assertEqual(b.objects['host']['player'],1);self.assertEqual(b.objects['source']['player'],0);self.assertEqual(b.life,[18,17]);self.assertEqual(b.marks['host'],3)
        self.assertEqual(sum(o['zone']=='hand'and o['player']==0 for o in b.objects.values()),2);self.assertEqual(sum(o['zone']=='library'and o['player']==0 for o in b.objects.values()),4);self.assertEqual(b.objects['life_loss']['zone'],'graveyard')
    def test_indestructible_lethal_damage_retained_then_source_loss_kills(self):
        b=self.board(m.INDESTRUCTIBILITY);self.assertEqual(b.marks['host'],3);self.assertEqual(b.objects['host']['zone'],'graveyard');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['murder']['zone'],'graveyard');self.assertEqual(b.objects['bolt']['zone'],'graveyard')
        self.assertIn(dict(op='assert_card',ref='host',property='damage',value=3),b.steps);self.assertEqual(b.life,[20,20])
    def test_Umbra_paid_damage_draw_actual_untap_and_damage_clearing(self):
        b=self.board(m.SNAKE);self.assertTrue(b.live('host'));self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.marks['host'],0);self.assertEqual(b.life,[20,18]);self.assertTrue(b.tapped['host']and b.tapped['damage_source']);self.assertEqual((b.stat('host','power'),b.stat('host','toughness')),(1,1))
        self.assertEqual(sum(s['op']=='choose_trigger_source'for s in b.steps),1);self.assertEqual(sum(o['zone']=='hand'and o['player']==0 for o in b.objects.values()),1);self.assertIn(dict(op='assert_card',ref='host',property='damage',value=1),b.steps)
        self.assertIn(dict(op='choose_dialog',player=0,value=1),b.steps);self.assertIn(dict(op='require_can_activate',ref='host',value=1),b.steps);self.assertIn(dict(op='activate',ref='damage_source',value=1),b.steps)
    def test_optional_entry_rebind_proves_old_new_host_protection(self):
        b=self.board(m.FAITH);self.assertEqual(b.attached['source'],'entrant');self.assertEqual(b.objects['host']['zone'],'graveyard');self.assertTrue(b.live('source')and b.live('entrant'));self.assertEqual((b.stat('entrant','power'),b.stat('entrant','toughness')),(3,3));self.assertEqual(b.life,[20,20])
        self.assertIn(dict(op='cast',ref='entrant',value=1),b.steps);self.assertEqual([s for s in b.steps if s['op']=='choose_trigger_source'],[dict(op='choose_trigger_source',ref='source',player=0)])
    def test_draft_limits_no_inferred_known_or_checkpoint(self):
        gaps=' '.join(m.GAPS);self.assertIn('not complete card acceptance',gaps);self.assertIn('no observed Native/Wasm',gaps);self.assertIn('AI optional',gaps);self.assertIn('No sleight counter observer',gaps);self.assertIn('without a fabricated counter alias',gaps.lower())
    def scene(self,cid,mode,p=0):
        b=m.Board(self.rows[self.names[cid]],p,mode,self.rows,self.oracle);b.run();return b
    def test_all_matrix_steps_are_real_and_noninstant_casts_have_legal_turns(self):
        count=0
        for cid,n in self.names.items():
            variants=m.variants(m.classify(self.oracle[n],cid));self.assertEqual(len(variants),len(set(variants)))
            for variant in variants:
                mode,p=variant.rsplit('_',1);b=self.scene(cid,mode,int(p));count+=1;active=int(p)
                for s in b.steps:
                    self.assertNotIn(s['op'],('set_life','set_counter','set_tapped','set_history','set_card_state','set_color','set_attachment','can_target_creature','activate_granted_mana','assert_counter'))
                    if s['op']=='turn':active=s['player']
                    if s['op']=='advance_scheduled_turn':active=s['value']
                    if s['op']=='cast':
                        obj=b.objects[s['ref']];record=self.oracle[obj['name']]
                        if 'Instant'not in record['type_line']:self.assertEqual(obj['player'],active,(cid,variant,s))
        self.assertEqual(count,197)
    def test_real_source_target_loss_counter_replay_and_short_boundaries(self):
        for cid in m.MODES:
            for mode in('countered','target_lost'):
                b=self.scene(cid,mode);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertIn(dict(op='resolve_response'),b.steps)
                if mode=='target_lost':self.assertEqual(b.objects['host']['zone'],'hand')
                self.assertEqual([s for s in b.steps if s['op']=='choose_color'],[dict(op='choose_color',player=0,value=4)]if cid==m.CHROMATIC and mode=='target_lost'else[])
            b=self.scene(cid,'replay');self.assertIn(dict(op='bind_hand_copy',ref='source',player=0,index=0,value=cid),b.steps);self.assertEqual(sum(s==dict(op='cast',ref='source',value=1)for s in b.steps),2)
            short=self.scene(cid,'short');self.assertEqual(short.objects['source']['zone'],'hand');self.assertIn(dict(op='cast',ref='source',value=0),short.steps)
    def test_sole_ineligible_type_cases_have_no_other_legal_target(self):
        for cid in m.MODES:
            b=self.scene(cid,'wrong_type');self.assertIn(dict(op='require_can_cast',ref='source',value=0),b.steps);self.assertIn(dict(op='cast',ref='source',value=0),b.steps)
            live=[o for o in b.objects.values()if o['zone']=='battlefield']
            if cid==m.INDESTRUCTIBILITY:self.assertEqual(live,[])
            elif cid==m.CONSECRATE:self.assertTrue(all('Land'not in self.oracle[o['name']]['type_line']for o in live))
            else:self.assertTrue(all('Creature'not in self.oracle[o['name']]['type_line']for o in live))
    def test_Consecrate_foreign_mana_and_other_land_scope(self):
        for p in(0,1):
            foreign=self.scene(m.CONSECRATE,'foreign_host',p);self.assertEqual(foreign.objects['host']['player'],1-p);self.assertTrue(foreign.live('host')and foreign.live('source'))
            other=self.scene(m.CONSECRATE,'other_land',p);self.assertEqual(other.objects['other_land']['zone'],'graveyard');self.assertTrue(other.live('host'))
            mana=self.scene(m.CONSECRATE,'mana_retained',p);i=next(i for i,s in enumerate(mana.steps)if s==dict(op='activate',ref='host',value=1));self.assertFalse(any(s['op']=='set_mana'for s in mana.steps[i:]));self.assertTrue(mana.tapped['host']);self.assertEqual(mana.mana,[m.ZERO,m.ZERO]);self.assertEqual(mana.objects['spender']['zone'],'graveyard')
    def test_Consecrate_old_Aura_leaves_before_first_post_resolution_receipt(self):
        for p in (0,1):
            b=self.scene(m.CONSECRATE,'existing_aura',p)
            cast=next(i for i,s in enumerate(b.steps)if s==dict(op='cast',ref='source',value=1))
            resolved=next(i for i in range(cast+1,len(b.steps))if b.steps[i]['op']=='resolve')
            next_action=next(i for i in range(resolved+1,len(b.steps))if b.steps[i]['op']=='cast')
            receipts=b.steps[resolved+1:next_action]
            self.assertFalse(any(s.get('op')=='require_card'and s.get('ref')=='old_aura'for s in receipts))
            self.assertIn(dict(op='assert_zone_multiplicity',player=p,zone='graveyard',index=12862,value=1),receipts)
    def test_all_five_color_choices_and_independent_damage_scope(self):
        for mode,color in(('red_prevention',4),('red_excluded',2),('choose_black',1),('choose_green',3),('choose_white',5)):
            b=self.scene(m.CHROMATIC,mode);self.assertEqual([s['value']for s in b.steps if s['op']=='choose_color'],[color]);self.assertEqual(b.marks.get('host',0),0 if color==4 else 3)
        blue=self.scene(m.CHROMATIC,'blue_prevention');self.assertEqual(blue.marks.get('host',0),0);self.assertTrue(blue.tapped['damage_source'])
        player=self.scene(m.CHROMATIC,'other_player');self.assertEqual(player.life,[20,17]);self.assertEqual(player.marks.get('host',0),0)
        removed=self.scene(m.CHROMATIC,'source_removed');self.assertEqual(removed.marks['host'],3);self.assertEqual(removed.objects['source']['zone'],'graveyard')
    def test_Pariah_damage_life_loss_and_lethal_recipient_are_distinct(self):
        for p in(0,1):
            foreign=self.scene(m.PARIAH,'foreign_host',p);self.assertEqual(foreign.objects['host']['player'],1-p);self.assertEqual(foreign.life,[20,20]);self.assertEqual(foreign.marks['host'],3)
            loss=self.scene(m.PARIAH,'life_loss',p);self.assertEqual(loss.life[p],18);self.assertEqual(loss.marks.get('host',0),0)
            lethal=self.scene(m.PARIAH,'lethal_redirect',p);self.assertEqual(lethal.life,[20,20]);self.assertEqual(lethal.objects['host']['zone'],'graveyard');self.assertEqual(lethal.objects['source']['zone'],'graveyard')
            removed=self.scene(m.PARIAH,'source_removed',p);self.assertEqual(removed.life[p],17);self.assertEqual(removed.marks.get('host',0),0)
    def test_indestructible_any_permanent_and_true_exceptions(self):
        for mode in('artifact_survives','land_survives','destroy','lethal'):
            b=self.scene(m.INDESTRUCTIBILITY,mode);self.assertTrue(b.live('host')and b.live('source'))
        self.assertEqual(self.scene(m.INDESTRUCTIBILITY,'lethal').marks['host'],3)
        for cid in(m.INDESTRUCTIBILITY,m.SNAKE,m.FAITH):
            for mode in('sacrifice','zero_toughness','exile'):
                b=self.scene(cid,mode);self.assertEqual(b.objects['host']['zone'],'exile'if mode=='exile'else'graveyard');self.assertEqual(b.objects['source']['zone'],'graveyard')
    def test_actual_combat_prevention_redirect_and_Umbra_state(self):
        colorless=self.scene(m.CHROMATIC,'combat_colorless');self.assertEqual(colorless.marks['host'],4);self.assertEqual(colorless.life,[20,20])
        red=self.scene(m.CHROMATIC,'combat_red');self.assertEqual(red.marks.get('host',0),0)
        pariah=self.scene(m.PARIAH,'combat_foreign');self.assertEqual(pariah.life,[20,20]);self.assertEqual(pariah.marks['host'],3);self.assertEqual(pariah.objects['host']['player'],1)
        ind=self.scene(m.INDESTRUCTIBILITY,'combat');self.assertEqual((ind.marks['host'],ind.marks['attacker']),(3,2));self.assertTrue(ind.live('host'))
        armor=self.scene(m.SNAKE,'combat_armor');self.assertTrue(armor.live('host'));self.assertEqual(armor.marks['host'],0);self.assertTrue(armor.tapped['host']);self.assertEqual(armor.objects['source']['zone'],'graveyard');self.assertEqual(armor.objects['blocker']['zone'],'graveyard');self.assertIn(dict(op='assert_card',ref='host',property='attacking',value=1),armor.steps)
    def test_Snake_actual_optional_accept_decline_and_prevented_combat(self):
        draw=self.scene(m.SNAKE,'combat_draw');self.assertEqual(draw.life,[20,17]);self.assertEqual(sum(o['zone']=='hand'and o['player']==0 for o in draw.objects.values()),1);self.assertIn(dict(op='choose_trigger_source',ref='source',player=0),draw.steps)
        for mode in('combat_prevented','decline_draw'):
            b=self.scene(m.SNAKE,mode);self.assertFalse(any(s['op']=='choose_trigger_source'for s in b.steps));self.assertEqual(sum(o['zone']=='library'and o['player']==0 for o in b.objects.values()),6)
        self.assertEqual(self.scene(m.SNAKE,'combat_prevented').life,[20,20]);self.assertEqual(self.scene(m.SNAKE,'decline_draw').life,[20,19])
    def test_Faith_human_foreign_entry_and_nontarget_shroud_receipts(self):
        for mode,accept in(('entry_accept',True),('entry_decline',False),('foreign_entry_accept',True),('foreign_entry_decline',False)):
            b=self.scene(m.FAITH,mode);self.assertEqual(b.attached['source'],'entrant'if accept else'host');self.assertEqual(b.objects['host']['zone'],'graveyard'if accept else'battlefield');self.assertEqual(b.objects['entrant']['zone'],'battlefield'if accept else'graveyard')
            self.assertEqual(sum(s['op']=='choose_trigger_source'for s in b.steps),int(accept))
        b=self.scene(m.FAITH,'shroud_entry');self.assertEqual(b.objects['entrant']['name'],'Deadly Insect');self.assertEqual(b.attached['source'],'entrant');self.assertTrue(b.live('source')and b.live('entrant'));self.assertEqual(b.marks['entrant'],2);self.assertEqual(b.objects['host']['zone'],'graveyard');self.assertFalse(any(s['op']=='choose_target'and s.get('ref')=='entrant'for s in b.steps))
    def test_new_holds_never_turn_optional_AI_or_missing_observers_into_Known(self):
        text=' '.join(m.MATRIX_GAPS);self.assertIn('No COUNTER_SLEIGHT alias',text);self.assertIn('No forced AI optional',text);self.assertIn('kill-code trigger remains held',text);self.assertIn('not the absence of an unrequested optional',text)

if __name__=='__main__':unittest.main()
