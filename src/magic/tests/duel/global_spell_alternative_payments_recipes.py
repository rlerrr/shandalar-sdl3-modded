"""Native persistent payment providers, real paid sources and hand casts."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import json
from death_counter_trigger_recipes import exact
from buyback_remaining_compositions_recipes import Board as PaidBoard
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from activated_graveyard_retrieval_recipes import setup_record,action
from recipes import cost_from_oracle

FAMILY='global_spell_alternative_payments';PREFIX='GlobalSpellAlternativePaymentsRecipe';SEED=9023
PROFILE=Path(__file__).with_name('data')/'global_spell_alternative_payments_wave9_profiles.json'
FIST,JODAH,ROOF,OMNI,ALUREN,DREAM=7056,18436,12057,12598,3076,3361
SOURCES=(FIST,JODAH,ROOF,OMNI,ALUREN,DREAM)
VARIANTS={FIST:('paid_0','paid_1'),JODAH:('paid_0','paid_1'),ROOF:('paid_0',),OMNI:('paid_0',),ALUREN:('bilateral_0',),DREAM:('bilateral_0',)}
WUBRG=[0,1,1,1,1,1]
GAPS=['Sparse paid-effect controls calibrate the actual casting helper and chooser transports before a full matrix. The whole pinned source records remain authoritative. These eight controls are not whole pilot closure.',
 'Independent normal-fee/removal/type/target/timing/short-color/additional-cost/counter/replay and Jodah Flying intentions remain staged for later authoring after actual calibration; no unexecuted effect or flag claim.',
 'Fist/Jodah actor1 deliberately omit normally affordable hand spells. Their control uses Scaled Wurm7G, which WUBRG cannot normally pay; no AI preference or cheap alternative choice is forced.',
 'Aluren/Dream Halls use an actual unique opponent legacy, creator identity and targets[0] source link via existing linked-legacy API. Ambiguous duplicate providers/cross-control replacement and interrupted nested casts stay held. No fabricated permission or direct callback dispatch.']

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())

def classify(r,c):
 p=profiles()['sources'].get(r.get('name',''))
 if c not in SOURCES or not p or p['registry']['csvid']!=c or not exact(p['oracle'],r) or r['layout']!='normal':raise ValueError('whole pinned payment-provider source required')
 return dict(csvid=c,model={FIST:'controller_WUBRG',JODAH:'controller_WUBRG_Flying',ROOF:'controller_Zombie_creature_zero',OMNI:'controller_hand_spell_free',ALUREN:'bilateral_MV3_creature_free_Flash',DREAM:'bilateral_shared_color_discard'}[c],printed_cost=r['mana_cost'],base=cost_from_oracle(r),oracle_text=r['oracle_text'],keywords=r['keywords'])

def variants(s):return list(VARIANTS[s['csvid']])

def require_variants(s,v):
 if not exact(v,variants(s)):raise ValueError('exact native-provider variant scope required')

def spec(d,r):
 p=profiles()['sources'].get(r.get('name','')) if r else None
 if not p:raise ValueError('source pin required')
 s=classify(r,p['registry']['csvid'])
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact version2 payment-provider declaration required')
 require_variants(s,d.get('variants'));return dict(s,family=FAMILY)

def validate_witnesses(o,rows):
 p=profiles()
 if set(p)!={'sources','witnesses'} or {v['registry']['csvid'] for v in p['sources'].values()}!=set(SOURCES):raise ValueError('complete six-provider profile required')
 for n,v in (p['sources']|p['witnesses']).items():
  if not exact(v,dict(oracle=o.get(n),registry=rows.get(n))) or rows[n]['kind']!='card' or o[n]['layout']!='normal':raise ValueError('whole source/witness drift '+n)
  if n in p['sources']:classify(o[n],rows[n]['csvid'])

class Board(PaidBoard):
 def build(self):
  for p in (0,1):
   for i,n in enumerate(('Forest','Island','Mountain','Plains')):self.add(f'deck_{p}_{i}',n,p,'library')
  name='Walking Corpse' if self.csvid==ROOF else 'Grizzly Bears' if self.csvid==ALUREN else 'Scaled Wurm'
  self.add('spell',name,self.owner,'hand')
  if self.csvid==DREAM:self.add('discard','Giant Growth',self.owner,'hand')
  if self.csvid in (ALUREN,DREAM):
   self.add('foe_spell',name,self.foe,'hand')
   if self.csvid==DREAM:self.add('foe_discard','Giant Growth',self.foe,'hand')

 def state(self):
  self.emit('assert_unused_choices',value=0);universe=sorted({self.rows[o['name']]['csvid'] for o in self.objects.values()})
  for p in (0,1):
   self.emit('assert_life',player=p,value=self.life[p]);self.mana('assert_mana',p,self.pools[p]);self.emit('assert_shuffle_count',player=p,value=self.shuffles[p])
   counts=Counter((self.rows[o['name']]['csvid'],'hand' if o['zone']=='pending' else o['zone']) for o in self.objects.values() if o['player']==p)
   for c in universe:
    for z,num in ZONES.items():self.emit('assert_zone_multiplicity',player=p,zone=num,index=c,value=counts[c,z])
   for i,r in enumerate(self.library[p]):self.emit('assert_zone_card',player=p,zone=2,index=i,value=self.rows[self.objects[r]['name']]['csvid'])
  for r,o in self.objects.items():
   if o['zone']!='battlefield':continue
   self.observe(r,'in_play',1);self.observe(r,'tapped',int(self.tapped[r]))
   if 'Creature' in self.oracle[o['name']]['type_line']:
    rec=self.oracle[o['name']];self.observe(r,'power',int(rec['power']));self.observe(r,'toughness',int(rec['toughness']));self.observe(r,'damage',0)

 def play_source(self):
  p=self.owner;self.fund(p,self.cost('source'));self.emit('cast',ref='source',value=1);self.emit('require_card',ref='source',prop='in_hand',value=0);self.pools[p]=list(ZERO);self.move('source','pending');self.emit('assert_stack',value=1);self.state();self.emit('announce_spell',ref='source');self.settle();self.move('source','battlefield');self.tapped['source']=False;self.emit('bind_permanent_copy',ref='source',player=p,value=self.csvid);self.state()

 def granted_cast(self,ref,actor,*,linked=False):
  self.emit('turn',player=actor);self.current=actor;fee=WUBRG if self.csvid in (FIST,JODAH) else ZERO;self.fund(actor,fee)
  if self.csvid==ROOF:
   self.emit('cast',ref=ref,value=1)
  else:
   self.emit('can_activate_linked_legacy' if linked else 'can_activate',ref='source',player=actor,index=0,value=1)
   self.emit('choose_zone_card',player=actor,value=self.rows[self.objects[ref]['name']]['csvid'])
   if self.csvid==DREAM:self.emit('choose_zone_card',player=actor,value=self.rows['Giant Growth']['csvid'])
   self.emit('activate_linked_legacy' if linked else 'activate',ref='source',player=actor,index=0,value=1)
  self.emit('require_card',ref=ref,prop='in_hand',value=0);self.pools[actor]=list(ZERO)
  if self.csvid==DREAM:self.move('foe_discard' if linked else 'discard','graveyard')
  # The native free-hand helper itself announces/finishes its child spell.
  # Do not invent another pending-spell announcement or stack-depth receipt.
  self.settle();self.move(ref,'battlefield');self.tapped[ref]=False;self.emit('bind_permanent_copy',ref=ref,player=actor,value=self.rows[self.objects[ref]['name']]['csvid']);self.state()

 def run(self):
  self.begin();self.play_source();self.granted_cast('spell',self.owner)
  if self.csvid in (ALUREN,DREAM):self.granted_cast('foe_spell',self.foe,linked=True)

def trial(c,n,v,rows,o):
 mode,p=v.rsplit('_',1);b=Board(c,n,mode,int(p),rows,o);b.run();return b

def transport(row,zones):
 if row[0]=='activate_response':return dict(op=row[0],ref=row[1],value=row[5])
 if row[0] in ('can_activate_linked_legacy','activate_linked_legacy'):
  return dict(op=row[0],ref=row[1],player=row[4],index=row[7],value=row[5])
 return action(row,zones)

def expand(n,c,d,s,chosen,rows,o):
 require_variants(s,chosen);validate_witnesses(o,rows);names={r['csvid']:n for n,r in rows.items()};zones={i:z for z,i in ZONES.items()};out=[]
 for v in chosen:
  b=trial(c,n,v,rows,o);out.append(dict(name=f'{PREFIX}_{c}_{v}',card=n,fixture='empty_main',seed=SEED,setup=[setup_record(r,zones,names) for r in b.setup],steps=[transport(r,zones) for r in b.steps],_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=list(GAPS))))
 return out

# Original eight controls dispatch through the identical class and metadata.
CONTROL_VARIANTS={c:tuple(v) for c,v in VARIANTS.items()}
COMMON=('normal_0','remove_0','two_sources_0','counter_provider_0','replay_0','empty_0')
EXTRA={FIST:('wrong_color_0','wrong_color_1','opponent_0','land_only_0','target_0','no_target_0','offturn_instant_0'),
 JODAH:('wrong_color_0','wrong_color_1','opponent_0','land_only_0','target_0','no_target_0','offturn_instant_0','flight_0'),
 ROOF:('paid_1','wrong_type_0','opponent_0'),
 OMNI:('paid_1','opponent_0','target_0','no_target_0','offturn_instant_0','flashback_0','additional_0'),
 ALUREN:('bilateral_1','too_large_0','noncreature_0','flash_0'),
 DREAM:('bilateral_1','wrong_color_0','one_card_0','colorless_0','multicolor_0','target_0','no_target_0','offturn_instant_0')}
VARIANTS={c:CONTROL_VARIANTS[c]+tuple(v for v in COMMON if c!=ROOF or v!='empty_0')+EXTRA[c] for c in SOURCES}
_control_trial=trial

class MatrixBoard(Board):
 def build(self):
  super().build();self.buffs={};p,q,m,c=self.owner,self.foe,self.mode,self.csvid
  def replace(ref,name,zone=None):
   i=next(i for i,r in enumerate(self.setup) if r[0]==ref);old=self.setup[i];self.setup[i]=(ref,old[1],ZONES[zone] if zone else old[2],self.rows[name]['csvid'],old[4]);self.objects[ref]['name']=name
   if zone:self.objects[ref]['zone']=zone
  def drop(ref):
   if ref in self.objects:self.setup[:]=[r for r in self.setup if r[0]!=ref];del self.objects[ref]
  if m in ('empty','land_only'):
   drop('spell');drop('discard')
   if m=='land_only':self.add('spell','Forest',p,'hand')
  if m=='two_sources':self.add('second','Fist of Suns' if c==JODAH else self.name,p,'hand')
  if m=='counter_provider':self.add('answer','Counterspell',q,'hand')
  if m=='remove':self.add('removal','Unsummon' if c==JODAH else 'Disenchant',q,'hand')
  if m=='opponent':self.add('foe_spell',self.objects['spell']['name'],q,'hand')
  if m=='wrong_type':replace('spell','Grizzly Bears')
  if m=='too_large':replace('spell','Hill Giant')
  if m=='noncreature':replace('spell','Giant Growth')
  if m=='wrong_color' and c==DREAM:replace('discard','Forest')
  if m=='one_card':drop('discard')
  if m=='colorless':replace('spell','Spellbook')
  if m=='multicolor':replace('spell','Raging Kavu')
  if m in ('target','no_target'):
   replace('spell','Shatter' if m=='no_target' and c==JODAH else 'Giant Growth')
   if c==DREAM:replace('discard','Scaled Wurm' if m=='target' else 'Giant Growth')
   if m=='target':self.add('target','Grizzly Bears',p,'battlefield')
  if m in ('flash','offturn_instant'):
   self.add('parent','Reach Through Mists',q,'hand')
   if m=='offturn_instant':
    replace('spell','Reach Through Mists')
    if c==DREAM:replace('discard','Counterspell')
  if m=='flashback':self.add('grave_spell','Think Twice',p,'graveyard')
  if m=='additional':replace('spell','Into the Roil');self.add('target','Grizzly Bears',q,'battlefield')
  if m=='flight':self.add('blocker','Runeclaw Bear',q,'battlefield')

 def cost(self,r):
  if self.oracle[self.objects[r]['name']]['mana_cost']=='{0}':return list(ZERO)
  return super().cost(r)

 def state(self):
  i=len(self.steps);super().state()
  for j in range(i,len(self.steps)):
   s=self.steps[j]
   if s[0]=='assert_card' and s[1] in self.buffs and s[3] in ('power','toughness'):
    self.steps[j]=(*s[:5],s[5]+self.buffs[s[1]],*s[6:])

 def ordinary(self,ref,actor,*,target=None):
  self.emit('turn',player=actor);self.current=actor;self.fund(actor,self.cost(ref))
  if target:self.emit('choose_target',ref=target,player=actor)
  self.emit('cast',ref=ref,value=1);self.emit('require_card',ref=ref,prop='in_hand',value=0);self.pools[actor]=list(ZERO);self.settle();rec=self.oracle[self.objects[ref]['name']];permanent=any(t in rec['type_line'] for t in ('Creature','Enchantment','Artifact'));self.move(ref,'battlefield' if permanent else 'graveyard');self.tapped[ref]=False
  if permanent:self.emit('bind_permanent_copy',ref=ref,player=actor,value=self.rows[rec['name']]['csvid'],index=1 if ref=='second' and rec['name']==self.name else 0)

 def grant(self,ref='spell',*,response=False):
  p,c,m=self.owner,self.csvid,self.mode;fee=list(WUBRG if c in (FIST,JODAH) else ZERO)
  if m=='additional':fee=[1,0,1,0,0,0]
  self.fund(p,fee)
  if c==ROOF:self.emit('cast',ref=ref,value=1)
  else:
   self.emit('choose_zone_card',player=p,value=self.rows[self.objects[ref]['name']]['csvid'])
   if c==DREAM:self.emit('choose_zone_card',player=p,value=self.rows[self.objects['discard']['name']]['csvid'])
   if m in ('target','additional'):self.emit('choose_target',ref='target',player=p)
   if m=='additional':self.emit('choose_dialog',player=p,value=0)
   self.emit('activate_response' if response else 'activate',ref='source',value=1)
  self.emit('require_card',ref=ref,prop='in_hand',value=0);self.pools[p]=list(ZERO)
  if c==DREAM:self.move('discard','graveyard')
  self.settle();rec=self.oracle[self.objects[ref]['name']];permanent=any(t in rec['type_line'] for t in ('Creature','Artifact','Enchantment'));self.move(ref,'battlefield' if permanent else 'graveyard');self.tapped[ref]=False
  if permanent:self.emit('bind_permanent_copy',ref=ref,player=p,value=self.rows[rec['name']]['csvid'],index=1 if ref=='second' and rec['name']==self.name else 0)
  if m=='target':self.buffs['target']=3
  if m=='additional':
   self.move('target','hand');self.emit('bind_hand_copy',ref='target',player=self.foe,value=self.rows['Grizzly Bears']['csvid']);self.draw(p)
  if m=='offturn_instant':self.draw(p)
  if response:self.move('parent','graveyard');self.draw(self.foe);self.pools[self.foe]=list(ZERO)
  self.state()

 def denied(self):
  p,c=self.owner,self.csvid;fee=list(WUBRG) if c in (FIST,JODAH) else list(ZERO)
  if self.mode=='wrong_color' and c in (FIST,JODAH):fee[3]=0;fee[0]=1
  self.fund(p,fee)
  if c==ROOF:self.emit('cast',ref='spell',value=0);self.observe('spell','in_hand',1)
  else:self.emit('can_activate',ref='source',value=0);self.emit('activate',ref='source',value=0)
  self.emit('assert_stack',value=0);self.state()

 def provider_counter(self):
  p,q=self.owner,self.foe;self.fund(p,self.cost('source'));self.emit('cast',ref='source',value=1);self.pools[p]=list(ZERO);self.move('source','pending');self.emit('announce_spell',ref='source');self.fund(q,self.cost('answer'));self.emit('cast_response',ref='answer',value=1);self.pools[q]=list(ZERO);self.emit('resolve_response');self.emit('refresh');self.move('source','graveyard');self.move('answer','graveyard');self.emit('assert_stack',value=0);self.state();self.fund(p,ZERO);self.emit('cast',ref='spell',value=0);self.observe('spell','in_hand',1);self.state()

 def remove_provider(self):
  p,q=self.owner,self.foe;self.ordinary('removal',q,target='source');self.move('source','hand' if self.csvid==JODAH else 'graveyard')
  if self.csvid==JODAH:self.emit('bind_hand_copy',ref='source',player=p,value=self.csvid)
  if self.csvid in (ALUREN,DREAM):self.emit('can_activate_linked_legacy',ref='source',player=q,index=0,value=0)
  self.emit('turn',player=p);self.current=p;self.fund(p,ZERO);self.emit('cast',ref='spell',value=0);self.observe('spell','in_hand',1);self.state();self.ordinary('spell',p);self.state()

 def flight(self):
  for _ in range(2):
   for p in (0,1):self.fund(p,ZERO)
   self.current=1-self.current;self.emit('advance_scheduled_turn',value=self.current);self.emit('untap_step',player=self.current)
  self.emit('turn',player=self.owner);self.emit('begin_attackers');self.emit('attack',ref='source',value=1);self.tapped['source']=True;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('block',ref='blocker',other='source',value=0);self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.life[self.foe]-=4;self.state()

 def run(self):
  self.begin();m,c,p,q=self.mode,self.csvid,self.owner,self.foe
  if m=='normal':self.ordinary('spell',p);self.state();self.play_source();return
  if m=='counter_provider':self.provider_counter();return
  self.play_source()
  if m in ('empty','land_only','wrong_color','wrong_type','too_large','noncreature','one_card','colorless','no_target'):self.denied();return
  if m=='opponent':
   self.emit('turn',player=q);self.current=q;self.fund(q,WUBRG if c in (FIST,JODAH) else ZERO);self.emit('cast',ref='foe_spell',value=0);self.observe('foe_spell','in_hand',1);self.state();return
  if m=='remove':self.remove_provider();return
  if m=='two_sources':
   if c==OMNI:self.grant('second')
   else:self.ordinary('second',p);self.state()
   self.grant();return
  if m=='flight':self.flight();return
  if m in ('flash','offturn_instant'):
   self.emit('turn',player=q);self.current=q;self.fund(q,self.cost('parent'));self.emit('cast',ref='parent',value=1);self.pools[q]=list(ZERO);self.move('parent','pending');self.emit('announce_spell',ref='parent');self.grant(response=True);return
  if m=='flashback':
   self.fund(p,[2,0,1,0,0,0]);self.emit('prepare_graveyard_abilities');self.emit('cast_graveyard',ref='grave_spell',value=1);self.pools[p]=list(ZERO);self.settle();self.move('grave_spell','exile');self.draw(p);self.state();return
  if m=='bilateral':self.granted_cast('spell',p);self.granted_cast('foe_spell',q,linked=True);return
  self.grant()

def trial(c,n,v,rows,o):
 if v in CONTROL_VARIANTS[c]:return _control_trial(c,n,v,rows,o)
 mode,p=v.rsplit('_',1);b=MatrixBoard(c,n,mode,int(p),rows,o);b.run()
 if mode=='replay':
  run=list(b.steps);blank=('','','',0,0,0,0,0);b.steps=[('capture',*blank),*run,('record_state',*blank),('restore',*blank),*run,('assert_recorded_state',*blank)]
 return b
