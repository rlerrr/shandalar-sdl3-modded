"""Paid whole-Oracle artifact/enchantment removal controls; actual input paths."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations
FAMILY='artifact_enchantment_removal_riders';PREFIX='ArtifactEnchantmentRemovalRidersRecipe';SEED=9030
PROFILE=Path(__file__).parent/'data'/f'{FAMILY}_wave9_profiles.json'
DETONATE,TRACE,MOLDER,JUSTICE,DUST,BLOW,HAVOC=490,7893,8609,2333,8647,13053,8162
CONTROLS={DETONATE:'artifact_x2_0',TRACE:'radiance_0',MOLDER:'artifact_life_x2_0',JUSTICE:'extra_green_0',DUST:'own_main_two_0',BLOW:'hybrid_red_0',HAVOC:'uncounterable_1'}
FEE={DETONATE:[2,0,0,0,1,0],TRACE:[1,0,0,0,0,1],MOLDER:[2,0,0,1,0,0],JUSTICE:[2,0,0,1,1,0],DUST:[2,0,0,0,0,2],BLOW:[1,0,0,0,1,0],HAVOC:[2,0,0,1,1,0]}
GAPS={c:[
 'Seven real positive paid controls first; broader matrix waits native calibration. Whole pinned Oracle and exact fees/targets/owner-zone/riders remain independent of engine results.',
 'Both seeded wallets cleared; successful source is on actual own main. Actual target/card choices and spell callbacks only, no direct destroy/exile/life/counter/history setters. Original unsupported choice/timing/damage-settlement intents remain held.',
 'Physical source/target zones and exact owner movement are observed after real resolution. Fatal source/counter hand guards stop before dependent receipts on rejected casts; later unexecuted tails are not projected.',
 'Optional extra-target/additional-payment/hybrid menu inputs must actually be offered. Arbitrary AI willingness or target/payment policy is not a rules Known; no unused-choice or harness baseline.',
 'Generic offturn Sorcery denial is unqualified under direct cast API. These own-main controls remain legal; later real Instant offturn/counter/protection boundaries use existing measured paths.'
 ] for c in CONTROLS}
GAPS[DETONATE]+=['Actual choose_x2 before legacy host target/payment path with total2R and real MillstoneMV2. Source stores native g_x_value. Correct controller damage2 and no-regeneration Oracle retained. No arbitrary damage carrier is inserted; actual settlement must be qualified before a life mismatch could be certified. Independent mismatchedX remains held unless actual X intent is consumed.']
GAPS[MOLDER]+=['Actual choose_x2 and target MillstoneMV2, printed2G and gain2. Native callback has an additional target-MV charge; do not pad funding or weaken the fee if wrong. Prospective source behavior is not preclassified. No regeneration result is claimed without an actual qualified window.']
GAPS[TRACE]+=['Actual target red Fervor and non-target red Furnace of Rath across seats both destroyed; white Glorious Anthem and artifact Millstone survive. Furnace has no dealt damage in this scene. Color masks are asserted before the paid white spell; only one real target is queued.']
GAPS[JUSTICE]+=['Actual base1R and additional1G with two distinct artifacts; displayed Continue1G is choice1, consumed only while next target and that payment exist. No Stop is queued after both artifacts exhausted. Correct gain1 per green payment; native target indices/bitset are not injected.']
GAPS[DUST]+=['Actual own-main source chooses two different eligible artifact/enchantment targets. First temporary targeting exclusion is natural production state. Optional decline/offturn one-target and late legality remain matrix obligations.']
GAPS[BLOW]+=['Only red hybrid funding is available, a real unique1R payment, no guessed menu. Source remains BOTH red+white (mask48), irrespective of payment color. Real Darksteel Relic indestructible target is exiled to its owner; no destroy substitution.']
GAPS[HAVOC]+=['Actual player1 source on own main and real Human0 paid Counterspell response avoid interpreting AI willingness as counterability. Counterspell may legally target an uncounterable spell; it must fail to counter it, and source must still destroy its actual artifact. Correct uncounterability retained despite unreachable native flag code; only actual capture may qualify a defect.']

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,printed_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),control_model='paid_artifact_enchantment_removal_rider')
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in CONTROLS or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole normal artifact/enchantment removal record required')
 return parameters(o,c)
def variants(s):return [CONTROLS[s['csvid']]]
def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or d.get('variants')!=variants(s):raise ValueError('Exact explicit removal control declaration required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for role in ('sources','witnesses'):
  for n,p in profiles()[role].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned '+n)

class Board(Ledger):
 def build(self):
  p,q,c=self.owner,self.foe,self.csvid
  self.add('victim','Fervor' if c==TRACE else 'Darksteel Relic' if c==BLOW else 'Millstone',q,'battlefield')
  if c==TRACE:
   self.add('shared','Furnace of Rath',p,'battlefield');self.add('unshared','Glorious Anthem',q,'battlefield');self.add('nonenchantment','Millstone',p,'battlefield')
  if c==JUSTICE:self.add('other','Crystal Ball',q,'battlefield')
  if c==DUST:self.add('other','Glorious Anthem',q,'battlefield')
  if c==HAVOC:self.add('counter','Counterspell',q,'hand')
  for seat,names in ((p,('Forest','Island')),(q,('Mountain','Plains'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def cost(self,r):return list(FEE[self.csvid]) if r=='source' else super().cost(r)
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
 def cast_source(self):
  p,c=self.owner,self.csvid;self.fund(p,self.cost('source'))
  if c==DETONATE:self.emit('choose_x',player=p,value=2)
  self.emit('choose_target',ref='victim',player=p)
  if c==JUSTICE:self.emit('choose_dialog',player=p,value=1);self.emit('choose_target',ref='other',player=p)
  if c==DUST:self.emit('choose_target',ref='other',player=p)
  self.emit('cast',ref='source',value=1);self.move('source','stack');self.wallet[p]=list(ZERO);self.stack=1
  self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
  if c==BLOW:self.observe('source','color',48)
 def counter_response(self):
  q=self.foe;self.fund(q,self.cost('counter'));self.emit('cast_response',ref='counter',value=1);self.move('counter','stack');self.wallet[q]=list(ZERO)
  self.emit('require_card',ref='counter',prop='in_hand',value=0);self.emit('assert_stack',value=2);self.mana('assert_mana',q);self.emit('resolve_response');self.emit('refresh');self.emit('assert_stack',value=0);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed');self.stack=0;self.move('counter','graveyard')
 def account(self):
  c=self.csvid;self.move('source','graveyard');self.move('victim','exile' if c in (DUST,BLOW) else 'graveyard')
  if c==TRACE:self.move('shared','graveyard')
  if c in (JUSTICE,DUST):self.move('other','exile' if c==DUST else 'graveyard')
  if c==DETONATE:self.life[self.foe]-=2
  if c==MOLDER:self.life[self.owner]+=2
  if c==JUSTICE:self.life[self.owner]+=1
 def run(self):
  self.emit('turn',player=self.owner);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if self.csvid==TRACE:
   self.observe('victim','color',16);self.observe('shared','color',16);self.observe('unshared','color',32)
  self.cast_source()
  if self.csvid==HAVOC:self.counter_response()
  else:self.settle()
  self.account();self.done()

def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  k,p=v.rsplit('_',1);b=Board(c,name,k,int(p),rows,oracle);b.run()
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines(),untested_components=GAPS[c])))
 return out

from copy import deepcopy
_ControlBoard=Board
COMMON=('own','buffer','wrong_color','lost_target','protected_response','replay')
BASE_KEY={c:v.rsplit('_',1)[0] for c,v in CONTROLS.items()};BASE_KEY[HAVOC]='artifact'
EXTRA={DETONATE:('zero','mv3','indestructible','protected','no_regen'),MOLDER:('zero','mv3','indestructible','protected','no_regen'),
 TRACE:('short_generic','colorless','multicolor'),JUSTICE:('short_base','base','red_extra','two_green','mixed','lost_green','indestructible_green','protected'),
 DUST:('short_generic','offturn','decline_second','lost_one','indestructible','protection_contrast'),
 BLOW:('short_generic','hybrid_white','protected_red','protected_white','offturn','artifact_creature'),HAVOC:('short_generic','land','protected')}
MODES={c:{p:(BASE_KEY[c],)+COMMON+EXTRA[c]+(('countered',) if c!=HAVOC else ()) for p in (0,1)} for c in CONTROLS}
MODES[DETONATE][0]+= ('foreign_owned',)
MODES[HAVOC][1]+= ('uncounterable','regen_ordinary')
MATRIX_GAPS={c:[
 'Whole Oracle, seven calibrated BODY/FULL and Wreak exact review remain literal. New scenes use real paid callbacks, actual target/owner/controller/color/MV facts, exact fees and physical zone receipts; no direct kill/exile/life/history writes.',
 'Only actual source choices are scripted. Molder has fixed-G initial native metadata and target-MV-dependent generic charge; it has no independent numericX offer here. Original independent-X draft/annotation is held with its superseding input proof. Detonate uses its real numericX input; ample buffer leaves independent residual1.',
 'Actual Counterspell, Boomerang and Heroic Intervention responses use an existing pending-spell context. Heroic gives actual target-controller permanents hexproof/indestructible; all targets illegal prevents the effect even on an uncounterable spell. No unexecuted guard tail, AI willingness or unsupported generic availability query is certified.',
 'Short/wrong-color rejection queues no target/payment intents. No own usable mana sources are supplied in those fixtures. Underfunded independently declaredX and underfunded additional-cost branch drafts remain held where native source offers only a target-derived payment or a different legal cost.',
 'Generic offturn Sorcery admission is unsupported; every successful Sorcery is cast on own real main. Only the printed Instants have offturn positives. Exact optional second-target Cancel is tested only through its native selector, never an unconditional extra Done.',
 'Ordinary hidden/privacy/random/terminal/AI strategy limitations remain original holds. Replay restores actual fixture/snapshot state. Any actual input error must be fixed or held, never normalized as rules behavior.'
 ] for c in CONTROLS}
MATRIX_GAPS[DETONATE]+=['Actual X0/2/3 and real artifactMV, plus indestructibleMV3 artifact that survives but controller still takes3. Real paid Confiscate changes controller while owner remains distinct; Aura naturally goes to ownerGY when host dies. No arbitrary damage carrier is inserted before observed need.']
MATRIX_GAPS[MOLDER]+=['Positive zero/MV2/MV3, overfunded residual1 and indestructibleMV3 still gains3. Current native target-derived payment prevents an independent mismatched-X action; keep that intent held rather than fake a numeric setter.']
MATRIX_GAPS[TRACE]+=['Actual current red, red/green and colorless enchantment targets control Radiance sweep. Colorless Molten Nursery has native color0 and no colorless spell is cast in its scene, so its unrelated damage trigger is not invoked. Actual invalid-target response prevents sweeping caster-owned shared-color Furnace, an independent fizzle witness.']
MATRIX_GAPS[JUSTICE]+=['Actual base only/red/green/two-green/mixed menus and distinct selected targets. Printed green gain is counted from real paid green components if the spell resolves with any valid target, including a green target that later leaves; indestructible destruction failure does not remove the gain. No synthetic paid-count or target bitset.']
MATRIX_GAPS[DUST]+=['Own-main optional second target, actual decline, offturn one-target, each late-loss orientation, indestructible exile and protection-from-red/green contrast under a white spell. Physical zone receipts precede any hand rebind.']
MATRIX_GAPS[BLOW]+=['Unique red/white vectors keep source red+white. A protection-from-red artifact excludes BOTH vectors. Indestructible and artifact-creature exile are physical effects, not destroy substitutions.']
MATRIX_GAPS[HAVOC]+=['Existing uncounterability control uses Human0 Counterspell and is preserved as an exact known row. New pure artifact/land effects do not assert uncontrolled AI Counterspell use. Actual Human0 Welding Jar regeneration contrast observes ordinary destruction; no-regeneration scenes separately attempt the same actual response without forcing an unavailable window.']

class MatrixBoard(_ControlBoard):
 def build(self):
  p,q,c,k=self.owner,self.foe,self.csvid,self.mode;self.target_owner=0 if k in ('no_regen','regen_ordinary') else p if k=='own' else q
  victim='Fervor' if c==TRACE else 'Darksteel Relic' if c==BLOW else 'Millstone'
  if k in ('protected','protected_red','protected_white','protection_contrast'):victim='Sphinx of the Steel Wind'
  if k in ('zero','artifact_creature'):victim='Ornithopter'
  if k=='mv3':victim='Crystal Ball'
  if k=='indestructible':victim='Darksteel Ingot' if c in (DETONATE,MOLDER) else 'Darksteel Relic'
  if k=='land':victim='Forest'
  if c==TRACE and k=='colorless':victim='Molten Nursery'
  if c==TRACE and k=='multicolor':victim='Fires of Yavimaya'
  self.add('victim',victim,self.target_owner,'battlefield')
  if c==TRACE:
   self.add('shared','Furnace of Rath',p,'battlefield');self.add('unshared','Glorious Anthem',q,'battlefield');self.add('nonenchantment','Millstone',p,'battlefield')
   if k=='multicolor':self.add('green_shared',"Gaea's Anthem",q,'battlefield')
  self.payments=[] if k in ('base','short_base') else ['red'] if k=='red_extra' else ['green','green'] if k=='two_green' else ['red','green'] if k=='mixed' else ['green']
  if c==JUSTICE and k not in ('base','short_base','protected'):
   self.add('other','Darksteel Relic' if k=='indestructible_green' else 'Crystal Ball',self.target_owner,'battlefield')
   if len(self.payments)==2:self.add('third','Jayemdae Tome',self.target_owner,'battlefield')
  if c==DUST:self.add('other','Glorious Anthem',self.target_owner,'battlefield')
  if k=='countered':self.add('counter','Counterspell',q,'hand')
  if k in ('lost_target','lost_one','lost_green'):self.add('response','Boomerang',0,'hand')
  if k=='protected_response':self.add('response','Heroic Intervention',self.target_owner,'hand')
  if k=='foreign_owned':self.add('theft','Confiscate',p,'hand')
  if k in ('no_regen','regen_ordinary'):self.add('jar','Welding Jar',0,'battlefield')
  for seat,names in ((p,('Forest','Island')),(q,('Mountain','Plains'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
  self.targets=['victim']
  if c==JUSTICE and k not in ('base','short_base','protected'):self.targets+=['other']+(['third'] if len(self.payments)==2 else [])
  if c==DUST and k not in ('offturn','decline_second'):self.targets+=['other']
  self.shrouded=False
 def cost(self,r):
  if r!='source':return super().cost(r)
  c,k=self.csvid,self.mode
  if c in (DETONATE,MOLDER):
   x=int(self.oracle[self.objects['victim']['name']]['cmc']);fee=[x,0,0,int(c==MOLDER),int(c==DETONATE),0]
  elif c==JUSTICE:fee=[1+len(self.payments),0,0,self.payments.count('green'),1+self.payments.count('red'),0]
  else:fee=list(FEE[c])
  if c==BLOW and k in ('hybrid_white','protected_white'):fee=[1,0,0,0,0,1]
  return fee
 def borrow(self):
  p=self.owner;self.cast_paid('theft',targets=('victim',));self.settle();self.move('theft','battlefield',p);self.objects['victim']['player']=p;self.emit('bind_permanent',ref='victim',player=p,value=self.rows['Millstone']['csvid'],index=-1);self.emit('require_card',ref='victim',prop='in_play',value=1);self.done()
 def cast_source(self):
  p,c,k=self.owner,self.csvid,self.mode;pool=self.cost('source')
  if k=='buffer':pool[0]+=1
  if k in ('short_generic','short_base'):pool[0]-=1
  if k=='wrong_color':pool[0]+=sum(pool[1:]);pool[1:]=[0]*5
  self.fund(p,pool);rejected=k in ('wrong_color','short_generic','short_base','protected','protected_red','protected_white')
  if not rejected:
   if c==DETONATE:self.emit('choose_x',player=p,value=int(self.oracle[self.objects['victim']['name']]['cmc']))
   self.emit('choose_target',ref='victim',player=p)
   if c==JUSTICE:
    for payment,r in zip(self.payments,self.targets[1:]):self.emit('choose_dialog',player=p,value=int(payment=='green'));self.emit('choose_target',ref=r,player=p)
   if c==DUST and k!='offturn':self.emit('choose_cancel_target',player=p) if k=='decline_second' else self.emit('choose_target',ref='other',player=p)
  self.emit('cast',ref='source',value=0 if rejected else 1)
  if rejected:self.wallet[p]=pool;self.emit('require_card',ref='source',prop='in_hand',value=1);self.emit('assert_stack',value=0);self.done();return False
  fee=self.cost('source');self.wallet[p]=[a-b for a,b in zip(pool,fee)];self.move('source','stack');self.stack=1;self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',p,self.wallet[p]);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
  if c==BLOW:self.observe('source','color',48)
  return True
 def respond(self):
  counter=self.mode=='countered';r='counter' if counter else 'response';caster=self.objects[r]['player'];self.fund(caster,self.cost(r))
  if not counter and self.mode!='protected_response':self.emit('choose_target',ref='other' if self.mode in ('lost_one','lost_green') else 'victim',player=caster)
  self.emit('cast_response',ref=r,value=1);self.wallet[caster]=list(ZERO);self.emit('require_card',ref=r,prop='in_hand',value=0);self.emit('assert_stack',value=2);self.mana('assert_mana',caster);self.emit('resolve_response');self.emit('refresh');self.emit('assert_stack',value=0);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed');self.stack=0;self.move(r,'graveyard')
  if self.mode in ('lost_target','lost_one','lost_green'):self.move('other' if self.mode in ('lost_one','lost_green') else 'victim','hand')
  if self.mode=='protected_response':self.shrouded=True
 def regen_settle(self):
  self.emit('choose_regeneration',ref='jar');self.emit('choose_target',ref='victim',player=0);self.emit('resolve');self.emit('refresh');self.emit('assert_stack',value=0);self.emit('assert_unused_choices',value=2 if self.mode=='no_regen' else 0);self.emit('assert_choices_consumed');self.stack=0
 def indestructible(self,r):return 'Indestructible' in self.oracle[self.objects[r]['name']].get('keywords',[])
 def account(self):
  c,k=self.csvid,self.mode;controller=self.objects['victim']['player'];valid=[r for r in self.targets if self.objects[r]['zone']=='battlefield' and not self.shrouded]
  if k=='countered':valid=[]
  if k=='regen_ordinary':
   self.move('jar','graveyard');self.tapped['victim']=1;self.observe('victim','tapped',1)
  elif valid:
   if c==TRACE:
    mask=lambda r:sum({'B':2,'U':4,'G':8,'R':16,'W':32}[v] for v in self.oracle[self.objects[r]['name']]['colors'])
    color=mask('victim');affected=[r for r,o in self.objects.items() if o['zone']=='battlefield' and 'Enchantment' in self.oracle[o['name']]['type_line'] and (r=='victim' or color and color&mask(r))]
    for r in affected:
     if not self.indestructible(r):self.move(r,'graveyard')
   else:
    for r in valid:
     if c in (DUST,BLOW):self.move(r,'exile')
     elif not self.indestructible(r):self.move(r,'graveyard')
   if c==DETONATE:self.life[controller]-=int(self.oracle[self.objects['victim']['name']]['cmc'])
   if c==MOLDER:self.life[self.owner]+=int(self.oracle[self.objects['victim']['name']]['cmc'])
   if c==JUSTICE:self.life[self.owner]+=self.payments.count('green')
  self.move('source','graveyard')
  if k=='foreign_owned':self.move('theft','graveyard')
 def scene(self):
  if self.mode=='foreign_owned':self.borrow()
  if self.csvid==TRACE:
   color=sum({'B':2,'U':4,'G':8,'R':16,'W':32}[v] for v in self.oracle[self.objects['victim']['name']]['colors']);self.observe('victim','color',color)
  if not self.cast_source():return
  if self.mode in ('countered','protected_response','lost_target','lost_one','lost_green'):self.respond()
  elif self.mode in ('no_regen','regen_ordinary'):self.regen_settle()
  else:self.settle()
  self.account();self.done()
  if self.mode in ('lost_target','lost_one','lost_green'):
   r='other' if self.mode in ('lost_one','lost_green') else 'victim';self.emit('bind_hand',ref=r,player=self.owners[r],value=self.rows[self.objects[r]['name']]['csvid'],index=-1);self.emit('require_card',ref=r,prop='in_hand',value=1);self.done()
 def run(self):
  self.current=self.foe if self.mode=='offturn' else self.owner;self.emit('turn',player=self.current);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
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
