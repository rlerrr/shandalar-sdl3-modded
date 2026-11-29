"""Guard independent Oracle, typed cast transport and real rider events."""
import unittest,json,sys
from copy import deepcopy
from pathlib import Path
ROOT=next(p for p in Path(__file__).resolve().parents if (p/'src/magic/tests/duel/data/oracle.json').exists())
sys.path.insert(0,str(ROOT/'src/magic/tests/duel'))
from generate_cases import registry
import receiver_damage_prevention_riders_recipes as m

class PreventionGuards(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  root=next(p for p in Path(__file__).resolve().parents if (p/'src/magic/tests/duel/data/oracle.json').exists())
  cls.oracle=json.loads((root/'src/magic/tests/duel/data/oracle.json').read_bytes())['cards']
  cls.rows={r['name']:r for r in registry() if r['kind']!='internal'}
 def board(self,c):
  name=next(n for n,r in self.rows.items() if r['csvid']==c)
  b=m.Board(c,name,m.CONTROLS[c].rsplit('_',1)[0],0,self.rows,self.oracle);b.run();return b
 def test_whole_oracle_and_registry_mutations_rejected(self):
  m.validate_witnesses(self.oracle,self.rows)
  for n,p in m.profiles()['sources'].items():
   c=p['registry']['csvid'];m.classify(self.oracle[n],c)
   for field in ('oracle_text','mana_cost','oracle_id'):
    o=deepcopy(self.oracle[n]);o[field]+=' changed'
    with self.assertRaises(ValueError):m.classify(o,c)
   rows=deepcopy(self.rows);rows[n]['handler']='card_dummy'
   with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,rows)
 def test_real_events_no_effect_or_history_setters(self):
  for c in m.CONTROLS:
   b=self.board(c);ops=[s[0] for s in b.steps]
   self.assertFalse(set(ops)&{'deal_damage','set_life','set_counter','set_zone','spawn_legacy','set_phase'})
   self.assertEqual([s[4] for s in b.steps if s[0]=='set_mana' and s[5]==0][:12],[0]*6+[1]*6)
   self.assertTrue(any(s[0]=='assert_choices_consumed' for s in b.steps))
 def test_combat_and_delayed_riders_have_real_witnesses(self):
  b=self.board(m.GLYPH);ops=[s[0] for s in b.steps]
  self.assertLess(ops.index('block'),ops.index('cast'));self.assertLess(ops.index('end_combat'),ops.index('cleanup'))
  b=self.board(m.BOON);ops=[s[0] for s in b.steps]
  self.assertEqual([b.objects[r]['name'] for r in ('parent','second','remove_counters')],['Shock','Shock','Aether Snap'])
  self.assertLess(ops.index('cleanup'),next(i for i,s in enumerate(b.steps) if s[0]=='cast' and s[1]=='remove_counters'))
  self.assertIn(('assert_card','victim','','toughness',0,6,0,0,0),b.steps)
 def test_channel_no_target_denial_has_no_invented_choices(self):
  b=self.board(m.CHANNEL)
  self.assertFalse(any(z==1 for r,p,z,i,f in b.setup))
  self.assertFalse(any(s[0].startswith('choose_') for s in b.steps))
  self.assertIn(('cast','source','','',0,0,0,0,0),b.steps)
  self.assertEqual(b.objects['source']['zone'],'hand')
 def test_silhouette_duplicate_transport_reaffirms_one_target(self):
  b=self.board(m.SILHOUETTE);ops=[s[0] for s in b.steps];i=ops.index('choose_target_if_offered')
  self.assertEqual(b.steps[i-1][0:2],('choose_target','victim'))
  self.assertEqual(b.steps[i][1],'victim')
  self.assertEqual(ops[i+1:i+4],['seal_conditional_choice','cast_response','finish_conditional_choice'])
  self.assertEqual(b.steps[i+3][5],-1)
 def test_matrix_every_variant_has_real_payment_and_no_synthetic_state(self):
  for c in m.CONTROLS:
   n=next(n for n,r in self.rows.items() if r['csvid']==c)
   for v in m.variants(dict(csvid=c)):
    k,p=v.rsplit('_',1);b=m.Board(c,n,k,int(p),self.rows,self.oracle);b.run();ops=[s[0] for s in b.steps]
    self.assertFalse(set(ops)&{'deal_damage','set_life','set_counter','set_zone','spawn_legacy','set_phase'})
    self.assertEqual(sum(s[0] in ('cast','cast_response') and s[1]=='source' for s in b.steps),2 if k=='replay' else 1)
    if k=='attacking_ping':self.assertIn('Vitalize',[o['name'] for o in b.objects.values()]);self.assertIn('activate',ops)
 def test_both_seats_and_real_expiry_before_later_damage(self):
  for c in m.MODES:
   if c==m.CHANNEL:continue
   vs=m.variants(dict(csvid=c));self.assertTrue(any(v.endswith('_0') for v in vs));self.assertTrue(any(v.endswith('_1') for v in vs))
   if c==m.GLYPH:continue
   n=next(n for n,r in self.rows.items() if r['csvid']==c);b=m.Board(c,n,'expiry',1,self.rows,self.oracle);b.run()
   cut=next(i for i,s in enumerate(b.steps) if s[0]=='advance_turn')
   self.assertTrue(any(s[0]=='cast' and s[1]=='source' for s in b.steps[:cut]))
   self.assertTrue(any(s[0] in ('cast','attack') for s in b.steps[cut:]))

if __name__=='__main__':unittest.main()
