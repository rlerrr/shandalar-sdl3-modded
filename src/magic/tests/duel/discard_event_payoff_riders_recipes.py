"""Real discard/cycling events and independent printed payoff/ownership receipts."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import json
from recipes import cost_from_oracle
from hand_and_library_choice_spells_recipes import _CalibratedScene as Board,exact,shaped_steps as base_shapes
FAMILY='discard_event_payoff_riders';LABEL='DiscardEventPayoffRidersRecipe';SEED=9018
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json');ZONE=dict(hand=0,battlefield=1,library=2,graveyard=3,exile=4);ZERO=(0,)*6
MEGRIM,CARESS,WASTE,NOCTURNUS,DRAKE,FAITH,SNIPER,FOCUS=1082,11143,14012,8019,16894,16905,17009,4615
MODES={MEGRIM:('damage','prevention','two_cards','own_discard','empty_target','short_mana','countered'),CARESS:('loss','prevention','two_cards','own_discard','short_mana','countered'),WASTE:('creature','land','nonland','creature_land','own_discard','short_mana','countered'),NOCTURNUS:('pump','fear_ground','fear_artifact','cleanup','own_discard','short_mana','countered'),DRAKE:('cycle_token','discard_pay','air_block','no_budget','opponent_cycle','short_mana','countered'),FAITH:('cycle_pay','discard_pay','one_budget_two','no_budget','opponent_cycle','short_mana','countered'),SNIPER:('cycle_counter','discard_counter','own_target','two_events','no_budget','opponent_cycle','short_mana','countered'),FOCUS:('imposed_draw','imposed_decline','opponent_etb','opponent_discard_foil','empty_target','short_mana','countered')}
GAPS={cid:['Whole pinned source and registry, substantive native callback and printed scope/rider; actual paid cast, discard/cycling and resource/target actions, no fake event/history/counter/mana reward/keyword.','Literal independent card identities/types/counts and distinct owner zones. Actual human named discard choice; AI homogeneous hands avoid card-identity preference assumptions. Source-qualified real chooser order, no unused-plan/strategy/protocol known.','Deterministic operation order and actual snapshot replay. Finite life/library worlds; terminal result envelope and optional-UI policy limits remain explicit original drafts.'] for cid in MODES}
GAPS[MEGRIM]+=['Damage2 per opposing discarded card, own discard foil and actual Urzas Armor prevent1 contrast. A real paid Shock carrier has separately accounted damage2 (or1 under Armor), cost and grave receipt; no still-pending Damage object is called dealt damage.']
GAPS[CARESS]+=['Printed loss2 per opposing discard is distinct from shared native Megrim damage callback. Real Urzas Armor cannot prevent that printed life loss; actual paid Shock carrier prevention is independently counted. Full Oracle is never replaced by native damage wording.']
GAPS[WASTE]+=['Creature->actual2/2blackZombie, land->BB, noncreature-nonland->real draw; Dryad Arbor independently qualifies for creature and land. Actual BB pays Sign in Blood without resetting/funding that pool after the reward. Source Oracle supplies token characteristics independently of generic same-name token printing.']
GAPS[NOCTURNUS]+=['Real +2/+2 per opponent card, Fear versus ground nonblack and artifact blockers, then actual scheduled cleanup expires boost/Fear. Readiness is established before discard. No keyword/attack setters or assumed blocker flags.']
GAPS[DRAKE]+=['Actual own Cycling or discard and real generic1 payment produce a true2/2blueDrake with Flying; actual air blocking proves Flying. Zero budget and opposing cycle are independent foils. Source token P/T/color/Flying, registry ID and native token source are pinned separately from generic bulk token printing.']
GAPS[FAITH]+=['Own real cycling/discard with actual generic1 paid, then owner gain2 and opponent lose2, not damage. Two actual cards with only one budget test per-event payment. Optional decline with ready mana sources requires an actually offered cancel/trigger contract; no unoffered Cancel intent is queued.']
GAPS[SNIPER]+=['Real paid1 then actual target selection, own/foe creatures, permanent -1/-1 counters and actual zero-toughness death. Target plans are queued after actual discard identity/menu plan; no target outside trigger context. Optional unfunded/opponent-cycle foils require no target intent.']
GAPS[FOCUS]+=['Real opposing Mind Rot spell or paid Lilianas Specter ETB ability causes own discard; mandatory gain2/card plus actual optional draw/decline. Same-name Forest hands/library keep immediate native trigger draws strategy-independent. Own-effect cause negatives are preserved original drafts: current phase-only source erroneously opens a draw DIALOG where a correct engine offers none, and no conditional-dialog probe exists this epoch. No protocol known or guessed fallback.']
@lru_cache(maxsize=1)
def pins():return json.loads(PROFILE.read_bytes())
def mode_seats(cid):
 for mode in MODES[cid]:
  for p in (0,1):yield mode,p
def variants(s):return [f'{m}_{p}' for m,p in mode_seats(s['csvid'])]
def classify(record,cid):
 p=pins()['sources'].get(record.get('name'))
 if cid not in MODES or not p or p['registry']['csvid']!=cid or not exact(p['oracle'],record) or record.get('layout')!='normal':raise ValueError('whole pinned discard payoff record required')
 return dict(csvid=cid,mana_cost=record['mana_cost'])
def spec(d,r):
 p=pins()['sources'].get(r.get('name'))
 if not p:raise ValueError('whole source required')
 s=classify(r,p['registry']['csvid']);v=d.get('variants')
 if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact whole discard declaration required')
 if type(v)is not list or not v or len(v)!=len(set(v)) or any(type(x)is not str for x in v) or set(v)-set(variants(s)):raise ValueError('distinct supported discard variants required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for n,p in pins()[group].items():
   if not exact(oracle.get(n),p['oracle']) or not exact(rows.get(n),p['registry']) or p['registry']['kind']!='card':raise ValueError('changed whole payoff identity: '+n)
class Scene(Board):
 def __init__(self,*a,**kw):self.pools=[[0]*6 for _ in range(2)];self.tokens={};self.counters={};self.damage={};self.boost=0;self.discard_receipts=[];super().__init__(*a,**kw)
 def configure(self):
  p,m,cid=self.actor,self.mode,self.cid;self.cycling=cid in (DRAKE,FAITH,SNIPER) and m not in ('discard_pay','discard_counter','one_budget_two','two_events','short_mana','countered');self.discarder=self.foe if cid in (MEGRIM,CARESS,WASTE,NOCTURNUS) and m!='own_discard' or m in ('opponent_cycle','opponent_discard_foil') else p;self.caster=self.foe if cid==FOCUS and m!='opponent_discard_foil' else p
  for q in (0,1):self.deck(q,['Forest']*16);self.add('old_grave'+str(q),'Hill Giant',q,'graveyard');self.add('old_exile'+str(q),'Lightning Bolt',q,'exile')
  if cid in (DRAKE,SNIPER,WASTE):self.token_names=['Drake' if cid==DRAKE else 'Zombie'] if cid in (DRAKE,WASTE) else []
  self.quantity=0 if m=='empty_target' else 2 if m in ('two_cards','one_budget_two','two_events') or cid==FOCUS and m in ('imposed_draw','imposed_decline') else 1
  if self.cycling:self.add('cycle','Tranquil Thicket',self.discarder,'hand')
  elif m not in ('short_mana','countered'):
   self.add('driver',"Liliana's Specter" if m=='opponent_etb' else 'Mind Rot',self.caster,'hand')
   name='Forest' if cid==FOCUS else 'Forest' if cid==WASTE and m=='land' else 'Spellbook' if cid==WASTE and m=='nonland' else 'Dryad Arbor' if cid==WASTE and m=='creature_land' else 'Grizzly Bears'
   for i in range(self.quantity):self.add('cargo'+str(i),name,self.discarder,'hand')
  if cid in (MEGRIM,CARESS) and m not in ('own_discard','empty_target','short_mana','countered'):self.add('carrier','Shock',p,'hand')
  if m=='prevention':self.add('armor',"Urza's Armor",self.discarder,'battlefield')
  if cid==WASTE and m in ('land','creature_land'):self.add('payoff','Sign in Blood',p,'hand')
  if cid==NOCTURNUS and m in ('fear_ground','fear_artifact','cleanup'):self.add('blocker','Ornithopter' if m=='fear_artifact' else 'Grizzly Bears',self.foe,'battlefield')
  if cid==SNIPER:self.add('victim','Grizzly Bears',self.foe,'battlefield')
  if cid==DRAKE and m=='air_block':self.add('attacker','Air Elemental',self.foe,'battlefield');self.add('ground','Grizzly Bears',p,'battlefield')
  if m=='countered':self.add('reply','Counterspell',self.foe,'hand')
 def pool(self,p,v=None,write=False):
  if write:self.pools[p]=list(ZERO if v is None else v)
  for c,n in enumerate(self.pools[p] if v is None else v):self.emit('set_mana' if write else 'assert_mana',player=p,color=c,value=n)
 def pt(self,r):
  if r in self.tokens:return list(self.tokens[r][:2])
  n=self.cards[r][0];a,b=int(self.oracle[n]['power']),int(self.oracle[n]['toughness']);k=self.counters.get(r,0);v=self.boost if r=='source' and self.cid==NOCTURNUS else 0;return [a+v-k,b+v-k]
 def stats(self,required=False):
  for r,(n,p,z) in self.cards.items():
   if z=='battlefield' and r not in self.tokens and 'Creature' in self.oracle[n]['type_line']:
    for prop,value in zip(('power','toughness'),self.pt(r)):self.emit('require_card' if required else 'assert_card',r,prop=prop,value=value)
    self.emit('assert_card',r,prop='damage',value=self.damage.get(r,0));self.emit('assert_card',r,prop='minus1_counters',value=self.counters.get(r,0))
  seen=set()
  for r,(a,b,color) in self.tokens.items():
   n,p,z=self.cards[r]
   if z!='battlefield' or (p,n) in seen:continue
   seen.add((p,n))
   for prop,value in (('power',a),('toughness',b),('color',color),('token',1)):self.emit('assert_matching_permanents',player=p,index=self.rows[n]['csvid'],prop=prop,value=value)
 def receipt(self):
  self.emit('assert_stack',value=0);names=sorted({n for n,_,_ in self.cards.values()})
  for p in (0,1):
   self.pool(p);self.emit('assert_life',player=p,value=self.life[p]);self.emit('assert_shuffle_count',player=p,value=0)
   for z,refs in self.zones[p].items():
    count=Counter(self.cards[r][0] for r in refs);self.emit('assert_zone',player=p,zone=z,value=len(refs))
    for n in names:self.emit('assert_zone_multiplicity',player=p,zone=z,index=self.rows[n]['csvid'],value=count[n])
    if z=='library':
     for i,r in enumerate(refs):self.emit('assert_zone_card',player=p,zone=z,index=i,value=self.id(r))
  self.stats()
 def cast(self,ref='source',target=None,response=False,denied=False,reserve=0,fund=True):
  n,p,_=self.cards[ref];fee=list(cost_from_oracle(self.oracle[n]));budget=list(fee);budget[0]+=reserve
  if denied:budget[next((i for i,v in enumerate(fee) if i and v),0)]-=1
  if fund:self.pool(p,budget,True)
  else:assert self.pools[p]==fee
  self.emit('refresh')
  if not denied and not response and not any(k in self.oracle[n]['type_line'] for k in ('Creature','Artifact')):self.emit('require_can_cast',ref,value=1)
  if not denied and target is not None:self.emit('choose_player' if isinstance(target,int) else 'choose_target','' if isinstance(target,int) else target,player=p,value=target if isinstance(target,int) else 0)
  self.emit('cast_response' if response else 'cast',ref,value=int(not denied));self.emit('assert_unused_choices',value=0)
  if denied:self.pool(p,budget);self.pool(p,write=True);return
  self.pools[p]=[a-b for a,b in zip(self.pools[p],fee)];self.move(ref,'stack');self.emit('require_card',ref,prop='in_hand',value=0);self.pool(p);self.emit('assert_stack',value=2 if response else 1)
 def settle(self,ref,destination='graveyard'):self.resolve();self.move(ref,destination);self.emit('refresh')
 def source(self):
  self.cast(denied=self.mode=='short_mana')
  if self.mode=='short_mana':return False
  if self.mode=='countered':self.emit('announce_spell','source');self.cast('reply',response=True);self.emit('resolve_response');self.emit('assert_unused_choices',value=0);self.move('reply','graveyard');self.move('source','graveyard');return False
  self.settle('source','battlefield');self.stats(True);return True
 def mature(self):
  for q in (self.foe,self.actor):self.emit('advance_scheduled_turn',value=q);self.emit('untap_step',player=q);self.emit('upkeep_step',player=q)
  self.emit('turn',player=self.actor);self.emit('refresh')
 def reward(self,r,pay=True):
  cid,p=self.cid,self.actor;discarder=self.cards[r][1];o=self.oracle[self.cards[r][0]]
  if cid in (MEGRIM,CARESS,NOCTURNUS,WASTE) and discarder!=self.foe:return
  if cid in (DRAKE,FAITH,SNIPER) and (discarder!=p or not pay):return
  if cid==MEGRIM:self.life[discarder]-=1 if self.mode=='prevention' else 2
  elif cid==CARESS:self.life[discarder]-=2
  elif cid==NOCTURNUS:self.boost+=2
  elif cid==WASTE:
   if 'Creature' in o['type_line']:self.spawn('Zombie',2,2,2)
   if 'Land' in o['type_line']:self.pools[p][1]+=2
   if 'Creature' not in o['type_line'] and 'Land' not in o['type_line']:self.draw(p,1)
  elif cid==DRAKE:self.pools[p][0]-=1;self.spawn('Drake',2,2,4)
  elif cid==FAITH:self.pools[p][0]-=1;self.life[p]+=2;self.life[self.foe]-=2
  elif cid==SNIPER:
   self.pools[p][0]-=1;t='source' if self.mode=='own_target' else 'victim';self.emit('choose_target',t,player=p);self.counters[t]=self.counters.get(t,0)+1
   if self.pt(t)[1]<=0:self.move(t,'graveyard')
  elif cid==FOCUS and discarder==p:
   self.life[p]+=2;want=self.mode!='imposed_decline';self.emit('choose_dialog',player=p,value=0 if want else 1)
   if want:self.draw(p,1)
 def spawn(self,name,a,b,color):
  r='token'+str(len(self.tokens));self.cards[r]=(name,self.actor,'battlefield');self.zones[self.actor]['battlefield'].append(r);self.tokens[r]=(a,b,color)
 def discard_plan(self,r,pay=True):
  q=self.cards[r][1]
  if q==0:self.choose(r,player=q)
  elif self.cid==FOCUS and q==self.actor:self.emit('choose_dialog',player=1,value=0) # Actual AI discard notice before same-seat optional draw dialog.
  self.reward(r,pay);self.discard_receipts.append(dict(player=q,csvid=self.id(r),pay=pay));self.move(r,'graveyard')
 def drive_discard(self):
  cid,p,m=self.cid,self.actor,self.mode;paid=cid in (DRAKE,FAITH,SNIPER);budget=0 if m in ('no_budget','opponent_cycle') else 1 if m=='one_budget_two' else self.quantity if paid else 0
  if self.cycling:
   q=self.discarder;self.pool(q,[budget,0,0,1,0,0],True);self.emit('refresh');self.emit('require_can_activate_hand','cycle',value=1);self.emit('choose_dialog',player=q,value=1);self.pools[q][3]-=1;self.reward('cycle',pay=budget>0);self.emit('activate_hand','cycle',value=1);self.move('cycle','graveyard');self.emit('require_card','cycle',prop='in_hand',value=0);self.draw(q,1);self.resolve();self.pool(q)
  else:
   if self.caster!=p:self.emit('advance_scheduled_turn',value=self.foe);self.emit('untap_step',player=self.foe);self.emit('upkeep_step',player=self.foe);self.emit('turn',player=self.foe)
   self.cast('driver',target=None if m=='opponent_etb' else self.discarder,reserve=budget)
   for i in range(self.quantity):self.discard_plan('cargo'+str(i),pay=i<budget)
   self.settle('driver','battlefield' if m=='opponent_etb' else 'graveyard')
  if cid in (MEGRIM,CARESS) and 'carrier' in self.cards:
   self.cast('carrier',target=self.discarder);self.settle('carrier');self.life[self.discarder]-=1 if m=='prevention' else 2
  if cid==WASTE and 'payoff' in self.cards:
   self.receipt();self.cast('payoff',target=p,fund=False);self.draw(p,2);self.life[p]-=2;self.settle('payoff')
 def combat(self):
  m,p=self.mode,self.actor
  if self.cid==NOCTURNUS:
   if m=='cleanup':self.receipt();self.mature();self.boost=0
   self.emit('begin_attackers');self.emit('attack','source',value=1);self.emit('finish_attackers');self.emit('begin_blockers');block=m in ('fear_artifact','cleanup');self.emit('block','blocker',other='source',value=int(block));self.emit('advance_combat');self.emit('combat_damage')
   if block:
    a,b=self.pt('source'),self.pt('blocker');self.damage['source']=b[0];self.damage['blocker']=a[0]
    if b[0]>=a[1]:self.move('source','graveyard')
    if a[0]>=b[1]:self.move('blocker','graveyard')
   else:self.life[self.foe]-=self.pt('source')[0]
   self.emit('end_combat')
  else:
   self.stats();r=next(iter(self.tokens));self.emit('bind_permanent_copy',r,player=p,index=0,value=self.id(r));self.emit('advance_scheduled_turn',value=self.foe);self.emit('untap_step',player=self.foe);self.emit('upkeep_step',player=self.foe);self.emit('turn',player=self.foe);self.emit('begin_attackers');self.emit('attack','attacker',value=1);self.emit('finish_attackers');self.emit('begin_blockers');self.emit('block','ground',other='attacker',value=0);self.emit('block',r,other='attacker',value=1);self.emit('advance_combat');self.emit('combat_damage');self.damage['attacker']=2;self.move(r,'ceased');self.emit('end_combat')
 def perform(self):
  if not self.source():return
  if self.cid==NOCTURNUS and self.mode in ('fear_ground','fear_artifact','cleanup'):self.mature()
  self.drive_discard()
  if self.cid==NOCTURNUS and self.mode in ('fear_ground','fear_artifact','cleanup') or self.cid==DRAKE and self.mode=='air_block':self.combat()
 def play(self):
  self.emit('turn',player=self.actor);self.emit('present_ai_dialogs',value=1);self.emit('observe_search_filters',value=1)
  for p in (0,1):self.pool(p,write=True)
  self.emit('refresh');self.receipt();self.emit('capture');a=len(self.steps);self.perform();self.receipt();suffix=list(self.steps[a:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(suffix);self.emit('assert_recorded_state')
def shaped_steps(raw):
 for row,d in zip(raw,base_shapes(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op=='choose_target':d=dict(op=op,ref=ref,player=p)
  elif op in ('untap_step','upkeep_step'):d=dict(op=op,player=p)
  elif op in ('present_ai_dialogs','advance_scheduled_turn'):d=dict(op=op,value=v)
  elif op in ('require_can_activate_hand','activate_hand'):d=dict(op=op,ref=ref,value=v)
  elif op=='assert_matching_permanents':d=dict(op=op,player=p,index=i,property=prop,value=v)
  elif op=='bind_permanent_copy':d=dict(op=op,ref=ref,player=p,index=i,value=v)
  elif op=='block':d=dict(op=op,ref=ref,other=other,value=v)
  elif op=='attack':d=dict(op=op,ref=ref,value=v)
  yield d
def expand(name,csvid,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows)
 if s['csvid']!=csvid:raise ValueError('changed discard source')
 byid={r['csvid']:n for n,r in rows.items() if r['kind']=='card'};out=[]
 for v in selected:
  mode,p=v.rsplit('_',1);b=Scene(rows[name],int(p),mode,rows,oracle);b.play();setup=[]
  for ref,q,z,cid,state in b.setup:
   item=dict(ref=ref,player=q,zone=tuple(ZONE)[z],name=byid[cid])
   if state:item['state']=['tapped']
   setup.append(item)
  out.append(dict(name=f'{LABEL}_{csvid}_{v}',card=name,fixture='empty_main',seed=SEED,setup=setup,steps=list(shaped_steps(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[csvid])))
 return out

# Additive follower composition. The calibrated pilot class and metadata stay exact.
PILOT_IDS=tuple(MODES)
CONFESSOR,CAIRN,GRIMOIRE,ARCHFIEND,ZENITH,SPHINX=5522,6009,6896,16839,17073,17191
FOLLOWER_MODES={CONFESSOR:('own_discard','opponent_discard','two_cards','own_cycle','opponent_cycle','empty_target','short_mana','countered'),CAIRN:('own_pay','opponent_pay','one_budget_two','air_block','no_budget','short_mana','countered'),GRIMOIRE:('draw','two_cards','own_discard','empty_target','short_mana','countered'),ARCHFIEND:('discard_all','cycle_all','two_events','counter_cleanup','opponent_discard','flying_ground','cycle_source','cycle_source_short','short_mana','countered'),ZENITH:('cycle_flying','discard_flying','foreign_target','cleanup_flying','source_flying','opponent_discard','short_mana','countered'),SPHINX:('cycle_shrink','discard_shrink','two_events','cleanup','opponent_discard','flying_ground','short_mana','countered')}
MODES.update(FOLLOWER_MODES)
for cid in FOLLOWER_MODES:
 GAPS[cid]=['Whole pinned Oracle and substantive primary callback; actual paid source, real discard or paid hand Cycling and exact own/opposing scope. No forged event/history/counter/keyword/reward mana.','Explicit deterministic operation order; source-qualified player-stamped target/trigger decisions and snapshot replay. AI hand identities are homogeneous and no legal AI preference is treated as a rules failure.','Optional trigger acceptance uses existing native source-trigger selection for human0 and native mandatory AI mode. A decline-at-priority source intent that is guaranteed not to be consumed in an earlier response window is not asserted here; original optional-decline drafts remain held rather than unused-plan knowns.']
GAPS[CONFESSOR]+=['Any player real discard/cycling yields optional gain1 per card, own/opponent and two-card counts. Human optional trigger is selected through actual source-linked priority, never a fabricated callback.']
GAPS[CAIRN]+=['Actual W remains after paid Mind Rot (or G cycling), and real charge_mana_while_resolving spends it for source-printed1/1whiteSpiritFlying. Per-card single-W budget, own/opponent scope and actual air block. Settled dead tokens cease and do not remain in any public graveyard. Human zero-W/decline input is held until an actually offered cancel policy is available; AI no-budget is observed without imposing a strategic choice.']
GAPS[GRIMOIRE]+=['Actual paid artifact with no raw artifact can_cast preflight, optional draw1 per opponent card, exact library/hand count and own discard foil. AI library is homogeneous and finite; terminal draw and optional AI decline strategies held.']
GAPS[ARCHFIEND]+=['Own discard or Cycling another card places one permanent -1/-1 counter on every opponent creature, none on own team; repeated events can kill zero toughness, counters survive scheduled cleanup. Real source Flying combat and actual printed Cycling2 from hand, with source absent from battlefield during that self-cycle.']
GAPS[ZENITH]+=['Printed source Flying and actual target Flying until cleanup proved by real green-ground blocker rejection, legal air block by a foreign target, and scheduled cleanup restoring ground block. Own/opposing target belongs to real native selector; opposing discard is a foil. No illegal trigger target is forced just to query a mask.']
GAPS[SPHINX]+=['Actual opponent-only targeted -2/-0 per own discard/cycle, repeated additive effects with unchanged toughness/counters and scheduled expiry. SourceFlying actual ground-block rejection. Own-target legality observer is held because a generic raw callback is not the trigger selector; no illegal selection or strategy known.']
_PilotScene=Scene
_pilot_mode_seats=mode_seats
def mode_seats(cid):
 for mode in MODES[cid]:
  for p in (0,1):
   if cid==CAIRN and mode in ('no_budget','one_budget_two') and p==0:continue
   yield mode,p
class Scene(_PilotScene):
 def __init__(self,*a,**kw):self.shrink={};super().__init__(*a,**kw)
 def configure(self):
  if self.cid in PILOT_IDS:return super().configure()
  cid,p,m=self.cid,self.actor,self.mode
  for q in (0,1):self.deck(q,['Forest']*16);self.add('old_grave'+str(q),'Hill Giant',q,'graveyard');self.add('old_exile'+str(q),'Lightning Bolt',q,'exile')
  self.cycling=m in ('own_cycle','opponent_cycle','cycle_all','cycle_flying','cycle_shrink');self.discarder=self.foe if m in ('opponent_discard','opponent_cycle','opponent_pay') or cid==GRIMOIRE and m!='own_discard' else p;self.caster=p;self.quantity=0 if m=='empty_target' else 2 if m in ('two_cards','two_events','one_budget_two') else 1
  if m=='countered':self.add('reply','Counterspell',self.foe,'hand')
  if m not in ('short_mana','countered','cycle_source','cycle_source_short'):
   if self.cycling:self.add('cycle','Tranquil Thicket',self.discarder,'hand')
   else:
    self.add('driver','Mind Rot',p,'hand')
    for i in range(self.quantity):self.add('cargo'+str(i),'Forest' if cid==GRIMOIRE else 'Grizzly Bears',self.discarder,'hand')
  if cid==ARCHFIEND:
   self.add('own','Grizzly Bears',p,'battlefield');self.add('victim','Grizzly Bears',self.foe,'battlefield');self.add('second','Ornithopter',self.foe,'battlefield')
  if cid==ZENITH:
   self.add('target','Grizzly Bears',self.foe if m=='foreign_target' else p,'battlefield');self.add('blocker','Grizzly Bears',self.foe,'battlefield')
   if m=='foreign_target':self.add('attacker','Air Elemental',p,'battlefield');self.add('ground','Hill Giant',self.foe,'battlefield')
  if cid==SPHINX:self.add('victim','Hill Giant',self.foe,'battlefield');self.add('own','Grizzly Bears',p,'battlefield')
  if cid in (ARCHFIEND,SPHINX) and m=='flying_ground':self.add('blocker','Grizzly Bears',self.foe,'battlefield')
  if cid==CAIRN and m=='air_block':self.add('attacker','Air Elemental',self.foe,'battlefield');self.add('ground','Grizzly Bears',p,'battlefield')
 def pt(self,r):
  result=super().pt(r)
  if self.cid in FOLLOWER_MODES:result[0]-=self.shrink.get(r,0)
  return result
 def reward(self,r,pay=True):
  if self.cid in PILOT_IDS:return super().reward(r,pay)
  cid,p,m=self.cid,self.actor,self.mode;q=self.cards[r][1]
  if cid==GRIMOIRE and q!=self.foe or cid in (ARCHFIEND,ZENITH,SPHINX) and q!=p:return
  if cid in (CONFESSOR,GRIMOIRE,CAIRN) and p==0:self.emit('choose_trigger_source','source',player=p)
  if cid==CONFESSOR:self.life[p]+=1
  elif cid==GRIMOIRE:self.draw(p,1)
  elif cid==CAIRN:
   if pay:self.pools[p][5]-=1;self.spawn('Spirit',1,1,32)
  elif cid==ARCHFIEND:
   for t,(n,owner,z) in list(self.cards.items()):
    if owner==self.foe and z=='battlefield' and 'Creature' in self.oracle[n]['type_line']:
     self.counters[t]=self.counters.get(t,0)+1
     if self.pt(t)[1]<=0:self.move(t,'graveyard')
  elif cid==ZENITH:self.emit('choose_target','target',player=p)
  elif cid==SPHINX:self.emit('choose_target','victim',player=p);self.shrink['victim']=self.shrink.get('victim',0)+2
 def cast(self,ref='source',target=None,response=False,denied=False,reserve=0,fund=True):
  if self.cid!=CAIRN or ref!='driver':return super().cast(ref,target,response,denied,reserve,fund)
  p=self.actor;fee=list(cost_from_oracle(self.oracle[self.cards[ref][0]]));budget=list(fee);budget[5]+=reserve;self.pool(p,budget,True);self.emit('refresh');self.emit('require_can_cast',ref,value=1);self.emit('choose_player',player=p,value=target);self.emit('cast',ref,value=1);self.emit('assert_unused_choices',value=0);self.pools[p]=[a-b for a,b in zip(budget,fee)];self.move(ref,'stack');self.emit('require_card',ref,prop='in_hand',value=0);self.pool(p);self.emit('assert_stack',value=1)
 def drive_discard(self):
  if self.cid in PILOT_IDS:return super().drive_discard()
  cid,p,m=self.cid,self.actor,self.mode;budget=0 if m=='no_budget' else 1 if m=='one_budget_two' else self.quantity if cid==CAIRN else 0
  if self.cycling:
   q=self.discarder;pool=[0,0,0,1,0,budget];self.pool(q,pool,True);self.emit('refresh');self.emit('require_can_activate_hand','cycle',value=1);self.emit('choose_dialog',player=q,value=1);self.pools[q][3]-=1;self.reward('cycle');self.emit('activate_hand','cycle',value=1);self.move('cycle','graveyard');self.emit('require_card','cycle',prop='in_hand',value=0);self.draw(q,1);self.resolve();self.pool(q)
  else:
   self.cast('driver',target=self.discarder,reserve=budget)
   for i in range(self.quantity):self.discard_plan('cargo'+str(i),pay=i<budget if cid==CAIRN else True)
   self.settle('driver')
 def source_cycle(self):
  p=self.actor;short=self.mode=='cycle_source_short';pool=[1 if short else 2,0,0,0,0,0];self.pool(p,pool,True);self.emit('refresh');self.emit('require_can_activate_hand','source',value=int(not short))
  if short:self.pool(p);self.pool(p,write=True);return
  self.emit('choose_dialog',player=p,value=1);self.emit('activate_hand','source',value=1);self.pools[p][0]-=2;self.move('source','graveyard');self.draw(p,1);self.resolve();self.pool(p);self.emit('require_card','source',prop='in_hand',value=0)
 def flying_attack(self,ref,expected_block=False,blocker='blocker'):
  self.emit('begin_attackers');self.emit('attack',ref,value=1);self.emit('finish_attackers');self.emit('begin_blockers');self.emit('block',blocker,other=ref,value=int(expected_block));self.emit('advance_combat');self.emit('combat_damage')
  if expected_block:
   a,b=self.pt(ref),self.pt(blocker);self.damage[ref]=b[0];self.damage[blocker]=a[0]
   if b[0]>=a[1]:self.move(ref,'graveyard')
   if a[0]>=b[1]:self.move(blocker,'graveyard')
  else:self.life[self.foe]-=self.pt(ref)[0]
  self.emit('end_combat')
 def follower_combat(self):
  cid,p,m=self.cid,self.actor,self.mode
  if cid==CAIRN:
   self.stats();r=next(iter(self.tokens));self.emit('bind_permanent_copy',r,player=p,index=0,value=self.id(r));self.emit('advance_scheduled_turn',value=self.foe);self.emit('untap_step',player=self.foe);self.emit('upkeep_step',player=self.foe);self.emit('turn',player=self.foe);self.emit('begin_attackers');self.emit('attack','attacker',value=1);self.emit('finish_attackers');self.emit('begin_blockers');self.emit('block','ground',other='attacker',value=0);self.emit('block',r,other='attacker',value=1);self.emit('advance_combat');self.emit('combat_damage');self.damage['attacker']=1;self.move(r,'ceased');self.emit('end_combat')
  elif cid==ZENITH and m=='foreign_target':
   self.emit('begin_attackers');self.emit('attack','attacker',value=1);self.emit('finish_attackers');self.emit('begin_blockers');self.emit('block','ground',other='attacker',value=0);self.emit('block','target',other='attacker',value=1);self.emit('advance_combat');self.emit('combat_damage');self.damage['attacker']=2;self.move('target','graveyard');self.emit('end_combat')
  elif cid==ZENITH:self.flying_attack('source' if m=='source_flying' else 'target',m=='cleanup_flying')
  else:self.flying_attack('source')
 def perform(self):
  if self.cid in PILOT_IDS:return super().perform()
  cid,p,m=self.cid,self.actor,self.mode
  if cid==ARCHFIEND and m in ('cycle_source','cycle_source_short'):self.source_cycle();return
  if not self.source():return
  combat=cid in (ARCHFIEND,SPHINX) and m=='flying_ground' or cid==ZENITH and m not in ('short_mana','countered','opponent_discard')
  if combat:self.mature()
  if not (m in ('flying_ground','source_flying')):self.drive_discard()
  if cid==ARCHFIEND and m=='counter_cleanup':self.receipt();self.mature()
  if cid==SPHINX and m=='cleanup':self.receipt();self.mature();self.shrink.clear()
  if cid==ZENITH and m=='cleanup_flying':self.receipt();self.mature()
  if combat or cid==CAIRN and m=='air_block':self.follower_combat()
_pilot_shaped_steps=shaped_steps
def shaped_steps(raw):
 for row,d in zip(raw,_pilot_shaped_steps(raw)):
  if row[0]=='choose_trigger_source':d=dict(op=row[0],ref=row[1],player=row[4])
  yield d
