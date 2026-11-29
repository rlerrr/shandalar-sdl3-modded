"""Whole-Oracle targeted returns; independent fees, owner zones and riders."""
from copy import deepcopy
from functools import lru_cache
from pathlib import Path
import json
from recipes import step, cost_from_oracle
from death_counter_trigger_recipes import exact
from upkeep_mandatory_payments_recipes import PaidBoard, ZERO, ZONES
from modal_spell_effect_transitions_recipes import _PilotBoard as ReceiptBoard
from modal_selected_effect_sets_recipes import operations as inherited_operations

FAMILY='targeted_permanent_return_spells'; PREFIX='TargetedPermanentReturnSpellsRecipe'; SEED=9013
PROFILE=Path(__file__).parent/'data'/f'{FAMILY}_wave9_profiles.json'
GALE,TRADE,WAKE,REPEAL,WITHDRAW,SNAP,SUPPLANT,OUTCOME=14438,10725,4981,8114,4920,1344,14637,16476
MODES={GALE:('six','aura_host','lost_one','countered','short','replay'),
 TRADE:('pair','own_land','enemy_land','foreign_owner','lost_own','lost_enemy','countered','short','replay'),
 WAKE:('x2','x1','x0','lost_one','countered','short','replay'),
 REPEAL:('x2','zero_value','mismatched_x','lost_target','countered','short','replay'),
 WITHDRAW:('unfunded','pay','decline','lost_first','lost_second','countered','short','replay'),
 SNAP:('two_lands','one_land','zero_lands','foreign_owner','lost_target','countered','short','replay'),
 SUPPLANT:('enemy','own','foreign_owner','grown','real_token','lost_target','countered','short','replay'),
 OUTCOME:('two','one','zero','foreign_owner','token_scope','lost_one','countered','short','replay')}
# Voluntary cancellation and mismatched-X selection are real human inputs.
# The payer of Withdraw pay/decline is always human0, independently of caster.
HUMAN_ONLY={(REPEAL,'mismatched_x')}
GAPS={c:['Full printed Oracle is independently pinned. Real selections and costs are source-backed input annotations awaiting capture, never rules expectations. No arbitrary multiplayer, direct callback invocation or unrestricted priority claim. Every target-loss response is a paid real spell; resolve_response fully drains the stack.'] for c in MODES}
GAPS[GALE]+=['Exactly six distinct target occurrences are exercised. Aura and its host are both actually selected in the Aura scene; final owner zones follow the simultaneous return contract. Fewer-than-six preliminary raw can_cast is not used as a substitute for actual target admission.']
GAPS[TRADE]+=['Controller-restricted first/second selection and real paid Confiscate prove owner return. A copied control flag or stale physical ref is never substituted.']
GAPS[WAKE]+=['Game X and printed XUUU fee remain independent of native target-count-derived extra charging. Positive casts start with2X generic to permit the observed-source possible second charge while expecting X generic left; this exposes overcharge. A single numeric X intent belongs to ordinary casting; native target cap derives from the remaining pool, so no unoffered Done is appended when the cap is reached. Exact-budget positive casts are held until actual calibration; X0 is retained.']
GAPS[REPEAL]+=['Printed XU cost and target MV equality are independent. Native target-MV charge can overcharge; positive X2 startsC4/U1 and expectsC2 remaining. The human mismatched-X admission ends immediately with cast0 and strict consumption, without dependent effects. AI mismatch and exact-budget positive casts are held until actual calibration.']
GAPS[WITHDRAW]+=['Pay and voluntary decline use a real human0 second-target controller for either caster seat. Unfunded scenes constrain ability to pay rather than asserting an arbitrary funded AI strategy. Native generic charge may require an actual pool click; inputs are explicit and must be calibrated, never baselined as protocols.']
GAPS[SNAP]+=['Zero/one/two real land choices occur only on successful resolution, including an opposing land. No resolution-only input is queued for countered or lost-target scenes. Active untap helper input cardinality awaits actual capture; no fabricated internal effect is used.']
GAPS[SUPPLANT]+=['Real paid Dragon Fodder supplies actual Goblin tokens; no generic spawn. A copied vanilla creature and a temporarily grown creature prove base copy characteristics. Arbitrary copied ETB abilities and other copy-layer interactions remain unobserved, without changing this spell Oracle.']
GAPS[OUTCOME]+=['Real paid Confiscate proves borrowed owner return does not count as returned-to-your-hand draw. Land, enemy and real Goblin witnesses stay untouched; this is effect-scope evidence, not a claim an illegal target was offered. Native10-target cap and arbitrary larger sets are held for a dedicated clean admission probe. Terminal draw-loss observer is held; libraries here remain adequate.']

class Board(ReceiptBoard):
 def __init__(self,c,name,mode,owner,rows,oracle):
  PaidBoard.__init__(self,c,name,mode,owner,rows,oracle)
  self.wallet=[list(ZERO),list(ZERO)];self.owners={'source':owner};self.tapped={};self.damage={};self.plus={};self.buffs={};self.permanent_buffs={};self.zombies=set();self.token_meta={};self.bound=set();self.athreos_creature=False;self.haunted=False;self.current=owner
  self.mode_key={GALE:'six',TRADE:'pair',WAKE:'x2',REPEAL:'x2',WITHDRAW:'unfunded',SNAP:'two_lands',SUPPLANT:'enemy',OUTCOME:'two'}[c] if mode in ('countered','short','replay') else mode
  self.x=0 if self.mode_key in ('x0','zero_value') else 1 if self.mode_key in ('x1','mismatched_x') else 2
  self.build()
  for p in (0,1):
   for i in range(10):self.add(f'deck{p}_{i}','Forest',p,'library')
  if mode=='countered':self.add('counter','Counterspell',self.foe,'hand')
  if self.mode_key.startswith('lost_'):self.add('answer','Boomerang',owner,'hand')
  if self.mode_key=='foreign_owner':self.add('theft','Confiscate',owner,'hand')
  self.setup=[(r,p,z,i,(1 if self.tapped.get(r) else 8) if z==1 else f) for r,p,z,i,f in self.setup]
  for r,o in self.objects.items():
   self.owners.setdefault(r,o['player'])
   if o['zone']=='battlefield':self.tapped.setdefault(r,0)
 def build(self):
  p,q,k,c=self.owner,self.foe,self.mode_key,self.csvid
  if c==GALE:
   for r,n,s in [('first','Wild Mongrel',q),('second','Sage of Lat-Nam',q),('third','Spellbook',q),('fifth','Darksteel Myr',p),('sixth','Grizzly Bears',p)]:self.add(r,n,s,'battlefield')
   self.add('fourth','Holy Strength' if k=='aura_host' else 'Fervor',p,'hand' if k=='aura_host' else 'battlefield')
  elif c==TRADE:
   self.add('first','Island' if k=='own_land' else 'Sage of Lat-Nam',q if k=='foreign_owner' else p,'battlefield');self.add('second','Forest' if k=='enemy_land' else 'Wild Mongrel',q,'battlefield')
  elif c==WAKE:
   self.add('first','Wild Mongrel',q,'battlefield');self.add('second','Spellbook',q,'battlefield')
  elif c==REPEAL:self.add('first','Spellbook' if k=='zero_value' else 'Grizzly Bears',q,'battlefield')
  elif c==WITHDRAW:
   self.add('first','Wild Mongrel',1,'battlefield');self.add('second','Grizzly Bears',0 if k in ('pay','decline') else 1,'battlefield')
  elif c==SNAP:
   self.add('first','Wild Mongrel',q,'battlefield');self.add('own_land','Island',p,'battlefield');self.add('enemy_land','Forest',q,'battlefield');self.tapped['own_land']=self.tapped['enemy_land']=1
  elif c==SUPPLANT:
   if k=='real_token':self.add('factory','Dragon Fodder',p,'hand')
   else:self.add('first','Grizzly Bears',p if k=='own' else q,'battlefield')
   if k=='grown':self.add('growth','Giant Growth',p,'hand')
  elif c==OUTCOME:
   self.add('first','Grizzly Bears',q if k=='foreign_owner' else p,'battlefield');self.add('second','Spellbook',p,'battlefield');self.add('not_chosen','Fervor',p,'battlefield');self.add('land','Island',p,'battlefield');self.add('enemy','Sage of Lat-Nam',q,'battlefield')
   if k=='token_scope':self.add('factory','Dragon Fodder',p,'hand')
   # Keep the original deficient C3/U0 pool truly unable to pay3U.
   # An untapped Island could legally supply U during normal casting.
   if self.mode=='short':self.tapped['land']=1
 def cost(self,r):
  o=self.oracle[self.objects[r]['name']]
  return cost_from_oracle(dict(o,mana_cost=o['mana_cost'].replace('{X}','')))
 def payment(self):
  fee=self.cost('source')
  if self.csvid in (WAKE,REPEAL):fee[0]+=self.x
  return fee
 def pool(self):
  fee=self.payment()
  if self.csvid in (WAKE,REPEAL):fee[0]+=self.x
  if self.csvid==REPEAL and self.mode_key=='mismatched_x':fee[0]=3
  return fee
 def receipts(self,pools=(ZERO,ZERO)):
  start=len(self.steps);PaidBoard.receipts(self,pools)
  pending={(o['player'],self.rows[o['name']]['csvid']) for o in self.objects.values() if o['zone']=='stack'}
  for i in range(start,len(self.steps)):
   s=list(self.steps[i])
   if s[0]=='assert_zone_multiplicity' and s[6]==0 and (s[4],s[7]) in pending:s[5]+=sum(o['zone']=='stack' and o['player']==s[4] and self.rows[o['name']]['csvid']==s[7] for o in self.objects.values());self.steps[i]=tuple(s)
 def borrow(self,r):
  self.begin_cast('theft',r);self.resolve_plain();self.move('theft','battlefield');self.tapped['theft']=0;self.move(r,'battlefield',self.owner);self.emit('bind_permanent',ref=r,player=self.owner,value=self.rows[self.objects[r]['name']]['csvid'],index=-1);self.state();self.finish()
 def bounce(self,r,*,selected=()):
  self.move(r,'ceased' if r in self.token_meta else 'hand');self.buffs.pop(r,None)
  if r=='first' and 'theft' in self.objects and self.alive('theft'):self.move('theft','graveyard')
  if r=='first' and self.csvid==GALE and self.mode_key=='aura_host' and 'fourth' not in selected:self.move('fourth','graveyard')
 def targets(self,refs):
  for r in refs:self.emit('choose_target',ref=r,player=self.owner)
 def pending(self,refs,*,done=False):
  p=self.owner;fee=self.payment();pool=self.pool();self.fund(p,pool)
  # These active registry rows have cc[1]=0. X is chosen by the real
  # target count / target mana value, with no separate numeric prompt.
  self.targets(refs)
  if self.csvid==WAKE and self.x==1:self.emit('choose_done_target',player=p)
  if done:self.emit('choose_done_target',player=p)
  self.emit('cast',ref='source',value=1);self.wallet[p]=[a-b for a,b in zip(pool,fee)];self.move('source','stack');self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',p,self.wallet[p]);self.state()
  if self.mode=='countered':self.counter();return False
  return True
 def answer_return(self,r):
  self.fund(self.owner,self.cost('answer'));self.emit('choose_target',ref=r,player=self.owner);self.emit('cast_response',ref='answer',value=1);self.wallet[self.owner]=list(ZERO);self.emit('assert_stack',value=2);self.emit('resolve_response');self.emit('refresh');self.move('answer','graveyard');self.move('source','graveyard');self.bounce(r)
 def make_goblins(self):
  self.spell('factory');refs=[]
  for i in range(2):
   r='goblin'+str(i);self.objects[r]=dict(name='Goblin',player=self.owner,zone='battlefield');self.owners[r]=self.owner;self.token_meta[r]=dict(power=1,toughness=1,color=16);self.tapped[r]=0;refs.append(r);self.emit('bind_permanent_copy',ref=r,player=self.owner,value=self.rows['Goblin']['csvid'],index=i)
  for prop,value in [('token',1),('color',16),('subtype_Goblin',1)]:self.emit('assert_matching_permanents',player=self.owner,index=self.rows['Goblin']['csvid'],prop=prop,value=value)
  self.state();self.finish();return refs
 def copy(self,r):
  name=self.objects[r]['name'];o=self.oracle.get(name);meta=self.token_meta.get(r)
  power,toughness=(meta['power'],meta['toughness']) if meta else (int(o['power']),int(o['toughness']))
  color=meta['color'] if meta else sum({'B':2,'U':4,'G':8,'R':16,'W':32}[x] for x in o['colors'])
  self.objects['copy']=dict(name=name,player=self.owner,zone='battlefield');self.owners['copy']=self.owner;self.token_meta['copy']=dict(power=power,toughness=toughness,color=color);self.tapped['copy']=0;self.emit('bind_permanent_copy',ref='copy',player=self.owner,value=self.rows[name]['csvid'],index=0)
  for prop,value in [('token',1),('color',color)]:self.emit('assert_matching_permanents',player=self.owner,index=self.rows[name]['csvid'],prop=prop,value=value)
 def gale(self):
  refs=['first','second','third','fourth','fifth','sixth']
  if self.mode_key=='aura_host':self.begin_cast('fourth','first');self.resolve_plain();self.move('fourth','battlefield');self.tapped['fourth']=0;self.buffs['first']=(1,2);self.done()
  if not self.pending(refs):return
  lost='first' if self.mode_key=='lost_one' else None
  if lost:self.answer_return(lost)
  else:self.settle_source()
  for r in refs:
   if r!=lost:self.bounce(r,selected=refs)
  self.done()
 def trade(self):
  if self.mode_key=='foreign_owner':self.borrow('first')
  if not self.pending(['first','second']):return
  lost={'lost_own':'first','lost_enemy':'second'}.get(self.mode_key)
  if lost:self.answer_return(lost)
  else:self.settle_source()
  for r in ('first','second'):
   if r!=lost:self.bounce(r)
  self.done()
 def wake(self):
  refs=['first','second'][:self.x]
  if not self.pending(refs):return
  lost='first' if self.mode_key=='lost_one' else None
  if lost:self.answer_return(lost)
  else:self.settle_source()
  for r in refs:
   if r!=lost:self.bounce(r)
  self.done()
 def repeal(self):
  if self.mode_key=='mismatched_x':
   self.fund(self.owner,self.pool());self.emit('choose_x',player=self.owner,value=self.x);self.targets(['first']);self.emit('cast',ref='source',value=0);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed');return
  if not self.pending(['first']):return
  if self.mode_key=='lost_target':self.answer_return('first')
  else:self.settle_source();self.bounce('first');self.draw(self.owner,1)
  self.done()
 def withdraw(self):
  if not self.pending(['first','second']):return
  k=self.mode_key;lost='first' if k=='lost_first' else 'second' if k=='lost_second' else None
  # For a response the payment intent must already be queued before the full
  # native response drain reaches Withdraw. No invented resolution window.
  if lost:
   if k=='lost_first':self.fund(1,ZERO)
   self.answer_return(lost)
  else:
   if k=='pay':self.fund(0,[1,0,0,0,0,0])
   elif k=='decline':self.fund(0,[0,0,0,1,0,0]);self.emit('choose_cancel_mana',player=0)
   self.settle_source()
  if lost!='first':self.bounce('first')
  if lost!='second' and k!='pay':self.bounce('second')
  if k=='pay':self.wallet[0]=list(ZERO)
  self.done()
 def snap(self):
  k=self.mode_key
  if k=='foreign_owner':self.borrow('first')
  if not self.pending(['first']):return
  if k=='lost_target':self.answer_return('first')
  else:
   if k=='zero_lands':self.emit('choose_cancel_target',player=self.owner)
   else:
    self.targets(['own_land'])
    if k=='one_land':self.emit('choose_cancel_target',player=self.owner)
    else:self.targets(['enemy_land'])
   self.settle_source();self.bounce('first')
   if k!='zero_lands':self.tapped['own_land']=0
   if k not in ('zero_lands','one_land'):self.tapped['enemy_land']=0
  self.done()
 def supplant(self):
  k=self.mode_key;r='first'
  if k=='real_token':r=self.make_goblins()[0]
  if k=='foreign_owner':self.borrow(r)
  if k=='grown':self.spell('growth',r);self.buffs[r]=(3,3);self.done()
  if not self.pending([r]):return
  if k=='lost_target':self.answer_return(r)
  else:self.settle_source();self.bounce(r);self.copy(r)
  self.done()
 def outcome(self):
  k=self.mode_key
  if k=='foreign_owner':self.borrow('first')
  if k=='token_scope':self.make_goblins()
  refs=[] if k=='zero' else ['first'] if k=='one' else ['first','second']
  if not self.pending(refs,done=True):return
  lost='first' if k=='lost_one' else None
  if lost:self.answer_return(lost)
  else:self.settle_source()
  returned=0
  for r in refs:
   if r!=lost:
    returned+=int(self.owners[r]==self.owner);self.bounce(r)
  self.draw(self.owner,returned);self.done()
 def run(self):
  self.begin()
  if self.mode=='short':
   fee=self.payment();fee[next(i for i in range(1,6) if fee[i])]-=1;self.fund(self.owner,fee);self.emit('cast',ref='source',value=0);self.done();return
  method={GALE:self.gale,TRADE:self.trade,WAKE:self.wake,REPEAL:self.repeal,WITHDRAW:self.withdraw,SNAP:self.snap,SUPPLANT:self.supplant,OUTCOME:self.outcome}[self.csvid]
  if self.mode=='replay':
   start=len(self.steps);method();tail=deepcopy(self.steps[start:]);blank=('','','',0,0,0,0,0);self.steps[start:]=[('capture',*blank),*tail,('record_state',*blank),('ai_roundtrip',*blank),('restore',*blank),*deepcopy(tail),('assert_recorded_state',*blank)]
  else:method()

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,source_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),model='typed_target_return_to_owner_with_independent_cost_and_full_riders')
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in MODES or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole pinned targeted-return pilot required')
 return parameters(o,c)
def variants(s):return [m+'_'+str(p) for m in MODES[s['csvid']] for p in (0,1) if not(p==1 and (s['csvid'],m) in HUMAN_ONLY)]
def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None;v=d.get('variants')
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or not isinstance(v,list) or not v or len(v)!=len(set(v)) or set(v)-set(variants(s)):raise ValueError('Exact explicit targeted-return declaration required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for role in ('sources','witnesses'):
  for n,p in profiles()[role].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned '+n)
 for n,p in profiles().get('tokens',{}).items():
  if not exact(p['registry'],rows.get(n)):raise ValueError('Changed native token '+n)
def operations(raw):
 for x in raw:
  if x[0] in ('choose_cancel_mana','choose_done_target','choose_cancel_target'):yield step(x[0],player=x[4])
  else:yield from inherited_operations([x])
def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);ids={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  mode,p=v.rsplit('_',1);b=Board(c,name,mode,int(p),rows,oracle);b.run();out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=ids[i],player=p,zone=zones[z],**({'state':['untapped' if f==8 else 'tapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines(),untested_components=GAPS[c])))
 return out


# Disjoint follower routing: calibrated prefix above remains byte-exact.
_PILOT_IDS=frozenset(MODES)
_PilotBoard=Board
import targeted_permanent_return_spell_followers as followers
MODES.update(followers.MODES)
GAPS.update(followers.GAPS)
def Board(c,*args,**kw):return (followers.Board if c in followers.MODES else _PilotBoard)(c,*args,**kw)

_PILOT_OPERATIONS=operations
def operations(raw):
 for x in raw:
  if x[0]=='activate_response':yield step('activate_response',ref=x[1],value=x[5])
  else:yield from _PILOT_OPERATIONS([x])
