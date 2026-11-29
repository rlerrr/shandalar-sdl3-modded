"""Whole pinned choose-one spells; real paid targets, packets and lifecycles."""
from pathlib import Path
from functools import lru_cache
from copy import deepcopy
import json
from recipes import step,cost_from_oracle
from death_counter_trigger_recipes import exact
from upkeep_mandatory_payments_recipes import PaidBoard,ZERO,ZONES
from modal_selected_effect_sets_recipes import _PilotBoard as ModalBoard,operations as inherited_operations
FAMILY='modal_single_effect_boundaries';PREFIX='ModalSingleEffectBoundariesRecipe';SEED=9012
PROFILE=Path(__file__).parent/'data'/f'{FAMILY}_wave9_profiles.json'
POTION,ENERGY,RITH,CONSULT,INVOKE,FURY,ODD=560,2465,5289,7805,8076,8784,18050
MODES={POTION:('gain_own','gain_foe','xzero','prevent_player','prevent_creature','prevent_walker','carry','expiry','proactive','countered','short','replay'),ENERGY:('damage_own','damage_foe','gain_own','gain_foe','walker','lost_walker','xzero','countered','short','replay'),RITH:('land','own_land','lost_land','tokens','token_combat','prevent_player','prevent_creature','same_source','other_source','expiry','proactive','countered','short','replay'),CONSULT:('draw_own','draw_foe','discard_own','discard_foe','one','zero','short_library','countered','short','replay'),INVOKE:('draw','player','own_player','creature','lethal','walker','lost_creature','xzero','short_library','countered','short','replay'),FURY:('artifact','lost_artifact','pump','trample','expiry','time','time_zero','countered','short','replay'),ODD:('odd','even','tokens','countered','short','replay')}
HUMAN_ONLY={(POTION,'proactive'),(RITH,'proactive'),(FURY,'trample'),(FURY,'expiry')}
GAPS={c:['Whole Oracle record is pinned; source-specific choice annotations await actual root calibration. Actual paid casts, generic X, targets, source logical in_hand0 and raw pending Zone0 are separate. No arbitrary multiplayer or unrestricted priority claim.'] for c in MODES}
GAPS[POTION]+=['AI skips native mode DIALOG; no unoffered actor1 dialog is queued. Reactive prevention uses real damage packet selection, not a spawned Damage901. Proactive selected-mode admission is a bounded human probe ending after cast and strict consumption, with no fabricated future damage/source target; it is certifiable only if actual failure is ordinary and input-clean. Full unsupported proactive continuation remains held.']
GAPS[RITH]+=['Printed third mode chooses a source without targeting it. Native instead requires a targetable current packet; reactive real-source repetition plus an independent source and cleanup prove its scope. Proactive continuation has the same explicit capability hold as Alabaster. Saproling characteristics derive from Rith creator Oracle, never generic token-name stats.']
GAPS[ENERGY]+=['Damage targets player or actual planeswalker; gain targets a player only. This pilot does not fabricate an illegal PW gain selection before a real offered-mode legality observer is calibrated. Printed restriction is retained, with that negative route an explicit observation gap.']
GAPS[FURY]+=['Real paid Chronozoa enters with3 time counters; Fury removes2 to1. A zero-counter legal permanent is independently exercised. Suspended-card target is held until exact native Suspend legacy identity can be bound; no arbitrary903 effect is substituted. Chronozoa ends with one time counter and stays alive, so its printed death/copy trigger remains dormant. Trample single-blocker assignment is human0 only; both actors prove actual buff/typed modes.','The source predicate is_permanent_or_suspend_legacy has3 arguments but TARGET_SPECIAL_EXTRA_FUNCTION is called through5; this is prospective engine platform evidence only, never an inferred crash or reason to weaken Oracle.']
GAPS[ODD]+=['Expected English-name word parity derives from pinned names, with hyphenated Lat-Nam counting one word. Native word localization and arbitrary name-changing effects are unobserved. All noncreatures survive both modes under Oracle, independent of native filter.']
GAPS[CONSULT]+=['Identical disposable Forest hands make every legal AI pair equivalent; human target owner chooses actual discards at resolution. Library exhaustion uses actual resolve_duel_result as the terminal operation.']

class Board(ModalBoard):
 def __init__(self,c,name,mode,owner,rows,oracle):
  PaidBoard.__init__(self,c,name,mode,owner,rows,oracle)
  self.wallet=[list(ZERO),list(ZERO)];self.owners={'source':owner};self.tapped={};self.damage={};self.plus={};self.buffs={};self.permanent_buffs={};self.zombies=set();self.token_meta={};self.bound=set();self.athreos_creature=False;self.haunted=False;self.current=owner;self.unordered=set()
  default={POTION:'gain_own',ENERGY:'damage_foe',RITH:'tokens',CONSULT:'discard_foe',INVOKE:'draw',FURY:'pump',ODD:'odd'}
  self.mode_key=default[c] if mode in ('short','countered','replay') else mode;self.x=0 if self.mode_key=='xzero' else 2;self.build()
  for seat in (0,1):
   count=1 if self.mode_key=='short_library' and seat==(self.foe if c==CONSULT else self.owner) else 12
   for i in range(count):self.add(f'deck{seat}_{i}','Forest',seat,'library')
  if mode=='countered':self.add('counter','Counterspell',self.foe,'hand')
  if mode.startswith('lost_'):self.add('answer','Boomerang',owner,'hand')
  self.setup=[(r,p,z,i,8 if z==1 else flags) for r,p,z,i,flags in self.setup]
  for r,o in self.objects.items():
   self.owners.setdefault(r,o['player'])
   if o['zone']=='battlefield':self.tapped[r]=0
 def build(self):
  c,p,q,k=self.csvid,self.owner,self.foe,self.mode_key
  if c in (POTION,RITH):
   self.add('recipient','Dazzling Ramparts',p,'battlefield');self.add('pinger','Prodigal Sorcerer',q,'battlefield');self.add('pinger2','Prodigal Sorcerer',q,'battlefield');self.add('hit','Shock',q,'hand');self.add('untap','Twiddle',q,'hand')
   if k=='prevent_walker':self.add('walker','Jace Beleren',p,'hand')
   if c==RITH:self.add('land','Izzet Guildgate',p if k=='own_land' else q,'battlefield');self.add('basic','Forest',q,'battlefield')
  elif c==ENERGY:
   if k in ('walker','lost_walker'):self.add('walker','Jace Beleren',q,'hand')
  elif c==CONSULT:
   for seat in (p,q):
    count=(0 if k=='zero' else 1 if k=='one' else 3) if seat==q else 3
    for i in range(count):self.add(f'hand{seat}_{i}','Forest',seat,'hand')
  elif c==INVOKE:
   self.add('victim','Wild Mongrel' if k=='lethal' else 'Dazzling Ramparts',q,'battlefield')
   if k=='walker':self.add('walker','Jace Beleren',q,'hand')
  elif c==FURY:
   self.add('artifact','Spellbook',q,'battlefield');self.add('ally','Wild Mongrel',p,'battlefield');self.add('blocker','Elvish Mystic',q,'battlefield');self.add('zero_time','Forest',q,'battlefield')
   if k=='time':self.add('timer','Chronozoa',q,'hand')
  elif c==ODD:
   for seat in (p,q):
    for ref,n in (('odd','Sage of Lat-Nam'),('even','Wild Mongrel'),('shield','Darksteel Myr'),('artifact','Spellbook'),('enchantment','Fervor'),('land','Forest'),('gate','Izzet Guildgate')):self.add(ref+str(seat),n,seat,'battlefield')
   if k=='tokens':self.add('factory',"Rith's Charm",p,'hand')
 def cost(self,r):
  if r=='source' and '{X}' in self.oracle[self.name]['mana_cost']:return cost_from_oracle(dict(mana_cost=self.oracle[self.name]['mana_cost'].replace('{X}','')))
  return super().cost(r)
 def payment(self):
  fee=self.cost('source')
  if '{X}' in self.oracle[self.name]['mana_cost']:fee[0]+=self.x
  return fee
 def pending(self,index,targets=()):
  p=self.owner;self.fund(p,self.payment())
  if '{X}' in self.oracle[self.name]['mana_cost']:self.emit('choose_x',player=p,value=self.x)
  if self.csvid!=POTION or p==0:self.emit('choose_dialog',player=p,value=index)
  for kind,value in targets:self.target(kind,value)
  self.emit('cast',ref='source',value=1);self.wallet[p]=list(ZERO);self.move('source','stack');self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.state()
  if self.mode=='countered':self.counter();return False
  return True
 def real_walker(self,seat):
  if self.current!=seat:self.ready(seat)
  self.begin_cast('walker');self.resolve_plain();self.move('walker','battlefield');self.tapped['walker']=0;self.emit('assert_counter',ref='walker',prop='loyalty',value=3);self.done()
  if self.current!=self.owner:self.ready(self.owner)
 def terminal_draw(self,seat):self.emit('resolve_duel_result',value=seat)
 def proactive(self):
  # No dependent choice is queued for an unoffered proactive native mode.
  # Actual clean ordinary admission failure is required before certification.
  self.fund(self.owner,self.payment())
  if self.csvid==POTION:self.emit('choose_x',player=self.owner,value=self.x)
  self.emit('choose_dialog',player=self.owner,value=1 if self.csvid==POTION else 2);self.emit('cast',ref='source',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
 def hurt(self,recipient,*,pinger=None,protect=False):
  p,q=self.owner,self.foe
  if protect:self.fund(p,self.payment())
  if pinger:
   if isinstance(recipient,int):self.emit('choose_player',player=q,value=recipient)
   else:self.emit('choose_target',ref=recipient,player=q)
   self.emit('activate',ref=pinger,value=1);self.tapped[pinger]=1;amount=1
  else:
   self.fund(q,self.cost('hit'))
   if isinstance(recipient,int):self.emit('choose_player',player=q,value=recipient)
   else:self.emit('choose_target',ref=recipient,player=q)
   self.emit('cast',ref='hit',value=1);self.wallet[q]=list(ZERO);self.mana('assert_mana',q);amount=2
  self.emit('assert_stack',value=1)
  if protect:
   # Both these spells have an affordable normal mode as well as packet
   # prevention. Reuse the proven human early-pass then packet priority path.
   if p==0:self.emit('choose_priority',player=p,value=-2)
   self.emit('choose_priority',ref='source')
   if self.csvid==POTION:self.emit('choose_x',player=p,value=self.x)
   if self.csvid==RITH or p==0:self.emit('choose_dialog',player=p,value=2 if self.csvid==RITH else 1)
   if isinstance(recipient,int):self.emit('choose_damage_player',player=p,value=recipient)
   else:self.emit('choose_damage_target',ref=recipient,player=p)
  self.resolve_plain()
  if not pinger:self.move('hit','graveyard')
  if protect:self.move('source','graveyard');self.wallet[p]=list(ZERO)
  return amount
 def damage_receipt(self,recipient,amount):
  if isinstance(recipient,int):self.life[recipient]-=amount
  elif recipient=='walker':self.emit('assert_counter',ref='walker',prop='loyalty',value=3-amount)
  else:self.damage[recipient]=self.damage.get(recipient,0)+amount
 def prevent(self):
  p,q,k=self.owner,self.foe,self.mode_key
  if k=='proactive':self.proactive();return
  recipient='recipient' if k=='prevent_creature' else 'walker' if k=='prevent_walker' else p
  if k=='prevent_walker':self.real_walker(p)
  ping=k in ('carry','same_source','other_source','expiry');amount=self.hurt(recipient,pinger='pinger' if ping else None,protect=True);self.damage_receipt(recipient,0);self.done()
  if k in ('carry','other_source'):
   self.hurt(p,pinger='pinger2');self.damage_receipt(p,0 if k=='carry' else 1);self.done()
  if k=='same_source':
   self.begin_cast('untap','pinger');self.emit('choose_dialog',player=q,value=1);self.resolve_plain();self.move('untap','graveyard');self.tapped['pinger']=0;self.done();self.hurt(q,pinger='pinger');self.damage_receipt(q,0);self.done()
  if k=='expiry':
   self.ready(q);self.hurt(p,pinger='pinger2' if self.csvid==POTION else 'pinger');self.damage_receipt(p,1);self.done()
 def potion(self):
  k=self.mode_key
  if k not in ('gain_own','gain_foe','xzero'):self.prevent();return
  seat=self.foe if k=='gain_foe' else self.owner
  if not self.pending(0,[('player',seat)]):return
  self.settle_source();self.life[seat]+=self.x;self.done()
 def energy(self):
  p,q,k=self.owner,self.foe,self.mode_key;walker=k in ('walker','lost_walker')
  if walker:self.real_walker(q)
  gain=k.startswith('gain');seat=p if k in ('damage_own','gain_own') else q;targets=[('target','walker')] if walker else [('player',seat)]
  if not self.pending(int(gain),targets):return
  if k=='lost_walker':self.answer('walker')
  else:self.settle_source()
  if gain:self.life[seat]+=self.x
  elif walker:
   if k!='lost_walker':self.emit('assert_counter',ref='walker',prop='loyalty',value=3-self.x)
  else:self.life[seat]-=self.x
  self.done()
 def saprolings(self):return self.token('Saproling',3,1,1,8)
 def rith(self):
  p,q,k=self.owner,self.foe,self.mode_key
  if k in ('prevent_player','prevent_creature','same_source','other_source','expiry','proactive'):self.prevent();return
  land=k in ('land','own_land','lost_land')
  if not self.pending(0 if land else 1,[('target','land')] if land else []):return
  if k=='lost_land':self.answer('land')
  else:self.settle_source()
  if land:
   if k!='lost_land':self.die('land')
  else:tokens=self.saprolings()
  self.done()
  if k=='token_combat':
   self.ready(p);self.start_attack(tokens[:1],p);self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.resolve_plain();self.emit('end_combat_step',value=0);self.life[q]-=1;self.done()
 def consult(self):
  p,q,k=self.owner,self.foe,self.mode_key;draw=k.startswith('draw') or k=='short_library';seat=p if k in ('draw_own','discard_own') else q
  if not self.pending(0 if draw else 1,[('player',seat)]):return
  if k=='short_library':self.terminal_draw(seat);return
  hand=[r for r,o in self.objects.items() if o['player']==seat and o['zone']=='hand'];n=min(2,len(hand))
  if not draw and seat==0:
   for _ in range(n):self.emit('choose_zone_card',player=seat,value=self.rows['Forest']['csvid'])
  self.settle_source()
  if draw:self.draw(seat,2)
  else:
   for r in hand[:n]:self.move(r,'graveyard')
  self.done()
 def invoke(self):
  p,q,k=self.owner,self.foe,self.mode_key;draw=k in ('draw','xzero','short_library');walker=k=='walker'
  if walker:self.real_walker(q)
  targets=[] if draw else [('target','walker' if walker else 'victim')] if k in ('creature','lethal','lost_creature','walker') else [('player',p if k=='own_player' else q)]
  if not self.pending(0 if draw else 1,targets):return
  if k=='short_library':self.terminal_draw(p);return
  if k=='lost_creature':self.answer('victim')
  else:self.settle_source()
  if draw:self.draw(p,self.x)
  elif walker:self.emit('assert_counter',ref='walker',prop='loyalty',value=3-self.x)
  elif k in ('creature','lethal'):
   if k=='lethal':self.die('victim')
   else:self.damage['victim']=self.x
  elif k!='lost_creature':self.life[p if k=='own_player' else q]-=self.x
  self.done()
 def fury(self):
  p,q,k=self.owner,self.foe,self.mode_key
  if k=='time':
   self.ready(q);self.begin_cast('timer');self.resolve_plain();self.move('timer','battlefield');self.tapped['timer']=0;self.emit('assert_counter',ref='timer',prop='time',value=3);self.done();self.ready(p)
  mode=0 if k in ('artifact','lost_artifact') else 2 if k in ('time','time_zero') else 1;target='artifact' if mode==0 else 'ally' if mode==1 else 'timer' if k=='time' else 'zero_time'
  if not self.pending(mode,[('target',target)]):return
  if k=='lost_artifact':self.answer(target)
  else:self.settle_source()
  if mode==0 and k!='lost_artifact':self.die(target)
  elif mode==1:self.buffs['ally']=(1,1)
  elif mode==2:self.emit('assert_counter',ref=target,prop='time',value=1 if k=='time' else 0)
  self.done()
  if k in ('trample','expiry'):
   if k=='expiry':self.ready(p)
   self.start_attack(['ally'],p);self.emit('begin_blockers');self.emit('block',ref='blocker',other='ally',value=1);self.emit('advance_combat');self.emit('combat_damage');self.resolve_plain();self.emit('end_combat_step',value=0);self.die('blocker');self.damage['ally']=1
   if k=='trample':self.life[q]-=2
   self.done()
 def odd(self):
  p,k=self.owner,self.mode_key;tokens=[]
  if k=='tokens':
   self.fund(p,self.cost('factory'));self.emit('choose_dialog',player=p,value=1);self.emit('cast',ref='factory',value=1);self.wallet[p]=list(ZERO);self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.resolve_plain();self.move('factory','graveyard');tokens=self.saprolings();self.done()
  even=k=='even'
  if not self.pending(int(even)):return
  self.settle_source()
  for seat in (p,self.foe):self.die(('even' if even else 'odd')+str(seat))
  if not even:
   for r in tokens:self.die(r)
  self.done()
 def run(self):
  self.begin()
  if self.mode=='short':
   fee=self.payment();i=next(i for i,x in enumerate(fee) if i and x);fee[i]-=1;self.fund(self.owner,fee);self.emit('cast',ref='source',value=0);self.done();return
  method={POTION:self.potion,ENERGY:self.energy,RITH:self.rith,CONSULT:self.consult,INVOKE:self.invoke,FURY:self.fury,ODD:self.odd}[self.csvid]
  if self.mode=='replay':
   cut=len(self.steps);method();tail=deepcopy(self.steps[cut:]);blank=('','','',0,0,0,0,0);self.steps[cut:]=[('capture',*blank),*tail,('record_state',*blank),('ai_roundtrip',*blank),('restore',*blank),*deepcopy(tail),('assert_recorded_state',*blank)]
  else:method()

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,source_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),model='one_mode_actual_typed_cost_target_and_effect_boundary')
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in MODES or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o):raise ValueError('Whole pinned choose-one pilot required')
 return parameters(o,c)
def variants(shape):return [mode+'_'+str(p) for mode in MODES[shape['csvid']] for p in (0,1) if not(p==1 and (shape['csvid'],mode) in HUMAN_ONLY)]
def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));shape=classify(o,p['registry']['csvid']) if p else None;v=d.get('variants')
 if not shape or d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),shape) or d.get('oracle_text')!=o['oracle_text'] or not isinstance(v,list) or not v or len(v)!=len(set(v)) or set(v)-set(variants(shape)):raise ValueError('Exact explicit choose-one declaration required')
 return dict(shape,family=FAMILY)
def validate_witnesses(oracle,rows):
 for role in ('sources','witnesses'):
  for n,p in profiles()[role].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned '+n)
 for n,p in profiles()['tokens'].items():
  if not exact(rows.get(n),p['registry']):raise ValueError('Changed token identity '+n)
def operations(raw):
 for x in raw:
  if x[0]=='resolve_duel_result':yield step(x[0],value=x[5])
  else:yield from inherited_operations([x])
def expand(name,c,d,shape,selected,rows,oracle):
 validate_witnesses(oracle,rows);ids={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  mode,p=v.rsplit('_',1);b=Board(c,name,mode,int(p),rows,oracle);b.run();out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=ids[i],player=p,zone=zones[z],**({'state':['untapped' if flags==8 else 'tapped']} if z==1 else {})) for r,p,z,i,flags in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines(),untested_components=GAPS[c])))
 return out
