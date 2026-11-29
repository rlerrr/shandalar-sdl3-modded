"""Whole-Oracle paid hand-to-library positive controls."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations
FAMILY='hand_to_library_transition_spells'
PREFIX='HandToLibraryTransitionSpellsRecipe'
SEED=9029
PROFILE=Path(__file__).parent/'data'/f'{FAMILY}_wave9_profiles.json'
MEMORIES,GROWTH,GAMES,QUESTIONS=2926,2125,6177,16173
CONTROLS={MEMORIES:'choose_two_0',GROWTH:'target_choose_three_0',GAMES:'exchange_0',QUESTIONS:'life_and_top_0'}
GAPS={c:[
 'Four released positive controls only; complete matrix waits actual control calibration. Whole pinned Oracle remains independent of eventual capture.',
 'Actual paid legal own-main casts and logical in_hand versus raw zone0 pending-stack bookkeeping. No fake hand/library movement, manual shuffle or synthetic chooser effect in the emitted actions.',
 'Existing actual zone selectors use caster or target-player role as printed. Sequential top pushes reverse the selected sequence; exact identities/order must be calibrated by first real controls before a broader matrix.',
 'Unforced heterogeneous AI choice/order is not a rules expectation. If a branch does not offer the actual intended selector, preserve original intent as a capability hold; never force extra choices or baseline input errors.',
 'Private look/reveal UI, generic offturn Sorcery denial and terminal empty-draw outcomes are unobserved. Card selection and physical owner-zone receipts do not claim visual privacy.'
 ] for c in CONTROLS}
GAPS[GAMES]+=['Oracle target-owned intermediate hand-on-library order is not mandated: search of the whole resulting library followed by shuffle makes it irrelevant to final chosen identities/multisets. Actor1 native land preference is a legal strategy; use only offered explicit choices or homogeneous/invariant outcomes, not an AI-policy known.']

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,whole_clauses=o['oracle_text'].splitlines(),model='actual_paid_hand_to_library_transition')
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in CONTROLS or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole normal hand-to-library Sorcery required')
 return parameters(o,c)
def variants(s):return [CONTROLS[s['csvid']]]
def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or d.get('variants')!=variants(s):raise ValueError('Exact explicit four-card draft control declaration required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for role in ('sources','witnesses'):
  for n,p in profiles()[role].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned '+n)

class Board(Ledger):
 def build(self):
  p,q=self.owner,self.foe
  names=('Forest','Island') if self.csvid==GAMES else ('Forest','Island','Mountain','Grizzly Bears')
  for i,n in enumerate(names):self.add(f'hand{i}',n,q,'hand')
  for seat,names in ((p,('Island','Forest')),(q,('Mountain','Grizzly Bears'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):
   if self.ordered[p]:self.assert_top(p)
   else:self.emit('assert_zone',player=p,zone=2,value=len(self.library[p]))
 def to_top(self,r):
  owner=self.owners[r];self.move(r,'library');self.library[owner].insert(0,r)
 def source_cast(self):
  p=self.owner;self.fund(p,self.cost('source'))
  # GS_CAN_ONLY_TARGET_OPPONENT assigns its unique player automatically.
  if self.csvid in (MEMORIES,GROWTH):self.emit('choose_player',player=p,value=self.foe)
  self.emit('cast',ref='source',value=1);self.move('source','stack');self.wallet[p]=list(ZERO);self.stack=1
  self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
 def source_choices(self):
  if self.csvid==MEMORIES:self.selected=['hand0','hand2'];chooser=self.owner
  elif self.csvid==GROWTH:self.selected=['hand0','hand1','hand2'];chooser=self.foe
  elif self.csvid==QUESTIONS:self.selected=['hand1'];chooser=self.foe
  else:self.selected=[f'deck{self.foe}_1','hand0'];chooser=self.owner
  for r in self.selected:self.emit('choose_zone_card',player=chooser,value=self.rows[self.objects[r]['name']]['csvid'])
 def account(self):
  if self.csvid==GAMES:
   # Native slot-loop order is unclaimed; only the complete pool and chosen IDs matter.
   for r in ('hand0','hand1'):self.to_top(r)
   for r in self.selected:self.move(r,'hand')
   self.shuffles[self.foe]+=1;self.ordered[self.foe]=False
  else:
   for r in self.selected:self.to_top(r)
   if self.csvid==QUESTIONS:self.life[self.foe]-=3
  self.move('source','graveyard')
 def run(self):
  self.emit('turn',player=self.owner);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  self.source_cast();self.source_choices();self.settle();self.account();self.done()
  if self.csvid==GAMES:
   for r in self.selected:
    self.emit('bind_hand',ref=r,player=self.foe,value=self.rows[self.objects[r]['name']]['csvid'],index=-1);self.emit('require_card',ref=r,prop='in_hand',value=1)
   self.done()

def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  k,p=v.rsplit('_',1);b=Board(c,name,k,int(p),rows,oracle);b.run()
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines(),untested_components=GAPS[c])))
 return out

# The four measured controls keep their exact model and FULL metadata above.
from copy import deepcopy
_ControlBoard=Board
COMMON=('one','empty','short_generic','wrong_color','countered','protected','late_shroud','replay')
MODES={MEMORIES:{p:('choose_two','choose_other','self','reverse','three_hand')+COMMON for p in (0,1)},
 GROWTH:{p:('target_choose_three','two','four','self','reverse')+COMMON for p in (0,1)},
 GAMES:{p:('exchange','three_hand','short_library')+(('choose_other',) if p==0 else ())+COMMON for p in (0,1)},
 QUESTIONS:{p:('life_and_top','choose_other','two','three_hand')+COMMON for p in (0,1)}}
MATRIX_GAPS={c:[
 'Whole pinned Oracle remains independent of source results. Actual paid legal own-main casts, exact fee/pools, source/target physical owner movement and real chooser roles are observed. Original four calibrated BODY/FULL remain literal.',
 'Caster selects Agonizing cards; targeted player selects Stunted/Prying cards. Real named zone choices are sequential top pushes, so later selected card is on top. Exact hand/library counts and untouched suffix are independent expectations.',
 'Raw zone0 includes pending stack instance; logical in_hand is separately guarded. Negative fees use no own battlefield mana sources; failed cast must retain its original full hand and pool. Missing/blocked admission stops at fatal in_hand guard before resolution choices.',
 'Protected admission gives both players real Ivory Mask for two-player-target spells, or only the opponent for opponent-only spells. This avoids forcing an illegal picker when another legal player remains. Actual late Gilded Light makes the committed sole target illegal; no resolution-only choice is queued in those or countered scenes.',
 'Generic direct-cast Sorcery offturn denial is unsupported and held. All successful sources cast on legal own main. Actual opposing Instant Counterspell/Gilded Light responses exercise distinct timing; no phase rewrite or invented past turn.',
 'Private visual hand visibility, arbitrary multiplayer and terminal empty-draw outcomes are unobserved. Unoffered heterogenous AI intent is held rather than classified as rules or protocol known; actual source choice inputs require future capture qualification.'
 ] for c in CONTROLS}
MATRIX_GAPS[GAMES]+=['Human0 selects actual named cards from the whole resulting opponent library. Actor1 scenes use homogeneous Forest hand/library so its native land-preference route has only legal choice-equivalent outcomes; no claim about arbitrary AI search strategy. A zero-card hand still leads to a real shuffle. Short old library still contains all actual moved hand cards; exact returned count is initial hand count, not old library count. Intermediate target-owned hand order before search is unclaimed; shuffled order is checked as multiset/count only. New hand instances are not dereferenced through obsolete aliases.']
MATRIX_GAPS[QUESTIONS]+=['Actual lose_life3 is independent of hand count, including zero. No damage packet, prevention carrier or inferred pending damage result. The opponent alone chooses an available hand card when nonempty.']

class MatrixBoard(_ControlBoard):
 def build(self):
  p,q,k,c=self.owner,self.foe,self.mode,self.csvid;self.target=p if k=='self' else q
  number=0 if k=='empty' else 1 if k=='one' else 2 if k=='two' or c==GAMES and k!='three_hand' else 3 if k=='three_hand' else 4
  if c==GAMES and k not in ('three_hand','empty','one'):number=2
  names=['Forest','Island','Mountain','Grizzly Bears'][:number]
  if c==GAMES and p==1:names=['Forest']*number
  for i,n in enumerate(names):self.add(f'hand{i}',n,self.target,'hand')
  for seat in (p,q):
   names=['Island','Forest'] if seat==p else ['Mountain','Grizzly Bears']
   if c==GAMES and p==1 and seat==q:names=['Forest','Forest']
   if c==GAMES and k=='short_library' and seat==q:names=[]
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
  if k=='countered':self.add('counter','Counterspell',q,'hand')
  if k=='late_shroud':self.add('shield','Gilded Light',self.target,'hand')
  if k=='protected':
   self.add('mask_target','Ivory Mask',self.target,'battlefield')
   if c in (MEMORIES,GROWTH):self.add('mask_other','Ivory Mask',1-self.target,'battlefield')
 def source_cast(self):
  p,k=self.owner,self.mode;fee=self.cost('source');pool=list(fee)
  if k=='short_generic':pool[0]-=1
  if k=='wrong_color':
   color=3 if self.csvid==GROWTH else 1;pool[0]+=pool[color];pool[color]=0
  self.fund(p,pool)
  rejected=k in ('short_generic','wrong_color','protected')
  if not rejected and self.csvid in (MEMORIES,GROWTH):self.emit('choose_player',player=p,value=self.target)
  self.emit('cast',ref='source',value=0 if rejected else 1)
  if rejected:
   self.wallet[p]=pool;self.emit('require_card',ref='source',prop='in_hand',value=1);self.emit('assert_stack',value=0);self.done();return False
  self.move('source','stack');self.wallet[p]=list(ZERO);self.stack=1;self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed');return True
 def source_choices(self):
  k,c=self.mode,self.csvid;hand=[r for r,o in self.objects.items() if r.startswith('hand') and o['zone']=='hand'];qty=2 if c==MEMORIES else 3 if c==GROWTH else 1
  if c==GAMES:
   if self.owner==1:self.selected=hand[:]
   elif not hand:self.selected=[]
   elif k=='short_library':self.selected=hand[:]
   elif k=='choose_other':self.selected=['hand1',f'deck{self.foe}_0']
   else:self.selected=([f'deck{self.foe}_1']+hand)[:len(hand)]
   chooser=self.owner
  else:
   if k in ('choose_other','reverse'):hand=list(reversed(hand))
   self.selected=hand[:qty];chooser=self.owner if c==MEMORIES else self.target
  for r in self.selected:self.emit('choose_zone_card',player=chooser,value=self.rows[self.objects[r]['name']]['csvid'])
 def account(self):
  if self.csvid==GAMES:
   for r,o in self.objects.items():
    if r.startswith('hand') and o['zone']=='hand':self.to_top(r)
   for r in self.selected:self.move(r,'hand')
   self.shuffles[self.foe]+=1;self.ordered[self.foe]=False
  else:
   for r in self.selected:self.to_top(r)
   if self.csvid==QUESTIONS:self.life[self.target]-=3
  self.move('source','graveyard')
 def answer(self):
  counter=self.mode=='countered';r='counter' if counter else 'shield';caster=self.foe if counter else self.target
  self.fund(caster,self.cost(r));self.emit('cast_response',ref=r,value=1);self.wallet[caster]=list(ZERO);self.emit('require_card',ref=r,prop='in_hand',value=0);self.emit('assert_stack',value=2);self.mana('assert_mana',caster);self.emit('resolve_response');self.emit('refresh');self.move(r,'graveyard');self.move('source','graveyard');self.stack=0;self.done()
 def scene(self):
  if not self.source_cast():return
  if self.mode in ('countered','late_shroud'):self.answer();return
  self.source_choices();self.settle();self.account();self.done()
 def run(self):
  self.emit('turn',player=self.owner);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if self.mode=='replay':
   cut=len(self.steps);self.scene();tail=deepcopy(self.steps[cut:]);blank=('','','',0,0,0,0,0);self.steps[cut:]=[('capture',*blank),*tail,('record_state',*blank),('ai_roundtrip',*blank),('restore',*blank),*deepcopy(tail),('assert_recorded_state',*blank)]
  else:self.scene()
def Board(c,n,k,p,*args,**kwargs):return (_ControlBoard if k+'_'+str(p)==CONTROLS[c] else MatrixBoard)(c,n,k,p,*args,**kwargs)
def variants(s):return [k+'_'+str(p) for p in (0,1) for k in MODES[s['csvid']][p]]
_control_expand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_control_expand(name,c,d,s,selected,rows,oracle)
 for r in out:
  if r['_recipe']['variant']!=CONTROLS[c]:r['_recipe']['untested_components']=MATRIX_GAPS[c]
 return out
