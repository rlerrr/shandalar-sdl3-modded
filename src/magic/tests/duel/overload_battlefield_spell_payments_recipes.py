"""Real normal/Overload casts with exact alternative costs and whole effects."""
from functools import lru_cache
from pathlib import Path
import json,re
from death_counter_trigger_recipes import exact
from spell_additional_payment_effects_recipes import Board as PaidBoard,action as inherited_action,TOKEN_NAMES
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from activated_graveyard_retrieval_recipes import setup_record
from recipes import cost_from_oracle
FAMILY='overload_battlefield_spell_payments';PREFIX='OverloadBattlefieldSpellPaymentsRecipe';SEED=9014
PROFILE=Path(__file__).with_name('data')/'overload_battlefield_spell_payments_wave9_profiles.json'
TRICK,DRAGON,DYNA,SPASM,PORTAL,VANDAL=12679,13144,12715,12839,12848,12864
SOURCES={TRICK:'return_to_ravnica.c',DRAGON:'dragons_maze.c',DYNA:'return_to_ravnica.c',SPASM:'return_to_ravnica.c',PORTAL:'return_to_ravnica.c',VANDAL:'return_to_ravnica.c'}
COMMON=('normal','overload','empty_overload','short','countered')
MODES={TRICK:COMMON+('forced_attack','expiry'),DRAGON:COMMON+('combat','expiry'),DYNA:COMMON+('combat','expiry'),SPASM:COMMON+('x0','flying'),PORTAL:COMMON+('combat','expiry'),VANDAL:COMMON+('indestructible','foreign_owner')}
GAPS={str(c):['Both-affordable AI mode choice is not controlled: actual AI Overload scenes make normal targeting unavailable with printed protection. Only an actually offered human two-option menu receives an explicit intent. The independent human/AI same-budget draft is held, never treated as an AI failure.'] for c in SOURCES}
GAPS[str(SPASM)]+=['OverloadX0 with onlyRR, and an unaffordable chosen double-X, remain explicit held drafts: existing source minimum-cost gate can suppress the numeric request, and no guessed/unoffered X is queued. NormalX0 and actual normal/Overload1/2 payments remain active.']
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(record,cid):
 pin=profiles()['sources'].get(record.get('name',''))
 if cid not in SOURCES or not pin or pin['registry']['csvid']!=cid or not exact(record,pin['oracle']):raise ValueError('whole pinned Overload card required')
 found=re.search(r'Overload ((?:\{[^}]+\})+)',record['oracle_text'])
 if not found or 'Overload' not in record.get('keywords',[]):raise ValueError('printed Overload cost required')
 other=found[1]
 return dict(csvid=cid,printed_cost=record['mana_cost'],overload_cost=other,normal_payment=cost_from_oracle(dict(record,mana_cost=record['mana_cost'].replace('{X}',''))),overload_payment=cost_from_oracle(dict(record,mana_cost=other.replace('{X}',''))),oracle_text=record['oracle_text'],keywords=record['keywords'])
def variants(s):return [m+'_'+str(p) for m in MODES[s['csvid']] for p in (0,1)]
def require_variants(s,v):
 if not exact(v,variants(s)):raise ValueError('complete bounded Overload variants required')
def spec(d,record):
 pin=profiles()['sources'].get(record.get('name','')) if record else None
 if not pin:raise ValueError('pinned source required')
 s=classify(record,pin['registry']['csvid'])
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(s,d.get('params')) or d.get('oracle_text')!=record['oracle_text']:raise ValueError('exact whole version2 Overload card required')
 require_variants(s,d.get('variants'));return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 pin=profiles()
 if set(pin)!={'sources','witnesses','runtime_tokens'} or set(SOURCES)!={v['registry']['csvid'] for v in pin['sources'].values()}:raise ValueError('complete source profile required')
 for n,v in (pin['sources']|pin['witnesses']).items():
  if not exact(v,dict(oracle=oracle.get(n),registry=rows.get(n))) or v['registry']['kind']!='card' or oracle[n]['layout']!='normal':raise ValueError('source/witness drift: '+n)
  if n in pin['sources']:classify(oracle[n],v['registry']['csvid'])
 if set(pin['runtime_tokens'])!=TOKEN_NAMES or any(not exact(rows.get(n),v['registry']) for n,v in pin['runtime_tokens'].items()):raise ValueError('zero-only compatibility identity drift')
def action(s,zones):
 if s[0]=='begin_required_attackers':return dict(op=s[0])
 if s[0]=='can_finish_attackers':return dict(op=s[0],value=s[5])
 return inherited_action(s,zones)
class Board(PaidBoard):
 def build(self):
  c,m,p,q=self.csvid,self.mode,self.owner,self.foe;self.pump={};self.forms=[];self.subjects=[];self.overloaded=m not in ('normal','countered','combat','x0','flying');self.x=0 if m=='x0' else 1 if m in ('normal','countered') else 2
  self.protected=self.overloaded and (p==1 or m in ('short','forced_attack')) and m!='empty_overload'
  if m=='countered':self.add('counter','Counterspell',q,'hand')
  if c==VANDAL:
   self.add('own_artifact','Spellbook',p,'battlefield');self.add('nonartifact','Squire',q,'battlefield')
   if m!='empty_overload':
    self.add('victim','Darksteel Myr' if m=='indestructible' else 'Spellbook',q,'battlefield',opponent_owned=m=='foreign_owner');self.add('second','Sol Ring',q,'battlefield');self.subjects=['victim','second']
    if self.protected:self.add('abunas','Leonin Abunas',q,'battlefield')
  elif c==SPASM:
   self.add('own','Squire',p,'battlefield');self.add('flyer','Suntail Hawk',q,'battlefield')
   if m!='empty_overload':
    self.add('victim','Kodama of the North Tree' if self.protected else 'Grizzly Bears',q,'battlefield');self.add('second','Primal Huntbeast' if self.protected else 'Wall of Stone',q,'battlefield');self.subjects=['victim','second']
  elif c==TRICK:
   self.add('own','Squire',p,'battlefield')
   if m!='empty_overload':
    self.add('victim','Sphinx of Jwar Isle' if self.protected else 'Grizzly Bears',q,'battlefield');self.add('second','Kodama of the North Tree' if self.protected else 'Hill Giant',q,'battlefield');self.subjects=['victim','second']
   if m=='forced_attack':self.add('unable','Primal Huntbeast',q,'battlefield');self.add('icy','Icy Manipulator',q,'battlefield');self.subjects+=['unable']
  else:
   self.add('foe','Squire',q,'battlefield')
   if m!='empty_overload':
    self.add('victim','Sphinx of Jwar Isle' if self.protected else 'Fyndhorn Elves' if c==DRAGON else 'Grizzly Bears',p,'battlefield');self.add('second','Kodama of the North Tree' if self.protected else 'Squire',p,'battlefield');self.subjects=['victim','second']
   if m=='combat':self.add('blocker','Grizzly Bears',q,'battlefield')
   if c==DRAGON and m=='overload':self.add('growth','Giant Growth',p,'hand')
 def observe(self,r,prop,value):
  if prop in ('power','toughness'):
   if r in self.forms:value=4
   value+=self.pump.get(r,(0,0))[0 if prop=='power' else 1]
  super().observe(r,prop,value)
 def state(self):
  super().state()
  for r in self.forms:
   if self.objects[r]['zone']!='battlefield':continue
   self.observe(r,'color',20);self.emit('assert_matching_permanents',player=self.objects[r]['player'],index=self.rows[self.objects[r]['name']]['csvid'],prop='subtype_Dragon',value=1)
   if self.objects[r]['name']=='Fyndhorn Elves':self.emit('assert_matching_permanents',player=self.owner,index=self.rows['Fyndhorn Elves']['csvid'],prop='subtype_Elf',value=0)
 def fee(self):
  s=classify(self.oracle[self.name],self.csvid);cost=list(s['overload_payment' if self.overloaded else 'normal_payment'])
  if self.csvid==SPASM:cost[0]+=(2 if self.overloaded else 1)*self.x
  return cost
 def begin(self):
  for p in (0,1):self.fund(p,ZERO)
  self.current=self.foe if self.csvid==TRICK else self.owner;self.emit('turn',player=self.current);self.emit('present_ai_dialogs',value=1);self.state()
 def mature(self):
  for _ in range(2):
   for p in (0,1):self.fund(p,ZERO)
   self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current)
   for r,o in self.objects.items():
    if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=False
  self.emit('turn',player=self.current)
 def input(self):
  if self.overloaded:
   if self.owner==1 or (not self.protected and self.mode!='empty_overload'):self.emit('choose_dialog',player=self.owner,value=0)
   if self.csvid==SPASM:self.emit('choose_x',player=self.owner,value=self.x)
  else:
   if self.csvid==SPASM:self.emit('choose_x',player=self.owner,value=self.x)
   self.emit('choose_target',ref='victim',player=self.owner)
 def effects(self):
  affected=self.subjects if self.overloaded else ['victim']
  for r in affected:
   if self.csvid==VANDAL:
    if 'Indestructible' not in self.oracle[self.objects[r]['name']].get('keywords',[]):self.move(r,'graveyard')
   elif self.csvid==SPASM:
    self.damage[r]=self.x
    if self.x>=int(self.oracle[self.objects[r]['name']]['toughness']):self.move(r,'graveyard')
   elif self.csvid==DRAGON:self.forms.append(r)
   else:self.pump[r]=(-2 if self.csvid==TRICK else 2 if self.csvid==DYNA else 1,0)
 def play(self):
  p,q=self.owner,self.foe;fee=self.fee()
  if self.mode=='short':
   if self.csvid==SPASM:fee[4]-=1
   else:fee[0]-=1
  self.fund(p,fee)
  if self.mode=='short':self.emit('cast',ref='source',value=0);self.emit('assert_stack',value=0);self.state();return
  self.input();self.emit('cast',ref='source',value=1);self.pools[p]=list(ZERO);self.move('source','pending');self.emit('assert_stack',value=1);self.observe('source','in_hand',0);self.state();self.emit('announce_spell',ref='source')
  if self.mode=='countered':
   self.fund(q,[0,0,2,0,0,0]);self.emit('cast_response',ref='counter',value=1);self.pools[q]=list(ZERO);self.emit('resolve_response');self.emit('refresh');self.move('counter','graveyard')
  else:self.finish();self.effects()
  self.move('source','graveyard');self.emit('assert_stack',value=0);self.state()
 def growth(self):
  self.fund(self.owner,[0,0,0,1,0,0]);self.emit('choose_target',ref='victim',player=self.owner);self.emit('cast',ref='growth',value=1);self.pools[self.owner]=list(ZERO);self.finish();self.move('growth','graveyard');self.pump['victim']=(3,3);self.state()
 def force_attack(self):
  self.emit('begin_required_attackers');self.emit('can_finish_attackers',value=0)
  for r in ('victim','second'):self.emit('attack',ref=r,value=1);self.tapped[r]=True
  self.emit('can_finish_attackers',value=1);self.emit('finish_attackers');self.finish()
  for r in ('victim','second'):self.observe(r,'attacking',1)
  self.observe('unable','attacking',0);self.observe('unable','tapped',1);self.state()
 def combat(self):
  self.emit('begin_attackers');self.emit('attack',ref='victim',value=1);self.tapped['victim']=True
  paired=self.csvid in (DRAGON,PORTAL)
  if paired:self.emit('attack',ref='second',value=1);self.tapped['second']=True
  self.emit('finish_attackers');self.finish();self.emit('begin_blockers')
  if paired:self.emit('block',ref='blocker',other='victim',value=0);self.emit('block',ref='blocker',other='second',value=1)
  self.emit('advance_combat');self.emit('combat_damage');self.finish();self.emit('end_combat');self.life[self.foe]-=4 if self.csvid in (DRAGON,DYNA) else 3
  if paired:self.move('second','graveyard');self.damage['blocker']=1
  self.state()
 def expiry(self):
  for p in (0,1):self.fund(p,ZERO)
  self.emit('advance_turn');self.current=1-self.current;self.pump.clear();self.forms.clear();self.state()
 def run(self):
  self.begin()
  if self.csvid==DRAGON or self.mode in ('combat','forced_attack'):self.mature()
  if self.mode=='forced_attack':
   q=self.foe;self.fund(q,[1,0,0,0,0,0]);self.emit('choose_target',ref='unable',player=q);self.emit('activate',ref='icy',value=1);self.pools[q]=list(ZERO);self.tapped['icy']=True;self.finish();self.tapped['unable']=True;self.state()
  if self.csvid==DRAGON and self.objects.get('victim',{}).get('name')=='Fyndhorn Elves':self.emit('can_activate',ref='victim',value=1)
  self.play()
  if self.mode=='short':return
  if self.csvid==DRAGON and self.mode!='countered' and self.objects.get('victim',{}).get('name')=='Fyndhorn Elves':self.emit('can_activate',ref='victim',value=0)
  if self.csvid==DRAGON and self.mode=='overload':self.growth()
  if self.mode=='forced_attack':self.force_attack()
  if self.mode=='combat':self.combat()
  if self.mode=='expiry':
   self.expiry()
   if self.csvid==DRAGON and self.objects.get('victim',{}).get('name')=='Fyndhorn Elves':self.emit('can_activate',ref='victim',value=1)
  if self.mode=='normal' and self.owner==0:
   steps=list(self.steps);blank=('','','',0,0,0,0,0);self.steps=[('capture',*blank),*steps,('record_state',*blank),('restore',*blank),*steps,('assert_recorded_state',*blank)]
def trial(cid,name,variant,rows,oracle):
 mode,p=variant.rsplit('_',1);b=Board(cid,name,mode,int(p),rows,oracle);b.run();return b
def expand(name,cid,d,s,v,rows,oracle):
 require_variants(s,v);validate_witnesses(oracle,rows);zones={k:n for n,k in ZONES.items()};names={r['csvid']:n for n,r in rows.items()};out=[]
 for variant in v:
  b=trial(cid,name,variant,rows,oracle);out.append(dict(name=f'{PREFIX}_{cid}_{variant}',card=name,fixture='empty_main',seed=SEED,setup=[setup_record(r,zones,names) for r in b.setup],steps=[action(r,zones) for r in b.steps],_recipe=dict(family=FAMILY,version=2,variant=variant,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[str(cid)])))
 return out

# Calibrated84 above remains byte-exact; numeric follower opts in below.
PILOT_IDS=frozenset(SOURCES)
DOWNSIZE=12707
SOURCES[DOWNSIZE]='return_to_ravnica.c'
MODES[DOWNSIZE]=COMMON+('no_attack_requirement','expiry')
GAPS[str(DOWNSIZE)]=['Exact opponent-creature minus4 numeric branch: no must-attack rider is added. The existing actual AI sole-legal alternative menu requires option0; ambiguous both-affordable AI choice remains held.']
class NumericFollowerBoard(Board):
 def build(self):
  m,p,q=self.mode,self.owner,self.foe;self.pump={};self.forms=[];self.subjects=[];self.x=0;self.overloaded=m not in ('normal','countered');self.protected=self.overloaded and (p==1 or m=='short') and m!='empty_overload'
  if m=='countered':self.add('counter','Counterspell',q,'hand')
  self.add('own','Squire',p,'battlefield')
  if m!='empty_overload':
   self.add('victim','Kodama of the North Tree' if self.protected else 'Scaled Wurm',q,'battlefield');self.add('second','Sphinx of Jwar Isle' if self.protected else 'Rumbling Baloth',q,'battlefield');self.subjects=['victim','second']
 def begin(self):
  for p in (0,1):self.fund(p,ZERO)
  self.current=self.foe;self.emit('turn',player=self.current);self.emit('present_ai_dialogs',value=1);self.state()
 def effects(self):
  for r in self.subjects if self.overloaded else ['victim']:self.pump[r]=(-4,0)
 def run(self):
  if self.mode!='no_attack_requirement':return super().run()
  self.begin();self.mature();self.play();self.emit('begin_required_attackers');self.emit('can_finish_attackers',value=1);self.emit('finish_attackers');self.finish()
  for r in self.subjects:self.observe(r,'attacking',0)
  self.state()
def trial(cid,name,variant,rows,oracle):
 mode,p=variant.rsplit('_',1);b=(NumericFollowerBoard if cid==DOWNSIZE else Board)(cid,name,mode,int(p),rows,oracle);b.run();return b
