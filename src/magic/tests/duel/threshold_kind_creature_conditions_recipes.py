"""Whole pinned characteristic creature size rules."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle
FAMILY='threshold_kind_creature_conditions';PREFIX='ThresholdKindCreatureConditionsRecipe';SEED=9152
PROFILE=Path(__file__).parent/'data/threshold_kind_creature_conditions_wave9_profiles.json'
IDS={9191:'giant_first_strike',6440:'beast_trample',2161:'snow_land_trample',13362:'eight_lands',19083:'ten_lands_printed_trample',14893:'dragon_flying_trample'}
MODES=('condition',)
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,printed_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),effect=IDS[c],printed_keywords=o['keywords'])
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in IDS or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole conditional mana source required')
 return parameters(o,c)
def variants(s):return [f'{k}_{p}' for k in MODES+(("keyword_transport",) if s['csvid'] in (14521,14167,16345,16382) else ()) for p in (0,1)]
def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or d.get('variants')!=variants(s):raise ValueError('Exact whole conditional mana matrix required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for n,p in profiles()[group].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned conditional mana source/witness '+n)








IDS={9191:'giant_first_strike',6440:'beast_trample',2161:'snow_land_trample',13362:'eight_lands',19083:'ten_lands_printed_trample',14893:'dragon_flying_trample'}
LIMITS={13362:8,19083:10}
BONUS={9191:(1,1),6440:(2,2),2161:(0,0),13362:(4,4),19083:(10,10),14893:(1,1)}
FULL_MODES={c:() for c in IDS}
def variants(s):return [f'{k}_{p}' for k in ('condition','keyword_transport')+FULL_MODES[s['csvid']] for p in (0,1)]

class Board(Ledger):
 def build(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.counter_bonus=0;self.pump_bonus=0;self.humility=False;self.source_ref_valid=True
  name={9191:'Hill Giant',6440:'Slaughterhorn',2161:'Snow-Covered Forest',13362:'Plains',19083:'Plains',14893:'Furnace Whelp'}[c]
  if k=='wrong_kind':name='Boreal Druid' if c==2161 else 'Grizzly Bears'
  if k=='non_snow_land':name='Forest'
  if k=='nonbasic_lands':name='Azorius Guildgate'
  count=LIMITS.get(c,1)
  if k in ('count_below','count_foreign','enabler_added'):count=max(0,count-1)
  if k in ('many','count_above'):count+=2
  seat=q if k=='foreign' else p;zone='hand' if k in ('absent','enabler_hand','keyword_absent','flying_absent') else 'graveyard' if k=='enabler_grave' else 'battlefield'
  for i in range(count):
   r='enabler' if i==0 else f'land{i}';n=name if i==0 or k=='nonbasic_lands' else 'Forest';self.add(r,n,seat,zone)
   if zone=='battlefield':self.tapped[r]=int(c in LIMITS or c==2161 or k=='enabler_tapped')
  if k=='enabler_added':self.add('new_enabler','Swamp' if c in LIMITS else name,p,'hand')
  if k=='count_foreign':
   for i in range(12):self.add(f'foeland{i}','Forest',q,'battlefield');self.tapped[f'foeland{i}']=1
  if k in ('enabler_bounced','enabler_replayed','source_bounce_replay','keyword_removed','keyword_restored','flying_removed','flying_restored','pending_remove','counter_layer','pump_expiry'):self.add('answer','Boomerang',q,'hand')
  if k=='enabler_destroyed':self.add('answer','Stone Rain' if c in LIMITS or c==2161 else 'Murder',q,'hand')
  if k=='source_countered':self.add('counter','Counterspell',q,'hand')
  if k in ('enabler_control_return','source_control_return'):self.add('theft','Confiscate',q,'hand');self.add('return','Disenchant',p,'hand')
  if k in ('counter_layer','pump_expiry'):self.add('layer','Burst of Strength' if k=='counter_layer' else 'Giant Growth',p,'hand')
  if k=='humility':self.add('blank','Humility',p,'hand')
  combat=k=='keyword_transport' or k.startswith(('keyword_','flying_'))
  if combat:
   self.add('blocker','Wall of Tanglecord' if k.startswith('flying_') else 'Hill Giant' if c==9191 else 'Furnace Whelp',q,'battlefield')
   if c!=9191 and not k.startswith('flying_'):self.add('kill','Murder',p,'hand')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def cost(self,r):return cost_from_oracle(self.oracle[self.objects[r]['name']])
 def condition(self):
  c=self.csvid;controller=self.objects['source']['player'];permanents=[self.oracle[o['name']] for o in self.objects.values() if o['zone']=='battlefield' and o['player']==controller]
  if c in LIMITS:return sum('Land' in o['type_line'] for o in permanents)>=LIMITS[c]
  if c==2161:return any('Snow' in o['type_line'] and 'Land' in o['type_line'] for o in permanents)
  kind={9191:'Giant',6440:'Beast',14893:'Dragon'}[c];return any('Creature' in o['type_line'] and kind in o['type_line'].split() for o in permanents)
 def stats(self):
  if self.humility:return 1+self.counter_bonus+self.pump_bonus,1+self.counter_bonus+self.pump_bonus
  o=self.oracle[self.name];a,b=BONUS[self.csvid] if self.condition() else (0,0);v=self.counter_bonus+self.pump_bonus;return int(o['power'])+a+v,int(o['toughness'])+b+v
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
  if self.objects['source']['zone']=='battlefield':
   for prop,v in zip(('power','toughness','tapped','plus1_counters'),(*self.stats(),self.tapped['source'],self.counter_bonus)):
    if self.source_ref_valid:self.emit('require_card','source',prop='in_play',value=1);self.observe('source',prop,v)
    else:self.emit('assert_matching_permanents',player=self.objects['source']['player'],index=self.csvid,prop=prop,value=v)
 def next_turn(self):
  assert self.wallet==[list(ZERO),list(ZERO)]
  self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current);self.pump_bonus=0
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=0
  self.done()
 def enter_card(self,r):
  self.move(r,'battlefield');self.tapped[r]=int(self.objects[r]['name']=='Azorius Guildgate');self.emit('bind_permanent',r,player=self.objects[r]['player'],value=self.rows[self.objects[r]['name']]['csvid'],index=-1);self.emit('require_card',r,prop='in_play',value=1)
 def permanent(self,r):self.cast_paid(r);self.settle();self.enter_card(r);self.done()
 def add_enabler(self,r='enabler'):
  self.emit('bind_hand',r,player=self.owner,value=self.rows[self.objects[r]['name']]['csvid'],index=-1)
  if 'Land' in self.oracle[self.objects[r]['name']]['type_line']:self.emit('play_land',r,value=1);self.enter_card(r);self.done()
  else:self.permanent(r)
 def bounce(self,r):
  self.cast_paid('answer',targets=(r,));self.settle();self.move('answer','graveyard');self.move(r,'hand')
  if r=='source':self.counter_bonus=self.pump_bonus=0
  self.done()
 def combat(self):
  c,k=self.csvid,self.mode;self.next_turn();self.next_turn();self.observe('source','sick',0);power=self.stats()[0];enabled=self.condition()
  flying=k.startswith('flying_');legal_block=not(flying and enabled)
  self.emit('begin_attackers');self.emit('attack','source',value=1);self.tapped['source']=1;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('block','blocker',other='source',value=int(legal_block));self.emit('advance_combat')
  if c!=9191 and not flying:
   self.emit('require_card','source',prop='blocked',value=1);self.cast_paid('kill',targets=('blocker',));self.settle();self.move('kill','graveyard');self.move('blocker','graveyard');self.emit('require_card','blocker',prop='in_play',value=0);self.emit('require_card','source',prop='blocked',value=1)
  self.emit('combat_damage');self.settle();self.emit('end_combat')
  if c==9191:
   if enabled:self.move('blocker','graveyard');self.emit('require_card','blocker',prop='in_play',value=0);self.observe('source','damage',0)
   else:self.move('source','graveyard');self.emit('require_card','source',prop='in_play',value=0);self.observe('blocker','damage',power)
  elif flying:
   self.observe('source','damage',0)
   if not legal_block:self.life[self.foe]-=power
   else:self.observe('blocker','damage',power)
  else:
   self.observe('source','damage',0)
   if enabled or c==19083:self.life[self.foe]-=power
  self.done()
 def run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if k in ('short_fee','short_generic'):
   pool=self.cost('source');i=0 if k=='short_generic' or not any(pool[1:]) else next(i for i in range(1,6) if pool[i]);pool[i]-=1;self.wallet[p]=pool;self.fund(p,pool);self.emit('cast','source',value=0);self.emit('require_card','source',prop='in_hand',value=1);self.done();return
  self.cast_paid('source')
  if k=='source_countered':self.cast_paid('counter',response=True);self.settle(response=True);self.move('source','graveyard');self.move('counter','graveyard');self.done();return
  if k=='pending_remove':self.cast_paid('answer',response=True,targets=('enabler',));self.settle(response=True);self.move('answer','graveyard');self.move('enabler','hand')
  else:self.settle()
  self.enter_card('source');self.observe('source','sick',1);self.done()
  if k=='enabler_added':self.add_enabler('new_enabler');return
  if k in ('enabler_bounced','enabler_replayed','keyword_removed','keyword_restored','flying_removed','flying_restored','counter_layer','pump_expiry'):
   if k in ('counter_layer','pump_expiry'):
    self.cast_paid('layer',targets=('source',));self.settle();self.move('layer','graveyard')
    if k=='counter_layer':self.counter_bonus=1
    else:self.pump_bonus=3
    self.done()
   self.bounce('enabler')
   if k in ('enabler_replayed','keyword_restored','flying_restored','counter_layer','pump_expiry'):self.add_enabler()
   if k in ('counter_layer','pump_expiry'):self.emit('cleanup');self.pump_bonus=0;self.done();return
  if k=='enabler_destroyed':self.cast_paid('answer',targets=('enabler',));self.settle();self.move('answer','graveyard');self.move('enabler','graveyard');self.done();return
  if k=='source_bounce_replay':self.bounce('source');self.emit('bind_hand','source',player=p,value=c,index=-1);self.permanent('source');return
  if k in ('enabler_control_return','source_control_return'):
   r='source' if k=='source_control_return' else 'enabler';self.cast_paid('theft',targets=(r,));self.settle();self.move('theft','battlefield');self.tapped['theft']=0;self.objects[r]['player']=q
   if r=='source':self.source_ref_valid=False
   self.emit('bind_permanent','theft',player=q,value=self.rows['Confiscate']['csvid'],index=-1);self.done();self.cast_paid('return',targets=('theft',));self.settle();self.move('return','graveyard');self.move('theft','graveyard');self.objects[r]['player']=p;self.done();return
  if k=='humility':self.cast_paid('blank');self.settle();self.move('blank','battlefield');self.tapped['blank']=0;self.humility=True;self.done();return
  if k=='keyword_transport' or k.startswith(('keyword_','flying_')):self.combat()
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
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=['Positive transport pilots. Actual printed paid source casting; real own Giant/Beast/snow-land/Dragon or exactly8/10 actual lands give independently pinned stats. Both actors. Real first-strike3/2 kills3/3 before damage; real trample requires a committed block, actual paid Murder of the sole blocker and still-blocked1 receipt, then mandatory whole power damage to player. Crash has printed trample independently of its10-land condition.'],untested_components=['Full absent/foreign/wrong-kind/snow-supertype/land-number and ownership/control contrasts, threshold crossing, real source/enabler add/remove/replay, exact cost/counter/temporary layers, Humility, conditional keyword loss/restoration and Idol flying must expand before enrollment. No living-blocker allocation preference or synthetic rule/history is Known.'])))
 return out



COMMON_FULL=('absent','foreign','wrong_kind','enabler_hand','enabler_grave','enabler_tapped','many','enabler_added','enabler_bounced','enabler_replayed','enabler_destroyed','enabler_control_return','source_bounce_replay','source_control_return','source_countered','short_fee','short_generic','counter_layer','pump_expiry','pending_remove','keyword_absent','keyword_removed','keyword_restored','humility')
FULL_MODES.update({c:COMMON_FULL for c in IDS})
for c in LIMITS:FULL_MODES[c]+=('count_below','count_above','count_foreign','nonbasic_lands')
FULL_MODES[2161]+=('non_snow_land',)
FULL_MODES[14893]+=('flying_enabled','flying_absent','flying_removed','flying_restored')
_ThresholdPilotExpand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_ThresholdPilotExpand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if row['_recipe']['variant'].rsplit('_',1)[0] not in ('condition','keyword_transport'):
   row['_recipe']['covered_clauses']=d['oracle_text'].splitlines()+['Independent printed stats, own real permanent subtype, snow LAND rather than snow creature, exact own8/10 LAND thresholds, above/below/nonbasic/foreign contrasts, real condition addition/removal/replay/control and pending spell state. Actual source lifecycle and exact cost negatives, counter/pump layers and cleanup, Humility abilities removed with1/1 base.']
   row['_recipe']['untested_components']=['Original24 pilot BODY/FULL retained verbatim. Conditional first strike, trample and flying lost/restored use real blocked combat; Crash printed trample remains below its land threshold. Blocked-with-no-blocker uses actual paid Murder, still-blocked1 guard and mandatory damage only. No discretionary living-blocker allocation, synthetic history/type/keyword or illegal target plan is Known. Arbitrary multiplayer remains outside scope.']
 return out
