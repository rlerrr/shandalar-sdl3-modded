"""Whole pinned characteristic creature size rules."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle
FAMILY='conditional_team_and_lone_modifiers';PREFIX='ConditionalTeamAndLoneModifiersRecipe';SEED=9153
PROFILE=Path(__file__).parent/'data/conditional_team_and_lone_modifiers_wave9_profiles.json'
IDS={12540:'plains_bonus_activated_lifelink',10123:'red_haste_white_lifelink',6698:'equipped_bonus_vigilance',10828:'plains_first_strike_lifelink',11374:'equipped_first_strike_lifelink',14504:'white_or_black_lifelink',15088:'enchantment_bonus_lifelink',16152:'another_vampire_haste_printed_lifelink'}
MODES=('condition',)
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,printed_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),effect=IDS[c],printed_keywords=o['keywords'])
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in IDS or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole conditional mana source required')
 return parameters(o,c)
def variants(s):return [f'condition_{p}' for p in (0,1)]

def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or d.get('variants')!=variants(s):raise ValueError('Exact whole conditional mana matrix required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for n,p in profiles()[group].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned conditional mana source/witness '+n)









IDS={12398:'lone_lifelink',14879:'lone_deathtouch_lifelink',11624:'metalcraft_team',15695:'six_lands_self_and_land_creatures'}
LONE={12398,14879};FULL_MODES={c:() for c in IDS}
def variants(s):return [f'{k}_{p}' for k in ('condition','combat')+FULL_MODES[s['csvid']] for p in (0,1)]
class Board(Ledger):
 def build(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.animated=set();self.counter_bonus={};self.pump_bonus={};self.humility=False;self.source_artifact=False;self.source_ref_valid=True
  self.add('bear','Grizzly Bears',p,'hand' if k in ('zero','creature_added','foreign_only') else 'battlefield')
  self.add('blocker','Wall of Tanglecord' if c in LONE else 'Hill Giant',q,'battlefield')
  if c in LONE:
   if k in ('two','two_to_one','keyword_disabled'):self.add('other','Hill Giant',p,'battlefield')
   if k=='one_to_two':self.add('other','Hill Giant',p,'hand')
   if k=='foreign_only':self.add('foreign','Grizzly Bears',q,'battlefield')
   if k=='noncreature':self.add('book','Spellbook',p,'battlefield')
   if k=='two_to_one':self.add('answer','Murder',p,'hand')
   if k=='pending_extra':self.add('flash','Ashcoat Bear',p,'hand')
  if c==11624:
   count=2 if k in ('count_below','artifact_added','self_artifact','keyword_disabled') else 4 if k in ('count_above','many') else 0 if k=='zero' else 3
   for i,n in enumerate(('Spellbook','Bonesplitter','Hedron Crawler','Mind Stone')[:count]):
    r=f'artifact{i}';s=q if k=='foreign_resources' else p;z='hand' if k=='resources_hand' else 'graveyard' if k=='resources_grave' else 'battlefield';self.add(r,n,s,z)
    if z=='battlefield':self.tapped[r]=int(k in ('short_color','short_generic','resources_tapped'))
   if k=='artifact_added':self.add('added','Hedron Crawler',p,'hand')
   if k=='self_artifact':self.add('coating','Liquimetal Coating',p,'hand');self.add('answer','Boomerang',q,'hand')
  if c==15695:
   count=5 if k in ('count_below','land_added','mixed_foreign','animated_below') else 7 if k in ('count_above','many') else 0 if k=='zero' else 6
   for i in range(count):
    r=f'land{i}';n='Azorius Guildgate' if k=='nonbasic_lands' else 'Plains' if i==0 else 'Forest';s=q if k=='foreign_resources' else p;z='hand' if k=='resources_hand' else 'graveyard' if k=='resources_grave' else 'battlefield';self.add(r,n,s,z)
    if z=='battlefield':self.tapped[r]=1
   self.add('foreignland','Mountain',q,'battlefield')
   if k=='mixed_foreign':
    for i in range(6):self.add(f'extra_foreign{i}','Forest',q,'battlefield');self.tapped[f'extra_foreign{i}']=1
   if k=='land_added':self.add('added','Swamp',p,'hand')
   if k in ('combat','animated_below','animation_cleanup','multiple_sources'):self.add('animation','Natural Affinity',p,'hand')
  if k in ('source_bounced','source_replayed','resource_bounced','resource_replayed','pending_resource','counter_layer','pump_expiry'):self.add('answer','Boomerang',q,'hand')
  if k=='source_destroyed':self.add('answer','Disenchant' if c in LONE else 'Murder',q,'hand')
  if k=='resource_destroyed':self.add('answer','Disenchant' if c==11624 else 'Stone Rain',q,'hand')
  if k=='source_countered':self.add('counter','Counterspell',q,'hand')
  if k=='source_control_return':self.add('theft','Confiscate',q,'hand');self.add('return','Disenchant',p,'hand')
  if k=='multiple_sources':self.add('source2',self.name,p,'hand')
  if k in ('counter_layer','pump_expiry'):self.add('layer','Burst of Strength' if k=='counter_layer' else 'Giant Growth',p,'hand')
  if k=='humility':self.add('blank','Humility',p,'hand')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def cost(self,r):
  o=self.oracle[self.objects[r]['name']]
  return list(ZERO) if o['mana_cost']=='{0}' else cost_from_oracle(o)
 def is_creature(self,r):return 'Creature' in self.oracle[self.objects[r]['name']]['type_line'] or r in self.animated
 def count(self,p,kind):return sum(o['player']==p and o['zone']=='battlefield' and (self.is_creature(r) if kind=='Creature' else kind in self.oracle[o['name']]['type_line'] or kind=='Artifact' and r=='source' and self.source_artifact) for r,o in self.objects.items())
 def effects(self,r):
  out=[];target=self.objects[r]
  for e,o in self.objects.items():
   if o['name']!=self.name or o['zone']!='battlefield' or o['player']!=target['player'] or self.humility and self.csvid not in LONE:continue
   if self.csvid in LONE and self.count(o['player'],'Creature')==1:out.append((3,1) if self.csvid==12398 else (2,0))
   if self.csvid==11624 and self.count(o['player'],'Artifact')>=3:out.append((3,0))
   if self.csvid==15695 and self.count(o['player'],'Land')>=6 and (r==e or r in self.animated):out.append((2,2))
  return out
 def stats(self,r):
  o=self.oracle[self.objects[r]['name']];a,b=(1,1) if self.humility else (2,2) if r in self.animated else (int(o['power']),int(o['toughness']));v=self.counter_bonus.get(r,0)+self.pump_bonus.get(r,0)
  return a+sum(x[0] for x in self.effects(r))+v,b+sum(x[1] for x in self.effects(r))+v
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
  for r,o in self.objects.items():
   if o['zone']!='battlefield' or not self.is_creature(r):continue
   for prop,v in zip(('power','toughness','tapped'),(*self.stats(r),self.tapped[r])):
    if r=='source' and not self.source_ref_valid:self.emit('assert_matching_permanents',player=o['player'],index=self.csvid,prop=prop,value=v)
    else:self.emit('require_card',r,prop='in_play',value=1);self.observe(r,prop,v)
 def next_turn(self):
  assert self.wallet==[list(ZERO),list(ZERO)]
  self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current);self.animated.clear();self.pump_bonus.clear();self.source_artifact=False
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=0
  self.done()
 def enter_card(self,r):
  self.move(r,'battlefield');self.tapped[r]=int(self.objects[r]['name']=='Azorius Guildgate');n=self.objects[r]['name'];p=self.objects[r]['player'];count=sum(o['name']==n and o['zone']=='battlefield' and o['player']==p for o in self.objects.values());self.emit('bind_permanent_copy',r,player=p,value=self.rows[n]['csvid'],index=count-1);self.emit('require_card',r,prop='in_play',value=1)
 def permanent(self,r):self.cast_paid(r);self.settle();self.enter_card(r);self.done()
 def resource(self):return 'artifact1' if self.csvid==11624 else 'land0'
 def bounce(self,r):
  self.cast_paid('answer',targets=(r,));self.settle();self.move('answer','graveyard');self.move(r,'hand');self.counter_bonus.pop(r,None);self.pump_bonus.pop(r,None);self.done()
 def replay(self,r):
  self.emit('bind_hand',r,player=self.owner,value=self.rows[self.objects[r]['name']]['csvid'],index=-1)
  if 'Land' in self.oracle[self.objects[r]['name']]['type_line']:self.emit('play_land',r,value=1);self.enter_card(r);self.done()
  else:self.permanent(r)
 def animate(self):
  self.cast_paid('animation');self.settle();self.move('animation','graveyard');self.animated.update(r for r,o in self.objects.items() if o['zone']=='battlefield' and 'Land' in self.oracle[o['name']]['type_line']);self.done()
 def combat(self):
  c,p,q=self.csvid,self.owner,self.foe;self.next_turn();self.next_turn()
  if c==15695:self.animate()
  attackers=['bear'] if c in LONE else ['source','bear'] if c==11624 else ['source','land0'];power={r:self.stats(r)[0] for r in attackers};self.emit('begin_attackers')
  for r in attackers:self.emit('attack',r,value=1);self.tapped[r]=int(not(c==15695 and r=='source' and not self.humility))
  self.emit('finish_attackers');self.settle();self.emit('begin_blockers')
  if c!=15695:self.emit('block','blocker',other='bear' if c in LONE else 'source',value=1)
  self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat')
  if c in LONE:
   amount=power['bear'];enabled=bool(self.effects('bear'));dead=amount>=self.stats('blocker')[1] or c==14879 and enabled
   if enabled:self.life[p]+=amount
   if dead:self.move('blocker','graveyard');self.emit('require_card','blocker',prop='in_play',value=0)
   else:self.observe('blocker','damage',amount)
   self.observe('bear','damage',0)
  elif c==11624:self.move('blocker','graveyard');self.emit('require_card','blocker',prop='in_play',value=0);self.observe('source','damage',0);self.life[q]-=power['bear']
  else:self.life[q]-=sum(power.values())
  self.done()
 def run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if k in ('short_color','short_generic'):
   pool=self.cost('source');pool[0 if k=='short_generic' else next(i for i in range(1,6) if pool[i])]-=1;self.wallet[p]=pool;self.fund(p,pool);self.emit('cast','source',value=0);self.emit('require_card','source',prop='in_hand',value=1);self.done();return
  self.cast_paid('source');self.state()
  if k=='source_countered':self.cast_paid('counter',response=True);self.settle(response=True);self.move('source','graveyard');self.move('counter','graveyard');self.done();return
  if k=='pending_resource':self.cast_paid('answer',response=True,targets=(self.resource(),));self.settle(response=True);self.move('answer','graveyard');self.move(self.resource(),'hand')
  elif k=='pending_extra':self.cast_paid('flash',response=True);self.settle(response=True);self.enter_card('flash')
  else:self.settle()
  self.enter_card('source');self.done()
  if k=='creature_added':self.permanent('bear')
  if k=='one_to_two':self.permanent('other')
  if k=='two_to_one':self.cast_paid('answer',targets=('other',));self.settle();self.move('answer','graveyard');self.move('other','graveyard');self.done()
  if k=='artifact_added':self.permanent('added')
  if k=='land_added':self.replay('added')
  if k in ('source_bounced','source_replayed','resource_bounced','resource_replayed','counter_layer','pump_expiry'):
   target='source' if k.startswith('source_') else 'bear' if k in ('counter_layer','pump_expiry') else self.resource()
   if k in ('counter_layer','pump_expiry'):
    self.cast_paid('layer',targets=('bear',));self.settle();self.move('layer','graveyard');(self.counter_bonus if k=='counter_layer' else self.pump_bonus)['bear']=1 if k=='counter_layer' else 3;self.done();self.emit('cleanup');self.pump_bonus.clear();self.done();return
   self.bounce(target)
   if k.endswith('replayed'):self.replay(target)
  if k in ('source_destroyed','resource_destroyed'):
   target='source' if k=='source_destroyed' else self.resource();self.cast_paid('answer',targets=(target,));self.settle();self.move('answer','graveyard');self.move(target,'graveyard');self.done()
  if k=='source_control_return':
   self.cast_paid('theft',targets=('source',));self.settle();self.move('theft','battlefield');self.tapped['theft']=0;self.objects['source']['player']=q;self.source_ref_valid=False;self.emit('bind_permanent','theft',player=q,value=self.rows['Confiscate']['csvid'],index=-1);self.done();self.cast_paid('return',targets=('theft',));self.settle();self.move('return','graveyard');self.move('theft','graveyard');self.objects['source']['player']=p;self.done()
  if k=='multiple_sources':self.permanent('source2')
  if k=='self_artifact':
   self.permanent('coating');self.emit('choose_target','source',player=p);self.emit('activate','coating',value=1);self.tapped['coating']=1;self.emit('assert_stack',value=1);self.state();self.emit('assert_choices_consumed');self.settle();self.source_artifact=True;self.done();self.bounce('coating');self.emit('cleanup');self.source_artifact=False;self.done()
  if k=='humility':self.cast_paid('blank');self.settle();self.enter_card('blank');self.humility=True;self.done()
  if k in ('combat','keyword_disabled','multiple_sources','animated_below','animation_cleanup'):
   self.combat()
   if k=='animation_cleanup':self.emit('cleanup');self.animated.clear();self.done()
def operations(raw):
 for s in raw:
  if s[0]=='choose_activation_mode':yield dict(op=s[0],ref=s[1],player=s[4],mode_label=s[3],fallback_color=s[8],allow_auto_nonmana=bool(s[5]))
  elif s[0]=='require_activation_mode':yield dict(op=s[0],value=s[5])
  elif s[0]=='assert_counter':yield dict(op=s[0],ref=s[1],counter_kind=s[3],value=s[5])
  else:yield from inherited_operations([s])
def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  k,p=v.rsplit('_',1);b=Board(c,name,k,int(p),rows,oracle);b.run()
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=['Positive transport pilots only. Actual printed source spell fees and own physical permanents. Exactly-one own Grizzly Bears receives Homicidal3/1 or Deadly2/0 while an opposing Wall does not count toward that own-creature condition. Actual blocked combat gives lifelink5 or4, and Deadly deathtouch kills the0/6 Wall with only4 damage. Jor under exactly3 actual artifacts pumps self8/4, own Bear5/2 and own artifact creature Crawler3/1 while the opposing Giant stays3/3; real first-strike combat kills that Giant with source taking0, while Bear deals5. Sylvan under6 actual lands is4/5 and own nonland Bear stays2/2. A real paid Natural Affinity makes all lands creatures: own lands are4/4 and the opposing land2/2; real source4 damage attacks untapped, while animated land4 damage attacks tapped. No synthetic animation/type/keyword/history.'],untested_components=['Full zero/one/two and artifact/land threshold, foreign/noncreature/zone/tapped, actual source/resource add/remove/replay/control/lifecycle/cost, stacked source, counter/pump/cleanup and conditional/printed keyword matrices before enrollment. No discretionary allocation or raw availability Known.'])))
 return out



COMMON_FULL=('source_bounced','source_replayed','source_destroyed','source_countered','source_control_return','short_color','short_generic','counter_layer','pump_expiry')
FULL_MODES.update({c:COMMON_FULL for c in IDS})
for c in LONE:FULL_MODES[c]+=('zero','two','one_to_two','two_to_one','foreign_only','noncreature','creature_added','pending_extra','keyword_disabled','multiple_sources')
for c in (11624,15695):FULL_MODES[c]+=('zero','count_below','count_above','many','resources_hand','resources_grave','resources_tapped','foreign_resources','resource_bounced','resource_replayed','resource_destroyed','pending_resource','humility')
FULL_MODES[11624]+=('artifact_added','self_artifact','keyword_disabled')
FULL_MODES[15695]+=('land_added','nonbasic_lands','mixed_foreign','animated_below','animation_cleanup','multiple_sources')
_TeamPilotExpand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_TeamPilotExpand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if row['_recipe']['variant'].rsplit('_',1)[0] not in ('condition','combat'):
   row['_recipe']['covered_clauses']=d['oracle_text'].splitlines()+['Independent own exactly-one creature and three-artifact/six-land thresholds; current source controller, type/zone/foreign/tapped/many boundaries, real source/resource lifecycle and cost negatives, counter/pump cleanup and stacked source layers. Real paid global land animation distinguishes own land creatures from foreign lands and own ordinary creatures.']
   row['_recipe']['untested_components']=['Original16 pilot BODY/FULL rows retained. Actual blocked combat proves lifelink and deathtouch; multiple lifelink instances do not multiply life. Printed Jor first strike and Sylvan vigilance remain independent of thresholds. Multiple Sylvans each buff itself and every own land creature, not the other ordinary Sylvan. Metalcraft source-self inclusion uses real Coating, bounce and cleanup. No synthetic type/animation/keyword/history or AI allocation preference is Known.']
 return out
