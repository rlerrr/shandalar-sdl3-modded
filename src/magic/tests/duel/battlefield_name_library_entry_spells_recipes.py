"""Paid controls for battlefield-name library entry spells."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations
FAMILY='battlefield_name_library_entry_spells'
PREFIX='BattlefieldNameLibraryEntrySpellsRecipe'
SEED=9034
PROFILE=Path(__file__).parent/'data'/f'{FAMILY}_wave9_profiles.json'
BIFURCATE,CLARION,CHANT=4394,9934,11799
CONTROLS={BIFURCATE:'foreign_name_0',CLARION:'five_tapped_0',CHANT:'two_creatures_0'}
GAPS={c:[
 'One actual paid own-main whole-card control. Both fixture mana pools cleared; exact fee, source graveyard, matching library identities and physical battlefield counts observed. Complete pinned Oracle remains independent of implementation.',
 'Only actual native target, non-targeted permanent selections, displayed Manual-search dialog and named library selections are planned. No direct entry, token/name/effect setter or assumed AI search policy.',
 'No observe_search_filters for Clarion: its native predicate consumes selected-name budget. Correct tapped-entry expectation is preserved; any defect requires actual runtime evidence.',
 'Target lifecycle, fail-to-find, duplicate-name budget, resolution-time affected set, counter, fees and replay expansion wait positive-control calibration. Optional AI search and copied/transformed/no-name witnesses remain explicit holds.'
 ] for c in CONTROLS}
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,printed_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),control_model='paid_name_search_and_physical_entry')
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in CONTROLS or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact normal whole name-search spell required')
 return parameters(o,c)
def variants(s):return [CONTROLS[s['csvid']]]
def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or d.get('variants')!=variants(s):raise ValueError('Exact explicit name-search control required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for role in ('sources','witnesses'):
  for n,p in profiles()[role].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned '+n)
class Board(Ledger):
 def build(self):
  if self.csvid==BIFURCATE:
   self.add('original','Grizzly Bears',1,'battlefield');self.add('found','Grizzly Bears',0,'library');self.found=['found']
  elif self.csvid==CLARION:
   self.originals=[];self.found=[]
   for i,n in enumerate(('Plains','Island','Swamp','Mountain','Forest')):
    a,b=f'original{i}',f'found{i}';self.add(a,n,0,'battlefield');self.tapped[a]=1;self.originals.append(a);self.add(b,n,0,'library');self.found.append(b)
  else:
   self.add('bear','Grizzly Bears',0,'battlefield');self.add('giant','Hill Giant',0,'battlefield')
   self.add('foreign','Armored Cancrix',1,'battlefield');self.add('found_giant','Hill Giant',0,'library');self.add('found_bear','Grizzly Bears',0,'library');self.found=['found_giant','found_bear']
  self.add('wrong_name','Shock',0,'library');self.add('foe_deck','Forest',1,'library')
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
 def matching(self,name,prop,value):self.emit('assert_matching_permanents',player=0,index=self.rows[name]['csvid'],prop=prop,value=value)
 def run(self):
  self.emit('turn',player=0);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  self.cast_paid('source',targets=('original',) if self.csvid==BIFURCATE else ())
  if self.csvid==CLARION:
   for r in self.originals:self.emit('choose_target',ref=r,player=0)
  if self.csvid==CHANT:self.emit('choose_dialog',player=0,value=1)
  for r in self.found:self.emit('choose_zone_card',player=0,value=self.rows[self.objects[r]['name']]['csvid'])
  self.settle();self.move('source','graveyard')
  for r in self.found:self.move(r,'battlefield');self.tapped[r]=int(self.csvid==CLARION)
  self.ordered[0]=False;self.shuffles[0]+=1
  if self.csvid==BIFURCATE:
   self.matching('Grizzly Bears','tapped',0);self.matching('Grizzly Bears','power',2);self.matching('Grizzly Bears','toughness',2);self.observe('original','in_play',1)
  elif self.csvid==CLARION:
   for r in self.originals:self.matching(self.objects[r]['name'],'tapped',1)
  else:
   for n,p,t in (('Grizzly Bears',2,2),('Hill Giant',3,3)):
    self.matching(n,'power',p);self.matching(n,'toughness',t);self.matching(n,'tapped',0)
   self.observe('foreign','in_play',1)
  self.done()
def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  k,p=v.rsplit('_',1);b=Board(c,name,k,int(p),rows,oracle);b.run()
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines(),untested_components=GAPS[c])))
 return out

from copy import deepcopy
_ControlBoard=Board
_control_expand=expand
MATRIX={
 BIFURCATE:('own_target','original_tapped','one_card','duplicate_library','no_match','empty_library','countered','bounced','short_generic','short_color','buffer','replay'),
 CLARION:('mixed','duplicates','short_library','no_match','underfive','zero_permanents','shroud_choice','countered','short_green','short_white','short_blue','replay'),
 CHANT:('one_creature','zero_creatures','foe_exclusion','duplicates','decline','short_library','late_flash','removed_before','countered','short_generic','short_color','buffer','replay')}
MATRIX_GAPS={c:list(GAPS[c])+[
 'Expanded paid controller/name/multiplicity/optional-search and current-resolution-set boundaries, actual Counterspell/Unsummon responses, exact deficient budgets and native replay. Calibrated control BODY/FULL stays unchanged.',
 'Matching original/new objects are observed by exact public multiplicities and all-matching properties; no guessed new-copy ordinal. Clarion uses actual non-target selections and never scans its consuming predicate.',
 'Animated noncreature permanent names, transformed/copied/no-name objects, actor1 optional search strategies and concealed-library visibility are held until independent native witnesses qualify those exact branches.'
 ] for c in CONTROLS}
def variants(s):return [CONTROLS[s['csvid']]]+[m+'_0' for m in MATRIX[s['csvid']]]
class MatrixBoard(_ControlBoard):
 def build(self):
  c,k=self.csvid,self.mode;self.originals=[];self.found=[]
  if c==BIFURCATE:
   self.add('original','Grizzly Bears',0 if k=='own_target' else 1,'battlefield')
   self.tapped['original']=int(k=='original_tapped')
   if k not in ('no_match','empty_library'):
    self.add('found','Grizzly Bears',0,'library');self.found=['found']
   if k=='duplicate_library':self.add('extra_found','Grizzly Bears',0,'library')
   if k not in ('empty_library','one_card'):self.add('wrong_name','Shock',0,'library')
  elif c==CLARION:
   ns=['Plains','Island','Swamp','Mountain','Forest']
   if k=='mixed':ns=['Grizzly Bears','Hill Giant','Spellbook','Forest','Telepathy']
   elif k=='duplicates':ns=['Forest','Forest','Plains','Island','Mountain']
   elif k=='shroud_choice':ns=['Deadly Insect','Island','Swamp','Mountain','Forest']
   elif k=='underfive':ns=ns[:4]
   elif k=='zero_permanents':ns=[]
   for i,n in enumerate(ns):
    r=f'original{i}';self.add(r,n,0,'battlefield');self.tapped[r]=1;self.originals.append(r)
   chosen=[] if k in ('no_match','zero_permanents') else ns[:2] if k=='short_library' else ns
   for i,n in enumerate(chosen):r=f'found{i}';self.add(r,n,0,'library');self.found.append(r)
   self.add('wrong_name','Shock',0,'library');self.add('foreign','Armored Cancrix',1,'battlefield')
  else:
   ns=[] if k=='zero_creatures' else ['Grizzly Bears'] if k in ('one_creature','foe_exclusion','decline','late_flash','removed_before') else ['Grizzly Bears','Grizzly Bears'] if k=='duplicates' else ['Grizzly Bears','Hill Giant']
   for i,n in enumerate(ns):r=f'original{i}';self.add(r,n,0,'battlefield');self.originals.append(r)
   self.add('foreign','Hill Giant' if k=='foe_exclusion' else 'Armored Cancrix',1,'battlefield')
   if k=='late_flash':self.add('late','Ashcoat Bear',0,'hand')
   search=list(reversed(ns))
   if k=='late_flash':search=['Ashcoat Bear',*search]
   if k=='short_library':search=['Grizzly Bears']
   if k=='zero_creatures':search=['Grizzly Bears']
   for i,n in enumerate(search):r=f'found{i}';self.add(r,n,0,'library');self.found.append(r)
   if k=='foe_exclusion':self.add('foreign_name','Hill Giant',0,'library')
   self.add('wrong_name','Shock',0,'library')
   if k in ('zero_creatures','removed_before','decline'):self.found=[]
  self.add('foe_deck','Forest',1,'library')
  if k=='countered':self.add('answer','Counterspell',0,'hand')
  if k in ('bounced','removed_before'):self.add('answer','Unsummon',0,'hand')
 def opening(self):
  self.emit('turn',player=0);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
 def source_pending(self):
  fee=self.cost('source');pool=list(fee)
  if self.mode=='buffer':pool[0]+=1
  self.fund(0,pool)
  if self.csvid==BIFURCATE:self.emit('choose_target',ref='original',player=0)
  self.emit('cast',ref='source',value=1);self.move('source','stack');self.wallet[0]=[a-b for a,b in zip(pool,fee)];self.stack=1
  self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',0,self.wallet[0]);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
 def resolution_choices(self):
  if self.csvid==CLARION:
   for r in self.originals:self.emit('choose_target',ref=r,player=0)
  if self.csvid==CHANT:self.emit('choose_dialog',player=0,value=1)
  if self.mode=='decline':self.emit('choose_zone',player=0,value=-1)
  else:
   if self.csvid==CHANT and self.mode=='short_library':self.emit('choose_zone',player=0,value=-1)
   for r in self.found:self.emit('choose_zone_card',player=0,value=self.rows[self.objects[r]['name']]['csvid'])
   if (self.csvid==BIFURCATE and self.mode=='no_match') or (self.csvid==CLARION and self.mode in ('no_match','short_library')):self.emit('choose_zone',player=0,value=-1)
 def account(self,found=True):
  self.move('source','graveyard')
  if found:
   for r in self.found:self.move(r,'battlefield');self.tapped[r]=int(self.csvid==CLARION)
   self.ordered[0]=False;self.shuffles[0]+=1
 def stats(self):
  # Clarion originals are intentionally tapped, so all matching copies must
  # be tapped too. Other scenes inspect creature stats without stale refs.
  if self.csvid==CLARION:
   for n in sorted({self.objects[r]['name'] for r in self.originals}):self.matching(n,'tapped',1)
  elif self.csvid==BIFURCATE:
   if self.objects['original']['zone']=='battlefield':self.observe('original','tapped',int(self.mode=='original_tapped'))
   if any(o['name']=='Grizzly Bears' and o['zone']=='battlefield' and o['player']==0 for o in self.objects.values()):self.matching('Grizzly Bears','tapped',0)
  else:
   for n in sorted({o['name'] for o in self.objects.values() if o['zone']=='battlefield' and o['player']==0}):
    for stat in ('power','toughness'):
     if stat in self.oracle[n]:self.matching(n,stat,int(self.oracle[n][stat]))
    self.matching(n,'tapped',0)
 def scene(self):
  k,c=self.mode,self.csvid
  if k.startswith('short_') and k!='short_library':
   pool=self.cost('source');color={'short_green':3,'short_white':5,'short_blue':2}.get(k)
   if color is None:color=0 if k=='short_generic' else next(i for i in range(1,6) if pool[i])
   pool[color]-=1;self.fund(0,pool);self.wallet[0]=pool;self.emit('cast',ref='source',value=0);self.emit('require_card',ref='source',prop='in_hand',value=1);self.done();return
  self.source_pending()
  if k=='countered':
   self.cast_paid('answer',response=True);self.settle(response=True);self.move('answer','graveyard');self.account(False)
  elif k=='bounced':
   self.cast_paid('answer',response=True,targets=('original',));self.settle(response=True);self.move('answer','graveyard');self.move('original','hand');self.account(False)
  else:
   if k=='removed_before':self.cast_paid('answer',response=True,targets=('original0',))
   elif k=='late_flash':self.cast_paid('late',response=True)
   self.resolution_choices();self.settle(response=k in ('removed_before','late_flash'))
   if k=='removed_before':self.move('answer','graveyard');self.move('original0','hand')
   elif k=='late_flash':self.move('late','battlefield');self.tapped['late']=0
   self.account()
  self.stats();self.done()
  if self.mode=='buffer':self.fund(0,ZERO);self.wallet[0]=list(ZERO);self.done()
 def run(self):
  self.opening()
  if self.mode=='replay':
   cut=len(self.steps);self.scene();tail=deepcopy(self.steps[cut:]);blank=('','','',0,0,0,0,0)
   self.steps[cut:]=[('capture',*blank),*tail,('record_state',*blank),('ai_roundtrip',*blank),('restore',*blank),*deepcopy(tail),('assert_recorded_state',*blank)]
  else:self.scene()
def Board(c,name,mode,owner,rows,oracle):
 return (_ControlBoard if mode+'_'+str(owner)==CONTROLS[c] else MatrixBoard)(c,name,mode,owner,rows,oracle)
def expand(name,c,d,s,selected,rows,oracle):
 out=_control_expand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if row['_recipe']['variant']!=CONTROLS[c]:row['_recipe']['untested_components']=MATRIX_GAPS[c]
 return out
