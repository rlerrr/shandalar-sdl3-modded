"""Whole pinned characteristic creature size rules."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle
FAMILY='life_total_cda_and_locks';PREFIX='LifeTotalCdaAndLocksRecipe';SEED=9055
PROFILE=Path(__file__).parent/'data/life_total_cda_and_locks_wave9_profiles.json'
IDS={3890:'own_life_cda_grave_shuffle',12419:'opponent_half_cda_unpreventable',11336:'own_life_lock',15494:'opponents_below_half_starting'}
MODES=('condition',)
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,printed_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),effect=IDS[c],printed_keywords=o['keywords'])
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in IDS or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole conditional mana source required')
 return parameters(o,c)
def variants(s):return [f'{k}_{p}' for k in ('condition','clause_transport') for p in (0,1)]

def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or d.get('variants')!=variants(s):raise ValueError('Exact whole conditional mana matrix required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for n,p in profiles()[group].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned conditional mana source/witness '+n)











class Board(Ledger):
 def build(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.pre=[];self.source_damage=0
  self.prepare_life(p,25 if c==3890 else 20);self.prepare_life(q,9 if c in (12419,15494) else 20)
  if k=='clause_transport':
   if c in (3890,15494):self.add('answer','Murder',q,'hand')
   if c==12419:self.add('fog','Fog',p,'hand');self.add('bear','Grizzly Bears',p,'battlefield');self.add('wall','Wall of Tanglecord',q,'battlefield')
   if c==15494:self.add('blocker','Hill Giant',q,'battlefield')
   if c==11336:self.add('gain',"Chaplain's Blessing",p,'hand');self.add('burn','Lightning Bolt',p,'hand');self.add('foreign_burn','Lightning Bolt',p,'hand')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def prepare_life(self,seat,target):
  gain=max(0,(target-20+4)//5);loss=20+5*gain-target;names=["Chaplain's Blessing" if seat==self.owner else "Whitesun's Passage"]*gain+['Lightning Bolt']*(loss//3)+['Lava Dart']*(loss%3)
  for i,name in enumerate(names):
   r=f'pre{seat}_{i}';caster=seat if 'Blessing' in name or 'Passage' in name else self.owner;self.add(r,name,caster,'hand');self.pre.append((r,seat,5 if 'Blessing' in name or 'Passage' in name else -3 if name=='Lightning Bolt' else -1))
 def cost(self,r):return cost_from_oracle(self.oracle[self.objects[r]['name']])
 def stats(self):
  c,p=self.csvid,self.objects['source']['player']
  if c==3890:return self.life[p],self.life[p]
  if c==12419:v=(self.life[1-p]+1)//2;return v,v
  if c==11336:return 8,8
  bonus=3 if self.life[1-p]<10 else 0;return 4+bonus,4+bonus
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
  if self.objects['source']['zone']=='battlefield':
   self.emit('require_card','source',prop='in_play',value=1)
   for prop,v in zip(('power','toughness','tapped','damage'),(*self.stats(),self.tapped['source'],self.source_damage)):self.observe('source',prop,v)
 def next_turn(self):
  assert self.wallet==[list(ZERO),list(ZERO)]
  self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current);self.source_damage=0
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=0
  self.done()
 def run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  for r,seat,delta in self.pre:self.cast_paid(r,player_target=seat if delta<0 else None);self.settle();self.move(r,'graveyard');self.life[seat]+=delta;self.done()
  self.cast_paid('source');self.settle();self.move('source','battlefield');self.tapped['source']=0;self.emit('bind_permanent','source',player=p,value=c,index=-1);self.emit('require_card','source',prop='in_play',value=1);self.observe('source','sick',1);self.done()
  if k=='condition':return
  if c==3890:
   self.cast_paid('answer',targets=('source',))
   if p==0:self.emit('choose_dialog',player=p,value=0)
   self.settle();self.move('answer','graveyard');self.move('source','library');self.library[p].append('source');self.ordered[p]=False;self.shuffles[p]+=1;self.done();return
  if c==15494:self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard');self.emit('require_card','source',prop='in_play',value=1);self.done()
  if c==11336:
   self.cast_paid('gain');self.settle();self.move('gain','graveyard');self.done()
   self.cast_paid('burn',player_target=p);self.settle();self.move('burn','graveyard');self.done()
   self.cast_paid('foreign_burn',player_target=q);self.settle();self.move('foreign_burn','graveyard');self.life[q]-=3;self.done()
  self.next_turn();self.next_turn();self.observe('source','sick',0)
  if c==12419:self.cast_paid('fog');self.settle();self.move('fog','graveyard');self.done()
  power=self.stats()[0];self.emit('begin_attackers');self.emit('attack','source',value=1);self.tapped['source']=1
  if c==12419:self.emit('attack','bear',value=1);self.tapped['bear']=1
  self.emit('finish_attackers');self.settle();self.emit('begin_blockers')
  if c==12419:self.emit('block','wall',other='source',value=1)
  if c==15494:self.emit('block','blocker',other='source',value=0)
  self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.emit('require_card','source',prop='in_play',value=1)
  if c==12419:self.observe('wall','damage',power);self.observe('bear','damage',0)
  else:self.life[q]-=power
  self.done()
def operations(raw):
 for s in raw:
  if s[0]=='choose_activation_mode':yield dict(op=s[0],ref=s[1],player=s[4],mode_label=s[3],fallback_color=s[8],allow_auto_nonmana=bool(s[5]))
  elif s[0]=='require_activation_mode':yield dict(op=s[0],value=s[5])
  elif s[0]=='assert_counter':yield dict(op=s[0],ref=s[1],counter_kind=s[3],value=s[5])
  else:yield from inherited_operations([s])
def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  k,p=v.rsplit('_',1);b=Board(c,name,k,int(p),rows,oracle);b.run()
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=['Positive transport pilots only, with all life totals established by actual paid Blessings, Bolts and Darts. Serra Avatar own25 is25/25; a real paid Murder causes its mandatory owner-library return with exact4-card multiset and one shuffle. Malignus opposing9 is5/5 by rounding up; real Fog prevents an ordinary own Bear combat damage, while Malignus still deals5 to0/6 Wall. Anya opposing9 (starting20) is7/7 flying and actually survives paid Murder through conditional indestructibility, then flies over a ground block and deals7. Platinum Emperion8/8 is actually cast; a real own gain5 spell and a self-player Bolt cannot change own20 life, while a Bolt to the opponent still lowers their life, followed by an actual8-damage attack. Exact costs, zones, life and libraries remain independent.'],untested_components=['Full life/current-controller/starting-life/rounding thresholds and life changes present/pending, counter/pump/Humility/lifecycle/cost, Avatar grave entry from anywhere and ownership/shuffle, Malignus prevention/damage types, Anya strict half threshold and indestructibility lost/restored, Emperion cannot pay life/exchange/damage-dealt versus life-change and lock removal before enrollment. No synthetic life, type, keyword or history is Known.'])))
 return out



_CdaPilotBoard=Board
_CdaPilotExpand=expand
COMMON=('late_gain','late_loss','foreign_gain','foreign_loss','pending_gain','pending_loss','source_bounced','source_replayed','source_countered','source_destroyed','source_exiled','source_sacrificed','short_generic','counter_layer','pump_expiry','humility','humility_before','control_return','control_other_life','combat_player','combat_incoming','creature_damage')
MATRIX_MODES={c:COMMON for c in IDS}
for c in IDS:
 if c!=11336:MATRIX_MODES[c]+=('short_color',)
MATRIX_MODES[3890]+=tuple('life_'+str(v) for v in (1,2,19,20,21,25))+('hand_discard','library_mill')
MATRIX_MODES[12419]+=tuple('life_'+str(v) for v in (1,2,3,9,10,11,20,21))+('combat_blocked',)
MATRIX_MODES[15494]+=tuple('life_'+str(v) for v in (9,10,11))+('keyword_lost','keyword_restored','destroy_below','destroy_exact')
MATRIX_MODES[11336]+=('life_payment','payment_after_remove','damage_then_remove','multiple_sources')

def variants(s):return [f'{k}_{p}' for k in ('condition','clause_transport',*MATRIX_MODES[s['csvid']]) for p in (0,1)]

class CdaMatrix(Ledger):
 def build(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.pre=[];self.counter_bonus=0;self.pump_bonus=0;self.humility=False;self.source_damage=0;self.valid_ref=True
  own=11 if c==3890 else 20;foe=9 if c in (12419,15494) else 20
  if k.startswith('life_') and k!='life_payment':
   if c==3890:own=int(k.split('_')[1])
   elif c!=11336:foe=int(k.split('_')[1])
  if k in ('late_gain','pending_gain','keyword_lost'):foe=9
  if k in ('late_loss','pending_loss','keyword_restored','destroy_exact'):foe=10
  if k=='control_other_life':own,foe=9,21
  self.prepare_life(p,own);self.prepare_life(q,foe)
  if k in ('late_gain','pending_gain','foreign_gain','keyword_lost','keyword_restored'):
   gain_seat=p if c in (3890,11336) else q
   if k.startswith('foreign'):gain_seat=1-gain_seat
   self.add('change',"Whitesun's Passage",gain_seat,'hand')
  if k in ('late_loss','pending_loss','foreign_loss','keyword_restored'):self.add('loss','Lava Dart',p,'hand')
  if k in ('source_bounced','source_replayed','payment_after_remove','damage_then_remove'):self.add('answer','Boomerang',q,'hand')
  if k in ('source_destroyed','destroy_below','destroy_exact'):self.add('answer','Murder',q,'hand')
  if k=='source_exiled':self.add('answer','Final Judgment',p,'hand')
  if k=='source_sacrificed':self.add('answer','Diabolic Edict',q,'hand')
  if k=='source_countered':self.add('counter','Counterspell',q,'hand')
  if k=='counter_layer':self.add('layer','Burst of Strength',p,'hand')
  if k=='pump_expiry':self.add('layer','Giant Growth',p,'hand')
  if k in ('humility','humility_before'):self.add('blank','Humility',p,'hand');self.add('gain',"Whitesun's Passage",p,'hand');self.add('burn','Lightning Bolt',p,'hand')
  if k.startswith('control_'):self.add('theft','Confiscate',q,'hand');self.add('return','Disenchant',p,'hand');self.add('gain',"Whitesun's Passage",q,'hand');self.add('burn','Lightning Bolt',p,'hand')
  if k in ('combat_player','keyword_lost','keyword_restored'):self.add('blocker','Hill Giant',q,'battlefield')
  if k=='combat_blocked':self.add('wall','Wall of Tanglecord',q,'battlefield')
  if k in ('combat_incoming','damage_then_remove'):self.add('attacker','Hill Giant',q,'battlefield')
  if k in ('creature_damage','damage_then_remove'):self.add('burn','Lightning Bolt',p,'hand')
  if k in ('life_payment','payment_after_remove'):self.add('greed','Greed',p,'hand')
  if k=='multiple_sources':self.add('source2',self.name,p,'hand');self.add('answer','Boomerang',q,'hand');self.add('answer2','Boomerang',q,'hand');self.add('burn','Lightning Bolt',p,'hand');self.add('burn2','Lightning Bolt',p,'hand')
  if k=='hand_discard':self.add('discard','Mind Rot',q,'hand')
  if k=='library_mill':
   self.objects['source']['zone']='library';self.setup[0]=('source',p,ZONES['library'],c,0);self.library[p].append('source');self.add('mill','Millstone',p,'battlefield')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def prepare_life(self,seat,target):
  gain=max(0,(target-20+4)//5);loss=20+5*gain-target;names=["Chaplain's Blessing" if seat==self.owner else "Whitesun's Passage"]*gain+['Lightning Bolt']*(loss//3)+['Lava Dart']*(loss%3)
  for i,name in enumerate(names):
   r=f'pre{seat}_{i}';caster=seat if name in ("Chaplain's Blessing","Whitesun's Passage") else self.owner;self.add(r,name,caster,'hand');self.pre.append((r,seat,5 if 'Blessing' in name or 'Passage' in name else -3 if name=='Lightning Bolt' else -1))
 def cost(self,r):return cost_from_oracle(self.oracle[self.objects[r]['name']])
 def stats(self):
  if self.humility:a=b=1
  else:
   c=self.csvid;p=self.objects['source']['player'];v=self.life[p] if c==3890 else (self.life[1-p]+1)//2 if c==12419 else 8 if c==11336 else 7 if self.life[1-p]<10 else 4;a=b=v
  return a+self.counter_bonus+self.pump_bonus,b+self.counter_bonus+self.pump_bonus
 def lock(self,seat):return self.csvid==11336 and not self.humility and any(o['name']==self.name and o['zone']=='battlefield' and o['player']==seat for o in self.objects.values())
 def change(self,seat,delta):
  if not self.lock(seat):self.life[seat]+=delta
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
  if self.objects['source']['zone']=='battlefield':
   for prop,v in zip(('power','toughness','tapped','damage','plus1_counters'),(*self.stats(),self.tapped['source'],self.source_damage,self.counter_bonus)):
    if self.valid_ref:self.emit('require_card','source',prop='in_play',value=1);self.observe('source',prop,v)
    else:self.emit('assert_matching_permanents',player=self.objects['source']['player'],index=self.csvid,prop=prop,value=v)
 def next_turn(self):
  assert self.wallet==[list(ZERO),list(ZERO)];self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current);self.source_damage=0;self.pump_bonus=0
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=0
  self.done()
 def enter(self,r):
  self.move(r,'battlefield');self.tapped[r]=0;n=self.objects[r]['name'];p=self.objects[r]['player'];count=sum(o['name']==n and o['player']==p and o['zone']=='battlefield' for o in self.objects.values());self.emit('bind_permanent_copy' if count>1 else 'bind_permanent',r,player=p,value=self.rows[n]['csvid'],index=count-1 if count>1 else -1);self.emit('require_card',r,prop='in_play',value=1)
 def ack(self):
  if self.owner==0:self.emit('choose_dialog',player=0,value=0)
 def shuffled(self):self.move('source','library');self.objects['source']['player']=self.owner;self.library[self.owner].append('source');self.ordered[self.owner]=False;self.shuffles[self.owner]+=1
 def life_spell(self,r,seat,delta,*,response=False):
  self.cast_paid(r,response=response,player_target=seat if delta<0 else None);self.settle(response=response);self.move(r,'graveyard');self.change(seat,delta)
  if not response:self.done()
 def combat(self,*,incoming=False,blocked=False):
  p,q=self.owner,self.foe
  if incoming:self.next_turn();attacker='attacker';defender=p;power=3
  else:self.next_turn();self.next_turn();attacker='source';defender=q;power=self.stats()[0]
  self.emit('begin_attackers');self.emit('attack',attacker,value=1);self.tapped[attacker]=1;self.emit('finish_attackers');self.settle();self.emit('begin_blockers')
  if blocked:self.emit('block','wall',other='source',value=1)
  elif not incoming and self.csvid==15494:self.emit('block','blocker',other='source',value=int(self.humility))
  self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat')
  if blocked:self.observe('wall','damage',power)
  else:self.change(defender,-power)
  self.done()
 def run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  for r,seat,delta in self.pre:self.life_spell(r,seat,delta)
  if k in ('hand_discard','library_mill'):
   if k=='hand_discard':self.next_turn();self.emit('discard_policy',value=1);self.cast_paid('discard',player_target=p);self.ack();self.settle();self.move('discard','graveyard');self.shuffled()
   else:
    self.fund(p,[2,0,0,0,0,0]);self.emit('choose_player',player=p,value=p);self.emit('activate','mill',value=1);self.wallet[p]=list(ZERO);self.tapped['mill']=1;self.emit('assert_stack',value=1);self.emit('assert_choices_consumed');self.ack();self.settle();self.move('source','graveyard');self.move(f'deck{p}_0','graveyard');self.shuffled()
   self.done();return
  if k=='humility_before':self.cast_paid('blank');self.settle();self.enter('blank');self.humility=True;self.done()
  if k.startswith('short_'):
   fee=self.cost('source');fee[0 if k=='short_generic' else next(i for i in range(1,6) if fee[i])]-=1;self.wallet[p]=fee;self.fund(p,fee);self.emit('cast','source',value=0);self.emit('require_card','source',prop='in_hand',value=1);self.done();return
  self.cast_paid('source');self.state()
  if k=='source_countered':
   self.cast_paid('counter',response=True)
   if c==3890:self.ack()
   self.settle(response=True);self.move('counter','graveyard')
   if c==3890:self.shuffled()
   else:self.move('source','graveyard')
   self.done();return
  if k in ('pending_gain','pending_loss'):
   seat=p if c in (3890,11336) else q;self.life_spell('change' if k=='pending_gain' else 'loss',seat,5 if k=='pending_gain' else -1,response=True)
  else:self.settle()
  self.enter('source');self.observe('source','sick',1);self.done()
  if k in ('late_gain','late_loss','foreign_gain','foreign_loss','keyword_lost','keyword_restored'):
   seat=p if c in (3890,11336) else q
   if k.startswith('foreign'):seat=1-seat
   if k=='keyword_restored':self.life_spell('loss',q,-1);self.combat();return
   self.life_spell('change' if k.endswith('gain') or k=='keyword_lost' else 'loss',seat,5 if k.endswith('gain') or k=='keyword_lost' else -1)
   if k=='keyword_lost':self.combat()
   return
  if k in ('source_bounced','source_replayed'):
   self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard');self.move('source','hand');self.done()
   if k=='source_replayed':self.emit('bind_hand','source',player=p,value=c,index=-1);self.cast_paid('source');self.settle();self.enter('source');self.done()
   return
  if k in ('source_destroyed','source_exiled','source_sacrificed','destroy_below','destroy_exact'):
   self.cast_paid('answer',targets=() if k in ('source_exiled','source_sacrificed') else ('source',),player_target=p if k=='source_sacrificed' else None)
   if k=='source_sacrificed' and p==0:self.emit('choose_target','source',player=p)
   dies=k!='source_exiled' and (c!=15494 or self.life[q]>=10 or k=='source_sacrificed')
   if dies and c==3890:self.ack()
   self.settle();self.move('answer','graveyard')
   if k=='source_exiled':self.move('source','exile')
   elif dies:
    if c==3890:self.shuffled()
    else:self.move('source','graveyard')
   self.done();return
  if k in ('counter_layer','pump_expiry'):
   self.cast_paid('layer',targets=('source',));self.settle();self.move('layer','graveyard')
   if k=='counter_layer':self.counter_bonus=1
   else:self.pump_bonus=3
   self.done();self.emit('cleanup');self.pump_bonus=0;self.source_damage=0;self.done();return
  if k in ('humility','humility_before'):
   if k=='humility':self.cast_paid('blank');self.settle();self.enter('blank');self.humility=True;self.done()
   self.life_spell('gain',p,5);self.life_spell('burn',p,-3);return
  if k.startswith('control_'):
   self.next_turn();self.cast_paid('theft',targets=('source',));self.settle();self.objects['source']['player']=q;self.move('theft','battlefield');self.tapped['theft']=0;self.valid_ref=False;self.done();self.emit('bind_permanent','source',player=q,value=c,index=-1);self.valid_ref=True;self.emit('bind_permanent','theft',player=q,value=self.rows['Confiscate']['csvid'],index=-1)
   self.life_spell('gain',q,5);self.life_spell('burn',p,-3);self.cast_paid('return',targets=('theft',));self.settle();self.move('return','graveyard');self.move('theft','graveyard');self.objects['source']['player']=p;self.emit('bind_permanent','source',player=p,value=c,index=-1);self.done();return
  if k in ('combat_player','combat_incoming','combat_blocked'):self.combat(incoming=k=='combat_incoming',blocked=k=='combat_blocked');return
  if k=='creature_damage':self.cast_paid('burn',targets=('source',));self.settle();self.move('burn','graveyard');self.source_damage=3;self.done();return
  if k in ('life_payment','payment_after_remove'):
   self.cast_paid('greed');self.settle();self.enter('greed');self.done();self.wallet[p]=[0,1,0,0,0,0];self.fund(p,self.wallet[p]);self.emit('activate','greed',value=0);self.emit('assert_stack',value=0);self.emit('assert_choices_consumed');self.done();self.wallet[p]=list(ZERO);self.fund(p,ZERO);self.done()
   if k=='payment_after_remove':
    self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard');self.move('source','hand');self.done();self.fund(p,[0,1,0,0,0,0]);self.emit('activate','greed',value=1);self.wallet[p]=list(ZERO);self.life[p]-=2;self.emit('assert_stack',value=1);self.emit('assert_choices_consumed');self.settle();self.draw(p,1);self.done()
   return
  if k=='damage_then_remove':self.combat(incoming=True);self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard');self.move('source','hand');self.done();self.life_spell('burn',p,-3);return
  if k=='multiple_sources':
   self.cast_paid('source2');self.settle();self.enter('source2');self.done();self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard');self.move('source','hand');self.done();self.life_spell('burn',p,-3);self.cast_paid('answer2',targets=('source2',));self.settle();self.move('answer2','graveyard');self.move('source2','hand');self.done();self.life_spell('burn2',p,-3)

def Board(c,name,mode,owner,rows,oracle):return (_CdaPilotBoard if mode in ('condition','clause_transport') else CdaMatrix)(c,name,mode,owner,rows,oracle)
def expand(name,c,d,s,selected,rows,oracle):
 out=_CdaPilotExpand(name,c,d,s,selected,rows,oracle)
 for r in out:
  if r['_recipe']['variant'].rsplit('_',1)[0] not in ('condition','clause_transport'):
   r['_recipe']['covered_clauses']=d['oracle_text'].splitlines()+['Independent real current-controller life and opposing-life/strict starting-half boundaries; actual paid gain/loss present/pending, source lifecycle/control/costs/counters/pump/cleanup/Humility, actual combat and damage receipts. Avatar mandatory owner-library shuffle from battlefield, countered stack, hand discard and library mill; Malignus odd/even rounding and unpreventable versus ordinary Fog contrast; Anya conditional destroy immunity versus sacrifice/exile/bounce and printed flying; Emperion life changes, combat damage, real nonzero life payment denial and permitted payment after source removal.']
   r['_recipe']['untested_components']=['Original16 pilot003 BODY/FULL rows retained verbatim. No synthetic life/type/keyword/counter/history. Arbitrary multiplayer, negative life, exchange and zero-life-payment dedicated transports remain outside this matrix. No raw preliminary availability or unforced AI preference is Known.']
 return out
