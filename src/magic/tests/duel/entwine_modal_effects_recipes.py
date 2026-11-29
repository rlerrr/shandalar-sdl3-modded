"""Whole pinned Entwine pilots using actual costs, choices and ordered effects."""
from copy import deepcopy
from functools import lru_cache
from pathlib import Path
import json,re
from recipes import step,cost_from_oracle
from death_counter_trigger_recipes import exact
from upkeep_mandatory_payments_recipes import PaidBoard,ZERO,ZONES
from modal_spell_effect_transitions_recipes import _PilotBoard as ModalBoard
from death_trigger_zone_transitions_recipes import operations as common_operations

FAMILY='entwine_modal_effects';PREFIX='EntwineModalEffectsRecipe';SEED=9010
PROFILE=Path(__file__).parent/'data'/f'{FAMILY}_wave9_profiles.json'
BETRAYAL,GRAB,EYES,PLUNGE,PROMISE,SAVAGE,TOOTH,STIR=6622,6679,6752,7101,6760,6948,1548,6967
MODES={BETRAYAL:('kill','return','both','lost_kill','foreign_grave','lands_short','countered','short','replay'),
 GRAB:('steal','haste','tapped','expiry','damage','both','grown','countered','extra_short','short','replay'),
 EYES:('beast','insects','both','beast_attack','insect_attack','extra_short','countered','short','replay'),
 PLUNGE:('gain_one','gain_zero','look_three','pay_zero','both','empty_gain','countered','extra_short','short','replay'),
 PROMISE:('draw','demon','both','demon_zero','flying','extra_short','countered','short','replay'),
 SAVAGE:('double','extra','both','expiry','own_main','opponent_combat','extra_short','countered','short','replay'),
 TOOTH:('search_two','enter_two','both','search_none','enter_none','fresh_sickness','extra_short','countered','short','replay'),
 STIR:('pump','link','both','expiry','own_scope','double_link','extra_short','countered','short','replay')}
HUMAN_ONLY={(GRAB,'damage'):'AI-only',**{(PLUNGE,k):'human-only' for k in ('gain_one','gain_zero','look_three','pay_zero','both','replay')},**{(TOOTH,k):'human-only' for k in ('search_two','enter_two','both','fresh_sickness','replay')}}
GAPS={c:['Whole printed Oracle and independently typed base/Entwine costs are preserved. Source-specific native input annotations require actual capture; they are not Oracle legality rules. Arbitrary multiplayer and unrestricted priority sequences are unobserved.'] for c in MODES}
GAPS[BETRAYAL]+=['Actual exactly-three owned lands pay the optional sacrifice cost, including tapped lands. Negative two-land and foreign-grave cases attempt the displayed disabled Entwine/reanimate mode; no global prohibition is inferred while another mode is legal.']
GAPS[GRAB]+=['The native single-damage mode validates unused target slot1 before its sacrifice chooser. Actor1 has one compulsory eligible victim and needs no queued sacrifice choice, retaining the correct printed sacrifice/damage regression. Human single-damage mode is held because that broken branch cannot reach its required offered choice; human Entwine exercises the same real effect with deferred native identity selection after control changes.','Printed temporary control grants Haste but not untap. The existing helper unconditionally untaps; the tapped fixture retains the printed tapped expectation until actual capture.']
GAPS[PLUNGE]+=['Positive life-payment/optional-sacrifice outcomes are selected by actual human0 inputs. Actor1 native amount and stopping policies are uncontrolled legal strategies, so those positive variants are held. Both actors exercise real base/Entwine payment and countered/empty-sacrifice boundaries.']
GAPS[PROMISE]+=['Direct Demon subtype observation is unavailable in the current string aliases. Real native Demon identity, creator-derived black X/X and actual Flying behavior are observed; generic Demon-name Oracle stats are not expectations. X0 observes state-based final absence; positive modes separately prove actual token generation.']
GAPS[TOOTH]+=['Human affirmative hidden-library and optional-hand selections use real offered named inputs. Positive actor1 optional search/entry outcomes are held because its strategy need not choose the maximum. Both actors test empty eligible zones, exact costs and countered no-entry. Source enters no creature until actual resolution.']
GAPS[SAVAGE]+=['Extra combat uses the existing real end_combat_step phase edge and its explicit redirection receipt. The second attack occurs directly in returned attacker declaration; no turn/main-phase rewrite fabricates an extra combat.']
GAPS[STIR]+=['The printed whenever-damage ability is a triggered life gain, not Lifelink. Life is checked after real damage and trigger resolution; repeated grants are independent printed abilities.']

def typed_entwine(o):
 line=next((s for s in o['oracle_text'].splitlines() if s.startswith('Entwine')),None)
 if line is None:raise ValueError('Whole Entwine clause required')
 raw=re.sub(r'^Entwine[—\s]*','',line).split('(')[0].strip().rstrip('.')
 if raw.startswith('Sacrifice '):
  if raw not in ('Sacrifice three lands','Sacrifice two lands'):raise ValueError('Unsupported typed Entwine sacrifice')
  return dict(kind='sacrifice',card_type='Land',count=3 if 'three' in raw else 2)
 if not re.fullmatch(r'(?:\{(?:\d+|[BUGRW])\})+',raw):raise ValueError('Unsupported Entwine payment')
 return dict(kind='mana',printed=raw,vector=cost_from_oracle(dict(mana_cost=raw)))

class Board(ModalBoard):
 def __init__(self,c,name,mode,owner,rows,oracle):
  PaidBoard.__init__(self,c,name,mode,owner,rows,oracle)
  self.wallet=[list(ZERO),list(ZERO)];self.owners={'source':owner};self.tapped={};self.damage={};self.plus={};self.buffs={};self.permanent_buffs={};self.zombies=set();self.token_meta={};self.bound=set();self.athreos_creature=False;self.haunted=False;self.current=owner
  self.mode_key='both' if mode in ('countered','short','extra_short','replay') else mode
  self.extra=typed_entwine(oracle[name]);self.build()
  for p in (0,1):
   for i in range(16):self.add(f'deck{p}_{i}','Forest',p,'library')
  if mode=='countered':self.add('counter','Counterspell',self.foe,'hand')
  if mode=='lost_kill':self.add('answer','Boomerang',owner,'hand')
  self.setup=[(r,p,z,i,(1 if p==owner and mode=='short' or r=='victim' and mode=='tapped' or c==SAVAGE and r=='enemy' else 8) if z==1 else flags) for r,p,z,i,flags in self.setup]
  for r,o in self.objects.items():
   self.owners.setdefault(r,o['player'])
   if o['zone']=='battlefield':self.tapped[r]=int(o['player']==owner and mode=='short' or r=='victim' and mode=='tapped' or c==SAVAGE and r=='enemy')
 def build(self):
  c,p,q,k=self.csvid,self.owner,self.foe,self.mode_key
  if c==BETRAYAL:
   self.add('victim','Wild Mongrel',q,'battlefield');self.add('corpse','Sage of Lat-Nam',q if k=='foreign_grave' else p,'graveyard')
   for i in range(2 if k=='lands_short' else 3):self.add('land'+str(i),'Forest',p,'battlefield')
  elif c==GRAB:
   self.add('victim','Wild Mongrel' if k=='damage' else 'Sage of Lat-Nam',p if k=='damage' else q,'hand' if k=='haste' else 'battlefield')
   if k=='grown':self.add('growth','Giant Growth',p,'hand')
  elif c==PLUNGE:
   if k!='empty_gain':self.add('victim','Wild Mongrel',p,'battlefield')
  elif c==PROMISE:
   if k!='demon_zero':
    for i in range(2):self.add('stock'+str(i),'Forest',p,'hand')
   if k=='flying':self.add('blocker','Wild Mongrel',q,'battlefield')
  elif c==SAVAGE or c==STIR:
   self.add('ally','Sage of Lat-Nam',p,'battlefield');self.add('ally2','Wild Mongrel',p,'battlefield');self.add('enemy','Wild Mongrel',q,'battlefield')
   if c==STIR and k=='double_link':self.add('link2','Stir the Pride',p,'hand')
  elif c==TOOTH:
   if k in ('search_two','both'):
    self.add('first','Sage of Lat-Nam',p,'library');self.add('second','Wild Mongrel',p,'library')
   elif k in ('enter_two','fresh_sickness'):
    self.add('first','Sage of Lat-Nam',p,'hand');self.add('second','Wild Mongrel',p,'hand')
  elif c!=EYES:raise AssertionError(c)
 def done(self):self.state();self.finish()
 def receipts(self,pools=(ZERO,ZERO)):
  start=len(self.steps);super().receipts(pools)
  if self.objects['source']['zone']=='stack':
   # Zone0 enumerates visible active non-battlefield instances, including a
   # pending spell. This raw observer is distinct from Oracle hand membership.
   # Keep the logical stack ledger, in_hand0 and stack1 receipts unchanged.
   for i in range(start,len(self.steps)):
    op,r,other,prop,p,v,z,idx,color=self.steps[i]
    if op=='assert_zone_multiplicity' and p==self.owner and z==0 and idx==self.csvid:self.steps[i]=(op,r,other,prop,p,v+1,z,idx,color)
 def payment(self,both=False):
  result=self.cost('source')
  if both and self.extra['kind']=='mana':result=[x+y for x,y in zip(result,self.extra['vector'])]
  return result
 def begin_spell(self,mode,targets=(),sacrifice=()):
  self.fund(self.owner,self.payment(mode==2));self.emit('choose_dialog',player=self.owner,value=mode)
  if self.owner==0:
   for r in sacrifice:self.emit('choose_target',ref=r,player=self.owner)
  for kind,r in targets:
   if kind=='target':self.emit('choose_target',ref=r,player=self.owner)
   elif kind=='player':self.emit('choose_player',player=self.owner,value=r)
   elif kind=='grave':self.emit('choose_zone_card',player=self.owner,value=self.rows[self.objects[r]['name']]['csvid'])
  self.emit('cast',ref='source',value=1);self.wallet[self.owner]=list(ZERO);self.move('source','stack')
  self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',self.owner)
  for r in sacrifice:self.die(r)
  # Costs are already paid while every resolution effect is still pending.
  self.state()
  if self.mode=='countered':self.counter();return False
  return True
 def reject_mode(self,index=2):
  self.fund(self.owner,self.cost('source'));self.emit('choose_dialog',player=self.owner,value=index);self.emit('cast',ref='source',value=0);self.done()
 def token_group(self,name,count,power,toughness,color):
  prior=sum(o['name']==name and o['zone']=='battlefield' for o in self.objects.values());refs=[]
  for i in range(count):
   r='token'+str(len(self.token_meta));self.objects[r]=dict(name=name,player=self.owner,zone='battlefield');self.owners[r]=self.owner;self.token_meta[r]=dict(power=power,toughness=toughness,color=color);self.tapped[r]=0;refs.append(r)
  self.emit('assert_zone_multiplicity',player=self.owner,zone=1,index=self.rows[name]['csvid'],value=prior+count)
  for i,r in enumerate(refs):self.emit('bind_permanent_copy',ref=r,player=self.owner,value=self.rows[name]['csvid'],index=prior+i)
  props=[('token',1),('power',power),('toughness',toughness),('color',color)]
  if name!='Demon':props.append(('subtype_'+name,1))
  for prop,value in props:self.emit('assert_matching_permanents',player=self.owner,index=self.rows[name]['csvid'],prop=prop,value=value)
  return refs
 def unblocked(self,refs,actor=None,double=False,extra=False,already_attackers=False):
  actor=self.owner if actor is None else actor
  if already_attackers:
   for r in refs:self.emit('attack',ref=r,value=1);self.tapped[r]=1
   self.emit('finish_attackers');self.resolve_plain()
  else:self.start_attack(refs,actor)
  self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.resolve_plain();self.life[1-actor]-=sum(self.stats(r)[0] for r in refs)*(2 if double else 1)
  self.emit('end_combat_step',value=int(extra))
 def betrayal(self):
  p,k=self.owner,self.mode_key
  if k in ('foreign_grave','lands_short'):self.reject_mode(1 if k=='foreign_grave' else 2);return
  both=k in ('both','lost_kill');idx=2 if both else 0 if k=='kill' else 1;targets=[]
  if idx in (0,2):targets.append(('target','victim'))
  if idx in (1,2):targets.append(('grave','corpse'))
  if not self.begin_spell(idx,targets,['land'+str(i) for i in range(3)] if both else []):return
  if k=='lost_kill':self.answer('victim')
  else:self.settle_source()
  if idx in (0,2) and self.alive('victim'):self.die('victim')
  if idx in (1,2):self.rebind('corpse',p)
  self.done()
 def grab(self):
  p,q,k=self.owner,self.foe,self.mode_key
  if k=='haste':
   self.ready(q);self.begin_cast('victim');self.resolve_plain();self.move('victim','battlefield');self.tapped['victim']=0;self.done();self.advance()
  if k=='grown':self.spell('growth','victim');self.buffs['victim']=(3,3);self.done()
  idx=1 if k=='damage' else 2 if k in ('both','grown') else 0;targets=[]
  if idx in (0,2):targets.append(('target','victim'))
  if idx in (1,2):targets.append(('player',q))
  if not self.begin_spell(idx,targets):return
  if idx in (1,2) and p==0:
   self.emit('choose_target_card',player=p,index=p,value=self.rows[self.objects['victim']['name']]['csvid'])
  power=self.stats('victim')[0];self.settle_source()
  if idx in (1,2):self.die('victim');self.life[q]-=power
  else:
   self.rebind('victim',p);self.tapped['victim']=int(k=='tapped')
  self.done()
  if k=='haste':self.unblocked(['victim']);self.done()
  if k=='expiry':self.advance();self.rebind('victim',q);self.done()
 def eyes(self):
  k=self.mode_key;idx=0 if k in ('beast','beast_attack') else 1 if k in ('insects','insect_attack') else 2
  if not self.begin_spell(idx):return
  self.settle_source();refs=[]
  if idx in (0,2):refs+=self.token_group('Beast',1,5,5,8)
  if idx in (1,2):refs+=self.token_group('Insect',5,1,1,8)
  self.done()
  if k in ('beast_attack','insect_attack'):self.ready(self.owner);self.unblocked(refs);self.done()
 def plunge(self):
  p,k=self.owner,self.mode_key;idx=0 if k in ('gain_one','gain_zero','empty_gain') else 1 if k in ('look_three','pay_zero') else 2
  if not self.begin_spell(idx):return
  sacrifice=k in ('gain_one','both');amount=5 if k=='both' else 3 if k=='look_three' else 0
  if idx in (0,2) and 'victim' in self.objects:
   if sacrifice:self.emit('choose_target',ref='victim',player=p)
   else:self.emit('choose_done_target',player=p)
  if idx in (1,2):self.emit('choose_number',player=p,value=amount)
  if amount:self.emit('choose_zone_card',player=p,value=self.rows['Forest']['csvid'])
  self.settle_source()
  if sacrifice:self.die('victim');self.life[p]+=3
  self.life[p]-=amount
  if amount:
   inspected=self.library[p][:amount];self.move(inspected[0],'hand')
   for r in inspected[1:]:self.move(r,'exile')
  self.done()
 def promise(self):
  p,k=self.owner,self.mode_key;idx=0 if k=='draw' else 1 if k in ('demon','demon_zero','flying') else 2
  if not self.begin_spell(idx):return
  self.settle_source()
  if idx in (0,2):self.draw(p,5);self.life[p]-=5
  if idx in (1,2):
   count=sum(o['player']==p and o['zone']=='hand' for o in self.objects.values())
   if count:tokens=self.token_group('Demon',1,count,count,2)
   else:
    for z in (1,3,4):self.emit('assert_zone_multiplicity',player=p,zone=z,index=self.rows['Demon']['csvid'],value=0)
  self.done()
  if k=='flying':
   self.ready(p);self.start_attack(tokens,p);self.emit('begin_blockers');self.emit('block',ref='blocker',other=tokens[0],value=0);self.emit('advance_combat');self.emit('combat_damage');self.resolve_plain();self.life[self.foe]-=count;self.emit('end_combat_step',value=0);self.done()
 def combat_window(self,actor=None):
  actor=self.owner if actor is None else actor;self.ready(actor);self.start_attack(['ally','ally2'] if actor==self.owner else ['enemy'],actor)
 def savage(self):
  p,q,k=self.owner,self.foe,self.mode_key
  if k in ('own_main','opponent_combat'):
   if k=='opponent_combat':self.combat_window(q)
   self.fund(p,self.cost('source'));self.emit('can_cast',ref='source',value=0);self.emit('cast',ref='source',value=0);self.done();return
  self.combat_window()
  if self.mode=='short':self.short();return
  if self.mode=='extra_short':self.reject_mode();return
  idx=0 if k in ('double','expiry') else 1 if k=='extra' else 2
  if not self.begin_spell(idx):return
  self.settle_source();extra=idx in (1,2);double=idx in (0,2)
  if extra:
   for r in ('ally','ally2'):self.tapped[r]=0
  self.done();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.resolve_plain();self.life[q]-=3*(2 if double else 1);self.emit('end_combat_step',value=int(extra));self.done()
  if extra:self.unblocked(['ally','ally2'],double=double,already_attackers=True);self.done()
  if k=='expiry':self.ready(p);self.unblocked(['ally','ally2']);self.done()
 def tooth(self):
  p,k=self.owner,self.mode_key;idx=0 if k in ('search_two','search_none') else 1 if k in ('enter_two','enter_none','fresh_sickness') else 2
  if not self.begin_spell(idx):return
  if k in ('search_two','enter_two','both','fresh_sickness'):
   for _ in range(2 if idx==2 else 1):
    for r in ('first','second'):self.emit('choose_zone_card',player=p,value=self.rows[self.objects[r]['name']]['csvid'])
  if k=='search_none':self.emit('choose_optional_zone',player=p,value=self.rows['Forest']['csvid'])
  self.settle_source()
  if k=='search_none':self.emit('assert_forced_zone_choices',value=0)
  if idx in (0,2):
   if k!='search_none':
    for r in ('first','second'):self.move(r,'hand')
   self.emit('assert_shuffle_count',player=p,value=1)
  if idx in (1,2) and k!='enter_none':
   for r in ('first','second'):self.rebind(r,p)
  self.done()
  if k=='fresh_sickness':
   self.emit('begin_attackers')
   for r in ('first','second'):self.emit('attack',ref=r,value=0)
   self.emit('finish_attackers');self.resolve_plain();self.done()
 def stir(self):
  p,q,k=self.owner,self.foe,self.mode_key
  if k=='own_scope':self.combat_window(q)
  else:self.ready(p)
  idx=0 if k=='pump' else 1 if k in ('link','own_scope','double_link') else 2
  if not self.begin_spell(idx):return
  self.settle_source()
  if idx in (0,2):
   for r in ('ally','ally2'):self.buffs[r]=(2,2)
  self.done()
  if k=='double_link':
   self.fund(p,self.cost('link2'));self.emit('choose_dialog',player=p,value=1);self.emit('cast',ref='link2',value=1);self.wallet[p]=list(ZERO);self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.resolve_plain();self.move('link2','graveyard');self.done()
  if k=='expiry':self.ready(p)
  if k=='own_scope':self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.resolve_plain();self.life[p]-=2;self.emit('end_combat_step',value=0)
  else:
   amount=sum(self.stats(r)[0] for r in ('ally','ally2'));self.unblocked(['ally','ally2'])
   if idx in (1,2) and k!='expiry':self.life[p]+=amount*(2 if k=='double_link' else 1)
  self.done()
 def run(self):
  self.begin()
  if self.csvid!=SAVAGE:
   if self.mode=='short':self.short();return
   if self.mode=='extra_short':self.reject_mode();return
  method={BETRAYAL:self.betrayal,GRAB:self.grab,EYES:self.eyes,PLUNGE:self.plunge,PROMISE:self.promise,SAVAGE:self.savage,TOOTH:self.tooth,STIR:self.stir}[self.csvid]
  if self.mode=='replay':
   cut=len(self.steps);method();tail=deepcopy(self.steps[cut:]);blank=('','','',0,0,0,0,0);self.steps[cut:]=[('capture',*blank),*tail,('record_state',*blank),('ai_roundtrip',*blank),('restore',*blank),*deepcopy(tail),('assert_recorded_state',*blank)]
  else:method()

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,source_cost=o['mana_cost'],entwine_cost=typed_entwine(o),whole_clauses=o['oracle_text'].splitlines(),model='two_modes_optional_paid_entwine_ordered_resolution')
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in MODES or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o):raise ValueError('Exact whole pinned Entwine pilot required')
 return parameters(o,c)
def variants(shape):
 c=shape['csvid'];return [mode+'_'+str(p) for mode in MODES[c] for p in (0,1) if not((HUMAN_ONLY.get((c,mode))=='human-only' and p==1) or (HUMAN_ONLY.get((c,mode))=='AI-only' and p==0))]
def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));shape=classify(o,p['registry']['csvid']) if p else None;v=d.get('variants')
 if not shape or d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),shape) or d.get('oracle_text')!=o['oracle_text'] or not isinstance(v,list) or not v or len(v)!=len(set(v)) or set(v)-set(variants(shape)):raise ValueError('Exact explicit Entwine declaration required')
 return dict(shape,family=FAMILY)
def validate_witnesses(oracle,rows):
 for role in ('sources','witnesses'):
  for n,p in profiles()[role].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned '+n)
 for n,p in profiles()['tokens'].items():
  if not exact(rows.get(n),p['registry']):raise ValueError('Changed creator token identity '+n)
def operations(raw):
 for x in raw:
  op,r,other,prop,p,v,z,i,color=x
  if op=='end_combat_step':yield step(op,value=v)
  elif op=='choose_done_target':yield step(op,player=p)
  elif op=='choose_target_card':yield step(op,player=p,index=i,value=v)
  elif op=='choose_optional_zone':yield step(op,player=p,value=v)
  elif op=='assert_forced_zone_choices':yield step(op,value=v)
  else:yield from common_operations([x])
def expand(name,c,d,shape,selected,rows,oracle):
 validate_witnesses(oracle,rows);ids={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  mode,p=v.rsplit('_',1);b=Board(c,name,mode,int(p),rows,oracle);b.run();out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=ids[i],player=p,zone=zones[z],**({'state':['untapped' if flags==8 else 'tapped']} if z==1 else {})) for r,p,z,i,flags in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines(),untested_components=GAPS[c])))
 return out

# Exact pilot implementation above is immutable; only disjoint followers dispatch here.
_PilotBoard=Board
_PILOT_OPERATIONS=operations
from entwine_modal_effect_followers import Board as _FollowerBoard,MODES as _FOLLOWER_MODES,HUMAN_ONLY as _FOLLOWER_HOLDS,GAPS as _FOLLOWER_GAPS
MODES.update(_FOLLOWER_MODES);HUMAN_ONLY.update(_FOLLOWER_HOLDS);GAPS.update(_FOLLOWER_GAPS)
def Board(c,*args,**kwargs):return (_FollowerBoard if c in _FOLLOWER_MODES else _PilotBoard)(c,*args,**kwargs)
def operations(raw):
 for x in raw:
  if x[0]=='play_land':yield step('play_land',ref=x[1],value=x[5])
  else:yield from _PILOT_OPERATIONS([x])
