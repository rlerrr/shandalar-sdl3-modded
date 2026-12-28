"""Whole-record end-step resources, qualifying conditions and printed riders.

All histories come from paid spells/combat and actual turn transitions.  The
expected end-step condition is evaluated before temporary effects expire, even
though the native cleanup driver currently orders its production calls otherwise.
"""
from collections import Counter
from functools import lru_cache
import json
from pathlib import Path

from death_counter_trigger_recipes import exact
from upkeep_mandatory_payments_recipes import PaidBoard, ZONES, ZERO
from activated_graveyard_retrieval_recipes import setup_record, action
from recipes import cost_from_oracle

FAMILY = 'end_step_resources_and_conditions'
PREFIX = 'EndStepResourcesAndConditionsRecipe'
SEED = 7007
PROFILE = Path(__file__).with_name('data') / 'end_step_resources_and_conditions_wave9_profiles.json'
ADVOCATE, RISING, CITADEL, DRUM, GLIMMER, SPHINX, SYGG, BLITZ = 13255,12343,4810,9954,6671,10076,9690,10245
SOURCES = {ADVOCATE:'m14.c',RISING:'avacyn_restored.c',CITADEL:'prophecy.c',DRUM:'shards_of_alara.c',GLIMMER:'mirrodin.c',SPHINX:'shards_of_alara.c',SYGG:'shadowmoor.c',BLITZ:'alara_reborn.c'}
MODES = {
 ADVOCATE:('own','wrong_subtype','foe_beast','opponent_end','source_removed','repeat','cast_short'),
 RISING:('one','zero','two','enemy_only','flight','repeat','cast_short'),
 CITADEL:('one','three','zero','tapped','opponent_end','source_removed','cast_short'),
 DRUM:('power5','power4','enemy5','decline','temporary5','mana','sick','opponent_end','cast_short'),
 GLIMMER:('artifact','no_artifact','foreign_artifact','removed_artifact','opponent_end','foreign_owner','mana_black','mana_blue','mana_green','mana_red','mana_white'),
 SPHINX:('untapped','tapped','opponent_end','flight','source_removed','cast_short'),
 SYGG:('damage3','damage2','nondamage3','aggregate','own_loss','healed','decline','opponent_end','next_turn_reset','source_removed','hybrid_black','hybrid_mixed','cast_short'),
 BLITZ:('attack','foreign_owner','trample','opponent_end','source_removed','cast_short'),
}
HUMAN_ONLY={(SYGG,'decline'),(BLITZ,'trample')}
GAPS={
 str(RISING):['Demon identity is pinned to the actual registered Demon token and its dynamic 5/5 black Flying outcome is tested. The current property observer has no direct Demon subtype alias.'],
 str(DRUM):['The temporary-power condition retains the correct beginning-of-end-step qualification through the actual production cleanup/end-turn ordering; no pre-cleanup driver boundary is claimed.'],
 str(SYGG):['The optional decline control uses the human seat and declines the draw dialog.'],
 str(BLITZ):['Exact two-blocker trample allocation is human-only; the AI can choose a different legal allocation. Both seats exercise real Haste attacks, any-end-step return and true ownership.'],
}

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())

def classify(record,csvid):
 pin=profiles()['sources'].get(record.get('name',''))
 if csvid not in SOURCES or not pin or pin['registry']['csvid']!=csvid or not exact(record,pin['oracle']):raise ValueError('complete pinned end-step card required')
 # The printed hybrid alternative is independently retained, never rewritten
 # into an ordinary cost in Oracle or recipe metadata.
 fee=None if csvid in (GLIMMER,3925) else [0,0,2,0,0,0] if csvid==SYGG else [0,0,0,0,1,0] if csvid==8404 else cost_from_oracle(record)
 return dict(csvid=csvid,printed_cost=record.get('mana_cost',''),payment=fee,ability=record['oracle_text'],keywords=record.get('keywords',[]))

def variants(shape):return [m+'_'+str(p) for m in MODES[shape['csvid']] for p in (0,1) if not(p==1 and (shape['csvid'],m) in HUMAN_ONLY)]
def require_variants(shape,chosen):
 if not exact(chosen,variants(shape)):raise ValueError('complete end-step variants required')
def spec(declaration,record):
 pin=profiles()['sources'].get(record.get('name','')) if record else None
 if not pin:raise ValueError('pinned end-step source required')
 shape=classify(record,pin['registry']['csvid'])
 if declaration.get('family')!=FAMILY or type(declaration.get('version')) is not int or declaration['version']!=2 or not exact(shape,declaration.get('params')) or declaration.get('oracle_text')!=record['oracle_text']:raise ValueError('exact version2 end-step recipe required')
 require_variants(shape,declaration.get('variants'));return dict(shape,family=FAMILY)
def validate_witnesses(oracle,rows):
 pins=profiles()
 if set(pins)!={'sources','witnesses'} or set(SOURCES)!={p['registry']['csvid'] for p in pins['sources'].values()}:raise ValueError('complete end-step pins required')
 for n,pin in (pins['sources']|pins['witnesses']).items():
  if not exact(oracle.get(n),pin['oracle']) or not exact(rows.get(n),pin['registry']) or pin['registry']['kind']!='card' or oracle[n]['layout']!=('token' if n in {'Demon','Horse','Angel','Wolf','Soldier'} else 'normal'):raise ValueError('end-step source/witness changed: '+n)
  if n in pins['sources']:classify(oracle[n],pin['registry']['csvid'])

class Board(PaidBoard):
 def __init__(self,*args):
  self.true_owner={};self.tapped={};self.counters={};self.boost={};self.token_stats={};self.shuffles=[0,0];self.lost=[0,0];self.ordered=[True,True]
  super().__init__(*args);self.pools=[list(ZERO),list(ZERO)];self.current=self.owner
 def add(self,ref,name,seat,zone,*,opponent_owned=False):
  super().add(ref,name,seat,zone,opponent_owned=opponent_owned);self.true_owner[ref]=1-seat if opponent_owned else seat;self.tapped[ref]=False;self.counters[ref]=0
 def move(self,ref,zone):
  obj=self.objects[ref]
  if obj['zone']=='library':self.library[obj['player']].remove(ref)
  obj['zone']=zone
  if zone!='battlefield':obj['player']=self.true_owner[ref]
  if zone=='library':self.library[obj['player']].append(ref)
 def fund(self,seat,values):super().fund(seat,values);self.pools[seat]=list(values)
 def deck(self,seat):
  for i,n in enumerate(('Forest','Island','Plains','Mountain')*4):self.add(f'deck_{seat}_{i}',n,seat,'library')
 def draw(self,seat,count=1):
  for _ in range(count):self.move(self.library[seat][0],'hand')
 def loss(self,seat,n):self.life[seat]-=n;self.lost[seat]+=n
 def resolve(self):
  self.emit('resolve');self.emit('refresh');self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed');self.emit('assert_stack',value=0)
 def state(self):
  self.emit('assert_unused_choices',value=0);super().receipts(self.pools)
  for p in (0,1):
   self.emit('assert_shuffle_count',player=p,value=self.shuffles[p])
   if self.ordered[p]:
    for i,ref in enumerate(self.library[p]):self.emit('assert_zone_card',player=p,zone=2,index=i,value=self.rows[self.objects[ref]['name']]['csvid'])
  for ref,o in self.objects.items():
   if o['zone']!='battlefield':continue
   self.observe(ref,'in_play',1);self.observe(ref,'tapped',int(self.tapped[ref]))
   rec=self.oracle[o['name']]
   if 'Creature' in rec['type_line']:
    base=self.token_stats[ref] if ref in self.token_stats else (int(rec['power']),int(rec['toughness']))
    inc=self.boost.get(ref,(0,0));self.observe(ref,'power',base[0]+self.counters[ref]+inc[0]);self.observe(ref,'toughness',base[1]+self.counters[ref]+inc[1])
   if self.counters[ref] or (self.csvid==ADVOCATE and ref=='beast'):self.emit('assert_counter',ref=ref,prop='plus1',value=self.counters[ref])
 def pay_cast(self,ref,*,target=None,player_target=None,fee=None,from_pool=False):
  seat=self.objects[ref]['player'];cost=list(fee if fee is not None else self.cost(ref))
  if not from_pool:self.fund(seat,cost)
  if target:self.emit('choose_target',ref=target,player=seat)
  if player_target is not None:self.emit('choose_player',player=seat,value=player_target)
  self.emit('cast',ref=ref,value=1);self.emit('assert_stack',value=1)
  self.pools[seat]=[x-y for x,y in zip(self.pools[seat],cost)];assert min(self.pools[seat])>=0;self.mana('assert_mana',seat,self.pools[seat]);self.resolve()
  permanent=any(t in self.oracle[self.objects[ref]['name']]['type_line'] for t in ('Creature','Enchantment','Artifact'))
  self.move(ref,'battlefield' if permanent else 'graveyard')
 def play(self):
  if self.csvid==GLIMMER:
   self.emit('play_land',ref='source',value=1);self.move('source','battlefield');self.state();return True
  if self.csvid==BLITZ and self.mode=='opponent_end':
   # Orrery/Leyline exposes its genuine paid flash permission through the
   # source's native activation and hand selector, not an ordinary main-only
   # cast call.  This is the same production path used by the accepted Flash
   # permission recipes; no permission flag is synthesized.
   self.fund(self.owner,self.cost('source'));self.emit('can_activate',ref='flash',value=1);self.emit('choose_zone_card',player=self.owner,value=self.csvid);self.emit('activate',ref='flash',value=1);self.pools[self.owner]=list(ZERO);self.mana('assert_mana',self.owner);self.observe('source','in_hand',0);self.resolve();self.move('source','battlefield');self.state();return True
  cost=classify(self.oracle[self.name],self.csvid)['payment']
  if self.csvid==SYGG:
   if self.mode=='hybrid_black':cost=[0,2,0,0,0,0]
   elif self.mode=='hybrid_mixed':cost=[0,1,1,0,0,0]
  if self.mode=='cast_short':
   short=list(cost);short[next(i for i,n in enumerate(short) if n)]-=1;self.fund(self.owner,short);self.emit('cast',ref='source',value=0);self.observe('source','in_hand',1);self.state();return False
  self.fund(self.owner,cost)
  # Each exact UU/BB/UB funding pool offers one affordable allocation.
  # charge_mana_hybrid silently pays it; no dialog exists to script.
  self.pay_cast('source',fee=cost,from_pool=True);self.state();return True
 def expected_end(self):
  if self.objects['source']['zone']!='battlefield':return []
  own=self.current==self.owner;new=[]
  if self.csvid==ADVOCATE and own and 'beast' in self.objects and self.objects['beast']['player']==self.owner:
   self.emit('choose_target',ref='beast',player=self.owner);self.counters['beast']+=1
  elif self.csvid==RISING and own:
   count=sum(o['zone']=='battlefield' and o['player']==self.owner and 'Creature' in self.oracle[o['name']]['type_line'] for o in self.objects.values())
   if count==1:
    ref='demon_'+str(len(self.token_stats));self.objects[ref]=dict(name='Demon',player=self.owner,zone='battlefield');self.true_owner[ref]=self.owner;self.tapped[ref]=False;self.counters[ref]=0;self.token_stats[ref]=(5,5);new.append(ref)
  elif self.csvid==CITADEL:
   self.loss(self.current,sum(o['zone']=='battlefield' and o['player']==self.current and 'Land' in self.oracle[o['name']]['type_line'] and not self.tapped[r] for r,o in self.objects.items()))
  elif self.csvid==DRUM and own:
   qualifies=any(o['zone']=='battlefield' and o['player']==self.owner and 'Creature' in self.oracle[o['name']]['type_line'] and int(self.oracle[o['name']]['power'])+self.counters[r]+self.boost.get(r,(0,0))[0]>=5 for r,o in self.objects.items())
   if qualifies:
    if self.owner==0:self.emit('choose_trigger_source',ref='source',player=0)
    self.emit('choose_dialog',player=self.owner,value=int(self.mode=='decline'))
    if self.mode!='decline':self.draw(self.owner)
  elif self.csvid==GLIMMER:
   if not any(o['zone']=='battlefield' and o['player']==self.owner and 'Artifact' in self.oracle[o['name']]['type_line'] for o in self.objects.values()):self.move('source','graveyard')
  elif self.csvid==SPHINX and own:
   if self.tapped['source']:self.loss(self.foe,3)
   else:self.life[self.owner]+=3
  elif self.csvid==SYGG and self.lost[self.foe]>=3:
   self.emit('choose_dialog',player=self.owner,value=int(self.mode=='decline'))
   if self.mode!='decline':self.draw(self.owner)
  elif self.csvid==BLITZ:
   self.move('source','library');p=self.true_owner['source'];self.shuffles[p]+=1;self.ordered[p]=False
  return new
 def end(self):
  assert not any(sum(p) for p in self.pools),'spend real mana before actual turn transition'
  new=self.expected_end();self.emit('advance_turn');self.current=1-self.current;self.boost.clear();self.lost=[0,0]
  for ref in new:
   self.emit('bind_permanent_copy',ref=ref,player=self.owner,value=self.rows['Demon']['csvid'],index=int(ref.rsplit('_',1)[1]));self.emit('assert_matching_permanents',player=self.owner,index=self.rows['Demon']['csvid'],prop='token',value=1);self.emit('assert_matching_permanents',player=self.owner,index=self.rows['Demon']['csvid'],prop='color',value=2)
  self.state()
 def mature(self):
  self.end();self.end();self.emit('untap_step',player=self.owner)
  for ref,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.owner:self.tapped[ref]=False
  self.emit('turn',player=self.owner);self.state()
 def kill_source(self):
  n='Disenchant' if 'Creature' not in self.oracle[self.name]['type_line'] else 'Murder';self.add('removal',n,self.foe,'hand');self.pay_cast('removal',target='source');self.move('source','graveyard');self.state()
 def attack(self,ref='source',*,ground=None,trample=False):
  self.emit('begin_attackers');self.emit('attack',ref=ref,value=1);self.tapped[ref]=True;self.observe(ref,'attacking',1);self.emit('finish_attackers');self.resolve();self.emit('begin_blockers')
  if ground:self.emit('block',ref=ground,other=ref,value=0)
  if trample:
   for b in ('blocker0','blocker1'):self.emit('block',ref=b,other=ref,value=1)
  self.emit('advance_combat')
  if trample:
   for b in ('blocker0',)*2+('blocker1',)*5:self.emit('choose_target',ref=b,player=self.owner)
  self.emit('combat_damage');self.resolve();self.emit('end_combat')
  if trample:
   self.move('blocker0','graveyard');self.move('blocker1','graveyard');self.loss(self.foe,3);self.observe(ref,'damage',4)
  else:self.loss(self.foe,self.token_stats.get(ref,(int(self.oracle[self.objects[ref]['name']]['power']),0))[0]+self.counters[ref]+self.boost.get(ref,(0,0))[0])
  self.state()
 def build(self):
  for p in (0,1):self.deck(p)
  if self.mode=='foreign_owner':
   self.setup[0]=(*self.setup[0][:4],16);self.true_owner['source']=self.foe
  c,m=self.csvid,self.mode
  if c==ADVOCATE:
   if m!='wrong_subtype':self.add('beast','Rumbling Baloth',self.foe if m=='foe_beast' else self.owner,'battlefield')
   else:self.add('wrong','Grizzly Bears',self.owner,'battlefield')
  elif c==RISING:
   if m not in ('zero','cast_short'):self.add('bear','Grizzly Bears',self.foe if m=='enemy_only' else self.owner,'battlefield')
   if m=='two':self.add('bear2','Grizzly Bears',self.owner,'battlefield')
   if m=='flight':self.add('ground','Grizzly Bears',self.foe,'battlefield')
  elif c==CITADEL:
   for i in range(0 if m in ('zero','cast_short') else 3 if m in ('three','tapped','opponent_end') else 1):self.add(f'land{i}','Island',self.owner,'battlefield')
   for i in range(3):self.add(f'foe_land{i}','Island',self.foe,'battlefield')
   if m=='tapped':
    for i in range(3):self.add(f'draw{i}','Reach Through Mists',self.owner,'hand')
  elif c==DRUM:
   if m in ('power5','decline','opponent_end'):self.add('qualifier','Spined Wurm',self.owner,'battlefield')
   if m=='power4':self.add('qualifier','Rumbling Baloth',self.owner,'battlefield')
   if m=='enemy5':self.add('qualifier','Spined Wurm',self.foe,'battlefield')
   if m=='temporary5':self.add('qualifier','Grizzly Bears',self.owner,'battlefield');self.add('growth','Giant Growth',self.owner,'hand')
   if m=='mana':self.add('spend','Sol Ring',self.owner,'hand')
  elif c==GLIMMER:
   if m not in ('no_artifact','foreign_artifact','foreign_owner'):self.add('artifact','Spellbook',self.owner,'battlefield')
   if m=='foreign_artifact':self.add('artifact','Spellbook',self.foe,'battlefield')
   if m in ('removed_artifact','opponent_end'):self.add('remove_artifact','Disenchant',self.foe,'hand')
   if m.startswith('mana_'):
    color=m.removeprefix('mana_');name={'black':'Bump in the Night','blue':'Reach Through Mists','green':'Giant Growth','red':'Lightning Bolt','white':'Defiant Strike'}[color];self.add('spend',name,self.owner,'hand');self.add('bear','Grizzly Bears',self.owner,'battlefield')
  elif c==SPHINX:
   if m=='tapped':self.add('icy','Icy Manipulator',self.owner,'battlefield')
   if m=='flight':self.add('ground','Grizzly Bears',self.foe,'battlefield')
  elif c==SYGG:
   if m!='cast_short':self.add('history','Bump in the Night' if m=='nondamage3' else 'Shock' if m in ('damage2','aggregate') else 'Lightning Bolt',self.foe if m=='own_loss' else self.owner,'hand')
   if m=='aggregate':self.add('history2','Shock',self.owner,'hand')
   if m=='healed':self.add('heal',"Whitesun's Passage",self.foe,'hand')
  elif c==BLITZ:
   if m=='trample':
    for i in range(2):self.add('blocker'+str(i),'Grizzly Bears',self.foe,'battlefield')
   if m=='opponent_end':self.add('flash','Leyline of Anticipation',self.owner,'hand')
 def run(self):
  self.build()
  for p in (0,1):self.fund(p,ZERO)
  self.emit('present_ai_dialogs',value=1);self.emit('turn',player=self.owner)
  if self.csvid==BLITZ and self.mode=='opponent_end':self.pay_cast('flash');self.end();self.emit('turn',player=self.current)
  if not self.play():return
  c,m=self.csvid,self.mode
  if c==ADVOCATE:
   if m=='source_removed':self.kill_source()
   self.end()
   if m in ('repeat','opponent_end'):self.end()
   if m=='repeat':self.end()
  elif c==RISING:
   if m=='flight':self.mature();self.attack('demon_0',ground='ground');self.end()
   else:
    self.end()
    if m=='repeat':self.end();self.end()
  elif c==CITADEL:
   if m=='tapped':
    for i in range(3):
     self.emit('activate',ref=f'land{i}',value=1);self.tapped[f'land{i}']=True;self.pools[self.owner]=[0,0,1,0,0,0];self.mana('assert_mana',self.owner,self.pools[self.owner]);self.pay_cast(f'draw{i}',from_pool=True);self.draw(self.owner)
   if m=='source_removed':self.kill_source()
   self.end()
   if m=='opponent_end':self.end()
  elif c==DRUM:
   if m=='temporary5':self.pay_cast('growth',target='qualifier');self.boost['qualifier']=(3,3);self.state()
   if m=='sick':self.emit('can_activate',ref='source',value=0);self.state();return
   if m=='mana':
    self.mature();self.emit('can_activate',ref='source',value=1);self.emit('activate',ref='source',value=1);self.tapped['source']=True;self.pools[self.owner]=[1,0,0,0,0,0];self.mana('assert_mana',self.owner,self.pools[self.owner]);self.pay_cast('spend',from_pool=True);self.emit('can_activate',ref='source',value=0);self.state();return
   self.end()
   if m=='opponent_end':self.end()
  elif c==GLIMMER:
   if m=='opponent_end':self.end();self.emit('turn',player=self.current)
   if m in ('opponent_end','removed_artifact'):self.pay_cast('remove_artifact',target='artifact');self.move('artifact','graveyard');self.state()
   if m.startswith('mana_'):
    color={'black':1,'blue':2,'green':3,'red':4,'white':5}[m.removeprefix('mana_')];self.emit('choose_color',player=self.owner,value=color);self.emit('activate',ref='source',value=1);self.tapped['source']=True;self.pools[self.owner][color]=1;self.mana('assert_mana',self.owner,self.pools[self.owner]);self.emit('can_activate',ref='source',value=0)
    self.pay_cast('spend',target='bear' if color in (3,5) else None,player_target=self.foe if color==4 else None,from_pool=True)
    if color in (1,4):self.loss(self.foe,3)
    if color in (2,5):self.draw(self.owner)
    if color in (3,5):self.boost['bear']=(3,3) if color==3 else (1,0)
    self.state()
   self.end()
  elif c==SPHINX:
   if m=='source_removed':self.kill_source()
   if m=='tapped':
    self.fund(self.owner,[1,0,0,0,0,0]);self.emit('choose_target',ref='source',player=self.owner);self.emit('activate',ref='icy',value=1);self.pools[self.owner]=list(ZERO);self.tapped['icy']=True;self.resolve();self.tapped['source']=True;self.state()
   if m=='flight':self.mature();self.attack(ground='ground')
   self.end()
   if m=='opponent_end':self.end()
  elif c==SYGG:
   if m=='opponent_end':self.end();self.emit('turn',player=self.current)
   target=self.owner if m=='own_loss' else self.foe;self.pay_cast('history',player_target=None if m=='nondamage3' else target);self.loss(target,2 if m in ('damage2','aggregate') else 3)
   if m=='aggregate':self.pay_cast('history2',player_target=self.foe);self.loss(self.foe,2)
   if m=='healed':self.pay_cast('heal');self.life[self.foe]+=5
   if m=='source_removed':self.kill_source()
   self.state();self.end()
   if m=='next_turn_reset':self.end()
  elif c==BLITZ:
   if m=='source_removed':self.kill_source()
   elif m in ('attack','trample'):self.attack(trample=m=='trample')
   self.end()
  if m==MODES[c][0] and self.owner==0:
   run=list(self.steps);blank=('','','',0,0,0,0,0);self.steps=[('capture',*blank),*run,('record_state',*blank),('restore',*blank),*run,('assert_recorded_state',*blank)]

def trial(csvid,name,variant,rows,oracle):
 mode,seat=variant.rsplit('_',1);b=Board(csvid,name,mode,int(seat),rows,oracle);b.run();return b
def expand(name,csvid,declaration,shape,chosen,rows,oracle):
 require_variants(shape,chosen);validate_witnesses(oracle,rows)
 if classify(oracle[name],csvid)!={k:shape[k] for k in ('csvid','printed_cost','payment','ability','keywords')}:raise ValueError('exact registered end-step source required')
 zones={code:n for n,code in ZONES.items()};names={r['csvid']:n for n,r in rows.items()};cases=[]
 for v in chosen:
  b=trial(csvid,name,v,rows,oracle);cases.append(dict(name=f'{PREFIX}_{csvid}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[setup_record(r,zones,names) for r in b.setup],steps=[action(r,zones) for r in b.steps],_recipe=dict(family=FAMILY,version=2,variant=v,params=declaration['params'],oracle_text=declaration['oracle_text'],untested_components=GAPS.get(str(csvid),[]))))
 return cases

# The calibrated eight remain on Board.  New histories and effect branches are
# opt-in and do not change their setup, actions, metadata or source records.
PILOT_IDS=frozenset(SOURCES)
OUTLAW,DERVISH,RESISTANCE,GENERAL,TRUMPETER,DISCORDANT,CINDER=8771,851,2655,14541,16372,2450,16593
OMEN,RAIDERS,FIRESTOKER,IMPATIENCE,ATLAS,PENDULUM,SIRE,REVERENCE=10875,415,9966,4142,4531,2577,13223,10230
MONSOON,LUDEVIC,DESPAIR,VISIONS,TRUMPET,TROUBLESOME=2040,16615,18571,15814,3967,4905
STENCH,SHAKER,QUARRY,DEPRAVITY,SUNMARE,ANGEL,FEED=9436,7969,3925,14516,17105,18987,12180
SERPENT,TROOPER,SHRIEKER,HELLION=8404,13071,14579,18944
SOURCES.update({OUTLAW:'legends.c',DERVISH:'legends.c',RESISTANCE:'mirage.c',GENERAL:'fate_reforged.c',TRUMPETER:'kaladesh.c',DISCORDANT:'mirage.c',CINDER:'commander_2016.c',OMEN:'rise_of_the_eldrazi.c',RAIDERS:'arabian_nights.c',FIRESTOKER:'shards_of_alara.c',IMPATIENCE:'urza_destiny.c',ATLAS:'mercadian_masques.c',PENDULUM:'mirage.c',SIRE:'dragons_maze.c',REVERENCE:'conflux.c',MONSOON:'ice_age.c',LUDEVIC:'commander_2016.c',DESPAIR:'battlebond.c',VISIONS:'shadows_over_innistrad.c',TRUMPET:'urza_legacy.c',TROUBLESOME:'prophecy.c',STENCH:'morningtide.c',SHAKER:'ravnica.c',QUARRY:'urza_saga.c',DEPRAVITY:'fate_reforged.c',SUNMARE:'hour_of_devastation.c',ANGEL:'m19.c',FEED:'dark_ascension.c',SERPENT:'coldsnap.c',TROOPER:'gatecrash.c',SHRIEKER:'fate_reforged.c',HELLION:'m19.c'})
for cid in (OUTLAW,DERVISH):MODES[cid]=('hit','noncombat','self_damage','creature_damage','protection_target','protection_block','protection_defend','repeat','cast_short')
MODES.update({
 RESISTANCE:('damage','undamaged','twice','remove_counters','defender','air_block','cast_short'),
 GENERAL:('one','three','zero','foe_only','opponent_end','cast_short'),
 TRUMPETER:('own_counter','foe_counter','source_counter','land_counter','no_counter','next_turn_reset','cast_short'),
 DISCORDANT:('foe_turn_damage','own_turn_damage','nondamage','remove_external','reset','cast_short'),
 CINDER:('idle','two_idle','remove_counters','source_attack','other_attack','foe_attack','cast_short'),
 OMEN:('reveal','land','x_card','decline','empty','opponent_end','cast_short'),
 RAIDERS:('fresh','idle','attack','opponent_end','cast_short'),
 FIRESTOKER:('power5','power4','enemy5','temporary5','decline','self_target','walker','mana','sick','cast_short'),
 IMPATIENCE:('initial_cast','idle','own_cast','other_cast','land','countered','cast_short'),
 ATLAS:('no_land','land','decline','opponent_end','next_turn_reset','cast_short'),
 PENDULUM:('five','six','three','opponent_five','inactive_five','cast_short'),
 SIRE:('both','empty','foreign_owner','opponent_end','cast_short'),
 REVERENCE:('self','other','temporary5','decline','defender','air_block','cast_short'),
 MONSOON:('island','nonbasic_island','wrong_type','tapped','opponent_end','cast_short'),
 LUDEVIC:('opponent_loss','own_loss','decline','opponent_end','no_loss','cast_short'),
 DESPAIR:('damage','nondamage','foe_gain','own_gain','removed_gain','next_turn_reset','flight','cast_short'),
 VISIONS:('own','foe_three','foe_two','own_four','cast_short'),
 TRUMPET:('idle','attack','other_idle','pre_tapped','foe_attack','cast_short'),
 TROUBLESOME:('lands','empty','opponent_end','flight','cast_short'),
 STENCH:('goblin','none','foreign_goblin','kindred','last_removed','opponent_end','foreign_owner','flight','cast_short'),
 SHAKER:('own','opponent_end','tapped','no_land','foreign_owner','cast_short'),
 QUARRY:('creature','no_creature','foe_creature','last_removed','opponent_end','foreign_owner','mana_black','mana_blue','mana_green','mana_red','mana_white'),
 DEPRAVITY:('three','two','one','choose_none','own_scope','flight','cast_short'),
 SUNMARE:('gain','no_gain','foe_gain','own_horse','source_unprotected','cast_short'),
 ANGEL:('gain5','gain4','foe_gain','activate','activate_combat','token_combat','cast_short'),
 FEED:('tough2','tough8','boosted','token_only','foe_only','decline','opponent_end','cast_short'),
 SERPENT:('x0','x2','remove_counters','attack','foreign_owner','trample','cast_short'),
 TROOPER:('idle','attack','foreign_owner','trample','cast_short'),
 SHRIEKER:('idle','attack','foreign_owner','trample','cast_short'),
 HELLION:('idle','attack','block','foreign_owner','trample','cast_short'),
})
HUMAN_ONLY.update({(OMEN,'decline'),(FIRESTOKER,'decline'),(FIRESTOKER,'self_target'),(ATLAS,'decline'),(REVERENCE,'decline'),(FEED,'decline'),*((c,'trample') for c in (SERPENT,TROOPER,SHRIEKER,HELLION))})
GAPS.update({str(RESISTANCE):['The exact permanent +0/+1 growth and real Hexmage removal are observed through power/toughness across real turns; no direct +0/+1 counter alias exists.'],str(CINDER):['Fury accumulation and real Hexmage removal are observed by exact successive real damage; no direct fury counter alias exists.'],str(OMEN):['Actual reveal acknowledgements and unchanged library identity/order are observed. Card visibility to each player is not a zone receipt.'],str(LUDEVIC):['Partner deck-construction permission is retained in the whole Oracle record. The ordinary two-player duel fixture has no Commander deck-construction/start mode.'],str(SUNMARE):['Horse token identity is pinned to the actual registered Horse; the other-Horse restriction is tested with real Armored Warhorse destruction. The current property observer has no direct Horse subtype alias.'],str(SERPENT):['Paid X, permanent +1/+0 growth and real Hexmage removal are observed through exact power/toughness; no direct +1/+0 counter alias exists. Human-only exact trample allocation.'],str(TROOPER):['Exact trample allocation is human-only; AI legal allocation is not normalized.'],str(SHRIEKER):['Exact trample allocation is human-only; AI legal allocation is not normalized.'],str(HELLION):['Exact trample allocation is human-only; AI legal allocation is not normalized.']})

class FollowerBoard(Board):
 def __init__(self,*a):
  super().__init__(*a);self.gained=[0,0];self.damage_taken=[0,0];self.cast_history=[0,0];self.land_history=[0,0];self.counter_history=[False,False];self.attacked=set();self.source_hit=False;self.source_damaged=False;self.extra={};self.fury=0;self.serial=0;self.entered=0;self.pending_binds=[];self.token_keys={};self.wall_target='source'
 def power(self,ref):
  o=self.objects[ref];base=self.token_stats[ref][0] if ref in self.token_stats else int(self.oracle[o['name']]['power']);return base+self.counters[ref]+self.boost.get(ref,(0,0))[0]+self.extra.get(ref,(0,0))[0]
 def tough(self,ref):
  o=self.objects[ref];base=self.token_stats[ref][1] if ref in self.token_stats else int(self.oracle[o['name']]['toughness']);return base+self.counters[ref]+self.boost.get(ref,(0,0))[1]+self.extra.get(ref,(0,0))[1]
 def state(self):
  for ref in self.pending_binds:self.emit('bind_permanent_copy',ref=ref,player=self.objects[ref]['player'],value=self.rows[self.objects[ref]['name']]['csvid'],index=0)
  self.pending_binds=[];old=dict(self.boost)
  for ref,(p,t) in self.extra.items():a,b=self.boost.get(ref,(0,0));self.boost[ref]=(a+p,b+t)
  super().state();self.boost=old
  for ref in self.token_stats:
   if self.objects[ref]['zone']=='battlefield':
    observations=[('token',1),('color',self.token_keys[ref]['color'])]
    if self.token_keys[ref]['subtype']!='Horse':observations.append(('subtype_'+self.token_keys[ref]['subtype'],1))
    for prop,value in observations:self.emit('assert_matching_permanents',player=self.objects[ref]['player'],index=self.rows[self.objects[ref]['name']]['csvid'],prop=prop,value=value)
 def pay_cast(self,ref,**kw):
  seat=self.objects[ref]['player'];super().pay_cast(ref,**kw);self.cast_history[seat]+=1
  if 'Planeswalker' in self.oracle[self.objects[ref]['name']]['type_line']:self.move(ref,'battlefield')
 def play(self):
  if self.csvid==QUARRY:self.emit('play_land',ref='source',value=1);self.move('source','battlefield');self.land_history[self.owner]+=1;self.state();return True
  if self.csvid==SERPENT and self.mode!='cast_short':
   x=0 if self.mode in ('x0','foreign_owner') else 4 if self.mode=='trample' else 2;fee=[x,0,0,0,1,0];self.fund(self.owner,fee);self.emit('choose_x',player=self.owner,value=x);self.pay_cast('source',fee=fee,from_pool=True);self.extra['source']=(x,0);self.state();return True
  return super().play()
 def damage(self,seat,n):self.loss(seat,n);self.damage_taken[seat]+=n
 def gain(self,seat,n):
  if self.csvid==DESPAIR and seat==self.foe and self.objects['source']['zone']=='battlefield':return
  self.life[seat]+=n;self.gained[seat]+=n
 def token(self,name,count,power,toughness,*,color,keys=(),subtype=None):
  new=[]
  for _ in range(count):
   ref=f'new_{name}_{len(self.token_stats)}';self.objects[ref]=dict(name=name,player=self.owner,zone='battlefield');self.true_owner[ref]=self.owner;self.tapped[ref]=False;self.counters[ref]=0;self.token_stats[ref]=(power,toughness);self.token_keys[ref]=dict(color=color,subtype=subtype or name,keys=set(keys));new.append(ref)
  return new
 def bind_tokens(self,refs):
  for ref in refs:
   peers=[r for r in self.token_stats if self.objects[r]['name']==self.objects[ref]['name'] and self.objects[r]['zone']=='battlefield'];self.emit('bind_permanent_copy',ref=ref,player=self.owner,value=self.rows[self.objects[ref]['name']]['csvid'],index=peers.index(ref))
 def ready(self):
  self.emit('untap_step',player=self.current)
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=False
  self.emit('turn',player=self.current);self.state()
 def draw_main(self):
  self.emit('untap_step',player=self.current)
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=False
  self.emit('upkeep_step',player=self.current);self.emit('draw_step',player=self.current);self.draw(self.current);self.emit('turn',player=self.current);self.state()
 def optional(self,accept=True):
  if self.owner==0 and accept:self.emit('choose_trigger_source',ref='source',player=0)
 def put_counter(self,ref,n=1):self.counters[ref]+=n;self.counter_history[self.objects[ref]['player']]=True
 def remove_counters(self):
  self.emit('choose_target',ref='source',player=self.owner);self.emit('activate',ref='hexmage',value=1);self.move('hexmage','graveyard');self.resolve();self.counters['source']=0;self.extra['source']=(0,0);self.fury=0;self.state()
 def expected_end(self):
  if self.objects['source']['zone']!='battlefield':return []
  c,m,own=self.csvid,self.mode,self.current==self.owner;new=[]
  if c in (OUTLAW,DERVISH) and self.source_hit:self.put_counter('source')
  elif c==RESISTANCE and self.source_damaged:p,t=self.extra.get('source',(0,0));self.extra['source']=(p,t+1)
  elif c==GENERAL and own:
   amount=sum(o['zone']=='battlefield' and o['player']==self.owner and 'Creature' in self.oracle[o['name']]['type_line'] and self.tapped[r] for r,o in self.objects.items())
   if amount:
    eligible=[r for r,o in self.objects.items() if o['zone']=='battlefield' and o['player']==self.owner and 'Creature' in self.oracle[o['name']]['type_line']];least=min(self.tough(r) for r in eligible);targets=[r for r in eligible if self.tough(r)==least]
    if len(targets)>1:self.emit('choose_target',ref=targets[0],player=self.owner)
    self.put_counter(targets[0],amount)
  elif c==TRUMPETER and self.counter_history[self.owner]:self.put_counter('source')
  elif c==DISCORDANT:
   if own:self.counters['source']=0
   else:self.put_counter('source',self.damage_taken[self.owner])
  elif c==CINDER and not self.attacked:self.fury+=1;self.damage(self.current,self.fury)
  elif c==OMEN and own and self.library[self.owner] and m!='decline':
   self.optional();top=self.objects[self.library[self.owner][0]]['name']
   for p in (0,1):self.emit('choose_zone_card',player=p,value=self.rows[top]['csvid'])
   self.loss(self.foe,int(self.oracle[top]['cmc']))
  elif c==RAIDERS and own and 'source' not in self.attacked and self.serial!=self.entered:self.damage(self.owner,2)
  elif c==FIRESTOKER and own and m!='decline':
   qualifies=any(o['zone']=='battlefield' and o['player']==self.owner and 'Creature' in self.oracle[o['name']]['type_line'] and self.power(r)>=5 for r,o in self.objects.items())
   if qualifies:
    self.optional()
    if m=='walker' and self.objects['walker']['zone']=='battlefield':self.emit('choose_target',ref='walker',player=self.owner);self.emit_after_loyalty=1
    else:target=self.owner if m=='self_target' else self.foe;self.emit('choose_player',player=self.owner,value=target);self.damage(target,2)
  elif c==IMPATIENCE and not self.cast_history[self.current]:self.damage(self.current,2)
  elif c==ATLAS and own and not self.land_history[self.owner] and m!='decline':self.optional();self.draw(self.owner)
  elif c==PENDULUM and self.life[self.current]<=5:self.damage(self.current,2)
  elif c==SIRE:
   for r,o in list(self.objects.items()):
    if o['zone']=='hand':
     if o['player']==0:self.emit('choose_zone_card',player=0,value=self.rows[o['name']]['csvid'])
     self.move(r,'graveyard')
  elif c==REVERENCE and own and m!='decline':
   self.optional();self.emit('choose_target',ref=self.wall_target,player=self.owner);self.gain(self.owner,self.power(self.wall_target))
  elif c==MONSOON:
   targets=[r for r,o in self.objects.items() if o['zone']=='battlefield' and o['player']==self.current and 'Land' in self.oracle[o['name']]['type_line'] and 'Island' in self.oracle[o['name']]['type_line'] and not self.tapped[r]]
   for r in targets:self.tapped[r]=True
   self.damage(self.current,len(targets))
  elif c==LUDEVIC and self.lost[self.foe]:self.emit('choose_dialog',player=self.current,value=int(m=='decline'));self.draw(self.current,0 if m=='decline' else 1)
  elif c==DESPAIR:self.loss(self.foe,self.lost[self.foe])
  elif c==VISIONS:
   self.draw(self.current)
   if not own and sum(o['player']==self.current and o['zone']=='hand' for o in self.objects.values())>=4:self.damage(self.current,2)
  elif c==TRUMPET:
   targets=[r for r,o in self.objects.items() if o['zone']=='battlefield' and o['player']==self.current and 'Creature' in self.oracle[o['name']]['type_line'] and not self.tapped[r] and r not in self.attacked]
   for r in targets:self.tapped[r]=True
   self.damage(self.current,len(targets))
  elif c==TROUBLESOME and own:
   for r,o in self.objects.items():
    if o['zone']=='battlefield' and o['player']==self.owner and 'Land' in self.oracle[o['name']]['type_line']:self.tapped[r]=True
  elif c==STENCH:
   if not any(o['zone']=='battlefield' and o['player']==self.owner and 'Goblin' in self.oracle[o['name']]['type_line'] for o in self.objects.values()):self.move('source','graveyard')
  elif c==SHAKER:
   eligible=[r for r,o in self.objects.items() if o['zone']=='battlefield' and o['player']==self.current and 'Land' in self.oracle[o['name']]['type_line'] and not self.tapped[r]]
   if eligible:
    assert len(eligible)==1
    if self.current==0:self.emit('choose_target',ref=eligible[0],player=0)
    self.move(eligible[0],'graveyard')
  elif c==QUARRY:
   if not any(o['zone']=='battlefield' and o['player']==self.owner and 'Creature' in self.oracle[o['name']]['type_line'] for o in self.objects.values()):self.move('source','graveyard')
  elif c==DEPRAVITY and not own:
   eligible=[r for r,o in self.objects.items() if o['zone']=='battlefield' and o['player']==self.foe and 'Creature' in self.oracle[o['name']]['type_line']]
   if eligible:
    keep=0 if m=='choose_none' else min(2,len(eligible))
    for r in eligible[:keep]:self.emit('choose_target',ref=r,player=self.foe)
    if keep==0:self.emit('choose_cancel_target',player=self.foe)
    for r in eligible[keep:]:self.move(r,'graveyard')
  elif c==SUNMARE and self.gained[self.owner]:new=self.token('Horse',1,5,5,color=32)
  elif c==ANGEL and self.gained[self.owner]>=5:new=self.token('Angel',1,4,4,color=32,keys=('Flying','Vigilance'))
  elif c==FEED and own and m!='decline':
   eligible=[r for r,o in self.objects.items() if o['zone']=='battlefield' and o['player']==self.owner and 'Creature' in self.oracle[o['name']]['type_line'] and r not in self.token_stats]
   if eligible:
    ref=eligible[0];amount=self.tough(ref);self.optional()
    if self.owner==0:self.emit('choose_target',ref=ref,player=0)
    self.move(ref,'graveyard');new=self.token('Wolf',amount,2,2,color=8)
    # The two Bears are interchangeable legal AI sacrifice choices. Bind the
    # actual survivor before inspecting it, rather than assuming a slot choice.
    if m=='opponent_end':self.pending_binds.extend(eligible[1:])
  elif c in (SERPENT,TROOPER):self.move('source','graveyard')
  elif c==SHRIEKER or (c==HELLION and ('source' in self.attacked or getattr(self,'source_blocked',False))):self.move('source','library');p=self.true_owner['source'];self.shuffles[p]+=1;self.ordered[p]=False
  return new
 def end(self):
  assert not any(sum(p) for p in self.pools);new=self.expected_end();self.emit('advance_turn');self.current=1-self.current;self.serial+=1;self.boost.clear();self.lost=[0,0];self.gained=[0,0];self.damage_taken=[0,0];self.cast_history=[0,0];self.land_history=[0,0];self.counter_history=[False,False];self.attacked=set();self.source_hit=False;self.source_damaged=False;self.source_blocked=False;self.bind_tokens(new)
  if getattr(self,'emit_after_loyalty',None):self.emit('assert_counter',ref='walker',prop='loyalty',value=self.emit_after_loyalty)
  self.state()
 def combat(self,attacker='source',*,illegal_block=None,blocker=None,trample=False,prevent=False):
  actor=self.objects[attacker]['player'];defender=1-actor;vigilance=self.csvid==TRUMPET or 'Vigilance' in self.token_keys.get(attacker,{}).get('keys',())
  self.emit('begin_attackers');self.emit('attack',ref=attacker,value=1);self.attacked.add(attacker);self.tapped[attacker]=not vigilance;self.observe(attacker,'tapped',int(not vigilance));self.emit('finish_attackers');self.resolve();self.emit('begin_blockers')
  if illegal_block:self.emit('block',ref=illegal_block,other=attacker,value=0)
  if blocker:self.emit('block',ref=blocker,other=attacker,value=1)
  if trample:
   for b in ('block0','block1'):self.emit('block',ref=b,other=attacker,value=1)
  self.emit('advance_combat');power=self.power(attacker);dealt=power
  if trample:
   for b in ('block0',)*2+('block1',)*(power-2):self.emit('choose_target',ref=b,player=actor)
   dealt=power-4
  elif blocker:dealt=0
  self.emit('combat_damage');self.resolve();self.emit('end_combat')
  if dealt:self.damage(defender,dealt)
  if attacker=='source' and dealt:self.source_hit=True
  if self.csvid==TROOPER or (self.csvid==ANGEL and self.boost.get('source') and attacker=='source'):self.gain(actor,power if blocker or trample else dealt)
  if trample:
   for b in ('block0','block1'):self.move(b,'graveyard')
   if self.tough(attacker)<=4:self.move(attacker,'graveyard')
   else:self.observe(attacker,'damage',4)
  if blocker:
   incoming=self.power(blocker);return_damage=0 if prevent else power
   if incoming and attacker=='source':self.source_damaged=True
   if attacker=='enemy' and blocker=='source':self.source_blocked=True;self.source_damaged=return_damage>0
   if self.tough(attacker)<=incoming:self.move(attacker,'graveyard')
   elif incoming:self.observe(attacker,'damage',incoming)
   if self.tough(blocker)<=return_damage:self.move(blocker,'graveyard')
   elif return_damage:self.observe(blocker,'damage',return_damage)
  self.state()
 def bolt(self,ref,target,amount=3):self.pay_cast(ref,player_target=target);self.damage(target,amount);self.state()
 def prepare(self):
  c,m=self.csvid,self.mode
  if c==OMEN:
   for p in (0,1):
    if p==self.owner and m=='empty':continue
    first='Forest' if m=='land' else 'Fireball' if m=='x_card' else 'Scaled Wurm'
    self.add('top_'+str(p),first if p==self.owner else 'Forest',p,'library')
    for i in range(12):self.add(f'deck_{p}_{i}','Forest',p,'library')
  else:
   for p in (0,1):self.deck(p)
  if m=='foreign_owner':self.setup[0]=(*self.setup[0][:4],16);self.true_owner['source']=self.foe
  if m=='remove_counters':self.add('hexmage','Vampire Hexmage',self.owner,'battlefield')
  if c in (OUTLAW,DERVISH):
   if m in ('noncombat','self_damage'):self.add('grant','Hermetic Study',self.owner,'hand')
   if m=='creature_damage':self.add('wall','Steel Wall',self.foe,'battlefield')
   if m in ('protection_block','protection_defend'):self.add('enemy','Grizzly Bears' if c==OUTLAW else 'Scathe Zombies',self.foe,'battlefield')
   if m=='protection_target':self.add('green','Giant Growth',self.foe,'hand');self.add('black','Murder',self.foe,'hand')
  elif c==RESISTANCE:
   if m in ('damage','twice','remove_counters'):self.add('shock','Shock',self.foe,'hand')
   if m=='twice':self.add('shock2','Shock',self.foe,'hand')
   if m=='air_block':self.add('enemy','Wind Drake',self.foe,'battlefield')
  elif c==GENERAL:
   self.add('least','Suntail Hawk',self.owner,'battlefield')
   for i in range(3 if m=='three' else 1 if m not in ('zero','cast_short') else 0):self.add('tap'+str(i),'Ornithopter',self.foe if m=='foe_only' else self.owner,'battlefield')
  elif c==TRUMPETER:
   if m not in ('no_counter','cast_short'):
    if m=='land_counter':self.add('counter_land','Llanowar Reborn',self.owner,'hand')
    else:self.add('counter_spell','Hunger of the Howlpack',self.owner,'hand');self.add('counter_target','Grizzly Bears',self.foe if m=='foe_counter' else self.owner,'battlefield')
  elif c==DISCORDANT:
   if m in ('foe_turn_damage','own_turn_damage','reset'):self.add('hit','Lightning Bolt',self.foe,'hand')
   if m=='nondamage':self.add('hit','Bump in the Night',self.foe,'hand')
   if m=='remove_external':self.add('counter_spell','Hunger of the Howlpack',self.owner,'hand')
  elif c==CINDER:
   if m in ('other_attack','foe_attack'):self.add('idle','Ornithopter',self.foe if m=='foe_attack' else self.owner,'battlefield')
  elif c==FIRESTOKER:
   if m in ('power5','decline','self_target','walker'):self.add('qualifier','Spined Wurm',self.owner,'battlefield')
   if m=='power4':self.add('qualifier','Rumbling Baloth',self.owner,'battlefield')
   if m=='enemy5':self.add('qualifier','Spined Wurm',self.foe,'battlefield')
   if m=='temporary5':self.add('qualifier','Grizzly Bears',self.owner,'battlefield');self.add('growth','Giant Growth',self.owner,'hand')
   if m=='walker':self.add('walker','Jace Beleren',self.foe,'hand')
   if m=='mana':self.add('spend','Sol Ring',self.owner,'hand')
  elif c==IMPATIENCE:
   if m in ('own_cast','other_cast','countered'):self.add('spell','Reach Through Mists',self.owner if m=='other_cast' else self.foe,'hand')
   if m=='countered':self.add('counter','Counterspell',self.owner,'hand')
   if m=='land':self.add('land','Forest',self.foe,'hand')
  elif c==ATLAS:
   if m in ('land','next_turn_reset'):self.add('land','Forest',self.owner,'hand')
  elif c==PENDULUM:
   actor=self.foe if m in ('five','six','three') else self.owner
   for i in range(4 if m=='six' else 5):self.add('burn'+str(i),'Lightning Bolt',actor,'hand')
   if m in ('six','three'):self.add('burn_last','Shock',actor,'hand')
  elif c==SIRE:
   for p in (0,1):
    for i in range(0 if m=='empty' else 2):self.add(f'hand_{p}_{i}','Forest' if i==0 else 'Island',p,'hand',opponent_owned=m=='foreign_owner')
  elif c==REVERENCE:
   if m=='other':self.add('qualifier','Spined Wurm',self.owner,'battlefield');self.wall_target='qualifier'
   if m=='temporary5':self.add('qualifier','Grizzly Bears',self.owner,'battlefield');self.add('growth','Giant Growth',self.owner,'hand');self.wall_target='qualifier'
   if m=='air_block':self.add('enemy','Wind Drake',self.foe,'battlefield')
  elif c in (MONSOON,TROUBLESOME):
   if m!='empty':
    # A generic-short negative cannot retain ready own mana-producing lands.
    # Keep the opposing land: its mana is unavailable to this caster.
    if m!='cast_short':self.add('land','Forest' if m=='wrong_type' else 'Tundra' if m=='nonbasic_island' else 'Island',self.owner,'battlefield');self.add('other_land','Forest',self.owner,'battlefield')
    self.add('foe_land','Island',self.foe,'battlefield')
   if m=='tapped':self.add('spend','Reach Through Mists',self.owner,'hand')
   if m=='flight':self.add('ground','Grizzly Bears',self.foe,'battlefield')
  elif c==LUDEVIC:
   if m!='no_loss':self.add('hit','Lightning Bolt',self.foe if m=='own_loss' else self.owner,'hand')
  elif c==DESPAIR:
   if m in ('damage','next_turn_reset'):self.add('hit','Lightning Bolt',self.owner,'hand')
   if m=='nondamage':self.add('hit','Bump in the Night',self.owner,'hand')
   if m in ('foe_gain','own_gain','removed_gain'):self.add('heal',"Whitesun's Passage",self.owner if m=='own_gain' else self.foe,'hand')
   if m=='removed_gain':self.add('remove','Murder',self.foe,'hand')
   if m=='flight':self.add('ground','Grizzly Bears',self.foe,'battlefield')
  elif c==VISIONS:
   for i in range(4 if m=='own_four' else 0):self.add('handown'+str(i),'Forest',self.owner,'hand')
   for i in range(3 if m=='foe_three' else 2 if m=='foe_two' else 0):self.add('handfoe'+str(i),'Forest',self.foe,'hand')
  elif c==TRUMPET:
   self.add('bear','Grizzly Bears',self.owner,'battlefield');self.add('enemy','Grizzly Bears',self.foe,'battlefield')
   if m=='other_idle':self.add('idle','Suntail Hawk',self.owner,'battlefield')
   if m=='pre_tapped':self.add('icy','Icy Manipulator',self.owner,'battlefield')
  elif c==STENCH:
   if m not in ('none','foreign_owner','cast_short'):self.add('goblin','Boggart Shenanigans' if m=='kindred' else 'Goblin Piker',self.foe if m=='foreign_goblin' else self.owner,'battlefield')
   if m in ('last_removed','opponent_end'):self.add('remove','Murder',self.foe,'hand')
   if m=='flight':self.add('ground','Grizzly Bears',self.foe,'battlefield')
  elif c==SHAKER:
   if m not in ('no_land','cast_short'):self.add('land','Island',self.owner,'battlefield',opponent_owned=m=='foreign_owner')
   if m=='opponent_end':self.add('foe_land','Island',self.foe,'battlefield')
   if m=='tapped':self.add('spend','Reach Through Mists',self.owner,'hand')
  elif c==QUARRY:
   if m not in ('no_creature','foe_creature','foreign_owner'):self.add('bear','Grizzly Bears',self.owner,'battlefield')
   if m=='foe_creature':self.add('bear','Grizzly Bears',self.foe,'battlefield')
   if m in ('last_removed','opponent_end'):self.add('remove','Murder',self.foe,'hand')
   if m.startswith('mana_'):self.add('spend',{'black':'Bump in the Night','blue':'Reach Through Mists','green':'Giant Growth','red':'Lightning Bolt','white':'Defiant Strike'}[m[5:]],self.owner,'hand')
  elif c==DEPRAVITY:
   for i in range(0 if m=='flight' else 2 if m=='two' else 1 if m=='one' else 3):self.add('victim'+str(i),'Grizzly Bears',self.owner if m=='own_scope' else self.foe,'battlefield')
   if m=='flight':self.add('ground','Grizzly Bears',self.foe,'battlefield')
  elif c==SUNMARE:
   if m in ('gain','foe_gain'):self.add('heal',"Whitesun's Passage",self.foe if m=='foe_gain' else self.owner,'hand')
   if m in ('own_horse','source_unprotected'):self.add('horse','Armored Warhorse',self.owner,'battlefield');self.add('remove','Murder',self.foe,'hand')
   if m=='source_unprotected':self.add('remove2','Murder',self.foe,'hand')
  elif c==ANGEL:
   if m in ('gain5','gain4','foe_gain','token_combat'):self.add('heal','Sacred Nectar' if m=='gain4' else "Whitesun's Passage",self.foe if m=='foe_gain' else self.owner,'hand')
   if m in ('activate_combat','token_combat'):self.add('ground','Grizzly Bears',self.foe,'battlefield')
  elif c==FEED:
   if m not in ('token_only','cast_short'):self.add('victim','Wall of Stone' if m=='tough8' else 'Grizzly Bears',self.foe if m=='foe_only' else self.owner,'battlefield')
   if m=='opponent_end':self.add('victim2','Grizzly Bears',self.owner,'battlefield')
   if m=='boosted':self.add('growth','Giant Growth',self.owner,'hand')
   if m=='token_only':self.add('make_tokens','Raise the Alarm',self.owner,'hand')
  elif c in (SERPENT,TROOPER,SHRIEKER,HELLION):
   if m=='trample':
    for i in range(2):self.add('block'+str(i),'Wind Drake' if c==SHRIEKER else 'Grizzly Bears',self.foe,'battlefield')
   if c==SHRIEKER and m=='attack':self.add('ground','Grizzly Bears',self.foe,'battlefield')
   if c==HELLION and m=='block':self.add('enemy','Memnite',self.foe,'battlefield')

 def run(self):
  self.prepare()
  for p in (0,1):self.fund(p,ZERO)
  self.emit('present_ai_dialogs',value=1);self.emit('turn',player=self.owner)
  if not self.play():return
  c,m=self.csvid,self.mode
  if c in (OUTLAW,DERVISH):
   if m=='protection_target':
    self.emit('can_target_creature',ref='green',other='source',value=int(c==DERVISH));self.emit('can_target_creature',ref='black',other='source',value=int(c==OUTLAW));self.state()
   else:
    self.mature()
    if m in ('noncombat','self_damage'):
     self.pay_cast('grant',target='source');self.emit('choose_player',player=self.owner,value=self.owner if m=='self_damage' else self.foe);self.emit('activate',ref='grant',value=1);self.tapped['source']=True;self.resolve();self.damage(self.owner if m=='self_damage' else self.foe,1);self.source_hit=m=='noncombat';self.state()
    elif m=='protection_defend':
     self.end();self.ready();self.combat('enemy',blocker='source',prevent=True)
    else:self.combat(illegal_block='enemy' if m=='protection_block' else None,blocker='wall' if m=='creature_damage' else None)
    self.end()
    if m=='repeat':self.end();self.ready();self.combat();self.end()
  elif c==RESISTANCE:
   if m=='defender':self.emit('begin_attackers');self.emit('attack',ref='source',value=0);self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.emit('end_combat')
   if m=='air_block':self.mature();self.end();self.ready();self.combat('enemy',blocker='source')
   if m in ('damage','twice','remove_counters'):self.pay_cast('shock',target='source');self.observe('source','damage',2);self.source_damaged=True;self.state()
   self.end()
   if m=='twice':self.pay_cast('shock2',target='source');self.observe('source','damage',2);self.source_damaged=True;self.state();self.end()
   if m=='remove_counters':self.remove_counters()
  elif c==GENERAL:
   if m not in ('zero','cast_short'):
    if m=='foe_only':self.end();self.ready()
    self.emit('begin_attackers')
    for i in range(3 if m=='three' else 1):self.emit('attack',ref='tap'+str(i),value=1);self.tapped['tap'+str(i)]=True;self.attacked.add('tap'+str(i))
    self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.emit('end_combat');self.state()
   self.end()
   if m=='opponent_end':self.end()
  elif c==TRUMPETER:
   if m=='land_counter':self.emit('play_land',ref='counter_land',value=1);self.move('counter_land','battlefield');self.tapped['counter_land']=True;self.put_counter('counter_land')
   elif m!='no_counter':target='source' if m=='source_counter' else 'counter_target';self.pay_cast('counter_spell',target=target);self.put_counter(target)
   self.state();self.end()
   if m=='next_turn_reset':self.end()
  elif c==DISCORDANT:
   if m in ('foe_turn_damage','reset','nondamage'):self.end();self.emit('turn',player=self.current)
   if m=='remove_external':self.pay_cast('counter_spell',target='source');self.put_counter('source')
   elif m=='nondamage':self.pay_cast('hit');self.loss(self.owner,3)
   else:self.bolt('hit',self.owner)
   self.state();self.end()
   if m=='reset':self.end()
  elif c==CINDER:
   if m=='source_attack':self.combat()
   if m=='other_attack':self.combat('idle')
   self.end()
   if m=='two_idle':self.end()
   if m=='remove_counters':self.remove_counters();self.end()
   if m=='foe_attack':self.ready();self.combat('idle');self.end()
  elif c==OMEN:self.end();self.end() if m=='opponent_end' else None
  elif c==RAIDERS:
   if m!='fresh':self.mature()
   if m=='attack':self.combat()
   self.end()
   if m=='opponent_end':self.end()
  elif c==FIRESTOKER:
   if m=='walker':self.end();self.emit('turn',player=self.current);self.pay_cast('walker');self.emit('assert_counter',ref='walker',prop='loyalty',value=3);self.end();self.emit('turn',player=self.current)
   if m=='temporary5':self.pay_cast('growth',target='qualifier');self.boost['qualifier']=(3,3);self.state()
   if m=='sick':self.emit('can_activate',ref='source',value=0);self.state();return
   if m=='mana':
    self.mature();self.emit('activate',ref='source',value=1);self.tapped['source']=True;self.pools[self.owner]=[1,0,0,0,0,0];self.mana('assert_mana',self.owner,self.pools[self.owner]);self.pay_cast('spend',from_pool=True);self.emit('can_activate',ref='source',value=0);self.state();return
   self.end()
  elif c==IMPATIENCE:
   if m!='initial_cast':self.end();self.emit('turn',player=self.current)
   if m in ('own_cast','other_cast'):self.pay_cast('spell');self.draw(self.objects['spell']['player'])
   if m=='land':self.emit('play_land',ref='land',value=1);self.move('land','battlefield');self.land_history[self.foe]+=1
   if m=='countered':
    self.fund(self.foe,[0,0,1,0,0,0]);self.emit('cast',ref='spell',value=1);self.pools[self.foe]=list(ZERO);self.emit('announce_spell',ref='spell');self.fund(self.owner,[0,0,2,0,0,0]);self.emit('cast_response',ref='counter',value=1);self.pools[self.owner]=list(ZERO);self.emit('resolve_response');self.emit('refresh');self.emit('assert_unused_choices');self.emit('assert_stack');self.move('spell','graveyard');self.move('counter','graveyard');self.cast_history[self.foe]+=1;self.cast_history[self.owner]+=1
   self.state();self.end()
  elif c==ATLAS:
   if m in ('land','next_turn_reset'):self.emit('play_land',ref='land',value=1);self.move('land','battlefield');self.land_history[self.owner]+=1
   self.end()
   if m=='opponent_end':self.end()
   if m=='next_turn_reset':self.end();self.end()
  elif c==PENDULUM:
   target=self.foe if m in ('opponent_five','inactive_five') else self.owner
   if m=='opponent_five':self.end();self.emit('turn',player=self.current)
   for i in range(4 if m=='six' else 5):self.bolt('burn'+str(i),target)
   if m in ('six','three'):self.bolt('burn_last',target,2)
   self.end()
  elif c==SIRE:
   self.end()
   if m=='opponent_end':self.draw_main();self.end()
  elif c==REVERENCE:
   if m=='temporary5':self.pay_cast('growth',target='qualifier');self.boost['qualifier']=(3,3);self.state()
   if m=='defender':self.emit('begin_attackers');self.emit('attack',ref='source',value=0);self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.emit('end_combat')
   if m=='air_block':self.mature();self.end();self.ready();self.combat('enemy',blocker='source')
   self.end()
  elif c in (MONSOON,TROUBLESOME):
   if m=='tapped':self.emit('activate',ref='land',value=1);self.tapped['land']=True;self.pools[self.owner]=[0,0,1,0,0,0];self.pay_cast('spend',from_pool=True);self.draw(self.owner)
   if m=='flight':self.mature();self.combat(illegal_block='ground')
   self.end()
   if m=='opponent_end':self.end()
  elif c==LUDEVIC:
   if m=='opponent_end':self.end();self.emit('turn',player=self.current)
   if m!='no_loss':self.bolt('hit',self.owner if m=='own_loss' else self.foe)
   self.end()
  elif c==DESPAIR:
   if m in ('damage','next_turn_reset'):self.bolt('hit',self.foe)
   if m=='nondamage':self.pay_cast('hit');self.loss(self.foe,3)
   if m=='removed_gain':self.pay_cast('remove',target='source');self.move('source','graveyard');self.state()
   if m in ('foe_gain','own_gain','removed_gain'):self.pay_cast('heal');self.gain(self.objects['heal']['player'],5);self.state()
   if m=='flight':self.mature();self.combat(illegal_block='ground')
   self.end()
   if m=='next_turn_reset':self.end()
  elif c==VISIONS:
   self.end()
   if m in ('foe_three','foe_two'):self.end()
  elif c==TRUMPET:
   if m in ('attack','other_idle','foe_attack'):
    self.mature()
    if m=='foe_attack':self.end();self.ready()
    self.combat('enemy' if m=='foe_attack' else 'bear')
   if m=='pre_tapped':self.fund(self.owner,[1,0,0,0,0,0]);self.emit('choose_target',ref='bear',player=self.owner);self.emit('activate',ref='icy',value=1);self.pools[self.owner]=list(ZERO);self.tapped['icy']=True;self.resolve();self.tapped['bear']=True;self.state()
   self.end()
  elif c==STENCH:
   if m=='opponent_end':self.end();self.emit('turn',player=self.current)
   if m in ('last_removed','opponent_end'):self.pay_cast('remove',target='goblin');self.move('goblin','graveyard');self.state()
   if m=='flight':self.mature();self.combat(illegal_block='ground')
   self.end()
  elif c==SHAKER:
   if m=='tapped':self.emit('activate',ref='land',value=1);self.tapped['land']=True;self.pools[self.owner]=[0,0,1,0,0,0];self.pay_cast('spend',from_pool=True);self.draw(self.owner)
   self.end()
   if m=='opponent_end':self.end()
  elif c==QUARRY:
   if m=='opponent_end':self.end();self.emit('turn',player=self.current)
   if m in ('last_removed','opponent_end'):self.pay_cast('remove',target='bear');self.move('bear','graveyard');self.state()
   if m.startswith('mana_'):
    color={'black':1,'blue':2,'green':3,'red':4,'white':5}[m[5:]];self.emit('choose_color',player=self.owner,value=color);self.emit('activate',ref='source',value=1);self.tapped['source']=True;self.pools[self.owner][color]=1;self.mana('assert_mana',self.owner,self.pools[self.owner]);self.pay_cast('spend',target='bear' if color in (3,5) else None,player_target=self.foe if color==4 else None,from_pool=True)
    if color in (1,4):self.loss(self.foe,3)
    if color in (2,5):self.draw(self.owner)
    if color in (3,5):self.boost['bear']=(3,3) if color==3 else (1,0)
    self.state()
   self.end()
  elif c==DEPRAVITY:
   if m=='flight':self.mature();self.combat(illegal_block='ground')
   self.end()
   if m!='own_scope':self.end()
  elif c==SUNMARE:
   if m in ('gain','foe_gain'):self.pay_cast('heal');self.gain(self.objects['heal']['player'],5);self.state()
   if m in ('own_horse','source_unprotected'):
    self.pay_cast('remove',target='source' if m=='source_unprotected' else 'horse')
    if m=='source_unprotected':self.move('source','graveyard')
    self.state()
    if m=='source_unprotected':self.pay_cast('remove2',target='horse');self.move('horse','graveyard');self.state()
   self.end()
  elif c==ANGEL:
   if m in ('activate','activate_combat'):self.mature();self.fund(self.owner,[3,0,0,0,0,3]);self.emit('activate',ref='source',value=1);self.pools[self.owner]=list(ZERO);self.resolve();self.boost['source']=(2,2);self.state()
   if m in ('gain5','gain4','foe_gain','token_combat'):self.pay_cast('heal');self.gain(self.objects['heal']['player'],4 if m=='gain4' else 5);self.state()
   if m=='activate_combat':self.combat(illegal_block='ground')
   self.end()
   if m=='token_combat':self.end();self.ready();ref=next(iter(self.token_stats));self.combat(ref,illegal_block='ground');self.end()
  elif c==FEED:
   if m=='boosted':self.pay_cast('growth',target='victim');self.boost['victim']=(3,3);self.state()
   if m=='token_only':self.pay_cast('make_tokens');refs=self.token('Soldier',2,1,1,color=32);self.bind_tokens(refs);self.state()
   self.end()
   if m=='opponent_end':self.end()
  elif c in (SERPENT,TROOPER,SHRIEKER,HELLION):
   if m=='remove_counters':self.remove_counters()
   if c==HELLION and m in ('attack','trample','foreign_owner'):self.mature()
   if m=='block':self.end();self.ready();self.combat('enemy',blocker='source')
   elif m in ('attack','foreign_owner','trample'):self.combat(trample=m=='trample',illegal_block='ground' if c==SHRIEKER and m=='attack' else None)
   self.end()
  else:raise ValueError(c)
  if m==MODES[c][0] and self.owner==0:
   run=list(self.steps);blank=('','','',0,0,0,0,0);self.steps=[('capture',*blank),*run,('record_state',*blank),('restore',*blank),*run,('assert_recorded_state',*blank)]

def trial(csvid,name,variant,rows,oracle):
 mode,seat=variant.rsplit('_',1);b=(Board if csvid in PILOT_IDS else FollowerBoard)(csvid,name,mode,int(seat),rows,oracle);b.run();return b
