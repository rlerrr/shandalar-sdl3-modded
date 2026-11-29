"""Whole-Oracle paid reveal-until effects; quantities and zones are independent."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import json
from recipes import cost_from_oracle
from hand_and_library_choice_spells_recipes import _CalibratedScene as Board,exact,shaped_steps as base_shapes
FAMILY='library_reveal_until_effects';LABEL='LibraryRevealUntilEffectsRecipe';SEED=9016
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json');ZONE=dict(hand=0,battlefield=1,library=2,graveyard=3,exile=4);ZERO=(0,)*6
EXPLOSION,MUTATION,TRAWL,DRUID,GRIND,CONSULT,JALIRA,DISSECTOR=6134,8775,9133,3379,13009,1898,14121,6981
MODES={EXPLOSION:('mv_two','mv_zero','mv_five','first_match','creature','own_creature','planeswalker','lethal','target_lost','empty_library','short_mana','countered'),MUTATION:('mv_two','mv_zero','mv_five','first_match','own_creature','cleanup','lethal','target_lost','empty_library','short_mana','countered'),TRAWL:('three','top_three','short_two','one','empty_library','ordered','short_mana','countered'),DRUID:('scan','first_match','nonbasic_foil','empty_library','fresh','tapped','short_fee','short_mana','countered'),GRIND:('x_one','x_two','x_three','x_zero','short_library','empty_library','short_mana','countered'),CONSULT:('match','at_seven','prefix_copy','no_match','short_mana','countered'),JALIRA:('scan','first_match','legendary_foil','no_match','fresh','tapped','self_only','short_fee','short_mana','countered'),DISSECTOR:('artifact_first','artifact_at_limit','artifact_beyond','no_artifact','artifact_creature','owner_hand','limited_budget','tapped','zero_budget_availability','empty_library','short_mana','countered')}
GAPS={cid:['Whole pinned Oracle and native registry, real paid source and costs/targets/entry, literal library predicate/count/cutoff/destinations. No revealed-count, mana-value, history, stat or callback setters. Explicit deterministic operation order and snapshot replay.','Logical hands exclude pending original/helper spells. Source-qualified actual reveal notices use the native chooser order. No invented typed selection mask, unconsumed-plan known or optional AI strategy signature.','Finite safe library/life worlds; no terminal result-1, multiplayer count or hidden-information/visual knowledge claim.'] for cid in MODES}
GAPS[EXPLOSION]+=['First nonland mana value determines any-target damage, independently from total revealed count. All revealed cards go to chosen bottom order. Empty library is supported; all-land no-match direct display count+1/sentinel branch remains an explicit original draft pending a supported clean receipt.']
GAPS[MUTATION]+=['Any creature gets +MV/-MV until actual cleanup; lethal toughness is a real grave move. Empty library is supported. All-land sentinel display and a response to a pending Activation are not claimed by this spell fixture.']
GAPS[TRAWL]+=['Exactly three nonlands when available, including fewer-match and empty library boundaries without drawing. Human explicit distinct bottom order is separate; arbitrary AI order is not a rule obligation, so other bottom foils are homogeneous.']
GAPS[DRUID]+=['Actual G and tap; fresh/tapped negatives and real ready source. Basic land is distinguished from nonbasic land; land moves to hand, skipped prefix to own grave. No-basic nonempty scan uses a native count+1 sentinel display and remains an explicit unsupported original draft.']
GAPS[GRIND]+=['Untargeted each-opponent effect; actual X plus UB, X cannot be0, land match count differs from total revealed cards. Milling an empty/entire finite library does not itself lose the game and no later draw is invoked.']
GAPS[CONSULT]+=['Human0 registered CARD_NAME only for deliberate match/miss. Native actor1 uses an unoffered random-name strategy, so its named outcome is not assumed; both seats retain actual source counter/fee controls.','Oracle chooses the name before exiling six. Native polls it afterward; ordinary resolve is atomic to state assertions. Correct physical prefix/scan destinations are observed, but name-before-exile information timing remains an explicit observer draft.']
GAPS[JALIRA]+=['Actual2U, tap and sacrifice another creature; only nonlegendary creature enters, with independent live identity/P/T. Rejected prefix random-bottom order is a multiset; snapshot replay does not prescribe an arbitrary permutation.','Additional response to a pending Activation is not supported by current cast_response. Original target/hand-change response drafts remain separate, with no fake callback or source owner marker.']
GAPS[DISSECTOR]+=['Actual paid X/tap and opponent-only library, first artifact or X total cards. Artifact entry and source conditional sacrifice are independent. Real Boomerang returns the actual foreign-owned card to its original owner, not the current controller.','Legal X0 no-reveal effect is an explicit conditional-information-ACK gap: native limit0 still scans/emits notices; choose_optional_zone rejects info-only requests with zone_must_select<0. No guessed or duplicate notice inputs and no protocol known. Zero-budget availability query is independent and does not substitute for that unexecuted X0 effect.']
@lru_cache(maxsize=1)
def pins():return json.loads(PROFILE.read_bytes())
def mode_seats(cid):
 for mode in MODES[cid]:
  for p in ((0,) if mode=='ordered' or cid==CONSULT and mode not in ('short_mana','countered') else (0,1)):yield mode,p
def variants(s):return [f'{m}_{p}' for m,p in mode_seats(s['csvid'])]
def classify(record,cid):
 pin=pins()['sources'].get(record.get('name'))
 if cid not in MODES or not pin or pin['registry']['csvid']!=cid or not exact(pin['oracle'],record) or record.get('layout')!='normal':raise ValueError('whole pinned reveal-until record required')
 return dict(csvid=cid,mana_cost=record['mana_cost'])
def spec(d,r):
 pin=pins()['sources'].get(r.get('name'))
 if not pin:raise ValueError('whole reveal-until source required')
 s=classify(r,pin['registry']['csvid']);v=d.get('variants')
 if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact reveal-until declaration required')
 if type(v)is not list or not v or len(v)!=len(set(v)) or any(type(x)is not str for x in v) or set(v)-set(variants(s)):raise ValueError('distinct supported variants required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for n,p in pins()[group].items():
   if not exact(oracle.get(n),p['oracle']) or not exact(rows.get(n),p['registry']) or p['registry']['kind']!='card':raise ValueError('changed complete reveal-until identity: '+n)
class Scene(Board):
 def __init__(self,*a,**kw):self.tapped=False;self.temporary={};self.damage={};self.unordered=[set(),set()];self.loyalty=3;self.owners={};self.scan_receipts=[];super().__init__(*a,**kw);self.owners={r:p for r,(_,p,z) in self.cards.items()}
 def configure(self):
  p,cid,m=self.actor,self.cid,self.mode;self.target=self.foe;self.x=1 if m=='x_one' else 3 if m in ('x_three','short_library') else 0 if m=='x_zero' else 2 if cid==GRIND or m=='limited_budget' else 3
  own=['Forest','Forest','Grizzly Bears','Mountain','Island','Plains','Swamp','Forest','Island','Mountain','Plains','Swamp'];other=['Divination','Forest','Spellbook','Mountain','Grizzly Bears','Swamp','Air Elemental','Island','Fervor','Forest','Plains','Mountain']
  if cid in (EXPLOSION,MUTATION):
   nonland='Spellbook' if m=='mv_zero' else 'Air Elemental' if m in ('mv_five','lethal') else 'Grizzly Bears';own=([nonland] if m=='first_match' else ['Forest','Island',nonland])+['Mountain','Plains','Swamp','Forest','Island','Mountain']
   if cid==MUTATION or m in ('creature','own_creature','target_lost','lethal'):self.add('mark','Colossal Dreadmaw' if m=='mv_five' else 'Rumbling Baloth',p if m=='own_creature' else self.foe,'battlefield')
   if cid==EXPLOSION and m=='planeswalker':self.add('walker','Jace Beleren',self.foe,'battlefield')
   if m=='target_lost':self.add('response','Unsummon',self.foe,'hand')
  elif cid==TRAWL:
   own=['Grizzly Bears','Spellbook','Air Elemental','Mountain','Island'] if m=='top_three' else ['Forest','Grizzly Bears','Island','Spellbook','Air Elemental','Mountain','Plains'] if m=='ordered' else ['Forest','Grizzly Bears','Forest','Spellbook','Air Elemental','Mountain','Plains']
   if m=='short_two':own=['Forest','Grizzly Bears','Spellbook']
   if m=='one':own=['Spellbook']
  elif cid==DRUID:own=['Forest','Mountain','Grizzly Bears'] if m=='first_match' else ['Darksteel Citadel','Divination','Forest','Grizzly Bears','Mountain','Island'] if m=='nonbasic_foil' else ['Divination','Spellbook','Forest','Grizzly Bears','Mountain','Island']
  elif cid==GRIND:
   other=['Grizzly Bears','Forest','Divination','Island','Spellbook','Mountain','Air Elemental','Swamp','Fervor','Forest']
   if m=='short_library':other=['Grizzly Bears','Divination','Forest','Spellbook']
  elif cid==CONSULT:
   own=['Forest','Island','Mountain','Plains','Swamp','Forest']+(['Grizzly Bears','Island','Mountain'] if m=='at_seven' else ['Spellbook','Island','Grizzly Bears','Mountain','Plains'])
   if m=='prefix_copy':own[2]='Grizzly Bears'
   if m=='no_match':own=['Forest','Island','Mountain','Plains','Swamp','Forest','Spellbook','Island','Mountain']
  elif cid==JALIRA:
   own=['Grizzly Bears','Forest','Island','Mountain'] if m=='first_match' else ['Isamaru, Hound of Konda','Isamaru, Hound of Konda','Grizzly Bears','Forest','Island','Mountain'] if m=='legendary_foil' else ['Forest','Forest','Grizzly Bears','Island','Mountain','Plains']
   if m=='no_match':own=['Forest']*8
   if m!='self_only':self.add('fodder','Hill Giant',p,'battlefield')
  elif cid==DISSECTOR:
   other=['Spellbook','Forest','Island','Mountain','Plains'] if m=='artifact_first' else ['Forest','Divination','Mountain','Spellbook','Island','Plains'] if m in ('artifact_beyond','limited_budget') else ['Forest','Divination','Mountain','Island','Plains'] if m in ('no_artifact','tapped') else ['Forest','Divination','Ornithopter','Island','Plains'] if m=='artifact_creature' else ['Forest','Divination','Spellbook','Island','Plains']
   if m=='owner_hand':self.add('bounce','Boomerang',p,'hand')
  if m=='empty_library':
   if cid in (GRIND,DISSECTOR):other=[]
   else:own=[]
  self.deck(p,own);self.deck(self.foe,other)
  for q in (0,1):self.hand(q,['Forest'],prefix='protected');self.add('old_grave'+str(q),'Hill Giant',q,'graveyard');self.add('old_exile'+str(q),'Lightning Bolt',q,'exile')
  if m=='countered':self.add('reply','Counterspell',self.foe,'hand')
 def transfer(self,r,z,p=None):
  n,oldp,oldz=self.cards[r];p=oldp if p is None else p
  if oldz in ZONE:self.zones[oldp][oldz].remove(r)
  if z in ZONE:self.zones[p][z].append(r)
  self.cards[r]=(n,p,z)
 def alive(self,r):return r in self.cards and self.cards[r][2]=='battlefield'
 def pt(self,r):
  o=self.oracle[self.cards[r][0]];a,b=int(o['power']),int(o['toughness']);v=self.temporary.get(r,0);return [a+v,b-v] if r=='mark' and self.cid==MUTATION else [a,b]
 def stats(self,require=False):
  for r,(n,p,z) in self.cards.items():
   if z=='battlefield' and 'Creature' in self.oracle[n]['type_line']:
    for prop,v in zip(('power','toughness'),self.pt(r)):self.emit('require_card' if require else 'assert_card',r,prop=prop,value=v)
    self.emit('assert_card',r,prop='damage',value=self.damage.get(r,0))
  if self.alive('source'):self.emit('assert_card','source',prop='tapped',value=int(self.tapped))
  if self.alive('walker'):self.emit('assert_counter','walker',prop='loyalty',value=self.loyalty)
 def receipt(self):
  self.emit('assert_stack',value=0);names=sorted({n for n,_,_ in self.cards.values()})
  for p in (0,1):
   self.mana(p);self.emit('assert_life',player=p,value=self.life[p]);self.emit('assert_shuffle_count',player=p,value=0)
   for z,refs in self.zones[p].items():
    counts=Counter(self.cards[r][0] for r in refs);self.emit('assert_zone',player=p,zone=z,value=len(refs))
    for n in names:self.emit('assert_zone_multiplicity',player=p,zone=z,index=self.rows[n]['csvid'],value=counts[n])
    if z=='library':
     for i,r in enumerate(refs):
      if i not in self.unordered[p]:self.emit('assert_zone_card',player=p,zone=z,index=i,value=self.id(r))
  self.stats()
 def cast(self,ref='source',target=None,response=False,denied=False,reject_zero=False):
  n,p,_=self.cards[ref];record=self.oracle[n];fee=list(cost_from_oracle(dict(record,mana_cost=record['mana_cost'].replace('{X}',''))));variable=ref=='source' and self.cid==GRIND
  if variable:fee[0]+=self.x
  if denied:fee[next((i for i,v in enumerate(fee) if i and v),0)]-=1
  self.mana(p,fee,True);self.emit('refresh')
  if not response and not denied and not reject_zero and not any(t in self.oracle[n]['type_line'] for t in ('Creature','Artifact')):self.emit('require_can_cast',ref,value=1)
  if not denied and variable:self.emit('choose_x',player=p,value=self.x)
  if not denied and target is not None:self.emit('choose_player' if isinstance(target,int) else 'choose_target','' if isinstance(target,int) else target,player=p,value=target if isinstance(target,int) else 0)
  self.emit('cast_response' if response else 'cast',ref,value=int(not denied and not reject_zero));self.emit('assert_unused_choices',value=0)
  if denied or reject_zero:self.mana(p,fee);self.emit('assert_zone_multiplicity',player=p,zone='hand',index=self.id(ref),value=1);self.mana(p,write=True);return
  self.move(ref,'stack');self.emit('require_card',ref,prop='in_hand',value=0);self.mana(p);self.emit('assert_stack',value=2 if response else 1)
 def settle(self,ref,destination='graveyard'):
  self.resolve();self.move(ref,destination);self.emit('refresh')
 def source(self):
  target=None
  if self.cid==EXPLOSION:target='walker' if self.mode=='planeswalker' else 'mark' if 'mark' in self.cards else self.foe
  elif self.cid==MUTATION:target='mark'
  self.cast(target=target,denied=self.mode=='short_mana',reject_zero=self.cid==GRIND and self.mode=='x_zero')
  if self.mode=='short_mana' or self.cid==GRIND and self.mode=='x_zero':return False
  if self.mode=='countered':self.emit('announce_spell','source');self.cast('reply',response=True);self.emit('resolve_response');self.emit('assert_unused_choices',value=0);self.move('reply','graveyard');self.move('source','graveyard');return False
  if self.cid in (DRUID,JALIRA,DISSECTOR):self.settle('source','battlefield');self.stats(require=True)
  return True
 def mature(self):
  for q in (self.foe,self.actor):self.emit('advance_turn');self.emit('untap_step',player=q)
  self.emit('turn',player=self.actor);self.emit('refresh')
  if self.cid in (DRUID,JALIRA):self.emit('require_card','source',prop='sick',value=0)
 def notice(self,players):
  for p in players:self.done(p)
 def scan(self,p,predicate,quantity=1,cap=None):
  revealed=[];matches=[]
  if quantity and cap!=0:
   for r in list(self.zones[p]['library']):
    revealed.append(r)
    if predicate(self.oracle[self.cards[r][0]]):matches.append(r)
    if len(matches)>=quantity or cap is not None and len(revealed)>=cap:break
  self.scan_receipts.append(dict(player=p,revealed=list(revealed),matched=list(matches),quantity=quantity,cap=cap));return revealed,matches
 def is_land(self,o):return 'Land' in o['type_line']
 def bottom(self,p,refs,random=False,rearrange=False):
  refs=list(refs)
  if random:
   for r in refs:self.move(r,'library')
   self.unordered[p]=set(range(len(self.zones[p]['library'])-len(refs),len(self.zones[p]['library']))) if len(refs)>1 else set();return
  order=list(reversed(refs)) if self.mode=='ordered' else list(refs)
  if rearrange:
   if len(refs)==1:self.done(p)
   else:
    for r in order[:-1]:self.choose(r,player=p)
  else:
   for r in order[:-1]:self.choose(r,player=p)
  for r in order:self.move(r,'library')
 def reveal_spell(self):
  cid,p,m=self.cid,self.actor,self.mode
  if m=='target_lost':self.emit('announce_spell','source');self.cast('response',target='mark',response=True);self.emit('resolve_response');self.emit('assert_unused_choices',value=0);self.move('mark','hand');self.move('response','graveyard');self.move('source','graveyard');return
  if cid in (EXPLOSION,MUTATION):
   rev,hit=self.scan(p,lambda o:not self.is_land(o))
   if rev:
    self.notice((p,self.foe) if cid==EXPLOSION else (0,));self.bottom(p,rev)
   mv=int(self.oracle[self.cards[hit[0]][0]]['cmc']) if hit else 0
   self.settle('source')
   if cid==MUTATION:
    self.temporary['mark']=mv
    if self.pt('mark')[1]<=0:self.move('mark','graveyard')
   elif 'mark' in self.cards:
    self.damage['mark']=mv
    if mv>=self.pt('mark')[1]:self.move('mark','graveyard')
   elif 'walker' in self.cards:self.loyalty-=mv
   else:self.life[self.foe]-=mv
   self.emit('refresh')
   if m=='cleanup':self.receipt();self.emit('cleanup');self.temporary.clear();self.damage.clear();self.emit('refresh')
  elif cid==TRAWL:
   rev,hit=self.scan(p,lambda o:not self.is_land(o),3);self.notice((p,self.foe))
   for r in hit:self.move(r,'hand')
   self.bottom(p,[r for r in rev if r not in hit],rearrange=True);self.settle('source')
  elif cid==GRIND:
   rev,hit=self.scan(self.foe,self.is_land,self.x)
   if rev:self.notice((p,self.foe))
   for r in rev:self.move(r,'graveyard')
   self.settle('source')
  else:
   self.emit('choose_card_name',player=0,value=self.rows['Grizzly Bears']['csvid']);prefix=list(self.zones[p]['library'])[:6]
   for r in prefix:self.move(r,'exile')
   rev,hit=self.scan(p,lambda o:o['name']=='Grizzly Bears')
   if rev:self.notice((p,self.foe))
   for r in rev:self.move(r,'hand' if r in hit else 'exile')
   self.settle('source')
 def activation(self):
  p,cid,m=self.actor,self.cid,self.mode
  if cid in (DRUID,JALIRA) and m!='fresh':self.mature()
  fee=[0,0,0,1,0,0] if cid==DRUID else [2,0,1,0,0,0] if cid==JALIRA else [self.x,0,0,0,0,0]
  if m=='short_fee':fee[0 if cid==JALIRA else 3]-=1
  if m=='zero_budget_availability':self.emit('refresh');self.emit('require_can_activate','source',value=1);return
  denied=m in ('fresh','short_fee','self_only');self.mana(p,fee,True);self.emit('refresh');self.emit('require_can_activate','source',value=int(not denied))
  if not denied:
   if cid==DISSECTOR:self.emit('choose_x',player=p,value=self.x) # Native GAA opponent-only targeting has no chooser.
   if cid==JALIRA and p==0:self.emit('choose_target','fodder',player=p) # Native AI auto-selects the sole legal other creature.
  self.emit('activate','source',value=int(not denied));self.emit('assert_unused_choices',value=0)
  if denied:self.mana(p,fee);self.mana(p,write=True);return
  self.tapped=True
  if cid==JALIRA:self.move('fodder','graveyard');self.emit('require_card','fodder',prop='in_play',value=0)
  self.mana(p);self.emit('assert_card','source',prop='tapped',value=1);self.emit('assert_stack',value=1)
  owner=self.foe if cid==DISSECTOR else p
  predicate=(lambda o:'Basic' in o['type_line'] and self.is_land(o)) if cid==DRUID else (lambda o:'Creature' in o['type_line'] and 'Legendary' not in o['type_line']) if cid==JALIRA else (lambda o:'Artifact' in o['type_line'])
  rev,hit=self.scan(owner,predicate,cap=self.x if cid==DISSECTOR else None)
  if cid==DRUID:
   if len(rev)>1:self.notice((0,))
  elif rev:self.notice((p,self.foe))
  if cid==DRUID:
   for r in rev:self.move(r,'hand' if r in hit else 'graveyard')
  elif cid==JALIRA:
   for r in hit:self.transfer(r,'battlefield',p)
   self.bottom(p,[r for r in rev if r not in hit],random=True)
  else:
   for r in rev:self.transfer(r,'battlefield',p) if r in hit else self.move(r,'graveyard')
   if hit:self.move('source','graveyard')
  self.resolve();self.emit('refresh')
  if self.alive('source'):self.emit('require_card','source',prop='in_play',value=1)
  for r in hit:
   if cid in (JALIRA,DISSECTOR):
    self.emit('assert_zone_multiplicity',player=p,zone='battlefield',index=self.id(r),value=1)
    if cid==DISSECTOR:self.emit('require_card','source',prop='in_play',value=0)
    self.emit('bind_permanent_copy',r,player=p,index=0,value=self.id(r))
  self.stats(require=True)
  if m=='owner_hand':
   r=hit[0];self.receipt();self.cast('bounce',target=r);self.settle('bounce');self.transfer(r,'hand',self.owners[r]);self.emit('refresh')
  if m=='tapped':self.mana(p,fee,True);self.emit('refresh');self.emit('require_can_activate','source',value=0);self.emit('activate','source',value=0);self.emit('assert_unused_choices',value=0);self.mana(p,fee);self.mana(p,write=True)
 def perform(self):
  if not self.source():return
  if self.cid in (DRUID,JALIRA,DISSECTOR):self.activation()
  else:self.reveal_spell()
def shaped_steps(raw):
 for row,d in zip(raw,base_shapes(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op=='choose_target':d=dict(op=op,ref=ref,player=p)
  elif op in ('require_can_activate','activate'):d=dict(op=op,ref=ref,value=v)
  elif op in ('untap_step','choose_x','choose_card_name'):d=dict(op=op,player=p,**({} if op=='untap_step' else dict(value=v)))
  elif op=='assert_counter':d=dict(op=op,ref=ref,counter_kind=prop,value=v)
  elif op=='bind_permanent_copy':d=dict(op=op,ref=ref,player=p,index=i,value=v)
  yield d
def expand(name,csvid,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows)
 if s['csvid']!=csvid:raise ValueError('changed reveal-until source')
 byid={r['csvid']:n for n,r in rows.items() if r['kind']=='card'};out=[]
 for v in selected:
  mode,p=v.rsplit('_',1);b=Scene(rows[name],int(p),mode,rows,oracle);b.play();setup=[]
  for ref,owner,z,cid,state in b.setup:
   q=dict(ref=ref,player=owner,zone=tuple(ZONE)[z],name=byid[cid])
   if state:q['state']=['tapped']
   setup.append(q)
  out.append(dict(name=f'{LABEL}_{csvid}_{v}',card=name,fixture='empty_main',seed=SEED,setup=setup,steps=list(shaped_steps(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[csvid])))
 return out

# Additive follower composition. Pilot dispatch, declarations and gap strings stay exact.
PILOT_IDS=frozenset(MODES)
RIPTIDE,STAFF,SPOILS,TUNNEL,FUNERAL,EXPLOSIVE,EVIDENCE,ABERRATION,INFORMER,LEAP=6241,6761,6793,7992,10317,10926,12703,12911,13088,15123
MODES.update({RIPTIDE:('bear_scan',),STAFF:('foreign_target',),SPOILS:('match',),TUNNEL:('found',),FUNERAL:('four_lands',),EXPLOSIVE:('mv_two',),EVIDENCE:('indestructible',),ABERRATION:('cast_twice',),INFORMER:('self_sacrifice',),LEAP:('scan',)})
GAPS.update({cid:['Whole pinned Oracle/registry and substantive callback; independent library predicate/cutoff/count/MV/matching/rejected destinations and complete printed rider. Actual paid actions and live bindings only; no fake reveal/history/counter/stat/callback.','Source-qualified actual notices and legal choices; explicit ordered serialization and snapshot replay. No unused-choice, invalid selector or legal AI strategy signature. Bounded life/decks; no terminal result-1 or invented random permutation.'] for cid in (RIPTIDE,STAFF,SPOILS,TUNNEL,FUNERAL,EXPLOSIVE,EVIDENCE,ABERRATION,INFORMER,LEAP)})
GAPS[RIPTIDE]+=['Actual2UU and self-sacrifice, then human chosen Bear via registered creature card and actual subtype menu; matching creature enters and all other library cards are shuffled, including a zero-rejected-prefix shuffle. AI unoffered arbitrary subtype choice is held, not forced.']
GAPS[STAFF]+=['Real2U tap at sorcery timing; creature goes to its actual owner library, while its old controller supplies the reveal library/entry. A foreign target uses actual Act of Treason and live rebind. Additional response to pending Activation remains held by current Spell-parent response bridge.']
GAPS[SPOILS]+=['Human registered name supplies exact first-match/exile/life-loss outcomes. AI random naming and actual lethal life-loss exits remain explicit original drafts. No fixed AI identity or native returned-count substitution.']
GAPS[TUNNEL]+=['Human name and actual target player; found card stays top, preceding prefix mills, no-match must shuffle. Nonempty no-match count+1/sentinel and empty-library unoffered name need clean conditional-input observation and remain explicit original drafts; no protocol known.']
GAPS[FUNERAL]+=['Opponent-only native automatic target, fourth land cutoff and total revealed-card prefix independent. One real chooser0 information notice. No invented own-player hint or later draw-loss claim.']
GAPS[EXPLOSIVE]+=['Real3RR, any target, first nonland to hand, skipped lands on bottom in chosen order; damage uses that card Oracle mana value, never a physical hand slot or native helper sentinel.']
GAPS[EVIDENCE]+=['Real land target and4B; destroy, then reveal/mill for its controller even if target is indestructible. Direct no-land/empty sentinel display remains an explicit unexecuted original; not a weaker zero-mill substitute.']
GAPS[ABERRATION]+=['Full opponent-grave characteristic P/T and actual own-cast trigger. Opposing spell entering its own grave can grow P/T without a trigger; use independent unchanged library receipts for the opposing-cast foil. Actual activation is not a cast. Duel has one opponent, not multiplayer coverage.']
GAPS[INFORMER]+=['Real1 plus creature sacrifice, including itself without a tap/readiness cost; target any actual player and mill through first land. AI cost selection is scripted only when the native selector is actually offered; unique automatic other-creature choice gets no hint. Activation-parent response gap remains explicit.']
GAPS[LEAP]+=['Real1G enchantment and G plus creature sacrifice; first creature returns to hand and rejected prefix random-bottom order is a multiset. No source animation is claimed without an actual animation action. Additional activation-parent responses remain held.']
_pilot_mode_seats=mode_seats
def mode_seats(cid):
 if cid in PILOT_IDS:yield from _pilot_mode_seats(cid);return
 for mode in MODES[cid]:
  for p in ((0,) if cid in (RIPTIDE,SPOILS,TUNNEL) and mode not in ('short_mana','countered') else (0,1)):yield mode,p
_PilotScene=Scene
class ExpandedScene(_PilotScene):
 def __init__(self,*a,**kw):self.shuffles=[0,0];super().__init__(*a,**kw)
 def replace_deck(self,p,names):
  for r in list(self.zones[p]['library']):
   self.cards.pop(r);self.setup[:]=[s for s in self.setup if s[0]!=r]
  self.zones[p]['library'].clear();self.deck(p,names)
 def configure(self):
  if self.cid in PILOT_IDS:return super().configure()
  cid=self.cid
  if cid==EXPLOSIVE:self.cid=EXPLOSION;super().configure();self.cid=cid;return
  super().configure();p,m=self.actor,self.mode
  if cid==RIPTIDE:self.replace_deck(p,['Forest','Hill Giant','Grizzly Bears','Island','Spellbook','Mountain']);self.named='Grizzly Bears'
  elif cid==STAFF:
   self.add('mark','Rumbling Baloth',self.foe if m!='own_target' else p,'battlefield')
   if m=='foreign_target':self.add('borrow','Act of Treason',p,'hand')
   if m=='stack_denied':self.add('pending','Divination',p,'hand')
  elif cid==SPOILS:self.replace_deck(p,['Forest','Island','Grizzly Bears','Mountain','Plains']);self.named='Grizzly Bears'
  elif cid==TUNNEL:
   self.target=p if m=='own_target' else self.foe;self.replace_deck(self.target,['Forest','Island','Grizzly Bears','Mountain','Plains']);self.named='Grizzly Bears'
  elif cid==FUNERAL:self.replace_deck(self.foe,['Divination','Forest','Spellbook','Mountain','Grizzly Bears','Swamp','Air Elemental','Island','Fervor','Plains'])
  elif cid==EVIDENCE:self.add('land','Darksteel Citadel' if m=='indestructible' else 'Forest',self.foe,'battlefield')
  elif cid==ABERRATION:
   self.add('driver','Spellbook',p,'hand');self.add('driver2','Spellbook',p,'hand')
  elif cid==INFORMER:
   if m!='self_sacrifice':self.add('fodder','Hill Giant',p,'battlefield')
   self.target=p if m=='own_target' else self.foe
  elif cid==LEAP:self.add('fodder','Hill Giant',p,'battlefield')
 def pt(self,r):
  if self.cid==ABERRATION and r=='source':n=len(self.zones[self.foe]['graveyard']);return [n,n]
  return super().pt(r)
 def cast(self,ref='source',target=None,response=False,denied=False,reject_zero=False):
  if self.cid==ABERRATION and ref in ('driver','driver2'):
   p=self.cards[ref][1];assert self.oracle[self.cards[ref][0]]['mana_cost']=='{0}';self.mana(p,write=True);self.emit('refresh');self.emit('cast',ref,value=1);self.emit('assert_unused_choices',value=0);self.move(ref,'stack');self.emit('require_card',ref,prop='in_hand',value=0);self.mana(p);self.emit('assert_stack',value=1);return
  return super().cast(ref,target,response,denied,reject_zero)
 def receipt(self):
  if self.cid in PILOT_IDS:return super().receipt()
  self.emit('assert_stack',value=0);names=sorted({n for n,_,_ in self.cards.values()})
  for p in (0,1):
   self.mana(p);self.emit('assert_life',player=p,value=self.life[p]);self.emit('assert_shuffle_count',player=p,value=self.shuffles[p])
   for z,refs in self.zones[p].items():
    counts=Counter(self.cards[r][0] for r in refs);self.emit('assert_zone',player=p,zone=z,value=len(refs))
    for n in names:self.emit('assert_zone_multiplicity',player=p,zone=z,index=self.rows[n]['csvid'],value=counts[n])
    if z=='library':
     for i,r in enumerate(refs):
      if i not in self.unordered[p]:self.emit('assert_zone_card',player=p,zone=z,index=i,value=self.id(r))
  self.stats()
 def source(self):
  if self.cid in PILOT_IDS:return super().source()
  target=('walker' if self.mode=='planeswalker' else 'mark' if 'mark' in self.cards else self.foe) if self.cid==EXPLOSIVE else self.target if self.cid==TUNNEL else 'land' if self.cid==EVIDENCE else None
  self.cast(target=target,denied=self.mode=='short_mana')
  if self.mode=='short_mana':return False
  if self.mode=='countered':self.emit('announce_spell','source');self.cast('reply',response=True);self.emit('resolve_response');self.emit('assert_unused_choices',value=0);self.move('reply','graveyard');self.move('source','graveyard');return False
  if not any(t in self.oracle[self.name]['type_line'] for t in ('Instant','Sorcery')):
   self.settle('source','battlefield')
   if self.cid==ABERRATION and not self.zones[self.foe]['graveyard']:self.move('source','graveyard');self.emit('require_card','source',prop='in_play',value=0);return False
   self.stats(require=True)
  return True
 def binding(self,r,p):self.emit('bind_permanent_copy',r,player=p,index=0,value=self.id(r))
 def mill_scan(self,p,quantity=1):
  rev,hit=self.scan(p,self.is_land,quantity)
  for r in rev:self.move(r,'graveyard')
  return rev,hit
 def follower_spell(self):
  p,cid=self.actor,self.cid
  if cid==EXPLOSIVE:
   rev,hit=self.scan(p,lambda o:not self.is_land(o))
   if rev:self.notice((p,self.foe))
   for r in hit:self.move(r,'hand')
   self.bottom(p,[r for r in rev if r not in hit]);mv=int(self.oracle[self.cards[hit[0]][0]]['cmc']) if hit else 0;self.settle('source')
   if 'mark' in self.cards:
    self.damage['mark']=mv
    if mv>=self.pt('mark')[1]:self.move('mark','graveyard')
   elif 'walker' in self.cards:self.loyalty-=mv
   else:self.life[self.foe]-=mv
  elif cid==FUNERAL:
   self.mill_scan(self.foe,4);self.notice((0,));self.settle('source')
  elif cid==EVIDENCE:
   if 'Indestructible' not in self.oracle[self.cards['land'][0]]['keywords']:self.transfer('land','graveyard',self.owners['land'])
   self.mill_scan(self.foe);self.notice((0,1));self.settle('source')
  else:
   self.emit('choose_card_name',player=0,value=self.rows[self.named]['csvid']);owner=p if cid==SPOILS else self.target;rev,hit=self.scan(owner,lambda o:o['name']==self.named)
   if rev:self.notice((p,self.foe))
   for r in rev:
    if r in hit:
     if cid==SPOILS:self.move(r,'hand')
    else:self.move(r,'exile' if cid==SPOILS else 'graveyard')
   if cid==SPOILS:self.life[p]-=len(rev)-len(hit)
   elif not hit:self.shuffles[owner]+=1;self.unordered[owner]=set(range(len(self.zones[owner]['library'])))
   self.settle('source')
 def follower_activation(self):
  p,cid=self.actor,self.cid
  if cid==STAFF and self.mode=='foreign_target':self.cast('borrow',target='mark');self.settle('borrow');self.transfer('mark','battlefield',p);self.binding('mark',p)
  fee=[2,0,2,0,0,0] if cid==RIPTIDE else [2,0,1,0,0,0] if cid==STAFF else [1,0,0,0,0,0] if cid==INFORMER else [0,0,0,1,0,0]
  self.mana(p,fee,True);self.emit('refresh');self.emit('require_can_activate','source',value=1)
  if cid==STAFF:self.emit('choose_target','mark',player=p)
  elif cid in (INFORMER,LEAP):
   if p==0:self.emit('choose_target','source' if self.mode=='self_sacrifice' else 'fodder',player=p)
   if cid==INFORMER:self.emit('choose_player',player=p,value=self.target)
  self.emit('activate','source',value=1);self.emit('assert_unused_choices',value=0);self.mana(p);self.emit('assert_stack',value=1)
  self.tapped=cid==STAFF
  if cid==RIPTIDE or cid==INFORMER and self.mode=='self_sacrifice':self.move('source','graveyard');self.emit('require_card','source',prop='in_play',value=0)
  elif cid in (INFORMER,LEAP):self.move('fodder','graveyard');self.emit('require_card','fodder',prop='in_play',value=0)
  if cid==STAFF:
   controller=self.cards['mark'][1];self.transfer('mark','library',self.owners['mark']);rev,hit=self.scan(controller,lambda o:'Creature' in o['type_line'])
   if rev:self.notice((p,self.foe))
   for r in hit:self.transfer(r,'battlefield',controller)
   self.bottom(controller,[r for r in rev if r not in hit]);new_controller=controller
  elif cid==RIPTIDE:
   self.emit('choose_dialog',player=0,value=1);self.emit('choose_card_name',player=0,value=self.rows['Grizzly Bears']['csvid']);self.emit('choose_dialog',player=0,value=0)
   rev,hit=self.scan(p,lambda o:'Creature' in o['type_line'] and 'Bear' in o['type_line'])
   if rev:self.notice((p,self.foe))
   for r in hit:self.transfer(r,'battlefield',p)
   self.shuffles[p]+=1;self.unordered[p]=set(range(len(self.zones[p]['library'])));new_controller=p
  elif cid==INFORMER:
   rev,hit=self.mill_scan(self.target)
   if rev:self.notice((p,self.foe))
  else:
   rev,hit=self.scan(p,lambda o:'Creature' in o['type_line'])
   if rev:self.notice((0,))
   for r in hit:self.move(r,'hand')
   self.bottom(p,[r for r in rev if r not in hit],random=True)
  self.resolve();self.emit('refresh')
  if self.alive('source'):self.emit('require_card','source',prop='in_play',value=1)
  if cid in (RIPTIDE,STAFF):
   for r in hit:self.binding(r,new_controller)
  self.stats(require=True)
 def aberration(self):
  for ref in ('driver','driver2'):
   self.cast(ref);rev,hit=self.mill_scan(self.foe)
   if rev:self.notice((self.actor,self.foe))
   self.emit('announce_spell',ref);self.settle(ref,'battlefield');self.stats(require=True)
 def perform(self):
  if self.cid in PILOT_IDS:return super().perform()
  if not self.source():return
  if self.cid in (RIPTIDE,STAFF,INFORMER,LEAP):self.follower_activation()
  elif self.cid==ABERRATION:self.aberration()
  else:self.follower_spell()
Scene=ExpandedScene

# Full follow-on matrix is additive to the immutable 157-case control authority.
MODES.update({
 RIPTIDE:('bear_scan','bear_first','bear_only','no_match','empty_library','short_fee','short_mana','countered'),
 STAFF:('foreign_target','opponent_target','own_target','first_match','empty_controller','short_fee','tapped','off_turn','short_mana','countered'),
 SPOILS:('match','first_match','last_match','no_match','short_mana','countered'),
 TUNNEL:('found','first_match','last_match','own_target','short_mana','countered'),
 FUNERAL:('four_lands','first_four','short_library','empty_library','short_mana','countered'),
 EXPLOSIVE:('mv_two','mv_zero','mv_five','first_match','creature','own_creature','planeswalker','lethal','target_lost','empty_library','short_mana','countered'),
 EVIDENCE:('indestructible','destroy','own_land','first_land','target_lost','short_mana','countered'),
 ABERRATION:('cast_twice','cast_once','opposing_cast','activation_foil','zero_grave','short_mana','countered'),
 INFORMER:('self_sacrifice','other_sacrifice','own_target','first_land','short_library','empty_library','short_fee','short_mana','countered'),
 LEAP:('scan','first_match','no_creature','empty_library','no_creature_cost','short_fee','short_mana','countered')})
_ControlScene=Scene
def mode_seats(cid):
 if cid in PILOT_IDS:yield from _pilot_mode_seats(cid);return
 for mode in MODES[cid]:
  human_only=cid in (RIPTIDE,SPOILS,TUNNEL) and mode not in ('short_fee','short_mana','countered') or cid==INFORMER and mode not in ('self_sacrifice','short_fee','short_mana','countered')
  for p in ((0,) if human_only else (0,1)):yield mode,p
class FullScene(_ControlScene):
 def configure(self):
  super().configure()
  if self.cid in PILOT_IDS:return
  p,cid,m=self.actor,self.cid,self.mode
  if cid==RIPTIDE:
   if m=='bear_first':self.replace_deck(p,['Grizzly Bears','Forest','Island'])
   elif m=='bear_only':self.replace_deck(p,['Grizzly Bears'])
   elif m=='no_match':self.replace_deck(p,['Hill Giant','Forest','Spellbook','Mountain'])
   elif m=='empty_library':self.replace_deck(p,[])
  elif cid==STAFF:
   if m=='first_match':self.replace_deck(self.foe,['Grizzly Bears','Forest','Island'])
   elif m=='empty_controller':self.replace_deck(self.foe,[])
  elif cid in (SPOILS,TUNNEL):
   q=p if cid==SPOILS else self.target
   if m=='first_match':self.replace_deck(q,['Grizzly Bears','Forest','Island'])
   elif m=='last_match':self.replace_deck(q,['Forest','Island','Mountain','Grizzly Bears'])
   elif m=='no_match':self.replace_deck(q,['Forest','Island','Mountain'])
  elif cid==FUNERAL:
   if m=='first_four':self.replace_deck(self.foe,['Forest','Island','Mountain','Plains','Spellbook'])
   elif m=='short_library':self.replace_deck(self.foe,['Spellbook','Forest','Divination'])
   elif m=='empty_library':self.replace_deck(self.foe,[])
  elif cid==EVIDENCE:
   if m=='own_land':self.transfer('land','battlefield',p);self.owners['land']=p;self.setup[:]=[(r,p if r=='land' else q,z,c,s) for r,q,z,c,s in self.setup]
   if m=='first_land':self.replace_deck(self.foe,['Forest','Divination','Island'])
   if m=='target_lost':self.add('response','Boomerang',self.foe,'hand')
  elif cid==ABERRATION:
   if m=='opposing_cast':self.add('opposing','Lightning Bolt',self.foe,'hand')
   elif m=='activation_foil':self.add('mana_foil','Mind Stone',p,'battlefield')
   elif m=='zero_grave':
    r='old_grave'+str(self.foe);self.zones[self.foe]['graveyard'].remove(r);self.cards.pop(r);self.setup[:]=[s for s in self.setup if s[0]!=r]
  elif cid==INFORMER:
   q=self.target
   if m=='first_land':self.replace_deck(q,['Forest','Divination','Island'])
   elif m=='short_library':self.replace_deck(q,['Divination','Spellbook'])
   elif m=='empty_library':self.replace_deck(q,[])
   if m=='short_fee' and p==1:
    r='fodder';self.zones[p]['battlefield'].remove(r);self.cards.pop(r);self.setup[:]=[s for s in self.setup if s[0]!=r]
  elif cid==LEAP:
   if m=='first_match':self.replace_deck(p,['Grizzly Bears','Forest','Island'])
   elif m=='no_creature':self.replace_deck(p,['Forest','Island','Mountain'])
   elif m=='empty_library':self.replace_deck(p,[])
   elif m=='no_creature_cost':
    r='fodder';self.zones[p]['battlefield'].remove(r);self.cards.pop(r);self.setup[:]=[s for s in self.setup if s[0]!=r]
 def follower_spell(self):
  if self.mode=='target_lost' and self.cid in (EXPLOSIVE,EVIDENCE):
   ref='mark' if self.cid==EXPLOSIVE else 'land';self.emit('announce_spell','source');self.cast('response',target=ref,response=True);self.emit('resolve_response');self.emit('assert_unused_choices',value=0);self.transfer(ref,'hand',self.owners[ref]);self.move('response','graveyard');self.move('source','graveyard');return
  if self.cid==EVIDENCE and self.mode=='own_land':
   owner=self.cards['land'][1];self.transfer('land','graveyard',self.owners['land']);self.mill_scan(owner);self.notice((0,1));self.settle('source');return
  super().follower_spell()
 def follower_activation(self):
  cid,p,m=self.cid,self.actor,self.mode
  if m in ('short_fee','no_creature_cost','off_turn'):
   fee=[2,0,2,0,0,0] if cid==RIPTIDE else [2,0,1,0,0,0] if cid==STAFF else [1,0,0,0,0,0] if cid==INFORMER else [0,0,0,1,0,0]
   if m=='short_fee':fee[next((i for i,v in enumerate(fee) if i and v),0)]-=1
   if m=='off_turn':self.emit('turn',player=self.foe)
   self.mana(p,fee,True);self.emit('refresh');self.emit('require_can_activate','source',value=0);self.emit('activate','source',value=0);self.emit('assert_unused_choices',value=0);self.mana(p,fee);self.mana(p,write=True)
   if m=='off_turn':self.emit('turn',player=p)
   return
  super().follower_activation()
  if m=='tapped':
   self.mana(p,[2,0,1,0,0,0],True);self.emit('refresh');self.emit('require_can_activate','source',value=0);self.emit('activate','source',value=0);self.emit('assert_unused_choices',value=0);self.mana(p,[2,0,1,0,0,0]);self.mana(p,write=True)
 def aberration(self):
  p,m=self.actor,self.mode
  if m=='opposing_cast':
   self.cast('opposing',target=p);self.settle('opposing');self.life[p]-=3;self.stats(require=True);return
  if m=='activation_foil':
   self.emit('require_can_activate','mana_foil',value=1);self.emit('activate','mana_foil',value=1);self.emit('assert_unused_choices',value=0);self.mana(p,[1,0,0,0,0,0]);self.emit('assert_card','mana_foil',prop='tapped',value=1);self.emit('assert_stack',value=0);self.mana(p,write=True);return
  if m=='cast_once':
   self.cast('driver');rev,hit=self.mill_scan(self.foe)
   if rev:self.notice((p,self.foe))
   self.emit('announce_spell','driver');self.settle('driver','battlefield');self.stats(require=True);return
  super().aberration()
Scene=FullScene
