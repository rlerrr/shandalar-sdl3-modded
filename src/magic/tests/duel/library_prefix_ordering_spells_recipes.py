"""Whole-Oracle library prefixes; actual choices, fees, draw and keyword witnesses."""
from copy import deepcopy
from functools import lru_cache
from pathlib import Path
import json
from recipes import step,cost_from_oracle
from death_counter_trigger_recipes import exact
from upkeep_mandatory_payments_recipes import PaidBoard,ZERO,ZONES
from revealed_library_permanent_entry_recipes import _PilotBoard as ReceiptBoard
from modal_selected_effect_sets_recipes import operations as inherited_operations
FAMILY='library_prefix_ordering_spells';PREFIX='LibraryPrefixOrderingSpellsRecipe';SEED=9015
PROFILE=Path(__file__).parent/'data'/f'{FAMILY}_wave9_profiles.json'
PONDER,RANSACK,CRUEL,FATE,PETALS,MEMORIES,ADVICE,TAIGAM=1511,3410,2847,2597,7345,7460,9466,14400
MODES={PONDER:('reorder','shuffle','short_library','countered','short','replay'),RANSACK:('split_bottom','all_bottom','none_bottom','enemy','short_library','empty','countered','short','replay'),CRUEL:('choose_middle','short_library','empty','countered','short','replay'),FATE:('x3','x0','short_library','empty','countered','short','replay'),MEMORIES:('mixed_late','all_creatures','none_creatures','x0','short_library','countered','short','replay'),ADVICE:('more','equal','less','generic','mixed','changed_count','short_library','countered','short','replay'),TAIGAM:('split','all_grave','keep_all','keyword_own','keyword_foe','short_library','countered','short','replay'),PETALS:('bottom','draw','short_bottom','draw_three_exact','countered','short','replay')}
HUMAN_ONLY={(TAIGAM,'keyword_foe'),(PETALS,'short_bottom')}
GAPS={c:['Whole pinned Oracle is independent of native inputs. Actual paid casts, offered decisions and ordered zone conservation are used. No arbitrary multiplayer/priority or invisible information is claimed. Countered scenes queue no resolution-only inputs.'] for c in MODES}
GAPS[PONDER]+=['Human0 exercises nontrivial exact heterogeneous reorder. Native actor1 skips that chooser; its looked prefix is homogeneous, and shuffle/draw scenes use an entirely homogeneous library. Empty-library terminal draw remains an explicit held branch under the exit-only result observer.']
GAPS[RANSACK]+=['Human0 actual bottom and top ordering is exact. Actor1 own-library fixtures select all legal nonlands with at most one remaining land, or use an invariant homogeneous prefix; the opponent-library branch is entirely homogeneous. No prescribed native AI heterogeneous ordering or arbitrary unoffered input. This is not the Scry keyword.']
GAPS[CRUEL]+=['Only-opponent target is assigned by native generic flag, without an unoffered choose_player. Actor1 selects a real named grave card but its remaining looked prefix is homogeneous; no forced AI permutation.']
GAPS[FATE]+=['One ordinary numeric X intent belongs to the actual XUB cast. Only opponent is assigned automatically. The existing helper internally reorders the remainder with that opponent as chooser, then the source reorders with the caster; source-backed extra ordering/one-card ACKs are annotated inputs, not Oracle entitlements. Heterogeneous actor1 remainder is held. Exact helper/reveal acknowledgement cardinality awaits capture.']
GAPS[MEMORIES]+=['Correct original top X and XG fee remain independent of native packed quantity/limit. Zero-X common-helper informational ACKs reuse the actual calibrated helper path but do not imply Oracle revealed a card. Early matching mixed prefixes with an unqualified bottom-picker cardinality are held; late-match, all-creature and no-creature scenes retain full correct printed outcomes. X>255 and terminal loss are unobserved.']
GAPS[ADVICE]+=['Unique actual UUU, generic6 and generic2+UU wallets exercise monocolor-hybrid payments without an ambiguous menu. Other simultaneously feasible payment choices remain held until a real offer. Creature thresholds use real battlefield objects and a paid Murder, never a counter/history setter.']
GAPS[TAIGAM]+=['Modern pinned Surveil5 is retained, including a real paid Disinformation Campaign and its actual ETB draw/opponent discard. Keeping all viewed cards must still surveil and return the own Campaign. Opponent Campaign negative is human0 so a real legal Forest discard can be selected without imposing an uncontrolled AI preference; that actor1 negative remains held. Heterogeneous actor1 top reordering is unoffered and held.']
GAPS[PETALS]+=['The real initial displayed-card click chooses bottom/return; Cancel chooses draw3. Return uses a real physical hand rebind, not a stale stack reference. Actor1 fewer-than-three bypasses the offered branch and is held; terminal overdraw and empty draw drafts retain Oracle but remain unqualified. Actual Arcane wrapper/source-return lifetime must be observed, not normalized.']

class Board(ReceiptBoard):
 def __init__(self,c,name,mode,owner,rows,oracle):
  PaidBoard.__init__(self,c,name,mode,owner,rows,oracle)
  self.wallet=[list(ZERO),list(ZERO)];self.owners={'source':owner};self.tapped={};self.damage={};self.plus={};self.buffs={};self.permanent_buffs={};self.zombies=set();self.token_meta={};self.bound=set();self.athreos_creature=False;self.haunted=False;self.current=owner;self.ordered=[True,True];self.shuffles=[0,0];self.shuffle_known=[True,True]
  self.key={PONDER:'reorder',RANSACK:'split_bottom',CRUEL:'choose_middle',FATE:'x3',MEMORIES:'mixed_late',ADVICE:'more',TAIGAM:'split',PETALS:'bottom'}[c] if mode in ('short','countered','replay') else mode;self.x=0 if self.key in ('x0',) else 2 if c==MEMORIES and self.key=='all_creatures' else 3;self.target=self.foe if c in (CRUEL,FATE) or c==RANSACK and self.key=='enemy' else owner
  self.build()
  if mode=='countered':self.add('counter','Counterspell',self.foe,'hand')
  self.setup=[(r,p,z,i,8 if z==1 else f) for r,p,z,i,f in self.setup]
  for r,o in self.objects.items():
   self.owners.setdefault(r,o['player'])
   if o['zone']=='battlefield':self.tapped.setdefault(r,0)
 def deck(self,p,names):
  for i,n in enumerate(names):self.add(f'deck{p}_{i}',n,p,'library')
 def build(self):
  p,q,k,c=self.owner,self.foe,self.key,self.csvid;names=['Forest','Grizzly Bears','Shock','Island','Spellbook','Fervor','Divination']
  if c==PONDER:names=['Forest'] if k=='short_library' else ['Forest']*5 if k=='shuffle' else ['Forest']*3+['Spellbook','Fervor'] if p==1 else ['Forest','Grizzly Bears','Island','Spellbook','Fervor']
  elif c==RANSACK:
   if k=='empty':names=[]
   elif k=='all_bottom':names=['Grizzly Bears','Shock','Spellbook','Fervor','Divination','Mountain','Island']
   elif k=='none_bottom' and p==1:names=['Forest']*5+['Spellbook','Fervor']
   elif k=='enemy' and p==1:names=['Forest']*7
   elif p==1:names=['Shock','Grizzly Bears','Spellbook','Fervor','Forest','Mountain','Island']
   if k=='short_library':names=['Shock','Forest']
  elif c==CRUEL:names=[] if k=='empty' else ['Grizzly Bears','Forest'] if k=='short_library' else ['Forest','Forest','Grizzly Bears','Forest','Forest','Spellbook','Fervor'] if p==1 else ['Forest','Island','Grizzly Bears','Shock','Spellbook','Fervor','Divination']
  elif c==FATE:names=[] if k=='empty' else ['Grizzly Bears'] if k=='short_library' else ['Forest','Grizzly Bears','Forest','Spellbook','Fervor'] if p==1 else ['Forest','Grizzly Bears','Island','Spellbook','Fervor']
  elif c==MEMORIES:names=['Grizzly Bears','Hill Giant','Island','Fervor'] if k=='all_creatures' else ['Forest','Shock','Island','Grizzly Bears','Fervor'] if k=='none_creatures' else ['Grizzly Bears'] if k=='short_library' else ['Forest','Shock','Grizzly Bears','Island','Fervor']
  elif c==ADVICE:
   names=['Forest','Grizzly Bears'] if k=='short_library' else names
   own=1 if k=='less' else 2;foreign=2 if k=='less' else own if k=='equal' else 1
   for i in range(own):self.add('own'+str(i),'Wild Mongrel' if i==0 else 'Sage of Lat-Nam',p,'battlefield')
   for i in range(foreign):self.add('foe'+str(i),'Wild Mongrel' if i==0 else 'Sage of Lat-Nam',q,'battlefield')
   if k=='changed_count':self.add('kill','Murder',p,'hand')
  elif c==TAIGAM:
   names=['Shock','Grizzly Bears','Spellbook','Fervor','Forest','Mountain','Island'] if p==1 and k in ('split',) else ['Forest']*5+['Spellbook','Fervor'] if p==1 and k in ('keep_all','keyword_own') else names
   if k=='short_library':names=['Shock','Forest']
   if k=='keyword_own':names=['Plains']+names;self.add('campaign','Disinformation Campaign',p,'hand');self.add('discard0','Forest',q,'hand');self.add('discard1','Forest',q,'hand')
   if k=='keyword_foe':self.add('campaign','Disinformation Campaign',q,'hand');self.add('discard0','Forest',p,'hand')
  elif c==PETALS:names=['Forest'] if k=='short_bottom' else ['Forest','Grizzly Bears','Island'] if k=='draw_three_exact' else names
  self.deck(self.target,names);self.deck(1-self.target,['Mountain','Plains','Spellbook'])
 def cost(self,r):
  if r=='source' and self.csvid==ADVICE:return [6,0,0,0,0,0] if self.key=='generic' else [2,0,2,0,0,0] if self.key=='mixed' else [0,0,3,0,0,0]
  return super().cost(r)
 def pick(self,p,r):self.emit('choose_zone_card',player=p,value=self.rows[self.objects[r]['name']]['csvid'])
 def reorder(self,target,chooser,prefix,desired=None):
  if not prefix:return
  desired=list(prefix if desired is None else desired)
  if len(prefix)==1:self.ack(chooser)
  elif chooser==0:
   for r in reversed(desired):self.pick(chooser,r)
   self.ack(chooser)
  else:assert len({self.objects[r]['name'] for r in prefix})==1,'Unqualified heterogeneous AI order'
  self.library[target]=desired+self.library[target][len(prefix):]
 def bottom(self,chooser,target,prefix,desired=None):
  desired=list(prefix if desired is None else desired)
  for r in desired[:-1]:self.pick(chooser,r)
  self.library[target]=[r for r in self.library[target] if r not in prefix]+desired
 def pending(self):
  p=self.owner;fee=list(self.cost('source'))
  if self.csvid in (FATE,MEMORIES):fee[0]+=self.x
  if self.mode=='short':
   fee[next(i for i in range(1,6) if fee[i])]-=1;self.fund(p,fee);self.emit('cast',ref='source',value=0);self.done();return False
  self.fund(p,fee)
  if self.csvid in (FATE,MEMORIES):self.emit('choose_x',player=p,value=self.x)
  if self.csvid==RANSACK:self.emit('choose_player',player=p,value=self.target)
  self.emit('cast',ref='source',value=1);self.move('source','stack');self.wallet[p]=list(ZERO);self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
  if self.mode=='countered':self.counter();return False
  return True
 def ponder(self):
  if not self.pending():return
  p=self.owner;prefix=self.library[p][:3];self.reorder(p,p,prefix,prefix[::-1] if p==0 and len(prefix)>1 else prefix);self.emit('choose_dialog',player=p,value=0 if self.key=='shuffle' else 1)
  if self.key=='shuffle':self.shuffles[p]+=1;self.ordered[p]=False
  self.settle();self.draw(p,1);self.done()
 def ransack(self):
  if not self.pending():return
  p,t=self.owner,self.target;prefix=self.library[t][:5];bottom=[];top=prefix
  if prefix:
   if self.key=='all_bottom' or p==1 and self.key=='enemy':bottom=prefix[::-1];top=[]
   elif self.key=='none_bottom':bottom=[]
   elif p==1:bottom=[r for r in prefix if 'Land' not in self.oracle[self.objects[r]['name']]['type_line']];top=[r for r in prefix if r not in bottom]
   else:bottom=[prefix[1]] if len(prefix)==2 else [prefix[1],prefix[3]];top=[r for r in prefix if r not in bottom]
   for r in bottom:self.pick(p,r)
   if top:self.ack(p)
   self.library[t]=top+self.library[t][len(prefix):]+bottom
   if len(top)>1:self.reorder(t,p,top,top[::-1] if p==0 else top)
   # Human scrylike_effect only invokes rearrange_top_x for remaining>1.
  self.settle();self.done()
 def cruel(self):
  if not self.pending():return
  p,t=self.owner,self.foe;prefix=self.library[t][:5]
  if prefix:
   chosen=next((r for r in prefix if self.objects[r]['name']=='Grizzly Bears'),prefix[0]);self.pick(p,chosen);self.move(chosen,'graveyard');rest=[r for r in prefix if r!=chosen];self.reorder(t,p,rest,rest[::-1] if p==0 else rest)
  self.settle();self.done()
 def fate(self):
  if not self.pending():return
  p,t=self.owner,self.foe;prefix=self.library[t][:self.x]
  if prefix:
   chosen=next((r for r in prefix if self.objects[r]['name']=='Grizzly Bears'),prefix[0]);self.pick(p,chosen)
   if p==0:self.emit('choose_dialog',player=0,value=0)
   self.move(chosen,'exile');rest=[r for r in prefix if r!=chosen]
   # Internal helper first offers the target owner an ordering; no imposed
   # opponent AI permutation. A later caster reorder controls Oracle order.
   if len(rest)==1:self.ack(t)
   elif len(rest)>1 and t==0:self.ack(0)
   if self.x>1:self.reorder(t,p,rest,rest[::-1] if p==0 else rest)
  self.settle();self.done()
 def memories(self):
  if not self.pending():return
  p=self.owner;prefix=self.library[p][:self.x];creatures=[r for r in prefix if 'Creature' in self.oracle[self.objects[r]['name']]['type_line']];rest=[r for r in prefix if r not in creatures]
  if self.library[p]:self.pair_ack()
  for r in creatures:self.move(r,'hand')
  self.bottom(p,p,rest,rest[::-1]);self.settle();self.done()
 def advice(self):
  if self.key=='changed_count':self.actual_cast('kill','own1');self.die('own1');self.done()
  if not self.pending():return
  p=self.owner;own=sum(o['zone']=='battlefield' and o['player']==p and self.creature(r) for r,o in self.objects.items());foreign=sum(o['zone']=='battlefield' and o['player']==self.foe and self.creature(r) for r,o in self.objects.items());prefix=self.library[p][:5];quantity=min(1+int(own>foreign),len(prefix));selected=prefix[:quantity] if len(prefix)<5 else [prefix[1],prefix[4]][:quantity]
  for r in selected:self.pick(p,r);self.move(r,'hand')
  rest=[r for r in prefix if r not in selected];self.bottom(p,p,rest,rest[::-1]);self.settle();self.done()
 def campaign(self):
  r='campaign';p=self.objects[r]['player'];q=1-p
  if p!=self.current:self.ready(p)
  self.emit('discard_policy',value=1);self.actual_cast(r);self.draw(p,1)
  victim=next(x for x,o in self.objects.items() if x.startswith('discard') and o['player']==q and o['zone']=='hand');self.move(victim,'graveyard');self.enter(r,p);self.done()
  if self.current!=self.owner:self.ready(self.owner)
 def taigam(self):
  if self.key.startswith('keyword'):self.campaign()
  if not self.pending():return
  p=self.owner;prefix=self.library[p][:5];grave=[]
  if self.key=='all_grave':grave=prefix[::-1]
  elif self.key in ('split','short_library'):grave=[r for r in prefix if 'Land' not in self.oracle[self.objects[r]['name']]['type_line']] if p==1 else prefix[:1]
  for r in grave:self.pick(p,r)
  rest=[r for r in prefix if r not in grave]
  if rest:self.ack(p)
  for r in grave:self.move(r,'graveyard')
  self.reorder(p,p,rest,rest[::-1] if p==0 else rest)
  self.settle()
  if self.key=='keyword_own':self.move('campaign','hand')
  self.done()
 def petals(self):
  if not self.pending():return
  p=self.owner;prefix=self.library[p][:3];draw=self.key in ('draw','draw_three_exact')
  if draw:self.ack(p)
  else:self.pick(p,prefix[0]);self.bottom(p,p,prefix,prefix[::-1])
  self.settle()
  if draw:self.draw(p,3)
  else:self.move('source','hand');self.emit('bind_hand',ref='source',player=p,value=self.csvid,index=-1);self.observe('source','in_hand',1)
  self.done()
 def run(self):
  self.begin()
  if self.mode=='short':self.pending();return
  method={PONDER:self.ponder,RANSACK:self.ransack,CRUEL:self.cruel,FATE:self.fate,MEMORIES:self.memories,ADVICE:self.advice,TAIGAM:self.taigam,PETALS:self.petals}[self.csvid]
  if self.mode=='replay':
   cut=len(self.steps);method();tail=deepcopy(self.steps[cut:]);blank=('','','',0,0,0,0,0);self.steps[cut:]=[('capture',*blank),*tail,('record_state',*blank),('ai_roundtrip',*blank),('restore',*blank),*deepcopy(tail),('assert_recorded_state',*blank)]
  else:method()

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,source_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),model='real_bounded_library_prefix_order_selection_and_printed_riders')
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in MODES or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole pinned normal prefix primary required')
 return parameters(o,c)
def variants(s):return [m+'_'+str(p) for m in MODES[s['csvid']] for p in (0,1) if not(p==1 and (s['csvid'],m) in HUMAN_ONLY)]
def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None;v=d.get('variants')
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or not isinstance(v,list) or not v or len(v)!=len(set(v)) or set(v)-set(variants(s)):raise ValueError('Exact declaration with explicit unique prefix variants required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for role in ('sources','witnesses'):
  for n,p in profiles()[role].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned '+n)
def operations(raw):yield from inherited_operations(raw)
def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);ids={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  mode,p=v.rsplit('_',1);b=Board(c,name,mode,int(p),rows,oracle);b.run();out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=ids[i],player=p,zone=zones[z],**({'state':['untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines(),untested_components=GAPS[c])))
 return out


# Disjoint released followers; the accepted pilot source prefix stays exact.
_PILOT_IDS=set(MODES)
_PilotBoard=Board
NATURAL,VISIONS,INDEX,OMEN,CONTINGENCY=170,837,1060,2854,16060
FOLLOWER_MODES={NATURAL:('own','enemy','shuffle','enemy_shuffle','short_library','empty','offturn','countered','short','replay'),VISIONS:('own','enemy','shuffle','enemy_shuffle','short_library','empty','countered','short','replay'),INDEX:('reorder','short_library','empty','countered','short','replay'),OMEN:MODES[PONDER],CONTINGENCY:MODES[TAIGAM]}
MODES.update(FOLLOWER_MODES)
HUMAN_ONLY.add((CONTINGENCY,'keyword_foe'))
GAPS[NATURAL]=['Whole fixed G Oracle, actual player target, real reorder then offered Shuffle/Pass, no draw, source grave and target-only shuffle/ordered zones are independent expectations. Fixed-cost generic GS_X flag creates no numeric-X intent. Human0 exercises a heterogeneous permutation; actor1 looked prefix is homogeneous because native ordering has no manual offer. Empty/short target libraries remain lawful, and offturn is a real opposing turn with actual instant payment. Other native strategic permutations are held.']
GAPS[VISIONS]=['The actual informational offer is observed by assert_offered_count and exact assert_offered_card identities after resolution. Target opponent libraries differ from the caster library. Pass preserves every target card/order; Shuffle observes the target shuffle counter and exact multiset. Source literal display count5 is distinct from its sentinel-terminated offered list. A displayed-card ACK and actual Shuffle/Pass dialog are queued, never a nonexistent reorder. No artificial revelation to the other player or arbitrary visual privacy is claimed.']
GAPS[INDEX]=['Actual U payment and top-five reorder use the calibrated helper. Human0 reorders heterogeneous cards; actor1 has an invariant homogeneous prefix because its manual chooser is unoffered. Exact suffix, short/empty library, no draw/shuffle, countered and replay receipts retain independent Oracle semantics. Heterogeneous actor1 ordering remains held.']
GAPS[OMEN]=list(GAPS[PONDER])+['Distinct pinned Omen identity pays printed1U, reusing the source-equivalent Ponder ordering/dialog/draw protocol without changing any pilot.']
GAPS[CONTINGENCY]=list(GAPS[TAIGAM])+['Distinct Contingency Plan identity shares the actual Taigam callback. Whole modern Surveil5 and real paid Campaign witness expectations remain intact; no inferred sibling failure is certified before capture.']

class _FollowerBoard(_PilotBoard):
 def __init__(self,c,name,mode,owner,rows,oracle):
  self.follower_csvid=c
  _PilotBoard.__init__(self,{NATURAL:PONDER,VISIONS:PONDER,INDEX:PONDER,OMEN:PONDER,CONTINGENCY:TAIGAM}[c],name,mode,owner,rows,oracle)
  self.csvid=c
 def build(self):
  c,p,k=self.follower_csvid,self.owner,self.key
  if c in (OMEN,CONTINGENCY):return _PilotBoard.build(self)
  self.target=self.foe if k in ('enemy','enemy_shuffle') else p
  names=['Forest','Grizzly Bears','Shock','Island','Spellbook','Fervor','Divination']
  if k=='empty':names=[]
  elif k=='short_library':names=['Forest']
  elif 'shuffle' in k:names=['Forest']*7
  elif c==VISIONS and self.target!=p:names=['Mountain','Plains','Hill Giant','Island','Fervor','Forest','Spellbook']
  elif p==1 and c!=VISIONS:names=['Forest']*(5 if c==INDEX else 3)+['Spellbook','Fervor']
  self.deck(self.target,names)
  other=['Mountain','Plains','Hill Giant','Island','Fervor','Forest','Spellbook'] if self.target==p else ['Forest','Grizzly Bears','Shock','Spellbook','Divination','Island','Mountain']
  self.deck(1-self.target,other)
 def pending(self):
  if self.csvid in (NATURAL,VISIONS) and self.mode!='short':self.emit('choose_player',player=self.owner,value=self.target)
  return _PilotBoard.pending(self)
 def targeted_order(self):
  if not self.pending():return
  p,t=self.owner,self.target;prefix=self.library[t][:3]
  self.reorder(t,p,prefix,prefix[::-1] if p==0 else prefix)
  shuffle='shuffle' in self.key;self.emit('choose_dialog',player=p,value=0 if shuffle else 1)
  if shuffle:self.shuffles[t]+=1;self.ordered[t]=False
  self.settle();self.done()
 def visible_look(self):
  if not self.pending():return
  p,t=self.owner,self.target;prefix=self.library[t][:5]
  self.ack(p);shuffle='shuffle' in self.key;self.emit('choose_dialog',player=p,value=0 if shuffle else 1)
  if shuffle:self.shuffles[t]+=1;self.ordered[t]=False
  self.settle();self.emit('assert_offered_count',value=len(prefix))
  for i,r in enumerate(prefix):self.emit('assert_offered_card',index=i,value=self.rows[self.objects[r]['name']]['csvid'])
  self.done()
 def fixed_order(self):
  if not self.pending():return
  p=self.owner;prefix=self.library[p][:5];self.reorder(p,p,prefix,prefix[::-1] if p==0 else prefix);self.settle();self.done()
 def run(self):
  self.begin()
  if self.key=='offturn':self.ready(self.foe)
  if self.mode=='short':self.pending();return
  method={NATURAL:self.targeted_order,VISIONS:self.visible_look,INDEX:self.fixed_order,OMEN:self.ponder,CONTINGENCY:self.taigam}[self.csvid]
  if self.mode=='replay':
   cut=len(self.steps);method();tail=deepcopy(self.steps[cut:]);blank=('','','',0,0,0,0,0);self.steps[cut:]=[('capture',*blank),*tail,('record_state',*blank),('ai_roundtrip',*blank),('restore',*blank),*deepcopy(tail),('assert_recorded_state',*blank)]
  else:method()

def Board(c,*args,**kwargs):return (_FollowerBoard if c in FOLLOWER_MODES else _PilotBoard)(c,*args,**kwargs)
