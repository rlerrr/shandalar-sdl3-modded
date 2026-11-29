"""Paid graveyard-count stat controls, real token and real end-turn sacrifice."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations
FAMILY='graveyard_count_creature_stat_spells';PREFIX='GraveyardCountCreatureStatSpellsRecipe';SEED=9033
PROFILE=Path(__file__).parent/'data'/f'{FAMILY}_wave9_profiles.json'
BURST,CRY,CALL,SHRIEK=5625,8399,8446,2617
WOLF=18856
CONTROLS={BURST:'both_graves_snapshot_0',CRY:'own_team_snapshot_0',CALL:'real_wolf_continuous_0',SHRIEK:'own_creatures_next_end_0'}
GAPS={c:[
 'One actual paid whole-card control first; complete pinned Oracle stays independent of implementation. Both default pools cleared; exact public grave identities/types/owners, paid costs, source graveyard/stack and printed stat changes observed.',
 'Actual normal spell target or untargeted callback only. No fabricated damage, counters, history, direct destruction, generated token, legacy, special_infos or stat setter. Source spell is not counted in graveyard during snapshot calculation.',
 'Generic Wolf token Oracle2/2 is identity metadata only. Sound the Call defines1/1 and native token creation explicitly overrides base PT; real generated Wolf18856 must get the source-defined continuous count, including resolving source after it enters graveyard.',
 'Source-created pump legacy and token are never guessed/manually seeded. Unique actual token is bound only after real creation and observed through token/color/Wolf-subtype/PT/native zone facts.',
 'Existing EOT/cleanup endpoints use production callbacks. Intermediate priority/control-transfer order at the beginning of end step is not separately exposed; do not certify such a timing defect from an endpoint alone.',
 'Target/protection, grave-count changes, combat, independent Farmhand alias, prevention/counter/replay and source/target lifecycle matrix waits actual control calibration. No prospective Known or AI policy assumptions.'
 ] for c in CONTROLS}
GAPS[BURST]+=['Actual paid1G on own main targets own Bear. One own plus one foe Muscle Burst in graveyards gives3+2=5 and7/7; source enters graveyard afterward without retroactive growth. Real cleanup restores2/2. No Diligent Farmhand alias is silently counted in this control.']
GAPS[CRY]+=['Actual paid1W with one own+one opposing War Cry in graveyards gives X3: own Bear5/5 and Hill Giant6/6; opposing Cancrix remains2/5. Resolving source subsequently in graveyard does not increase existing boost. Cleanup returns printed PT.']
GAPS[CALL]+=['Actual paid2G creates the real unique green Wolf; one own+one opposing Sound already in graveyards plus source after resolution makes3, so source-defined1/1 token is4/4 and remains so through cleanup. Token identity, green color and Wolf subtype are directly observed; generic template2/2 is never substituted.']
GAPS[SHRIEK]+=['Actual paidB targets own Bear with two own creature cards, an own noncreature and opposing creature in graveyards. Only own creatures count:4/2. Production advance_turn uses actual EOT triggers; target is sacrificed to original-owner graveyard. No direct remove or stale dead-target stat assertion.']
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,printed_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),control_model='paid_graveyard_census_and_creature_stats')
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in CONTROLS or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole normal graveyard-stat spell required')
 return parameters(o,c)
def variants(s):return [CONTROLS[s['csvid']]]
def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or d.get('variants')!=variants(s):raise ValueError('Exact explicit graveyard-stat control required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for role in ('sources','witnesses'):
  for n,p in profiles()[role].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned '+n)
class Board(Ledger):
 def build(self):
  c=self.csvid
  if c!=CALL:self.add('target','Grizzly Bears',0,'battlefield')
  if c==CRY:self.add('own_second','Hill Giant',0,'battlefield');self.add('enemy','Armored Cancrix',1,'battlefield')
  if c==SHRIEK:
   self.add('grave_own0','Hill Giant',0,'graveyard');self.add('grave_own1','Armored Cancrix',0,'graveyard');self.add('wrong_type','Forest',0,'graveyard');self.add('grave_enemy','Grizzly Bears',1,'graveyard')
  else:
   self.add('grave_own',self.name,0,'graveyard');self.add('grave_enemy',self.name,1,'graveyard');self.add('wrong_name','Giant Growth',0,'graveyard')
  for p,names in ((0,('Island','Plains')),(1,('Mountain','Swamp'))):
   for i,n in enumerate(names):self.add(f'deck{p}_{i}',n,p,'library')
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
 def stats(self,boosted):
  c=self.csvid
  if c==CALL:
   self.observe('wolf','power',4);self.observe('wolf','toughness',4)
   for prop,value in (('token',1),('color',8),('subtype_Wolf',1)):self.emit('assert_matching_permanents',prop=prop,player=0,value=value,index=WOLF)
  elif c==BURST:
   self.observe('target','power',7 if boosted else 2);self.observe('target','toughness',7 if boosted else 2)
  elif c==CRY:
   self.observe('target','power',5 if boosted else 2);self.observe('target','toughness',5 if boosted else 2);self.observe('own_second','power',6 if boosted else 3);self.observe('own_second','toughness',6 if boosted else 3);self.observe('enemy','power',2);self.observe('enemy','toughness',5)
  elif self.objects['target']['zone']=='battlefield':self.observe('target','power',4 if boosted else 2);self.observe('target','toughness',2)
 def account(self):
  self.move('source','graveyard')
  if self.csvid==CALL:
   # Expected-model bookkeeping only; no setup/add/spawn operation seeds a Wolf.
   self.objects['wolf']=dict(name='Wolf',player=0,zone='battlefield');self.owners['wolf']=0;self.tapped['wolf']=0
   self.emit('bind_permanent',ref='wolf',player=0,value=WOLF,index=-1);self.observe('wolf','in_play',1)
 def run(self):
  c=self.csvid;self.emit('turn',player=0);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if c!=CALL:self.stats(False)
  self.cast_paid('source',targets=('target',) if c in (BURST,SHRIEK) else ());self.settle();self.account();self.stats(True);self.done()
  if c==SHRIEK:self.emit('advance_turn');self.emit('refresh');self.move('target','graveyard')
  else:self.emit('cleanup');self.emit('refresh');self.stats(False)
  self.done()
def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  k,p=v.rsplit('_',1);b=Board(c,name,k,int(p),rows,oracle);b.run()
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines(),untested_components=GAPS[c])))
 return out

from copy import deepcopy
_ControlBoard=Board
COMMON=('zero_count','own_only','foe_only','wrong_zones','buffer','short_color','countered','replay','count_before','count_after')
EXTRA={BURST:('farmhand_alias','foe_target','target_bounced'),CRY:('empty_team','shroud_team','late_creature'),CALL:('repeat','token_destroyed','elixir_recycle','foe_grave_exiled'),SHRIEK:('foreign_only','target_bounced','borrowed_target')}
MATRIX_GAPS={c:list(GAPS[c])+[
 'Expanded distinct count, role, cost and lifecycle boundaries; every calibrated BODY/FULL remains exact. Actual initial zones or paid Reclaim/Murder change grave counts; expected stat accounting never writes native count/PT/history.',
 'Source itself reaches graveyard only after snapshot pumps compute X, whereas real Wolf continuously counts it afterward. Same-CSVID grave copies are observed by required multiset/counts rather than incidental insertion order or guessed copy identity.',
 'Real Counterspell and Boomerang responses, Confiscate controller/owner transition, Reclaim before/after resolution, native artifact activations and actual token death have full fees/owner-zone receipts. No unsupported generic target probe or forced protected/opposing target.',
 'Creature pump expires through actual cleanup; Soulshriek delayed sacrifice uses the real next end-turn boundary even atX0, and countered/bounced spells create no delayed sacrifice. Exact intermediate EOT/control-transfer priority remains a hold.',
 'Buffer cases observe the correct printed residual first, then explicitly clear that unused fixture pool before end-turn to isolate the card from unrelated mana burn. Underbudget cases retain deficient pool and stop before any dependent choice/effect.',
 'All ordinary Sorcery casts are actual own-main. Actor1 zero-count controls use only mandatory public targets or untargeted callbacks, no optional AI strategy. Generated Wolf identity/subtype/color/PT comes from actual creation, never a seeded template or ordinal guess.'
 ] for c in CONTROLS}
def variants(s):
 c=s['csvid'];return [CONTROLS[c]]+[k+'_0' for k in COMMON+EXTRA[c]]+(['short_generic_0'] if c!=SHRIEK else [])+['zero_count_1']

class MatrixBoard(_ControlBoard):
 def cost(self,r):return list(ZERO) if self.oracle[self.objects[r]['name']]['mana_cost']=='{0}' else super().cost(r)
 def build(self):
  p,q,c,k=self.owner,self.foe,self.csvid,self.mode
  self.active=False;self.buff=0;self.team=[];self.affected=[]
  if c==CRY:
   if k!='empty_team':
    self.add('target','Deadly Insect' if k=='shroud_team' else 'Grizzly Bears',p,'battlefield');self.add('own_second','Hill Giant',p,'battlefield');self.team=['target','own_second']
   self.add('enemy','Armored Cancrix',q,'battlefield')
   if k=='late_creature':self.add('later','Armored Cancrix',p,'hand')
  elif c!=CALL:self.add('target','Grizzly Bears',q if k in ('foe_target','foreign_only','borrowed_target') else p,'battlefield')
  own,foe=(2,1) if c==SHRIEK else (1,1)
  if k in ('zero_count','wrong_zones'):own=foe=0
  elif k=='own_only':own,foe=2,0
  elif k=='foe_only':own,foe=0,2
  if k=='farmhand_alias':own=foe=0
  for seat,count,label in ((p,own,'own'),(q,foe,'enemy')):
   for i in range(count):self.add(f'grave_{label}{i}',('Hill Giant' if i%2==0 else 'Armored Cancrix') if c==SHRIEK else self.name,seat,'graveyard')
  self.add('wrong_grave','Forest' if c==SHRIEK else 'Giant Growth',p,'graveyard')
  if k=='farmhand_alias':self.add('farmhand_own','Diligent Farmhand',p,'graveyard');self.add('farmhand_enemy','Diligent Farmhand',q,'graveyard')
  if k=='wrong_zones':
   for zone,label in (('hand','hand'),('library','library'),('exile','exile')):self.add('wrong_'+label,'Grizzly Bears' if c==SHRIEK else self.name,p,zone)
  for seat,names in ((p,('Island','Plains')),(q,('Mountain','Swamp'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
  if k in ('count_before','count_after'):
   self.add('answer','Murder' if c==SHRIEK else 'Reclaim',p,'hand')
   if c==SHRIEK:self.add('donor','Hill Giant',p,'battlefield')
  if k in ('target_bounced','token_destroyed'):self.add('answer','Murder' if k=='token_destroyed' else 'Boomerang',p,'hand')
  if k=='countered':self.add('counter','Counterspell',0,'hand')
  if k=='repeat':self.add('second',self.name,p,'hand')
  if k=='elixir_recycle':self.add('elixir','Elixir of Immortality',p,'hand')
  if k=='foe_grave_exiled':self.add('crypt',"Tormod's Crypt",p,'hand')
  if k=='borrowed_target':self.add('theft','Confiscate',p,'hand')
 def census(self):
  if self.csvid==SHRIEK:return sum(o['zone']=='graveyard' and o['player']==self.owner and 'Creature' in self.oracle[o['name']]['type_line'] for o in self.objects.values())
  return sum(o['zone']=='graveyard' and (o['name']==self.name or self.csvid==BURST and o['name']=='Diligent Farmhand') for o in self.objects.values())
 def stats(self,boosted):
  c,p=self.csvid,self.owner
  if c==CALL:
   wolves=[o for o in self.objects.values() if o['name']=='Wolf' and o['zone']=='battlefield']
   self.emit('assert_zone_multiplicity',player=p,value=len(wolves),zone=1,index=WOLF);self.emit('assert_zone_multiplicity',player=p,value=0,zone=3,index=WOLF)
   if wolves:
    for prop,val in (('power',1+self.census()),('toughness',1+self.census()),('token',1),('color',8),('subtype_Wolf',1)):self.emit('assert_matching_permanents',prop=prop,player=p,value=val,index=WOLF)
   return
  targets=self.team+(['later'] if c==CRY and self.objects.get('later',{}).get('zone')=='battlefield' else []) if c==CRY else ['target']
  for r in targets:
   if self.objects[r]['zone']!='battlefield':continue
   amount=self.buff if boosted and self.active and (c!=CRY or r in self.affected) else 0
   for stat in ('power','toughness'):self.observe(r,stat,int(self.oracle[self.objects[r]['name']][stat])+(amount if stat=='power' or c!=SHRIEK else 0))
  if c==CRY:
   for stat in ('power','toughness'):self.observe('enemy',stat,int(self.oracle['Armored Cancrix'][stat]))
 def opening(self):
  self.emit('turn',player=self.owner);self.fund(0,ZERO);self.fund(1,ZERO);self.done();self.stats(False)
  if self.mode=='borrowed_target':
   self.cast_paid('theft',targets=('target',));self.settle();self.enter('theft');self.objects['target']['player']=self.owner;self.emit('bind_permanent',ref='target',player=self.owner,value=self.rows['Grizzly Bears']['csvid'],index=-1);self.observe('target','in_play',1);self.done()
 def pending(self,r='source'):
  p=self.owner;fee=self.cost(r);pool=list(fee)
  if self.mode=='buffer' and r=='source':pool[0]+=1
  self.fund(p,pool)
  if self.csvid in (BURST,SHRIEK):self.emit('choose_target',ref='target',player=p)
  self.emit('cast',ref=r,value=1);self.move(r,'stack');self.wallet[p]=[a-b for a,b in zip(pool,fee)];self.stack=1;self.emit('require_card',ref=r,prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',p,self.wallet[p]);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
 def negative(self):
  p,k=self.owner,self.mode;pool=self.cost('source')
  if k=='short_generic':pool[0]-=1
  elif k=='short_color':
   color=next(i for i in range(1,6) if pool[i]);pool[0]+=pool[color];pool[color]=0
  self.fund(p,pool);self.wallet[p]=list(pool);self.emit('cast',ref='source',value=0);self.emit('require_card',ref='source',prop='in_hand',value=1);self.stats(False);self.done()
 def change_count(self,*,response):
  p=self.owner
  if self.csvid==SHRIEK:self.cast_paid('answer',response=response,targets=('donor',))
  else:
   self.emit('choose_zone_card',player=p,value=self.rows[self.name]['csvid']);self.cast_paid('answer',response=response)
  self.settle(response=response);self.move('answer','graveyard')
  if self.csvid==SHRIEK:self.move('donor','graveyard')
  else:
   self.move('grave_own0','library');self.library[p].insert(0,'grave_own0')
 def account(self,r='source',*,resolved=True):
  if resolved:
   self.buff=(3 if self.csvid==BURST else 1 if self.csvid==CRY else 0)+self.census();self.active=True;self.affected=list(self.team)
  self.move(r,'graveyard')
  if self.csvid==CALL and resolved:
   ref='wolf' if 'wolf' not in self.objects else 'wolf_second';self.objects[ref]=dict(name='Wolf',player=self.owner,zone='battlefield');self.owners[ref]=self.owner;self.tapped[ref]=0
   if ref=='wolf':self.emit('bind_permanent',ref=ref,player=self.owner,value=WOLF,index=-1);self.observe(ref,'in_play',1)
 def finish_edge(self):
  if any(self.wallet[self.owner]):self.fund(self.owner,ZERO);self.wallet[self.owner]=list(ZERO)
  if self.csvid==SHRIEK:
   self.emit('advance_turn');self.emit('refresh')
   if self.active and self.objects['target']['zone']=='battlefield':
    self.move('target','graveyard')
    if self.mode=='borrowed_target':self.move('theft','graveyard')
  else:self.emit('cleanup');self.emit('refresh')
  self.active=False;self.stats(False);self.done()
 def artifact_change(self):
  p,k=self.owner,self.mode;r='elixir' if k=='elixir_recycle' else 'crypt'
  self.cast_paid(r);self.settle();self.enter(r);self.done();self.stats(True)
  self.fund(p,[2,0,0,0,0,0] if r=='elixir' else ZERO)
  if r=='crypt':self.emit('choose_player',player=p,value=self.foe)
  self.emit('activate',ref=r,value=1);self.wallet[p]=list(ZERO);self.stack=1;self.emit('assert_stack',value=1);self.mana('assert_mana',p)
  if r=='elixir':self.observe(r,'tapped',1)
  else:self.move(r,'graveyard');self.emit('assert_zone_multiplicity',player=p,zone=3,index=self.rows[self.objects[r]['name']]['csvid'],value=1)
  self.settle()
  if r=='elixir':
   recycled=[ref for ref,o in self.objects.items() if o['zone']=='graveyard' and o['player']==p]+[r]
   for ref in recycled:self.move(ref,'library');self.library[p].append(ref)
   self.life[p]+=5;self.shuffles[p]+=1;self.ordered[p]=False
  else:
   for ref,o in list(self.objects.items()):
    if o['zone']=='graveyard' and o['player']==self.foe:self.move(ref,'exile')
  self.stats(True);self.done()
 def scene(self):
  c,k=self.csvid,self.mode
  if k in ('short_color','short_generic','foreign_only'):self.negative();return
  self.pending()
  if k=='countered':self.cast_paid('counter',response=True);self.settle(response=True);self.move('counter','graveyard');self.account(resolved=False)
  elif k=='target_bounced':
   self.cast_paid('answer',response=True,targets=('target',));self.settle(response=True);self.move('answer','graveyard');self.move('target','hand');self.emit('bind_hand',ref='target',player=self.owners['target'],value=self.rows['Grizzly Bears']['csvid']);self.emit('require_card',ref='target',prop='in_hand',value=1);self.account(resolved=False)
  elif k=='count_before':self.change_count(response=True);self.account()
  else:self.settle();self.account()
  self.stats(True);self.done()
  if k=='count_after':self.change_count(response=False);self.stats(True);self.done()
  if k=='late_creature':self.cast_paid('later');self.settle();self.enter('later');self.stats(True);self.done()
  if k=='repeat':self.pending('second');self.settle();self.account('second');self.stats(True);self.done()
  if k=='token_destroyed':
   self.cast_paid('answer',targets=('wolf',));self.settle();self.move('answer','graveyard');self.objects.pop('wolf');self.stats(True);self.done()
  if k in ('elixir_recycle','foe_grave_exiled'):self.artifact_change()
  self.finish_edge()
 def run(self):
  self.opening()
  if self.mode=='replay':
   cut=len(self.steps);self.scene();tail=deepcopy(self.steps[cut:]);blank=('','','',0,0,0,0,0);self.steps[cut:]=[('capture',*blank),*tail,('record_state',*blank),('ai_roundtrip',*blank),('restore',*blank),*deepcopy(tail),('assert_recorded_state',*blank)]
  else:self.scene()
def Board(c,name,mode,owner,rows,oracle):return (_ControlBoard if mode+'_'+str(owner)==CONTROLS[c] else MatrixBoard)(c,name,mode,owner,rows,oracle)
_control_expand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_control_expand(name,c,d,s,selected,rows,oracle)
 for r in out:
  if r['_recipe']['variant']!=CONTROLS[c]:r['_recipe']['untested_components']=MATRIX_GAPS[c]
 return out
