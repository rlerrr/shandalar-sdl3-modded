"""Self-contained installed discovery guards selecting only own seven homes."""
import copy,json,pathlib,sys,unittest
HERE=pathlib.Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel').is_dir());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import graveyard_library_position_riders_recipes as m
class Controls(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.pin=json.loads(m.PROFILE.read_bytes());cls.o={n:p['oracle'] for g in ('sources','witnesses') for n,p in cls.pin[g].items()};cls.rows={n:p['registry'] for g in ('sources','witnesses') for n,p in cls.pin[g].items()}
 def board(self,cid):
  r=next(v['registry'] for v in self.pin['sources'].values() if v['registry']['csvid']==cid);b=m.Scene(r,0,m.MODES[cid][0],self.rows,self.o);b.play();return b
 def test_own_seven_homes_from_full_tree(self):
  self.assertEqual(set(m.MODES),{7355,15804,9607,3401,13396,11864,10265});self.assertEqual(len(m.EARLY_CONTROLS),7)
  for cid in m.MODES:
   homes=list((HERE/'data/cases/cards').glob(f'*/{cid:05d}-*.json'));self.assertEqual(len(homes),1);h=json.loads(homes[0].read_bytes());p=next(v for v in self.pin['sources'].values() if v['registry']['csvid']==cid);m.spec(h['recipes'][0],p['oracle']);self.assertEqual(h['card'],p['registry']['name'])
 def test_exact_whole_oracle_params_variants(self):
  for cid in m.MODES:
   p=next(v for v in self.pin['sources'].values() if v['registry']['csvid']==cid);o=p['oracle'];d=dict(family=m.FAMILY,version=2,params=dict(csvid=cid,mana_cost=o['mana_cost']),oracle_text=o['oracle_text'],variants=m.variants(dict(csvid=cid)));m.spec(d,o)
   bad=copy.deepcopy(o);bad['oracle_text']='Put a card into hand.'
   with self.assertRaises(ValueError):m.spec(d,bad)
   bad=copy.deepcopy(d);bad['params']['owner']=0
   with self.assertRaises(ValueError):m.spec(bad,o)
   bad=copy.deepcopy(d);bad['variants']*=2
   with self.assertRaises(ValueError):m.spec(bad,o)
 def test_bounded_witnesses_pinned_and_not_forged(self):
  m.validate_witnesses(self.o,self.rows);bad=copy.deepcopy(self.o);bad['Spellbook']['mana_cost']='{1}'
  with self.assertRaises(ValueError):m.validate_witnesses(bad,self.rows)
  self.assertEqual(self.o['Terminate']['mana_cost'],'{B}{R}');self.assertEqual(self.o['Jace Beleren']['loyalty'],'3');self.assertEqual(self.o['Shock']['mana_cost'],'{R}')
 def test_real_preparation_before_capture_and_real_source(self):
  for cid in m.MODES:
   b=self.board(cid);prep=next(i for i,s in enumerate(b.steps) if s[0]=='prepare_graveyard_abilities');capture=next(i for i,s in enumerate(b.steps) if s[0]=='capture');paid=next(i for i,s in enumerate(b.steps) if s[0] in ('cast','play_land'));self.assertLess(prep,capture);self.assertLess(capture,paid);self.assertFalse(any(s[0]=='require_can_cast' for s in b.steps));self.assertEqual(b.pools,[list(m.ZERO),list(m.ZERO)])
 def test_Lantern_foreign_owner_and_Golem_own_actual_bottom(self):
  for cid,p in ((m.LANTERN,1),(m.GOLEM,0)):
   b=self.board(cid);self.assertEqual(b.cards['target'][1:],(p,'library'));self.assertEqual(b.zones[p]['library'][-1],'target');self.assertEqual(sum(s[0]=='activate' for s in b.steps),2);self.assertFalse(any(s[0]=='require_card' and s[3]=='sick' for s in b.steps))
  self.assertEqual([s[5] for s in self.board(m.LANTERN).steps if s[0]=='choose_player'],[1,1])
 def test_Mistveil_ETBT_real_white_mana_spend_and_printed_W_return(self):
  b=self.board(m.MISTVEIL);self.assertEqual(sum(s[0]=='play_land' for s in b.steps),2);self.assertEqual(sum(s[0]=='cast' and s[1]=='spend' for s in b.steps),2);self.assertEqual(self.o['Benalish Hero']['mana_cost'],'{W}');self.assertEqual(b.zones[0]['library'][-1],'target');self.assertTrue(any(s[0]=='assert_mana' and s[8]==5 and s[5]==1 for s in b.steps));self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[1,1]);self.assertTrue(any(s[0]=='untap_step' for s in b.steps));self.assertIn('two or more white permanents',self.o['Mistveil Plains']['oracle_text'])
 def test_Mortuary_real_Shock_death_top_is_not_draw(self):
  b=self.board(m.MORTUARY);self.assertEqual(self.o['Grizzly Bears']['toughness'],'2');self.assertEqual(b.cards['shock'][2],'graveyard');self.assertEqual(b.zones[0]['library'][0],'victim');self.assertEqual(sum(s[0]=='cast' and s[1]=='shock' for s in b.steps),2);self.assertFalse(any(s[0]=='choose_zone_card' for s in b.steps));self.assertEqual(b.life,[20,20])
 def test_Bow_actual_one_card_picker_no_guessed_final_Done(self):
  b=self.board(m.BOW);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[3,3]);self.assertEqual(b.zones[0]['library'][-1],'target');self.assertEqual(b.taps['source'],1);self.assertFalse(any(s[0] in ('choose_zone','choose_optional_zone') for s in b.steps));self.assertIn('Attacking creatures you control have deathtouch.',self.o['Bow of Nylea']['oracle_text']);self.assertEqual(self.o['Bow of Nylea']['oracle_text'].count('•'),4)
 def test_Pharaoh_actual_paid_body_death_and_real_PW_destination(self):
  b=self.board(m.PHARAOH);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[1,1]);self.assertEqual(sum(s[0]=='attack_with_tax' and s[1]=='attacker' for s in b.steps),2);self.assertEqual(b.life,[20,20]);self.assertEqual(b.counters['walker'],('loyalty',1));self.assertEqual(b.cards['attacker'][2],'graveyard');self.assertEqual(b.zones[0]['library'][0],'source');self.assertTrue(any(s[0]=='assert_counter' and s[3]=='loyalty' and s[5]==1 for s in b.steps));self.assertEqual(self.o['Goblin Piker']['power'],'2');self.assertEqual(self.o['Vengeful Pharaoh']['power'],'5')
 def test_Sphinx_actual_nested_free_cast_and_third_current_library(self):
  b=self.board(m.SPHINX);self.assertEqual(self.o['Enigma Sphinx']['mana_cost'],'{4}{W}{U}{B}');self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[0,0]);self.assertEqual(b.cards['deck0_1'][2],'battlefield');self.assertEqual([b.cards[r][0] for r in b.zones[0]['library']],['Island','Mountain','Enigma Sphinx','Plains','Craw Wurm','Forest']);self.assertEqual(b.cards['removal'][2],'graveyard');self.assertTrue(any(s[0]=='bind_permanent' and s[1]=='deck0_1' for s in b.steps));self.assertIn('Cascade',self.o['Enigma Sphinx']['keywords'])
 def test_replay_shapes_and_no_forged_state(self):
  from generate_cases import OPS
  for cid in m.MODES:
   b=self.board(cid);self.assertEqual(b.steps,self.board(cid).steps);self.assertTrue(all(s[0] in OPS for s in b.steps));self.assertEqual(len(b.steps),len(list(m.shaped_steps(b.steps))));self.assertEqual(b.steps[-1][0],'assert_recorded_state');self.assertFalse(any(s[0] in ('dispatch_event','set_counter','set_life','set_sick','set_card_available','create_legacy','set_library') for s in b.steps));self.assertTrue(m.GAPS[cid])
class Matrix(Controls):
 def novel(self,cid,mode,actor=0):
  r=next(v['registry'] for v in self.pin['sources'].values() if v['registry']['csvid']==cid);b=m.Scene(r,actor,mode,self.rows,self.o);b.play();return b
 def test_every_novel_declaration_is_deterministic_valid_and_root_captured(self):
  from generate_cases import OPS,PROPERTIES
  self.assertEqual(len(m.NOVEL_CONTROLS),7)
  for cid in m.MODES:
   for mode,p in m.mode_seats(cid):
    b=self.novel(cid,mode,p);self.assertEqual(b.steps,self.novel(cid,mode,p).steps);self.assertTrue(all(s[0] in OPS for s in b.steps));self.assertTrue(all(s[3] in PROPERTIES for s in b.steps if s[0] in ('assert_card','require_card')));self.assertEqual(b.steps[-1][0],'assert_recorded_state')
 def test_independent_vigilance_and_Mortuary_grave_order(self):
  b=self.novel(m.PHARAOH,'indestructible');self.assertIn('Vigilance',self.o['Darksteel Sentinel']['keywords']);self.assertEqual(b.taps['attacker'],0);self.assertEqual(b.life,[17,20]);self.assertEqual(b.cards['attacker'][2],'battlefield');self.assertEqual(b.zones[0]['library'][0],'source')
  for mode,names in (('noncreature',['Spellbook','Disenchant']),('source_lost',['Boomerang','Grizzly Bears','Shock']),('simultaneous',['Mortuary',"Akroma's Vengeance"])):
   b=self.novel(m.MORTUARY,mode);self.assertEqual([b.cards[r][0] for r in b.zones[0]['graveyard']],names)
 def test_owner_not_controller_and_real_sacrifice_counter(self):
  b=self.novel(m.MORTUARY,'borrowed_owner');self.assertEqual(b.zones[0]['library'][0],'victim');self.assertEqual(b.cards['victim'][1],0);self.assertTrue(any(s[0]=='victim' and s[1]==1 and s[4]==16 for s in b.setup))
  b=self.novel(m.MORTUARY,'foreign_owned');self.assertEqual(b.cards['victim'][1:],(1,'graveyard'));self.assertNotEqual(b.zones[0]['library'][0],'victim')
  b=self.novel(m.MORTUARY,'sacrifice');self.assertEqual(self.o['Carrion Feeder']['power'],'1');self.assertEqual(self.o['Carrion Feeder']['toughness'],'1');self.assertEqual(b.stat_delta['pit'],(1,1));self.assertEqual(b.counters['pit'],('plus1',1))
 def test_all_Bow_modes_and_scope_have_independent_real_receipts(self):
  for mode,dialog in (('counter_own',0),('counter_other',0),('flyer_damage',1),('life',2),('up_to_zero',3),('four_bottom',3)):
   b=self.novel(m.BOW,mode);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[dialog,dialog]);self.assertEqual(b.taps['source'],1)
  b=self.novel(m.BOW,'life');self.assertEqual(b.life,[23,20]);b=self.novel(m.BOW,'counter_other');self.assertEqual(b.stat_delta['body'],(1,1));self.assertEqual(b.cards['body'][1],1)
  b=self.novel(m.BOW,'four_bottom');self.assertEqual([b.cards[r][0] for r in b.zones[0]['library'][-4:]],['Spellbook','Forest','Grizzly Bears','Craw Wurm']);self.assertEqual(sum(s[0]=='choose_zone_card' for s in b.steps),14);self.assertFalse(any(s[0]=='choose_zone' for s in b.steps))
  for mode,large_zone in (('deathtouch','graveyard'),('opponent_attack','battlefield'),('noncombat_fight','battlefield')):
   b=self.novel(m.BOW,mode);self.assertEqual(b.cards['large'][2],large_zone);self.assertEqual(b.life,[20,20])
 def test_Sphinx_clamped_third_and_true_nondeath(self):
  for mode,names in (('short_library_empty',['Enigma Sphinx']),('short_library_one',['Forest','Enigma Sphinx']),('empty_cascade_library',['Enigma Sphinx'])):
   b=self.novel(m.SPHINX,mode);self.assertEqual([b.cards[r][0] for r in b.zones[0]['library']],names)
  for mode,zone in (('bounce_no_death','hand'),('exile_no_death','exile'),('milled_not_dies','graveyard'),('countered_parent','graveyard')):
   b=self.novel(m.SPHINX,mode);self.assertEqual(b.cards['source'][2],zone);self.assertNotIn('source',b.zones[0]['library'])
 def test_grave_shift_uses_actual_lower_card_and_existing_paid_transport(self):
  for cid in (m.LANTERN,m.GOLEM):
   b=self.novel(cid,'grave_shift');owner=b.cards['target'][1];initial=[s[0] for s in b.setup if s[1]==owner and s[2]==3];self.assertLess(initial.index('lower'),initial.index('target'));self.assertTrue(any(s[0]=='cast' and s[1]=='shift' for s in b.steps));self.assertEqual([s[5] for s in b.steps if s[0]=='choose_number'],[0,0]);self.assertEqual(b.zones[owner]['library'][-1],'target')
if __name__=='__main__':unittest.main()
