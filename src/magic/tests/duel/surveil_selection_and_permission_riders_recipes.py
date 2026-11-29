"""Three actual paid Surveil controls; full pinned Oracle and native riders."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import json
from recipes import cost_from_oracle
from hand_and_library_choice_spells_recipes import _CalibratedScene as Board,exact,shaped_steps as base_shapes
FAMILY='surveil_selection_and_permission_riders';LABEL='SurveilSelectionAndPermissionRidersRecipe';SEED=9033
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json');ZONE=dict(hand=0,battlefield=1,library=2,graveyard=3,exile=4);ZERO=(0,)*6
DOOM,BRIEFING,RAIN=19344,19434,19445
MODES={DOOM:('paid_life_flying_trample',),BRIEFING:('paid_grave_permission',),RAIN:('surveil_draw_damage',)}
EARLY_CONTROLS=tuple((cid,v[0]+'_0') for cid,v in MODES.items())
GAPS={cid:['Controls first: one real Human0 paid control/card in the complete remaining three-card pool. Root captures actual native input/effect receipts before any matrix.',
 'Whole pinned source/witness Oracle and registry; substantive active callbacks. Any-number choice, remainder order, short/current library, fee/owner/timing/lifetime and supported both-seat branches remain original matrix intents, not inferred knowns.',
 'No arbitrary AI card/order/damage preference or forced unoffered intent. Exact remaining1 info-only show_deck requires measured actual notice; optional-zone Cancel is not an information ACK and no guessed finalDone is invented.',
 'No fake life/counters/history/callbacks/combat flags or unsupported terminal result Known. Unexecuted or unobservable original branches remain explicit.'] for cid in MODES}
GAPS[DOOM]+=['Pay-to-zero terminal loss is held outside the ordinary activation-result envelope; source life comes from actual costs. This paid6/6 control proves Flying with rejected ground block, Trample after a real Reach block and paid blocker bounce while blocked1 persists, and a separately paid nontrampling Flying foil that deals0 after the same removal. No allocation-policy assertion.']
GAPS[BRIEFING]+=['Only an actual source-created unique902 is bound; display-name legacy905 is distinct. Native ordinary activation represents the granted casting permission and pays the chosen spell normal cost, not invented intrinsic Flashback. Multiple902 locator, inline nested spell response/counter window and absent-expired binder remain precise original capability holds; no forged callback or fake pending spell.']
GAPS[RAIN]+=['Full nonterminal Surveil→draw2→dealt2 self damage observed independently. Terminal draw-loss postconditions, direct-cast offturn-Sorcery bypass and pending-Damage-only life inference remain held original intents.']
@lru_cache(maxsize=1)
def pins():return json.loads(PROFILE.read_bytes())
def mode_seats(cid):
 for mode in MODES[cid]:yield mode,0
def variants(s):return [f'{mode}_{p}' for mode,p in mode_seats(s['csvid'])]
def classify(r,cid):
 p=pins()['sources'].get(r.get('name'))
 if cid not in MODES or not p or p['registry']['csvid']!=cid or not exact(p['oracle'],r) or r.get('layout')!='normal':raise ValueError('whole pinned Surveil source required')
 return dict(csvid=cid,mana_cost=r['mana_cost'])
def spec(d,r):
 p=pins()['sources'].get(r.get('name'))
 if not p:raise ValueError('whole source required')
 s=classify(r,p['registry']['csvid']);v=d.get('variants')
 if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact Surveil declaration required')
 if type(v)is not list or not v or len(v)!=len(set(v)) or any(type(x)is not str for x in v) or set(v)-set(variants(s)):raise ValueError('explicit supported variants required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for n,p in pins()[group].items():
   if not exact(oracle.get(n),p['oracle']) or not exact(rows.get(n),p['registry']) or p['registry']['kind']!='card':raise ValueError('changed whole Surveil identity: '+n)

class Scene(Board):
 def __init__(self,*a,**kw):self.pools=[[0]*6 for _ in range(2)];self.taps={};super().__init__(*a,**kw)
 def configure(self):
  p=self.actor
  for q in (0,1):self.deck(q,['Shock','Grizzly Bears','Island','Mountain','Plains','Craw Wurm','Spellbook','Swamp']);self.hand(q,['Hill Giant'],'other_hand');self.add('old_exile'+str(q),'Ornithopter',q,'exile')
  if self.cid==DOOM:
   self.add('ground','Grizzly Bears',self.foe,'battlefield');self.add('reach_a','Giant Spider',self.foe,'battlefield');self.add('reach_b','Giant Spider',self.foe,'battlefield');self.add('bounce_a','Boomerang',p,'hand');self.add('bounce_b','Boomerang',p,'hand');self.add('foil','Air Elemental',p,'hand')
 def pool(self,p,v=None,write=False):
  if write:self.pools[p]=list(ZERO if v is None else v)
  for c,n in enumerate(self.pools[p] if v is None else v):self.emit('set_mana' if write else 'assert_mana',player=p,color=c,value=n)
 def receipt(self):
  self.emit('assert_stack',value=0);names=sorted({n for n,_,_ in self.cards.values()})
  for p in (0,1):
   self.pool(p);self.emit('assert_life',player=p,value=self.life[p]);self.emit('assert_shuffle_count',player=p,value=0)
   for z,refs in self.zones[p].items():
    counts=Counter(self.cards[r][0] for r in refs);self.emit('assert_zone',player=p,zone=z,value=len(refs))
    for n in names:self.emit('assert_zone_multiplicity',player=p,zone=z,index=self.rows[n]['csvid'],value=counts[n])
    if z=='library':
     for i,r in enumerate(refs):self.emit('assert_zone_card',player=p,zone=z,index=i,value=self.id(r))
   # Selected Surveil cards may enter grave in either lawful owner order.
   # Counts and identities above are independent; no incidental GY order.
  for ref,(n,p,z) in self.cards.items():
   if z!='battlefield':continue
   self.emit('require_card',ref,prop='in_play',value=1);self.emit('assert_card',ref,prop='tapped',value=self.taps.get(ref,0))
   if 'Creature' in self.oracle[n]['type_line']:
    for prop in ('power','toughness'):self.emit('require_card',ref,prop=prop,value=int(self.oracle[n][prop]))
 def begin_paid(self,ref='source',target=None):
  n,p,_=self.cards[ref];self.pool(p,cost_from_oracle(self.oracle[n]),True);self.emit('refresh')
  if target:self.emit('choose_target',target,player=p)
  self.emit('cast',ref,value=1);self.move(ref,'stack');self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
 def cast_permanent(self,ref='source'):
  self.begin_paid(ref);self.resolve();self.move(ref,'battlefield');self.receipt()
 def surveil_both(self):
  refs=list(self.zones[self.actor]['library'][:2]);assert len(refs)==2
  for r in refs:self.choose(r)
  return refs
 def mark_surveil(self,refs):
  for r in refs:self.move(r,'graveyard')
 def mature(self):
  for q in (self.foe,self.actor):self.emit('advance_scheduled_turn',value=q);self.emit('untap_step',player=q)
  self.taps={r:0 for r in self.taps};self.emit('turn',player=self.actor);self.emit('refresh')
 def combat(self,attacker,blocker,*,allowed,damage,bounce=None):
  self.emit('require_card',attacker,prop='sick',value=0);self.emit('begin_attackers');self.emit('attack',attacker,value=1);self.taps[attacker]=1;self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('block',blocker,other=attacker,value=int(allowed));self.emit('advance_combat')
  if bounce:
   self.emit('require_card',attacker,prop='blocked',value=1);self.begin_paid(bounce,blocker);self.resolve();self.move(blocker,'hand');self.move(bounce,'graveyard');self.emit('require_card',attacker,prop='blocked',value=1);self.receipt()
  self.emit('combat_damage');self.resolve();self.life[self.foe]-=damage;self.emit('end_combat');self.receipt()
 def doom(self):
  p=self.actor;self.cast_permanent();self.emit('require_card','source',prop='sick',value=1);self.pool(p,write=True);self.emit('refresh');self.emit('require_can_activate','source',value=1);self.emit('activate','source',value=1);self.life[p]-=2;self.emit('assert_life',player=p,value=self.life[p]);self.pool(p);self.emit('require_card','source',prop='tapped',value=0);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
  refs=self.surveil_both();self.resolve();self.mark_surveil(refs);self.receipt();self.mature();self.combat('source','ground',allowed=False,damage=6);self.mature();self.combat('source','reach_a',allowed=True,damage=6,bounce='bounce_a');self.cast_permanent('foil');self.mature();self.combat('foil','reach_b',allowed=True,damage=0,bounce='bounce_b')
 def briefing(self):
  p=self.actor;self.begin_paid();refs=self.surveil_both();chosen=next(r for r in refs if self.cards[r][0]=='Shock');self.choose(chosen);self.resolve();self.mark_surveil(refs);self.move('source','graveyard');self.receipt()
  self.emit('bind_internal_effect','permission',player=p,value=902);self.emit('require_card','permission',prop='in_play',value=1);self.pool(p,cost_from_oracle(self.oracle['Shock']),True);self.emit('refresh');self.emit('require_can_activate','permission',value=1);self.emit('choose_player',player=p,value=self.foe);self.emit('activate','permission',value=1);self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_unused_choices',value=0);self.resolve();self.move(chosen,'exile');self.life[self.foe]-=2;self.receipt()
 def rain(self):
  self.begin_paid();refs=self.surveil_both();self.resolve();self.mark_surveil(refs)
  for r in list(self.zones[self.actor]['library'][:2]):self.move(r,'hand')
  self.move('source','graveyard');self.life[self.actor]-=2;self.receipt()
 def perform(self):
  if self.cid==DOOM:self.doom()
  elif self.cid==BRIEFING:self.briefing()
  else:self.rain()
 def play(self):
  self.emit('turn',player=self.actor);self.emit('present_ai_dialogs',value=1)
  for p in (0,1):self.pool(p,write=True)
  self.emit('prepare_graveyard_abilities');self.emit('refresh');self.receipt();self.emit('capture');at=len(self.steps);self.perform();suffix=list(self.steps[at:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(suffix);self.emit('assert_recorded_state')
def shaped_steps(raw):
 for row,d in zip(raw,base_shapes(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op in ('require_can_activate','activate','attack'):d=dict(op=op,ref=ref,value=v)
  elif op in ('present_ai_dialogs','advance_scheduled_turn'):d=dict(op=op,value=v)
  elif op in ('untap_step','upkeep_step'):d=dict(op=op,player=p)
  elif op=='choose_target':d=dict(op=op,ref=ref,player=p)
  elif op=='bind_internal_effect':d=dict(op=op,ref=ref,player=p,value=v)
  elif op=='block':d=dict(op=op,ref=ref,other=other,value=v)
  yield d
def expand(name,csvid,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows)
 if s['csvid']!=csvid:raise ValueError('changed Surveil source')
 byid={r['csvid']:n for n,r in rows.items() if r['kind']=='card'};out=[]
 for v in selected:
  mode,p=v.rsplit('_',1);b=Scene(rows[name],int(p),mode,rows,oracle);b.play();setup=[]
  for ref,q,z,cid,state in b.setup:
   item=dict(ref=ref,player=q,zone=tuple(ZONE)[z],name=byid[cid])
   if state:item['state']=[n for bit,n in ((1,'tapped'),(2,'sick'),(16,'opponent_owned')) if state&bit]
   setup.append(item)
  out.append(dict(name=f'{LABEL}_{csvid}_{v}',fixture='empty_main',seed=SEED,setup=setup,steps=list(shaped_steps(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=dict(csvid=csvid,mana_cost=s['mana_cost']),oracle_text=oracle[name]['oracle_text'],untested_components=GAPS[csvid])))
 return out

CalibratedScene=Scene
CONTROL_MODES={cid:v[0] for cid,v in MODES.items()}
NEW_MODES={
 DOOM:('mirror','repeat','keep_both','keep_one','keep_reordered','short_one','empty_library','tapped_usable','off_turn','source_lost','life_is_cost','countered','short_cast','wrong_color'),
 BRIEFING:('mirror','sorcery_permission','keep_both','keep_one','keep_reordered','short_one','empty_library','owner_foil','not_targeted','unaffordable','expiry','grave_shift','source_departure','chosen_leaves','off_turn_instant','off_turn_sorcery','countered','short_cast','wrong_color'),
 RAIN:('mirror','keep_both','keep_one','ordered_first_draw','short_surveil_window','two_cards_keep','prevention','countered','short_cast','wrong_color')}
HUMAN_ONLY=('keep_one','keep_reordered','ordered_first_draw','short_surveil_window')
NOVEL_CONTROLS=((DOOM,'keep_reordered_0'),(BRIEFING,'sorcery_permission_0'),(RAIN,'ordered_first_draw_0'))
FULL_GAPS={cid:['All3 actual calibrated BODY/FULL and old profile records remain exact. Every novel case requires actual root capture; no source-only or sibling Known/signature inferred.',
 'Actual private-own Surveil window, chosen grave membership, current retained suffix/order and independent physical counts/resources. No arbitrary selected-grave order, AI identity/distribution policy, fake callbacks/history/counters or unsupported terminal Known.',
 'One retained card invokes source-qualified info-only show_deck; this Human0 fixed-window path queues exactly its actual acknowledgement after the separate stop choice. Private AI one-card information/reorder paths remain held rather than guessing unoffered notices.'] for cid in MODES}
FULL_GAPS[DOOM]+=['Actual fresh/tapped/repeated/opponent-turn pay2 life, paid source/counter/fee, current empty/short library and source departure are real. Pay-to-zero terminal original remains held outside activation result envelope; no life setter or repeated unreachable fatal padding. Full Flying/Trample/nontrample foil remain in calibrated control and actual actor mirror.']
FULL_GAPS[BRIEFING]+=['Only actual unique permission902, with separate display905, uses native callback and true normal chosen-spell cost. Instant/Sorcery timing, owner/typed choice, new/old grave card, unrelated grave/source departure, chosen card leaving, expiry and zero funds are supported. Multiple902 locator and inline selected-spell counter/response original remain held, no fake pending spell or intrinsic Flashback query.', 'No-own-eligible hidden mandatory find is not forced. Source counter is observed physically; no claim of unseen private effect absence. All kept-card controls use an actual preexisting eligible own Shock and consume the real typed choice.']
FULL_GAPS[RAIN]+=['Surveil→draw→damage is independent. A real paid Spirit of the Labyrinth restricts to one legal draw in the ordered-first-draw case, so the chosen retained top is physically distinguished from the remaining library card; no draw-history setter. Real Safe Passage proves damage prevention, not life loss.', 'Terminal draw-loss short0/1 originals and offturn-Sorcery direct-cast bypass remain held. Nonterminal two-card keep and one-surveilled-of-three boundary are actual valid draw2 fixtures.']
def mode_seats(cid):
 yield CONTROL_MODES[cid],0
 for mode in NEW_MODES[cid]:
  for p in (0,1):
   if mode=='mirror' and p==0 or mode in HUMAN_ONLY and p==1:continue
   yield mode,p

class MatrixScene(CalibratedScene):
 def remove_setup(self,ref):
  n,p,z=self.cards.pop(ref);self.zones[p][z].remove(ref);self.setup=[s for s in self.setup if s[0]!=ref]
 def rename(self,ref,name):
  old,p,z=self.cards[ref];self.cards[ref]=(name,p,z);self.setup=[(r,q,v,self.rows[name]['csvid'] if r==ref else cid,state) for r,q,v,cid,state in self.setup]
 def deck_replace(self,p,names):
  for r in list(self.zones[p]['library']):self.remove_setup(r)
  self.deck(p,names)
 def configure(self):
  super().configure();p,c,m=self.actor,self.cid,self.mode
  if c==DOOM:
   for r in ('ground','reach_a','reach_b','bounce_a','bounce_b','foil'):self.remove_setup(r)
   if m=='tapped_usable':self.add('tap_tool','Icy Manipulator',p,'hand')
   if m=='source_lost':self.add('bounce','Boomerang',p,'hand')
   if m=='life_is_cost':self.add('prevention','Safe Passage',p,'hand')
  if m in ('short_one','empty_library'):self.deck_replace(p,['Shock'] if m=='short_one' else [])
  if m in ('keep_both','two_cards_keep') and p==1:self.deck_replace(p,['Forest','Forest','Island','Mountain','Plains','Craw Wurm','Spellbook','Swamp'])
  if m=='two_cards_keep':self.deck_replace(p,['Forest','Forest'] if p==1 else ['Shock','Grizzly Bears'])
  if c==BRIEFING:
   if m in ('sorcery_permission','off_turn_sorcery'):self.rename('deck'+str(p)+'_0','Divination')
   if m in ('keep_both','keep_reordered','empty_library'):self.add('old_spell','Shock',p,'graveyard')
   if m=='owner_foil':self.add('foreign_spell','Shock',self.foe,'graveyard')
   if m=='not_targeted':self.add('shroud','Silent Gravestone',p,'hand')
   if m in ('grave_shift','source_departure'):self.add('shift','Noxious Revival',p,'hand')
   if m=='chosen_leaves':self.add('crypt',"Tormod's Crypt",p,'hand')
  if c==RAIN:
   if m=='ordered_first_draw':self.add('draw_limit','Spirit of the Labyrinth',p,'hand')
   if m=='prevention':self.add('prevention','Safe Passage',p,'hand')
   if m=='short_surveil_window':self.deck_replace(p,['Grizzly Bears','Island','Mountain'])
  if m=='countered':self.add('reply','Counterspell',self.foe,'hand')
 def finish_spell(self,ref):self.move(ref,'graveyard')
 def begin_paid(self,ref='source',target=None):
  n,p,_=self.cards[ref]
  if self.oracle[n]['mana_cost']!='{0}':return super().begin_paid(ref,target)
  self.pool(p,write=True);self.emit('refresh')
  if target:self.emit('choose_target',target,player=p)
  self.emit('cast',ref,value=1);self.move(ref,'stack');self.pool(p);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
 def pay_plain(self,ref='source',target=None):self.begin_paid(ref,target)
 def cast_targetless(self,ref):self.pay_plain(ref);self.resolve();self.finish_spell(ref);self.receipt()
 def advance_other(self):self.emit('advance_scheduled_turn',value=self.foe);self.emit('untap_step',player=self.foe);self.emit('turn',player=self.foe);self.emit('refresh')
 def reject_source(self):
  p=self.actor;fee=list(cost_from_oracle(self.oracle[self.name]))
  if self.mode=='short_cast':fee[0 if fee[0] else next(i for i,n in enumerate(fee) if n)]-=1
  else:
   color=next(i for i,n in enumerate(fee) if i and n);fee[0]+=fee[color];fee[color]=0
  self.pool(p,fee,True);self.emit('refresh');self.emit('cast','source',value=0);self.emit('assert_unused_choices',value=0);self.pool(p);self.pool(p,write=True);self.receipt()
 def counter_source(self):
  self.begin_paid();self.emit('announce_spell','source');q=self.foe;self.pool(q,cost_from_oracle(self.oracle['Counterspell']),True);self.emit('refresh');self.emit('cast_response','reply',value=1);self.move('reply','stack');self.pools[q]=list(ZERO);self.pool(q);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=2);self.emit('resolve_response');self.finish_spell('reply');self.move('source','graveyard');self.emit('refresh');self.receipt()
 def surveil_choices(self,kind=None):
  p,m=self.actor,self.mode;refs=list(self.zones[p]['library'][:2]);kind=kind or ('keep' if m in ('keep_both','keep_reordered','ordered_first_draw','two_cards_keep') else 'one' if m in ('keep_one','short_surveil_window') else 'all');chosen=[]
  if not refs:return chosen
  if kind=='all':
   for r in refs:self.choose(r);chosen.append(r)
  elif kind=='one':
   self.choose(refs[0]);chosen.append(refs[0])
   if len(refs)>1:self.emit('choose_optional_zone',player=p,value=self.id(refs[1]));self.emit('choose_zone',player=p,value=0)
  else:
   self.emit('choose_optional_zone',player=p,value=self.id(refs[0]))
   if len(refs)==1:self.emit('choose_zone',player=p,value=0)
   elif p==0:
    if m in ('keep_reordered','ordered_first_draw'):self.choose(refs[1])
    self.emit('choose_optional_zone',player=p,value=self.id(refs[0]))
  return chosen
 def surveil_model(self,chosen):
  self.mark_surveil(chosen)
  if self.mode in ('keep_reordered','ordered_first_draw'):
   lib=self.zones[self.actor]['library'];lib[0],lib[1]=lib[1],lib[0]
 def tap_doom(self):
  p=self.actor;self.cast_permanent('tap_tool');self.pool(p,(1,0,0,0,0,0),True);self.emit('refresh');self.emit('require_can_activate','tap_tool',value=1);self.emit('choose_target','source',player=p);self.emit('activate','tap_tool',value=1);self.pools[p]=list(ZERO);self.pool(p);self.taps['tap_tool']=1;self.emit('assert_unused_choices',value=0);self.resolve();self.taps['source']=1;self.emit('require_card','source',prop='tapped',value=1);self.receipt()
 def doom_once(self,source_loss=False):
  p=self.actor;self.pool(p,write=True);self.emit('refresh');self.emit('require_can_activate','source',value=1);self.emit('activate','source',value=1);self.life[p]-=2;self.emit('assert_life',player=p,value=self.life[p]);self.pool(p);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
  if source_loss:
   self.pay_plain('bounce','source')
   # begin_paid observed stack1 is for standalone spells; this is a genuine
   # pending activation response and must report both source/response objects.
   self.steps[-1]=tuple(list(self.steps[-1][:5])+[2]+list(self.steps[-1][6:]));self.move('source','hand');self.taps['source']=0;self.finish_spell('bounce')
  refs=self.surveil_choices();self.resolve();self.surveil_model(refs);self.receipt()
 def doom(self):
  self.cast_permanent()
  if self.mode=='tapped_usable':self.tap_doom()
  if self.mode=='off_turn':self.advance_other()
  if self.mode=='life_is_cost':self.cast_targetless('prevention')
  self.doom_once(self.mode=='source_lost')
  if self.mode=='repeat':self.doom_once()
 def permission_bind(self):self.emit('bind_internal_effect','permission',player=self.actor,value=902);self.emit('require_card','permission',prop='in_play',value=1)
 def revival(self,target):
  p=self.actor;self.pool(p,(0,0,0,1,0,0),True);self.emit('refresh');self.emit('choose_number',player=p,value=0);self.choose(target);self.emit('cast','shift',value=1);self.move('shift','stack');self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_unused_choices',value=0);self.resolve();self.move(target,'library');self.zones[p]['library'].remove(target);self.zones[p]['library'].insert(0,target);self.finish_spell('shift');self.receipt()
 def briefing(self):
  p,m=self.actor,self.mode
  if m=='not_targeted':self.cast_permanent('shroud')
  if m in ('off_turn_instant','off_turn_sorcery'):self.advance_other()
  self.begin_paid();refs=self.surveil_choices();chosen='old_spell' if 'old_spell' in self.cards else next(r for r in refs if self.cards[r][0] in ('Shock','Divination'));self.choose(chosen);self.resolve();self.surveil_model(refs);self.move('source','graveyard');self.receipt();self.permission_bind()
  if m=='expiry':self.emit('cleanup');self.emit('refresh');self.emit('require_card','permission',prop='in_play',value=0);self.receipt();return
  if m=='chosen_leaves':
   self.cast_permanent('crypt');self.pool(p,write=True);self.emit('refresh');self.emit('require_can_activate','crypt',value=1);self.emit('choose_player',player=p,value=p);self.emit('activate','crypt',value=1);self.move('crypt','graveyard');self.emit('assert_unused_choices',value=0);self.resolve()
   for r in list(self.zones[p]['graveyard']):self.move(r,'exile')
   self.pool(p,cost_from_oracle(self.oracle[self.cards[chosen][0]]),True);self.emit('refresh');self.emit('require_can_activate','permission',value=0);self.pool(p);self.pool(p,write=True);self.receipt();return
  if m in ('grave_shift','source_departure'):self.revival('source' if m=='source_departure' else next(r for r in refs if self.cards[r][0]=='Grizzly Bears'))
  spell=self.cards[chosen][0];fee=ZERO if m=='unaffordable' else cost_from_oracle(self.oracle[spell]);self.pool(p,fee,True);self.emit('refresh');allowed=m not in ('unaffordable','off_turn_sorcery');self.emit('require_can_activate','permission',value=int(allowed))
  if not allowed:self.emit('activate','permission',value=0);self.emit('assert_unused_choices',value=0);self.pool(p);self.pool(p,write=True);self.receipt();return
  if spell=='Shock':self.emit('choose_player',player=p,value=self.foe)
  self.emit('activate','permission',value=1);self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_unused_choices',value=0);self.resolve();self.move(chosen,'exile')
  if spell=='Shock':self.life[self.foe]-=2
  else:
   for r in list(self.zones[p]['library'][:2]):self.move(r,'hand')
  self.receipt()
 def rain(self):
  if self.mode=='ordered_first_draw':self.cast_permanent('draw_limit')
  if self.mode=='prevention':self.cast_targetless('prevention')
  self.begin_paid();refs=self.surveil_choices();self.resolve();self.surveil_model(refs)
  for r in list(self.zones[self.actor]['library'][:1 if self.mode=='ordered_first_draw' else 2]):self.move(r,'hand')
  self.move('source','graveyard')
  if self.mode!='prevention':self.life[self.actor]-=2
  self.receipt()
 def perform(self):
  if self.mode in ('short_cast','wrong_color'):return self.reject_source()
  if self.mode=='countered':return self.counter_source()
  return super().perform()

def Scene(row,actor,mode,rows,oracle):
 return (CalibratedScene if mode==CONTROL_MODES[row['csvid']] and actor==0 or mode=='mirror' else MatrixScene)(row,actor,mode,rows,oracle)
_base_shapes=shaped_steps
def shaped_steps(raw):
 for row,d in zip(raw,_base_shapes(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op=='choose_number':d=dict(op=op,player=p,value=v)
  yield d
def expand(name,csvid,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows)
 if s['csvid']!=csvid:raise ValueError('changed Surveil source')
 byid={r['csvid']:n for n,r in rows.items() if r['kind']=='card'};out=[]
 for v in selected:
  mode,p=v.rsplit('_',1);b=Scene(rows[name],int(p),mode,rows,oracle);b.play();setup=[]
  for ref,q,z,cid,state in b.setup:
   item=dict(ref=ref,player=q,zone=tuple(ZONE)[z],name=byid[cid])
   if state:item['state']=[n for bit,n in ((1,'tapped'),(2,'sick'),(16,'opponent_owned')) if state&bit]
   setup.append(item)
  out.append(dict(name=f'{LABEL}_{csvid}_{v}',fixture='empty_main',seed=SEED,setup=setup,steps=list(shaped_steps(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=dict(csvid=csvid,mana_cost=s['mana_cost']),oracle_text=oracle[name]['oracle_text'],untested_components=GAPS[csvid] if v==CONTROL_MODES[csvid]+'_0' else FULL_GAPS[csvid])))
 return out

# The two original under-shroud choice/permission drafts stay verbatim in the
# private held-cases artifact. Neither unconsumed input nor failed binder is a
# current game Known; no weaker nontargeted-choice substitute is generated.
_supported_mode_seats=mode_seats
def mode_seats(cid):
 for mode,p in _supported_mode_seats(cid):
  if cid==BRIEFING and mode=='not_targeted':continue
  yield mode,p
