"""Real Buyback payments, physical return and independently printed spell effects."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import json,re
from death_counter_trigger_recipes import exact
from end_step_resources_and_conditions_recipes import Board as ResourceBoard
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from activated_graveyard_retrieval_recipes import setup_record,action
from recipes import cost_from_oracle
FAMILY='buyback_remaining_compositions';PREFIX='BuybackRemainingCompositionsRecipe';SEED=9018
PROFILE=Path(__file__).with_name('data')/'buyback_remaining_compositions_wave9_profiles.json'
CHANGE,CLOCK,FANNING,FLOOD,SLAUGHTER,EVANGELIZE,HAZE,AEONS=3348,8504,1430,3493,3561,8537,8941,8727
SOURCES={CHANGE:'stronghold.c',CLOCK:'time_spiral.c',FANNING:'stronghold.c',FLOOD:'exodus.c',SLAUGHTER:'exodus.c',EVANGELIZE:'time_spiral.c',HAZE:'future_sight.c',AEONS:'time_spiral.c'}
COMMON=('paid_0','normal_0','decline_0','counter_0','recast_0','short_fee_0','normal_1')
VARIANTS={CHANGE:COMMON,CLOCK:COMMON[:-1]+('remove_0','plus_0','suspended_add_0','suspended_remove_0','no_counter_0'),FANNING:COMMON+('zero_0','player_0','walker_0'),FLOOD:('paid_0','normal_0','counter_0','recast_0','normal_1','no_discard_0','nonbasic_0'),SLAUGHTER:('paid_0','normal_0','counter_0','recast_0','regeneration_0','black_only_0'),EVANGELIZE:COMMON+('choice_1','owner_return_0','wrong_color_fee_0'),HAZE:COMMON+('history_0','history_counter_0','storm_not_cast_0','expiry_0'),AEONS:('paid_0','normal_0','counter_0','opponent_0','nonbasic_0','normal_1')}
GAPS=['Actual human Buyback/Add-or-Remove choices are scripted only on their production source paths. Clockspinning and Slaughter AI optional policy drafts remain held; no AI preference is a rules assertion.','Walk the Aeons pays from four real controlled Islands. Three ordinary legal cost selections plus one documented optional-target policy continue an erroneously offered fourth selector without inventing a compulsory fourth Oracle payment. Independent physical receipts still require exactly three sacrificed Islands. Repeat-land-payment draft remains held until native calibration.','No seeded counters, history, life, loyalty, Suspend legacy or extra-turn flags. Real casts establish Storm history, paid Suspend creates the linked legacy, and real scheduled-turn selection observes extra turns.','Unreachable pay-life-at-low-life/game-exit branches and arbitrary pause between nested Storm copies are held. Countering the exposed original does not undo already resolved copies.']
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(r,c):
 p=profiles()['sources'].get(r.get('name',''))
 if c not in SOURCES or not p or p['registry']['csvid']!=c or not exact(r,p['oracle']) or 'Buyback' not in r.get('keywords',[]):raise ValueError('whole pinned Buyback source required')
 fee={CHANGE:'{3}',CLOCK:'{3}',FANNING:'{3}',EVANGELIZE:'{2}{W}{W}',HAZE:'{2}'}.get(c)
 return dict(csvid=c,printed_cost=r['mana_cost'],payment=cost_from_oracle(dict(r,mana_cost=r['mana_cost'].replace('{X}','{0}'))),buyback_cost=fee or ('Pay 3 life and discard a card at random.' if c==FLOOD else 'Pay 4 life.' if c==SLAUGHTER else 'Sacrifice three Islands.'),buyback_payment=cost_from_oracle(dict(mana_cost=fee)) if fee else None,oracle_text=r['oracle_text'],keywords=r['keywords'],colors=r['colors'])
def variants(s):return list(VARIANTS[s['csvid']])
def require_variants(s,v):
 if not exact(v,variants(s)):raise ValueError('exact Buyback variant scope required')
def spec(d,r):
 p=profiles()['sources'].get(r.get('name','')) if r else None
 if not p:raise ValueError('pinned Buyback record required')
 s=classify(r,p['registry']['csvid'])
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(s,d.get('params')) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact version2 Buyback recipe required')
 require_variants(s,d.get('variants'));return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 p=profiles()
 if set(p)!={'sources','witnesses','runtime_effects'} or {v['registry']['csvid'] for v in p['sources'].values()}!=set(SOURCES):raise ValueError('complete Buyback profile required')
 for n,v in (p['sources']|p['witnesses']).items():
  if not exact(v,dict(oracle=oracle.get(n),registry=rows.get(n))) or rows[n]['kind']!='card' or oracle[n]['layout']!='normal':raise ValueError('source/witness drift '+n)
  if n in p['sources']:classify(oracle[n],rows[n]['csvid'])
 from generate_cases import registry
 if set(p['runtime_effects'])!={'Suspend custom legacy'} or p['runtime_effects']['Suspend custom legacy']['registry']['csvid']!=903 or p['runtime_effects']['Suspend custom legacy']['registry'] not in registry():raise ValueError('actual registered effect identity required')

class Board(ResourceBoard):
 def __init__(self,*args):
  super().__init__(*args);self.damage={};self.loyalty={};self.charge={};self.time=None;self.clock_ref='target';self.prior=0;self.cast_count=0;self.build()
 def build(self):
  c,m,p,q=self.csvid,self.mode,self.owner,self.foe
  for s in (0,1):
   for i,n in enumerate(('Forest','Mountain','Island','Plains')*2):self.add(f'deck_{s}_{i}',n,s,'library')
  if m in ('counter','history_counter'):self.add('answer','Counterspell',q,'hand')
  if c==CHANGE:
   self.add('target','Grizzly Bears',p,'battlefield');self.add('companion','Hill Giant',p,'battlefield')
  elif c==CLOCK:
   if m.startswith('suspended_'):self.add('suspended','Rift Bolt',p,'hand');self.clock_ref='clock_target'
   else:self.add('target','Arcbound Worker' if m=='plus' else 'Grizzly Bears' if m=='no_counter' else 'Surge Node',p,'battlefield' if m=='no_counter' else 'hand')
  elif c==FANNING:
   if m=='walker':self.add('target','Jace Beleren',q,'hand')
   elif m not in ('player','zero'):self.add('target','Armored Cancrix',q,'battlefield')
  elif c==FLOOD:
   self.add('target','Volcanic Island' if m=='nonbasic' else 'Island',q,'battlefield')
   if m=='recast':self.add('target2','Forest',q,'battlefield')
   if m!='no_discard':
    for i in range(2 if m=='recast' else 1):self.add('discard'+str(i),'Forest',p,'hand')
  elif c==SLAUGHTER:
   self.add('target','Drudge Skeletons' if m=='black_only' else 'River Boa' if m=='regeneration' else 'Grizzly Bears',q,'battlefield')
   if m=='recast':self.add('target2','Hill Giant',q,'battlefield')
  elif c==EVANGELIZE:
   self.add('target','Grizzly Bears',q,'battlefield')
   if m in ('recast','choice'):self.add('target2','Hill Giant',q,'battlefield')
   if m=='owner_return':self.add('bounce','Unsummon',p,'hand')
  elif c==HAZE:
   self.add('target','Grizzly Bears',p,'battlefield');self.add('companion','Hill Giant',p,'battlefield');self.add('foe_creature','Rumbling Baloth',q,'battlefield')
   if m in ('history','history_counter','storm_not_cast'):
    self.add('history','Reach Through Mists',p,'hand');self.add('history_answer','Counterspell',q,'hand')
   if m=='storm_not_cast':self.add('observer','Guttersnipe',p,'hand')
  elif c==AEONS:
   for i in range(4):self.add('island'+str(i),'Volcanic Island' if m=='nonbasic' and i==0 else 'Island',p,'battlefield')
   self.add('enemy_island','Island',q,'battlefield')
 def state(self):
  self.emit('assert_unused_choices',value=0);universe=sorted({self.rows[o['name']]['csvid'] for o in self.objects.values()})
  for p in (0,1):
   self.emit('assert_life',player=p,value=self.life[p]);self.mana('assert_mana',p,self.pools[p]);self.emit('assert_shuffle_count',player=p,value=self.shuffles[p])
   counts=Counter((self.rows[o['name']]['csvid'],'hand' if o['zone']=='pending' else o['zone']) for o in self.objects.values() if o['player']==p)
   for cid in universe:
    for z,num in ZONES.items():self.emit('assert_zone_multiplicity',player=p,zone=num,index=cid,value=counts[cid,z])
   for i,r in enumerate(self.library[p]):self.emit('assert_zone_card',player=p,zone=2,index=i,value=self.rows[self.objects[r]['name']]['csvid'])
  for r,o in self.objects.items():
   if o['zone']!='battlefield':continue
   self.observe(r,'in_play',1);self.observe(r,'tapped',int(self.tapped[r]));rec=self.oracle[o['name']]
   if 'Creature' in rec['type_line']:
    self.observe(r,'power',int(rec['power'])+self.counters[r]+self.boost.get(r,0));self.observe(r,'toughness',int(rec['toughness'])+self.counters[r]);self.observe(r,'damage',self.damage.get(r,0))
  for r,n in self.charge.items():self.emit('assert_counter',ref=r,prop='charge',value=n)
  for r,n in self.loyalty.items():self.emit('assert_counter',ref=r,prop='loyalty',value=n)
  if self.csvid==CLOCK and self.mode=='plus' and self.objects['target']['zone']=='battlefield':self.emit('assert_counter',ref='target',prop='plus1',value=self.counters['target'])
  if self.time is not None:self.emit('assert_counter',ref='clock_target',prop='time',value=self.time)
 def settle(self):self.emit('resolve');self.emit('refresh');self.emit('assert_stack',value=0)
 def begin(self):
  for p in (0,1):self.fund(p,ZERO)
  self.emit('turn',player=self.owner);self.emit('present_ai_dialogs',value=1);self.state()
 def witness(self,r,*,target=None):
  p=self.objects[r]['player'];self.fund(p,self.cost(r))
  if target:self.emit('choose_target',ref=target,player=p)
  self.emit('cast',ref=r,value=1);self.pools[p]=list(ZERO);self.move(r,'pending');self.settle();self.move(r,'battlefield' if any(t in self.oracle[self.objects[r]['name']]['type_line'] for t in ('Creature','Artifact','Enchantment','Planeswalker')) else 'graveyard')
  if self.csvid==HAZE:self.prior+=1
 def turn_next(self,*,upkeep=False,last_bolt=False):
  for p in (0,1):self.fund(p,ZERO)
  self.emit('advance_turn');self.current=1-self.current;self.boost.clear();self.damage.clear();self.emit('untap_step',player=self.current)
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=False
  if upkeep:
   if last_bolt:self.emit('choose_player',player=self.owner,value=self.foe)
   self.emit('upkeep_step',player=self.current);self.settle()
 def target_input(self,r):
  if self.csvid==AEONS:self.emit('choose_player',player=self.owner,value=self.foe if self.mode=='opponent' else self.owner)
  elif self.csvid==FANNING and self.mode in ('zero','player'):self.emit('choose_player',player=self.owner,value=self.foe)
  else:self.emit('choose_target',ref=self.clock_ref if self.csvid==CLOCK else r,player=self.foe if self.csvid==EVANGELIZE else self.owner)
 def fees(self,*,paid=None):
  s=classify(self.oracle[self.name],self.csvid);base=list(s['payment']);self.x=0 if self.mode=='zero' else 3 if self.mode=='player' else 2
  if self.csvid==FANNING:base[0]+=self.x
  paid=self.mode not in ('normal','decline','short_fee','no_discard','wrong_color_fee') if paid is None else paid
  fee=s['buyback_payment'];budget=[a+(b if paid else 0) for a,b in zip(base,fee or ZERO)]
  if self.mode=='decline' and fee:budget=[a+b for a,b in zip(base,fee)]
  if self.mode=='short_fee' and fee:budget=[a+b for a,b in zip(base,fee)];budget[0]-=1
  if self.mode=='wrong_color_fee':budget=[a+b for a,b in zip(base,fee)];budget[5]-=1;budget[0]+=1
  return s,base,budget,paid
 def plan_buyback(self,paid):
  c,m,p=self.csvid,self.mode,self.owner
  if c in (FLOOD,AEONS):
   if c==FLOOD and m=='no_discard':return
   self.emit('choose_dialog',player=p,value=int(paid))
   if c==AEONS and paid:
    for i in range(3):self.emit('choose_target',ref='island'+str(i),player=p)
    self.emit('choose_target',ref='island3',player=p)
  elif c==SLAUGHTER:self.emit('choose_dialog',player=p,value=0 if paid else 1)
  elif paid or m=='decline':self.emit('choose_dialog',player=p,value=0 if paid else 1)
 def effect(self,r,*,copies=0):
  c,m,p,q=self.csvid,self.mode,self.owner,self.foe
  if c==CLOCK and m!='no_counter':
   change=-1 if m in ('remove','suspended_remove') else 1
   if self.time is not None:
    self.time+=change
    if self.time==0:self.time=None;self.move('suspended','graveyard');self.life[q]-=3
   elif m=='plus':self.counters[r]+=change
   else:self.charge[r]+=change
  elif c==FANNING:
   if m in ('zero','player'):self.life[q]-=self.x
   elif m=='walker':self.loyalty[r]-=self.x
   else:self.damage[r]=self.damage.get(r,0)+self.x
  elif c in (FLOOD,SLAUGHTER):self.move(r,'graveyard')
  elif c==EVANGELIZE:
   self.move(r,'battlefield');self.objects[r]['player']=p;self.emit('bind_permanent_copy',ref=r,player=p,value=self.rows[self.objects[r]['name']]['csvid'],index=0)
  elif c==HAZE:
   for ref,o in self.objects.items():
    if o['zone']=='battlefield' and o['player']==p and 'Creature' in self.oracle[o['name']]['type_line']:self.boost[ref]=self.boost.get(ref,0)+1+copies
 def play(self,r='target'):
  c,m,p,q=self.csvid,self.mode,self.owner,self.foe
  if m=='black_only':
   self.fund(p,classify(self.oracle[self.name],c)['payment']);self.emit('cast',ref='source',value=0);self.emit('assert_stack',value=0);self.observe('source','in_hand',1);self.state();return
  s,base,budget,paid=self.fees();self.fund(p,budget)
  if c==FANNING:self.emit('choose_x',player=p,value=self.x)
  if c!=HAZE:self.target_input(r)
  self.plan_buyback(paid);self.emit('cast',ref='source',value=1);self.pools[p]=[a-b-(f if paid else 0) for a,b,f in zip(budget,base,s['buyback_payment'] or ZERO)];self.move('source','pending');self.cast_count+=1
  if paid and c==FLOOD:
   self.life[p]-=3;self.move(next(ref for ref,o in self.objects.items() if ref.startswith('discard') and o['zone']=='hand'),'graveyard')
  elif paid and c==SLAUGHTER:self.life[p]-=4
  elif paid and c==AEONS:
   for i in range(3):self.move('island'+str(i),'graveyard')
  self.emit('assert_stack',value=1);self.observe('source','in_hand',0);self.state()
  self.emit('announce_spell',ref='source')
  if c==HAZE:
   copies=self.prior;self.prior+=1
   if copies:self.effect(r,copies=copies-1)
   if 'observer' in self.objects:self.life[q]-=2
   self.state()
  countered=m in ('counter','history_counter')
  if countered:
   self.fund(q,self.cost('answer'));self.emit('cast_response',ref='answer',value=1);self.pools[q]=list(ZERO);self.emit('resolve_response');self.emit('refresh');self.move('answer','graveyard')
  else:
   if c==CLOCK and m!='no_counter':
    self.emit('choose_dialog',player=p,value=0)  # Actual counter-TYPE menu, even one type.
    self.emit('choose_dialog',player=p,value=int(m in ('remove','suspended_remove')))
    if m=='suspended_remove':self.emit('choose_player',player=p,value=q)
   if m=='regeneration':
    self.fund(q,[0,0,0,1,0,0]);self.emit('choose_regeneration',ref=r,player=q)
   self.settle();self.effect(r)
   if m=='regeneration':self.emit('assert_unused_choices',value=1)
  self.move('source','hand' if paid and not countered else 'graveyard');self.emit('assert_stack',value=0)
  if paid and not countered:self.emit('bind_hand_copy',ref='source',player=p,value=c);self.observe('source','in_hand',1)
  self.state()
 def change_combat(self):
  for p in (0,1):self.fund(p,ZERO)
  allowed=self.mode=='counter';self.emit('begin_attackers');self.emit('attack',ref='target',value=int(allowed));self.emit('attack',ref='companion',value=1);self.tapped['companion']=True
  if allowed:self.tapped['target']=True
  self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.life[self.foe]-=5 if allowed else 3;self.state()
  self.turn_next();self.turn_next();self.emit('turn',player=self.owner);self.emit('begin_attackers');self.emit('attack',ref='target',value=1);self.tapped['target']=True;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.life[self.foe]-=2;self.state()
 def prepare_clock(self):
  if self.mode.startswith('suspended_'):
   self.fund(self.owner,[0,0,0,0,1,0]);self.emit('cast',ref='suspended',value=0);self.pools[self.owner]=list(ZERO);self.move('suspended','exile');self.emit('bind_internal_effect',ref='clock_target',player=self.owner,value=profiles()['runtime_effects']['Suspend custom legacy']['registry']['csvid']);self.time=1
  elif self.mode!='no_counter':
   self.witness('target')
   if self.mode=='plus':self.counters['target']=1
   else:self.charge['target']=6
  self.state()
 def history(self):
  if self.mode=='storm_not_cast':self.witness('observer');self.state()
  self.fund(self.owner,self.cost('history'));self.emit('cast',ref='history',value=1);self.pools[self.owner]=list(ZERO);self.move('history','pending');self.emit('announce_spell',ref='history');self.prior+=1
  if self.mode=='storm_not_cast':self.life[self.foe]-=2
  self.fund(self.foe,self.cost('history_answer'));self.emit('cast_response',ref='history_answer',value=1);self.pools[self.foe]=list(ZERO);self.prior+=1;self.emit('resolve_response');self.emit('refresh');self.move('history','graveyard');self.move('history_answer','graveyard');self.state()
 def run(self):
  self.begin()
  if self.csvid==CHANGE:
   self.turn_next();self.turn_next();self.emit('turn',player=self.owner);self.state()
  if self.csvid==CLOCK:self.prepare_clock()
  if self.mode=='walker':
   self.emit('turn',player=self.foe);self.current=self.foe;self.witness('target');self.loyalty['target']=3;self.turn_next();self.emit('turn',player=self.owner);self.state()
  if self.csvid==HAZE and self.mode in ('history','history_counter','storm_not_cast'):self.history()
  self.play()
  if self.mode=='recast':self.play('target2' if self.csvid in (FLOOD,SLAUGHTER,EVANGELIZE) else 'target')
  if self.csvid==CHANGE:self.change_combat()
  if self.csvid==CLOCK and self.mode=='suspended_add':
   self.fund(self.owner,ZERO)
   for _ in range(2):
    self.turn_next(upkeep=True);self.turn_next(upkeep=True,last_bolt=self.time==1)
    self.time-=1
    if self.time==0:self.time=None;self.move('suspended','graveyard');self.life[self.foe]-=3
    self.state()
  if self.csvid==HAZE and self.mode=='expiry':self.turn_next();self.state()
  if self.csvid==EVANGELIZE and self.mode=='owner_return':
   self.witness('bounce',target='target');self.move('target','hand');self.state()
  if self.csvid==AEONS:
   for p in (0,1):self.fund(p,ZERO)
   target=self.foe if self.mode=='opponent' else self.owner
   self.emit('advance_scheduled_turn',value=self.foe if self.mode=='counter' else target)
   if self.mode!='counter':self.emit('advance_scheduled_turn',value=self.foe)
  if self.mode=='paid':
   run=list(self.steps);blank=('','','',0,0,0,0,0);self.steps=[('capture',*blank),*run,('record_state',*blank),('restore',*blank),*run,('assert_recorded_state',*blank)]
def trial(cid,name,v,rows,oracle):
 mode,p=v.rsplit('_',1);b=Board(cid,name,mode,int(p),rows,oracle);b.run();return b
def typed_action(row,zones):
 if row[0]=='choose_optional_target':return dict(op=row[0],ref=row[1],player=row[4])
 return action(row,zones)
def case_gaps(cid,variant):
 gaps=list(GAPS)
 if cid==AEONS and variant not in ('normal_0','normal_1'):
  gaps[1]='Walk the Aeons retains printed THREE controlled Islands and expected fourth-Island survival. The observed native qty2/two-helper implementation asks a fourth legal selection; four ordinary legal inputs continue that implementation only, not an Oracle fourth fee. The former optional-target Cancel draft remains held with original captures.'
 return gaps
def expand(name,cid,d,s,v,rows,oracle):
 require_variants(s,v);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};zones={num:z for z,num in ZONES.items()};out=[]
 for variant in v:
  b=trial(cid,name,variant,rows,oracle);out.append(dict(name=f'{PREFIX}_{cid}_{variant}',card=name,fixture='empty_main',seed=SEED,setup=[setup_record(r,zones,names) for r in b.setup],steps=[typed_action(r,zones) for r in b.steps],_recipe=dict(family=FAMILY,version=2,variant=variant,params=d['params'],oracle_text=d['oracle_text'],untested_components=case_gaps(cid,variant))))
 return out

# Calibrated 68 pilot BODY/FULL rows above remain exact. New-only compositions.
PILOT_IDS=frozenset(SOURCES)
DANCE,REITERATE,WURMCALL=3110,1431,8734
FOLLOWERS={DANCE:'tempest.c',REITERATE:'time_spiral.c',WURMCALL:'time_spiral.c'}
SOURCES.update(FOLLOWERS)
VARIANTS[DANCE]=('paid_0','normal_0','decline_0','counter_0','short_fee_0','recast_0','empty_0','foe_only_0','topmost_0','changed_top_0','fresh_object_0','normal_1','paid_1')
VARIANTS[REITERATE]=('paid_0','normal_0','decline_0','counter_0','short_fee_0','recast_0','no_parent_0','creature_parent_0','sorcery_0','new_target_0','opponent_spell_0','cast_event_0','normal_1')
VARIANTS[WURMCALL]=('paid_0','normal_0','decline_0','counter_0','short_fee_0','recast_0','zero_0','three_0','wrong_color_fee_0','combat_0','ordinary_wurm_0','normal_1')
_PILOT_CLASSIFY=classify
_PILOT_TRIAL=trial
def classify(r,c):
 if c not in FOLLOWERS:return _PILOT_CLASSIFY(r,c)
 p=profiles()['sources'].get(r.get('name',''))
 if not p or p['registry']['csvid']!=c or not exact(r,p['oracle']) or 'Buyback' not in r.get('keywords',[]):raise ValueError('whole pinned Buyback follower required')
 fee={DANCE:'{2}',REITERATE:'{3}',WURMCALL:'{2}{G}'}[c]
 return dict(csvid=c,printed_cost=r['mana_cost'],payment=cost_from_oracle(dict(r,mana_cost=r['mana_cost'].replace('{X}','{0}'))),buyback_cost=fee,buyback_payment=cost_from_oracle(dict(mana_cost=fee)),oracle_text=r['oracle_text'],keywords=r['keywords'],colors=r['colors'])
def validate_witnesses(oracle,rows):
 p=profiles()
 if set(p)!={'sources','witnesses','runtime_effects'} or {v['registry']['csvid'] for v in p['sources'].values()}!=set(SOURCES):raise ValueError('complete Buyback profile required')
 for n,v in (p['sources']|p['witnesses']).items():
  if not exact(v,dict(oracle=oracle.get(n),registry=rows.get(n))) or rows[n]['kind']!='card' or oracle[n]['layout']!=('token' if n=='Wurm' else 'normal'):raise ValueError('source/witness drift '+n)
  if n in p['sources']:classify(oracle[n],rows[n]['csvid'])
 from generate_cases import registry
 if set(p['runtime_effects'])!={'Suspend custom legacy'} or p['runtime_effects']['Suspend custom legacy']['registry']['csvid']!=903 or p['runtime_effects']['Suspend custom legacy']['registry'] not in registry():raise ValueError('actual registered effect identity required')

class FollowerBoard(Board):
 def build(self):
  c,m,p,q=self.csvid,self.mode,self.owner,self.foe;self.returned=[];self.wurms=[];self.wurm_size={}
  for s in (0,1):
   for i,n in enumerate(('Forest','Mountain','Island','Plains')*2):self.add(f'deck_{s}_{i}',n,s,'library')
  if m=='counter':self.add('answer','Counterspell',q,'hand')
  if c==DANCE:
   if m in ('recast','topmost'):self.add('lower','Hill Giant' if m=='recast' else 'Grizzly Bears',p,'graveyard')
   if m not in ('empty','foe_only'):self.add('corpse','Hill Giant' if m=='topmost' else 'Grizzly Bears',p,'graveyard')
   if m in ('topmost','empty','foe_only'):self.add('noncreature','Forest',p,'graveyard')
   self.add('foe_corpse','Rumbling Baloth',q,'graveyard')
   if m=='changed_top':self.add('new_top','Hill Giant',p,'battlefield');self.add('kill','Murder',q,'hand')
   if m=='fresh_object':self.add('bounce','Unsummon',p,'hand')
  elif c==REITERATE:
   parent_owner=q if m=='opponent_spell' or p==1 else p
   self.add('parent','Grizzly Bears' if m=='creature_parent' else 'Divination' if m=='sorcery' else 'Lightning Bolt',parent_owner,'hand')
   if m=='recast':self.add('parent2','Lightning Bolt',p,'hand')
   if m=='cast_event':self.add('observer','Guttersnipe',p,'hand')
  elif c==WURMCALL:
   if m=='ordinary_wurm':self.add('blocker','Armored Cancrix',q,'battlefield')
 def observe(self,r,prop,value):
  if r in self.wurm_size and prop in ('power','toughness'):value=self.wurm_size[r]
  super().observe(r,prop,value)
 def state(self):
  super().state()
  if self.csvid==WURMCALL:
   cid=self.rows['Wurm']['csvid'];alive=[r for r in self.wurms if self.objects[r]['zone']=='battlefield']
   self.emit('assert_zone_multiplicity',player=self.owner,zone=1,index=cid,value=len(alive))
   if alive:
    for prop,value in (('token',1),('color',8),('artifact',0),('subtype_Wurm',1)):
     self.emit('assert_matching_permanents',player=self.owner,index=cid,prop=prop,value=value)
 def fees(self,*,paid=None):
  s=classify(self.oracle[self.name],self.csvid);base=list(s['payment']);self.x=0 if self.mode=='zero' else 3 if self.mode=='three' else 2
  if self.csvid==WURMCALL:base[0]+=self.x
  paid=self.mode not in ('normal','decline','short_fee','wrong_color_fee') if paid is None else paid;fee=s['buyback_payment'];budget=[a+(b if paid else 0) for a,b in zip(base,fee)]
  if self.mode=='decline':budget=[a+b for a,b in zip(base,fee)]
  if self.mode=='short_fee':budget=[a+b for a,b in zip(base,fee)];budget[0]-=1
  if self.mode=='wrong_color_fee':budget=[a+b for a,b in zip(base,fee)];budget[3]-=1;budget[0]+=1
  return s,base,budget,paid
 def begin_payment(self,*,response=False):
  s,base,budget,paid=self.fees();self.fund(self.owner,budget)
  if self.csvid==WURMCALL:self.emit('choose_x',player=self.owner,value=self.x)
  if paid or self.mode=='decline':self.emit('choose_dialog',player=self.owner,value=0 if paid else 1)
  self.emit('cast_response' if response else 'cast',ref='source',value=1);self.pools[self.owner]=[a-b-(f if paid else 0) for a,b,f in zip(budget,base,s['buyback_payment'])];self.move('source','pending');self.cast_count+=1;self.emit('assert_stack',value=2 if response else 1);self.observe('source','in_hand',0);self.state();self.emit('announce_spell',ref='source')
  return paid
 def return_source(self,paid,*,countered=False):
  self.move('source','hand' if paid and not countered else 'graveyard');self.emit('assert_stack',value=0)
  if paid and not countered:self.emit('bind_hand_copy',ref='source',player=self.owner,value=self.csvid);self.observe('source','in_hand',1)
 def counter_source(self):
  self.fund(self.foe,self.cost('answer'));self.emit('cast_response',ref='answer',value=1);self.pools[self.foe]=list(ZERO);self.emit('resolve_response');self.emit('refresh');self.move('answer','graveyard')
 def dance_effect(self):
  candidates=[r for r,o in self.objects.items() if o['player']==self.owner and o['zone']=='graveyard' and 'Creature' in self.oracle[o['name']]['type_line']]
  if not candidates:return
  # The real grave order is established by setup, or the actual later Murder.
  ref='new_top' if self.mode=='changed_top' and self.objects['new_top']['zone']=='graveyard' else 'corpse' if 'corpse' in candidates else 'lower'
  assert ref in candidates;self.move(ref,'battlefield');self.returned.append(ref);self.emit('bind_permanent_copy',ref=ref,player=self.owner,value=self.rows[self.objects[ref]['name']]['csvid']);self.observe(ref,'in_play',1)
 def play_dance(self):
  paid=self.begin_payment();countered=self.mode=='counter'
  if countered:self.counter_source()
  elif self.mode=='changed_top':
   self.fund(self.foe,self.cost('kill'));self.emit('choose_target',ref='new_top',player=self.foe);self.emit('cast_response',ref='kill',value=1);self.pools[self.foe]=list(ZERO);self.emit('resolve_response');self.emit('refresh');self.move('kill','graveyard');self.move('new_top','graveyard');self.dance_effect()
  else:self.settle();self.dance_effect()
  self.return_source(paid,countered=countered);self.state()
 def wurm_effect(self):
  if self.x==0:return
  ref='wurm'+str(len(self.wurms));self.objects[ref]=dict(name='Wurm',player=self.owner,zone='battlefield');self.true_owner[ref]=self.owner;self.tapped[ref]=False;self.counters[ref]=0;self.wurm_size[ref]=self.x;self.wurms.append(ref);self.emit('bind_permanent_copy',ref=ref,player=self.owner,value=self.rows['Wurm']['csvid'],index=len(self.wurms)-1)
 def play_wurm(self):
  paid=self.begin_payment();countered=self.mode=='counter'
  if countered:self.counter_source()
  else:self.settle();self.wurm_effect()
  self.return_source(paid,countered=countered);self.state()
 def parent_cast(self,ref):
  o=self.objects[ref];p=o['player'];self.emit('turn',player=p);self.current=p;self.fund(p,self.cost(ref))
  if o['name']=='Lightning Bolt':self.emit('choose_player',player=p,value=1-p)
  self.emit('cast',ref=ref,value=1);self.pools[p]=list(ZERO);self.move(ref,'pending');self.emit('announce_spell',ref=ref)
  if self.mode=='cast_event':self.life[self.foe]-=2
  self.emit('assert_stack',value=1);self.state()
 def parent_effect(self,ref,*,copy=False):
  name=self.objects[ref]['name'];actor=self.owner if copy else self.true_owner[ref]
  if name=='Lightning Bolt':
   target=self.owner if copy and self.mode=='new_target' else self.foe if copy else 1-actor;self.life[target]-=3
  elif name=='Divination':self.draw(actor,2)
  elif name=='Grizzly Bears':self.move(ref,'battlefield');self.emit('bind_permanent_copy',ref=ref,player=actor,value=self.rows[name]['csvid'])
  if not copy and name!='Grizzly Bears':self.move(ref,'graveyard')
 def play_reiterate(self,ref='parent'):
  self.parent_cast(ref)
  if self.mode=='creature_parent':
   _,_,budget,_=self.fees();self.fund(self.owner,budget);self.emit('cast_response',ref='source',value=0);self.observe('source','in_hand',1);self.emit('assert_stack',value=1);self.settle();self.parent_effect(ref);self.state();return
  paid=self.begin_payment(response=True)
  if self.mode=='cast_event':self.life[self.foe]-=2
  countered=self.mode=='counter'
  if countered:self.counter_source()
  else:
   if self.objects[ref]['name']=='Lightning Bolt':self.emit('choose_player',player=self.owner,value=self.owner if self.mode=='new_target' else self.foe)
   self.emit('resolve_response');self.emit('refresh');self.parent_effect(ref,copy=True)
  self.parent_effect(ref);self.return_source(paid,countered=countered);self.state()
 def attack_returned(self):
  if not self.returned:return
  for p in (0,1):self.fund(p,ZERO)
  self.emit('begin_attackers');damage=0
  for ref in self.returned:
   self.emit('attack',ref=ref,value=1);self.tapped[ref]=True;damage+=int(self.oracle[self.objects[ref]['name']]['power'])
  self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.life[self.foe]-=damage;self.state()
 def end_dance(self):
  for p in (0,1):self.fund(p,ZERO)
  self.emit('advance_turn');self.current=1-self.current
  if self.mode!='fresh_object':
   for ref in self.returned:
    if self.objects[ref]['zone']=='battlefield':self.move(ref,'exile')
  self.state()
 def wurm_combat(self):
  r=self.wurms[0];self.emit('begin_attackers');self.emit('attack',ref=r,value=0);self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.state();self.turn_next();self.turn_next();self.emit('turn',player=self.owner)
  self.emit('begin_attackers');self.emit('attack',ref=r,value=1);self.tapped[r]=True;self.emit('finish_attackers');self.settle();self.emit('begin_blockers')
  if self.mode=='ordinary_wurm':self.emit('block',ref='blocker',other=r,value=1)
  self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat')
  if self.mode=='ordinary_wurm':self.move(r,'gone');self.damage['blocker']=2
  else:self.life[self.foe]-=self.wurm_size[r]
  self.state()
 def run(self):
  self.begin();c,m=self.csvid,self.mode
  if c==DANCE:
   self.play_dance()
   if m=='recast':self.play_dance()
   if m=='fresh_object':
    self.witness('bounce',target='corpse');self.move('corpse','hand');self.emit('bind_hand_copy',ref='corpse',player=self.owner,value=self.rows[self.objects['corpse']['name']]['csvid']);self.witness('corpse');self.state()
   else:self.attack_returned()
   self.end_dance()
  elif c==WURMCALL:
   self.play_wurm()
   if m=='recast':self.play_wurm()
   if m in ('combat','ordinary_wurm'):self.wurm_combat()
  else:
   if m=='cast_event':self.witness('observer');self.state()
   if m=='no_parent':
    self.fund(self.owner,self.fees()[2]);self.emit('cast',ref='source',value=0);self.observe('source','in_hand',1);self.emit('assert_stack',value=0);self.state()
   else:
    self.play_reiterate()
    if m=='recast':self.play_reiterate('parent2')
  if m=='paid':
   run=list(self.steps);blank=('','','',0,0,0,0,0);self.steps=[('capture',*blank),*run,('record_state',*blank),('restore',*blank),*run,('assert_recorded_state',*blank)]
def trial(cid,name,v,rows,oracle):
 if cid not in FOLLOWERS:return _PILOT_TRIAL(cid,name,v,rows,oracle)
 mode,p=v.rsplit('_',1);b=FollowerBoard(cid,name,mode,int(p),rows,oracle);b.run();return b
