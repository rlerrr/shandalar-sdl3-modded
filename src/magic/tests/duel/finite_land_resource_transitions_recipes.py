"""Whole pinned land resource and untap transitions."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle
FAMILY='finite_land_resource_transitions';PREFIX='FiniteLandResourceTransitionsRecipe';SEED=9043
PROFILE=Path(__file__).parent/'data/finite_land_resource_transitions_wave9_profiles.json'
IDS={2981:'mining',7574:'charge',2801:'return_next_untap',15176:'storage'}
MODES=('play_mana',)
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,printed_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),effect=IDS[c],printed_keywords=o['keywords'])
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in IDS or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal' or 'Land' not in o.get('type_line',''):raise ValueError('Exact whole land required')
 return parameters(o,c)
def variants(s):return [f'{k}_{p}' for k in MODES for p in (0,1)]
def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or d.get('variants')!=variants(s):raise ValueError('Exact whole land matrix required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for n,p in profiles()[group].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned land source/witness '+n)
class Board(Ledger):
 def build(self):
  self.resource=3 if self.csvid==2981 else 1 if self.csvid==7574 else 0
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
 def resource_state(self):
  self.observe('source','in_play',1);self.observe('source','tapped',self.tapped['source'])
  if self.csvid in (7574,15176):self.emit('assert_counter','source',prop='charge' if self.csvid==7574 else 'storage',value=self.resource)
 def run(self):
  p,c=self.owner,self.csvid;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  self.emit('play_land','source',value=1);self.move('source','battlefield');self.tapped['source']=0;self.emit('bind_permanent','source',player=p,value=c,index=-1);self.emit('assert_stack',value=0);self.resource_state();self.done()
  if c!=15176:self.emit('choose_color',player=p,value=4)
  elif p==1:self.emit('choose_dialog',player=p,value=0)
  self.emit('activate','source',value=1);self.tapped['source']=1;self.wallet[p][0 if c==15176 else 4]+=1
  if c in (2981,7574):self.resource-=1
  self.emit('assert_stack',value=0);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed');self.settle();self.resource_state();self.done()
def operations(raw):
 for s in raw:
  if s[0]=='assert_counter':yield dict(op=s[0],ref=s[1],counter_kind=s[3],value=s[5])
  else:yield from inherited_operations([s])
def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  k,p=v.rsplit('_',1);b=Board(c,name,k,int(p),rows,oracle);b.run()
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=['Real legal-main land play from its owner hand with empty wallets. Entry charge/storage counters where observable, native color choice and immediate mana activation, exact produced mana, tap state, owner zones and ordered libraries are independent.'],untested_components=['Transport pilot only. Mining has no direct existing counter alias: genuine three-use mana production and sacrifice will be required. Tendo colored-vs-colorless resource consumption, Mage-Ring storage/cost/modes and Paradise actual next-untap return remain required before enrollment. No synthetic counters or fake untaps.'])))
 return out


_PilotBoard=Board
def variants(s):return [f'{k}_{p}' for k in MODES+(('store_exact_one','store_with_reserve') if s['csvid']==15176 else ()) for p in (0,1)]
class StorageBoard(_PilotBoard):
 def run(self):
  p=self.owner;amount=1 if self.mode=='store_exact_one' else 2;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done();self.emit('play_land','source',value=1);self.move('source','battlefield');self.tapped['source']=0;self.emit('bind_permanent','source',player=p,value=self.csvid,index=-1);self.resource_state();self.done()
  self.wallet[p]=[amount,0,0,0,0,0];self.fund(p,self.wallet[p]);self.mana('assert_mana',p,self.wallet[p]);self.emit('choose_activation_mode','source',player=p,prop='Add a counter',color=0,value=1);self.emit('activate','source',value=1);self.emit('require_activation_mode',value=1);self.tapped['source']=1;self.wallet[p][0]-=1;self.stack=1;self.emit('assert_stack',value=1);self.mana('assert_mana',p,self.wallet[p]);self.resource_state();self.settle();self.resource=1;self.resource_state();self.done()
def Board(c,name,mode,owner,rows,oracle):return (StorageBoard if mode in ('store_exact_one','store_with_reserve') else _PilotBoard)(c,name,mode,owner,rows,oracle)
_Ops=operations
def operations(raw):
 for s in raw:
  if s[0]=='choose_activation_mode':yield dict(op=s[0],ref=s[1],player=s[4],mode_label=s[3],fallback_color=s[8],allow_auto_nonmana=bool(s[5]))
  elif s[0]=='require_activation_mode':yield dict(op=s[0],value=s[5])
  else:yield from _Ops([s])
_Expand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_Expand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if row['_recipe']['variant'].startswith('store_'):
   row['_recipe']['covered_clauses']=['Real main-phase land play and its0 storage counters. Exact source-bound Add a counter mode is requested with the Oracle-correct1 mana, or a deliberately extra second mana held in reserve. The expected committed mode pays exactly1 and taps, creates a pending nonmana ability, then adds exactly1 storage counter on resolution. Fatal mode guard stops an unavailable-mode bug before unexecuted fee/counter tails are claimed.']
   row['_recipe']['untested_components']=['Actual storage pilot pending. Native source currently checks availability against2 but charges1; correct Oracle expectation remains1. No arbitrary fallback mana preference or unoffered input is Known.']
 return out


_BaseBoard=Board
COMMON=('entry','wrong_turn_land','second_land_denied','removed','bounce_replay','tax','no_use_untap','tapped_denied')
COLORS=('black','blue','green','white')
EXTRA={2981:('deplete','bounce_after_two')+COLORS,7574:('colorless_preserves','colorless_then_colored','depleted_fallback')+COLORS,2801:('return_next_untap','bounce_used_replay')+COLORS,15176:('accumulate_three','remove_partial','remove_zero','colorless_preserves_storage','zero_no_counter')}
def variants(s):
 old=MODES+(('store_exact_one','store_with_reserve') if s['csvid']==15176 else ())
 return [f'{k}_{p}' for k in old+COMMON+EXTRA[s['csvid']] for p in (0,1)]
class ExpandedBoard(_PilotBoard):
 def build(self):
  super().build();c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.return_due=False
  if k=='second_land_denied':self.add('second','Forest',p,'hand')
  if k=='removed':self.add('answer','Stone Rain',q,'hand')
  if k in ('bounce_replay','bounce_after_two','bounce_used_replay'):self.add('answer','Boomerang',p,'hand')
  if k=='tax':self.add('taxer','Suppression Field',p,'hand')
  if k in ('deplete','return_next_untap','return_and_replay','bounce_used_replay','depleted_fallback','colorless_then_colored','bounce_after_two'):
   for i in range(5 if k=='bounce_after_two' else 3 if k=='deplete' else 1):self.add(f'spender{i}','Shock',p,'hand')
  if k in ('colorless_then_colored','depleted_fallback','remove_partial'):self.add('generic1','Expedition Map',p,'hand')
  if k=='remove_partial':self.add('generic2','Mind Stone',p,'hand')
  if k=='accumulate_three':self.add('generic3','Darksteel Ingot',p,'hand')
 def resource_state(self):
  if self.objects['source']['zone']=='battlefield':super().resource_state()
 def opening(self):
  self.current=self.owner;self.emit('turn',player=self.current);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
 def entry(self):
  p,c=self.owner,self.csvid;self.emit('play_land','source',value=1);self.move('source','battlefield');self.tapped['source']=0;self.resource=3 if c==2981 else 1 if c==7574 else 0;self.return_due=False;self.emit('bind_permanent','source',player=p,value=c,index=-1);self.emit('assert_stack',value=0);self.resource_state();self.done()
 def next_turn(self):
  self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current);self.wallet=[list(ZERO),list(ZERO)]
  if self.csvid==2801 and self.return_due and self.current==self.owner and self.objects['source']['zone']=='battlefield':self.move('source','hand');self.return_due=False
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=0
  self.resource_state();self.done()
 def own_next(self):self.next_turn();self.next_turn()
 def mana(self,op,seat,values=ZERO):return super().mana(op,seat,values)
 def produce(self,color):
  p,c=self.owner,self.csvid
  if c==15176:
   if p==1:self.emit('choose_dialog',player=p,value=0)
  elif c!=7574 or self.resource>0:self.emit('choose_color',player=p,value=color)
  self.emit('activate','source',value=1);self.emit('assert_stack',value=0);self.tapped['source']=1;self.wallet[p][color]+=1
  if c==2981:
   self.resource-=1
   if self.resource==0:self.move('source','graveyard')
  if c==7574 and color!=0:self.resource-=1
  if c==2801:self.return_due=True
  self.settle();self.resource_state();self.done()
 def spend(self,r):
  p=self.owner;fee=cost_from_oracle(self.oracle[self.objects[r]['name']]);self.mana('assert_mana',p,self.wallet[p]);assert all(a>=b for a,b in zip(self.wallet[p],fee))
  if self.objects[r]['name']=='Shock':self.emit('choose_player',player=p,value=self.foe)
  self.emit('cast',r,value=1);self.move(r,'stack');self.wallet[p]=[a-b for a,b in zip(self.wallet[p],fee)];self.stack=1;self.emit('require_card',r,prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',p,self.wallet[p]);self.settle()
  if self.objects[r]['name']=='Shock':self.move(r,'graveyard');self.life[self.foe]-=2
  else:self.move(r,'battlefield');self.tapped[r]=0
  self.resource_state();self.done()
 def store(self):
  p=self.owner;self.wallet[p]=[1,0,0,0,0,0];self.fund(p,self.wallet[p]);self.emit('choose_activation_mode','source',player=p,prop='Add a counter',color=0,value=1);self.emit('activate','source',value=1);self.emit('require_activation_mode',value=1);self.wallet[p]=list(ZERO);self.tapped['source']=1;self.emit('assert_stack',value=1);self.resource_state();self.mana('assert_mana',p);self.settle();self.resource+=1;self.resource_state();self.done()
 def remove(self,n):
  p=self.owner;self.emit('choose_activation_mode','source',player=p,prop='Remove X and produce X',color=0,value=0);self.emit('choose_number',player=p,value=n);self.emit('activate','source',value=1);self.emit('require_activation_mode',value=1);self.resource-=n;self.wallet[p][0]+=n;self.tapped['source']=1;self.emit('assert_stack',value=0);self.settle();self.resource_state();self.done()
 def bounce(self):
  self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard');self.move('source','hand');self.return_due=False;self.emit('bind_hand','source',player=self.owner,value=self.csvid,index=-1);self.done()
 def replay(self):
  self.own_next();self.emit('bind_hand','source',player=self.owner,value=self.csvid,index=-1);self.entry()
 def run(self):
  p,c,k=self.owner,self.csvid,self.mode;self.opening()
  if k=='wrong_turn_land':self.current=self.foe;self.emit('turn',player=self.foe);self.emit('play_land','source',value=0);self.emit('require_card','source',prop='in_hand',value=1);self.done();return
  self.entry()
  if k=='entry':return
  if k=='second_land_denied':self.emit('play_land','second',value=0);self.emit('require_card','second',prop='in_hand',value=1);self.done();return
  if k=='removed':self.next_turn();self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard');self.move('source','graveyard');self.done();return
  if k=='bounce_replay':self.bounce();self.emit('play_land','source',value=0);self.done();self.replay();return
  if k=='no_use_untap':self.own_next();return
  if k=='tax':self.cast_paid('taxer');self.settle();self.move('taxer','battlefield');self.tapped['taxer']=0;self.done()
  if k in ('accumulate_three','remove_partial','remove_zero','colorless_preserves_storage'):
   count=3 if k in ('accumulate_three','remove_partial') else 1
   for i in range(count):
    if i:self.own_next()
    self.store()
   self.own_next()
   if k=='colorless_preserves_storage':
    self.emit('choose_activation_mode','source',player=p,prop='Produce mana',color=0,value=0);self.emit('activate','source',value=1);self.emit('require_activation_mode',value=1);self.wallet[p][0]+=1;self.tapped['source']=1;self.emit('assert_stack',value=0);self.settle();self.resource_state();self.done();return
   self.remove(0 if k=='remove_zero' else 1 if k=='remove_partial' else 3)
   if k=='accumulate_three':self.spend('generic3')
   if k=='remove_partial':self.spend('generic1');self.own_next();self.remove(2);self.spend('generic2')
   return
  if k=='zero_no_counter':self.remove(0);return
  if k in ('deplete','bounce_after_two'):
   for i in range(2 if k=='bounce_after_two' else 3):
    if i:self.own_next()
    self.produce(4);self.spend(f'spender{i}')
   if k=='bounce_after_two':
    self.bounce();self.replay()
    for i in range(3):
     if i:self.own_next()
     self.produce(4);self.spend(f'spender{i+2}')
   return
  if k=='colorless_preserves':self.produce(0);return
  if k=='colorless_then_colored':self.produce(0);self.spend('generic1');self.own_next();self.produce(4);self.spend('spender0');return
  if k=='depleted_fallback':self.produce(4);self.spend('spender0');self.own_next();self.produce(0);self.spend('generic1');return
  self.produce({'black':1,'blue':2,'green':3,'white':5}.get(k,0 if c==15176 else 4))
  if k=='tapped_denied':self.emit('activate','source',value=0);self.resource_state();self.done();return
  if k in ('return_next_untap','return_and_replay','bounce_used_replay'):
   self.spend('spender0')
   if k=='bounce_used_replay':self.bounce();self.replay();self.own_next();return
   self.own_next()
   if k=='return_and_replay':self.emit('bind_hand','source',player=p,value=c,index=-1);self.entry()
def Board(c,name,mode,owner,rows,oracle):
 return (_BaseBoard(c,name,mode,owner,rows,oracle) if mode in ('play_mana','store_exact_one','store_with_reserve') else ExpandedBoard(c,name,mode,owner,rows,oracle))
_MatrixExpand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_MatrixExpand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if row['_recipe']['variant'].rsplit('_',1)[0] in COMMON+EXTRA[c]:
   row['_recipe']['covered_clauses']=['Real legal land plays, same-turn/wrong-turn denials, paid removal and bounce/replay. All five colored outputs, Gemstone actual3 uses/sacrifice and replenished replay, Tendo colorless preservation/colored consumption/depleted C fallback, Paradise real next own untap return/no-use and object-reset contrasts. Real1-mana storage accumulates counters before exact chosen removal0/1/2/3, immediate mana and genuine spending on artifact spells. Source-bound named modes retain correct zero-removal legality. Suppression Field must not tax mana abilities. Exact wallets, all owner zones and ordered libraries, tap and observable charge/storage counters remain independent.']
   row['_recipe']['untested_components']=['Matrix pending runtime. Mining has no direct alias; exact real3-use exhaustion/sacrifice observes its operational count. Fatal named-mode guard stops a zero-count admission bug before unexecuted tails. Source control transfer and layered counter/mana multipliers remain follow-up. No harness/input errors may be Known.']
 return out
