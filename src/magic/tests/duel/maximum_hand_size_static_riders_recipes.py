"""Paid static hand limits observed through the real full-turn discard phase."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import json
from recipes import cost_from_oracle
from hand_and_library_choice_spells_recipes import _CalibratedScene as Board,exact,shaped_steps as base_shapes
FAMILY='maximum_hand_size_static_riders';LABEL='MaximumHandSizeStaticRidersRecipe';SEED=9021
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json');ZONE=dict(hand=0,battlefield=1,library=2,graveyard=3,exile=4);ZERO=(0,)*6
RACK,SCROLL,TOWER,BOOK,DEVOURER,EATER,ADEPT,VESSEL=488,7695,10190,1154,5733,5734,7220,15545
MODES={cid:('limit',) for cid in (RACK,SCROLL,TOWER,BOOK,DEVOURER,EATER,ADEPT,VESSEL)}
CONTROLS={cid:'limit_'+str(0 if cid==RACK else 1) for cid in MODES}
LIMITS={RACK:4,SCROLL:8,DEVOURER:3,EATER:4}
GAPS={cid:['Full pinned source/witness Oracle and registry; real legal main paid entry and actual ai_turns -> run_duel_turn -> discard_phase, never cleanup substitution or a hand-limit setter. Homogeneous uncastable Craw Wurm hands/decks make legal AI discard identities immaterial.','Current ai_turns forces ai_mode1; production discard_phase only runs the hand-limit loop for g_other_player=1 in this mode. Seat0 hand-limit/discard observation remains an explicit wrapper capability hold, not a card known or AI strategy expectation. Seat0 paid entry, controller-scope negatives, mana and combat riders can still be meaningful.','Actual natural draw/library decrement and independent hand/grave/source/payment receipts qualify finite hand limits. No inferred source-only known, unoffered inputs, forged history/callbacks/counters, terminal-result or AI-policy baseline. Explicit stable operation order and snapshot replay.','These early effect controls calibrate the real full-turn path; complete pilot still needs supported cost, boundary, source-removal, controller scope and printed additional clauses.'] for cid in MODES}
for cid in (SCROLL,DEVOURER,EATER,ADEPT):GAPS[cid]+=['Source is actually paid then Pacifism is actually paid and attached before automated hand-limit turns. This real restraint prevents unrelated attack strategy; separate full-pilot manual combat retains printed Defender/Flying/P/T.']
for cid in (TOWER,VESSEL):GAPS[cid]+=['Printed tap:addC and actual onward generic payment remain required independent full-pilot clauses. Finite no-maximum retention above7 does not claim an infinite numeric observer.']
GAPS[RACK]+=['Duel has exactly one legal opponent. Native hardcodes1-player without an ETB menu, so no unoffered opponent-choice intent is invented or claimed consumed. Multiplayer choice permutations remain outside this duel model.']
@lru_cache(maxsize=1)
def pins():return json.loads(PROFILE.read_bytes())
def mode_seats(cid):
 for mode in MODES[cid]:yield mode,0 if cid==RACK else 1
def variants(s):return [f'{m}_{p}' for m,p in mode_seats(s['csvid'])]
def classify(record,cid):
 pin=pins()['sources'].get(record.get('name'))
 if cid not in MODES or not pin or pin['registry']['csvid']!=cid or not exact(pin['oracle'],record) or record.get('layout')!='normal':raise ValueError('whole pinned hand-limit source required')
 return dict(csvid=cid,mana_cost=record['mana_cost'])
def spec(d,r):
 pin=pins()['sources'].get(r.get('name'))
 if not pin:raise ValueError('whole hand-limit source required')
 s=classify(r,pin['registry']['csvid']);v=d.get('variants')
 if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact hand-limit declaration required')
 if type(v)is not list or not v or len(v)!=len(set(v)) or any(type(x)is not str for x in v) or set(v)-set(variants(s)):raise ValueError('explicit distinct hand-limit variants required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for n,p in pins()[group].items():
   if not exact(oracle.get(n),p['oracle']) or not exact(rows.get(n),p['registry']) or p['registry']['kind']!='card':raise ValueError('changed whole hand-limit identity: '+n)
class Scene(Board):
 def __init__(self,*a,**kw):self.pools=[[0]*6 for _ in range(2)];super().__init__(*a,**kw)
 def configure(self):
  p=self.actor;self.subject=1
  for q in (0,1):
   self.deck(q,['Craw Wurm']*12);self.hand(q,['Craw Wurm']*(8 if q==self.subject else 1),prefix='cargo')
   self.add('old_grave'+str(q),'Hill Giant',q,'graveyard');self.add('old_exile'+str(q),'Ornithopter',q,'exile')
  if 'Creature' in self.oracle[self.name]['type_line']:self.add('restraint','Pacifism',p,'hand')
 def pool(self,p,v=None,write=False):
  if write:self.pools[p]=list(ZERO if v is None else v)
  for c,n in enumerate(self.pools[p] if v is None else v):self.emit('set_mana' if write else 'assert_mana',player=p,color=c,value=n)
 def receipt(self):
  self.emit('assert_stack',value=0);names=sorted({n for n,_,_ in self.cards.values()})
  for p in (0,1):
   self.pool(p);self.emit('assert_life',player=p,value=self.life[p]);self.emit('assert_shuffle_count',player=p,value=0)
   for z,refs in self.zones[p].items():
    count=Counter(self.cards[r][0] for r in refs);self.emit('assert_zone',player=p,zone=z,value=len(refs))
    for n in names:self.emit('assert_zone_multiplicity',player=p,zone=z,index=self.rows[n]['csvid'],value=count[n])
    if z=='library':
     for i,r in enumerate(refs):self.emit('assert_zone_card',player=p,zone=z,index=i,value=self.id(r))
  if self.cards['source'][2]=='battlefield':
   self.emit('require_card','source',prop='in_play',value=1)
   if 'Creature' in self.oracle[self.name]['type_line']:
    for prop in ('power','toughness'):self.emit('assert_card','source',prop=prop,value=int(self.oracle[self.name][prop]))
 def paid(self,ref,target=None):
  n,p,_=self.cards[ref];self.emit('turn',player=p);fee=list(ZERO if self.oracle[n]['mana_cost']=='{0}' else cost_from_oracle(self.oracle[n]));self.pool(p,fee,True);self.emit('refresh')
  if target:self.emit('choose_target',target,player=p)
  # Ordinary legal Artifact/Creature paid transport is authoritative; their
  # raw EVENT_CAN_CAST may be0 despite a legal put_card_on_stack path.
  self.emit('cast',ref,value=1);self.move(ref,'stack');self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
  self.resolve();self.move(ref,'battlefield');self.emit('require_card',ref,prop='in_play',value=1)
 def source_entry(self):
  if self.cid==TOWER:
   self.emit('turn',player=self.actor);self.emit('play_land','source',value=1);self.move('source','battlefield');self.emit('require_card','source',prop='in_play',value=1)
  else:self.paid('source')
  if 'restraint' in self.cards:self.paid('restraint','source')
 def full_turns(self):
  self.emit('ai_turns',value=2)
  for p in (0,1):
   r=self.zones[p]['library'][0];self.move(r,'hand')
   if p==1:
    limit=LIMITS.get(self.cid,1000)
    for r in list(self.zones[p]['hand'])[:max(0,len(self.zones[p]['hand'])-limit)]:self.move(r,'graveyard')
  self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.emit('refresh')
 def perform(self):self.source_entry();self.receipt();self.full_turns()
 def play(self):
  for p in (0,1):self.pool(p,write=True)
  self.emit('advance_turn');self.emit('turn',player=self.actor);self.emit('refresh');self.receipt();self.emit('capture');at=len(self.steps);self.perform();self.receipt();suffix=list(self.steps[at:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(suffix);self.emit('assert_recorded_state')
def shaped_steps(raw):
 for row,d in zip(raw,base_shapes(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op in ('play_land','activate','can_activate','require_can_activate'):d=dict(op=op,ref=ref,value=v)
  elif op=='ai_turns':d=dict(op=op,value=v)
  elif op=='choose_target':d=dict(op=op,ref=ref,player=p)
  yield d
def expand(name,csvid,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows)
 if s['csvid']!=csvid:raise ValueError('changed hand-limit source')
 byid={r['csvid']:n for n,r in rows.items() if r['kind']=='card'};out=[]
 for v in selected:
  mode,p=v.rsplit('_',1);b=Scene(rows[name],int(p),mode,rows,oracle);b.play();setup=[]
  for ref,q,z,cid,state in b.setup:
   item=dict(ref=ref,player=q,zone=tuple(ZONE)[z],name=byid[cid])
   if state:item['state']=['tapped']
   setup.append(item)
  out.append(dict(name=f'{LABEL}_{csvid}_{v}',card=name,fixture='empty_main',seed=SEED,setup=setup,steps=list(shaped_steps(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[csvid])))
 return out

# Supported full-pilot extensions; every early control dispatches unchanged.
_ControlScene=Scene
PILOT_IDS=tuple(MODES)
MODES.update({RACK:('limit','at_limit','below_limit','opponent_scope','source_lost','countered','short_fee'),SCROLL:('limit','at_limit','below_limit','opponent_scope','source_lost','two_sources','defender_attack','defender_block','countered','short_fee'),TOWER:('limit','below_seven','large_hand','opponent_scope','source_lost','mana','second_land'),BOOK:('limit','below_seven','large_hand','opponent_scope','source_lost','countered'),DEVOURER:('limit','at_limit','below_limit','opponent_scope','source_lost','flying_ground','flying_air','countered','short_fee'),EATER:('limit','at_limit','below_limit','opponent_scope','source_lost','flying_ground','flying_air','countered','short_fee'),ADEPT:('limit','below_seven','large_hand','opponent_scope','source_lost','countered','short_fee'),VESSEL:('limit','below_seven','large_hand','opponent_scope','source_lost','mana','countered','short_fee')})
def mode_seats(cid):
 for mode in MODES[cid]:
  if mode=='limit':seats=(0,) if cid==RACK else (1,)
  elif mode=='opponent_scope':seats=(1,) if cid==RACK else (0,)
  elif mode in ('mana','second_land','defender_attack','defender_block','flying_ground','flying_air','countered','short_fee'):seats=(0,1)
  else:seats=(0,) if cid==RACK else (1,)
  for p in seats:yield mode,p
class Scene(_ControlScene):
 def __init__(self,*a,**kw):self.active=True;self.damages={};super().__init__(*a,**kw)
 def configure(self):
  if self.mode=='limit':return super().configure()
  p,cid,m=self.actor,self.cid,self.mode;self.subject=1;limit=LIMITS.get(cid,7)
  qty=limit-1 if m=='at_limit' else max(0,limit-2) if m=='below_limit' else 5 if m=='below_seven' else 12 if m=='large_hand' else 10 if m=='two_sources' else 8
  for q in (0,1):
   self.deck(q,['Craw Wurm']*16);self.hand(q,['Craw Wurm']*(qty if q==1 else 1),prefix='cargo')
   self.add('old_grave'+str(q),'Hill Giant',q,'graveyard');self.add('old_exile'+str(q),'Ornithopter',q,'exile')
  combat=m in ('flying_ground','flying_air','defender_attack','defender_block')
  if 'Creature' in self.oracle[self.name]['type_line'] and not combat and m not in ('short_fee','countered'):self.add('restraint','Pacifism',p,'hand')
  if m=='two_sources':self.add('second',self.name,p,'hand');self.add('restraint2','Pacifism',p,'hand')
  if m=='source_lost':self.add('removal','Stone Rain' if cid==TOWER else 'Murder' if 'Creature' in self.oracle[self.name]['type_line'] else 'Naturalize',p,'hand')
  if m=='countered':self.add('reply','Counterspell',self.foe,'hand')
  if m=='mana':self.add('spender','Bonesplitter',p,'hand')
  if m=='second_land':self.add('other_land','Forest',p,'hand')
  if m in ('flying_ground','flying_air'):self.add('blocker','Ornithopter' if m=='flying_air' else 'Grizzly Bears',self.foe,'battlefield')
  if m=='defender_attack':self.add('attacker','Grizzly Bears',p,'battlefield')
  if m=='defender_block':self.add('attacker','Grizzly Bears',self.foe,'battlefield')
 def full_turns(self):
  if self.mode=='limit':return super().full_turns()
  self.emit('ai_turns',value=2)
  for p in (0,1):
   self.move(self.zones[p]['library'][0],'hand')
   if p==1:
    if not self.active or self.mode=='opponent_scope':limit=7
    else:limit=9 if self.mode=='two_sources' else LIMITS.get(self.cid,1000)
    for r in list(self.zones[p]['hand'])[:max(0,len(self.zones[p]['hand'])-limit)]:self.move(r,'graveyard')
  self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.emit('refresh')
 def receipt(self):
  super().receipt()
  for ref,n in self.damages.items():
   if self.cards[ref][2]=='battlefield':self.emit('assert_card',ref,prop='damage',value=n)
 def remove_source(self):
  # Each removal is a genuine paid legal own-main spell; no test destruction
  # setter substitutes for the printed source leaving the battlefield.
  n,p,_=self.cards['removal'];self.emit('turn',player=p);self.pool(p,cost_from_oracle(self.oracle[n]),True);self.emit('refresh');self.emit('choose_target','source',player=p);self.emit('cast','removal',value=1);self.move('removal','stack');self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_stack',value=1);self.resolve();self.move('removal','graveyard');self.move('source','graveyard')
  if 'restraint' in self.cards:self.move('restraint','graveyard')
  self.active=False;self.emit('assert_card','source',prop='in_play',value=0);self.receipt()
 def counter_source(self):
  p=self.actor;self.emit('turn',player=p);fee=list(ZERO if self.oracle[self.name]['mana_cost']=='{0}' else cost_from_oracle(self.oracle[self.name]));self.pool(p,fee,True);self.emit('refresh');self.emit('cast','source',value=1);self.move('source','stack');self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_stack',value=1);self.emit('announce_spell','source');self.pool(self.foe,cost_from_oracle(self.oracle['Counterspell']),True);self.emit('refresh');self.emit('cast_response','reply',value=1);self.move('reply','stack');self.pools[self.foe]=list(ZERO);self.pool(self.foe);self.emit('assert_stack',value=2);self.emit('resolve_response');self.emit('assert_unused_choices',value=0);self.move('reply','graveyard');self.move('source','graveyard');self.active=False;self.emit('assert_stack',value=0)
 def mana_rider(self):
  p=self.actor;self.emit('require_can_activate','source',value=1);self.emit('activate','source',value=1);self.pools[p][0]=1;self.pool(p);self.emit('assert_stack',value=0);self.emit('assert_unused_choices',value=0);self.emit('require_card','source',prop='tapped',value=1)
  # Spend exactly the colorless mana just produced, with NO intervening pool
  # reset/refund. Bonesplitter has a genuinely payable generic1 printed cost.
  self.emit('cast','spender',value=1);self.move('spender','stack');self.pools[p][0]=0;self.pool(p);self.emit('assert_stack',value=1);self.resolve();self.move('spender','battlefield');self.emit('require_card','spender',prop='in_play',value=1);self.emit('activate','source',value=0);self.pool(p);self.emit('assert_stack',value=0);self.emit('assert_unused_choices',value=0)
 def combat_rider(self):
  p,m=self.actor,self.mode
  if m=='defender_block':
   self.emit('advance_turn');self.emit('untap_step',player=self.foe);self.emit('turn',player=self.foe);attacker='attacker'
  else:
   for q in (self.foe,p):self.emit('advance_turn');self.emit('untap_step',player=q)
   self.emit('turn',player=p);attacker='attacker' if m=='defender_attack' else 'source'
  self.emit('refresh');self.emit('begin_attackers')
  if m=='defender_attack':self.emit('attack','source',value=0)
  self.emit('attack',attacker,value=1);self.emit('finish_attackers');self.emit('begin_blockers')
  if m=='defender_block':self.emit('block','source',other='attacker',value=1)
  elif m.startswith('flying'):self.emit('block','blocker',other='source',value=int(m=='flying_air'))
  self.emit('advance_combat');self.emit('combat_damage');self.emit('resolve');self.emit('assert_unused_choices',value=0)
  if m=='defender_attack':self.life[self.foe]-=2
  elif m=='defender_block':self.move('attacker','graveyard');self.damages['source']=2
  elif m=='flying_air':self.move('blocker','graveyard');self.damages['source']=0
  else:self.life[self.foe]-=int(self.oracle[self.name]['power'])
  self.emit('end_combat');self.emit('refresh')
 def perform(self):
  if self.mode=='limit':return super().perform()
  m,p=self.mode,self.actor
  if m=='short_fee':
   fee=list(cost_from_oracle(self.oracle[self.name]));fee[next(i for i,n in enumerate(fee) if n)]-=1;self.pool(p,fee,True);self.emit('refresh');self.emit('cast','source',value=0);self.emit('assert_unused_choices',value=0);self.pool(p);self.pool(p,write=True);return
  if m=='countered':self.counter_source();self.receipt();self.full_turns();return
  self.source_entry()
  if m=='two_sources':self.paid('second');self.paid('restraint2','second')
  if m=='source_lost':self.remove_source()
  if m=='mana':self.mana_rider();return
  if m=='second_land':self.emit('play_land','other_land',value=0);self.emit('assert_card','other_land',prop='in_hand',value=1);self.emit('assert_stack',value=0);return
  if m in ('flying_ground','flying_air','defender_attack','defender_block'):self.combat_rider();return
  self.receipt();self.full_turns()
_control_shapes=shaped_steps
def shaped_steps(raw):
 for row,d in zip(raw,_control_shapes(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op=='untap_step':d=dict(op=op,player=p)
  elif op=='attack':d=dict(op=op,ref=ref,value=v)
  elif op=='block':d=dict(op=op,ref=ref,other=other,value=v)
  yield d

# Exact Thought Nibbler follower: printed U1/1 Flying, maximum reduced2.
NIBBLER=5735
MODES[NIBBLER]=('limit','at_limit','below_limit','opponent_scope','source_lost','flying_ground','flying_air','countered','short_fee')
LIMITS[NIBBLER]=5
FOLLOWER_CONTROLS={NIBBLER:'limit_1'}
GAPS[NIBBLER]=['Full pinned Thought Nibbler Oracle and substantive primary: actual paid U1/1 Flying, own maximum hand reduced2 to5, not normalized to the adjacent Thought Eater/Devourer prints. Real legal main entry and independently paid Pacifism restraint precede supported hand-limit turns.','Actual ai_turns2 reaches production seat1 discard_phase; independent natural draw/library/hand/grave/source/payment receipts and snapshot replay. Homogeneous uncastable Craw Wurm hands/decks with zero green mana avoid any AI identity preference. Printed five-card maximum remains Oracle even when native numeric result is misread as Boolean; only actual failures can become reviewed.','Seat0 exact discard/max-hand observation remains an explicit wrapper capability hold because ai_turns forces ai_mode1 and native discard_phase only runs the loop for other_player1. Seat0 real paid cast/Counterspell/short-fee/Flying paths and opposite-controller seat1 default-seven contrast remain meaningful.','Flying is tested by actual ground-block rejection and air-block acceptance in both seats after genuine turn/untap maturity. Ornithopter is genuinely0/2: Nibbler deals only1 and both survive, with actual blocker damage1 and source damage0. No invented Flying flag or creature stats.','Source loss uses actual paid Murder, restores real default7 and moves the attached Pacifism to graveyard. Real paid Counterspell preserves spent source payment and default7; actual underfunded cast rejection is independent of raw EVENT_CAN_CAST. No fabricated history/callbacks/counters, unconsumed plan, protocol or AI-policy knowns.']
_PilotScene=Scene
class Scene(_PilotScene):
 def combat_rider(self):
  super().combat_rider()
  if self.cid==NIBBLER and self.mode=='flying_air':
   # Native actions are unchanged. The new independent printed1 power cannot
   # kill the actual0/2 Ornithopter; account for its lawful surviving damage.
   self.move('blocker','battlefield');self.damages['blocker']=1
