"""Focused paid-creation and complete-record guards. No duel engine."""
import copy
import json
import unittest
from generate_cases import ROOT,registry
import activated_fixed_token_factories_recipes as m

class TokenFactoryGuards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards']
        cls.rows={r['name']:r for r in registry() if r['kind']!='internal'}
    def test_full_records_and_primary_token_overrides(self):
        m.validate_witnesses(self.oracle,self.rows)
        self.assertEqual(len(m.profiles()['sources']),35)
        for n,pin in m.profiles()['sources'].items():
            changed=copy.deepcopy(pin['oracle']);changed['oracle_text']+='\nAn altered rule.'
            with self.assertRaises(ValueError):m.classify(changed,pin['registry']['csvid'])
        model=m.token_model(self.oracle['Nuisance Engine'],m.ENGINE)
        self.assertEqual((model['power'],model['toughness'],model['color'],model['artifact']),(0,1,0,True))
        self.assertEqual(self.oracle['Pest']['power'],'1')
        self.assertTrue(all(n not in m.profiles()['sources'] for n in m.TOKEN_NAMES.values()))
    def test_real_actions_and_no_constructed_tokens(self):
        count=0
        for n,pin in m.profiles()['sources'].items():
            cid=pin['registry']['csvid']
            for mode in m.MODES[cid]:
                for seat in (0,1):
                    b=m.Board(self.rows[n],mode,seat,self.rows,self.oracle);b.run();count+=1
                    self.assertTrue(all(flags==0 for _,_,_,_,flags in b.setup))
                    self.assertTrue(all(not ref.startswith('made') for ref,_,_,_,_ in b.setup))
                    self.assertFalse(any(s[0] in ('create_token','create_legacy','set_counter','add_counter','give_ability') for s in b.steps))
                    if mode in ('foreign_land_legal','wrong_color'):
                        self.assertFalse(any(s[0]=='cast' for s in b.steps));continue
                    if not (cid==m.METRO and mode in ('forced_discard','self_discard')):
                        self.assertTrue(any(s[:2]==('play_land' if cid in m.LAND_FACTORIES|{m.CASTLE} else 'cast','source') and s[5]==1 for s in b.steps))
                    for i,s in enumerate(b.steps):
                        if s[:2]==('bind_permanent_copy','made'):
                            self.assertTrue(any(x[:2]==('activate','source') and x[5]==1 for x in b.steps[:i]))
                            self.assertTrue(any(x[0]=='resolve' for x in b.steps[:i]))
                    if mode=='replay':
                        cut=next(i for i,s in enumerate(b.steps) if s[0]=='capture')+1
                        end=next(i for i,s in enumerate(b.steps) if s[0]=='record_state')
                        restored=next(i for i,s in enumerate(b.steps) if s[0]=='restore')
                        self.assertEqual(b.steps[cut:end],b.steps[restored+1:-1])
        self.assertEqual(count,sum(2*len(v) for v in m.MODES.values()))
    def test_champion_sacrifice_and_combat_protocols(self):
        for seat in (0,1):
            b=m.Board(self.rows["Wren's Run Packmaster"],'source_leaves',seat,self.rows,self.oracle);b.run()
            self.assertEqual(b.cards['source'][2],m.HAND)
            self.assertEqual(b.cards['champion'][2],m.FIELD)
            self.assertEqual(b.entities['champion']['sick'],1)
            self.assertTrue(any(s[:2]==('choose_target','champion') for s in b.steps))
            b=m.Board(self.rows["Stitcher's Apprentice"],'sac_token',seat,self.rows,self.oracle);b.run()
            self.assertNotIn('made',b.cards)
            self.assertEqual(sum(s[0]=='choose_target_card' for s in b.steps),1 if seat==0 else 0)
            b=m.Board(self.rows['Sparkspitter'],'haste_trample',seat,self.rows,self.oracle);b.run()
            self.assertEqual(b.life[1-seat],19)
            self.assertEqual(b.cards['made'][2],m.GONE)
            b=m.Board(self.rows['Gargoyle Castle'],'create',seat,self.rows,self.oracle);b.run()
            self.assertEqual(b.cards['source'][2],m.GRAVE)
            self.assertEqual(b.pools,[list(m.ZERO),list(m.ZERO)])
            modes=[s for s in b.steps if s[0]=='choose_activation_mode']
            self.assertEqual(modes[0][3],'Generate a Gargoyle')

    def test_token_identity_and_automatic_mana_contracts(self):
        for n,pin in m.profiles()['sources'].items():
            c=pin['registry']['csvid']
            for mode in m.MODES[c]:
                for seat in (0,1):
                    b=m.Board(self.rows[n],mode,seat,self.rows,self.oracle);b.run()
                    self.assertFalse(any(s[0]=='assert_card_name' for s in b.steps))
                    if 'made' in b.cards and not (c==m.METRO and mode=='forced_discard'):
                        self.assertTrue(any(s[:2]==('assert_card','made') and s[3]=='csvid' for s in b.steps))
                    if (c==m.CASTLE and mode in ('mana','tapped')) or (c==m.NEST and mode=='host_mana'):
                        self.assertFalse(any(s[0] in ('choose_activation_mode','require_activation_mode') for s in b.steps))
                        host='host' if c==m.NEST else 'source'
                        self.assertTrue(any(s[:2]==('activate',host) and s[5]==1 for s in b.steps))
                        self.assertEqual(b.pools,[list(m.ZERO),list(m.ZERO)])
                        self.assertTrue(any(s[:2]==('cast','spend') for s in b.steps))

    def test_expansion_actual_selector_protocols(self):
        for seat in (0,1):
            for mode in ('blue','red','flying','replay'):
                b=m.Board(self.rows['Wand of the Elements'],mode,seat,self.rows,self.oracle);b.run()
                dialogs=[s for s in b.steps if s[0]=='choose_dialog']
                self.assertEqual(len(dialogs),2 if mode=='replay' else 1)
                self.assertTrue(all(s[5]==int(mode=='red') for s in dialogs))
                self.assertFalse(any(s[0]=='choose_activation_mode' for s in b.steps))
                self.assertEqual(b.cards['land_cost'][2],m.GRAVE)
            for color in ('black','blue','green','red','white'):
                b=m.Board(self.rows['Diamond Kaleidoscope'],'mana_'+color,seat,self.rows,self.oracle);b.run()
                expected=1 if seat==1 else 0
                self.assertEqual(sum(s[0]=='choose_activation_mode' and s[3]=='Sac prism & get mana' for s in b.steps),expected)
            b=m.Board(self.rows['Metrognome'],'forced_discard',seat,self.rows,self.oracle);b.run()
            self.assertTrue(any(s[0]=='choose_zone_card' and s[4]==1-seat and s[5]==m.METRO for s in b.steps))

    def test_native_fixture_costs_and_unoffered_selectors(self):
        for seat in (0,1):
            for cid,mode in ((m.KEEPER,'create'),(m.METRO,'forced_discard')):
                name=next(n for n,r in self.rows.items() if r['csvid']==cid)
                b=m.Board(self.rows[name],mode,seat,self.rows,self.oracle);b.run()
                self.assertFalse(any(s[0]=='choose_player' for s in b.steps))
            for cid,qty in ((m.SANCT,1),(m.VARINA,2)):
                name=next(n for n,r in self.rows.items() if r['csvid']==cid)
                b=m.Board(self.rows[name],'create',seat,self.rows,self.oracle);b.run()
                choices=[s for s in b.steps if s[0]=='choose_zone_card']
                self.assertEqual(len(choices),qty)
                self.assertTrue(all(s[4]==seat for s in choices))
            b=m.Board(self.rows['Llanowar Mentor'],'token_mana',seat,self.rows,self.oracle);b.run()
            self.assertTrue(any(s[0]=='discard_policy' and s[5]==2 for s in b.steps))
            self.assertEqual(b.cards['spend'][2],m.GRAVE)
            b=m.Board(self.rows['Hammer of Purphoros'],'short_mana',seat,self.rows,self.oracle);b.run()
            self.assertEqual(b.entities['land_cost']['tapped'],1)
            self.assertEqual(b.cards['tap_spell'][2],m.GRAVE)

    def test_native_combat_and_eot_receipt_lifecycle(self):
        for seat in (0,1):
            b=m.Board(self.rows['Ib Halfheart, Goblin Tactician'],'self_block',seat,self.rows,self.oracle);b.run()
            self.assertTrue(any(s[0]=='attack' and s[1]=='source' and s[5]==1 for s in b.steps))
            self.assertFalse(any(s[0]=='attack' and s[1]=='made' for s in b.steps))
            b=m.Board(self.rows['Skirk Ridge Exhumer'],'dies',seat,self.rows,self.oracle);b.run()
            cut=next(i for i,s in enumerate(b.steps) if s[0]=='cleanup')
            prior=[s for s in b.steps[:cut] if s[0]=='assert_card' and s[1]=='enemy' and s[3]=='power']
            after=[s for s in b.steps[cut:] if s[0]=='assert_card' and s[1]=='enemy' and s[3]=='power']
            self.assertEqual(prior[-1][5],6);self.assertEqual(after[-1][5],7)

    def test_ai_mentor_single_discard_then_real_fog_draw(self):
        b=m.Board(self.rows['Llanowar Mentor'],'token_mana',1,self.rows,self.oracle);b.run()
        self.assertEqual([(r,z) for r,p,z,c,f in b.setup if p==1 and z==m.HAND],[('source',m.HAND),('discard',m.HAND)])
        self.assertTrue(any(r=='spend' and z==m.LIBRARY for r,p,z,c,f in b.setup))
        ops=[s[0] for s in b.steps];u=ops.index('upkeep_step');d=ops.index('draw_step');self.assertEqual(d,u+1)
        self.assertEqual(ops[u-1],'untap_step')
        paid=next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='spend');self.assertLess(d,paid)
        rebound=next(i for i,s in enumerate(b.steps) if s[0]=='bind_hand' and s[1]=='spend');self.assertLess(d,rebound);self.assertLess(rebound,paid)
        self.assertEqual(b.cards['discard'][2],m.GRAVE);self.assertEqual(b.cards['spend'][2],m.GRAVE)

if __name__=='__main__':unittest.main()
