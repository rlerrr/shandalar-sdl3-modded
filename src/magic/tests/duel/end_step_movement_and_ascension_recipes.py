"""Paid end-step movement, control, real quest buildup and selection pilots."""
from collections import Counter
from functools import lru_cache
import json
from pathlib import Path
from death_counter_trigger_recipes import exact
from recipes import cost_from_oracle
from end_step_resources_and_conditions_recipes import Board as ResourceBoard
from upkeep_mandatory_payments_recipes import ZONES,ZERO
from activated_graveyard_retrieval_recipes import setup_record,action as ordinary_action
from morph_creature_recipes import FACE_DOWN

FAMILY='end_step_movement_and_ascension'
PREFIX='EndStepMovementAndAscensionRecipe'
SEED=9008
PROFILE=Path(__file__).with_name('data')/'end_step_movement_and_ascension_wave9_profiles.json'
CLOSET,DOMESTICATION,ARCHMAGE,URN,MANABOND,WHISPERWOOD,VEIL,KYNAIOS=12332,10907,10495,9101,3510,14656,14189,16614
SOURCES={CLOSET:'avacyn_restored.c',DOMESTICATION:'rise_of_the_eldrazi.c',ARCHMAGE:'zendikar.c',URN:'lorwyn.c',MANABOND:'exodus.c',WHISPERWOOD:'fate_reforged.c',VEIL:'m15.c',KYNAIOS:'commander_2016.c'}
MODES={
 CLOSET:('blink_entry','reset','foreign_owner','decline','no_creature','foe_only','extra_activation','repeat','cast_short'),
 DOMESTICATION:('power3','power4','temporary4','opponent_end','remove_aura','fizzle','own_probe','no_target','cast_short'),
 ARCHMAGE:('two_draws','one_draw','foe_draw','offturn_two','quest5','replace','decline_replacement','remove_quests','decline_counter','cast_short'),
 URN:('three','two','low_toughness','pumped_toughness','decline','opponent_end','foreign_controller','foreign_owner','source_removed','cast_short'),
 MANABOND:('mixed','lands_only','no_lands','empty','decline','opponent_end','put_not_play','cast_short'),
 WHISPERWOOD:('manifest_creature','flip','flip_short','noncreature','artifact_top','empty','death_grant','token_negative','face_down_negative','foe_negative','expired','cast_short'),
 VEIL:('bonus','two_walkers','no_loyalty','loyalty','short','tapped','next_turn','foe_walker','cast_short'),
 KYNAIOS:('empty_foe','foe_decline_both_land','foe_decline_owner_no_land','foe_no_land','decline_owner','opponent_end','put_not_play','cast_short'),
}
PENDING_VARIANTS={URN:{'three_0','three_1','source_removed_0','source_removed_1'}}
HUMAN_ONLY={(CLOSET,'decline'),(ARCHMAGE,'decline_replacement'),(ARCHMAGE,'decline_counter'),(URN,'decline'),(MANABOND,'decline'),(KYNAIOS,'decline_owner')}
GAPS={str(MANABOND):['Native reveal_target_player_hand is informationally suppressed in headless mode. Actual hand-to-battlefield/graveyard effects are observed; visibility is not inferred from zones.'],str(WHISPERWOOD):['Actual attached manifest legacy executes paid turn-up, including off-turn permission. Independent special-action response/stack semantics are not claimed by this bridge.'],str(KYNAIOS):['Only actually intended legal land choices are queued. Missing opposite-player offers require independent movement/draw evidence, never an unused-choice-only classification.']}

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(record,csvid):
 p=profiles()['sources'].get(record.get('name',''))
 if csvid not in SOURCES or not p or p['registry']['csvid']!=csvid or not exact(record,p['oracle']):raise ValueError('complete pinned movement/ascension card required')
 return dict(csvid=csvid,printed_cost=[3,0,0,3,0,0] if csvid==7858 else cost_from_oracle(record),oracle_text=record['oracle_text'],keywords=record.get('keywords',[]))
def variants(shape):return [m+'_'+str(p) for m in MODES[shape['csvid']] for p in (0,1) if not(p==1 and (shape['csvid'],m) in HUMAN_ONLY) and m+'_'+str(p) not in PENDING_VARIANTS.get(shape['csvid'],set())]
def require_variants(shape,chosen):
 if not exact(chosen,variants(shape)):raise ValueError('complete distinct movement/ascension variants required')
def spec(d,record):
 p=profiles()['sources'].get(record.get('name','')) if record else None
 if not p:raise ValueError('pinned source required')
 s=classify(record,p['registry']['csvid'])
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=record['oracle_text']:raise ValueError('exact version2 whole-card declaration required')
 require_variants(s,d.get('variants'));return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 p=profiles()
 if set(p)!={'sources','witnesses','native_face_down_observer'} or {v['registry']['csvid'] for v in p['sources'].values()}!=set(SOURCES):raise ValueError('complete movement pins required')
 for n,v in (p['sources']|p['witnesses']).items():
  if not exact(oracle.get(n),v['oracle']) or not exact(rows.get(n),v['registry']) or v['registry']['kind']!='card' or oracle[n]['layout']!=('token' if n in {'Soldier','Angel','Zombie','Goblin','Gremlin','Warrior'} else 'normal'):raise ValueError('movement pin changed: '+n)
  if n in p['sources']:classify(oracle[n],v['registry']['csvid'])
 r=p['native_face_down_observer']
 if r['csvid']!=FACE_DOWN or not exact(rows.get(r['name']),r):raise ValueError('real face-down observer changed')

class Board(ResourceBoard):
 def __init__(self,*args):
  super().__init__(*args);self.hidden=set();self.tokens=set();self.quest=0;self.drawn=[0,0];self.loyalty={};self.loyalty_used=[False,False];self.linked=[];self.rebind=[];self.granted=set();self.serial=0
 def deck(self,p,names=None):
  for i,n in enumerate(names or ('Forest','Island','Plains','Mountain')*4):self.add(f'deck_{p}_{i}',n,p,'library')
 def display(self,r):return FACE_DOWN if r in self.hidden and self.objects[r]['zone']=='battlefield' else self.rows[self.objects[r]['name']]['csvid']
 def draw(self,p,n=1):
  for _ in range(n):super().draw(p,1)
  self.drawn[p]+=n
 def state(self):
  for ref,player in self.rebind:self.emit('bind_permanent_copy',ref=ref,player=player,value=self.display(ref),index=0)
  self.rebind=[];self.emit('assert_unused_choices',value=0)
  universe={self.rows[o['name']]['csvid'] for o in self.objects.values()}|({FACE_DOWN} if self.csvid==WHISPERWOOD else set())
  ambiguous=self.csvid==PORTAL and self.mode=='sacrifice_both' and self.owner==1
  for p in (0,1):
   self.emit('assert_life',player=p,value=self.life[p]);self.mana('assert_mana',p,self.pools[p]);self.emit('assert_shuffle_count',player=p,value=self.shuffles[p]);counts=Counter((self.display(r),o['zone']) for r,o in self.objects.items() if o['player']==p)
   for cid in sorted(universe):
    if ambiguous and p==1 and cid in (PORTAL,self.rows['Spellbook']['csvid']):continue
    for z,code in ZONES.items():self.emit('assert_zone_multiplicity',player=p,zone=code,index=cid,value=counts[cid,z])
   if ambiguous and p==1:
    for z,code in ZONES.items():
     if z!='battlefield':self.emit('assert_zone',player=p,zone=code,value=sum(o['zone']==z and o['player']==p for o in self.objects.values()))
   if self.ordered[p]:
    for i,r in enumerate(self.library[p]):self.emit('assert_zone_card',player=p,zone=2,index=i,value=self.rows[self.objects[r]['name']]['csvid'])
  for r,o in self.objects.items():
   if o['zone']!='battlefield':continue
   self.observe(r,'in_play',1);self.observe(r,'tapped',int(self.tapped[r]));rec=self.oracle[o['name']]
   if r in self.hidden:
    self.observe(r,'csvid',FACE_DOWN);self.observe(r,'power',2);self.observe(r,'toughness',2)
    for prop,value in (('color',0),('artifact',0)):self.emit('assert_matching_permanents',player=o['player'],index=FACE_DOWN,prop=prop,value=value)
   elif 'Creature' in rec['type_line']:
    base=(1,1) if r in self.tokens else (int(rec['power']),int(rec['toughness']));bp,bt=self.boost.get(r,(0,0));self.observe(r,'power',base[0]+self.counters[r]+bp);self.observe(r,'toughness',base[1]+self.counters[r]+bt)
   if self.counters[r]:self.emit('assert_counter',ref=r,prop='plus1',value=self.counters[r])
   if r in self.tokens:
    for prop,value in (('token',1),('color',32),('subtype_Soldier',1)):self.emit('assert_matching_permanents',player=o['player'],index=self.rows['Soldier']['csvid'],prop=prop,value=value)
   if r in self.loyalty:self.emit('assert_counter',ref=r,prop='loyalty',value=self.loyalty[r])
  if self.csvid==ARCHMAGE and self.objects['source']['zone']=='battlefield':self.emit('assert_counter',ref='source',prop='quest',value=self.quest)
 def paid(self,ref,*,target=None,player_target=None,choices=None):
  actor=self.objects[ref]['player'];fee=self.cost(ref);record=self.oracle[self.objects[ref]['name']]
  # Library entries are zone indexes, not persistent hand-slot references.
  # Bind the actual drawn card before using the normal paid-cast entry point.
  if any(s[0]==ref and s[2]==ZONES['library'] for s in self.setup):
   same=[r for r,o in self.objects.items() if o['zone']=='hand' and o['player']==actor and o['name']==self.objects[ref]['name']];self.emit('bind_hand_copy',ref=ref,player=actor,value=self.rows[record['name']]['csvid'],index=same.index(ref))
  self.fund(actor,fee)
  # The production casting path consults EVENT_CAN_CAST only for mask 0x3c.
  # Its raw callback query is not ordinary Creature/Artifact availability.
  if not any(t in record['type_line'] for t in ('Creature','Artifact')):self.emit('require_can_cast',ref=ref,value=1)
  if target:self.emit('choose_target',ref=target,player=actor)
  if player_target is not None:self.emit('choose_player',player=actor,value=player_target)
  self.emit('cast',ref=ref,value=1);self.emit('assert_stack',value=1);self.pools[actor]=list(ZERO);self.mana('assert_mana',actor)
  if choices:choices()
  self.resolve();rec=self.oracle[self.objects[ref]['name']];self.move(ref,'battlefield' if any(t in rec['type_line'] for t in ('Creature','Artifact','Enchantment','Planeswalker','Land')) else 'graveyard')
  if 'Planeswalker' in rec['type_line']:self.loyalty[ref]=int(rec['loyalty'])
 def source(self,target=None):
  if self.mode=='cast_short':
   fee=self.cost('source');fee[next(i for i,n in enumerate(fee) if n)]-=1;self.fund(self.owner,fee);self.emit('cast',ref='source',value=0);self.observe('source','in_hand',1);self.state();return False
  self.paid('source',target=target)
  if self.csvid==DOMESTICATION:self.control('host',self.owner)
  self.state();return True
 def optional(self):
  if self.owner==0:self.emit('choose_trigger_source',ref='source',player=0)
 def control(self,ref,p):self.objects[ref]['player']=p;self.rebind.append((ref,p))
 def manifest(self):
  if not self.library[self.owner]:return []
  r=self.library[self.owner][0];self.move(r,'battlefield');self.objects[r]['player']=self.owner;self.hidden.add(r);self.tapped[r]=False;self.counters[r]=0;return [r]
 def bind_hidden(self,refs):
  for r in refs:self.emit('bind_permanent',ref=r,player=self.owner,value=FACE_DOWN,index=-1)
 def expected_end(self):
  new=[]
  if self.objects['source']['zone']!='battlefield':return new
  own=self.current==self.owner;c,m=self.csvid,self.mode
  if c==CLOSET and own and m!='decline' and 'host' in self.objects and self.objects['host']['zone']=='battlefield' and self.objects['host']['player']==self.owner:
   self.optional();self.emit('choose_target',ref='host',player=self.owner);self.counters['host']=0;self.boost.pop('host',None);self.tapped['host']=False;self.rebind.append(('host',self.owner))
   if self.objects['host']['name']=='Elvish Visionary':self.draw(self.owner)
  elif c==DOMESTICATION and own and self.objects['host']['zone']=='battlefield':
   power=int(self.oracle[self.objects['host']['name']]['power'])+self.counters['host']+self.boost.get('host',(0,0))[0]
   if power>=4:self.move('source','graveyard');self.control('host',self.foe)
  elif c==ARCHMAGE and self.drawn[self.owner]>=2 and m!='decline_counter':self.optional();self.quest+=1
  elif c==URN and len(self.linked)>=3:
   self.move('source','graveyard')
   for r in self.linked:self.move(r,'battlefield');self.objects[r]['player']=self.true_owner[r];self.counters[r]=0;self.boost.pop(r,None);self.tapped[r]=False;self.rebind.append((r,self.true_owner[r]))
   self.linked=[]
  elif c==MANABOND and own and m!='decline':
   self.optional()
   for r,o in list(self.objects.items()):
    if o['zone']=='hand' and o['player']==self.owner:
     if 'Land' in self.oracle[o['name']]['type_line']:self.move(r,'battlefield');self.tapped[r]='enters tapped' in self.oracle[o['name']]['oracle_text']
     else:
      if self.owner==0 and m not in ('mixed','no_lands','put_not_play'):self.emit('choose_zone_card',player=0,value=self.rows[o['name']]['csvid'])
      self.move(r,'graveyard')
  elif c==WHISPERWOOD and own:new=self.manifest()
  elif c==VEIL and own and not self.loyalty_used[self.owner]:self.life[self.owner]-=2
  elif c==KYNAIOS and own:
   self.draw(self.owner)
   for p in (self.current,1-self.current):
    lands=[r for r,o in self.objects.items() if o['zone']=='hand' and o['player']==p and 'Land' in self.oracle[o['name']]['type_line']]
    put=p==self.owner and bool(lands) and m!='decline_owner'
    hand=any(o['zone']=='hand' and o['player']==p for o in self.objects.values())
    if hand:self.emit('choose_zone_card' if put else 'choose_zone',player=p if p==self.owner else -1,value=self.rows[self.objects[lands[0]]['name']]['csvid'] if put else -1)
    if put:self.move(lands[0],'battlefield');self.tapped[lands[0]]='enters tapped' in self.oracle[self.objects[lands[0]]['name']]['oracle_text']
    elif p!=self.owner:self.draw(p)
  return new
 def end(self):
  assert not any(sum(p) for p in self.pools);new=self.expected_end();self.emit('advance_turn');self.current=1-self.current;self.serial+=1;self.boost.clear();self.drawn=[0,0];self.loyalty_used=[False,False];self.granted.clear();self.bind_hidden(new);self.state()
 def ready(self):
  self.emit('untap_step',player=self.current)
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=False
  self.emit('turn',player=self.current);self.state()
 def next_own(self):
  if self.current==self.owner:self.end()
  self.end();self.ready()
 def spell_draw(self,ref,n=1):
  def optional_plans():
   if self.csvid==ARCHMAGE and self.owner==1 and self.mode in ('quest5','replace','remove_quests'):
    for r in self.library[self.owner][:n]:self.emit('choose_optional_zone',player=self.owner,value=self.rows[self.objects[r]['name']]['csvid'])
  self.paid(ref,choices=optional_plans);self.draw(self.objects[ref]['player'],n);self.state()
 def prepare(self):
  c,m=self.csvid,self.mode
  if c==ARCHMAGE and m in ('quest5','replace','decline_replacement','remove_quests'):
   names=('Grizzly Bears','Elvish Mystic','Runeclaw Bear','Suntail Hawk')*3+('Forest','Island','Sol Ring')
   self.deck(self.owner,names);self.deck(self.foe)
   for i in range(6):self.add('draw'+str(i),'Divination' if i%2==0 else 'Counsel of the Soratami',self.owner,'hand')
   self.add('last_draw','Weave Fate',self.owner,'hand')
   if m=='remove_quests':self.add('hexmage','Vampire Hexmage',self.owner,'battlefield')
  else:
   for p in (0,1):
    names=(('Giant Growth','Forest','Island','Plains')*4 if c==KYNAIOS and p==self.owner else ('Hill Giant','Forest','Island','Plains')*4 if c==WHISPERWOOD and p==self.owner else None)
    if not(c==WHISPERWOOD and m=='empty' and p==self.owner):self.deck(p,names)
  if c==CLOSET:
   if m not in ('no_creature','cast_short'):
    if m in ('blink_entry','reset','repeat','decline'):self.add('host','Elvish Visionary',self.owner,'hand')
    else:self.add('host','Grizzly Bears',self.foe if m=='foe_only' else self.owner,'battlefield',opponent_owned=m=='foreign_owner')
   if m=='reset':self.add('growth_counter','Hunger of the Howlpack',self.owner,'hand');self.add('icy','Icy Manipulator',self.owner,'battlefield')
   if m=='foreign_owner':self.add('bounce','Unsummon',self.foe,'hand')
  elif c==DOMESTICATION:
   if m=='no_target':self.add('wrong','Sol Ring',self.foe,'battlefield')
   else:self.add('host','Rumbling Baloth' if m=='power4' else 'Hill Giant',self.foe,'battlefield')
   if m=='own_probe':self.add('own_host','Hill Giant',self.owner,'battlefield')
   if m in ('temporary4','opponent_end'):self.add('pump','Giant Growth' if m=='temporary4' else 'Hunger of the Howlpack',self.owner,'hand')
   if m=='remove_aura':self.add('removal','Disenchant',self.foe,'hand')
   if m=='fizzle':self.add('bounce','Unsummon',self.foe,'hand')
  elif c==ARCHMAGE and m not in ('quest5','replace','decline_replacement','remove_quests','cast_short'):
   self.add('draw_spell','Weave Fate' if m in ('two_draws','foe_draw','offturn_two','decline_counter') else 'Reach Through Mists',self.foe if m=='foe_draw' else self.owner,'hand')
  elif c==URN:
   count=3 if m in ('three','opponent_end','source_removed') else 2 if m=='two' else 1
   for i in range(count):self.add('victim'+str(i),'Hill Giant' if m=='low_toughness' else 'Grizzly Bears' if m=='pumped_toughness' else ('Rumbling Baloth','Spined Wurm','Scaled Wurm')[i],self.foe if m=='foreign_controller' else self.owner,'battlefield',opponent_owned=m in ('foreign_controller','foreign_owner'));self.add('kill'+str(i),'Murder',self.owner if m=='foreign_controller' else self.foe,'hand')
   if m=='pumped_toughness':self.add('pump','Giant Growth',self.owner,'hand')
   if m=='source_removed':self.add('removal','Disenchant',self.foe,'hand')
  elif c==MANABOND:
   if m not in ('empty','opponent_end','cast_short'):
    if m!='no_lands':self.add('land','Forest',self.owner,'hand');self.add('land2','Island',self.owner,'hand')
    if m!='lands_only':self.add('nonland','Lightning Bolt',self.owner,'hand')
   if m=='opponent_end':self.add('bell','Temple Bell',self.owner,'battlefield')
   if m=='put_not_play':self.add('horn','Horn of Greed',self.owner,'hand')
  elif c==WHISPERWOOD:
   if m in ('noncreature','artifact_top'):
    self.objects['deck_'+str(self.owner)+'_0']['name']='Giant Growth' if m=='noncreature' else 'Sol Ring';i=next(i for i,s in enumerate(self.setup) if s[0]=='deck_'+str(self.owner)+'_0');r,p,z,_,state=self.setup[i];self.setup[i]=(r,p,z,self.rows[self.objects[r]['name']]['csvid'],state)
   if m in ('death_grant','expired'):self.add('victim','Grizzly Bears',self.owner,'battlefield');self.add('kill','Murder',self.foe,'hand')
   if m=='foe_negative':self.add('victim','Grizzly Bears',self.foe,'battlefield');self.add('kill','Murder',self.owner,'hand')
   if m=='token_negative':self.add('raise','Raise the Alarm',self.owner,'hand');self.add('kill','Shock',self.foe,'hand')
   if m=='face_down_negative':self.add('kill','Shock',self.foe,'hand')
  elif c==VEIL:
   if m in ('bonus','two_walkers','loyalty','next_turn','foe_walker'):self.add('walker','Jace Beleren',self.foe if m=='foe_walker' else self.owner,'hand')
   if m=='two_walkers':self.add('walker2','Chandra Nalaar',self.owner,'hand')
  elif c==KYNAIOS:
   if m in ('foe_decline_both_land','foe_no_land','decline_owner','put_not_play'):self.add('land','Forest',self.owner,'hand')
   if m in ('foe_decline_both_land','foe_decline_owner_no_land'):self.add('foe_land','Forest',self.foe,'hand')
   if m in ('foe_no_land','opponent_end','put_not_play'):self.add('foe_spell','Shock',self.foe,'hand')
   if m=='put_not_play':self.add('horn','Horn of Greed',self.owner,'hand')
 def start(self,target=None):
  self.prepare();self.emit('set_budget',value=1000000)
  for p in (0,1):self.fund(p,ZERO)
  self.emit('present_ai_dialogs',value=1);self.emit('turn',player=self.owner)
  if self.csvid in (MANABOND,KYNAIOS) and self.mode=='put_not_play':self.paid('horn')
  return self.source(target)
 def closet(self):
  if not self.start():return
  if 'host' in self.objects and self.objects['host']['zone']=='hand':self.paid('host');self.draw(self.owner);self.state()
  if self.mode=='extra_activation':self.fund(self.owner,[4,0,0,0,0,0]);self.emit('can_activate',ref='source',value=0);self.state();return
  if self.mode=='reset':
   self.paid('growth_counter',target='host');self.counters['host']=1;self.fund(self.owner,[1,0,0,0,0,0]);self.emit('choose_target',ref='host',player=self.owner);self.emit('activate',ref='icy',value=1);self.pools[self.owner]=list(ZERO);self.tapped['icy']=True;self.resolve();self.tapped['host']=True;self.state()
  self.end()
  if self.mode=='repeat':self.end();self.end()
  if self.mode=='foreign_owner':self.paid('bounce',target='host');self.move('host','hand');self.state()
 def domestication(self):
  self.prepare();self.emit('set_budget',value=1000000)
  for p in (0,1):self.fund(p,ZERO)
  self.emit('present_ai_dialogs',value=1);self.emit('turn',player=self.owner)
  if self.mode in ('own_probe','no_target'):
   self.fund(self.owner,self.cost('source'));self.emit('can_target_creature',ref='source',other='own_host',value=1) if self.mode=='own_probe' else self.emit('can_cast',ref='source',value=0);self.state();return
  if self.mode=='fizzle':
   self.fund(self.owner,self.cost('source'));self.emit('choose_target',ref='host',player=self.owner);self.emit('cast',ref='source',value=1);self.pools[self.owner]=list(ZERO);self.emit('announce_spell',ref='source');self.fund(self.foe,self.cost('bounce'));self.emit('choose_target',ref='host',player=self.foe);self.emit('cast_response',ref='bounce',value=1);self.pools[self.foe]=list(ZERO);self.emit('resolve_response');self.emit('refresh');self.emit('assert_unused_choices');self.emit('assert_stack');self.move('host','hand');self.move('source','graveyard');self.move('bounce','graveyard');self.state();return
  if not self.source('host'):return
  if self.mode=='temporary4':self.paid('pump',target='host');self.boost['host']=(3,3);self.state()
  if self.mode=='opponent_end':self.end();self.paid('pump',target='host');self.counters['host']=1;self.state();self.end();self.end();return
  if self.mode=='remove_aura':self.paid('removal',target='source');self.move('source','graveyard');self.control('host',self.foe);self.state()
  self.end()
 def archmage(self):
  if not self.start():return
  m=self.mode
  if m in ('quest5','replace','decline_replacement','remove_quests'):
   for i in range(5 if m=='quest5' else 6):
    refs=list(self.library[self.owner][:2]);self.spell_draw('draw'+str(i),2)
    for r in refs:self.paid(r)
    self.state();self.end()
    if i<(4 if m=='quest5' else 5):self.next_own()
   self.next_own()
   if m=='remove_quests':self.emit('choose_target',ref='source',player=self.owner);self.emit('activate',ref='hexmage',value=1);self.move('hexmage','graveyard');self.resolve();self.quest=0;self.state()
   replacing=m=='replace'
   targets=[self.library[self.owner][-1],self.library[self.owner][0]]
   def plans():
    if replacing:
     for r in targets:self.optional();self.emit('choose_zone_card',player=self.owner,value=self.rows[self.objects[r]['name']]['csvid'])
    elif self.owner==1:
     for r in self.library[self.owner][:2]:self.emit('choose_optional_zone',player=self.owner,value=self.rows[self.objects[r]['name']]['csvid'])
   self.paid('last_draw',choices=plans)
   if replacing:
    for r in targets:self.move(r,'hand');self.shuffles[self.owner]+=1
    self.ordered[self.owner]=False
   else:self.draw(self.owner,2)
   self.state();self.end();return
  if m=='offturn_two':self.end()
  self.spell_draw('draw_spell',1 if m=='one_draw' else 2);self.end()
 def urn(self):
  if not self.start():return
  m=self.mode
  if m=='opponent_end':self.end()
  count=3 if m in ('three','opponent_end','source_removed') else 2 if m=='two' else 1
  for i in range(count):
   ref='victim'+str(i)
   if m=='pumped_toughness':self.paid('pump',target=ref);self.boost[ref]=(3,3);self.state()
   eligible=m not in ('low_toughness','foreign_owner');accept=eligible and m!='decline'
   def plans():
    if eligible:self.emit('choose_zone_card' if accept else 'choose_zone',player=self.owner,value=self.rows[self.objects[ref]['name']]['csvid'] if accept else -1)
   self.paid('kill'+str(i),target=ref,choices=plans);self.move(ref,'exile' if accept else 'graveyard')
   if accept:self.linked.append(ref)
   self.state()
  if m=='source_removed':self.paid('removal',target='source');self.move('source','graveyard');self.state()
  self.end()
 def manabond(self):
  if self.owner==0 and self.mode=='empty':
   # The subject is available in the explicit test collection. Its native
   # callback nevertheless consults Standstill's unrelated challenge level.
   # Observe the actual funded casting boundary; do not claim unreachable EOT.
   self.prepare();self.emit('set_budget',value=1000000)
   for p in (0,1):self.fund(p,ZERO)
   self.emit('present_ai_dialogs',value=1);self.emit('turn',player=self.owner);self.emit('assert_card_available',index=self.csvid,value=1);self.fund(self.owner,self.cost('source'));self.emit('can_cast',ref='source',value=1);self.emit('cast',ref='source',value=1);self.emit('assert_stack',value=1);self.pools[self.owner]=list(ZERO);self.objects['source']['zone']='pending';self.observe('source','in_hand',0);self.state();return
  if self.owner==0 and self.mode in ('mixed','lands_only','no_lands','decline','opponent_end','put_not_play'):
   # Existing collection API, explicitly scoped workaround for rider tests.
   # This changes neither Manabond's printed rules nor the source callback.
   self.emit('set_card_available',index=5716,value=1);self.emit('assert_card_available',index=5716,value=1)
  if not self.start():return
  self.end()
  if self.mode=='opponent_end':self.emit('activate',ref='bell',value=1);self.tapped['bell']=True;self.resolve();self.draw(0);self.draw(1);self.state();self.end()
 def kill_manifest_target(self,ref):
  self.paid('kill',target=ref);eligible=ref in self.granted;self.hidden.discard(ref);self.move(ref,'gone' if ref in self.tokens else 'graveyard');new=self.manifest() if eligible else [];self.bind_hidden(new);self.state()
 def whisperwood(self):
  if not self.start():return
  m=self.mode
  if m in ('death_grant','expired','foe_negative','token_negative'):
   if m=='token_negative':
    self.paid('raise')
    for i in range(2):r='soldier'+str(i);self.objects[r]=dict(name='Soldier',player=self.owner,zone='battlefield');self.true_owner[r]=self.owner;self.tapped[r]=False;self.counters[r]=0;self.tokens.add(r);self.emit('bind_permanent_copy',ref=r,player=self.owner,value=self.rows['Soldier']['csvid'],index=i)
    self.state()
   self.granted={r for r,o in self.objects.items() if o['zone']=='battlefield' and o['player']==self.owner and r!='source' and r not in self.tokens and r not in self.hidden and 'Creature' in self.oracle[o['name']]['type_line']};self.emit('require_can_activate',ref='source',value=1);self.emit('activate',ref='source',value=1);self.move('source','graveyard');self.resolve();self.state()
   if m=='expired':self.end()
   self.kill_manifest_target('soldier0' if m=='token_negative' else 'victim');return
  self.end()
  if m in ('flip','flip_short','noncreature','artifact_top'):
   r=next(iter(self.hidden));fee=self.cost(r);allowed=m=='flip'
   if m=='flip_short':fee[0]-=1
   self.fund(self.owner,fee);self.emit('can_activate_granted_legacy',ref=r,index=self.csvid,value=int(allowed))
   if allowed:self.emit('activate_granted_legacy',ref=r,index=self.csvid,value=1);self.pools[self.owner]=list(ZERO);self.resolve();self.hidden.remove(r);self.rebind.append((r,self.owner))
   self.state()
  elif m=='face_down_negative':
   r=next(iter(self.hidden));self.emit('activate',ref='source',value=1);self.move('source','graveyard');self.resolve();self.state();self.kill_manifest_target(r)
 def walker_act(self,ref):
  p=self.objects[ref]['player'];jace=self.objects[ref]['name']=='Jace Beleren';self.emit('require_can_activate',ref=ref,value=1);self.emit('choose_activation_mode',ref=ref,player=p,prop='Both players draw' if jace else '1 damage',value=1)
  if not jace:self.emit('choose_player',player=p,value=1-p)
  self.emit('activate',ref=ref,value=1);self.emit('require_activation_mode',value=1);self.loyalty[ref]+=2 if jace else 1;self.loyalty_used[p]=True;self.resolve()
  if jace:self.draw(0);self.draw(1)
  else:self.life[1-p]-=1
  self.state()
 def veil_act(self):
  self.fund(self.owner,[4,0,0,0,0,0]);self.emit('require_can_activate',ref='source',value=1);self.emit('activate',ref='source',value=1);self.pools[self.owner]=list(ZERO);self.tapped['source']=True;self.resolve();self.state()
 def veil(self):
  if not self.start():return
  m=self.mode
  if m=='short':self.fund(self.owner,[3,0,0,0,0,0]);self.emit('can_activate',ref='source',value=0);self.state();return
  if m=='tapped':self.veil_act();self.emit('can_activate',ref='source',value=0);self.state();return
  if m=='foe_walker':self.end();self.emit('turn',player=self.current);self.paid('walker');self.walker_act('walker');self.veil_act();self.emit('can_activate',ref='walker',value=0);self.state();return
  if m!='no_loyalty':
   self.paid('walker');self.walker_act('walker')
   if m=='two_walkers':self.paid('walker2');self.walker_act('walker2')
  if m in ('bonus','two_walkers','next_turn'):
   self.veil_act();self.walker_act('walker');self.emit('can_activate',ref='walker',value=0)
   if m=='two_walkers':self.walker_act('walker2');self.emit('can_activate',ref='walker2',value=0)
  self.end()
  if m=='next_turn':self.next_own();self.walker_act('walker');self.emit('can_activate',ref='walker',value=0);self.state()
 def kynaios(self):
  if self.mode!='cast_short':self.emit('observe_search_filters',value=1)
  if not self.start():return
  self.end()
  if self.mode in ('foe_decline_both_land','foe_decline_owner_no_land'):self.emit('assert_offered_legal_card',index=self.rows['Forest']['csvid'],value=1)
  if self.mode=='opponent_end':self.end()
 def run(self):
  {CLOSET:self.closet,DOMESTICATION:self.domestication,ARCHMAGE:self.archmage,URN:self.urn,MANABOND:self.manabond,WHISPERWOOD:self.whisperwood,VEIL:self.veil,KYNAIOS:self.kynaios}[self.csvid]()
  if self.mode==MODES[self.csvid][0] and self.owner==0:
   run=list(self.steps);blank=('','','',0,0,0,0,0);self.steps=[('capture',*blank),*run,('record_state',*blank),('restore',*blank),*run,('assert_recorded_state',*blank)]

def trial(cid,name,v,rows,oracle):
 mode,p=v.rsplit('_',1);b=Board(cid,name,mode,int(p),rows,oracle);b.run();return b
def action(row,zones):
 op,ref,other,prop,p,value,z,index,color=row
 if op=='end_combat_step':return dict(op=op,value=value)
 if op in ('can_activate_granted_legacy','activate_granted_legacy'):return dict(op=op,ref=ref,index=index,value=value)
 return ordinary_action(row,zones)
def expand(name,cid,d,s,chosen,rows,oracle):
 require_variants(s,chosen);validate_witnesses(oracle,rows)
 if classify(oracle[name],cid)!={k:s[k] for k in ('csvid','printed_cost','oracle_text','keywords')}:raise ValueError('registered full movement source required')
 zones={v:k for k,v in ZONES.items()};names={r['csvid']:n for n,r in rows.items()};cases=[]
 for v in chosen:
  b=trial(cid,name,v,rows,oracle);cases.append(dict(name=f'{PREFIX}_{cid}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[setup_record(r,zones,names) for r in b.setup],steps=[action(r,zones) for r in b.steps],_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS.get(str(cid),[]))))
 return cases

# Additive followers. Pilot Board and its140 accepted bodies stay unchanged.
PILOT_IDS=set(SOURCES)
BLOOD,CRYSTAL,GLEAN,VAMPIRE,LUMINARCH,ONI,OBZEDAT,PORTAL,SWATH,SIREN=10510,2442,7858,2011,10599,7514,13019,7102,8995,227
DAWN,OATHCH,OATHLI,AXE,ATRAXA,SPY,INFEST,ADMIRAL,OBSESSION,REGNA=15507,15650,16166,16218,16588,16607,16715,17339,18181,18625
SOURCES.update({BLOOD:'zendikar.c',CRYSTAL:'mirage.c',GLEAN:'ravnica.c',VAMPIRE:'ice_age.c',LUMINARCH:'zendikar.c',ONI:'betrayers_of_kamigawa.c',OBZEDAT:'gatecrash.c',PORTAL:'fifth_dawn.c',SWATH:'future_sight.c',SIREN:'unlimited.c',DAWN:'commander_2015.c',OATHCH:'oath_of_the_gatewatch.c',OATHLI:'eldritch_moon.c',AXE:'eldritch_moon.c',ATRAXA:'commander_2016.c',SPY:'commander_2016.c',INFEST:'aether_revolt.c',ADMIRAL:'ixalan.c',OBSESSION:'rivals_of_ixalan.c',REGNA:'battlebond.c'})
MODES.update({BLOOD:('three_and_drain','one_loss','nondamage','cast_short'),CRYSTAL:('retained','plain','cast_short'),GLEAN:('qualified','black_payment','trample','cast_short'),VAMPIRE:('linked_control','survives','no_damage','cast_short'),LUMINARCH:('four_and_flight','loss','three_denied','cast_short'),ONI:('demon_removed','no_demon','foe_demon','cast_short'),OBZEDAT:('roundtrip_haste','decline','foreign_owner','cast_short'),PORTAL:('discard_both','sacrifice_both','draw_own','draw_foe','removed','cast_short'),SWATH:('player_and_discard','creature','foe_spell','ability','other_end','cast_short'),SIREN:('attack_and_destroy','own_turn','too_late','cast_short'),DAWN:('both','own_empty','foe_empty','decline','flight','cast_short'),OATHCH:('own_walker','foe_walker','reset','cast_short'),OATHLI:('own_walker','foe_walker','reset','cast_short'),AXE:('creature_hit','player_hit','no_damage','cast_short'),ATRAXA:('mixed_counter','decline','flying_vigilance','deathtouch_lifelink','cast_short'),SPY:('opponent_token','first_strike','cast_short'),INFEST:('foe_target','own_target','artifact_death','creature_artifact_death','cast_short'),ADMIRAL:('three_pirates','two_pirates','land_only','lord','cast_short'),OBSESSION:('hit_draw','other_attacker','no_attack','foreign_host','cast_short'),REGNA:('gain_and_partner','foe_gain','no_partner','decline_partner','flight','cast_short')})
HUMAN_ONLY|={(GLEAN,'trample'),(OBZEDAT,'decline'),(DAWN,'decline'),(ATRAXA,'mixed_counter'),(ATRAXA,'decline'),(REGNA,'decline_partner')}
OWNER_ONE_ONLY={(OBZEDAT,'foreign_owner'),(OBSESSION,'foreign_host')}
_pilot_variants=variants
def variants(shape):return [v for v in _pilot_variants(shape) if (shape['csvid'],v.rsplit('_',1)[0]) not in OWNER_ONE_ONLY or v.endswith('_1')]
GAPS.update({str(GLEAN):['Exact chosen Trample allocation is human0; automated allocation strategies are not baselined.'],str(ATRAXA):['Manual counter-selection positive/decline is human0. Both controllers have genuine full combat-keyword controls; automatic AI subset strategies are not asserted.'],str(REGNA):['Real native own-partner search, decline, missing-card and shuffle are covered. The callback has no printed target-player selection and always searches itself; opponent-target acceptance is held because conditional target/zone input cannot be faithfully expressed. Commander deck setup and multiplayer are not asserted.'],str(PORTAL):['Both actual discard and sacrifice choices are covered. Mixed empty-hand per-player choice presentation is held: the native tests source-controller hand for both players, while conditional dialog retirement is unavailable.'],str(OBZEDAT):['Foreign-owner return uses real initial human0 cast/declined optional exile, then opponent1 paid Control Magic. The opposite mirror would require an unoffered AI decline and is held.'],str(OBSESSION):['Foreign-host draw decline is observed with human0 host and automated Aura1. Other cross-controller positive optional-choice ownership needs conditional trigger input and is held.'],str(INFEST):['Gremlin token power/toughness/color/token identity are direct; the observer has no independent Gremlin subtype alias.']})

class FollowerBoard(Board):
 def __init__(self,*args):
  super().__init__(*args);self.phased=set();self.permanent_boost={};self.token_specs={};self.extra_counters={};self.gained=[0,0];self.entered_walkers=set();self.dead=[];self.vampire_marked=False;self.vampire_dead=False;self.vampire_linked=False;self.equipped=False;self.creature_hit=False;self.attacked=[False,False];self.damage={};self.return_pending=None;self.partner_accepted=False;self.pirate_hits=0;self.call_active=False;self.source_exiled=False
 def deck(self,p,names=None):super().deck(p,names or ('Forest',)*8)
 def cost(self,ref):
  if self.objects[ref]['name']=='Gleancrawler':return [3,3,0,0,0,0] if self.mode=='black_payment' else [3,0,0,3,0,0]
  return super().cost(ref)
 def lose(self,p,n):self.life[p]-=n;self.lost[p]+=n
 def gain(self,p,n):self.life[p]+=n;self.gained[p]+=n
 def state(self):
  self.emit('assert_unused_choices',value=0);universe={self.rows[o['name']]['csvid'] for o in self.objects.values()}
  token_name={LUMINARCH:'Angel',OATHLI:'Zombie',SPY:'Goblin',INFEST:'Gremlin',REGNA:'Warrior'}.get(self.csvid)
  if token_name:universe.add(self.rows[token_name]['csvid'])
  ambiguous=self.csvid==PORTAL and self.mode=='sacrifice_both' and self.owner==1
  for p in (0,1):
   self.emit('assert_life',player=p,value=self.life[p]);self.mana('assert_mana',p,self.pools[p]);self.emit('assert_shuffle_count',player=p,value=self.shuffles[p]);counts=Counter((self.rows[o['name']]['csvid'],o['zone']) for o in self.objects.values() if o['player']==p)
   self.emit('assert_zone',player=p,zone=1,value=sum(o['zone']=='battlefield' and o['player']==p for o in self.objects.values()))
   for cid in sorted(universe):
    if ambiguous and p==1 and cid in (PORTAL,self.rows['Spellbook']['csvid']):continue
    for z,code in ZONES.items():self.emit('assert_zone_multiplicity',player=p,zone=code,index=cid,value=counts[cid,z])
   if ambiguous and p==1:
    for z,code in ZONES.items():
     if z!='battlefield':self.emit('assert_zone',player=p,zone=code,value=sum(o['zone']==z and o['player']==p for o in self.objects.values()))
   if self.ordered[p]:
    for i,r in enumerate(self.library[p]):self.emit('assert_zone_card',player=p,zone=2,index=i,value=self.rows[self.objects[r]['name']]['csvid'])
  for ref,p in self.rebind:self.emit('bind_permanent_copy',ref=ref,player=p,value=self.rows[self.objects[ref]['name']]['csvid'],index=sum(1 for r in self.token_specs if r!=ref and self.objects[r]['zone']=='battlefield' and self.objects[r]['player']==p and self.objects[r]['name']==self.objects[ref]['name'] and list(self.objects).index(r)<list(self.objects).index(ref)))
  self.rebind=[]
  for r,o in self.objects.items():
   if o['zone']!='battlefield':continue
   if ambiguous and r in ('source','fodder1'):continue
   self.observe(r,'in_play',int(r not in self.phased));self.observe(r,'tapped',int(self.tapped[r]))
   if r in self.phased:continue
   rec=self.oracle[o['name']]
   if 'Creature' in rec['type_line']:
    bp,bt=self.token_specs[r]['stats'] if r in self.token_specs else (int(rec['power']),int(rec['toughness']));a=self.boost.get(r,(0,0));b=self.permanent_boost.get(r,(0,0));self.observe(r,'power',bp+self.counters[r]+a[0]+b[0]);self.observe(r,'toughness',bt+self.counters[r]+a[1]+b[1]);self.observe(r,'damage',self.damage.get(r,0))
   if self.counters[r]:self.emit('assert_counter',ref=r,prop='plus1',value=self.counters[r])
   if r in self.loyalty:self.emit('assert_counter',ref=r,prop='loyalty',value=self.loyalty[r])
   for kind,value in self.extra_counters.get(r,{}).items():self.emit('assert_counter',ref=r,prop=kind,value=value)
   if r in self.token_specs:
    data=self.token_specs[r]
    for prop,value in (('token',1),('color',data['color'])):self.emit('assert_matching_permanents',player=o['player'],index=self.rows[o['name']]['csvid'],prop=prop,value=value)
    if data.get('subtype'):self.emit('assert_matching_permanents',player=o['player'],index=self.rows[o['name']]['csvid'],prop='subtype_'+data['subtype'],value=1)
  if self.csvid in (BLOOD,LUMINARCH) and self.objects['source']['zone']=='battlefield':self.emit('assert_counter',ref='source',prop='quest',value=self.quest)
 def token(self,name,stats,color,p=None,count=1,subtype=None):
  p=self.owner if p is None else p;refs=[]
  for _ in range(count):
   r='created_'+str(len(self.token_specs));self.objects[r]=dict(name=name,player=p,zone='battlefield');self.true_owner[r]=p;self.tapped[r]=False;self.counters[r]=0;self.token_specs[r]=dict(stats=stats,color=color,subtype=subtype);self.rebind.append((r,p));refs.append(r)
  return refs
 def kill(self,ref):
  was=self.objects[ref].copy();self.move(ref,'gone' if ref in self.token_specs else 'graveyard');self.damage.pop(ref,None);self.permanent_boost.pop(ref,None)
  if ref not in self.token_specs and 'Creature' in self.oracle[was['name']]['type_line']:self.dead.append(ref)
 def begin(self):
  for p in (0,1):self.deck(p)
  self.build();self.emit('set_budget',value=1000000)
  for p in (0,1):self.fund(p,ZERO)
  self.emit('present_ai_dialogs',value=1);self.emit('turn',player=self.current)
 def play(self,*,target=None,choices=None):
  if self.mode=='cast_short':fee=self.cost('source');fee[next(i for i,n in enumerate(fee) if n)]-=1;self.fund(self.objects['source']['player'],fee);self.emit('cast',ref='source',value=0);self.observe('source','in_hand',1);self.state();return False
  self.paid('source',target=target,choices=choices);return True
 def haste(self,ref='source'):
  self.paid('haste',target=ref);self.draw(self.objects['haste']['player']);self.state()
 def combat(self,ref='source',*,blocker=None,illegal=None,power=None,first=False,vigilance=False,lifelink=False,draw=False):
  p=self.objects[ref]['player'];self.emit('begin_attackers');self.emit('attack',ref=ref,value=1);self.tapped[ref]=not vigilance;self.attacked[p]=True;self.observe(ref,'tapped',int(not vigilance));self.emit('finish_attackers');self.resolve();self.emit('begin_blockers')
  if illegal:self.emit('block',ref=illegal,other=ref,value=0)
  if blocker:self.emit('block',ref=blocker,other=ref,value=1)
  self.emit('advance_combat')
  if draw and self.owner==0:self.optional()
  self.emit('combat_damage');self.resolve();self.emit('end_combat');power=power if power is not None else int(self.oracle[self.objects[ref]['name']]['power'])+self.counters[ref]+self.permanent_boost.get(ref,(0,0))[0]
  if blocker:
   if self.csvid==VAMPIRE:self.damage[blocker]=power;self.vampire_marked=True
   else:self.kill(blocker)
   if self.csvid==AXE:self.creature_hit=True
  else:self.lose(1-p,power)
  if lifelink:self.gain(p,power)
  if draw:self.draw(self.owner)
  self.state()
 def end(self):
  # Physical damage expires in the actual cleanup before the next state read.
  self.damage.clear();super().end();self.lost=[0,0];self.gained=[0,0];self.entered_walkers.clear();self.dead=[];self.attacked=[False,False];self.pirate_hits=0
 def ready(self):
  self.emit('untap_step',player=self.current)
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.phased.discard(r);self.tapped[r]=False
  self.emit('turn',player=self.current);self.state()
 def expected_end(self):
  c,m=self.csvid,self.mode;own=self.current==self.owner
  if c==SIREN and self.call_active:
   for r in ('unable',):
    if r in self.objects and self.objects[r]['zone']=='battlefield':self.kill(r)
   self.call_active=False;return []
  if self.objects['source']['zone']!='battlefield' or 'source' in self.phased:return []
  if c==BLOOD and self.lost[self.foe]>=2:self.optional();self.quest+=1
  elif c==LUMINARCH and not own and self.lost[self.owner]==0:self.optional();self.quest+=1
  elif c==CRYSTAL and own:self.phased.add('source');self.phased.update(r for r in ('aura',) if r in self.objects and self.objects[r]['zone']=='battlefield')
  elif c==GLEAN and own:
   for r in self.dead:
    if self.objects[r]['zone']=='graveyard' and self.true_owner[r]==self.owner:self.move(r,'hand')
  elif c==VAMPIRE and self.vampire_dead:
   self.move('victim','battlefield');self.objects['victim']['player']=self.owner;self.rebind.append(('victim',self.owner));self.vampire_linked=True;self.vampire_dead=False
  elif c==ONI:
   demon=any(o['zone']=='battlefield' and o['player']==self.owner and 'Demon' in self.oracle[o['name']]['type_line'] for o in self.objects.values())
   if not demon:self.move('source','graveyard');self.control('host',self.foe)
  elif c==OBZEDAT and self.current==self.objects['source']['player']:
   if m=='decline' or (m=='foreign_owner' and self.objects['source']['player']==0):return []
   if self.objects['source']['player']==0:self.emit('choose_trigger_source',ref='source',player=0)
   self.return_pending=self.objects['source']['player'];self.move('source','exile')
   if 'take' in self.objects and self.objects['take']['zone']=='battlefield':self.move('take','graveyard')
  elif c==PORTAL:
   for p in (self.current,1-self.current):
    hand=[r for r,o in self.objects.items() if o['zone']=='hand' and o['player']==p]
    if hand:self.emit('choose_dialog',player=p,value=0);self.move(hand[0],'graveyard')
    else:
     r='fodder'+str(p)
     if p==0:self.emit('choose_target',ref=r,player=p)
     self.kill(r)
  elif c==SWATH:
   for r,o in list(self.objects.items()):
    if o['zone']=='hand' and o['player']==self.owner:self.move(r,'graveyard')
  elif c==DAWN and own:
   selected=[]
   for p in (self.owner,self.foe):
    r='grave'+str(1-p)
    if r in self.objects and self.objects[r]['zone']=='graveyard':self.emit('choose_zone_card',player=p,value=self.rows[self.objects[r]['name']]['csvid']);self.emit('choose_zone_card',player=1-p,value=self.rows[self.objects[r]['name']]['csvid']);selected.append(r)
   if selected:
    self.emit('choose_dialog',player=self.owner,value=int(m=='decline'))
    if m!='decline':
     for r in selected:self.move(r,'battlefield');self.rebind.append((r,self.true_owner[r]))
  elif c in (OATHCH,OATHLI) and self.owner in self.entered_walkers:
   if c==OATHCH:self.lose(self.foe,2)
   else:self.token('Zombie',(2,2),2,subtype='Zombie')
  elif c==AXE and own and self.equipped and not self.creature_hit:self.kill('host');self.equipped=False
  elif c==ATRAXA and own:
   if self.owner==0:
    self.emit('choose_dialog',player=0,value=1 if m in ('mixed_counter','decline') else 0)
    if m=='mixed_counter':self.emit('choose_target',ref='mixed',player=0);self.emit('choose_dialog',player=0,value=0);self.counters['mixed']+=1;self.extra_counters['mixed']['charge']+=1
    elif m=='decline':self.emit('choose_cancel_target',player=0)
  elif c==SPY and not own:self.token('Goblin',(1,1),16,p=self.foe,subtype='Goblin')
  elif c==INFEST and own:self.lose(self.objects['host']['player'],2)
  elif c==ADMIRAL and own and self.pirate_hits>=3 and 'prize' in self.objects and 'Land' not in self.oracle[self.objects['prize']['name']]['type_line']:self.control('prize',self.owner)
  elif c==OBSESSION and own and not self.attacked[self.owner]:self.move('source','graveyard');self.permanent_boost.pop('host',None)
  elif c==REGNA and self.gained[self.owner]>0:self.token('Warrior',(1,1),32,count=2,subtype='Warrior')
  return []

 def build(self):
  c,m=self.csvid,self.mode
  if c in (ONI,INFEST,OBSESSION):self.add('host','Grizzly Bears' if c!=INFEST else 'Memnite' if m=='creature_artifact_death' else 'Spellbook',self.owner if (c==OBSESSION and m!='foreign_host') or m=='own_target' else self.foe,'battlefield')
  if m=='cast_short':return
  if c==BLOOD:
   for i in range(3 if m=='three_and_drain' else 1):self.add('qualifier'+str(i),'Bump in the Night' if m=='nondamage' else 'Lava Dart' if m=='one_loss' else 'Shock',self.owner,'hand')
   if m=='three_and_drain':self.add('expanse','Terramorphic Expanse',self.foe,'battlefield')
  elif c==CRYSTAL:
   self.add('probe','Murder',self.foe,'hand')
   if m=='retained':self.add('growth','Hunger of the Howlpack',self.owner,'hand');self.add('aura','Holy Strength',self.owner,'hand')
  elif c==GLEAN:
   if m=='trample':self.add('haste','Expedite',self.owner,'hand');self.add('blocker','Grizzly Bears',self.foe,'battlefield')
   else:
    self.add('own','Grizzly Bears',self.owner,'battlefield');self.add('opposing','Grizzly Bears',self.foe,'battlefield');self.add('old','Wall of Stone',self.owner,'graveyard');self.add('relic','Spellbook',self.owner,'battlefield');self.add('kill_own','Murder',self.foe,'hand');self.add('kill_foe','Murder',self.owner,'hand');self.add('kill_relic','Disenchant',self.foe,'hand')
  elif c==ONI:
   if m!='no_demon':self.add('demon','Grinning Demon',self.foe if m=='foe_demon' else self.owner,'battlefield')
   if m=='demon_removed':self.add('kill_demon','Murder',self.foe,'hand')
  elif c==SWATH:
   if m=='other_end':self.add('bell','Temple Bell',self.owner,'battlefield')
   elif m=='ability':self.add('pinger','Prodigal Sorcerer',self.owner,'battlefield')
   else:self.add('driver','Lightning Bolt',self.foe if m=='foe_spell' else self.owner,'hand')
   if m=='creature':self.add('victim','Rumbling Baloth',self.foe,'battlefield')
   if m=='player_and_discard':self.add('spare','Murder',self.owner,'hand');self.add('land','Forest',self.owner,'hand')
  elif c in (OATHCH,OATHLI):self.add('victim','Grizzly Bears',self.foe,'battlefield');self.add('walker','Jace Beleren',self.foe if m=='foe_walker' else self.owner,'hand')
  elif c==INFEST:
   if m in ('artifact_death','creature_artifact_death'):self.add('kill','Disenchant',self.owner,'hand')
 def blood(self):
  self.begin()
  if not self.play():return
  self.state();m=self.mode
  for i in range(3 if m=='three_and_drain' else 1):
   if i:self.next_own()
   self.paid('qualifier'+str(i),player_target=None if m=='nondamage' else self.foe);self.lose(self.foe,3 if m=='nondamage' else 1 if m=='one_loss' else 2);self.state();self.end()
  if m=='three_and_drain':
   self.emit('require_can_activate',ref='expanse',value=1)
   if self.owner==0:self.optional()
   self.emit('choose_zone_card',player=self.foe,value=self.rows['Forest']['csvid']);self.emit('activate',ref='expanse',value=1);self.move('expanse','graveyard');self.lose(self.foe,2);self.gain(self.owner,2);self.resolve();r=self.library[self.foe][0];self.move(r,'battlefield');self.tapped[r]=True;self.rebind.append((r,self.foe));self.shuffles[self.foe]+=1;self.ordered[self.foe]=False;self.state()
 def crystal(self):
  self.begin()
  if not self.play():return
  self.state()
  if self.mode=='retained':self.paid('growth',target='source');self.counters['source']=1;self.paid('aura',target='source');self.permanent_boost['source']=(1,2);self.state()
  self.end();self.fund(self.foe,self.cost('probe'));self.emit('can_cast',ref='probe',value=0);self.fund(self.foe,ZERO);self.end();self.ready();self.fund(self.foe,self.cost('probe'));self.emit('can_cast',ref='probe',value=1);self.state()
 def glean(self):
  self.begin()
  if not self.play():return
  self.state()
  if self.mode=='trample':
   self.haste();self.emit('begin_attackers');self.emit('attack',ref='source',value=1);self.tapped['source']=True;self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('block',ref='blocker',other='source',value=1);self.emit('advance_combat')
   self.emit('combat_damage');self.resolve();self.emit('end_combat');self.kill('blocker');self.damage['source']=2;self.lose(self.foe,4);self.state();return
  for spell,target in (('kill_own','own'),('kill_foe','opposing'),('kill_relic','relic')):self.paid(spell,target=target);self.kill(target);self.state()
  self.end()
 def oni(self):
  self.begin()
  if not self.play(target='host'):return
  self.control('host',self.owner);self.state();self.end()
  if self.mode=='demon_removed':self.paid('kill_demon',target='demon');self.kill('demon');self.state();self.end()
 def swath(self):
  self.begin()
  if self.owner==0:self.emit('discard_policy',value=1)
  if not self.play():return
  self.state();m=self.mode
  if m=='other_end':self.end();self.emit('activate',ref='bell',value=1);self.tapped['bell']=True;self.resolve();self.draw(0);self.draw(1);self.state()
  elif m=='ability':self.emit('choose_player',player=self.owner,value=self.foe);self.emit('activate',ref='pinger',value=1);self.tapped['pinger']=True;self.resolve();self.lose(self.foe,1);self.state()
  elif m=='creature':self.paid('driver',target='victim');self.kill('victim');self.state()
  else:self.paid('driver',player_target=self.owner if m=='foe_spell' else self.foe);self.lose(self.owner if m=='foe_spell' else self.foe,3 if m=='foe_spell' else 5);self.state()
  self.end()
 def oath(self):
  self.begin()
  def plans():
   if self.csvid==OATHCH or self.foe==0:self.emit('choose_target',ref='victim',player=self.owner if self.csvid==OATHCH else self.foe)
  if not self.play(choices=plans):return
  self.kill('victim');self.state()
  if self.mode=='foe_walker':self.end();self.emit('turn',player=self.current)
  self.paid('walker');self.entered_walkers.add(self.objects['walker']['player']);self.state();self.end()
  if self.mode=='reset':self.end()
 def infestation(self):
  self.begin()
  if not self.play(target='host'):return
  self.state()
  if self.mode in ('artifact_death','creature_artifact_death'):self.paid('kill',target='host');self.kill('host');self.move('source','graveyard');self.token('Gremlin',(2,2),16);self.state()
  else:self.end()
 def run(self):
  routes={BLOOD:self.blood,CRYSTAL:self.crystal,GLEAN:self.glean,ONI:self.oni,SWATH:self.swath,OATHCH:self.oath,OATHLI:self.oath,INFEST:self.infestation}
  if self.csvid not in routes:raise ValueError('follower model construction incomplete: '+self.name)
  routes[self.csvid]()
  if self.mode==MODES[self.csvid][0] and self.owner==0:
   run=list(self.steps);blank=('','','',0,0,0,0,0);self.steps=[('capture',*blank),*run,('record_state',*blank),('restore',*blank),*run,('assert_recorded_state',*blank)]

_pilot_trial=trial
def trial(cid,name,v,rows,oracle):
 if cid in PILOT_IDS:return _pilot_trial(cid,name,v,rows,oracle)
 mode,p=v.rsplit('_',1);b=FollowerBoard(cid,name,mode,int(p),rows,oracle);b.run();return b

# Remaining follower compositions use the same real paid/action ledger.
MODES[REGNA]=('gain_and_partner','foe_gain','no_partner','fail_to_find','flight','cast_short')
HUMAN_ONLY.discard((REGNA,'decline_partner'));HUMAN_ONLY.add((REGNA,'fail_to_find'))
_first_follower_build=FollowerBoard.build
def _build_more(self):
 c,m=self.csvid,self.mode
 if c in (BLOOD,CRYSTAL,GLEAN,ONI,SWATH,OATHCH,OATHLI,INFEST):return _first_follower_build(self)
 if c==OBSESSION:self.add('host','Grizzly Bears',self.foe if m=='foreign_host' else self.owner,'battlefield')
 if m=='cast_short':return
 if c==VAMPIRE:
  self.add('victim','Wall of Stone',self.foe,'battlefield');self.add('kill','Murder',self.owner,'hand')
  if m=='linked_control':self.add('take','Control Magic',self.foe,'hand')
 elif c==LUMINARCH:
  if m=='loss':self.add('bolt','Lightning Bolt',self.foe,'hand')
  if m=='four_and_flight':self.add('haste','Expedite',self.owner,'hand');self.add('ground','Grizzly Bears',self.foe,'battlefield')
 elif c==OBZEDAT:
  if m=='roundtrip_haste':self.add('ground','Grizzly Bears',self.foe,'battlefield')
  if m=='foreign_owner':
   r,p,z,cid,state=self.setup[0];self.setup[0]=(r,0,z,cid,state);self.objects['source']['player']=0;self.true_owner['source']=0;self.current=0;self.add('take','Control Magic',1,'hand')
 elif c==PORTAL:
  if m=='discard_both':
   self.add('discard_a','Forest',self.owner,'hand');self.add('discard_b','Forest',self.owner,'hand');self.add('discard_foe','Forest',self.foe,'hand')
  if m=='sacrifice_both':
   for p in (0,1):self.add('fodder'+str(p),'Spellbook',p,'battlefield')
  if m.startswith('draw_'):self.add('draw_spell','Reach Through Mists',self.foe if m=='draw_foe' else self.owner,'hand')
  if m=='removed':self.add('remove','Disenchant',self.foe,'hand');self.add('draw_spell','Reach Through Mists',self.owner,'hand')
 elif c==SIREN and m=='attack_and_destroy':
  for r,n in (('ready','Grizzly Bears'),('unable','Grizzly Bears'),('wall','Wall of Stone')):self.add(r,n,self.foe,'battlefield')
  self.add('new','Grizzly Bears',self.foe,'hand');self.add('icy','Icy Manipulator',self.owner,'battlefield')
 elif c==DAWN:
  if m!='flight':
   if m!='own_empty':self.add('grave'+str(self.owner),'Hill Giant',self.owner,'graveyard')
   if m!='foe_empty':self.add('grave'+str(self.foe),'Grizzly Bears',self.foe,'graveyard')
  else:self.add('haste','Expedite',self.owner,'hand');self.add('ground','Grizzly Bears',self.foe,'battlefield')
 elif c==AXE:
  self.add('host','Grizzly Bears',self.owner,'battlefield')
  if m=='creature_hit':self.add('wall','Wall of Stone',self.foe,'battlefield')
 elif c==ATRAXA:
  if m in ('mixed_counter','decline'):self.add('mixed','Clockwork Beetle',self.owner,'hand');self.add('core','Coretapper',self.owner,'battlefield')
  else:self.add('haste','Expedite',self.owner,'hand');self.add('blocker','Wall of Denial' if m=='deathtouch_lifelink' else 'Grizzly Bears',self.foe,'battlefield')
 elif c==SPY:
  if m=='first_strike':self.add('haste','Expedite',self.owner,'hand');self.add('blocker','Grizzly Bears',self.foe,'battlefield')
  else:self.add('other','Grizzly Bears',self.foe,'battlefield')
 elif c==ADMIRAL:
  for r,n in (('pirate1','Daring Buccaneer'),('pirate2','Headstrong Brute')):self.add(r,n,self.owner,'battlefield')
  if m!='land_only':self.add('foe_pirate','Daring Buccaneer',self.foe,'battlefield')
  self.add('prize','Forest' if m=='land_only' else 'Spellbook',self.foe,'battlefield')
 elif c==OBSESSION:
  if m in ('other_attacker','foreign_host'):self.add('other','Grizzly Bears',self.owner,'battlefield')
 elif c==REGNA:
  if m!='no_partner':self.add('partner','Krav, the Unredeemed',self.owner,'library')
  if m in ('gain_and_partner','foe_gain'):self.add('heal','Rest for the Weary',self.owner,'hand')
  if m=='flight':self.add('haste','Expedite',self.owner,'hand');self.add('ground','Grizzly Bears',self.foe,'battlefield')
FollowerBoard.build=_build_more

def _vampire(self):
 self.begin()
 if not self.play():return
 self.state()
 if self.mode!='no_damage':self.next_own();self.combat(blocker='victim',power=3)
 if self.mode!='survives':self.paid('kill',target='victim');self.kill('victim');self.vampire_dead=self.vampire_marked;self.state()
 self.end()
 if self.mode=='linked_control':self.paid('take',target='source');self.control('source',self.foe);self.kill('victim');self.vampire_linked=False;self.state()

def _luminarch(self):
 self.begin()
 if not self.play():return
 self.state()
 if self.mode=='loss':self.end();self.paid('bolt',player_target=self.owner);self.lose(self.owner,3);self.state();self.end();return
 for _ in range(3 if self.mode=='three_denied' else 4):self.end();self.end();self.ready()
 self.fund(self.owner,[1,0,0,0,0,1]);self.emit('can_activate',ref='source',value=int(self.mode!='three_denied'))
 if self.mode=='three_denied':self.state();return
 self.emit('activate',ref='source',value=1);self.pools[self.owner]=list(ZERO);self.resolve();angel,=self.token('Angel',(4,4),32,subtype='Angel');self.state();self.haste(angel);self.combat(angel,illegal='ground',power=4)

def _obzedat(self):
 self.begin()
 if not self.play():return
 p=self.objects['source']['player'];self.lose(1-p,2);self.gain(p,2);self.state();self.end()
 if self.mode=='decline':return
 if self.mode=='foreign_owner':self.ready();self.paid('take',target='source');self.control('source',1);self.state();self.end()
 self.end();self.emit('untap_step',player=self.current)
 for r,o in self.objects.items():
  if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=False
 self.emit('upkeep_step',player=self.current)
 p=self.true_owner['source'];self.move('source','battlefield');self.objects['source']['player']=p;self.rebind.append(('source',p));self.lose(1-p,2);self.gain(p,2);self.return_pending=None;self.state();self.emit('turn',player=self.current)
 if self.mode=='roundtrip_haste':self.combat(power=5)

def _portal(self):
 self.begin()
 if self.mode=='discard_both':self.emit('discard_policy',value=1)
 if not self.play():return
 self.state()
 if self.mode=='removed':self.paid('remove',target='source');self.move('source','graveyard');self.state();self.paid('draw_spell');self.draw(self.owner);self.state();return
 if self.mode.startswith('draw_'):self.paid('draw_spell');self.state();return
 self.end()

def _siren(self):
 self.begin()
 if self.mode=='own_turn':self.fund(self.owner,self.cost('source'));self.emit('can_cast',ref='source',value=0);self.emit('cast',ref='source',value=0);self.state();return
 self.end();self.ready()
 if self.mode=='too_late':self.emit('begin_attackers');self.emit('finish_attackers');self.resolve();self.fund(self.owner,self.cost('source'));self.emit('can_cast',ref='source',value=0);self.state();return
 if self.mode=='attack_and_destroy':self.fund(self.owner,[1,0,0,0,0,0]);self.emit('choose_target',ref='unable',player=self.owner);self.emit('activate',ref='icy',value=1);self.pools[self.owner]=list(ZERO);self.tapped['icy']=True;self.resolve();self.tapped['unable']=True;self.state()
 if not self.play():return
 self.call_active=True;self.state();self.paid('new');self.state();self.emit('begin_required_attackers');self.emit('can_finish_attackers',value=0);self.emit('attack',ref='ready',value=1);self.tapped['ready']=True;self.attacked[self.foe]=True;self.emit('attack',ref='unable',value=0);self.emit('attack',ref='new',value=0);self.emit('attack',ref='wall',value=0);self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.emit('end_combat');self.lose(self.owner,2);self.state();self.end()

def _dawn(self):
 self.begin()
 if not self.play():return
 self.state()
 if self.mode=='flight':self.haste();self.combat(illegal='ground',power=5)
 else:self.end()

def _axe(self):
 self.begin()
 if not self.play():return
 self.state();self.fund(self.owner,[2,0,0,0,0,0]);self.emit('choose_target',ref='host',player=self.owner);self.emit('activate',ref='source',value=1);self.pools[self.owner]=list(ZERO);self.resolve();self.equipped=True;self.permanent_boost['host']=(4,0);self.state()
 if self.mode=='creature_hit':
  self.emit('begin_attackers');self.emit('attack',ref='host',value=1);self.tapped['host']=True;self.attacked[self.owner]=True;self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('block',ref='wall',other='host',value=1);self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.emit('end_combat');self.damage['wall']=6;self.creature_hit=True;self.state()
 elif self.mode=='player_hit':self.combat('host',power=6)
 self.end()

def _atraxa(self):
 self.begin()
 if not self.play():return
 self.state()
 if self.mode in ('mixed_counter','decline'):
  self.paid('mixed');self.counters['mixed']=2;self.state();self.emit('choose_dialog',player=self.owner,value=0);self.emit('choose_target',ref='mixed',player=self.owner);self.emit('activate',ref='core',value=1);self.tapped['core']=True;self.resolve();self.extra_counters['mixed']={'charge':1};self.state();self.end();return
 self.haste();self.combat(blocker='blocker' if self.mode=='deathtouch_lifelink' else None,illegal='blocker' if self.mode=='flying_vigilance' else None,power=4,vigilance=True,lifelink=True)

def _spymaster(self):
 self.begin()
 if not self.play():return
 self.state()
 if self.mode=='first_strike':self.haste();self.combat(blocker='blocker',power=2,first=True);return
 self.end();self.end()
 # A genuine following opponent turn checks the granted forced attack.
 self.end();self.ready();goblin=next(iter(self.token_specs));self.emit('begin_required_attackers');self.emit('can_finish_attackers',value=0);self.emit('attack',ref=goblin,value=1);self.tapped[goblin]=True;self.emit('can_finish_attackers',value=0);self.emit('attack',ref='other',value=1);self.tapped['other']=True;self.emit('can_finish_attackers',value=1);self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.emit('end_combat');self.lose(self.owner,3);self.state()

def _admiral(self):
 self.begin()
 if not self.play():return
 for r in ('pirate1','pirate2'):self.permanent_boost[r]=(1,1)
 self.state()
 if self.mode=='lord':return
 self.next_own();attackers=('pirate1','pirate2') if self.mode=='two_pirates' else ('source','pirate1','pirate2');self.emit('begin_attackers')
 for r in attackers:self.emit('attack',ref=r,value=1);self.tapped[r]=True
 self.attacked[self.owner]=True;self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.pirate_hits=len(attackers);self.lose(self.foe,sum(int(self.oracle[self.objects[r]['name']]['power'])+self.permanent_boost.get(r,(0,0))[0] for r in attackers))
 eligible=self.pirate_hits>=3 and self.mode!='land_only'
 if eligible:self.emit('choose_target',ref='prize',player=self.owner)
 self.emit('end_combat_step',value=0)
 # Keep the single future target plan pending; inspect only physical zones.
 cid=self.rows[self.objects['prize']['name']]['csvid'];self.emit('assert_zone_multiplicity',player=self.foe,zone=1,index=cid,value=1);self.emit('assert_zone_multiplicity',player=self.owner,zone=1,index=cid,value=0);self.end()

def _obsession(self):
 self.begin()
 if not self.play(target='host'):return
 self.permanent_boost['host']=(1,1);self.state()
 if self.mode=='hit_draw':self.combat('host',power=3,draw=True)
 elif self.mode in ('other_attacker','foreign_host'):self.combat('other',power=2)
 self.end()
 if self.mode=='foreign_host':self.emit('turn',player=self.current);self.combat('host',power=3,draw=False)

def _regna(self):
 self.begin()
 def plans():
  if self.owner==0:self.emit('choose_trigger',ref='source',player=0)
  if self.mode in ('no_partner','fail_to_find'):self.emit('choose_zone',player=self.owner,value=-1)
  else:self.emit('choose_zone_card',player=self.owner,value=self.rows['Krav, the Unredeemed']['csvid'])
 if not self.play(choices=plans):return
 if self.mode not in ('no_partner','fail_to_find'):self.move('partner','hand')
 self.shuffles[self.owner]+=1;self.ordered[self.owner]=False;self.state()
 if self.mode=='flight':self.haste();self.combat(illegal='ground',power=4);return
 if self.mode in ('gain_and_partner','foe_gain'):self.paid('heal',player_target=self.foe if self.mode=='foe_gain' else self.owner);self.gain(self.foe if self.mode=='foe_gain' else self.owner,4);self.state()
 self.end()

_first_follower_run=FollowerBoard.run
def _run_more(self):
 routes={VAMPIRE:_vampire,LUMINARCH:_luminarch,OBZEDAT:_obzedat,PORTAL:_portal,SIREN:_siren,DAWN:_dawn,AXE:_axe,ATRAXA:_atraxa,SPY:_spymaster,ADMIRAL:_admiral,OBSESSION:_obsession,REGNA:_regna}
 if self.csvid not in routes:return _first_follower_run(self)
 routes[self.csvid](self)
 if self.mode==MODES[self.csvid][0] and self.owner==0:
  run=list(self.steps);blank=('','','',0,0,0,0,0);self.steps=[('capture',*blank),*run,('record_state',*blank),('restore',*blank),*run,('assert_recorded_state',*blank)]
FollowerBoard.run=_run_more
