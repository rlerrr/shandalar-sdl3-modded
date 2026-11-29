"""Whole pinned life-gain riders with real paid source and event spells."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle
FAMILY='life_gain_event_receipts';PREFIX='LifeGainEventReceiptsRecipe';SEED=9040
PROFILE=Path(__file__).parent/'data/life_gain_event_receipts_wave9_profiles.json'
IDS={6842:'amount_counter',15279:'event_counter',15355:'flying',15372:'pump',15384:'deathtouch',15571:'opponent_loss'}
MODES=('gain_four','opponent_gain','two_events','no_gain','gain_prevented','source_removed','expiry')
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
  p,q,k=self.owner,self.foe,self.mode
  self.add('gain','Sacred Nectar',q if k=='opponent_gain' else p,'hand')
  if k=='two_events':self.add('gain2','Sacred Nectar',p,'hand')
  if k=='gain_prevented':self.add('denial','Everlasting Torment',p,'hand')
  if k=='source_removed':self.add('kill','Murder',p,'hand')
  if k=='no_gain':self.add('loss','Shock',p,'hand')
  self.add('sibling','Grizzly Bears',p,'battlefield');self.add('foreign','Hill Giant',q,'battlefield')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def cost(self,r):
  if r=='denial':
   assert self.oracle['Everlasting Torment']['mana_cost']=='{2}{B/R}';return cost_from_oracle(dict(mana_cost='{2}{R}'))
  return cost_from_oracle(self.oracle[self.objects[r]['name']])
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
 def next_turn(self):
  self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current)
 def stats(self,counters=0,pump=0):
  if self.objects['source']['zone']=='battlefield':
   self.observe('source','power',int(self.oracle[self.name]['power'])+counters+pump);self.observe('source','toughness',int(self.oracle[self.name]['toughness'])+counters+pump);self.emit('assert_counter','source',prop='plus1',value=counters)
  for r,p,t in (('sibling',2,2),('foreign',3,3)):
   self.observe(r,'power',p);self.observe(r,'toughness',t);self.emit('assert_counter',r,prop='plus1',value=0)
 def paid(self,r,*,target=None,player_target=None):
  self.cast_paid(r,targets=(target,) if target else (),player_target=player_target);self.settle();self.move(r,'graveyard')
 def gain(self,r):
  p=self.objects[r]['player'];self.paid(r)
  if self.mode!='gain_prevented':
   self.life[p]+=4
   if p==self.owner and self.objects['source']['zone']=='battlefield' and IDS[self.csvid]=='opponent_loss':self.life[self.foe]-=1
 def run(self):
  p,q,k=self.owner,self.foe,self.mode;self.current=p;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  self.cast_paid('source');self.settle();self.move('source','battlefield');self.tapped['source']=0;self.stats();self.done()
  if k=='opponent_gain':self.next_turn()
  if k=='gain_prevented':self.paid('denial');self.move('denial','battlefield');self.tapped['denial']=0;self.done()
  if k=='source_removed':self.paid('kill',target='source');self.move('source','graveyard');self.done()
  if k=='no_gain':self.paid('loss',player_target=p);self.life[p]-=2;self.stats();self.done();return
  self.gain('gain');live=k not in ('opponent_gain','gain_prevented','source_removed');count=4 if IDS[self.csvid]=='amount_counter' else int(IDS[self.csvid]=='event_counter');count*=int(live);pump=int(live and IDS[self.csvid]=='pump');self.stats(count,pump);self.done()
  if k=='two_events':
   self.gain('gain2');self.stats(count*2,pump*2);self.done()
  if k=='expiry':
   self.next_turn();self.stats(count,0);self.done()
def operations(raw):
 for s in raw:
  if s[0]=='assert_counter':yield dict(op=s[0],ref=s[1],counter_kind=s[3],value=s[5])
  else:yield from inherited_operations([s])
def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  k,p=v.rsplit('_',1);b=Board(c,name,k,int(p),rows,oracle);b.run()
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=['Real paid source and Sacred Nectar gain4 events compare per-event and amount-scaled counters, opponent drain and pump; opponent gain, real damage/life-loss non-event, actual prevention, source removal, repeated gains and real turn expiry. Exact source/witness P/T and counters, life, fees, all physical owner zones and ordered libraries are independent.'],untested_components=['Pilot only until actual runtime. Flying/deathtouch behavioral combat and static keyword observations remain required before final coverage; no direct ability-bit observer exists. Trigger response/removal before trigger resolution and gain amounts other than4 remain follow-up.'])))
 return out


_EventBoard=Board
EXTRA={15355:('granted_flying','expired_flying'),15372:('printed_flying','printed_deathtouch'),15384:('granted_deathtouch','expired_deathtouch'),15571:('printed_flying',)}
def variants(s):return [f'{k}_{p}' for k in MODES+EXTRA.get(s['csvid'],()) for p in (0,1)]
class CombatBoard(_EventBoard):
 def build(self):
  super().build();self.add('blocker','Giant Spider' if 'deathtouch' in self.mode else 'Grizzly Bears',self.foe,'battlefield')
 def run(self):
  p,q,k=self.owner,self.foe,self.mode;self.current=p;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  self.cast_paid('source');self.settle();self.move('source','battlefield');self.tapped['source']=0;self.stats();self.done()
  self.next_turn();self.next_turn();self.emit('assert_card','source',prop='sick',value=0);self.done()
  if k.startswith(('granted_','expired_')):
   self.gain('gain');self.done()
  if k.startswith('expired_'):self.next_turn();self.next_turn();self.done()
  legal='deathtouch' in k or k=='expired_flying'
  self.emit('begin_attackers');self.emit('attack','source',value=1);self.tapped['source']=1;self.emit('finish_attackers');self.emit('begin_blockers');self.emit('block','blocker','source',value=int(legal));self.emit('advance_combat');self.observe('source','blocked',int(legal));self.emit('combat_damage');self.emit('resolve');self.emit('end_combat');self.emit('refresh')
  if legal:
   if k=='printed_deathtouch':self.move('source','graveyard');self.move('blocker','graveyard')
   else:
    if k in ('granted_deathtouch','expired_flying'):self.move('blocker','graveyard')
    else:self.observe('blocker','damage',2)
    self.observe('source','damage',2);self.stats()
  else:self.life[q]-=int(self.oracle[self.name]['power']);self.observe('blocker','damage',0);self.observe('source','damage',0);self.stats()
  self.done()
def Board(c,name,mode,owner,rows,oracle):return (CombatBoard if mode in EXTRA.get(c,()) else _EventBoard)(c,name,mode,owner,rows,oracle)
_EventExpand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_EventExpand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if row['_recipe']['variant'].rsplit('_',1)[0] in EXTRA.get(c,()):
   row['_recipe']['covered_clauses']=['Real paid source matures through two actual turns. Printed flying or actual4-life gain grants flying and denies a ground Bear block, then real unblocked combat damage observes source power. A real later turn removes granted flying, permitting the ground block. Printed or gained deathtouch kills a real reach Giant Spider through actual combat damage; a later turn removes granted deathtouch and the Spider survives2 damage. Source/witness survival, exact owner graves and payments, life and libraries remain independent.']
   row['_recipe']['untested_components']=['Actual combat pilot pending runtime. No raw ability bits or synthetic damage/turn/counter history. Source-control transfer and trigger-response windows remain follow-up.']
 return out
