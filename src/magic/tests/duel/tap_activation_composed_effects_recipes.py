"""Whole pinned targeted tap activations with independent resolution timing."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle
FAMILY='tap_activation_composed_effects';PREFIX='TapActivationComposedEffectsRecipe';SEED=9144
PROFILE=Path(__file__).parent/'data/tap_activation_composed_effects_wave9_profiles.json'
IDS={1350:('Grizzly Bears','{W}','Tap target creature'),5129:('Grizzly Bears','{3}{U}','Tap a creature'),11794:('Grizzly Bears','{3}',None),8205:('Grizzly Bears','{3}',None)}
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,printed_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),activation_cost=IDS[c][1],target_witness=IDS[c][0],mode_label=IDS[c][2])
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in IDS or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole targeted-tap source required')
 return parameters(o,c)
def variants(s):return [f'tap_{p}' for p in (0,1)]
def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or d.get('variants')!=variants(s):raise ValueError('Exact whole pilot declarations required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for g in ('sources','witnesses'):
  for n,p in profiles()[g].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed exact source/witness '+n)

class Board(Ledger):
 def build(self):
  p,q,c=self.owner,self.foe,self.csvid;self.add('target','Grizzly Bears',p if c==8205 else q,'battlefield');self.counters=0
  if c==11794:self.add('scepter','Scepter of Empires',p,'battlefield');self.add('throne','Throne of Empires',p,'battlefield')
  if c==5129:self.add('carrier','Icy Manipulator',p,'battlefield')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
 def next_turn(self):
  self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current)
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=0
  self.done()
 def own_next(self):self.next_turn();self.next_turn()
 def opening(self):
  self.current=self.owner;self.emit('turn',player=self.owner);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done();self.cast_paid('source');self.settle();self.move('source','battlefield');self.tapped['source']=0;self.emit('bind_permanent','source',player=self.owner,value=self.csvid,index=-1);self.done()
  if self.csvid in (1350,5129):self.own_next();self.observe('source','sick',0);self.done()
 def target_state(self):
  if self.objects['target']['zone']=='battlefield':
   self.observe('target','tapped',self.tapped['target'])
   if self.csvid==8205:self.emit('assert_counter','target',prop='plus1',value=self.counters);self.observe('target','power',2+self.counters);self.observe('target','toughness',2+self.counters)
 def effect(self,fee,label=None,kind='tap',who=None):
  p=self.owner;self.wallet[p]=cost_from_oracle({'mana_cost':fee});self.fund(p,self.wallet[p])
  if label:self.emit('choose_activation_mode','source',player=p,prop=label,color=0,value=1)
  if kind=='loss':self.emit('choose_player',player=p,value=self.foe if who is None else who)
  else:self.emit('choose_target','target',player=p)
  self.emit('activate','source',value=1)
  if label:self.emit('require_activation_mode',value=1)
  self.wallet[p]=list(ZERO);self.tapped['source']=1;self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.observe('source','tapped',1)
  if kind!='loss':self.emit('require_card','target',prop='tapped',value=self.tapped['target']);self.target_state()
  self.emit('assert_choices_consumed');self.settle()
  if kind=='loss':self.life[self.foe if who is None else who]-=1
  elif kind=='destroy':self.move('target','graveyard')
  elif kind=='steal':self.objects['target']['player']=p;self.emit('bind_permanent','target',player=p,value=self.rows['Grizzly Bears']['csvid'],index=-1)
  else:
   self.tapped['target']=1
   if kind=='vat':self.counters+=1
  self.target_state();self.done()
 def carrier_tap(self):
  p=self.owner;self.wallet[p]=[1,0,0,0,0,0];self.fund(p,self.wallet[p]);self.emit('choose_target','target',player=p);self.emit('activate','carrier',value=1);self.wallet[p]=list(ZERO);self.tapped['carrier']=1;self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.settle();self.tapped['target']=1;self.target_state();self.done()
 def double(self):
  p=self.objects['target']['player'];self.wallet[p]=[2,0,1,1,0,0];self.fund(p,self.wallet[p]);self.emit('activate_granted_legacy','target',index=8205,value=1);self.wallet[p]=list(ZERO);self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.target_state();self.settle();self.counters*=2;self.emit('require_card','target',prop='power',value=2+self.counters);self.target_state();self.done()
 def run(self):
  c=self.csvid;self.opening()
  if c==1350:self.effect('{W}','Tap target creature');self.own_next();self.effect('{B}','Target player loses 1 life','loss')
  elif c==5129:self.effect('{3}{U}','Tap a creature');self.own_next();self.carrier_tap();self.effect('{3}{B}','Destroy a tapped creature','destroy')
  elif c==11794:self.effect('{3}',kind='steal')
  else:
   self.effect('{3}',kind='vat');self.double();self.double();self.emit('cleanup');self.settle();self.wallet[self.owner]=[2,0,1,1,0,0];self.fund(self.owner,self.wallet[self.owner]);self.emit('can_activate_granted_legacy','target',index=8205,value=0);self.emit('activate_granted_legacy','target',index=8205,value=0);self.target_state();self.done()
def operations(raw):
 for s in raw:
  if s[0]=='choose_activation_mode':yield dict(op=s[0],ref=s[1],player=s[4],mode_label=s[3],fallback_color=s[8],allow_auto_nonmana=bool(s[5]))
  elif s[0] in ('can_activate_granted_legacy','activate_granted_legacy'):yield dict(op=s[0],ref=s[1],index=s[7],value=s[5])
  elif s[0]=='assert_counter':yield dict(op=s[0],ref=s[1],counter_kind=s[3],value=s[5])
  elif s[0]=='require_activation_mode':yield dict(op=s[0],value=s[5])
  else:yield from inherited_operations([s])
def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  k,p=v.rsplit('_',1);b=Board(c,name,k,int(p),rows,oracle);b.run()
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=['Actual paid source and real maturity. Both printed Apprentice/Assassin modes pay exact colored fees and retain correct pending effect timing; a real Icy activation supplies a tapped destroy target. Crown with both actual set artifacts must gain control instead of tapping. Vat creates a real counter and its real granted legacy doubles1 to2 to4 while target remains tapped; cleanup expires the permission. Exact life, stats/counters, source/target tap, controller/owner zones, pools and libraries remain independent.'],untested_components=['Pilot only: expand fee and sickness/tap denial, target admission and removal, absent/partial Crown sets and pending set changes, foreign Vat granted controller, countering and source reuse before enrollment. No unavailable input or harness error is Known.'])))
 return out


_PilotBoard=Board
COMMON=('entry','insufficient_cast','countered','insufficient_activation','tapped_denied','opposing_turn','tax','friendly','source_bounced_pending','target_bounced_pending','ability_countered','bounce_replay','repeat')
EXTRA={1350:('fresh_denied','loss','loss_self','loss_repeat','loss_wrong_color','tap_already_tapped','loss_ability_countered'),5129:('fresh_denied','destroy','destroy_untapped_denied','indestructible','destroy_target_bounced','wrong_color'),11794:('no_set','only_scepter','only_throne','foreign_set','loss_set_pending','source_leaves_after_control'),8205:('foreign_grant','double','grant_wrong_color','grant_insufficient','expiry','no_double_before_resolve','source_gone_before_double')}
def variants(s):return [f'{k}_{p}' for k in ('tap',)+COMMON+EXTRA[s['csvid']] for p in (0,1)]
class ExpandedBoard(_PilotBoard):
 def build(self):
  p,q,c,k=self.owner,self.foe,self.csvid,self.mode;seat=p if k=='friendly' or c==8205 and k!='foreign_grant' else q;self.add('target','Darksteel Colossus' if k=='indestructible' else 'Grizzly Bears',seat,'battlefield');self.counters=0
  if c==11794:
   seat=q if k=='foreign_set' else p
   if k not in ('no_set','only_throne'):self.add('scepter','Scepter of Empires',seat,'battlefield')
   if k not in ('no_set','only_scepter'):self.add('throne','Throne of Empires',seat,'battlefield')
  if c==5129 or k in ('tapped_denied','tap_already_tapped'):self.add('carrier','Icy Manipulator',p,'battlefield')
  if k=='countered':self.add('counter','Counterspell',q,'hand')
  if k in ('source_bounced_pending','target_bounced_pending','bounce_replay','destroy_target_bounced','loss_set_pending','source_leaves_after_control','source_gone_before_double'):self.add('answer','Boomerang',p if k=='bounce_replay' else q,'hand')
  if k in ('ability_countered','loss_ability_countered'):self.add('answer','Voidslime',q,'hand')
  if k=='tax':self.add('taxer','Suppression Field',p,'hand')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def entry(self):
  self.cast_paid('source');self.settle();self.move('source','battlefield');self.tapped['source']=0;self.emit('bind_permanent','source',player=self.owner,value=self.csvid,index=-1);self.done()
 def mature(self):
  if self.csvid in (1350,5129):self.own_next();self.observe('source','sick',0);self.done()
 def fee(self):
  k,c=self.mode,self.csvid
  fee='{B}' if c==1350 and k.startswith('loss') else '{3}{B}' if c==5129 and k in ('destroy','destroy_untapped_denied','indestructible','destroy_target_bounced') else IDS[c][1]
  vector=cost_from_oracle({'mana_cost':fee});vector[0]+=2 if k=='tax' else 0;return vector
 def kind(self):
  if self.csvid==1350 and self.mode.startswith('loss'):return 'loss'
  if self.csvid==5129 and self.mode in ('destroy','indestructible','destroy_target_bounced'):return 'destroy'
  return 'crown' if self.csvid==11794 else 'vat' if self.csvid==8205 else 'tap'
 def label(self):return 'Target player loses 1 life' if self.kind()=='loss' else 'Destroy a tapped creature' if self.kind()=='destroy' else IDS[self.csvid][2]
 def set_complete(self):return all(r in self.objects and self.objects[r]['zone']=='battlefield' and self.objects[r]['player']==self.owner for r in ('scepter','throne'))
 def carrier_tap(self,r='target'):
  p=self.owner;self.wallet[p]=[1,0,0,0,0,0];self.fund(p,self.wallet[p]);self.emit('choose_target',r,player=p);self.emit('activate','carrier',value=1);self.wallet[p]=list(ZERO);self.tapped['carrier']=1;self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.settle();self.tapped[r]=1;self.observe(r,'tapped',1);self.done()
 def pending(self):
  p=self.owner;kind=self.kind();label=self.label();self.wallet[p]=self.fee();self.fund(p,self.wallet[p])
  if label:self.emit('choose_activation_mode','source',player=p,prop=label,color=0,value=1)
  if kind=='loss':self.emit('choose_player',player=p,value=p if self.mode=='loss_self' else self.foe)
  else:self.emit('choose_target','target',player=p)
  self.emit('activate','source',value=1)
  if label:self.emit('require_activation_mode',value=1)
  self.wallet[p]=list(ZERO);self.tapped['source']=1;self.stack=1;self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.observe('source','tapped',1)
  if kind!='loss':self.emit('require_card','target',prop='tapped',value=self.tapped['target']);self.target_state()
  self.state();self.emit('assert_choices_consumed')
  if self.mode=='no_double_before_resolve':
   host=self.objects['target']['player'];self.wallet[host]=[2,0,1,1,0,0];self.fund(host,self.wallet[host]);self.emit('activate_granted_legacy','target',index=8205,value=0);self.emit('assert_stack',value=1)
 def resolve_effect(self):
  k,p,kind=self.mode,self.owner,self.kind();countered=k in ('ability_countered','loss_ability_countered');target_lost=k in ('target_bounced_pending','destroy_target_bounced')
  if k in ('source_bounced_pending','target_bounced_pending','ability_countered','destroy_target_bounced','loss_set_pending','loss_ability_countered'):
   lost='source' if k=='source_bounced_pending' else 'throne' if k=='loss_set_pending' else 'target';self.cast_paid('answer',targets=() if countered else (lost,));self.settle();self.move('answer','graveyard')
   if not countered:self.move(lost,'hand');self.emit('bind_hand',lost,player=self.owners[lost],value=self.rows[self.objects[lost]['name']]['csvid'],index=-1)
  else:self.settle()
  if not countered and not target_lost:
   if kind=='loss':self.life[p if k=='loss_self' else self.foe]-=1
   elif kind=='destroy':
    if k!='indestructible':self.move('target','graveyard')
   elif kind=='crown' and self.set_complete():
    if self.objects['target']['player']!=p:
     # A real gain-control move vacates its former controller slot. Guard that
     # Oracle-required move before looking up a possibly missing new slot.
     self.emit('require_card','target',prop='in_play',value=0)
    self.objects['target']['player']=p;self.emit('bind_permanent','target',player=p,value=self.rows[self.objects['target']['name']]['csvid'],index=-1)
   else:
    self.tapped['target']=1
    if kind=='vat':self.counters+=1
  self.target_state()
  if self.objects['source']['zone']=='battlefield':self.observe('source','tapped',self.tapped['source'])
  self.done()
 def activate_one(self):self.pending();self.resolve_effect()
 def run(self):
  c,k,p=self.csvid,self.mode,self.owner;self.current=p;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if k=='insufficient_cast':
   fee=self.cost('source');i=next(i for i,n in enumerate(fee) if n);fee[i]-=1;self.wallet[p]=fee;self.fund(p,fee);self.emit('cast','source',value=0);self.emit('require_card','source',prop='in_hand',value=1);self.done();return
  if k=='countered':self.cast_paid('source');self.cast_paid('counter',response=True);self.settle(response=True);self.move('source','graveyard');self.move('counter','graveyard');self.done();return
  self.entry()
  if k=='entry':return
  if k=='fresh_denied':self.wallet[p]=self.fee();self.fund(p,self.wallet[p]);self.emit('activate','source',value=0);self.done();return
  if k=='bounce_replay':self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard');self.move('source','hand');self.emit('bind_hand','source',player=p,value=c,index=-1);self.done();self.entry()
  self.mature()
  if k=='tax':self.cast_paid('taxer');self.settle();self.move('taxer','battlefield');self.tapped['taxer']=0;self.done()
  if k=='opposing_turn':self.next_turn()
  if k in ('insufficient_activation','loss_wrong_color','wrong_color'):
   fee=self.fee()
   if k=='insufficient_activation':i=next(i for i,n in enumerate(fee) if n);fee[i]-=1
   elif c==1350:fee=[0,0,1,0,0,0]
   else:fee=[3,0,0,1,0,0]
   self.wallet[p]=fee;self.fund(p,fee);self.emit('activate','source',value=0);self.observe('source','tapped',0);self.target_state();self.done();return
  if k=='tapped_denied':self.carrier_tap('source');self.wallet[p]=self.fee();self.fund(p,self.wallet[p]);self.emit('activate','source',value=0);self.observe('source','tapped',1);self.done();return
  if k=='destroy_untapped_denied':self.wallet[p]=self.fee();self.fund(p,self.wallet[p]);self.emit('activate','source',value=0);self.observe('source','tapped',0);self.observe('target','tapped',0);self.done();return
  if k in ('destroy','indestructible','destroy_target_bounced','tap_already_tapped'):self.carrier_tap()
  self.activate_one()
  if k in ('repeat','loss_repeat'):self.own_next();self.activate_one()
  if k=='source_leaves_after_control':self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard');self.move('source','hand');self.emit('bind_hand','source',player=p,value=c,index=-1);self.observe('target','in_play',1);self.observe('target','tapped',0);self.done()
  if c==8205:
   host=self.objects['target']['player']
   if k=='source_gone_before_double':self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard');self.move('source','hand');self.emit('bind_hand','source',player=p,value=c,index=-1);self.done()
   if k in ('double','foreign_grant','source_gone_before_double','no_double_before_resolve'):self.double()
   if k=='double':self.double()
   if k in ('grant_wrong_color','grant_insufficient','expiry'):
    if k=='expiry':self.emit('cleanup');self.settle()
    fee=[2,0,1,0,0,1] if k=='grant_wrong_color' else [1,0,1,1,0,0] if k=='grant_insufficient' else [2,0,1,1,0,0];self.wallet[host]=fee;self.fund(host,fee);self.emit('activate_granted_legacy','target',index=8205,value=0);self.emit('assert_stack',value=0);self.target_state();self.done()
def Board(c,name,mode,owner,rows,oracle):return (_PilotBoard if mode=='tap' else ExpandedBoard)(c,name,mode,owner,rows,oracle)
_Expand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_Expand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if not row['_recipe']['variant'].startswith('tap_'):
   row['_recipe']['covered_clauses']=['Whole pinned composed tap effects with actual paid source, creature maturity, exact colored and generic fees, sickness/tap/cost denials, tax and opposing turn, responses/source lifecycle/repeat. Both Apprentice effects, both Assassin effects and indestructible/untapped contrasts; complete/partial/opposing Crown sets, condition recheck when a set piece leaves, permanent control after source loss, and correct source-independent ability resolution. Vat real +1/+1 counters, friendly/foreign grant controller, real granted-legacy payment/expiry/insufficiency and no permission before resolution. Fatal counter-stat or former-controller-slot guards stop genuine bugs before missing-ref lookups or unexecuted tails can be claimed. Exact mana, life, tap, stats/counters, controller/owner zones and ordered libraries are independent.']
   row['_recipe']['untested_components']=['Runtime pending. Assassin multiple target definitions make a raw mode-admission probe ambiguous; no illegal scripted target or raw preliminary availability is classified as Known. Combat and changes of target subtype/control during resolution remain follow-up. Guarded Vat doubling or Crown source-loss bugs do not establish any later tails.']
 return out
