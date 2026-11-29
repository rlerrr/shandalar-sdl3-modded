"""Paid printed riders followed by actual next-turn upkeep draws."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import json
from recipes import cost_from_oracle
from hand_and_library_choice_spells_recipes import _CalibratedScene as Board,exact,shaped_steps as base_shapes
FAMILY='delayed_upkeep_draw_riders';LABEL='DelayedUpkeepDrawRidersRecipe';SEED=9022
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json');ZONE=dict(hand=0,battlefield=1,library=2,graveyard=3,exile=4);ZERO=(0,)*6
JINX,BLOW,LIBRARY,BAUBLE=2215,2019,2311,2314
MODES={JINX:('type_mana',),BLOW:('first_strike',),LIBRARY:('delayed_three',),BAUBLE:('two_lands',)}
CONTROLS={cid:modes[0]+'_0' for cid,modes in MODES.items()}
GAPS={cid:['Full pinned whole source/witness Oracle and substantive callback. Real legal paid cast/activation, independently observable printed rider and exact delayed draw at a real next-turn upkeep. No fabricated legacy/callback/history/type/keyword/counter or draw reward.','Actual advance_turn -> untap_step -> upkeep_step with zero pools and explicit next seat. Delayed hand/library changes are observed before any natural draw_step; a second real upkeep proves no repeat. No cleanup-as-upkeep shortcut, unoffered plan, protocol or AI identity-policy known.','Explicit deterministic operation ordering and snapshot replay. Four positive early controls are diagnostic only; supported mirrors, cost/target/conditional/timing/expiry boundaries and other whole printed branches remain full-pilot work after root calibration. Followers Panic2062 and Arcane Denial2255 stay held.'] for cid in MODES}
GAPS[JINX]+=['Human0 chooses actual basic-land color Blue2. Real target Forest tap producesU, then a genuinely paid Unsummon consumes that same U with no intervening pool refund. Live land-type display/CSVID aliases are not assumed; exact battlefield count/ref liveness plus actual produced/spent mana independently observe the rider. Original post-EOT type/mana restoration and AI selected-color drafts remain to calibrate in the complete pilot.']
GAPS[BLOW]+=['First Strike uses actual paid1W targeting, mature real attack/block declaration and combat damage: a2/2 kills the opposing2/2 before return damage and survives undamaged. No keyword/sickness flag is seeded. Original explicit post-EOT expiry combat remains full-pilot work.']
GAPS[LIBRARY]+=['Actual opponent1 DIALOG chooses Cantrip3, not caster0. Library/hand unchanged immediately; next-turn upkeep draws3 exactly. The alternative actual tutor/selection/shuffle branch and hidden-zone no-find/AI limits remain original full-pilot intents, never a forced chosen find without consumed input.']
GAPS[BAUBLE]+=['Actually cast0 Artifact, then real generic1+tap+sacrifice. Actual target-player menu precedes two basic-land grave selections; optional Cancel policy is retired at the post-activation receipt before the distinct resolution-time reorder loop. Reorder loop really selects a top card and Done. The early control chooses own graveyard; foreign grave/controller and zero-target antecedent/order clauses await calibrated full-pilot expansion.']
@lru_cache(maxsize=1)
def pins():return json.loads(PROFILE.read_bytes())
def mode_seats(cid):
 for mode in MODES[cid]:yield mode,0
def variants(s):return [f'{m}_{p}' for m,p in mode_seats(s['csvid'])]
def classify(record,cid):
 pin=pins()['sources'].get(record.get('name'))
 if cid not in MODES or not pin or pin['registry']['csvid']!=cid or not exact(pin['oracle'],record) or record.get('layout')!='normal':raise ValueError('whole pinned delayed-upkeep source required')
 return dict(csvid=cid,mana_cost=record['mana_cost'])
def spec(d,r):
 pin=pins()['sources'].get(r.get('name'))
 if not pin:raise ValueError('whole delayed-upkeep source required')
 s=classify(r,pin['registry']['csvid']);v=d.get('variants')
 if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact delayed-upkeep declaration required')
 if type(v)is not list or not v or len(v)!=len(set(v)) or any(type(x)is not str for x in v) or set(v)-set(variants(s)):raise ValueError('explicit distinct delayed-upkeep variants required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for n,p in pins()[group].items():
   if not exact(oracle.get(n),p['oracle']) or not exact(rows.get(n),p['registry']) or p['registry']['kind']!='card':raise ValueError('changed whole delayed-upkeep identity: '+n)
class Scene(Board):
 def __init__(self,*a,**kw):self.pools=[[0]*6 for _ in range(2)];self.damage={};super().__init__(*a,**kw)
 def configure(self):
  p=self.actor
  for q in (0,1):self.deck(q,['Craw Wurm']*12);self.add('old_grave'+str(q),'Hill Giant',q,'graveyard');self.add('old_exile'+str(q),'Ornithopter',q,'exile')
  if self.cid==JINX:self.add('land','Forest',p,'battlefield');self.add('bounce','Unsummon',p,'hand');self.add('victim','Grizzly Bears',self.foe,'battlefield')
  elif self.cid==BLOW:self.add('attacker','Grizzly Bears',p,'battlefield');self.add('blocker','Grizzly Bears',self.foe,'battlefield')
  elif self.cid==BAUBLE:self.add('basic_forest','Forest',p,'graveyard');self.add('basic_island','Island',p,'graveyard')
 def pool(self,p,v=None,write=False):
  if write:self.pools[p]=list(ZERO if v is None else v)
  for c,n in enumerate(self.pools[p] if v is None else v):self.emit('set_mana' if write else 'assert_mana',player=p,color=c,value=n)
 def receipt(self):
  self.emit('assert_stack',value=0);names=sorted({n for n,_,_ in self.cards.values()})
  for p in (0,1):
   self.pool(p);self.emit('assert_life',player=p,value=self.life[p]);self.emit('assert_shuffle_count',player=p,value=0)
   for z,refs in self.zones[p].items():
    count=Counter(self.cards[r][0] for r in refs);self.emit('assert_zone',player=p,zone=z,value=len(refs))
    for n in names:
     if self.cid==JINX and z=='battlefield' and n in ('Forest','Island'):continue
     self.emit('assert_zone_multiplicity',player=p,zone=z,index=self.rows[n]['csvid'],value=count[n])
    if z=='library':
     for i,r in enumerate(refs):self.emit('assert_zone_card',player=p,zone=z,index=i,value=self.id(r))
  for ref,(n,p,z) in self.cards.items():
   if z=='battlefield':
    self.emit('assert_card',ref,prop='in_play',value=1)
    if 'Creature' in self.oracle[n]['type_line']:
     for prop in ('power','toughness'):self.emit('assert_card',ref,prop=prop,value=int(self.oracle[n][prop]))
     if ref in self.damage:self.emit('assert_card',ref,prop='damage',value=self.damage[ref])
 def paid(self,ref='source',target=None,*,fund=True):
  n,p,_=self.cards[ref]
  if fund:self.pool(p,ZERO if self.oracle[n]['mana_cost']=='{0}' else cost_from_oracle(self.oracle[n]),True)
  self.emit('refresh')
  if target:self.emit('choose_target',target,player=p)
  self.emit('cast',ref,value=1);self.move(ref,'stack');self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
 def settled(self,ref='source',destination='graveyard'):
  self.resolve();self.move(ref,destination)
 def jinx(self):
  p=self.actor;self.paid(target='land');self.emit('choose_color',player=p,value=2);self.settled();self.emit('require_can_activate','land',value=1);self.emit('activate','land',value=1);self.pools[p][2]=1;self.pool(p);self.emit('assert_card','land',prop='tapped',value=1);self.emit('assert_stack',value=0);self.emit('assert_unused_choices',value=0)
  self.paid('bounce','victim',fund=False);self.settled('bounce');self.move('victim','hand');self.receipt()
 def first_strike(self):
  self.paid(target='attacker');self.settled();self.receipt();self.emit('begin_attackers');self.emit('attack','attacker',value=1);self.emit('finish_attackers');self.emit('begin_blockers');self.emit('block','blocker',other='attacker',value=1);self.emit('advance_combat');self.emit('combat_damage');self.emit('resolve');self.emit('assert_unused_choices',value=0);self.move('blocker','graveyard');self.damage['attacker']=0;self.emit('require_card','attacker',prop='in_play',value=1);self.emit('assert_card','attacker',prop='damage',value=0);self.emit('end_combat');self.receipt()
 def delayed_three(self):
  self.paid();self.emit('choose_dialog',player=self.foe,value=0);self.settled();self.receipt()
 def two_lands(self):
  p=self.actor;self.paid();self.settled(destination='battlefield');self.pool(p,[1,0,0,0,0,0],True);self.emit('refresh');self.emit('require_can_activate','source',value=1);self.emit('choose_player',player=p,value=p);self.choose('basic_forest');self.choose('basic_island');self.emit('choose_optional_zone',player=p,value=self.id('basic_forest'));self.emit('activate','source',value=1);self.move('source','graveyard');self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_card','source',prop='in_play',value=0);self.emit('assert_stack',value=1);self.emit('assert_unused_choices',value=0)
  # Real rearrange_top_x is a repeated move-to-front selector, then Done;
  # choose Island on top of [Forest,Island], yielding [Island,Forest].
  self.choose('basic_island');self.done();self.resolve()
  for ref in ('basic_island','basic_forest'):self.move(ref,'library');self.zones[p]['library'].remove(ref)
  self.zones[p]['library'][0:0]=['basic_island','basic_forest'];self.receipt()
 def next_upkeep(self,p,draws):
  self.emit('advance_turn');self.emit('untap_step',player=p);self.emit('upkeep_step',player=p)
  for _ in range(draws):self.move(self.zones[self.actor]['library'][0],'hand')
  self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.emit('refresh');self.receipt()
 def perform(self):
  {JINX:self.jinx,BLOW:self.first_strike,LIBRARY:self.delayed_three,BAUBLE:self.two_lands}[self.cid]();self.next_upkeep(self.foe,3 if self.cid==LIBRARY else 1);self.next_upkeep(self.actor,0)
 def play(self):
  self.emit('turn',player=self.actor);self.emit('present_ai_dialogs',value=1)
  for p in (0,1):self.pool(p,write=True)
  for p in (self.foe,self.actor):self.emit('advance_turn');self.emit('untap_step',player=p)
  self.emit('turn',player=self.actor);self.emit('refresh');self.receipt();self.emit('capture');at=len(self.steps);self.perform();self.receipt();suffix=list(self.steps[at:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(suffix);self.emit('assert_recorded_state')
def shaped_steps(raw):
 for row,d in zip(raw,base_shapes(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op in ('require_can_activate','can_activate','activate','attack'):d=dict(op=op,ref=ref,value=v)
  elif op=='choose_target':d=dict(op=op,ref=ref,player=p)
  elif op=='untap_step' or op=='upkeep_step':d=dict(op=op,player=p)
  elif op=='present_ai_dialogs':d=dict(op=op,value=v)
  elif op=='block':d=dict(op=op,ref=ref,other=other,value=v)
  yield d
def expand(name,csvid,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows)
 if s['csvid']!=csvid:raise ValueError('changed delayed-upkeep source')
 byid={r['csvid']:n for n,r in rows.items() if r['kind']=='card'};out=[]
 for v in selected:
  mode,p=v.rsplit('_',1);b=Scene(rows[name],int(p),mode,rows,oracle);b.play();setup=[]
  for ref,q,z,cid,state in b.setup:
   item=dict(ref=ref,player=q,zone=tuple(ZONE)[z],name=byid[cid])
   if state:item['state']=[name for bit,name in ((1,'tapped'),(2,'sick'),(16,'opponent_owned'),(32,'token')) if state & bit]
   setup.append(item)
  out.append(dict(name=f'{LABEL}_{csvid}_{v}',card=name,fixture='empty_main',seed=SEED,setup=setup,steps=list(shaped_steps(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[csvid])))
 return out

# Full pilot only. Original four control paths remain exactly unchanged.
_ControlScene=Scene
CONTROL_MODES={cid:modes[0] for cid,modes in MODES.items()}
MODES.update({JINX:('type_mana','foreign_land','type_expiry','color_black','color_green','color_red','color_white','lost_target','countered','short_fee','no_land'),BLOW:('first_strike','foreign_target','expiry','two_delays','cast_upkeep','lost_target','countered','short_fee','no_target'),LIBRARY:('delayed_three','tutor','one_card_tutor','empty_tutor','countered','short_fee'),BAUBLE:('two_lands','one_land','two_same','four_lands','cap_four','foreign_one','foreign_two_same','typed_foils','activate_upkeep','targets_lost','countered','short_fee')})
def mode_seats(cid):
 for mode in MODES[cid]:
  if cid==JINX and mode.startswith('color_'):seats=(0,)
  elif cid==BAUBLE and mode in ('two_lands','four_lands','typed_foils','cap_four','foreign_two_same'):seats=(0,)
  elif cid==BAUBLE and mode=='two_same':seats=(1,)
  else:seats=(0,1)
  for p in seats:yield mode,p
class Scene(_ControlScene):
 def __init__(self,*a,**kw):
  self.shuffles=[0,0];self.cursor=0;self.recipient=0;super().__init__(*a,**kw);self.cursor=self.actor
  if self.cid!=BAUBLE or self.mode==CONTROL_MODES[BAUBLE]:self.recipient=self.actor
 def erase(self,ref):
  if ref not in self.cards:return
  n,p,z=self.cards.pop(ref);self.zones[p][z].remove(ref);self.setup=[s for s in self.setup if s[0]!=ref]
 def configure(self):
  if self.mode==CONTROL_MODES[self.cid]:return super().configure()
  super().configure();p,cid,mode=self.actor,self.cid,self.mode
  if mode in ('countered','lost_target'):self.add('response','Counterspell' if mode=='countered' else 'Boomerang' if cid==JINX else 'Unsummon',self.foe if mode=='countered' else p,'hand')
  if cid==JINX:
   if mode=='no_land':self.erase('land')
   if mode=='foreign_land':
    self.erase('land');self.erase('bounce');self.erase('victim');self.add('land','Forest',self.foe,'battlefield');self.add('bounce','Unsummon',self.foe,'hand');self.add('victim','Grizzly Bears',p,'battlefield')
   if mode=='color_green':self.erase('land');self.add('land','Island',p,'battlefield')
  elif cid==BLOW:
   if mode=='no_target':self.erase('attacker');self.erase('blocker')
   if mode=='two_delays':self.add('second',self.name,p,'hand')
  elif cid==LIBRARY:
   if mode in ('one_card_tutor','empty_tutor'):
    for r in list(self.zones[p]['library']):self.erase(r)
   if mode in ('tutor','one_card_tutor'):self.add('wanted','Island',p,'library')
  elif cid==BAUBLE:
   self.erase('basic_forest');self.erase('basic_island');self.recipient=self.foe if mode.startswith('foreign_') else p
   names=['Forest'] if mode in ('one_land','foreign_one') else ['Forest','Island','Mountain','Plains'] if mode=='four_lands' else ['Forest']*4 if mode=='cap_four' else ['Forest']*2 if mode in ('two_same','foreign_two_same') else ['Forest','Forest'] if mode=='activate_upkeep' and p==1 else ['Forest','Island']
   self.basics=[]
   for i,n in enumerate(names):self.add('basic'+str(i),n,self.recipient,'graveyard');self.basics.append('basic'+str(i))
   if mode=='cap_four':self.add('fifth_basic','Island',p,'graveyard')
   if mode=='typed_foils':self.add('nonbasic','Evolving Wilds',p,'graveyard');self.add('nonland','Grizzly Bears',p,'graveyard')
   if mode=='targets_lost':self.add('crypt',"Tormod's Crypt",p,'hand')
 def receipt(self):
  at=len(self.steps);super().receipt()
  for i in range(at,len(self.steps)):
   s=self.steps[i]
   if s[0]=='assert_shuffle_count':self.steps[i]=s[:5]+(self.shuffles[s[4]],)+s[6:]
 def delays(self,draws,recipient=None):
  recipient=self.actor if recipient is None else recipient
  for amount in (draws,0):
   self.cursor=1-self.cursor;self.emit('advance_turn');self.emit('untap_step',player=self.cursor);self.emit('upkeep_step',player=self.cursor)
   for _ in range(amount):self.move(self.zones[recipient]['library'][0],'hand')
   self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.emit('refresh');self.receipt()
 def rejected(self):
  p=self.actor;fee=list(cost_from_oracle(self.oracle[self.name]));fee[2 if self.cid==JINX else next(i for i,n in enumerate(fee) if n)]-=int(self.mode=='short_fee');self.pool(p,fee,True);self.emit('refresh');self.emit('cast','source',value=0);self.pool(p);self.emit('assert_unused_choices',value=0);self.pool(p,write=True);self.delays(0)
 def response(self,target=None):
  ref='response';n,p,_=self.cards[ref];self.emit('announce_spell','source');self.pool(p,cost_from_oracle(self.oracle[n]),True);self.emit('refresh')
  if target:self.emit('choose_target',target,player=p)
  self.emit('cast_response',ref,value=1);self.move(ref,'stack');self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_stack',value=2);self.emit('resolve_response');self.emit('assert_unused_choices',value=0);self.move(ref,'graveyard');self.move('source','graveyard')
  if target:self.move(target,'hand')
  self.emit('assert_stack',value=0);self.receipt();self.delays(0)
 def jinx_more(self):
  mode,p=self.mode,self.actor
  if mode in ('short_fee','no_land'):self.rejected();return
  if mode in ('countered','lost_target'):
   self.paid(target='land');self.response('land' if mode=='lost_target' else None);return
  color={'color_black':1,'color_green':3,'color_red':4,'color_white':5}.get(mode,2);self.paid(target='land');self.emit('choose_color',player=p,value=color);self.settled();owner=self.cards['land'][1];self.emit('require_can_activate','land',value=1);self.emit('activate','land',value=1);self.pools[owner][color]=1;self.pool(owner);self.emit('assert_card','land',prop='tapped',value=1);self.emit('assert_stack',value=0);self.emit('assert_unused_choices',value=0)
  if mode.startswith('color_'):
   # Independently observe this printed basic-type/mana branch. Leave the real
   # produced mana untouched; delayed timing is separately tested by controls.
   self.receipt();return
  self.paid('bounce','victim',fund=False);self.settled('bounce');self.move('victim','hand');self.receipt();self.delays(1)
  if mode=='type_expiry':
   self.emit('turn',player=p);self.emit('require_can_activate','land',value=1);self.emit('activate','land',value=1);self.pools[p][3]=1;self.pool(p);self.emit('assert_card','land',prop='tapped',value=1);self.emit('assert_stack',value=0);self.emit('assert_unused_choices',value=0)
 def fight(self,attacker,blocker,first):
  self.emit('begin_attackers');self.emit('attack',attacker,value=1);self.emit('finish_attackers');self.emit('begin_blockers');self.emit('block',blocker,other=attacker,value=1);self.emit('advance_combat');self.emit('combat_damage');self.emit('resolve');self.emit('assert_unused_choices',value=0);self.move(blocker,'graveyard')
  if first:self.damage[attacker]=0;self.emit('require_card',attacker,prop='in_play',value=1);self.emit('assert_card',attacker,prop='damage',value=0)
  else:self.move(attacker,'graveyard');self.emit('assert_card',attacker,prop='in_play',value=0)
  self.emit('end_combat');self.receipt()
 def blow_more(self):
  mode,p=self.mode,self.actor
  if mode in ('short_fee','no_target'):self.rejected();return
  if mode in ('countered','lost_target'):self.paid(target='attacker');self.response('attacker' if mode=='lost_target' else None);return
  if mode=='foreign_target':self.cursor=self.foe;self.emit('turn',player=self.foe)
  if mode=='cast_upkeep':self.cursor=self.foe;self.emit('advance_turn');self.emit('untap_step',player=self.cursor);self.emit('upkeep_step',player=self.cursor)
  self.paid(target='blocker' if mode=='foreign_target' else 'attacker');self.settled();self.receipt()
  if mode=='two_delays':self.paid('second','attacker');self.settled('second');self.receipt()
  if mode=='expiry':self.delays(1);self.emit('turn',player=p);self.fight('attacker','blocker',False);return
  if mode!='cast_upkeep':self.fight('blocker','attacker',True) if mode=='foreign_target' else self.fight('attacker','blocker',True)
  self.delays(2 if mode=='two_delays' else 1)
 def library_more(self):
  mode,p=self.mode,self.actor
  if mode=='short_fee':self.rejected();return
  if mode=='countered':self.paid();self.response();return
  self.paid();self.emit('choose_dialog',player=self.foe,value=1)
  if mode!='empty_tutor':self.choose('wanted')
  self.settled();self.shuffles[p]+=1
  if mode!='empty_tutor':self.move('wanted','hand')
  self.receipt();self.delays(0)
 def bauble_more(self):
  mode,p=self.mode,self.actor
  if mode=='countered':self.paid();self.response();return
  self.paid();self.settled(destination='battlefield')
  if mode=='targets_lost':self.paid('crypt');self.settled('crypt',destination='battlefield')
  if mode=='activate_upkeep':self.cursor=self.foe;self.emit('advance_turn');self.emit('untap_step',player=self.cursor);self.emit('upkeep_step',player=self.cursor)
  self.pool(p,ZERO if mode=='short_fee' else [1,0,0,0,0,0],True);self.emit('refresh');self.emit('require_can_activate','source',value=int(mode!='short_fee'))
  if mode=='short_fee':self.emit('activate','source',value=0);self.emit('assert_unused_choices',value=0);self.delays(0);return
  if mode=='typed_foils':self.emit('observe_search_filters',value=1)
  self.emit('choose_player',player=p,value=self.recipient)
  for ref in self.basics:self.choose(ref)
  self.emit('choose_optional_zone',player=p,value=self.id(self.basics[0]));self.emit('activate','source',value=1);self.move('source','graveyard');self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_card','source',prop='in_play',value=0);self.emit('assert_stack',value=1);self.emit('assert_unused_choices',value=0)
  if mode=='typed_foils':
   for ref in ('nonbasic','nonland'):self.emit('assert_offered_legal_card',index=self.id(ref),value=0)
  if mode=='targets_lost':
   self.emit('require_can_activate','crypt',value=1);self.emit('choose_player',player=p,value=p);self.emit('activate','crypt',value=1);self.move('crypt','graveyard');self.emit('assert_stack',value=2);self.resolve()
   for ref in list(self.zones[p]['graveyard']):self.move(ref,'exile')
   self.receipt();self.delays(0);return
  order=list(self.basics)
  if mode=='four_lands':order=[self.basics[i] for i in (1,2,0,3)];self.choose(self.basics[2]);self.choose(self.basics[1]);self.done()
  elif len(order)>1 and self.recipient==p and p==0:
   if mode=='cap_four':self.done()
   else:order.reverse();self.choose(order[0]);self.done()
  # Native AI ordering is legal preference. Its multiple-land worlds contain
  # only identical Forests; no unoffered AI order intent or guessed identity.
  self.resolve()
  for ref in order:self.move(ref,'library');self.zones[self.recipient]['library'].remove(ref)
  self.zones[self.recipient]['library'][0:0]=order;self.receipt();self.delays(1,self.recipient)
 def perform(self):
  if self.mode==CONTROL_MODES[self.cid]:return super().perform()
  {JINX:self.jinx_more,BLOW:self.blow_more,LIBRARY:self.library_more,BAUBLE:self.bauble_more}[self.cid]()

# Two early diagnostic follower controls only; full matrix awaits calibration.
PILOT_IDS=tuple(MODES)
PANIC,DENIAL=2062,2255
MODES[PANIC]=('cannot_block',);MODES[DENIAL]=('draw_two',)
FOLLOWER_CONTROLS={PANIC:'cannot_block_0',DENIAL:'draw_two_0'}
_pilot_mode_seats=mode_seats
def mode_seats(cid):
 if cid in (PANIC,DENIAL):yield MODES[cid][0],0
 else:yield from _pilot_mode_seats(cid)
GAPS[PANIC]=['Full pinned Panic Oracle and substantive primary: paidR Instant cast only during real combat before blockers, target cannot block until EOT, caster draws1 at next-turn upkeep. No fake phase/combat/keyword flags or delayed callback.','Early control begins actual attackers and selects a real mature attacker, validates the printed source admission in the real preblock window, paysR, resolves, then actual blocker declaration is rejected; unblocked2damage and actual next-upkeep draw1/no-repeat are independent physical receipts. No natural draws are conflated.','Original full follow-on cost/target/counter/expiry/mirror/window variants remain after these two follower controls calibrate. No inferred knowns, strict/protocol/unused or AI-strategy baseline; actual snapshot replay and stable serialization.']
GAPS[DENIAL]=['Full pinned Arcane Denial Oracle and substantive primary/delegates: real paid target Instant, real paid1U counterspell response, caster delayed draw1 and target-spell-controller optional0..2 at the next turn upkeep. Source/target spells really leave the stack and no parent spell effect resolves.','Early control uses twelve-card finite libraries, above the native short-library AI preference override; actual target-controller player1 Draw2 DIALOG is explicit. Real next-turn upkeep draws0 one card and1 two cards, with zero pools/stack, physical hand/library/source/grave and second-upkeep no-repeat. No natural draws or AI identity preference claimed.','Original optional Draw1/Pass, source/parent countered, same-controller targets and mirror branches remain full follow-on work after control calibration. No source-only known, manufactured legacy or unsupported terminal-result expectations.']
_PilotScene=Scene
class Scene(_PilotScene):
 def configure(self):
  if self.cid in PILOT_IDS:return super().configure()
  p=self.actor
  for q in (0,1):self.deck(q,['Craw Wurm']*12);self.add('old_grave'+str(q),'Hill Giant',q,'graveyard');self.add('old_exile'+str(q),'Ornithopter',q,'exile')
  if self.cid==PANIC:self.add('attacker','Grizzly Bears',p,'battlefield');self.add('blocker','Grizzly Bears',self.foe,'battlefield')
  else:self.add('parent','Ancestral Recall',self.foe,'hand')
 def panic_control(self):
  self.emit('begin_attackers');self.emit('attack','attacker',value=1);self.pool(self.actor,cost_from_oracle(self.oracle[self.name]),True);self.emit('refresh');self.emit('require_can_cast','source',value=1);self.paid(target='blocker');self.settled();self.emit('finish_attackers');self.emit('begin_blockers');self.emit('block','blocker',other='attacker',value=0);self.emit('advance_combat');self.emit('combat_damage');self.emit('resolve');self.emit('assert_unused_choices',value=0);self.life[self.foe]-=2;self.damage['attacker']=0;self.emit('end_combat');self.receipt();self.delays(1)
 def denial_control(self):
  p,q=self.actor,self.foe;self.pool(q,cost_from_oracle(self.oracle['Ancestral Recall']),True);self.emit('refresh');self.emit('choose_player',player=q,value=q);self.emit('cast','parent',value=1);self.move('parent','stack');self.pools[q]=list(ZERO);self.pool(q);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.emit('announce_spell','parent');self.pool(p,cost_from_oracle(self.oracle[self.name]),True);self.emit('refresh');self.emit('cast_response','source',value=1);self.move('source','stack');self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=2);self.emit('resolve_response');self.emit('assert_unused_choices',value=0);self.move('source','graveyard');self.move('parent','graveyard');self.emit('assert_stack',value=0);self.receipt()
  self.emit('choose_dialog',player=q,value=0);self.cursor=q;self.emit('advance_turn');self.emit('untap_step',player=q);self.emit('upkeep_step',player=q)
  for recipient,count in ((p,1),(q,2)):
   for _ in range(count):self.move(self.zones[recipient]['library'][0],'hand')
  self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.emit('refresh');self.receipt();self.cursor=p;self.emit('advance_turn');self.emit('untap_step',player=p);self.emit('upkeep_step',player=p);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.emit('refresh');self.receipt()
 def perform(self):
  if self.cid in PILOT_IDS:return super().perform()
  self.panic_control() if self.cid==PANIC else self.denial_control()

# Final six-card matrix. All68 calibrated BODY/FULL pairs stay unchanged.
MODES[PANIC]=('cannot_block','expiry','countered','lost_target','borrowed_lost','short_fee','main_phase','at_blockers','offturn','two_defenders')
MODES[DENIAL]=('draw_two','draw_one','decline','own_spell','source_countered','no_stack','short_fee','wrong_color','upkeep_cast','uncounterable')
_control_mode_seats=mode_seats
def mode_seats(cid):
 if cid in (PANIC,DENIAL):
  for mode in MODES[cid]:
   for p in (0,1):yield mode,p
 else:yield from _control_mode_seats(cid)
_AcceptedFollowerScene=Scene
class Scene(_AcceptedFollowerScene):
 def __init__(self,*a,**kw):self.owners={};super().__init__(*a,**kw)
 def configure(self):
  if self.cid in PILOT_IDS or self.mode==MODES[self.cid][0]:return super().configure()
  p,q,cid,mode=self.actor,self.foe,self.cid,self.mode
  for seat in (0,1):self.deck(seat,['Craw Wurm']*12);self.add('old_grave'+str(seat),'Hill Giant',seat,'graveyard');self.add('old_exile'+str(seat),'Ornithopter',seat,'exile')
  if cid==PANIC:
   self.add('attacker','Grizzly Bears',q if mode=='offturn' else p,'battlefield');self.add('blocker','Grizzly Bears',p if mode=='offturn' else q,'battlefield',16 if mode=='borrowed_lost' else 0)
   if mode=='borrowed_lost':self.owners['blocker']=p
   if mode=='two_defenders':self.add('other_blocker','Grizzly Bears',q,'battlefield')
   if mode in ('countered','lost_target','borrowed_lost'):self.add('reply','Counterspell' if mode=='countered' else 'Unsummon',q if mode=='countered' else p,'hand')
  elif cid==DENIAL:
   self.parent_player=p if mode=='own_spell' else q;self.add('parent','Supreme Verdict' if mode=='uncounterable' else 'Ancestral Recall',self.parent_player,'hand')
   if mode=='source_countered':self.add('rebuttal','Counterspell',q,'hand')
   if mode=='uncounterable':self.add('own_creature','Grizzly Bears',p,'battlefield');self.add('foe_creature','Grizzly Bears',q,'battlefield')
 def owner_move(self,ref,zone):
  if ref not in self.owners:return self.move(ref,zone)
  name,p,old=self.cards[ref];self.zones[p][old].remove(ref);owner=self.owners[ref];self.cards[ref]=(name,owner,zone);self.zones[owner][zone].append(ref)
 def finish_panic_combat(self,blocked=False,missing=False):
  self.emit('finish_attackers');self.emit('begin_blockers')
  if not missing:self.emit('block','blocker',other='attacker',value=int(blocked))
  if self.mode=='two_defenders':self.emit('block','other_blocker',other='attacker',value=1);blocked=True
  self.emit('advance_combat');self.emit('combat_damage');self.emit('resolve');self.emit('assert_unused_choices',value=0)
  if blocked:self.move('attacker','graveyard');self.owner_move('other_blocker' if self.mode=='two_defenders' else 'blocker','graveyard')
  else:self.life[self.cards['blocker'][1] if self.mode=='offturn' else self.foe]-=2;self.damage['attacker']=0
  self.emit('end_combat');self.receipt()
 def panic_full(self):
  mode,p,q=self.mode,self.actor,self.foe
  if mode=='expiry':
   self.panic_control();self.emit('turn',player=p);self.emit('begin_attackers');self.emit('attack','attacker',value=1);self.finish_panic_combat(blocked=True);return
  if mode=='offturn':self.cursor=q;self.emit('turn',player=q)
  if mode=='main_phase':
   self.pool(p,cost_from_oracle(self.oracle[self.name]),True);self.emit('refresh');self.emit('require_can_cast','source',value=0);self.emit('cast','source',value=0);self.pool(p);self.emit('assert_unused_choices',value=0);self.emit('require_card','source',prop='in_hand',value=1);self.pool(p,write=True);self.delays(0);return
  self.emit('begin_attackers');self.emit('attack','attacker',value=1)
  if mode=='at_blockers':
   self.emit('finish_attackers');self.emit('begin_blockers');self.pool(p,cost_from_oracle(self.oracle[self.name]),True);self.emit('refresh');self.emit('require_can_cast','source',value=0);self.emit('cast','source',value=0);self.pool(p);self.emit('assert_unused_choices',value=0);self.emit('require_card','source',prop='in_hand',value=1);self.pool(p,write=True);self.emit('block','blocker',other='attacker',value=1);self.emit('advance_combat');self.emit('combat_damage');self.emit('resolve');self.move('attacker','graveyard');self.move('blocker','graveyard');self.emit('end_combat');self.receipt();self.delays(0);return
  if mode=='short_fee':
   self.pool(p,write=True);self.emit('refresh');self.emit('cast','source',value=0);self.emit('assert_unused_choices',value=0);self.emit('require_card','source',prop='in_hand',value=1);self.finish_panic_combat(blocked=True);self.delays(0);return
  self.paid(target='blocker');self.emit('require_card','source',prop='in_hand',value=0)
  if mode in ('countered','lost_target','borrowed_lost'):
   n,controller,_=self.cards['reply'];self.emit('announce_spell','source');self.pool(controller,cost_from_oracle(self.oracle[n]),True);self.emit('refresh')
   if mode!='countered':self.emit('choose_target','blocker',player=controller)
   self.emit('cast_response','reply',value=1);self.move('reply','stack');self.pools[controller]=list(ZERO);self.pool(controller);self.emit('require_card','reply',prop='in_hand',value=0);self.emit('assert_stack',value=2);self.emit('resolve_response');self.emit('assert_unused_choices',value=0);self.move('reply','graveyard');self.move('source','graveyard')
   if mode!='countered':self.owner_move('blocker','hand')
   self.finish_panic_combat(blocked=mode=='countered',missing=mode!='countered');self.delays(0);return
  self.settled();self.finish_panic_combat();self.delays(1)
 def parent_cast(self):
  q=self.parent_player;n=self.cards['parent'][0]
  if self.mode=='uncounterable':self.cursor=q;self.emit('turn',player=q)
  if self.mode=='upkeep_cast':self.cursor=self.foe;self.emit('advance_turn');self.emit('untap_step',player=self.cursor);self.emit('upkeep_step',player=self.cursor)
  self.pool(q,cost_from_oracle(self.oracle[n]),True);self.emit('refresh')
  if n=='Ancestral Recall':self.emit('choose_player',player=q,value=q)
  self.emit('cast','parent',value=1);self.move('parent','stack');self.pools[q]=list(ZERO);self.pool(q);self.emit('assert_unused_choices',value=0);self.emit('require_card','parent',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.emit('announce_spell','parent')
 def denial_delays(self,chosen):
  recipient=self.parent_player;p=self.actor;self.emit('choose_dialog',player=recipient,value=2-chosen)
  self.cursor=1-self.cursor;self.emit('advance_turn');self.emit('untap_step',player=self.cursor);self.emit('upkeep_step',player=self.cursor)
  for who,count in ((p,1),(recipient,chosen)):
   for _ in range(count):self.move(self.zones[who]['library'][0],'hand')
  self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.emit('refresh');self.receipt();self.cursor=1-self.cursor;self.emit('advance_turn');self.emit('untap_step',player=self.cursor);self.emit('upkeep_step',player=self.cursor);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.emit('refresh');self.receipt()
 def denial_full(self):
  mode,p=self.mode,self.actor
  if mode=='no_stack':
   self.pool(p,cost_from_oracle(self.oracle[self.name]),True);self.emit('refresh');self.emit('cast','source',value=0);self.emit('assert_unused_choices',value=0);self.emit('require_card','source',prop='in_hand',value=1);self.pool(p);self.pool(p,write=True);self.delays(0);return
  self.parent_cast();budget=[0,0,1,0,0,0] if mode=='short_fee' else [2,0,0,0,0,0] if mode=='wrong_color' else cost_from_oracle(self.oracle[self.name]);self.pool(p,budget,True);self.emit('refresh');allowed=mode not in ('short_fee','wrong_color');self.emit('cast_response','source',value=int(allowed));self.emit('assert_unused_choices',value=0)
  if not allowed:
   self.emit('require_card','source',prop='in_hand',value=1);self.pool(p);self.pool(p,write=True);self.resolve();self.move('parent','graveyard')
   for _ in range(3):self.move(self.zones[self.parent_player]['library'][0],'hand')
   self.receipt();self.delays(0);return
  self.move('source','stack');self.pools[p]=list(ZERO);self.pool(p);self.emit('require_card','source',prop='in_hand',value=0);self.emit('assert_stack',value=2)
  if mode=='source_countered':
   self.emit('announce_spell','source');q=self.foe;self.pool(q,cost_from_oracle(self.oracle['Counterspell']),True);self.emit('refresh');self.emit('cast_response','rebuttal',value=1);self.move('rebuttal','stack');self.pools[q]=list(ZERO);self.pool(q);self.emit('require_card','rebuttal',prop='in_hand',value=0);self.emit('assert_stack',value=3);self.emit('resolve_response');self.emit('assert_unused_choices',value=0)
   for ref in ('rebuttal','source','parent'):self.move(ref,'graveyard')
   for _ in range(3):self.move(self.zones[self.parent_player]['library'][0],'hand')
   self.receipt();self.delays(0);return
  self.emit('resolve_response');self.emit('assert_unused_choices',value=0);self.move('source','graveyard');self.move('parent','graveyard')
  if mode=='uncounterable':self.move('own_creature','graveyard');self.move('foe_creature','graveyard')
  self.emit('assert_stack',value=0);self.receipt();self.denial_delays(0 if mode=='decline' else 1 if mode=='draw_one' else 2)
 def perform(self):
  if self.cid in PILOT_IDS or self.mode==MODES[self.cid][0]:return super().perform()
  self.panic_full() if self.cid==PANIC else self.denial_full()
