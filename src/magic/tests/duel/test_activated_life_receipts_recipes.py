from copy import deepcopy
import unittest
import activated_life_receipts_recipes as m

class LifePilotContracts(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  p=m.profiles();allp=p['sources']|p['witnesses'];cls.rows={n:x['registry'] for n,x in allp.items()};cls.oracle={n:x['oracle'] for n,x in allp.items()}
 def render(self,card,v):
  n=next(n for n,x in self.rows.items() if x['csvid']==card);r=self.oracle[n];s=m.classify(r,card);d=dict(family=m.FAMILY,version=2,params=s,oracle_text=r['oracle_text'],variants=[v]);return m.expand(n,card,d,m.spec(d,r),[v],self.rows,self.oracle)[0]
 def test_whole_oracle_exact_types_and_witness_guards(self):
  r=self.oracle['Children of Korlis'];shape=m.classify(r,m.CHILD);d=dict(family=m.FAMILY,version=2,params=shape,oracle_text=r['oracle_text'],variants=['damage_0'])
  for bad in (dict(d,family='other'),dict(d,version=2.0),dict(d,params=dict(shape,csvid=float(m.CHILD))),dict(d,variants=['damage_0']*2)):
   with self.assertRaises(ValueError):m.spec(bad,r)
  for n in self.oracle:
   bad=deepcopy(self.oracle);bad[n]['oracle_text']+=' altered'
   with self.assertRaises(ValueError):m.validate_witnesses(bad,self.rows)
 def test_all_paid_primary_casts_and_clean_pools(self):
  count=0
  for n,p in m.profiles()['sources'].items():
   if p['registry']['csvid'] not in m.PILOT_IDS:continue
   for v in m.variants(m.classify(p['oracle'],p['registry']['csvid'])):
    s=self.render(p['registry']['csvid'],v)['steps'];count+=1
    self.assertEqual(sum(x['op']=='cast' and x.get('ref')=='source' for x in s),1)
    self.assertEqual(sum(x['op']=='set_mana' for x in s[:30]),12)
    self.assertFalse(any(x['op'] in ('set_life','set_counter','set_state','make_damage') for x in s))
  self.assertEqual(count,96)
 def test_life_history_comes_from_damage_loss_and_gain(self):
  for p in (0,1):
   for mode,life in [('damage',20),('two_packets',20),('loss',20),('gain_history',23),('opponent_only',20),('previous_turn',18)]:
    s=self.render(m.CHILD,f'{mode}_{p}')['steps'];last=[x['value'] for x in s if x['op']=='assert_life' and x['player']==p][-1];self.assertEqual(last,life)
    self.assertTrue(any(x['op']=='activate' and x.get('ref')=='source' for x in s))
   s=self.render(m.CHILD,f'loss_{p}')['steps'];self.assertTrue(any(x['op']=='cast' and x.get('ref')=='loss' for x in s))
   s=self.render(m.CHILD,f'previous_turn_{p}')['steps'];self.assertEqual(sum(x['op']=='advance_turn' for x in s),2)
 def test_shuffle_source_own_grave_and_foe_unchanged(self):
  for p in (0,1):
   s=self.render(m.ELIXIR,f'graveyard_{p}')['steps']
   lib=[x for x in s if x['op']=='assert_zone' and x['zone']=='library' and x['player']==p][-1];self.assertEqual(lib['value'],3)
   foreign=[x for x in s if x['op']=='assert_zone' and x['zone']=='graveyard' and x['player']==1-p][-1];self.assertEqual(foreign['value'],1)
   a=next(i for i,x in enumerate(s) if x['op']=='activate');self.assertTrue(any(x['op']=='assert_life' and x['player']==p and x['value']==20 for x in s[a:]))
 def test_x_hybrid_real_payment_and_exact_life(self):
  for p in (0,1):
   for mode,x in [('x_zero',0),('x_three',3),('colored_fee',3),('white_cast',3)]:
    s=self.render(m.NECTAR,f'{mode}_{p}')['steps'];self.assertEqual([a['value'] for a in s if a['op']=='choose_x'],[x])
    self.assertEqual([a['value'] for a in s if a['op']=='assert_life' and a['player']==p][-1],20+x)
   s=self.render(m.NECTAR,f'white_cast_{p}')['steps'];cast=next(i for i,a in enumerate(s) if a['op']=='cast');self.assertTrue(any(a['op']=='set_mana' and a['color']==5 and a['value']==1 for a in s[:cast]))
 def test_cohort_distinguishes_cost_tap_from_summoning_sickness(self):
  for p in (0,1):
   s=self.render(m.CLERIC,f'partner_sick_{p}')['steps'];self.assertTrue(any(a['op']=='assert_card' and a.get('ref')=='partner' and a.get('property')=='sick' and a['value']==1 for a in s))
   self.assertTrue(any(a['op']=='choose_target' and a.get('ref')=='partner' for a in s));self.assertTrue(any(a['op']=='activate' and a['value']==1 for a in s))
   for mode in ('foreign_only','no_partner','partner_tapped','sick'):
    s=self.render(m.CLERIC,f'{mode}_{p}')['steps'];self.assertTrue(any(a['op']=='can_activate' and a['value']==0 for a in s));self.assertFalse(any(a['op']=='activate' for a in s))
 def test_foreign_aura_truth_no_forced_activation_and_real_replay(self):
  for p in (0,1):
   s=self.render(m.RADIANCE,f'foreign_host_{p}')['steps'];self.assertTrue(any(a['op']=='can_activate' and a['value']==1 for a in s));self.assertFalse(any(a['op']=='activate' for a in s))
   for card in m.PILOT_IDS:
    s=self.render(card,f'replay_{p}')['steps'];self.assertEqual(sum(a['op']=='capture' for a in s),1);self.assertEqual(sum(a['op']=='restore' for a in s),1);self.assertEqual(sum(a['op']=='activate' and a.get('ref')=='source' for a in s),2)

 def test_all_follower_inputs_use_real_history_and_strict_actions(self):
  count=0
  from generate_cases import validate_linked_legacy_action,validate_draw_step
  for n,pin in m.profiles()['sources'].items():
   cid=pin['registry']['csvid']
   if cid not in m.FOLLOWERS:continue
   for v in m.variants(m.classify(pin['oracle'],cid)):
    s=self.render(cid,v)['steps'];count+=1
    self.assertFalse(any(x['op'] in ('set_life','set_counter','set_state','reset_death_history','make_damage') for x in s))
    self.assertEqual(sum(x['op']=='set_mana' for x in s[:30]),12)
    for x in s:
     if x['op'] in ('can_activate_linked_legacy','activate_linked_legacy'):validate_linked_legacy_action(x)
     if x['op']=='draw_step':validate_draw_step(x)
     if x['op']=='play_land':self.assertEqual(set(x),{'op','ref','value'})
  self.assertEqual(count,294)
 def test_land_tokens_reveal_and_forecast_use_actual_actions(self):
  for p in (0,1):
   s=self.render(9879,f'sac_goat_{p}')['steps'];self.assertTrue(any(x['op']=='play_land' for x in s));self.assertEqual(sum(x['op']=='activate' and x.get('ref')=='source' for x in s),2)
   s=self.render(8250,f'forecast_{p}')['steps'];self.assertTrue(any(x['op']=='upkeep_step' for x in s));self.assertTrue(any(x['op']=='activate_hand' for x in s));self.assertFalse(any(x['op']=='cast' and x.get('ref')=='source' for x in s))
   s=self.render(4146,f'two_{p}')['steps'];a=next(i for i,x in enumerate(s) if x['op']=='activate');r=next(i for i,x in enumerate(s[a:],a) if x['op']=='resolve');q=next(i for i,x in enumerate(s[a:],a) if x['op']=='choose_zone');self.assertLess(a,q);self.assertLess(q,r)
 def test_grant_scope_and_counter_resources_are_not_fabricated(self):
  for p in (0,1):
   s=self.render(3448,f'foreign_{p}')['steps'];a=next(x for x in s if x['op']=='activate_linked_legacy');self.assertEqual(a['player'],1-p);self.assertEqual(a['index'],1)
   s=self.render(16965,f'threshold_{p}')['steps'];self.assertEqual(sum(x['op']=='activate' and x.get('ref')=='source' for x in s),4);self.assertEqual(sum(x['op']=='advance_turn' for x in s),6)
   s=self.render(16712,f'pay_{p}')['steps'];self.assertTrue(any(x['op']=='cast' and x.get('ref')=='energy' for x in s));self.assertEqual([x['value'] for x in s if x['op']=='assert_energy'],[2,0])

 def test_pending_trigger_and_token_transport_contracts(self):
  for p in (0,1):
   for mode in ('make_goat','sac_goat'):
    s=self.render(9879,f'{mode}_{p}')['steps']
    self.assertFalse(any(x.get('property')=='subtype_Goat' for x in s))
    probe=next(i for i,x in enumerate(s) if x['op']=='probe_activation_target')
    self.assertEqual(s[probe]['index'],2);self.assertEqual(s[probe]['value'],1)
    self.assertTrue(any(x['op']=='cast' and x.get('ref')=='untap' for x in s[:probe]))
   for mode in ('both_nonland','mixed','both_land'):
    s=self.render(14055,f'{mode}_{p}')['steps'];a=next(i for i,x in enumerate(s) if x['op']=='activate')
    self.assertEqual(s[a+1]['op'],'resolve');self.assertEqual(sum(x['op']=='choose_zone' for x in s),4)
  s=self.render(18607,'two_0')['steps'];self.assertFalse(any(x['op']=='choose_trigger_source' for x in s));self.assertTrue(any(x['op']=='choose_player' and x['value']==0 for x in s))

 def test_krav_empty_regna_search_uses_real_fail_to_find(self):
  for p in (0,1):
   modes=('one','two','zero')
   for mode in modes:
    s=self.render(18607,f'{mode}_{p}')['steps']
    declines=[x for x in s if x['op']=='choose_zone' and x['player']==p and x['value']==-1]
    self.assertEqual(len(declines),1)
   declined=self.render(18607,f'partner_decline_{p}')['steps']
   self.assertTrue(any(x['op']=='choose_dialog' and x['player']==p and x['value']==1 for x in declined))
   self.assertFalse(any(x['op']=='choose_zone_card' for x in declined))
   for mode,recipient in (('partner_own',p),('partner_foreign',1-p)):
    s=self.render(18607,f'{mode}_{p}')['steps']
    self.assertTrue(any(x['op']=='choose_player' and x['player']==p and x['value']==recipient for x in s))
    self.assertTrue(any(x['op']=='choose_zone_card' and x['player']==recipient and x['value']==18625 for x in s))

 def test_remaining_cost_scope_and_flying_receipts(self):
  for p in (0,1):
   for mode in ('pay','replay'):
    c=self.render(16712,f'{mode}_{p}');energy=next(x for x in c['setup'] if x['ref']=='energy');self.assertEqual(energy['name'],'Servant of the Conduit')
   for mode in ('gain','decline','blocked'):
    s=self.render(1759,f'{mode}_{p}')['steps'];self.assertFalse(any(x['op']=='advance_turn' for x in s))
   c=self.render(10358,f'self_{p}');self.assertFalse(any(x['ref']=='cost' for x in c['setup']));s=c['steps'];self.assertFalse(any(x.get('property')=='flying' for x in s));self.assertTrue(any(x['op']=='block' and x.get('ref')=='ground' and x['value']==0 for x in s));self.assertTrue(any(x['op']=='block' and x.get('ref')=='reach' and x['value']==1 for x in s))
  for mode,n in (('one',1),('two',2),('zero',0)):
   c=self.render(18607,f'{mode}_1');s=c['steps'];self.assertEqual(sum(x['ref'].startswith('cost') for x in c['setup']),n)
   self.assertTrue(any(x['op']=='cast' and x.get('ref')=='suit' for x in s));self.assertTrue(any(x['op']=='activate' and x.get('ref')=='suit' for x in s));self.assertFalse(any(x['op']=='choose_done_target' or x['op']=='choose_target' and x.get('ref','').startswith('cost') for x in s))

 def test_done_target_uses_exact_production_schema(self):
  seen=0
  for cid in m.MODES:
   n=next(n for n,r in self.rows.items() if r['csvid']==cid)
   for variant in m.variants(m.classify(self.oracle[n],cid)):
    for action in self.render(cid,variant)['steps']:
     if action['op']=='choose_done_target':
      self.assertEqual(set(action),{'op','player'});seen+=1
  self.assertGreater(seen,0)

if __name__=='__main__':unittest.main()
