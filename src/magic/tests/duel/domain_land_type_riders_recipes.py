"""Real controlled basic-land-type union and whole printed Domain riders."""
from functools import lru_cache
from pathlib import Path
import json,re
from recipes import step
from death_counter_trigger_recipes import exact
from upkeep_mandatory_payments_recipes import PaidBoard,ZERO,ZONES
from revealed_library_permanent_entry_recipes import _PilotBoard as ReceiptBoard
from modal_selected_effect_sets_recipes import operations as inherited_operations
FAMILY='domain_land_type_riders';PREFIX='DomainLandTypeRidersRecipe';SEED=9019
PROFILE=Path(__file__).parent/'data'/f'{FAMILY}_wave9_profiles.json'
FLAMES,RIOTERS,BORDERS,MIGRATION,DRACO,VOICES,GEOSCOPE=1590,1619,4965,5052,5222,10227,16622
CONTROLS={FLAMES:'creature_0',RIOTERS:'transition_0',BORDERS:'both_upkeeps_0',MIGRATION:'birds_flying_0',DRACO:'pay_upkeep_0',VOICES:'discard_two_0',GEOSCOPE:'mixed_0'}
MODES={c:{0:(v[:-2],),1:()} for c,v in CONTROLS.items()}
TYPES=('Plains','Island','Swamp','Mountain','Forest')
GAPS={c:[
 'Whole pinned Domain Oracle is independent of native count_domain: count distinct BASIC LAND TYPES among actual lands controlled, including dual-type nonbasics. Duplicates, Basic supertype and colors produced are not extra types. No domain/cache/type/history injection.',
 'All successful ordinary Sorcery/Creature/Enchantment casts use an actual legal active main turn. Both fixture pools are explicitly cleared. Actual lands count toward affordability: tapped setup lands cannot subsidize spell-shortage probes; real upkeep untaps them and those usable sources must be counted.',
 'No mandated AI optional payment/discard identity/produced-color vector. Use actual human offered inputs or outcome-invariant homogeneous hands. Unsupported Automatic choices remain held, never rules-knowns.',
 'Observe actual completed damage boundaries and real owner zones. Pending Damage901 or stack0 is insufficient to certify a missed damage rule. Any later necessary paid carrier is a separate explicit action with cost/hand/damage accounting.',
 'Fresh seeded and unforced generation must preserve deterministic BODY/FULL. Arbitrary multiplayer, visual information and unrestricted priority remain unobserved.'
 ] for c in MODES}
GAPS[DRACO]+=['Printed Flying is proved by real combat after a real own upkeep. Pay upkeep/Decline are optional; actor1 uncontrolled acceptance/sacrifice is held. Both printed16 reduction and upkeep10 reduction must use current controller types, with every usable land counted.']
GAPS[GEOSCOPE]+=['Actual paid artifact tapped entry, real untap and immediate stack0 mana are independent receipts. Human any-combination uses the real color chooser once per produced unit. Actor1 a particular unoffered color vector and raw zero-output AI availability remain separate holds; Oracle human zero-output legality is retained.']
GAPS[VOICES]+=['Target player makes actual nonrandom discard choices. Homogeneous Forest hands make automated legal choices outcome-invariant. No target/caster chooser-role substitution or expectation of a particular arbitrary AI card.']
GAPS[MIGRATION]+=['Actual native Bird tokens are blue1/1 with Flying. Generated identity/controller/count and completed flying combat are observed; no spawn helper or seeded token substitutes for the printed spell. Dead tokens cease rather than remain in a settled graveyard.']
GAPS[RIOTERS]+=['Live star P/T is independently calculated from real controlled land Oracle subtypes. Actual legal land play and actual paid land bounce establish changes; a zero-type0/0 death is checked by physical owner grave receipts, never a stale live ref.']

class Board(ReceiptBoard):
 def __init__(self,c,name,mode,owner,rows,oracle):
  PaidBoard.__init__(self,c,name,mode,owner,rows,oracle)
  self.wallet=[list(ZERO),list(ZERO)];self.owners={'source':owner};self.tapped={};self.damage={};self.plus={};self.buffs={};self.permanent_buffs={};self.zombies=set();self.token_meta={};self.bound=set();self.athreos_creature=False;self.haunted=False;self.current=owner;self.ordered=[True,True];self.shuffles=[0,0];self.shuffle_known=[True,True]
  self.build()
  self.setup=[(r,p,z,i,1 if self.tapped.get(r) else 8) if z==1 else (r,p,z,i,f) for r,p,z,i,f in self.setup]
  for r,o in self.objects.items():
   self.owners.setdefault(r,o['player'])
   if o['zone']=='battlefield':self.tapped.setdefault(r,0)
 def deck(self,p,names):
  for i,n in enumerate(names):self.add(f'deck{p}_{i}',n,p,'library')
 def lands(self,p,names):
  for i,n in enumerate(names):r=f'land{p}_{i}';self.add(r,n,p,'battlefield');self.tapped[r]=1
 def build(self):
  p,q,c=self.owner,self.foe,self.csvid
  if c==DRACO:self.lands(p,['Forest']+['Wastes']*8)
  elif c==BORDERS:self.lands(p,['Forest']);self.lands(q,['Volcanic Island']);self.add('remove','Naturalize',p,'hand')
  elif c==VOICES:self.lands(p,['Volcanic Island'])
  else:self.lands(p,['Volcanic Island','Forest'])
  if c in (FLAMES,DRACO,MIGRATION):self.add('blocker','Armored Cancrix',q,'battlefield')
  if c==RIOTERS:self.add('new_land','Plains',p,'hand');self.add('answer','Boomerang',p,'hand')
  if c==VOICES:
   for i in range(3):self.add(f'hand{i}','Forest',q,'hand')
  self.deck(p,['Island','Mountain','Plains','Swamp']);self.deck(q,['Mountain','Plains','Swamp','Island'])
 def domain(self,p):
  found=set()
  for o in self.objects.values():
   if o['zone']!='battlefield' or o['player']!=p or 'Land' not in self.oracle[o['name']]['type_line']:continue
   text=self.oracle[o['name']]['type_line'].split('â€”')[-1]
   found.update(t for t in TYPES if re.search(r'\b'+t+r'\b',text))
  return len(found)
 def stats(self,r):
  if r=='source' and self.csvid==RIOTERS:return (self.domain(self.objects[r]['player']),)*2
  return super().stats(r)
 def cost(self,r):
  if r=='source' and self.csvid==DRACO:return [max(0,16-2*self.domain(self.owner)),0,0,0,0,0]
  return super().cost(r)
 def main(self):self.emit('turn',player=self.current)
 def source(self,*,target=None,player_target=None):
  self.fund(self.owner,self.cost('source'))
  if target:self.emit('choose_target',ref=target,player=self.owner)
  if player_target is not None:self.emit('choose_player',player=self.owner,value=player_target)
  self.emit('cast',ref='source',value=1);self.move('source','stack');self.wallet[self.owner]=list(ZERO);self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',self.owner)
 def permanent(self,tapped=0):
  self.source();self.resolve_plain();self.enter('source',tapped=tapped);self.done()
 def hit(self,r,n):
  self.damage[r]=self.damage.get(r,0)+n
  if self.damage[r]>=self.stats(r)[1]:self.move(r,'graveyard');self.damage.pop(r,None)
 def next_upkeep(self,p):
  for _ in range(2 if self.current==p else 1):self.advance()
  self.emit('untap_step',player=p)
  for r,o in self.objects.items():
   if self.alive(r) and o['player']==p:self.tapped[r]=0
 def upkeep(self,p):self.emit('upkeep_step',player=p);self.resolve_plain()
 def attack_flying(self,r):
  self.emit('begin_attackers');self.emit('attack',ref=r,value=1);self.tapped[r]=1;self.emit('finish_attackers');self.resolve_plain();self.emit('begin_blockers');self.emit('block',ref='blocker',other=r,value=0);self.emit('advance_combat');self.emit('assert_card',ref=r,prop='blocked',value=0);self.emit('combat_damage');self.resolve_plain();self.emit('end_combat');self.life[self.foe]-=self.stats(r)[0];self.done()
 def flames(self):
  self.source(target='blocker');self.settle();self.hit('blocker',self.domain(self.owner));self.done()
 def rioters(self):
  self.permanent();self.emit('play_land',ref='new_land',value=1);self.emit('resolve');self.emit('refresh');self.enter('new_land');self.done()
  self.actual_cast('answer','land'+str(self.owner)+'_0');self.move('land'+str(self.owner)+'_0','hand');self.done()
 def birds(self):
  qty=self.domain(self.owner);self.source();self.settle()
  for i in range(qty):
   r=f'bird{i}';self.objects[r]=dict(name='Bird',player=self.owner,zone='battlefield');self.owners[r]=self.owner;self.tapped[r]=0;self.token_meta[r]=dict(power=1,toughness=1,color=4)
   self.emit('bind_permanent_copy',ref=r,player=self.owner,value=self.rows['Bird']['csvid'],index=i)
   for prop,value in (('token',1),('power',1),('toughness',1),('color',4),('subtype_Bird',1)):self.emit('assert_card',ref=r,prop=prop,value=value) if prop in ('power','toughness') else self.emit('assert_matching_permanents',player=self.owner,index=self.rows['Bird']['csvid'],prop=prop,value=value)
  self.done();self.ready(self.owner);self.attack_flying('bird0')
 def voices(self):
  q=self.foe;amount=min(self.domain(self.owner),3);self.source(player_target=q)
  if q==0:
   for _ in range(amount):self.emit('choose_zone_card',player=q,value=self.rows['Forest']['csvid'])
  self.settle()
  for i in range(amount):self.move(f'hand{i}','graveyard')
  self.done()
 def draco(self):
  self.permanent();self.next_upkeep(self.owner);fee=max(0,10-2*self.domain(self.owner));assert fee==8;self.emit('choose_dialog',player=self.owner,value=0)
  for i in range(1,9):self.emit('choose_mana_source',ref=f'land{self.owner}_{i}');self.tapped[f'land{self.owner}_{i}']=1
  self.upkeep(self.owner);self.mana('assert_mana',self.owner);self.done();self.main();self.attack_flying('source')
 def geoscope(self):
  self.permanent(tapped=1);self.emit('activate',ref='source',value=0);self.done();self.ready(self.owner)
  for color in (1,2,3):self.emit('choose_color',player=self.owner,value=color)
  self.emit('activate',ref='source',value=1);self.tapped['source']=1;self.wallet[self.owner]=[0,1,1,1,0,0];self.emit('assert_stack',value=0);self.done()
 def borders(self):
  self.permanent()
  for p in (self.foe,self.owner):self.next_upkeep(p);self.upkeep(p);self.life[p]+=self.domain(p)-3;self.done()
  self.main();self.actual_cast('remove','source');self.move('source','graveyard');self.done();self.next_upkeep(self.foe);self.upkeep(self.foe);self.done()
 def run(self):
  self.begin();{FLAMES:self.flames,RIOTERS:self.rioters,MIGRATION:self.birds,VOICES:self.voices,DRACO:self.draco,GEOSCOPE:self.geoscope,BORDERS:self.borders}[self.csvid]()

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,source_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),model='actual_controlled_basic_land_type_union_with_whole_Domain_riders')
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in MODES or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole pinned normal Domain source required')
 return parameters(o,c)
def variants(s):return [m+'_'+str(p) for p in (0,1) for m in MODES[s['csvid']][p]]
def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None;v=d.get('variants')
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or not isinstance(v,list) or not v or len(v)!=len(set(v)) or set(v)-set(variants(s)):raise ValueError('Exact explicit Domain declaration required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for role in ('sources','witnesses'):
  for n,p in profiles()[role].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned '+n)
def operations(raw):
 for x in raw:
  if x[0]=='play_land':yield step(x[0],ref=x[1],value=x[5])
  elif x[0]=='upkeep_step':yield step(x[0],player=x[4])
  elif x[0]=='choose_mana_source':yield step(x[0],ref=x[1])
  else:yield from inherited_operations([x])
def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);ids={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  mode,p=v.rsplit('_',1);b=Board(c,name,mode,int(p),rows,oracle);b.run();out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=ids[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines(),untested_components=GAPS[c])))
 return out

# Complete released pilot matrix. Calibrated controls keep their exact class.
from copy import deepcopy
_ControlBoard=Board
MODES={
 FLAMES:{0:('creature','player','planeswalker','zero','duplicate','dual','opposing_only','lost_target','land_response','countered','short','replay'),1:('creature','player','planeswalker','zero','duplicate','dual','opposing_only','lost_target','land_response','countered','short','replay')},
 RIOTERS:{0:('transition','five','zero','duplicate','opposing_only','combat','countered','short','replay'),1:('transition','five','zero','duplicate','opposing_only','combat','countered','short','replay')},
 MIGRATION:{0:('birds_flying','zero','duplicate','dual','opposing_only','land_response','countered','short','replay'),1:('birds_flying','zero','duplicate','dual','opposing_only','land_response','countered','short','replay')},
 VOICES:{0:('discard_two','five','zero','own_target','short_hand','opposing_only','countered','short','replay'),1:('discard_two','five','zero','own_target','short_hand','opposing_only','countered','short','replay')},
 DRACO:{0:('pay_upkeep','five','zero','duplicate','decline','unpaid','zero_upkeep','countered','short','replay'),1:('five','zero','duplicate','unpaid','countered','short')},
 GEOSCOPE:{0:('mixed','five','zero','duplicate','opposing_only','repeat','countered','short','replay'),1:('entry_tapped','countered','short')},
 BORDERS:{0:('both_upkeeps','zero','five','duplicate','repeat','source_removed','countered','short','replay'),1:('both_upkeeps','zero','five','duplicate','repeat','source_removed','countered','short','replay')},
}

class PilotBoard(_ControlBoard):
 def __init__(self,c,name,mode,owner,rows,oracle):
  self.key=('player' if c==FLAMES else 'pay_upkeep' if c==DRACO else 'mixed' if c==GEOSCOPE else 'both_upkeeps' if c==BORDERS else 'five') if mode=='replay' else mode
  self.loyalty={};super().__init__(c,name,mode,owner,rows,oracle)
 def build(self):
  p,q,c,k=self.owner,self.foe,self.csvid,self.key
  if c==DRACO and k in ('pay_upkeep','decline'):
   self.lands(p,['Forest']+['Wastes']*8)
  elif c==BORDERS and k in ('both_upkeeps','source_removed','repeat'):
   self.lands(p,['Forest']);self.lands(q,['Volcanic Island'])
  elif k in ('zero','unpaid'):pass
  elif k=='opposing_only':self.lands(p,['City of Brass']);self.lands(q,['Forest','Island','Swamp','Mountain','Plains'])
  elif k=='duplicate':self.lands(p,['Forest','Snow-Covered Forest','Forest'])
  elif k in ('dual','transition','creature','birds_flying','mixed','entry_tapped') or c==GEOSCOPE and k in ('repeat','countered','short'):
   self.lands(p,['Volcanic Island','Forest'])
  elif k=='discard_two':self.lands(p,['Volcanic Island'])
  else:self.lands(p,['Forest','Island','Swamp','Mountain','Plains'])
  if c==FLAMES:
   if k=='planeswalker':self.add('walker','Jace Beleren',q,'hand')
   elif k in ('creature','lost_target'):self.add('blocker','Armored Cancrix',q,'battlefield')
  if c==RIOTERS and k=='transition':self.add('new_land','Plains',p,'hand');self.add('answer','Boomerang',p,'hand')
  if c==RIOTERS and k=='combat':self.add('blocker','Armored Cancrix',q,'battlefield')
  if c==MIGRATION and k=='birds_flying' or c==DRACO and k=='pay_upkeep':self.add('blocker','Armored Cancrix',q,'battlefield')
  if c in (FLAMES,MIGRATION) and k in ('land_response','lost_target'):self.add('answer','Boomerang',p,'hand')
  if c==VOICES:
   target=p if k=='own_target' else q
   for i in range(2 if k=='short_hand' else 7):self.add(f'hand{i}','Forest',target,'hand')
  if c==BORDERS and k in ('both_upkeeps','source_removed','repeat'):self.add('remove','Naturalize',p,'hand')
  if self.mode=='countered':self.add('counter','Counterspell',q,'hand')
  self.deck(p,['Island','Mountain','Plains','Swamp']);self.deck(q,['Mountain','Plains','Swamp','Island'])
 def done(self):
  super().done()
  for r,n in sorted(self.loyalty.items()):
   if self.alive(r):self.emit('assert_counter',ref=r,prop='loyalty',value=n)
 def witnesses(self):
  if 'walker' not in self.objects:return
  self.ready(self.foe);self.actual_cast('walker');self.enter('walker',self.foe);self.loyalty['walker']=int(self.oracle['Jace Beleren']['loyalty']);self.done();self.ready(self.owner)
 def source(self,*,target=None,player_target=None):
  assert self.current==self.owner,'ordinary Source cast requires actual active own main turn'
  fee=self.cost('source')
  if self.mode=='short':fee[0]-=1
  self.fund(self.owner,fee)
  if self.mode=='short':self.emit('cast',ref='source',value=0);self.done();return False
  if target:self.emit('choose_target',ref=target,player=self.owner)
  if player_target is not None:self.emit('choose_player',player=self.owner,value=player_target)
  self.emit('cast',ref='source',value=1);self.move('source','stack');self.wallet[self.owner]=list(ZERO);self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',self.owner)
  if self.mode=='countered':self.counter();return False
  return True
 def permanent(self,tapped=0):
  if not self.source():return False
  self.resolve_plain()
  if self.csvid==RIOTERS and self.domain(self.owner)==0:self.move('source','graveyard')
  else:self.enter('source',tapped=tapped)
  self.done();return True
 def response(self,r):
  self.fund(self.owner,self.cost('answer'));self.emit('choose_target',ref=r,player=self.owner);self.emit('cast_response',ref='answer',value=1);self.wallet[self.owner]=list(ZERO);self.emit('assert_stack',value=2);self.emit('resolve_response');self.emit('refresh');self.move('answer','graveyard');self.move('source','graveyard');self.move(r,'hand')
 def flames(self):
  k=self.key;target='walker' if k=='planeswalker' else 'blocker' if k in ('creature','lost_target') else None
  if not self.source(target=target,player_target=self.foe if target is None else None):return
  if k=='lost_target':self.response('blocker');self.done();return
  if k=='land_response':self.response(f'land{self.owner}_2')
  else:self.settle()
  amount=self.domain(self.owner)
  if target=='walker':
   self.loyalty['walker']-=amount
   if self.loyalty['walker']<=0:self.move('walker','graveyard')
  elif target:self.hit(target,amount)
  else:self.life[self.foe]-=amount
  self.done()
 def rioters(self):
  if not self.permanent() or not self.alive('source'):return
  if self.key=='transition':
   self.emit('play_land',ref='new_land',value=1);self.emit('resolve');self.emit('refresh');self.enter('new_land');self.done();self.actual_cast('answer',f'land{self.owner}_0');self.move(f'land{self.owner}_0','hand');self.done();return
  if self.key=='combat':
   self.ready(self.owner);self.emit('begin_attackers');self.emit('attack',ref='source',value=1);self.tapped['source']=1;self.emit('finish_attackers');self.resolve_plain();self.emit('begin_blockers');self.emit('block',ref='blocker',other='source',value=1);self.emit('advance_combat');self.emit('combat_damage');self.resolve_plain();self.emit('end_combat');self.move('blocker','graveyard');self.damage['source']=2;self.done()
 def birds(self):
  if not self.source():return
  if self.key=='land_response':self.response(f'land{self.owner}_2')
  else:self.settle()
  qty=self.domain(self.owner)
  for i in range(qty):
   r=f'bird{i}';self.objects[r]=dict(name='Bird',player=self.owner,zone='battlefield');self.owners[r]=self.owner;self.tapped[r]=0;self.token_meta[r]=dict(power=1,toughness=1,color=4);self.emit('bind_permanent_copy',ref=r,player=self.owner,value=self.rows['Bird']['csvid'],index=i)
   for prop,value in (('token',1),('color',4),('subtype_Bird',1)):self.emit('assert_matching_permanents',player=self.owner,index=self.rows['Bird']['csvid'],prop=prop,value=value)
  self.done()
  if self.key=='birds_flying':self.ready(self.owner);self.attack_flying('bird0')
 def voices(self):
  target=self.owner if self.key=='own_target' else self.foe
  amount=min(self.domain(self.owner),2 if self.key=='short_hand' else 7)
  if not self.source(player_target=target):return
  if target==0:
   for _ in range(amount):self.emit('choose_zone_card',player=target,value=self.rows['Forest']['csvid'])
  self.settle()
  for i in range(amount):self.move(f'hand{i}','graveyard')
  self.done()
 def draco(self):
  if self.key=='pay_upkeep':_ControlBoard.draco(self);return
  if not self.permanent():return
  if self.key in ('decline','unpaid','zero_upkeep'):
   self.next_upkeep(self.owner)
   if self.key in ('decline','zero_upkeep'):self.emit('choose_dialog',player=self.owner,value=int(self.key=='decline'))
   self.upkeep(self.owner)
   if self.key!='zero_upkeep':self.move('source','graveyard')
   self.done()
 def geoscope(self):
  if not self.permanent(tapped=1):return
  if self.key=='entry_tapped':self.emit('activate',ref='source',value=0);self.done();return
  self.ready(self.owner)
  colors=[] if self.domain(self.owner)==0 else [3] if self.domain(self.owner)==1 else [1,2,3,4,5] if self.domain(self.owner)==5 else [1,2,3]
  def activate():
   for color in colors:self.emit('choose_color',player=self.owner,value=color)
   self.emit('activate',ref='source',value=1);self.tapped['source']=1
   for color in colors:self.wallet[self.owner][color]+=1
   self.emit('assert_stack',value=0);self.done()
  activate()
  if self.key=='repeat':self.fund(self.owner,ZERO);self.ready(self.owner);activate()
 def borders(self):
  if not self.permanent():return
  if self.key=='source_removed':self.actual_cast('remove','source');self.move('source','graveyard');self.done();self.next_upkeep(self.foe);self.upkeep(self.foe);self.done();return
  order=(self.foe,self.owner,self.foe,self.owner) if self.key=='repeat' else (self.foe,self.owner)
  for p in order:self.next_upkeep(p);self.upkeep(p);self.life[p]+=self.domain(p)-3;self.done()
  if self.key=='both_upkeeps':self.main();self.actual_cast('remove','source');self.move('source','graveyard');self.done();self.next_upkeep(self.foe);self.upkeep(self.foe);self.done()
 def run(self):
  self.begin();self.witnesses();method={FLAMES:self.flames,RIOTERS:self.rioters,MIGRATION:self.birds,VOICES:self.voices,DRACO:self.draco,GEOSCOPE:self.geoscope,BORDERS:self.borders}[self.csvid]
  if self.mode=='replay':
   cut=len(self.steps);method();tail=deepcopy(self.steps[cut:]);blank=('','','',0,0,0,0,0);self.steps[cut:]=[('capture',*blank),*tail,('record_state',*blank),('ai_roundtrip',*blank),('restore',*blank),*deepcopy(tail),('assert_recorded_state',*blank)]
  else:method()

def Board(c,name,mode,owner,*args,**kwargs):
 return (_ControlBoard if mode==CONTROLS[c][:-2] else PilotBoard)(c,name,mode,owner,*args,**kwargs)

# The two exact released followers. All124 calibrated pilot bodies stay exact.
_PilotBoardFactory=Board
_PILOT_IDS=set(MODES)
STRATADON,SPORE=5313,10211
FOLLOWER_MODES={STRATADON:{p:('trample','five','zero','duplicate','dual','opposing_only','indestructible_blocker','countered','short','replay') for p in (0,1)},SPORE:{p:('ground','five','zero','duplicate','dual','opposing_only','land_response','countered','short','replay') for p in (0,1)}}
MODES.update(FOLLOWER_MODES)
GAPS[STRATADON]=list(GAPS[FLAMES][:5])+['Whole printed10 reduction by1 per type and actual5/5 Trample are independent. One-blocker native combat creates the real Trample damage packet without a manual allocation picker; this is not an arbitrary AI multi-blocker assignment. Surviving indestructible blocker records correct lethal1/excess4 separately; no full-damage-plus-spill expectation is normalized.']
GAPS[SPORE]=list(GAPS[MIGRATION][:5])+['Actual native green1/1 Saprolings are ordinary ground creatures; a real completed blocked combat distinguishes them from Flying Birds. A dead token ceases, so settled owner grave count stays0. No spawn helper, seeded token or arbitrary automated decision.']

class FollowerBoard(PilotBoard):
 def __init__(self,c,name,mode,owner,rows,oracle):
  super().__init__(c,name,mode,owner,rows,oracle)
  if mode=='replay':self.key='trample' if c==STRATADON else 'ground'
 def build(self):
  p,q,c,k=self.owner,self.foe,self.csvid,self.key
  if self.mode=='replay':k='trample' if c==STRATADON else 'ground';self.key=k
  if k=='zero':pass
  elif k=='duplicate':self.lands(p,['Forest','Snow-Covered Forest','Forest'])
  elif k=='dual' or c==SPORE and k in ('ground','replay'):self.lands(p,['Volcanic Island','Forest'])
  elif k=='opposing_only':self.lands(p,['City of Brass']);self.lands(q,['Forest','Island','Swamp','Mountain','Plains'])
  else:self.lands(p,['Forest','Island','Swamp','Mountain','Plains'])
  if c==STRATADON and k in ('trample','indestructible_blocker','replay'):self.add('blocker','Darksteel Myr' if k=='indestructible_blocker' else 'Elvish Mystic',q,'battlefield')
  if c==SPORE and k in ('ground','replay'):self.add('blocker','Armored Cancrix',q,'battlefield')
  if k=='land_response':self.add('answer','Boomerang',p,'hand')
  if self.mode=='countered':self.add('counter','Counterspell',q,'hand')
  self.deck(p,['Island','Mountain','Plains','Swamp']);self.deck(q,['Mountain','Plains','Swamp','Island'])
 def cost(self,r):
  if r=='source' and self.csvid==STRATADON:return [max(0,10-self.domain(self.owner)),0,0,0,0,0]
  return super().cost(r)
 def trample(self):
  if not self.permanent():return
  if self.key not in ('trample','indestructible_blocker'):return
  self.ready(self.owner);self.emit('begin_attackers');self.emit('attack',ref='source',value=1);self.tapped['source']=1;self.emit('finish_attackers');self.resolve_plain();self.emit('begin_blockers');self.emit('block',ref='blocker',other='source',value=1);self.emit('advance_combat');self.emit('combat_damage');self.resolve_plain();self.emit('end_combat')
  self.life[self.foe]-=4
  if self.key=='indestructible_blocker':self.damage['blocker']=1;self.damage['source']=0
  else:self.move('blocker','graveyard');self.damage['source']=1
  self.done()
 def spores(self):
  if not self.source():return
  if self.key=='land_response':self.response(f'land{self.owner}_2')
  else:self.settle()
  qty=self.domain(self.owner)
  for i in range(qty):
   r=f'sap{i}';self.objects[r]=dict(name='Saproling',player=self.owner,zone='battlefield');self.owners[r]=self.owner;self.tapped[r]=0;self.token_meta[r]=dict(power=1,toughness=1,color=8);self.emit('bind_permanent_copy',ref=r,player=self.owner,value=self.rows['Saproling']['csvid'],index=i)
   for prop,value in (('token',1),('color',8),('subtype_Saproling',1)):self.emit('assert_matching_permanents',player=self.owner,index=self.rows['Saproling']['csvid'],prop=prop,value=value)
  self.done()
  if self.key=='ground':
   self.ready(self.owner);self.emit('begin_attackers');self.emit('attack',ref='sap0',value=1);self.tapped['sap0']=1;self.emit('finish_attackers');self.resolve_plain();self.emit('begin_blockers');self.emit('block',ref='blocker',other='sap0',value=1);self.emit('advance_combat');self.emit('combat_damage');self.resolve_plain();self.emit('end_combat');self.move('sap0','ceased');self.damage['blocker']=1;self.done()
 def run(self):
  self.begin();method=self.trample if self.csvid==STRATADON else self.spores
  if self.mode=='replay':
   cut=len(self.steps);method();tail=deepcopy(self.steps[cut:]);blank=('','','',0,0,0,0,0);self.steps[cut:]=[('capture',*blank),*tail,('record_state',*blank),('ai_roundtrip',*blank),('restore',*blank),*deepcopy(tail),('assert_recorded_state',*blank)]
  else:method()

def Board(c,*args,**kwargs):return (FollowerBoard if c in FOLLOWER_MODES else _PilotBoardFactory)(c,*args,**kwargs)
