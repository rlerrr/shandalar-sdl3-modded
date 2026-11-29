"""Whole pinned life-gain riders with real paid source and event spells."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle
FAMILY='finite_counter_resource_activations';PREFIX='FiniteCounterResourceActivationsRecipe';SEED=9042
PROFILE=Path(__file__).parent/'data/finite_counter_resource_activations_wave9_profiles.json'
IDS={9609:'minus1_mana',11317:'charge_life',11392:'charge_tap',11528:'charge_mana'}
MODES=('paid_activate',)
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
  self.add('target','Hill Giant',self.foe,'battlefield');self.remaining=2 if self.csvid in (9609,11317) else 3
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def cost(self,r):
  if r=='source' and self.csvid==9609:
   assert self.oracle[self.name]['mana_cost']=='{4}{R/G}{R/G}';return cost_from_oracle(dict(mana_cost='{4}{R}{R}'))
  return cost_from_oracle(self.oracle[self.objects[r]['name']])
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
 def source_state(self):
  self.observe('source','in_play',1);self.observe('source','tapped',self.tapped['source']);self.emit('assert_counter','source',prop='minus1' if self.csvid==9609 else 'charge',value=self.remaining)
  if self.csvid==9609:self.observe('source','power',6-self.remaining);self.observe('source','toughness',4-self.remaining)
 def next_turn(self):
  self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current)
  for r,o in self.objects.items():
   if o['player']==self.current and o['zone']=='battlefield':self.tapped[r]=0
 def run(self):
  p=self.owner;c=self.csvid;self.current=p;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  self.cast_paid('source');self.settle();self.move('source','battlefield');self.tapped['source']=int(c==11528);self.source_state();self.done()
  if c==11528:self.next_turn();self.next_turn();self.source_state();self.done()
  if c in (9609,11528):self.emit('choose_color',player=p,value=4)
  elif c==11317:self.emit('choose_player',player=p,value=self.foe)
  else:self.emit('choose_target','target',player=p)
  self.emit('activate','source',value=1);self.remaining-=1;self.tapped['source']=int(c!=9609);self.stack=int(c in (11317,11392));self.emit('assert_stack',value=self.stack);self.source_state();self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
  if c in (9609,11528):self.wallet[p][4]+=1
  self.settle()
  if c==11317:self.life[self.foe]-=2
  if c==11392:self.tapped['target']=1
  self.observe('target','tapped',self.tapped['target']);self.observe('target','damage',0);self.source_state();self.done()
def operations(raw):
 for s in raw:
  if s[0]=='assert_counter':yield dict(op=s[0],ref=s[1],counter_kind=s[3],value=s[5])
  else:yield from inherited_operations([s])
def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  k,p=v.rsplit('_',1);b=Board(c,name,k,int(p),rows,oracle);b.run()
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=['Actual paid source enters with the Oracle counters and Sphere enters tapped. Sphere reaches a real later untap. Real activation consumes one counter and pays the tap cost where present. Mana abilities resolve immediately, including fresh untapped Morselhoarder without a tap cost; targeted abilities create a real stack item before player life loss or creature tap. Exact mana, source/witness counters/P-T/tapped state, owner zones, libraries and choices are independent.'],untested_components=['Transport pilot only; color choices, both seats, depletion, denied activation, countered/removed source and target legality must qualify before enrollment. No engine state is manufactured.'])))
 return out


_PilotBoard=Board
COMMON=('entry','insufficient_cast','countered','removed','deplete','bounce_replay','tax')
EXTRA={9609:('black','blue','green','white','tapped_combat'),11528:('black','blue','green','white','tapped_denied'),11317:('own_player','shroud_response','loss_through_prevention','tapped_denied'),11392:('artifact_target','own_target','self_target','already_tapped','probe_shroud','probe_land','probe_enchantment','target_lost','tapped_denied')}
EXTRA[11317]+=('ability_countered',)
EXTRA[11392]+=('ability_countered',)
def variants(s):return [f'{k}_{p}' for k in ('paid_activate',)+COMMON+EXTRA[s['csvid']] for p in (0,1)]
class ExpandedBoard(_PilotBoard):
 def build(self):
  super().build();c,k,p,q=self.csvid,self.mode,self.owner,self.foe
  if k=='countered':self.add('counter','Counterspell',q,'hand')
  if k=='ability_countered':self.add('ability_counter','Voidslime',q,'hand')
  if k=='removed':self.add('answer','Murder' if c==9609 else 'Naturalize',p,'hand')
  if k=='bounce_replay':self.add('answer','Unsummon' if c==9609 else 'Boomerang',p,'hand')
  if k=='deplete' and c in (9609,11528):
   for i in range(self.remaining):self.add(f'spender{i}','Shock',p,'hand')
  if k=='tapped_combat':self.add('spender0','Shock',p,'hand')
  if k=='shroud_response':self.add('answer','Gilded Light',q,'hand')
  if k=='loss_through_prevention':self.add('answer','Safe Passage',q,'hand')
  if k=='target_lost':self.add('answer','Unsummon',q,'hand')
  if k=='artifact_target':self.add('artifact','Spellbook',q,'battlefield')
  if k=='own_target':self.add('friendly','Hill Giant',p,'battlefield')
  if k=='already_tapped':self.tapped['target']=1
  if k.startswith('probe_'):self.add('illegal',{'probe_shroud':'Blastoderm','probe_land':'Forest','probe_enchantment':'Fervor'}[k],q,'battlefield')
  if k=='tax':self.add('taxer','Suppression Field',p,'hand')
 def source_entry(self):
  self.cast_paid('source');self.settle();self.move('source','battlefield');self.tapped['source']=int(self.csvid==11528);self.remaining=2 if self.csvid in (9609,11317) else 3;self.source_state();self.done()
 def ready(self):
  if self.tapped['source']:self.next_turn();self.next_turn();self.source_state();self.done()
 def activate_one(self,color=4):
  p,c,k=self.owner,self.csvid,self.mode
  fee=2 if k=='tax' and c in (11317,11392) else 0
  if fee:self.wallet[p]=[fee,0,0,0,0,0];self.fund(p,self.wallet[p])
  target='artifact' if k=='artifact_target' else 'friendly' if k=='own_target' else 'source' if k=='self_target' else 'target'
  if c in (9609,11528):self.emit('choose_color',player=p,value=color)
  elif c==11317:self.emit('choose_player',player=p,value=p if k=='own_player' else self.foe)
  else:self.emit('choose_target',target,player=p)
  self.emit('activate','source',value=1);self.remaining-=1
  if c!=9609:self.tapped['source']=1
  self.stack=int(c in (11317,11392));self.emit('assert_stack',value=self.stack);self.source_state();self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
  if fee:self.wallet[p]=list(ZERO)
  if c in (9609,11528):self.wallet[p][color]+=1
  if k in ('shroud_response','loss_through_prevention','target_lost'):
   self.cast_paid('answer',targets=('target',) if k=='target_lost' else ());self.settle();self.move('answer','graveyard')
   if k=='target_lost':
    self.move('target','hand');self.emit('bind_hand','target',player=self.foe,value=self.rows['Hill Giant']['csvid'],index=-1)
  elif k=='ability_countered':
   self.cast_paid('ability_counter');self.settle();self.move('ability_counter','graveyard')
  else:self.settle()
  if c==11317 and k not in ('shroud_response','ability_countered'):self.life[p if k=='own_player' else self.foe]-=2
  if c==11392 and k not in ('target_lost','ability_countered'):self.tapped[target]=1
  self.source_state()
  if c==11392:self.observe(target,'in_hand',1) if k=='target_lost' else self.observe(target,'tapped',int(k!='ability_countered'))
  self.done()
 def spend_red(self,i):
  p=self.owner;r=f'spender{i}';self.mana('assert_mana',p,[0,0,0,0,1,0]);self.emit('choose_player',player=p,value=self.foe);self.emit('cast',r,value=1);self.move(r,'stack');self.wallet[p]=list(ZERO);self.stack=1;self.emit('require_card',r,prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.settle();self.move(r,'graveyard');self.life[self.foe]-=2;self.source_state();self.done()
 def denied(self):
  self.emit('activate','source',value=0);self.emit('assert_stack',value=0);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed');self.source_state();self.done()
 def run(self):
  p,c,k=self.owner,self.csvid,self.mode;self.current=p;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if k=='insufficient_cast':
   fee=self.cost('source');fee[0]-=1;self.fund(p,fee);self.wallet[p]=fee;self.emit('cast','source',value=0);self.emit('require_card','source',prop='in_hand',value=1);self.done();return
  if k=='countered':
   self.cast_paid('source');self.cast_paid('counter',response=True);self.settle(response=True);self.move('source','graveyard');self.move('counter','graveyard');self.done();return
  self.source_entry()
  if k=='entry':
   if c==11528:self.denied()
   return
  if k=='removed':
   self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard');self.move('source','graveyard');self.done();return
  if k=='bounce_replay':
   self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard');self.move('source','hand');self.emit('bind_hand','source',player=p,value=c,index=-1);self.done();self.source_entry();return
  if k=='tapped_denied' and c==11528:self.denied();return
  self.ready()
  if k=='tax':
   self.cast_paid('taxer');self.settle();self.move('taxer','battlefield');self.tapped['taxer']=0;self.done()
  if k.startswith('probe_'):
   self.emit('probe_activation_target','source','illegal',value=0,index=-1);self.source_state();self.done()
  if k=='tapped_combat':
   self.next_turn();self.next_turn();self.emit('begin_attackers');self.emit('attack','source',value=1);self.tapped['source']=1;self.emit('finish_attackers');self.activate_one();self.spend_red(0);self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.emit('resolve');self.emit('end_combat');self.life[self.foe]-=5;self.source_state();self.done();return
  if k=='deplete':
   count=self.remaining
   for i in range(count):
    if i and c!=9609:self.ready()
    self.activate_one()
    if c in (9609,11528):self.spend_red(i)
   self.denied();return
  self.activate_one({'black':1,'blue':2,'green':3,'white':5}.get(k,4))
  if k=='tapped_denied':self.denied()
def Board(c,name,mode,owner,rows,oracle):return (_PilotBoard if mode=='paid_activate' else ExpandedBoard)(c,name,mode,owner,rows,oracle)
_MatrixExpand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_MatrixExpand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if not row['_recipe']['variant'].startswith('paid_activate_'):
   row['_recipe']['covered_clauses']=['Real paid source entry and counters, insufficient payment, source countering/removal and bounce/replay. Repeated real activations consume every counter; tap costs require real later untaps, then exhausted activation is denied. All five colors are paid/observed; produced red mana is spent by a real Shock without refunding pools. Morselhoarder works fresh and while a real tapped attacker. Suppression Field taxes only nonmana abilities. Censer targets either player, respects later shroud and loses life through damage prevention. Magnet targets artifacts, own creatures, itself and already-tapped creatures, probes printed shroud/land/enchantment illegality and observes sole-target loss. Exact independent mana, life, owner zones, ordered libraries, counter/P-T and tapped/stack receipts remain.']
   row['_recipe']['untested_components']=['Matrix pending actual runtime. Countered activated abilities, layered counter multipliers and source control/ownership transfer remain follow-up. Only actual tested paths will be enrolled; harness/input failures never Known.']
 return out
