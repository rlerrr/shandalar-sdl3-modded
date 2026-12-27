"""Paid draw replacement/reveal compositions; Oracle destinations remain independent."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import json
from recipes import cost_from_oracle
from hand_and_library_choice_spells_recipes import _CalibratedScene as Board,exact,shaped_steps as inherited_shapes
FAMILY='draw_replacement_and_reveal_riders';LABEL='DrawReplacementAndRevealRidersRecipe';SEED=9017
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json');ZONE=dict(hand=0,battlefield=1,library=2,graveyard=3,exile=4);ZERO=(0,)*6
ABUNDANCE,SAGES,TOMORROW,SCRIVENER,PLAGIARIZE,LICH,RENEWAL,CRYPT=3686,10335,7582,13126,5860,19512,1913,2676
MODES={ABUNDANCE:('land','nonland','decline','first_land','natural_draw','opponent_draw','short_mana','countered'),SAGES:('mixed','all_creatures','no_creatures','short_two','empty_library','natural_draw','opponent_draw','short_mana','countered'),TOMORROW:('choose','alternate','short_two','short_one','empty_library','natural_draw','opponent_draw','short_mana','countered'),SCRIVENER:('empty','one_in_hand','draw_two','natural_draw','opponent_draw','short_mana','countered'),PLAGIARIZE:('opponent_draw','multiple','own_draw','expiry','natural_draw','short_mana','countered'),LICH:('choose','short_two','empty_library','indestructible','repeat_life','cleanup','opponent_draw','short_mana','countered'),RENEWAL:('creature_draw','noncreature_draw','death_return','foreign_owned_death','noncreature_foil','natural_draw','opponent_draw','short_mana','countered'),CRYPT:('pay','discard','noncreature','other_pay','other_discard','natural_draw','short_mana','countered')}
GAPS={cid:['Whole pinned Oracle/registry and substantive callback; real paid source/draw/selection/life/zone actions. Literal independent library identities, counts, destination, scope and riders; no draw-history/stat/callback/knowledge setters.','Explicit stable serialization, both controller seats, actual snapshot replay. Typed/card identity is asserted only for a consumed offered selection; present_ai_dialogs enables the native offered mode for either actual chooser. No strategy, unused-plan or protocol known.','Finite libraries for genuine draws; no result-1, terminal draw-step catch or unsupported multi-replacement ordering. Original terminal/ordering drafts remain explicit.'] for cid in MODES}
GAPS[ABUNDANCE]+=['Own optional Land/Nonland/Pass draw replacement; actual Human0 reveal notice and consumed bottom ordering. Direct no-match count+1 informational sentinel remains an original held draft; empty library safely replaces rather than draws.']
GAPS[SAGES]+=['All creature cards among actual top3 go to hand; other cards bottom in consumed order. Hand insertion order is not an Oracle obligation. Actual short/empty library replacement is not a draw or a draw-loss substitute.']
GAPS[TOMORROW]+=['Legendary source and real top3 mandatory choice; chosen card hand, rest bottom. Short/empty boundaries use actual bounded selectors; no compulsory hidden find without a consumed intent.']
GAPS[SCRIVENER]+=['Logical hand0 is measured after original/helper spell enters stack; pending raw hand instance is not a remaining hand card. First replacement draws2 and loses1, subsequent event rechecks real updated hand.']
GAPS[PLAGIARIZE]+=['Any target player is preserved in full Oracle. Native td.allowed_controller=opponent excludes self, but available player-target-aware admission probe is absent; raw can_cast is not that contract. Original legal self-target effect draft is held, never an illegal scripted target/harness known. Actual paid opponent draws redirect into caster own distinct library; own draw and cleanup contrasts are observed. Natural-draw theft after offturn casting is a driver-preparation gap: cast invalidates required upkeep/draw preparation, while advancing after an earlier cast runs cleanup and expires the effect. No fake preparation or repeated upkeep substitute.']
MODES[PLAGIARIZE]=tuple(m for m in MODES[PLAGIARIZE] if m!='natural_draw')
GAPS[LICH]+=['Actual Pay4life activation has no tap cost; tap is an effect, so a tapped source may pay again. Full Indestructible is proved by actual paid Murder survival and cleanup then actual second Murder death. No Doom Blade black-source illegal witness or keyword setter.']
GAPS[RENEWAL]+=['Own draw creature goes grave, noncreature genuinely draws; actual owned creature dies/returns hand including when controlled by opponent. Noncreature and opposing-draw foils remain. Global revealed-hand visual knowledge is a precise observer gap; fixture access to full hidden state does not prove what players saw.']
GAPS[CRYPT]+=['Global drawer receives the actual draw, then pays3life or discards that exact new creature. Actual player-stamped DIALOG chooser is drawer. Noncreature reveal message uses existing automatic information acknowledgment without a queued later DIALOG collision; visual information/knowledge remains unclaimed.']
@lru_cache(maxsize=1)
def pins():return json.loads(PROFILE.read_bytes())
def mode_seats(cid):
 for mode in MODES[cid]:
  for p in (0,1):yield mode,p
def variants(s):return [f'{m}_{p}' for m,p in mode_seats(s['csvid'])]
def classify(record,cid):
 pin=pins()['sources'].get(record.get('name'))
 if cid not in MODES or not pin or pin['registry']['csvid']!=cid or not exact(pin['oracle'],record) or record.get('layout')!='normal':raise ValueError('whole pinned draw-replacement record required')
 return dict(csvid=cid,mana_cost=record['mana_cost'])
def spec(d,r):
 pin=pins()['sources'].get(r.get('name'))
 if not pin:raise ValueError('whole pinned draw source required')
 s=classify(r,pin['registry']['csvid']);v=d.get('variants')
 if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact whole draw declaration required')
 if type(v)is not list or not v or len(v)!=len(set(v)) or any(type(x)is not str for x in v) or set(v)-set(variants(s)):raise ValueError('distinct supported draw variants required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for g in ('sources','witnesses'):
  for n,p in pins()[g].items():
   if not exact(oracle.get(n),p['oracle']) or not exact(rows.get(n),p['registry']) or p['registry']['kind']!='card':raise ValueError('changed whole draw identity: '+n)
class Scene(Board):
 def __init__(self,*a,**kw):self.unordered=[set(),set()];self.tapped=False;self.active=False;self.owners={};self.draw_receipts=[];super().__init__(*a,**kw);self.owners={r:p for r,(_,p,z) in self.cards.items()}
 def configure(self):
  cid,m,p=self.cid,self.mode,self.actor;self.target=self.foe;self.drawer=self.foe if cid==PLAGIARIZE and m!='own_draw' or m=='opponent_draw' or cid==CRYPT and m.startswith('other_') else p
  own=['Forest','Grizzly Bears','Island','Spellbook','Mountain','Plains','Swamp','Forest','Island','Mountain','Plains','Swamp'];other=['Divination','Island','Spellbook','Mountain','Grizzly Bears','Swamp','Forest','Plains']
  if cid==ABUNDANCE:own=['Forest','Grizzly Bears','Island','Mountain'] if m=='first_land' else ['Spellbook','Grizzly Bears','Forest','Island','Mountain','Plains']
  elif cid==SAGES:
   own=['Grizzly Bears','Ornithopter','Hill Giant','Forest','Island'] if m=='all_creatures' else ['Forest','Spellbook','Island','Mountain','Plains'] if m=='no_creatures' else ['Grizzly Bears','Forest'] if m=='short_two' else ['Grizzly Bears','Forest','Ornithopter','Mountain','Island','Plains']
  elif cid in (TOMORROW,LICH):own=['Grizzly Bears','Spellbook'] if m=='short_two' else ['Grizzly Bears'] if m=='short_one' else ['Grizzly Bears','Spellbook','Forest','Island','Mountain','Plains']
  elif cid==SCRIVENER:own=['Forest','Island','Mountain','Plains','Swamp','Forest']
  elif cid==RENEWAL:own=['Forest','Grizzly Bears','Island'] if m=='noncreature_draw' else ['Grizzly Bears','Forest','Island','Mountain']
  elif cid==CRYPT:
   own=['Forest','Island','Mountain'] if m=='noncreature' else ['Grizzly Bears','Forest','Island','Mountain'];other=['Grizzly Bears','Divination','Island','Mountain']
  if m=='empty_library':own=[]
  self.deck(p,own);self.deck(self.foe,other)
  for q in (0,1):self.add('old_grave'+str(q),'Hill Giant',q,'graveyard');self.add('old_exile'+str(q),'Lightning Bolt',q,'exile')
  if cid==SCRIVENER and m=='one_in_hand':self.hand(p,['Forest'],prefix='protected')
  special=cid==RENEWAL and m in ('death_return','foreign_owned_death','noncreature_foil') or cid==LICH and m in ('indestructible','repeat_life','cleanup')
  if not special and m not in ('natural_draw','short_mana','countered'):
   self.add('driver','Divination' if m in ('draw_two','multiple') else 'Reach Through Mists',self.drawer,'hand')
  if cid==RENEWAL and m in ('death_return','foreign_owned_death','noncreature_foil'):
   self.add('victim','Spellbook' if m=='noncreature_foil' else 'Grizzly Bears',p,'battlefield');self.add('removal','Naturalize' if m=='noncreature_foil' else 'Murder',p,'hand')
   if m=='foreign_owned_death':self.add('borrow','Act of Treason',self.foe,'hand')
  if cid==LICH and m in ('indestructible','cleanup'):self.add('removal','Murder',self.foe,'hand')
  if cid==LICH and m=='cleanup':self.add('removal2','Murder',self.foe,'hand')
  if m=='countered':self.add('reply','Counterspell',self.foe,'hand')
 def transfer(self,r,z,p=None):
  n,q,old=self.cards[r];p=q if p is None else p
  if old in ZONE:self.zones[q][old].remove(r)
  if z in ZONE:self.zones[p][z].append(r)
  self.cards[r]=(n,p,z)
 def alive(self,r):return r in self.cards and self.cards[r][2]=='battlefield'
 def stats(self,required=False):
  for r,(n,p,z) in self.cards.items():
   if z=='battlefield' and 'Creature' in self.oracle[n]['type_line']:
    for prop in ('power','toughness'):self.emit('require_card' if required else 'assert_card',r,prop=prop,value=int(self.oracle[n][prop]))
  if self.alive('source'):self.emit('assert_card','source',prop='tapped',value=int(self.tapped))
 def receipt(self):
  self.emit('assert_stack',value=0);names=sorted({n for n,_,_ in self.cards.values()})
  for p in (0,1):
   self.mana(p);self.emit('assert_life',player=p,value=self.life[p]);self.emit('assert_shuffle_count',player=p,value=0)
   for z,refs in self.zones[p].items():
    count=Counter(self.cards[r][0] for r in refs);self.emit('assert_zone',player=p,zone=z,value=len(refs))
    for n in names:self.emit('assert_zone_multiplicity',player=p,zone=z,index=self.rows[n]['csvid'],value=count[n])
    if z=='library':
     for i,r in enumerate(refs):
      if i not in self.unordered[p]:self.emit('assert_zone_card',player=p,zone=z,index=i,value=self.id(r))
  self.stats()
 def cast(self,ref='source',target=None,response=False,denied=False):
  n,p,_=self.cards[ref];fee=list(cost_from_oracle(self.oracle[n]))
  if denied:fee[next((i for i,v in enumerate(fee) if i and v),0)]-=1
  self.mana(p,fee,True);self.emit('refresh')
  if not response and not denied and not any(k in self.oracle[n]['type_line'] for k in ('Creature','Artifact')):self.emit('require_can_cast',ref,value=1)
  if not denied and target is not None:self.emit('choose_player' if isinstance(target,int) else 'choose_target','' if isinstance(target,int) else target,player=p,value=target if isinstance(target,int) else 0)
  self.emit('cast_response' if response else 'cast',ref,value=int(not denied));self.emit('assert_unused_choices',value=0)
  if denied:self.mana(p,fee);self.mana(p,write=True);return
  self.move(ref,'stack');self.emit('require_card',ref,prop='in_hand',value=0);self.mana(p);self.emit('assert_stack',value=2 if response else 1)
 def settle(self,ref,destination='graveyard'):self.resolve();self.move(ref,destination);self.emit('refresh')
 def source(self):
  self.cast(target=self.foe if self.cid==PLAGIARIZE else None,denied=self.mode=='short_mana')
  if self.mode=='short_mana':return False
  if self.mode=='countered':self.emit('announce_spell','source');self.cast('reply',response=True);self.emit('resolve_response');self.emit('assert_unused_choices',value=0);self.move('source','graveyard');self.move('reply','graveyard');return False
  self.settle('source','graveyard' if self.cid==PLAGIARIZE else 'battlefield');self.active=True;self.stats(True);return True
 def bottom(self,p,refs):
  refs=list(refs)
  for r in refs[:-1]:self.choose(r,player=p)
  for r in refs:self.move(r,'library')
 def direct_draw(self,p):
  assert self.zones[p]['library'],'terminal ordinary-draw original draft, not executable replacement';r=self.zones[p]['library'][0];self.move(r,'hand');return r
 def replace_draw(self,p):
  cid,m=self.cid,self.mode;before=list(self.zones[p]['library']);physical=[];replacement=False
  if cid==PLAGIARIZE and self.active and p==self.foe:self.direct_draw(self.actor);replacement=True
  elif cid==ABUNDANCE and p==self.actor:
   choice=2 if m=='decline' else 1 if m=='nonland' else 0;self.emit('choose_dialog',player=p,value=choice)
   if choice==2:self.direct_draw(p)
   else:
    replacement=True;rev=[];hit=None
    for r in list(self.zones[p]['library']):
     rev.append(r)
     if ('Land' in self.oracle[self.cards[r][0]]['type_line'])==(choice==0):hit=r;break
    assert hit is not None or not rev,'No-match direct sentinel original draft is held'
    if rev:self.done(0)
    if hit:self.move(hit,'hand')
    self.bottom(p,[r for r in rev if r!=hit]);physical=rev
  elif cid in (SAGES,TOMORROW,LICH) and p==self.actor:
   replacement=True;window=list(self.zones[p]['library'])[:3];physical=window
   if window:
    if cid==SAGES:
     self.done(p);chosen=[r for r in window if 'Creature' in self.oracle[self.cards[r][0]]['type_line']]
     for r in chosen:self.move(r,'hand')
     self.bottom(p,[r for r in window if r not in chosen])
    else:
     chosen=window[1] if m=='alternate' and len(window)>1 else window[0];self.choose(chosen,player=p);self.move(chosen,'hand');rest=[r for r in window if r!=chosen]
     if cid==LICH:
      for r in rest:self.move(r,'graveyard')
     else:self.bottom(p,rest)
  elif cid==SCRIVENER and p==self.actor and not self.zones[p]['hand']:
   self.direct_draw(p);self.direct_draw(p);self.life[p]-=1;replacement=True
  elif cid==RENEWAL and p==self.actor:
   assert self.zones[p]['library'],'terminal original draft';r=self.zones[p]['library'][0];physical=[r]
   if 'Creature' in self.oracle[self.cards[r][0]]['type_line']:self.move(r,'graveyard');replacement=True
   else:self.direct_draw(p)
  else:self.direct_draw(p)
  if cid==CRYPT:
   r=next(r for r in before if self.cards[r][2]=='hand')
   if 'Creature' in self.oracle[self.cards[r][0]]['type_line']:
    pay=m not in ('discard','other_discard');self.emit('choose_dialog',player=p,value=0 if pay else 1)
    if pay:self.life[p]-=3
    else:self.move(r,'graveyard')
   elif self.actor==0:self.emit('choose_dialog',player=0,value=0) # Measured real informational reveals: notice, not payment.
  self.draw_receipts.append(dict(player=p,replacement=replacement,before=before,looked_or_revealed=physical))
 def draw_action(self):
  p=self.drawer;n=2 if self.mode in ('draw_two','multiple') else 1
  if self.mode=='natural_draw':
   if self.cid!=PLAGIARIZE:
    q=self.foe;self.emit('advance_scheduled_turn',value=q);self.emit('untap_step',player=q);self.emit('upkeep_step',player=q)
    if p==self.actor:self.emit('advance_scheduled_turn',value=p);self.emit('untap_step',player=p);self.emit('upkeep_step',player=p)
   self.replace_draw(p);self.emit('draw_step',player=p);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.emit('refresh')
  else:
   self.cast('driver')
   for _ in range(n):self.replace_draw(p)
   self.settle('driver')
 def renewal_death(self):
  foreign=self.mode=='foreign_owned_death'
  if foreign:self.cast('borrow',target='victim');self.settle('borrow');self.transfer('victim','battlefield',self.foe);self.emit('bind_permanent_copy','victim',player=self.foe,index=0,value=self.id('victim'))
  self.cast('removal',target='victim');self.settle('removal');self.transfer('victim','graveyard' if self.mode=='noncreature_foil' else 'hand',self.owners['victim']);self.emit('refresh')
 def lich_ability(self):
  count=2 if self.mode=='repeat_life' else 1
  for _ in range(count):
   self.emit('require_can_activate','source',value=1);self.emit('activate','source',value=1);self.life[self.actor]-=4;self.emit('assert_unused_choices',value=0);self.emit('assert_life',player=self.actor,value=self.life[self.actor]);self.emit('assert_stack',value=1);self.resolve();self.tapped=True;self.emit('require_card','source',prop='in_play',value=1);self.emit('assert_card','source',prop='tapped',value=1)
  if self.mode in ('indestructible','cleanup'):
   self.cast('removal',target='source');self.settle('removal');self.emit('require_card','source',prop='in_play',value=1)
   if self.mode=='cleanup':
    self.receipt();self.emit('cleanup');self.emit('turn',player=self.actor);self.cast('removal2',target='source');self.settle('removal2');self.move('source','graveyard');self.emit('require_card','source',prop='in_play',value=0)
 def perform(self):
  if not self.source():return
  if self.cid==RENEWAL and self.mode in ('death_return','foreign_owned_death','noncreature_foil'):self.renewal_death()
  elif self.cid==LICH and self.mode in ('indestructible','repeat_life','cleanup'):self.lich_ability()
  else:
   if self.cid==PLAGIARIZE and self.mode=='expiry':self.emit('cleanup');self.emit('turn',player=self.actor);self.active=False
   self.draw_action()
 def play(self):
  self.emit('turn',player=self.actor);self.emit('present_ai_dialogs',value=1);self.emit('observe_search_filters',value=1)
  for p in (0,1):self.mana(p,write=True)
  self.emit('refresh');self.receipt();self.emit('capture');start=len(self.steps);self.perform();self.receipt();suffix=list(self.steps[start:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(suffix);self.emit('assert_recorded_state')
def shaped_steps(raw):
 for row,d in zip(raw,inherited_shapes(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op=='choose_target':d=dict(op=op,ref=ref,player=p)
  elif op in ('untap_step','upkeep_step','draw_step'):d=dict(op=op,player=p)
  elif op=='present_ai_dialogs':d=dict(op=op,value=v)
  elif op=='advance_scheduled_turn':d=dict(op=op,value=v)
  elif op in ('require_can_activate','activate'):d=dict(op=op,ref=ref,value=v)
  elif op in ('bind_permanent_copy','bind_hand_copy'):d=dict(op=op,ref=ref,player=p,index=i,value=v)
  yield d
def expand(name,csvid,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows)
 if s['csvid']!=csvid:raise ValueError('changed whole draw source')
 byid={r['csvid']:n for n,r in rows.items() if r['kind']=='card'};out=[]
 for v in selected:
  mode,p=v.rsplit('_',1);b=Scene(rows[name],int(p),mode,rows,oracle);b.play();setup=[]
  for ref,owner,z,cid,state in b.setup:
   q=dict(ref=ref,player=owner,zone=tuple(ZONE)[z],name=byid[cid])
   if state:q['state']=['tapped']
   setup.append(q)
  out.append(dict(name=f'{LABEL}_{csvid}_{v}',card=name,fixture='empty_main',seed=SEED,setup=setup,steps=list(shaped_steps(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[csvid])))
 return out

# Frozen diagnostic follower controls; calibrated pilot class stays untouched.
PILOT_IDS=frozenset(MODES)
LAMP,WEIRDING,ROWEN,WILDING,WIND,SEER,REFLECTION,ARCHIVE=393,2166,2772,6329,6330,8779,9698,15075
MODES.update({LAMP:('armed_three',),WEIRDING:('deny_other_draw',),ROWEN:('basic_first',),WILDING:('armed_bear',),WIND:('armed_returns',),SEER:('land',),REFLECTION:('double_draw',),ARCHIVE:('gain',)})
GAPS.update({cid:['Whole pinned source/registry and substantive callback; actual paid source plus independent real draw/replacement/reveal/life/cost/token/owner destinations. No fake history, counters, callbacks or phase preparation.','Source-qualified offered choices and stable serialization/replay. No inferred rule signature, unused-plan, strategy or protocol known; native missing modes retain correct Oracle expectations behind ordinary fatal guards.','Bounded finite libraries and actual pools; terminal draw-step result envelope, multi-replacement ordering and visual hidden-hand knowledge remain precise original drafts.'] for cid in (LAMP,WEIRDING,ROWEN,WILDING,WIND,SEER,REFLECTION,ARCHIVE)})
GAPS[LAMP]+=['Real X>=1 and tap ability must be activatable before the draw; X cannot0. Native implements only draw-window payment. First positive require_can_activate is an ordinary Oracle admission guard before X intent; any failed guard leaves payment/look/random-bottom/draw tail unexecuted, not claimed as covered.']
GAPS[WEIRDING]+=['Both hands revealed remains visual observer gap. Actual other-than-drawer player pays2 or allows the draw through real DLG_WHO_CHOOSES. Printed global scope and exact owner grave/hand/life receipts stay independent; no AI pay preference is forced.']
GAPS[ROWEN]+=['Actual first drawn card is revealed; only a basic land draws another, once each real turn. Native info_slot resets on cleanup; use actual scheduled lifecycle, not tracker reset. Human real reveals: acknowledgment precedes the extra draw; new card identity is derived from pinned library.']
GAPS[WILDING]+=['Printed paid1 advance activation arms a one-shot replacement until cleanup; actual green2/2 Bear token and not a draw. Native draw-window-only payment is a substantive wrong mode, not a stub. Stop at first failed Oracle admission guard before dependent queued choices. Actual CARD_ID_BEAR18694 is pinned separately from the generic bulk Bear token record (a4/4printing); source Oracle explicitly supplies this token2/2green expectations and native carddata independently has2/2green. The unrelated bulk token printing is preserved without borrowing its P/T.']
GAPS[WIND]+=['Printed paid1 advance activation replaces next draw with each player choosing a permanent to owner hand, not targeting. Native implements only draw-window payment and then pick_target; do not fabricate a successful advance activation or force a Shroud target. First failed ordinary guard limits later receipt claims.']
GAPS[SEER]+=['Faadiyah has its whole distinct green source Oracle/registry; substantive shared card_sindbad callback draws and reveals the genuinely newly drawn card. Real ready tap, exact land kept/nonland discarded, no older drawn-slot identity assumption. Human source-owned reveal acknowledgment only when actually offered.']
GAPS[REFLECTION]+=['Every own draw becomes2, one replacement per event; exact logical hand and both-owner library counts. Native recursion guard does not license invented history or a global draw-counter reset.']
GAPS[ARCHIVE]+=['Full own life-gain doubling and draw doubling except first each draw step, legendary artifact. Real Healing Salve has native Prevent/Gain mode ordering; select actual Gain index1 then actual target. Current atomic draw_step later-same-draw-step input remains explicit observer gap, not first-per-turn substitution.']
_PilotScene=Scene
class FollowerScene(_PilotScene):
 def configure(self):
  super().configure()
  if self.cid in PILOT_IDS:return
  p,cid=self.actor,self.cid
  if cid==WEIRDING:
   self.drawer=self.foe;n,oldp,z=self.cards['driver'];self.zones[oldp][z].remove('driver');self.zones[self.drawer][z].append('driver');self.cards['driver']=(n,self.drawer,z);self.setup[:]=[(r,self.drawer if r=='driver' else q,a,c,s) for r,q,a,c,s in self.setup]
  elif cid==SEER:
   self.zones[p]['hand'].remove('driver');self.cards.pop('driver');self.setup[:]=[s for s in self.setup if s[0]!='driver']
  elif cid==ARCHIVE:
   self.cards['driver']=('Healing Salve',p,'hand');self.setup[:]=[(r,q,z,self.rows['Healing Salve']['csvid'] if r=='driver' else c,s) for r,q,z,c,s in self.setup]
  elif cid==WIND:self.add('own_return','Grizzly Bears',p,'battlefield');self.add('other_return','Hill Giant',self.foe,'battlefield')
 def replace_draw(self,p):
  cid=self.cid
  if cid in PILOT_IDS:return super().replace_draw(p)
  before=list(self.zones[p]['library']);replacement=False
  if cid==REFLECTION and p==self.actor:self.direct_draw(p);self.direct_draw(p);replacement=True
  elif cid==WEIRDING:
   payer=1-p;deny=self.mode=='deny_other_draw';self.emit('choose_dialog',player=payer,value=0 if deny else 1)
   if deny:self.life[payer]-=2;self.move(self.zones[p]['library'][0],'graveyard');replacement=True
   else:self.direct_draw(p)
  elif cid==ROWEN:
   r=self.direct_draw(p)
   if p==self.actor:
    if self.actor==0:self.emit('choose_dialog',player=0,value=0)
    o=self.oracle[self.cards[r][0]]
    if 'Basic' in o['type_line'] and 'Land' in o['type_line']:self.direct_draw(p)
  elif cid==ARCHIVE and p==self.actor:self.direct_draw(p);self.direct_draw(p);replacement=True
  else:self.direct_draw(p)
  self.draw_receipts.append(dict(player=p,replacement=replacement,before=before,looked_or_revealed=[]))
 def stats(self,required=False):
  if self.cid!=WILDING or not self.alive('bear'):return super().stats(required)
  assert '2/2 green Bear creature token' in self.oracle[self.name]['oracle_text']
  for prop,value in (('power',2),('toughness',2),('color',8)):self.emit('require_card' if required else 'assert_card','bear',prop=prop,value=value)
  self.emit('assert_card','source',prop='tapped',value=int(self.tapped))
 def mature(self):
  for p in (self.foe,self.actor):self.emit('advance_scheduled_turn',value=p);self.emit('untap_step',player=p);self.emit('upkeep_step',player=p)
  self.emit('turn',player=self.actor);self.emit('refresh');self.emit('require_card','source',prop='sick',value=0)
 def seer(self):
  p=self.actor;self.mature();self.emit('require_can_activate','source',value=1);self.emit('activate','source',value=1);self.tapped=True;self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
  r=self.direct_draw(p)
  if p==0:self.emit('choose_dialog',player=p,value=0)
  if 'Land' not in self.oracle[self.cards[r][0]]['type_line']:self.move(r,'graveyard')
  self.resolve();self.emit('assert_card','source',prop='tapped',value=1)
 def advance_replacement(self):
  p,cid=self.actor,self.cid;fee=3 if cid==LAMP else 1;self.mana(p,[fee,0,0,0,0,0],True);self.emit('refresh');self.emit('require_can_activate','source',value=1)
  if cid==LAMP:self.emit('choose_x',player=p,value=3)
  self.emit('activate','source',value=1);self.emit('assert_unused_choices',value=0);self.mana(p);self.emit('assert_stack',value=1);self.resolve()
  if cid==LAMP:self.tapped=True;self.emit('assert_card','source',prop='tapped',value=1)
  self.cast('driver')
  if cid==LAMP:
   window=list(self.zones[p]['library'])[:3];self.choose(window[0],player=p)
   for r in window[1:]:self.move(r,'library')
   self.direct_draw(p)
   # The draw shifts the randomly ordered bottom cards one position toward the top.
   if len(window)>2:self.unordered[p]=set(range(len(self.zones[p]['library'])-len(window)+1,len(self.zones[p]['library'])))
  elif cid==WILDING:self.add('bear','Bear',p,'battlefield');self.setup[:]=[s for s in self.setup if s[0]!='bear']
  else:
   for q,r in ((p,'own_return'),(self.foe,'other_return')):self.emit('choose_target',r,player=q);self.transfer(r,'hand',self.owners[r])
  self.settle('driver')
  if cid==WILDING:self.emit('bind_permanent_copy','bear',player=p,index=0,value=self.id('bear'))
 def perform(self):
  if self.cid in PILOT_IDS:return super().perform()
  if not self.source():return
  if self.cid==SEER:self.seer()
  elif self.cid in (LAMP,WILDING,WIND):self.advance_replacement()
  elif self.cid==ARCHIVE:
   self.emit('choose_dialog',player=self.actor,value=1);self.cast('driver',target=self.actor);self.settle('driver');self.life[self.actor]+=6
  else:self.draw_action()
Scene=FollowerScene
_pilot_shapes=shaped_steps
def shaped_steps(raw):
 for row,d in zip(raw,_pilot_shapes(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op=='choose_x':d=dict(op=op,player=p,value=v)
  yield d

# Supported followers expand; wrong-mode sources retain concise two-seat guards.
MODES.update({WEIRDING:('deny_other_draw','allow_other_draw','deny_own_draw','allow_own_draw','multiple_denials','short_mana','countered'),ROWEN:('basic_first','nonbasic_first','nonland_first','second_same_turn','reset_next_turn','natural_draw','opponent_draw','short_mana','countered'),SEER:('land','nonland','older_draw_foil','fresh','tapped','repeat','short_mana','countered'),REFLECTION:('double_draw','multiple','opponent_draw','natural_draw','short_mana','countered'),ARCHIVE:('gain','gain_other','outside_draw','natural_draw','short_mana','countered')})
_ControlScene=Scene
class FullScene(_ControlScene):
 def __init__(self,*a,**kw):self.rowen_seen=False;super().__init__(*a,**kw)
 def replace_setup_deck(self,p,names):
  for r in list(self.zones[p]['library']):self.cards.pop(r);self.setup[:]=[s for s in self.setup if s[0]!=r]
  self.zones[p]['library'].clear();self.deck(p,names)
 def change_setup_name(self,r,name):
  old,p,z=self.cards[r];self.cards[r]=(name,p,z);self.setup[:]=[(ref,q,a,self.rows[name]['csvid'] if ref==r else c,s) for ref,q,a,c,s in self.setup]
 def change_setup_player(self,r,p):
  self.transfer(r,self.cards[r][2],p);self.setup[:]=[(ref,p if ref==r else q,a,c,s) for ref,q,a,c,s in self.setup]
 def configure(self):
  cid,p,m=self.cid,self.actor,self.mode
  if cid in (WEIRDING,SEER,ARCHIVE) and (m in ('short_mana','countered') or cid==ARCHIVE and m=='natural_draw'):_PilotScene.configure(self)
  else:super().configure()
  if cid in PILOT_IDS:return
  if cid==WEIRDING:
   if m in ('deny_own_draw','allow_own_draw'):self.drawer=p;self.change_setup_player('driver',p)
   if m=='multiple_denials':self.change_setup_name('driver','Divination')
  elif cid==ROWEN:
   if m=='nonbasic_first':self.replace_setup_deck(p,['Darksteel Citadel','Forest','Island','Mountain'])
   elif m=='nonland_first':self.replace_setup_deck(p,['Spellbook','Forest','Island','Mountain'])
   if m in ('second_same_turn','reset_next_turn'):self.add('driver2','Reach Through Mists',p,'hand')
  elif cid==SEER:
   if m=='nonland':self.replace_setup_deck(p,['Spellbook','Forest','Island','Mountain'])
   elif m=='older_draw_foil':self.replace_setup_deck(p,['Forest','Spellbook','Island','Mountain']);self.add('old_draw','Reach Through Mists',p,'hand')
   elif m=='repeat':self.add('untap','Vitalize',p,'hand')
  elif cid==ARCHIVE and m=='outside_draw':self.change_setup_name('driver','Reach Through Mists')
 def replace_draw(self,p):
  cid=self.cid
  if cid==WEIRDING:
   before=list(self.zones[p]['library']);deny=self.mode.startswith('deny_') or self.mode=='multiple_denials';self.emit('choose_dialog',player=1-p,value=0 if deny else 1)
   if deny:self.life[1-p]-=2;self.move(self.zones[p]['library'][0],'graveyard')
   else:self.direct_draw(p)
   self.draw_receipts.append(dict(player=p,replacement=deny,before=before,looked_or_revealed=[]));return
  if cid==ROWEN:
   before=list(self.zones[p]['library']);r=self.direct_draw(p)
   if p==self.actor and not self.rowen_seen:
    self.rowen_seen=True
    if p==0:self.emit('choose_dialog',player=0,value=0)
    o=self.oracle[self.cards[r][0]]
    if 'Basic' in o['type_line'] and 'Land' in o['type_line']:self.direct_draw(p)
   self.draw_receipts.append(dict(player=p,replacement=False,before=before,looked_or_revealed=[]));return
  if cid==ARCHIVE and self.mode=='natural_draw':
   before=list(self.zones[p]['library']);self.direct_draw(p);self.draw_receipts.append(dict(player=p,replacement=False,before=before,looked_or_revealed=[]));return
  return super().replace_draw(p)
 def seer(self):
  p,m=self.actor,self.mode
  if m=='land':return super().seer()
  if m=='fresh':self.emit('require_can_activate','source',value=0);self.emit('activate','source',value=0);self.emit('assert_unused_choices',value=0);return
  self.mature()
  if m=='older_draw_foil':self.cast('old_draw');self.direct_draw(p);self.settle('old_draw')
  for index in range(2 if m=='repeat' else 1):
   if index:
    self.cast('untap');self.settle('untap');self.tapped=False;self.emit('assert_card','source',prop='tapped',value=0)
   self.emit('require_can_activate','source',value=1);self.emit('activate','source',value=1);self.tapped=True;self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);r=self.direct_draw(p)
   if p==0:self.emit('choose_dialog',player=0,value=0)
   if 'Land' not in self.oracle[self.cards[r][0]]['type_line']:self.move(r,'graveyard')
   self.resolve();self.emit('assert_card','source',prop='tapped',value=1)
  if m=='tapped':self.emit('require_can_activate','source',value=0);self.emit('activate','source',value=0);self.emit('assert_unused_choices',value=0)
 def perform(self):
  cid,m,p=self.cid,self.mode,self.actor
  if cid in PILOT_IDS:return super().perform()
  if cid==WEIRDING and m=='multiple_denials':
   if not self.source():return
   self.cast('driver');self.replace_draw(self.drawer);self.replace_draw(self.drawer);self.settle('driver');return
  if cid==ROWEN and m in ('second_same_turn','reset_next_turn'):
   if not self.source():return
   self.cast('driver');self.replace_draw(p);self.settle('driver');self.receipt()
   if m=='reset_next_turn':
    for q in (self.foe,p):self.emit('advance_scheduled_turn',value=q);self.emit('untap_step',player=q);self.emit('upkeep_step',player=q)
    self.emit('turn',player=p);self.rowen_seen=False
   self.cast('driver2');self.replace_draw(p);self.settle('driver2');return
  if cid==ARCHIVE and m in ('gain_other','outside_draw','natural_draw'):
   if not self.source():return
   if m=='gain_other':self.emit('choose_dialog',player=p,value=1);self.cast('driver',target=self.foe);self.settle('driver');self.life[self.foe]+=3
   else:self.draw_action()
   return
  super().perform()
Scene=FullScene
