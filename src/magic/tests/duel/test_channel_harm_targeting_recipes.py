from pathlib import Path
from copy import deepcopy
import sys,json,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').exists())
sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import channel_harm_targeting_recipes as m
class ChannelHarmGuards(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from generate_cases import registry
  cls.oracle=json.loads((ROOT/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards'];cls.rows={r['name']:r for r in registry() if r['kind']!='internal'}
 def boards(self):
  for k in m.MODES:
   for p in (0,1):
    b=m.Board(m.CSVID,'Channel Harm',k,p,self.rows,self.oracle);b.run();yield b
 def test_whole_oracle_and_witness_changes_are_rejected(self):
  o=self.oracle['Channel Harm'];m.classify(o,m.CSVID);bad=deepcopy(o);bad['oracle_text']+=' Draw a card.'
  with self.assertRaises(ValueError):m.classify(bad,m.CSVID)
  bad=deepcopy(self.rows);bad['Blastoderm']['csvid']=-1
  with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,bad)
 def test_complete_declaration_required(self):
  f=HERE/'data/cases/cards/145/14527-channel-harm.json';d=json.loads(f.read_bytes())['recipes'][0];m.spec(d,self.oracle['Channel Harm']);self.assertEqual(len(d['variants']),18)
  bad=deepcopy(d);bad['variants'].pop()
  with self.assertRaises(ValueError):m.spec(bad,self.oracle['Channel Harm'])
 def test_targets_are_declared_before_ordinary_cast_and_observed_pending(self):
  for b in self.boards():
   if b.mode in ('no_creature','shroud_only'):continue
   ops=[s[0] for s in b.steps];i=ops.index('choose_target_if_offered');cast=next(j for j,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='source')
   self.assertLess(i,cast);self.assertEqual(b.steps[i][4],b.owner)
   counts=[(j,s) for j,s in enumerate(b.steps) if s[0] in ('require_spell_target_count','assert_spell_target_count')]
   self.assertEqual(len(counts),1);self.assertGreater(counts[0][0],cast);self.assertEqual(counts[0][1][5],1)
   self.assertEqual(b.objects['target']['player'],b.owner if b.mode=='own_target' else b.foe)
 def test_no_late_picker_or_synthetic_damage_counter_history(self):
  for b in self.boards():
   if b.mode in ('reflect_live','decline_reflect'):continue
   self.assertFalse(any(s[0] in ('deal_damage','set_counter','destroy','set_life','spawn_token','choose_dialog') for s in b.steps))
   cast=next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='source')
   self.assertFalse(any(s[0]=='choose_target_if_offered' for s in b.steps[cast+1:]))
   if b.mode in ('no_creature','shroud_only'):self.assertEqual(b.objects['source']['zone'],'hand')
 def test_real_target_loss_and_ownership_expiry_receipts(self):
  for b in self.boards():
   p,q=b.owner,b.foe
   if b.mode=='target_lost_before':self.assertEqual(b.life[p],18);self.assertTrue(any(s[0]=='cast_response' and s[1]=='kill' for s in b.steps))
   if b.mode=='target_lost_after':self.assertEqual(b.life[p],16);self.assertTrue(any(s[0]=='advance_turn' for s in b.steps))
   if b.mode=='permanent_scope':
    self.assertEqual((b.life[p],b.life[q]),(18,16));self.assertEqual(b.objects['target']['zone'],'graveyard')
    self.assertTrue(any(s[0]=='cast' and s[1]=='walker' for s in b.steps));self.assertEqual(b.objects['protected']['name'],'Blastoderm')
    for n in ('external','own_damage','walker_hit','expired'):self.assertTrue(any(s[0]=='cast' and s[1]==n for s in b.steps))
    self.assertTrue(any(s[0]=='assert_counter' and s[1]=='walker' and s[5]==1 for s in b.steps))

 def test_reflection_uses_only_the_announced_target(self):
  for p in (0,1):
   b=m.Board(m.CSVID,'Channel Harm','reflect_live',p,self.rows,self.oracle);b.run()
   targets=[i for i,s in enumerate(b.steps) if s[0]=='choose_target_if_offered'];self.assertEqual(len(targets),1)
   cast=next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='source');guard=next(i for i,s in enumerate(b.steps) if s[0]=='assert_spell_target_count')
   self.assertLess(targets[0],cast);self.assertLess(cast,guard);self.assertEqual(b.steps[targets[0]][1],'target');self.assertTrue(any(s[0]=='choose_dialog' for s in b.steps[guard+1:]))
 def test_optional_reflection_and_decline_have_real_damage_source_and_no_mutation(self):
  for k,damage in (('reflect_live',2),('decline_reflect',0)):
   for p in (0,1):
    b=m.Board(m.CSVID,'Channel Harm',k,p,self.rows,self.oracle);b.run();self.assertEqual(b.life,[20,20]);self.assertEqual(b.objects['external']['zone'],'graveyard')
    self.assertEqual([(s[4],s[5]) for s in b.steps if s[0]=='choose_dialog'],[(p,int(k=='decline_reflect'))])
    self.assertTrue(any(s[0]=='assert_card' and s[1]=='target' and s[3]=='damage' and s[5]==damage for s in b.steps))
    self.assertFalse({s[0] for s in b.steps}&{'deal_damage','set_counter','set_life','destroy','spawn_token'})
