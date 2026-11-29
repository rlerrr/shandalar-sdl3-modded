"""Whole pinned characteristic creature size rules."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle
FAMILY='low_life_conditional_creatures';PREFIX='LowLifeConditionalCreaturesRecipe';SEED=9154
PROFILE=Path(__file__).parent/'data/low_life_conditional_creatures_wave9_profiles.json'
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










IDS={12186:'own_five_other_stats',12287:'own_five_other_vigilance',10558:'opponent_ten_intimidate',10824:'opponent_ten_stats'}
FATEFUL={12186,12287};FULL_MODES={c:() for c in IDS}
def variants(s):return [f'{k}_{p}' for k in ('condition','combat')+FULL_MODES[s['csvid']] for p in (0,1)]
class Board(Ledger):
 def build(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.pre=[];self.counter_bonus={};self.pump_bonus={};self.humility=False;self.source_colors=None;self.source_ref_valid=True
  own,foe=(5,20) if c in FATEFUL else (20,10)
  if k in ('above','late_loss','pending_loss','keyword_restored'):
   if c in FATEFUL:own=6
   else:foe=11
  if k=='below':
   if c in FATEFUL:own=4
   else:foe=9
  if k=='opposing_only':own,foe=(20,5) if c in FATEFUL else (10,20)
  if k=='control_other_life':own,foe=(20,5) if c in FATEFUL else (10,20)
  self.prepare_life(p,own);self.prepare_life(q,foe)
  self.add('bear','Grizzly Bears',p,'battlefield')
  enemy='Hedron Crawler' if k=='artifact_block' else 'Typhoid Rats' if k=='black_block' else 'Wall of Tanglecord' if c==10824 and k!='red_block' else 'Hill Giant'
  self.add('enemy',enemy,q,'battlefield')
  if k in ('late_gain','pending_gain','keyword_lost','damage_then_gain'):self.add('change',"Whitesun's Passage",p if c in FATEFUL else q,'hand')
  if k in ('late_loss','pending_loss','keyword_restored'):self.add('change','Lava Dart',p,'hand')
  if k=='damage_then_gain':self.add('wound','Lightning Bolt',p,'hand')
  if k in ('source_bounced','source_replayed','source_removed'):self.add('answer','Boomerang',q,'hand')
  if k=='source_destroyed':self.add('answer','Murder',q,'hand')
  if k=='source_countered':self.add('counter','Counterspell',q,'hand')
  if k.startswith('control_'):self.add('theft','Confiscate',q,'hand');self.add('return','Disenchant',p,'hand')
  if k in ('counter_layer','pump_expiry'):self.add('layer','Burst of Strength' if k=='counter_layer' else 'Giant Growth',p,'hand')
  if k=='humility':self.add('blank','Humility',p,'hand')
  if k=='multiple_sources':self.add('source2',self.name,p,'hand')
  if k=='recipient_added':
   self.objects['bear']['zone']='hand';self.setup=[(r,s,0 if r=='bear' else z,i,f) for r,s,z,i,f in self.setup]
  if k=='recolor_red':self.add('lace','Chaoslace',p,'hand')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def prepare_life(self,seat,target):
  gain=max(0,(target-20+4)//5);loss=20+5*gain-target;names=["Chaplain's Blessing" if seat==self.owner else "Whitesun's Passage"]*gain+['Lightning Bolt']*(loss//3)+['Lava Dart']*(loss%3)
  for i,name in enumerate(names):
   r=f'pre{seat}_{i}';caster=seat if 'Blessing' in name or 'Passage' in name else self.owner;self.add(r,name,caster,'hand');self.pre.append((r,seat,5 if 'Blessing' in name or 'Passage' in name else -3 if name=='Lightning Bolt' else -1))
 def cost(self,r):return cost_from_oracle(self.oracle[self.objects[r]['name']])
 def active(self,p):return self.life[p]<=5 if self.csvid in FATEFUL else self.life[1-p]<=10
 def stats(self,r):
  o=self.oracle[self.objects[r]['name']];a,b=(1,1) if self.humility else (int(o['power']),int(o['toughness']))
  if not self.humility:
   if self.csvid in (10558,10824) and self.objects[r]['name']==self.name and self.active(self.objects[r]['player']):a+=2;b+=1
   if self.csvid==12186:
    for e,x in self.objects.items():
     if e!=r and x['name']==self.name and x['zone']=='battlefield' and x['player']==self.objects[r]['player'] and self.active(x['player']):a+=1;b+=4
  v=self.counter_bonus.get(r,0)+self.pump_bonus.get(r,0);return a+v,b+v
 def vigilance(self,r):
  if self.humility:return False
  if 'Vigilance' in self.oracle[self.objects[r]['name']]['keywords']:return True
  return self.csvid==12287 and any(e!=r and o['name']==self.name and o['zone']=='battlefield' and o['player']==self.objects[r]['player'] and self.active(o['player']) for e,o in self.objects.items())
 def intimidate(self):return self.csvid==10558 and not self.humility and self.active(self.objects['source']['player'])
 def account_deaths(self):
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and 'Creature' in self.oracle[o['name']]['type_line'] and (self.stats(r)[1]<=0 or self.damage.get(r,0)>=self.stats(r)[1]):self.move(r,'graveyard');self.emit('require_card',r,prop='in_play',value=0)
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
  for r,o in self.objects.items():
   if o['zone']!='battlefield' or 'Creature' not in self.oracle[o['name']]['type_line']:continue
   for prop,v in zip(('power','toughness','tapped','damage'),(*self.stats(r),self.tapped[r],self.damage.get(r,0))):
    if r=='source' and not self.source_ref_valid:self.emit('assert_matching_permanents',player=o['player'],index=self.csvid,prop=prop,value=v)
    else:self.emit('require_card',r,prop='in_play',value=1);self.observe(r,prop,v)
 def next_turn(self):
  assert self.wallet==[list(ZERO),list(ZERO)]
  self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current);self.damage.clear();self.pump_bonus.clear()
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=0
  self.done()
 def enter_card(self,r):
  self.move(r,'battlefield');self.tapped[r]=0;n=self.objects[r]['name'];p=self.objects[r]['player'];count=sum(o['name']==n and o['player']==p and o['zone']=='battlefield' for o in self.objects.values());self.emit('bind_permanent_copy',r,player=p,value=self.rows[n]['csvid'],index=count-1);self.emit('require_card',r,prop='in_play',value=1)
 def permanent(self,r):self.cast_paid(r);self.settle();self.enter_card(r);self.done()
 def life_change(self,r,seat,delta):
  self.cast_paid(r,player_target=seat if delta<0 else None);self.settle();self.move(r,'graveyard');self.life[seat]+=delta;self.account_deaths();self.done()
 def combat(self):
  c,p,q=self.csvid,self.owner,self.foe;self.next_turn();self.next_turn();attackers=([r for r in ('source','bear') if self.objects[r]['zone']=='battlefield'] if c in FATEFUL else ['source']);power={r:self.stats(r)[0] for r in attackers};self.emit('begin_attackers')
  for r in attackers:self.emit('attack',r,value=1);self.tapped[r]=int(not self.vigilance(r))
  self.emit('finish_attackers');self.settle();self.emit('begin_blockers');legal=False
  if c not in FATEFUL:
   colors=self.source_colors if self.source_colors is not None else set(self.oracle[self.name]['colors']);enemy=self.oracle[self.objects['enemy']['name']];legal=not self.intimidate() or 'Artifact' in enemy['type_line'] or bool(colors&set(enemy['colors']));self.emit('block','enemy',other='source',value=int(legal))
  self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat')
  if c in FATEFUL:self.life[q]-=sum(power.values())
  elif legal:
   self.damage['source']=self.stats('enemy')[0];self.damage['enemy']=power['source']
   if self.objects['enemy']['name']=='Typhoid Rats' and self.damage['source']>0:self.move('source','graveyard');self.emit('require_card','source',prop='in_play',value=0)
   self.account_deaths()
  else:self.life[q]-=power['source']
  self.done()
 def run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  for r,seat,delta in self.pre:self.life_change(r,seat,delta)
  if k in ('short_color','short_generic'):
   pool=self.cost('source');pool[0 if k=='short_generic' else next(i for i in range(1,6) if pool[i])]-=1;self.wallet[p]=pool;self.fund(p,pool);self.emit('cast','source',value=0);self.emit('require_card','source',prop='in_hand',value=1);self.done();return
  self.cast_paid('source')
  if k=='source_countered':self.cast_paid('counter',response=True);self.settle(response=True);self.move('source','graveyard');self.move('counter','graveyard');self.done();return
  if k in ('pending_gain','pending_loss'):
   seat=p if c in FATEFUL else q;delta=5 if k=='pending_gain' else -1;self.cast_paid('change',response=True,player_target=seat if delta<0 else None);self.settle(response=True);self.move('change','graveyard');self.life[seat]+=delta
  else:self.settle()
  self.enter_card('source');self.done()
  if k in ('late_gain','late_loss','keyword_lost','keyword_restored','damage_then_gain'):
   if k=='damage_then_gain':self.cast_paid('wound',targets=('bear',));self.settle();self.move('wound','graveyard');self.damage['bear']=3;self.done()
   self.life_change('change',p if c in FATEFUL else q,5 if k in ('late_gain','keyword_lost','damage_then_gain') else -1)
  if k in ('source_bounced','source_replayed','source_removed'):
   self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard');self.move('source','hand');self.source_colors=None;self.done()
   if k=='source_replayed':self.emit('bind_hand','source',player=p,value=c,index=-1);self.permanent('source')
   if k=='source_removed':self.combat()
   return
  if k=='source_destroyed':self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard');self.move('source','graveyard');self.done();return
  if k.startswith('control_'):
   self.next_turn();self.cast_paid('theft',targets=('source',));self.settle();self.move('theft','battlefield');self.tapped['theft']=0;self.objects['source']['player']=q;self.source_ref_valid=False;self.emit('bind_permanent','theft',player=q,value=self.rows['Confiscate']['csvid'],index=-1);self.done()
   if k=='control_other_life' and c in FATEFUL:
    power=self.stats('enemy')[0];self.emit('begin_attackers');self.emit('attack','enemy',value=1);self.tapped['enemy']=int(not self.vigilance('enemy'));self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.life[p]-=power;self.done()
   self.cast_paid('return',targets=('theft',));self.settle();self.move('return','graveyard');self.move('theft','graveyard');self.objects['source']['player']=p;self.done();return
  if k in ('counter_layer','pump_expiry'):
   target='bear' if c in FATEFUL else 'source';self.cast_paid('layer',targets=(target,));self.settle();self.move('layer','graveyard');(self.counter_bonus if k=='counter_layer' else self.pump_bonus)[target]=1 if k=='counter_layer' else 3;self.done();self.emit('cleanup');self.pump_bonus.clear();self.damage.clear();self.done();return
  if k=='humility':self.cast_paid('blank');self.settle();self.enter_card('blank');self.humility=True;self.done();return
  if k=='multiple_sources':self.permanent('source2')
  if k=='recipient_added':self.permanent('bear')
  if k=='recolor_red':self.cast_paid('lace',targets=('source',));self.settle();self.move('lace','graveyard');self.source_colors={'R'};self.done()
  if k in ('combat','red_block','artifact_block','black_block','recolor_red','multiple_sources','recipient_added','keyword_lost','keyword_restored'):self.combat()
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
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=['Positive transport pilots only. All own5 or opposing10 life totals come from actual paid Lightning Bolts and Lava Darts. Guul Draz at opposing10 is3/2; actual attack rejects a red nonartifact block through conditional intimidate and deals3. Ruthless at opposing10 is4/2 and is legally blocked by actual0/6 artifact Wall, dealing4 without evasion. Gavony at own5 remains printed1/4, while only the other own Bear gets1/4 to3/6; actual mature attacks deal1+3. Village remains printed4/5 with vigilance; at own5 the other Bear2/2 also gains vigilance, and both real attacks stay untapped for4+2. Whole Oracle/fees/physical zones/life/libraries and source versus other-creature roles are independent.'],untested_components=['Full below/exact/above, own/opponent/current-controller scopes, life changes present/pending, source and recipient lifecycle/cost/counter/pump/Humility, stacked sources, keyword loss/restoration, intimidate legal artifact/shared-color versus illegal different-color blocks and actual recoloring before enrollment. No synthetic life/type/color/keyword/history or AI preference is Known.'])))
 return out



COMMON_FULL=('below','above','opposing_only','late_gain','late_loss','pending_gain','pending_loss','source_bounced','source_replayed','source_destroyed','source_countered','short_color','counter_layer','pump_expiry','humility','control_return','control_other_life')
FULL_MODES.update({c:COMMON_FULL for c in IDS})
for c in (12186,12287,10824):FULL_MODES[c]+=('short_generic',)
FULL_MODES[10558]+=('artifact_block','black_block','recolor_red','keyword_lost','keyword_restored')
FULL_MODES[10824]+=('red_block',)
for c in FATEFUL:FULL_MODES[c]+=('multiple_sources','recipient_added','source_removed','keyword_lost','keyword_restored')
FULL_MODES[12186]+=('damage_then_gain',)
_LowLifePilotExpand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_LowLifePilotExpand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if row['_recipe']['variant'].rsplit('_',1)[0] not in ('condition','combat'):
   row['_recipe']['covered_clauses']=d['oracle_text'].splitlines()+['Independent own5 and opposing10 thresholds from actual paid life changes. Source versus other creatures, current controller, static role/color and artifact contrasts, real source/recipient lifecycle/counter/cost, counter/pump/cleanup/Humility layers and multiple sources. Actual attacks distinguish printed and granted vigilance, conditional intimidate, legal shared-color/artifact blocks and actual Source recoloring.']
   row['_recipe']['untested_components']=['Original16 BODY/FULL pilot rows retained verbatim. No synthetic life/type/color/keyword/counter/history. Fateful hour buff removal can cause a damaged recipient to die; no dead-slot P/T lookup follows. Intimidate block outcomes are real declarations, not availability probes or AI allocation preferences. Arbitrary multiplayer is outside scope.']
 return out
