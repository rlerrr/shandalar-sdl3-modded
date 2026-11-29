"""Actual paid Graft entry and transfer controls; rider matrix follows calibration."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations
FAMILY='graft_counter_transfer_rider_composition';PREFIX='GraftCounterTransferRiderCompositionRecipe';SEED=9034
PROFILE=Path(__file__).parent/'data'/f'{FAMILY}_wave9_profiles.json'
AMOUNTS={8191:2,8281:3,8283:1,8316:5,8962:1}
CONTROLS={c:'paid_entry_transfer_0' for c in AMOUNTS}
GAPS={c:[
 'Pilot of the shared Graft entry and optional one-counter transfer clauses only; complete pinned Oracle retained. Whole-card coverage remains provisional until each independent activation, combat or land rider is qualified in the later matrix.',
 'Actual paid source cast or actual legal land play, then actual paid Grizzly Bears entry. Native source counters/PT, physical source/entrant zones, owner mana, one-counter movement and recipient3/3 are independent expectations. No counter, PT, token or effect setter.',
 'Only the actual Human0 optional source trigger is selected through choose_trigger_source; no invented dialog is queued. Opposing/AI optional choices, counter replacement, response priority, Humble/source lifecycle, repeated entries and replay remain unclaimed until calibrated.',
 'Cytoplast control gain/reversion, Basilisk delayed combat destruction, Hydropon attack/block restrictions and Llanowar green mana activation remain explicit pilot gaps; Simic Initiate death after its last counter transfers is observed now.'
 ] for c in CONTROLS}
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,printed_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),graft=AMOUNTS[c],control_model='paid_entry_and_real_graft_transfer')
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in CONTROLS or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact normal whole Graft source required')
 return parameters(o,c)
def variants(s):return [CONTROLS[s['csvid']]]
def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or d.get('variants')!=variants(s):raise ValueError('Exact explicit Graft control required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for role in ('sources','witnesses'):
  for n,p in profiles()[role].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned '+n)
class Board(Ledger):
 def build(self):
  self.add('entrant','Grizzly Bears',0,'hand')
  self.add('old_creature','Hill Giant',0,'battlefield')
  for p,n in ((0,'Island'),(1,'Mountain')):self.add(f'deck{p}',n,p,'library')
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
 def cost(self,r):return list(ZERO) if not self.oracle[self.objects[r]['name']]['mana_cost'] else super().cost(r)
 def source_stats(self,n):
  self.observe('source','plus1_counters',n)
  if self.csvid!=8962:
   self.observe('source','power',n);self.observe('source','toughness',n)
 def run(self):
  c=self.csvid;n=AMOUNTS[c]
  self.emit('turn',player=0);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if c==8962:self.emit('play_land',ref='source',value=1);self.emit('refresh')
  else:self.cast_paid('source');self.settle()
  self.move('source','battlefield');self.tapped['source']=int(c==8962)
  self.emit('bind_permanent',ref='source',player=0,value=c,index=-1);self.observe('source','in_play',1);self.observe('source','tapped',int(c==8962));self.source_stats(n)
  self.observe('old_creature','plus1_counters',0);self.done()
  self.cast_paid('entrant');self.emit('choose_trigger_source',ref='source',player=0);self.settle()
  self.move('entrant','battlefield');self.tapped['entrant']=0
  self.emit('bind_permanent',ref='entrant',player=0,value=self.rows['Grizzly Bears']['csvid'],index=-1)
  self.observe('entrant','plus1_counters',1);self.observe('entrant','power',3);self.observe('entrant','toughness',3)
  if c==8283:self.move('source','graveyard')
  else:self.source_stats(n-1);self.observe('source','in_play',1)
  self.observe('old_creature','plus1_counters',0);self.done()
def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  k,p=v.rsplit('_',1);b=Board(c,name,k,int(p),rows,oracle);b.run()
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=[d['oracle_text'].splitlines()[0]],untested_components=GAPS[c])))
 return out

_PilotBoard=Board
RIDERS={8191:'steal_and_release',8281:'combat_destruction',8316:'combat_restrictions',8962:'green_mana'}
def variants(s):return [CONTROLS[s['csvid']]]+([RIDERS[s['csvid']]+'_0'] if s['csvid'] in RIDERS else [])
class RiderBoard(_PilotBoard):
 def build(self):
  c=self.csvid
  if c!=8962:self.add('entrant','Grizzly Bears',1 if c==8191 else 0,'hand')
  if c==8191:self.add('untap','Twiddle',0,'hand');self.add('bounce','Unsummon',0,'hand')
  if c==8281:self.add('blocker','Wall of Stone',1,'battlefield')
  if c==8316:self.add('enemy','Hill Giant',1,'battlefield');self.add('foil','Wall of Stone',0,'battlefield')
  for p,ns in ((0,('Island','Plains')),(1,('Forest','Mountain'))):
   for i,n in enumerate(ns):self.add('deck'+str(p)+'_'+str(i),n,p,'library')
 def turn_forward(self,p):
  self.emit('advance_turn');self.current=p;self.emit('untap_step',player=p)
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==p:self.tapped[r]=0
  self.emit('turn',player=p)
 def activate_paid(self,ref,fee,target=None):
  self.fund(0,fee)
  if target:self.emit('choose_target',ref=target,player=0)
  self.emit('activate',ref=ref,value=1);self.stack=1;self.wallet[0]=list(ZERO);self.emit('assert_stack',value=1);self.mana('assert_mana',0)
  self.settle()
 def run(self):
  c=self.csvid;n=AMOUNTS[c];self.emit('turn',player=0);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if c==8962:self.emit('play_land',ref='source',value=1);self.emit('refresh')
  else:self.cast_paid('source');self.settle()
  self.move('source','battlefield');self.tapped['source']=int(c==8962);self.emit('bind_permanent',ref='source',player=0,value=c,index=-1);self.observe('source','tapped',int(c==8962));self.source_stats(n);self.done()
  if c==8962:
   self.emit('activate',ref='source',value=0);self.mana('assert_mana',0);self.turn_forward(1);self.turn_forward(0);self.observe('source','tapped',0)
   self.emit('activate',ref='source',value=1);self.tapped['source']=1;self.wallet[0]=[0,0,0,1,0,0];self.emit('assert_stack',value=0);self.observe('source','tapped',1);self.observe('source','plus1_counters',1);self.done()
   self.fund(0,ZERO);self.wallet[0]=list(ZERO);self.done();return
  if c==8191:self.turn_forward(1)
  self.cast_paid('entrant');self.emit('choose_trigger_source',ref='source',player=0);self.settle();self.move('entrant','battlefield');self.tapped['entrant']=0
  self.emit('bind_permanent',ref='entrant',player=self.objects['entrant']['player'],value=self.rows['Grizzly Bears']['csvid'],index=-1);self.observe('entrant','plus1_counters',1);self.observe('entrant','power',3);self.observe('entrant','toughness',3);self.source_stats(n-1);self.done()
  if c==8191:self.turn_forward(0)
  else:self.turn_forward(1);self.turn_forward(0)
  self.observe('source','sick',0);self.observe('source','tapped',0)
  if c==8191:
   self.activate_paid('source',[0,0,1,0,0,0],'entrant');self.tapped['source']=1;self.observe('source','tapped',1);self.objects['entrant']['player']=0
   self.emit('bind_permanent',ref='entrant',player=0,value=self.rows['Grizzly Bears']['csvid'],index=-1);self.observe('entrant','in_play',1);self.observe('entrant','plus1_counters',1);self.done()
   self.cast_paid('untap',targets=('source',));self.emit('choose_dialog',player=0,value=1);self.settle();self.move('untap','graveyard');self.tapped['source']=0;self.observe('source','tapped',0)
   self.emit('bind_permanent',ref='entrant',player=0,value=self.rows['Grizzly Bears']['csvid'],index=-1);self.done()
   self.cast_paid('bounce',targets=('source',));self.settle();self.move('bounce','graveyard');self.move('source','hand');self.objects['entrant']['player']=1
   self.emit('bind_permanent',ref='entrant',player=1,value=self.rows['Grizzly Bears']['csvid'],index=-1);self.observe('entrant','plus1_counters',1);self.observe('entrant','power',3);self.observe('entrant','toughness',3);self.done();return
  if c==8281:self.activate_paid('source',[1,0,0,1,0,0],'entrant')
  self.emit('begin_attackers')
  if c==8316:self.emit('attack',ref='source',value=0);self.emit('require_card',ref='source',prop='attacking',value=0)
  self.emit('attack',ref='entrant',value=1);self.tapped['entrant']=1;self.emit('finish_attackers');self.emit('begin_blockers')
  if c==8281:self.emit('block',ref='blocker',other='entrant',value=1)
  self.emit('advance_combat');self.emit('require_card',ref='entrant',prop='blocked',value=int(c==8281));self.emit('combat_damage');self.emit('resolve');self.emit('refresh')
  if c==8281:
   self.emit('require_card',ref='blocker',prop='in_play',value=1);self.observe('blocker','damage',3);self.observe('entrant','damage',0);self.emit('end_combat_step',value=0);self.emit('resolve');self.emit('refresh');self.move('blocker','graveyard');self.done();return
  self.life[1]-=3;self.emit('end_combat');self.done();self.turn_forward(1)
  self.emit('begin_attackers');self.emit('attack',ref='enemy',value=1);self.tapped['enemy']=1;self.emit('finish_attackers');self.emit('begin_blockers')
  self.emit('block',ref='source',other='enemy',value=0);self.emit('block',ref='foil',other='enemy',value=1);self.emit('advance_combat');self.observe('source','blocking_count',0);self.emit('require_card',ref='enemy',prop='blocked',value=1)
  self.emit('combat_damage');self.emit('resolve');self.emit('refresh');self.observe('foil','damage',3);self.observe('enemy','damage',0);self.emit('end_combat');self.done()
def Board(c,name,mode,owner,rows,oracle):return (RiderBoard if mode==RIDERS.get(c) else _PilotBoard)(c,name,mode,owner,rows,oracle)

from copy import deepcopy
_CalibratedBoard=Board
_calibrated_variants=variants
SHARED=('decline','noncreature','exhaustion','source_bounced_before_entry','replay_transfer','cleanup_keeps_counters')
MATRIX={c:SHARED+(('land_limit',) if c==8962 else ('unfunded','short_color','countered_source')+(('short_generic',) if c!=8283 else ())) for c in CONTROLS}
ABILITY={8191:('target_contract','ability_short','fresh_tap'),8281:('target_contract','ability_short','noncombat','grant_expiry','source_left_grant_stays')}
def variants(s):
 c=s['csvid'];return _calibrated_variants(s)+[m+'_0' for m in MATRIX[c]+ABILITY.get(c,())]
MATRIX_GAPS=[
 'Printed Graft amounts, real optional acceptance/decline, repeated entries and exhaustion, counter persistence, source lifecycle, actual costs/counters, land-play limit, replay and independent printed riders use real native actions. The previous nine calibrated cases remain BODY/FULL exact.',
 'Repeated Bears share public all-matching counter/PT receipts. A distinct Hill Giant enters after exhaustion, avoiding guessed duplicate ordinals. Source death after losing its last counter is tracked without reading a dead slot.',
 'Source-target probe snapshots the actual GAA callback and restores it. Exact counterless rejection and countered self eligibility are followed by an actual valid self activation; no generic target getter or availability-only rule claim.',
 'Human0 optional Graft uses exact source-trigger intent; omission uses the documented default priority pass. Noncreature entry observes retained counters, not absence of an invisible optional menu. Arbitrary AI optional strategies, counter replacement layers, multiplayer and independent trigger ordering remain untested.',
 'Activation-parent spell responses remain held by the public pending-spell-only response gate. No fake activation proxy, counter/sickness/history setter, source-created legacy or synthetic damage packet is emitted.'
]
class SharedBoard(RiderBoard):
 def cost(self,r):return list(ZERO) if self.oracle[self.objects[r]['name']]['mana_cost']=='{0}' else super().cost(r)
 def build(self):
  c,k=self.csvid,self.mode;self.add('old_creature','Squire',0,'battlefield')
  if k=='exhaustion':
   for i in range(AMOUNTS[c]):self.add('entrant'+str(i),'Grizzly Bears',0,'hand')
   self.add('later','Hill Giant',0,'hand')
  else:self.add('entrant','Spellbook' if k=='noncreature' else 'Grizzly Bears',0,'hand')
  if k=='source_bounced_before_entry':self.add('answer','Boomerang',0,'hand')
  if k=='countered_source':self.add('answer','Counterspell',1,'hand')
  if k=='land_limit':self.add('earlier','Forest',0,'hand')
  for p,ns in ((0,('Island','Plains')),(1,('Forest','Mountain'))):
   for i,n in enumerate(ns):self.add('deck'+str(p)+'_'+str(i),n,p,'library')
 def enter_source(self):
  if self.csvid==8962:self.emit('play_land',ref='source',value=1);self.emit('refresh')
  else:self.cast_paid('source');self.settle()
  self.move('source','battlefield');self.tapped['source']=int(self.csvid==8962);self.emit('bind_permanent',ref='source',player=0,value=self.csvid,index=-1)
  self.observe('source','in_play',1);self.observe('source','tapped',int(self.csvid==8962));self.source_stats(AMOUNTS[self.csvid]);self.observe('old_creature','plus1_counters',0);self.done()
 def entrant(self,r,accept):
  self.cast_paid(r)
  if accept:self.emit('choose_trigger_source',ref='source',player=0)
  self.settle();self.move(r,'battlefield');self.tapped[r]=0
 def shared_scene(self):
  c,k=self.csvid,self.mode;n=AMOUNTS[c]
  if k=='land_limit':
   self.emit('play_land',ref='earlier',value=1);self.emit('refresh');self.move('earlier','battlefield');self.tapped['earlier']=0
   self.emit('play_land',ref='source',value=0);self.emit('require_card',ref='source',prop='in_hand',value=1);self.done();return
  if k in ('unfunded','short_color','short_generic'):
   fee=list(ZERO) if k=='unfunded' else self.cost('source')
   if k!='unfunded':fee[0 if k=='short_generic' else next(i for i in range(1,6) if fee[i])]-=1
   self.fund(0,fee);self.wallet[0]=fee;self.emit('cast',ref='source',value=0);self.emit('require_card',ref='source',prop='in_hand',value=1);self.done();return
  if k=='countered_source':
   self.cast_paid('source');self.cast_paid('answer',response=True);self.settle(response=True);self.move('source','graveyard');self.move('answer','graveyard');self.done();return
  self.enter_source()
  if k=='source_bounced_before_entry':
   self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard');self.move('source','hand')
   self.entrant('entrant',False);self.emit('bind_permanent',ref='entrant',player=0,value=self.rows['Grizzly Bears']['csvid'],index=-1);self.observe('entrant','plus1_counters',0);self.observe('entrant','power',2);self.observe('entrant','toughness',2);self.done();return
  if k=='exhaustion':
   for i in range(n):
    self.entrant('entrant'+str(i),True)
    for prop,value in (('plus1_counters',1),('power',3),('toughness',3)):self.emit('assert_matching_permanents',player=0,index=self.rows['Grizzly Bears']['csvid'],prop=prop,value=value)
    if i+1==n and c!=8962:self.move('source','graveyard')
    else:self.source_stats(n-i-1)
    self.done()
   self.entrant('later',False);self.emit('bind_permanent',ref='later',player=0,value=self.rows['Hill Giant']['csvid'],index=-1);self.observe('later','plus1_counters',0);self.observe('later','power',3);self.observe('later','toughness',3);self.done();return
  accept=k not in ('decline','noncreature');self.entrant('entrant',accept)
  self.emit('bind_permanent',ref='entrant',player=0,value=self.rows[self.objects['entrant']['name']]['csvid'],index=-1)
  self.observe('entrant','plus1_counters',int(accept))
  if k!='noncreature':self.observe('entrant','power',2+int(accept));self.observe('entrant','toughness',2+int(accept))
  if accept and c==8283:self.move('source','graveyard')
  else:self.source_stats(n-int(accept))
  self.observe('old_creature','plus1_counters',0);self.done()
  if k=='cleanup_keeps_counters':
   self.emit('cleanup');self.emit('resolve');self.emit('refresh');self.observe('entrant','plus1_counters',1);self.observe('entrant','power',3);self.observe('entrant','toughness',3)
   if c!=8283:self.source_stats(n-1)
   self.done()
 def run(self):
  self.emit('turn',player=0);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if self.mode=='replay_transfer':
   cut=len(self.steps);self.shared_scene();tail=deepcopy(self.steps[cut:]);blank=('','','',0,0,0,0,0)
   self.steps[cut:]=[('capture',*blank),*tail,('record_state',*blank),('ai_roundtrip',*blank),('restore',*blank),*deepcopy(tail),('assert_recorded_state',*blank)]
  else:self.shared_scene()

class AbilityBoard(SharedBoard):
 def build(self):
  self.add('old_creature','Squire',0,'battlefield');self.add('entrant','Grizzly Bears',0,'hand')
  if self.mode in ('noncombat','grant_expiry','source_left_grant_stays'):self.add('blocker','Wall of Stone',1,'battlefield')
  if self.mode=='noncombat':self.add('fire',"Soul's Fire",0,'hand')
  if self.mode=='source_left_grant_stays':self.add('bounce','Unsummon',0,'hand')
  for p,ns in ((0,('Island','Plains')),(1,('Forest','Mountain'))):
   for i,n in enumerate(ns):self.add('deck'+str(p)+'_'+str(i),n,p,'library')
 def run(self):
  c,k=self.csvid,self.mode;self.emit('turn',player=0);self.fund(0,ZERO);self.fund(1,ZERO);self.done();self.enter_source()
  fee=[0,0,1,0,0,0] if c==8191 else [1,0,0,1,0,0]
  if k=='fresh_tap':
   self.observe('source','sick',1);self.fund(0,fee);self.wallet[0]=list(fee)
   self.emit('choose_target_if_offered',ref='source',prop='Select target creature with a +1/+1 counter.',player=0,value=c);self.emit('seal_conditional_choice')
   self.emit('activate',ref='source',value=0);self.emit('finish_conditional_choice',value=-1);self.emit('require_card',ref='source',prop='tapped',value=0);self.mana('assert_mana',0,fee);self.done();return
  accept=k not in ('target_contract','ability_short');self.entrant('entrant',accept)
  self.emit('bind_permanent',ref='entrant',player=0,value=self.rows['Grizzly Bears']['csvid'],index=-1);self.observe('entrant','plus1_counters',int(accept));self.observe('entrant','power',2+int(accept));self.observe('entrant','toughness',2+int(accept));self.source_stats(AMOUNTS[c]-int(accept));self.done()
  self.turn_forward(1);self.turn_forward(0);self.observe('source','sick',0)
  if k=='ability_short':
   short=[0,0,0,0,0,0] if c==8191 else [1,0,0,0,0,0];self.fund(0,short);self.wallet[0]=short
   self.emit('activate',ref='source',value=0);self.emit('require_card',ref='source',prop='tapped',value=0);self.emit('assert_stack',value=0);self.mana('assert_mana',0,short);self.done();return
  if k=='target_contract':
   self.fund(0,fee);self.wallet[0]=list(fee)
   self.emit('probe_activation_target',ref='source',other='entrant',index=-1,value=0);self.emit('probe_activation_target',ref='source',other='source',index=-1,value=1);self.mana('assert_mana',0,fee)
   self.activate_paid('source',fee,'source');self.tapped['source']=int(c==8191);self.observe('source','tapped',int(c==8191));self.source_stats(AMOUNTS[c]);self.observe('entrant','plus1_counters',0);self.done();return
  self.activate_paid('source',fee,'entrant');self.observe('source','tapped',0);self.done()
  if k=='grant_expiry':self.turn_forward(1);self.turn_forward(0)
  if k=='source_left_grant_stays':
   self.cast_paid('bounce',targets=('source',));self.settle();self.move('bounce','graveyard');self.move('source','hand');self.done()
  if k=='noncombat':
   self.cast_paid('fire',targets=('entrant','blocker'));self.settle();self.move('fire','graveyard');self.emit('require_card',ref='blocker',prop='in_play',value=1);self.observe('blocker','damage',3);self.done()
  self.emit('begin_attackers')
  if k!='noncombat':self.emit('attack',ref='entrant',value=1);self.tapped['entrant']=1
  self.emit('finish_attackers');self.emit('begin_blockers')
  if k!='noncombat':self.emit('block',ref='blocker',other='entrant',value=1)
  self.emit('advance_combat');self.emit('combat_damage');self.emit('resolve');self.emit('refresh');self.emit('require_card',ref='blocker',prop='in_play',value=1);self.observe('blocker','damage',3);self.emit('end_combat_step',value=0);self.emit('resolve');self.emit('refresh')
  if k=='source_left_grant_stays':self.move('blocker','graveyard')
  else:self.emit('require_card',ref='blocker',prop='in_play',value=1);self.observe('blocker','damage',3)
  self.done()
def Board(c,name,mode,owner,rows,oracle):
 cls=SharedBoard if mode in MATRIX[c] else AbilityBoard if mode in ABILITY.get(c,()) else _CalibratedBoard
 return cls(c,name,mode,owner,rows,oracle)
_prior_operations=operations
def operations(raw):
 for x in raw:
  if x[0]=='choose_target_if_offered':yield dict(op=x[0],ref=x[1],player=x[4],prompt=x[3],value=x[5])
  elif x[0]=='seal_conditional_choice':yield dict(op=x[0])
  elif x[0]=='finish_conditional_choice':yield dict(op=x[0],value=x[5])
  elif x[0]=='probe_activation_target':yield dict(op=x[0],ref=x[1],other=x[2],index=x[7],value=x[5])
  else:yield from _prior_operations([x])
_prior_expand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_prior_expand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if row['_recipe']['variant'] not in _calibrated_variants({'csvid':c}):row['_recipe']['covered_clauses']=d['oracle_text'].splitlines();row['_recipe']['untested_components']=MATRIX_GAPS
 return out
