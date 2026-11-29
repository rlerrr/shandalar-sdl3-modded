"""Real paid parent/copier and one-turn copy-trigger diagnostic controls."""
from functools import lru_cache
from pathlib import Path
import json
from death_counter_trigger_recipes import exact
from upkeep_mandatory_payments_recipes import PaidBoard,ZERO,ZONES
from revealed_library_permanent_entry_recipes import _PilotBoard as ReceiptBoard
from modal_selected_effect_sets_recipes import operations
from recipes import cost_from_oracle
FAMILY='instant_sorcery_copy_effects';PREFIX='InstantSorceryCopyEffectsRecipe';SEED=9026
PROFILE=Path(__file__).parent/'data'/f'{FAMILY}_wave9_profiles.json'
FORK,TWIN,VOTE,BONUS,DOUBLE=92,1271,14058,18580,18908
CONTROLS={FORK:'red_copy_protection_0',TWIN:'retarget_0',VOTE:'denial_0',BONUS:'both_players_0',DOUBLE:'next_only_0'}
MODES={FORK:{0:('red_copy_protection',),1:()},TWIN:{0:('retarget',),1:('untargeted_draw',)},VOTE:{0:('denial',),1:('tie_copy',)},BONUS:{0:('both_players',),1:()},DOUBLE:{0:('next_only',),1:()}}
GAPS={c:[
 'Diagnostic positive controls only, not a complete pilot matrix. Whole pinned Oracle remains independent of engine results; original/copy physical effects, parent/copy controller, true fee and owner-zone receipts are retained.',
 'Real paid legal-main Sorcery or actual Instant response via the existing parent-context adapter; both fixture default wallets explicitly cleared. No manually spawned copy/legacy, fake event/history, transient-copy ref or raw preliminary availability Known.',
 'Source copier uses native counterspell-style parent binding, which offers no stack-target input. Queue only actual copied spell retarget or native ballots after successful committed source cast. Correct free-copy cost and copied controller are independent expectations.',
 'Actor-specific/unoffered optional keep-target or arbitrary AI preferences remain holds. Broader targets/types, counter/late legality, X, expiry/replay and triggered-copy layering wait actual control calibration.'
 ] for c in MODES}
GAPS[FORK]+=['Actual BLUE Volcanic Eruption265 at selectedX2 pays2UUU and selects the same two real tapped Mountains again for the free Fork copy. Both land targets are legal regardless of red/blue color. Copy destroys both first; original then has no legal targets/no damage. Correct red global2 cannot damage native2/2 proRed Voice of Law1659, which must survive while each player loses2. No illegal protected-creature target selection or direct transient color probe. Pending damage must actually settle before classification; no Shock carrier is added before actual need is demonstrated.']
GAPS[TWIN]+=['Real opposing Shock copy retarget0 and real own-turn opposing Divination source with offturn actor1 copier/untargeted draw. Correct copy target/controller/independent2-card libraries and zero copy mana are observed; native copied permanent/spell tokens are not added to the independent physical card ledger.']
GAPS[VOTE]+=['Real two ballots in source-caster then opponent order through present_ai_dialogs: both denial0 counter with no copy; tie1 copies, with actual copied Shock player target. No autonomous AI vote outcome is assumed.']
GAPS[BONUS]+=['Paid Sorcery creates the real until-EOT legacy; later own and opposing real Shock announcements each copy for their caster and target actual chosen player. Copies are not cast and cannot recursively copy. Repeated own cast, Creature exclusion, real expiry, layering and replay remain matrix obligations.']
GAPS[DOUBLE]+=['Paid Sorcery creates real next-own-Instant/Sorcery permission. First Shock deals4 with copy; second legal-main Lava Spike deals only3, proving consumption rather than persistent copying. Opposing/nonqualifying guards, expiry/layering/replay remain matrix obligations.']

class Board(ReceiptBoard):
 def __init__(self,c,name,mode,owner,rows,oracle):
  PaidBoard.__init__(self,c,name,mode,owner,rows,oracle)
  self.wallet=[list(ZERO),list(ZERO)];self.owners={'source':owner};self.tapped={};self.damage={};self.plus={};self.buffs={};self.permanent_buffs={};self.zombies=set();self.token_meta={};self.bound=set();self.athreos_creature=False;self.haunted=False;self.current=owner;self.ordered=[True,True];self.shuffles=[0,0];self.shuffle_known=[True,True];self.stack=0
  self.build()
  for r,o in self.objects.items():
   self.owners.setdefault(r,o['player'])
   if o['zone']=='battlefield':self.tapped.setdefault(r,0)
  self.setup=[(r,p,z,i,(1 if self.tapped.get(r) else 8) if z==1 else f) for r,p,z,i,f in self.setup]
 def build(self):
  p,q,c=self.owner,self.foe,self.csvid
  if c==FORK:
   self.add('parent','Volcanic Eruption',p,'hand');self.add('mountain0','Mountain',q,'battlefield');self.add('mountain1','Mountain',q,'battlefield');self.tapped.update(mountain0=1,mountain1=1);self.add('protected','Voice of Law',p,'battlefield')
  elif c==TWIN or c==VOTE:self.add('parent','Divination' if self.mode=='untargeted_draw' else 'Shock',q,'hand')
  else:
   self.add('parent','Shock',p,'hand');self.add('second','Shock' if c==BONUS else 'Lava Spike',q if c==BONUS else p,'hand')
  for seat,names in ((p,['Plains','Island','Forest','Mountain']),(q,['Mountain','Forest','Island','Plains'])):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def cost(self,r):return [2,0,3,0,0,0] if self.csvid==FORK and r=='parent' else cost_from_oracle(self.oracle[self.objects[r]['name']])
 def opening(self):
  self.current=self.foe if self.mode=='untargeted_draw' else self.owner
  self.emit('turn',player=self.current);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO)
  if self.csvid==FORK:self.observe('protected','power',2);self.observe('protected','toughness',2)
  self.done()
 def state(self):
  # Physical survival/owner zones are enough for the protected witness: do not
  # manufacture P/T diagnostics on a dead slot if a wrong-colored copy kills it.
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
  if self.csvid==FORK:self.observe('protected','in_play',1)
 def cast_paid(self,r,*,response=False,targets=(),player_target=None):
  p=self.objects[r]['player'];self.fund(p,self.cost(r))
  for t in targets:self.emit('choose_target',ref=t,player=p)
  if player_target is not None:self.emit('choose_player',player=p,value=player_target)
  self.emit('cast_response' if response else 'cast',ref=r,value=1);self.move(r,'stack');self.wallet[p]=list(ZERO);self.stack+=1
  self.emit('require_card',ref=r,prop='in_hand',value=0);self.emit('assert_stack',value=self.stack);self.mana('assert_mana',p);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
 def settle(self,*,response=False):
  self.emit('resolve_response' if response else 'resolve');self.emit('refresh');self.stack=0;self.emit('assert_stack',value=0);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
 def parent_pending(self):
  targets=('mountain0','mountain1') if self.csvid==FORK else ()
  player_target=None if self.csvid==FORK or self.mode=='untargeted_draw' else self.owner
  self.cast_paid('parent',targets=targets,player_target=player_target);self.emit('announce_spell',ref='parent');self.emit('assert_stack',value=1)
  # This is a still-pending parent receipt, before the copier is cast. Keep
  # the ordinary complete state/choice receipts, but not finish's empty stack.
  self.done();assert self.steps[-1]==('assert_stack','','','',0,0,0,0,0);self.steps[-1]=('assert_stack','','','',0,1,0,0,0)
 def copied_choices(self):
  p,q,c=self.owner,self.foe,self.csvid
  if c==VOTE:
   for seat,value in ((p,0),(q,0 if self.mode=='denial' else 1)):self.emit('choose_dialog',player=seat,value=value)
   if self.mode=='denial':return
  if c==FORK:
   for r in ('mountain0','mountain1'):self.emit('choose_target',ref=r,player=p)
  elif self.mode!='untargeted_draw':self.emit('choose_player',player=p,value=q)
 def account_response(self):
  p,q,c=self.owner,self.foe,self.csvid;self.move('source','graveyard');self.move('parent','graveyard')
  if c==FORK:
   for r in ('mountain0','mountain1'):self.move(r,'graveyard')
   self.life[0]-=2;self.life[1]-=2
  elif c==TWIN and self.mode=='untargeted_draw':self.draw(p,2);self.draw(q,2)
  elif c!=VOTE or self.mode!='denial':self.life[p]-=2;self.life[q]-=2
 def direct_copy(self):
  self.parent_pending();self.cast_paid('source',response=True);self.copied_choices();self.settle(response=True);self.account_response();self.done()
 def triggered_spell(self,r,*,copies):
  p=self.objects[r]['player'];target=1-p;self.cast_paid(r,player_target=target)
  for _ in range(copies):self.emit('choose_player',player=p,value=target)
  self.emit('announce_spell',ref=r);self.settle();self.move(r,'graveyard');self.life[target]-=(3 if self.objects[r]['name']=='Lava Spike' else 2)*(copies+1);self.done()
 def triggered_copy(self):
  self.cast_paid('source');self.settle();self.move('source','graveyard');self.done()
  self.triggered_spell('parent',copies=1);self.triggered_spell('second',copies=int(self.csvid==BONUS))
 def run(self):
  self.opening()
  if self.csvid in (FORK,TWIN,VOTE):self.direct_copy()
  else:self.triggered_copy()

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,source_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),model='real_paid_parent_copy_roles_and_effects')
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in MODES or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole normal copy spell required')
 return parameters(o,c)
def variants(s):return [m+'_'+str(p) for p in (0,1) for m in MODES[s['csvid']][p]]
def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None;v=d.get('variants')
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or not isinstance(v,list) or not v or len(v)!=len(set(v)) or set(v)-set(variants(s)):raise ValueError('Exact explicit copy declaration required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for role in ('sources','witnesses'):
  for n,p in profiles()[role].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned '+n)
def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);ids={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  mode,p=v.rsplit('_',1);b=Board(c,name,mode,int(p),rows,oracle);b.run();out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=ids[i],player=p,zone=zones[z],**({'state':['untapped' if f==8 else 'tapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines(),untested_components=GAPS[c])))
 return out

# Existing seven controls remain exact, including their original FULL gaps.
from copy import deepcopy
_EarlyBoard=Board
EARLY={c:{p:tuple(v) for p,v in seats.items()} for c,seats in MODES.items()}
DIRECT=('same_target','retarget','untargeted_draw','victim_bounced','countered','short_color','no_parent','creature_parent','artifact_parent','replay')
EXTRA={FORK:{p:DIRECT+(('red_copy_protection',) if p==1 else ()) for p in (0,1)},
 TWIN:{p:tuple(k for k in DIRECT+('copied_X',) if k not in EARLY[TWIN][p]) for p in (0,1)},
 VOTE:{p:tuple(k for k in ('denial','duplication','tie_caster_dup','tie_opponent_dup','untargeted_draw','victim_bounced','countered','short_color','no_parent','creature_parent','artifact_parent','replay') if k not in EARLY[VOTE][p]) for p in (0,1)},
 BONUS:{p:('repeat_own','foreign_first','nonqualifying','expiry','layered','source_countered','short_color','short_generic','replay')+(('both_players',) if p==1 else ()) for p in (0,1)},
 DOUBLE:{p:('sorcery_first','foreign_first','nonqualifying','expiry','layered','source_countered','short_color','replay')+(('next_only',) if p==1 else ()) for p in (0,1)}}
for c in MODES:
 for p in (0,1):MODES[c][p]+=EXTRA[c][p]
MATRIX_GAPS={c:[
 'Whole pinned Oracle and independent printed costs/choices/effects remain correct. Early7 BODY/FULL annotations stay literal; these are separate complete-pilot boundaries with real paid parent/source actions.',
 'No manually spawned copy/legacy, transient-copy reference, invented counter/history or generic preliminary target probe. Native automatic parent binding is retained; copied-spell retarget and actual DIALOG ballots are the only queued source-specific choices.',
 'Actual copy effects/controller/free mana and source/parent physical owner-zone receipts are separate. Source response resolution fully drains the real stack. A late bounced creature uses actual owner hand rebind before ref-specific observations.',
 'Only real offered choices are scripted. Arbitrary AI optional keep-target/multitarget preferences and inaccessible non-top spell-target selection remain explicit holds. Actual failed admission stops at its Oracle-correct fatal hand guard; unexecuted tails are never inferred.',
 'Direct transient copy color is unobserved. Fork uses the real global-damage/proRed physical-survival witness; Twincast copiedX provides a blue-copy contrast. No arbitrary damage carrier or cleanup flush is introduced.'
 ] for c in MODES}
MATRIX_GAPS[VOTE]+=['Both denial, duplication and each tie orientation are genuine two-seat native ballots, explicitly presented for each chooser rather than assigned autonomous AI votes. Creature/artifact-parent negatives preserve printed Instant/Sorcery restriction and use actual cast_response rejection with no resolution ballot queued before the fatal admission guard. More-than-two-player and extra-vote permanents remain outside driver scope.']
MATRIX_GAPS[BONUS]+=['Second actual Bonus Round is itself copied by the first effect. Those two resolutions plus the first effect produce THREE effects, so a later Shock has3 copies plus original (8 total). The source proposal simplistic two-effects shorthand is superseded by this explicit printed-rule ledger. No copied spell is cast or recursively triggers another copy.']
MATRIX_GAPS[DOUBLE]+=['First Doublecast copies the second actual Doublecast and is consumed. Copied+original second Doublecast then produce TWO next-spell effects; following Shock deals6. A foreign Instant and own Creature do not consume the own next-Instant/Sorcery permission. Actual cleanup via real turn advancement expires unconsumed effects.']

class PilotBoard(_EarlyBoard):
 def build(self):
  p,q,c,k=self.owner,self.foe,self.csvid,self.mode;direct=c in (FORK,TWIN,VOTE)
  if direct:
   n='Volcanic Eruption' if k=='copied_X' else 'Divination' if k=='untargeted_draw' else 'Grizzly Bears' if k=='creature_parent' else 'Spellbook' if k=='artifact_parent' else 'Shock'
   caster=q if k in ('retarget','untargeted_draw') else p
   self.add('parent',n,caster,'hand')
   if k=='copied_X':
    self.add('mountain0','Mountain',q,'battlefield');self.add('mountain1','Mountain',q,'battlefield');self.tapped.update(mountain0=1,mountain1=1);self.add('protected','Voice of Law',p,'battlefield')
   if k=='victim_bounced':self.add('victim','Grizzly Bears',q,'battlefield');self.add('answer','Boomerang',0,'hand')
   if k=='countered':self.add('counter','Counterspell',q,'hand')
  else:
   self.add('parent','Lava Spike' if k=='sorcery_first' else 'Shock',p,'hand')
   if k in ('repeat_own','sorcery_first','next_only'):self.add('second','Shock' if k=='sorcery_first' else 'Lava Spike',p,'hand')
   if k=='both_players':self.add('second','Shock',q,'hand')
   if k=='foreign_first':self.add('foreign','Shock',q,'hand')
   if k=='nonqualifying':self.add('qualifier','Grizzly Bears',p,'hand')
   if k=='layered':self.add('extra_source',self.name,p,'hand')
   if k=='source_countered':self.add('counter','Counterspell',q,'hand')
  for seat,names in ((p,['Plains','Island','Forest','Mountain']),(q,['Mountain','Forest','Island','Plains'])):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def cost(self,r):
  if self.objects[r]['name']=='Volcanic Eruption':return [2,0,3,0,0,0]
  if self.oracle[self.objects[r]['name']]['mana_cost']=='{0}':return list(ZERO)
  return cost_from_oracle(self.oracle[self.objects[r]['name']])
 def opening(self):
  self.current=self.foe if self.mode=='untargeted_draw' else self.owner
  self.emit('turn',player=self.current);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO)
  if 'protected' in self.objects:self.observe('protected','power',2);self.observe('protected','toughness',2)
  self.done()
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
  if 'protected' in self.objects and self.alive('protected'):self.observe('protected','in_play',1)
 def parent_pending(self):
  k,p,q=self.mode,self.owner,self.foe;targets=('mountain0','mountain1') if k=='copied_X' else ('victim',) if k=='victim_bounced' else ()
  target=None if k in ('copied_X','victim_bounced','untargeted_draw','creature_parent','artifact_parent') else p if k=='retarget' else q
  self.cast_paid('parent',targets=targets,player_target=target);self.emit('announce_spell',ref='parent');self.emit('assert_stack',value=1);self.state();self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed');self.emit('assert_stack',value=1)
 def votes(self):
  k=self.mode;values=(0,0) if k=='denial' else (1,0) if k=='tie_caster_dup' else (0,1) if k=='tie_opponent_dup' else (1,1)
  for seat,value in zip((self.owner,self.foe),values):self.emit('choose_dialog',player=seat,value=value)
 def copied_choices(self):
  if self.csvid==VOTE:
   self.votes()
   if self.mode=='denial':return
  if self.mode=='copied_X':
   for r in ('mountain0','mountain1'):self.emit('choose_target',ref=r,player=self.owner)
  elif self.mode!='untargeted_draw':self.emit('choose_player',player=self.owner,value=self.foe)
 def original_effect(self,*,copies):
  p,q,k=self.owner,self.foe,self.mode
  if k=='untargeted_draw':
   self.draw(self.objects['parent']['player'],2)
   if copies:self.draw(p,2)
  elif k in ('creature_parent','artifact_parent'):
   self.move('parent','battlefield',p);self.observe('parent','in_play',1)
   if k=='creature_parent':self.observe('parent','power',2);self.observe('parent','toughness',2);self.observe('parent','sick',1)
   return
  elif k=='copied_X':
   for r in ('mountain0','mountain1','protected'):self.move(r,'graveyard')
   self.life[0]-=2;self.life[1]-=2
  elif k=='victim_bounced':self.life[q]-=2 if copies else 0
  else:
   if copies:
    if self.csvid!=VOTE or k!='denial':self.life[q]-=2
    else:self.move('parent','graveyard');return
   self.life[p if k=='retarget' else q]-=2
  self.move('parent','graveyard')
 def failed_copier(self):
  p,k=self.owner,self.mode;pool=self.cost('source')
  if k=='short_color':pool=[sum(pool),0,0,0,0,0]
  self.fund(p,pool);self.emit('cast' if k=='no_parent' else 'cast_response',ref='source',value=0);self.emit('require_card',ref='source',prop='in_hand',value=1);self.mana('assert_mana',p,self.wallet[p])
  if k!='no_parent':self.settle();self.original_effect(copies=0)
  self.done()
 def direct_copy(self):
  k=self.mode
  if k=='no_parent':self.failed_copier();return
  self.parent_pending()
  if k in ('short_color','creature_parent','artifact_parent'):self.failed_copier();return
  self.cast_paid('source',response=True)
  if k=='countered':
   self.cast_paid('counter',response=True);self.settle(response=True);self.move('counter','graveyard');self.move('source','graveyard');self.original_effect(copies=0);self.done();return
  if k=='victim_bounced':
   # Native Human0 response resolves inside the copier's real response window.
   # Keep the API stack two-deep so original-parent targeting context survives.
   self.fund(0,self.cost('answer'));self.mana('assert_mana',0,self.wallet[0]);self.emit('choose_priority',ref='answer',player=0);self.emit('choose_target',ref='victim',player=0)
  self.copied_choices();self.settle(response=True);self.move('source','graveyard')
  if k=='victim_bounced':
   self.wallet[0]=list(ZERO);self.mana('assert_mana',0,self.wallet[0]);self.move('answer','graveyard');self.move('victim','hand');self.emit('bind_hand',ref='victim',player=self.foe,value=self.rows['Grizzly Bears']['csvid']);self.emit('require_card',ref='victim',prop='in_hand',value=1)
  self.original_effect(copies=1);self.done()
 def source_ready(self):
  self.cast_paid('source')
  if self.mode=='source_countered':self.cast_paid('counter',response=True);self.settle(response=True);self.move('counter','graveyard')
  else:self.settle()
  self.move('source','graveyard');self.done()
 def delayed_short(self):
  p,k=self.owner,self.mode;pool=self.cost('source')
  if k=='short_generic':pool[0]=0
  else:pool=[sum(pool),0,0,0,0,0]
  self.fund(p,pool);self.emit('cast',ref='source',value=0);self.emit('require_card',ref='source',prop='in_hand',value=1);self.done()
 def triggered_copy(self):
  p,k,c=self.owner,self.mode,self.csvid
  if k.startswith('short_'):self.delayed_short();return
  self.source_ready()
  if k=='source_countered':self.triggered_spell('parent',copies=0);return
  if k=='layered':
   self.cast_paid('extra_source');self.emit('announce_spell',ref='extra_source');self.settle();self.move('extra_source','graveyard');self.done();self.triggered_spell('parent',copies=3 if c==BONUS else 2);return
  if k=='foreign_first':self.triggered_spell('foreign',copies=int(c==BONUS))
  if k=='nonqualifying':
   self.cast_paid('qualifier');self.emit('announce_spell',ref='qualifier');self.settle();self.move('qualifier','battlefield',p);self.observe('qualifier','in_play',1);self.observe('qualifier','power',2);self.observe('qualifier','toughness',2);self.done()
  if k=='expiry':self.advance();self.advance();self.triggered_spell('parent',copies=0);return
  self.triggered_spell('parent',copies=1)
  if 'second' in self.objects:self.triggered_spell('second',copies=int(c==BONUS))
 def scene(self):
  if self.csvid in (FORK,TWIN,VOTE):self.direct_copy()
  else:self.triggered_copy()
 def run(self):
  self.opening()
  if self.mode=='replay':
   cut=len(self.steps);self.scene();tail=deepcopy(self.steps[cut:]);blank=('','','',0,0,0,0,0);self.steps[cut:]=[('capture',*blank),*tail,('record_state',*blank),('ai_roundtrip',*blank),('restore',*blank),*deepcopy(tail),('assert_recorded_state',*blank)]
  else:self.scene()

def Board(c,name,mode,owner,*a,**kw):return (_EarlyBoard if mode in EARLY[c][owner] or c==FORK and mode=='red_copy_protection' else PilotBoard)(c,name,mode,owner,*a,**kw)
_control_expand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_control_expand(name,c,d,s,selected,rows,oracle)
 for case in out:
  mode,p=case['_recipe']['variant'].rsplit('_',1)
  if mode not in EARLY[c][int(p)]:case['_recipe']['untested_components']=MATRIX_GAPS[c]
 return out

# Exact RR follower of Twincast; the calibrated107 declarations stay literal.
REVERB=11167
MODES[REVERB]={p:DIRECT+('original_color_protection',) for p in (0,1)}
EARLY[REVERB]={p:() for p in (0,1)}
CONTROLS[REVERB]='original_color_protection_0'
GAPS[REVERB]=[
 'Whole pinned Reverberate Oracle and separateRR/sourceRed registry identity. Actual original Instant/Sorcery is paid on a legal turn, native source parent binding and real copied retarget, free-copy effects and physical owner zones remain separate independent receipts.',
 'Red Reverberate copies BLUE Volcanic EruptionX2 without a color exception. Both spells select the same two legal tapped Mountains. The free copy destroys both and deals blue global2, killing native2/2 proRed Voice of Law; original has no remaining targets. This directly contrasts Fork red-copy survival without a transient copied-object probe.',
 'Both source seats, same/new target, untargeted Sorcery on its caster turn, native Human0 paid target-left response, counter, exact insufficient colored fees/type/no-parent admission, and replay. No unoffered arbitrary AI target or non-top parent choice, invented spell-copy, carrier or generic Sorcery timing negative.'
]
MATRIX_GAPS[REVERB]=GAPS[REVERB]
class ReverberateBoard(PilotBoard):
 def build(self):
  c,k=self.csvid,self.mode;self.csvid=TWIN
  if k=='original_color_protection':self.mode='copied_X'
  super().build();self.csvid=c;self.mode=k
 def scene(self):self.direct_copy()
 def run(self):
  k=self.mode
  if k=='original_color_protection':self.mode='copied_X'
  super().run();self.mode=k
_pilot_factory=Board
def Board(c,*a,**kw):return ReverberateBoard(c,*a,**kw) if c==REVERB else _pilot_factory(c,*a,**kw)
