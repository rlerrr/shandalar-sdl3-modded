"""Paid prevention pilots with independent Oracle damage and delayed riders."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES,OPS
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle

FAMILY='receiver_damage_prevention_riders'
PREFIX='ReceiverDamagePreventionRidersRecipe'
PROFILE=Path(__file__).parent/'data'/f'{FAMILY}_wave9_profiles.json'
SEED=9036
OPS.update(('choose_target_if_offered','seal_conditional_choice','finish_conditional_choice'))
WOOD,GLYPH,SILHOUETTE,BOON,REWARD,COMEUPPANCE,CHANNEL=2864,652,788,2084,13656,14446,14527
CONTROLS={WOOD:'attacked_player_0',GLYPH:'blocking_wall_0',SILHOUETTE:'targeted_contrast_0',BOON:'finite_delayed_0',REWARD:'devotion_redirect_0',COMEUPPANCE:'two_source_types_0',CHANNEL:'no_legal_target_0'}
GAPS={c:[
 'Partial representative pilot only; complete pinned Oracle is preserved. Both controllers, payment denial, counter, lost targets, duration, replay and every untested scope/rider remain required before enrollment.',
 'Only real paid spells and real attack/block/damage phases create prevention events. No synthetic damage, legacy, zone, devotion or history setter. No harness/input error may become a Known.'
 ] for c in CONTROLS}
GAPS[CHANNEL]+=['This ordinary fully funded cast has no creature on either battlefield, so the mandatory printed target cannot exist. Correct result is cast denial. No cast-time target or late native damage chooser is invented. Target selection timing, optional reflection, permanence/source scope and expiry remain held pending faithful input calibration.']

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,printed_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),model='paid_receiver_prevention_riders')
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in CONTROLS or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact normal whole prevention card required')
 return parameters(o,c)
def variants(s):return [CONTROLS[s['csvid']]]
def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or d.get('variants')!=variants(s):raise ValueError('Exact explicit prevention pilot required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for role in ('sources','witnesses'):
  for n,p in profiles()[role].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned '+n)

class Board(Ledger):
 def build(self):
  c=self.csvid
  for p,names in ((0,('Island','Forest','Swamp')),(1,('Plains','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{p}_{i}',n,p,'library')
  if c in (WOOD,GLYPH,COMEUPPANCE):self.add('attacker','Hill Giant',1,'battlefield')
  if c==GLYPH:self.add('victim','Wall of Stone',0,'battlefield')
  if c in (SILHOUETTE,BOON,REWARD):
   self.add('victim','White Knight' if c==REWARD else 'Armored Cancrix' if c==SILHOUETTE else 'Hill Giant',0,'battlefield');self.add('parent','Shock',1,'hand')
  if c==SILHOUETTE:self.add('second','Pyroclasm',1,'hand')
  if c==BOON:self.add('second','Shock',1,'hand');self.add('remove_counters','Aether Snap',0,'hand')
  if c==COMEUPPANCE:self.add('parent','Shock',1,'hand')
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
 def cost(self,r):return cost_from_oracle(self.oracle[self.objects[r]['name']])
 def cast_paid(self,r,*,response=False,targets=(),player_target=None):
  if self.csvid!=SILHOUETTE or r!='source':return super().cast_paid(r,response=response,targets=targets,player_target=player_target)
  assert targets==('victim',) and player_target is None
  self.fund(0,self.cost(r));self.emit('choose_target','victim',player=0)
  # Native calls generic_spell twice on CAST. Reaffirm the same printed
  # target only if the observed duplicate prompt is actually offered.
  self.emit('choose_target_if_offered','victim',player=0,prop='Select target creature.',value=self.rows[self.objects['victim']['name']]['csvid'])
  self.emit('seal_conditional_choice');self.emit('cast_response' if response else 'cast',r,value=1);self.emit('finish_conditional_choice',value=-1)
  self.move(r,'stack');self.wallet[0]=list(ZERO);self.stack+=1
  self.emit('require_card',r,prop='in_hand',value=0);self.emit('assert_stack',value=self.stack);self.mana('assert_mana',0);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
 def open(self):
  self.emit('turn',player=0 if self.csvid==CHANNEL else 1);self.emit('present_ai_dialogs',value=1)
  self.fund(0,ZERO);self.fund(1,ZERO);self.done()
 def source_response(self,*,targets=(),player_target=None):
  self.cast_paid('source',response=True,targets=targets,player_target=player_target)
  self.settle(response=True);self.move('source','graveyard');self.move('parent','graveyard');self.done()
 def source_plain(self,*,targets=()):
  self.cast_paid('source',targets=targets);self.settle();self.move('source','graveyard');self.done()
 def attacks(self):
  self.emit('begin_attackers');self.emit('attack','attacker',value=1);self.tapped['attacker']=1
  self.emit('finish_attackers');self.observe('attacker','attacking',1);self.emit('assert_choices_consumed')
 def combat(self):
  self.emit('advance_combat');self.emit('combat_damage');self.emit('refresh');self.emit('assert_choices_consumed');self.emit('assert_stack',value=0)
 def fog(self):
  self.attacks();self.source_plain();self.emit('begin_blockers');self.combat();self.emit('end_combat');self.done()
 def glyph(self):
  self.attacks();self.emit('begin_blockers');self.emit('block','victim','attacker',value=1)
  self.source_plain(targets=('victim',));self.observe('victim','power',10);self.observe('victim','toughness',8)
  self.combat();self.move('attacker','graveyard');self.observe('victim','damage',0);self.done()
  self.emit('end_combat');self.emit('refresh');self.observe('victim','power',0);self.observe('victim','toughness',8);self.done()
  # Production cleanup includes the actual end step and delayed trigger.
  self.emit('cleanup');self.emit('refresh');self.move('victim','graveyard');self.done()
 def silhouette(self):
  self.observe('victim','toughness',5)
  self.cast_paid('parent',targets=('victim',));self.source_response(targets=('victim',));self.emit('require_card','victim',prop='in_play',value=1);self.observe('victim','damage',0)
  self.cast_paid('second');self.settle();self.move('second','graveyard');self.emit('require_card','victim',prop='in_play',value=1);self.observe('victim','damage',2);self.done()
 def boon(self):
  self.cast_paid('parent',targets=('victim',));self.source_response(targets=('victim',));self.observe('victim','damage',0);self.observe('victim','toughness',3)
  self.cast_paid('second',targets=('victim',));self.settle();self.move('second','graveyard');self.observe('victim','damage',1);self.observe('victim','toughness',3);self.done()
  self.emit('cleanup');self.emit('refresh');self.observe('victim','damage',0);self.observe('victim','power',3);self.observe('victim','toughness',6);self.done()
  self.emit('advance_turn');self.emit('untap_step',player=0);self.emit('turn',player=0)
  self.cast_paid('remove_counters');self.settle();self.move('remove_counters','graveyard');self.observe('victim','power',3);self.observe('victim','toughness',3);self.done()
 def reward(self):
  self.observe('victim','power',2);self.observe('victim','toughness',2)
  self.cast_paid('parent',targets=('victim',))
  # Devotion is two printed W pips on the White Knight permanent; both
  # printed spell targets are chosen on cast, before damage is prevented.
  self.life[1]-=2;self.source_response(targets=('victim',),player_target=1);self.observe('victim','damage',0);self.done()
 def comeuppance(self):
  self.cast_paid('parent',player_target=0);self.life[1]-=2;self.source_response()
  self.attacks();self.emit('begin_blockers');self.combat();self.move('attacker','graveyard');self.done();self.emit('end_combat');self.done()
 def channel(self):
  self.wallet[0]=self.cost('source');self.fund(0,self.wallet[0]);self.emit('cast','source',value=0)
  self.emit('require_card','source',prop='in_hand',value=1);self.done()
 def run(self):
  self.open();{WOOD:self.fog,GLYPH:self.glyph,SILHOUETTE:self.silhouette,BOON:self.boon,REWARD:self.reward,COMEUPPANCE:self.comeuppance,CHANNEL:self.channel}[self.csvid]()

def operations(raw):
 for x in raw:
  if x[0]=='choose_target_if_offered':yield dict(op=x[0],ref=x[1],player=x[4],value=x[5],prompt=x[3])
  elif x[0]=='seal_conditional_choice':yield dict(op=x[0])
  elif x[0]=='finish_conditional_choice':yield dict(op=x[0],value=x[5])
  else:yield from inherited_operations([x])
def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  k,p=v.rsplit('_',1);b=Board(c,name,k,int(p),rows,oracle);b.run()
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=['Actual paid representative prevention route; remaining clauses explicit in gaps'],untested_components=GAPS[c])))
 return out

# The seven calibrated pilot BODY/FULL rows remain unchanged. New matrix
# cases use the same paid ledger with player-relative fixtures and effects.
from copy import deepcopy
HEAVY=4332
_PilotBoard=Board
_PILOT_CONTROLS=dict(CONTROLS)
CONTROLS[HEAVY]='attacked_player_0'
GAPS[HEAVY]=list(GAPS[WOOD])
MODES={c:('route','short','countered','expiry','replay') for c in (WOOD,HEAVY,GLYPH,SILHOUETTE,BOON,REWARD,COMEUPPANCE)}
for c in (WOOD,HEAVY):MODES[c]+=('nonattacker','attacking_ping','spell_damage','blocker_damage','own_turn','no_attack','after_blockers')
MODES[GLYPH]+=('not_blocking','foreign_wall','non_wall','postcombat_shield')
MODES[GLYPH]=tuple(k for k in MODES[GLYPH] if k!='expiry')
MODES[SILHOUETTE]+=('ability','unselected','combat')
MODES[BOON]+=('below_cap','no_damage','combat')
MODES[REWARD]+=('zero_devotion','decreased_devotion','increased_devotion','foreign_creature','finite_shield')
MODES[COMEUPPANCE]+=('planeswalker','own_source','creature_excluded')
for c in (GLYPH,SILHOUETTE,BOON,REWARD):MODES[c]+=('target_lost',)
for c in (SILHOUETTE,BOON):MODES[c]+=('foreign_creature',)
MODES[CHANNEL]=()

class MatrixBoard(Ledger):
 def build(self):
  p,q,c,k=self.owner,self.foe,self.csvid,self.mode
  for seat,names in ((p,('Island','Forest','Swamp')),(q,('Plains','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
  if k=='countered':self.add('counter','Counterspell',q,'hand')
  if k=='target_lost':self.add('kill','Murder',q,'hand')
  if c in (WOOD,HEAVY):
   if k!='no_attack':self.add('attacker','Prodigal Sorcerer' if k=='attacking_ping' else 'Hill Giant',q,'battlefield')
   if k=='nonattacker':self.add('ping','Prodigal Sorcerer',q,'battlefield')
   if k=='attacking_ping':self.add('untap','Vitalize',q,'hand')
   if k in ('spell_damage','expiry'):self.add('parent','Shock',q,'hand')
   if k=='blocker_damage':self.add('victim','Grizzly Bears',p,'battlefield')
  elif c==GLYPH:
   self.add('attacker','Hill Giant',q,'battlefield')
   self.add('victim','Armored Cancrix' if k=='non_wall' else 'Wall of Stone',q if k=='foreign_wall' else p,'battlefield')
   if k in ('postcombat_shield','expiry'):self.add('parent','Shock',q,'hand')
  elif c in (SILHOUETTE,BOON,REWARD):
   self.add('victim','Armored Cancrix',q if k=='foreign_creature' else p,'battlefield')
   self.add('parent','Shock',q,'hand')
   if c==SILHOUETTE:
    if k=='ability':self.add('ping','Prodigal Sorcerer',q,'battlefield')
    if k=='unselected':self.add('other','Armored Cancrix',p,'battlefield')
    if k=='combat':self.add('attacker','Hill Giant',q,'battlefield')
   if c==BOON:
    if k in ('route','replay'):self.add('second','Shock',q,'hand')
    if k=='combat':self.add('attacker','Hill Giant',q,'battlefield')
   if c==REWARD:
    if k!='zero_devotion':self.add('devotion','White Knight',p,'hand' if k=='increased_devotion' else 'battlefield')
    if k=='decreased_devotion':self.add('change','Boomerang',q,'hand')
    if k=='finite_shield':self.add('second','Shock',q,'hand')
  elif c==COMEUPPANCE:
   self.add('parent','Shock',p if k=='own_source' else q,'hand')
   if k=='planeswalker':self.add('walker','Jace Beleren',p,'hand')
   elif k=='creature_excluded':self.add('victim','Armored Cancrix',p,'battlefield')
   else:self.add('attacker','Hill Giant',q,'battlefield')
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
 def cost(self,r):return cost_from_oracle(self.oracle[self.objects[r]['name']])
 def cast_paid(self,r,*,response=False,targets=(),player_target=None):
  if self.csvid!=SILHOUETTE or r!='source':return super().cast_paid(r,response=response,targets=targets,player_target=player_target)
  assert targets==('victim',);p=self.owner
  self.fund(p,self.cost(r));self.emit('choose_target','victim',player=p)
  self.emit('choose_target_if_offered','victim',player=p,prop='Select target creature.',value=self.rows[self.objects['victim']['name']]['csvid'])
  self.emit('seal_conditional_choice');self.emit('cast_response' if response else 'cast',r,value=1);self.emit('finish_conditional_choice',value=-1)
  self.move(r,'stack');self.wallet[p]=list(ZERO);self.stack+=1
  self.emit('require_card',r,prop='in_hand',value=0);self.emit('assert_stack',value=self.stack);self.mana('assert_mana',p);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
 def open(self):
  p,q,c,k=self.owner,self.foe,self.csvid,self.mode
  self.current=p if (c in (SILHOUETTE,BOON,REWARD) and k!='combat') or k in ('own_turn','own_source','planeswalker','creature_excluded') else q
  self.emit('turn',player=self.current);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if k=='planeswalker':
   self.cast_paid('walker');self.settle();self.enter('walker');self.emit('assert_counter','walker',prop='loyalty',value=3);self.done()
   self.next_turn(q)
 def next_turn(self,p):
  self.emit('advance_turn');self.emit('untap_step',player=p);self.emit('turn',player=p);self.current=p
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==p:self.tapped[r]=0
 def shoot(self,r='parent',*,victim=None,target=None):
  self.cast_paid(r,targets=(victim,) if victim else (),player_target=target);self.settle();self.move(r,'graveyard')
 def source(self,*,targets=(),target=None):
  self.cast_paid('source',targets=targets,player_target=target)
  if self.mode=='countered':
   self.cast_paid('counter',response=True);self.settle(response=True);self.move('counter','graveyard')
  else:self.settle()
  self.move('source','graveyard');self.done()
 def denied(self,*,target=None):
  p=self.owner;fee=self.cost('source')
  if self.mode=='short':fee[next(i for i in range(1,6) if fee[i])]-=1
  self.wallet[p]=list(fee);self.fund(p,fee)
  # No target exists on admission-denied fixtures; a target chooser would
  # be an invalid unconditional input if ordinary cast correctly returns0.
  self.emit('cast','source',value=0);self.emit('require_card','source',prop='in_hand',value=1);self.done()
 def attacks(self,*,blocks=False):
  self.emit('begin_attackers');self.emit('attack','attacker',value=1);self.tapped['attacker']=1;self.emit('finish_attackers');self.observe('attacker','attacking',1)
  if blocks:self.emit('begin_blockers');self.emit('block','victim','attacker',value=1)
 def combat(self,*,blocks_started=False):
  if not blocks_started:self.emit('begin_blockers')
  self.emit('advance_combat');self.emit('combat_damage');self.emit('refresh');self.emit('assert_stack',value=0);self.emit('assert_choices_consumed')
 def finish_combat(self):self.emit('end_combat');self.emit('refresh');self.done()
 def ping(self,r,target):
  self.emit('choose_player',player=self.objects[r]['player'],value=target);self.emit('activate',r,value=1);self.tapped[r]=1
  self.emit('assert_choices_consumed');self.emit('resolve');self.emit('refresh');self.emit('assert_choices_consumed');self.emit('assert_stack',value=0)
 def fog(self):
  p,q,k=self.owner,self.foe,self.mode
  if k in ('own_turn','no_attack'):self.denied();return
  if k=='after_blockers':self.attacks();self.emit('begin_blockers');self.denied();return
  self.attacks()
  if k=='short':self.denied();return
  self.source()
  if k=='nonattacker':self.ping('ping',p);self.life[p]-=1;self.done()
  if k=='attacking_ping':
   self.shoot('untap');self.tapped['attacker']=0;self.observe('attacker','attacking',1);self.ping('attacker',p);self.done()
  if k=='spell_damage':self.shoot(target=p);self.life[p]-=2;self.done()
  if k=='blocker_damage':self.emit('begin_blockers');self.emit('block','victim','attacker',value=1)
  self.combat(blocks_started=k=='blocker_damage')
  if k=='countered':self.life[p]-=3
  if k=='blocker_damage':self.move('victim','graveyard');self.observe('attacker','damage',2)
  self.done();self.finish_combat()
  if k=='expiry':
   self.next_turn(p);self.next_turn(q);self.attacks();self.combat();self.life[p]-=3;self.done();self.finish_combat()
 def glyph(self):
  p,q,k=self.owner,self.foe,self.mode
  if k in ('not_blocking','foreign_wall','non_wall'):
   # These boards contain no blocking Wall controlled by the caster.
   self.attacks();self.emit('begin_blockers')
   if k=='non_wall':self.emit('block','victim','attacker',value=1)
   self.denied();return
  self.attacks(blocks=True)
  if k=='short':self.denied();return
  self.source(targets=('victim',));self.observe('victim','power',0 if k=='countered' else 10);self.observe('victim','toughness',8)
  self.combat(blocks_started=True)
  if k=='countered':self.observe('victim','damage',3)
  else:self.move('attacker','graveyard');self.observe('victim','damage',0)
  self.done();self.finish_combat();self.observe('victim','power',0)
  if k=='postcombat_shield':self.shoot(victim='victim');self.observe('victim','damage',0);self.done()
  self.emit('cleanup');self.emit('refresh')
  if k!='countered':self.move('victim','graveyard')
  self.done()
 def creature_shield(self):
  p,q,c,k=self.owner,self.foe,self.csvid,self.mode
  if k=='short':self.denied();return
  self.source(targets=('victim',),target=q if c==REWARD else None)
  if c==BOON and k=='no_damage':
   self.emit('cleanup');self.emit('refresh');self.observe('victim','toughness',5);self.done();return
  if k=='expiry':
   self.next_turn(q)
   self.shoot(victim='victim');self.observe('victim','damage',2);self.done();return
  if c==REWARD and k=='decreased_devotion':self.shoot('change',victim='devotion');self.move('devotion','hand');self.done()
  if c==REWARD and k=='increased_devotion':self.cast_paid('devotion');self.settle();self.enter('devotion');self.done()
  if k=='combat':
   self.attacks(blocks=True);self.combat(blocks_started=True)
   self.observe('victim','damage',0 if c==BOON else 3);self.observe('attacker','damage',2);self.done();self.finish_combat()
   if c==BOON:self.emit('cleanup');self.emit('refresh');self.observe('victim','toughness',8);self.done()
   return
  if k=='ability':
   self.emit('choose_target','victim',player=q);self.emit('activate','ping',value=1);self.tapped['ping']=1;self.emit('assert_choices_consumed');self.emit('resolve');self.emit('refresh');self.observe('victim','damage',0);self.done();return
  recipient='other' if k=='unselected' else 'victim';self.shoot(victim=recipient)
  unshielded=k in ('countered','zero_devotion','increased_devotion','unselected')
  if c==REWARD and not unshielded:self.life[q]-=2
  self.emit('require_card',recipient,prop='in_play',value=1);self.observe(recipient,'damage',2 if unshielded else 0);self.done()
  if c==BOON:
   prevented=0 if k=='countered' else 2
   if k in ('route','replay'):
    self.shoot('second',victim='victim');self.observe('victim','damage',1);prevented=3;self.done()
   self.emit('cleanup');self.emit('refresh');self.observe('victim','damage',0);self.observe('victim','toughness',5+prevented);self.done()
  if c==REWARD and k=='finite_shield':self.shoot('second',victim='victim');self.observe('victim','damage',2);self.done()
 def comeuppance(self):
  p,q,k=self.owner,self.foe,self.mode
  if k=='short':self.denied();return
  self.source()
  if k=='expiry':self.next_turn(p)
  if k=='planeswalker':self.shoot(victim='walker');self.emit('assert_counter','walker',prop='loyalty',value=3);self.life[q]-=2;self.done();return
  if k=='creature_excluded':self.shoot(victim='victim');self.observe('victim','damage',2);self.done();return
  self.shoot(target=p)
  if k in ('countered','expiry','own_source'):self.life[p]-=2
  else:self.life[q]-=2
  self.done()
  if k in ('route','replay'):
   self.attacks();self.combat();self.move('attacker','graveyard');self.done();self.finish_combat()
 def run(self):
  self.open()
  if self.mode=='target_lost':
   if self.csvid==GLYPH:self.attacks(blocks=True)
   self.cast_paid('source',targets=('victim',),player_target=self.foe if self.csvid==REWARD else None)
   self.cast_paid('kill',response=True,targets=('victim',));self.settle(response=True)
   for r in ('source','kill','victim'):self.move(r,'graveyard')
   self.done()
   return
  method=self.fog if self.csvid in (WOOD,HEAVY) else self.glyph if self.csvid==GLYPH else self.comeuppance if self.csvid==COMEUPPANCE else self.creature_shield
  if self.mode=='replay':
   cut=len(self.steps);method();tail=deepcopy(self.steps[cut:]);blank=('','','',0,0,0,0,0)
   self.steps[cut:]=[('capture',*blank),*tail,('record_state',*blank),('ai_roundtrip',*blank),('restore',*blank),*deepcopy(tail),('assert_recorded_state',*blank)]
  else:method()

def Board(c,name,mode,owner,rows,oracle):
 if c in _PILOT_CONTROLS and f'{mode}_{owner}'==_PILOT_CONTROLS[c]:return _PilotBoard(c,name,mode,owner,rows,oracle)
 if c==HEAVY and mode=='attacked_player':mode='route'
 return MatrixBoard(c,name,mode,owner,rows,oracle)
def variants(s):return [CONTROLS[s['csvid']]]+[f'{k}_{p}' for k in MODES[s['csvid']] for p in (0,1) if not(s['csvid']==HEAVY and k=='route' and p==0)]
def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None;v=d.get('variants')
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or not isinstance(v,list) or not v or len(v)!=len(set(v)) or set(v)-set(variants(s)):raise ValueError('Exact explicit prevention matrix required')
 return dict(s,family=FAMILY)
