"""Four real primary effects plus exact named companion searches; controls only."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations
FAMILY='named_planeswalker_companion_search_spells';PREFIX='NamedPlaneswalkerCompanionSearchSpellsRecipe';SEED=9032
PROFILE=Path(__file__).parent/'data'/f'{FAMILY}_wave9_profiles.json'
COMBUSTION,CRESCENDO,BETRAYAL,INFLUENCE=16433,16563,16810,16959
CONTROLS={COMBUSTION:'six_damage_library_0',CRESCENDO:'tapped_basic_named_0',BETRAYAL:'destroy_library_0',INFLUENCE:'foe_counter_library_0'}
COMPANIONS={COMBUSTION:'Chandra, Pyrogenius',CRESCENDO:"Nissa, Nature's Artisan",BETRAYAL:'Tezzeret, Master of Metal',INFLUENCE:'Liliana, Death Wielder'}
GAPS={c:[
 'One real paid positive primary-effect plus named-library-search control first. Complete pinned Oracle is independent of implementation, including library/graveyard selection, reveal and conditional/final shuffle. Broader matrix waits root calibration.',
 'Human0 on actual own main pays exact printed fee; both seeded wallets are explicitly cleared. Only real target, Tutor/Decline or named zone inputs are scripted; no fake damage, counter, destruction, tutor result, callback/history or legacy setters.',
 'Named planeswalker card is a pinned identity witness only, not partially enrolled as a primary. Real hand entry is rebound after movement; tapped basic entry uses a unique real BF binding. Exact owner zones/library multiset, source movement and mana/stack/choice receipts accompany printed primary effect observations.',
 'No autonomous AI optional choice or unoffered graveyard-only/whole-decline outcome is asserted. An actually entered library picker is a search; never assign shuffle0 merely because the named card was eventually found in graveyard. Such original unsupported intentions remain held.',
 'Public reveal/audience information is retained in whole Oracle, but hand identity alone cannot prove who saw it. Acknowledge only a displayed native reveal notice, never force an absent ACK. Raw publicity and independently chosen hidden-zone mode remain explicit observation gaps.',
 'Prospective source concerns (Verdant missing named ID/graveyard path and repeated shuffle, Tezzeret target ability filter, target-loss source cleanup) are not Known outcomes until actual clean paid capture. Preserve correct Oracle instead of padding fees or weakening effect assertions.'
 ] for c in CONTROLS}
GAPS[COMBUSTION]+=['Actual paid4R targets plain1/7 Looming Altisaur, which must survive with6 marked damage. Then actual Human0 Tutor menu and Chandra16315 library selection. Observe only after ordinary real resolution; if actual damage is unsettled, qualify the boundary before classifying and add no arbitrary silent carrier.']
GAPS[CRESCENDO]+=['Actual paid3G selects Forest basic entering tapped, then exact Nissa16461 into hand; one printed final library shuffle. Source basic helper may shuffle early, but prospective extra shuffle is not normalized. No unoffered optional or graveyard menu is scripted.']
GAPS[BETRAYAL]+=['Actual paid3UB targets foe ordinary Bear, which must reach its original owner graveyard; Tezzeret16813 selected from source library with initially empty source graveyard. No arbitrary may-search dialog: actual native named zone picker is used.']
GAPS[INFLUENCE]+=['Actual paid4BB puts one real minus1 counter on foe Bear (1/1), none on own Hill Giant (3/3) or foe noncreature Darksteel Relic. Then actual Liliana16961 named library selection. No direct counter writes or stale dead-permanent observers.']

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,printed_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),companion=COMPANIONS[c],control_model='paid_primary_and_named_library_hand_search')
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in CONTROLS or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole normal companion-search record required')
 return parameters(o,c)
def variants(s):return [CONTROLS[s['csvid']]]
def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or d.get('variants')!=variants(s):raise ValueError('Exact explicit named companion control required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for role in ('sources','witnesses'):
  for n,p in profiles()[role].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned '+n)

class Board(Ledger):
 def build(self):
  c=self.csvid
  if c==COMBUSTION:self.add('victim','Looming Altisaur',1,'battlefield')
  if c==BETRAYAL:self.add('victim','Grizzly Bears',1,'battlefield')
  if c==INFLUENCE:
   self.add('victim','Grizzly Bears',1,'battlefield');self.add('own','Hill Giant',0,'battlefield');self.add('noncreature','Darksteel Relic',1,'battlefield')
  if c==CRESCENDO:self.add('basic','Forest',0,'library')
  self.add('named',COMPANIONS[c],0,'library');self.add('remaining','Island',0,'library')
  if c==COMBUSTION:self.add('another','Forest',0,'library')
  self.add('foreign0','Mountain',1,'library');self.add('foreign1','Plains',1,'library')
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
 def search_inputs(self):
  if self.csvid==COMBUSTION:self.emit('choose_dialog',player=0,value=0)
  if self.csvid==CRESCENDO:self.emit('choose_zone_card',player=0,value=self.rows['Forest']['csvid'])
  self.emit('choose_zone_card',player=0,value=self.rows[COMPANIONS[self.csvid]]['csvid'])
 def account(self):
  c=self.csvid;self.move('source','graveyard')
  if c==COMBUSTION:
   self.observe('victim','in_play',1);self.observe('victim','power',1);self.observe('victim','toughness',7);self.observe('victim','damage',6)
  elif c==CRESCENDO:self.enter('basic',tapped=1)
  elif c==BETRAYAL:self.move('victim','graveyard')
  else:
   self.observe('victim','minus1_counters',1);self.observe('victim','power',1);self.observe('victim','toughness',1);self.observe('own','minus1_counters',0);self.observe('own','power',3);self.observe('own','toughness',3);self.observe('noncreature','minus1_counters',0)
  self.move('named','hand');self.emit('bind_hand',ref='named',player=0,value=self.rows[COMPANIONS[c]]['csvid']);self.emit('require_card',ref='named',prop='in_hand',value=1);self.shuffles[0]+=1;self.ordered[0]=False
 def run(self):
  self.emit('turn',player=0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if self.csvid==COMBUSTION:self.observe('victim','power',1);self.observe('victim','toughness',7);self.observe('victim','damage',0)
  self.cast_paid('source',targets=('victim',) if self.csvid in (COMBUSTION,BETRAYAL) else ());self.search_inputs();self.settle();self.account();self.done()

def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  k,p=v.rsplit('_',1);b=Board(c,name,k,int(p),rows,oracle);b.run()
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines(),untested_components=GAPS[c])))
 return out

from copy import deepcopy
_ControlBoard=Board
COMMON=('named_filter','named_absent','search_none','buffer','replay')
EXTRA={COMBUSTION:('decline','grave_after_library','lethal','own_target','indestructible','target_bounced'),CRESCENDO:('missing_basic','last_basic'),BETRAYAL:('grave_first','grave_filter','grave_cancel_library','indestructible','own_target','target_bounced'),INFLUENCE:('grave_after_library','both_zones','multiple_foes','no_foes','zero_toughness','shroud_foe','borrowed_creature')}
MATRIX_GAPS={c:list(GAPS[c])+[
 'Full supported matrix preserves all calibrated BODY/FULL exactly. Intentional tutor/zone choices belong to Human0; actor1 only uses real countered or payment-short prefixes with no assumed optional search outcome.',
 'Real accepted-library cancellation is fail-to-find within an actual searched hidden zone, not an invented whole-search Decline. Chandra explicit Decline is separately tested; Tezzeret actual grave-first selection alone has no library shuffle. Unoffered independent grave-only intentions for other callbacks remain held.',
 'Read-only actual offered-legality observations check named filters with wrong planeswalker and nonplaneswalker decoys. The actual selected card always satisfies Oracle; no illegal choice is forced to expose a bad native filter.',
 'Primary damage, destruction, opposing-counter scope, tapped basic entry and source/target lifecycle have independent physical/stat/owner receipts. Real Confiscate proves controller scope, real Boomerang handles sole target loss, Counterspell handles cancellation. No stale moved/dead ref is a Known.',
 'All searches retain complete reveal wording, but unoffered ACK/publicity/audience observations remain explicit gaps. No missing-hand Known follows a zone choice never offered or consumed. No silent damage carrier or synthetic counter/history action is inserted.'
 ] for c in CONTROLS}
def variants(s):
 c=s['csvid'];return [CONTROLS[c]]+[k+'_0' for k in COMMON+EXTRA[c]]+[k+'_'+str(p) for p in (0,1) for k in ('short_color','short_generic','countered')]

class MatrixBoard(_ControlBoard):
 def build(self):
  p,q,c,k=self.owner,self.foe,self.csvid,self.mode
  self.chosen=k not in ('named_absent','search_none','decline','countered','target_bounced','short_color','short_generic')
  self.origin='graveyard' if k in ('grave_after_library','grave_first','grave_filter') else 'library'
  self.has_basic=c==CRESCENDO and k!='missing_basic'
  self.foes=[]
  if c in (COMBUSTION,BETRAYAL):
   name='Darksteel Myr' if k=='indestructible' else 'Grizzly Bears' if c==BETRAYAL or k=='lethal' else 'Looming Altisaur'
   self.add('victim',name,p if k=='own_target' else q,'battlefield')
  if c==INFLUENCE:
   if k!='no_foes':
    self.add('victim','Darksteel Myr' if k=='zero_toughness' else 'Deadly Insect' if k=='shroud_foe' else 'Grizzly Bears',q,'battlefield');self.foes=['victim']
   self.add('own','Hill Giant',p,'battlefield');self.add('noncreature','Darksteel Relic',q,'battlefield')
   if k in ('multiple_foes','borrowed_creature'):self.add('second_foe','Armored Cancrix',q,'battlefield');self.foes.append('second_foe')
   if k=='borrowed_creature':self.add('theft','Confiscate',p,'hand')
  if self.has_basic:self.add('basic','Forest',p,'library')
  if k!='named_absent':self.add('named',COMPANIONS[c],p,self.origin)
  else:self.add('foreign_named',COMPANIONS[c],q,'library')
  if k in ('both_zones','grave_cancel_library'):self.add('grave_duplicate',COMPANIONS[c],p,'graveyard')
  if k!='last_basic':self.add('remaining','Darksteel Relic' if k=='missing_basic' else 'Island',p,'library')
  if k=='missing_basic':self.add('other_nonbasic',"Mishra's Factory",p,'library')
  if k in ('named_filter','named_absent','grave_filter'):
   other=COMPANIONS[CRESCENDO] if c!=CRESCENDO else COMPANIONS[COMBUSTION]
   zone='graveyard' if k=='grave_filter' else 'library';self.add('wrong_name',other,p,zone);self.add('wrong_type','Darksteel Relic',p,zone)
  self.add('foreign0','Mountain',q,'library');self.add('foreign1','Plains',q,'library')
  if k=='countered':self.add('counter','Counterspell',0,'hand')
  if k=='target_bounced':self.add('answer','Boomerang',0,'hand')
 def opening(self):
  self.emit('turn',player=self.owner);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if self.mode=='borrowed_creature':
   self.cast_paid('theft',targets=('victim',));self.settle();self.move('theft','battlefield',self.owner);self.tapped['theft']=0;self.objects['victim']['player']=self.owner;self.foes.remove('victim');self.emit('bind_permanent',ref='victim',player=self.owner,value=self.rows['Grizzly Bears']['csvid'],index=-1);self.observe('victim','in_play',1);self.observe('victim','minus1_counters',0);self.done()
  if self.csvid==COMBUSTION:self.observe('victim','damage',0)
 def pending(self):
  p=self.owner;pool=self.cost('source');self.fund(p,[v+(1 if i==0 and self.mode=='buffer' else 0) for i,v in enumerate(pool)])
  if self.csvid in (COMBUSTION,BETRAYAL):self.emit('choose_target',ref='victim',player=p)
  self.emit('cast',ref='source',value=1);self.move('source','stack');self.wallet[p]=[1 if i==0 and self.mode=='buffer' else 0 for i in range(6)];self.stack=1;self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',p,self.wallet[p]);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
 def negative(self):
  p,k=self.owner,self.mode;pool=self.cost('source')
  if k=='short_generic':pool[0]-=1
  else:
   color=next(i for i in range(1,6) if pool[i]);pool[0]+=pool[color];pool[color]=0
  self.fund(p,pool);self.wallet[p]=list(pool);self.emit('cast',ref='source',value=0);self.emit('require_card',ref='source',prop='in_hand',value=1);self.primary_receipts(False);self.done()
 def search_inputs(self):
  p,c,k=self.owner,self.csvid,self.mode
  if k in ('named_filter','named_absent','grave_filter'):self.emit('observe_search_filters',value=1)
  if c==COMBUSTION:
   self.emit('choose_dialog',player=p,value=1 if k=='decline' else 0)
   if k=='decline':return
  if c==CRESCENDO:
   if self.has_basic:self.emit('choose_zone_card',player=p,value=self.rows['Forest']['csvid'])
   else:self.emit('choose_optional_zone',player=p,value=0)
  if k in ('grave_after_library','grave_cancel_library'):self.emit('choose_optional_zone',player=p,value=0)
  if k in ('search_none','named_absent'):self.emit('choose_optional_zone',player=p,value=0)
  else:self.emit('choose_zone_card',player=p,value=self.rows[COMPANIONS[c]]['csvid'])
 def filter_receipts(self):
  if self.mode not in ('named_filter','named_absent','grave_filter'):return
  if self.mode!='named_absent':self.emit('assert_offered_legal_card',player=self.owner,value=1,index=self.rows[COMPANIONS[self.csvid]]['csvid'])
  for r in ('wrong_name','wrong_type'):self.emit('assert_offered_legal_card',player=self.owner,value=0,index=self.rows[self.objects[r]['name']]['csvid'])
 def primary_receipts(self,applied):
  c,k=self.csvid,self.mode
  if c==COMBUSTION:
   if applied and k=='lethal':self.move('victim','graveyard')
   else:
    self.observe('victim','in_play',1);self.observe('victim','damage',6 if applied else 0)
    for stat in ('power','toughness'):self.observe('victim',stat,int(self.oracle[self.objects['victim']['name']][stat]))
  elif c==BETRAYAL:
   if applied and k!='indestructible':self.move('victim','graveyard')
   else:self.observe('victim','in_play',1)
  elif c==INFLUENCE:
   for r in list(self.foes):
    if applied and k in ('zero_toughness','shroud_foe') and r=='victim':self.move(r,'graveyard');continue
    self.observe(r,'minus1_counters',int(applied))
    for stat in ('power','toughness'):self.observe(r,stat,int(self.oracle[self.objects[r]['name']][stat])-int(applied))
   self.observe('own','minus1_counters',0)
   for stat in ('power','toughness'):self.observe('own',stat,3)
   self.observe('noncreature','minus1_counters',0)
   if k=='borrowed_creature':self.observe('victim','minus1_counters',0);self.observe('victim','power',2);self.observe('victim','toughness',2)
 def account(self):
  c,k=self.csvid,self.mode;self.move('source','graveyard')
  if k=='target_bounced':return
  self.primary_receipts(k!='countered')
  if k=='countered':return
  if self.has_basic:self.enter('basic',tapped=1)
  if self.chosen:
   self.move('named','hand');self.emit('bind_hand',ref='named',player=self.owner,value=self.rows[COMPANIONS[c]]['csvid']);self.emit('require_card',ref='named',prop='in_hand',value=1)
  if k not in ('decline','grave_first','grave_filter'):self.shuffles[self.owner]+=1;self.ordered[self.owner]=False
 def scene(self):
  k=self.mode
  if k in ('short_color','short_generic'):self.negative();return
  self.pending()
  if k=='countered':self.cast_paid('counter',response=True);self.settle(response=True);self.move('counter','graveyard')
  elif k=='target_bounced':
   self.cast_paid('answer',response=True,targets=('victim',));self.settle(response=True);self.move('answer','graveyard');self.move('victim','hand');self.emit('bind_hand',ref='victim',player=self.owners['victim'],value=self.rows[self.objects['victim']['name']]['csvid']);self.emit('require_card',ref='victim',prop='in_hand',value=1)
  else:self.search_inputs();self.settle();self.filter_receipts()
  self.account();self.done()
 def run(self):
  self.opening()
  if self.mode=='replay':
   cut=len(self.steps);self.scene();tail=deepcopy(self.steps[cut:]);blank=('','','',0,0,0,0,0);self.steps[cut:]=[('capture',*blank),*tail,('record_state',*blank),('ai_roundtrip',*blank),('restore',*blank),*deepcopy(tail),('assert_recorded_state',*blank)]
  else:self.scene()

def Board(c,name,mode,owner,rows,oracle):return (_ControlBoard if mode+'_'+str(owner)==CONTROLS[c] else MatrixBoard)(c,name,mode,owner,rows,oracle)
_old_operations=operations
def operations(raw):
 for x in raw:
  if x[0]=='observe_search_filters':yield dict(op=x[0],value=x[5])
  elif x[0]=='assert_offered_legal_card':yield dict(op=x[0],player=x[4],value=x[5],index=x[7])
  else:yield from _old_operations([x])
_control_expand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_control_expand(name,c,d,s,selected,rows,oracle)
 for r in out:
  if r['_recipe']['variant']!=CONTROLS[c]:r['_recipe']['untested_components']=MATRIX_GAPS[c]
 return out
