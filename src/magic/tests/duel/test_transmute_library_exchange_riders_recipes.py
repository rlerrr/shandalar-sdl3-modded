"""Local whole-record and actual paid Transmute/normal transport guards."""
import copy,json,pathlib,sys,unittest
HERE=pathlib.Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel').is_dir());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import transmute_library_exchange_riders_recipes as m
class Controls(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.pin=json.loads(m.PROFILE.read_bytes());cls.o={n:p['oracle'] for g in ('sources','witnesses') for n,p in cls.pin[g].items()};cls.rows={n:p['registry'] for g in ('sources','witnesses') for n,p in cls.pin[g].items()}
 def scene(self,cid,mode=None,p=0):
  row=next(v['registry'] for v in self.pin['sources'].values() if v['registry']['csvid']==cid);b=m.Scene(row,p,mode or m.MODES[cid][0],self.rows,self.o);b.play();return b
 def declaration(self,cid):
  p=next(v for v in self.pin['sources'].values() if v['registry']['csvid']==cid);d=dict(family=m.FAMILY,version=2,params=dict(csvid=cid,mana_cost=p['oracle']['mana_cost']),oracle_text=p['oracle']['oracle_text'],variants=m.variants(dict(csvid=cid)));return p,d
 def test_exact_four_pilots_and_eight_control_transports(self):
  self.assertEqual(set(m.MODES),{7818,7819,7828,9042});self.assertEqual(len(m.EARLY_CONTROLS),8);self.assertEqual(sum(len(list(m.mode_seats(c))) for c in m.MODES),114);self.assertNotIn(7817,m.MODES)
 def test_whole_source_guard_and_no_native_override(self):
  for c in m.MODES:
   pin,d=self.declaration(c);self.assertEqual(m.spec(d,pin['oracle'])['csvid'],c);changed=copy.deepcopy(pin['oracle']);changed['oracle_text']='Search your library.'
   with self.assertRaises(ValueError):m.spec(d,changed)
   d['params']['native_mv']=0
   with self.assertRaises(ValueError):m.spec(d,pin['oracle'])
 def test_duplicate_variant_and_whole_witness_rejected(self):
  pin,d=self.declaration(m.INFILTRATOR);d['variants']*=2
  with self.assertRaises(ValueError):m.spec(d,pin['oracle'])
  oracle=copy.deepcopy(self.o);oracle['Grizzly Bears']['mana_cost']='{3}{G}'
  with self.assertRaises(ValueError):m.validate_witnesses(oracle,self.rows)
 def test_printed_fee_and_mana_value_quality_are_independent(self):
  for c,cost,mv in ((7818,[1,1,1,0,0,0],2),(7828,[1,0,2,0,0,0],3),(9042,[1,0,2,0,0,0],0)):
   b=self.scene(c);self.assertEqual(m.transmute_fee(self.o[b.name]),cost);self.assertEqual(m.reviewed_mana_value(self.o[m.HITS[c]]),mv);self.assertEqual(m.reviewed_mana_value(self.o[b.name]),mv)
  self.assertIn('Artifact',self.o['Ornithopter']['type_line']);self.assertIn('Sorcery',self.o['Divination']['type_line'])
 def test_actual_hand_discard_precedes_tutor_resolution(self):
  for c in (m.INFILTRATOR,m.DRIFT,m.TOLARIA):
   b=self.scene(c,'transmute');activation=next(i for i,s in enumerate(b.steps) if s[0]=='activate_hand');select=next(i for i,s in enumerate(b.steps) if s[0]=='choose_zone_card');self.assertLess(activation,select);self.assertTrue(any(s[0]=='assert_zone_multiplicity' and s[6]==3 and s[7]==c and s[5]==1 for s in b.steps[activation:select]));self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(b.cards[f'deck{b.actor}_1'][2],'hand');self.assertEqual(b.shuffles[b.actor],1);self.assertFalse(any(s[0]=='cast' for s in b.steps))
 def test_search_does_not_guess_post_shuffle_order_or_mandatory_find(self):
  for c in (m.INFILTRATOR,m.DRIFT,m.TOLARIA):
   b=self.scene(c,'transmute');at=next(i for i,s in enumerate(b.steps) if s[0]=='resolve');end=next(i for i,s in enumerate(b.steps[at:],at) if s[0]=='record_state');self.assertFalse(any(s[0]=='assert_zone_card' and s[4]==b.actor for s in b.steps[at:end]));self.assertTrue(any(s[0]=='choose_zone_card' and s[5]==self.rows[m.HITS[c]]['csvid'] for s in b.steps));self.assertFalse(any(s[0]=='assert_offered_selection_required' for s in b.steps))
 def test_actual_own_top_three_human_order_and_ai_equivalence(self):
  for p in (0,1):
   b=self.scene(m.MACHINATIONS,'top3_own',p);self.assertEqual(b.cards[f'deck{p}_2'][2],'exile');self.assertEqual([b.cards[r][0] for r in b.zones[p]['library'][:2]],['Island','Forest'] if p==0 else ['Forest','Forest']);self.assertEqual(b.shuffles,[0,0]);plans=[s[5] for s in b.steps if s[0] in ('choose_zone_card','choose_zone')];self.assertEqual(plans,[49,-1,126,-1]*2 if p==0 else [49,-1]*2)
 def test_land_is_played_once_then_real_untap_before_blue_mana(self):
  for p in (0,1):
   b=self.scene(m.TOLARIA,'land_mana',p);self.assertTrue(b.tapped);self.assertEqual(b.pools[p],[0,0,1,0,0,0]);self.assertEqual(b.pools[1-p],[0]*6);self.assertFalse(any(s[0]=='cast' for s in b.steps));self.assertFalse(any(s[2]==m.ZONE['battlefield'] for s in b.setup));self.assertEqual(sum(s[0]=='play_land' for s in b.steps),2);self.assertEqual(sum(s[0]=='untap_step' for s in b.steps),4);self.assertTrue(any(s[0]=='activate' and s[5]==0 for s in b.steps))
 def test_every_controller_menu_is_real_and_no_forged_history(self):
  bad={'set_life','set_counter','set_sick','set_history','create_legacy','dispatch_event','draw_step','ai_turns'}
  for c in m.MODES:
   for mode,p in m.mode_seats(c):
    b=self.scene(c,mode,p);self.assertEqual(b.steps[-1][0],'assert_recorded_state');self.assertTrue(bad.isdisjoint(s[0] for s in b.steps));self.assertFalse(any(s[0]=='require_can_cast' for s in b.steps));self.assertEqual(b.steps,self.scene(c,mode,p).steps)
 def test_shaped_steps_and_source_paid_before_choices(self):
  from generate_cases import OPS
  for c in m.MODES:
   for mode,p in m.mode_seats(c):
    b=self.scene(c,mode,p);self.assertTrue(all(s[0] in OPS for s in b.steps));self.assertEqual(len(list(m.shaped_steps(b.steps))),len(b.steps))


class Matrix(Controls):
 def test_exact_full_four_card_scope_and_unique_mirrors(self):
  variants=[(c,mode,p) for c in m.MODES for mode,p in m.mode_seats(c)];self.assertEqual(len(variants),114);self.assertEqual(len(set(variants)),114);self.assertEqual(len(m.EARLY_CONTROLS),8)
 def test_every_model_is_explicit_schema_and_no_unlawful_setter(self):
  from generate_cases import OPS
  bad={'set_life','set_counter','set_sick','set_history','create_legacy','dispatch_event','draw_step','ai_turns'}
  for c in m.MODES:
   for mode,p in m.mode_seats(c):
    b=self.scene(c,mode,p);self.assertEqual(b.steps,self.scene(c,mode,p).steps);self.assertTrue(all(s[0] in OPS for s in b.steps));self.assertEqual(len(list(m.shaped_steps(b.steps))),len(b.steps));self.assertTrue(bad.isdisjoint(s[0] for s in b.steps));self.assertEqual(b.steps[-1][0],'assert_recorded_state')
 def test_alternate_same_value_crosses_card_type_and_keeps_other_match(self):
  for c in m.MODES:
   for p in (0,1):
    b=self.scene(c,'transmute_alt',p);chosen=b.cards[f'deck{p}_1'][0];self.assertEqual(chosen,m.ALT_HITS[c]);self.assertEqual(m.reviewed_mana_value(self.o[chosen]),m.reviewed_mana_value(self.o[b.name]));self.assertEqual(b.cards[f'deck{p}_1'][2],'hand');self.assertEqual(b.cards[f'deck{p}_2'][2],'library');self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(b.shuffles[p],1)
 def test_legal_decline_and_no_match_are_not_mandatory_finds(self):
  for c in m.MODES:
   for p in (0,1):
    for mode in ('transmute_decline','transmute_none'):
     b=self.scene(c,mode,p);self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(len(b.zones[p]['library']),5);self.assertEqual(b.shuffles[p],1);self.assertFalse(any(s[0]=='choose_zone_card' for s in b.steps));self.assertEqual(sum(s[0]=='choose_optional_zone' for s in b.steps),2);self.assertEqual(b.pools[p],[0]*6)
     if mode=='transmute_none':self.assertTrue(all(m.reviewed_mana_value(self.o[b.cards[r][0]])!=m.reviewed_mana_value(self.o[b.name]) for r in b.zones[p]['library']))
 def test_true_fee_shortage_does_not_discard_or_queue_an_unoffered_mode(self):
  for c in m.MODES:
   for p in (0,1):
    for mode in ('transmute_short_generic','transmute_short_color'):
     b=self.scene(c,mode,p);self.assertEqual(b.cards['source'][2],'hand');self.assertEqual(b.shuffles,[0,0]);self.assertTrue(any(s[0]=='activate_hand' and s[5]==0 for s in b.steps));self.assertFalse(any(s[0] in ('choose_dialog','choose_zone_card','choose_optional_zone') for s in b.steps));self.assertEqual(b.pools,[[0]*6,[0]*6])
 def test_sorcery_timing_uses_real_handoff_and_actual_pending_spell(self):
  for c in m.MODES:
   for p in (0,1):
    a=self.scene(c,'transmute_offturn',p);self.assertTrue(any(s[0]=='advance_scheduled_turn' and s[5]==1-p for s in a.steps));self.assertEqual(a.cards['source'][2],'hand');b=self.scene(c,'transmute_stack',p);cast=next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='growth');denial=next(i for i,s in enumerate(b.steps) if s[0]=='activate_hand');self.assertLess(cast,denial);self.assertEqual(b.cards['growth'][2],'graveyard');self.assertEqual(b.cards['source'][2],'hand');self.assertEqual(b.shuffles,[0,0])
 def test_paid_ability_survives_real_graveyard_source_removal(self):
  for c in (m.INFILTRATOR,m.TOLARIA):
   for p in (0,1):
    b=self.scene(c,'transmute_grave_exiled',p);self.assertEqual(b.cards['source'][2],'exile');self.assertEqual(b.cards['crypt'][2],'exile');self.assertEqual(b.cards['old_grave'+str(p)][2],'exile');self.assertEqual(b.cards[f'deck{p}_1'][2],'hand');self.assertEqual(len(b.zones[p]['graveyard']),0);self.assertEqual(b.shuffles[p],1);self.assertTrue(any(s[0]=='activate' and s[1]=='crypt' for s in b.steps))
 def test_paid_normal_sources_counterspell_and_real_color_shortage(self):
  for c in (m.INFILTRATOR,m.DRIFT):
   for p in (0,1):self.assertEqual(self.scene(c,'normal_cast',p).cards['source'][2],'battlefield')
  for c in (m.INFILTRATOR,m.MACHINATIONS,m.DRIFT):
   for p in (0,1):
    b=self.scene(c,'normal_countered',p);self.assertEqual(b.cards['source'][2],'graveyard');self.assertEqual(b.cards['reply'][2],'graveyard');self.assertTrue(any(s[0]=='announce_spell' for s in b.steps));a=self.scene(c,'normal_short',p);self.assertEqual(a.cards['source'][2],'hand');self.assertFalse(any(s[0]=='choose_player' for s in a.steps))
 def test_unblockability_does_not_disable_blocker_against_competing_attacker(self):
  for p in (0,1):
   for mode in ('unblockable_ground','unblockable_air'):
    b=self.scene(m.INFILTRATOR,mode,p);blocks=[(s[2],s[5]) for s in b.steps if s[0]=='block'];self.assertEqual(blocks,[('source',0),('other_attacker',1)]*2);self.assertEqual(b.life[p],20);self.assertEqual(b.life[1-p],19);self.assertEqual(b.cards['other_attacker'][2],'graveyard');self.assertEqual(b.cards['source'][2],'battlefield');self.assertTrue(b.tapped)
 def test_defender_and_real_flying_blocking_use_correct_printed_zero_five(self):
  self.assertEqual((self.o['Drift of Phantasms']['power'],self.o['Drift of Phantasms']['toughness']),('0','5'))
  for p in (0,1):
   a=self.scene(m.DRIFT,'defender',p);self.assertTrue(any(s[0]=='attack' and s[1]=='source' and s[5]==0 for s in a.steps));self.assertTrue(any(s[0]=='attack' and s[1]=='other_attacker' and s[5]==1 for s in a.steps));self.assertFalse(a.tapped);self.assertEqual(a.life[1-p],18)
   for mode,n in (('air_block',4),('ground_block',2)):
    b=self.scene(m.DRIFT,mode,p);self.assertEqual(b.damage,n);self.assertEqual(b.life,[20,20]);self.assertEqual(b.cards['source'][2],'battlefield');self.assertTrue(any(s[0]=='block' and s[1]=='source' and s[5]==1 for s in b.steps))
 def test_opposite_top_three_uses_legally_shared_input_but_exact_target_owner(self):
  for p in (0,1):
   b=self.scene(m.MACHINATIONS,'top3_other',p);q=1-p;self.assertEqual(b.cards[f'deck{q}_2'][2],'exile');self.assertEqual(b.cards[f'deck{p}_2'][2],'library');self.assertEqual(len(b.zones[q]['library']),4);self.assertEqual(len(b.zones[p]['library']),5);self.assertEqual(b.shuffles,[0,0]);self.assertTrue(any(s[0]=='choose_player' and s[4]==p and s[5]==q for s in b.steps));self.assertEqual(b.id(f'deck{p}_2'),b.id(f'deck{q}_2'))
 def test_top_three_any_number_and_short_bounds_have_source_backed_ack_count(self):
  for p in (0,1):
   for mode,left,exiled in (('top3_zero',5,0),('top3_all',2,3),('top3_empty',0,0),('top3_one',0,1),('top3_two',1,1)):
    b=self.scene(m.MACHINATIONS,mode,p);self.assertEqual(len(b.zones[p]['library']),left);self.assertEqual(len(b.zones[p]['exile']),1+exiled);self.assertEqual(b.shuffles,[0,0])
    if mode=='top3_two':self.assertEqual(sum(s[0]=='choose_zone' for s in b.steps),4)
    if mode in ('top3_empty','top3_one','top3_all'):self.assertFalse(any(s[0]=='choose_zone' for s in b.steps))
 def test_land_reentry_rebinds_real_owner_hand_and_offturn_mana_stays_owner(self):
  for p in (0,1):
   a=self.scene(m.TOLARIA,'land_reenter',p);self.assertEqual(sum(s[0]=='play_land' for s in a.steps),4);self.assertTrue(any(s[0]=='bind_hand' and s[1]=='source' and s[4]==p for s in a.steps));self.assertEqual(a.cards['bounce'][2],'graveyard');self.assertEqual(a.pools[p],[0,0,1,0,0,0]);b=self.scene(m.TOLARIA,'land_offturn',p);self.assertEqual(b.pools[p],[0,0,1,0,0,0]);self.assertEqual(b.pools[1-p],[0]*6);self.assertTrue(any(s[0]=='turn' and s[4]==1-p for s in b.steps));self.assertFalse(any(s[0]=='cast' for s in b.steps))
if __name__=='__main__':unittest.main()
