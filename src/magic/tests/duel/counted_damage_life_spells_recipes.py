"""Five paid fixed-cost counted damage/life controls; no inferred X menu."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import json
from library_search_recipes import wave6_exact as exact
from mass_owner_hand_return_recipes import Board as Ledger,price
FAMILY='counted_damage_life_spells';PREFIX='CountedDamageLifeSpellsRecipe'
PROFILE=Path(__file__).parent/'data/counted_damage_life_spells_wave9_profiles.json'
KINDS={1588:'swamps_damage',1592:'swamps_X',6227:'global_Clerics',8363:'named_graves',14566:'own_creatures'}
CONTROLS={c:'effect_0' for c in KINDS}
WITNESSES={'Swamp','Underground Sea','Forest','Armored Cancrix','Grizzly Bears','Memnite','Soltari Priest','Soltari Monk','Avian Changeling','Sol Ring','Plains','Mountain','Island'}
STATIC={'Grizzly Bears','Armored Cancrix','Memnite','Avian Changeling'}
GAPS=['Sparse positive controls only. Prevention, count-changing responses, extra target classes and source-specific negative admissions stay held until root calibrates these actual paid controls. No source-only knowns.','Corrupt gains actual damage dealt; Tendrils/Profane/Feast/Harsh gain their printed computed X independently of prevention. Equal unprevented first controls do not claim this later distinction already exercised.','Fixed payment and one legal target have no source-specific human/AI modal branch in these five primaries. Initial caster0 controls precede mirrored actual actions in the larger calibrated matrix; no AI target preference is an Oracle known.','Profane Oracle counts every Cleric permanent, not merely creatures or caster side. Current actual witnesses are Cleric creatures plus Changeling; a noncreature Kindred Cleric requires a separately calibrated legal type/text-change composition.','Named Cleric/Swamp assert_card getters are not assumed. Exact pinned normal witnesses and physical count-derived effect outcomes are used; no unsupported named-counter/property sentinel is asserted.']
@lru_cache(None)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(o,cid=None):
 pin=profiles()['sources'].get(o.get('name'))
 if not pin or not exact(pin['oracle'],o) or o.get('layout')!='normal':raise ValueError('whole exact normal source required')
 c=pin['registry']['csvid']
 if c not in KINDS or cid not in (None,c):raise ValueError('source mismatch')
 return dict(schema=1,csvid=c,kind=KINDS[c],printed_cost=o['mana_cost'],mana=price(o),gain_basis='actual_damage' if c==1588 else 'computed_X',target_scope='creature' if c in (1592,8363) else 'any',clauses=[o['oracle_text']])
def variants(p):return [CONTROLS[p['csvid']]]+matrix_variants(p)
def spec(d,o):
 p=classify(o)
 if d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),p) or d.get('oracle_text')!=o['oracle_text']:raise ValueError('complete exact declaration required')
 return dict(p,family=FAMILY)
def validate_witnesses(o,rows):
 data=profiles()
 if set(data)!={'sources','witnesses'} or set(data['witnesses'])!=WITNESSES:raise ValueError('complete exact pins required')
 for group,pins in data.items():
  for n,pin in pins.items():
   r=rows.get(n,{})
   if not exact(pin['oracle'],o.get(n)) or not exact(pin['registry'],r) or r.get('kind')!='card' or r.get('handler') in (None,'NULL','0') or r.get('handler')=='card_dummy' and n not in STATIC:raise ValueError('implemented pin changed: '+n)
   if o[n].get('layout')!=('token' if n=='Soldier' else 'normal'):raise ValueError('exact supported source/witness layout required')
   if group=='sources':classify(o[n])
class Board(Ledger):
 def build(self):
  p,q,k=self.owner,self.foe,self.p['kind'];self.add('Armored Cancrix','victim',q)
  if k in ('swamps_damage','swamps_X'):
   self.add('Swamp','own_swamp',p,tapped=True);self.add('Underground Sea','dual_swamp',p,tapped=True);self.add('Forest','wrong_land',p,tapped=True);self.add('Swamp','opponent_swamp',q,tapped=True)
  elif k=='global_Clerics':
   self.add('Soltari Priest','own_cleric',p);self.add('Soltari Monk','opponent_cleric',q);self.add('Avian Changeling','changeling',p);self.add('Grizzly Bears','non_cleric',p)
  elif k=='named_graves':
   self.add(self.name,'own_match',p,'graveyard');self.add(self.name,'opponent_match1',q,'graveyard');self.add(self.name,'opponent_match2',q,'graveyard');self.add('Forest','wrong_grave',p,'graveyard')
  elif k=='own_creatures':
   self.add('Grizzly Bears','own_creature',p);self.add('Memnite','artifact_creature',p);self.add('Sol Ring','noncreature',p,tapped=True);self.add('Grizzly Bears','opponent_creature',q)
  for pl in (p,q):
   for i,n in enumerate(('Plains','Mountain','Island')):self.add(n,f'library{pl}_{i}',pl,'library')
  self.seen={(self.zone_player(c),c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values()}
 def source_price(self):return list(self.p['mana'])
 def computed(self):
  k=self.p['kind'];live=[c for c in self.cards.values() if c['zone']=='battlefield']
  if k.startswith('swamps'):return sum(c['player']==self.owner and 'Swamp' in self.o[c['name']]['type_line'].split() for c in live)
  if k=='global_Clerics':return sum('Cleric' in self.o[c['name']]['type_line'].split() or 'Changeling' in self.o[c['name']]['keywords'] for c in live)
  if k=='named_graves':return 1+sum(c['zone']=='graveyard' and c['name']==self.name for c in self.cards.values())
  return sum(c['player']==self.owner and self.typ(c,'Creature') for c in live)
 def receipts(self):
  self.emit('assert_choices_consumed');self.emit('assert_stack',value=self.stack);self.money()
  counts=Counter((self.zone_player(c),c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values() if c['zone']!='stack');self.seen|=set(counts)
  for pl in (0,1):
   self.emit('assert_life',player=pl,value=self.life[pl])
   for z in ('hand','battlefield','graveyard','exile','library'):self.emit('assert_zone',player=pl,zone=z,value=sum(n for(who,zone,_),n in counts.items() if who==pl and zone==z))
   for i,c in enumerate(c for c in self.cards.values() if c['owner']==pl and c['zone']=='library'):self.emit('assert_zone_card',player=pl,zone='library',index=i,value=self.rows[c['name']]['csvid'])
  for pl,z,cid in sorted(self.seen):self.emit('assert_zone_multiplicity',player=pl,zone=z,index=cid,value=counts[pl,z,cid])
  for ref,c in self.cards.items():
   if c['zone']!='battlefield':continue
   self.emit('assert_card',ref=ref,property='tapped',value=int(c['tapped']))
   if self.typ(c,'Creature'):
    for prop in ('power','toughness'):self.emit('assert_card',ref=ref,property=prop,value=self.stats(c,prop))
    self.emit('assert_card',ref=ref,property='damage',value=c['damage']);self.emit('assert_card',ref=ref,property='plus1_counters',value=0)
def one_case(name,cid,d,p,v,rows,o):
 if v!=CONTROLS[cid]:raise ValueError('initial actual positive control only')
 b=Board(name,p,'effect',0,rows,o);e=b.emit;e('turn',player=0,value=0);b.fund(0,[0]*6);b.fund(1,[0]*6);b.receipts();b.cast('source',target='victim');e('require_card',ref='source',property='in_hand',value=0);e('announce_spell',ref='source');amount=b.computed();b.settle();b.finish('source');b.cards['victim']['damage']=amount;b.life[0]+=amount;b.receipts()
 return dict(name=f'{PREFIX}_{cid}_{v}',card=name,fixture='empty_main',seed=123,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=p['clauses'],untested_components=GAPS))
def expand(name,cid,d,p,selected,rows,o):
 if cid!=p['csvid'] or not selected or len(set(selected))!=len(selected) or set(selected)-set(variants(p)):raise ValueError('distinct exact controls required')
 validate_witnesses(o,rows);return [one_case(name,cid,d,p,v,rows,o) for v in selected]

# The calibrated five controls remain literal; all new scenes are additive.
pilot_case=one_case
WITNESSES|={'Counterspell','Boomerang','Murder','Ranger\'s Guile','Safe Passage',"Tormod's Crypt",'Raise the Alarm','Soldier','Runeclaw Bear','Savannah Lions','Jace Beleren'}
STATIC|={'Runeclaw Bear','Savannah Lions'}
BASE=('effect_1','unfunded_0','wrong_color_1','countered_0','replay_0','target_removed_0','target_hexproof_0','own_target_0','lethal_0','prevention_0','count_down_0')
EXTRA={1588:('zero_0','dual_only_0','overkill_0'),1592:('zero_0','dual_only_0'),6227:('zero_0','opponent_cleric_0','changeling_0'),8363:('zero_0','opponent_graves_0','repeat_0'),14566:('zero_0','artifact_only_0','token_up_0')}
MATRIX_GAPS=['Actual Safe Passage is a paid targetless full-turn shield; no unsupported Healing Salve damage-object response window is fabricated.','Both sources and witnesses are paid at actual legal main or real Instant response contexts. Normal actor1 mirrors use the same fixed-cost legal target protocol, never autonomous target preferences.','Self-player damage with exactly offsetting final gain is not used as sole proof of a damage event. Any-target player/planeswalker controls keep independent victim life/loyalty receipts.','Noncreature Kindred-Cleric type/text transformation and generic illegal-target probes remain explicit unexecuted intentions. No expectation narrows Profane to creatures.']
def matrix_variants(p):return list(BASE)+list(EXTRA[p['csvid']])+(['player_0','walker_0','prevention_player_0'] if p['target_scope']=='any' else [])
class MatrixBoard(Board):
 def remove(self,ref):self.cards.pop(ref,None);self.setup=[s for s in self.setup if s['ref']!=ref]
 def replace(self,ref,n):
  c=self.cards[ref];c.update(name=n,power=int(self.o[n].get('power','0')),toughness=int(self.o[n].get('toughness','0')));next(s for s in self.setup if s['ref']==ref)['name']=n
 def build(self):
  super().build();p,q,k,m=self.owner,self.foe,self.p['kind'],self.mode;self.player_target=m in ('player','prevention_player');self.loyalty=3
  if m=='own_target':self.cards['victim']['player']=p;self.cards['victim']['owner']=p;next(s for s in self.setup if s['ref']=='victim')['player']=p
  if m in ('lethal','overkill'):self.replace('victim','Savannah Lions' if m=='overkill' else 'Runeclaw Bear')
  if self.player_target:self.remove('victim')
  if m=='walker':
   self.remove('victim');self.add('Jace Beleren','victim',q,'hand')
   if k=='global_Clerics':self.remove('changeling') # Count2, so loyalty3 survives damage2.
  if m in ('countered','target_removed','target_hexproof','prevention','prevention_player','count_down','token_up'):
   n={'countered':'Counterspell','target_removed':'Boomerang','target_hexproof':"Ranger's Guile",'prevention':'Safe Passage','prevention_player':'Safe Passage','count_down':'Boomerang' if k.startswith('swamps') else "Tormod's Crypt" if k=='named_graves' else 'Murder','token_up':'Raise the Alarm'}[m]
   self.add(n,'response',p if m=='token_up' else q,'battlefield' if n=="Tormod's Crypt" else 'hand')
  if k.startswith('swamps'):
   if m=='zero':self.remove('own_swamp');self.remove('dual_swamp')
   if m=='dual_only':self.remove('own_swamp')
  if k=='global_Clerics':
   if m=='zero':
    for ref in ('own_cleric','opponent_cleric','changeling'):self.remove(ref)
   if m=='opponent_cleric':self.remove('own_cleric');self.remove('changeling')
   if m=='changeling':self.remove('own_cleric');self.remove('opponent_cleric')
  if k=='named_graves':
   if m=='zero':
    for ref in ('own_match','opponent_match1','opponent_match2'):self.remove(ref)
   if m=='opponent_graves':self.remove('own_match')
   if m=='repeat':self.add(self.name,'source_copy',p,'hand');self.add('Armored Cancrix','second_victim',q)
  if k=='own_creatures':
   if m=='zero':self.remove('own_creature');self.remove('artifact_creature')
   if m=='artifact_only':self.remove('own_creature')
  self.seen={(self.zone_player(c),c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values()}
 def receipts(self):
  super().receipts()
  if self.mode=='walker' and self.cards['victim']['zone']=='battlefield':self.emit('assert_counter',ref='victim',counter_kind='loyalty',value=self.loyalty)
 def prepare(self):
  if self.mode=='walker':
   self.active=self.foe;self.emit('turn',player=self.foe,value=0);self.play('victim',destination='battlefield');self.emit('assert_counter',ref='victim',counter_kind='loyalty',value=3)
   for pl in (0,1):self.fund(pl,[0]*6)
   self.active=self.owner;self.emit('advance_scheduled_turn',value=self.owner);self.emit('untap_step',player=self.owner);self.emit('turn',player=self.owner,value=0)
   for c in self.cards.values():
    if c['zone']=='battlefield' and c['player']==self.owner:c['tapped']=False
 def cast_source(self,ref='source',target='victim',allowed=True):
  p=self.owner;due=price(self.o[self.name]);pool=[0]*6 if self.mode=='unfunded' else [sum(due),0,0,0,0,0] if self.mode=='wrong_color' else due;self.fund(p,pool)
  if allowed:self.emit('choose_player',player=p,value=self.foe) if self.player_target else self.emit('choose_target',player=p,ref=target)
  self.emit('cast',ref=ref,value=int(allowed));self.emit('assert_choices_consumed');self.emit('require_card',ref=ref,property='in_hand',value=int(not allowed))
  if allowed:self.cards[ref]['zone']='stack';self.stack=1;self.pools[p]=[0]*6
  self.emit('assert_stack',value=self.stack);self.money()
 def apply_damage(self,amount,target='victim',prevented=False):
  dealt=0 if prevented else amount;gain=dealt if self.p['gain_basis']=='actual_damage' else amount
  if self.player_target:self.life[self.foe]-=dealt
  elif self.mode=='walker':
   self.loyalty-=dealt
   if self.loyalty<=0:self.cards[target]['zone']='graveyard'
  else:
   c=self.cards[target];c['damage']+=dealt
   if c['damage']>=self.stats(c,'toughness'):c.update(zone='graveyard',tapped=False,damage=0,counters=0,boost=0)
  self.life[self.owner]+=gain
 def resolution(self):
  m,k,p,q=self.mode,self.p['kind'],self.owner,self.foe;self.emit('announce_spell',ref='source');fizzled=m in ('countered','target_removed','target_hexproof')
  if m in ('countered','target_removed','target_hexproof','prevention','prevention_player','count_down','token_up'):
   if m=='count_down' and k=='named_graves':
    self.emit('choose_player',player=q,value=q);self.emit('activate_response',ref='response',value=1);self.emit('assert_choices_consumed');self.cards['response']['zone']='graveyard';self.stack=2;self.emit('assert_stack',value=2)
    for c in self.cards.values():
     if c['owner']==q and c['zone']=='graveyard':c['zone']='exile'
    self.settle(response=True)
   else:
    target='victim' if m in ('target_removed','target_hexproof') else 'own_swamp' if m=='count_down' and k.startswith('swamps') else 'own_cleric' if m=='count_down' and k=='global_Clerics' else 'own_creature' if m=='count_down' else None
    self.cast('response',target=target,response=True);self.settle(response=True);self.finish('response')
    if m=='target_removed':self.cards['victim'].update(zone='hand',damage=0,boost=0,tapped=False)
    if m=='target_hexproof':self.cards['victim']['boost']+=1
    if m=='count_down':self.cards[target].update(zone='hand' if k.startswith('swamps') else 'graveyard',damage=0,boost=0,tapped=False)
    if m=='token_up':self.add_soldiers(p)
  else:self.settle()
  amount=self.computed()
  if not fizzled:self.apply_damage(amount,prevented=m in ('prevention','prevention_player'))
  self.finish('source');self.receipts()
 def repeat(self):
  self.emit('bind_hand_copy',ref='source_copy',player=self.owner,index=0,value=self.rows[self.name]['csvid']);self.cast_source('source_copy','second_victim');self.emit('announce_spell',ref='source_copy');amount=self.computed();self.settle();self.apply_damage(amount,'second_victim');self.finish('source_copy');self.receipts()
def matrix_case(name,cid,d,p,v,rows,o):
 mode,seat=v.rsplit('_',1);owner=int(seat);b=MatrixBoard(name,p,mode,owner,rows,o);b.emit('turn',player=owner,value=0);b.fund(0,[0]*6);b.fund(1,[0]*6);b.prepare();b.receipts();denied=mode in ('unfunded','wrong_color');b.cast_source(allowed=not denied)
 if denied:b.receipts()
 else:
  cut=len(b.steps);b.resolution()
  if mode=='repeat':b.repeat()
  if mode=='replay':
   suffix=b.steps[cut:];b.steps=b.steps[:cut]+[dict(op='capture')]+suffix+[dict(op='record_state'),dict(op='restore'),dict(op='ai_roundtrip')]+suffix+[dict(op='assert_recorded_state')]
 return dict(name=f'{PREFIX}_{cid}_{v}',card=name,fixture='empty_main',seed=123,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=p['clauses'],untested_components=GAPS+MATRIX_GAPS))
def one_case(name,cid,d,p,v,rows,o):return pilot_case(name,cid,d,p,v,rows,o) if v==CONTROLS[cid] else matrix_case(name,cid,d,p,v,rows,o)
