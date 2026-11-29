"""Real paid activations, independent typed costs and draw/zone riders."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import json
from recipes import cost_from_oracle
from hand_and_library_choice_spells_recipes import _CalibratedScene as Board,exact,shaped_steps as base_shapes
FAMILY='activated_draw_selection_riders';LABEL='ActivatedDrawSelectionRidersRecipe';SEED=9019
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json');ZONE=dict(hand=0,battlefield=1,library=2,graveyard=3,exile=4);ZERO=(0,)*6
AZAMI,CANDLES,DAKRA,KEEPER,AUGUR,STOCKPILE,ATLAS,HUMBLE=7160,8494,13864,3505,6714,14139,19088,14571
MODES={AZAMI:('self_wizard','other_wizard','two_wizards','foe_wizard','nonwizard','short_cast','countered'),CANDLES:('nonmatch','match','foe_match','one_card','short_fee','tapped_again','source_lost','short_cast','countered'),DAKRA:('mill','draw','off_turn','short_fee','sick','tapped_again','short_cast','countered'),KEEPER:('boundary_two','boundary_one','own_more','hand_changes','short_fee','sick','short_cast','countered'),AUGUR:('own_artifact','own_nonartifact','foreign_nonartifact','foreign_artifact','repeat','short_fee','sick','short_cast','countered'),STOCKPILE:('zombie','nonzombie','noncreature','repeat','source_lost','short_fee','short_cast','countered'),ATLAS:('three_same','two_same','mixed_names','opponent_only','off_turn','short_fee','tapped_again','short_cast','countered'),HUMBLE:('give_control','source_lost','off_turn','sick','short_cast','countered')}
CONTROLS={AZAMI:'self_wizard_0',CANDLES:'nonmatch_0',DAKRA:'mill_0',KEEPER:'boundary_two_0',AUGUR:'own_artifact_0',STOCKPILE:'zombie_0',ATLAS:'three_same_0',HUMBLE:'give_control_0'}
GAPS={cid:['Whole pinned Oracle/registry and substantive source callback. Actual legal main-phase paid source entry, real activation fee/target/tap/discard and independent owner hand/library/grave/exile outcomes; no fake events/history/counters/ownership/keyword or resource rewards.','Explicit ordered operations and five fresh seeded/unforced processes. Snapshot suffix repeats actual paid actions; finite adequate libraries avoid unobservable terminal draw exits. Actual source guard failures stop before dependent choices and do not claim unexecuted tails.','Both seats with real scheduled turn/untap upkeep when tap-symbol sickness requires maturity. Source-qualified human choices and homogeneous legal AI hands; never baseline AI strategy, unused plans, wrong-actor intent or observer sentinel.'] for cid in MODES}
GAPS[AZAMI]+=['Wizard is a non-target cost selector, not a tap-symbol ability: newly entered source Wizard can pay, another own Wizard can pay, foreign/non-Wizard/tapped foils remain ineligible. Actual chosen cost creature tapped and one card drawn.']
GAPS[CANDLES]+=['Native show_deck requests one information-only Zone display for the source controller; one real Done is queued. Printed same-name predicate uses own grave, opponent-only foil. Zero-top draft remains held: native deck[-1] and terminal draw/result require a separately qualified action envelope, never inferred crash-known.']
GAPS[DAKRA]+=['Two source-controller DIALOG information notices precede the real Both player mill/ Both player draw decision; explicit source-backed ACK order, no speculative trial fallback. Both owner libraries/destinations are independent. Empty-library terminal draw and visual human knowledge cannot be certified by headless omniscience.']
GAPS[KEEPER]+=['Exactly two-card hand advantage is activation eligibility, not a continuing resolution count. Native duel helper automatically binds the only opponent; no unoffered target hint queued. Real instant draw while activation is pending changes hand size, then original legal activation still draws.']
GAPS[AUGUR]+=['Actual targeted player draws then discards a real selected card; only artifact discard untaps provider. Human hand choice is queued for the actual discarder, not assumed controller. The source applies an AI-controller land preference even to a foreign human picker: that foreign-artifact seat1 original draft is held rather than forcing a currently illegal selector or baselining strategy/protocol.']
GAPS[STOCKPILE]+=['Real1B paid and creature discarded as a cost before draw/token resolution. Zombie subtype controls actual tapped2/2blackZombie token; token identity/color/tapped and printed characteristics pinned independently from generic token bulk text. Dead tokens would cease rather than remain in settled grave. AI hands homogeneous; no forced optional preference.']
GAPS[ATLAS]+=['Three own same-name lands at activation; exact2/3,mixed names/opponent-only/offturn. Setup lands are real permanents, not permission/history setters; no actual land-play action depends on fixture allowance. Fee2/tap/source pending receipts then draw1.']
GAPS[HUMBLE]+=['Actual own-turn tap ability draws2 for activator before physical transfer to duel opponent. Native has no player target picker: printed target clause remains pinned, no unoffered target hint is invented; counter/target-hexproof interaction is a precise unavailable target-window draft. Rebind live source under opponent, then real paid Unsummon proves return to original owner hand and retires the temporary control attachment; raw invisible legacy presence is not a public permanent.']
@lru_cache(maxsize=1)
def pins():return json.loads(PROFILE.read_bytes())
def mode_seats(cid):
 for mode in MODES[cid]:
  for p in (0,1):
   if cid==AUGUR and mode=='foreign_artifact' and p==1:continue
   yield mode,p
def variants(s):return [f'{m}_{p}' for m,p in mode_seats(s['csvid'])]
def classify(record,cid):
 p=pins()['sources'].get(record.get('name'))
 if cid not in MODES or not p or p['registry']['csvid']!=cid or not exact(p['oracle'],record) or record.get('layout')!='normal':raise ValueError('whole pinned activated draw record required')
 return dict(csvid=cid,mana_cost=record['mana_cost'])
def spec(d,r):
 p=pins()['sources'].get(r.get('name'))
 if not p:raise ValueError('whole source required')
 s=classify(r,p['registry']['csvid']);v=d.get('variants')
 if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact whole activated draw declaration required')
 if type(v)is not list or not v or len(v)!=len(set(v)) or any(type(x)is not str for x in v) or set(v)-set(variants(s)):raise ValueError('distinct supported activated draw variants required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for n,p in pins()[group].items():
   if not exact(oracle.get(n),p['oracle']) or not exact(rows.get(n),p['registry']) or p['registry']['kind']!='card':raise ValueError('changed whole activated draw identity: '+n)
class Scene(Board):
 def __init__(self,*a,**kw):self.pools=[[0]*6 for _ in range(2)];self.tapped={};self.tokens={};super().__init__(*a,**kw)
 def configure(self):
  cid,p,m=self.cid,self.actor,self.mode
  for q in (0,1):
   top='Spellbook' if cid==AUGUR and m in ('own_artifact','foreign_artifact','repeat') else 'Forest';deck=[top] if cid==CANDLES and m=='one_card' else [top]*12
   if cid==AUGUR and p==1 and m in ('own_nonartifact','foreign_nonartifact') and q==(self.foe if m=='foreign_nonartifact' else p):deck[0]='Giant Growth'
   self.deck(q,deck);self.add('old_grave'+str(q),'Hill Giant',q,'graveyard');self.add('old_exile'+str(q),'Lightning Bolt',q,'exile')
  if cid==CANDLES and m in ('match','foe_match'):self.add('name_grave','Forest',p if m=='match' else self.foe,'graveyard')
  if cid==AZAMI:
   if m in ('other_wizard','two_wizards'):self.add('wizard','Prodigal Sorcerer',p,'battlefield')
   if m=='foe_wizard':self.add('foil','Prodigal Sorcerer',self.foe,'battlefield')
   if m=='nonwizard':self.add('foil','Grizzly Bears',p,'battlefield')
  if cid==KEEPER:
   self.hand(self.foe,['Forest']*(1 if m=='boundary_one' else 3 if m=='hand_changes' else 2));self.hand(p,['Forest']*3 if m=='own_more' else [])
   if m=='hand_changes':self.add('draw_response','Ancestral Recall',p,'hand')
  if cid==STOCKPILE:
   self.hand(p,['Forest'] if m=='noncreature' else ['Scathe Zombies' if m in ('zombie','repeat','source_lost') else 'Grizzly Bears']*(2 if m=='repeat' else 1),prefix='cost')
  if cid==ATLAS:
   for i,name in enumerate(['Forest']*2 if m=='two_same' else ['Forest','Forest','Mountain'] if m=='mixed_names' else ['Forest']*3):self.add('land'+str(i),name,self.foe if m=='opponent_only' else p,'battlefield',1);self.tapped['land'+str(i)]=1
  if m=='source_lost':self.add('response','Unsummon' if cid==HUMBLE else 'Disenchant',p,'hand')
  if cid==HUMBLE and m=='give_control':self.add('return','Unsummon',p,'hand')
  if m=='countered':self.add('reply','Counterspell',self.foe,'hand')
 def pool(self,p,v=None,write=False):
  if write:self.pools[p]=list(ZERO if v is None else v)
  for c,n in enumerate(self.pools[p] if v is None else v):self.emit('set_mana' if write else 'assert_mana',player=p,color=c,value=n)
 def stats(self):
  for r,(n,p,z) in self.cards.items():
   if z!='battlefield' or r in self.tokens:continue
   self.emit('assert_card',r,prop='tapped',value=self.tapped.get(r,0))
   if 'Creature' in self.oracle[n]['type_line']:
    for prop in ('power','toughness'):self.emit('assert_card',r,prop=prop,value=int(self.oracle[n][prop]))
  for r,(a,b,color) in self.tokens.items():
   n,p,z=self.cards[r]
   if z=='battlefield':
    for prop,value in (('power',a),('toughness',b),('color',color),('token',1),('tapped',1)):self.emit('assert_matching_permanents',player=p,index=self.id(r),prop=prop,value=value)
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
 def cast(self,ref='source',target=None,response=False,denied=False,stack=1):
  n,p,_=self.cards[ref];fee=list(cost_from_oracle(self.oracle[n]));budget=list(fee)
  if denied:budget[next((i for i,v in enumerate(fee) if i and v),0)]-=1
  self.pool(p,budget,True);self.emit('refresh')
  if not denied and not response and not any(k in self.oracle[n]['type_line'] for k in ('Creature','Artifact')):self.emit('require_can_cast',ref,value=1)
  if target is not None:self.emit('choose_player' if isinstance(target,int) else 'choose_target','' if isinstance(target,int) else target,player=p,value=target if isinstance(target,int) else 0)
  self.emit('cast_response' if response else 'cast',ref,value=int(not denied));self.emit('assert_unused_choices',value=0)
  if denied:self.pool(p,budget);self.pool(p,write=True);return
  self.pools[p]=[a-b for a,b in zip(budget,fee)];self.move(ref,'stack');self.emit('require_card',ref,prop='in_hand',value=0);self.pool(p);self.emit('assert_stack',value=stack)
 def source(self):
  self.cast(denied=self.mode=='short_cast')
  if self.mode=='short_cast':return False
  if self.mode=='countered':self.emit('announce_spell','source');self.cast('reply',response=True,stack=2);self.emit('resolve_response');self.emit('assert_unused_choices',value=0);self.move('reply','graveyard');self.move('source','graveyard');return False
  self.resolve();self.move('source','battlefield');self.tapped['source']=0;self.stats();return True
 def tick(self,p):
  self.emit('advance_scheduled_turn',value=p);self.emit('untap_step',player=p);self.emit('upkeep_step',player=p)
  for r,(n,q,z) in self.cards.items():
   if q==p and z=='battlefield':self.tapped[r]=0
  self.emit('turn',player=p);self.emit('refresh')
 def mature(self):self.tick(self.foe);self.tick(self.actor)
 def fee(self):return [4,0,0,0,0,0] if self.cid==CANDLES else [0,0,1,0,0,0] if self.cid in (DAKRA,KEEPER) else [1,0,0,0,0,0] if self.cid==AUGUR else [1,1,0,0,0,0] if self.cid==STOCKPILE else [2,0,0,0,0,0] if self.cid==ATLAS else list(ZERO)
 def pending(self,target=None,cost_ref=None,short=False,expected=True):
  p=self.actor;fee=self.fee();budget=list(fee)
  if short:budget[next((i for i,v in enumerate(fee) if i and v),0)]-=1
  self.pool(p,budget,True);self.emit('refresh');self.emit('require_can_activate','source',value=int(expected))
  if not expected:self.pool(p);self.pool(p,write=True);return False
  if target is not None:self.emit('choose_player' if isinstance(target,int) else 'choose_target','' if isinstance(target,int) else target,player=p,value=target if isinstance(target,int) else 0)
  if cost_ref is not None:
   if p==1 and self.mode=='nonzombie':self.done(p) # Actual optional Zombie-only prefilter has no eligible card; source resets Creature then retries.
   self.choose(cost_ref,player=p)
  self.emit('activate','source',value=1);self.emit('assert_unused_choices',value=0);self.pools[p]=[a-b for a,b in zip(budget,fee)]
  if self.cid==AZAMI:self.tapped[target]=1
  elif self.cid!=STOCKPILE:self.tapped['source']=1
  if cost_ref is not None:self.move(cost_ref,'graveyard')
  self.pool(p);self.emit('assert_stack',value=1);self.stats()
  if cost_ref is not None:
   self.emit('assert_zone_multiplicity',player=p,zone='graveyard',index=self.id(cost_ref),value=sum(self.id(r)==self.id(cost_ref) for r in self.zones[p]['graveyard']))
  self.emit('assert_zone',player=p,zone='hand',value=len(self.zones[p]['hand']));return True
 def spawn(self):
  r='token'+str(len(self.tokens));self.cards[r]=('Zombie',self.actor,'battlefield');self.zones[self.actor]['battlefield'].append(r);self.tokens[r]=(2,2,2);self.tapped[r]=1
 def move_to_owner(self,ref,z):
  n,p,old=self.cards[ref]
  if old in ZONE:self.zones[p][old].remove(ref)
  self.cards[ref]=(n,self.actor,z);self.zones[self.actor][z].append(ref)
 def effect(self):
  cid,p,m=self.cid,self.actor,self.mode
  if cid==CANDLES:
   self.done(p);r=self.zones[p]['library'][0];same=any(self.id(g)==self.id(r) for g in self.zones[p]['graveyard']);self.move(r,'graveyard' if same else 'hand')
  elif cid==DAKRA:
   self.emit('choose_dialog',player=p,value=0);self.emit('choose_dialog',player=p,value=0);self.emit('choose_dialog',player=p,value=0 if m in ('mill','off_turn','tapped_again') else 1)
   for q in (0,1):
    if m in ('mill','off_turn','tapped_again'):self.move(self.zones[q]['library'][0],'graveyard')
    else:self.draw(q,1)
  elif cid==AUGUR:
   q=self.foe if m.startswith('foreign_') else p;r=self.draw(q,1)[0]
   self.choose(r,player=q)
   if 'Artifact' in self.oracle[self.cards[r][0]]['type_line']:self.tapped['source']=0
   self.move(r,'graveyard')
  elif cid==STOCKPILE:
   self.draw(p,1)
   if m in ('zombie','repeat','source_lost'):self.spawn()
  else:self.draw(p,2 if cid==HUMBLE else 1)
 def transfer_humble(self):
  if self.cards['source'][2]!='battlefield':return
  n,q,z=self.cards['source'];self.zones[q][z].remove('source');self.cards['source']=(n,self.foe,z);self.zones[self.foe][z].append('source');self.emit('bind_permanent_copy','source',player=self.foe,index=0,value=self.cid);self.emit('assert_zone_multiplicity',player=self.foe,zone='battlefield',index=self.cid,value=1);self.emit('assert_zone_multiplicity',player=self.actor,zone='battlefield',index=self.cid,value=0);self.emit('assert_card','source',prop='tapped',value=1)
 def do_ability(self):
  cid,p,m=self.cid,self.actor,self.mode
  deny=m in ('short_fee','sick') or cid==KEEPER and m in ('boundary_one','own_more') or cid==ATLAS and m in ('two_same','mixed_names','opponent_only') or cid==STOCKPILE and m=='noncreature' or cid==HUMBLE and m=='off_turn'
  if deny:self.pending(short=m=='short_fee',expected=False);return
  if cid==AZAMI:
   refs=['wizard','source'] if m=='two_wizards' else ['wizard'] if m=='other_wizard' else ['source']
   for r in refs:self.pending(target=r);self.effect();self.resolve()
   if m in ('foe_wizard','nonwizard'):self.pending(expected=False)
   return
  target=self.foe if m.startswith('foreign_') else p if cid==AUGUR else None
  costs=list(self.zones[p]['hand']) if cid==STOCKPILE else [None]
  for i in range(2 if m=='repeat' else 1):
   self.pending(target=target,cost_ref=costs[i] if cid==STOCKPILE else None)
   if m=='hand_changes':self.cast('draw_response',target=p,stack=2);self.draw(p,3);self.move('draw_response','graveyard')
   if m=='source_lost':
    self.cast('response',target='source',stack=2);self.move_to_owner('source','hand') if cid==HUMBLE else self.move('source','graveyard');self.move('response','graveyard')
   self.effect();self.resolve()
   if cid==HUMBLE:self.transfer_humble()
  if m=='tapped_again':self.pending(expected=False)
  if cid==HUMBLE and m=='give_control':
   self.cast('return',target='source');self.resolve();self.move('return','graveyard');self.move_to_owner('source','hand')
 def perform(self):
  if not self.source():return
  if self.cid in (DAKRA,KEEPER,AUGUR,HUMBLE) and self.mode!='sick':self.mature()
  if self.mode=='off_turn':self.tick(self.foe)
  self.do_ability()
 def play(self):
  self.emit('turn',player=self.actor);self.emit('present_ai_dialogs',value=1);self.emit('observe_search_filters',value=1)
  for p in (0,1):self.pool(p,write=True)
  self.emit('refresh');self.receipt();self.emit('capture');a=len(self.steps);self.perform();self.receipt();suffix=list(self.steps[a:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(suffix);self.emit('assert_recorded_state')
def shaped_steps(raw):
 for row,d in zip(raw,base_shapes(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op=='choose_target':d=dict(op=op,ref=ref,player=p)
  elif op in ('activate','can_activate','require_can_activate'):d=dict(op=op,ref=ref,value=v)
  elif op in ('untap_step','upkeep_step'):d=dict(op=op,player=p)
  elif op in ('present_ai_dialogs','advance_scheduled_turn'):d=dict(op=op,value=v)
  elif op=='assert_matching_permanents':d=dict(op=op,player=p,index=i,property=prop,value=v)
  elif op=='bind_permanent_copy':d=dict(op=op,ref=ref,player=p,index=i,value=v)
  yield d
def expand(name,csvid,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows)
 if s['csvid']!=csvid:raise ValueError('changed activated draw source')
 byid={r['csvid']:n for n,r in rows.items() if r['kind']=='card'};out=[]
 for v in selected:
  mode,p=v.rsplit('_',1);b=Scene(rows[name],int(p),mode,rows,oracle);b.play();setup=[]
  for ref,q,z,cid,state in b.setup:
   item=dict(ref=ref,player=q,zone=tuple(ZONE)[z],name=byid[cid])
   if state:item['state']=['tapped']
   setup.append(item)
  out.append(dict(name=f'{LABEL}_{csvid}_{v}',card=name,fixture='empty_main',seed=SEED,setup=setup,steps=list(shaped_steps(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[csvid])))
 return out

# Four additive whole-rule followers; calibrated pilot model remains unchanged.
PILOT_IDS=tuple(MODES)
ARCHIVE,IDLE,SLATE,LUSU=14245,9808,6267,4250
FOLLOWER_MODES={ARCHIVE:('other_grave','own_grave','empty_grave','multiple_graves','short_fee','short_cast','countered'),IDLE:('empty_hand','nonempty_hand','pending_draw','short_fee','short_cast','countered'),SLATE:('own_two','empty_hand','zero_creatures','opponent_only','count_changed','source_lost','short_fee','tapped_again','short_cast','countered'),LUSU:('main','upkeep','after_attackers','off_turn','sick','tapped_again','short_cast','countered')}
MODES.update(FOLLOWER_MODES)
FOLLOWER_CONTROLS={ARCHIVE:'other_grave_0',IDLE:'empty_hand_0',SLATE:'own_two_0',LUSU:'main_0'}
for cid in FOLLOWER_MODES:
 GAPS[cid]=['Whole pinned source Oracle/registry and substantive callback; real legal main-phase paid source cast, native activation costs and independently counted physical draw/library/hand/grave/exile destinations. No forged callbacks, counters, history, ownership or resource rewards.','Stable explicit serialization and actual snapshot replay. Adequate finite libraries; terminal draw/result envelope remains a precise original hold rather than an inferred crash or result-1 known. No raw Creature/Artifact cast affordability preflight or uncontrolled AI identity assumption.']
GAPS[ARCHIVE]+=['Actual generic2 and source exile cost precede real chosen own/opposing player grave shuffle; activator draws regardless of target player. Empty grave still has printed shuffle expectation. Homogeneous Forest library/grave allows exact independent destination/count receipts without asserting a guessed post-shuffle RNG order. Player-protection target-mask draft is held unless actual target selector legality can be observed, not raw can_cast.']
GAPS[IDLE]+=['Printed empty-hand condition is checked at resolution and is not an activation restriction. Concise both-seat nonempty-hand legal activation guards retain Oracle despite native admission filter. Real paid Jayemdae Tome activation above already-pending Idle draws the first card before Idle resolves; correct Idle adds no draw. Failed guards claim no unexecuted response/effect tails.']
GAPS[SLATE]+=['Actual generic4/tap/discard-entire-hand cost, including legal empty hand; human choices are real per-card Zone selections and AI cost hands homogeneous. Draw count is own current creatures at resolution, opposing creatures are foils. Actual Seal of Removal paid sacrifice/bounce reduces the count after costs; actual Seal of Cleansing sacrifice destroys the provider while its activation remains independently pending. No hand response spell is retained through the printed discard cost.']
GAPS[LUSU]+=['Actual tap-symbol sickness and own-turn before-attackers timing, using scheduled maturity and real upkeep window. A real attacker declaration creates the after-attackers denial window; actual unblocked combat then ends normally. Source is legendary and uses printed native activation; no manually forged phase/history flags.']
_PilotScene=Scene
class Scene(_PilotScene):
 def __init__(self,*a,**kw):self.shuffles=[0,0];super().__init__(*a,**kw)
 def configure(self):
  if self.cid in PILOT_IDS:return super().configure()
  cid,p,m=self.cid,self.actor,self.mode
  for q in (0,1):
   self.deck(q,['Forest']*12);self.add('old_exile'+str(q),'Lightning Bolt',q,'exile')
   if cid!=ARCHIVE:self.add('old_grave'+str(q),'Hill Giant',q,'graveyard')
   else:
    target=self.foe if m=='other_grave' else p
    for i in range(0 if q==target and m=='empty_grave' else 3 if q==target and m=='multiple_graves' else 1):self.add(f'grave{q}_{i}','Forest',q,'graveyard')
  if cid==IDLE:
   if m=='nonempty_hand':self.hand(p,['Giant Growth'])
   if m=='pending_draw':self.add('draw_artifact','Jayemdae Tome',p,'battlefield')
  if cid==SLATE:
   if m!='empty_hand':self.hand(p,['Forest','Forest'],prefix='discard_cost')
   own=0 if m in ('zero_creatures','opponent_only') else 2
   for i in range(own):self.add('own'+str(i),'Grizzly Bears' if i==0 else 'Ornithopter',p,'battlefield')
   for i in range(3 if m=='opponent_only' else 0 if m=='zero_creatures' else 1):self.add('foe'+str(i),'Hill Giant',self.foe,'battlefield')
   if m in ('count_changed','source_lost'):self.add('seal','Seal of Removal' if m=='count_changed' else 'Seal of Cleansing',p,'battlefield')
  if cid==LUSU and m=='after_attackers':self.add('attacker','Grizzly Bears',p,'battlefield')
  if m=='countered':self.add('reply','Counterspell',self.foe,'hand')
 def fee(self):
  if self.cid in PILOT_IDS:return super().fee()
  return [2,0,0,0,0,0] if self.cid in (ARCHIVE,IDLE) else [4,0,0,0,0,0] if self.cid==SLATE else list(ZERO)
 def receipt(self):
  start=len(self.steps);super().receipt()
  if self.cid==ARCHIVE:
   for i in range(start,len(self.steps)):
    s=self.steps[i]
    if s[0]=='assert_shuffle_count':self.steps[i]=s[:5]+(self.shuffles[s[4]],)+s[6:]
 def pending(self,target=None,cost_ref=None,short=False,expected=True):
  if self.cid==IDLE and expected:
   p=self.actor;fee=self.fee();self.pool(p,fee,True);self.emit('refresh');self.emit('require_can_activate','source',value=1);self.emit('activate','source',value=1);self.emit('assert_unused_choices',value=0);self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_stack',value=1);self.stats();self.emit('assert_zone',player=p,zone='hand',value=len(self.zones[p]['hand']));return True
  if self.cid not in (ARCHIVE,SLATE) or not expected:return super().pending(target,cost_ref,short,expected)
  p=self.actor;fee=self.fee();self.pool(p,fee,True);self.emit('refresh');self.emit('require_can_activate','source',value=1)
  if self.cid==ARCHIVE:self.emit('choose_player',player=p,value=target)
  else:
   costs=list(self.zones[p]['hand'])
   if p==0:
    for r in costs:self.choose(r,player=p)
  self.emit('activate','source',value=1);self.emit('assert_unused_choices',value=0);self.pools[p]=list(ZERO)
  if self.cid==ARCHIVE:self.move('source','exile');self.emit('assert_zone_multiplicity',player=p,zone='exile',index=self.cid,value=1)
  else:
   self.tapped['source']=1
   for r in costs:self.move(r,'graveyard')
   self.emit('assert_zone',player=p,zone='hand',value=0)
  self.pool(p);self.emit('assert_stack',value=1);self.stats();return True
 def seal_response(self,target):
  p=self.actor;self.emit('require_can_activate','seal',value=1);self.emit('choose_target',target,player=p);self.emit('activate','seal',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=2);self.move('seal','graveyard')
  if self.mode=='count_changed':self.move(target,'hand')
  else:self.move(target,'graveyard')
 def upkeep_ready(self):
  self.tick(self.foe);p=self.actor;self.emit('advance_scheduled_turn',value=p);self.emit('untap_step',player=p);self.emit('upkeep_step',player=p)
  for r,(n,q,z) in self.cards.items():
   if q==p and z=='battlefield':self.tapped[r]=0
  self.emit('refresh')
 def do_ability(self):
  if self.cid in PILOT_IDS:return super().do_ability()
  cid,p,m=self.cid,self.actor,self.mode
  if m in ('short_fee','sick','off_turn'):
   self.pending(short=m=='short_fee',expected=False);return
  if cid==ARCHIVE:
   target=self.foe if m=='other_grave' else p;self.pending(target=target)
   for r in list(self.zones[target]['graveyard']):self.move(r,'library')
   self.shuffles[target]+=1;self.draw(p,1);self.resolve()
  elif cid==IDLE:
   self.pending()
   if m=='pending_draw':
    fee=[4,0,0,0,0,0];self.pool(p,fee,True);self.emit('refresh');self.emit('require_can_activate','draw_artifact',value=1);self.emit('activate','draw_artifact',value=1);self.emit('assert_unused_choices',value=0);self.pools[p]=list(ZERO);self.tapped['draw_artifact']=1;self.pool(p);self.emit('assert_stack',value=2);self.draw(p,1)
   if not self.zones[p]['hand']:self.draw(p,1)
   self.resolve()
  elif cid==SLATE:
   self.pending()
   if m in ('count_changed','source_lost'):self.seal_response('own0' if m=='count_changed' else 'source')
   count=sum(owner==p and z=='battlefield' and 'Creature' in self.oracle[n]['type_line'] for n,owner,z in self.cards.values());self.draw(p,count);self.resolve()
   if m=='tapped_again':self.pending(expected=False)
  elif m=='after_attackers':
   self.emit('begin_attackers');self.emit('attack','attacker',value=1);self.tapped['attacker']=1;self.emit('finish_attackers');self.pending(expected=False);self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.life[self.foe]-=2;self.emit('end_combat')
  else:
   self.pending();self.draw(p,1);self.resolve()
   if m=='tapped_again':self.pending(expected=False)
 def perform(self):
  if self.cid in PILOT_IDS:return super().perform()
  if not self.source():return
  if self.cid==LUSU:
   if self.mode=='upkeep':self.upkeep_ready()
   elif self.mode!='sick':self.mature()
   if self.mode=='off_turn':self.tick(self.foe)
  self.do_ability()
_pilot_shaped_steps=shaped_steps
def shaped_steps(raw):
 for row,d in zip(raw,_pilot_shaped_steps(raw)):
  if row[0]=='attack':d=dict(op='attack',ref=row[1],value=row[5])
  yield d
