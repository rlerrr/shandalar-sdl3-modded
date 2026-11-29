"""Real suspended-card and permanent time-counter costs with paid temporary pumps."""
from functools import lru_cache
from pathlib import Path
import json
from recipes import step
from counter_condition_recurrence_recipes import exact
from activated_pump_discard_counter_costs_recipes import PilotBoard as RiftPaidBoard
FAMILY='activated_pump_suspended_resource'
PROFILE=Path(__file__).with_name('data')/'activated_pump_suspended_resource_wave9_profiles.json'
PREFIX='ActivatedPumpDiscardCounterCostsRecipe_9002'
WITNESSES=frozenset(('Chronozoa','Durkwood Baloth'))
MODES=('suspended_cost','suspended_repeat','suspended_replay','suspended_combat','suspended_wrong_owner','permanent_cost')
CONTROLS=tuple((mode,seat) for mode in ('suspended_cost','suspended_replay','suspended_wrong_owner','permanent_cost') for seat in (0,1))
GAPS=['simultaneous suspended cards with identical generic effect CSVID903 are not uniquely bindable',
      'counter-removal cancellation and independent activation counterspells']

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(record,csvid):
 if csvid!=9002 or record.get('layout')!='normal' or record.get('card_faces') or record.get('selected_face'):
  raise ValueError('whole normal Rift Elemental required')
 return dict(csvid=csvid,printed_cost=record['mana_cost'])
def variants(shape):return [f'{mode}_{seat}' for mode in MODES for seat in (0,1)]
def validate_variants(shape,chosen):
 if type(chosen) is not list or not chosen or any(type(v) is not str for v in chosen) or len(set(chosen))!=len(chosen) or set(chosen)-set(variants(shape)):
  raise ValueError('exact distinct calibrated Rift variants required')
def spec(declaration,record):
 pin=profiles()['sources'].get(record.get('name'))
 if not pin or not exact(pin['oracle'],record):raise ValueError('complete pinned Rift source required')
 shape=classify(record,pin['registry']['csvid'])
 if declaration.get('family')!=FAMILY or type(declaration.get('version')) is not int or declaration['version']!=2 or not exact(declaration.get('params'),shape) or declaration.get('oracle_text')!=record['oracle_text']:
  raise ValueError('exact typed suspended-resource declaration required')
 validate_variants(shape,declaration.get('variants'));return dict(shape,family=FAMILY)
def validate_witnesses(oracle,rows):
 p=profiles()
 if set(p)!=set(('sources','witnesses')) or set(p['sources'])!={'Rift Elemental'} or set(p['witnesses'])!=WITNESSES:
  raise ValueError('complete calibrated Rift primary/witness set required')
 for name,pin in (p['sources']|p['witnesses']).items():
  if not exact(pin['oracle'],oracle.get(name)) or not exact(pin['registry'],rows.get(name)) or rows[name].get('kind')!='card' or rows[name].get('handler') in ('card_dummy',None,'NULL','0') or oracle[name].get('layout')!='normal':
   raise ValueError('Oracle/registry changed: '+name)
def expand(name,csvid,declaration,shape,chosen,rows,oracle):
 validate_witnesses(oracle,rows);validate_variants(shape,chosen)
 if csvid!=9002 or shape['csvid']!=csvid or name!='Rift Elemental':raise ValueError('exact Rift identity required')
 out=[]
 for variant in chosen:
  mode,seat=variant.rsplit('_',1);b=Board(rows[name],int(seat),mode,rows,oracle);b.run()
  out.append(dict(name=f'{PREFIX}_{variant}',card=name,fixture='empty_main',seed=9004,setup=b.setup,steps=b.steps,
   _recipe=dict(family=FAMILY,version=2,variant=variant,params=declaration['params'],oracle_text=declaration['oracle_text'],untested_components=list(GAPS))))
 return out
class Board(RiftPaidBoard):
 def emit(self,op,ref='',other='',prop='',*,player=0,value=0,zone=0,index=0,color=0):
  if op=='bind_internal_effect':
   self.steps.append(step(op,ref=ref,player=player,value=value));return
  super().emit(op,ref,other,prop,player=player,value=value,zone=zone,index=index,color=color)
 def witnesses(self):
  self.add('suspended','Durkwood Baloth',self.foe if self.mode=='suspended_wrong_owner' else self.owner,'hand')
  if self.mode=='permanent_cost':self.add('permanent','Chronozoa',self.owner,'hand')

 def suspend(self):
  actor=self.objects['suspended']['player']
  if self.active!=actor:self.go(actor)
  self.pool(actor,[0,0,0,1,0,0],fund=True)
  # Source-pinned actual legacy production: human autochooses the only affordable
  # option; AI has the real two-row menu and chooses Suspend (row index1).
  if actor==1:self.emit('choose_dialog',player=actor,value=1)
  self.emit('cast','suspended',value=0);self.choices();self.pool(actor)
  self.emit('assert_stack');self.move('suspended','exile')
  self.emit('bind_internal_effect','suspend_effect',player=actor,value=903)
  self.count('suspend_effect',5,'time')
  self.receipt()
  if actor!=self.owner:self.go(self.owner)

 def spend(self,*,ref='suspend_effect',before=5,pump_before=0):
  self.pool(self.owner,[1,0,0,0,1,0],fund=True)
  self.emit('can_activate','source',value=1)
  self.emit('choose_target',ref,player=self.owner);self.emit('activate','source',value=1);self.choices()
  self.pool(self.owner);self.emit('assert_stack',value=1)
  self.count(ref,before-1,'time')
  # The cost has been paid but the activated pump is still on the real stack.
  self.observe('source','power',1+pump_before);self.observe('source','toughness',1)
  self.emit('assert_zone_multiplicity',player=self.objects['suspended']['player'],zone=4,index=self.rows['Durkwood Baloth']['csvid'],value=1)
  self.settle();self.observe('source','power',3+pump_before);self.observe('source','toughness',1)
  self.count(ref,before-1,'time');self.receipt()

 def run(self):
  self.emit('turn',player=self.owner);self.emit('present_ai_dialogs',value=1)
  for seat in (0,1):self.pool(seat,fund=True)
  self.receipt();self.cast('source','battlefield');self.stats('source')
  if self.mode=='suspended_combat':self.go(self.foe);self.go(self.owner)
  self.suspend()
  if self.mode=='suspended_wrong_owner':
   fee=[1,0,0,0,1,0];self.pool(self.owner,fee,fund=True)
   self.emit('record_state');self.emit('can_activate','source',value=0)
   self.count('suspend_effect',5,'time');self.stats('source')
   self.receipt(mana=[fee if seat==self.owner else [0]*6 for seat in (0,1)])
   self.emit('assert_recorded_state');return
  if self.mode=='permanent_cost':
   self.cast('permanent','battlefield');self.count('permanent',3,'time');self.stats('permanent')
   self.spend(ref='permanent',before=3);self.count('suspend_effect',5,'time')
  elif self.mode=='suspended_replay':self.replay(lambda:self.spend())
  else:
   self.spend()
   if self.mode=='suspended_repeat':self.spend(before=4,pump_before=2)
  if self.mode=='suspended_combat':self.attack_hit(3)
  self.emit('cleanup');self.emit('refresh');self.stats('source')
  self.count('suspend_effect',5 if self.mode=='permanent_cost' else 3 if self.mode=='suspended_repeat' else 4,'time')
  self.receipt()
