"""Paid, whole-Oracle named-zone exile pilots; no inferred hidden finds."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import json
from recipes import cost_from_oracle
from hand_and_library_choice_spells_recipes import _CalibratedScene as Board,exact,shaped_steps as basic_steps
FAMILY='named_zone_exile_spells';LABEL='NamedZoneExileSpellsRecipe';SEED=9011
GOD_ACTIVE_CSV=13455
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json')
ZONE=dict(hand=0,battlefield=1,library=2,graveyard=3,exile=4);ZERO=(0,)*6
CRANIAL,THOUGHT,INFINITE,LOST,EGO,EXTIRPATE,SURGICAL,DEICIDE=7185,10359,15156,16438,19514,8778,11693,13867
NAMED={CRANIAL,THOUGHT,INFINITE,LOST,EGO};GRAVE={EXTIRPATE,SURGICAL}
MODES={
 CRANIAL:('all_zones','own_target','artifact_name','only_hand','only_grave','only_library','no_matches','empty_zones','hexproof_opponent','short_fee','countered'),
 THOUGHT:('all_zones','own_target','artifact_name','only_hand','only_grave','only_library','no_matches','empty_zones','hexproof_opponent','short_fee','countered'),
 INFINITE:('all_zones','artifact_creature','decline_all','only_hand','only_grave','only_library','no_matches','empty_zones','hexproof_opponent','short_fee','countered'),
 LOST:('all_zones','own_target','instant_name','decline_all','only_hand','only_grave','only_library','no_matches','empty_zones','hexproof_opponent','short_fee','countered'),
 EGO:('all_zones','basic_name','cap_four_library','decline_all','only_hand','only_grave','only_library','no_matches','empty_zones','hexproof_opponent','short_fee','countered'),
 EXTIRPATE:('all_zones','own_grave','both_graves','nonbasic_land','only_target','basic_only','no_target','shroud','spell_block','activation_block','mana_allowed','off_turn','short_fee'),
 SURGICAL:('all_zones','own_grave','both_graves','nonbasic_land','pay_life','decline_all','countered','countered_life','basic_only','no_target','shroud','off_turn'),
 DEICIDE:('god','non_god','own_god','god_decline','no_matches','target_lost','no_enchantments','short_fee','countered','off_turn'),
}
GAPS={
 CRANIAL:['Human typed CARD_NAME is real. AI naming gets a homogeneous eligible library, with one actual human informational name notice; AI-only-hand/grave/empty/absent-name cases are held to avoid fallback strategy assumptions. Arcane subtype is pinned; no unrelated splice cards are claimed.'],
 THOUGHT:['Damage is3 per matching card actually revealed in hand, independent of grave/library matches. Native damage occurs after exile; final-zone/life receipts do not claim intra-resolution event order. Human artifact naming is supported; native AI artifact avoidance stays a strategy limitation.'],
 INFINITE:['Real legal creature names include artifact creatures. AI selects from a homogeneous creature name; no invalid-name harness probe or assumed optional search decision.'],
 LOST:['Real nonartifact/nonland name and per-hand-only replacement draw; post-search draw cards are homogeneous Forests, so shuffled identity is not inferred.'],
 EGO:['Safe cap4 scene has empty target hand/grave and five matching library cards. Multi-zone max-reached no-progress loop stays held; no timeout/harness signature is inferred. Human basic naming is legal; AI basic-name avoidance is not a rules baseline.'],
 EXTIRPATE:['Real grave target and selectors are queued before cast, with accounting only after resolution; corrected resolution-time effects consume the same plan. Pending Oracle zones remain unchanged until resolution, even though native source performs exile on cast. Raw legacy active-slot hand receipts include the known live pending original; only that physical count/multiplicity is padded while independent require_card(in_hand=0) and logical zones stay correct. Actual untargeted spell/nonmana activation attempts and real mana ability contrast cover split second without fake flags.'],
 SURGICAL:['Actual choose_number0/1 pays B or2 life through the native phyrexian routine. Both-graves target selection uses its actual player chooser; AI native own-grave restriction retains correct Oracle eligibility. Zero mana alone is not an insufficient-fee control because life payment is lawful.'],
 DEICIDE:['Real enchantment God versus ordinary enchantment and actual target departure. Secondary search uses the exiled permanent controller, not a guessed instance property of a seeded zone index. Stale get_id after exile remains native behavior, not fixture-normalized expectation.'],
}
@lru_cache(maxsize=1)
def pins():return json.loads(PROFILE.read_bytes())
HELD_VARIANTS={(DEICIDE,m,p) for m in ('god','own_god','off_turn') for p in (0,1)}|{(SURGICAL,'own_grave',1)}
MODES[DEICIDE]=MODES[DEICIDE]+('god_decline_high',)
def mode_seats(cid):
 for mode in MODES[cid]:
  for p in (0,1):
   if (cid,mode,p) in HELD_VARIANTS:continue
   if cid in NAMED and p==1 and mode in ('only_hand','only_grave','no_matches','empty_zones','basic_name'):continue
   if cid==THOUGHT and p==1 and mode=='artifact_name':continue
   yield mode,p
def variants(s):return [f'{m}_{p}' for m,p in mode_seats(s['csvid'])]
def classify(record,cid):
 pin=pins()['sources'].get(record.get('name'))
 if cid not in MODES or not pin or pin['registry']['csvid']!=cid or not exact(record,pin['oracle']) or record['layout']!='normal':raise ValueError('whole pinned named-exile source required')
 return dict(csvid=cid,mana_cost=record['mana_cost'])
def spec(d,r):
 pin=pins()['sources'].get(r.get('name'))
 if not pin:raise ValueError('whole pinned named-exile source required')
 s=classify(r,pin['registry']['csvid']);v=d.get('variants')
 if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact named-exile declaration required')
 if type(v)is not list or not v or any(type(x)is not str for x in v) or len(v)!=len(set(v)) or set(v)-set(variants(s)):raise ValueError('explicit distinct reviewed variants required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for n,p in pins()[group].items():
   if not exact(oracle.get(n),p['oracle']) or not exact(rows.get(n),p['registry']) or p['registry']['kind']!='card':raise ValueError('changed full named-exile identity: '+n)
 if len(pins().get('native_representations',{}))!=1:raise ValueError('pinned native God representation required')
 for n,pin in pins()['native_representations'].items():
  if not exact(rows.get(n),pin['registry']) or pin['registry']['handler']!=rows[pin['primary_name']]['handler'] or pin['registry']['csvid']!=rows[pin['primary_name']]['csvid']+1:raise ValueError('changed native God representation')
class Scene(Board):
 def __init__(self,*a,**kw):self.shuffles=[0,0];self.unordered={0:set(),1:set()};super().__init__(*a,**kw)
 def configure(self):
  p,cid,m=self.actor,self.cid,self.mode;self.target=p if m in ('own_target','own_grave','own_god') else self.foe
  self.named='Spellbook' if m=='artifact_name' else 'Ornithopter' if m=='artifact_creature' else 'Giant Growth' if m=='instant_name' else 'Forest' if m=='basic_name' else 'Temple Garden' if m=='nonbasic_land' else 'Heliod, God of the Sun' if cid==DEICIDE else 'Grizzly Bears'
  if cid==DISPOSSESS:self.named='Ornithopter' if m=='artifact_creature' else 'Spellbook'
  self.name_choice='Walking Corpse' if m=='no_matches' and cid in NAMED else self.named
  if cid==DISPOSSESS and m=='no_matches':self.name_choice='Ornithopter'
  self.hand_copies=1 if cid==EGO else 2;self.grave_copies=1;self.library_copies=1 if cid==EGO else 2
  if m=='only_hand':self.grave_copies=self.library_copies=0
  if m=='only_grave':self.hand_copies=self.library_copies=0
  if m=='only_library':self.hand_copies=self.grave_copies=0
  if m=='cap_four_library':self.hand_copies=self.grave_copies=0;self.library_copies=5
  if m in ('empty_zones','no_target','basic_only','no_enchantments'):self.hand_copies=self.grave_copies=self.library_copies=0
  if cid in GRAVE and m=='only_target':self.hand_copies=self.library_copies=0
  if cid in GRAVE and m in ('no_target','basic_only'):self.hand_copies=self.library_copies=0
  if cid==DEICIDE and m in ('non_god','target_lost','countered'):
   self.named='Fervor';self.name_choice=self.named
  if cid==DEICIDE and m=='no_matches':self.hand_copies=self.grave_copies=self.library_copies=0
  for q in (0,1):
   if q==self.target:
    self.hand(q,[self.named]*self.hand_copies+([] if m in ('empty_zones','cap_four_library') else ['Forest']),prefix='matchhand')
    for i in range(self.grave_copies):self.add(f'matchgrave{i}',self.named,q,'graveyard')
    if cid not in GRAVE and m not in ('empty_zones','cap_four_library'):self.add('gravefoil','Forest',q,'graveyard')
    deck=[self.named]*self.library_copies+([] if m=='empty_zones' or cid in (CRANIAL,MEMORICIDE,SLAUGHTER) and p==1 else ['Forest']*8)
    if cid==DEICIDE and m=='god_decline_high':deck.append('Air Elemental')
    self.deck(q,deck)
   else:self.deck(q,['Island','Plains','Mountain','Swamp']);self.add('other_exile','Ornithopter',q,'exile')
  if cid in GRAVE and m=='both_graves':self.add('othergrave','Walking Corpse',1-self.target,'graveyard')
  if cid in GRAVE and m=='basic_only':self.add('basicgrave','Forest',self.target,'graveyard')
  if cid==DEICIDE and m!='no_enchantments':self.add('mark',self.named,self.target,'battlefield')
  if cid==DEICIDE and m in ('god','own_god','off_turn','god_decline_high'):
   for i in range(2):self.add(f'devotion{i}','White Knight',self.target,'battlefield')
  if m=='shroud':self.add('shroud','Silent Gravestone',self.foe,'battlefield')
  if m=='hexproof_opponent':self.add('hexproof','Leyline of Sanctity',self.foe,'battlefield')
  if m.startswith('countered'):self.add('reply','Counterspell',self.foe,'hand')
  if m=='spell_block':self.add('probe','Dark Ritual',self.foe,'hand')
  if m=='activation_block':self.add('probe','Jayemdae Tome',self.foe,'battlefield')
  if m=='mana_allowed':self.add('probe','Sol Ring',self.foe,'battlefield')
 def fee(self):return [0,0,0,0,0,0] if self.cid==SURGICAL and self.mode in ('pay_life','countered_life') else cost_from_oracle(self.oracle[self.name]) if self.cid!=SURGICAL else [0,1,0,0,0,0]
 def shuffled(self,p):self.shuffles[p]+=1;self.unordered[p]=set(range(len(self.zones[p]['library'])))
 def receipt(self,*,pending=False):
  names=sorted({n for n,_,_ in self.cards.values()});self.emit('assert_stack',value=int(pending))
  for p in (0,1):
   if not pending:self.mana(p)
   self.emit('assert_life',player=p,value=self.life[p]);self.emit('assert_shuffle_count',player=p,value=self.shuffles[p])
   for z,refs in self.zones[p].items():
    physical=list(refs)+(['source'] if pending and p==self.actor and z=='hand' else [])
    counts=Counter(self.cards[r][0] for r in physical);self.emit('assert_zone',player=p,zone=z,value=len(physical))
    high_god=self.cid==DEICIDE and self.mode in ('god','own_god','off_turn','god_decline_high')
    for n in names:
     count=counts[n]-int(high_god and z=='battlefield' and p==self.target and n==self.named and self.cards['mark'][2]=='battlefield')
     self.emit('assert_zone_multiplicity',player=p,zone=z,index=self.rows[n]['csvid'],value=count)
    if high_god and z=='battlefield':self.emit('assert_zone_multiplicity',player=p,zone=z,index=GOD_ACTIVE_CSV,value=int(p==self.target and self.cards['mark'][2]=='battlefield'))
    if z=='library':
     for i,r in enumerate(refs):
      if i not in self.unordered[p]:self.emit('assert_zone_card',player=p,zone=z,index=i,value=self.id(r))
 def cast_inputs(self):
  p=self.actor
  if self.cid==DEICIDE:self.emit('choose_target','mark',player=p)
  elif self.cid in GRAVE:
   if self.mode=='both_graves' and not(self.cid==SURGICAL and p==1):self.emit('choose_player',player=p,value=self.target)
   self.choose(next(r for r in self.zones[self.target]['graveyard'] if self.cards[r][0]==self.named))
  elif self.cid!=INFINITE:self.emit('choose_player',player=p,value=self.target)
 def matching(self,z):return [r for r in self.zones[self.target][z] if self.cards[r][0]==self.name_choice]
 def plan_search(self):
  p=self.actor;t=self.target
  if self.cid in NAMED:
   if p==0:self.emit('choose_card_name',player=0,value=self.rows[self.name_choice]['csvid'])
   elif self.cid in (CRANIAL,MEMORICIDE,SLAUGHTER):self.emit('choose_dialog',player=0,value=0)
   elif self.cid in (INFINITE,DISPOSSESS):self.emit('choose_dialog',player=1,value=0)
  if self.cid==DEICIDE and self.mode in ('god_decline','no_matches','god_decline_high'):
   for z in ('hand','graveyard','library'):
    refs=self.zones[t][z]
    if refs and (z!='graveyard' or self.matching(z)):self.emit('choose_optional_zone',player=p,value=self.rows[self.name_choice]['csvid'])
   return []
  remaining=4 if self.cid==EGO else 999;chosen=[]
  for z in ('hand','graveyard','library'):
   refs=list(self.zones[t][z]);available=self.matching(z);matches=[] if self.mode in ('decline_all','god_decline') else available[:remaining]
   if matches:
    for r in matches:self.choose(r);chosen.append(r)
    remaining-=len(matches)
   elif refs and remaining and (z!='graveyard' or available):self.done()
  return chosen
 def paid_cast(self):
  p=self.actor;self.mana(p,self.fee(),True);self.emit('refresh');self.emit('require_can_cast','source',value=1)
  if self.cid==SURGICAL:self.emit('choose_number',player=p,value=int(self.mode in ('pay_life','countered_life')))
  self.cast_inputs()
  chosen=self.plan_search() if self.cid==EXTIRPATE else None
  self.emit('cast','source',value=1);self.move('source','stack');self.emit('require_card','source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana(p)
  if self.cid==SURGICAL and self.mode in ('pay_life','countered_life'):self.life[p]-=2
  self.emit('assert_life',player=p,value=self.life[p])
  if self.cid!=EXTIRPATE:self.emit('assert_unused_choices',value=0)
  if self.cid==EXTIRPATE:self.receipt(pending=True)
  return chosen
 def counter(self):
  p=self.foe;self.emit('announce_spell','source');self.mana(p,[0,0,2,0,0,0],True);self.emit('refresh');self.emit('cast_response','reply',value=1);self.emit('require_card','reply',prop='in_hand',value=0);self.mana(p);self.emit('assert_stack',value=2);self.emit('resolve_response');self.emit('assert_unused_choices',value=0);self.move('reply','graveyard');self.move('source','graveyard')
 def split_probe(self):
  m=self.mode;p=self.foe
  if m not in ('spell_block','activation_block','mana_allowed'):return
  self.emit('announce_spell','source')
  if m=='spell_block':
   self.mana(p,[0,1,0,0,0,0],True);self.emit('refresh');self.emit('cast_response','probe',value=0);self.emit('require_card','probe',prop='in_hand',value=1);self.mana(p,[0,1,0,0,0,0]);self.mana(p,write=True)
  elif m=='activation_block':
   self.mana(p,[4,0,0,0,0,0],True);self.emit('refresh');self.emit('activate_response','probe',value=0);self.emit('require_card','probe',prop='tapped',value=0);self.mana(p,[4,0,0,0,0,0]);self.mana(p,write=True)
  else:
   self.emit('activate_response','probe',value=1);self.emit('require_card','probe',prop='tapped',value=1);self.mana(p,[2,0,0,0,0,0]);self.mana(p,write=True)
  self.emit('assert_stack',value=1)
 def effect(self,chosen):
  t=self.target
  if self.cid==DEICIDE:
   if self.mode=='target_lost':self.emit('destroy','mark');self.move('mark','graveyard');self.resolve();self.move('source','graveyard');return
   self.move('mark','exile')
   if self.named=='Fervor':self.resolve();self.move('source','graveyard');return
  if chosen is None:chosen=self.plan_search()
  hand_count=sum(r in self.zones[t]['hand'] for r in chosen)
  for r in chosen:self.move(r,'exile')
  self.shuffled(t)
  if self.cid==THOUGHT:self.life[t]-=3*hand_count
  if self.cid in (LOST,EGO):
   drawn=self.zones[t]['library'][:hand_count];assert len(drawn)==hand_count and all(self.cards[r][0]=='Forest' for r in drawn)
   for r in drawn:self.move(r,'hand')
   self.unordered[t]=set(range(len(self.zones[t]['library'])))
  self.resolve();self.move('source','graveyard')
  if self.cid==DEICIDE and self.mode=='god_decline_high':
   self.emit('assert_offered_count',value=len(self.zones[t]['library']))
   self.emit('assert_offered_selection_required',value=0)
   self.emit('assert_offered_legal_card',index=self.rows['Heliod, God of the Sun']['csvid'],value=1)
   self.emit('assert_offered_legal_card',index=self.rows['Air Elemental']['csvid'],value=0)
 def perform(self):
  p=self.actor
  if self.mode=='short_fee':self.mana(p,write=True);self.emit('refresh');self.emit('cast','source',value=0);self.emit('assert_unused_choices',value=0);self.mana(p);return
  if self.mode in ('no_target','basic_only','shroud','hexproof_opponent','no_enchantments'):
   self.mana(p,self.fee(),True);self.emit('refresh');self.emit('can_cast','source',value=int(self.mode=='hexproof_opponent' and self.cid in (CRANIAL,THOUGHT,LOST,MEMORICIDE,ECHOES)));self.mana(p,write=True);return
  if self.mode in ('spell_block','activation_block'):
   budget=[0,1,0,0,0,0] if self.mode=='spell_block' else [4,0,0,0,0,0]
   self.mana(self.foe,budget,True);self.emit('refresh');self.emit('require_can_cast' if self.mode=='spell_block' else 'require_can_activate','probe',value=1);self.mana(self.foe,write=True)
  if self.cid==DEICIDE and self.mode in ('god','own_god','off_turn','god_decline','no_matches','god_decline_high'):self.emit('can_target_creature','source',other='mark',value=int(self.mode in ('god','own_god','off_turn','god_decline_high')))
  chosen=self.paid_cast()
  if self.mode.startswith('countered'):self.counter();return
  self.split_probe();self.effect(chosen)
 def play(self):
  super().play()
  if self.mode=='off_turn':
   step=list(self.steps[0]);step[4]=self.foe;self.steps[0]=tuple(step)
def shaped_steps(raw):
 for row,d in zip(raw,basic_steps(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op in ('choose_card_name','choose_number'):d=dict(op=op,player=p,value=v)
  elif op=='choose_target':d=dict(op=op,ref=ref,player=p)
  elif op=='destroy':d=dict(op=op,ref=ref)
  elif op=='can_target_creature':d=dict(op=op,ref=ref,other=other,value=v)
  elif op in ('activate_response','activate','require_can_activate'):d=dict(op=op,ref=ref,value=v)
  yield d
def expand(name,csvid,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows)
 if csvid!=s['csvid']:raise ValueError('changed named-exile CSVID')
 names={r['csvid']:n for n,r in rows.items() if r['kind']=='card'};out=[]
 for v in selected:
  mode,p=v.rsplit('_',1);b=Scene(rows[name],int(p),mode,rows,oracle);b.play();setup=[]
  for ref,player,z,cid,state in b.setup:
   item=dict(ref=ref,player=player,zone=tuple(ZONE)[z],name=names[cid])
   if state:item['state']=['tapped']
   setup.append(item)
  out.append(dict(name=f'{LABEL}_{csvid}_{v}',card=name,fixture='empty_main',seed=SEED,setup=setup,steps=list(shaped_steps(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[csvid])))
 return out

# Four exact released followers. All original157 dispatch paths stay exact.
PILOT_IDS=frozenset(MODES)
MEMORICIDE,SLAUGHTER,DISPOSSESS,ECHOES=11304,12824,16890,5577
NAMED.update((MEMORICIDE,SLAUGHTER,DISPOSSESS))
FOLLOWER_MODES={
 MEMORICIDE:('all_zones','own_target','artifact_name','decline_all','only_hand','only_grave','only_library','no_matches','empty_zones','hexproof_opponent','short_fee','countered'),
 SLAUGHTER:('all_zones','artifact_name','decline_all','only_hand','only_grave','only_library','no_matches','empty_zones','hexproof_opponent','short_fee','counter_attempt'),
 DISPOSSESS:('all_zones','artifact_creature','decline_all','only_hand','only_grave','only_library','no_matches','empty_zones','hexproof_opponent','short_fee','countered'),
 ECHOES:('manual_matching','manual_decline','manual_multiple_names','automatic_no_matches','automatic_basic_only','automatic_multiple_names','own_target','nonbasic_land','countered','hexproof_opponent','short_fee','grave_empty','empty_library'),
}
MODES.update(FOLLOWER_MODES)
GAPS.update({
 MEMORICIDE:['Real unrestricted-nonland CARD_NAME and any-player target. Opponent hexproof still leaves the legal self target. Native AI name announcement is explicitly acknowledged; homogeneous eligible AI library avoids fallback-name strategy. Actual zero/partial/full finds remain optional.'],
 SLAUGHTER:['Actual opponent-only target and nonland CARD_NAME. Counterspell may legally target this uncounterable spell: the real paid counter-attempt requires its legal cast and observes the original effect after full response resolution. Native untargetability must not replace the printed cannot-be-countered rule. No unoffered naming inputs are queued before that cast guard. Nonspell counter interactions are not claimed.'],
 DISPOSSESS:['Real artifact CARD_NAME includes artifact creatures. AI native first-artifact naming uses a unique eligible name and its actual one-option notice; no absent-eligible AI strategy baseline. Any number may be left in each searched zone.'],
 ECHOES:['Mandatory public-grave exile excludes basic lands but includes nonbasic lands and artifacts; hand is unchanged. Human matching finds use real manual named selector inputs and Done; final legal-mask receipts test the last actual name. AI and human automatic scenes have no matching library cards, so no hidden-zone find is inferred from automatic strategy. The actual final information-only show_deck Done is acknowledged once, including empty display. Source order of independent name searches follows reversed public grave order; no intra-resolution trigger-order claim.'],
})
_pilot_mode_seats=mode_seats
def mode_seats(cid):
 if cid==ECHOES:
  for mode in MODES[cid]:
   for p in (0,1):
    if p==1 and mode.startswith('manual_'):continue
    yield mode,p
 else:yield from _pilot_mode_seats(cid)
_PilotScene=Scene
class Scene(_PilotScene):
 def configure(self):
  if self.cid!=ECHOES:
   super().configure()
   if self.cid==SLAUGHTER and self.mode=='counter_attempt':self.add('reply','Counterspell',self.foe,'hand')
   return
  p,m=self.actor,self.mode;self.target=p if m=='own_target' else self.foe;self.named='Temple Garden' if m=='nonbasic_land' else 'Grizzly Bears';self.name_choice=self.named
  t=self.target;self.hand(t,[self.named,self.named,'Forest'],prefix='untouched')
  grave=[] if m=='grave_empty' else ['Forest'] if m=='automatic_basic_only' else [self.named,'Forest','Spellbook'] if m in ('manual_multiple_names','automatic_multiple_names') else [self.named,'Forest']
  for i,n in enumerate(grave):self.add(f'grave{i}',n,t,'graveyard')
  manual=p==0 and not m.startswith('automatic_')
  deck=[] if m=='empty_library' else ([self.named,self.named]+(['Spellbook'] if m=='manual_multiple_names' else []) if manual and m!='grave_empty' else [])+['Forest']*8
  self.deck(t,deck);self.deck(1-t,['Island','Plains','Mountain','Swamp']);self.add('other_exile','Ornithopter',1-t,'exile')
  if m=='hexproof_opponent':self.add('hexproof','Leyline of Sanctity',self.foe,'battlefield')
  if m=='countered':self.add('reply','Counterspell',self.foe,'hand')
 def cast_inputs(self):
  if self.cid in (SLAUGHTER,DISPOSSESS):return
  super().cast_inputs()
 def resolve(self):
  if self.cid==SLAUGHTER and self.mode=='counter_attempt':
   self.emit('resolve_response');self.emit('assert_unused_choices',value=0);self.emit('assert_forced_zone_choices',value=0);self.emit('assert_stack',value=0);self.emit('refresh')
  else:super().resolve()
 def perform(self):
  if self.cid==SLAUGHTER and self.mode=='counter_attempt':
   self.paid_cast();self.emit('announce_spell','source');self.mana(self.foe,[0,0,2,0,0,0],True);self.emit('refresh');self.emit('cast_response','reply',value=1);self.emit('require_card','reply',prop='in_hand',value=0);self.mana(self.foe);self.emit('assert_stack',value=2);self.move('reply','graveyard');self.effect(None);return
  super().perform()
 def effect(self,chosen):
  if self.cid!=ECHOES:return super().effect(chosen)
  t,p,m=self.target,self.actor,self.mode;graves=list(self.zones[t]['graveyard']);names=[]
  for r in reversed(graves):
   n=self.cards[r][0]
   if 'Basic' not in self.oracle[n]['type_line'].split('—')[0]:
    if n not in names:names.append(n)
    self.move(r,'exile')
  manual=p==0 and not m.startswith('automatic_')
  if p==0:self.emit('choose_dialog',player=0,value=int(manual))
  last_refs=None;last_name=None
  if manual:
   for n in names:
    refs=list(self.zones[t]['library']);selected=[] if m=='manual_decline' else [r for r in refs if self.cards[r][0]==n]
    for r in selected:self.choose(r);self.move(r,'exile')
    if len(refs)>len(selected):self.done();last_refs=list(self.zones[t]['library']);last_name=n
  else:
   # Zero eligible library matches makes every legal optional AI decision
   # observationally equivalent; no automatic-find result is prescribed.
   assert not any(self.cards[r][0] in names for r in self.zones[t]['library'])
   self.done()
  self.shuffled(t);self.resolve();self.move('source','graveyard')
  if manual and last_refs is not None:self.offer_echo(last_refs,last_name)
 def offer_echo(self,refs,name):
  self.emit('assert_offered_count',value=len(refs))
  for n in sorted({self.cards[r][0] for r in refs}):self.emit('assert_offered_legal_card',index=self.rows[n]['csvid'],value=int(n==name))
