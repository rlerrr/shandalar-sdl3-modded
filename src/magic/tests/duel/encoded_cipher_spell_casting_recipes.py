"""Real paid Cipher spells, actual encoding and combat-created free casts."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import json
from death_counter_trigger_recipes import exact
from end_step_resources_and_conditions_recipes import Board as ResourceBoard
from upkeep_mandatory_payments_recipes import ZONES,ZERO
from activated_graveyard_retrieval_recipes import setup_record,action
from recipes import cost_from_oracle
FAMILY='encoded_cipher_spell_casting';PREFIX='EncodedCipherSpellCastingRecipe';SEED=9016
PROFILE=Path(__file__).with_name('data')/'encoded_cipher_spell_casting_wave9_profiles.json'
THOUGHT,NIGHT,SLICE,VOID,PLAGUE,IDENTITY=12991,12905,13051,13097,13089,13074
SOURCES={c:'gatecrash.c' for c in (THOUGHT,NIGHT,SLICE,VOID,PLAGUE,IDENTITY)}
COMMON=('encode_0','decline_0','decline_1','counter_0','counter_1','decline_copy_0')
VARIANTS={c:COMMON+(() if c==PLAGUE else ('blocked_0',))+(() if c==NIGHT else ('no_host_0','no_host_1')) for c in SOURCES}
VARIANTS[THOUGHT]+=('cast_event_0','noncombat_0','repeat_0')
VARIANTS[NIGHT]+=('flight_0',)
VARIANTS[VOID]+=('fizzle_0','owner_return_0')
VARIANTS[IDENTITY]+=('fizzle_0','artifact_0')
VARIANTS[PLAGUE]+=('empty_0',)
TOKEN_NAMES={'Horror'}
GAPS=['Optional copy acceptance/decline is human0 only; actor1 ordinary paid effects and actual encode decline are separate. No unoffered AI preference is claimed.','Original moved-host/controller-transfer and multiple-encoded-source order drafts remain explicit held evidence; current genuine host/physical source link is tested without creating a legacy or dispatching a callback.','Only real native copy creation is used. Encoded physical card stays in exile; a copied spell is cast for free and cannot itself be encoded. No reveal-visibility claim is made from zones.']
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(record,cid):
 pin=profiles()['sources'].get(record.get('name',''))
 if cid not in SOURCES or not pin or pin['registry']['csvid']!=cid or not exact(record,pin['oracle']) or 'Cipher' not in record.get('keywords',[]):raise ValueError('whole pinned Cipher card required')
 return dict(csvid=cid,printed_cost=record['mana_cost'],payment=cost_from_oracle(record),oracle_text=record['oracle_text'],keywords=record['keywords'],colors=record['colors'])
def variants(shape):return list(VARIANTS[shape['csvid']])
def require_variants(shape,v):
 if not exact(v,variants(shape)):raise ValueError('exact bounded Cipher variants required')
def spec(d,record):
 pin=profiles()['sources'].get(record.get('name','')) if record else None
 if not pin:raise ValueError('pinned Cipher source required')
 shape=classify(record,pin['registry']['csvid'])
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),shape) or d.get('oracle_text')!=record['oracle_text']:raise ValueError('whole version2 Cipher recipe required')
 require_variants(shape,d.get('variants'));return dict(shape,family=FAMILY)
def validate_witnesses(oracle,rows):
 p=profiles()
 if set(p)!={'sources','witnesses','runtime_tokens'} or {v['registry']['csvid'] for v in p['sources'].values()}!=set(SOURCES) or set(p['runtime_tokens'])!=TOKEN_NAMES:raise ValueError('complete Cipher profile required')
 for n,v in (p['sources']|p['witnesses']).items():
  if not exact(v,dict(oracle=oracle.get(n),registry=rows.get(n))) or v['registry']['kind']!='card' or oracle[n]['layout']!='normal':raise ValueError('source/witness drift '+n)
  if n in p['sources']:classify(oracle[n],v['registry']['csvid'])
 for n,v in p['runtime_tokens'].items():
  if not exact(v['registry'],rows.get(n)):raise ValueError('actual native token identity drift')

class Board(ResourceBoard):
 def __init__(self,*args):
  super().__init__(*args);self.dynamic={};self.damage={};self.pending_returns=[];self.token_count=0;self.host='host';self.effects=0;self.build()
 def build(self):
  c,m,p,q=self.csvid,self.mode,self.owner,self.foe
  for seat in (0,1):
   for i,n in enumerate(('Forest','Island','Mountain','Plains')*4):self.add(f'deck_{seat}_{i}',n,seat,'library')
  if m not in ('no_host','own_target'):
   self.add('host','Prodigal Pyromancer' if m=='noncombat' else 'Grizzly Bears',p,'battlefield')
  if m in ('encode','decline_copy','blocked','cast_event','noncombat','repeat','owner_return','artifact') and p==0:self.add('anchor',self.name,p,'hand')
  if m=='blocked':self.add('blocker','Rumbling Baloth',q,'battlefield')
  if m=='counter':self.add('answer','Counterspell',q,'hand')
  if m=='fizzle':self.add('answer','Unsummon',q,'hand')
  if c in (VOID,IDENTITY):
   self.add('target','Darksteel Relic' if c==IDENTITY and m in ('artifact','no_host') else 'Armored Cancrix',q,'battlefield',opponent_owned=m=='owner_return')
   if c==VOID and m in ('encode','decline_copy','blocked','owner_return'):self.add('second','Grizzly Bears',q,'battlefield')
  if c==PLAGUE and m!='empty':
   self.add('discard0','Forest',q,'hand');self.add('discard1','Forest',q,'hand');self.add('victim','Darksteel Relic',q,'battlefield')
  if m=='cast_event':self.add('observer','Guttersnipe',p,'hand')
  if m=='flight':self.add('ground','Grizzly Bears',q,'battlefield')
 def state(self):
  self.emit('assert_unused_choices',value=0);universe=sorted({self.rows[o['name']]['csvid'] for o in self.objects.values()}|{self.rows[n]['csvid'] for n in TOKEN_NAMES})
  for p in (0,1):
   self.emit('assert_life',player=p,value=self.life[p]);self.mana('assert_mana',p,self.pools[p])
   counts=Counter((self.rows[o['name']]['csvid'],'hand' if o['zone']=='pending' else o['zone']) for o in self.objects.values() if o['player']==p)
   for cid in universe:
    for z,num in ZONES.items():self.emit('assert_zone_multiplicity',player=p,zone=num,index=cid,value=counts[cid,z])
   for i,r in enumerate(self.library[p]):self.emit('assert_zone_card',player=p,zone=2,index=i,value=self.rows[self.objects[r]['name']]['csvid'])
  for r,o in self.objects.items():
   if o['zone']!='battlefield':continue
   self.observe(r,'in_play',1);self.observe(r,'tapped',int(self.tapped[r]))
   if r in self.dynamic:
    for prop,v in self.dynamic[r].items():
     if prop in ('token','artifact') or prop.startswith('subtype_'):self.emit('assert_matching_permanents',player=o['player'],index=self.rows[o['name']]['csvid'],prop=prop,value=v)
     else:self.observe(r,prop,v)
   elif 'Creature' in self.oracle[o['name']]['type_line']:
    for prop in ('power','toughness'):self.observe(r,prop,int(self.oracle[o['name']][prop]))
    self.observe(r,'damage',self.damage.get(r,0))
 def settle(self):self.emit('resolve');self.emit('refresh');self.emit('assert_stack',value=0)
 def start(self):
  for p in (0,1):self.fund(p,ZERO)
  self.emit('turn',player=self.owner);self.emit('present_ai_dialogs',value=1);self.emit('discard_policy',value=1);self.state()
 def target_inputs(self,*,copied=False):
  if self.csvid==PLAGUE:self.emit('choose_player',player=self.owner,value=self.foe)
  elif self.csvid in (VOID,IDENTITY):self.emit('choose_target',ref='second' if copied and 'second' in self.objects else 'target',player=self.owner)
 def effect_inputs(self):
  if self.csvid==PLAGUE and self.foe==0 and self.objects.get('victim',{}).get('zone')=='battlefield':self.emit('choose_target',ref='victim',player=0)
 def encode_inputs(self):
  offered='host' in self.objects or self.csvid==NIGHT
  self.encoding=self.mode in ('encode','blocked','decline_copy','cast_event','noncombat','repeat','owner_return','artifact')
  if offered:
   self.emit('choose_dialog',player=self.owner,value=0 if self.encoding else 1)
   if self.encoding:self.emit('choose_target',ref='host',player=self.owner)
  else:self.encoding=False
 def token(self,name,attrs):
  p=self.owner;r='produced_'+str(self.token_count);self.token_count+=1
  ordinal=sum(o['player']==p and o['zone']=='battlefield' and o['name']==name for o in self.objects.values())
  self.objects[r]=dict(name=name,player=p,zone='battlefield');self.true_owner[r]=p;self.tapped[r]=False;self.dynamic[r]=attrs
  self.emit('bind_permanent_copy',ref=r,player=p,value=self.rows[name]['csvid'],index=ordinal);return r
 def effect(self,*,copied=False):
  c,p,q=self.csvid,self.owner,self.foe;self.effects+=1
  if c==THOUGHT:self.draw(p)
  elif c==NIGHT:self.token('Horror',dict(power=1,toughness=1,color=6,token=1,artifact=0,subtype_Horror=1))
  elif c==SLICE:self.life[q]-=3
  elif c==PLAGUE:
   self.life[q]-=1
   hand=next((r for r,o in self.objects.items() if o['player']==q and o['zone']=='hand'),None)
   if hand:self.move(hand,'graveyard')
   if self.objects.get('victim',{}).get('zone')=='battlefield':self.move('victim','graveyard')
  elif c==VOID:
   r='second' if copied and 'second' in self.objects else 'target';self.move(r,'exile');self.pending_returns.append(r)
  elif c==IDENTITY:
   n=self.objects['target']['name'];o=self.oracle[n];attrs=dict(token=1,artifact=int('Artifact' in o['type_line']),color=sum({'B':2,'U':4,'G':8,'R':16,'W':32}[v] for v in o['colors']))
   if 'Creature' in o['type_line']:attrs.update(power=int(o['power']),toughness=int(o['toughness']))
   self.token(n,attrs)
 def advance(self):
  for p in (0,1):self.fund(p,ZERO)
  self.emit('advance_turn');self.current=1-self.current
  for r in self.pending_returns:
   self.move(r,'battlefield');self.tapped[r]=False;self.emit('bind_permanent_copy',ref=r,player=self.objects[r]['player'],value=self.rows[self.objects[r]['name']]['csvid'],index=0)
  self.pending_returns=[];self.damage={}
 def ready(self):
  for _ in range(2):
   self.advance();self.emit('untap_step',player=self.current)
   for r,o in self.objects.items():
    if o['player']==self.current and o['zone']=='battlefield':self.tapped[r]=False
  self.emit('turn',player=self.owner);self.state()
 def cast_source(self):
  p,q=self.owner,self.foe
  if self.mode=='own_target':
   self.fund(p,cost_from_oracle(self.oracle[self.name]));self.emit('choose_player',player=p,value=p);self.emit('cast',ref='source',value=0);self.emit('assert_stack',value=0);self.state();return False
  self.fund(p,cost_from_oracle(self.oracle[self.name]));self.target_inputs();self.emit('cast',ref='source',value=1);self.pools[p]=list(ZERO);self.move('source','pending');self.emit('assert_stack',value=1);self.observe('source','in_hand',0);self.state();self.emit('announce_spell',ref='source')
  if self.mode in ('counter','fizzle'):
   cost=cost_from_oracle(self.oracle[self.objects['answer']['name']]);self.fund(q,cost)
   if self.mode=='fizzle':self.emit('choose_target',ref='target',player=q)
   self.emit('cast_response',ref='answer',value=1);self.pools[q]=list(ZERO);self.emit('resolve_response');self.emit('refresh');self.move('answer','graveyard');self.move('source','graveyard');self.encoding=False
   if self.mode=='fizzle':self.move('target','hand')
   self.state();return False
  if self.mode=='cast_event':self.life[q]-=2
  self.effect_inputs();self.encode_inputs();self.settle();self.effect();self.move('source','exile' if self.encoding else 'graveyard');self.state();return True
 def combat(self,*,flight=False):
  h='produced_0' if flight else 'host';self.emit('begin_attackers');self.emit('attack',ref=h,value=1);self.tapped[h]=True;self.emit('finish_attackers');self.settle();self.emit('begin_blockers')
  blocked=self.mode=='blocked'
  if blocked:self.emit('block',ref='blocker',other=h,value=1)
  if flight:self.emit('block',ref='ground',other=h,value=0)
  self.emit('advance_combat');self.observe(h,'blocked',int(blocked))
  copied=not blocked and not flight and self.mode!='decline_copy'
  if copied:self.emit('choose_trigger',ref='anchor',player=self.owner);self.target_inputs(copied=True);self.effect_inputs()
  self.emit('combat_damage');self.settle();self.emit('end_combat')
  if blocked:
   self.move(h,'graveyard');self.damage['blocker']=2
  else:self.life[self.foe]-=1 if flight else int(self.oracle[self.objects[h]['name']]['power'])
  if copied:
   self.effect(copied=True)
   if self.mode=='cast_event':self.life[self.foe]-=2
  self.state()
 def run(self):
  self.start()
  if self.mode=='cast_event':
   self.fund(self.owner,cost_from_oracle(self.oracle['Guttersnipe']));self.emit('cast',ref='observer',value=1);self.pools[self.owner]=list(ZERO);self.move('observer','pending');self.settle();self.move('observer','battlefield');self.state()
  if not self.cast_source():return
  if self.encoding:
   self.ready()
   if self.mode=='noncombat':
    self.emit('choose_player',player=self.owner,value=self.foe);self.emit('activate',ref='host',value=1);self.tapped['host']=True;self.settle();self.life[self.foe]-=1;self.state()
   else:
    self.combat()
    if self.mode=='repeat':self.ready();self.combat()
  elif self.mode=='flight':self.ready();self.combat(flight=True)
  if self.pending_returns:self.advance();self.state()
  if self.mode=='encode':
   run=list(self.steps);blank=('','','',0,0,0,0,0);self.steps=[('capture',*blank),*run,('record_state',*blank),('restore',*blank),*run,('assert_recorded_state',*blank)]
def trial(cid,name,variant,rows,oracle):
 mode,p=variant.rsplit('_',1);b=Board(cid,name,mode,int(p),rows,oracle);b.run();return b
def expand(name,cid,d,s,v,rows,oracle):
 require_variants(s,v);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};zones={num:z for z,num in ZONES.items()};out=[]
 for variant in v:
  b=trial(cid,name,variant,rows,oracle);out.append(dict(name=f'{PREFIX}_{cid}_{variant}',card=name,fixture='empty_main',seed=SEED,setup=[setup_record(r,zones,names) for r in b.setup],steps=[action(r,zones) for r in b.steps],_recipe=dict(family=FAMILY,version=2,variant=variant,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS)))
 return out

# The calibrated60 above stay byte-exact; these two use the same actual Cipher route.
PILOT_IDS=frozenset(SOURCES)
VAPORS,MADNESS=13002,13101
SOURCES.update({VAPORS:'gatecrash.c',MADNESS:'gatecrash.c'})
for cid in (VAPORS,MADNESS):VARIANTS[cid]=COMMON+('blocked_0','no_host_0','no_host_1')
VARIANTS[VAPORS]+=('self_0','empty_0','cast_event_0')
VARIANTS[MADNESS]+=('opponent_large_0','empty_hands_0','cast_event_0')
class FollowerBoard(Board):
 def build(self):
  super().build();c,m,p,q=self.csvid,self.mode,self.owner,self.foe
  if c==VAPORS:
   if m!='empty':
    for i in range(2):self.add('discard_'+str(i),'Forest',p if m=='self' else q,'hand')
  else:
   own,foe=(0,0) if m=='empty_hands' else (1,4) if m=='opponent_large' else (2,1)
   for seat,count in ((p,own),(q,foe)):
    for i in range(count):self.add('hand_'+str(seat)+'_'+str(i),'Forest',seat,'hand')
   # A real drawn same-name card supplies the demonstrated optional-priority
   # identity after the original hand anchor is mandatorily discarded.
   ref=self.library[p][0];self.objects[ref]['name']=self.name
   for i,row in enumerate(self.setup):
    if row[0]==ref:self.setup[i]=(*row[:3],self.rows[self.name]['csvid'],row[4])
  self.wheel_counts=[]
 def emit(self,op,ref='',other='',prop='',**kw):
  if self.csvid==MADNESS and op=='choose_trigger' and ref=='anchor':ref='priority_anchor'
  super().emit(op,ref,other,prop,**kw)
 def target_inputs(self,*,copied=False):
  if self.csvid==VAPORS:self.emit('choose_player',player=self.owner,value=self.owner if self.mode=='self' else self.foe)
 def effect(self,*,copied=False):
  self.effects+=1
  if self.csvid==VAPORS:
   seat=self.owner if self.mode=='self' else self.foe
   ref=next((r for r,o in self.objects.items() if o['player']==seat and o['zone']=='hand'),None)
   if ref:self.move(ref,'graveyard')
   return
  hands=[[r for r,o in self.objects.items() if o['player']==seat and o['zone']=='hand'] for seat in (0,1)]
  n=max(map(len,hands));self.wheel_counts.append(dict(discarded=[len(h) for h in hands],draw_each=n,copied=copied))
  for hand in hands:
   for ref in hand:self.move(ref,'graveyard')
  for seat in (0,1):self.draw(seat,n)
 def encode_inputs(self):
  if self.csvid==MADNESS and self.mode=='decline' and self.owner==1:
   # Real discard() emits an OK-only notice per discarded AI hand card.
   # Explicit notices keep the following Cipher Pass from being consumed early.
   hand=[r for r,o in self.objects.items() if o['player']==1 and o['zone']=='hand']
   assert len(hand)==2 and all(self.objects[r]['name']=='Forest' for r in hand)
   for _ in hand:self.emit('choose_dialog',player=1,value=0)
  super().encode_inputs()
 def cast_source(self):
  result=super().cast_source()
  if result and self.csvid==MADNESS and self.encoding:
   assert any(o['name']==self.name and o['player']==self.owner and o['zone']=='hand' for o in self.objects.values())
   self.emit('bind_hand_copy',ref='priority_anchor',player=self.owner,value=self.rows[self.name]['csvid'],index=0)
  return result
def trial(cid,name,variant,rows,oracle):
 mode,p=variant.rsplit('_',1);b=(FollowerBoard if cid in (VAPORS,MADNESS) else Board)(cid,name,mode,int(p),rows,oracle);b.run();return b
