"""Whole-Oracle paid hand and bounded-library choices; private eight-card pilot."""
from collections import Counter
from functools import lru_cache
import json
from pathlib import Path
from recipes import cost_from_oracle

def exact(a,b):
 if type(a)is not type(b):return False
 if isinstance(a,dict):return a.keys()==b.keys() and all(exact(a[k],b[k]) for k in a)
 if isinstance(a,list):return len(a)==len(b) and all(exact(x,y) for x,y in zip(a,b))
 return a==b

FAMILY='hand_and_library_choice_spells'
LABEL='HandAndLibraryChoiceSpellsRecipe'
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json')
SEED=9009
ZERO=(0,)*6
ZONE=dict(hand=0,battlefield=1,library=2,graveyard=3,exile=4)
ADDLE,CASTIGATE,RESEARCH,PULSE,STIRRINGS,VISION,TELLING,ERASURE=4922,8032,1549,6937,10867,1900,7982,19504
MODES={
 ADDLE:('blue','green','own_target','no_match','empty_hand','duplicates','short_mana','countered'),
 CASTIGATE:('creature','artifact','land_only','empty_hand','duplicates','short_mana','countered'),
 RESEARCH:('land','nonland_pair','target_other_land','empty_hand','short_mana','countered'),
 PULSE:('return','equal_no_return','less_no_return','alternate_discard','short_mana','countered'),
 STIRRINGS:('colorless_land','artifact','decline','colored_only','one_eligible','one_ineligible','empty_library','short_mana','countered'),
 VISION:('choose','alternate','ordered','short','empty_library','short_mana','countered'),
 TELLING:('split','alternate','short_two','short_one','empty_library','short_mana','countered'),
 ERASURE:('discard_mill','discard_keep','empty_target_mill','land_only_mill','short_mana','countered'),
}
GAPS={
 ADDLE:['Headless native hand reveal has no visual display receipt; actual consumed color/hand intents and destinations are tested.'],
 CASTIGATE:['No independent illegal-player selector probe; actual targeted opponent and both other-player zone negatives are tested.'],
 RESEARCH:['Cross-player discard uses the target player required by Oracle, even when native code incorrectly uses caster.'],
 PULSE:['AI discard identity is deliberately neutral: every available card is Divination. Human alternate selection is separately observed.'],
 STIRRINGS:['AI optional preference is not asserted; native scripted typed selections are used only at actual selectors.'],
 VISION:['Arbitrary AI top-order preference is not asserted; identical remaining cards make both-seat order independent of strategy. Distinct explicit ordering is human-only.'],
 TELLING:['AI land preference is held in its neutral band by four real tapped Forests; typed input is still native-validated.'],
 ERASURE:['No independent illegal-player selector probe; actual opponent discard and own Surveil destinations are independently observed.'],
}

@lru_cache(maxsize=1)
def pins():return json.loads(PROFILE.read_bytes())
def mode_seats(cid):
 for mode in MODES[cid]:
  for p in ((0,) if mode=='ordered' or mode=='alternate_discard' else (0,1)):yield mode,p
def variants(p):return [f'{m}_{a}' for m,a in mode_seats(p['csvid'])]
def classify(record,cid):
 pin=pins()['sources'].get(record.get('name'))
 if cid not in MODES or not pin or not exact(pin['oracle'],record) or pin['registry']['csvid']!=cid or record.get('layout')!='normal':raise ValueError('complete pinned hand/library source required')
 return dict(csvid=cid,cost=cost_from_oracle(record))
def spec(d,r):
 pin=pins()['sources'].get(r.get('name'))
 if not pin:raise ValueError('whole pinned source required')
 s=classify(r,pin['registry']['csvid']);chosen=d.get('variants')
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact whole-rule declaration required')
 if type(chosen) is not list or not chosen or any(type(v)is not str for v in chosen) or len(chosen)!=len(set(chosen)) or set(chosen)-set(variants(s)):raise ValueError('explicit reviewed hand/library variants required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for name,pin in pins()[group].items():
   if not exact(oracle.get(name),pin['oracle']) or not exact(rows.get(name),pin['registry']) or pin['registry']['kind']!='card':raise ValueError('changed whole-record identity: '+name)

class Scene:
 def __init__(self,row,actor,mode,rows,oracle):
  self.cid,self.name=row['csvid'],row['name'];self.actor,self.foe,self.mode=actor,1-actor,mode;self.rows,self.oracle=rows,oracle
  self.setup=[];self.steps=[];self.cards={};self.zones={p:{z:[] for z in ZONE} for p in (0,1)};self.life=[20,20]
  self.add('source',self.name,actor,'hand');self.target=actor if self.cid==RESEARCH or mode=='own_target' else self.foe
  self.configure()
 def emit(self,op,ref='',*,other='',prop='',player=0,value=0,zone='hand',index=0,color=0):self.steps.append((op,ref,other,prop,player,value,ZONE[zone],index,color))
 def add(self,ref,name,p,z,state=0):
  assert ref not in self.cards
  self.setup.append((ref,p,ZONE[z],self.rows[name]['csvid'],state));self.cards[ref]=(name,p,z);self.zones[p][z].append(ref)
 def id(self,ref):return self.rows[self.cards[ref][0]]['csvid']
 def move(self,ref,z):
  n,p,old=self.cards[ref]
  if old in ZONE:self.zones[p][old].remove(ref)
  if z in ZONE:self.zones[p][z].append(ref)
  self.cards[ref]=(n,p,z)
 def deck(self,p,names):
  for i,n in enumerate(names):self.add(f'deck{p}_{i}',n,p,'library')
 def hand(self,p,names,prefix='hand'):
  for i,n in enumerate(names):self.add(f'{prefix}{p}_{i}',n,p,'hand')
 def mana(self,p,v=ZERO,write=False):
  for c,n in enumerate(v):self.emit('set_mana' if write else 'assert_mana',player=p,color=c,value=n)
 def choose(self,ref,*,player=None,optional=False):self.emit('choose_optional_zone' if optional else 'choose_zone_card',player=self.actor if player is None else player,value=self.id(ref))
 def done(self,p=None):self.emit('choose_zone',player=self.actor if p is None else p,value=-1)
 def configure(self):
  cid,mode,p=self.cid,self.mode,self.actor
  if cid in (ADDLE,CASTIGATE,ERASURE):
   hand=[] if mode in ('empty_hand','empty_target_mill') else ['Forest','Mountain'] if mode in ('land_only','land_only_mill') else ['Grizzly Bears','Spellbook','Divination','Forest']
   if mode=='no_match':hand=['Grizzly Bears','Spellbook','Forest']
   if mode=='duplicates':hand=['Divination','Divination','Forest'] if cid==ADDLE else ['Grizzly Bears','Grizzly Bears','Forest']
   self.hand(self.target,hand)
   if cid==ERASURE:self.deck(p,['Divination','Forest','Mountain'])
  elif cid==RESEARCH:
   if mode=='target_other_land':self.target=self.foe
   self.hand(self.target,[] if mode=='empty_hand' else ['Divination'])
   self.deck(self.target,['Divination','Divination','Divination'] if mode=='nonland_pair' else ['Forest','Divination','Grizzly Bears'])
  elif cid==PULSE:
   self.hand(p,['Divination'] if mode=='alternate_discard' else [])
   self.hand(self.foe,['Forest']*(2 if mode in ('return','alternate_discard') else 1 if mode=='equal_no_return' else 0))
   self.deck(p,['Divination','Divination','Mountain'])
  else:
   if cid in (STIRRINGS,TELLING):
    for i in range(4):self.add(f'neutral_land_{i}','Forest',p,'battlefield',1)
   if mode=='empty_library':deck=[]
   elif cid==STIRRINGS:
    deck=['Forest'] if mode=='one_eligible' else ['Divination'] if mode=='one_ineligible' else ['Divination','Grizzly Bears','Shock','Fervor','Walking Corpse','Mountain'] if mode=='colored_only' else ['Divination','Forest','Spellbook','Grizzly Bears','Shock','Mountain','Island']
   elif cid==VISION:
    deck=['Divination','Grizzly Bears'] if mode=='short' else ['Divination','Forest','Mountain','Island','Grizzly Bears','Swamp'] if mode=='ordered' else ['Divination']+['Grizzly Bears']*4+['Swamp']
   else:deck=['Divination','Grizzly Bears'] if mode=='short_two' else ['Divination'] if mode=='short_one' else ['Divination','Grizzly Bears','Forest','Mountain','Island']
   self.deck(p,deck)
  for seat in (0,1):
   if not self.zones[seat]['library'] and not (seat==p and mode=='empty_library'):self.deck(seat,['Plains','Island','Swamp'])
   self.add(f'old_grave{seat}','Hill Giant',seat,'graveyard');self.add(f'old_exile{seat}','Ornithopter',seat,'exile')
  if mode=='countered':self.add('reply','Counterspell',self.foe,'hand')
 def receipt(self):
  names=sorted({n for n,_,_ in self.cards.values()})
  self.emit('assert_stack',value=0)
  for p in (0,1):
   self.mana(p);self.emit('assert_life',player=p,value=self.life[p]);self.emit('assert_shuffle_count',player=p,value=0)
   for z,refs in self.zones[p].items():
    counts=Counter(self.cards[r][0] for r in refs);self.emit('assert_zone',player=p,zone=z,value=len(refs))
    for n in names:self.emit('assert_zone_multiplicity',player=p,zone=z,index=self.rows[n]['csvid'],value=counts[n])
    if z=='library':
     for i,r in enumerate(refs):
      if self.cid==VISION and self.actor==1 and self.mode=='alternate' and p==self.actor and self.cards['source'][2]=='graveyard' and i<4:continue
      self.emit('assert_zone_card',player=p,zone=z,index=i,value=self.id(r))
 def draw(self,p,n):
  refs=list(self.zones[p]['library'])[:n];assert len(refs)==n
  for r in refs:self.move(r,'hand')
  return refs
 def cast(self,ref='source',target=None,response=False):
  n,p,_=self.cards[ref];fee=cost_from_oracle(self.oracle[n]);self.mana(p,fee,True);self.emit('refresh')
  if not response:self.emit('require_can_cast',ref,value=1)
  if target is not None and self.cid!=ERASURE:self.emit('choose_player',player=p,value=target)
  self.emit('cast_response' if response else 'cast',ref,value=1);self.emit('assert_unused_choices',value=0)
  self.move(ref,'stack');self.emit('assert_card',ref,prop='in_hand',value=0);self.mana(p)
  self.emit('assert_stack',value=2 if response else 1)
 def resolve(self):
  self.emit('resolve');self.emit('assert_unused_choices',value=0);self.emit('assert_forced_zone_choices',value=0);self.emit('assert_stack',value=0);self.emit('refresh')
 def offered(self,refs,eligible,required):
  self.emit('assert_offered_count',value=len(refs));self.emit('assert_offered_selection_required',value=int(required))
  for n in sorted({self.cards[r][0] for r in refs}):self.emit('assert_offered_legal_card',index=self.rows[n]['csvid'],value=int(n in eligible))
 def coercion(self):
  cid,mode,p=self.cid,self.mode,self.actor;offered=list(self.zones[self.target]['hand']);selected=None
  if cid==ADDLE:
   green=mode=='green';self.emit('choose_color',player=p,value=3 if green else 2);eligible={'Grizzly Bears'} if green else {'Divination'}
  else:eligible={self.cards[r][0] for r in offered if 'Land' not in self.oracle[self.cards[r][0]]['type_line']}
  good=[r for r in offered if self.cards[r][0] in eligible]
  if good:
   selected=next((r for r in good if mode=='artifact' and self.cards[r][0]=='Spellbook'),good[0]);self.choose(selected);self.move(selected,'exile' if cid==CASTIGATE else 'graveyard')
  elif offered:self.choose(offered[0],optional=True)
  # Surveil's selector is a later offer, so coercion legality is not falsely
  # asserted against its final menu. Its consumed intent and exact movement
  # remain independent evidence for the hand choice.
  surveil_top=None
  if cid==ERASURE:
   surveil_top=self.zones[p]['library'][0]
   if mode=='discard_keep':self.done();self.done()
   else:self.choose(surveil_top);self.move(surveil_top,'graveyard')
  self.resolve();self.move('source','graveyard')
  if offered and cid!=ERASURE:self.offered(offered,eligible,bool(good))
 def research(self):
  p=self.target;refs=self.draw(p,3);hand=list(self.zones[p]['hand'])
  if self.mode=='nonland_pair':chosen=hand[:2]
  else:chosen=[next(r for r in hand if 'Land' in self.oracle[self.cards[r][0]]['type_line'])]
  for r in chosen:
   if p==1 and self.mode=='nonland_pair':self.done(p)
   self.choose(r,player=p);self.move(r,'graveyard')
  self.resolve();self.move('source','graveyard')
 def pulse(self):
  p=self.actor;self.draw(p,2);hand=list(self.zones[p]['hand']);chosen=hand[-1] if self.mode=='alternate_discard' else hand[0]
  if p==0:self.choose(chosen,player=p)
  # The AI's actual automatic discard is not a named-card selection. All its
  # eligible cards have the same Oracle/CSVID; choose an abstract copy only.
  self.move(chosen,'graveyard');returns=len(self.zones[self.foe]['hand'])>len(self.zones[p]['hand'])
  self.resolve();self.move('source','hand' if returns else 'graveyard')
 def bottom(self,refs):
  refs=list(refs)
  while len(refs)>1:self.choose(refs[0]);refs.pop(0)
 def library(self):
  cid,mode,p=self.cid,self.mode,self.actor;deck=self.zones[p]['library'];window=5 if cid in (STIRRINGS,VISION) else 3;prefix=list(deck[:window]);remaining=list(prefix);chosen=None;last=None
  if prefix:
   if cid==STIRRINGS:
    eligible=[r for r in prefix if not self.oracle[self.cards[r][0]]['colors']]
    chosen=next((r for r in eligible if self.cards[r][0]==('Spellbook' if mode=='artifact' else 'Forest')),eligible[0] if eligible else None)
    if mode in ('decline','colored_only','one_ineligible'):chosen=None
    if chosen:
     self.choose(chosen)
     if p==0:self.emit('choose_dialog',player=0,value=0)
    else:
     self.done()
     if p==1:self.done()
   else:
    chosen=prefix[1] if mode=='alternate' and len(prefix)>1 else prefix[0];self.choose(chosen)
   if chosen:remaining.remove(chosen);self.move(chosen,'hand')
   if cid==VISION:
    if len(remaining)==1:self.done()
    elif len(remaining)>1 and p==0:
     if mode=='ordered':
      top=next(r for r in remaining if self.cards[r][0]=='Mountain');self.choose(top);remaining.remove(top);remaining.insert(0,top)
     self.done()
    deck[:len(remaining)]=remaining
   elif cid==TELLING:
    if len(prefix)>=3:
     bottom=remaining[0] if mode=='alternate' else remaining[-1];self.choose(bottom);self.move(bottom,'library');remaining.remove(bottom)
    elif remaining:
     # With two initial cards the remaining card is the mandatory top card.
     # Native asks an optional bottom choice; lawful Done retains the Oracle
     # top result and does not fabricate a nonexistent third card.
     self.done()
   else:
    self.bottom(remaining)
    for r in remaining:self.move(r,'library')
    if len(prefix)==1:last=(prefix,{self.cards[r][0] for r in prefix if not self.oracle[self.cards[r][0]]['colors']},False)
  self.resolve();self.move('source','graveyard')
  if last:self.offered(*last)
 def perform(self):
  p=self.actor;fee=list(cost_from_oracle(self.oracle[self.name]));target=self.target if self.cid in (ADDLE,CASTIGATE,RESEARCH,ERASURE) else None
  if self.mode=='short_mana':
   fee[next(i for i,n in enumerate(fee) if n)]-=1;self.mana(p,fee,True);self.emit('refresh');self.emit('cast','source',value=0);self.emit('assert_unused_choices',value=0);self.mana(p,fee);self.mana(p,write=True);return
  self.cast(target=target)
  if self.mode=='countered':
   self.emit('announce_spell','source');self.cast('reply',response=True);self.emit('resolve_response');self.emit('assert_unused_choices',value=0);self.move('reply','graveyard');self.move('source','graveyard');return
  if self.cid in (ADDLE,CASTIGATE,ERASURE):self.coercion()
  elif self.cid==RESEARCH:self.research()
  elif self.cid==PULSE:self.pulse()
  else:self.library()
 def play(self):
  self.emit('turn',player=self.actor);self.emit('observe_search_filters',value=1)
  for p in (0,1):self.mana(p,write=True)
  self.emit('refresh');self.receipt();self.emit('capture');at=len(self.steps);self.perform();self.receipt();suffix=list(self.steps[at:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(suffix);self.emit('assert_recorded_state')

def shaped_steps(raw):
 for op,ref,other,prop,p,v,z,i,c in raw:
  d=dict(op=op)
  if op in ('cast','cast_response','can_cast','require_can_cast','announce_spell','assert_card','require_card'):d['ref']=ref
  if op in ('cast','cast_response','can_cast','require_can_cast','assert_card','require_card','assert_stack','assert_unused_choices','assert_forced_zone_choices','assert_offered_count','assert_offered_selection_required','assert_offered_legal_card','observe_search_filters','choose_zone','choose_zone_card','choose_optional_zone','choose_player','choose_color','choose_dialog','set_mana','assert_mana','assert_life','assert_shuffle_count','assert_zone','assert_zone_card','assert_zone_multiplicity'):d['value']=v
  if op in ('turn','choose_zone','choose_zone_card','choose_optional_zone','choose_player','choose_color','choose_dialog','set_mana','assert_mana','assert_life','assert_shuffle_count','assert_zone','assert_zone_card','assert_zone_multiplicity'):d['player']=p
  if op in ('set_mana','assert_mana'):d['color']=c
  if op in ('assert_zone','assert_zone_card','assert_zone_multiplicity'):d['zone']=tuple(ZONE)[z]
  if op in ('assert_zone_card','assert_zone_multiplicity','assert_offered_legal_card'):d['index']=i
  if op in ('assert_card','require_card'):d['property']=prop
  yield d

def expand(name,csvid,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows)
 if s['csvid']!=csvid or csvid not in MODES:raise ValueError('source identity mismatch')
 out=[];byid={r['csvid']:n for n,r in rows.items() if r['kind']=='card'}
 for v in selected:
  mode,actor=v.rsplit('_',1);b=Scene(rows[name],int(actor),mode,rows,oracle);b.play();setup=[]
  for ref,p,z,cid,state in b.setup:
   item=dict(ref=ref,player=p,zone=tuple(ZONE)[z],name=byid[cid])
   if state:item['state']=['tapped']
   setup.append(item)
  out.append(dict(name=f'{LABEL}_{csvid}_{v}',card=name,fixture='empty_main',seed=SEED,setup=setup,steps=list(shaped_steps(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS.get(csvid,[]))))
 return out

# Additive35-card expansion. The calibrated eight dispatch through the exact
# original class and retain their declarations, setup, steps and metadata.
PILOT_IDS=frozenset(MODES)
APPETITE,TERRORS,PRY,VERDICT,MONOMANIA,MIASMA,TRAPS,SNARE,LOBOTOMY=12307,12036,8181,5375,11830,11339,10691,15185,3192
THIRST,MEDITATION,CREATIVITY,SYPHON=1545,14963,5595,6291
SLEIGHT,ANTICIPATE,SHIMMER,PEER,GIFT,LAIR,SEEK,DINOSAURS,BOARD,CLUES,VAPORS,COUNSEL,MACHINATE,INSIGHT=3620,14671,19737,7344,9974,12409,15431,17371,18361,13239,5089,5194,6913,13924
NEW_MODES={
 APPETITE:('mv_four','mv_three','empty_hand','short_mana','countered'),
 TERRORS:('nonland','own_target','land_only','empty_hand','short_mana','countered'),
 PRY:('name_match','name_miss','duplicates','empty_hand','short_mana','countered'),
 VERDICT:('two_lands','mixed','nonlands','one_card','own_target','empty_hand','short_mana','countered'),
 MONOMANIA:('keep','alternate_keep','one_card','own_target','empty_hand','short_mana','countered'),
 MIASMA:('land','nonland','own_target','empty_hand','short_mana','countered'),
 TRAPS:('all_traps','no_traps','own_target','empty_hand','short_mana','countered'),
 SNARE:('chosen_nonland','decline','ai_decline','empty_hand','short_mana','countered'),
 LOBOTOMY:('named_zones','nonbasic_land','basic_only','empty_hand','short_mana','countered'),
 THIRST:('artifact','nonland_pair','decline_exception','empty_hand','short_mana','countered','off_turn'),
 MEDITATION:('creature','artifact_is_not_exception','nonland_pair','empty_hand','short_mana','countered'),
 CREATIVITY:('two_cards','own_target','empty_hand','short_mana','countered'),
 SYPHON:('one_discard','two_available','empty_hand','short_mana','countered'),
 SLEIGHT:('choose','alternate','short','empty_library','short_mana','countered'),
 ANTICIPATE:('choose','alternate','short','empty_library','short_mana','countered','off_turn'),
 SHIMMER:('choose','alternate','short','empty_library','short_mana','countered'),
 PEER:('instant','sorcery','decline','no_match','short','empty_library','short_mana','countered','off_turn'),
 GIFT:('both','creature_only','land_only','decline','dual_type','no_match','empty_library','short_mana','countered'),
 LAIR:('all_matching','leading_match','leading_foil','no_match','empty_library','short_mana','countered'),
 SEEK:('creature','land','decline','no_match','short','empty_library','short_mana','countered'),
 DINOSAURS:('dinosaur','land','decline','no_match','short','empty_library','short_mana','countered'),
 BOARD:('artifact','legendary','saga','decline','no_match','short','empty_library','short_mana','countered'),
 CLUES:('two_spells','one_spell','decline','no_match','short','empty_library','short_mana','countered'),
 VAPORS:('chosen_value','zero_value','short','empty_library','short_mana','countered','off_turn'),
 COUNSEL:('domain_five','domain_two','duplicates','foe_only','zero','short_mana','countered','off_turn'),
 MACHINATE:('three_artifacts','artifact_creature','foe_only','zero','short_mana','countered','off_turn'),
 INSIGHT:('three_enchantments','one_enchantment','decline','no_match','short','empty_library','short_mana','countered'),
}
MODES.update(NEW_MODES)
GAPS.update({
 PRY:['AI card-name preference is not scripted or inferred. Human match/miss/duplicate naming is explicit; AI empty-hand miss has a choice-independent draw outcome.'],
 SNARE:['A nonland selection and voluntary decline are human-only. AI branch deliberately declines with at most two cards; no random AI strategy is baselined.'],
 MEDITATION:['Positive creature exception is human-only. The wrong native artifact filter skips it and reaches an extra mandatory discard; a real optional-Zone probe legally handles that extra prompt and silently retires on a correct engine. AI ordinary two-discard is identity-neutral.'],
 LOBOTOMY:['AI initial name is constrained to one eligible name. Every mandatory same-name zone find is separately queued to and consumed by its actual selector. Library shuffle order is not prescribed.'],
 LAIR:['Leading-foil mixed reveal uses the existing optional Zone probe for an extra mandatory bottom selector in the wrong native loop. The probe silently retires on a correct engine; independent matching-card hand and foil bottom destinations remain unchanged.'],
 BOARD:['AI failed optional search has an actual second historic-search retry; legal explicit declines cover both native requests, without asserting an AI preference. Random bottom order is observed as a multiset and fixed outside suffix.'],
 SHIMMER:['Random bottom order is not forced to one RNG permutation; exact chosen identity, tail multiset, untouched suffix and replay are checked.'],
 VAPORS:['Direct public reveal uses the actual opposite-player Zone display. No hidden information renderer claim or guessed speculative acknowledgement.'],
 INSIGHT:['Direct public reveal uses the actual opposite-player Zone display, including the native empty-library display. Actual typed selectors, counts and remaining graveyard destinations are independent.'],
})

_pilot_mode_seats=mode_seats
def mode_seats(cid):
 if cid in PILOT_IDS:yield from _pilot_mode_seats(cid);return
 for mode in MODES[cid]:
  seats=(0,1)
  if cid==PRY and mode not in ('empty_hand','short_mana','countered'):seats=(0,)
  if cid==SNARE:
   if mode in ('chosen_nonland','decline'):seats=(0,)
   elif mode=='ai_decline':seats=(1,)
  if cid==MEDITATION and mode in ('creature','artifact_is_not_exception'):seats=(0,)
  if cid==THIRST and mode=='decline_exception':seats=(0,)
  for p in seats:yield mode,p

LIBRARY_SHAPES={
 SLEIGHT:(2,'any',1,True,'bottom','tutor'),
 ANTICIPATE:(3,'any',1,True,'bottom','helper'),
 SHIMMER:(4,'any',1,True,'random','impulse'),
 PEER:(5,'spell',1,False,'bottom','tutor'),
 GIFT:(4,'creature_land',2,False,'bottom','split'),
 LAIR:(2,'creature_land',2,True,'bottom','all'),
 SEEK:(4,'creature_land',1,False,'bottom','reveal_chosen'),
 DINOSAURS:(5,'dinosaur_land',1,False,'bottom','tutor'),
 BOARD:(5,'historic',1,False,'random','historic'),
 CLUES:(4,'spell',2,False,'bottom','quantity'),
 VAPORS:(3,'any',1,True,'graveyard','value'),
 COUNSEL:(0,'any',1,True,'bottom','domain'),
 MACHINATE:(0,'any',1,True,'bottom','artifacts'),
 INSIGHT:(6,'enchantment',3,False,'graveyard','loop'),
}
def printed_eligible(record,predicate):
 t=record['type_line']
 return {'any':True,'nonland':'Land' not in t,'nonbasic':'Basic' not in t,'mv4':record['cmc']>=4,
  'creature':'Creature' in t,'land':'Land' in t,'spell':'Instant' in t or 'Sorcery' in t,
  'creature_land':'Creature' in t or 'Land' in t,'dinosaur_land':'Dinosaur' in t or 'Land' in t,
  'historic':'Artifact' in t or 'Legendary' in t or 'Saga' in t,'enchantment':'Enchantment' in t}[predicate]

_CalibratedScene=Scene
class ExpandedScene(_CalibratedScene):
 def __init__(self,*args,**kwargs):
  self.shuffles=[0,0];self.unordered={0:set(),1:set()};super().__init__(*args,**kwargs)
 def configure(self):
  if self.cid in PILOT_IDS:return super().configure()
  cid,mode,p,t=self.cid,self.mode,self.actor,self.target
  if mode=='own_target':self.target=t=p
  self.window=0
  if cid in (APPETITE,TERRORS,VERDICT,MONOMANIA,MIASMA,TRAPS,SNARE,LOBOTOMY,PRY):
   if mode=='empty_hand':hand=[]
   elif cid==APPETITE:hand=['Divination','Forest'] if mode=='mv_three' else ['Hill Giant','Divination','Forest']
   elif cid==TERRORS:hand=['Forest','Mountain'] if mode=='land_only' else ['Spellbook','Grizzly Bears','Forest']
   elif cid==VERDICT:hand=['Forest','Mountain'] if mode=='two_lands' else ['Forest','Divination'] if mode in ('mixed','own_target') else ['Divination'] if mode=='one_card' else ['Divination','Grizzly Bears']
   elif cid==MONOMANIA:hand=['Grizzly Bears'] if mode=='one_card' else ['Grizzly Bears','Divination','Forest']
   elif cid==MIASMA:hand=['Forest'] if mode in ('land','own_target') else ['Divination']
   elif cid==TRAPS:hand=['Forest','Grizzly Bears'] if mode=='no_traps' else ['Ravenous Trap','Whiplash Trap','Forest','Grizzly Bears']
   elif cid==SNARE:hand=['Grizzly Bears']*(2 if p==1 else 3)
   elif cid==PRY:hand=['Grizzly Bears','Grizzly Bears'] if mode=='duplicates' else ['Divination'] if mode=='name_miss' else ['Grizzly Bears','Forest']
   else:hand=['Forest','Mountain'] if mode=='basic_only' else ['Darksteel Citadel']*2+['Forest'] if mode=='nonbasic_land' else ['Divination']*2+['Forest']
   self.hand(t,hand)
   if cid==PRY:
    self.deck(p,['Divination','Island','Mountain']);self.deck(t,['Forest']*4)
   if cid==LOBOTOMY:
    n='Darksteel Citadel' if mode=='nonbasic_land' else 'Divination'
    self.add('named_grave',n,t,'graveyard');self.deck(t,[n,n,'Forest','Mountain'])
    self.add('other_named_grave',n,1-t,'graveyard');self.hand(1-t,[n],prefix='protected')
  elif cid in (THIRST,MEDITATION):
   deck=['Spellbook','Divination','Grizzly Bears'] if cid==THIRST and mode not in ('nonland_pair','empty_hand') else ['Walking Corpse','Divination','Divination'] if cid==MEDITATION and mode=='creature' else ['Spellbook','Divination','Divination'] if cid==MEDITATION and mode=='artifact_is_not_exception' else ['Divination']*3
   self.deck(p,deck+['Mountain'])
  elif cid==CREATIVITY:
   if mode=='own_target':self.target=t=p
   self.hand(t,[] if mode=='empty_hand' else ['Divination']*2);self.deck(t,['Divination']*3+['Forest'])
  elif cid==SYPHON:
   self.hand(self.foe,[] if mode=='empty_hand' else ['Forest']*(2 if mode=='two_available' else 1));self.deck(p,['Divination','Mountain','Island'])
  else:self.configure_library()
  for seat in (0,1):
   if not self.zones[seat]['library'] and not (seat==p and mode=='empty_library'):self.deck(seat,['Plains','Island','Swamp'])
   self.add(f'old_grave{seat}','Hill Giant',seat,'graveyard');self.add(f'old_exile{seat}','Ornithopter',seat,'exile')
  if mode=='countered':self.add('reply','Counterspell',self.foe,'hand')
 def configure_library(self):
  cid,mode,p=self.cid,self.mode,self.actor;window,predicate,_,_,_,_=LIBRARY_SHAPES[cid]
  if cid==COUNSEL:
   names=[] if mode in ('zero','foe_only') else ['Forest','Island'] if mode=='domain_two' else ['Forest','Forest','Island'] if mode=='duplicates' else ['Forest','Island','Swamp','Mountain','Plains']
   for i,n in enumerate(names):self.add(f'domain_{i}',n,p,'battlefield',1)
   if mode=='foe_only':
    for i,n in enumerate(('Forest','Island','Swamp','Mountain','Plains')):self.add(f'foe_domain_{i}',n,self.foe,'battlefield',1)
   window=len({s for n in names for s in ('Forest','Island','Swamp','Mountain','Plains') if s in self.oracle[n]['type_line']})
  elif cid==MACHINATE:
   names=[] if mode in ('zero','foe_only') else ['Ornithopter'] if mode=='artifact_creature' else ['Spellbook','Ornithopter','Darksteel Relic']
   for i,n in enumerate(names):self.add(f'artifact_{i}',n,p,'battlefield')
   if mode=='foe_only':
    for i,n in enumerate(('Spellbook','Ornithopter')):self.add(f'foe_artifact_{i}',n,self.foe,'battlefield')
   window=len(names)
  self.window=window
  if mode=='empty_library':deck=[]
  elif cid==LAIR:deck=['Grizzly Bears','Forest','Island','Swamp'] if mode=='all_matching' else ['Grizzly Bears','Fervor','Island','Swamp'] if mode=='leading_match' else ['Fervor','Grizzly Bears','Island','Swamp'] if mode=='leading_foil' else ['Divination','Fervor','Island','Swamp']
  elif cid==INSIGHT:deck=['Fervor','Naturalize','Nyxborn Shieldmate','Divination','Pacifism','Forest','Mountain','Island']
  elif cid==GIFT:deck=['Dryad Arbor','Forest','Divination','Fervor','Mountain','Island'] if mode=='dual_type' else ['Grizzly Bears','Forest','Divination','Fervor','Mountain','Island']
  elif cid==DINOSAURS:deck=['Colossal Dreadmaw','Forest','Grizzly Bears','Divination','Fervor','Mountain','Island']
  elif cid==BOARD:deck=['Spellbook','Isamaru, Hound of Konda','History of Benalia','Grizzly Bears','Divination','Mountain','Island']
  else:deck=['Divination','Grizzly Bears','Forest','Shock','Spellbook','Fervor','Mountain','Island']
  if mode=='no_match':
   deck=(['Divination','Shock','Forest','Spellbook','Mountain','Island'] if predicate in ('creature_land','dinosaur_land') else ['Grizzly Bears','Forest','Spellbook','Fervor','Walking Corpse','Mountain','Island'] if predicate=='spell' else ['Divination','Grizzly Bears','Forest','Shock','Spellbook','Mountain','Island'] if predicate=='enchantment' else ['Divination','Grizzly Bears','Forest','Shock','Walking Corpse','Mountain','Island'])
   if predicate in ('creature_land','dinosaur_land'):deck=['Divination','Shock','Spellbook','Fervor','Naturalize','Mountain','Island']
  if mode=='short':deck=deck[:1]
  if mode=='empty_library':deck=[]
  self.deck(p,deck)
 def receipt(self):
  if self.cid in PILOT_IDS:return super().receipt()
  self.emit('assert_stack',value=0);names=sorted({n for n,_,_ in self.cards.values()})
  for p in (0,1):
   self.mana(p);self.emit('assert_life',player=p,value=self.life[p]);self.emit('assert_shuffle_count',player=p,value=self.shuffles[p])
   for z,refs in self.zones[p].items():
    counts=Counter(self.cards[r][0] for r in refs);self.emit('assert_zone',player=p,zone=z,value=len(refs))
    for n in names:self.emit('assert_zone_multiplicity',player=p,zone=z,index=self.rows[n]['csvid'],value=counts[n])
    if z=='library' and not self.shuffles[p]:
     for i,r in enumerate(refs):
      if i not in self.unordered[p]:self.emit('assert_zone_card',player=p,zone=z,index=i,value=self.id(r))
 def cast(self,ref='source',target=None,response=False):
  if self.cid in PILOT_IDS:return super().cast(ref,target,response)
  n,p,_=self.cards[ref];self.mana(p,cost_from_oracle(self.oracle[n]),True);self.emit('refresh')
  if not response:self.emit('require_can_cast',ref,value=1)
  if target is not None and self.cid not in (APPETITE,SNARE):self.emit('choose_player',player=p,value=target)
  self.emit('cast_response' if response else 'cast',ref,value=1);self.emit('assert_unused_choices',value=0);self.move(ref,'stack');self.emit('assert_card',ref,prop='in_hand',value=0);self.mana(p);self.emit('assert_stack',value=2 if response else 1)
 def discard_refs(self,p,refs):
  refs=list(refs)
  if p==0:
   for r in refs:self.choose(r,player=p)
  else:assert len({self.cards[r][0] for r in self.zones[p]['hand']})<=1,'AI automatic discard must be identity-neutral'
  for r in refs:self.move(r,'graveyard')
 def hand_effect(self):
  cid,mode,p,t=self.cid,self.mode,self.actor,self.target;hand=list(self.zones[t]['hand']);chosen=None
  if cid in (APPETITE,TERRORS,MIASMA):
   predicate='mv4' if cid==APPETITE else 'nonland' if cid==TERRORS else 'any';eligible=[r for r in hand if printed_eligible(self.oracle[self.cards[r][0]],predicate)]
   if eligible:chosen=eligible[0];self.choose(chosen,player=t if cid==MIASMA else p);self.move(chosen,'graveyard' if cid==MIASMA else 'exile')
   elif hand:self.choose(hand[0],player=t if cid==MIASMA else p,optional=True)
   returns=cid==MIASMA and chosen and 'Land' in self.oracle[self.cards[chosen][0]]['type_line']
   self.resolve();self.move('source','hand' if returns else 'graveyard');return
  if cid==VERDICT:
   chosen=hand[:2]
   for r in chosen:self.choose(r,player=t);self.move(r,'graveyard');self.life[p]+=3*('Land' in self.oracle[self.cards[r][0]]['type_line'])
  elif cid==MONOMANIA:
   if len(hand)>1:
    keep=hand[-1] if mode=='alternate_keep' else hand[0];self.choose(keep,player=t)
    for r in hand:
     if r!=keep:self.move(r,'graveyard')
  elif cid==TRAPS:
   for r in hand:
    if 'Trap' in self.oracle[self.cards[r][0]]['type_line']:self.move(r,'graveyard')
  elif cid==SNARE:
   if hand:
    if p==0:
     if mode=='chosen_nonland':self.choose(hand[0]);self.move(hand[0],'graveyard')
     else:self.done();self.discard_refs(t,hand[:2])
     if mode=='chosen_nonland':
      # Native currently ignores its nonland result and discards two. The
      # actual opposing AI has identical cards, so no compensating identity
      # input is queued and independent Oracle counts expose the defect.
      pass
    else:self.discard_refs(t,hand[:2])
  elif cid==PRY:
   if p==0:self.emit('choose_card_name',player=0,value=self.rows['Grizzly Bears']['csvid'])
   else:self.emit('choose_dialog',player=1,value=0)
   match=[r for r in hand if self.cards[r][0]=='Grizzly Bears'] if p==0 else []
   if match:self.move(match[0],'graveyard')
   else:self.draw(p,1)
  elif cid==LOBOTOMY:
   name='Darksteel Citadel' if mode=='nonbasic_land' else 'Divination';matches=[r for r in hand if self.cards[r][0]==name]
   if p==0:
    if matches:self.choose(matches[0])
    elif hand:self.done()
   if matches:
    for z in ('hand','graveyard','library'):
     for r in list(self.zones[t][z]):
      if self.cards[r][0]==name:self.choose(r);self.move(r,'exile')
   # The final printed shuffle is not conditional on finding a named card.
   self.shuffles[t]+=1
  self.resolve();self.move('source','graveyard')
 def draw_discard(self):
  cid,mode,p=self.cid,self.mode,self.actor
  if cid in (THIRST,MEDITATION):
   hand=self.draw(p,3)
   if cid==THIRST and mode not in ('nonland_pair','empty_hand'):
    if mode=='decline_exception':self.done();chosen=hand[:2];self.discard_refs(p,chosen)
    else:self.choose(hand[0]);self.move(hand[0],'graveyard')
   elif cid==MEDITATION and mode=='creature':
    self.choose(hand[0]);self.move(hand[0],'graveyard');self.choose(hand[1],optional=True)
   elif cid==MEDITATION and mode=='artifact_is_not_exception':
    self.choose(hand[0]);self.choose(hand[1],optional=True)
    for r in hand[:2]:self.move(r,'graveyard')
   else:self.discard_refs(p,hand[:2])
  elif cid==CREATIVITY:
   t=self.target;amount=len(self.zones[t]['hand']);self.draw(t,amount);self.discard_refs(t,list(self.zones[t]['hand'])[:amount])
  else:
   hand=list(self.zones[self.foe]['hand'])
   if hand:self.discard_refs(self.foe,hand[:1]);self.draw(p,1)
  if cid==MEDITATION and mode=='artifact_is_not_exception':
   self.emit('resolve');self.emit('assert_unused_choices',value=0);self.emit('assert_forced_zone_choices',value=1);self.emit('assert_stack',value=0);self.emit('refresh')
  else:self.resolve()
  self.move('source','graveyard')
 def selected_library(self,prefix,predicate,cap):
  mode=self.mode;available=[r for r in prefix if printed_eligible(self.oracle[self.cards[r][0]],predicate)]
  if mode in ('decline','no_match'):return []
  if self.cid==GIFT:
   creature=next((r for r in available if 'Creature' in self.oracle[self.cards[r][0]]['type_line']),None)
   land=next((r for r in available if 'Land' in self.oracle[self.cards[r][0]]['type_line'] and r!=creature),None)
   return ([creature] if creature and mode!='land_only' else [])+([land] if land and mode!='creature_only' else [])
  wanted={'instant':'Shock','sorcery':'Divination','land':'Forest','dinosaur':'Colossal Dreadmaw','artifact':'Spellbook','legendary':'Isamaru, Hound of Konda','saga':'History of Benalia','zero_value':'Forest'}.get(mode)
  if wanted:
   chosen=next((r for r in available if self.cards[r][0]==wanted),None);assert chosen;return [chosen]
  if mode=='alternate' and len(available)>1:return [available[1]]
  if mode in ('one_spell','one_enchantment'):return available[:1]
  if self.cid==LAIR:return available
  return available[:cap]
 def library_effect(self):
  cid,mode,p=self.cid,self.mode,self.actor;fixed,predicate,cap,required,rest,route=LIBRARY_SHAPES[cid];window=self.window;prefix=list(self.zones[p]['library'][:window]);chosen=self.selected_library(prefix,predicate,cap);remaining=list(prefix)
  if route=='loop':self.done(self.foe)
  elif route=='value' and prefix:self.done(self.foe)
  elif route=='all' and prefix:self.done(0)
  if prefix:
   if route=='split':
    for kind in ('Creature','Land'):
     pick=next((r for r in chosen if kind in self.oracle[self.cards[r][0]]['type_line'] and r in remaining),None)
     if pick:self.choose(pick);remaining.remove(pick)
     else:self.done()
   elif route=='all':remaining=[r for r in remaining if r not in chosen]
   else:
    for r in chosen:
     self.choose(r);remaining.remove(r)
     if route=='reveal_chosen' and p==0:self.emit('choose_dialog',player=0,value=0)
     if route=='historic' and p==0:self.emit('choose_dialog',player=0,value=0)
    if not required and len(chosen)<cap and remaining:
     self.done()
     if route=='historic' and p==1 and not chosen:self.done()
   if rest=='bottom':self.bottom(remaining)
   if cid==LAIR and mode=='leading_foil':self.choose(remaining[0],optional=True)
   for r in chosen:self.move(r,'hand')
   if rest=='graveyard':
    for r in remaining:self.move(r,'graveyard')
   else:
    for r in remaining:self.move(r,'library')
    if rest=='random':self.unordered[p]=set(range(len(self.zones[p]['library'])-len(remaining),len(self.zones[p]['library'])))
   if route=='value' and chosen:self.life[p]+=int(self.oracle[self.cards[chosen[0]][0]]['cmc'])
  self.resolve();self.move('source','graveyard')
 def perform(self):
  if self.cid in PILOT_IDS:return super().perform()
  p=self.actor;fee=list(cost_from_oracle(self.oracle[self.name]))
  if self.mode=='short_mana':
   fee[next(i for i,n in enumerate(fee) if n)]-=1;self.mana(p,fee,True);self.emit('refresh');self.emit('cast','source',value=0);self.emit('assert_unused_choices',value=0);self.mana(p,fee);self.mana(p,write=True);return
  targeted=self.cid in (APPETITE,TERRORS,PRY,VERDICT,MONOMANIA,MIASMA,TRAPS,SNARE,LOBOTOMY,CREATIVITY)
  self.cast(target=self.target if targeted else None)
  if self.mode=='countered':
   self.emit('announce_spell','source');self.cast('reply',response=True);self.emit('resolve_response');self.emit('assert_unused_choices',value=0);self.move('reply','graveyard');self.move('source','graveyard');return
  if self.cid in LIBRARY_SHAPES:self.library_effect()
  elif self.cid in (THIRST,MEDITATION,CREATIVITY,SYPHON):self.draw_discard()
  else:self.hand_effect()
 def play(self):
  super().play()
  if self.cid not in PILOT_IDS and self.mode=='off_turn':
   assert self.oracle[self.name]['type_line'].startswith('Instant');s=list(self.steps[0]);assert s[0]=='turn';s[4]=self.foe;self.steps[0]=tuple(s)

Scene=ExpandedScene
_pilot_shapes=shaped_steps
def shaped_steps(raw):
 for row,d in zip(raw,_pilot_shapes(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op=='choose_card_name':d=dict(op=op,player=p,value=v)
  yield d
