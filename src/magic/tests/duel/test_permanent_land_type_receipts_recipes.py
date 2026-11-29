"""Ordinary discovery: actual choices, spending, landwalk and typed spell path."""
from pathlib import Path
from copy import deepcopy
import unittest,sys
sys.dont_write_bytecode=True
ROOT=next(p for p in Path(__file__).resolve().parents if(p/'src/magic/tests/duel').is_dir())
sys.path[:0]=[str(Path(__file__).resolve().parent),str(ROOT/'src/magic/tests/duel')]
import permanent_land_type_receipts_recipes as m
class LandTypeControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=m.profiles();allpins=p['sources']|p['witnesses'];cls.oracle={n:v['oracle']for n,v in allpins.items()};cls.rows={n:v['registry']for n,v in allpins.items()};cls.names={v['registry']['csvid']:n for n,v in p['sources'].items()}
    def board(self,cid,p):
        b=m.Board(self.rows[self.names[cid]],p,m.SCENES[cid],self.rows,self.oracle);b.run();return b
    def test_whole_pinned_Oracle_and_substantive_population(self):
        self.assertEqual(set(m.MODES),{184,10152,13036,14485,16130,10400});m.validate_witnesses(self.oracle,self.rows)
        o=deepcopy(self.oracle[self.names[m.TERRAIN]]);d=dict(family=m.FAMILY,version=2,params=m.classify(o,m.TERRAIN),variants=m.variants(m.classify(o,m.TERRAIN)),oracle_text=o['oracle_text']);o['oracle_text']+=' Changed type.'
        with self.assertRaises(ValueError):m.spec(d,o)
    def test_strict_variants_and_mirrored_native_choice_paths(self):
        for cid in(m.TERRAIN,m.ILLUSIONIST,m.REALM):self.assertGreaterEqual(len(m.variants(m.classify(self.oracle[self.names[cid]],cid))),2)
        o=self.oracle[self.names[m.MOON]];shape=m.classify(o,m.MOON)
        for vs in([],['fake_0'],['colorless_land_spell_0']*2):
            with self.assertRaises(ValueError):m.validate_variants(shape,vs)
    def test_initial_wallets_and_real_aging_no_raw_type_setters(self):
        for cid,p in((m.TERRAIN,0),(m.ILLUSIONIST,1),(m.REALM,0),(m.SONG,1),(m.MOON,0)):
            b=self.board(cid,p);s=b.steps
            self.assertEqual([(x['player'],x['color'],x['value'])for x in s[:16]if x['op']=='set_mana'],[(q,c,0)for q in(0,1)for c in range(6)])
            self.assertFalse(any(x['op']in('set_counter','set_card_state','set_history','set_attachment','set_color','set_life','can_target_creature')for x in s))
            self.assertFalse(any(x.get('property','')in('is_land','is_creature','is_basic','subtype_Forest')for x in s));self.assertGreaterEqual(sum(x['op']=='advance_scheduled_turn'for x in s),3)
    def test_exact_dialog_vs_color_intents(self):
        for p in(0,1):
            self.assertIn(dict(op='choose_dialog',player=p,value=2),self.board(m.TERRAIN,p).steps)
            for cid in(m.ILLUSIONIST,m.REALM):self.assertIn(dict(op='choose_color',player=p,value=m.COLORS['G']),self.board(cid,p).steps)
    def test_actual_production_then_spend_without_refill(self):
        for cid,p in((m.TERRAIN,0),(m.ILLUSIONIST,1),(m.REALM,0),(m.SONG,1),(m.MOON,0)):
            s=self.board(cid,p).steps;a=next(i for i,x in enumerate(s)if x['op']=='activate'and x['ref']=='land');b=next(i for i,x in enumerate(s)if x['op']=='cast'and x['ref']=='spend')
            self.assertFalse(any(x['op']in('set_mana','resolve')for x in s[a+1:b]));self.assertIn(dict(op='assert_stack',value=0),s[a+1:b]);self.assertIn(dict(op='assert_card',ref='land',property='tapped',value=1),s[a+1:b])
    def test_independent_Forestwalk_and_absent_Forest_blocking(self):
        for cid,p in((m.TERRAIN,0),(m.ILLUSIONIST,1),(m.REALM,0),(m.SONG,1)):
            b=self.board(cid,p);self.assertIn(dict(op='block',ref='blocker',other='walker',value=0),b.steps);self.assertEqual(b.life[p],20 if cid==m.ILLUSIONIST else 19)
        b=self.board(m.MOON,0);self.assertIn(dict(op='block',ref='blocker',other='walker',value=1),b.steps);self.assertEqual(b.life[0],20);self.assertEqual(b.objects['walker']['zone'],'graveyard')
    def test_Moon_real_type_guard_then_paid_land_destruction(self):
        b=self.board(m.MOON,0);s=b.steps;i=next(i for i,x in enumerate(s)if x['op']=='require_can_cast')
        self.assertEqual(s[i],dict(op='require_can_cast',ref='land_spell',value=1));self.assertEqual(s[i+1:i+3],[dict(op='choose_target',ref='land',player=0),dict(op='cast',ref='land_spell',value=1)])
        self.assertEqual([b.objects[x]['zone']for x in('source','land','land_spell')],['graveyard']*3)
    def test_Illusionist_real_expiry_and_restored_original_red_mana(self):
        for p in(0,1):
            b=self.board(m.ILLUSIONIST,p);self.assertFalse(b.converted);self.assertEqual(b.mana[p],[0,0,0,0,1,0]);self.assertEqual(b.active,p)
            self.assertEqual(sum(s['op']=='activate'and s['ref']=='source'for s in b.steps),1);self.assertEqual(sum(s['op']=='activate'and s['ref']=='land'for s in b.steps),2)
    def matrix_board(self,cid,mode,p=0):
        b=m.Board(self.rows[self.names[cid]],p,mode,self.rows,self.oracle);b.run();return b
    def test_full_matrix_has_typed_actual_actions_and_no_raw_subtype_alias(self):
        for cid,modes in m.MODES.items():
            for mode in modes[1:]:
                for p in(0,1):
                    b=self.matrix_board(cid,mode,p);self.assertTrue(b.steps)
                    self.assertFalse(any(s['op']in('set_counter','set_card_state','set_attachment','set_history','set_color','can_target_creature')for s in b.steps))
                    self.assertFalse(any(s.get('property','')in('is_land','is_creature','is_basic','subtype_Forest')for s in b.steps))
    def test_all_five_choice_cost_and_actual_mana_paths(self):
        for cid in(m.TERRAIN,m.ILLUSIONIST,m.REALM):
            for mode,col in(('type_swamp',1),('type_island',2),('type_mountain',4),('type_plains',5)):
                b=self.matrix_board(cid,mode);self.assertIn(dict(op='activate',ref='land',value=1),b.steps)
                if cid==m.TERRAIN:self.assertIn(dict(op='choose_dialog',player=0,value={1:0,2:1,4:3,5:4}[col]),b.steps)
                else:self.assertIn(dict(op='choose_color',player=0,value=col),b.steps)
    def test_real_countered_and_target_loss_without_resolution_chooser(self):
        for cid in(m.TERRAIN,m.SONG,m.MOON):
            b=self.matrix_board(cid,'target_lost');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.objects['land']['zone'],'hand')
            self.assertIn(dict(op='cast_response',ref='bounce',value=1),b.steps);self.assertFalse(any(s['op']=='choose_dialog'for s in b.steps))
        b=self.matrix_board(m.ILLUSIONIST,'target_lost');self.assertIn(dict(op='cast',ref='bounce',value=1),b.steps);self.assertFalse(any(s['op']=='choose_color'for s in b.steps))
    def test_Realm_later_land_and_old_mana_independent_receipts(self):
        b=self.matrix_board(m.REALM,'later_land');self.assertIn(dict(op='play_land',ref='late',value=1),b.steps);self.assertEqual(b.objects['land']['zone'],'hand');self.assertIn(dict(op='block',ref='blocker',other='walker',value=0),b.steps)
        b=self.matrix_board(m.REALM,'original_mana');self.assertIn(dict(op='choose_color',player=0,value=4),b.steps);self.assertIn(dict(op='choose_color',player=0,value=3),b.steps);self.assertEqual(b.objects['spend2']['zone'],'battlefield')
    def test_restored_actual_Pyromancer_and_live_layer_ledger(self):
        for cid in(m.SONG,m.MOON):
            b=self.matrix_board(cid,'source_removed');self.assertFalse(b.converted);self.assertEqual(b.life[1],19);self.assertIn(dict(op='choose_player',player=0,value=1),b.steps)
        b=self.matrix_board(m.SONG,'layer_pump');self.assertEqual(b.boost,0);self.assertTrue(any(s['op']=='assert_card'and s.get('ref')=='land'and s.get('property')=='power'and s['value']==4 for s in b.steps))
    def test_actual_isolated_planeswalker_and_replay_boundaries(self):
        b=self.matrix_board(m.MOON,'planeswalker');self.assertEqual(b.objects['land']['name'],'Jace Beleren');self.assertNotIn('blocker',b.objects);self.assertIn(dict(op='require_can_cast',ref='source',value=1),b.steps);self.assertEqual(b.objects['land']['zone'],'graveyard')
        for cid in m.SCENES:
            b=self.matrix_board(cid,'replay');self.assertEqual(sum(s['op']=='capture'for s in b.steps),1);self.assertEqual(sum(s['op']=='restore'for s in b.steps),1)
    def test_actual_human_colored_generic_fee_intents(self):
        for cid,mode in((m.TERRAIN,'type_swamp'),(m.ILLUSIONIST,'replay'),(m.REALM,'original_mana')):
            b=self.matrix_board(cid,mode,0);choices=[s for s in b.steps if s['op']=='choose_mana'];self.assertTrue(choices)
            for i,s in enumerate(b.steps):
                if s['op']=='choose_mana':self.assertEqual(s['player'],0);self.assertIn(s['color'],range(1,6));self.assertEqual(b.steps[i+1]['op'],'cast')
        b=self.matrix_board(m.SONG,'foreign_controller',1);self.assertIn(dict(op='choose_mana',player=0,color=3),b.steps)
        b=self.matrix_board(m.TERRAIN,'type_swamp',1);self.assertFalse(any(s['op']=='choose_mana'for s in b.steps))
    def test_exact_Mirage_shared_grammar_keeps_actual_identity_and_1U_cost(self):
        self.assertEqual(m.profiles()['sources']['Convincing Mirage']['registry']['handler'],m.profiles()['sources']['Phantasmal Terrain']['registry']['handler'])
        for p in(0,1):
            b=self.board(m.MIRAGE,p);self.assertEqual(b.physical_csvid,10400);self.assertEqual(b.name,'Convincing Mirage');self.assertEqual(b.setup[0]['name'],'Convincing Mirage')
            i=next(i for i,s in enumerate(b.steps)if s['op']=='cast'and s['ref']=='source')
            funding=[s for s in b.steps[:i]if s['op']=='set_mana'and s['player']==p][-6:]
            self.assertEqual([s['value']for s in funding],[1,0,1,0,0,0]);self.assertEqual(m.variants(m.classify(self.oracle['Convincing Mirage'],10400)),m.variants(m.classify(self.oracle['Phantasmal Terrain'],184)))
if __name__=='__main__':unittest.main()
