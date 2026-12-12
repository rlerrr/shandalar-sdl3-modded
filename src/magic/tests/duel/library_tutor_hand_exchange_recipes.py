"""Paid whole-Oracle tutor, discard and recipient choice calibration."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import json
from recipes import cost_from_oracle
from hand_and_library_choice_spells_recipes import _CalibratedScene as Board, exact, shaped_steps as basic_steps

FAMILY='library_tutor_hand_exchange';LABEL='LibraryTutorHandExchangeRecipe';SEED=9010
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json')
ZONE=dict(hand=0,battlefield=1,library=2,graveyard=3,exile=4);ZERO=(0,)*6
QUEEN,COLLUSION,ESTATES,GIFTS,INFERNAL,DREAMS,GAMBLE,UNCAGE=9478,8519,2905,7216,8225,5825,3776,17245
MODES={
 QUEEN:('black_three','generic_six','mixed_one','mixed_two','value_boundary','foe_lands','empty_library','short_fee','countered'),
 COLLUSION:('normal_creature','normal_noncreature','buyback','buyback_noncreature','empty_library','short_fee','countered_normal','countered_buyback'),
 ESTATES:('three_plains','one_plains','decline','equal_lands','fewer_foe_lands','nonbasic_plains','no_match','empty_library','short_fee','countered'),
 GIFTS:('four_found','three_found','two_found','one_found','zero_found','duplicate_name_decline','empty_library','short_fee','countered','off_turn','hexproof_opponent'),
 INFERNAL:('named_match','different_name_foil','no_match','hellbent_any','hellbent_land','empty_library','short_fee','countered'),
 DREAMS:('discard_two','discard_one','zero','empty_library','off_turn','countered','short_fee'),
 GAMBLE:('sole_card','other_same_cards','empty_library','empty_both','short_fee','countered'),
 UNCAGE:('two_creatures','one_creature','zero','decline','distinct_decline','no_match','empty_library','short_fee','countered'),
}
GAPS={
 QUEEN:['Every hybrid combination is driven with a budget making exactly that payment affordable; no modal index or fake cost flags. Oracle mana value remains6 independent of payment. Real Disdainful Stroke counters the BBB-paid source despite only3 mana spent, independently testing its printed higher-value classification.'],
 COLLUSION:['Real offered Buyback menus are explicitly presented for both actors. The substantive native creature-only filter is not substituted for the unrestricted printed search.'],
 ESTATES:['Typed Plains searches may legally find fewer or no cards. Positive receipts require actual legal selected intents, not a compulsory hidden-zone find assumption.'],
 GIFTS:['Public reveal rendering is not independently claimed by the headless UI. Native helper shuffles before graveyard moves; final counts do not claim proof of intra-resolution event ordering. Actual opponent choices and destinations are covered.'],
 INFERNAL:['Logical empty-hand Hellbent excludes the actual pending source, although legacy physical hand slots can count it. Exact hand/name intents and native reveal notice are used; no AI identity inference.'],
 DREAMS:['Distinct top order is a real human choice; AI two-card selections have identical names, avoiding AI order guesses. Only actual discarded/selected counts are claimed.'],
 GAMBLE:['All post-search random-discard candidates have one name, or the hand is empty. No particular RNG/AI identity is guessed. Native tutor may shuffle before discard; final-count receipts do not claim an intra-resolution ordering observer.'],
 UNCAGE:['Current source asks X once in normal stack payment and again in its explicit charge_mana call. Both native requests use the same chosen X. Budget2X+GG is legitimate excess funding; Oracle payment remains XGG and leftover X is asserted before explicit pool clearing. No second-fee normalization or synthetic X flag.','No arbitrary-X capacity claim: the pilot uses X0/1/2. Correct distinct-name, MV and untouched library expectations remain independent of native extra deck removals.'],
}
@lru_cache(maxsize=1)
def pins():return json.loads(PROFILE.read_bytes())
def mode_seats(cid):
 for mode in MODES[cid]:
  for p in (0,1):yield mode,p
def variants(s):return [f'{mode}_{p}' for mode,p in mode_seats(s['csvid'])]
def classify(record,cid):
 pin=pins()['sources'].get(record.get('name'))
 if cid not in MODES or not pin or pin['registry']['csvid']!=cid or not exact(record,pin['oracle']) or record['layout']!='normal':raise ValueError('complete pinned tutor source required')
 return dict(csvid=cid,mana_cost=record['mana_cost'])
def spec(d,r):
 pin=pins()['sources'].get(r.get('name'))
 if not pin:raise ValueError('whole pinned tutor required')
 s=classify(r,pin['registry']['csvid']);v=d.get('variants')
 if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact versioned tutor declaration required')
 if type(v)is not list or not v or any(type(x)is not str for x in v) or len(v)!=len(set(v)) or set(v)-set(variants(s)):raise ValueError('distinct reviewed tutor variants required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for name,pin in pins()[group].items():
   if not exact(oracle.get(name),pin['oracle']) or not exact(rows.get(name),pin['registry']) or pin['registry']['kind']!='card':raise ValueError('changed tutor identity: '+name)

class Scene(Board):
 def __init__(self,*args,**kwargs):
  self.shuffles=[0,0];self.unordered={0:set(),1:set()};self.float=[list(ZERO),list(ZERO)];super().__init__(*args,**kwargs)
 def configure(self):
  cid,mode,p=self.cid,self.mode,self.actor;self.target=self.foe;self.x=0 if mode=='zero' else 1 if mode in ('discard_one','one_creature') else 2;self.buyback='buyback' in mode
  if cid==QUEEN:
   own=0 if mode=='foe_lands' else 3
   for i in range(own):self.add(f'land{i}','Forest',p,'battlefield',1)
   for i in range(4):self.add(f'foe_land{i}','Mountain',self.foe,'battlefield',1)
   deck=[] if mode=='empty_library' else ['Hill Giant'] if mode=='value_boundary' else ['Forest','Divination','Hill Giant','Grizzly Bears','Island','Mountain']
  elif cid==COLLUSION:
   self.hand(p,['Divination','Divination'],prefix='cost');deck=[] if mode=='empty_library' else ['Grizzly Bears','Spellbook','Forest','Mountain','Island']
  elif cid==ESTATES:
   own=2 if mode in ('equal_lands','fewer_foe_lands') else 1;foe=1 if mode=='fewer_foe_lands' else 2
   for i in range(own):self.add(f'land{i}','Forest',p,'battlefield',1)
   for i in range(foe):self.add(f'foe_land{i}','Mountain',self.foe,'battlefield',1)
   deck=[] if mode=='empty_library' else ['Forest','Island','Grizzly Bears','Mountain'] if mode=='no_match' else ['Hallowed Fountain','Plains','Plains','Island','Grizzly Bears','Mountain'] if mode=='nonbasic_plains' else ['Plains','Plains','Plains','Island','Grizzly Bears','Mountain']
  elif cid==GIFTS:
   deck=[] if mode=='empty_library' else ['Forest','Grizzly Bears','Divination','Forest','Spellbook','Mountain','Island']
   if mode=='hexproof_opponent':self.add('hexproof','Leyline of Sanctity',self.foe,'battlefield')
  elif cid==INFERNAL:
   if mode not in ('hellbent_any','hellbent_land'):self.add('named_hand','Grizzly Bears',p,'hand')
   deck=[] if mode=='empty_library' else ['Forest','Divination','Walking Corpse','Mountain'] if mode=='no_match' else ['Spellbook','Forest','Divination','Mountain'] if mode in ('hellbent_any','hellbent_land') else ['Grizzly Bears','Walking Corpse','Divination','Forest','Mountain']
  elif cid==DREAMS:
   self.hand(p,['Divination']*3,prefix='cost');deck=[] if mode=='empty_library' else ['Grizzly Bears','Forest','Spellbook','Mountain','Island','Swamp'] if p==0 else ['Grizzly Bears','Grizzly Bears','Spellbook','Mountain','Island','Swamp']
  elif cid==GAMBLE:
   if mode in ('other_same_cards','empty_library'):self.hand(p,['Forest','Forest'],prefix='random')
   deck=[] if mode in ('empty_library','empty_both') else ['Forest','Divination','Grizzly Bears','Mountain','Island']
  else:
   deck=[] if mode=='empty_library' else ['Hill Giant','Fervor','Spellbook','Forest','Mountain','Island'] if mode=='no_match' else ['Grizzly Bears','Spellbook','Grizzly Bears','Walking Corpse','Forest','Mountain','Island','Swamp'] if mode=='distinct_decline' else ['Suntail Hawk','Spellbook','Divination','Walking Corpse','Forest','Mountain','Island','Swamp'] if self.x==1 else ['Grizzly Bears','Spellbook','Divination','Walking Corpse','Forest','Mountain','Island','Swamp']
  self.deck(p,deck);self.deck(self.foe,['Plains','Forest','Swamp','Island'])
  for q in (0,1):self.add(f'old_grave{q}','Hill Giant',q,'graveyard');self.add(f'old_exile{q}','Ornithopter',q,'exile')
  if mode.startswith('countered'):self.add('reply','Disdainful Stroke' if cid==QUEEN else 'Counterspell',self.foe,'hand')
 def fee(self):
  if self.cid==QUEEN:return {'generic_six':[6,0,0,0,0,0],'mixed_one':[2,2,0,0,0,0],'mixed_two':[4,1,0,0,0,0]}.get(self.mode,[0,3,0,0,0,0])
  if self.cid==UNCAGE:return [self.x,0,0,2,0,0]
  return cost_from_oracle(self.oracle[self.name])
 def receipt(self):
  names=sorted({n for n,_,_ in self.cards.values()});self.emit('assert_stack',value=0)
  for p in (0,1):
   self.mana(p,self.float[p]);self.emit('assert_life',player=p,value=self.life[p]);self.emit('assert_shuffle_count',player=p,value=self.shuffles[p])
   for z,refs in self.zones[p].items():
    counts=Counter(self.cards[r][0] for r in refs);self.emit('assert_zone',player=p,zone=z,value=len(refs))
    for n in names:self.emit('assert_zone_multiplicity',player=p,zone=z,index=self.rows[n]['csvid'],value=counts[n])
    if z=='library':
     for i,r in enumerate(refs):
      if i not in self.unordered[p]:self.emit('assert_zone_card',player=p,zone=z,index=i,value=self.id(r))
 def cost_discards(self,number):
  refs=[r for r in self.zones[self.actor]['hand'] if r!='source'][:number];assert len(refs)==number
  if self.actor==0:
   for r in refs:self.choose(r)
  else:assert len({self.cards[r][0] for r in self.zones[self.actor]['hand'] if r!='source'})==1
  for r in refs:self.move(r,'graveyard')
 def paid_cast(self):
  p=self.actor;fee=self.fee();budget=list(fee)
  if self.cid==UNCAGE:budget[0]+=self.x
  self.mana(p,budget,True);self.emit('refresh');self.emit('require_can_cast','source',value=1)
  if self.cid==UNCAGE:
   self.emit('choose_x',player=p,value=self.x)
  elif self.cid==DREAMS:
   self.emit('choose_number',player=p,value=self.x);self.cost_discards(self.x)
  elif self.cid==COLLUSION:
   self.emit('present_ai_dialogs',value=1);self.emit('choose_dialog',player=p,value=int(self.buyback))
   if self.buyback:self.cost_discards(2)
  self.emit('cast','source',value=1);self.emit('assert_unused_choices',value=0);self.move('source','stack');self.emit('require_card','source',prop='in_hand',value=0);self.emit('assert_stack',value=1)
  left=[a-b for a,b in zip(budget,fee)];self.mana(p,left)
  # The exact Oracle payment is observed first. Clearing legitimate excess
  # floating mana is a later fixture action, never a changed fee expectation.
  if any(left):self.mana(p,write=True)
 def reply(self):
  p=self.foe;name=self.cards['reply'][0];self.emit('announce_spell','source');self.mana(p,cost_from_oracle(self.oracle[name]),True);self.emit('refresh');self.emit('cast_response','reply',value=1);self.emit('assert_unused_choices',value=0);self.emit('require_card','reply',prop='in_hand',value=0);self.mana(p);self.emit('assert_stack',value=2);self.emit('resolve_response');self.emit('assert_unused_choices',value=0);self.move('reply','graveyard');self.move('source','graveyard')
 def search(self,refs,*,reveal=False):
  for r in refs:
   self.choose(r)
   if reveal and self.actor==0:self.emit('choose_dialog',player=0,value=0)
 def shuffled(self,p,*,ordered_prefix=0):
  self.shuffles[p]+=1;self.unordered[p]=set(range(ordered_prefix,len(self.zones[p]['library'])))
 def selected(self,name,refs=None):return next(r for r in (self.zones[self.actor]['library'] if refs is None else refs) if self.cards[r][0]==name)
 def offer(self,refs,eligible):
  self.emit('assert_offered_count',value=len(refs))
  for n in sorted({self.cards[r][0] for r in refs}):self.emit('assert_offered_legal_card',index=self.rows[n]['csvid'],value=int(n in eligible))
 def queen(self):
  p=self.actor;refs=list(self.zones[p]['library']);land_count=len(self.zones[p]['battlefield']);eligible={self.cards[r][0] for r in refs if self.oracle[self.cards[r][0]]['cmc']<=land_count}
  chosen=None if not eligible else self.selected('Forest' if self.mode=='foe_lands' else 'Divination')
  if chosen:self.search([chosen]);self.move(chosen,'hand')
  elif refs:self.choose(refs[0],optional=True)
  self.resolve();self.shuffled(p);self.move('source','graveyard')
  if refs:self.offer(refs,eligible)
 def collusion(self):
  p=self.actor;refs=list(self.zones[p]['library']);chosen=self.selected('Spellbook' if 'noncreature' in self.mode else 'Grizzly Bears') if refs else None
  if chosen:self.search([chosen]);self.move(chosen,'hand')
  self.resolve();self.shuffled(p);self.move('source','hand' if self.buyback else 'graveyard')
  if refs:self.offer(refs,{self.cards[r][0] for r in refs})
 def estates(self):
  p=self.actor;own=len(self.zones[p]['battlefield']);foe=len(self.zones[self.foe]['battlefield']);refs=list(self.zones[p]['library'])
  active=foe>own;eligible=[r for r in refs if 'Plains' in self.oracle[self.cards[r][0]]['type_line']]
  chosen=[] if self.mode in ('decline','no_match') or not active else eligible[:1] if self.mode=='one_plains' else eligible[:3]
  if active and refs:
   self.search(chosen)
   if len(chosen)<3 and len(refs)>len(chosen):self.done()
  for r in chosen:self.move(r,'hand')
  self.resolve()
  if active:self.shuffled(p)
  self.move('source','graveyard')
 def gifts(self):
  p=self.actor;refs=list(self.zones[p]['library']);maximum={'three_found':3,'two_found':2,'one_found':1,'zero_found':0,'duplicate_name_decline':1}.get(self.mode,4)
  unique=[];names=set()
  for r in refs:
   n=self.cards[r][0]
   if n not in names:unique.append(r);names.add(n)
  chosen=unique[:maximum]
  if refs:
   self.search(chosen)
   if len(chosen)<4:self.done()
  grave=chosen[:2]
  if len(chosen)>2:
   grave=[chosen[-1],chosen[0]]
   for r in grave:self.choose(r,player=self.foe)
  for r in chosen:self.move(r,'graveyard' if r in grave else 'hand')
  self.resolve();self.shuffled(p);self.move('source','graveyard')
  if self.mode=='duplicate_name_decline':
   remaining=[r for r in refs if r not in chosen];self.offer(remaining,{self.cards[r][0] for r in remaining if self.cards[r][0]!='Forest'})
 def infernal(self):
  p=self.actor;refs=list(self.zones[p]['library']);hellbent=not self.zones[p]['hand'];chosen=None
  if not hellbent:
   self.choose('named_hand')
   if p==0:self.emit('choose_dialog',player=0,value=0)
   chosen=next((r for r in refs if self.cards[r][0]=='Grizzly Bears'),None)
   if chosen:self.search([chosen])
   elif refs:self.choose(refs[0],optional=True)
  elif refs:
   chosen=self.selected('Forest' if self.mode=='hellbent_land' else 'Spellbook');self.search([chosen])
  if chosen:self.move(chosen,'hand')
  self.resolve();self.shuffled(p);self.move('source','graveyard')
  if refs:self.offer(refs,{self.cards[r][0] for r in refs} if hellbent else {'Grizzly Bears'})
 def dreams(self):
  p=self.actor;refs=list(self.zones[p]['library']);chosen=[]
  if refs:
   if self.x==1:chosen=[refs[0]]
   elif self.x==2:chosen=refs[:2]
   self.search(chosen)
   if len(chosen)>1 and p==0:
    self.choose(chosen[0]);self.done()
  for r in chosen:self.move(r,'hand')
  for r in chosen:self.move(r,'library')
  rest=[r for r in self.zones[p]['library'] if r not in chosen];self.zones[p]['library']=chosen+rest
  self.resolve();self.shuffled(p,ordered_prefix=len(chosen));self.move('source','graveyard')
 def gamble(self):
  p=self.actor;refs=list(self.zones[p]['library'])
  if refs:
   chosen=self.selected('Forest');self.search([chosen]);self.move(chosen,'hand')
  hand=list(self.zones[p]['hand']);assert len({self.cards[r][0] for r in hand})<=1
  if hand:self.move(hand[0],'graveyard')
  self.resolve();self.shuffled(p);self.move('source','graveyard')
 def uncage(self):
  p=self.actor;refs=list(self.zones[p]['library']);available=[r for r in refs if 'Creature' in self.oracle[self.cards[r][0]]['type_line'] and self.oracle[self.cards[r][0]]['cmc']==self.x];chosen=[]
  if self.x and self.mode not in ('decline','no_match'):
   for r in available:
    if self.cards[r][0] not in {self.cards[c][0] for c in chosen}:chosen.append(r)
    if len(chosen)==self.x or self.mode=='distinct_decline':break
  if self.x and refs:
   self.search(chosen)
   if len(chosen)<self.x:self.done()
  for r in chosen:self.move(r,'hand')
  self.resolve();self.shuffled(p);self.move('source','graveyard')
  if self.mode=='distinct_decline':
   remaining=[r for r in refs if r not in chosen];eligible={self.cards[r][0] for r in remaining if 'Creature' in self.oracle[self.cards[r][0]]['type_line'] and self.oracle[self.cards[r][0]]['cmc']==self.x and self.cards[r][0] not in {self.cards[c][0] for c in chosen}};self.offer(remaining,eligible)
 def perform(self):
  p=self.actor
  if self.mode=='short_fee':
   budget=ZERO if self.cid==QUEEN else [0,0,0,1,0,0] if self.cid==UNCAGE else [0]*6;self.mana(p,budget,True);self.emit('refresh');self.emit('cast','source',value=0);self.emit('assert_unused_choices',value=0);self.mana(p,budget);self.mana(p,write=True);return
  if self.mode=='hexproof_opponent':
   self.mana(p,self.fee(),True);self.emit('refresh');self.emit('can_cast','source',value=0);self.mana(p,write=True);return
  self.paid_cast()
  if self.mode.startswith('countered'):self.reply();return
  {QUEEN:self.queen,COLLUSION:self.collusion,ESTATES:self.estates,GIFTS:self.gifts,INFERNAL:self.infernal,DREAMS:self.dreams,GAMBLE:self.gamble,UNCAGE:self.uncage}[self.cid]()
 def play(self):
  super().play()
  if self.mode=='off_turn':
   first=list(self.steps[0]);first[4]=self.foe;self.steps[0]=tuple(first)

def shaped_steps(raw):
 for row,d in zip(raw,basic_steps(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op in ('choose_x','choose_number','choose_payment'):d=dict(op=op,player=p,value=v)
  elif op=='present_ai_dialogs':d=dict(op=op,value=v)
  yield d
def expand(name,csvid,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows)
 if csvid!=s['csvid']:raise ValueError('changed tutor CSVID')
 names={r['csvid']:n for n,r in rows.items() if r['kind']=='card'};out=[]
 for v in selected:
  mode,p=v.rsplit('_',1);b=Scene(rows[name],int(p),mode,rows,oracle);b.play();setup=[]
  for ref,player,z,cid,state in b.setup:
   item=dict(ref=ref,player=player,zone=tuple(ZONE)[z],name=names[cid])
   if state:item['state']=['tapped']
   setup.append(item)
  out.append(dict(name=f'{LABEL}_{csvid}_{v}',card=name,fixture='empty_main',seed=SEED,setup=setup,steps=list(shaped_steps(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS.get(csvid,[]))))
 return out

# Additive released followers. Existing pilot Scene/metadata stay exact.
PILOT_MODES=dict(MODES)
INTUITION,JARAD,PACK,RITES,SAFE,SHARD,THREE,TITHE,WEIRD,REALMS,BEHOLD,SECRET=3177,12759,4728,5677,9663,10205,7986,2799,6317,11027,15750,16793
FOLLOWER_MODES={
 INTUITION:('three_creatures','three_noncreatures','short_library','one_card','empty_library','off_turn','hexproof_opponent','short_fee','countered'),
 JARAD:('two_creatures','one_creature','decline','one_then_decline','no_match','empty_library','same_name','short_fee','countered'),
 PACK:('three_matches','one_match','opponent_target','decline','no_match','empty_library','target_lost','short_fee','countered'),
 RITES:('discard_one','discard_two_empty','zero','no_hand','empty_library','short_fee','countered'),
 SAFE:('forest_green','plains_white','nonbasic_forest','nonbasic_plains','decline','no_match','empty_library','short_fee','countered','both_types'),
 SHARD:('four_types','nonbasic_types','missing_types','decline_all','empty_library','short_fee','countered'),
 THREE:('three_auras','one_aura','distinct_decline','decline','no_match','empty_library','short_fee','countered'),
 TITHE:('more_lands','equal_lands','fewer_foe_lands','extra_declined','nonbasic_plains','empty_library','hexproof_opponent','short_fee','countered'),
 WEIRD:('both_search','human_declines','one_each','zero','empty_libraries','short_fee','countered'),
 REALMS:('four_lands','three_lands','two_lands','one_land','zero_found','duplicate_decline','empty_library','short_fee','countered','off_turn','opponent_hexproof'),
 BEHOLD:('discard_hand','no_hand','short_library','empty_library','typed_any','short_fee','countered'),
 SECRET:('two_matches','one_match','decline','no_match','empty_library','land_only','foe_only','short_fee','countered'),
}
MODES.update(FOLLOWER_MODES)
GAPS.update({
 INTUITION:['AI library picking/opponent split identities are constrained to one name. No AI strategy is asserted. Human cast/library selection and human opposing split use actual offers. Printed target availability is independently checked against real opponent hexproof.'],
 JARAD:['Two desired typed selections are real consumed intents. Up-to searches may decline; one selected card goes hand and the other grave, not an invented mandatory hidden-zone find.'],
 PACK:['The live target supplies its actual name; source, selected copies and opposing target owners are independently observed. Native destroy exercises loss before resolution without forged target flags.'],
 RITES:['Real discard_policy answers only the native discard prompt and asserts the number of actual selections. Current source hcc=0 omits that prompt; positive discard/effect expectations remain Oracle-correct. One-card positive uses one actual land intent; two-card discard uses an empty library to avoid dependent absent selectors. No unused plan or AI strategy is a rules signature.'],
 SAFE:['Both actual hybrid colors are paid with uniquely affordable pools. Nonbasic land subtypes are pinned; a land with both Forest and Plains counts as one card.'],
 SHARD:['Each of the four subtype searches has its own actual choice or legal Done. A dual land is moved once, never counted twice. Typed find expectations require real input.'],
 THREE:['Distinct Aura names and unaffected library suffix remain correct even though native code removes extra deck cards. Non-Aura enchantments and duplicate names are independent foils.'],
 TITHE:['Real land counts determine the optional second Plains. Printed opponent targeting is independently checked with hexproof; current untargeted native positive casts receive no invented player intent.'],
 WEIRD:['Human player0 chooses Search or Pass through the actual menu. AI player1 naturally searches; its optional preference is not forced or treated as a bug. Both players desired finds use real selectors. One printed shuffle per searching player is observed; no normalization of duplicate native shuffles.'],
 REALMS:['Whole untargeted opponent-split land search uses actual named choices. Opponent hexproof correctly does not prevent this spell. No reveal-render or intra-resolution shuffle timing claim.'],
 BEHOLD:['All logical hand cards besides the pending paid source are discarded. Actual unrestricted finds and independent hand/graveyard/library counts are observed. No forced typed hidden-zone finds.'],
 SECRET:['Actual own graveyard nonland target is selected in the cast window. Final exile, same-name search and source destinations are observed. Native exiles after tutoring, so exact intra-resolution exile-before-search ordering remains an explicit observer gap; final receipts do not claim that ordering.'],
})
_PilotScene=Scene
class Scene(_PilotScene):
 def configure(self):
  if self.cid in PILOT_MODES:return super().configure()
  cid,mode,p=self.cid,self.mode,self.actor;self.target=self.foe;self.x=0 if mode=='zero' else 1 if mode=='one_each' else 2;self.buyback=False
  if cid==INTUITION:
   name='Spellbook' if mode=='three_noncreatures' else 'Grizzly Bears';n=0 if mode=='empty_library' else 1 if mode=='one_card' else 2 if mode=='short_library' else 3;deck=[name]*n
  elif cid==JARAD:
   deck=[] if mode=='empty_library' else ['Spellbook','Forest','Island'] if mode=='no_match' else ['Grizzly Bears','Forest','Spellbook'] if mode=='one_creature' else ['Grizzly Bears','Forest','Grizzly Bears','Spellbook'] if mode=='same_name' else ['Grizzly Bears','Forest','Walking Corpse','Spellbook','Mountain']
  elif cid==PACK:
   owner=self.foe if mode=='opponent_target' else p;self.add('mark','Grizzly Bears',owner,'battlefield')
   deck=[] if mode=='empty_library' else ['Walking Corpse','Forest','Spellbook'] if mode=='no_match' else ['Grizzly Bears','Walking Corpse','Forest'] if mode=='one_match' else ['Grizzly Bears','Grizzly Bears','Grizzly Bears','Walking Corpse','Forest']
  elif cid==RITES:
   n=0 if mode=='no_hand' else 2 if mode=='discard_two_empty' else 1;self.hand(p,['Divination']*n,prefix='discard')
   deck=[] if mode in ('empty_library','discard_two_empty') else ['Forest','Hallowed Fountain','Spellbook','Mountain','Island']
  elif cid==SAFE:
   deck=[] if mode=='empty_library' else ['Island','Spellbook','Mountain'] if mode=='no_match' else ['Temple Garden','Forest','Plains','Island','Spellbook'] if mode=='both_types' else ['Forest','Plains','Temple Garden','Hallowed Fountain','Island','Spellbook']
  elif cid==SHARD:deck=[] if mode=='empty_library' else ['Plains','Forest','Spellbook'] if mode=='missing_types' else ['Hallowed Fountain','Island','Swamp','Mountain','Forest','Spellbook'] if mode=='nonbasic_types' else ['Plains','Island','Swamp','Mountain','Forest','Spellbook']
  elif cid==THREE:
   deck=[] if mode=='empty_library' else ['Fervor','Spellbook','Forest'] if mode=='no_match' else ['Holy Strength','Forest','Spellbook'] if mode=='one_aura' else ['Holy Strength','Forest','Holy Strength','Unholy Strength','Rancor','Island','Spellbook'] if mode=='distinct_decline' else ['Holy Strength','Forest','Divination','Unholy Strength','Mountain','Island','Swamp','Rancor','Spellbook','Walking Corpse','Fervor']
  elif cid==TITHE:
   own=2 if mode in ('equal_lands','fewer_foe_lands') else 1;foe=1 if mode=='fewer_foe_lands' else 2
   for i in range(own):self.add(f'land{i}','Forest',p,'battlefield',1)
   for i in range(foe):self.add(f'foe_land{i}','Mountain',self.foe,'battlefield',1)
   deck=[] if mode=='empty_library' else ['Hallowed Fountain','Plains','Forest','Spellbook'] if mode=='nonbasic_plains' else ['Plains','Plains','Forest','Spellbook']
  elif cid==WEIRD:deck=[] if mode=='empty_libraries' else ['Grizzly Bears','Walking Corpse','Forest','Spellbook']
  elif cid==REALMS:deck=[] if mode=='empty_library' else ['Forest','Forest','Island','Swamp','Mountain','Grizzly Bears','Spellbook']
  elif cid==BEHOLD:
   if mode!='no_hand':self.hand(p,['Grizzly Bears','Divination'],prefix='discard')
   deck=[] if mode=='empty_library' else ['Forest','Spellbook'] if mode=='short_library' else ['Forest','Spellbook','Divination','Mountain','Island']
  else:
   deck=[] if mode=='empty_library' else ['Walking Corpse','Spellbook','Forest','Mountain'] if mode=='no_match' else ['Grizzly Bears','Spellbook','Forest'] if mode=='one_match' else ['Grizzly Bears','Grizzly Bears','Spellbook','Forest','Mountain']
   if mode not in ('land_only','foe_only'):self.add('grave_target','Grizzly Bears',p,'graveyard')
   if mode=='land_only':self.add('land_grave','Forest',p,'graveyard')
  self.deck(p,deck);self.deck(self.foe,[] if cid==WEIRD and mode=='empty_libraries' else ['Grizzly Bears','Walking Corpse','Plains','Spellbook'] if cid==WEIRD else ['Plains','Forest','Swamp','Island'])
  for q in (0,1):
   if cid!=SECRET or q!=p:self.add(f'old_grave{q}','Hill Giant',q,'graveyard')
   self.add(f'old_exile{q}','Ornithopter',q,'exile')
  if cid==SECRET:self.add('foe_grave_target','Grizzly Bears',self.foe,'graveyard')
  if mode in ('hexproof_opponent','opponent_hexproof'):self.add('hexproof','Leyline of Sanctity',self.foe,'battlefield')
  if mode.startswith('countered'):self.add('reply','Counterspell',self.foe,'hand')
 def fee(self):
  if self.cid==SAFE:return [0,0,0,0,0,1] if self.mode in ('plains_white','nonbasic_plains') else [0,0,0,1,0,0]
  if self.cid==WEIRD:return [self.x,0,0,2,0,0]
  return super().fee()
 def paid_cast(self):
  if self.cid in PILOT_MODES:return super().paid_cast()
  p=self.actor;self.mana(p,self.fee(),True);self.emit('refresh');self.emit('require_can_cast','source',value=1)
  if self.cid==PACK:self.emit('choose_target','mark',player=p)
  elif self.cid==SECRET:self.choose('grave_target')
  elif self.cid==WEIRD:self.emit('choose_x',player=p,value=self.x)
  self.emit('cast','source',value=1);self.emit('assert_unused_choices',value=0);self.move('source','stack');self.emit('require_card','source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana(p)
 def plan_typed(self,chosen,maximum,refs=None,player=None):
  p=self.actor if player is None else player;refs=list(self.zones[p]['library']) if refs is None else refs
  for r in chosen:self.choose(r,player=p)
  if len(chosen)<maximum and len(refs)>len(chosen):self.done(p)
 def finish_search(self):self.resolve();self.shuffled(self.actor);self.move('source','graveyard')
 def intuition(self):
  p=self.actor;refs=list(self.zones[p]['library'])
  if p==0:
   for r in refs:self.choose(r)
  if refs and self.foe==0:self.choose(refs[0],player=0)
  for i,r in enumerate(refs):self.move(r,'hand' if i==0 else 'graveyard')
  self.finish_search()
 def jarad(self):
  refs=list(self.zones[self.actor]['library']);eligible=[r for r in refs if 'Creature' in self.oracle[self.cards[r][0]]['type_line']];chosen=[] if self.mode in ('decline','no_match') else eligible[:1] if self.mode in ('one_creature','one_then_decline') else eligible[:2]
  remaining=list(refs)
  for i in range(2):
   if i<len(chosen):self.choose(chosen[i]);remaining.remove(chosen[i]);self.move(chosen[i],'hand' if i==0 else 'graveyard')
   elif remaining:self.done()
  self.finish_search()
 def pack_hunt(self):
  if self.mode=='target_lost':self.emit('destroy','mark');self.move('mark','graveyard');self.resolve();self.move('source','graveyard');return
  refs=list(self.zones[self.actor]['library']);chosen=[] if self.mode=='decline' else [r for r in refs if self.cards[r][0]=='Grizzly Bears'][:3]
  self.plan_typed(chosen,3,refs)
  for r in chosen:self.move(r,'hand')
  self.finish_search()
 def rites(self):
  p=self.actor;discard=list(self.zones[p]['hand']);positive=self.mode not in ('zero','no_hand');chosen=[next(r for r in self.zones[p]['library'] if self.cards[r][0]=='Forest')] if positive and self.zones[p]['library'] else []
  self.emit('discard_policy',value=1 if positive else 0)
  if not positive and discard:self.choose(discard[0],optional=True)
  if positive:
   for r in chosen:self.choose(r)
  elif self.zones[p]['library']:self.choose(self.zones[p]['library'][0],optional=True)
  for r in discard if positive else []:self.move(r,'graveyard')
  for r in chosen:self.move(r,'hand')
  self.resolve();self.emit('assert_discard_choices',value=len(discard) if positive else 0);self.emit('discard_policy',value=0);self.shuffled(p);self.move('source','graveyard')
 def safewright(self):
  refs=list(self.zones[self.actor]['library']);desired={'plains_white':'Plains','nonbasic_forest':'Temple Garden','nonbasic_plains':'Hallowed Fountain','both_types':'Temple Garden'}.get(self.mode,'Forest');chosen=[] if self.mode in ('decline','no_match') or not refs else [self.selected(desired)]
  self.plan_typed(chosen,1,refs)
  for r in chosen:self.move(r,'hand')
  self.finish_search()
 def shard(self):
  remaining=list(self.zones[self.actor]['library'])
  for subtype in ('Plains','Island','Swamp','Mountain'):
   eligible=[r for r in remaining if subtype in self.oracle[self.cards[r][0]]['type_line']];chosen=eligible[:1] if self.mode!='decline_all' else []
   if chosen:self.choose(chosen[0]);remaining.remove(chosen[0]);self.move(chosen[0],'hand')
   elif remaining:self.done()
  self.finish_search()
 def three_dreams(self):
  refs=list(self.zones[self.actor]['library']);chosen=[];seen=set()
  if self.mode not in ('decline','no_match'):
   for r in refs:
    n=self.cards[r][0]
    if 'Aura' in self.oracle[n]['type_line'] and n not in seen:chosen.append(r);seen.add(n)
    if len(chosen)==3 or self.mode=='distinct_decline' and chosen:break
  self.plan_typed(chosen,3,refs)
  for r in chosen:self.move(r,'hand')
  self.finish_search()
 def tithe(self):
  p=self.actor;refs=list(self.zones[p]['library']);maximum=1+int(len(self.zones[self.foe]['battlefield'])>len(self.zones[p]['battlefield']));chosen=[r for r in refs if 'Plains' in self.oracle[self.cards[r][0]]['type_line']][:1 if self.mode=='extra_declined' else maximum]
  self.plan_typed(chosen,maximum,refs)
  for r in chosen:self.move(r,'hand')
  self.finish_search()
 def weird(self):
  for p in (self.actor,self.foe):
   searching=not(p==0 and self.mode=='human_declines')
   if p==0:self.emit('choose_dialog',player=0,value=0 if searching else 1)
   if searching:
    refs=list(self.zones[p]['library']);chosen=[r for r in refs if 'Creature' in self.oracle[self.cards[r][0]]['type_line']][:self.x]
    self.plan_typed(chosen,self.x,refs,player=p)
    for r in chosen:self.move(r,'hand')
    self.shuffled(p)
  self.resolve();self.move('source','graveyard')
 def realms(self):
  p=self.actor;refs=list(self.zones[p]['library']);maximum={'three_lands':3,'two_lands':2,'one_land':1,'zero_found':0,'duplicate_decline':1}.get(self.mode,4);chosen=[];seen=set()
  for r in refs:
   n=self.cards[r][0]
   if 'Land' in self.oracle[n]['type_line'] and n not in seen and len(chosen)<maximum:chosen.append(r);seen.add(n)
  self.plan_typed(chosen,4,refs)
  if len(chosen)>2:
   grave=[chosen[-1],chosen[0]]
   for r in grave:self.choose(r,player=self.foe)
  else:grave=chosen
  for r in chosen:self.move(r,'graveyard' if r in grave else 'hand')
  self.finish_search()
 def behold(self):
  p=self.actor
  if p==0:
   for r in self.zones[p]['hand']:self.choose(r)
  for r in list(self.zones[p]['hand']):self.move(r,'graveyard')
  refs=list(self.zones[p]['library']);chosen=refs[:3];self.plan_typed(chosen,3,refs)
  for r in chosen:self.move(r,'hand')
  self.finish_search()
 def secret(self):
  p=self.actor;refs=list(self.zones[p]['library']);chosen=[] if self.mode=='decline' else [r for r in refs if self.cards[r][0]=='Grizzly Bears']
  for r in chosen:self.choose(r)
  if len(refs)>len(chosen):self.done()
  for r in chosen:self.move(r,'hand')
  self.move('grave_target','exile');self.finish_search()
 def perform(self):
  if self.cid in PILOT_MODES:return super().perform()
  p=self.actor
  if self.mode=='short_fee':self.mana(p,write=True);self.emit('refresh');self.emit('cast','source',value=0);self.emit('assert_unused_choices',value=0);self.mana(p);return
  if self.mode=='hexproof_opponent' or self.cid==SECRET and self.mode in ('land_only','foe_only'):
   self.mana(p,self.fee(),True);self.emit('refresh');self.emit('can_cast','source',value=0);self.mana(p,write=True);return
  self.paid_cast()
  if self.mode=='countered':self.reply();return
  {INTUITION:self.intuition,JARAD:self.jarad,PACK:self.pack_hunt,RITES:self.rites,SAFE:self.safewright,SHARD:self.shard,THREE:self.three_dreams,TITHE:self.tithe,WEIRD:self.weird,REALMS:self.realms,BEHOLD:self.behold,SECRET:self.secret}[self.cid]()
_pilot_shaped_steps=shaped_steps
def shaped_steps(raw):
 for row,d in zip(raw,_pilot_shaped_steps(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op=='choose_target':d=dict(op=op,ref=ref,player=p)
  elif op=='destroy':d=dict(op=op,ref=ref)
  elif op in ('discard_policy','assert_discard_choices'):d=dict(op=op,value=v)
  yield d
