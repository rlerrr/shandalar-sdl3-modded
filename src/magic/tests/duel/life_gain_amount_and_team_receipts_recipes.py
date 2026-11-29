"""Whole pinned life-gain riders with real paid source and event spells."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle
FAMILY='life_gain_amount_and_team_receipts';PREFIX='LifeGainAmountAndTeamReceiptsRecipe';SEED=9041
PROFILE=Path(__file__).parent/'data/life_gain_amount_and_team_receipts_wave9_profiles.json'
IDS={10463:'amount_loss',15307:'amount_loss',12167:'draw',13258:'team_counter',18917:'event_loss'}
MODES=('gain_four','opponent_gain','two_events','no_gain','gain_prevented','source_removed','expiry')
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,printed_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),effect=IDS[c],printed_keywords=o['keywords'])
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in IDS or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole life-gain creature required')
 return parameters(o,c)
def variants(s):return [f'{k}_{p}' for k in MODES+(('protected_opponent',) if IDS[s['csvid']]=='amount_loss' else ())+(('printed_combat',) if s['csvid'] in (15307,12167,13258) else ()) for p in (0,1)]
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
  p,q,k=self.owner,self.foe,self.mode;self.team=0
  if k=='protected_opponent':self.add('mask','Ivory Mask',q,'battlefield')
  self.add('gain','Sacred Nectar',q if k=='opponent_gain' else p,'hand')
  if k=='two_events':self.add('gain2','Sacred Nectar',p,'hand')
  if k=='gain_prevented':self.add('denial','Everlasting Torment',p,'hand')
  if k=='source_removed':self.add('kill','Disenchant' if self.csvid==10463 else 'Murder',p,'hand')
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
 def stats(self):
  if self.objects['source']['zone']=='battlefield' and 'Creature' in self.oracle[self.name]['type_line']:
   for stat in ('power','toughness'):self.observe('source',stat,int(self.oracle[self.name][stat])+self.team)
   self.emit('assert_counter','source',prop='plus1',value=self.team)
  self.observe('sibling','power',2+self.team);self.observe('sibling','toughness',2+self.team);self.emit('assert_counter','sibling',prop='plus1',value=self.team)
  self.observe('foreign','power',3);self.observe('foreign','toughness',3);self.emit('assert_counter','foreign',prop='plus1',value=0)
 def paid(self,r,*,target=None,player_target=None):
  self.cast_paid(r,targets=(target,) if target else (),player_target=player_target);self.settle();self.move(r,'graveyard')
 def trigger(self,amount):
  if self.objects['source']['zone']!='battlefield':return
  effect=IDS[self.csvid]
  if effect=='draw':self.draw(self.owner,1)
  elif effect=='team_counter':self.team+=1
  elif effect=='event_loss':self.life[self.foe]-=1
  elif self.mode!='protected_opponent':self.life[self.foe]-=amount
 def gain(self,r):
  p=self.objects[r]['player'];self.paid(r)
  if self.mode!='gain_prevented':
   self.life[p]+=4
   if p==self.owner:self.trigger(4)
 def run(self):
  p,q,k=self.owner,self.foe,self.mode;self.current=p;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  self.cast_paid('source');self.settle();self.move('source','battlefield');self.tapped['source']=0;self.stats();self.done()
  if k=='printed_combat':
   self.next_turn();self.next_turn();self.emit('assert_card','source',prop='sick',value=0);self.emit('begin_attackers');self.emit('attack','source',value=1);self.tapped['source']=1;self.emit('finish_attackers');self.emit('begin_blockers');self.emit('block','foreign','source',value=0);self.emit('advance_combat');self.observe('source','blocked',0);self.emit('combat_damage');self.emit('resolve');self.emit('end_combat');self.emit('refresh')
   hits=2 if self.csvid==12167 else 1;power=int(self.oracle[self.name]['power']);self.life[q]-=hits*power
   if self.csvid in (12167,13258):
    self.life[p]+=hits*power
    for _ in range(hits):self.trigger(power)
   self.stats();self.done();return
  if k=='opponent_gain':self.next_turn()
  if k=='gain_prevented':self.paid('denial');self.move('denial','battlefield');self.tapped['denial']=0;self.done()
  if k=='source_removed':self.paid('kill',target='source');self.move('source','graveyard');self.done()
  if k=='no_gain':self.paid('loss',player_target=p);self.life[p]-=2;self.stats();self.done();return
  self.gain('gain');self.stats();self.done()
  if k=='two_events':self.gain('gain2');self.stats();self.done()
  if k=='expiry':self.next_turn();self.stats();self.done()
def operations(raw):
 for s in raw:
  if s[0]=='assert_counter':yield dict(op=s[0],ref=s[1],counter_kind=s[3],value=s[5])
  else:yield from inherited_operations([s])
def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  k,p=v.rsplit('_',1);b=Board(c,name,k,int(p),rows,oracle);b.run()
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=['Real paid source,4-life gain and repeated events observe target-opponent amount loss, event loss, one-card draws or team counters. Opponent gain, actual gain prevention, real source destruction, life-loss non-event and later turns contrast activation conditions. Printed flying is exercised through a denied ground block; real lifelink and double strike feed subsequent draw/counter triggers. Printed opponent shroud must stop target-opponent life loss. Exact payments, physical source/witness zones, life, counters/P/T and ordered libraries remain independent.'],untested_components=['Actual pilot pending. Unique-target native implementation may not offer a target chooser; no unoffered input is queued. Opponent-shroud cases preserve correct Oracle target legality independently. Trigger responses and control transfer remain follow-up scope.'])))
 return out
