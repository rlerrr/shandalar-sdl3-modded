"""Whole pinned characteristic creature size rules."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle
FAMILY='permanent_and_grave_count_cda';PREFIX='PermanentAndGraveCountCdaRecipe';SEED=9056
PROFILE=Path(__file__).parent/'data/permanent_and_grave_count_cda_wave9_profiles.json'
IDS={608:'own_lands',3597:'own_swamps_power',4281:'own_swamps_power',3603:'own_grave_creatures_power',7945:'own_creatures',12558:'own_creatures'}
MODES=('condition',)
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,printed_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),effect=IDS[c],printed_keywords=o['keywords'])
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in IDS or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole conditional mana source required')
 return parameters(o,c)
def variants(s):return [f'{k}_{p}' for k in ('condition','count_changed') for p in (0,1)]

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
  p,q,c,k=self.owner,self.foe,self.csvid,self.mode;self.source_damage=0
  if c==608:
   for r,n in (('own0','Swamp'),('own1','Forest'),('own2','Plains')):self.add(r,n,p,'battlefield')
   for i in range(4):self.add(f'foreign{i}','Swamp',q,'battlefield')
   if k=='count_changed':self.add('change','Stone Rain',p,'hand')
  elif c in (3597,4281):
   for r,n in (('own0','Swamp'),('own1','Swamp'),('nonqualifying','Forest')):self.add(r,n,p,'battlefield')
   for i in range(3):self.add(f'foreign{i}','Swamp',q,'battlefield')
   if k=='count_changed':self.add('change','Boomerang',q,'hand')
  elif c in (7945,12558):
   self.add('own0','Grizzly Bears',p,'battlefield');self.add('own1','Grizzly Bears',p,'battlefield');self.add('nonqualifying','Spellbook',p,'battlefield');self.add('foreign0','Hill Giant',q,'battlefield');self.add('foreign1','Hill Giant',q,'battlefield')
   if k=='count_changed':self.add('change','Murder',q,'hand')
  else:
   self.add('corpse0','Grizzly Bears',p,'graveyard');self.add('corpse1','Hill Giant',p,'graveyard');self.add('nonqualifying','Spellbook',p,'graveyard');self.add('foreign0','Grizzly Bears',q,'graveyard');self.add('foreign1','Hill Giant',q,'graveyard');self.add('own0','Grizzly Bears',p,'battlefield')
   if k=='count_changed':self.add('change','Murder',q,'hand')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def cost(self,r):return cost_from_oracle(self.oracle[self.objects[r]['name']])
 def stats(self):
  p=self.objects['source']['player'];c=self.csvid;v=0
  for o in self.objects.values():
   if o['player']!=p:continue
   typ=self.oracle[o['name']]['type_line']
   if c==608:v+=int(o['zone']=='battlefield' and 'Land' in typ)
   elif c in (3597,4281):v+=int(o['zone']=='battlefield' and 'Land' in typ and 'Swamp' in typ)
   elif c in (7945,12558):v+=int(o['zone']=='battlefield' and 'Creature' in typ)
   else:v+=int(o['zone']=='graveyard' and 'Creature' in typ)
  return v,4 if c in (3597,4281) else 3 if c==3603 else v
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
  if self.objects['source']['zone']=='battlefield':
   self.emit('require_card','source',prop='in_play',value=1)
   for prop,v in zip(('power','toughness','tapped','damage'),(*self.stats(),self.tapped['source'],self.source_damage)):self.observe('source',prop,v)
 def next_turn(self):
  assert self.wallet==[list(ZERO),list(ZERO)];self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current);self.source_damage=0
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=0
  self.done()
 def run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done();self.cast_paid('source');self.settle();self.move('source','battlefield');self.tapped['source']=0;self.emit('bind_permanent','source',player=p,value=c,index=-1);self.observe('source','sick',1);self.done()
  if k=='count_changed':
   target='own1' if c==608 else 'own0';self.cast_paid('change',targets=(target,));self.settle();self.move('change','graveyard');self.move(target,'hand' if c in (3597,4281) else 'graveyard');self.done()
  self.next_turn();self.next_turn();self.observe('source','sick',0);power=self.stats()[0];self.emit('begin_attackers');self.emit('attack','source',value=1);self.tapped['source']=1;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.life[q]-=power;self.done()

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
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines()+['Positive pilot with independent own-count model, foreign/nonqualifying contrasts, actual source fee and count-changing spell, mature source and real unblocked combat.'],untested_components=['Full zero/one/many counts, late and pending additions/removal, control/lifecycle/costs/layers/Humility/type changes and grave-owner contrasts before enrollment. No synthetic count, type, life, power or history.'])))
 return out



_CountPilotBoard=Board
_CountPilotExpand=expand
COMMON=('zero','one','many','foreign_only','late_add','late_remove','source_bounced','source_replayed','source_countered','source_destroyed','source_exiled','short_generic','short_color','counter_layer','pump_expiry','humility','humility_before','humility_zero','control_return','control_other_count','combat_blocked')
MATRIX_MODES={c:COMMON for c in IDS}
for c in IDS:
 if c!=3603:MATRIX_MODES[c]+=('pending_remove',)
 if c in (7945,12558,3603):MATRIX_MODES[c]+=('pending_add',)
 if c in (3597,3603,7945,12558):MATRIX_MODES[c]+=('multiple_sources',)
 if c in (3597,4281):MATRIX_MODES[c]+=('nonbasic_swamp','swamp_type_added')
 if c==608:MATRIX_MODES[c]+=('artifact_land',)
 if c in (7945,12558):MATRIX_MODES[c]+=('artifact_creature','animated_lands')
 if c==3603:MATRIX_MODES[c]+=('animated_land_dies',)
def variants(s):return [f'{k}_{p}' for k in ('condition','count_changed',*MATRIX_MODES[s['csvid']]) for p in (0,1)]

class CountMatrix(_CountPilotBoard):
 def drop(self,r):
  self.objects.pop(r);self.setup=[s for s in self.setup if s[0]!=r];self.tapped.pop(r,None)
 def rename_fixture(self,r,name):
  self.objects[r]['name']=name;self.setup=[(a,p,z,self.rows[name]['csvid'] if a==r else i,f) for a,p,z,i,f in self.setup]
 def build(self):
  _CountPilotBoard.build(self);p,q,c,k=self.owner,self.foe,self.csvid,self.mode;self.counter_bonus=0;self.pump_bonus=0;self.humility=False;self.valid_ref=True;self.animated=False;self.swamp_added=False
  own=[r for r in ('corpse0','corpse1') if r in self.objects] if c==3603 else [r for r in ('own0','own1','own2') if r in self.objects]
  if k in ('zero','foreign_only','humility_zero','one'):
   for r in own[int(k=='one'):]:self.drop(r)
  if k=='many':
   count=2 if c in (608,7945,12558) else 3
   for i in range(count):self.add(f'extra{i}','Forest' if c==608 else 'Swamp' if c in (3597,4281) else 'Grizzly Bears',p,'graveyard' if c==3603 else 'battlefield')
  if k=='control_other_count':
   for i in range(2):self.add(f'foeextra{i}','Forest' if c==608 else 'Swamp' if c in (3597,4281) else 'Grizzly Bears',q,'graveyard' if c==3603 else 'battlefield')
  if k in ('late_add','pending_add'):
   if c in (608,3597,4281):self.add('addition','Forest' if c==608 else 'Swamp',p,'hand')
   elif c in (7945,12558):self.add('addition','Ashcoat Bear' if k=='pending_add' else 'Grizzly Bears',p,'hand')
   else:self.add('addition','Murder',q,'hand')
  if k in ('late_remove','pending_remove'):self.add('removal','Regrowth' if c==3603 else 'Boomerang',p if c==3603 else q,'hand')
  if k in ('source_bounced','source_replayed'):self.add('answer','Boomerang',q,'hand')
  if k=='source_destroyed':self.add('answer','Murder',q,'hand')
  if k=='source_exiled':self.add('answer','Final Judgment',p,'hand')
  if k=='source_countered':self.add('counter','Counterspell',q,'hand')
  if k in ('counter_layer','pump_expiry'):self.add('layer','Burst of Strength' if k=='counter_layer' else 'Giant Growth',p,'hand')
  if k in ('humility','humility_before','humility_zero'):self.add('blank','Humility',p,'hand')
  if k.startswith('control_'):self.add('theft','Confiscate',q,'hand');self.add('return','Disenchant',p,'hand')
  if k=='combat_blocked':self.add('wall','Wall of Tanglecord',q,'battlefield')
  if k=='multiple_sources':self.add('source2',self.name,p,'hand')
  if k=='nonbasic_swamp':self.rename_fixture('own0','Badlands')
  if k=='artifact_land':self.rename_fixture('own1','Darksteel Citadel');self.add('nonqualifying','Darksteel Relic',p,'battlefield')
  if k=='artifact_creature':self.rename_fixture('own0','Darksteel Myr')
  if k=='swamp_type_added':self.add('type_aura','Evil Presence',p,'hand');self.add('remove_type','Disenchant',p,'hand')
  if k in ('animated_lands','animated_land_dies'):
   self.add('animate','Natural Affinity',p,'hand');self.add('animland0','Forest',p,'battlefield');self.add('animland1','Forest',p,'battlefield');self.add('foreignland','Forest',q,'battlefield')
   if k=='animated_land_dies':self.add('kill_land','Murder',q,'hand')
 def stats(self):
  if self.humility:a=b=1
  else:
   p=self.objects['source']['player'];c=self.csvid;v=0
   for r,o in self.objects.items():
    if o['player']!=p:continue
    typ=self.oracle[o['name']]['type_line'];land='Land' in typ;creature='Creature' in typ or self.animated and land and o['zone']=='battlefield';swamp='Swamp' in typ or self.swamp_added and r=='nonqualifying'
    if c==608:v+=int(o['zone']=='battlefield' and land)
    elif c in (3597,4281):v+=int(o['zone']=='battlefield' and land and swamp)
    elif c in (7945,12558):v+=int(o['zone']=='battlefield' and creature)
    else:v+=int(o['zone']=='graveyard' and 'Creature' in typ)
   a=v;b=4 if c in (3597,4281) else 3 if c==3603 else v
  return a+self.counter_bonus+self.pump_bonus,b+self.counter_bonus+self.pump_bonus
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
  if self.objects['source']['zone']=='battlefield':
   for prop,v in zip(('power','toughness','tapped','damage','plus1_counters'),(*self.stats(),self.tapped['source'],self.source_damage,self.counter_bonus)):
    if self.valid_ref:self.emit('require_card','source',prop='in_play',value=1);self.observe('source',prop,v)
    else:self.emit('assert_matching_permanents',player=self.objects['source']['player'],index=self.csvid,prop=prop,value=v)
  if self.objects.get('source2',{}).get('zone')=='battlefield':
   self.observe('source2','power',self.stats()[0]-self.counter_bonus-self.pump_bonus);self.observe('source2','toughness',self.stats()[1]-self.counter_bonus-self.pump_bonus)
 def enter(self,r):
  self.move(r,'battlefield');self.tapped[r]=0;n=self.objects[r]['name'];p=self.objects[r]['player'];count=sum(o['name']==n and o['player']==p and o['zone']=='battlefield' for o in self.objects.values());self.emit('bind_permanent_copy' if count>1 else 'bind_permanent',r,player=p,value=self.rows[n]['csvid'],index=count-1 if count>1 else -1);self.emit('require_card',r,prop='in_play',value=1)
 def source_resolved(self):
  self.move('source','battlefield');self.tapped['source']=0
  if self.stats()[1]<=0:self.move('source','graveyard');self.done();return False
  self.emit('bind_permanent','source',player=self.owner,value=self.csvid,index=-1);self.observe('source','sick',1);self.done();return True
 def addition(self,*,response=False):
  c,p=self.csvid,self.owner
  if c in (608,3597,4281):self.emit('play_land','addition',value=1);self.enter('addition')
  elif c in (7945,12558):self.cast_paid('addition',response=response);self.settle(response=response);self.enter('addition')
  else:self.cast_paid('addition',targets=('own0',),response=response);self.settle(response=response);self.move('addition','graveyard');self.move('own0','graveyard')
  if not response:self.done()
 def removal(self,*,response=False):
  if self.csvid==3603:self.emit('choose_zone_card',player=self.owner,value=self.rows[self.objects['corpse0']['name']]['csvid']);self.cast_paid('removal');self.settle();self.move('removal','graveyard');self.move('corpse0','hand')
  else:self.cast_paid('removal',targets=('own0',),response=response);self.settle(response=response);self.move('removal','graveyard');self.move('own0','hand')
  if not response:self.done()
 def run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if k in ('humility_before','humility_zero'):self.cast_paid('blank');self.settle();self.enter('blank');self.humility=True;self.done()
  if k.startswith('short_'):
   fee=self.cost('source');fee[0 if k=='short_generic' else next(i for i in range(1,6) if fee[i])]-=1;self.fund(p,fee);self.emit('cast','source',value=0);self.emit('require_card','source',prop='in_hand',value=1);self.done();return
  self.cast_paid('source');self.state()
  if k=='source_countered':self.cast_paid('counter',response=True);self.settle(response=True);self.move('counter','graveyard');self.move('source','graveyard');self.done();return
  if k=='pending_add':self.addition(response=True)
  elif k=='pending_remove':self.removal(response=True)
  else:self.settle()
  if not self.source_resolved():return
  if k=='late_add':self.addition();return
  if k=='late_remove':self.removal();return
  if k in ('source_bounced','source_replayed','source_destroyed','source_exiled'):
   self.cast_paid('answer',targets=() if k=='source_exiled' else ('source',));self.settle();self.move('answer','graveyard')
   if k=='source_exiled':
    for r,o in self.objects.items():
     if o['zone']=='battlefield' and 'Creature' in self.oracle[o['name']]['type_line']:self.move(r,'exile')
   else:self.move('source','graveyard' if k=='source_destroyed' else 'hand')
   self.done()
   if k=='source_replayed':self.emit('bind_hand','source',player=p,value=c,index=-1);self.cast_paid('source');self.settle();self.source_resolved()
   return
  if k in ('counter_layer','pump_expiry'):
   self.cast_paid('layer',targets=('source',));self.settle();self.move('layer','graveyard')
   if k=='counter_layer':self.counter_bonus=1
   else:self.pump_bonus=3
   self.done();self.emit('cleanup');self.pump_bonus=0;self.done();return
  if k=='humility':self.cast_paid('blank');self.settle();self.enter('blank');self.humility=True;self.done();return
  if k.startswith('control_'):
   self.next_turn();self.cast_paid('theft',targets=('source',));self.settle();self.objects['source']['player']=q;self.move('theft','battlefield');self.tapped['theft']=0;self.valid_ref=False;self.done();self.emit('bind_permanent','source',player=q,value=c,index=-1);self.valid_ref=True;self.emit('bind_permanent','theft',player=q,value=self.rows['Confiscate']['csvid'],index=-1);self.cast_paid('return',targets=('theft',));self.settle();self.move('return','graveyard');self.move('theft','graveyard');self.objects['source']['player']=p;self.emit('bind_permanent','source',player=p,value=c,index=-1);self.done();return
  if k=='multiple_sources':self.cast_paid('source2');self.settle();self.enter('source2');self.done();return
  if k=='swamp_type_added':self.cast_paid('type_aura',targets=('nonqualifying',));self.settle();self.enter('type_aura');self.swamp_added=True;self.done();self.cast_paid('remove_type',targets=('type_aura',));self.settle();self.move('remove_type','graveyard');self.move('type_aura','graveyard');self.swamp_added=False;self.done();return
  if k in ('animated_lands','animated_land_dies'):
   self.cast_paid('animate');self.settle();self.move('animate','graveyard');self.animated=True;self.done()
   if k=='animated_land_dies':self.cast_paid('kill_land',targets=('animland0',));self.settle();self.move('kill_land','graveyard');self.move('animland0','graveyard');self.done()
   self.emit('cleanup');self.animated=False;self.done();return
  if k=='combat_blocked':
   self.next_turn();self.next_turn();power=self.stats()[0];self.emit('begin_attackers');self.emit('attack','source',value=1);self.tapped['source']=1;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('block','wall',other='source',value=1);self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.observe('wall','damage',power);self.done()

def Board(c,name,mode,owner,rows,oracle):return (_CountPilotBoard if mode in ('condition','count_changed') else CountMatrix)(c,name,mode,owner,rows,oracle)
def expand(name,c,d,s,selected,rows,oracle):
 out=_CountPilotExpand(name,c,d,s,selected,rows,oracle)
 for r in out:
  if r['_recipe']['variant'].rsplit('_',1)[0] not in ('condition','count_changed'):
   r['_recipe']['covered_clauses']=d['oracle_text'].splitlines()+['Independent current-controller counts and printed toughness; zero/one/many/self/foreign/nonqualifying zones, real qualifying additions/removal present/pending, real source lifecycle/control/cost/layer/counter/pump/Humility and combat. Land/basic subtype versus artifact/creature/type-change and grave printed creature card contrasts.']
   r['_recipe']['untested_components']=['Original24 pilot BODY/FULL rows retained verbatim. No synthetic type/count/power/life/keyword/history. Zero-toughness source death uses exact zones without binding a missing permanent. Arbitrary multiplayer and pending land additions without a qualified instant transport remain outside scope.']
 return out


# duel_test_zone_csvid reads the active internal card face. Evil Presence
# represents an enchanted Forest with a Swamp face; this projection concerns
# that observer only. The logical owned card remains Forest, and removing the
# real Aura must restore its Forest face and original2-Swamp source power.
def _current_face_receipts(self,pools):
 start=len(self.steps);Ledger.receipts(self,pools)
 if self.swamp_added:
  for i in range(start,len(self.steps)):
   s=list(self.steps[i])
   if s[0]=='assert_zone_multiplicity' and s[4]==self.owner and s[6]==ZONES['battlefield']:
    if s[7]==self.rows['Forest']['csvid']:s[5]-=1
    if s[7]==self.rows['Swamp']['csvid']:s[5]+=1
    self.steps[i]=tuple(s)
CountMatrix.receipts=_current_face_receipts

_CountBuildWithManaSources=CountMatrix.build
def _count_build_without_alternative_mana(self):
 _CountBuildWithManaSources(self)
 if self.mode.startswith('short_'):
  for r,o in self.objects.items():
   if o['player']==self.owner and o['zone']=='battlefield' and 'Land' in self.oracle[o['name']]['type_line']:self.tapped[r]=1
CountMatrix.build=_count_build_without_alternative_mana
