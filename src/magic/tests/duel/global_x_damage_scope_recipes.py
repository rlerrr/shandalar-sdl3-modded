"""Whole-card global X damage: horsemanship, non-horsemanship and nonflying/PWs."""
from pathlib import Path
from functools import lru_cache
from copy import deepcopy
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as base_operations
from recipes import cost_from_oracle
FAMILY='global_x_damage_scope';PREFIX='GlobalXDamageScopeRecipe';SEED=9037
PROFILE=Path(__file__).parent/'data/global_x_damage_scope_wave9_profiles.json'
EAST,EARTH,MAGMA=4329,4319,12589
SCOPES={EAST:'horsemanship_and_players',EARTH:'without_horsemanship_and_players',MAGMA:'without_flying_and_planeswalkers'}
MODES=('paid_x','zero','countered','short_color','prevented','replay')
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in SCOPES or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole global X damage source required')
 return dict(csvid=c,scope=SCOPES[c],printed_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines())
def variants(s):return [f'{k}_{p}' for k in MODES for p in (0,1)]
def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or d.get('variants')!=variants(s):raise ValueError('Exact complete global X matrix required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for role in ('sources','witnesses'):
  for n,p in profiles()[role].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned global X source/witness '+n)
class Board(Ledger):
 def build(self):
  p,q,c=self.owner,self.foe,self.csvid
  for seat in (p,q):
   self.add(f'ground{seat}','Hill Giant',seat,'battlefield');self.add(f'flying{seat}','Wind Drake',seat,'battlefield')
   if c in (EAST,EARTH):self.add(f'horse{seat}','Shu Cavalry',seat,'battlefield')
   else:self.add(f'walker{seat}','Jace Beleren',seat,'hand')
  if self.mode=='countered':self.add('counter','Counterspell',q,'hand')
  if self.mode=='prevented':self.add('shield','Safe Passage',q,'hand')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def cost(self,r):return cost_from_oracle(self.oracle[self.objects[r]['name']])
 def enter(self,r):
  self.move(r,'battlefield');self.tapped[r]=0
  self.emit('bind_permanent',r,player=self.objects[r]['player'],value=self.rows[self.objects[r]['name']]['csvid'],index=-1)
  self.emit('require_card',r,prop='in_play',value=1)
 def next_turn(self,p):self.emit('advance_turn');self.emit('untap_step',player=p);self.emit('turn',player=p)
 def opening(self):
  self.emit('turn',player=self.foe if self.csvid==MAGMA else self.owner);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
 def scene(self):
  p,q,c,k=self.owner,self.foe,self.csvid,self.mode
  if c==MAGMA:
   for seat in (q,p):
    if seat==p:self.next_turn(p)
    r=f'walker{seat}';self.cast_paid(r);self.settle();self.enter(r);self.emit('assert_counter',r,prop='loyalty',value=3);self.done()
  if k=='prevented':self.cast_paid('shield');self.settle();self.move('shield','graveyard');self.done()
  x=0 if k in ('zero','short_color') else 2;o=self.oracle[self.name]
  fee=cost_from_oracle(dict(o,mana_cost=o['mana_cost'].replace('{X}','{'+str(x)+'}')))
  if k=='short_color':
   fee[next(i for i in range(1,6) if fee[i])]-=1;self.fund(p,fee);self.wallet[p]=list(fee)
   self.emit('cast','source',value=0);self.emit('require_card','source',prop='in_hand',value=1);self.done();return
  self.fund(p,fee);self.emit('choose_x',player=p,value=x);self.emit('cast','source',value=1);self.move('source','stack');self.stack=1;self.wallet[p]=list(ZERO)
  self.emit('require_card','source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
  if k=='countered':self.cast_paid('counter',response=True);self.settle(response=True);self.move('counter','graveyard')
  else:self.settle()
  self.move('source','graveyard')
  for seat in (p,q):
   damage=0 if k=='countered' or (k=='prevented' and seat==q) else x
   if c in (EAST,EARTH):
    self.life[seat]-=damage
    if c==EAST:
     if damage:self.move(f'horse{seat}','graveyard')
     else:self.observe(f'horse{seat}','damage',0)
     self.observe(f'ground{seat}','damage',0);self.observe(f'flying{seat}','damage',0)
    else:
     self.observe(f'horse{seat}','damage',0);self.observe(f'ground{seat}','damage',damage)
     if damage:self.move(f'flying{seat}','graveyard')
     else:self.observe(f'flying{seat}','damage',0)
   else:
    self.observe(f'ground{seat}','damage',damage);self.observe(f'flying{seat}','damage',0)
    # Safe Passage protects its player and creatures, not planeswalkers.
    self.emit('assert_counter',f'walker{seat}',prop='loyalty',value=3-(0 if k=='countered' else x))
  self.done()
 def run(self):
  self.opening()
  if self.mode=='replay':
   cut=len(self.steps);self.scene();tail=deepcopy(self.steps[cut:]);blank=('','','',0,0,0,0,0)
   self.steps[cut:]=[('capture',*blank),*tail,('record_state',*blank),('ai_roundtrip',*blank),('restore',*blank),*deepcopy(tail),('assert_recorded_state',*blank)]
  else:self.scene()
def operations(raw):
 for s in raw:
  if s[0]=='assert_counter':yield dict(op=s[0],ref=s[1],counter_kind=s[3],value=s[5])
  else:yield from base_operations([s])
def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  mode,seat=v.rsplit('_',1);b=Board(c,name,mode,int(seat),rows,oracle);b.run()
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines()+['Both controllers and own/opposing scope; legal paid X2 and X0, mandatory-color denial, real paid opposing counter, real partial prevention and exact snapshot/AI-export-import/restore replay. Exact mana/life/physical owner zones, libraries, source departure, damage and loyalty are observed.'],untested_components=['Two-player rules fixture. Private UI presentation is unobserved. Generic Sorcery-priority rejection is outside the existing announcement adapter; all Sorcery positives occur in their actual caster main phase. No unoffered AI policy or raw input failure is a rules expectation.'])))
 return out
