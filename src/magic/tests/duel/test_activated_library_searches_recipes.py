"""Focused whole-record and actual-action pilot guards."""
from copy import deepcopy
import unittest
import activated_library_searches_recipes as m
class SearchGuards(unittest.TestCase):
 def setUp(self):
  p=m.profiles();self.o={n:p['oracle'] for n,p in (p['sources']|p['witnesses']).items()};self.r={n:p['registry'] for n,p in (p['sources']|p['witnesses']).items()}
 def board(self,cid,mode,seat=0):
  name=next(n for n,r in self.r.items() if r['csvid']==cid);return m.trial(cid,name,f'{mode}_{seat}',self.r,self.o)
 def test_whole_oracle_and_registry(self):
  m.validate_witnesses(self.o,self.r)
  for n,p in m.profiles()['sources'].items():
   for field,value in [('oracle_text','changed'),('mana_cost','{0}'),('keywords',['Flying'])]:
    changed=deepcopy(self.o[n]);changed[field]=value
    with self.assertRaises(ValueError):m.classify(changed,p['registry']['csvid'])
 def test_exact_version_and_case_scope(self):
  for n,p in m.profiles()['sources'].items():
   shape=m.classify(self.o[n],p['registry']['csvid']);d=dict(family=m.FAMILY,version=2,params=shape,oracle_text=self.o[n]['oracle_text'],variants=m.variants(shape));m.spec(d,self.o[n])
   for v in (True,2.0,'2',1):
    with self.assertRaises(ValueError):m.spec(dict(d,version=v),self.o[n])
   with self.assertRaises(ValueError):m.spec(dict(d,variants=d['variants'][:-1]),self.o[n])
 def test_no_injected_effects(self):
  for cid in m.SOURCES:
   for mode in m.MODES[cid]:
    for seat in (0,1):
     b=self.board(cid,mode,seat);self.assertFalse({s[0] for s in b.steps}&{'set_counter','set_life','put_into_play','set_history','reset_death_history'})
 def test_no_match_libraries_are_actually_ineligible(self):
  for cid in (m.FLUTE,m.FARM,m.VANGUARD):
   b=self.board(cid,'no_match');names=[o['name'] for o in b.objects.values() if o['player']==0 and o['zone']=='library']
   self.assertTrue(names)
   for n in names:
    r=self.o[n]
    if cid==m.FLUTE:self.assertTrue('Creature' not in r['type_line'] or sum(m.cost_from_oracle(r))>2)
    elif cid==m.FARM:self.assertNotIn('Basic Land',r['type_line'])
    else:self.assertTrue('Rebel' not in r['type_line'] or sum(m.cost_from_oracle(r))>4)
 def test_farmhand_is_real_fresh_sacrifice_and_muscle_rider(self):
  for seat in (0,1):
   b=self.board(m.FARM,'basic',seat);act=next(i for i,s in enumerate(b.steps) if s[0]=='activate');self.assertFalse(any(s[0]=='advance_turn' for s in b.steps[:act]));self.assertEqual(b.objects['source']['zone'],'graveyard')
   for mode,expected in [('muscle_self',6),('muscle_foe',6),('muscle_live',5)]:
    b=self.board(m.FARM,mode,seat);self.assertTrue(any(s[0]=='cast' and s[1]=='muscle' for s in b.steps));self.assertTrue(any(s[0]=='assert_card' and s[1]=='bear' and s[3]=='power' and s[5]==expected for s in b.steps))
 def test_verge_uses_real_land_entry_and_exact_two(self):
  b=self.board(m.VERGE,'basic');play=next(i for i,s in enumerate(b.steps) if s[0]=='play_land');act=next(i for i,s in enumerate(b.steps) if s[0]=='activate');self.assertLess(play,act);self.assertEqual(sum(s[0]=='advance_turn' for s in b.steps[play:act]),2);self.assertEqual(b.balances[0],[0]*6);self.assertEqual(b.shuffles,[1,0])
  b=self.board(m.VERGE,'typed_nonbasic');self.assertEqual(b.balances[0],[1,0,0,0,0,0]);self.assertEqual({o['name'] for o in b.objects.values() if o['player']==0 and o['zone']=='battlefield'},{'Dryad Arbor','Mistveil Plains'})
 def test_vanguard_destruction_after_surviving_damage(self):
  for seat in (0,1):
   b=self.board(m.VANGUARD,'defend',seat);damage=next(i for i,s in enumerate(b.steps) if s[0]=='combat_damage');end=next(i for i,s in enumerate(b.steps) if s[0]=='end_combat');self.assertLess(damage,end);self.assertIn(('assert_card','source','','in_play',0,1,0,0,0),b.steps[damage:end]);self.assertEqual(b.objects['source']['zone'],b.objects['attacker']['zone']);self.assertEqual(b.objects['source']['zone'],'graveyard')
 def test_arcum_follows_target_controller_and_true_owner(self):
  for seat in (0,1):
   b=self.board(m.ARCUM,'foe',seat);self.assertTrue(any(s[0]=='choose_zone_card' and s[4]==1-seat for s in b.steps));self.assertEqual(b.shuffles[1-seat],1);self.assertEqual(b.shuffles[seat],0)
   b=self.board(m.ARCUM,'foreign_owned',seat);self.assertEqual(b.objects['victim']['player'],1-seat);self.assertEqual(b.objects['victim']['zone'],'graveyard');self.assertEqual(next(r for r in b.setup if r[0]=='victim')[4],16)
 def test_actual_response_before_resolution(self):
  for seat in (0,1):
   b=self.board(m.ARCUM,'target_lost',seat);self.assertFalse(any(s[0]=='cast_response' for s in b.steps));self.assertTrue(any(s[0]==('cast' if seat==0 else 'choose_priority') and s[1]=='response' for s in b.steps));self.assertEqual(sum(s[0]=='cast' and s[1]=='response' for s in b.steps),int(seat==0));self.assertEqual(b.shuffles,[0,0]);self.assertEqual(b.objects['victim']['zone'],'hand')
   b=self.board(m.WAY,'condition_lost',seat);self.assertEqual(b.objects['foe_land_0']['zone'],'hand');self.assertEqual(b.shuffles[seat],1)
 def test_legal_declines_and_replay(self):
  for cid,mode in ((m.FLUTE,'fail_to_find'),(m.FARM,'fail_to_find'),(m.VERGE,'fail_to_find'),(m.VANGUARD,'fail_to_find'),(m.ARCUM,'decline'),(m.WAY,'fail_to_find')):
   b=self.board(cid,mode);self.assertTrue(any(s[0]=='choose_optional_zone' for s in b.steps));self.assertEqual(b.shuffles[0],1);self.assertTrue(any(s[0]=='assert_forced_zone_choices' and s[5]==0 for s in b.steps))
   b=self.board(cid,m.MODES[cid][0]);self.assertEqual(b.steps[0][0],'capture');self.assertEqual(b.steps[-1][0],'assert_recorded_state')

 def test_counter_costs_use_actual_activations(self):
  for seat in (0,1):
   b=self.board(m.RING,'deplete',seat);self.assertEqual(sum(s[0]=='activate' and s[1]=='source' for s in b.steps),3);self.assertEqual(b.shuffles[seat],3);self.assertGreaterEqual(sum(s[0]=='advance_turn' for s in b.steps),6)
   b=self.board(m.YISAN,'progress_three',seat);self.assertEqual(sum(s[0]=='activate' and s[1]=='source' for s in b.steps),3);self.assertEqual(b.shuffles[seat],3)
 def test_phyrexian_alternatives_preserve_generic_fee(self):
  for seat in (0,1):
   b=self.board(m.POD,'life',seat);self.assertEqual(b.life[seat],18);self.assertEqual(b.balances[seat],[0]*6);self.assertEqual(b.objects['fuel']['zone'],'graveyard')
   b=self.board(m.POD,'cast_life',seat);self.assertEqual(b.life[seat],18);self.assertEqual(sum(s[0]=='choose_number' and s[5]==1 for s in b.steps),1)
 def test_sacrifice_type_quantity_and_library_ownership(self):
  for cid in (m.FORGE,m.LIFESPINNER):
   for seat in (0,1):
    b=self.board(cid,'self_cost',seat);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(sum(o['zone']=='graveyard' and o['player']==seat for o in b.objects.values()),3);self.assertEqual(b.shuffles[1-seat],0)
  for cid,mode in ((m.HARVESTER,'kindred_zombie'),(m.OVERLORD,'kindred_search')):
   b=self.board(cid,mode);self.assertEqual(b.objects[b.find_card('Nameless Inversion',0,'hand')]['zone'],'hand')
 def test_restricted_mana_is_spent_only_by_allowed_actions(self):
  for seat in (0,1):
   for mode,remaining in [('mana_artifact',0),('mana_nonartifact',2),('mana_ability',1)]:
    b=self.board(m.WEAPONSMITH,mode,seat);self.assertEqual(b.artifact_pool[seat],remaining);self.assertTrue(any(s[0]=='activate' and s[1]=='source' for s in b.steps));self.assertTrue(any(s[0]=='assert_mana' and s[8]==6 for s in b.steps))


 def test_blighted_woodland_actual_ai_mana_dialog(self):
  for mode in ('mana','wrong_color_mana'):
   b=self.board(m.WOODLAND,mode,1);act=next(i for i,s in enumerate(b.steps) if s[0]=='activate');self.assertEqual(b.steps[act-1],('choose_dialog','','','',1,0,0,0,0))
   b=self.board(m.WOODLAND,mode,0);self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps))
  b=self.board(m.LANDSCAPE,'mana',1);self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps))

if __name__=='__main__':unittest.main()
