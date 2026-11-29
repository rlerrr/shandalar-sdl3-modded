"""Ordinary discovery guards; no caller globals or runtime invocation required."""
from pathlib import Path
import copy
import json
import sys
import unittest

STAGE=Path(__file__).resolve().parent
ROOT=next(p for p in STAGE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file())
sys.path[:0]=[str(STAGE),str(ROOT/'src/magic/tests/duel')]
import combat_history_cast_riders_recipes as m

class CombatHistoryGuards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from generate_cases import registry
        cls.rows={r['name']:r for r in registry() if r['kind']!='internal'}
        cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards']
        cls.cases=[]
        for n,pin in m.profiles()['sources'].items():
            c=pin['registry']['csvid'];s=m.classify(cls.oracle[n],c)
            d=dict(family=m.FAMILY,version=2,params=s,oracle_text=cls.oracle[n]['oracle_text'],variants=m.variants(s))
            cls.cases+=m.expand(n,c,d,s,d['variants'],cls.rows,cls.oracle)
    def test_whole_oracle_pins(self):
        m.validate_witnesses(self.oracle,self.rows)
        for n,pin in m.profiles()['sources'].items():
            changed=copy.deepcopy(self.oracle[n]);changed['oracle_text']+='\nFlying'
            with self.assertRaises(ValueError):m.classify(changed,pin['registry']['csvid'])
    def test_kindred_types_preserved(self):
        for c in (m.KNOWLEDGE,m.MORSEL,m.NOGGIN,m.THRONG):
            p=next(x for x in m.profiles()['sources'].values() if x['registry']['csvid']==c)
            self.assertTrue(p['oracle']['type_line'].startswith('Kindred Sorcery'))
    def test_no_fabricated_history_or_tokens(self):
        for c in self.cases:
            self.assertFalse(any(s['name']=='Faerie Rogue' for s in c['setup']))
            self.assertFalse(any(s['op'] in ('set_counter','set_trap','set_card','set_power','set_subtype') for s in c['steps']))
    def test_complete_combats(self):
        for c in self.cases:
            stage=None
            for s in c['steps']:
                if s['op']=='begin_attackers':self.assertIsNone(stage,c['name']);stage='declaration'
                elif s['op']=='advance_combat':self.assertEqual(stage,'declaration',c['name']);stage='damage'
                elif s['op']=='combat_damage':self.assertEqual(stage,'damage',c['name']);stage='end'
                elif s['op']=='end_combat':self.assertEqual(stage,'end',c['name']);stage=None
            self.assertIsNone(stage,c['name'])
    def test_actual_paid_primary(self):
        for c in self.cases:self.assertTrue(any(s['op']=='cast' and s.get('ref')=='source' for s in c['steps']))
    def test_real_prowl_menu_precedes_cast(self):
        for c in self.cases:
            steps=c['steps']
            for i,s in enumerate(steps):
                if s['op']=='cast' and s.get('ref')=='source' and 'normal_choice' in c['name']:
                    self.assertTrue(any(x['op']=='choose_dialog' and x['value']==1 for x in steps[max(0,i-4):i]))
    def test_knowledge_implicit_opponent(self):
        for c in self.cases:
            if f'_{m.KNOWLEDGE}_' in c['name']:
                self.assertFalse(any(s['op']=='choose_player' for s in c['steps']))
    def test_scheduled_turn_runs_actual_untap(self):
        for c in self.cases:
            for i,s in enumerate(c['steps']):
                if s['op']=='advance_scheduled_turn':
                    self.assertEqual(c['steps'][i+1],dict(op='untap_step',player=s['value']))
                    self.assertEqual(c['steps'][i+2],dict(op='turn',player=s['value'],value=0))
    def test_throng_normal_choice_both_prices_available(self):
        for c in self.cases:
            if f'_{m.THRONG}_normal_choice_' not in c['name']:continue
            p=int(c['name'].rsplit('_',1)[1]);cast=next(i for i,x in enumerate(c['steps']) if x['op']=='cast' and x.get('ref')=='source')
            prefix=c['steps'][:cast];fund=[x for x in prefix if x['op']=='set_mana' and x.get('player')==p and x.get('color')==0][-1]
            self.assertEqual(fund['value'],5)
            self.assertIn(dict(op='choose_dialog',player=p,value=1),prefix[-3:])
            self.assertIn(dict(op='assert_mana',player=p,color=0,value=2),c['steps'][cast+1:cast+14])
    def test_all_modes_and_seats(self):
        self.assertEqual(len({c['name'] for c in self.cases}),sum(len(v)*2 for v in m.MODES.values()))
        for cid,modes in m.MODES.items():
            for mode in modes:
                for p in (0,1):self.assertIn(m.label(cid,mode,p),{c['name'] for c in self.cases})
    def test_replay_and_supported_token_observers(self):
        for c in self.cases:
            if '_replay_' in c['name']:
                self.assertTrue(any(s['op']=='ai_roundtrip' for s in c['steps']))
                self.assertTrue(any(s['op']=='assert_recorded_state' for s in c['steps']))
            self.assertFalse(any(s.get('property') in ('subtype_Faerie','flying') and s['op']=='assert_matching_permanents' for s in c['steps']))
    def test_raid_damage_waits_for_real_damage_boundary(self):
        for c in self.cases:
            if not any(f'_{cid}_' in c['name'] for cid in (m.PIERCER,m.PYROMANCER)) or any(f'_{v}_' in c['name'] for v in ('short_mana','countered')):continue
            steps=c['steps'];source=next(i for i,s in enumerate(steps) if s['op']=='cast' and s.get('ref')=='source')
            settle=next(i for i,s in enumerate(steps) if s['op']=='cast' and s.get('ref')=='settle_spell')
            self.assertLess(source,settle)
            self.assertFalse(any(s['op']=='assert_life' for s in steps[source:settle]))
            self.assertTrue(any(x['ref']=='settler' and x['name']=='Craw Wurm' and x['zone']=='battlefield' for x in c['setup']))
    def test_runtime_warrior_reentry(self):
        for c in self.cases:
            self.assertFalse(any(s['name']=='Warrior' for s in c['setup']))
            if f'_{m.HORDECHIEF}_reentry_' not in c['name']:continue
            casts=[i for i,s in enumerate(c['steps']) if s['op']=='cast' and s.get('ref')=='source']
            self.assertEqual(len(casts),2)
            self.assertTrue(any(s['op']=='bind_hand' and s['ref']=='source' for s in c['steps'][casts[0]:casts[1]]))
    def test_fortune_bounded_real_order_choices(self):
        for c in self.cases:
            if f'_{m.FORTUNE}_' not in c['name'] or any(f'_{v}_' in c['name'] for v in ('short_mana','countered')):continue
            count=sum(s['op']=='choose_zone_card' for s in c['steps'])
            self.assertEqual(count,0 if '_empty_library_' in c['name'] else 1 if '_short_library_' in c['name'] else 6 if '_replay_' in c['name'] else 3)

if __name__=='__main__':unittest.main()
