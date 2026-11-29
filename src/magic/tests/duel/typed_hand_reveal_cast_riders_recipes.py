"""Real own-hand typed reveal casting costs and actual creature entry."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import json
from recipes import cost_from_oracle
from hand_and_library_choice_spells_recipes import _CalibratedScene as Board,exact,shaped_steps as base_shapes
FAMILY='typed_hand_reveal_cast_riders';LABEL='TypedHandRevealCastRidersRecipe';SEED=9024
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json');ZONE=dict(hand=0,battlefield=1,library=2,graveyard=3,exile=4);ZERO=(0,)*6
VANQUISHER,STALWART,SNEAK,SENTINELS,SKYMARCHER=1360,1465,9271,15007,18279
MODES={VANQUISHER:('reveal',),STALWART:('reveal',),SNEAK:('reveal',),SENTINELS:('reveal',),SKYMARCHER:('reveal',)}
BUDDY={VANQUISHER:('Llanowar Elves','Elf',3),STALWART:('Goldmeadow Harrier','Kithkin',3),SNEAK:('Goblin Piker','Goblin',3),SENTINELS:('Shivan Dragon','Dragon',0),SKYMARCHER:('Child of Night','Vampire',1)}
EARLY_CONTROLS=((VANQUISHER,'reveal_0'),(STALWART,'reveal_0'),(STALWART,'reveal_1'),(SNEAK,'reveal_0'),(SENTINELS,'reveal_0'),(SENTINELS,'reveal_1'),(SKYMARCHER,'reveal_0'),(SKYMARCHER,'reveal_1'))
GAPS={cid:['Whole pinned source/witness Oracle and registry; substantive buddy_creature or revealed_or_controlled_dragon callback. Real legal-main paid creature cast with actual typed own-hand selection; revealed other card remains in hand, independent nonmatching own card and opposing matching card are unchanged. No manufactured subtype, cast flag, counter, history or callback.', 'Early sparse controls first: actual reveal/notice/payment/entry, controller mirrors where budget/chooser path differs, true snapshot replay. Full payment-choice/typed foil/count/countered and printed keyword combat branches wait for root calibration. No raw Creature can_cast or disabled-mode sentinel is claimed as game legality.', 'Human0 one real reveal-card DIALOG follows the actual typed hand selection; native AI1 reveal has no forced human notice. This is accepted Silvergill1359 helper precedent, which is excluded from new coverage. Hidden renderer visibility and AI preference/cancellation paths stay unclaimed.'] for cid in MODES}
GAPS[VANQUISHER]+=['Printed Deathtouch remains whole Oracle; independent actual lethal-vs-nonlethal combat and noncombat rider scenes are full-matrix intentions, not claimed by this entry control.']
GAPS[SNEAK]+=['Printed Fear remains whole Oracle; real nonblack ground refusal versus legal artifact/black blocking is explicitly reserved for the full matrix, not replaced with generic unblockability or Flying.']
GAPS[SENTINELS]+=['Actual optional Dragon reveal as source is cast, with no battlefield Dragon, must give exactly one+1/+1 counter and3/4 entry. Controlled-as-cast, opponent-only Dragon, decline and cast/entry timing contrasts wait for calibrated matrix. No counter observation is made before entry.']
GAPS[SKYMARCHER]+=['Whole printed Flying and lifelink remain pinned; real ground/air blocking and actual player damage/lifegain/Fog contrasts are reserved full-matrix scenes. No lifegain setter or raw keyword approximation.']
@lru_cache(maxsize=1)
def pins():return json.loads(PROFILE.read_bytes())
def mode_seats(cid):
 for mode in MODES[cid]:
  for p in ((0,) if cid in (VANQUISHER,SNEAK) else (0,1)):yield mode,p
def variants(s):return [f'{mode}_{p}' for mode,p in mode_seats(s['csvid'])]
def classify(record,cid):
 pin=pins()['sources'].get(record.get('name'))
 if cid not in MODES or not pin or pin['registry']['csvid']!=cid or not exact(pin['oracle'],record) or record.get('layout')!='normal':raise ValueError('whole pinned typed-reveal source required')
 return dict(csvid=cid,mana_cost=record['mana_cost'])
def spec(d,r):
 pin=pins()['sources'].get(r.get('name'))
 if not pin:raise ValueError('whole typed-reveal source required')
 s=classify(r,pin['registry']['csvid']);v=d.get('variants')
 if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact typed-reveal declaration required')
 if type(v)is not list or not v or len(v)!=len(set(v)) or any(type(x)is not str for x in v) or set(v)-set(variants(s)):raise ValueError('explicit distinct typed-reveal variants required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for name,p in pins()[group].items():
   if not exact(oracle.get(name),p['oracle']) or not exact(rows.get(name),p['registry']) or p['registry']['kind']!='card':raise ValueError('changed whole typed-reveal identity: '+name)
class Scene(Board):
 def __init__(self,*a,**kw):self.pools=[[0]*6 for _ in range(2)];super().__init__(*a,**kw)
 def configure(self):
  for p in (0,1):self.deck(p,['Craw Wurm']*8);self.add('old_grave'+str(p),'Hill Giant',p,'graveyard');self.add('old_exile'+str(p),'Ornithopter',p,'exile')
  buddy=BUDDY[self.cid][0];self.add('buddy',buddy,self.actor,'hand');self.add('own_foil','Grizzly Bears',self.actor,'hand');self.add('opponent_buddy',buddy,self.foe,'hand')
 def pool(self,p,v=None,write=False):
  if write:self.pools[p]=list(ZERO if v is None else v)
  for color,n in enumerate(self.pools[p] if v is None else v):self.emit('set_mana' if write else 'assert_mana',player=p,color=color,value=n)
 def receipt(self):
  self.emit('assert_stack',value=0);names=sorted({n for n,_,_ in self.cards.values()})
  for p in (0,1):
   self.pool(p);self.emit('assert_life',player=p,value=self.life[p]);self.emit('assert_shuffle_count',player=p,value=0)
   for zone,refs in self.zones[p].items():
    count=Counter(self.cards[r][0] for r in refs);self.emit('assert_zone',player=p,zone=zone,value=len(refs))
    for name in names:self.emit('assert_zone_multiplicity',player=p,zone=zone,index=self.rows[name]['csvid'],value=count[name])
    if zone=='library':
     for i,r in enumerate(refs):self.emit('assert_zone_card',player=p,zone=zone,index=i,value=self.id(r))
  if self.cards['source'][2]=='battlefield':
   self.emit('require_card','source',prop='in_play',value=1);extra=int(self.cid==SENTINELS)
   for stat in ('power','toughness'):self.emit('assert_card','source',prop=stat,value=int(self.oracle[self.name][stat])+extra)
   self.emit('assert_card','source',prop='plus1_counters',value=extra);self.emit('assert_card','source',prop='tapped',value=0);self.emit('assert_card','source',prop='sick',value=1)
 def perform(self):
  p=self.actor;fee=cost_from_oracle(self.oracle[self.name]);self.pool(p,fee,True);self.emit('refresh');self.choose('buddy')
  if p==0:self.emit('choose_dialog',player=0,value=0)
  self.emit('cast','source',value=1);self.move('source','stack');self.pools[p]=list(ZERO);self.pool(p);self.emit('require_card','source',prop='in_hand',value=0);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.resolve();self.move('source','battlefield');self.receipt()
 def play(self):
  self.emit('turn',player=self.actor);self.emit('present_ai_dialogs',value=1)
  for p in (0,1):self.pool(p,write=True)
  self.emit('refresh');self.receipt();self.emit('capture');at=len(self.steps);self.perform();self.receipt();suffix=list(self.steps[at:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(suffix);self.emit('assert_recorded_state')
def shaped_steps(raw):
 for row,d in zip(raw,base_shapes(raw)):
  if row[0]=='present_ai_dialogs':d=dict(op=row[0],value=row[5])
  yield d
def expand(name,csvid,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows)
 if s['csvid']!=csvid:raise ValueError('changed typed-reveal source')
 byid={r['csvid']:n for n,r in rows.items() if r['kind']=='card'};out=[]
 for v in selected:
  mode,p=v.rsplit('_',1);b=Scene(rows[name],int(p),mode,rows,oracle);b.play();setup=[]
  for ref,q,z,cid,state in b.setup:
   item=dict(ref=ref,player=q,zone=tuple(ZONE)[z],name=byid[cid])
   if state:item['state']=[n for bit,n in ((1,'tapped'),(2,'sick'),(16,'opponent_owned')) if state&bit]
   setup.append(item)
  out.append(dict(name=f'{LABEL}_{csvid}_{v}',fixture='empty_main',seed=SEED,setup=setup,steps=list(shaped_steps(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=dict(csvid=csvid,mana_cost=s['mana_cost']),oracle_text=oracle[name]['oracle_text'],untested_components=GAPS[csvid])))
 return out

# Additive full pilot matrix. Original eight reveal controls keep exact bodies.
COMMON=('reveal','no_buddy_pay','choose_pay','choose_reveal','no_buddy_short','colored_short','countered','duplicate_reveal')
MODES={VANQUISHER:COMMON+('deathtouch_combat','deathtouch_fight'),STALWART:COMMON,SNEAK:COMMON+('fear_ground','fear_artifact','fear_black'),SENTINELS:('reveal','decline','no_dragon','controlled','opponent_dragon','controlled_leaves','arrives_late','reanimated','countered','colored_short'),SKYMARCHER:COMMON+('flying_ground','flying_air','lifelink_unblocked','lifelink_fog')}
def mode_seats(cid):
 for mode in MODES[cid]:
  for p in (0,1):yield mode,p
_ControlsScene=Scene
class Scene(_ControlsScene):
 def __init__(self,row,actor,mode,rows,oracle):
  self.plus=int(row['csvid']==SENTINELS and mode in ('reveal','controlled','controlled_leaves'));self.sick=True;self.tapped=False;super().__init__(row,actor,mode,rows,oracle)
 def erase(self,ref):
  n,p,z=self.cards.pop(ref);self.zones[p][z].remove(ref);self.setup=[s for s in self.setup if s[0]!=ref]
 def configure(self):
  super().configure();m,p=self.mode,self.actor
  if m=='reveal':return
  if m in ('no_buddy_pay','no_buddy_short','no_dragon','controlled','opponent_dragon','controlled_leaves','arrives_late'):self.erase('buddy')
  if m=='countered':self.add('reply','Counterspell',self.foe,'hand')
  elif m=='duplicate_reveal':self.add('buddy2',BUDDY[self.cid][0],p,'hand')
  elif m in ('deathtouch_combat','deathtouch_fight'):
   self.add('blocker','Wall of Stone',self.foe,'battlefield')
   if m=='deathtouch_fight':self.add('fight','Prey Upon',p,'hand')
  elif m in ('fear_ground','flying_ground'):self.add('blocker','Grizzly Bears',self.foe,'battlefield')
  elif m in ('fear_artifact','flying_air'):self.add('blocker','Ornithopter',self.foe,'battlefield')
  elif m=='fear_black':self.add('blocker','Walking Corpse',self.foe,'battlefield')
  elif m=='lifelink_fog':self.add('fog','Fog',self.foe,'hand')
  elif m in ('controlled','controlled_leaves'):self.add('dragon','Shivan Dragon',p,'battlefield')
  elif m=='opponent_dragon':self.add('dragon','Shivan Dragon',self.foe,'battlefield')
  if m=='controlled_leaves':self.add('reply','Unsummon',self.foe,'hand')
  elif m=='arrives_late':self.add('dragon','Shivan Dragon',p,'graveyard');self.add('reply','Makeshift Mannequin',p,'hand')
  elif m=='reanimated':
   self.erase('source');self.add('source',self.name,p,'graveyard');self.add('reanimate','Zombify',p,'hand')
 def receipt(self):
  if self.mode=='reveal':return super().receipt()
  at=len(self.steps);super().receipt()
  if self.cards['source'][2]=='battlefield':
   values=dict(power=int(self.oracle[self.name]['power'])+self.plus,toughness=int(self.oracle[self.name]['toughness'])+self.plus,plus1_counters=self.plus,tapped=int(self.tapped),sick=int(self.sick))
   for i in range(at,len(self.steps)):
    s=self.steps[i]
    if s[0]=='assert_card' and s[1]=='source' and s[3] in values:self.steps[i]=(*s[:5],values[s[3]],*s[6:])
 def pending(self):
  p,m=self.actor,self.mode;fee=cost_from_oracle(self.oracle[self.name]);extra=BUDDY[self.cid][2];buffer=0
  if m in ('no_buddy_pay','no_buddy_short'):fee[0]+=extra-int(m=='no_buddy_short')
  elif m in ('choose_pay','choose_reveal'):fee[0]+=extra+5;buffer=5+(extra if m=='choose_reveal' else 0)
  elif m=='colored_short':fee[next(i for i in range(1,6) if fee[i])]-=1;fee[0]+=5
  self.pool(p,fee,True);self.emit('refresh');accepted=m not in ('no_buddy_short','colored_short')
  if accepted:
   if m in ('choose_pay','choose_reveal'):self.emit('choose_dialog',player=p,value=int(m=='choose_pay'))
   reveal=(self.cid!=SENTINELS and m not in ('no_buddy_pay','choose_pay')) or self.cid==SENTINELS and m in ('countered',)
   if reveal:
    self.choose('buddy')
    if p==0:self.emit('choose_dialog',player=0,value=0)
   elif self.cid==SENTINELS and m=='decline':self.done()
  self.emit('cast','source',value=int(accepted));self.emit('assert_unused_choices',value=0)
  if not accepted:
   self.emit('require_card','source',prop='in_hand',value=1);self.emit('assert_stack',value=0);self.pool(p);self.pool(p,write=True);self.receipt();return False
  self.move('source','stack');self.pools[p]=[buffer,0,0,0,0,0];self.pool(p);self.emit('require_card','source',prop='in_hand',value=0);self.emit('assert_stack',value=1);return True
 def finish_entry(self):self.resolve();self.move('source','battlefield');self.receipt()
 def cast_witness(self,ref,targets=(),*,response=False,zone_ref=None):
  n,p,z=self.cards[ref];self.pool(p,cost_from_oracle(self.oracle[n]),True);self.emit('refresh')
  for target in targets:self.emit('choose_target',target,player=p)
  if zone_ref is not None:self.choose(zone_ref,player=p)
  self.emit('cast_response' if response else 'cast',ref,value=1);self.move(ref,'stack');self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=2 if response else 1)
 def mature(self):
  self.emit('advance_scheduled_turn',value=self.foe);self.emit('untap_step',player=self.foe);self.emit('advance_scheduled_turn',value=self.actor);self.emit('untap_step',player=self.actor);self.emit('turn',player=self.actor);self.emit('refresh');self.sick=False;self.tapped=False;self.emit('require_card','source',prop='sick',value=0)
 def combat(self):
  p,m=self.actor,self.mode;self.mature();self.emit('begin_attackers');self.emit('attack','source',value=1);self.tapped=True;self.emit('assert_card','source',prop='attacking',value=1);self.emit('finish_attackers');self.emit('begin_blockers');blocked=m in ('deathtouch_combat','fear_artifact','fear_black','flying_air')
  if 'blocker' in self.cards:self.emit('block','blocker',other='source',value=int(blocked))
  if m=='lifelink_fog':self.cast_witness('fog');self.resolve();self.move('fog','graveyard')
  self.emit('advance_combat');self.emit('assert_card','source',prop='blocked',value=int(blocked));self.emit('combat_damage')
  if blocked:
   bn=self.cards['blocker'][0];bp=int(self.oracle[bn]['power']);bt=int(self.oracle[bn]['toughness']);sp=int(self.oracle[self.name]['power'])
   if sp>=bt or self.cid==VANQUISHER:self.move('blocker','graveyard')
   if bp>=int(self.oracle[self.name]['toughness']):self.move('source','graveyard')
   if self.cid==SKYMARCHER:self.life[p]+=sp
  elif m!='lifelink_fog':self.life[self.foe]-=int(self.oracle[self.name]['power']);self.life[p]+=int(self.oracle[self.name]['power'])*(self.cid==SKYMARCHER)
  self.emit('end_combat');self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.emit('refresh');self.receipt()
 def perform(self):
  if self.mode=='reveal':return super().perform()
  p,m=self.actor,self.mode
  if m=='reanimated':
   self.cast_witness('reanimate',zone_ref='source');self.resolve();self.move('reanimate','graveyard');self.move('source','battlefield');self.emit('bind_permanent','source',player=p,index=-1,value=self.cid);self.receipt();return
  if not self.pending():return
  if m in ('countered','controlled_leaves','arrives_late'):
   self.emit('announce_spell','source')
   if m=='countered':self.cast_witness('reply',response=True)
   elif m=='controlled_leaves':self.cast_witness('reply',('dragon',),response=True)
   else:self.cast_witness('reply',response=True,zone_ref='dragon')
   self.emit('resolve_response');self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.move('reply','graveyard')
   if m=='countered':self.move('source','graveyard')
   else:
    self.move('source','battlefield');self.move('dragon','hand' if m=='controlled_leaves' else 'battlefield')
   self.receipt();return
  self.finish_entry()
  if m in ('choose_pay','choose_reveal'):self.pool(p,write=True);self.receipt()
  elif m=='deathtouch_fight':
   self.cast_witness('fight',('source','blocker'));self.resolve();self.move('fight','graveyard');self.move('blocker','graveyard');self.receipt()
  elif m.startswith(('fear_','flying_','lifelink_')) or m=='deathtouch_combat':self.combat()

_entry_shapes=shaped_steps
def shaped_steps(raw):
 for row,d in zip(raw,_entry_shapes(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op=='choose_target':d=dict(op=op,ref=ref,player=p)
  elif op=='bind_permanent':d=dict(op=op,ref=ref,player=p,index=i,value=v)
  elif op=='advance_scheduled_turn':d=dict(op=op,value=v)
  elif op=='untap_step':d=dict(op=op,player=p)
  elif op in ('attack','block'):d=dict(op=op,ref=ref,value=v,**(dict(other=other) if op=='block' else {}))
  yield d

# Exact source-audited numeric followers after the five-pilot102 certificate.
BLADEWHIRL,BUCCANEER=9139,18182
MODES[BLADEWHIRL]=COMMON;MODES[BUCCANEER]=COMMON
BUDDY[BLADEWHIRL]=('Air Elemental','Elemental',3)
BUDDY[BUCCANEER]=('Rishadan Footpad','Pirate',2)
FOLLOWER_CONTROLS=((BLADEWHIRL,'reveal_0'),(BUCCANEER,'reveal_0'))
for cid,kind,extra in ((BLADEWHIRL,'Elemental',3),(BUCCANEER,'Pirate',2)):
 GAPS[cid]=[f'Whole pinned source/witness Oracle and substantive buddy_creature callback with {kind} own-hand subtype and printed extra generic{extra}. Actual R creature spell, exact Oracle2/1 or2/2 entry, real typed selection/reveal or actual additional fee, both controllers and snapshot replay. No generated callback, source subtype/cost flag, counter/history or free-cast shortcut.', 'Real no-own-match/opponent-only typed foil requires the extra fee; an explicit legal pay/reveal choice is exercised with an affordable neutral surplus and independent exact spent/remaining mana. This numeric follower has printed base generic0, so correct pay behavior is not normalized to the earlier nonzero-base overcharge.', 'Human one source-qualified reveal notice and consumed own typed selection only, no forbidden opponent visibility or AI preference. Cancel/UI-refund and raw Creature CAN_CAST remain explicit held observation boundaries; no protocol/unused/sentinel knowns.']
