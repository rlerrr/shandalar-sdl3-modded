"""Real land play, paid native animation, independent Oracle combat and expiry."""
from collections import Counter
from copy import deepcopy
from functools import lru_cache
import json,re
from pathlib import Path
from generate_cases import OPS
from recipes import step,cost_from_oracle
from library_search_recipes import wave6_exact as exact
from upkeep_mandatory_payments_recipes import PaidBoard,ZERO,ZONES
from upkeep_damage_and_life_recipes import operations as base_operations

FAMILY='activated_land_animation';PREFIX='ActivatedLandAnimationRecipe';SEED=9005
PROFILE=Path(__file__).parent/'data'/f'{FAMILY}_wave9_profiles.json'
GHITU,NEXUS,SVOGTHOS,SPIRES,DESERT=3997,11463,7978,15646,17152
MODES={GHITU:('entry','mana','animate_tapped','short','wrong_color','fresh','first_strike','still_land','replay'),
 NEXUS:('mana','animate','short','fresh','flying','infect_creature','expiry','replay'),
 SVOGTHOS:('mana','animate','short','wrong_color','zero','foreign_only','live_count','expiry','replay'),
 SPIRES:('mana_red','mana_white','short','wrong_color','fresh','combat','blocked','expiry','replay'),
 DESERT:('mana','offturn','short','no_own_land','fresh','combat','still_land','replay')}
FORMS={GHITU:'Ghitu Encampment Animated',NEXUS:'Infective Blinkmoth',SVOGTHOS:'Svogthos Animated'}
GAPS={c:['Multiplayer and control changes during animation are untested. Repeated animation while already a creature is held until the initial native protocols are calibrated.'] for c in MODES}
GAPS[NEXUS]+=['The current direct subtype observer has no Blinkmoth alias; actual paired form identity, Phyrexian/artifact characteristics, flying combat and both infect damage destinations are tested.']

def vector(cost):
 symbols=re.findall(r'\{(\d+|[BUGRWC])\}',cost)
 if not symbols or ''.join('{'+s+'}' for s in symbols)!=cost:raise ValueError('Supported exact fixed animation cost required')
 result=[0]*6
 for s in symbols:result[0 if s.isdigit() or s=='C' else 'CBUGRW'.index(s)]+=int(s) if s.isdigit() else 1
 return result

def parameters(record):
 lines=record['oracle_text'].splitlines();mana=next((s for s in lines if s.startswith('{T}: Add ')),None)
 animation=next((s for s in lines if ': ' in s and not s.startswith('{T}')),None)
 if not mana or not animation:raise ValueError('Whole land with one animation and mana clause required')
 cost,effect=animation.split(': ',1);exile=', Exile a land card from your graveyard' in cost
 if exile:cost=cost.removesuffix(', Exile a land card from your graveyard')
 fee=vector(cost);pt=re.search(r'(\d+)/(\d+)',effect)
 dynamic='number of creature cards in your graveyard' in effect
 if not pt and not dynamic:raise ValueError('Independent fixed or own-grave creature-count P/T required')
 colors={s for s in re.findall(r'\{([CBUGRW])\}',mana)}
 mask=sum(v for k,v in dict(black=2,blue=4,green=8,red=16,white=32).items() if re.search(r'\b'+k+r'\b',effect))
 return dict(fee=fee,mana_colors=sorted('CBUGRW'.index(x) for x in colors),entry_tapped='This land enters tapped.' in lines,
  exile_land=exile,dynamic=dynamic,power=None if dynamic else int(pt[1]),toughness=None if dynamic else int(pt[2]),color=mask,
  artifact='artifact creature' in effect,first_strike='first strike' in effect,double_strike='double strike' in effect,
  flying='flying' in effect,infect='infect' in effect)

class Board(PaidBoard):
 def __init__(self,c,name,mode,owner,rows,oracle):
  super().__init__(c,name,mode,owner,rows,oracle);self.shape=parameters(oracle[name]);self.wallet=[[0]*6,[0]*6];self.animated=False;self.source_tapped=0
  self.add('probe','Giant Growth',owner,'hand')
  if mode=='fresh' and self.shape['entry_tapped']:self.add('ready','Twiddle',owner,'hand')
  if mode in ('short','wrong_color','no_own_land') and not self.shape['entry_tapped']:self.add('tap','Twiddle',owner,'hand')
  if mode in ('first_strike','blocked','flying'):self.add('blocker','Elvish Mystic',self.foe,'battlefield')
  if mode=='infect_creature':self.add('blocker','Serra Angel',self.foe,'battlefield')
  if mode=='still_land':self.add('landkill','Stone Rain',owner,'hand')
  if c==SVOGTHOS:
   self.add('noncreature','Forest',owner,'graveyard')
   if mode not in ('zero','foreign_only'):
    self.add('grave_a','Elvish Mystic',owner,'graveyard');self.add('grave_b','Furnace Whelp',owner,'graveyard')
   if mode!='zero':self.add('foreign_creature','Elvish Mystic',self.foe,'graveyard')
   if mode=='live_count':self.add('live','Elvish Mystic',owner,'battlefield');self.add('kill','Murder',self.foe,'hand')
  if c==DESERT:
   if mode!='no_own_land':self.add('landcost','Forest',owner,'graveyard')
   self.add('nonland','Elvish Mystic',owner,'graveyard');self.add('foreign_land','Mountain',self.foe,'graveyard')

 def fund(self,p,pool):super().fund(p,pool);self.wallet[p]=list(pool)
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
 def power(self):
  if not self.shape['dynamic']:return self.shape['power']
  return sum(o['player']==self.owner and o['zone']=='graveyard' and 'Creature' in self.oracle[o['name']]['type_line'] for o in self.objects.values())
 def form(self):return FORMS.get(self.csvid,self.name) if self.animated else self.name
 def types(self,creature):
  self.emit('can_target_creature',ref='probe',other='source',value=int(creature))
  self.observe('source','csvid',self.rows[self.form()]['csvid'])
  self.observe('source','color',self.shape['color'] if creature else 0)
  self.emit('assert_matching_permanents',player=self.owner,index=self.rows[self.form()]['csvid'],prop='artifact',value=int(creature and self.shape['artifact']))
  if creature:
   self.observe('source','power',self.power());self.observe('source','toughness',self.power() if self.shape['dynamic'] else self.shape['toughness'])
   subtype={GHITU:'Warrior',NEXUS:'Phyrexian',SVOGTHOS:'Zombie',SPIRES:'Elemental',DESERT:'Elemental'}[self.csvid]
   self.emit('assert_matching_permanents',player=self.owner,index=self.rows[self.form()]['csvid'],prop='subtype_'+subtype,value=1)
   if self.csvid==SVOGTHOS:self.emit('assert_matching_permanents',player=self.owner,index=self.rows[self.form()]['csvid'],prop='subtype_Plant',value=1)

 def cast(self,ref,target):
  p=self.objects[ref]['player'];self.fund(p,cost_from_oracle(self.oracle[self.objects[ref]['name']]))
  self.emit('choose_target',ref=target,player=p);self.emit('cast',ref=ref,value=1);self.wallet[p]=[0]*6;self.mana('assert_mana',p);self.emit('assert_stack',value=1)
  if self.objects[ref]['name']=='Twiddle':self.emit('choose_dialog',player=p,value=int(ref=='ready'))
  self.resolve();self.move(ref,'graveyard')

 def start(self):
  self.emit('turn',player=self.owner);self.fund(0,ZERO);self.fund(1,ZERO)
  self.emit('play_land',ref='source',value=1);self.move('source','battlefield');self.source_tapped=int(self.shape['entry_tapped'])
  self.resolve();self.observe('source','in_play',1);self.observe('source','tapped',self.source_tapped);self.types(False);self.state()
 def age(self):
  self.emit('advance_turn');self.emit('untap_step',player=self.foe);self.emit('advance_turn');self.emit('untap_step',player=self.owner)
  self.source_tapped=0;self.observe('source','tapped',0);self.emit('turn',player=self.owner)

 def animate(self):
  p=self.owner;self.fund(p,self.shape['fee']);self.emit('require_can_activate',ref='source',value=1)
  self.emit('choose_activation_mode',ref='source',player=p,prop='Animate' if self.csvid in FORMS else 'Become Elemental',color=self.shape['mana_colors'][0],value=1)
  if self.shape['exile_land']:self.emit('choose_zone_card',player=p,value=self.rows['Forest']['csvid'])
  self.emit('activate',ref='source',value=1);self.emit('require_activation_mode',value=1)
  self.wallet[p]=[0]*6;self.mana('assert_mana',p);self.emit('assert_stack',value=1)
  if self.shape['exile_land']:self.move('landcost','exile')
  self.types(False);self.observe('source','tapped',self.source_tapped);self.state();self.resolve()
  self.animated=True;self.objects['source']['name']=self.form()
  if self.shape['dynamic'] and self.power()==0:
   self.animated=False;self.objects['source']['name']=self.name;self.move('source','graveyard');self.observe('source','in_play',0);self.state();return
  self.types(True);self.observe('source','tapped',self.source_tapped);self.state()

 def mana_action(self):
  p=self.owner;self.fund(p,self.shape['fee'])
  # Both real options are deliberately affordable, so this is an actual
  # menu choice, independent of source-potential/AI auto-unique policy.
  self.emit('present_ai_dialogs',value=1);self.emit('require_can_activate',ref='source',value=1);self.emit('choose_dialog',player=p,value=0)
  color=5 if self.mode=='mana_white' else 4 if self.csvid==SPIRES else self.shape['mana_colors'][0]
  if len(self.shape['mana_colors'])>1:self.emit('choose_color',player=p,value=color)
  self.emit('activate',ref='source',value=1);self.wallet[p][color]+=1;self.source_tapped=1
  self.emit('assert_stack',value=0);self.resolve();self.observe('source','tapped',1);self.types(False);self.state()

 def combat(self):
  m,p=self.mode,self.owner;self.emit('begin_attackers');self.emit('attack',ref='source',value=int(m!='fresh'))
  if m=='fresh':self.observe('source','sick',1)
  else:self.source_tapped=1;self.observe('source','attacking',1)
  self.emit('finish_attackers');self.resolve();self.emit('begin_blockers')
  blocked=m in ('first_strike','blocked','infect_creature')
  if blocked or m=='flying':self.emit('block',ref='blocker',other='source',value=int(blocked))
  self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.emit('end_combat')
  if m=='fresh':self.types(True);self.state();return
  if m=='infect_creature':
   self.animated=False;self.objects['source']['name']=self.name;self.move('source','graveyard')
   self.emit('assert_counter',ref='blocker',prop='minus1',value=1);self.observe('blocker','power',3);self.observe('blocker','toughness',3);self.observe('blocker','damage',0)
  elif blocked:
   self.move('blocker','graveyard');self.observe('source','damage',0);self.types(True)
  elif self.shape['infect']:self.emit('assert_poison',player=self.foe,value=self.power())
  else:self.life[self.foe]-=self.power()*(2 if self.shape['double_strike'] else 1)
  self.state()

 def main(self):
  m,p=self.mode,self.owner
  if m=='entry':return
  if m in ('short','wrong_color','no_own_land'):
   if 'tap' in self.objects:self.cast('tap','source');self.source_tapped=1
   self.observe('source','tapped',1)
   fee=list(self.shape['fee'])
   if m=='short':fee[0]-=1
   if m=='wrong_color':
    color=next(i for i in range(1,6) if fee[i]);fee[0]+=fee[color];fee[color]=0
   self.fund(p,fee);self.emit('require_can_activate',ref='source',value=0);self.types(False);self.state();return
  if m not in ('fresh','animate_tapped'):self.age()
  if m.startswith('mana'):self.mana_action();return
  if m=='fresh' and 'ready' in self.objects:self.cast('ready','source');self.source_tapped=0
  if m=='offturn':self.emit('advance_turn');self.emit('untap_step',player=self.foe);self.emit('turn',player=self.foe)
  self.animate()
  if self.objects['source']['zone']!='battlefield':return
  if m=='live_count':
   self.cast('kill','live');self.move('live','graveyard');self.types(True);self.state()
  elif m=='still_land':
   self.cast('landkill','source');self.animated=False;self.objects['source']['name']=self.name;self.move('source','graveyard');self.state()
  elif m in ('fresh','first_strike','flying','infect_creature','combat','blocked'):self.combat()
  elif m in ('expiry','animate_tapped'):
   self.emit('advance_turn');self.animated=False;self.objects['source']['name']=self.name;self.types(False);self.state()

 def run(self):
  self.start();cut=len(self.steps);self.main()
  if self.mode=='replay':
   tail=deepcopy(self.steps[cut:]);self.steps[cut:]=[('capture','','','',0,0,0,0,0)]+tail+[('record_state','','','',0,0,0,0,0),('ai_roundtrip','','','',0,0,0,0,0),('restore','','','',0,0,0,0,0)]+deepcopy(tail)+[('assert_recorded_state','','','',0,0,0,0,0)]

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(record,csvid):
 p=profiles()['sources'].get((record or {}).get('name'))
 if csvid not in MODES or not p or p['registry']['csvid']!=csvid or not exact(p['oracle'],record):raise ValueError('Whole pinned implemented animated land required')
 return dict(csvid=csvid,**parameters(record))
def variants(shape):return [f'{m}_{p}' for m in MODES[shape['csvid']] for p in (0,1)]
def spec(d,record):
 pin=profiles()['sources'].get((record or {}).get('name'))
 if not pin:raise ValueError('Pinned primary required')
 p=classify(record,pin['registry']['csvid']);v=d.get('variants')
 if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),p) or d.get('oracle_text')!=record['oracle_text'] or not isinstance(v,list) or not v or any(type(x)is not str for x in v) or len(set(v))!=len(v) or set(v)-set(variants(p)):raise ValueError('Exact land animation declaration required')
 return dict(p,family=FAMILY)
def validate_witnesses(oracle,rows):
 for role in ('sources','witnesses'):
  for n,p in profiles()[role].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))) or rows[n]['handler'] in (None,'0','NULL','card_dummy'):raise ValueError('Changed implemented pin '+n)
 for n,p in profiles()['forms'].items():
  if rows.get(n)!=p['registry'] or oracle[p['original']]!=p['oracle']:raise ValueError('Changed paired native animation identity')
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
  m,p=v.rsplit('_',1);b=Board(c,name,m,int(p),rows,oracle);b.run();assert all(s==0 for *_,s in b.setup)
  out.append(dict(name=label(c,m,int(p)),card=name,fixture='empty_main',seed=SEED,setup=[dict(name=ids[i],ref=r,player=p,zone=zones[z]) for r,p,z,i,_ in b.setup],steps=list(operations(b.steps)),
   _recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines(),untested_components=GAPS[c])))
 return out

# Exact additive follower model. Calibrated source/profile fields and all five
# pilot branches above remain unchanged; the final preservation proof is by
# decoded body and every shared raw manifest field, including gap strings.
PILOTS=set(MODES)
COLONNADE,TAR_PIT,STATUARY,CONCLAVE,WATCHTOWER,STONES=10740,10747,10756,3991,3994,3299
WILDWOOD,TREETOP,FALLS,VENT,QUAGMIRE,FUMAROLE=10838,4076,15369,15435,15613,15716
FOLLOWERS={
 COLONNADE:('mana','mana_other','animate_tapped','short','wrong_color','fresh','vigilance','flying','expiry','replay'),
 TAR_PIT:('mana','mana_other','short','wrong_color','fresh','unblockable','still_land','expiry','replay'),
 STATUARY:('mana','animate','short','fresh','artifact','combat','expiry','replay'),
 CONCLAVE:('mana','animate_tapped','short','wrong_color','fresh','flying','expiry','replay'),
 WATCHTOWER:('mana','animate_tapped','short','wrong_color','fresh','block','expiry','replay'),
 STONES:('mana','animate','short','fresh','artifact','persistent','still_land','replay'),
 WILDWOOD:('mana','mana_other','short','wrong_color','fresh','reach','combat','expiry','replay'),
 TREETOP:('mana','animate_tapped','short','wrong_color','fresh','trample','expiry','replay'),
 FALLS:('mana','mana_other','short','wrong_color','fresh','hexproof','combat','expiry','replay'),
 VENT:('mana','mana_other','short','wrong_color','fresh','lifelink','block_lifelink','expiry','replay'),
 QUAGMIRE:('mana','mana_other','short','wrong_color','fresh','deathtouch','combat','expiry','replay'),
 FUMAROLE:('mana','mana_other','short','wrong_color','fresh','switch','switch_twice','switch_combat','expiry','replay'),
}
MODES.update(FOLLOWERS)
FORMS.update({COLONNADE:'Celestial Colonnade Animated',TAR_PIT:'Creeping Tar Pit Animated',STATUARY:'Dread Statuary Animated',
 CONCLAVE:'Faerie Conclave Animated',WATCHTOWER:'Forbidding Watchtower Animated',STONES:'Stalking Stones Animated',
 WILDWOOD:'Stirring Wildwood Animated',TREETOP:'Treetop Village Ape'})
for c in FOLLOWERS:GAPS[c]=['Multiplayer and control changes during animation are untested. Repeated animation while already a creature is held until the initial native protocols are calibrated.']
GAPS[CONCLAVE]+=['The observer lacks a direct Faerie subtype alias; native paired form identity and actual Flying combat are observed.']
GAPS[TAR_PIT]+=['The unblockable duration is observed on the real animated attacker this turn; losing only the animation type-change while preserving the independent this-turn restriction is not separately induced.']

def rider_traits(record):
 text=record['oracle_text'].lower()
 return dict(vigilance='vigilance' in text,unblockable="can't be blocked" in text,reach='with reach' in text,
  trample='with trample' in text,hexproof='with hexproof' in text,lifelink='with lifelink' in text,
  deathtouch='with deathtouch' in text,persistent='lasts indefinitely' in text,switch='switch this creature' in text)

CalibratedBoard=Board
class Board(CalibratedBoard):
 def __init__(self,*args):
  super().__init__(*args)
  if self.csvid in PILOTS:return
  self.riders=rider_traits(self.oracle[self.name]);self.swapped=False;m=self.mode
  if m in ('vigilance','trample') and 'blocker' not in self.objects:self.add('blocker','Elvish Mystic',self.foe,'battlefield')
  if m in ('unblockable','deathtouch'):self.add('blocker','Dazzling Ramparts',self.foe,'battlefield')
  if m in ('reach','block_lifelink','block'):self.add('attacker','Elvish Mystic' if m=='block' else 'Wild Mongrel' if m=='block_lifelink' else 'Furnace Whelp',self.foe,'battlefield')
  if m=='artifact':self.add('remove','Disenchant',self.foe,'hand')
  if m=='hexproof':self.add('foreign_probe','Giant Growth',self.foe,'hand')

 def power(self):
  if self.csvid==FUMAROLE and self.swapped:return self.shape['toughness']
  return super().power()
 def toughness(self):return self.shape['power'] if self.csvid==FUMAROLE and self.swapped else self.shape['toughness']

 def types(self,creature):
  if self.csvid in PILOTS:return super().types(creature)
  self.emit('can_target_creature',ref='probe',other='source',value=int(creature));self.observe('source','csvid',self.rows[self.form()]['csvid'])
  self.observe('source','color',self.shape['color'] if creature else 0)
  self.emit('assert_matching_permanents',player=self.owner,index=self.rows[self.form()]['csvid'],prop='artifact',value=int(creature and self.shape['artifact']))
  if creature:
   self.observe('source','power',self.power());self.observe('source','toughness',self.toughness())
   subtype='Soldier' if self.csvid==WATCHTOWER else 'Golem' if self.csvid==STATUARY else 'Ape' if self.csvid==TREETOP else 'Elemental'
   if self.csvid!=CONCLAVE:self.emit('assert_matching_permanents',player=self.owner,index=self.rows[self.form()]['csvid'],prop='subtype_'+subtype,value=1)

 def mana_action(self):
  if self.csvid in PILOTS:return super().mana_action()
  p=self.owner;self.fund(p,self.shape['fee']);self.emit('present_ai_dialogs',value=1);self.emit('require_can_activate',ref='source',value=1)
  self.emit('choose_dialog',player=p,value=0);color=self.shape['mana_colors'][-1] if self.mode=='mana_other' else self.shape['mana_colors'][0]
  if len(self.shape['mana_colors'])>1:self.emit('choose_color',player=p,value=color)
  self.emit('activate',ref='source',value=1);self.wallet[p][color]+=1;self.source_tapped=1
  self.emit('assert_stack',value=0);self.resolve();self.observe('source','tapped',1);self.types(False);self.state()

 def attack_rider(self):
  m,p=self.mode,self.owner
  self.emit('begin_attackers');self.emit('attack',ref='source',value=int(m!='fresh'))
  if m=='fresh':self.observe('source','sick',1)
  else:self.source_tapped=int(not self.riders['vigilance']);self.observe('source','attacking',1);self.observe('source','tapped',self.source_tapped)
  self.emit('finish_attackers');self.resolve();self.emit('begin_blockers')
  if m in ('flying','vigilance','unblockable','trample','deathtouch'):self.emit('block',ref='blocker',other='source',value=int(m in ('trample','deathtouch')))
  self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.emit('end_combat')
  if m=='fresh':self.types(True);self.state();return
  if m in ('trample','deathtouch'):
   self.move('blocker','graveyard');self.observe('source','damage',1 if m=='trample' else 0)
   if m=='trample':self.life[self.foe]-=self.power()-1
  else:
   self.life[self.foe]-=self.power()
   if self.riders['lifelink']:self.life[p]+=self.power()
  self.types(True);self.state()

 def defend_rider(self):
  self.age();self.emit('advance_turn');self.emit('untap_step',player=self.foe);self.emit('turn',player=self.foe)
  self.emit('begin_attackers');self.emit('attack',ref='attacker',value=1);self.emit('finish_attackers');self.resolve();self.emit('begin_blockers')
  self.animate();self.emit('block',ref='source',other='attacker',value=1);self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.emit('end_combat')
  damage=int(self.oracle[self.objects['attacker']['name']]['power']);self.observe('source','damage',damage);self.move('attacker','graveyard')
  if self.riders['lifelink']:self.life[self.owner]+=self.power()
  self.observe('source','tapped',0);self.types(True);self.state()

 def switch(self):
  # This is the actual source-created, attached activation, not another mode
  # of the land's own mana/animation callback and not a synthesized stat edit.
  self.emit('can_activate_granted_legacy',ref='source',index=FUMAROLE,value=1)
  self.emit('activate_granted_legacy',ref='source',index=FUMAROLE,value=1);self.emit('assert_stack',value=1);self.types(True);self.mana('assert_mana',self.owner)
  self.resolve();self.swapped=not self.swapped;self.types(True);self.state()

 def expire(self):
  self.emit('advance_turn');self.swapped=False;self.animated=False;self.objects['source']['name']=self.name;self.types(False);self.state()
  if self.csvid==FUMAROLE:self.emit('can_activate_granted_legacy',ref='source',index=FUMAROLE,value=0)

 def main(self):
  if self.csvid in PILOTS:return super().main()
  m,p=self.mode,self.owner
  if m in ('short','wrong_color'):
   if 'tap' in self.objects:self.cast('tap','source');self.source_tapped=1
   self.observe('source','tapped',1);fee=list(self.shape['fee'])
   if m=='short':fee[0]-=1
   else:color=next(i for i in range(1,6) if fee[i]);fee[0]+=fee[color];fee[color]=0
   self.fund(p,fee);self.emit('require_can_activate',ref='source',value=0);self.types(False);self.state();return
  if m in ('reach','block_lifelink','block'):self.defend_rider();return
  if m not in ('fresh','animate_tapped'):self.age()
  if m.startswith('mana'):self.mana_action();return
  if m=='fresh' and 'ready' in self.objects:self.cast('ready','source');self.source_tapped=0
  self.animate()
  if m=='artifact':
   self.cast('remove','source');self.animated=False;self.objects['source']['name']=self.name;self.move('source','graveyard');self.state()
  elif m=='still_land':
   self.cast('landkill','source');self.animated=False;self.objects['source']['name']=self.name;self.move('source','graveyard');self.state()
  elif m=='persistent':
   self.emit('advance_turn');self.types(True);self.state();self.emit('advance_turn');self.emit('untap_step',player=p);self.emit('turn',player=p);self.types(True);self.attack_rider()
  elif m=='hexproof':
   self.emit('can_target_creature',ref='foreign_probe',other='source',value=0);self.emit('can_target_creature',ref='probe',other='source',value=1);self.state();self.expire()
  elif m in ('switch','switch_twice','switch_combat') or (self.csvid==FUMAROLE and m=='replay'):
   self.switch()
   if m=='switch_twice':self.switch()
   if m=='switch_combat':self.attack_rider();self.expire()
   elif m=='switch':self.expire()
  elif m in ('fresh','vigilance','flying','unblockable','trample','deathtouch','combat','lifelink'):self.attack_rider()
  elif m in ('expiry','animate_tapped'):self.expire()

calibrated_operations=operations
def operations(steps):
 for s in steps:
  op,r,o,prop,p,v,z,i,c=s
  if op in ('can_activate_granted_legacy','activate_granted_legacy'):yield step(op,ref=r,index=i,value=v)
  else:yield from calibrated_operations([s])
