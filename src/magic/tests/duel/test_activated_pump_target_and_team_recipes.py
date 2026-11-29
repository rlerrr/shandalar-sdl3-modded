"""Focused whole-record and genuine printed rider composition guards."""
from copy import deepcopy
import unittest
import activated_pump_target_and_team_recipes as m

class PumpGuards(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  pins=m.profiles();items=pins['sources']|pins['witnesses']
  cls.oracle={n:p['oracle'] for n,p in items.items()};cls.rows={n:p['registry'] for n,p in items.items()}
  cls.names={p['registry']['csvid']:n for n,p in pins['sources'].items()}
 def board(self,csvid,mode,seat=0):return m.trial(csvid,self.names[csvid],f'{mode}_{seat}',self.rows,self.oracle)
 def test_whole_record_and_strict_version(self):
  m.validate_witnesses(self.oracle,self.rows)
  for csvid,name in self.names.items():
   o=self.oracle[name];shape=m.classify(o,csvid)
   d=dict(family=m.FAMILY,version=2,params=shape,oracle_text=o['oracle_text'],variants=[m.variants(shape)[0]])
   m.spec(d,o)
   with self.assertRaises(ValueError):m.spec(dict(d,version=2.0),o)
   changed=deepcopy(o);changed['oracle_text']+=' Changed.'
   with self.assertRaises(ValueError):m.spec(d,changed)
 def test_seventeen_sources_complete_variants(self):
  self.assertEqual(len(m.SOURCES),17)
  for csvid,name in self.names.items():
   for variant in m.variants(dict(csvid=csvid)):
    b=m.trial(csvid,name,variant,self.rows,self.oracle)
    self.assertEqual(len(b.setup),len({r[0] for r in b.setup}));self.assertTrue(b.steps)
 def test_dragon_rewards_filter_controller_and_real_token(self):
  blade=self.board(m.BLADE,'dragons',1)
  self.assertEqual(blade.boosts['foe_dragon'],(1,1));self.assertNotIn('other',blade.boosts)
  queen=self.board(m.LATHLISS,'team')
  self.assertEqual(queen.boosts['token'],(1,0));self.assertNotIn('foe_dragon',queen.boosts)
  self.assertEqual(queen.base_stats('token'),(5,5))
  self.assertTrue(any(s[0]=='assert_matching_permanents' and s[3]=='subtype_Dragon' and s[5]==1 for s in queen.steps))
 def test_foreign_entries_use_actual_other_turn(self):
  for csvid,mode in ((m.PURPHOROS,'foe_entry'),(m.LATHLISS,'foe_dragon')):
   b=self.board(csvid,mode)
   index=next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='entrant')
   before=b.steps[:index]
   self.assertTrue(any(s[0]=='advance_turn' for s in before))
   self.assertTrue(any(s[0]=='untap_step' and s[4]==1 for s in before))
   self.assertEqual(b.objects['entrant']['player'],1)
 def test_golem_selections_are_real_and_automated_gap_explicit(self):
  variants=m.variants(dict(csvid=m.ARTISAN));self.assertIn('haste_0',variants);self.assertNotIn('haste_1',variants)
  for mode in ('flying','trample','haste'):
   b=self.board(m.ARTISAN,mode)
   self.assertTrue(any(s[0]=='choose_dialog' and s[5]=={'trample':0,'haste':1,'flying':2}[mode] for s in b.steps))
  ai=self.board(m.ARTISAN,'trample',1)
  self.assertFalse(any(s[0]=='choose_dialog' for s in ai.steps))
  self.assertLess(next(i for i,s in enumerate(ai.steps) if s[0]=='advance_combat'),next(i for i,s in enumerate(ai.steps) if s[0]=='activate' and s[1]=='source'))
 def test_loyalty_ultimate_is_earned_over_real_turns(self):
  b=self.board(m.GIDEON,'ultimate',1)
  self.assertEqual(sum(s[0]=='activate' and s[1]=='source' for s in b.steps),4)
  self.assertEqual(sum(s[0]=='advance_turn' for s in b.steps),6)
  self.assertEqual([s[5] for s in b.steps if s[0]=='assert_counter' and s[3]=='loyalty'],[5,7,9,11,1])
  self.assertFalse(any(s[0] in ('set_life','destroy') for s in b.steps))

 def test_bladewing_entry_uses_future_csvid_intent_not_live_stamp(self):
  modes=[mode for mode in m.FOLLOWERS[m.BLADE] if mode!='decline']
  self.assertEqual(len(modes),6)
  for mode in modes:
   b=self.board(m.BLADE,mode)
   self.assertFalse(any(s[0]=='choose_trigger_source' for s in b.steps))
   intents=[i for i,s in enumerate(b.steps) if s[0]=='choose_trigger']
   self.assertEqual(len(intents),2 if mode=='return' else 1)
   for i in intents:
    self.assertEqual(b.steps[i][1],'source')
    self.assertEqual(b.steps[i][4],0)
    self.assertTrue(any(s[0]=='cast' and s[1]=='source' for s in b.steps[:i]))
    self.assertTrue(any(s[0]=='resolve' for s in b.steps[i+1:]))
  decline=self.board(m.BLADE,'decline')
  self.assertFalse(any(s[0]=='choose_trigger' for s in decline.steps))

if __name__=='__main__':unittest.main()
