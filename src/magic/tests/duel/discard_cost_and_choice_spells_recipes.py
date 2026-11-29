"""Real paid discard costs/choices and independent printed spell effects."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import json
from recipes import cost_from_oracle
from hand_and_library_choice_spells_recipes import _CalibratedScene as Board,exact,shaped_steps as base_shapes
FAMILY='discard_cost_and_choice_spells';LABEL='DiscardCostAndChoiceSpellsRecipe';SEED=9020
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json');ZONE=dict(hand=0,battlefield=1,library=2,graveyard=3,exile=4);ZERO=(0,)*6
BLIGHT,CABAL,BOMB,RETURN,REND,SCORCH,BURST,TYRANNIZE=1337,6486,346,12800,12821,5877,3564,9708
MODES={BLIGHT:('damage_two',),CABAL:('highest_four',),BOMB:('three_cards',),RETURN:('x_two',),REND:('random_two',),SCORCH:('discard_two',),BURST:('player',),TYRANNIZE:('pay_life',)}
CONTROLS={cid:modes[0]+'_0' for cid,modes in MODES.items()}
GAPS={cid:['Whole pinned Oracle and substantive primary, real legal own main paid Instant/Sorcery cast, actual strict target/choice/cost and independently counted owner hand/grave/library/physical payoff. No forged X/counters/history/callbacks or unconsumed/protocol/AI-policy known.','Explicit deterministic operation order, fresh seeded/unforced processes and actual snapshot replay. Finite nonterminal life/library worlds; unsupported terminal/result-1 paths stay original holds rather than inferred rules bugs.','Random eligible hands are homogeneous and actual native RNG chooses them; explicit nonrandom human hand choices use real consumed Zone selectors. No compulsory hidden-zone find is asserted from an unconsumed input. Early controls do not certify the complete pilot matrix.'] for cid in MODES}
GAPS[BLIGHT]+=['Printed player or planeswalker damage3 is distinct from controller discarding2, with own target/short hand/prevention/lost target complements retained for full pilot. Real damage settlement must be qualified by physical life/loyalty/damage receipts, never just a pending Damage object.']
GAPS[CABAL]+=['Any number of actual player targets and highest mana value among own permanents at resolution; source spell itself is not a permanent. Native target loop uses actual Done/Cancel. AI first-foe selection ends its loop; both-target AI must legally choose self first. Unoffered second inputs are never rule signatures.']
GAPS[BOMB]+=['Each player may discard up to3, then receives3 minus actual count damage. Native high-life AI offers no discard chooser; retain its legal no-discard branch without treating optional strategy as a known. Human0 choice is explicit irrespective of spell controller. AI positive optional discard at unoffered high life is a precise held draft.']
GAPS[RETURN]+=['Actual XBR paid, printed opponent-player versus any planeswalker target and controller discardingX. Colored requirements and legalX0 remain independent; no generated X flag/history. Only a real offered selector or actual admission contract can qualify wrong-target negatives.']
GAPS[REND]+=['Untargeted duel opponent receives2damage then discards two at random; source controller unchanged. Actual RNG/homogeneous hand, true hand cap and separate source cost/grave receipts. No forced random identity or guessed notice acknowledgments.']
GAPS[SCORCH]+=['Actual target-player DIALOG chooses random discard2 versus damage4; each is a legal printed alternative. Present actual AI dialogs when offered, no AI preference baseline. Taking damage differs from paying life and has independent prevention behavior.']
GAPS[BURST]+=['Actual1R plus an additional real random hand discard are paid before pending resolution; target selection precedes that cost. The pending source is not an eligible hand cost. Countered/lost-target intentions preserve spent mana/discard. No illegal target or raw can_cast affordability substitute.']
GAPS[TYRANNIZE]+=['Real3+twoBRhybrid pips, not a normalized neighboring cost. Actual target-player Pay7life/Discardall dialog; pay life is not damage and bypasses damage prevention. All life choices are genuine offered inputs, no unavailable AI policy plan.']
@lru_cache(maxsize=1)
def pins():return json.loads(PROFILE.read_bytes())
def mode_seats(cid):
 for mode in MODES[cid]:
  for p in (0,1):yield mode,p
def variants(s):return [f'{m}_{p}' for m,p in mode_seats(s['csvid'])]
def classify(record,cid):
 pin=pins()['sources'].get(record.get('name'))
 if cid not in MODES or not pin or pin['registry']['csvid']!=cid or not exact(pin['oracle'],record) or record.get('layout')!='normal':raise ValueError('whole pinned discard spell required')
 return dict(csvid=cid,mana_cost=record['mana_cost'])
def spec(d,r):
 pin=pins()['sources'].get(r.get('name'))
 if not pin:raise ValueError('whole source required')
 s=classify(r,pin['registry']['csvid']);v=d.get('variants')
 if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact whole discard declaration required')
 if type(v)is not list or not v or len(v)!=len(set(v)) or any(type(x)is not str for x in v) or set(v)-set(variants(s)):raise ValueError('explicit distinct discard variants required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for n,p in pins()[group].items():
   if not exact(oracle.get(n),p['oracle']) or not exact(rows.get(n),p['registry']) or p['registry']['kind']!='card':raise ValueError('changed whole discard identity: '+n)
class Scene(Board):
 def __init__(self,*a,**kw):self.pools=[[0]*6 for _ in range(2)];super().__init__(*a,**kw)
 def configure(self):
  p,cid=self.actor,self.cid;self.target=self.foe;self.x=2
  for q in (0,1):self.deck(q,['Forest']*8);self.add('old_grave'+str(q),'Hill Giant',q,'graveyard');self.add('old_exile'+str(q),'Ornithopter',q,'exile')
  if cid==BOMB:
   for q in (0,1):self.hand(q,['Forest']*3,prefix='cargo')
  elif cid in (BURST,SEIZURE):self.hand(p,['Forest'],prefix='cost')
  else:self.hand(self.target,['Forest']*(4 if cid==CABAL else 2),prefix='cargo')
  if cid==CABAL:self.add('highest','Hill Giant',p,'battlefield');self.add('foe_highest','Craw Wurm',self.foe,'battlefield')
 def pool(self,p,v=None,write=False):
  if write:self.pools[p]=list(ZERO if v is None else v)
  for c,n in enumerate(self.pools[p] if v is None else v):self.emit('set_mana' if write else 'assert_mana',player=p,color=c,value=n)
 def fee(self):
  if self.cid==TYRANNIZE:return [3,2,0,0,0,0]
  if self.cid==RETURN:return [self.x,1,0,0,1,0]
  return list(cost_from_oracle(self.oracle[self.name]))
 def receipt(self):
  self.emit('assert_stack',value=0);names=sorted({n for n,_,_ in self.cards.values()})
  for p in (0,1):
   self.pool(p);self.emit('assert_life',player=p,value=self.life[p]);self.emit('assert_shuffle_count',player=p,value=0)
   for z,refs in self.zones[p].items():
    count=Counter(self.cards[r][0] for r in refs);self.emit('assert_zone',player=p,zone=z,value=len(refs))
    for n in names:self.emit('assert_zone_multiplicity',player=p,zone=z,index=self.rows[n]['csvid'],value=count[n])
    if z=='library':
     for i,r in enumerate(refs):self.emit('assert_zone_card',player=p,zone=z,index=i,value=self.id(r))
  for r,(n,p,z) in self.cards.items():
   if z=='battlefield' and 'Creature' in self.oracle[n]['type_line']:
    for prop in ('power','toughness'):self.emit('assert_card',r,prop=prop,value=int(self.oracle[n][prop]))
 def discard(self,p,number,*,random=False,plan=True):
  refs=list(self.zones[p]['hand'])[:number]
  for r in refs:
   if plan and p==0 and not random:self.choose(r,player=p)
   self.move(r,'graveyard')
  return len(refs)
 def paid_cast(self):
  p,cid=self.actor,self.cid;fee=self.fee();self.pool(p,fee,True);self.emit('refresh');self.emit('require_can_cast','source',value=1)
  if cid==RETURN:self.emit('choose_x',player=p,value=self.x)
  if cid not in (BOMB,REND):self.emit('choose_player',player=p,value=self.target)
  if cid==CABAL and p==0:self.emit('choose_done_target',player=p)
  self.emit('cast','source',value=1);self.emit('assert_unused_choices',value=0);self.pools[p]=list(ZERO);self.move('source','stack');self.emit('require_card','source',prop='in_hand',value=0);self.pool(p);self.emit('assert_stack',value=1)
  if cid in (BURST,SEIZURE):
   self.discard(p,1,random=True,plan=False);self.emit('assert_zone_multiplicity',player=p,zone='graveyard',index=self.rows['Forest']['csvid'],value=1)
 def effect(self):
  cid,p,q=self.cid,self.actor,self.target
  if cid==BLIGHT:self.life[q]-=3;self.discard(q,2)
  elif cid==CABAL:self.discard(q,4)
  elif cid==BOMB:
   self.discard(0,3);self.life[1]-=3
  elif cid==RETURN:self.life[q]-=self.x;self.discard(q,self.x)
  elif cid==REND:self.life[q]-=2;self.discard(q,2,random=True)
  elif cid==SCORCH:self.emit('choose_dialog',player=q,value=0);self.discard(q,2,random=True)
  elif cid in (BURST,SEIZURE):self.life[q]-=3 if cid==SEIZURE else 4
  elif cid==TYRANNIZE:self.emit('choose_dialog',player=q,value=0);self.life[q]-=7
  self.resolve();self.move('source','graveyard')
 def perform(self):self.paid_cast();self.effect()
 def play(self):
  self.emit('turn',player=self.actor);self.emit('present_ai_dialogs',value=1);self.emit('observe_search_filters',value=1)
  for p in (0,1):self.pool(p,write=True)
  self.emit('refresh');self.receipt();self.emit('capture');a=len(self.steps);self.perform();self.receipt();suffix=list(self.steps[a:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(suffix);self.emit('assert_recorded_state')
def shaped_steps(raw):
 for row,d in zip(raw,base_shapes(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op in ('choose_x','choose_payment','present_ai_dialogs'):d=dict(op=op,player=p,value=v) if op!='present_ai_dialogs' else dict(op=op,value=v)
  elif op=='choose_done_target':d=dict(op=op,player=p)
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

# Additive full-pilot matrix. Existing eight controls remain decoded/FULL exact.
CONTROL_MODES={cid:variants[0] for cid,variants in MODES.items()}
MODES.update({BLIGHT:('damage_two','one_card','empty_hand','own_player','planeswalker','prevention','countered','short_fee'),CABAL:('highest_four','zero_board','both_players','no_targets','one_card','mv_changed','countered','short_fee'),BOMB:('three_cards','one_card','decline','empty_hand','prevention','countered','short_fee'),RETURN:('x_two','x_zero','x_one','x_three','one_card','planeswalker','own_planeswalker','countered','short_fee'),REND:('random_two','one_card','empty_hand','prevention','countered','short_fee'),SCORCH:('discard_two','take_damage','own_player','one_card','empty_hand','prevention','countered','short_fee'),BURST:('player','creature_survives','creature_dies','planeswalker','lost_target','countered','short_fee','no_cost_card'),TYRANNIZE:('pay_life','discard_all','own_player','red_paid','mixed_paid','prevention','countered','short_fee')})
_ControlScene=Scene
class Scene(_ControlScene):
 def __init__(self,*a,**kw):self.loyalty=3;self.damage={};self.foreign_owner={};self.replying=False;super().__init__(*a,**kw)
 def configure(self):
  if self.mode==CONTROL_MODES.get(self.cid):return super().configure()
  cid,p,m=self.cid,self.actor,self.mode;self.target=p if m in ('own_player','own_planeswalker') else self.foe;self.x={'x_zero':0,'x_one':1,'x_three':3}.get(m,2)
  for q in (0,1):self.deck(q,['Forest']*8);self.add('old_grave'+str(q),'Hill Giant',q,'graveyard');self.add('old_exile'+str(q),'Ornithopter',q,'exile')
  if cid==BOMB:
   for q in (0,1):self.hand(q,['Forest']*(0 if m=='empty_hand' else 1 if q==0 and m=='one_card' else 3),prefix='cargo')
  elif cid in (BURST,SEIZURE):
   if m=='lost_target':self.add('random_cost','Unsummon',p,'hand');self.add('response','Unsummon',p,'hand')
   elif m!='no_cost_card':self.hand(p,['Forest'],prefix='cost')
  else:
   qty=0 if m=='empty_hand' else 1 if m=='one_card' else self.x if cid==RETURN else 4 if cid==CABAL else 2
   if cid==CABAL and m=='both_players':self.hand(p,['Forest']*2,prefix='own_cargo');self.hand(self.foe,['Forest']*3,prefix='foe_cargo')
   else:self.hand(self.target,['Forest']*qty,prefix='cargo')
  if cid==CABAL:
   if m!='zero_board':self.add('highest','Hill Giant',p,'battlefield')
   self.add('foe_highest','Craw Wurm',self.foe,'battlefield')
   if m=='mv_changed':self.add('lower','Grizzly Bears',p,'battlefield');self.add('response','Unsummon',p,'hand')
  if m=='prevention':
   for q in ((0,1) if cid==BOMB else (self.target,)):self.add('armor'+str(q),"Urza's Armor",q,'battlefield')
  if m in ('planeswalker','own_planeswalker'):
   self.add('mark','Jace Beleren',self.target,'battlefield',16);self.foreign_owner['mark']=1-self.target
  if cid in (BURST,SEIZURE) and m in ('creature_survives','creature_dies','lost_target'):self.add('mark','Craw Wurm' if m=='creature_survives' else 'Grizzly Bears',self.foe,'battlefield')
  if m=='countered':self.add('reply','Counterspell',self.foe,'hand')
 def fee(self):
  if self.cid==TYRANNIZE:
   if self.mode=='red_paid':return [3,0,0,0,2,0]
   if self.mode=='mixed_paid':return [3,1,0,0,1,0]
  return super().fee()
 def owner_move(self,ref,z):
  n,p,old=self.cards[ref];owner=self.foreign_owner.get(ref,p)
  if old in ZONE:self.zones[p][old].remove(ref)
  self.cards[ref]=(n,owner,z);self.zones[owner][z].append(ref)
 def receipt(self):
  super().receipt()
  if 'mark' in self.cards:
   alive=self.cards['mark'][2]=='battlefield';self.emit('assert_card','mark',prop='in_play',value=int(alive))
   if alive:
    if self.mode in ('planeswalker','own_planeswalker'):self.emit('assert_counter','mark',prop='loyalty',value=self.loyalty)
    else:self.emit('assert_card','mark',prop='damage',value=self.damage.get('mark',0))
 def targets(self):
  if self.cid==CABAL:return [] if self.mode=='no_targets' else [self.actor,self.foe] if self.mode=='both_players' else [self.target]
  return [self.target]
 def paid_cast(self):
  if self.mode==CONTROL_MODES.get(self.cid):return super().paid_cast()
  cid,p,m=self.cid,self.actor,self.mode;fee=self.fee();budget=list(fee);denied=m in ('short_fee','no_cost_card')
  if m=='short_fee':budget[next((i for i,n in enumerate(fee) if i and n),0)]-=1
  self.pool(p,budget,True);self.emit('refresh')
  if denied:self.emit('cast','source',value=0);self.emit('assert_unused_choices',value=0);self.pool(p,budget);self.pool(p,write=True);return False
  self.emit('require_can_cast','source',value=1)
  if cid==RETURN:self.emit('choose_x',player=p,value=self.x)
  if cid==CABAL:
   ts=self.targets()
   for q in ts:self.emit('choose_player',player=p,value=q)
   if not ts or len(ts)==1 and p==0:self.emit('choose_done_target',player=p)
  elif cid not in (BOMB,REND):
   if 'mark' in self.cards:self.emit('choose_target','mark',player=p)
   else:self.emit('choose_player',player=p,value=self.target)
  self.emit('cast','source',value=1);self.emit('assert_unused_choices',value=0);self.pools[p]=list(ZERO);self.move('source','stack');self.emit('require_card','source',prop='in_hand',value=0);self.pool(p);self.emit('assert_stack',value=1)
  if cid in (BURST,SEIZURE):
   self.discard(p,1,random=True,plan=False);self.emit('assert_zone_multiplicity',player=p,zone='graveyard',index=self.rows['Unsummon' if m=='lost_target' else 'Forest']['csvid'],value=1)
  return True
 def response(self,ref,target=None,counter=False):
  n,p,_=self.cards[ref];fee=list(cost_from_oracle(self.oracle[n]));self.emit('announce_spell','source');self.pool(p,fee,True);self.emit('refresh')
  if target is not None:self.emit('choose_target',target,player=p)
  self.emit('cast_response',ref,value=1);self.emit('assert_unused_choices',value=0);self.move(ref,'stack');self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_stack',value=2);self.emit('require_card',ref,prop='in_hand',value=0);self.replying=True
 def finish(self):
  if not self.replying:self.resolve()
  else:self.emit('resolve_response');self.emit('assert_unused_choices',value=0);self.emit('assert_forced_zone_choices',value=0);self.emit('assert_stack',value=0);self.emit('refresh')
  self.move('source','graveyard')
 def hurt(self,amount):
  if 'mark' not in self.cards:self.life[self.target]-=max(0,amount-(1 if self.mode=='prevention' else 0));return
  if self.mode in ('planeswalker','own_planeswalker'):
   self.loyalty-=amount
   if self.loyalty<=0:self.owner_move('mark','graveyard')
  else:
   self.damage['mark']=amount
   if amount>=int(self.oracle[self.cards['mark'][0]]['toughness']):self.owner_move('mark','graveyard')
 def effect(self):
  if self.mode==CONTROL_MODES.get(self.cid):return super().effect()
  cid,p,q,m=self.cid,self.actor,self.target,self.mode
  if cid==BLIGHT:self.hurt(3);self.discard(q,2)
  elif cid==CABAL:
   highest=max([float(self.oracle[n]['cmc']) for n,owner,z in self.cards.values() if owner==p and z=='battlefield'] or [0])
   for target in self.targets():self.discard(target,int(highest))
  elif cid==BOMB:
   count=0 if m in ('decline','empty_hand') else 1;self.discard(0,count)
   if m in ('decline','prevention') and self.zones[0]['hand']:self.done(0)
   self.life[0]-=max(0,3-count-(1 if m=='prevention' else 0));self.life[1]-=3-(1 if m=='prevention' else 0)
  elif cid==RETURN:self.hurt(self.x);self.discard(q,self.x)
  elif cid==REND:self.hurt(2);self.discard(q,2,random=True)
  elif cid==SCORCH:
   take=m in ('take_damage','prevention');self.emit('choose_dialog',player=q,value=int(take))
   if take:self.hurt(4)
   else:self.discard(q,2,random=True)
  elif cid in (BURST,SEIZURE):
   if m!='lost_target':self.hurt(3 if cid==SEIZURE else 4)
  elif cid==TYRANNIZE:
   discard=m in ('discard_all','own_player');self.emit('choose_dialog',player=q,value=int(discard))
   if discard:self.discard(q,len(self.zones[q]['hand']))
   else:self.life[q]-=7
  self.finish()
 def perform(self):
  if self.mode==CONTROL_MODES.get(self.cid):return super().perform()
  if not self.paid_cast():return
  m=self.mode
  if m=='countered':self.response('reply',counter=True);self.emit('resolve_response');self.emit('assert_unused_choices',value=0);self.move('reply','graveyard');self.move('source','graveyard');return
  if m in ('lost_target','mv_changed'):
   if m=='lost_target':self.emit('bind_hand','response',player=self.actor,index=-1,value=self.rows['Unsummon']['csvid'])
   target='mark' if m=='lost_target' else 'highest';self.response('response',target);self.move(target,'hand');self.move('response','graveyard')
  self.effect()
_control_shapes=shaped_steps
def shaped_steps(raw):
 for row,d in zip(raw,_control_shapes(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op=='choose_target':d=dict(op=op,ref=ref,player=p)
  elif op=='assert_counter':d=dict(op=op,ref=ref,counter_kind=prop,value=v)
  elif op=='bind_hand':d=dict(op=op,ref=ref,player=p,value=v)
  yield d
def expand(name,csvid,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows)
 if s['csvid']!=csvid:raise ValueError('changed discard source')
 byid={r['csvid']:n for n,r in rows.items() if r['kind']=='card'};out=[]
 for v in selected:
  mode,p=v.rsplit('_',1);b=Scene(rows[name],int(p),mode,rows,oracle);b.play();setup=[]
  for ref,q,z,cid,state in b.setup:
   item=dict(ref=ref,player=q,zone=tuple(ZONE)[z],name=byid[cid]);flags=[]
   if state&1:flags.append('tapped')
   if state&16:flags.append('opponent_owned')
   if flags:item['state']=flags
   setup.append(item)
  out.append(dict(name=f'{LABEL}_{csvid}_{v}',card=name,fixture='empty_main',seed=SEED,setup=setup,steps=list(shaped_steps(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[csvid])))
 return out

# Same calibrated random-cost/any-target composition, independently printed R/3.
PILOT_IDS=tuple(MODES)
SEIZURE=5880
MODES[SEIZURE]=MODES[BURST]
CONTROL_MODES[SEIZURE]=None
FOLLOWER_CONTROLS={SEIZURE:'player_0'}
GAPS[SEIZURE]=list(GAPS[BURST][:-1])+['Printed R fee and additional real random hand discard are paid before pending resolution. Actual damage is3, not neighboring Sonic Burst4; creature/player/planeswalker/lost-target and Counterspell branches retain exact independent cost/ownership. Registry misspells substantive callback card_sonic_seizures; no callback/state/discount is manufactured.']
