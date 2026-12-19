"""Whole pinned Delve payments and genuine next-upkeep Rebound spell casts."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import json
from death_counter_trigger_recipes import exact
from end_step_resources_and_conditions_recipes import Board as ResourceBoard
from upkeep_mandatory_payments_recipes import ZONES,ZERO
from activated_graveyard_retrieval_recipes import setup_record,action
from recipes import cost_from_oracle
FAMILY='graveyard_and_rebound_spell_payments'; PREFIX='GraveyardAndReboundSpellPaymentsRecipe'; SEED=9010
PROFILE=Path(__file__).with_name('data')/'graveyard_and_rebound_spell_payments_wave9_profiles.json'
DIG,PITS,RITE,TEMPORAL,EMERGE,STAGGER,BLESSED=14253,14266,14613,14640,10918,11053,14858
SOURCES={DIG:'khans_of_tarkir.c',PITS:'khans_of_tarkir.c',RITE:'fate_reforged.c',TEMPORAL:'fate_reforged.c',EMERGE:'rise_of_the_eldrazi.c',STAGGER:'rise_of_the_eldrazi.c',BLESSED:'dragons_of_tarkir.c'}
MODES={DIG:('delve','paid','partial','excess','foreign_grave','wrong_color','short','short_library','empty_library','countered','mixed_library'),PITS:('delve','paid_one','paid_two','delve_two','mixed','odd_delve','zero','wrong_color','countered'),RITE:('delve','paid','partial','foreign_owner','partial_invalid','countered','missing_own','wrong_color'),TEMPORAL:('delve','paid','partial','countered','wrong_color','short'),EMERGE:('rebound','retarget','countered','fizzle','protection','expiry','wrong_color','foe_only','decline'),STAGGER:('rebound','retarget','walker','creature','lethal','countered','fizzle','wrong_color','decline'),BLESSED:('rebound','short_library','no_creature','countered','fizzle','own_only','foreign_owner','decline')}
HUMAN_ONLY={(DIG,'mixed_library'),(EMERGE,'decline'),(STAGGER,'decline'),(BLESSED,'decline')}
GAPS={str(EMERGE):['The existing actual upkeep action performs the free recast internally; no separate response to that recast is claimed. Human decline uses the real optional priority pass; no AI strategy input is forced. Nonhand-cast provenance is not seeded.'],str(STAGGER):['No distinct response window inside the actual free upkeep recast. Original paid cast has real counter and target-invalidation controls.'],str(BLESSED):['Two real reveal acknowledgements are UI receipts, not claims that zone observation establishes visibility. Replacement ETB is real. No response window inside the free upkeep cast.'],str(DIG):['Mixed bottom-order selection is human-controlled. Automated mirrors use homogeneous eligible cards, so exact receipts do not assume an AI preference.'],str(PITS):['Raw choose_x is the actual generic payment amount for this bespoke XX callback, independently translated into printed semantic X by 2X=mana plus exiled cards. Odd Delve and X0 retain correct Oracle expectations.'],str(TEMPORAL):['Printed 8UUU total11 is expressed as an explicit reviewed vector, not passed through the generic reviewed cost helper cap10. Real scheduled turns are observed.']}
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(record,cid):
 pin=profiles()['sources'].get(record.get('name',''))
 if cid not in SOURCES or not pin or pin['registry']['csvid']!=cid or not exact(pin['oracle'],record):raise ValueError('complete pinned Delve/Rebound source required')
 fee=[8,0,3,0,0,0] if cid==TEMPORAL else [0,4,0,0,0,0] if cid==PITS else cost_from_oracle(record)
 return dict(csvid=cid,printed_cost=record['mana_cost'],payment=fee,oracle_text=record['oracle_text'],keywords=record.get('keywords',[]))
def variants(s):return [m+'_'+str(p) for m in MODES[s['csvid']] for p in (0,1) if not(p==1 and (s['csvid'],m) in HUMAN_ONLY)]
def require_variants(s,v):
 if not exact(v,variants(s)):raise ValueError('complete reviewed payment/rebound variants required')
def spec(d,record):
 pin=profiles()['sources'].get(record.get('name','')) if record else None
 if not pin:raise ValueError('pinned source required')
 s=classify(record,pin['registry']['csvid'])
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=record['oracle_text']:raise ValueError('exact version2 whole Oracle required')
 require_variants(s,d.get('variants'));return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 pins=profiles()
 if set(pins)!={'sources','witnesses'} or {v['registry']['csvid'] for v in pins['sources'].values()}!=set(SOURCES):raise ValueError('complete reviewed source profile required')
 for n,v in (pins['sources']|pins['witnesses']).items():
  if not exact(v,dict(oracle=oracle.get(n),registry=rows.get(n))) or v['registry']['kind']!='card' or oracle[n]['layout']!=('token' if n=='Zombie' else 'normal'):raise ValueError('pinned source/witness changed: '+n)
  if n in pins['sources']:classify(oracle[n],v['registry']['csvid'])
class Board(ResourceBoard):
 def __init__(self,*args):
  super().__init__(*args);self.damage={};self.loyalty={};self.deferred=False;self.tokens=0;self.build()
 def observe(self,r,prop,value):self.emit('assert_card',ref=r,prop=prop,value=value)
 def state(self):
  if not self.deferred:self.emit('assert_unused_choices',value=0)
  universe={self.rows[o['name']]['csvid'] for o in self.objects.values()}|({self.rows['Zombie']['csvid']} if self.csvid==PITS else set())
  for p in (0,1):
   self.emit('assert_life',player=p,value=self.life[p]);self.mana('assert_mana',p,self.pools[p]);self.emit('assert_shuffle_count',player=p,value=self.shuffles[p]);counts=Counter((self.rows[o['name']]['csvid'],o['zone']) for o in self.objects.values() if o['player']==p)
   for cid in sorted(universe):
    for z,k in ZONES.items():self.emit('assert_zone_multiplicity',player=p,zone=k,index=cid,value=counts[cid,z]+(self.tokens if self.csvid==PITS and p==self.owner and z=='battlefield' and cid==self.rows['Zombie']['csvid'] else 0))
   if self.ordered[p]:
    for i,r in enumerate(self.library[p]):self.emit('assert_zone_card',player=p,zone=2,index=i,value=self.rows[self.objects[r]['name']]['csvid'])
  for r,o in self.objects.items():
   if o['zone']!='battlefield':continue
   self.observe(r,'in_play',1);self.observe(r,'tapped',int(self.tapped[r]));rec=self.oracle[o['name']]
   if 'Creature' in rec['type_line']:self.observe(r,'power',int(rec['power']));self.observe(r,'toughness',int(rec['toughness']));self.observe(r,'damage',self.damage.get(r,0))
  for r,n in self.loyalty.items():self.emit('assert_counter',ref=r,prop='loyalty',value=n)
  if self.tokens:
   for prop,v in (('token',1),('tapped',1),('power',2),('toughness',2),('color',2)):
    self.emit('assert_matching_permanents',player=self.owner,index=self.rows['Zombie']['csvid'],prop=prop,value=v)
 def build(self):
  c,m,p,q=self.csvid,self.mode,self.owner,self.foe
  if m=='countered':self.add('counter','Counterspell',q,'hand')
  if m in ('fizzle','partial_invalid'):self.add('bounce','Unsummon',q,'hand')
  if c in (DIG,PITS,RITE,TEMPORAL):
   maxfee=6 if c==DIG else 4 if c==RITE else 8
   ng=0 if m.startswith('paid') or m in ('zero','foreign_grave','missing_own','mixed_library') else 2 if m in ('partial','mixed') else 1 if m=='odd_delve' else 4 if m=='delve_two' else 2 if c==PITS else maxfee+2 if m=='excess' else maxfee
   for i in range(ng):self.add('grave'+str(i),'Mountain',p,'graveyard')
   for i in range(maxfee if m=='foreign_grave' else 2):self.add('foe_grave'+str(i),'Island',q,'graveyard')
   if c==RITE:
    if m!='missing_own':self.add('own','Grizzly Bears',p,'battlefield',opponent_owned=m=='foreign_owner')
    self.add('foe','Rumbling Baloth',q,'battlefield')
  elif c==EMERGE:
   if m!='foe_only':self.add('first','Rumbling Baloth',p,'battlefield')
   self.add('second','Grizzly Bears',q if m=='foe_only' else p,'battlefield')
   if m in ('protection','expiry'):
    self.add('sweep','Pyroclasm',q,'hand');self.add('bolt','Lightning Bolt',q,'hand')
  elif c==STAGGER:
   if m=='walker':self.add('walker','Jace Beleren',q,'battlefield');self.loyalty['walker']=3
   if m in ('retarget','creature','lethal','fizzle'):self.add('first','Grizzly Bears' if m=='lethal' else 'Rumbling Baloth',q,'battlefield')
  elif c==BLESSED:
   self.add('first','Grizzly Bears',p if m=='own_only' else q,'battlefield',opponent_owned=m=='foreign_owner')
  if c==DIG:
   count=0 if m=='empty_library' else 1 if m=='short_library' else 8
   names=['Forest']*count if m!='mixed_library' else ['Forest','Island','Plains','Swamp','Mountain','Spellbook','Grizzly Bears','Rumbling Baloth']
   for i,n in enumerate(names):self.add('deck_'+str(i),n,p,'library')
  if c==BLESSED:
   names=['Forest','Hill Giant','Forest'] if m not in ('short_library','no_creature') else ['Hill Giant'] if m=='short_library' else ['Forest','Forest']
   for i,n in enumerate(names):self.add('replacement_'+str(i),n,q,'library')
 def begin(self):
  for p in (0,1):self.fund(p,ZERO)
  self.emit('turn',player=self.owner);self.emit('present_ai_dialogs',value=1);self.state()
 def finish(self):self.emit('resolve');self.emit('refresh');self.emit('assert_stack',value=0)
 def spell(self,r,*,target=None,recipient=None):
  p=self.objects[r]['player'];fee=cost_from_oracle(self.oracle[self.objects[r]['name']]);self.fund(p,fee)
  if target:self.emit('choose_target',ref=target,player=p)
  if recipient is not None:self.emit('choose_player',player=p,value=recipient)
  self.emit('cast',ref=r,value=1);self.emit('require_card',ref=r,prop='in_hand',value=0);self.emit('assert_stack',value=1);self.pools[p]=list(ZERO);self.mana('assert_mana',p);self.finish();self.move(r,'graveyard')
 def counter(self):
  p=self.foe;self.fund(p,[0,0,2,0,0,0]);self.emit('cast_response',ref='counter',value=1);self.emit('require_card',ref='counter',prop='in_hand',value=0);self.pools[p]=list(ZERO);self.mana('assert_mana',p);self.emit('resolve_response');self.emit('refresh');self.emit('assert_stack',value=0);self.move('counter','graveyard');self.move('source','graveyard');self.state()
 def invalidate(self,r):
  p=self.foe;self.fund(p,[0,0,1,0,0,0]);self.emit('choose_target',ref=r,player=p);self.emit('cast_response',ref='bounce',value=1);self.pools[p]=list(ZERO);self.mana('assert_mana',p);self.emit('resolve_response');self.emit('refresh');self.emit('assert_stack',value=0);self.move('bounce','graveyard');self.move(r,'hand')
 def denied(self,fee):
  self.fund(self.owner,fee)
  # EVENT_CAN_CAST tests target/mode permission only; ordinary cast checks payment.
  if self.mode in ('foe_only','own_only','missing_own'):self.emit('can_cast',ref='source',value=0)
  self.emit('cast',ref='source',value=0);self.observe('source','in_hand',1);self.emit('assert_stack',value=0);self.state()
 def dig_choices(self):
  n=min(len(self.library[self.owner]),7);chosen=self.library[self.owner][:min(2,n)]
  if self.mode=='mixed_library':chosen=[self.library[self.owner][3],self.library[self.owner][1]]
  for r in chosen:self.emit('choose_zone_card',player=self.owner,value=self.rows[self.objects[r]['name']]['csvid'])
  rest=[r for r in self.library[self.owner][:n] if r not in chosen]
  if self.mode=='mixed_library':rest=rest[::-1]
  for r in rest[:-1]:self.emit('choose_zone_card',player=self.owner,value=self.rows[self.objects[r]['name']]['csvid'])
  return chosen,rest
 def delve_run(self):
  c,m,p=self.csvid,self.mode,self.owner;fee=classify(self.oracle[self.name],c)['payment'];ng=sum(r.startswith('grave') for r in self.objects)
  if m in ('wrong_color','short','missing_own','foreign_grave'):
   pool=list(fee)
   if m=='wrong_color':pool[0]+=pool[1]+pool[2];pool[1]=pool[2]=0
   elif m=='short':pool[0]=0;pool[1 if c==PITS else 2]-=1
   elif m=='foreign_grave':pool[0]=0
   self.denied(pool);return
  if c==PITS:
   tokens=0 if m=='zero' else 2 if m in ('paid_two','delve_two','mixed') else 1
   exile=0 if m.startswith('paid') or m=='zero' else 2 if m=='mixed' else ng
   generic=2*tokens-exile;pool=[generic,4,0,0,0,0];self.fund(p,pool);self.emit('choose_x',player=p,value=generic)
   if ng>1:
    self.emit('choose_dialog',player=p,value=0)
    for i in range(exile):self.emit('choose_zone_card',player=p,value=self.rows['Mountain']['csvid'])
  else:
   exile=0 if m in ('paid','mixed_library') else min(ng,fee[0]);pool=list(fee);pool[0]-=exile;self.fund(p,pool)
   if ng:
    # Only a fully affordable normal cast offers the conditional dialog.
    if sum(pool)==sum(fee):self.emit('choose_dialog',player=p,value=0)
    for i in range(exile):self.emit('choose_zone_card',player=p,value=self.rows['Mountain']['csvid'])
  if c==RITE:
   self.emit('choose_target',ref='own',player=p);self.emit('choose_target',ref='foe',player=p)
  self.emit('cast',ref='source',value=1);self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.pools[p]=list(ZERO)
  for i in range(exile):self.move('grave'+str(i),'exile')
  self.mana('assert_mana',p);self.emit('assert_unused_choices',value=0);self.emit('announce_spell',ref='source');self.state()
  if m=='countered':self.counter();return
  if c==DIG:chosen,rest=self.dig_choices()
  if m=='partial_invalid':self.invalidate('own')
  else:self.finish()
  self.move('source','exile' if c==TEMPORAL else 'graveyard')
  if c==DIG:
   for r in chosen:self.move(r,'hand')
   outside=[r for r in self.library[p] if r not in rest];self.library[p]=outside+rest
  elif c==PITS:self.tokens=tokens
  elif c==RITE:
   if m!='partial_invalid':self.move('own','hand')
   self.move('foe','hand')
  self.state()
  if c==TEMPORAL:
   self.emit('advance_scheduled_turn',value=p);self.emit('untap_step',player=p);self.emit('turn',player=p);self.state();self.emit('advance_scheduled_turn',value=self.foe);self.state()
 def rebound_target(self,second=False):
  c,m=self.csvid,self.mode
  if c==EMERGE:self.emit('choose_target',ref='second' if second and m=='retarget' else 'first',player=self.owner)
  elif c==STAGGER:
   if not second and m=='walker':self.emit('choose_target',ref='walker',player=self.owner)
   elif not second and m in ('retarget','creature','lethal','fizzle'):self.emit('choose_target',ref='first',player=self.owner)
   else:self.emit('choose_player',player=self.owner,value=self.foe)
  else:
   r='replacement_1' if second and self.mode!='short_library' else 'replacement_0' if second else 'first'
   self.emit('choose_target',ref=r,player=self.owner)
 def effect_choices(self):
  if self.csvid==EMERGE:self.emit('choose_color',player=self.owner,value=4)
  if self.csvid==BLESSED and self.library[self.foe]:
   self.emit('choose_zone',player=self.current,value=-1);self.emit('choose_zone',player=1-self.current,value=-1)
 def apply_effect(self,second=False):
  c,m=self.csvid,self.mode
  if c==STAGGER:
   if not second and m=='walker':self.loyalty['walker']-=2
   elif not second and m in ('retarget','creature','lethal','fizzle'):
    if m=='lethal':self.move('first','graveyard')
    else:self.damage['first']=2
   else:self.life[self.foe]-=2
  elif c==BLESSED:
   r='replacement_1' if second and m!='short_library' else 'replacement_0' if second else 'first';self.move(r,'exile');q=self.foe
   replacement=next((x for x in self.library[q] if 'Creature' in self.oracle[self.objects[x]['name']]['type_line']),None)
   if replacement:
    self.move(replacement,'battlefield');self.emit('bind_permanent_copy',ref=replacement,player=q,value=self.rows[self.objects[replacement]['name']]['csvid'],index=0)
   # The shuffle still occurs when the first revealed card is the creature.
   self.shuffles[q]+=1
   if len(self.library[q])>1:self.ordered[q]=False
 def advance(self):
  assert not any(sum(x) for x in self.pools)
  self.emit('advance_turn');self.current=1-self.current;self.damage.clear();self.emit('untap_step',player=self.current)
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=False
 def rebound_run(self):
  c,m,p=self.csvid,self.mode,self.owner;fee=classify(self.oracle[self.name],c)['payment']
  if m in ('wrong_color','foe_only','own_only'):
   pool=[sum(fee),0,0,0,0,0] if m=='wrong_color' else fee;self.denied(pool);return
  self.fund(p,fee);self.rebound_target();self.emit('cast',ref='source',value=1);self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.pools[p]=list(ZERO);self.mana('assert_mana',p);self.emit('assert_unused_choices',value=0);self.emit('announce_spell',ref='source')
  if m=='countered':self.counter();return
  if m=='fizzle':
   self.invalidate('first');self.move('source','graveyard');self.state();return
  taking=m in ('rebound','retarget','walker','foreign_owner')
  self.effect_choices()
  if p==0 and taking:self.emit('choose_trigger',ref='source',player=p);self.deferred=True
  self.finish();self.move('source','exile');self.apply_effect();self.state()
  if c==EMERGE and m in ('protection','expiry'):
   self.emit('can_target_creature',ref='bolt',other='first',value=0);self.spell('sweep');self.move('second','graveyard');self.state()
   if m=='expiry':
    self.advance();self.emit('turn',player=self.current);self.emit('can_target_creature',ref='bolt',other='first',value=1);self.spell('bolt',target='first');self.damage['first']=3;self.state()
   return
  if m in ('creature','lethal','short_library','no_creature'):return
  self.advance();self.emit('upkeep_step',player=self.current);self.state()
  self.advance()
  if taking:self.rebound_target(second=True);self.effect_choices()
  self.emit('upkeep_step',player=p);self.deferred=False;self.emit('assert_unused_choices',value=0)
  if taking:self.move('source','graveyard');self.apply_effect(second=True)
  self.state();self.emit('turn',player=p)
  # A consumed or declined Rebound trigger never recurs on a later own upkeep.
  self.advance();self.emit('upkeep_step',player=self.current);self.advance();self.emit('upkeep_step',player=p);self.state()
 def run(self):
  self.begin()
  if self.csvid in (DIG,PITS,RITE,TEMPORAL):self.delve_run()
  else:self.rebound_run()
  if self.mode==MODES[self.csvid][0] and self.owner==0:
   run=list(self.steps);empty=('','','',0,0,0,0,0);self.steps=[('capture',*empty),*run,('record_state',*empty),('restore',*empty),*run,('assert_recorded_state',*empty)]
def trial(cid,name,v,rows,oracle):
 m,p=v.rsplit('_',1);b=Board(cid,name,m,int(p),rows,oracle);b.run();return b
def expand(name,cid,d,s,v,rows,oracle):
 require_variants(s,v);validate_witnesses(oracle,rows);zones={k:n for n,k in ZONES.items()};names={r['csvid']:n for n,r in rows.items()};cases=[]
 for variant in v:
  b=trial(cid,name,variant,rows,oracle);cases.append(dict(name=f'{PREFIX}_{cid}_{variant}',card=name,fixture='empty_main',seed=SEED,setup=[setup_record(r,zones,names) for r in b.setup],steps=[action(r,zones) for r in b.steps],_recipe=dict(family=FAMILY,version=2,variant=variant,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS.get(str(cid),[]))))
 return cases


# Exact followers are opt-in. The calibrated pilot Board and its116 bodies stay unchanged.
PILOT_IDS=frozenset(SOURCES)
TASIGUR,NAGA,INSIGHT,SWIPE,CENTER,VOID=14639,14659,11028,11077,14863,15060
SOURCES.update({TASIGUR:'fate_reforged.c',NAGA:'fate_reforged.c',INSIGHT:'rise_of_the_eldrazi.c',SWIPE:'rise_of_the_eldrazi.c',CENTER:'rise_of_the_eldrazi.c',VOID:'dragons_of_tarkir.c'})
MODES.update({TASIGUR:('delve','paid','partial','short_hand','empty_hand','countered','foreign_grave','wrong_color'),NAGA:('delve','paid','partial','one_target','zero_targets','own_targets','foe_targets','partial_invalid','countered','wrong_color'),INSIGHT:('rebound','changed_hand','empty_hand','one_card','countered','wrong_color','decline'),SWIPE:('rebound','retarget','foe_target','combat','expiry','countered','fizzle','wrong_color','decline'),CENTER:MODES[EMERGE],VOID:('rebound','retarget','own_target','noncreature','foreign_owner','lands_only','countered','fizzle','wrong_color','decline')})
HUMAN_ONLY.update({(INSIGHT,'decline'),(SWIPE,'decline'),(CENTER,'decline'),(VOID,'decline')})
GAPS.update({str(TASIGUR):['Automated discard choices are interchangeable Forest copies; human selection uses the existing real discard_policy1. No desired AI identity is asserted.'],str(NAGA):['Actual Cancel ends the native optional up-to target selector. Real untap steps establish each target controller next-untap skip and subsequent recovery, without setting tapped/history flags.'],str(INSIGHT):['The opponent target is real and its hand size changes through an ordinary opponent land play. No separate response window inside the upkeep free recast; no synthetic hand-cast history. The empty-hand control observes the initial paid result without imposing an AI optional recast decision.'],str(SWIPE):['Deathtouch is proved by actual combat killing an eight-toughness blocker with only four damage; there is no direct keyword alias. Free upkeep recast has no separate response window.'],str(CENTER):list(GAPS[str(EMERGE)]),str(VOID):['True-owner returns and free different-target recast use actual native actions. No extra response window inside that upkeep cast.']})
class FollowerBoard(Board):
 def build(self):
  c,m,p,q=self.csvid,self.mode,self.owner,self.foe;self.skip={}
  if c==CENTER:
   self.csvid=EMERGE
   try:Board.build(self)
   finally:self.csvid=CENTER
   return
  if m=='countered':self.add('counter','Counterspell',q,'hand')
  if m in ('fizzle','partial_invalid'):self.add('bounce','Unsummon',q,'hand')
  if c in (TASIGUR,NAGA):
   generic=5 if c==TASIGUR else 4
   count=0 if m in ('paid','foreign_grave') else 2 if m=='partial' else generic
   for i in range(count):self.add('grave'+str(i),'Mountain',p,'graveyard')
   for i in range(generic if m=='foreign_grave' else 2):self.add('foe_grave'+str(i),'Island',q,'graveyard')
   if c==TASIGUR:
    for i in range(0 if m=='empty_hand' else 1 if m=='short_hand' else 3):self.add('foe_hand'+str(i),'Forest',q,'hand')
   else:
    self.add('first','Grizzly Bears',q if m=='foe_targets' else p,'battlefield');self.add('second','Rumbling Baloth',p if m=='own_targets' else q,'battlefield')
  elif c==INSIGHT:
   for i in range(0 if m=='empty_hand' else 1 if m=='one_card' else 3):self.add('foe_hand'+str(i),'Forest',q,'hand')
   for i in range(12):self.add('draw_'+str(i),'Island',p,'library')
  elif c==SWIPE:
   self.add('first','Grizzly Bears',q if m=='foe_target' else p,'battlefield');self.add('second','Rumbling Baloth',q,'battlefield')
   if m=='combat':self.add('wall','Wall of Stone',q,'battlefield')
  elif c==VOID:
   if m=='lands_only':self.add('first','Forest',q,'battlefield')
   else:self.add('first','Fervor' if m=='noncreature' else 'Grizzly Bears',p if m=='own_target' else q,'battlefield',opponent_owned=m=='foreign_owner')
   if m not in ('lands_only',):self.add('second','Spellbook',q,'battlefield')
 def state(self):
  start=len(self.steps);Board.state(self)
  for i in range(start,len(self.steps)):
   s=self.steps[i]
   if s[0]=='assert_card' and s[1] in self.boost and s[3] in ('power','toughness'):
    amount=self.boost[s[1]][0 if s[3]=='power' else 1];self.steps[i]=(*s[:5],s[5]+amount,*s[6:])
 def advance(self):
  coming=1-self.current;kept=[r for r,n in self.skip.items() if n and self.objects[r]['zone']=='battlefield' and self.objects[r]['player']==coming];Board.advance(self);self.boost.clear()
  for r in kept:self.tapped[r]=True;self.skip[r]-=1
 def targets(self):
  if self.mode=='zero_targets':self.emit('choose_cancel_target',player=self.owner);return []
  selected=['first'] if self.mode=='one_target' else ['first','second']
  for r in selected:self.emit('choose_target',ref=r,player=self.owner)
  if self.mode=='one_target':self.emit('choose_cancel_target',player=self.owner)
  return selected
 def delve_run(self):
  c,m,p=self.csvid,self.mode,self.owner;fee=classify(self.oracle[self.name],c)['payment'];count=sum(r.startswith('grave') for r in self.objects)
  if m in ('wrong_color','foreign_grave'):
   pool=list(fee);pool[0]=sum(fee) if m=='wrong_color' else 0
   if m=='wrong_color':pool[1]=pool[2]=0
   self.denied(pool);return
  exile=min(count,fee[0]);pool=list(fee);pool[0]-=exile;self.fund(p,pool)
  if count:
   if sum(pool)==sum(fee):self.emit('choose_dialog',player=p,value=0)
   for i in range(exile):self.emit('choose_zone_card',player=p,value=self.rows['Mountain']['csvid'])
  selected=self.targets() if c==NAGA else []
  self.emit('cast',ref='source',value=1);self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.pools[p]=list(ZERO)
  for i in range(exile):self.move('grave'+str(i),'exile')
  self.mana('assert_mana',p);self.emit('assert_unused_choices',value=0);self.emit('announce_spell',ref='source');self.state()
  if m=='countered':self.counter();return
  if c==TASIGUR:self.emit('discard_policy',value=1)
  if m=='partial_invalid':self.invalidate('first');selected.remove('first')
  else:self.finish()
  self.move('source','graveyard')
  if c==TASIGUR:
   hand=[r for r,o in self.objects.items() if o['player']==self.foe and o['zone']=='hand']
   for r in hand[:2]:self.move(r,'graveyard')
  else:
   for r in selected:self.tapped[r]=True;self.skip[r]=1
  self.state()
  if c==NAGA:
   # Distinct real controller untaps, then each controller's following recovery.
   for i in range(4):self.advance();self.state()
 def rebound_target(self,second=False):
  c,m,p=self.csvid,self.mode,self.owner
  if c==CENTER:
   self.emit('choose_target',ref='second' if second and m=='retarget' else 'first',player=p)
  elif c==INSIGHT:return # GS_CAN_ONLY_TARGET_OPPONENT assigns its real opponent automatically.
  elif c==SWIPE:
   # This pinned callback invokes generic_spell twice during actual EVENT_CAST.
   # Both presentation requests select the same one intended Oracle target.
   r='second' if second and m=='retarget' else 'first'
   for _ in range(2):self.emit('choose_target',ref=r,player=p)
  else:self.emit('choose_target',ref='second' if second else 'first',player=p)
 def effect_choices(self):
  if self.csvid==CENTER:self.emit('choose_color',player=self.owner,value=4)
 def apply_effect(self,second=False):
  c,m=self.csvid,self.mode
  if c==INSIGHT:
   amount=sum(o['zone']=='hand' and o['player']==self.foe for o in self.objects.values());self.draw(self.owner,amount)
  elif c==SWIPE:self.boost['second' if second and m=='retarget' else 'first']=(2,0)
  elif c==VOID:self.move('second' if second else 'first','hand')
 def combat(self):
  self.emit('begin_attackers');self.emit('attack',ref='first',value=1);self.tapped['first']=True;self.emit('finish_attackers');self.finish();self.emit('begin_blockers');self.emit('block',ref='wall',other='first',value=1);self.emit('advance_combat');self.emit('combat_damage');self.finish();self.emit('end_combat');self.move('wall','graveyard');self.state()
 def rebound_run(self):
  c,m,p=self.csvid,self.mode,self.owner;fee=classify(self.oracle[self.name],c)['payment']
  if m in ('wrong_color','foe_only','lands_only'):
   pool=[sum(fee),0,0,0,0,0] if m=='wrong_color' else fee
   if m=='lands_only':self.emit('can_cast',ref='source',value=0)
   self.denied(pool);return
  if m=='combat':self.advance();self.advance();self.emit('turn',player=p)
  self.fund(p,fee);self.rebound_target();self.emit('cast',ref='source',value=1);self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.pools[p]=list(ZERO);self.mana('assert_mana',p);self.emit('assert_unused_choices',value=0);self.emit('announce_spell',ref='source')
  if m=='countered':self.counter();return
  if m=='fizzle':self.invalidate('first');self.move('source','graveyard');self.state();return
  taking=m in ('rebound','retarget','foreign_owner','changed_hand')
  self.effect_choices()
  if p==0 and taking:self.emit('choose_trigger',ref='source',player=p);self.deferred=True
  self.finish();self.move('source','exile');self.apply_effect();self.state()
  if c==CENTER and m in ('protection','expiry'):
   self.emit('can_target_creature',ref='bolt',other='first',value=0);self.spell('sweep');self.move('second','graveyard');self.state()
   if m=='expiry':self.advance();self.emit('turn',player=self.current);self.emit('can_target_creature',ref='bolt',other='first',value=1);self.spell('bolt',target='first');self.damage['first']=3;self.state()
   return
  if c==SWIPE and m=='combat':self.combat();return
  if c==SWIPE and m=='expiry':self.advance();self.state();return
  if m in ('empty_hand','one_card','foe_target','own_target','noncreature'):return
  self.advance();self.emit('upkeep_step',player=self.current);self.state()
  if m=='changed_hand':
   self.emit('turn',player=self.current);self.emit('play_land',ref='foe_hand0',value=1);self.move('foe_hand0','battlefield');self.state()
  self.advance()
  if taking:self.rebound_target(second=True);self.effect_choices()
  self.emit('upkeep_step',player=p);self.deferred=False;self.emit('assert_unused_choices',value=0)
  if taking:self.move('source','graveyard');self.apply_effect(second=True)
  self.state();self.emit('turn',player=p)
  self.advance();self.emit('upkeep_step',player=self.current);self.advance();self.emit('upkeep_step',player=p);self.state()
 def run(self):
  self.begin()
  if self.csvid in (TASIGUR,NAGA):self.delve_run()
  else:self.rebound_run()
  if self.mode==MODES[self.csvid][0] and self.owner==0:
   run=list(self.steps);empty=('','','',0,0,0,0,0);self.steps=[('capture',*empty),*run,('record_state',*empty),('restore',*empty),*run,('assert_recorded_state',*empty)]
def trial(cid,name,v,rows,oracle):
 mode,p=v.rsplit('_',1);b=(Board if cid in PILOT_IDS else FollowerBoard)(cid,name,mode,int(p),rows,oracle);b.run();return b
