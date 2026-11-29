"""Whole pinned characteristic creature size rules."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle
FAMILY='life_threshold_creature_rules';PREFIX='LifeThresholdCreatureRulesRecipe';SEED=9054
PROFILE=Path(__file__).parent/'data/life_threshold_creature_rules_wave9_profiles.json'
IDS={13125:'own30_foe10',10752:'minus_own_life',9764:'own25',11172:'own30'}
MODES=('condition',)
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,printed_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),effect=IDS[c],printed_keywords=o['keywords'])
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in IDS or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole conditional mana source required')
 return parameters(o,c)
def variants(s):return [f'condition_{p}' for p in (0,1)]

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
  c,p,q=self.csvid,self.owner,self.foe
  for i in range(3 if c==10752 else 1 if c==9764 else 2):self.add(f'life_spell{i}',"Lightning Bolt" if c==10752 else "Chaplain's Blessing",p,'hand')
  if c==13125:
   for i in range(2):self.add(f'foe_spell{i}','Lava Axe',p,'hand')
   self.add('blocker','Furnace Whelp',q,'battlefield')
  if c in (9764,11172):self.add('blocker','Hill Giant',q,'battlefield')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def cost(self,r):
  o=self.oracle[self.objects[r]['name']]
  if r=='source' and self.csvid==9764:
   assert o['mana_cost']=='{W/B}'*5
   return [0,0,0,0,0,5]
  return cost_from_oracle(o)
 def stats(self):
  c=self.csvid;o=self.oracle[self.name];a,b=int(o['power']),int(o['toughness'])
  if c==10752:return a-self.life[self.owner],b-self.life[self.owner]
  bonus=6 if c==13125 and self.life[self.owner]>=30 and self.life[self.foe]<=10 else 4 if c==9764 and self.life[self.owner]>=25 else 5 if c==11172 and self.life[self.owner]>=30 else 0
  return a+bonus,b+bonus
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
  if self.objects['source']['zone']=='battlefield':
   self.emit('require_card','source',prop='in_play',value=1)
   for prop,v in zip(('power','toughness'),self.stats()):self.observe('source',prop,v)
   self.observe('source','tapped',self.tapped['source'])
 def next_turn(self):
  assert self.wallet==[list(ZERO),list(ZERO)]
  self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current)
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=0
  self.done()
 def run(self):
  c,p,q=self.csvid,self.owner,self.foe;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  for r in list(self.objects):
   if not r.startswith(('life_spell','foe_spell')):continue
   damage=self.objects[r]['name'] in ('Lightning Bolt','Lava Axe');target=p if r.startswith('life_spell') else q
   self.cast_paid(r,player_target=target if damage else None);self.settle();self.move(r,'graveyard');self.life[target]+=(-3 if c==10752 else -5) if damage else 5;self.done()
  self.cast_paid('source');self.settle();self.move('source','battlefield');self.tapped['source']=0;self.emit('bind_permanent','source',player=p,value=c,index=-1);self.observe('source','sick',1);self.done();self.next_turn();self.next_turn();self.observe('source','sick',0)
  power=self.stats()[0];self.emit('begin_attackers');self.emit('attack','source',value=1);self.tapped['source']=1;self.emit('finish_attackers');self.settle();self.emit('begin_blockers')
  if 'blocker' in self.objects:self.emit('block','blocker',other='source',value=int(c==13125))
  self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.emit('require_card','source',prop='in_play',value=1)
  if c==13125:self.move('blocker','graveyard');self.emit('require_card','blocker',prop='in_play',value=0);self.observe('source','damage',2)
  else:self.life[q]-=power;self.observe('source','damage',0)
  if c!=10752:self.life[p]+=power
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
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=['Positive transport pilots only. All thresholds are reached through actual paid spells. Chaplains Blessing is W Sorcery with You gain5 life and has no target input. Serra gets two Blessings for30 life, then is6/6 flying/lifelink; Divinity gets one for25 life, pays exactly5W through its five W/B symbols with B unavailable, then is8/8 flying/lifelink. Both actual mature attacks reject a ground block and deal/gain full power. Blood Baron gets two Blessings to30 and two paid Lava Axes take the opponent to10; correct10/10 actually fights a legal red flying2/2 Whelp, kills it and survives damage2, gaining10 without killing the opposing player. Deaths Shadow first receives three real self-targeted Lightning Bolts to reach11 life; only then actual B source cast resolves as13/13 minus11 =2/2, matures and deals2. Exact pools/life/physical zones and libraries remain independent; no direct life/history setters.'],untested_components=['Full threshold below/exact/above and independent Blood Baron conjunction, actual life gains/losses while source is present and pending, combat lifelink crossing thresholds without retroactive damage, Deaths Shadow zero-size death/survival/layers/current-controller life, source costs/counter/lifecycle/control, alternate Divinity B path and legal mixture, printed protection and conditional/printed flying matrices before enrollment. No illegal protected target or AI preference is Known.'])))
 return out



_LifePilotBoard=Board
_LifePilotExpand=expand
COMMON=('late_gain','late_loss','pending_gain','pending_loss','source_bounced','source_replayed','source_countered','source_destroyed','recovery','short_color','counter_layer','pump_expiry','humility','control_return','control_other_life')
MATRIX_MODES={c:COMMON for c in IDS}
for c in IDS:
 if c!=10752:MATRIX_MODES[c]+=('below','exact','above','opposing_only','combat_below','combat_threshold','combat_above','flying_below','flying_above')
 if c==9764:MATRIX_MODES[c]+=('alternate_black','mixed_hybrid')
 if c==13125:MATRIX_MODES[c]+=('own_only','opponent_only','opponent_crossing','protection_white_block','protection_black_block','black_damage','red_damage','short_generic')
 if c==10752:MATRIX_MODES[c]+=('control_death_stability','life_one','life_twelve','life_thirteen','life_fourteen','initial_twenty','counter_survival','pump_survival','pending_rescue','humility_before')
def variants(s):return [f'condition_{p}' for p in (0,1)]+[f'{k}_{p}' for k in MATRIX_MODES[s['csvid']] for p in (0,1)]

class LifeMatrix(Ledger):
 def build(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.counter_bonus=0;self.pump_bonus=0;self.humility=False;self.source_damage=0;self.source_ref_valid=True;self.pre=[];self.pending=[]
  own=11 if c==10752 else 25 if c==9764 else 30;other=10 if c==13125 else 20
  if k in ('below','combat_below','flying_below','late_gain','pending_gain'):own-=1 if c!=10752 else 0
  if k in ('above','combat_above'):own+=1;other-=int(c==13125)
  if k=='opposing_only':other=own;own=20
  if k in ('source_destroyed','recovery','protection_white_block','protection_black_block','black_damage','red_damage'):own=11 if c==10752 else 20;other=20
  if k=='own_only':own=30;other=20
  if k=='opponent_only':own=20;other=10
  if k=='opponent_crossing':own=30;other=11
  if k in ('initial_twenty','humility_before','pending_rescue'):own=20
  if k.startswith('life_'):own={'life_one':1,'life_twelve':12,'life_thirteen':13,'life_fourteen':14}[k]
  if c==10752 and k=='pending_loss':own=13
  if k=='control_other_life':
   if c==13125:own,other=10,30
   else:other=1 if c==10752 else 25 if c==9764 else 30
  self.prepare_life(p,own);self.prepare_life(q,other)
  if k in ('late_gain','pending_gain'):self.add('change',"Whitesun's Passage",p,'hand')
  if k in ('late_loss','pending_loss'):self.add('change','Lava Dart',p,'hand')
  if k=='pending_rescue':
   for i in range(3):r=f'rescue{i}';self.add(r,'Lightning Bolt',p,'hand');self.pending.append(r)
  if k in ('source_bounced','source_replayed'):self.add('answer','Boomerang',q,'hand')
  if k in ('source_destroyed','recovery'):self.add('answer','Flame Slash',p,'hand')
  if k=='recovery':self.add('return','Regrowth',p,'hand')
  if k=='source_countered':self.add('counter','Counterspell',q,'hand')
  if k in ('counter_layer','counter_survival'):self.add('layer','Burst of Strength',p,'hand')
  if k in ('pump_expiry','pump_survival'):self.add('layer','Giant Growth',p,'hand')
  if k in ('counter_survival','pump_survival'):self.add('monk','Venerable Monk',p,'hand')
  if k in ('humility','humility_before'):self.add('blank','Humility',p,'hand')
  if k in ('control_return','control_other_life','control_death_stability'):
   self.add('theft','Confiscate',q,'hand');self.add('return','Disenchant',p,'hand');self.add('bite','Rabid Bite',q,'hand');self.add('tree','Tree of Redemption',p,'battlefield')
  combat=k.startswith(('combat_','flying_','protection_')) or k=='opponent_crossing'
  if combat:
   blocker='Gavony Ironwright' if k=='protection_white_block' else 'Fume Spitter' if k=='protection_black_block' else 'Hill Giant' if c==13125 and k.startswith('flying_') else 'Furnace Whelp' if c==13125 else 'Wall of Tanglecord'
   self.add('blocker',blocker,q,'battlefield')
   if c==13125 and k=='flying_above':self.add('fog','Fog',p,'hand')
  if k in ('black_damage','red_damage'):self.add('damage','Pestilence' if k=='black_damage' else 'Pyroclasm',p,'hand');self.add('wall','Wall of Tanglecord',q,'battlefield')
  if k=='control_death_stability':self.add('carrier','Shock',p,'hand')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def prepare_life(self,seat,target):
  assert target>=1
  gain=max(0,(target-20+4)//5);loss=20+5*gain-target
  names=["Chaplain's Blessing" if seat==self.owner else "Whitesun's Passage"]*gain+['Lightning Bolt']*(loss//3)+['Lava Dart']*(loss%3)
  for i,name in enumerate(names):
   r=f'pre{seat}_{i}';caster=seat if name in ("Chaplain's Blessing","Whitesun's Passage") else self.owner;self.add(r,name,caster,'hand');self.pre.append((r,seat,5 if 'Blessing' in name or 'Passage' in name else -3 if name=='Lightning Bolt' else -1))
 def cost(self,r):
  o=self.oracle[self.objects[r]['name']]
  if r=='source' and self.csvid==9764:
   assert o['mana_cost']=='{W/B}'*5
   return [0,5,0,0,0,0] if self.mode=='alternate_black' else [0,2,0,0,0,3] if self.mode=='mixed_hybrid' else [0,0,0,0,0,5]
  return cost_from_oracle(o)
 def stats(self):
  if self.humility:a=b=1
  else:
   c=self.csvid;o=self.oracle[self.name];p=self.objects['source']['player'];q=1-p;a,b=int(o['power']),int(o['toughness'])
   if c==10752:a-=self.life[p];b-=self.life[p]
   else:
    bonus=6 if c==13125 and self.life[p]>=30 and self.life[q]<=10 else 4 if c==9764 and self.life[p]>=25 else 5 if c==11172 and self.life[p]>=30 else 0;a+=bonus;b+=bonus
  v=self.counter_bonus+self.pump_bonus;return a+v,b+v
 def flies(self):
  if self.humility:return False
  p=self.objects['source']['player'];return self.csvid==9764 or self.csvid==11172 and self.life[p]>=30 or self.csvid==13125 and self.life[p]>=30 and self.life[1-p]<=10
 def lifelink(self):return self.csvid!=10752 and not self.humility
 def account_death(self):
  if self.objects['source']['zone']=='battlefield' and self.stats()[1]<=0:self.move('source','graveyard');self.emit('require_card','source',prop='in_play',value=0)
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
  if self.objects['source']['zone']=='battlefield':
   for prop,v in zip(('power','toughness','tapped','plus1_counters','damage'),(*self.stats(),self.tapped['source'],self.counter_bonus,self.source_damage)):
    if self.source_ref_valid:self.emit('require_card','source',prop='in_play',value=1);self.observe('source',prop,v)
    else:self.emit('assert_matching_permanents',player=self.objects['source']['player'],index=self.csvid,prop=prop,value=v)
 def next_turn(self):
  assert self.wallet==[list(ZERO),list(ZERO)]
  self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current);self.pump_bonus=0;self.source_damage=0
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=0
  self.account_death();self.done()
 def enter_card(self,r):self.move(r,'battlefield');self.tapped[r]=0;self.emit('bind_permanent',r,player=self.objects[r]['player'],value=self.rows[self.objects[r]['name']]['csvid'],index=-1);self.emit('require_card',r,prop='in_play',value=1)
 def source_resolved(self):
  self.move('source','battlefield');self.tapped['source']=0
  if self.stats()[1]<=0:self.move('source','graveyard');self.done();return False
  self.emit('bind_permanent','source',player=self.objects['source']['player'],value=self.csvid,index=-1);self.emit('require_card','source',prop='in_play',value=1);self.done();return True
 def change_life(self,r,seat,delta,*,response=False):
  self.cast_paid(r,response=response,player_target=seat if delta<0 else None);self.settle(response=response);self.move(r,'graveyard');self.life[seat]+=delta;self.account_death();self.done()
 def combat(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.next_turn();self.next_turn();power=self.stats()[0];gain=self.lifelink();self.observe('source','sick',0)
  fog=c==13125 and k=='flying_above'
  if fog:self.cast_paid('fog');self.settle();self.move('fog','graveyard');self.done()
  self.emit('begin_attackers');self.emit('attack','source',value=1);self.tapped['source']=1;self.emit('finish_attackers');self.settle();self.emit('begin_blockers')
  legal=False
  if k!='opponent_crossing':
   legal=not self.flies() or 'Flying' in self.oracle[self.objects['blocker']['name']]['keywords']
   if k.startswith('protection_'):legal=False
   self.emit('block','blocker',other='source',value=int(legal))
  self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat')
  if not fog:
   if legal:
    blocker=self.oracle[self.objects['blocker']['name']];self.source_damage=int(blocker['power'])
    if power>=int(blocker['toughness']):self.move('blocker','graveyard');self.emit('require_card','blocker',prop='in_play',value=0)
    else:self.observe('blocker','damage',power)
   else:self.life[q]-=power
   if gain:self.life[p]+=power
  self.account_death();self.done()
 def run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  for r,seat,delta in self.pre:self.change_life(r,seat,delta)
  if k=='humility_before':self.cast_paid('blank');self.settle();self.enter_card('blank');self.humility=True;self.done()
  if k.startswith('short_'):
   pool=self.cost('source');pool[0 if k=='short_generic' else next(i for i in range(1,6) if pool[i])]-=1;self.wallet[p]=pool;self.fund(p,pool);self.emit('cast','source',value=0);self.emit('require_card','source',prop='in_hand',value=1);self.done();return
  self.cast_paid('source');self.state()
  if k=='source_countered':self.cast_paid('counter',response=True);self.settle(response=True);self.move('source','graveyard');self.move('counter','graveyard');self.done();return
  if k in ('pending_gain','pending_loss'):
   delta=5 if k=='pending_gain' else -1;self.cast_paid('change',response=True,player_target=p if delta<0 else None);self.settle(response=True);self.move('change','graveyard');self.life[p]+=delta
  elif k=='pending_rescue':
   for r in self.pending:self.cast_paid(r,response=True,player_target=p)
   self.settle(response=True)
   for r in self.pending:self.move(r,'graveyard');self.life[p]-=3
  else:self.settle()
  if not self.source_resolved():return
  if k in ('late_gain','late_loss'):self.change_life('change',p,5 if k=='late_gain' else -1);return
  if k in ('source_bounced','source_replayed'):
   self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard');self.move('source','hand');self.counter_bonus=self.pump_bonus=0;self.done()
   if k=='source_replayed':self.emit('bind_hand','source',player=p,value=c,index=-1);self.cast_paid('source');self.settle();self.source_resolved()
   return
  if k in ('source_destroyed','recovery'):
   self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard');self.move('source','graveyard');self.done()
   if k=='recovery':
    self.emit('choose_zone_card',player=p,value=c);self.cast_paid('return');self.settle();self.move('return','graveyard');self.move('source','hand');self.done();self.emit('bind_hand','source',player=p,value=c,index=-1);self.cast_paid('source');self.settle();self.source_resolved()
   return
  if k in ('counter_layer','pump_expiry','counter_survival','pump_survival'):
   self.cast_paid('layer',targets=('source',));self.settle();self.move('layer','graveyard')
   if k.startswith('counter_'):self.counter_bonus=1
   else:self.pump_bonus=3
   self.done()
   if k.endswith('survival'):self.cast_paid('monk');self.settle();self.enter_card('monk');self.life[p]+=2;self.account_death();self.done()
   self.emit('cleanup');self.pump_bonus=0;self.source_damage=0;self.account_death();self.done();return
  if k=='humility':self.cast_paid('blank');self.settle();self.enter_card('blank');self.humility=True;self.done();return
  if k.startswith('control_'):
   self.next_turn();self.cast_paid('theft',targets=('source',));self.settle();self.objects['source']['player']=q
   if self.stats()[1]<=0:
    self.move('source','graveyard');self.move('theft','graveyard')
    if k=='control_death_stability':self.cast_paid('carrier',player_target=q);self.settle();self.move('carrier','graveyard');self.life[q]-=2
    self.done();return
   self.move('theft','battlefield');self.tapped['theft']=0;self.source_ref_valid=False;self.emit('bind_permanent','theft',player=q,value=self.rows['Confiscate']['csvid'],index=-1);self.done();self.emit('bind_permanent','source',player=q,value=c,index=-1);self.source_ref_valid=True;power=self.stats()[0];gain=self.lifelink();self.cast_paid('bite',targets=('source','tree'));self.settle();self.move('bite','graveyard');self.observe('tree','damage',power)
   if gain:self.life[q]+=power
   self.done();self.cast_paid('return',targets=('theft',));self.settle();self.move('return','graveyard');self.move('theft','graveyard');self.objects['source']['player']=p;self.emit('bind_permanent','source',player=p,value=c,index=-1);self.done();return
  if k=='black_damage':
   self.cast_paid('damage');self.settle();self.enter_card('damage');self.done();self.fund(p,[0,1,0,0,0,0]);self.emit('activate','damage',value=1);self.wallet[p]=list(ZERO);self.emit('assert_stack',value=1);self.emit('assert_choices_consumed');self.settle();self.life[p]-=1;self.life[q]-=1;self.observe('wall','damage',1);self.source_damage=0;self.done();return
  if k=='red_damage':self.cast_paid('damage');self.settle();self.move('damage','graveyard');self.observe('wall','damage',2);self.source_damage=2;self.done();return
  if k.startswith(('combat_','flying_','protection_')) or k=='opponent_crossing':self.combat()

def Board(c,name,mode,owner,rows,oracle):return (_LifePilotBoard if mode=='condition' else LifeMatrix)(c,name,mode,owner,rows,oracle)
def expand(name,c,d,s,selected,rows,oracle):
 out=_LifePilotExpand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if not row['_recipe']['variant'].startswith('condition_'):
   row['_recipe']['covered_clauses']=d['oracle_text'].splitlines()+['Independent printed base and current-controller life totals; real paid gain5, Bolt3 and Dart1 establish exact totals and actual changes while source is present or pending. Real spell/creature/controller lifecycle, exact fees, counters/pump/cleanup/Humility, zero-toughness deaths without binding an absent permanent. Actual combat fixes damage before lifelink crosses thresholds; legal protection block and global colored damage contrasts remain explicit.']
   row['_recipe']['untested_components']=['All8 original pilot BODY/FULL rows retained verbatim. No direct life, keyword, color, counter or history setters. No illegal protected targeted spell or unforced AI choice is Known. Negative life totals and arbitrary multiplayer remain outside this matrix; any mixed-hybrid input must be actually qualified before enrollment.']
 return out
