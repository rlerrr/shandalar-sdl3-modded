"""Actual repeated Replicate payments and production-created spell copies."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import json,re
from death_counter_trigger_recipes import exact
from end_step_resources_and_conditions_recipes import Board as ResourceBoard
from upkeep_mandatory_payments_recipes import ZONES,ZERO
from activated_graveyard_retrieval_recipes import setup_record,action
from recipes import cost_from_oracle
FAMILY='replicate_spell_payments';PREFIX='ReplicateSpellPaymentsRecipe';SEED=9017
PROFILE=Path(__file__).with_name('data')/'replicate_spell_payments_wave9_profiles.json'
LEAP,MIMEO,PYRO,SPREE=8080,8089,8111,8125
SOURCES={c:'guildpact.c' for c in (LEAP,MIMEO,PYRO,SPREE)}
COMMON=('one_0','normal_0','normal_1','one_1','two_0','stop_0','wrong_fee_0','counter_0','cast_event_0')
VARIANTS={LEAP:COMMON+('flight_0','first_strike_0','expiry_0','new_target_0'),MIMEO:COMMON+('artifact_0','land_0','decline_search_0','own_library_only_0','put_not_cast_0','owner_return_0'),PYRO:COMMON+('player_0','walker_0','new_target_0'),SPREE:COMMON+('indestructible_0','new_target_0','artifact_creature_0')}
GAPS=['Actual nested announcement creates and can resolve copies synchronously. Only the exposed still-pending original is countered after those real copies; no invented simultaneous pending-copy/Replicate-trigger response window.','Both seats pay base casts and a finite source-offered one-copy branch. No arbitrary AI fee/retarget preference, guessed extra retarget dialog, illegal target fallback or unseen internal flag assertion.','Exact payment/effects/owners/shuffle counts are observed, not hidden library visibility or randomized shuffle order.']
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(record,cid):
 p=profiles()['sources'].get(record.get('name',''))
 if cid not in SOURCES or not p or p['registry']['csvid']!=cid or not exact(record,p['oracle']) or 'Replicate' not in record.get('keywords',[]):raise ValueError('whole pinned Replicate source required')
 m=re.search(r'Replicate ((?:\{[^}]+\})+)',record['oracle_text'])
 if not m:raise ValueError('printed replicate fee required')
 return dict(csvid=cid,printed_cost=record['mana_cost'],payment=cost_from_oracle(record),replicate_cost=m[1],replicate_payment=cost_from_oracle(dict(record,mana_cost=m[1])),oracle_text=record['oracle_text'],keywords=record['keywords'],colors=record['colors'])
def variants(s):return list(VARIANTS[s['csvid']])
def require_variants(s,v):
 if not exact(v,variants(s)):raise ValueError('exact bounded Replicate scope required')
def spec(d,record):
 p=profiles()['sources'].get(record.get('name','')) if record else None
 if not p:raise ValueError('pinned Replicate record required')
 s=classify(record,p['registry']['csvid'])
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(s,d.get('params')) or d.get('oracle_text')!=record['oracle_text']:raise ValueError('exact whole version2 Replicate recipe required')
 require_variants(s,d.get('variants'));return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 p=profiles()
 if set(p)!={'sources','witnesses'} or {v['registry']['csvid'] for v in p['sources'].values()}!=set(SOURCES):raise ValueError('complete Replicate profile required')
 for n,v in (p['sources']|p['witnesses']).items():
  if not exact(v,dict(oracle=oracle.get(n),registry=rows.get(n))) or v['registry']['kind']!='card' or oracle[n]['layout']!='normal':raise ValueError('source/witness drift '+n)
  if n in p['sources']:classify(oracle[n],v['registry']['csvid'])

class Board(ResourceBoard):
 def __init__(self,*args):
  super().__init__(*args);self.damage={};self.loyalty={};self.effects=[];self.transfers=[];self.build()
 def build(self):
  c,m,p,q=self.csvid,self.mode,self.owner,self.foe
  self.reps=0 if m in ('normal','wrong_fee','decline_search','own_library_only') else 2 if m=='two' else 1
  self.copy_targets=[];self.ordered=[True,True]
  for seat in (0,1):
   for i,n in enumerate(('Forest','Island','Mountain','Plains')*3):self.add(f'deck_{seat}_{i}',n,seat,'library')
  if m=='counter':self.add('answer','Counterspell',q,'hand')
  if m in ('cast_event','put_not_cast'):self.add('observer','Beast Whisperer' if m=='put_not_cast' else 'Guttersnipe',p,'hand')
  if m=='owner_return':self.add('bounce','Unsummon',p,'hand')
  if c==LEAP:
   self.add('target','Grizzly Bears',p,'battlefield');self.copy_targets=['target']*self.reps
   if m=='new_target':self.add('other','Rumbling Baloth',q,'battlefield');self.copy_targets=['other']
   if m in ('flight','first_strike'):self.add('blocker','Rumbling Baloth' if m=='flight' else 'Air Elemental',q,'battlefield')
  elif c==PYRO:
   if m=='walker':self.add('target','Jace Beleren',q,'hand')
   elif m!='player':self.add('target','Armored Cancrix',q,'battlefield')
   self.copy_targets=['player' if m=='player' else 'self' if m=='new_target' else 'target']*self.reps
  elif c==SPREE:
   self.add('target','Darksteel Relic' if m=='indestructible' else 'Memnite' if m=='artifact_creature' else 'Spellbook',q,'battlefield')
   for i in range(self.reps):
    if m=='indestructible':self.copy_targets.append('target');continue
    ref='copy'+str(i);n='Spellbook' if m=='new_target' else 'Ornithopter' if m=='artifact_creature' else ('Tormod\'s Crypt','Bonesplitter')[i]
    self.add(ref,n,p if m=='new_target' else q,'battlefield');self.copy_targets.append(ref)
  elif c==MIMEO:
   n='Spellbook' if m=='artifact' else 'Forest' if m=='land' else 'Grizzly Bears';self.add('target',n,q,'battlefield');self.copy_targets=['target']*self.reps;self.match_refs=[]
   for i in range(3):
    r='match'+str(i);self.add(r,n,p if m=='own_library_only' else q,'library');self.match_refs.append(r)
 def state(self):
  self.emit('assert_unused_choices',value=0);universe=sorted({self.rows[o['name']]['csvid'] for o in self.objects.values()})
  for p in (0,1):
   self.emit('assert_life',player=p,value=self.life[p]);self.mana('assert_mana',p,self.pools[p]);self.emit('assert_shuffle_count',player=p,value=self.shuffles[p])
   counts=Counter((self.rows[o['name']]['csvid'],'hand' if o['zone']=='pending' else o['zone']) for o in self.objects.values() if o['player']==p)
   for cid in universe:
    for z,num in ZONES.items():self.emit('assert_zone_multiplicity',player=p,zone=num,index=cid,value=counts[cid,z])
   if self.ordered[p]:
    for i,r in enumerate(self.library[p]):self.emit('assert_zone_card',player=p,zone=2,index=i,value=self.rows[self.objects[r]['name']]['csvid'])
  for r,o in self.objects.items():
   if o['zone']!='battlefield':continue
   self.observe(r,'in_play',1);self.observe(r,'tapped',int(self.tapped[r]))
   record=self.oracle[o['name']]
   if 'Creature' in record['type_line']:
    self.observe(r,'power',int(record['power'])+self.boost.get(r,0));self.observe(r,'toughness',int(record['toughness']));self.observe(r,'damage',self.damage.get(r,0))
  for r,n in self.loyalty.items():self.emit('assert_counter',ref=r,prop='loyalty',value=n)
 def settle(self):self.emit('resolve');self.emit('refresh');self.emit('assert_stack',value=0)
 def begin(self):
  for p in (0,1):self.fund(p,ZERO)
  self.emit('turn',player=self.owner);self.emit('present_ai_dialogs',value=1);self.state()
 def ready(self):
  for _ in range(2):
   for p in (0,1):self.fund(p,ZERO)
   self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current)
   for r,o in self.objects.items():
    if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=False
  self.emit('turn',player=self.owner)
 def witness(self,r):
  p=self.objects[r]['player'];self.fund(p,cost_from_oracle(self.oracle[self.objects[r]['name']]));self.emit('cast',ref=r,value=1);self.pools[p]=list(ZERO);self.move(r,'pending');self.settle();self.move(r,'battlefield');self.state()
 def target_input(self,r='target'):
  if r in ('player','self'):self.emit('choose_player',player=self.owner,value=self.foe if r=='player' else self.owner)
  else:self.emit('choose_target',ref=r,player=self.owner)
 def search_input(self):
  if self.mode in ('decline_search','own_library_only'):self.emit('choose_zone',player=self.owner,value=-1)
  else:self.emit('choose_zone_card',player=self.owner,value=self.rows[self.objects['target']['name']]['csvid'])
 def effect(self,r,*,copied):
  c=self.csvid;self.effects.append(dict(target=r,copied=copied))
  if c==LEAP:self.boost[r]=self.boost.get(r,0)+1
  elif c==PYRO:
   if r in ('player','self'):self.life[self.foe if r=='player' else self.owner]-=1
   elif self.mode=='walker':self.loyalty[r]-=1
   else:self.damage[r]=self.damage.get(r,0)+1
  elif c==SPREE:
   if self.objects[r]['name']!='Darksteel Relic':self.move(r,'graveyard')
  elif c==MIMEO:
   self.shuffles[self.foe]+=1;self.ordered[self.foe]=False
   if self.mode not in ('decline_search','own_library_only'):
    ref=next(ref for ref in self.match_refs if self.objects[ref]['zone']=='library');self.move(ref,'battlefield');self.objects[ref]['player']=self.owner
    ordinal=len(self.transfers);self.transfers.append(ref);self.emit('bind_permanent_copy',ref=ref,player=self.owner,value=self.rows[self.objects[ref]['name']]['csvid'],index=ordinal)
    self.emit('assert_matching_permanents',player=self.owner,index=self.rows[self.objects[ref]['name']]['csvid'],prop='token',value=0)
 def fees(self):
  shape=classify(self.oracle[self.name],self.csvid);base=shape['payment'];fee=shape['replicate_payment'];budget=[a+self.reps*b for a,b in zip(base,fee)]
  if self.mode=='stop':budget=[a+b for a,b in zip(budget,fee)]
  elif self.mode=='wrong_fee':budget[3]+=max(1,sum(fee))
  return shape,budget
 def play(self):
  p,q=self.owner,self.foe;shape,budget=self.fees();self.fund(p,budget);self.target_input('player' if self.csvid==PYRO and self.mode=='player' else 'target')
  for _ in range(self.reps):self.emit('choose_dialog',player=p,value=0)
  if self.mode=='stop':self.emit('choose_dialog',player=p,value=1)
  self.emit('cast',ref='source',value=1);self.pools[p]=[a-b-self.reps*c for a,b,c in zip(budget,shape['payment'],shape['replicate_payment'])];self.move('source','pending');self.emit('assert_stack',value=1);self.observe('source','in_hand',0);self.state()
  for r in self.copy_targets:
   self.target_input(r)
   if self.csvid==MIMEO:self.search_input()
  self.emit('announce_spell',ref='source')
  for r in self.copy_targets:self.effect(r,copied=True)
  if self.mode=='cast_event':self.life[q]-=2
  self.emit('assert_stack',value=1);self.state()
  if self.mode=='counter':
   self.fund(q,cost_from_oracle(self.oracle['Counterspell']));self.emit('cast_response',ref='answer',value=1);self.pools[q]=list(ZERO);self.emit('resolve_response');self.emit('refresh');self.move('answer','graveyard')
  else:
   if self.csvid==MIMEO:self.search_input()
   self.settle();self.effect('player' if self.csvid==PYRO and self.mode=='player' else 'target',copied=False)
  self.move('source','graveyard');self.emit('assert_stack',value=0);self.state()
 def combat(self):
  self.emit('begin_attackers');self.emit('attack',ref='target',value=1);self.tapped['target']=True;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');legal=self.mode=='first_strike';self.emit('block',ref='blocker',other='target',value=int(legal));self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat')
  if legal:self.move('blocker','graveyard')
  else:self.life[self.foe]-=int(self.oracle['Grizzly Bears']['power'])+self.boost['target']
  self.state()
 def run(self):
  self.begin()
  if self.mode in ('flight','first_strike'):self.ready()
  if self.mode=='walker':
   self.emit('turn',player=self.foe);self.current=self.foe;self.witness('target');self.loyalty['target']=3
   for p in (0,1):self.fund(p,ZERO)
   self.emit('advance_turn');self.current=self.owner;self.emit('turn',player=self.owner);self.state()
  if 'observer' in self.objects:self.witness('observer')
  self.play()
  if self.mode in ('flight','first_strike'):self.combat()
  elif self.mode=='expiry':
   for p in (0,1):self.fund(p,ZERO)
   self.emit('advance_turn');self.current=1-self.current;self.boost.clear();self.state()
  elif self.mode=='owner_return':
   r=self.transfers[0];self.fund(self.owner,cost_from_oracle(self.oracle['Unsummon']));self.target_input(r);self.emit('cast',ref='bounce',value=1);self.pools[self.owner]=list(ZERO);self.settle();self.move('bounce','graveyard');self.move(r,'hand');self.state()
  if self.mode=='one':
   run=list(self.steps);blank=('','','',0,0,0,0,0);self.steps=[('capture',*blank),*run,('record_state',*blank),('restore',*blank),*run,('assert_recorded_state',*blank)]
def trial(cid,name,variant,rows,oracle):
 mode,p=variant.rsplit('_',1);b=Board(cid,name,mode,int(p),rows,oracle);b.run();return b
def expand(name,cid,d,s,v,rows,oracle):
 require_variants(s,v);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};zones={num:z for z,num in ZONES.items()};out=[]
 for variant in v:
  b=trial(cid,name,variant,rows,oracle);out.append(dict(name=f'{PREFIX}_{cid}_{variant}',card=name,fixture='empty_main',seed=SEED,setup=[setup_record(r,zones,names) for r in b.setup],steps=[action(r,zones) for r in b.steps],_recipe=dict(family=FAMILY,version=2,variant=variant,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS)))
 return out

# Calibrated52 above remain byte-exact. Untargeted draw reuses actual fee/copy path.
PILOT_IDS=frozenset(SOURCES)
TRAIN=8152
SOURCES[TRAIN]='guildpact.c'
VARIANTS[TRAIN]=COMMON+('three_0','exact_library_0','short_fee_0','wrong_base_0')
class DrawFollowerBoard(Board):
 def build(self):
  super().build()
  if self.mode=='three':self.reps=3
  elif self.mode in ('short_fee','wrong_base'):self.reps=0
  self.copy_targets=['draw']*self.reps
  if self.mode=='exact_library':
   removed=set(self.library[self.owner][2:]);self.library[self.owner]=self.library[self.owner][:2]
   self.setup=[r for r in self.setup if r[0] not in removed]
   for r in removed:self.objects.pop(r)
 def target_input(self,r='target'):pass
 def effect(self,r,*,copied):
  self.effects.append(dict(target=r,copied=copied));self.draw(self.owner)
 def fees(self):
  shape,budget=super().fees()
  if self.mode=='short_fee':budget=[v+int(i==2) for i,v in enumerate(shape['payment'])]
  return shape,budget
 def play(self):
  if self.mode=='wrong_base':
   self.fund(self.owner,[2,0,0,0,0,0]);self.emit('cast',ref='source',value=0);self.emit('assert_stack',value=0);self.state();return
  super().play()
def trial(cid,name,variant,rows,oracle):
 mode,p=variant.rsplit('_',1);b=(DrawFollowerBoard if cid==TRAIN else Board)(cid,name,mode,int(p),rows,oracle);b.run();return b
