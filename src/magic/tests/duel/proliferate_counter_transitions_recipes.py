"""Real paid Proliferate; modern all-existing-kind effects stay independent of UI."""
from copy import deepcopy
from functools import lru_cache
from pathlib import Path
import json
from recipes import step
from death_counter_trigger_recipes import exact
from upkeep_mandatory_payments_recipes import PaidBoard,ZERO,ZONES
from revealed_library_permanent_entry_recipes import _PilotBoard as ReceiptBoard
from modal_selected_effect_sets_recipes import operations as inherited_operations

FAMILY='proliferate_counter_transitions';PREFIX='ProliferateCounterTransitionsRecipe';SEED=9018
PROFILE=Path(__file__).parent/'data'/f'{FAMILY}_wave9_profiles.json'
TIDE,STEADY,THRONE,BEAST,GRIM,GAMBIT,VIRAL=11284,11368,11383,11507,11612,11696,11708
# Positive nonempty Manual selections are human-only. Native actor1's Automatic
# strategy does not promise the Oracle-optional set or any particular counter kind.
MODES={
 STEADY:{0:('loyalty','subset','multikind','shroud','none','offturn','countered','short','replay'),1:('none','offturn_none','countered','short')},
 GRIM:{0:('minus_target','decline','multikind','lost_target','countered','short','replay'),1:('lost_target','countered','short')},
 GAMBIT:{0:('colored_loyalty','life_loyalty','multikind','none','countered','short','replay'),1:('none','life_none','countered','short')},
 THRONE:{0:('self_loyalty','other','tapped','multikind','none','countered','short','replay'),1:('none','countered','short')},
 BEAST:{0:('self_loyalty','other','fresh','multikind','none','countered','short','replay'),1:('fresh','none','countered','short')},
 VIRAL:{0:('loyalty','repeat','short_activation','flying','blocked','poison_energy','countered','short','replay'),1:('none','short_activation','flying','blocked','countered','short')},
 TIDE:{0:('loyalty','none','opponent_spell','countered_witness','countered','short','replay'),1:('none','opponent_spell','countered','short')},
}
GAPS={c:[
 'Whole pinned modern Oracle requires another counter of EACH existing kind on every actually selected permanent/player. A native one-kind menu is input presentation, never a weakened rule expectation. Real paid entries/activations/combat create all counters; no counter/poison/energy setter or fabricated history.',
 'Actor1 unoffered Automatic proliferation is a strategic optional selection, so nonempty selected-set/all-kind outcomes are held. Actor1 sterile boards, mandatory independent riders, costs, countered/target-loss paths and printed combat remain exercised. present_ai_dialogs does not force Manual or an AI choice.',
 'Manual uses the intentional card-minus1000 external-target-storage selector; this is not a normal spell target. Done appears only while a real eligible unselected counter object remains. Arbitrary cancellation inside counter-kind dialogs, multiplayer and unrestricted priority are unobserved.',
 'Actual capture must qualify input consumption and settlement before any rule classification; no prospective knowns. Every source is really paid/cast; raw Artifact/Creature CAN_CAST0 is not used as ordinary spell illegality.'
 ] for c in MODES}
GAPS[GRIM]+=['The mandatory minus counter is followed by optional proliferation during one resolution. No state-based death is assumed between those instructions. The surviving2/5 witness avoids a fabricated lethal intermediate boundary; independent target loss uses a real paid Boomerang response.']
GAPS[GAMBIT]+=['Real numeric Phyrexian intent0 spends3U; intent1 spends3 generic and2life. Both seats exercise uniquely funded life/colored routes. No guessed mode dialog, hybrid payment preference or terminal draw observer.']
GAPS[THRONE]+=['Actual tap+sacrifice artifact cost may sacrifice Source itself; human other-donor/tapped denial and real self-cost departure are observed. Multiple legal AI sacrifice preferences are not fixed.']
GAPS[BEAST]+=['Actual tap+sacrifice creature cost may sacrifice Source itself. Fresh real Source is summoning sick; maturation is real turn advancement/untap. Human donor and Source-self cost cases preserve actual owner grave destinations.']
GAPS[VIRAL]+=['Printed Flying/Infect are proved by real completed combat: ground exclusion, flying block and counter damage to a surviving creature or player. Poison+energy comes from real Infect damage and opposing Aether Hub entry. Experience/other unaliased player kinds are held; no direct keyword property is invented.']
GAPS[TIDE]+=['Actual paid witness cast is announced through the existing production announce_spell operation. Own spell triggers even if later countered; opposing spell does not trigger. No synthetic spell event, trace-mode forcing or assumed optional trigger choice.']

class Board(ReceiptBoard):
 def __init__(self,c,name,mode,owner,rows,oracle):
  PaidBoard.__init__(self,c,name,mode,owner,rows,oracle)
  self.wallet=[list(ZERO),list(ZERO)];self.owners={'source':owner};self.tapped={};self.damage={};self.plus={};self.minus={};self.buffs={};self.permanent_buffs={};self.zombies=set();self.token_meta={};self.bound=set();self.athreos_creature=False;self.haunted=False;self.current=owner;self.ordered=[True,True];self.shuffles=[0,0];self.shuffle_known=[True,True];self.counts={};self.poison=[0,0];self.energy=[0,0]
  self.key=('minus_target' if c==GRIM else 'colored_loyalty' if c==GAMBIT else 'self_loyalty' if c in (THRONE,BEAST) else 'loyalty') if mode=='replay' else mode
  self.build()
  if mode=='countered':self.add('counter','Counterspell',self.foe,'hand')
  self.setup=[(r,p,z,i,8 if z==1 else f) for r,p,z,i,f in self.setup]
  for r,o in self.objects.items():
   self.owners.setdefault(r,o['player'])
   if o['zone']=='battlefield':self.tapped.setdefault(r,0)
 def deck(self,p,names):
  for i,n in enumerate(names):self.add(f'deck{p}_{i}',n,p,'library')
 def build(self):
  p,q,c,k=self.owner,self.foe,self.csvid,self.key
  if k in ('loyalty','colored_loyalty','life_loyalty','self_loyalty','other','tapped','repeat','offturn','subset','countered_witness'):
   self.add('walker','Jace Beleren',p,'hand')
  if k=='subset':self.add('foreign_walker','Jace Beleren',q,'hand')
  if k=='multikind':self.add('worker','Arcbound Worker',p,'hand');self.add('core','Coretapper',p,'hand')
  if k=='shroud':self.add('shroud','Blastoderm',p,'hand')
  if c==GRIM:self.add('victim','Armored Cancrix',q,'battlefield')
  if k=='lost_target':self.add('answer','Boomerang',p,'hand')
  if c in (THRONE,BEAST) and k in ('other','tapped'):self.add('donor','Spellbook' if c==THRONE else 'Grizzly Bears',p,'hand')
  if c==VIRAL and k in ('flying','blocked','poison_energy'):self.add('blocker','Wind Drake' if k=='blocked' else 'Armored Cancrix',q,'battlefield')
  if k=='poison_energy':self.add('hub','Aether Hub',q,'hand')
  if c==TIDE:
   self.add('trigger','Memnite',q if k=='opponent_spell' else p,'hand')
   if k=='countered_witness':self.add('counter','Counterspell',q,'hand')
  self.deck(p,['Forest','Island','Mountain','Plains','Swamp','Spellbook']);self.deck(q,['Mountain','Plains','Forest','Island'])
 def stats(self,r):
  a,b=super().stats(r);n=self.minus.get(r,0);return a-n,b-n
 def done(self):
  super().done()
  for r,kinds in sorted(self.counts.items()):
   if self.alive(r):
    for kind,n in sorted(kinds.items()):self.emit('assert_counter',ref=r,prop=kind,value=n)
  for r,n in sorted(self.minus.items()):
   if self.alive(r):self.emit('assert_counter',ref=r,prop='minus1',value=n)
  for p in (0,1):self.emit('assert_poison',player=p,value=self.poison[p]);self.emit('assert_energy',player=p,value=self.energy[p])
 def witnesses(self):
  for r in ('walker','foreign_walker','worker','core','shroud','donor'):
   if r not in self.objects:continue
   p=self.objects[r]['player']
   if self.current!=p:self.ready(p)
   self.actual_cast(r);self.enter(r,p)
   if r in ('walker','foreign_walker'):self.counts[r]={'loyalty':int(self.oracle['Jace Beleren']['loyalty'])}
   elif r=='worker':self.plus[r]=1;self.counts[r]={'charge':0}
   elif r=='shroud':self.counts[r]={'fade':3}
   self.done()
  if self.current!=self.owner:self.ready(self.owner)
  if self.key=='multikind':
   self.ready(self.owner);self.emit('choose_dialog',player=0,value=0);self.emit('choose_target',ref='worker',player=0);self.emit('activate',ref='core',value=1);self.tapped['core']=1;self.emit('assert_stack',value=1);self.resolve_plain();self.counts['worker']['charge']=1;self.done()
 def plan(self,selected=(),*,leave=False):
  if self.owner==1:
   assert not selected and not leave,'AI strategic set is held';return
  self.emit('choose_dialog',player=0,value=1)
  for r in selected:
   if isinstance(r,int):self.emit('choose_player',player=0,value=r)
   else:self.emit('choose_target',ref=r,player=0)
   self.emit('choose_dialog',player=0,value=0)
  if leave:self.emit('choose_done_target',player=0)
 def increment(self,selected):
  for r in selected:
   if isinstance(r,int):
    if self.poison[r]:self.poison[r]+=1
    if self.energy[r]:self.energy[r]+=1
   else:
    if self.plus.get(r):self.plus[r]+=1
    if self.minus.get(r):self.minus[r]+=1
    for k,n in list(self.counts.get(r,{}).items()):
     if n:self.counts[r][k]=n+1
 def selected(self):
  if self.key=='multikind':return ['worker']
  if self.key=='shroud':return ['shroud']
  if 'walker' in self.objects:return ['walker']
  if self.csvid==GRIM and self.key!='decline':return ['victim']
  return []
 def pending(self):
  p=self.owner;fee=self.cost('source') if self.csvid!=GAMBIT else [3,0,1,0,0,0]
  if self.mode=='short':
   fee=([2,0,0,0,0,0] if self.csvid==GAMBIT else [v-int(i==0) for i,v in enumerate(fee)]);self.fund(p,fee);self.emit('cast',ref='source',value=0);self.done();return False
  if self.csvid==GAMBIT:
   life=self.key in ('life_loyalty','life_none');fee=[3,0,int(not life),0,0,0];self.fund(p,fee);self.emit('choose_number',player=p,value=int(life))
   if life:self.life[p]-=2
  else:self.fund(p,fee)
  if self.csvid==GRIM:self.emit('choose_target',ref='victim',player=p)
  self.emit('cast',ref='source',value=1);self.move('source','stack');self.wallet[p]=list(ZERO);self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',p)
  if self.mode=='countered':self.counter();return False
  return True
 def simple_spell(self):
  if not self.pending():return
  if self.key=='lost_target':
   self.fund(self.owner,self.cost('answer'));self.emit('choose_target',ref='victim',player=self.owner);self.emit('cast_response',ref='answer',value=1);self.wallet[self.owner]=list(ZERO);self.emit('assert_stack',value=2);self.emit('resolve_response');self.emit('refresh');self.move('answer','graveyard');self.move('source','graveyard');self.move('victim','hand');self.done();return
  chosen=self.selected();leave=self.key=='subset' or self.csvid==GRIM and self.key in ('decline','multikind')
  self.plan(chosen,leave=leave);self.settle()
  if self.csvid==GRIM:self.minus['victim']=1
  self.increment(chosen)
  if self.csvid in (STEADY,GAMBIT):self.draw(self.owner,1 if self.csvid==STEADY else 2)
  self.done()
 def play_source(self):
  if not self.pending():return False
  self.resolve_plain();self.enter('source');self.done();return True
 def sac_activate(self):
  p=self.owner;k=self.key
  victim='donor' if k in ('other','tapped') else 'source'
  self.emit('require_can_activate',ref='source',value=1)
  if p==0:self.emit('choose_target',ref=victim,player=p)
  self.emit('activate',ref='source',value=1);self.tapped['source']=1;self.move(victim,'graveyard');self.emit('assert_stack',value=1);self.emit('assert_unused_choices',value=0);self.mana('assert_mana',p)
  chosen=self.selected();self.plan(chosen);self.resolve_plain();self.increment(chosen);self.done()
  if k=='tapped':self.emit('require_can_activate',ref='source',value=0);self.done()
 def sacrifice(self):
  if not self.play_source():return
  if self.key=='fresh':self.emit('require_can_activate',ref='source',value=0);self.done();return
  # Beast's printed tap cost requires actual control since the turn began.
  if self.csvid==BEAST:self.ready(self.owner);self.done()
  self.sac_activate()
 def viral_activate(self,selected=None,*,short=False):
  p=self.owner;fee=[2 if short else 3,0,1,0,0,0];self.fund(p,fee);self.emit('require_can_activate',ref='source',value=int(not short))
  if short:self.emit('activate',ref='source',value=0);self.done();return
  self.emit('activate',ref='source',value=1);self.wallet[p]=list(ZERO);self.emit('assert_stack',value=1);self.mana('assert_mana',p);chosen=self.selected() if selected is None else selected;self.plan(chosen);self.resolve_plain();self.increment(chosen);self.done()
 def infect_combat(self,blocked):
  p,q=self.owner,self.foe;self.ready(p);self.emit('begin_attackers');self.emit('attack',ref='source',value=1);self.tapped['source']=1;self.emit('finish_attackers');self.resolve_plain();self.emit('begin_blockers');self.emit('block',ref='blocker',other='source',value=int(blocked));self.emit('advance_combat');self.emit('assert_card',ref='source',prop='blocked',value=int(blocked));self.emit('combat_damage');self.resolve_plain();self.emit('end_combat')
  if blocked:self.minus['blocker']=1;self.damage['source']=2
  else:self.poison[q]+=1
  self.done()
 def viral(self):
  if not self.play_source():return
  k=self.key
  if k in ('flying','blocked','poison_energy'):
   self.infect_combat(k=='blocked')
   if k=='poison_energy':
    self.ready(self.foe);self.emit('play_land',ref='hub',value=1);self.emit('resolve');self.emit('refresh');self.enter('hub',self.foe);self.energy[self.foe]=1;self.done();self.ready(self.owner);self.done();self.viral_activate([self.foe])
   return
  if k=='short_activation':self.viral_activate(short=True);return
  self.viral_activate()
  if k=='repeat':self.viral_activate()
 def tide(self):
  if not self.play_source():return
  p=self.objects['trigger']['player'];k=self.key
  if self.current!=p:self.ready(p)
  self.fund(p,self.cost('trigger'));self.emit('cast',ref='trigger',value=1);self.wallet[p]=list(ZERO);self.move('trigger','stack');self.emit('assert_stack',value=1);self.mana('assert_mana',p);chosen=self.selected() if p==self.owner else []
  if p==self.owner:self.plan(chosen)
  self.emit('announce_spell',ref='trigger',value=1)
  if k=='countered_witness':
   self.fund(self.foe,self.cost('counter'));self.emit('cast_response',ref='counter',value=1);self.wallet[self.foe]=list(ZERO);self.emit('resolve_response');self.emit('refresh');self.move('counter','graveyard');self.move('trigger','graveyard')
  else:self.resolve_plain();self.enter('trigger',p)
  self.increment(chosen);self.done()
 def run(self):
  self.begin();self.witnesses()
  if self.key in ('offturn','offturn_none'):self.ready(self.foe)
  method=self.simple_spell if self.csvid in (STEADY,GRIM,GAMBIT) else self.sacrifice if self.csvid in (THRONE,BEAST) else self.viral if self.csvid==VIRAL else self.tide
  if self.mode=='replay':
   cut=len(self.steps);method();tail=deepcopy(self.steps[cut:]);blank=('','','',0,0,0,0,0);self.steps[cut:]=[('capture',*blank),*tail,('record_state',*blank),('ai_roundtrip',*blank),('restore',*blank),*deepcopy(tail),('assert_recorded_state',*blank)]
  else:method()

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,source_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),model='paid_proliferate_each_existing_kind_real_counter_creation')
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in MODES or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole pinned normal Proliferate source required')
 return parameters(o,c)
def variants(s):return [m+'_'+str(p) for p in (0,1) for m in MODES[s['csvid']][p]]
def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None;v=d.get('variants')
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or not isinstance(v,list) or not v or len(v)!=len(set(v)) or set(v)-set(variants(s)):raise ValueError('Exact explicit Proliferate declaration required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for role in ('sources','witnesses'):
  for n,p in profiles()[role].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned '+n)
def operations(raw):
 for x in raw:
  if x[0] in ('assert_poison','assert_energy','choose_number'):yield step(x[0],player=x[4],value=x[5])
  elif x[0]=='choose_done_target':yield step(x[0],player=x[4])
  elif x[0]=='play_land':yield step(x[0],ref=x[1],value=x[5])
  else:yield from inherited_operations([x])
def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);ids={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  mode,p=v.rsplit('_',1);b=Board(c,name,mode,int(p),rows,oracle);b.run();out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=ids[i],player=p,zone=zones[z],**({'state':['untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines(),untested_components=GAPS[c])))
 return out

# Exact released destruction follower; all calibrated pilot methods are unchanged.
_PilotBoard=Board
_PILOT_IDS=set(MODES)
SPREAD=11533
FOLLOWER_MODES={SPREAD:{0:('loyalty','own_target','none','multikind','indestructible','empty','lost_target','countered','short','replay'),1:('none','indestructible','empty','lost_target','countered','short')}}
MODES.update(FOLLOWER_MODES)
GAPS[SPREAD]=list(GAPS[STEADY][:4])+[
 'The target is actually destroyed before proliferation; Source still proliferates if a valid indestructible creature survives. If the only target leaves via real paid Boomerang response, no proliferation resolves. No regeneration-shield response, arbitrary multiplayer, hidden counter kinds or AI optional set/strategy is inferred.',
 'Own/foreign target owner grave destinations, no-creature admission, paid full4B versus shortage3B, real Counterspell and snapshot replay are independent receipts. Actor1 positive sterile destruction has no remaining counter-bearing objects and no forced Automatic choice.'
]

class SpreadBoard(_PilotBoard):
 def build(self):
  p,q,k=self.owner,self.foe,self.key
  if k=='loyalty':self.add('walker','Jace Beleren',p,'hand')
  if k=='multikind':self.add('worker','Arcbound Worker',p,'hand');self.add('core','Coretapper',p,'hand')
  if k!='empty':self.add('victim','Darksteel Myr' if k=='indestructible' else 'Armored Cancrix',p if k=='own_target' else q,'battlefield')
  if k=='lost_target':self.add('answer','Boomerang',p,'hand')
  self.deck(p,['Forest','Island','Mountain','Plains']);self.deck(q,['Mountain','Plains','Island','Forest'])
 def pending(self):
  p=self.owner;fee=self.cost('source')
  if self.mode=='short':fee[0]-=1
  self.fund(p,fee)
  if self.mode=='short' or self.key=='empty':self.emit('cast',ref='source',value=0);self.done();return False
  self.emit('choose_target',ref='victim',player=p);self.emit('cast',ref='source',value=1);self.move('source','stack');self.wallet[p]=list(ZERO);self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',p)
  if self.mode=='countered':self.counter();return False
  return True
 def spread(self):
  if not self.pending():return
  if self.key=='lost_target':
   self.fund(self.owner,self.cost('answer'));self.emit('choose_target',ref='victim',player=self.owner);self.emit('cast_response',ref='answer',value=1);self.wallet[self.owner]=list(ZERO);self.emit('assert_stack',value=2);self.emit('resolve_response');self.emit('refresh');self.move('answer','graveyard');self.move('source','graveyard');self.move('victim','hand');self.done();return
  chosen=self.selected();self.plan(chosen);self.settle()
  if self.key!='indestructible':self.move('victim','graveyard')
  self.increment(chosen);self.done()
 def run(self):
  self.begin();self.witnesses()
  if self.mode=='replay':
   cut=len(self.steps);self.spread();tail=deepcopy(self.steps[cut:]);blank=('','','',0,0,0,0,0);self.steps[cut:]=[('capture',*blank),*tail,('record_state',*blank),('ai_roundtrip',*blank),('restore',*blank),*deepcopy(tail),('assert_recorded_state',*blank)]
  else:self.spread()

def Board(c,*args,**kwargs):return (SpreadBoard if c==SPREAD else _PilotBoard)(c,*args,**kwargs)
