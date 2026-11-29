"""Whole pinned life-gain riders with real paid source and event spells."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle
FAMILY='life_gain_optional_payments';PREFIX='LifeGainOptionalPaymentsRecipe';SEED=9042
PROFILE=Path(__file__).parent/'data/life_gain_optional_payments_wave9_profiles.json'
IDS={15432:'counter_one',9941:'counter_amount',7947:'damage',6995:'draw_x'}
MODES=('gain_four',)
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,printed_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),effect=IDS[c],printed_keywords=o['keywords'])
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in IDS or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole life-gain creature required')
 return parameters(o,c)
def variants(s):return [f'{k}_{p}' for k in MODES for p in (0,1)]
def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or d.get('variants')!=variants(s):raise ValueError('Exact whole life-gain matrix required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for n,p in profiles()[group].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned life-gain source/witness '+n)
class Board(Ledger):
 def build(self):
  p,q=self.owner,self.foe;self.add('gain','Sacred Nectar',p,'hand');self.add('target','Grizzly Bears',p,'battlefield');self.add('foreign','Hill Giant',q,'battlefield')
  for seat,names in ((0,('Island','Plains','Swamp','Forest')),(1,('Forest','Mountain','Island','Plains'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def cost(self,r):return cost_from_oracle(self.oracle[self.objects[r]['name']])
 def fee(self):return cost_from_oracle(dict(mana_cost='{W}' if self.csvid==15432 else '{1}{W}' if self.csvid==9941 else '{2}'))
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
 def run(self):
  p=self.owner;c=self.csvid;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  self.cast_paid('source');self.settle();self.move('source','battlefield');self.tapped['source']=0;self.done()
  fee=self.fee();pool=[a+b for a,b in zip(self.cost('gain'),fee)];self.fund(p,pool);self.emit('cast','gain',value=1);self.move('gain','stack');self.wallet[p]=list(fee);self.stack=1;self.emit('require_card','gain',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',p,fee);self.emit('assert_choices_consumed')
  if c==15432:
   if p==0:self.emit('choose_trigger_source','source',player=p)
  else:self.emit('choose_dialog',player=p,value=0)
  if c==6995:self.emit('choose_x',player=p,value=2)
  else:self.emit('choose_target','foreign' if c==7947 else 'target',player=p)
  self.settle();self.move('gain','graveyard');self.wallet[p]=list(ZERO);self.life[p]+=4
  if c==6995:self.draw(p,2)
  amount=4 if c==9941 else 1 if c==15432 else 0
  self.emit('assert_counter','target',prop='plus1',value=amount);self.observe('target','power',2+amount);self.observe('target','toughness',2+amount);self.observe('foreign','damage',2 if c==7947 else 0);self.done()
def operations(raw):
 for s in raw:
  if s[0]=='assert_counter':yield dict(op=s[0],ref=s[1],counter_kind=s[3],value=s[5])
  else:yield from inherited_operations([s])
def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  k,p=v.rsplit('_',1);b=Board(c,name,k,int(p),rows,oracle);b.run()
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=['Actual paid source and Sacred Nectar reserve the exact optional fee. The real optional trigger pays W for1 counter,1W for4 counters,2 for2 damage, or2 for X2 cards after4 life gained. Exact physical card zones, libraries, life, fees, counters/P/T and damage are independent.'],untested_components=['Transport pilot only. Optional input ordering, both actors, decline, no funds, event/control contrasts, target legality and X bounds must qualify before enrollment. No harness error may be Known.'])))
 return out


_PilotBoard=Board
MODES=('gain_four','decline','unfunded','opponent_gain','no_gain','source_removed','two_events','expiry')
def variants(s):return [f'{k}_{p}' for k in MODES+(('x_zero','x_maximum') if s['csvid']==6995 else ()) for p in (0,1)]
class ExpandedBoard(_PilotBoard):
 def build(self):
  super().build();self.total=0;self.hit=0
  if self.mode=='opponent_gain':
   self.objects['gain']['player']=self.foe;self.owners['gain']=self.foe
   self.setup=[(r,self.foe if r=='gain' else p,z,c,f) for r,p,z,c,f in self.setup]
  if self.mode=='two_events':self.add('gain2','Sacred Nectar',self.owner,'hand')
  if self.mode=='no_gain':self.add('loss','Shock',self.owner,'hand')
  if self.mode=='source_removed':self.add('kill','Murder' if self.csvid==15432 else 'Disenchant',self.owner,'hand')
 def next_turn(self):
  self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current);self.hit=0
 def effects(self):
  self.emit('assert_counter','target',prop='plus1',value=self.total);self.observe('target','power',2+self.total);self.observe('target','toughness',2+self.total)
  if self.objects['foreign']['zone']=='battlefield':self.observe('foreign','damage',self.hit)
  else:self.observe('foreign','in_play',0)
 def paid_spell(self,r,*,target=None,player_target=None):
  self.cast_paid(r,targets=(target,) if target else (),player_target=player_target);self.settle();self.move(r,'graveyard')
 def gain_once(self,r):
  p=self.objects[r]['player'];c=self.csvid;k=self.mode;live=p==self.owner and self.objects['source']['zone']=='battlefield';offered=live and k!='unfunded';reserve=self.fee() if offered else list(ZERO)
  if c==6995 and k=='x_maximum':reserve=cost_from_oracle(dict(mana_cost='{4}'))
  pool=[a+b for a,b in zip(self.cost(r),reserve)];self.fund(p,pool);self.emit('cast',r,value=1);self.move(r,'stack');self.wallet[p]=list(reserve);self.stack=1;self.emit('require_card',r,prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',p,reserve);self.emit('assert_choices_consumed')
  decline=k=='decline';x=0 if k=='x_zero' else 4 if k=='x_maximum' else 2
  if offered:
   if c==15432:
    if decline:
     if p==1:self.emit('choose_cancel_target',player=p)
    else:
     if p==0:self.emit('choose_trigger_source','source',player=p)
     self.emit('choose_target','target',player=p)
   else:
    self.emit('choose_dialog',player=p,value=1 if decline else 0)
    if not decline:
     if c==6995:self.emit('choose_x',player=p,value=x)
     else:self.emit('choose_target','foreign' if c==7947 else 'target',player=p)
  self.settle();self.move(r,'graveyard');self.life[p]+=4
  if offered and not decline:
   self.wallet[p]=list(reserve) if c==6995 and x==0 else list(ZERO)
   if c==6995:self.draw(p,x)
   elif c in (15432,9941):self.total+=1 if c==15432 else 4
   else:
    self.hit+=2
    if self.hit>=3:self.move('foreign','graveyard')
  self.effects();self.done()
 def run(self):
  p=self.owner;k=self.mode;self.current=p;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done();self.cast_paid('source');self.settle();self.move('source','battlefield');self.tapped['source']=0;self.effects();self.done()
  if k=='opponent_gain':self.next_turn()
  if k=='source_removed':self.paid_spell('kill',target='source');self.move('source','graveyard');self.done()
  if k=='no_gain':self.paid_spell('loss',player_target=p);self.life[p]-=2;self.effects();self.done();return
  self.gain_once('gain')
  if k=='two_events':self.gain_once('gain2')
  if k=='expiry':self.next_turn();self.effects();self.done()
def Board(c,name,mode,owner,rows,oracle):return (_PilotBoard if mode=='gain_four' else ExpandedBoard)(c,name,mode,owner,rows,oracle)
_Expanded=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_Expanded(name,c,d,s,selected,rows,oracle)
 for row in out:
  if not row['_recipe']['variant'].startswith('gain_four_'):
   row['_recipe']['covered_clauses']=['Fully paid real source and gain events; optional fee is reserved before committed Sacred Nectar casting. Funded decline, no funds, opponent gain, real damage/life-loss non-event, real source removal, repeated paid events and actual turn expiry contrast the trigger. Serene human optional trigger uses its bound source selector, AI decline uses the actual cancellable picker. Well observes X0/unspent reserve, X2 and the exact gain4/X4 maximum with real ordered draws. Permanent counters,2-damage and lethal repeat, library/owner zones, all mana and life are independently checked.']
   row['_recipe']['untested_components']=['Matrix pending actual runtime. Foreign creature targets on the native AI-limited Cradle path, broader Searing target types and late target loss remain follow-up observation boundaries. No unoffered inputs or illegal X values are Known.']
 return out
