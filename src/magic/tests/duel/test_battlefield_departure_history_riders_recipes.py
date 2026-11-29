"""Self-contained ordinary discovery guards for whole-card departure histories."""
from pathlib import Path
import copy
import json
import sys
import unittest

STAGE=Path(__file__).resolve().parent
ROOT=next(p for p in STAGE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file())
sys.path[:0]=[str(STAGE),str(ROOT/'src/magic/tests/duel')]
import battlefield_departure_history_riders_recipes as m

class DepartureHistoryGuards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from generate_cases import registry
        cls.rows={r['name']:r for r in registry() if r['kind']!='internal'}
        cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards']
        cls.cases=[]
        for name,pin in m.profiles()['sources'].items():
            cid=pin['registry']['csvid'];s=m.classify(cls.oracle[name],cid)
            d=dict(family=m.FAMILY,version=2,params=s,oracle_text=cls.oracle[name]['oracle_text'],variants=m.variants(s))
            cls.cases+=m.expand(name,cid,d,s,d['variants'],cls.rows,cls.oracle)
    def test_whole_record_pins(self):
        m.validate_witnesses(self.oracle,self.rows)
        for name,pin in m.profiles()['sources'].items():
            bad=copy.deepcopy(self.oracle[name]);bad['oracle_text']+='\nHaste'
            with self.assertRaises(ValueError):m.classify(bad,pin['registry']['csvid'])
    def test_source_registry_pin(self):
        changed=copy.deepcopy(self.rows);name=next(iter(m.profiles()['sources']));changed[name]['handler']='card_dummy'
        with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,changed)
    def test_every_mode_both_seats(self):
        names={c['name'] for c in self.cases}
        self.assertEqual(len(names),sum(len(v)*2 for v in m.MODES.values()))
        for cid,modes in m.MODES.items():
            for mode in modes:
                for p in (0,1):self.assertIn(m.label(cid,mode,p),names)
    def test_no_constructed_tokens_or_history(self):
        for case in self.cases:
            self.assertFalse(any(x['name'] in m.TOKENS for x in case['setup']))
            self.assertFalse(any(x['op'] in ('reset_death_history','set_counter','set_card_available','set_card','set_power') for x in case['steps']))
    def test_actual_paid_primary_or_reanimation(self):
        for c in self.cases:self.assertTrue(any(s['op']=='cast' and s.get('ref') in ('source','revive') for s in c['steps']))
    def test_pending_death_real_response(self):
        for c in self.cases:
            if '_pending_death_' not in c['name']:continue
            seq=c['steps'];cast=next(i for i,x in enumerate(seq) if x['op']=='cast' and x.get('ref')=='source')
            response=next(i for i,x in enumerate(seq) if x['op']=='cast_response' and x.get('ref')=='death_spell')
            self.assertLess(cast,response)
            self.assertTrue(any(x['op']=='announce_spell' and x['ref']=='source' for x in seq[cast:response]))
            self.assertTrue(any(x['op']=='resolve_response' for x in seq[response:]))
    def test_tap_cost_real_two_distinct_helpers(self):
        for c in self.cases:
            if f'_{m.PRIEST}_' not in c['name']:continue
            for i,s in enumerate(c['steps']):
                if s['op']=='activate' and s.get('ref')=='source' and s.get('value')==1:
                    self.assertEqual([x['ref'] for x in c['steps'][i-2:i]],['helper1','helper2'])
                    self.assertTrue(all(x['op']=='choose_target' for x in c['steps'][i-2:i]))
    def test_random_return_never_forces_a_selection(self):
        for c in self.cases:
            if f'_{m.SLEUTH}_' in c['name']:
                self.assertFalse(any(s['op'] in ('choose_zone_card','choose_zone','choose_target') and s.get('ref')!='victim' for s in c['steps']))
    def test_fatal_push_no_probe_as_final_legality(self):
        for c in self.cases:
            if f'_{m.PUSH}_' in c['name']:self.assertFalse(any(s['op'] in ('can_cast','can_target_creature','require_can_cast') for s in c['steps']))
    def test_complete_combat_lifecycle(self):
        for c in self.cases:
            phase=None
            for s in c['steps']:
                if s['op']=='begin_attackers':self.assertIsNone(phase);phase='declare'
                elif s['op']=='advance_combat':self.assertEqual(phase,'declare');phase='damage'
                elif s['op']=='combat_damage':self.assertEqual(phase,'damage');phase='end'
                elif s['op']=='end_combat':self.assertEqual(phase,'end');phase=None
            self.assertIsNone(phase)
    def test_no_duplicate_end_boundary(self):
        for c in self.cases:
            ended=False
            for s in c['steps']:
                if s['op'] in ('advance_turn','advance_scheduled_turn'):self.assertFalse(ended,c['name']);ended=False
                elif s['op']=='restore':ended=False
                elif s['op']=='cleanup':self.assertFalse(ended,c['name']);ended=True
    def test_prior_morbid_resets_through_full_turn_gate(self):
        for c in self.cases:
            if f'_{m.BOAR}_prior_turn_' not in c['name']:continue
            p=int(c['name'].rsplit('_',1)[1]);turns=[(i,s) for i,s in enumerate(c['steps']) if s['op']=='advance_scheduled_turn']
            self.assertEqual([s['value'] for i,s in turns],[1-p,p])
            self.assertFalse(any(s['op']=='advance_turn' for s in c['steps']))
            death=next(i for i,s in enumerate(c['steps']) if s['op']=='cast' and s.get('ref')=='death_spell')
            primary=next(i for i,s in enumerate(c['steps']) if s['op']=='cast' and s.get('ref')=='source')
            self.assertLess(death,turns[0][0]);self.assertLess(turns[-1][0],primary)
    def test_replay_has_real_restore_and_compare(self):
        for c in self.cases:
            if '_replay_' in c['name']:
                ops=[s['op'] for s in c['steps']]
                self.assertIn('capture',ops);self.assertIn('ai_roundtrip',ops);self.assertIn('restore',ops);self.assertIn('assert_recorded_state',ops)
    def test_new_morbid_prior_turn_uses_summary_reset(self):
        for c in self.cases:
            if '_prior_turn_' not in c['name'] or not any(f'_{v}_' in c['name'] for v in m.MORBID_FOLLOWERS):continue
            self.assertEqual(sum(s['op']=='advance_scheduled_turn' for s in c['steps']),2)
            self.assertFalse(any(s['op']=='advance_turn' for s in c['steps']))
    def test_temporary_effect_expiration_keeps_permanent_counters(self):
        for c in self.cases:
            if not any(f'_{v}_' in c['name'] for v in (m.BANSHEE,m.REBEL,m.ULVENWALD)) or any(f'_{v}_' in c['name'] for v in ('short_mana','countered')):continue
            clean=next(i for i,s in enumerate(c['steps']) if s['op']=='cleanup')
            if any(f'_{v}_' in c['name'] for v in (m.BANSHEE,m.REBEL)) and any(f'_{v}_' in c['name'] for v in ('survive','own_creature')):
                target='own_target' if '_own_creature_' in c['name'] else 'enemy'
                tail=c['steps'][clean:]
                self.assertIn(dict(op='assert_card',ref=target,property='power',value=6),tail)
                self.assertIn(dict(op='assert_card',ref=target,property='toughness',value=6),tail)
    def test_harpoon_reentry_uses_fresh_live_target(self):
        for c in self.cases:
            if f'_{m.HARPOONER}_reentry_' not in c['name']:continue
            targets=[s['ref'] for s in c['steps'] if s['op']=='choose_target']
            self.assertIn('enemy2',targets)
            self.assertTrue(any(s['op']=='cast' and s.get('ref')=='tap_enemy2' for s in c['steps']))
            self.assertEqual(sum(s['op']=='cast' and s.get('ref')=='source' for s in c['steps']),2)
    def test_narnam_combat_uses_real_two_power_cancrix(self):
        for c in self.cases:
            if f'_{m.NARNAM}_' not in c['name'] or not any(f'_{v}_' in c['name'] for v in ('deathtouch','no_revolt_deathtouch','replay')):continue
            p=int(c['name'].rsplit('_',1)[1]);self.assertEqual(self.oracle['Armored Cancrix']['power'],'2')
            if '_no_revolt_deathtouch_' in c['name']:
                self.assertTrue(any(s['op']=='assert_zone_multiplicity' and s.get('player')==p and s.get('zone')=='graveyard' and s.get('index')==m.NARNAM and s.get('value')==1 for s in c['steps']))
            else:self.assertIn(dict(op='assert_card',ref='source',property='damage',value=2),c['steps'])
    def test_new_runtime_zombies_never_setup_tokens(self):
        for c in self.cases:self.assertFalse(any(s['name']=='Zombie' for s in c['setup']))

if __name__=='__main__':unittest.main()
