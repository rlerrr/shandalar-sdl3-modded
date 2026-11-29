"""Self-contained discovery guards for whole records and real action plans."""
import copy,importlib.util,sys,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel').is_dir())
DUEL=ROOT/'src/magic/tests/duel'
sys.path[:0]=[str(HERE),str(DUEL)]
_spec=importlib.util.spec_from_file_location('_guarded_hand_draw_exchange_recipe',HERE/'hand_draw_exchange_spells_recipes.py')
m=importlib.util.module_from_spec(_spec);sys.modules[_spec.name]=m;_spec.loader.exec_module(m)
class Contract(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.p=m.pins();cls.oracle={n:p['oracle'] for group in ('sources','witnesses') for n,p in cls.p[group].items()};cls.rows={n:p['registry'] for group in ('sources','witnesses') for n,p in cls.p[group].items()}
 def source(self,cid):return next((n,p) for n,p in self.p['sources'].items() if p['registry']['csvid']==cid)
 def scene(self,cid,mode,p=0):
  n,r=self.source(cid);b=m.Scene(r['registry'],p,mode,self.rows,self.oracle);b.play();return b
 def declaration(self,cid):
  n,p=self.source(cid);s=dict(csvid=cid,mana_cost=p['oracle']['mana_cost']);return n,p,dict(family=m.FAMILY,version=2,params=s,oracle_text=p['oracle']['oracle_text'],variants=m.variants(s))
 def test_eight_exact_released_pilots(self):self.assertEqual(m.PILOT_IDS,{1547,12302,2455,11036,5776,2976,11307,16375});self.assertEqual(set(m.MODES),m.PILOT_IDS|{2310,7659,854,250,11184,1342});self.assertEqual({r['registry']['csvid'] for r in self.p['sources'].values()},set(m.MODES))
 def test_both_actors_each_variant(self):
  for cid in m.MODES:
   for mode in m.MODES[cid]:self.assertEqual({p for mm,p in m.mode_seats(cid) if mode==mm},{0,1})
 def test_complete_oracle_guard(self):
  n,p,d=self.declaration(m.MOLTEN);r=copy.deepcopy(p['oracle']);r['oracle_text']=r['oracle_text'].split('\n')[0]
  with self.assertRaises(ValueError):m.spec(d,r)
 def test_other_oracle_field_guard(self):
  n,p,d=self.declaration(m.BRAIN);r=copy.deepcopy(p['oracle']);r['type_line']='Sorcery'
  with self.assertRaises(ValueError):m.spec(d,r)
 def test_cost_guard(self):
  n,p,d=self.declaration(m.CACHE);d['params']['mana_cost']='{U}'
  with self.assertRaises(ValueError):m.spec(d,p['oracle'])
 def test_duplicate_variants_guard(self):
  n,p,d=self.declaration(m.AMASS);d['variants']=[d['variants'][0]]*2
  with self.assertRaises(ValueError):m.spec(d,p['oracle'])
 def test_unknown_mode_guard(self):
  n,p,d=self.declaration(m.FLUX);d['variants']=['unsafe_empty_caster_0']
  with self.assertRaises(ValueError):m.spec(d,p['oracle'])
 def test_whole_witness_guard(self):
  o=copy.deepcopy(self.oracle);o['Ancestral Recall']['oracle_text']='Draw a card.'
  with self.assertRaises(ValueError):m.validate_witnesses(o,self.rows)
 def test_brainstorm_actual_both_top_orders(self):
  a=self.scene(m.BRAIN,'old_top');b=self.scene(m.BRAIN,'reverse_order');self.assertEqual([a.cards[r][0] for r in a.zones[0]['library'][:2]],['Spellbook','Divination']);self.assertEqual([b.cards[r][0] for r in b.zones[0]['library'][:2]],['Divination','Spellbook']);self.assertEqual(a.shuffles,[0,0])
 def test_brainstorm_newly_drawn_choices(self):
  b=self.scene(m.BRAIN,'new_top');self.assertEqual([b.cards[r][0] for r in b.zones[0]['library'][:2]],['Island','Grizzly Bears']);self.assertTrue(any(b.cards[r][0]=='Divination' for r in b.zones[0]['hand']))
 def test_amass_old_and_new_bottom(self):
  for mode,name in [('old_bottom','Divination'),('new_bottom','Grizzly Bears')]:
   b=self.scene(m.AMASS,mode);self.assertEqual(b.cards[b.zones[0]['library'][-1]][0],name);self.assertEqual(b.shuffles,[0,0])
 def test_cache_real_top_and_bottom_dialogs(self):
  for p in (0,1):
   for mode,value in [('top',0),('bottom',1)]:
    b=self.scene(m.CACHE,mode,p);self.assertEqual(sum(s[0]=='choose_dialog' and s[4]==p and s[5]==value for s in b.steps),2);self.assertEqual(sum(s[0]=='choose_zone_card' for s in b.steps),4)
 def test_cache_never_mixes_destinations(self):
  for mode in ('top','top_reverse','bottom','bottom_reverse'):
   b=self.scene(m.CACHE,mode);names=[b.cards[r][0] for r in b.zones[0]['library']];self.assertEqual(set(names[:2] if mode.startswith('top') else names[-2:]),{'Divination','Spellbook'})
 def test_beyond_one_real_shuffle_no_order_claim(self):
  b=self.scene(m.BEYOND,'old_shuffle');self.assertEqual(b.shuffles,[1,0]);self.assertTrue(any(b.cards[r][0]=='Divination' for r in b.zones[0]['library']))
 def test_beyond_ai_has_only_eligible_lands(self):
  b=self.scene(m.BEYOND,'new_shuffle',1);self.assertEqual({b.cards[r][0] for z in ('hand','library') for r in b.zones[1][z]},{'Forest'})
 def test_breakthrough_x_zero_discards_all_real_hand(self):
  b=self.scene(m.BREAK,'x_zero');self.assertEqual(len(b.zones[0]['hand']),0);self.assertEqual(len(b.zones[0]['graveyard']),8);self.assertEqual(sum(s[0]=='choose_x' and s[5]==0 for s in b.steps),2);self.assertFalse(any(s[0]=='choose_zone_card' for s in b.steps))
 def test_breakthrough_paid_x_two_and_distinct_kept_cards(self):
  b=self.scene(m.BREAK,'x_two');self.assertEqual(b.fee(),[2,0,1,0,0,0]);self.assertEqual([b.cards[r][0] for r in b.zones[0]['hand']],['Forest','Mountain']);self.assertEqual(sum(s[0]=='choose_zone_card' for s in b.steps),4)
 def test_breakthrough_x_ge_hand_needs_no_keeper_choices(self):
  b=self.scene(m.BREAK,'x_six');self.assertEqual(len(b.zones[0]['hand']),6);self.assertFalse(any(s[0]=='choose_zone_card' for s in b.steps));self.assertEqual(len(b.zones[0]['graveyard']),2)
 def test_breakthrough_insufficient_printed_blue_not_optional_x(self):
  b=self.scene(m.BREAK,'short_mana');self.assertFalse(any(s[0]=='choose_x' for s in b.steps));self.assertTrue(any(s[0]=='set_mana' and s[4]==0 and s[8]==2 and s[5]==0 for s in b.steps));self.assertEqual(b.cards['source'][2],'hand')
 def test_flux_each_legal_zero_choice_and_extra_draw(self):
  b=self.scene(m.FLUX,'decline_all');self.assertEqual(len(b.zones[0]['hand']),3);self.assertEqual(len(b.zones[1]['hand']),2);self.assertEqual(sum(s[0]=='choose_zone' and s[5]==-1 for s in b.steps),4)
 def test_flux_distinct_per_seat_counts(self):
  b=self.scene(m.FLUX,'unequal');self.assertEqual(len(b.zones[0]['graveyard']),4);self.assertEqual(len(b.zones[1]['graveyard']),2);self.assertEqual(len(b.zones[0]['hand']),4);self.assertEqual(len(b.zones[1]['hand']),2)
 def test_flux_source_loop_and_ai_cap_holds_explicit(self):self.assertTrue(any('empty-caster' in s for s in m.GAPS[m.FLUX]));self.assertTrue(any('cap3' in s for s in m.GAPS[m.FLUX]));self.assertNotIn('empty_caster',m.MODES[m.FLUX])
 def test_molten_actual_metalcraft_boundary_and_controller(self):
  for mode,life in [('no_artifacts',20),('artifact_two',20),('artifact_three',17),('foe_artifacts_only',20)]:self.assertEqual(self.scene(m.MOLTEN,mode).life[1],life)
 def test_molten_prior_draw_is_a_real_paid_spell(self):
  b=self.scene(m.MOLTEN,'prior_draw');self.assertEqual(b.cards['history'][2],'graveyard');self.assertEqual(b.life[1],11);self.assertEqual(sum(s[0]=='cast' and s[1]=='history' for s in b.steps),2);self.assertEqual(len(b.zones[1]['hand']),6)
 def test_molten_distinct_grave_and_exile_stay_protected(self):
  b=self.scene(m.MOLTEN,'artifact_three');self.assertEqual(b.shuffles,[1,1]);self.assertEqual([b.cards[r][0] for r in b.zones[1]['graveyard']],['Hill Giant']);self.assertEqual([b.cards[r][0] for r in b.zones[1]['exile']],['Ornithopter'])
 def test_fateful_damage_excludes_pending_source(self):
  b=self.scene(m.FATEFUL,'player');self.assertEqual(b.life[1],18);self.assertEqual(len(b.zones[0]['hand']),2);self.assertEqual(len(b.zones[0]['graveyard']),4)
 def test_fateful_own_player_and_zero_hand(self):self.assertEqual(self.scene(m.FATEFUL,'own_player').life,[18,20]);self.assertEqual(self.scene(m.FATEFUL,'empty_hand').life,[20,20])
 def test_fateful_creature_death_or_retained_damage(self):
  self.assertEqual(self.scene(m.FATEFUL,'creature').cards['mark'][2],'graveyard');b=self.scene(m.FATEFUL,'creature_survives');self.assertEqual(b.cards['mark'][2],'battlefield');self.assertEqual(b.mark_damage,2)
 def test_fateful_planeswalker_real_loyalty_not_life(self):
  b=self.scene(m.FATEFUL,'planeswalker');self.assertEqual(b.loyalty,1);self.assertEqual(b.life,[20,20]);self.assertEqual(sum(s[0]=='assert_counter' and s[3]=='loyalty' and s[5]==1 for s in b.steps),2)
 def test_fateful_lost_target_uses_actual_response_full_drain(self):
  b=self.scene(m.FATEFUL,'target_lost');self.assertEqual(b.cards['mark'][2],'hand');self.assertEqual(b.cards['bounce'][2],'graveyard');self.assertEqual(len(b.zones[0]['hand']),2);self.assertEqual(sum(s[0]=='cast_response' and s[1]=='bounce' for s in b.steps),2);self.assertEqual(sum(s[0]=='resolve_response' for s in b.steps),2)
 def test_both_true_instant_off_turn_actors(self):
  for cid in (m.BRAIN,m.FATEFUL):
   for p in (0,1):self.assertEqual(self.scene(cid,'off_turn',p).steps[0][4],1-p)
 def test_all_countered_cases_have_no_source_effect(self):
  for cid in m.MODES:
   b=self.scene(cid,'countered');self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(b.shuffles,[0,0]);self.assertEqual(b.life,[20,20]);self.assertEqual(sum(s[0]=='resolve_response' for s in b.steps),2)
 def test_no_synthetic_card_counter_history_or_callbacks(self):
  for cid in m.MODES:
   for mode,p in m.mode_seats(cid):
    b=self.scene(cid,mode,p);self.assertFalse(any(s[0].startswith('set_') and s[0]!='set_mana' for s in b.steps));self.assertTrue(all(s[1] in ('source','reply','history','bounce','mark') or cid==m.LATNAM and mode=='no_early_draw' and s[1]=='intervene' or cid==m.SPIRAL and (s[1].startswith('land') or s[1]=='artifact_foil') for s in b.steps if s[0] in ('assert_card','require_card')))
 def test_every_case_snapshot_replays(self):
  for cid in m.MODES:
   b=self.scene(cid,m.MODES[cid][0]);self.assertEqual(sum(s[0]=='capture' for s in b.steps),1);self.assertEqual(sum(s[0]=='restore' for s in b.steps),1);self.assertEqual(b.steps[-1][0],'assert_recorded_state')
 def test_fateful_real_human_discard_plan_precedes_replacement_draw(self):
  for mode,count in [('player',2),('own_player',2),('creature',2),('creature_survives',2),('planeswalker',2),('off_turn',2),('hand_four',4)]:
   for p in (0,1):
    b=self.scene(m.FATEFUL,mode,p);self.assertEqual(sum(s[0]=='choose_zone_card' and s[4]==0 for s in b.steps),2*count if p==0 else 0);self.assertEqual(len(b.zones[p]['hand']),count)
 def test_exact_six_followers_whole_records(self):
  self.assertEqual(set(m.FOLLOWER_MODES),{2310,7659,854,250,11184,1342})
  for cid in m.FOLLOWER_MODES:
   n,p,d=self.declaration(cid);self.assertEqual(m.spec(d,p['oracle'])['csvid'],cid)
 def test_latnam_delayed_draw_uses_actual_upkeep_after_untap(self):
  b=self.scene(m.LATNAM,'return_next_foe_upkeep');self.assertEqual(len(b.zones[0]['hand']),3);self.assertEqual(b.shuffles,[1,0]);first=next(i for i,s in enumerate(b.steps) if s[0]=='advance_turn');self.assertEqual(b.steps[first+1][0],'untap_step');self.assertEqual(b.steps[first+1][4],1);self.assertEqual(sum(s[0]=='upkeep_step' and s[4]==1 for s in b.steps),2)
  b=self.scene(m.LATNAM,'no_early_draw');self.assertEqual(len(b.zones[0]['hand']),6);self.assertEqual(sum(s[0]=='cast' and s[1]=='intervene' for s in b.steps),2)
 def test_latnam_real_instant_on_other_turn_reaches_own_upkeep(self):
  for p in (0,1):
   b=self.scene(m.LATNAM,'return_next_own_upkeep',p);self.assertEqual(b.steps[0][4],1-p);self.assertEqual(sum(s[0]=='upkeep_step' and s[4]==p for s in b.steps),2)
 def test_latnam_no_card_has_no_shuffle_or_delayed_draw(self):
  b=self.scene(m.LATNAM,'no_card');self.assertEqual(b.shuffles,[0,0]);self.assertEqual(len(b.zones[0]['hand']),0);self.assertFalse(any(s[0]=='choose_zone_card' for s in b.steps))
 def test_delayed_once_only_completes_two_real_upkeeps(self):
  for cid in (m.LATNAM,m.IDEAS):
   b=self.scene(cid,'once_only');self.assertEqual(sum(s[0]=='advance_turn' for s in b.steps),4 if cid==m.LATNAM else 2);self.assertEqual(sum(s[0]=='upkeep_step' for s in b.steps),4 if cid==m.LATNAM else 2)
 def test_ideas_immediate_draw_then_real_eot_discard(self):
  b=self.scene(m.IDEAS,'discard_at_end');self.assertEqual(len(b.zones[0]['hand']),2);self.assertEqual(sum(s[0]=='choose_zone_card' for s in b.steps),6);self.assertEqual(sum(s[0]=='cleanup' for s in b.steps),2);self.assertTrue(any(s[0]=='assert_zone' and s[4]==0 and s[6]==0 and s[5]==5 for s in b.steps))
 def test_ideas_ai_discard_is_identity_neutral(self):
  b=self.scene(m.IDEAS,'new_cards',1);self.assertEqual({b.cards[r][0] for r in b.zones[1]['hand']},{'Forest'});self.assertFalse(any(s[0]=='choose_zone_card' for s in b.steps));self.assertIn('Arcane',self.source(m.IDEAS)[1]['oracle']['type_line'])
 def test_winds_actual_unequal_hands_and_old_graves(self):
  b=self.scene(m.WINDS,'unequal_hands');self.assertEqual(len(b.zones[0]['hand']),1);self.assertEqual(len(b.zones[1]['hand']),4);self.assertEqual(b.shuffles,[1,1]);self.assertEqual([b.cards[r][0] for r in b.zones[1]['graveyard']],['Walking Corpse'])
 def test_whole_owner_reset_draws_exact_population_and_source_stays_out(self):
  for cid in (m.TWISTER,m.REVERSAL,m.SPIRAL):
   b=self.scene(cid,'whole_reset');self.assertEqual([len(b.zones[q]['hand']) for q in (0,1)],[7,7]);self.assertEqual([len(b.zones[q]['library']) for q in (0,1)],[0,0]);self.assertEqual(b.shuffles,[1,1]);self.assertFalse(any(b.cards[r][0]==b.name for q in (0,1) for r in b.zones[q]['hand']));self.assertEqual(b.cards['source'][2],'graveyard' if cid==m.TWISTER else 'exile');self.assertNotEqual({b.cards[r][0] for r in b.zones[0]['hand']},{b.cards[r][0] for r in b.zones[1]['hand']})
 def test_spiral_real_optional_six_includes_other_controller_lands(self):
  for mode,n in [('untap_zero',0),('untap_one',1),('untap_six',6)]:
   b=self.scene(m.SPIRAL,mode);self.assertEqual(sum(s[0]=='choose_target' for s in b.steps),n*2);self.assertEqual(sum(v==0 for v in b.land_tapped.values()),n);self.assertEqual(sum(s[0]=='choose_cancel_target' for s in b.steps),0 if n==6 else 2)
   if n==1:self.assertEqual(b.cards['land1'][1],1)
if __name__=='__main__':unittest.main()

