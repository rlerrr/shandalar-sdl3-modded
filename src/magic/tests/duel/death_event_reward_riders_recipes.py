"""Whole-Oracle death rewards from paid sources and actual game deaths."""
from copy import deepcopy
from functools import lru_cache
import json
from pathlib import Path
from recipes import step,cost_from_oracle
from death_counter_trigger_recipes import exact
from upkeep_mandatory_payments_recipes import PaidBoard,ZERO,ZONES
from upkeep_damage_and_life_recipes import operations

FAMILY='death_event_reward_riders';PREFIX='DeathEventRewardRidersRecipe';SEED=9007
PROFILE=Path(__file__).parent/'data'/f'{FAMILY}_wave9_profiles.json'
ALTAC,BURIAL,PRESENCE,REAPER,OGRE,QUEST,CLAMP,JUDITH=14069,8260,12701,19433,13020,10642,6957,19664
MODES={ALTAC:('opponent_death','own_death','repeat','haste_attack','first_strike','expiry','replay'),
 BURIAL:('own_death','opponent_death','toughness_lki','token_death','source_removed','replay'),
 PRESENCE:('own_death','opponent_death','power_lki','zero_power','no_recipient','replay'),
 REAPER:('own_death','opponent_death','source_death','token_death','repeat','replay'),
 OGRE:('own_death','opponent_death','token_death','source_death','deathtouch','replay'),
 QUEST:('one','two','three_activate','opponent_death','token_death','replay'),
 CLAMP:('normal_host','zero_toughness','unbound_death','opponent_death','source_removed','replay'),
 JUDITH:('player','creature','planeswalker','opponent_death','token_death','source_death','replay')}
GAPS={c:['Multiplayer and control changes during an already pending trigger are untested.'] for c in MODES}
GAPS[ALTAC]+=['Printed first strike and haste are exercised by real fresh attacks and blocked combat; cleanup separately observes temporary power expiry.']
GAPS[PRESENCE]+=['Zero-power and no-legal-owned-recipient controls observe unchanged counters; no unoffered target intent is queued. A separately timed target-loss response awaits actual trigger-window calibration.']
GAPS[OGRE]+=['Human optional decline is explicit. AI positive cases follow the native automatic accept policy; no unoffered AI decline or strategic victim choice is forced. Rat subtype has no direct observer alias; actual creator-derived Rat registry identity/color/P/T and deathtouch combat are used.']
GAPS[QUEST]+=['Human optional decline is explicit; AI positive cases follow native automatic accept. Source grave/paid activation and pre-cost quest3 receipts establish the printed remove3/sacrifice contract; counters are not read through a departed battlefield ref. Giant subtype has no direct observer alias.']
GAPS[CLAMP]+=['Paid ordinary Equip and ownership restrictions are exercised on owned hosts; opponent death without attachment is a negative control. Re-equipping to an opponent is not attempted.']

def parameters(o,c):
 if c in FOLLOWER_MODES:return dict(csvid=c,source_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),model=FOLLOWER_MODELS[c])
 return dict(csvid=c,source_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),model={ALTAC:'opposing_death_temporary_power_first_strike_haste',BURIAL:'own_death_toughness_lki_life',PRESENCE:'own_death_power_lki_targeted_counters',REAPER:'own_nontoken_death_damage_and_draw',OGRE:'other_nontoken_death_optional_rat_and_deathtouch',QUEST:'death_quest_and_real_three_counter_cashout',CLAMP:'paid_equip_signed_stats_and_attached_death_draw',JUDITH:'other_own_power_lord_and_nontoken_any_target_damage'}[c])

class Board(PaidBoard):
 def __init__(self,c,name,mode,owner,rows,oracle):
  super().__init__(c,name,mode,owner,rows,oracle);self.wallet=[[0]*6,[0]*6];self.tapped={};self.buffs={};self.plus={};self.token_meta={};self.bound=set();self.quest=0;self.altac=0;self.attached=None
  p,q,m=owner,self.foe,mode
  victim_seat=q if m=='opponent_death' or (c==ALTAC and m!='own_death') else p
  victim='Dazzling Ramparts' if c==PRESENCE and m=='zero_power' else 'Wild Mongrel' if c==CLAMP and m!='zero_toughness' else 'Elvish Mystic' if c==CLAMP else 'Wirewood Elf'
  self.add('victim',victim,victim_seat,'battlefield');self.tapped['victim']=0
  self.add('kill_1','Murder',p,'hand')
  if m=='repeat' or c==QUEST:
   self.add('victim_2','Wirewood Elf',victim_seat,'battlefield');self.add('kill_2','Murder',p,'hand');self.tapped['victim_2']=0
  if c==QUEST:
   self.add('victim_3','Wirewood Elf',p,'battlefield');self.add('kill_3','Murder',p,'hand');self.tapped['victim_3']=0
  if m in ('power_lki','toughness_lki'):self.add('growth','Giant Growth',p,'hand')
  if m=='source_removed':self.add('remove','Naturalize',p,'hand')
  if c==PRESENCE:
   if m!='no_recipient':self.add('recipient','Wild Mongrel',p,'battlefield');self.tapped['recipient']=0
   self.add('foreign','Wild Mongrel',q,'battlefield');self.tapped['foreign']=0
  if m=='token_death':self.add('factory','Dragon Fodder',p,'hand')
  if c in (REAPER,CLAMP):
   for i,n in enumerate(('Forest','Island','Mountain','Plains')):self.add(f'deck_{i}',n,p,'library')
  if c==ALTAC and m=='first_strike' or c==OGRE and m=='deathtouch':
   self.add('blocker','Wild Mongrel',q,'battlefield');self.tapped['blocker']=0
  if c==JUDITH:
   self.add('enemy','Wild Mongrel',q,'battlefield');self.tapped['enemy']=0
   if m=='planeswalker':self.add('walker','Jace Beleren',p,'hand')
  self.setup=[(r,p,z,i,8 if z==1 else s) for r,p,z,i,s in self.setup]
 def fund(self,p,pool):super().fund(p,pool);self.wallet[p]=list(pool)
 def alive(self,r):return self.objects[r]['zone']=='battlefield'
 def creature(self,r):return r in self.token_meta or 'Creature' in self.oracle[self.objects[r]['name']]['type_line']
 def stats(self,r):
  if r in self.token_meta:a,b=self.token_meta[r]['power'],self.token_meta[r]['toughness']
  else:o=self.oracle[self.objects[r]['name']];a,b=int(o['power']),int(o['toughness'])
  x,y=self.buffs.get(r,(0,0));a+=x+self.plus.get(r,0);b+=y+self.plus.get(r,0)
  if r=='source' and self.csvid==ALTAC:a+=2*self.altac
  if self.csvid==JUDITH and r!='source' and self.alive('source') and self.objects[r]['player']==self.owner:a+=1
  if r==self.attached and self.alive('source'):a+=1;b-=1
  return a,b
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
  if self.csvid in (OGRE,QUEST):
   token='Rat' if self.csvid==OGRE else 'Zombie Giant'
   count=sum(o['zone']=='battlefield' and o['name']==token and o['player']==self.owner for o in self.objects.values())
   self.emit('assert_zone_multiplicity',player=self.owner,zone=1,index=self.rows[token]['csvid'],value=count)
  for r,o in self.objects.items():
   if not self.alive(r) or (r in self.token_meta and r not in self.bound):continue
   self.observe(r,'in_play',1)
   if r in self.tapped:self.observe(r,'tapped',self.tapped[r])
   if self.creature(r):
    a,b=self.stats(r);self.observe(r,'power',a);self.observe(r,'toughness',b)
    if r in self.plus:self.emit('assert_counter',ref=r,prop='plus1',value=self.plus[r])
   if r in self.token_meta:
    t=self.token_meta[r]
    for prop,v in (('token',1),('color',t['color']),('artifact',0)):
     self.emit('assert_matching_permanents',player=o['player'],index=self.rows[o['name']]['csvid'],prop=prop,value=v)
  if self.csvid==QUEST and self.alive('source'):self.emit('assert_counter',ref='source',prop='quest',value=self.quest)
 def finish(self):self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed');self.emit('assert_stack',value=0)
 def resolve_plain(self):self.emit('resolve');self.emit('refresh')
 def draw(self,count):
  for _ in range(count):self.move(self.library[self.owner][0],'hand')
 def begin_cast(self,r,target=None):
  p=self.objects[r]['player'];self.fund(p,self.cost(r))
  if target:self.emit('choose_target',ref=target,player=p)
  self.emit('cast',ref=r,value=1);self.wallet[p]=[0]*6;self.emit('assert_stack',value=1);self.mana('assert_mana',p)
 def start(self):
  self.emit('turn',player=self.owner);self.fund(0,ZERO);self.fund(1,ZERO);self.begin_cast('source');self.resolve_plain();self.move('source','battlefield');self.tapped['source']=0;self.state();self.finish()
  if self.csvid==JUDITH and self.mode=='planeswalker':
   self.begin_cast('walker');self.resolve_plain();self.move('walker','battlefield');self.emit('assert_counter',ref='walker',prop='loyalty',value=3);self.state();self.finish()
  if self.mode=='token_death':
   self.begin_cast('factory');self.resolve_plain();self.move('factory','graveyard')
   self.spawn('goblin_0','Goblin',1,1,16,0,total=2);self.spawn('goblin_1','Goblin',1,1,16,1);self.state();self.finish()
 def spawn(self,r,n,power,toughness,color,index=0,total=None):
  self.objects[r]=dict(name=n,player=self.owner,zone='battlefield');self.token_meta[r]=dict(power=power,toughness=toughness,color=color);self.tapped[r]=0
  count=sum(o['zone']=='battlefield' and o['player']==self.owner and o['name']==n for o in self.objects.values())
  # One production event may have created all siblings before the first bind.
  self.emit('assert_zone_multiplicity',player=self.owner,zone=1,index=self.rows[n]['csvid'],value=count if total is None else total)
  # A missing real token must remain an ordinary receipt failure, with the
  # intended optional action cleared before any fatal identity gate/replay.
  self.emit('assert_unused_choices',value=0)
  self.emit('bind_permanent_copy',ref=r,player=self.owner,value=self.rows[n]['csvid'],index=index);self.bound.add(r)
 def qualify(self,r):
  p=self.objects[r]['player'];c=self.csvid
  if c==ALTAC:return p==self.foe
  if c in (BURIAL,PRESENCE):return p==self.owner
  if c in (REAPER,JUDITH):return p==self.owner and r not in self.token_meta
  if c==OGRE:return r!='source' and r not in self.token_meta
  if c==QUEST:return True
  return r==self.attached and self.alive('source')
 def prepare_reward(self,r,decline=False):
  match=self.qualify(r) and self.alive('source');power,toughness=self.stats(r)
  if match and self.csvid in (OGRE,QUEST) and self.owner==0 and not decline:self.emit('choose_trigger_source',ref='source',player=self.owner)
  if match and self.csvid==PRESENCE and power>0 and 'recipient' in self.objects:self.emit('choose_target',ref='recipient',player=self.owner)
  if match and self.csvid==JUDITH:
   if self.mode=='creature':self.emit('choose_target',ref='enemy',player=self.owner)
   elif self.mode=='planeswalker':self.emit('choose_target',ref='walker',player=self.owner)
   else:self.emit('choose_player',player=self.owner,value=self.foe)
  return match,power,toughness
 def apply_reward(self,r,planned,decline=False):
  match,power,toughness=planned
  if not match or decline:return
  c=self.csvid
  if c==ALTAC:self.altac+=1
  elif c==BURIAL:self.life[self.owner]+=max(toughness,0)
  elif c==PRESENCE and 'recipient' in self.objects:self.plus['recipient']=self.plus.get('recipient',0)+max(power,0)
  elif c==REAPER:self.life[self.owner]-=1;self.draw(1)
  elif c==OGRE:self.spawn('rat_'+str(sum(v['name']=='Rat' for v in self.objects.values())),'Rat',1,1,2)
  elif c==QUEST:self.quest+=1
  elif c==CLAMP:self.draw(2)
  elif c==JUDITH:
   if self.mode=='creature':self.observe('enemy','damage',1)
   elif self.mode=='planeswalker':self.emit('assert_counter',ref='walker',prop='loyalty',value=2)
   else:self.life[self.foe]-=1
 def kill(self,r='victim',spell='kill_1',decline=False):
  self.begin_cast(spell,r);plan=self.prepare_reward(r,decline);self.resolve_plain();self.move(spell,'graveyard');self.move(r,'ceased' if r in self.token_meta else 'graveyard')
  self.apply_reward(r,plan,decline);self.state();self.finish()
 def grow(self):
  self.begin_cast('growth','victim');self.resolve_plain();self.move('growth','graveyard');self.buffs['victim']=(3,3);self.state();self.finish()
 def remove_source(self):
  self.begin_cast('remove','source');self.resolve_plain();self.move('remove','graveyard');self.move('source','graveyard');self.attached=None;self.state();self.finish()
 def combat(self,r,blocker=None):
  self.emit('begin_attackers');self.emit('attack',ref=r,value=1);self.emit('require_card',ref=r,prop='attacking',value=1);self.tapped[r]=1
  self.emit('finish_attackers');self.resolve_plain();self.finish();self.emit('begin_blockers')
  if blocker:self.emit('block',ref=blocker,other=r,value=1)
  self.emit('advance_combat')
  if blocker and self.csvid==OGRE and self.owner==0:self.emit('choose_trigger_source',ref='source',player=self.owner)
  self.emit('combat_damage');self.resolve_plain();self.emit('end_combat')
  if not blocker:self.life[self.foe]-=self.stats(r)[0]
  elif self.csvid==ALTAC:self.move(blocker,'graveyard');self.altac+=1;self.observe(r,'damage',0)
  else:
   self.move(blocker,'graveyard');self.move(r,'ceased');self.emit('assert_zone_multiplicity',player=self.foe,zone=3,index=self.rows['Wild Mongrel']['csvid'],value=1)
   self.spawn('rat_after','Rat',1,1,2)
  self.state();self.finish()
 def equip(self):
  self.fund(self.owner,[1,0,0,0,0,0]);self.emit('require_can_activate',ref='source',value=1);self.emit('choose_target',ref='victim',player=self.owner)
  self.emit('activate',ref='source',value=1);self.wallet[self.owner]=[0]*6;self.emit('assert_stack',value=1);self.state();self.resolve_plain();self.attached='victim'
  if self.mode=='zero_toughness':self.move('victim','graveyard');self.draw(2);self.attached=None
  self.state();self.finish()
 def main(self):
  c,m=self.csvid,self.mode
  if m in ('toughness_lki','power_lki'):self.grow()
  if c==CLAMP:
   if m not in ('unbound_death','opponent_death'):self.equip()
   if m=='zero_toughness':return
   if m=='source_removed':self.remove_source()
   self.kill();return
  if m=='source_removed':self.remove_source()
  if c==QUEST:
   self.kill('goblin_0' if m=='token_death' else 'victim',decline=m=='decline')
   if m in ('two','three_activate'):self.kill('victim_2','kill_2')
   if m=='three_activate':self.kill('victim_3','kill_3')
   self.emit('require_can_activate',ref='source',value=int(self.quest>=3))
   if m=='three_activate':
    self.emit('activate',ref='source',value=1);self.move('source','graveyard');self.emit('assert_stack',value=1);self.state();self.resolve_plain();self.spawn('giant','Zombie Giant',5,5,2);self.state();self.finish()
   return
  if c==OGRE and m=='deathtouch':
   self.kill();self.emit('advance_turn');self.emit('advance_turn');self.emit('turn',player=self.owner);self.combat('rat_0','blocker');return
  self.kill('source' if m=='source_death' else 'goblin_0' if m=='token_death' else 'victim',decline=m=='decline')
  if m=='repeat':self.kill('victim_2','kill_2')
  if c==ALTAC:
   if m=='haste_attack':self.observe('source','sick',0);self.combat('source')
   elif m=='first_strike':self.combat('source','blocker')
   elif m=='expiry':self.emit('advance_turn');self.altac=0;self.state();self.finish()
 def run(self):
  self.start();cut=len(self.steps);self.main()
  if self.mode=='replay':
   tail=deepcopy(self.steps[cut:]);self.steps[cut:]=[('capture','','','',0,0,0,0,0)]+tail+[('record_state','','','',0,0,0,0,0),('ai_roundtrip','','','',0,0,0,0,0),('restore','','','',0,0,0,0,0)]+deepcopy(tail)+[('assert_recorded_state','','','',0,0,0,0,0)]

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in MODES or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o):raise ValueError('Complete pinned death-reward primary required')
 return parameters(o,c)
def variants(shape):
 c=shape['csvid'];return [f'{m}_{p}' for m in MODES[c] for p in (0,1)]+(['decline_0'] if c in (OGRE,QUEST) else [])
def spec(d,o):
 pin=profiles()['sources'].get((o or {}).get('name'))
 if not pin:raise ValueError('Pinned source required')
 shape=classify(o,pin['registry']['csvid']);v=d.get('variants')
 if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),shape) or d.get('oracle_text')!=o['oracle_text'] or not isinstance(v,list) or not v or any(type(x)is not str for x in v) or len(v)!=len(set(v)) or set(v)-set(variants(shape)):raise ValueError('Exact whole declaration and explicit distinct supported variants required')
 return dict(shape,family=FAMILY)
def validate_witnesses(oracle,rows):
 for role in ('sources','witnesses'):
  for n,p in profiles()[role].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))) or rows[n]['handler'] in (None,'NULL','0','card_dummy'):raise ValueError('Changed implemented source/witness '+n)
 for n,p in profiles()['tokens'].items():
  if rows.get(n)!=p['registry']:raise ValueError('Changed real native token identity '+n)
def label(c,m,p):return f'{PREFIX}_{c}_{m}_{p}'
def expand(name,c,d,shape,selected,rows,oracle):
 validate_witnesses(oracle,rows);ids={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  m,p=v.rsplit('_',1);b=Board(c,name,m,int(p),rows,oracle);b.run()
  out.append(dict(name=label(c,m,int(p)),card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=ids[i],player=p,zone=zones[z],**({'state':['untapped']} if s==8 else {'state':['tapped']} if s==1 else {})) for r,p,z,i,s in b.setup],steps=list(operations(b.steps)),
   _recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines(),untested_components=GAPS[c])))
 return out

# Append-only follower routing; the calibrated eight retain their exact generator.
from death_event_reward_riders_followers import MODES as FOLLOWER_MODES,MODELS as FOLLOWER_MODELS,GAPS as FOLLOWER_GAPS,Board as FollowerBoard
_PilotBoard=Board
MODES.update(FOLLOWER_MODES)
GAPS.update(FOLLOWER_GAPS)
def Board(c,name,mode,owner,rows,oracle):
 return FollowerBoard(c,name,mode,owner,rows,oracle) if c in FOLLOWER_MODES else _PilotBoard(c,name,mode,owner,rows,oracle)

_base_operations=operations
def operations(raw):
 for item in raw:
  if item[0]=='begin_required_attackers':yield step(item[0])
  else:yield from _base_operations([item])
