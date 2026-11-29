"""Ordinary standalone discovery; exact pinned records and genuine action contracts."""
from pathlib import Path
from copy import deepcopy
import sys,unittest
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'src/magic/tests/duel/generate_cases.py').is_file());sys.path[:0]=[str(HERE),str(ROOT/'src/magic/tests/duel')]
import encoded_cipher_spell_casting_recipes as m
class CipherContracts(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  p=m.profiles();cls.oracle={n:v['oracle'] for n,v in (p['sources']|p['witnesses']).items()};cls.rows={n:v['registry'] for n,v in (p['sources']|p['witnesses']|p['runtime_tokens']).items()};cls.names={r['csvid']:n for n,r in cls.rows.items()}
 def board(self,c,mode='encode',p=0):return m.trial(c,self.names[c],mode+'_'+str(p),self.rows,self.oracle)
 def test_whole_records_and_strict_version(self):
  for n,p in m.profiles()['sources'].items():
   c=p['registry']['csvid'];s=m.classify(p['oracle'],c);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=p['oracle']['oracle_text'],variants=m.variants(s));m.spec(d,p['oracle'])
   for v in (True,2.0,'2'):
    with self.assertRaises(ValueError):m.spec(dict(d,version=v),p['oracle'])
   for k in ('oracle_text','mana_cost','colors','keywords'):
    bad=deepcopy(p['oracle']);bad[k]='changed' if isinstance(bad[k],str) else ['changed']
    with self.assertRaises(ValueError):m.classify(bad,c)
 def test_profile_and_exact_variant_scope(self):
  m.validate_witnesses(self.oracle,self.rows)
  for c in m.SOURCES:
   with self.assertRaises(ValueError):m.require_variants(dict(csvid=c),m.variants(dict(csvid=c))+['encode_1'])
  bad=deepcopy(self.rows);bad['Horror']['csvid']+=1
  with self.assertRaises(ValueError):m.validate_witnesses(self.oracle,bad)
 def test_encode_real_cost_physical_exile_link_copy_and_replay(self):
  for c in m.SOURCES:
   b=self.board(c);self.assertEqual(b.objects['source']['zone'],'exile');self.assertEqual(b.effects,2);self.assertEqual(b.objects['anchor']['zone'],'graveyard' if c==m.MADNESS else 'hand');self.assertEqual(b.steps[0][0],'capture');self.assertEqual(b.steps[-1][0],'assert_recorded_state');self.assertTrue(any(s[0]=='cast' and s[1]=='source' for s in b.steps));self.assertFalse(any(s[0]=='cast' and s[1]=='anchor' for s in b.steps));self.assertTrue(any(s[0]=='choose_trigger' and s[1]==('priority_anchor' if c==m.MADNESS else 'anchor') for s in b.steps))
 def test_normal_decline_both_seats_is_not_AI_copy_coverage(self):
  for c in m.SOURCES:
   for p in (0,1):
    b=self.board(c,'decline',p);self.assertEqual(b.effects,1);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertFalse(any(s[0]=='combat_damage' for s in b.steps));self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[0,0,1] if c==m.MADNESS and p==1 else [1])
 def test_pending_raw_source_includes_stack_logical_hand_does_not(self):
  for c in m.SOURCES:
   b=self.board(c,'decline');a=next(i for i,s in enumerate(b.steps) if s[0]=='cast');z=next(i for i,s in enumerate(b.steps) if s[0]=='announce_spell');mid=b.steps[a:z];self.assertTrue(any(s[0]=='assert_card' and s[1]=='source' and s[3]=='in_hand' and s[5]==0 for s in mid));self.assertTrue(any(s[0]=='assert_zone_multiplicity' and s[7]==c and s[6]==0 and s[5]==1 for s in mid))
 def test_real_counter_never_encodes_or_resolves_base_effect(self):
  for c in m.SOURCES:
   for p in (0,1):
    b=self.board(c,'counter',p);self.assertEqual(b.effects,0);self.assertFalse(b.encoding);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps));self.assertTrue(any(s[0]=='cast_response' for s in b.steps));self.assertEqual(b.pools,[list(m.ZERO),list(m.ZERO)])
 def test_real_block_damage_must_not_cast_copy(self):
  for c in m.SOURCES:
   if c==m.PLAGUE:continue
   b=self.board(c,'blocked');self.assertEqual(b.effects,1);self.assertEqual(b.objects['host']['zone'],'graveyard');self.assertEqual(b.damage['blocker'],2);self.assertEqual(b.objects['blocker']['name'],'Rumbling Baloth');self.assertEqual(b.objects['source']['zone'],'exile')
 def test_human_optional_copy_decline_and_noncombat(self):
  for c in m.SOURCES:
   b=self.board(c,'decline_copy');self.assertEqual(b.effects,1);self.assertFalse(any(s[0]=='choose_trigger' for s in b.steps))
  b=self.board(m.THOUGHT,'noncombat');self.assertEqual(b.effects,1);self.assertEqual(b.life,[20,19]);self.assertEqual(b.objects['host']['name'],'Prodigal Pyromancer');self.assertTrue(any(s[0]=='activate' and s[1]=='host' for s in b.steps))
 def test_cipher_copy_is_cast_independent_paid_observer(self):
  b=self.board(m.THOUGHT,'cast_event');self.assertEqual(b.objects['observer']['zone'],'battlefield');self.assertEqual(b.life[1],14);self.assertTrue(any(s[0]=='cast' and s[1]=='observer' for s in b.steps));self.assertEqual(b.effects,2)
 def test_real_delayed_owner_return_and_all_target_fizzle(self):
  b=self.board(m.VOID,'owner_return');self.assertEqual(b.true_owner['target'],0);self.assertEqual(b.objects['target']['player'],0);self.assertEqual(b.objects['target']['zone'],'battlefield');self.assertEqual(b.objects['second']['zone'],'battlefield');self.assertTrue(any(s[0]=='advance_turn' for s in b.steps))
  for c in (m.VOID,m.IDENTITY):
   b=self.board(c,'fizzle');self.assertEqual(b.effects,0);self.assertEqual(b.objects['target']['zone'],'hand');self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps))
 def test_actual_token_identity_stats_color_flight_and_clone_type(self):
  b=self.board(m.NIGHT);self.assertEqual(b.token_count,2);self.assertEqual(b.dynamic['produced_0'],dict(power=1,toughness=1,color=6,token=1,artifact=0,subtype_Horror=1))
  b=self.board(m.NIGHT,'flight');self.assertEqual(b.life[1],19);self.assertTrue(any(s[0]=='block' and s[1]=='ground' and s[5]==0 for s in b.steps))
  b=self.board(m.IDENTITY,'artifact');self.assertEqual(b.token_count,2);self.assertEqual(b.dynamic['produced_0']['artifact'],1);self.assertEqual(b.objects['produced_0']['name'],'Darksteel Relic')
 def test_ordered_loss_discard_sacrifice_and_empty_target(self):
  b=self.board(m.PLAGUE);self.assertEqual(b.life[1],16);self.assertEqual(b.objects['discard0']['zone'],'graveyard');self.assertEqual(b.objects['discard1']['zone'],'graveyard');self.assertEqual(b.objects['victim']['zone'],'graveyard');self.assertEqual(b.objects['victim']['name'],'Darksteel Relic')
  b=self.board(m.PLAGUE,'empty');self.assertEqual(b.effects,1);self.assertEqual(b.life[1],19);self.assertNotIn('victim',b.objects)
 def test_no_injected_history_effect_flags_and_real_repeated_hit(self):
  for c in m.SOURCES:
   b=self.board(c);self.assertFalse({s[0] for s in b.steps}&{'set_tapped','set_life','add_counter','reset_death_history','bind_internal_effect'});self.assertTrue(all(s[5]==0 for s in b.steps if s[0]=='assert_unused_choices'))
  b=self.board(m.THOUGHT,'repeat');self.assertEqual(b.effects,3);self.assertEqual(sum(s[0]=='combat_damage' for s in b.steps),2);self.assertEqual(b.life[1],16)
 def test_actual_automatic_opponent_target_has_no_unoffered_player_intent(self):
  for variant in m.VARIANTS[m.SLICE]:
   b=m.trial(m.SLICE,self.names[m.SLICE],variant,self.rows,self.oracle);self.assertFalse(any(s[0]=='choose_player' for s in b.steps));self.assertTrue(any(s[0]=='cast' and s[1]=='source' for s in b.steps))
  text=(ROOT/'src/manalinkeh/cards/gatecrash.c').read_text(encoding='utf8');start=text.index('int card_shadow_slice(');end=text.index('// slate street ruffian',start);self.assertIn('GS_CAN_ONLY_TARGET_OPPONENT',text[start:end])
 def test_no_host_after_noncreature_artifact_clone_is_actually_no_creature(self):
  for p in (0,1):
   b=self.board(m.IDENTITY,'no_host',p);self.assertEqual(b.objects['target']['name'],'Darksteel Relic');self.assertEqual(b.dynamic['produced_0'],dict(token=1,artifact=1,color=0));self.assertFalse(b.encoding);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertFalse(any(s[0]=='choose_dialog' for s in b.steps));self.assertEqual(b.effects,1);self.assertFalse(any('Creature' in self.oracle[o['name']]['type_line'] for r,o in b.objects.items() if o['zone']=='battlefield' and o['player']==p))
 def test_followers_exact_costs_and_real_discard_own_foe_empty(self):
  self.assertEqual(m.classify(self.oracle[self.names[m.VAPORS]],m.VAPORS)['payment'],[3,1,0,0,0,0]);self.assertEqual(m.classify(self.oracle[self.names[m.MADNESS]],m.MADNESS)['payment'],[2,1,1,0,0,0])
  b=self.board(m.VAPORS);self.assertEqual(b.effects,2);self.assertEqual(b.objects['discard_0']['zone'],'graveyard');self.assertEqual(b.objects['discard_1']['zone'],'graveyard');self.assertEqual(b.life,[20,18])
  b=self.board(m.VAPORS,'self');self.assertEqual(b.objects['discard_0']['player'],0);self.assertEqual(b.objects['discard_0']['zone'],'graveyard');self.assertEqual(b.objects['source']['zone'],'graveyard')
  b=self.board(m.VAPORS,'empty');self.assertEqual(b.effects,1);self.assertFalse(any(r.startswith('discard_') for r in b.objects))
 def test_real_wheel_counts_exclude_pending_source_and_preserve_drawn_anchor(self):
  b=self.board(m.MADNESS);self.assertEqual(b.wheel_counts,[dict(discarded=[3,1],draw_each=3,copied=False),dict(discarded=[3,3],draw_each=3,copied=True)]);self.assertEqual(b.objects['anchor']['zone'],'graveyard');self.assertEqual(b.objects['source']['zone'],'exile');self.assertTrue(any(s[0]=='bind_hand_copy' and s[1]=='priority_anchor' for s in b.steps));self.assertTrue(any(s[0]=='choose_trigger' and s[1]=='priority_anchor' for s in b.steps));self.assertFalse(any(s[0]=='cast' and s[1]=='priority_anchor' for s in b.steps))
  b=self.board(m.MADNESS,'empty_hands');self.assertEqual(b.wheel_counts,[dict(discarded=[0,0],draw_each=0,copied=False)]);self.assertEqual(len(b.library[0]),16)
  b=self.board(m.MADNESS,'opponent_large');self.assertEqual(b.wheel_counts,[dict(discarded=[1,4],draw_each=4,copied=False)])
 def test_follower_cast_event_observer_remains_real_correct_Oracle(self):
  for c in (m.VAPORS,m.MADNESS):
   b=self.board(c,'cast_event');self.assertEqual(b.life,[20,14]);self.assertEqual(b.objects['observer']['zone'],'battlefield');self.assertEqual(b.effects,2);self.assertTrue(any(s[0]=='cast' and s[1]=='observer' for s in b.steps));self.assertFalse({s[0] for s in b.steps}&{'set_life','set_tapped','bind_internal_effect'})
 def test_AI_wheel_discard_notices_are_separate_from_real_Cipher_decline(self):
  b=self.board(m.MADNESS,'decline',1);self.assertEqual([s[5] for s in b.steps if s[0]=='choose_dialog'],[0,0,1]);self.assertEqual(b.wheel_counts,[dict(discarded=[1,2],draw_each=2,copied=False)]);self.assertFalse(b.encoding);self.assertEqual(b.objects['source']['zone'],'graveyard');self.assertEqual(b.pools,[list(m.ZERO),list(m.ZERO)])
  src=(ROOT/'src/manalinkeh/functions/functions.c').read_text(encoding='utf8');self.assertIn('text_lines[random ? 1 : 2]',src)
  api=(ROOT/'src/magic/tests/duel/duel_test_api.c').read_text(encoding='utf8');self.assertIn('decisions[decision_cursor].kind!=DUEL_CHOICE_DIALOG',api);self.assertIn('"to discard."',api)
if __name__=='__main__':unittest.main()
