"""Whole-Oracle hand metrics with real paid entry, hand actions and combat."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import json
from recipes import cost_from_oracle
from hand_and_library_choice_spells_recipes import _CalibratedScene as Board,exact,shaped_steps as base_shapes
FAMILY='hand_counted_stat_effects';LABEL='HandCountedStatEffectsRecipe';SEED=9014
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json')
ZONE=dict(hand=0,battlefield=1,library=2,graveyard=3,exile=4);ZERO=(0,)*6
ADAMARO,MULTANI,MASUMARO,DREAD,ARMOR,MEISHIN,SORAMARO,CRAWLER=7597,4025,7689,8199,2967,7692,7752,11510
COMMON=('base','own_draw','foe_draw','discard','short_mana','countered')
MODES={ADAMARO:COMMON+('empty_opponent','pump_layer'),MULTANI:COMMON+('shroud',),MASUMARO:COMMON+('zero_death','pump_layer','counter_layer'),DREAD:COMMON+('zero_hand','two_hand','trample'),ARMOR:COMMON+('foreign_host','pump_layer','counter_layer','aura_removed'),MEISHIN:COMMON+('global_scope','source_removed'),SORAMARO:COMMON+('paid_return','insufficient_activation','foe_only_land','flying_ground','flying_reach'),CRAWLER:COMMON+('nondraw_return','zero_death')}
GAPS={cid:['Logical hand counts exclude real source/helper spells once cast; raw zone0 legacy pending originals are not Oracle hand members. Actual paid casts, library draws, chosen discards and owner-hand returns change the metric. No hand/history/stat/counter setters.','Normal paid source and complete printed riders covered in bounded duel worlds. No terminal deck-loss/win result or multiplayer quantity claim. First positive P/T require guards precede dependent actions. All assertions and actions serialize in explicit deterministic order.','Pure creature callbacks do not expose normal creature casting through raw EVENT_CAN_CAST. Their legality is witnessed by actual paid cast success/costs/in_hand0/entry, without an unsupported preliminary raw callback assertion.'] for cid in MODES}
GAPS[ADAMARO]+=['One real opponent in duel; most-opponent-hand multiplayer choice is outside scope. Own draw is a foil; real opposing draw/discard and zero-opponent-hand state-based death remain distinct.']
GAPS[MULTANI]+=['Both-player logical hand sum and Shroud through actual native can_target_creature queries for both controllers plus a legal creature foil. No fabricated target or unoffered illegal-cast input.']
GAPS[MASUMARO]+=['Characteristic2N is independent of real additive Giant Growth and actual Travel Preparations +1/+1 counter; zero own hand expects real death, not a living0/0 assertion.']
GAPS[DREAD]+=['Trample uses actual ready/declaration/block/damage with a real small blocker; -4N remains distinct from base9/9. Hand growth past lethal threshold expects actual source grave movement.']
GAPS[ARMOR]+=['Actual Aura attachment to own or opposing host; Aura controller hand supplies the bonus. Real source departure, temporary pump and actual counters are independent. Source controller transfer is not claimed; foreign host alone does not transfer Aura control.']
GAPS[MEISHIN]+=['All creatures on both sides lose source-controller hand count from power only. Signed P/T is observed independently from combat damage floor0. Actual source removal restores global effect.']
GAPS[SORAMARO]+=['Actual Flying ground/Reach combat and paid4 + own tapped land return cost before draw1. Insufficient fee uses only tapped own land, so no hidden ready mana producer. Cross-owner controlled-land return is retained as an explicit unexecuted Annex/live-rebind draft, not a fabricated ownership flag.']
GAPS[CRAWLER]+=['Actual own draw3 causes three opponent life-loss triggers, opposing draw does not, and actual own Unsummon hand return is not a draw. Zero own hand expects death. No assumed AI discard identity: the mandatory remaining hand is homogeneous Forest.']
@lru_cache(maxsize=1)
def pins():return json.loads(PROFILE.read_bytes())
def mode_seats(cid):
 for mode in MODES[cid]:
  for p in (0,1):yield mode,p
def variants(s):return [f'{m}_{p}' for m,p in mode_seats(s['csvid'])]
def classify(record,cid):
 p=pins()['sources'].get(record.get('name'))
 if cid not in MODES or not p or p['registry']['csvid']!=cid or not exact(record,p['oracle']) or record.get('layout')!='normal':raise ValueError('whole pinned hand-count record required')
 return dict(csvid=cid,mana_cost=record['mana_cost'])
def spec(d,r):
 p=pins()['sources'].get(r.get('name'))
 if not p:raise ValueError('whole source required')
 s=classify(r,p['registry']['csvid']);v=d.get('variants')
 if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact hand-count declaration required')
 if type(v)is not list or not v or len(v)!=len(set(v)) or any(type(x)is not str for x in v) or set(v)-set(variants(s)):raise ValueError('distinct explicit supported variants required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for n,p in pins()[group].items():
   if not exact(oracle.get(n),p['oracle']) or not exact(rows.get(n),p['registry']) or p['registry']['kind']!='card':raise ValueError('changed hand-count identity: '+n)
class Scene(Board):
 def __init__(self,*a,**kw):self.temporary={};self.counters={};self.damage={};self.shuffles=[0,0];super().__init__(*a,**kw)
 def configure(self):
  p,cid,m=self.actor,self.cid,self.mode;self.host='host';self.target=self.foe
  own=0 if m in ('zero_death','zero_hand') else 2 if m=='two_hand' else 1;foe=0 if m=='empty_opponent' else 3
  for q,n in ((p,own),(self.foe,foe)):
   self.hand(q,['Forest']*n,prefix='protected');self.deck(q,['Grizzly Bears','Island','Forest','Mountain','Plains','Swamp','Air Elemental','Fervor','Forest','Island','Mountain','Plains','Swamp','Forest','Island','Mountain']);self.add('grave'+str(q),'Hill Giant',q,'graveyard');self.add('exile'+str(q),'Ornithopter',q,'exile')
  if m in ('own_draw','foe_draw'):self.add('draw_spell','Ancestral Recall',self.foe if m=='foe_draw' else p,'hand')
  if m=='discard':self.add('discard_spell','Mind Rot',p,'hand')
  if m=='countered':self.add('reply','Counterspell',self.foe,'hand')
  if m in ('pump_layer','counter_layer'):self.add('layer','Giant Growth' if m=='pump_layer' else 'Travel Preparations',p,'hand')
  if cid==ARMOR:self.add('host','Grizzly Bears',self.foe if m=='foreign_host' else p,'battlefield');self.add('host_foil','Hill Giant',p if m=='foreign_host' else self.foe,'battlefield')
  if cid==MEISHIN:
   self.add('own_creature','Grizzly Bears',p,'battlefield');self.add('foe_creature','Hill Giant',self.foe,'battlefield');self.add('noncreature','Spellbook',p,'battlefield')
   if m=='global_scope':self.add('own_zero','Ornithopter',p,'battlefield');self.add('foe_zero','Ornithopter',self.foe,'battlefield')
  if m in ('aura_removed','source_removed'):self.add('removal','Naturalize',self.foe,'hand')
  if m=='shroud':self.add('own_probe','Giant Growth',p,'hand');self.add('foe_probe','Unsummon',self.foe,'hand');self.add('legal_foil','Grizzly Bears',p,'battlefield')
  if m=='trample':self.add('blocker','Grizzly Bears',self.foe,'battlefield')
  if cid==SORAMARO:
   self.land_tapped=True
   self.add('land','Forest',self.foe if m=='foe_only_land' else p,'battlefield',state=1)
   if m in ('flying_ground','flying_reach'):self.add('blocker','Giant Spider' if m=='flying_reach' else 'Grizzly Bears',self.foe,'battlefield')
  if m=='nondraw_return':self.add('return_spell','Unsummon',p,'hand');self.add('returned','Grizzly Bears',p,'battlefield')
 def hand_count(self,p):return len(self.zones[p]['hand'])
 def alive(self,r):return r in self.cards and self.cards[r][2]=='battlefield'
 def creature(self,r):return 'Creature' in self.oracle[self.cards[r][0]]['type_line']
 def pt(self,r):
  n,p,_=self.cards[r];o=self.oracle[n];a=self.hand_count(self.actor);b=self.hand_count(self.foe)
  if r=='source':
   if self.cid==ADAMARO:pt=[b,b]
   elif self.cid==MULTANI:pt=[a+b,a+b]
   elif self.cid==MASUMARO:pt=[2*a,2*a]
   elif self.cid==DREAD:pt=[9-4*a,9-4*a]
   else:pt=[a,a]
  else:pt=[int(o['power']),int(o['toughness'])]
  if self.alive('source') and self.cid==ARMOR and r==self.host:pt=[v+a for v in pt]
  if self.alive('source') and self.cid==MEISHIN:pt[0]-=a
  return [pt[i]+self.temporary.get(r,0)+self.counters.get(r,0) for i in (0,1)]
 def stabilize(self):
  for r in list(self.cards):
   if self.alive(r) and self.creature(r) and self.pt(r)[1]<=0:self.move(r,'graveyard')
 def stats(self,require=False):
  for r in self.cards:
   if self.alive(r) and self.creature(r):
    for prop,v in zip(('power','toughness'),self.pt(r)):self.emit('require_card' if require else 'assert_card',r,prop=prop,value=v)
    self.emit('assert_card',r,prop='plus1_counters',value=self.counters.get(r,0));self.emit('assert_card',r,prop='damage',value=self.damage.get(r,0))
 def receipt(self):
  self.emit('assert_stack',value=0);names=sorted({n for n,_,_ in self.cards.values()})
  for p in (0,1):
   self.mana(p);self.emit('assert_life',player=p,value=self.life[p]);self.emit('assert_shuffle_count',player=p,value=0)
   for z,refs in self.zones[p].items():
    counts=Counter(self.cards[r][0] for r in refs);self.emit('assert_zone',player=p,zone=z,value=len(refs))
    for n in names:self.emit('assert_zone_multiplicity',player=p,zone=z,index=self.rows[n]['csvid'],value=counts[n])
    if z=='library':
     for i,r in enumerate(refs):self.emit('assert_zone_card',player=p,zone=z,index=i,value=self.id(r))
  self.stats()
  if self.cid==SORAMARO and self.alive('land'):self.emit('assert_card','land',prop='tapped',value=int(self.land_tapped))
 def cast(self,ref='source',target=None,response=False,denied=False):
  n,p,_=self.cards[ref];fee=list(cost_from_oracle(self.oracle[n]))
  if denied:fee[next((i for i,v in enumerate(fee) if i and v),0)]-=1
  self.mana(p,fee,True);self.emit('refresh')
  if not response and not denied and not(ref=='source' and 'Creature' in self.oracle[n]['type_line']):self.emit('require_can_cast',ref,value=1)
  if not denied:
   if ref=='source' and self.cid==ARMOR:self.emit('choose_target','host',player=p)
   elif target is not None:
    if isinstance(target,int):self.emit('choose_player',player=p,value=target)
    else:self.emit('choose_target',target,player=p)
  if not denied and ref=='layer' and self.cid==ARMOR and self.mode=='counter_layer':self.emit('choose_cancel_target',player=p) # Stop after the host: Travel Preparations can also target the opposing foil.
  self.emit('cast_response' if response else 'cast',ref,value=int(not denied));self.emit('assert_unused_choices',value=0)
  if denied:self.mana(p,fee);self.mana(p,write=True);return
  self.move(ref,'stack');self.emit('require_card',ref,prop='in_hand',value=0);self.mana(p);self.emit('assert_stack',value=2 if response else 1)
 def settle(self,ref,destination='graveyard'):
  self.resolve();self.move(ref,destination);self.stabilize();self.emit('refresh')
 def source(self):
  self.cast(denied=self.mode=='short_mana')
  if self.mode=='short_mana':return False
  if self.mode=='countered':
   self.emit('announce_spell','source');self.cast('reply',response=True);self.emit('resolve_response');self.emit('assert_unused_choices',value=0);self.move('source','graveyard');self.move('reply','graveyard');return False
  self.settle('source','battlefield');self.stats(require=True);return True
 def draw_action(self):
  p=self.foe if self.mode=='foe_draw' else self.actor;self.cast('draw_spell',target=p);self.stats();self.draw(p,3)
  if self.cid==CRAWLER and p==self.actor and self.alive('source'):self.life[self.foe]-=3
  self.settle('draw_spell')
 def discard_action(self):
  p=self.actor;self.cast('discard_spell',target=p);chosen=list(self.zones[p]['hand'])[:2];assert all(self.cards[r][0]=='Forest' for r in self.zones[p]['hand'])
  if p==0:
   for r in chosen:self.choose(r,player=p)
  for r in chosen:self.move(r,'graveyard')
  self.settle('discard_spell')
 def layer(self):
  ref='host' if self.cid==ARMOR else 'source';self.cast('layer',target=ref)
  if self.mode=='pump_layer':self.temporary[ref]=3
  else:self.counters[ref]=1
  self.settle('layer');self.stats(require=True);self.receipt();self.emit('cleanup');self.temporary.clear();self.damage.clear();self.emit('refresh')
 def activation(self):
  denied=self.mode in ('insufficient_activation','foe_only_land');fee=[3 if self.mode=='insufficient_activation' else 4,0,0,0,0,0];self.mana(self.actor,fee,True);self.emit('refresh');self.emit('require_can_activate','source',value=int(not denied))
  if not denied:self.emit('choose_target','land',player=self.actor)
  self.emit('activate','source',value=int(not denied));self.emit('assert_unused_choices',value=0)
  if denied:self.mana(self.actor,fee);self.mana(self.actor,write=True);return
  self.move('land','hand');self.mana(self.actor);self.emit('assert_stack',value=1);self.emit('assert_zone_multiplicity',player=self.actor,zone='hand',index=self.rows['Forest']['csvid'],value=sum(self.cards[r][0]=='Forest' for r in self.zones[self.actor]['hand']));self.stats();self.draw(self.actor,1);self.resolve();self.stabilize();self.emit('refresh')
 def combat(self):
  for q in (self.foe,self.actor):self.emit('advance_turn');self.emit('untap_step',player=q)
  if self.cid==SORAMARO:self.land_tapped=False
  self.emit('turn',player=self.actor);self.emit('refresh');self.emit('begin_attackers');self.emit('attack','source',value=1);self.emit('finish_attackers');self.emit('begin_blockers');blocked=self.mode!='flying_ground';self.emit('block','blocker',other='source',value=int(blocked));self.emit('advance_combat');self.emit('assert_card','source',prop='blocked',value=int(blocked));self.emit('combat_damage');self.emit('resolve');self.emit('assert_unused_choices',value=0)
  power,toughness=self.pt('source');bp,bt=self.pt('blocker')
  if not blocked:self.life[self.foe]-=max(0,power)
  else:
   self.damage['source']=max(0,bp);self.damage['blocker']=min(max(0,power),bt) if self.cid==DREAD else max(0,power)
   if self.cid==DREAD:self.life[self.foe]-=max(0,power-bt)
   if self.damage['blocker']>=bt:self.move('blocker','graveyard')
   if self.damage['source']>=toughness:self.move('source','graveyard')
  self.emit('end_combat');self.emit('refresh')
 def perform(self):
  if not self.source():return
  m=self.mode
  if m in ('own_draw','foe_draw'):self.draw_action()
  elif m=='discard':self.discard_action()
  elif m in ('pump_layer','counter_layer'):self.layer()
  elif m in ('aura_removed','source_removed'):self.cast('removal',target='source');self.settle('removal');self.move('source','graveyard')
  elif m=='shroud':
   for probe in ('own_probe','foe_probe'):self.emit('can_target_creature',probe,other='source',value=0);self.emit('can_target_creature',probe,other='legal_foil',value=1)
  elif m in ('paid_return','insufficient_activation','foe_only_land'):self.activation()
  elif m in ('trample','flying_ground','flying_reach'):self.combat()
  elif m=='nondraw_return':self.cast('return_spell',target='returned');self.move('returned','hand');self.settle('return_spell')
def shaped_steps(raw):
 for row,d in zip(raw,base_shapes(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op=='choose_target':d=dict(op=op,ref=ref,player=p)
  elif op in ('require_can_activate','activate','attack'):d=dict(op=op,ref=ref,value=v)
  elif op in ('can_target_creature','block'):d=dict(op=op,ref=ref,other=other,value=v)
  elif op=='untap_step':d=dict(op=op,player=p)
  elif op=='choose_cancel_target':d=dict(op=op,player=p)
  yield d
def expand(name,csvid,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows)
 if csvid!=s['csvid']:raise ValueError('changed source ID')
 byid={r['csvid']:n for n,r in rows.items() if r['kind']=='card'};out=[]
 for v in selected:
  mode,p=v.rsplit('_',1);b=Scene(rows[name],int(p),mode,rows,oracle);b.play();setup=[]
  for ref,owner,z,cid,state in b.setup:
   q=dict(ref=ref,player=owner,zone=tuple(ZONE)[z],name=byid[cid])
   if state:q['state']=['tapped']
   setup.append(q)
  out.append(dict(name=f'{LABEL}_{csvid}_{v}',card=name,fixture='empty_main',seed=SEED,setup=setup,steps=list(shaped_steps(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[csvid])))
 return out

# Additive calibrated composition: pilot class/modes/metadata remain exact.
PILOT_IDS=frozenset(MODES)
DESCENDANT,KAGEMARO,KIYOMARO,NIGHT_END,NYXATHID,YETI,WARPED,STRIDER,KEFNET,LIZARD=7624,7670,7682,13937,10182,3647,13247,16928,16953,17046
HUMAN_OPTIONAL=('draw_return','draw_decline')
MODES.update({DESCENDANT:COMMON+('equal_hand','greater_hand','combat_equal','combat_greater','noncombat_foil'),KAGEMARO:COMMON+('zero_death','paid_shrink','shrink_three','cleanup','short_fee'),KIYOMARO:COMMON+('vigilance_three','vigilance_four','damage_six','damage_seven','noncombat_gain'),NYXATHID:COMMON+('opponent_zero','opponent_six','opponent_seven'),YETI:COMMON+('zero_power','pump_layer','counter_layer'),STRIDER:COMMON+('zero_hand','five_hand','six_death','pump_layer'),KEFNET:COMMON+('attack_six','attack_seven','block_six','block_seven','flying_reach','destroy','draw_no_land','draw_return','draw_decline','short_fee'),LIZARD:COMMON+('zero_hand','one_hand','two_hand','pump_layer'),NIGHT_END:('base','zero_count','own_target','resolution_draw','opponent_draw','target_lost','short_mana','countered'),WARPED:('base','zero_count','own_target','resolution_draw','opponent_draw','target_lost','short_mana','countered')})
GAPS.update({cid:['Whole pinned source and real paid cast/cost/hand/zone receipts; actual hand changes, ordinary activations and combat. Logical hand excludes pending originals; no synthetic history/counter/stat setter.','Finite safe decks and life; zero toughness expects actual owner-grave movement. Explicit deterministic operation/assertion order; no terminal-result/protocol/AI-strategy knowns.'] for cid in (DESCENDANT,KAGEMARO,KIYOMARO,NIGHT_END,NYXATHID,YETI,WARPED,STRIDER,KEFNET,LIZARD)})
GAPS[DESCENDANT]+=['Own>foe comparison is strict; equality does not grant the stats/combat-damage life ability. Actual combat and actual Prey Upon noncombat foil independently distinguish printed combat-only gain3.']
GAPS[KAGEMARO]+=['Exact B and actual sacrifice cost precede global resolution-time shrink, both controllers, real lethal/surviving creatures and cleanup. A pending draw-response contrast is an explicit unexecuted driver draft: cast_response admits only a Spell parent, not this Activation. Existing before-activation hand quantities are not claimed as that missing timing contrast.']
GAPS[KIYOMARO]+=['Actual3/4 hand vigilance boundary and6/7 life-gain damage boundary; actual source-dealt fight damage separately exercises the printed any-damage clause. No max-hand claim or hand tracker override.']
GAPS[NYXATHID]+=['Duel has one possible opponent, chosen by actual entry semantics without an unoffered choice hint; no multiplayer choice claim. Actual opposing hand0/6/7 gives7/7,1/1,death.']
GAPS[YETI]+=['Hand changes power only; zero hand is0/4, not a zero-toughness creature. Actual pump/counter layers are independent.']
GAPS[STRIDER]+=['Base6/6 minus own hand; hand5/6 independent survival/death boundary. Opposing hand is a foil.']
GAPS[KEFNET]+=['Full Flying/Indestructible plus actual attack AND block6/7 hand restriction; real3U activation draws before optional own-land return. Human return/decline only, because unoffered AI optional strategy is not a rule defect. Both seats cover actual no-land draw, insufficient fee and all combat restrictions. No new optional-choice callback or fake target intent.']
GAPS[LIZARD]+=['Own<=1 grants+1/+2; actual0/1/2 hand cases and real draw/discard crossing. Other-player cards do not affect it.']
GAPS[NIGHT_END]+=['Actual any-creature target gets -N/-N at resolution, source excluded from own hand. Real paid Recall response modifies N; real Unsummon loses target; exact lethal/cleanup outcomes, no fake intermediate stack remaining after full-drain response resolution.']
GAPS[WARPED]+=['Actual any-creature target gets+N/-N, separately observed power/toughness. Actual paid response, target loss, lethal/cleanup and zero count remain Oracle-correct.']
_pilot_mode_seats=mode_seats
def mode_seats(cid):
 if cid in PILOT_IDS:yield from _pilot_mode_seats(cid);return
 for mode in MODES[cid]:
  for p in (0,) if cid==KEFNET and mode in HUMAN_OPTIONAL else (0,1):yield mode,p
_PilotScene=Scene
class ExpandedScene(_PilotScene):
 def __init__(self,*a,**kw):self.vectors={};super().__init__(*a,**kw)
 def configure(self):
  if self.cid in PILOT_IDS:return super().configure()
  p,cid,m=self.actor,self.cid,self.mode;self.target=self.foe
  own=0 if m in ('zero_death','zero_hand','zero_power','zero_count') else 2 if m in ('equal_hand','combat_equal','two_hand') else 3 if m in ('shrink_three','vigilance_three') else 4 if m in ('greater_hand','combat_greater','noncombat_foil','vigilance_four') else 5 if m=='five_hand' else 6 if m in ('six_death','damage_six','attack_six','block_six') else 7 if m in ('damage_seven','noncombat_gain','attack_seven','block_seven','flying_reach') else 1
  foe=0 if m=='opponent_zero' else 1 if m in ('greater_hand','combat_greater','noncombat_foil') else 2 if m in ('equal_hand','combat_equal') else 6 if m=='opponent_six' else 7 if m=='opponent_seven' else 3
  for q,n in ((p,own),(self.foe,foe)):
   self.hand(q,['Forest']*n,prefix='protected');self.deck(q,['Grizzly Bears','Island','Forest','Mountain','Plains','Swamp','Air Elemental','Fervor','Forest','Island','Mountain','Plains','Swamp','Forest','Island','Mountain']);self.add('grave'+str(q),'Hill Giant',q,'graveyard');self.add('exile'+str(q),'Ornithopter',q,'exile')
  if m in ('own_draw','foe_draw','resolution_draw','opponent_draw'):self.add('draw_spell','Ancestral Recall',self.foe if m in ('foe_draw','opponent_draw') else p,'hand')
  if m=='discard':self.add('discard_spell','Mind Rot',p,'hand')
  if m=='countered':self.add('reply','Counterspell',self.foe,'hand')
  if m in ('pump_layer','counter_layer'):self.add('layer','Giant Growth' if m=='pump_layer' else 'Travel Preparations',p,'hand')
  if cid==KAGEMARO:
   self.add('own_small','Grizzly Bears',p,'battlefield');self.add('foe_small','Ornithopter',self.foe,'battlefield');self.add('foe_large','Colossal Dreadmaw',self.foe,'battlefield')
  if m in ('noncombat_foil','noncombat_gain'):self.add('fight_spell','Prey Upon',p,'hand');self.add('fight_foil','Ornithopter',self.foe,'battlefield')
  if cid==KEFNET:
   if m in HUMAN_OPTIONAL:self.add('land','Forest',p,'battlefield',state=1)
   if m in ('attack_seven','flying_reach'):self.add('blocker','Giant Spider' if m=='flying_reach' else 'Grizzly Bears',self.foe,'battlefield')
   if m in ('block_six','block_seven'):self.add('foe_attacker','Grizzly Bears',self.foe,'battlefield')
   if m=='destroy':self.add('removal','Murder',self.foe,'hand')
  if cid in (NIGHT_END,WARPED):
   self.add('mark','Rumbling Baloth',p if m=='own_target' else self.foe,'battlefield')
   if m=='target_lost':self.add('response','Unsummon',self.foe,'hand')
 def pt(self,r):
  if self.cid in PILOT_IDS:return super().pt(r)
  n,p,_=self.cards[r];a,b=self.hand_count(self.actor),self.hand_count(self.foe)
  if r=='source':
   if self.cid in (KAGEMARO,KIYOMARO):base=[a,a]
   elif self.cid==DESCENDANT:base=[3,5] if a>b else [2,3]
   elif self.cid==NYXATHID:base=[7-b,7-b]
   elif self.cid==YETI:base=[a,4]
   elif self.cid==STRIDER:base=[6-a,6-a]
   elif self.cid==KEFNET:base=[5,5]
   elif self.cid==LIZARD:base=[4,4] if a<=1 else [3,2]
   else:raise AssertionError('noncreature primary P/T queried')
  else:base=[int(self.oracle[n]['power']),int(self.oracle[n]['toughness'])]
  return [base[i]+self.temporary.get(r,0)+self.counters.get(r,0)+self.vectors.get(r,(0,0))[i] for i in (0,1)]
 def cast(self,ref='source',target=None,response=False,denied=False):
  if self.cid in PILOT_IDS:return super().cast(ref,target,response,denied)
  if ref=='source' and self.cid in (NIGHT_END,WARPED):target='mark'
  if ref=='fight_spell':
   fee=cost_from_oracle(self.oracle['Prey Upon']);self.mana(self.actor,fee,True);self.emit('refresh');self.emit('require_can_cast',ref,value=1);self.emit('choose_target','source',player=self.actor);self.emit('choose_target','fight_foil',player=self.actor);self.emit('cast',ref,value=1);self.emit('assert_unused_choices',value=0);self.move(ref,'stack');self.emit('require_card',ref,prop='in_hand',value=0);self.mana(self.actor);self.emit('assert_stack',value=1);return
  return super().cast(ref,target,response,denied)
 def receipt(self):
  if self.cid in PILOT_IDS:return super().receipt()
  _PilotScene.receipt(self)
 def fight(self):
  self.cast('fight_spell');self.stats();power=self.pt('source')[0];self.damage['source']=0;self.damage['fight_foil']=max(0,power)
  if power>=2:self.move('fight_foil','graveyard')
  if self.cid==KIYOMARO and self.hand_count(self.actor)>=7:self.life[self.actor]+=7
  self.settle('fight_spell')
 def kagemaro(self):
  fee=[0,0 if self.mode=='short_fee' else 1,0,0,0,0];denied=self.mode=='short_fee';self.mana(self.actor,fee,True);self.emit('refresh');self.emit('require_can_activate','source',value=int(not denied));self.emit('activate','source',value=int(not denied));self.emit('assert_unused_choices',value=0)
  if denied:self.mana(self.actor);return
  self.move('source','graveyard');self.mana(self.actor);self.emit('assert_stack',value=1);self.emit('assert_zone_multiplicity',player=self.actor,zone='graveyard',index=self.cid,value=1);amount=self.hand_count(self.actor)
  for r in self.cards:
   if self.alive(r) and self.creature(r):self.vectors[r]=(-amount,-amount)
  self.resolve();self.stabilize();self.emit('refresh');self.stats(require=True)
  if self.mode=='cleanup':self.receipt();self.emit('cleanup');self.vectors.clear();self.damage.clear();self.emit('refresh')
 def kefnet(self):
  denied=self.mode=='short_fee';fee=[3,0,0 if denied else 1,0,0,0];self.mana(self.actor,fee,True);self.emit('refresh');self.emit('require_can_activate','source',value=int(not denied));self.emit('activate','source',value=int(not denied));self.emit('assert_unused_choices',value=0)
  if denied:self.mana(self.actor,fee);self.mana(self.actor,write=True);return
  self.mana(self.actor);self.emit('assert_stack',value=1)
  if self.mode=='draw_return':self.emit('choose_target','land',player=self.actor)
  elif self.mode=='draw_decline':self.emit('choose_cancel_target',player=self.actor)
  self.draw(self.actor,1)
  if self.mode=='draw_return':self.move('land','hand')
  self.resolve();self.emit('refresh')
 def ready(self,attacker):
  for i in range(2 if attacker==self.actor else 1):self.emit('advance_turn');self.emit('untap_step',player=self.foe if i==0 else self.actor)
  self.emit('turn',player=attacker);self.emit('refresh')
 def combat_follower(self):
  m=self.mode;defending=self.cid==KEFNET and m.startswith('block_');attacker=self.foe if defending else self.actor;ref='foe_attacker' if defending else 'source';self.ready(attacker);self.emit('begin_attackers');allowed=not(self.cid==KEFNET and m=='attack_six');self.emit('attack',ref,value=int(allowed));self.emit('finish_attackers')
  if not allowed:return
  if not defending:self.emit('assert_card','source',prop='tapped',value=int(not(self.cid==KIYOMARO and self.hand_count(self.actor)>=4)))
  self.emit('begin_blockers');blocked=defending and m=='block_seven' or self.cid==KEFNET and m=='flying_reach'
  if defending:self.emit('block','source',other=ref,value=int(blocked))
  elif self.cid==KEFNET:self.emit('block','blocker',other='source',value=int(blocked))
  self.emit('advance_combat');self.emit('combat_damage');self.emit('resolve');self.emit('assert_unused_choices',value=0)
  power,toughness=self.pt(ref)
  if blocked:
   block='source' if defending else 'blocker';bp,bt=self.pt(block);self.damage[ref]=max(0,bp);self.damage[block]=max(0,power)
   if self.damage[ref]>=toughness and not(ref=='source' and self.cid==KEFNET):self.move(ref,'graveyard')
   if self.damage[block]>=bt and not(block=='source' and self.cid==KEFNET):self.move(block,'graveyard')
  else:self.life[1-attacker]-=max(0,power)
  if self.cid==DESCENDANT and self.hand_count(self.actor)>self.hand_count(self.foe):self.life[self.actor]+=3
  if self.cid==KIYOMARO and self.hand_count(self.actor)>=7:self.life[self.actor]+=7
  self.emit('end_combat');self.emit('refresh')
 def spell(self):
  m=self.mode;self.cast(denied=m=='short_mana')
  if m=='short_mana':return
  response=m in ('resolution_draw','opponent_draw','target_lost','countered')
  if response:
   self.emit('announce_spell','source')
   if m=='countered':self.cast('reply',response=True)
   elif m=='target_lost':self.cast('response',target='mark',response=True);self.move('mark','hand')
   else:
    who=self.foe if m=='opponent_draw' else self.actor;self.cast('draw_spell',target=who,response=True);self.draw(who,3)
  if m not in ('target_lost','countered'):
   n=self.hand_count(self.actor);self.vectors['mark']=(-n,-n) if self.cid==NIGHT_END else (n,-n)
  if response:
   self.emit('resolve_response');self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.move('reply' if m=='countered' else 'response' if m=='target_lost' else 'draw_spell','graveyard');self.move('source','graveyard');self.stabilize();self.emit('refresh')
  else:self.settle('source')
  self.stats(require=True);self.receipt();self.emit('cleanup');self.vectors.clear();self.damage.clear();self.emit('refresh')
 def perform(self):
  if self.cid in PILOT_IDS:return super().perform()
  if self.cid in (NIGHT_END,WARPED):return self.spell()
  if not self.source():return
  m=self.mode
  if m in ('own_draw','foe_draw'):self.draw_action()
  elif m=='discard':self.discard_action()
  elif m in ('pump_layer','counter_layer'):self.layer()
  elif m in ('noncombat_foil','noncombat_gain'):self.fight()
  elif self.cid==KAGEMARO and m in ('paid_shrink','shrink_three','cleanup','short_fee'):self.kagemaro()
  elif self.cid==KEFNET and m in ('draw_no_land','draw_return','draw_decline','short_fee'):self.kefnet()
  elif m in ('combat_equal','combat_greater','vigilance_three','vigilance_four','damage_six','damage_seven','attack_six','attack_seven','block_six','block_seven','flying_reach'):self.combat_follower()
  elif m=='destroy':self.cast('removal',target='source');self.settle('removal');self.emit('require_card','source',prop='in_play',value=1)
Scene=ExpandedScene
