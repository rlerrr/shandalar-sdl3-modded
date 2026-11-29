"""Whole-Oracle paid draws and actual hand exchanges; frozen eight-card pilot."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import json
from recipes import cost_from_oracle
from hand_and_library_choice_spells_recipes import _CalibratedScene as Board,exact,shaped_steps as base_steps
FAMILY='hand_draw_exchange_spells';LABEL='HandDrawExchangeSpellsRecipe';SEED=9012
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json')
ZONE=dict(hand=0,battlefield=1,library=2,graveyard=3,exile=4);ZERO=(0,)*6
BRAIN,AMASS,CACHE,BEYOND,BREAK,FLUX,MOLTEN,FATEFUL=1547,12302,2455,11036,5776,2976,11307,16375
MODES={
 BRAIN:('old_top','new_top','reverse_order','no_old_hand','off_turn','short_mana','countered'),
 AMASS:('old_bottom','new_bottom','no_old_hand','short_mana','countered'),
 CACHE:('top','bottom','top_reverse','bottom_reverse','no_old_hand','short_mana','countered'),
 BEYOND:('old_shuffle','new_shuffle','no_old_hand','short_mana','countered'),
 BREAK:('x_zero','x_one','x_two','x_six','no_old_hand','short_mana','countered'),
 FLUX:('decline_all','one_each','unequal','empty_foe','foe_only','short_mana','countered'),
 MOLTEN:('no_artifacts','artifact_two','artifact_three','unequal','empty_foe','prior_draw','foe_artifacts_only','short_mana','countered'),
 FATEFUL:('player','own_player','creature','creature_survives','planeswalker','empty_hand','hand_four','target_lost','off_turn','short_mana','countered'),
}
GAPS={
 BRAIN:['Exact required real hand selections include old/new cards and both top orders. Terminal draw loss and invalid mandatory-selector cancellation are held; enough actual library cards exist. No native loop is probed with an illegal Done.'],
 AMASS:['One mandatory actual post-draw hand choice, with independent exact bottom identity/order. Short-library terminal losses and unrelated draw replacement interactions are not claimed.'],
 CACHE:['Actual top/bottom dialog is presented by production do_dialog for either scripted actor, then two real required hand selections. Both cards use the same printed destination; no AI default is inferred.'],
 BEYOND:['Human returns a real old nonland or new land; actor1 hands/decks are all Forest so native land preference cannot create a strategy baseline. Legal AI nonland preference/fallback is explicitly untested. Final shuffled library uses exact multisets, not invented order.'],
 BREAK:['Real paid choose_x0/1/2/6; actual required distinct keep choices, then all other hand cards really discard. X>=hand-size and empty old hand are safe; no fabricated info_slot or history. Mandatory choice cancellation and terminal draw loss are not exercised.'],
 FLUX:['Actual APNAP per-seat optional discard selectors and Done, with exact independent discard/redraw counts and extra caster draw. Native AI cap3 is not baselined; at most2 selected per seat. The source loops on caster hand_count inside each APNAP seat, so the unsafe empty-caster/other-nonempty branch is held until a correct-engine-safe offered-only protocol is independently calibrated. No unconsumed-plan signature is accepted.'],
 MOLTEN:['Both hand/library sets are homogeneous Forests, so shuffled draws are exact without AI/random identity assumptions; old grave/exile are distinct and untouched. Metalcraft uses actual2/3 controlled artifacts and opponent-only contrast. Prior draws come from an actual paid opponent Ancestral Recall in this same turn, not a history setter. Damage prevention/replacement interactions and terminal draw loss are not claimed.'],
 FATEFUL:['Real any-target player/creature/planeswalker cases include own-player and actual lost sole target. Pending source is excluded from logical hand count; no raw pending-slot count substitutes for that count. Lost target uses real paid Unsummon and the full resolve_response drain with no invented intermediate stack window. Exact final effects prove damage and hand flow, not arbitrary intra-resolution trigger-order composition.'],
}
@lru_cache(maxsize=1)
def pins():return json.loads(PROFILE.read_bytes())
def mode_seats(cid):
 for mode in MODES[cid]:
  for p in (0,1):yield mode,p
def variants(s):return [f'{m}_{p}' for m,p in mode_seats(s['csvid'])]
def classify(record,cid):
 p=pins()['sources'].get(record.get('name'))
 if cid not in MODES or not p or not exact(record,p['oracle']) or p['registry']['csvid']!=cid or record.get('layout')!='normal':raise ValueError('whole pinned draw/exchange source required')
 return dict(csvid=cid,mana_cost=record['mana_cost'])
def spec(d,r):
 pin=pins()['sources'].get(r.get('name'))
 if not pin:raise ValueError('whole pinned source required')
 s=classify(r,pin['registry']['csvid']);v=d.get('variants')
 if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact whole-rule draw/exchange declaration required')
 if type(v)is not list or not v or any(type(x)is not str for x in v) or len(v)!=len(set(v)) or set(v)-set(variants(s)):raise ValueError('distinct explicit reviewed variants required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for n,p in pins()[group].items():
   if not exact(oracle.get(n),p['oracle']) or not exact(rows.get(n),p['registry']) or p['registry']['kind']!='card':raise ValueError('changed whole identity: '+n)
class Scene(Board):
 def __init__(self,*a,**kw):self.shuffles=[0,0];self.mark_damage=0;self.loyalty=3;super().__init__(*a,**kw)
 def configure(self):
  p,cid,m=self.actor,self.cid,self.mode;self.target=p if m=='own_player' else self.foe;self.x={'x_zero':0,'x_one':1,'x_two':2,'x_six':6}.get(m,1)
  if cid in (FLUX,MOLTEN):
   own=3 if m=='unequal' else 2;foe=0 if m=='empty_foe' else 4 if cid==MOLTEN and m=='unequal' else 2 if cid==FLUX else 3
   self.hand(p,['Forest']*own,prefix='old');self.hand(self.foe,['Forest']*foe,prefix='old')
   self.deck(p,['Forest']*14);self.deck(self.foe,['Forest']*14)
  else:
   old=[] if m in ('no_old_hand','empty_hand') else ['Forest']*4 if m=='hand_four' else ['Forest','Forest'] if cid==BEYOND and p==1 else ['Divination','Spellbook']
   self.hand(p,old,prefix='old');self.hand(self.foe,['Mountain','Walking Corpse'],prefix='protected')
   self.deck(p,['Forest']*8 if cid==BEYOND and p==1 else ['Grizzly Bears','Island','Forest','Mountain','Plains','Swamp','Air Elemental','Fervor'])
   self.deck(self.foe,['Plains','Island','Swamp','Mountain','Forest'])
  for q in (0,1):self.add(f'grave{q}','Hill Giant',q,'graveyard');self.add(f'exile{q}','Ornithopter',q,'exile')
  if cid==MOLTEN:
   amount=2 if m=='artifact_two' else 3 if m in ('artifact_three','unequal','empty_foe','prior_draw','foe_artifacts_only') else 0
   for i,n in enumerate(('Spellbook','Darksteel Relic','Ornithopter')[:amount]):self.add(f'artifact{i}',n,self.foe if m=='foe_artifacts_only' else p,'battlefield')
   if m=='prior_draw':self.add('history','Ancestral Recall',self.foe,'hand')
  if cid==FATEFUL:
   if m in ('creature','target_lost'):self.add('mark','Grizzly Bears',self.foe,'battlefield')
   if m=='creature_survives':self.add('mark','Hill Giant',self.foe,'battlefield')
   if m=='planeswalker':self.add('mark','Jace Beleren',self.foe,'battlefield')
   if m=='target_lost':self.add('bounce','Unsummon',self.foe,'hand')
  if m=='countered':self.add('reply','Counterspell',self.foe,'hand')
 def receipt(self):
  self.emit('assert_stack',value=0);names=sorted({n for n,_,_ in self.cards.values()})
  for p in (0,1):
   self.mana(p);self.emit('assert_life',player=p,value=self.life[p]);self.emit('assert_shuffle_count',player=p,value=self.shuffles[p])
   for z,refs in self.zones[p].items():
    counts=Counter(self.cards[r][0] for r in refs);self.emit('assert_zone',player=p,zone=z,value=len(refs))
    for n in names:self.emit('assert_zone_multiplicity',player=p,zone=z,index=self.rows[n]['csvid'],value=counts[n])
    if z=='library' and not self.shuffles[p]:
     for i,r in enumerate(refs):self.emit('assert_zone_card',player=p,zone=z,index=i,value=self.id(r))
  if 'mark' in self.cards:
   alive=self.cards['mark'][2]=='battlefield';self.emit('assert_card','mark',prop='in_play',value=int(alive))
   if alive:
    if self.mode=='planeswalker':self.emit('assert_counter','mark',prop='loyalty',value=self.loyalty)
    else:self.emit('assert_card','mark',prop='damage',value=self.mark_damage)
 def fee(self):
  if self.cid==BREAK:
   if self.oracle[self.name]['mana_cost']!='{X}{U}':raise ValueError('exact printed Breakthrough XU required')
   return [self.x,0,1,0,0,0]
  return list(cost_from_oracle(self.oracle[self.name]))
 def cast(self,ref='source',target=None,response=False):
  n,p,_=self.cards[ref];fee=self.fee() if ref=='source' else cost_from_oracle(self.oracle[n]);self.mana(p,fee,True);self.emit('refresh')
  if not response:self.emit('require_can_cast',ref,value=1)
  if ref=='source' and self.cid==BREAK:self.emit('choose_x',player=p,value=self.x)
  if ref=='source' and self.cid==FATEFUL:
   if 'mark' in self.cards:self.emit('choose_target','mark',player=p)
   else:self.emit('choose_player',player=p,value=self.target)
  elif target is not None:self.emit('choose_player',player=p,value=target)
  self.emit('cast_response' if response else 'cast',ref,value=1);self.emit('assert_unused_choices',value=0);self.move(ref,'stack');self.emit('require_card',ref,prop='in_hand',value=0);self.mana(p);self.emit('assert_stack',value=2 if response else 1)
 def return_hand(self,refs,dest):
  for r in refs:
   self.choose(r);self.move(r,'library')
   if dest=='top':self.zones[self.actor]['library'].remove(r);self.zones[self.actor]['library'].insert(0,r)
  if dest=='shuffle':self.shuffles[self.actor]+=1
 def simple_exchange(self):
  p,cid,m=self.actor,self.cid,self.mode;old=list(self.zones[p]['hand']);new=self.draw(p,2 if cid==BEYOND else 3)
  if cid==CACHE:self.emit('choose_dialog',player=p,value=int(m.startswith('bottom') or m=='no_old_hand'))
  if cid==AMASS:refs=[new[0] if m=='new_bottom' or not old else old[0]];dest='bottom'
  elif cid==BEYOND:refs=[new[0] if m=='new_shuffle' or not old else old[0]];dest='shuffle'
  else:
   refs=list(new[:2]) if m in ('new_top','no_old_hand') or not old else list(old[:2]);dest='bottom' if cid==CACHE and (m.startswith('bottom') or m=='no_old_hand') else 'top'
   if m in ('reverse_order','top_reverse','bottom_reverse'):refs.reverse()
  self.return_hand(refs,dest);self.resolve();self.move('source','graveyard')
 def breakthrough(self):
  p=self.actor;self.draw(p,4);hand=list(self.zones[p]['hand']);keep=hand[-self.x:] if self.x and self.x<len(hand) else hand if self.x>=len(hand) else []
  if self.x<len(hand):
   for r in keep:self.choose(r)
   for r in hand:
    if r not in keep:self.move(r,'graveyard')
  self.resolve();self.move('source','graveyard')
 def flux(self):
  for q in (self.actor,self.foe):
   hand=list(self.zones[q]['hand']);n=0 if self.mode in ('decline_all','empty_foe') or self.mode=='foe_only' and q==self.actor else 2 if self.mode=='unequal' and q==self.actor else 1
   chosen=hand[:n]
   for r in chosen:self.choose(r,player=q);self.move(r,'graveyard')
   if len(chosen)<len(hand):self.done(q)
   self.draw(q,len(chosen))
  self.draw(self.actor,1);self.resolve();self.move('source','graveyard')
 def history(self):
  self.cast('history',target=self.foe);self.resolve();self.move('history','graveyard');self.draw(self.foe,3);self.receipt()
 def molten(self):
  counts={q:len(self.zones[q]['hand']) for q in (0,1)}
  for q in (0,1):
   for r in list(self.zones[q]['hand']):self.move(r,'library')
   self.shuffles[q]+=1;self.draw(q,counts[q])
  if sum('Artifact' in self.oracle[self.cards[r][0]]['type_line'] for r in self.zones[self.actor]['battlefield'])>=3:self.life[self.foe]-=counts[self.foe]+(3 if self.mode=='prior_draw' else 0)
  self.resolve();self.move('source','graveyard')
 def fateful(self):
  p=self.actor
  if self.mode=='target_lost':
   self.emit('announce_spell','source');self.mana(self.foe,cost_from_oracle(self.oracle['Unsummon']),True);self.emit('refresh');self.emit('choose_target','mark',player=self.foe);self.emit('cast_response','bounce',value=1);self.emit('require_card','bounce',prop='in_hand',value=0);self.mana(self.foe);self.emit('assert_stack',value=2);self.emit('resolve_response');self.emit('assert_unused_choices',value=0);self.emit('assert_forced_zone_choices',value=0);self.move('mark','hand');self.move('bounce','graveyard');self.move('source','graveyard');return
  hand=list(self.zones[p]['hand']);n=len(hand)
  if 'mark' in self.cards:
   if self.mode=='planeswalker':self.loyalty-=n
   else:
    self.mark_damage=n
    if n>=int(self.oracle[self.cards['mark'][0]]['toughness']):self.move('mark','graveyard');self.mark_damage=0
  else:self.life[self.target]-=n
  # Production new_discard_all calls the real required human hand selector
  # once per current card, before drawing replacements. AI uses no such menu.
  if p==0:
   for r in hand:self.choose(r,player=p)
  for r in hand:self.move(r,'graveyard')
  self.draw(p,n);self.resolve();self.move('source','graveyard')
 def perform(self):
  if self.mode=='short_mana':
   fee=self.fee();fee[2 if self.cid==BREAK else next(i for i,n in enumerate(fee) if n)]-=1;self.mana(self.actor,fee,True);self.emit('refresh');self.emit('cast','source',value=0);self.emit('assert_unused_choices',value=0);self.mana(self.actor,fee);self.mana(self.actor,write=True);return
  if self.cid==MOLTEN and self.mode=='prior_draw':self.history()
  self.cast()
  if self.mode=='countered':
   self.emit('announce_spell','source');self.cast('reply',response=True);self.emit('resolve_response');self.emit('assert_unused_choices',value=0);self.move('source','graveyard');self.move('reply','graveyard');return
  if self.cid in (BRAIN,AMASS,CACHE,BEYOND):self.simple_exchange()
  elif self.cid==BREAK:self.breakthrough()
  elif self.cid==FLUX:self.flux()
  elif self.cid==MOLTEN:self.molten()
  else:self.fateful()
 def play(self):
  super().play()
  if self.mode=='off_turn':
   s=list(self.steps[0]);s[4]=self.foe;self.steps[0]=tuple(s)
def shaped_steps(raw):
 for row,d in zip(raw,base_steps(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op=='choose_x':d=dict(op=op,player=p,value=v)
  elif op=='choose_target':d=dict(op=op,ref=ref,player=p)
  elif op=='assert_counter':d=dict(op=op,ref=ref,counter_kind=prop,value=v)
  yield d
def expand(name,csvid,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows)
 if csvid!=s['csvid']:raise ValueError('changed draw/exchange identity')
 names={r['csvid']:n for n,r in rows.items() if r['kind']=='card'};out=[]
 for v in selected:
  mode,p=v.rsplit('_',1);b=Scene(rows[name],int(p),mode,rows,oracle);b.play();setup=[]
  for ref,player,z,cid,state in b.setup:
   item=dict(ref=ref,player=player,zone=tuple(ZONE)[z],name=names[cid])
   if state:item['state']=['tapped']
   setup.append(item)
  out.append(dict(name=f'{LABEL}_{csvid}_{v}',card=name,fixture='empty_main',seed=SEED,setup=setup,steps=list(shaped_steps(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[csvid])))
 return out

# Exact six released followers; calibrated116 dispatch through their old class.
PILOT_IDS=frozenset(MODES)
LATNAM,IDEAS,WINDS,TWISTER,REVERSAL,SPIRAL=2310,7659,854,250,11184,1342
FOLLOWER_MODES={
 LATNAM:('return_next_foe_upkeep','no_early_draw','return_next_own_upkeep','once_only','no_card','short_mana','countered'),
 IDEAS:('discard_at_end','new_cards','no_old_hand','once_only','short_mana','countered'),
 WINDS:('both_hands','unequal_hands','empty_own','empty_foe','both_empty','short_mana','countered'),
 TWISTER:('whole_reset','no_grave','empty_hand','grave_only','extra_library','short_mana','countered'),
 REVERSAL:('whole_reset','no_grave','empty_hand','grave_only','extra_library','short_mana','countered'),
 SPIRAL:('whole_reset','no_grave','extra_library','untap_zero','untap_one','untap_six','short_mana','countered'),
}
MODES.update(FOLLOWER_MODES)
GAPS.update({
 LATNAM:['Actual selected hand card shuffles now; draw2 is independently absent until the next real turn upkeep, including the opponent next turn and an off-turn Instant cast leading to own next upkeep. Actual advance_turn/untap_step/upkeep_step and once-only follow-up; no fake upkeep/phase/history. Returned cards and deck are homogeneous Forests, so no shuffled identity is invented. Optional native hand picker is only used with a legal consumed positive choice; required-selection semantics are observed, not an illegal Done.'],
 IDEAS:['Complete Arcane record and real native legacy, immediate draw3 then actual cleanup/end_turn_phase TRIGGER_EOT for required discard3. Human real hand selections are queued; AI hand/deck are homogeneous Forests to avoid random discard identities. A second actual turn/end-step checks one-time retirement. Terminal draw loss, unrelated Arcane/splice synergies and an absent independent intra-resolution ordering witness remain unclaimed.'],
 WINDS:['Actual hand-only shuffle for each owner followed by that same logical hand count of draws, including zero and unequal hands. Source remains pending and excluded until final grave movement; grave/exile and battlefield foils are untouched. Homogeneous Forest distributions avoid random draw identity assumptions.'],
 TWISTER:['Actual hand+grave reset for each owner, then draw7; source is outside the reset and enters grave only afterward. Default worlds have exactly7 combined eligible cards with different identities per owner, so drawing the full population gives independent exact hand multisets without predicting shuffle order. Extra-library worlds are homogeneous. Terminal insufficient-library or simultaneous-loss outcomes remain held.'],
 REVERSAL:['Same exact owner-specific whole hand/grave reset and draw7 as the calibrated Timetwister delegate, with this source itself finally exiled. Source countered controls have no reset and go to grave. Entire original source text is guarded; no terminal draw loss or intra-resolution trigger-order claim.'],
 SPIRAL:['Actual two-owner hand/grave shuffle and draw7, source final exile, then real optional untap selections0/1/6 from seven distinct tapped lands, including opponent-controlled lands as printed. Targets are the native allocation UI, not a claim the spell Oracle targets the lands. Tapped artifact foil remains untouched; no illegal target input or synthetic untap. Final state does not independently prove self-exile timing before the reset.'],
})
_PilotScene=Scene
class Scene(_PilotScene):
 def configure(self):
  if self.cid in PILOT_IDS:return super().configure()
  p,cid,m=self.actor,self.cid,self.mode;self.land_tapped={}
  if cid==LATNAM:
   self.hand(p,[] if m=='no_card' else ['Forest','Forest'],prefix='old');self.hand(self.foe,['Mountain','Walking Corpse'],prefix='protected');self.deck(p,['Forest']*12);self.deck(self.foe,['Plains','Island','Swamp','Mountain','Forest']);self.add('grave'+str(p),'Hill Giant',p,'graveyard');self.add('grave'+str(self.foe),'Grizzly Bears',self.foe,'graveyard')
   if m=='no_early_draw':self.add('intervene','Ancestral Recall',p,'hand')
  elif cid==IDEAS:
   self.hand(p,[] if m=='no_old_hand' else ['Forest','Forest'] if p==1 else ['Divination','Spellbook'],prefix='old');self.hand(self.foe,['Mountain','Walking Corpse'],prefix='protected');self.deck(p,['Forest']*10 if p==1 else ['Grizzly Bears','Island','Forest','Mountain','Plains','Swamp','Air Elemental','Fervor']);self.deck(self.foe,['Plains','Island','Swamp','Mountain','Forest']);self.add('grave'+str(p),'Hill Giant',p,'graveyard');self.add('grave'+str(self.foe),'Ornithopter',self.foe,'graveyard')
  elif cid==WINDS:
   for q in (0,1):
    amount=0 if m=='both_empty' or m=='empty_own' and q==p or m=='empty_foe' and q==self.foe else 1 if m=='unequal_hands' and q==p else 4 if m=='unequal_hands' else 2 if q==p else 3
    self.hand(q,['Forest']*amount,prefix='old');self.deck(q,['Forest']*12);self.add('grave'+str(q),'Hill Giant' if q==0 else 'Walking Corpse',q,'graveyard')
  else:
   for q in (0,1):
    hand=[] if m in ('empty_hand','grave_only') else ['Forest']*2 if m=='extra_library' else ['Divination','Spellbook'] if q==0 else ['Fervor','Darksteel Relic']
    grave=[] if m=='no_grave' else ['Forest']*2 if m=='extra_library' else ['Hill Giant','Walking Corpse'] if q==0 else ['Grizzly Bears','Ornithopter']
    if m=='grave_only':grave=['Hill Giant','Walking Corpse','Spellbook','Divination','Forest','Island','Mountain'] if q==0 else ['Grizzly Bears','Ornithopter','Darksteel Relic','Fervor','Plains','Swamp','Forest']
    deck=[] if m=='grave_only' else ['Forest']*7 if m=='extra_library' else (['Forest','Island','Mountain','Forest','Island'] if q==0 else ['Plains','Swamp','Forest','Plains','Swamp'])[:7-len(hand)-len(grave)]
    assert m=='extra_library' or len(hand)+len(grave)+len(deck)==7
    self.hand(q,hand,prefix='old');self.deck(q,deck)
    for i,n in enumerate(grave):self.add(f'grave{q}_{i}',n,q,'graveyard')
   if cid==SPIRAL and m.startswith('untap_'):
    count=7 if m=='untap_six' else 3
    for i in range(count):
     owner=p if i%2==0 else self.foe;ref='land'+str(i);self.add(ref,'Forest' if owner==0 else 'Island',owner,'battlefield',1);self.land_tapped[ref]=1
    self.add('artifact_foil','Spellbook',p,'battlefield',1)
  for q in (0,1):self.add('exile'+str(q),'Ornithopter',q,'exile')
  if m=='countered':self.add('reply','Counterspell',self.foe,'hand')
 def receipt(self):
  super().receipt()
  if self.cid==SPIRAL:
   for ref,tapped in self.land_tapped.items():self.emit('assert_card',ref,prop='tapped',value=tapped)
   if self.land_tapped:self.emit('assert_card','artifact_foil',prop='tapped',value=1)
 def next_upkeep(self,current):
  for q in (0,1):self.mana(q)
  self.emit('advance_turn');next_player=1-current;self.emit('untap_step',player=next_player)
  return next_player
 def latnam(self):
  p,m=self.actor,self.mode;refs=list(self.zones[p]['hand']);returned=bool(refs)
  if returned:self.choose(refs[0]);self.move(refs[0],'library');self.shuffles[p]+=1
  self.resolve();self.move('source','graveyard')
  if returned:self.emit('assert_offered_selection_required',value=1)
  if m=='no_early_draw':
   self.receipt();self.cast('intervene',target=p);self.resolve();self.move('intervene','graveyard');self.draw(p,3);self.receipt()
  self.receipt();active=self.foe if m=='return_next_own_upkeep' else p;active=self.next_upkeep(active);self.receipt();self.emit('upkeep_step',player=active)
  if returned:self.draw(p,2)
  self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.emit('refresh');self.receipt()
  if m=='once_only':
   active=self.next_upkeep(active);self.emit('upkeep_step',player=active);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.emit('refresh')
 def ideas(self):
  p,m=self.actor,self.mode;drawn=self.draw(p,3);self.resolve();self.move('source','graveyard');self.receipt();hand=list(self.zones[p]['hand']);chosen=list(drawn) if m=='new_cards' else hand[:3]
  if p==0:
   for r in chosen:self.choose(r,player=p)
  for r in chosen:self.move(r,'graveyard')
  self.emit('cleanup');self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.emit('refresh');self.receipt()
  if m=='once_only':
   active=self.next_upkeep(p);self.emit('upkeep_step',player=active);self.emit('turn',player=active);self.emit('cleanup');self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.emit('refresh')
 def reset_hands(self):
  cid,m=self.cid,self.mode
  for q in (0,1):
   hand=list(self.zones[q]['hand']);drawn=len(hand) if cid==WINDS else 7
   for r in hand:self.move(r,'library')
   if cid!=WINDS:
    for r in list(self.zones[q]['graveyard']):self.move(r,'library')
   self.shuffles[q]+=1
   # Exact7 populations are all drawn, so their shuffled order is irrelevant.
   # Extra-library and hand-only populations are homogeneous Forests.
   if len(self.zones[q]['library'])!=drawn:assert len({self.cards[r][0] for r in self.zones[q]['library']})<=1
   self.draw(q,drawn)
  if cid==SPIRAL and self.land_tapped:
   refs=list(self.land_tapped)[:6] if m=='untap_six' else ['land1'] if m=='untap_one' else []
   for ref in refs:self.emit('choose_target',ref,player=self.actor);self.land_tapped[ref]=0
   if len(refs)<6:self.emit('choose_cancel_target',player=self.actor)
  self.resolve();self.move('source','exile' if cid in (REVERSAL,SPIRAL) else 'graveyard')
 def perform(self):
  if self.cid in PILOT_IDS:return super().perform()
  if self.mode=='short_mana':
   fee=self.fee();fee[next(i for i,n in enumerate(fee) if n)]-=1;self.mana(self.actor,fee,True);self.emit('refresh');self.emit('cast','source',value=0);self.emit('assert_unused_choices',value=0);self.mana(self.actor,fee);self.mana(self.actor,write=True);return
  self.cast()
  if self.mode=='countered':
   self.emit('announce_spell','source');self.cast('reply',response=True);self.emit('resolve_response');self.emit('assert_unused_choices',value=0);self.move('source','graveyard');self.move('reply','graveyard');return
  if self.cid==LATNAM:self.latnam()
  elif self.cid==IDEAS:self.ideas()
  else:self.reset_hands()
 def play(self):
  super().play()
  if self.cid==LATNAM and self.mode=='return_next_own_upkeep':
   s=list(self.steps[0]);s[4]=self.foe;self.steps[0]=tuple(s)
_pilot_shaped_steps=shaped_steps
def shaped_steps(raw):
 for row,d in zip(raw,_pilot_shaped_steps(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op in ('untap_step','upkeep_step'):d=dict(op=op,player=p)
  elif op=='choose_cancel_target':d=dict(op=op,player=p)
  yield d
