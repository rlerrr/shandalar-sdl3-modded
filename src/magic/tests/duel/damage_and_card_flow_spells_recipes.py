"""Paid typed damage coupled to independent printed card-flow receipts."""
from copy import deepcopy
from functools import lru_cache
from pathlib import Path
import json
from death_counter_trigger_recipes import exact
from upkeep_mandatory_payments_recipes import PaidBoard,ZERO,ZONES
from revealed_library_permanent_entry_recipes import _PilotBoard as ReceiptBoard
from modal_selected_effect_sets_recipes import operations
FAMILY='damage_and_card_flow_spells';PREFIX='DamageAndCardFlowSpellsRecipe';SEED=9017
PROFILE=Path(__file__).parent/'data'/f'{FAMILY}_wave9_profiles.json'
ELECTRO,BOLT,RIBBONS,BLAST,MASTER=1552,5421,7936,13122,14325
MODES={ELECTRO:('player','split','creature','planeswalker','own_target','lost_first','lost_all','offturn','countered','short','replay'),BOLT:('player','creature','planeswalker','own_target','short_library','empty','lost_target','offturn','countered','short','replay'),RIBBONS:('black','blue','opponent_blue','own_target','lethal','no_creature','lost_target','countered','short','replay'),BLAST:('player','creature','planeswalker','old_hand','zero','lost_target','countered','short','replay'),MASTER:('player','creature','planeswalker','large_hand','response_hand_change','lost_target','countered','short','replay')}
GAPS={c:['Whole pinned Oracle, printed payment and typed/ordered effects are independent of native inputs. Actual target selections, paid responses, real hand/library identities and exact owner zones are used. Countered and all-target-illegal scenes queue no resolution-only card selections. No ordinary offturn-Sorcery negative is inferred from the direct test cast adapter. No forced AI target/payment/discard strategy or invisible information claim.'] for c in MODES}
GAPS[ELECTRO]+=['The native two target slots represent two one-damage allocations. Two real picks of the same target encode2 to one; distinct picks encode1+1. No numeric allocation dialog or guessed Done. One lost target does not reassign its damage; both lost targets suppress draw. Actual repeated-target eligibility awaits capture.']
GAPS[BOLT]+=['After legal damage4 the real impulse helper picks one named original top4 card into hand and orders the other viewed cards on bottom; this is not drawing. Short2/empty libraries retain the original bounded prefix, untouched suffix and correct full4 damage. Last bottom card is automatic; no spare ACK.']
GAPS[RIBBONS]+=['Black-only wallet C4+B pays4B. Blue wallet C3+B+U contains exactly5 mana and must physically spendU under either legal payment route; the actual human special-color dialog is queued before its target only when source-backed, while actor1 native choice gets no forced dialog. Opponent-only U does not qualify. Gain4 is independent of damage success once the target stays legal, but no effect resolves with an illegal sole target.']
GAPS[BLAST]+=['Real draw3 precedes an actual named hand discard, including an original hand card or a newly drawn MV0/4 card. Correct damage equals independently pinned discarded mana value. No stale library reference, optional decline or automated discard identity is assumed. Adequate library avoids terminal draw observation.']
GAPS[MASTER]+=['Expected damage uses the actual logical post-draw hand, after Source left hand; raw Zone0 stack instances are excluded. Initial extra cards and a real paid Giant Growth response change that hand count without counters/setters. No Shock carrier is present in these initial pilots; any later actually needed carrier must be counted as a real hand card and separately paid/accounted.']
for c in MODES:GAPS[c]+=['Initial receipts follow actual Source resolution/refresh; no Shock carrier is added speculatively. A pending Damage object or stack0 alone is not certified as dealt damage: if actual capture exposes an unsettled boundary, a separately authorized real settlement scene must be captured before classifying. Paid planeswalker entry supplies its real starting loyalty; dead target refs are not dereferenced.']

class Board(ReceiptBoard):
 def __init__(self,c,name,mode,owner,rows,oracle):
  PaidBoard.__init__(self,c,name,mode,owner,rows,oracle)
  self.wallet=[list(ZERO),list(ZERO)];self.owners={'source':owner};self.tapped={};self.damage={};self.plus={};self.buffs={};self.permanent_buffs={};self.zombies=set();self.token_meta={};self.bound=set();self.athreos_creature=False;self.haunted=False;self.current=owner;self.ordered=[True,True];self.shuffles=[0,0];self.shuffle_known=[True,True];self.loyalty={}
  self.key=('blue' if c==RIBBONS else 'player') if mode in ('short','countered','replay') else mode;self.target='player';self.targets=[]
  self.build()
  if mode=='countered':self.add('counter','Counterspell',self.foe,'hand')
  self.setup=[(r,p,z,i,8 if z==1 else f) for r,p,z,i,f in self.setup]
  for r,o in self.objects.items():
   self.owners.setdefault(r,o['player'])
   if o['zone']=='battlefield':self.tapped.setdefault(r,0)
 def deck(self,p,names):
  for i,n in enumerate(names):self.add(f'deck{p}_{i}',n,p,'library')
 def build(self):
  c,p,q,k=self.csvid,self.owner,self.foe,self.key
  if k=='planeswalker':self.add('walker','Jace Beleren',q,'hand');self.target='walker'
  elif k in ('creature','own_target','lost_target') or c==RIBBONS and k!='no_creature':
   self.add('victim','Grizzly Bears' if k in ('own_target','lethal') else 'Armored Cancrix',p if k=='own_target' else q,'battlefield');self.target='victim'
  if c==ELECTRO:
   if k in ('lost_first','lost_all'):
    self.add('first','Armored Cancrix',q,'battlefield');self.add('second','Grizzly Bears',q,'battlefield');self.targets=['first','second']
   elif k=='split':self.add('victim','Armored Cancrix',q,'battlefield');self.targets=['victim','player']
   else:self.targets=[self.target,self.target]
  else:self.targets=[self.target]
  if k in ('lost_target','lost_first'):self.add('answer','Boomerang',p,'hand')
  if k=='lost_all':self.add('answer','Evacuation',p,'hand')
  if c==BLAST and k=='old_hand':self.add('old','Divination',p,'hand')
  if c==MASTER and k in ('large_hand','response_hand_change'):
   self.add('book','Spellbook',p,'hand')
   if k=='large_hand':self.add('old','Divination',p,'hand')
   else:self.add('growth','Giant Growth',p,'hand');self.add('helper','Armored Cancrix',q,'battlefield')
  names=['Forest','Grizzly Bears','Shock','Island','Spellbook','Fervor'] if c==BOLT else ['Forest','Hill Giant','Island','Spellbook','Fervor'] if c==BLAST else ['Forest','Island','Spellbook','Fervor']
  if c==BOLT and k=='empty':names=[]
  if c==BOLT and k=='short_library':names=['Forest','Grizzly Bears']
  self.deck(p,names);self.deck(q,['Mountain','Plains','Divination','Island'])
 def done(self):
  super().done()
  for r,n in sorted(self.loyalty.items()):
   if self.alive(r):self.emit('assert_counter',ref=r,prop='loyalty',value=n)
 def pick(self,r):
  if r=='player':self.emit('choose_player',player=self.owner,value=self.foe)
  else:self.emit('choose_target',ref=r,player=self.owner)
 def pick_card(self,r):self.emit('choose_zone_card',player=self.owner,value=self.rows[self.objects[r]['name']]['csvid'])
 def play_walker(self):
  if 'walker' not in self.objects:return
  q=self.objects['walker']['player']
  if self.current!=q:self.ready(q)
  self.actual_cast('walker');self.enter('walker',q);self.loyalty['walker']=int(self.oracle['Jace Beleren']['loyalty']);self.done()
  if self.current!=self.owner:self.ready(self.owner)
 def hit(self,target,amount):
  assert amount>=0
  if target=='player':self.life[self.foe]-=amount;return
  if target in self.loyalty:
   self.loyalty[target]-=amount
   if self.loyalty[target]<=0:self.move(target,'graveyard')
   return
  old=self.damage.get(target,0);self.damage[target]=old+amount
  if self.damage[target]>=self.stats(target)[1]:self.move(target,'graveyard');self.damage.pop(target,None)
 def pending(self):
  p=self.owner;fee=self.cost('source');pool=list(fee)
  if self.csvid==RIBBONS and self.key=='blue':pool=[3,1,1,0,0,0]
  if self.mode=='short':
   pool[next(i for i in range(1,6) if pool[i])]-=1;self.fund(p,pool);self.emit('cast',ref='source',value=0);self.done();return False
  if self.csvid==RIBBONS and self.key=='opponent_blue':self.fund(self.foe,[0,0,1,0,0,0])
  self.fund(p,pool)
  if self.key=='no_creature':self.emit('cast',ref='source',value=0);self.emit('require_card',ref='source',prop='in_hand',value=1);self.done();return False
  if self.csvid==RIBBONS and self.key=='blue' and p==0:self.emit('choose_dialog',player=p,value=1)
  for r in self.targets:self.pick(r)
  self.emit('cast',ref='source',value=1);self.move('source','stack');self.wallet[p]=list(ZERO);self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
  if self.mode=='countered':self.counter();return False
  return True
 def bounce_response(self,target):
  self.fund(self.owner,self.cost('answer'));self.emit('choose_target',ref=target,player=self.owner);self.emit('cast_response',ref='answer',value=1);self.wallet[self.owner]=list(ZERO);self.emit('assert_stack',value=2);self.emit('resolve_response');self.emit('refresh');self.move('answer','graveyard');self.move(target,'hand');self.move('source','graveyard')
 def lost_all(self):
  self.fund(self.owner,self.cost('answer'));self.emit('cast_response',ref='answer',value=1);self.wallet[self.owner]=list(ZERO);self.emit('assert_stack',value=2);self.emit('resolve_response');self.emit('refresh');self.move('answer','graveyard')
  for r in ('first','second'):self.move(r,'hand')
  self.move('source','graveyard')
 def electro(self):
  if not self.pending():return
  if self.key=='lost_all':self.lost_all();self.done();return
  if self.key=='lost_first':self.bounce_response('first');self.hit('second',1)
  else:
   self.settle()
   if self.targets[0]==self.targets[1]:self.hit(self.targets[0],2)
   else:
    for r in self.targets:self.hit(r,1)
  self.draw(self.owner,1);self.done()
 def prophetic(self):
  if not self.pending():return
  if self.key=='lost_target':self.bounce_response('victim');self.done();return
  p=self.owner;prefix=self.library[p][:4]
  if prefix:
   chosen=prefix[1];self.pick_card(chosen);self.move(chosen,'hand');rest=[r for r in prefix if r!=chosen];desired=rest[::-1]
   for r in desired[:-1]:self.pick_card(r)
   self.library[p]=[r for r in self.library[p] if r not in rest]+desired
  self.settle();self.hit(self.target,4);self.done()
 def ribbons(self):
  if not self.pending():return
  if self.key=='lost_target':self.bounce_response('victim');self.done();return
  self.settle();self.hit(self.target,4);self.life[self.owner]+=4
  if self.key=='blue':self.draw(self.owner,1)
  self.done()
 def blast(self):
  if not self.pending():return
  if self.key=='lost_target':self.bounce_response('victim');self.done();return
  p=self.owner;drawn=self.library[p][:3];self.draw(p,3);discard='old' if self.key=='old_hand' else drawn[0] if self.key=='zero' else drawn[1];self.pick_card(discard);self.move(discard,'graveyard');amount=int(self.oracle[self.objects[discard]['name']]['cmc']);self.settle();self.hit(self.target,amount);self.done()
 def master(self):
  if not self.pending():return
  if self.key=='lost_target':self.bounce_response('victim');self.done();return
  if self.key=='response_hand_change':
   self.fund(self.owner,self.cost('growth'));self.emit('choose_target',ref='helper',player=self.owner);self.emit('cast_response',ref='growth',value=1);self.move('growth','stack');self.wallet[self.owner]=list(ZERO);self.emit('assert_stack',value=2);self.emit('resolve_response');self.emit('refresh');self.move('growth','graveyard');self.move('source','graveyard');self.buffs['helper']=(3,3)
  else:self.settle()
  self.draw(self.owner,1);amount=sum(o['zone']=='hand' and o['player']==self.owner for o in self.objects.values());self.hit(self.target,amount);self.done()
 def run(self):
  self.begin();self.play_walker()
  if self.key=='offturn':self.ready(self.foe)
  method={ELECTRO:self.electro,BOLT:self.prophetic,RIBBONS:self.ribbons,BLAST:self.blast,MASTER:self.master}[self.csvid]
  if self.mode=='replay':
   cut=len(self.steps);method();tail=deepcopy(self.steps[cut:]);blank=('','','',0,0,0,0,0);self.steps[cut:]=[('capture',*blank),*tail,('record_state',*blank),('ai_roundtrip',*blank),('restore',*blank),*deepcopy(tail),('assert_recorded_state',*blank)]
  else:method()

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,source_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),model='real_typed_damage_and_independent_card_flow')
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in MODES or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole pinned normal damage/card-flow source required')
 return parameters(o,c)
def variants(s):return [m+'_'+str(p) for m in MODES[s['csvid']] for p in (0,1)]
def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None;v=d.get('variants')
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or not isinstance(v,list) or not v or len(v)!=len(set(v)) or set(v)-set(variants(s)):raise ValueError('Exact declaration with explicit unique damage/card-flow variants required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for role in ('sources','witnesses'):
  for n,p in profiles()[role].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned '+n)
def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);ids={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  mode,p=v.rsplit('_',1);b=Board(c,name,mode,int(p),rows,oracle);b.run();out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=ids[i],player=p,zone=zones[z],**({'state':['untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines(),untested_components=GAPS[c])))
 return out


# Released disjoint followers; calibrated five-card source prefix stays exact.
_PILOT_IDS=set(MODES)
_PilotBoard=Board
IRE,CUNNING=9151,14533
FOLLOWER_MODES={IRE:('player','giant','enemy_giant','lost_giant','planeswalker','countered','short','replay'),CUNNING:('player','planeswalker','own_creature','lethal','lost_creature','lost_walker','lost_all','no_creature','offturn','countered','short','replay')}
MODES.update(FOLLOWER_MODES)
GAPS[IRE]=['Whole pinned Kindred Sorcery Giant identity, printed3R and target player/planeswalker4 damage are independent expectations. A real own Hill Giant qualifies draw1, opposing-only Giant does not, and actual paid Boomerang removes the own Giant before resolution. Source Kindred on the stack is not a controlled Giant permanent. Paid Jace entry supplies printed starting loyalty. Unsupported direct creature-target offer observation and generic offturn-Sorcery denial are held; no invalid scripted creature target or fake subtype/history. Initial native damage/card-flow pilot100 actually passes without a settlement carrier; these followers retain that calibrated boundary.']
GAPS[CUNNING]=['Whole printed mandatory creature and player-or-planeswalker target slots, independent2 damage each, and draw1 if at least one remains legal are retained. Real paid planeswalker entry, own/opposing creature, lethal creature and separately lost first/second targets use the calibrated paid bounce-response path. Both targets lost uses two actual distinct paid nested instant responses, with real stack3 and full drain; no forced invalid target or synthetic event. No-creature denial is actual affordable cast rejection with no dependent target plan. Instant offturn and replay are actual actions. Player-shroud response and arbitrary multiplayer targets remain held; no invisible player-bit setter or unqualified strategy. No settlement carrier is added because actual pilot100 passed without one.']

class _FollowerBoard(_PilotBoard):
 def build(self):
  c,p,q,k=self.csvid,self.owner,self.foe,self.key;self.target='player'
  if c==IRE:
   if k in ('giant','enemy_giant','lost_giant'):self.add('giant','Hill Giant',q if k=='enemy_giant' else p,'battlefield')
   if k=='planeswalker':self.add('walker','Jace Beleren',q,'hand');self.target='walker'
   if k=='lost_giant':self.add('answer','Boomerang',p,'hand')
   self.targets=[self.target]
  else:
   if k!='no_creature':self.add('victim','Grizzly Bears' if k=='lethal' else 'Armored Cancrix',p if k=='own_creature' else q,'battlefield')
   if k in ('planeswalker','lost_walker','lost_all'):self.add('walker','Jace Beleren',q,'hand');self.target='walker'
   self.targets=[] if k=='no_creature' else ['victim',self.target]
   if k in ('lost_creature','lost_walker','lost_all'):self.add('answer','Boomerang',p,'hand')
   if k=='lost_all':self.add('answer2','Disperse',p,'hand')
  self.deck(p,['Forest','Island','Spellbook','Fervor']);self.deck(q,['Mountain','Plains','Divination','Island'])
 def ire(self):
  if not self.pending():return
  if self.key=='lost_giant':self.bounce_response('giant')
  else:self.settle()
  self.hit(self.target,4)
  if any(o['zone']=='battlefield' and o['player']==self.owner and 'Giant' in self.oracle[o['name']]['type_line'] for o in self.objects.values()):self.draw(self.owner,1)
  self.done()
 def lose_both(self):
  p=self.owner
  for ref,target,depth in (('answer','victim',2),('answer2','walker',3)):
   self.fund(p,self.cost(ref));self.emit('choose_target',ref=target,player=p);self.emit('cast_response',ref=ref,value=1);self.move(ref,'stack');self.wallet[p]=list(ZERO);self.emit('assert_stack',value=depth);self.mana('assert_mana',p)
  self.emit('resolve_response');self.emit('refresh')
  for ref in ('answer','answer2','source'):self.move(ref,'graveyard')
  for ref in ('victim','walker'):self.move(ref,'hand')
 def cunning(self):
  if not self.pending():return
  if self.key=='lost_all':self.lose_both();self.done();return
  if self.key=='lost_creature':self.bounce_response('victim');self.hit(self.target,2)
  elif self.key=='lost_walker':self.bounce_response('walker');self.hit('victim',2)
  else:self.settle();self.hit('victim',2);self.hit(self.target,2)
  self.draw(self.owner,1);self.done()
 def run(self):
  self.begin();self.play_walker()
  if self.key=='offturn':self.ready(self.foe)
  method=self.ire if self.csvid==IRE else self.cunning
  if self.mode=='replay':
   cut=len(self.steps);method();tail=deepcopy(self.steps[cut:]);blank=('','','',0,0,0,0,0);self.steps[cut:]=[('capture',*blank),*tail,('record_state',*blank),('ai_roundtrip',*blank),('restore',*blank),*deepcopy(tail),('assert_recorded_state',*blank)]
  else:method()

def Board(c,*args,**kwargs):return (_FollowerBoard if c in FOLLOWER_MODES else _PilotBoard)(c,*args,**kwargs)
