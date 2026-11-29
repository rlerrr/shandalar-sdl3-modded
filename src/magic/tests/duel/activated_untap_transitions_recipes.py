"""Paid untap transitions; costs, targets and mana siblings remain distinct."""
from copy import deepcopy
from functools import lru_cache
import json
from pathlib import Path
from recipes import step, cost_from_oracle
from library_search_recipes import wave6_exact as exact
from upkeep_mandatory_payments_recipes import PaidBoard, ZERO, ZONES
from upkeep_damage_and_life_recipes import operations as base_operations

FAMILY='activated_untap_transitions'; PREFIX='ActivatedUntapTransitionsRecipe'; SEED=9006
PROFILE=Path(__file__).parent/'data'/f'{FAMILY}_wave9_profiles.json'
ELDER,DRUID,CRAB,TEMPLE,CLOCK,CARRIAGE=3697,9513,3807,5539,7028,2185
MODES={ELDER:('two_own','foreign','fresh_denied','one_land','untapped_targets','partial_removed','replay'),
 DRUID:('fresh_cost','tapped_cost','second_counter_death','mana_payment','offturn','replay'),
 CRAB:('tapped','fresh','already_untapped','wrong_color','offturn','replay'),
 TEMPLE:('mana','own','foreign','self_target','tapped_source','target_removed','replay'),
 CLOCK:('own','foreign','self_target','only_one','tapped_cost','foreign_cost','target_removed','replay'),
 CARRIAGE:('upkeep_pay','own_main_denied','opponent_upkeep_denied','natural_untap','self_cost','trample','replay')}
GAPS={c:['Multiplayer and control changes during a pending activation are untested.'] for c in MODES}
GAPS[ELDER]+=['Distinct target selection is exercised; a deliberate duplicate-target click is not queued into a selector that rejects it.']
GAPS[DRUID]+=['The mana sibling is exercised while paying for a real green spell, when both actors offer it. Raw AI nonpayment mana availability is a strategic policy and is not a rules-legality expectation.']
GAPS[CARRIAGE]+=['In the AI-only-source cell the native self-exclusion is recorded as raw AI availability policy. The Oracle permits sacrificing this creature; the actual human self-cost is exercised. No unoffered AI sacrifice is forced.']

def parameters(record,csvid):
 return dict(csvid=csvid,oracle_cost=record['mana_cost'],clauses=record['oracle_text'].splitlines(),
             model={ELDER:'two_distinct_lands',DRUID:'minus1_self_cost_and_green_mana',CRAB:'blue_self_untap',
                    TEMPLE:'one_generic_tap_land_and_colorless_mana',CLOCK:'two_own_untapped_artifact_cost',
                    CARRIAGE:'own_upkeep_sacrifice_no_natural_untap_trample'}[csvid])

class Board(PaidBoard):
 def __init__(self,c,name,mode,owner,rows,oracle):
  super().__init__(c,name,mode,owner,rows,oracle);self.wallet=[[0]*6,[0]*6];self.tapped={};self.counters=0;self.growth=0
  if c==ELDER:
   self.add('land_a','Forest',owner,'battlefield');self.tapped['land_a']=int(mode!='untapped_targets')
   if mode!='one_land':
    self.add('land_b','Island',self.foe if mode=='foreign' else owner,'battlefield');self.tapped['land_b']=int(mode!='untapped_targets')
  elif c==TEMPLE:
   self.add('land_a','Forest',self.foe if mode=='foreign' else owner,'battlefield');self.tapped['land_a']=1
  elif c==CLOCK:
   if mode!='only_one':
    self.add('cost','Darksteel Relic',self.foe if mode=='foreign_cost' else owner,'battlefield');self.tapped['cost']=int(mode=='tapped_cost')
   self.add('artifact','Sol Ring',self.foe if mode=='foreign' else owner,'battlefield');self.tapped['artifact']=1
  elif c==CARRIAGE:
   if mode!='self_cost':self.add('victim','Elvish Mystic',owner,'battlefield')
   self.add('foreign_creature','Wild Mongrel',self.foe,'battlefield')
   if mode=='trample':self.add('blocker','Elvish Mystic',self.foe,'battlefield')
  if (c in (DRUID,CRAB) and mode in ('tapped_cost','tapped','wrong_color','offturn','replay')) or c==CARRIAGE or (c==TEMPLE and mode=='tapped_source'):
   self.add('tap','Twiddle',owner,'hand')
  if mode in ('partial_removed','target_removed'):
   self.add('bounce','Boomerang',self.foe,'hand') if c!=CLOCK else self.add('remove','Disenchant',self.foe,'hand')
  if c==DRUID and mode=='mana_payment':self.add('growth','Giant Growth',owner,'hand')
  self.setup=[(r,p,z,i,(1 if self.tapped.get(r) else 8) if z==1 else s) for r,p,z,i,s in self.setup]

 def fund(self,p,pool):super().fund(p,pool);self.wallet[p]=list(pool)
 def state(self):
  self.receipts(self.wallet)
  for ref,t in self.tapped.items():
   if self.objects[ref]['zone']=='battlefield':self.observe(ref,'tapped',t)
  if self.objects['source']['zone']=='battlefield':
   self.observe('source','in_play',1)
   if 'Creature' in self.oracle[self.name]['type_line']:
    self.observe('source','power',int(self.oracle[self.name]['power'])+self.growth-self.counters)
    self.observe('source','toughness',int(self.oracle[self.name]['toughness'])+self.growth-self.counters)
   if self.csvid==DRUID:self.emit('assert_counter',ref='source',prop='minus1',value=self.counters)
 def age(self):
  # advance_turn runs the actual start gate/sickness; deliberately no untap
  # phase, so initially tapped target controls remain tapped.
  self.emit('advance_turn');self.emit('advance_turn');self.emit('turn',player=self.owner)
  self.observe('source','sick',0)
 def start(self):
  self.emit('turn',player=self.owner);self.fund(0,ZERO);self.fund(1,ZERO)
  if self.csvid==TEMPLE:self.emit('play_land',ref='source',value=1);self.resolve();self.move('source','battlefield')
  else:
   self.fund(self.owner,self.cost('source'));self.emit('cast',ref='source',value=1);self.wallet[self.owner]=[0]*6
   self.emit('assert_stack',value=1);self.mana('assert_mana',self.owner);self.resolve();self.move('source','battlefield')
  self.tapped['source']=0;self.state()
 def cast(self,ref,target,pending=False):
  p=self.objects[ref]['player'];self.fund(p,self.cost(ref));self.emit('choose_target',ref=target,player=p)
  self.emit('cast',ref=ref,value=1);self.wallet[p]=[0]*6;self.emit('assert_stack',value=2 if pending else 1);self.mana('assert_mana',p)
  if self.objects[ref]['name']=='Twiddle':self.emit('choose_dialog',player=p,value=0)
  self.resolve();self.move(ref,'graveyard')
 def tap_source(self):
  self.cast('tap','source');self.tapped['source']=1;self.observe('source','tapped',1);self.state()
 def intent(self,label,color=0):self.emit('choose_activation_mode',ref='source',player=self.owner,prop=label,value=1,color=color)
 def activate(self,*,targets=(),intent=None,counter=False,sacrifice=None):
  self.emit('require_can_activate',ref='source',value=1)
  if intent:self.intent(*intent)
  for ref in targets:self.emit('choose_target',ref=ref,player=self.owner)
  if sacrifice is not None and self.owner==0:self.emit('choose_target',ref=sacrifice,player=self.owner)
  self.emit('activate',ref='source',value=1)
  if intent:self.emit('require_activation_mode',value=1)
  if counter:
   self.counters+=1
   self.emit('refresh')
   if self.counters==2 and not self.growth:self.move('source','graveyard')
  if sacrifice is not None:self.move(sacrifice,'graveyard')
  self.emit('assert_stack',value=1)

 def elder(self):
  m=self.mode
  if m not in ('fresh_denied',):self.age()
  if m in ('fresh_denied','one_land'):
   self.emit('require_can_activate',ref='source',value=0);self.state();return
  self.activate(targets=('land_a','land_b'));self.tapped['source']=1;self.state()
  if m=='partial_removed':
   self.cast('bounce','land_b',pending=True);self.move('land_b','hand');self.tapped['land_a']=0
  else:self.resolve();self.tapped['land_a']=self.tapped['land_b']=0
  self.state();self.emit('require_can_activate',ref='source',value=0)

 def druid(self):
  m,p=self.mode,self.owner
  if m=='mana_payment':
   self.age();self.fund(p,ZERO)
   if p==0:self.emit('choose_mana_source',ref='source')
   else:self.emit('choose_dialog',player=p,value=0) # Actual AI Add mana menu; AUTOCHOOSE_IF_1 is human-only.
   self.emit('choose_target',ref='source',player=p);self.emit('cast',ref='growth',value=1)
   self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.observe('source','tapped',1)
   self.resolve();self.move('growth','graveyard');self.growth=3;self.tapped['source']=1
  elif m in ('tapped_cost','offturn','replay'):self.tap_source()
  if m=='offturn':self.emit('advance_turn');self.emit('turn',player=self.foe)
  self.activate(intent=('Untap',3),counter=True);self.state();self.resolve();self.tapped['source']=0;self.state()
  if m=='second_counter_death':
   self.activate(intent=('Untap',3),counter=True);self.state();self.resolve();self.state()

 def crab(self):
  m,p=self.mode,self.owner
  if m in ('tapped','wrong_color','offturn','replay'):self.tap_source()
  if m=='wrong_color':
   self.fund(p,[0,1,0,0,0,0]);self.emit('require_can_activate',ref='source',value=0);self.state();return
  if m=='offturn':self.emit('advance_turn');self.emit('turn',player=self.foe)
  self.fund(p,[0,0,1,0,0,0]);self.activate();self.wallet[p]=[0]*6;self.state();self.resolve();self.tapped['source']=0;self.state()

 def temple(self):
  m,p=self.mode,self.owner
  if m=='mana':
   self.fund(p,ZERO);self.emit('require_can_activate',ref='source',value=1);self.emit('activate',ref='source',value=1)
   self.wallet[p][0]=1;self.tapped['source']=1;self.emit('assert_stack',value=0);self.resolve();self.state();return
  if m=='tapped_source':
   self.tap_source();self.fund(p,[1,0,0,0,0,0]);self.emit('require_can_activate',ref='source',value=0);self.state();return
  target='source' if m=='self_target' else 'land_a';self.fund(p,[1,0,0,0,0,0])
  self.activate(targets=(target,),intent=('Untap land',0));self.wallet[p]=[0]*6;self.tapped['source']=1;self.state()
  if m=='target_removed':self.cast('bounce',target,pending=True);self.move(target,'hand')
  else:self.resolve();self.tapped[target]=0
  self.state()

 def clock(self):
  m=self.mode
  if m in ('only_one','tapped_cost','foreign_cost'):
   self.emit('require_can_activate',ref='source',value=0);self.state();return
  target='source' if m=='self_target' else 'artifact'
  self.activate(targets=('source','cost',target));self.tapped['source']=self.tapped['cost']=1;self.state()
  if m=='target_removed':self.cast('remove',target,pending=True);self.move(target,'graveyard')
  else:self.resolve();self.tapped[target]=0
  self.state()

 def carriage(self):
  m,p=self.mode,self.owner;self.tap_source()
  if m=='own_main_denied':self.emit('require_can_activate',ref='source',value=0);self.state();return
  self.emit('advance_turn');self.emit('untap_step',player=self.foe)
  if m=='opponent_upkeep_denied':
   self.emit('upkeep_step',player=self.foe);self.resolve();self.emit('require_can_activate',ref='source',value=0);self.state();return
  self.emit('advance_turn');self.emit('untap_step',player=p);self.observe('source','tapped',1)
  if m=='natural_untap':self.state();return
  self.emit('upkeep_step',player=p);self.resolve()
  if m=='self_cost' and p==1:
   # Native AI GAA_NOT_ME_AS_TARGET policy, not Oracle self-cost legality.
   self.emit('require_can_activate',ref='source',value=0);self.state();return
  victim='source' if m=='self_cost' else 'victim'
  if p==1:
   # Real upkeep priority has already performed the sole legal AI sacrifice
   # and resolved the untap. Observe that action instead of activating again.
   self.move(victim,'graveyard');self.tapped['source']=0;self.state()
  else:
   self.activate(sacrifice=victim);self.state();self.resolve()
   if victim=='source':self.state();return
   self.tapped['source']=0;self.state()
  if m=='trample':
   self.emit('turn',player=p);self.emit('begin_attackers');self.emit('attack',ref='source',value=1)
   self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('block',ref='blocker',other='source',value=1)
   self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.emit('end_combat')
   self.move('blocker','graveyard');self.tapped['source']=1;self.life[self.foe]-=3;self.observe('source','damage',1);self.state()

 def run(self):
  self.start();cut=len(self.steps)
  {ELDER:self.elder,DRUID:self.druid,CRAB:self.crab,TEMPLE:self.temple,CLOCK:self.clock,CARRIAGE:self.carriage}[self.csvid]()
  if self.mode=='replay':
   tail=deepcopy(self.steps[cut:]);self.steps[cut:]=[('capture','','','',0,0,0,0,0)]+tail+[('record_state','','','',0,0,0,0,0),('ai_roundtrip','','','',0,0,0,0,0),('restore','','','',0,0,0,0,0)]+deepcopy(tail)+[('assert_recorded_state','','','',0,0,0,0,0)]

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(record,c):
 pin=profiles()['sources'].get((record or {}).get('name'))
 if c not in MODES or not pin or pin['registry']['csvid']!=c or not exact(pin['oracle'],record):raise ValueError('Whole pinned untap primary required')
 return parameters(record,c)
def variants(shape):return [f'{m}_{p}' for m in MODES[shape['csvid']] for p in (0,1)]
def spec(d,record):
 pin=profiles()['sources'].get((record or {}).get('name'))
 if not pin:raise ValueError('Pinned source required')
 shape=classify(record,pin['registry']['csvid']);v=d.get('variants')
 if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),shape) or d.get('oracle_text')!=record['oracle_text'] or not isinstance(v,list) or not v or any(type(x)is not str for x in v) or len(set(v))!=len(v) or set(v)-set(variants(shape)):raise ValueError('Exact declaration and explicit supported variants required')
 return dict(shape,family=FAMILY)
def validate_witnesses(oracle,rows):
 for role in ('sources','witnesses'):
  for n,p in profiles()[role].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))) or rows[n]['handler'] in (None,'0','NULL','card_dummy'):raise ValueError('Changed implemented pin '+n)
def operations(steps):
 for s in steps:
  op,r,o,prop,p,v,z,i,c=s
  if op=='play_land':yield step(op,ref=r,value=v)
  elif op=='choose_activation_mode':yield step(op,ref=r,player=p,mode_label=prop,fallback_color=c,allow_auto_nonmana=bool(v))
  elif op=='require_activation_mode':yield step(op,value=v)
  else:yield from base_operations([s])
def label(c,m,p):return f'{PREFIX}_{c}_{m}_{p}'
def expand(name,c,d,shape,selected,rows,oracle):
 validate_witnesses(oracle,rows);ids={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  m,p=v.rsplit('_',1);b=Board(c,name,m,int(p),rows,oracle);b.run()
  out.append(dict(name=label(c,m,int(p)),card=name,fixture='empty_main',seed=SEED,
   setup=[dict(name=ids[i],ref=r,player=p,zone=zones[z],**({'state':['tapped']} if s==1 else {'state':['untapped']} if s==8 else {})) for r,p,z,i,s in b.setup],
   steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines(),untested_components=GAPS[c])))
 return out

# Additive whole-record cohort. The calibrated six-card implementation and
# profile fields above remain byte-exact; only new identities reach this board.
PILOTS=set(MODES);PilotBoard=Board;pilot_parameters=parameters
CANDELABRA,SARDIA,PHYREXIAN,MAGUS,MONOLITH,CHOSEN,CANYON,EARTHCRAFT,LODGE,SYMBIOTE=480,485,1111,1282,1509,2322,2715,3128,6323,6605
SHAKU,MINAMO,PATRON,RAGWORM,IRONFOOT,ELIXIR,TINE,SOLITON,GRIMGRIN,ALCHEMIST,FOLLOWER,VIZIER,ALERT=7243,7304,7538,8284,8423,9288,10363,11365,11973,12373,13743,17062,19653
FOLLOWERS={
 CANDELABRA:('x_two','x_zero','foreign','partial_removed','tapped_denied','replay'),
 MAGUS:('x_two','x_zero','foreign','partial_removed','fresh_denied','replay'),
 SARDIA:('paid','short','wrong_turn','natural_untap','trample','replay'),
 PHYREXIAN:('paid','short_life','offturn','natural_untap','one_blocker','three_available','replay'),
 MONOLITH:('mana','paid','short','offturn','natural_untap','replay'),
 CHOSEN:('host_untap','host_once','host_reset','tap_white','tap_tapped','offturn_nonwhite','host_lost','replay'),
 CANYON:('mana','own','foreign','target_lost','expiry','replay'),
 EARTHCRAFT:('own','foreign_land','fresh_cost','tapped_cost','foreign_cost','nonbasic','replay'),
 LODGE:('mana','own','foreign_eligibility','target_lost','wrong_color','replay'),
 SYMBIOTE:('own','foreign_target','foreign_cost','once','reset','target_lost','replay'),
 SHAKU:('mana','paid','tapped_cost','foreign_cost','nonlegend','replay'),
 MINAMO:('mana','own','foreign','self_target','target_lost','replay'),
 PATRON:('scope','once','reset','fresh_denied','offering','offturn_offering','replay'),
 RAGWORM:('tapped','fresh','already_untapped','wrong_color','offturn','replay'),
 SOLITON:('tapped','fresh','already_untapped','wrong_color','offturn','replay'),
 IRONFOOT:('snow_paid','no_snow','floating_generic','natural_untap','offturn','replay'),
 ELIXIR:('own','foreign','short','fresh_mana','fresh_attack','removed_haste','target_lost','replay'),
 TINE:('own','foreign','self_denied','tapped_source','target_lost','replay'),
 FOLLOWER:('own','foreign','self_denied','fresh_denied','target_lost','replay'),
 VIZIER:('own','foreign','self_denied','fresh_denied','cycling','cycling_short','target_lost','replay'),
 GRIMGRIN:('paid','only_source','natural_untap','attack','no_enemy','replay'),
 ALCHEMIST:('self','partner','unpaired','short','partner_lost','replay'),
 ALERT:('own','foreign','short','wrong_color','defender_attack','foreign_defender','toughness_damage','replay')}
MODES.update(FOLLOWERS)
for c in FOLLOWERS:GAPS[c]=['Multiplayer and a response that changes control during a pending activation are untested.']
GAPS[PHYREXIAN]+=['The three-creature threshold is tested with real blocker declarations. Multi-blocker combat-damage assignment is not entered by that availability control.']
GAPS[PATRON]+=['Snake offering uses a real Sakura-Tribe Scout sacrificed for the exact colored cost difference, including offturn. Multiple potential offering victims and intervening cost-changing effects are untested.']
GAPS[ELIXIR]+=['Fresh own mana activation, opponent exclusion and fresh attack denial distinguish ability permission from actual Haste. A source removed after a beneficiary activation is not tested.']
GAPS[CHOSEN]+=['The actual mode menu precedes the selected untap target. Paid attachment to an owned creature is tested; a separate negative Aura cast-selection test for a foreign creature is unobserved. The generic can_target_creature utility does not observe that printed Aura restriction.']
GAPS[SYMBIOTE]+=['Return cost uses a real controlled Elf; a borrowed Elf with a different owner is not tested. The returned cost creature is never confused with the actual untap target.']

def parameters(record,c):
 if c in PILOTS:return pilot_parameters(record,c)
 return dict(csvid=c,oracle_cost=record['mana_cost'],clauses=record['oracle_text'].splitlines(),model={
  CANDELABRA:'x_tap_distinct_lands',MAGUS:'x_tap_distinct_lands',SARDIA:'upkeep_nine_self_trample',PHYREXIAN:'eight_life_self_minimum_three_blockers',
  MONOLITH:'four_self_and_three_colorless',CHOSEN:'white_host_and_independent_once_limits',CANYON:'griffin_untap_temporary_pump',EARTHCRAFT:'own_creature_cost_basic_land_target',
  LODGE:'green_tap_elf_target',SYMBIOTE:'return_own_elf_once_target_creature',SHAKU:'tap_own_ready_legend',MINAMO:'blue_tap_legend_target',
  PATRON:'snake_offering_global_forest_green_once',RAGWORM:'blue_self_untap',SOLITON:'blue_self_untap',IRONFOOT:'snow_and_generic_self',
  ELIXIR:'ability_haste_and_one_tap_target_creature',TINE:'tap_other_permanent',FOLLOWER:'tap_other_permanent',VIZIER:'tap_other_and_cycling_untap',
  GRIMGRIN:'sacrifice_other_counter_and_attack_destroy_counter',ALCHEMIST:'real_soulbond_both_untap',ALERT:'toughness_damage_defender_permission_and_target_untap'}[c])

class Board(PilotBoard):
 def __init__(self,*a):
  super().__init__(*a)
  if self.csvid in PILOTS:return
  c,m,p,q=self.csvid,self.mode,self.owner,self.foe
  self.plus=0;self.bonus={};self.host='host';self.fee=[0]*6
  def field(ref,name,seat=p,tapped=1):self.add(ref,name,seat,'battlefield');self.tapped[ref]=tapped
  def spell(ref,name,seat=p):self.add(ref,name,seat,'hand')
  if c in (CANDELABRA,MAGUS):
   field('land_a','Forest');field('land_b','Island',q if m=='foreign' else p)
   if m=='partial_removed' and 'bounce' not in self.objects:spell('bounce','Boomerang',q)
   if m=='tapped_denied':spell('tap','Twiddle')
  if c in (RAGWORM,SOLITON):
   if m in ('tapped','wrong_color','offturn','replay'):spell('tap','Twiddle')
  if c in (SARDIA,PHYREXIAN,MONOLITH,IRONFOOT,SHAKU):spell('tap','Twiddle')
  if c==SARDIA and m=='trample':field('blocker','Elvish Mystic',q,0)
  if c==PHYREXIAN:
   for i in range(3 if m=='three_available' else 1 if m=='one_blocker' else 0):field(f'blocker_{i}','Elvish Mystic',q,0)
  if c==CHOSEN:
   field('host','Wild Mongrel' if m in ('host_once','host_reset','offturn_nonwhite') else 'Dazzling Ramparts',p,0)
   field('target','Forest',q if m=='tap_white' else p)
   field('foreign_host','Elvish Mystic',q,0)
   if m in ('host_untap','host_once','host_reset','tap_tapped','replay'):spell('tap_host','Twiddle')
   if m=='host_lost':spell('bounce','Boomerang',q)
  if c in (CANYON,LODGE,MINAMO):
   if m!='mana':field('target',{CANYON:'Diving Griffin',LODGE:'Elvish Mystic',MINAMO:'Pendelhaven'}[c],q if m in ('foreign','foreign_eligibility') else p)
   if m=='target_lost':spell('bounce','Boomerang',q)
  if c==EARTHCRAFT:
   field('cost','Elvish Mystic',q if m=='foreign_cost' else p,int(m=='tapped_cost'))
   field('target','Volcanic Island' if m=='nonbasic' else 'Forest',q if m=='foreign_land' else p)
   if m=='fresh_cost':
    self.setup=[s for s in self.setup if s[0]!='cost'];del self.objects['cost'];self.tapped.pop('cost');spell('cost','Elvish Mystic')
  if c==SYMBIOTE:
   field('cost','Elvish Mystic',q if m=='foreign_cost' else p,0)
   field('target','Wild Mongrel',q if m=='foreign_target' else p)
   if m in ('once','reset'):field('second_cost','Wirewood Elf',p,0)
   if m=='target_lost':spell('bounce','Boomerang',q)
  if c==SHAKU and m!='mana':field('cost','Forest' if m=='nonlegend' else 'Pendelhaven',q if m=='foreign_cost' else p,int(m=='tapped_cost'))
  if c==PATRON:
   if m in ('offering','offturn_offering'):field('snake','Sakura-Tribe Scout',p,0)
   for seat in (p,q):
    for ref,name in (('forest','Forest'),('green','Wild Mongrel'),('nongreen','Furnace Whelp'),('nonforest','Island')):field(f'{ref}_{seat}',name,seat)
  if c==IRONFOOT:
   field('snow','Mountain' if m=='no_snow' else 'Snow-Covered Mountain',p,0)
   if m!='floating_generic':field('support','Forest',p,0)
  if c in (TINE,FOLLOWER,VIZIER,ELIXIR,ALERT):
   field('target','Wild Mongrel',q if m=='foreign' else p)
   if m=='target_lost':spell('bounce','Boomerang',q)
   if m=='tapped_source':spell('tap','Twiddle')
  if c==ELIXIR and m in ('fresh_mana','fresh_attack','removed_haste'):
   spell('fresh','Elvish Mystic');spell('foreign_fresh','Elvish Mystic',q)
   if m=='removed_haste':spell('remove','Disenchant',q)
  if c==VIZIER and m in ('cycling','cycling_short'):
   spell('return_source','Boomerang');self.add('drawn','Forest',p,'library')
  if c==GRIMGRIN:
   if m!='only_source':field('cost','Elvish Mystic',p,0)
   if m=='attack':field('enemy','Wild Mongrel',q,0)
  if c==ALCHEMIST and m!='unpaired':field('partner','Wild Mongrel')
  if c==ALCHEMIST and m=='partner_lost':spell('bounce','Boomerang',q)
  if c==ALCHEMIST and m in ('self','replay'):spell('tap','Twiddle')
  if c==ALERT and m in ('defender_attack','foreign_defender','toughness_damage'):
   field('wall','Dazzling Ramparts',q if m=='foreign_defender' else p,0)
  self.setup=[(r,p,z,i,1 if self.tapped.get(r) else 8 if z==1 else s) for r,p,z,i,s in self.setup]

 def state(self):
  super().state()
  if self.csvid in PILOTS:return
  if self.csvid==GRIMGRIN and self.objects['source']['zone']=='battlefield':self.emit('assert_counter',ref='source',prop='plus1',value=self.plus)
  for ref,(power,toughness) in self.bonus.items():
   if self.objects[ref]['zone']=='battlefield':self.observe(ref,'power',power);self.observe(ref,'toughness',toughness)

 def start(self):
  if self.csvid in PILOTS:return super().start()
  c,m,p=self.csvid,self.mode,self.owner
  if c not in (CHOSEN,ALCHEMIST,PATRON,CANYON,LODGE,MINAMO,GRIMGRIN):super().start()
  else:
   self.emit('turn',player=self.foe if m=='offturn_offering' else p);self.fund(0,ZERO);self.fund(1,ZERO)
   if c in (CANYON,LODGE,MINAMO):self.emit('play_land',ref='source',value=1);self.resolve();self.move('source','battlefield')
   else:
    fee=[6,0,0,1,0,0] if c==PATRON and m in ('offering','offturn_offering') else self.cost('source');self.fund(p,fee)
    if c==CHOSEN:self.emit('choose_target',ref='host',player=p)
    if c==PATRON and m in ('offering','offturn_offering'):
     self.emit('choose_dialog',player=p,value=0) # Actual offered Pay a Snake offering menu.
     if p==0:self.emit('choose_target',ref='snake',player=p)
    self.emit('cast',ref='source',value=1);self.wallet[p]=[0]*6;self.emit('assert_stack',value=1);self.mana('assert_mana',p)
    if c==ALCHEMIST and 'partner' in self.objects:
     if p==0:self.emit('choose_trigger',ref='source',player=p)
     self.emit('choose_target',ref='partner',player=p)
    self.resolve();self.move('source','battlefield')
    if c==PATRON and m in ('offering','offturn_offering'):self.move('snake','graveyard')
   self.tapped['source']=int(c==GRIMGRIN);self.state()
  if c==GRIMGRIN:self.tapped['source']=1;self.observe('source','tapped',1)

 def paid(self,fee=ZERO,*,targets=(),intent=None,tap=False,dialog=None,x=None,cost=None,life=0,cost_tap=False,return_cost=False):
  p=self.owner;self.fund(p,fee);self.emit('require_can_activate',ref='source',value=1)
  if intent:self.intent(*intent)
  if dialog is not None:self.emit('choose_dialog',player=p,value=dialog)
  if x is not None:self.emit('choose_x',player=p,value=x)
  if cost:self.emit('choose_target',ref=cost,player=p)
  for ref in targets:self.emit('choose_target',ref=ref,player=p)
  self.emit('activate',ref='source',value=1)
  if intent:self.emit('require_activation_mode',value=1)
  self.wallet[p]=[0]*6
  if life:self.life[p]-=life
  if tap:self.tapped['source']=1
  if cost_tap:self.tapped[cost]=1
  if return_cost:self.move(cost,'hand')
  self.emit('assert_stack',value=1);self.state()
 def target_done(self,ref,lost=False):
  if lost:self.cast('bounce',ref,pending=True);self.move(ref,'hand')
  else:self.resolve();self.tapped[ref]=0
  self.state()
 def simple_target(self):
  c,m,p=self.csvid,self.mode,self.owner
  if c in (FOLLOWER,VIZIER) and m!='fresh_denied':self.age()
  if m in ('self_denied','foreign_eligibility'):
   if c==LODGE:self.fund(p,[0,0,0,1,0,0])
   self.emit('probe_activation_target',ref='source',other='target' if m=='foreign_eligibility' else 'source',index=1 if c==LODGE else -1,value=int(m=='foreign_eligibility'));self.state();return
  if m=='fresh_denied':self.emit('require_can_activate',ref='source',value=0);self.state();return
  if m=='tapped_source':self.tap_source();self.emit('require_can_activate',ref='source',value=0);self.state();return
  if c==EARTHCRAFT:
   if m=='fresh_cost':self.cast_plain('cost')
   if m in ('tapped_cost','foreign_cost','nonbasic'):self.emit('require_can_activate',ref='source',value=0);self.state();return
   self.paid(targets=('target',),cost='cost',cost_tap=True);self.tapped['cost']=1;self.state();self.target_done('target');return
  fee={ELIXIR:[1,0,0,0,0,0],ALERT:[2,0,1,0,0,1],LODGE:[0,0,0,1,0,0],MINAMO:[0,0,1,0,0,0]}.get(c,ZERO)
  if m in ('short','wrong_color'):
   pool=list(fee)
   if m=='short':pool[0]-=1
   else:pool=[sum(fee),0,0,0,0,0]
   self.fund(p,pool);self.emit('require_can_activate',ref='source',value=0 if c not in (LODGE,MINAMO) else 1);self.state();return
  if c in (CANYON,LODGE,MINAMO) and m=='mana':
   self.fund(p,ZERO);self.emit('require_can_activate',ref='source',value=1);self.emit('activate',ref='source',value=1)
   self.wallet[p][2 if c==MINAMO else 0]+=1;self.tapped['source']=1;self.emit('assert_stack',value=0);self.resolve();self.state();return
  target='source' if m=='self_target' else 'target'
  intent={CANYON:('+1/+1 & untap target Griffin',0),LODGE:('Untap target Elf',0),MINAMO:('Untap target Legend',2)}.get(c)
  self.paid(fee,targets=(target,),intent=intent,tap=c!=ALERT)
  self.target_done(target,m=='target_lost')
  if c==CANYON and m!='target_lost':
   o=self.oracle[self.objects[target]['name']];self.bonus[target]=(int(o['power'])+1,int(o['toughness'])+1);self.state()
   if m=='expiry':self.emit('advance_turn');self.bonus[target]=(int(o['power']),int(o['toughness']));self.state()
 def cast_plain(self,ref):
  p=self.objects[ref]['player'];self.fund(p,self.cost(ref));self.emit('cast',ref=ref,value=1);self.wallet[p]=[0]*6;self.emit('assert_stack',value=1);self.resolve();self.move(ref,'battlefield');self.tapped[ref]=0;self.state()
 def x_lands(self):
  c,m,p=self.csvid,self.mode,self.owner
  if c==MAGUS and m!='fresh_denied':self.age()
  if m=='fresh_denied':self.emit('require_can_activate',ref='source',value=0);self.state();return
  if m=='tapped_denied':self.tap_source();self.emit('require_can_activate',ref='source',value=0);self.state();return
  x=0 if m=='x_zero' else 2;self.paid([x,0,0,0,0,0],targets=() if x==0 else ('land_a','land_b'),tap=True,x=x)
  if m=='partial_removed':self.cast('bounce','land_b',pending=True);self.move('land_b','hand');self.tapped['land_a']=0
  else:
   self.resolve()
   if x:self.tapped['land_a']=self.tapped['land_b']=0
  self.state()
 def upkeep_self(self):
  c,m,p=self.csvid,self.mode,self.owner;self.tap_source()
  self.emit('advance_turn');self.emit('untap_step',player=self.foe)
  if m=='wrong_turn':self.emit('upkeep_step',player=self.foe);self.resolve();self.fund(p,[9,0,0,0,0,0]);self.emit('require_can_activate',ref='source',value=0);self.state();return
  if m=='offturn':self.emit('turn',player=self.foe)
  else:
   self.emit('advance_turn');self.emit('untap_step',player=p);self.observe('source','tapped',1)
  if m=='natural_untap':self.state();return
  if c==SARDIA:self.emit('upkeep_step',player=p);self.resolve()
  if c==PHYREXIAN and m=='short_life':self.life[p]=7;self.emit('set_life',player=p,value=7);self.emit('require_can_activate',ref='source',value=0);self.state();return
  fee=9 if c==SARDIA else 4 if c==MONOLITH else 0
  if m=='short':self.fund(p,[fee-1,0,0,0,0,0]);self.emit('require_can_activate',ref='source',value=0);self.state();return
  self.paid([fee,0,0,0,0,0],life=8 if c==PHYREXIAN else 0);self.resolve();self.tapped['source']=0;self.state()
  if m in ('trample','one_blocker','three_available'):
   self.emit('turn',player=p);self.emit('begin_attackers');self.emit('attack',ref='source',value=1);self.emit('finish_attackers');self.resolve();self.emit('begin_blockers')
   self.emit('block',ref='blocker' if c==SARDIA else 'blocker_0',other='source',value=int(m!='one_blocker'))
   if m=='three_available':self.tapped['source']=1;self.state();return
   self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.emit('end_combat');self.tapped['source']=1
   if c==SARDIA:self.move('blocker','graveyard');self.life[self.foe]-=8;self.observe('source','damage',1)
   else:self.life[self.foe]-=8
   self.state()

 def chosen(self):
  m,p=self.mode,self.owner
  if m=='host_lost':self.cast('bounce','host');self.move('host','hand');self.move('source','graveyard');self.state();return
  if 'tap_host' in self.objects:
   self.cast('tap_host','host');self.tapped['host']=1;self.state()
  if m in ('tap_tapped','offturn_nonwhite'):
   self.emit('advance_turn');self.emit('turn',player=self.foe);self.emit('require_can_activate',ref='source',value=0);self.state();return
  self.emit('require_can_activate',ref='source',value=1)
  if m=='tap_white':
   # Ability2 availability is a pure EVENT_CAN_ACTIVATE query. The real
   # target is selected once, after the actual mode menu.
   self.emit('choose_dialog',player=p,value=1);self.emit('choose_target',ref='target',player=p)
  else:self.emit('choose_dialog',player=p,value=0)
  self.emit('activate',ref='source',value=1);self.emit('assert_stack',value=1)
  if m=='tap_white':self.tapped['host']=1
  self.state();self.resolve();self.tapped['target' if m=='tap_white' else 'host']=0;self.state()
  if m in ('host_once','host_reset'):
   self.emit('require_can_activate',ref='source',value=0)
   if m=='host_reset':
    self.emit('advance_turn');self.emit('advance_turn');self.emit('turn',player=p);self.emit('require_can_activate',ref='source',value=1)
    self.emit('choose_dialog',player=p,value=0);self.emit('activate',ref='source',value=1);self.emit('assert_stack',value=1);self.resolve();self.state()
 def symbiote(self):
  m,p=self.mode,self.owner
  if m=='foreign_cost':self.emit('require_can_activate',ref='source',value=0);self.state();return
  self.paid(targets=('target',),cost='cost',return_cost=True);self.move('cost','hand');self.state();self.target_done('target',m=='target_lost')
  if m in ('once','reset'):
   self.emit('require_can_activate',ref='source',value=0)
   if m=='reset':
    self.emit('advance_turn');self.emit('advance_turn');self.emit('turn',player=p)
    self.paid(targets=('target',),cost='second_cost',return_cost=True);self.move('second_cost','hand');self.resolve();self.tapped['target']=0;self.state()
 def shaku(self):
  m,p=self.mode,self.owner
  if m=='mana':
   self.emit('choose_dialog',player=p,value=0);self.emit('require_can_activate',ref='source',value=1);self.emit('activate',ref='source',value=1)
   self.wallet[p][0]=1;self.tapped['source']=1;self.emit('assert_stack',value=0);self.resolve();self.state();return
  self.tap_source()
  if m in ('tapped_cost','foreign_cost','nonlegend'):self.emit('require_can_activate',ref='source',value=0);self.state();return
  self.paid(cost='cost',dialog=1,cost_tap=True);self.tapped['cost']=1;self.state();self.resolve();self.tapped['source']=0;self.state()
 def monolith(self):
  if self.mode!='mana':return self.upkeep_self()
  p=self.owner;self.emit('require_can_activate',ref='source',value=1);self.emit('activate',ref='source',value=1)
  self.wallet[p][0]=3;self.tapped['source']=1;self.emit('assert_stack',value=0);self.resolve();self.state()
 def snow(self):
  m,p=self.mode,self.owner;self.tap_source()
  if m=='natural_untap':
   self.emit('advance_turn');self.emit('untap_step',player=self.foe);self.emit('advance_turn');self.emit('untap_step',player=p);self.observe('source','tapped',1);self.state();return
  if m=='offturn':self.emit('advance_turn');self.emit('turn',player=self.foe)
  self.fund(p,[1,0,0,0,0,0])
  if m=='no_snow':self.emit('require_can_activate',ref='source',value=0);self.state();return
  self.emit('require_can_activate',ref='source',value=1);self.emit('choose_target',ref='snow',player=p);self.emit('activate',ref='source',value=1)
  self.wallet[p]=[0]*6;self.tapped['snow']=1;self.emit('assert_stack',value=1);self.state();self.resolve();self.tapped['source']=0;self.state()
 def patron(self):
  m=self.mode
  if m in ('offering','offturn_offering'):self.state();return
  if m=='fresh_denied':self.emit('require_can_activate',ref='source',value=0);self.state();return
  self.age();self.paid(tap=True);self.resolve()
  for ref,obj in self.objects.items():
   if obj['zone']=='battlefield' and ('Forest' in self.oracle[obj['name']]['type_line'] or ('Creature' in self.oracle[obj['name']]['type_line'] and 'G' in self.oracle[obj['name']]['colors'])):self.tapped[ref]=0
  self.state();self.emit('require_can_activate',ref='source',value=0)
  if m=='reset':
   self.emit('advance_turn');self.emit('turn',player=self.foe);self.paid(tap=True);self.resolve();self.tapped['source']=0;self.state()
 def grimgrin(self):
  m,p=self.mode,self.owner
  if m=='only_source':self.emit('require_can_activate',ref='source',value=0);self.state();return
  if m=='natural_untap':
   self.emit('advance_turn');self.emit('untap_step',player=self.foe);self.emit('advance_turn');self.emit('untap_step',player=p);self.observe('source','tapped',1);self.state();return
  if m in ('attack','no_enemy'):self.age()
  self.emit('require_can_activate',ref='source',value=1)
  if p==0:self.emit('choose_target',ref='cost',player=p)
  self.emit('activate',ref='source',value=1);self.move('cost','graveyard');self.emit('assert_stack',value=1);self.state();self.resolve()
  self.plus+=1;self.growth+=1;self.tapped['source']=0;self.state()
  if m in ('attack','no_enemy'):
   self.emit('begin_attackers');self.emit('attack',ref='source',value=1)
   if m=='attack':self.emit('choose_target',ref='enemy',player=p)
   self.emit('finish_attackers');self.resolve();self.tapped['source']=1
   if m=='attack':self.move('enemy','graveyard');self.plus+=1;self.growth+=1
   self.state();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.emit('end_combat')
   self.life[self.foe]-=5+self.plus;self.state()
 def alchemist(self):
  m,p=self.mode,self.owner
  if m in ('unpaired','short'):
   self.fund(p,[1,0,1,0,0,0] if m=='short' else [2,0,1,0,0,0]);self.emit('require_can_activate',ref='source',value=0);self.state();return
  # The source's two menu choices are native proxies for the two actually
  # paired creatures' granted abilities, with the same printed payment.
  target='partner' if m in ('partner','partner_lost') else 'source'
  if target=='source':self.tap_source()
  self.paid([2,0,1,0,0,0],dialog=int(target=='partner'))
  if m=='partner_lost':
   self.cast('bounce','partner',pending=True);self.move('partner','hand');self.state();self.fund(p,[2,0,1,0,0,0]);self.emit('require_can_activate',ref='source',value=0);self.state()
  else:self.resolve();self.tapped[target]=0;self.state()
 def vizier_cycle(self):
  p=self.owner;self.cast('return_source','source');self.move('source','hand');self.tapped.pop('source',None)
  self.emit('bind_hand_copy',ref='source',player=p,value=self.csvid,index=0);self.state()
  fee=[0,0,1,0,0,0] if self.mode=='cycling_short' else [1,0,1,0,0,0];self.fund(p,fee)
  if self.mode=='cycling_short':self.emit('require_can_activate_hand',ref='source',value=0);self.state();return
  self.emit('require_can_activate_hand',ref='source',value=1);self.emit('choose_dialog',player=p,value=1);self.emit('activate_hand',ref='source',value=1)
  self.wallet[p]=[0]*6;self.move('source','graveyard');self.emit('assert_stack',value=1);self.state()
  self.emit('choose_target',ref='target',player=p);self.resolve();self.tapped['target']=0;self.move('drawn','hand');self.state()
 def elixir_passive(self):
  m,p=self.mode,self.owner;self.cast_plain('fresh')
  if m=='fresh_attack':
   self.emit('begin_attackers');self.emit('attack',ref='fresh',value=0);self.emit('finish_attackers');self.resolve();self.state();return
  self.emit('advance_turn');self.emit('turn',player=self.foe);self.cast_plain('foreign_fresh')
  self.emit('require_can_activate',ref='foreign_fresh',value=0);self.emit('require_can_activate',ref='fresh',value=1)
  if m=='removed_haste':
   self.cast('remove','source');self.move('source','graveyard');self.emit('require_can_activate',ref='fresh',value=0);self.state();return
  self.emit('activate',ref='fresh',value=1);self.wallet[p][3]=1;self.tapped['fresh']=1;self.emit('assert_stack',value=0);self.resolve();self.state()
 def alert_combat(self):
  p=self.owner;who=self.foe if self.mode=='foreign_defender' else p
  if who==self.foe:self.emit('advance_turn')
  self.emit('turn',player=who);self.emit('begin_attackers');self.emit('attack',ref='wall',value=int(who==p));self.emit('finish_attackers');self.resolve()
  if who!=p:self.state();return
  self.tapped['wall']=1;self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.emit('end_combat')
  self.life[self.foe]-=7;self.state()
 def new_main(self):
  c,m=self.csvid,self.mode
  if c in (RAGWORM,SOLITON):return self.crab()
  if c in (CANDELABRA,MAGUS):return self.x_lands()
  if c in (SARDIA,PHYREXIAN):return self.upkeep_self()
  if c==MONOLITH:return self.monolith()
  if c==CHOSEN:return self.chosen()
  if c==SYMBIOTE:return self.symbiote()
  if c==SHAKU:return self.shaku()
  if c==IRONFOOT:return self.snow()
  if c==PATRON:return self.patron()
  if c==GRIMGRIN:return self.grimgrin()
  if c==ALCHEMIST:return self.alchemist()
  if c==VIZIER and m.startswith('cycling'):return self.vizier_cycle()
  if c==ELIXIR and m in ('fresh_mana','fresh_attack','removed_haste'):return self.elixir_passive()
  if c==ALERT and m in ('defender_attack','foreign_defender','toughness_damage'):return self.alert_combat()
  return self.simple_target()
 def run(self):
  if self.csvid in PILOTS:return super().run()
  self.start();cut=len(self.steps);self.new_main()
  if self.mode=='replay':
   tail=deepcopy(self.steps[cut:]);self.steps[cut:]=[('capture','','','',0,0,0,0,0)]+tail+[('record_state','','','',0,0,0,0,0),('ai_roundtrip','','','',0,0,0,0,0),('restore','','','',0,0,0,0,0)]+deepcopy(tail)+[('assert_recorded_state','','','',0,0,0,0,0)]
