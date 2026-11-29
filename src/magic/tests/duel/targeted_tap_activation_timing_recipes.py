"""Whole pinned targeted tap activations with independent resolution timing."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle
FAMILY='targeted_tap_activation_timing';PREFIX='TargetedTapActivationTimingRecipe';SEED=9044
PROFILE=Path(__file__).parent/'data/targeted_tap_activation_timing_wave9_profiles.json'
IDS={4578:('Forest','{1}','Tap a land'),6625:('Sol Ring','{2}','Tap noncreature artifact'),16762:('Grizzly Bears','{2}',None),12397:('Grizzly Bears','{2}{W}',None)}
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
  self.add('target',IDS[self.csvid][0],self.foe,'battlefield')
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
 def run(self):
  p,c=self.owner,self.csvid;self.current=p;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if c in (4578,6625):self.emit('play_land','source',value=1);self.move('source','battlefield')
  else:self.cast_paid('source');self.settle();self.move('source','battlefield')
  self.tapped['source']=0;self.emit('bind_permanent','source',player=p,value=c,index=-1);self.observe('source','tapped',0);self.observe('target','tapped',0);self.done()
  if c==12397:self.next_turn();self.next_turn();self.observe('source','sick',0);self.done()
  fee=cost_from_oracle({'mana_cost':IDS[c][1]});self.wallet[p]=fee;self.fund(p,fee)
  if IDS[c][2]:self.emit('choose_activation_mode','source',player=p,prop=IDS[c][2],color=0,value=1)
  self.emit('choose_target','target',player=p);self.emit('activate','source',value=1)
  if IDS[c][2]:self.emit('require_activation_mode',value=1)
  self.wallet[p]=list(ZERO);self.tapped['source']=1;self.stack=1;self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.observe('source','tapped',1)
  # Target tap is an effect, not a cost. Stop before resolution if it happened early.
  self.emit('require_card','target',prop='tapped',value=0);self.state();self.emit('assert_choices_consumed');self.settle();self.tapped['target']=1;self.observe('target','in_play',1);self.observe('target','tapped',1);self.done()
def operations(raw):
 for s in raw:
  if s[0]=='choose_activation_mode':yield dict(op=s[0],ref=s[1],player=s[4],mode_label=s[3],fallback_color=s[8],allow_auto_nonmana=bool(s[5]))
  elif s[0]=='require_activation_mode':yield dict(op=s[0],value=s[5])
  else:yield from inherited_operations([s])
def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  k,p=v.rsplit('_',1);b=Board(c,name,k,int(p),rows,oracle);b.run()
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=['Transport pilot: real land play or paid source cast; Holy Justiciar matures through a real next own untap. Exact Oracle fee, native source-bound named mode for lands, legal physical target, source tap and pending nonmana stack. Target must remain untapped until resolution; fatal timing guard prevents an early-tap bug from claiming later tails. Exact owner zones, life, pools and ordered libraries.'],untested_components=['Full admission, insufficient fees, other legal types/controllers, source and target removal, tax, repeated untaps and ordinary land mana require expansion. Holy Zombie exile clause remains untested in this non-Zombie pilot. No engine bugs or unavailable inputs are assumed.'])))
 return out


_PilotBoard=Board
COMMON=('entry','friendly','insufficient_activation','opposing_turn','tapped_denied','already_tapped_target','repeat','tax','source_bounced_pending','target_bounced_pending','ability_countered','bounce_replay','probe_wrong_type','probe_shroud')
LAND=('mana','mana_tax','wrong_turn_land','second_land_denied','probe_self')
EXTRA={4578:LAND+('nonbasic',),6625:LAND+('probe_artifact_creature',),16762:('artifact_target','artifact_creature','insufficient_cast','countered','self_legal'),12397:('zombie','zombie_friendly','fresh_denied','wrong_color','countered','insufficient_cast','self_legal','zombie_target_lost','zombie_source_lost')}
def variants(s):return [f'{k}_{p}' for k in ('tap',)+COMMON+EXTRA[s['csvid']] for p in (0,1)]
class ExpandedBoard(_PilotBoard):
 def build(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe
  name=IDS[c][0]
  if k in ('zombie','zombie_friendly','zombie_target_lost','zombie_source_lost'):name='Gravedigger'
  if k=='nonbasic':name='Reliquary Tower'
  if k=='artifact_target':name='Spellbook'
  if k=='artifact_creature':name='Silver Myr'
  self.add('target',name,p if k in ('friendly','zombie_friendly') else q,'battlefield')
  if k=='probe_wrong_type':self.add('illegal','Grizzly Bears' if c in (4578,6625) else 'Forest',q,'battlefield')
  if k=='probe_shroud':self.add('illegal','Blastoderm' if c in (12397,16762) else 'Darksteel Citadel',q,'battlefield')
  if k=='probe_shroud' and c in (4578,6625):self.add('protection','Privileged Position',q,'battlefield');self.add('legal_extra','Spellbook',p,'battlefield')
  if k=='probe_artifact_creature':self.add('illegal','Silver Myr',q,'battlefield')
  if k in ('source_bounced_pending','target_bounced_pending','bounce_replay','zombie_target_lost','zombie_source_lost'):self.add('answer','Boomerang',p if k=='bounce_replay' else q,'hand')
  if k=='ability_countered':self.add('answer','Voidslime',q,'hand')
  if k=='countered':self.add('counter','Counterspell',q,'hand')
  if k in ('tax','mana_tax'):self.add('taxer','Suppression Field',p,'hand')
  if k in ('tapped_denied','already_tapped_target'):self.add('carrier','Icy Manipulator',q,'battlefield')
  if k=='second_land_denied':self.add('second','Forest',p,'hand')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def opening(self):
  self.current=self.owner;self.emit('turn',player=self.current);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
 def entry(self):
  p,c=self.owner,self.csvid
  if c in (4578,6625):self.emit('play_land','source',value=1);self.move('source','battlefield')
  else:self.cast_paid('source');self.settle();self.move('source','battlefield')
  self.tapped['source']=0;self.emit('bind_permanent','source',player=p,value=c,index=-1);self.observe('source','tapped',0);self.observe('target','tapped',self.tapped['target']);self.done()
 def mature(self):
  if self.csvid==12397:self.next_turn();self.next_turn();self.observe('source','sick',0);self.done()
 def fee(self):
  fee=cost_from_oracle({'mana_cost':IDS[self.csvid][1]});fee[0]+=2 if self.mode=='tax' else 0;return fee
 def fund_fee(self):self.wallet[self.owner]=self.fee();self.fund(self.owner,self.wallet[self.owner])
 def pending(self,target='target'):
  p,c=self.owner,self.csvid;self.fund_fee()
  if IDS[c][2]:self.emit('choose_activation_mode','source',player=p,prop=IDS[c][2],color=0,value=1)
  self.emit('choose_target',target,player=p);self.emit('activate','source',value=1)
  if IDS[c][2]:self.emit('require_activation_mode',value=1)
  self.wallet[p]=list(ZERO);self.tapped['source']=1;self.stack=1;self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.observe('source','tapped',1)
  self.emit('require_card',target,prop='tapped',value=self.tapped[target]);self.state();self.emit('assert_choices_consumed')
 def resolve_activation(self,target='target'):
  k=self.mode
  if k in ('source_bounced_pending','target_bounced_pending','ability_countered','zombie_target_lost','zombie_source_lost'):
   lost='source' if k in ('source_bounced_pending','zombie_source_lost') else target
   self.cast_paid('answer',targets=() if k=='ability_countered' else (lost,));self.settle();self.move('answer','graveyard')
   if k!='ability_countered':
    self.move(lost,'hand');self.emit('bind_hand',lost,player=self.owners[lost],value=self.rows[self.objects[lost]['name']]['csvid'],index=-1)
  else:self.settle()
  if k not in ('ability_countered','target_bounced_pending','zombie_target_lost'):
   self.tapped[target]=1
   if self.csvid==12397 and k in ('zombie','zombie_friendly','zombie_source_lost'):self.move(target,'exile')
  if self.objects[target]['zone']=='battlefield':self.observe(target,'in_play',1);self.observe(target,'tapped',self.tapped[target])
  if self.objects['source']['zone']=='battlefield':self.observe('source','tapped',self.tapped['source'])
  self.done()
 def activate_one(self,target='target'):self.pending(target);self.resolve_activation(target)
 def carrier_tap(self,target):
  q=self.foe;self.wallet[q]=[1,0,0,0,0,0];self.fund(q,self.wallet[q]);self.emit('choose_target',target,player=q);self.emit('activate','carrier',value=1);self.wallet[q]=list(ZERO);self.tapped['carrier']=1;self.emit('assert_stack',value=1);self.mana('assert_mana',q);self.settle();self.tapped[target]=1;self.observe(target,'tapped',1);self.done()
 def ordinary_mana(self):
  p=self.owner;self.fund(p,ZERO);self.emit('choose_activation_mode','source',player=p,prop='Get mana',color=0,value=0);self.emit('activate','source',value=1);self.emit('require_activation_mode',value=0);self.wallet[p][0]+=1;self.tapped['source']=1;self.emit('assert_stack',value=0);self.settle();self.observe('source','tapped',1);self.observe('target','tapped',0);self.done()
 def run(self):
  p,c,k=self.owner,self.csvid,self.mode;self.opening()
  if k=='wrong_turn_land':self.current=self.foe;self.emit('turn',player=self.foe);self.emit('play_land','source',value=0);self.emit('require_card','source',prop='in_hand',value=1);self.done();return
  if k=='insufficient_cast':
   fee=self.cost('source');fee[0]-=1;self.wallet[p]=fee;self.fund(p,fee);self.emit('cast','source',value=0);self.emit('require_card','source',prop='in_hand',value=1);self.done();return
  if k=='countered':
   self.cast_paid('source');self.cast_paid('counter',response=True);self.settle(response=True);self.move('source','graveyard');self.move('counter','graveyard');self.done();return
  self.entry()
  if k=='entry':return
  if k=='second_land_denied':self.emit('play_land','second',value=0);self.emit('require_card','second',prop='in_hand',value=1);self.done();return
  if k=='fresh_denied':self.fund_fee();self.emit('activate','source',value=0);self.observe('source','tapped',0);self.done();return
  if k=='bounce_replay':
   self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard');self.move('source','hand');self.emit('bind_hand','source',player=p,value=c,index=-1);self.done()
   if c in (4578,6625):self.next_turn();self.next_turn()
   self.entry()
  self.mature()
  if k in ('tax','mana_tax'):self.cast_paid('taxer');self.settle();self.move('taxer','battlefield');self.tapped['taxer']=0;self.done()
  if k in ('mana','mana_tax'):self.ordinary_mana();return
  if k=='opposing_turn':self.next_turn()
  if k in ('probe_wrong_type','probe_shroud','probe_self','probe_artifact_creature'):
   self.fund_fee();r='source' if k=='probe_self' else 'illegal';want=int(k=='probe_self' and c==4578);self.emit('probe_activation_target','source',r,value=want,index=1 if c in (4578,6625) else -1);self.done();return
  if k in ('insufficient_activation','wrong_color'):
   fee=self.fee();fee[5 if k=='wrong_color' else 0]-=1;self.wallet[p]=fee;self.fund(p,fee)
   if IDS[c][2]:
    self.emit('choose_activation_mode','source',player=p,prop=IDS[c][2],color=0,value=1);self.emit('activate','source',value=1);self.emit('require_activation_mode',value=0);self.wallet[p][0]+=1;self.tapped['source']=1;self.emit('assert_stack',value=0)
   else:self.emit('activate','source',value=0);self.observe('source','tapped',0)
   self.observe('target','tapped',0);self.done();return
  if k=='tapped_denied':self.carrier_tap('source');self.fund_fee();self.emit('activate','source',value=0);self.observe('source','tapped',1);self.observe('target','tapped',0);self.done();return
  if k=='already_tapped_target':self.carrier_tap('target')
  self.activate_one('source' if k=='self_legal' else 'target')
  if k=='repeat':self.next_turn();self.next_turn();self.activate_one()
def Board(c,name,mode,owner,rows,oracle):return (_PilotBoard if mode=='tap' else ExpandedBoard)(c,name,mode,owner,rows,oracle)
_Expand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_Expand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if not row['_recipe']['variant'].startswith('tap_'):
   row['_recipe']['covered_clauses']=['Whole pinned targeted tap ability: actual paid source or legal land play, real creature maturity, exact fees or legitimate denial/fallback, ordinary C and Suppression Field contrast, friendly/foreign and subtype/type admission, actual pending stack and independently correct target tap timing, real responses/countering/source and target bounce, reuse through genuine later untap, Holy Justiciar Zombie exile versus non-Zombie survival. All owner zones, life, mana and ordered libraries remain independent. The fatal pending-target timing guard stops genuine early-effect bugs before any unexecuted resolution tail is claimed.']
   row['_recipe']['untested_components']=['Matrix runtime pending. No illegal scripted target choices are used; admission probes must expose an actual unambiguous target definition. Control transfer, changing target subtype while pending and full combat composition remain later work.']
 return out
