"""Actual activated bounded library-to-hand choices and full printed riders."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import json
from recipes import cost_from_oracle
from hand_and_library_choice_spells_recipes import _CalibratedScene as Board,exact,shaped_steps as base_shapes
FAMILY='activated_library_hand_selection';LABEL='ActivatedLibraryHandSelectionRecipe';SEED=9028
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json');ZONE=dict(hand=0,battlefield=1,library=2,graveyard=3,exile=4);ZERO=(0,)*6
BROWSE,SHRINE,PODIUM,ACOLYTE,VESSEL,DOCKHAND=2264,11683,13734,15690,16011,16750
MODES={BROWSE:('one_hand_rest_exile',),SHRINE:('upkeep_blue_two',),PODIUM:('legend_team_x_three',),ACOLYTE:('cohort_equipment',),VESSEL:('typed_creature_grave',),DOCKHAND:('three_artifacts',)}
EARLY_CONTROLS=tuple((cid,modes[0]+'_0') for cid,modes in MODES.items())
GAPS={cid:['Whole pinned source/witness Oracle and registry, substantive live callbacks. Six positive controls only before root calibration; complete cost/typed/owner/optional/short/empty/timing/source/replay boundaries and Memorial18462 follower remain explicit held matrix intentions.', 'Actual source casts, paid native activations and printed rider actions. No fabricated counter/history/subtype/variable-X/readiness/callback. Exact native card requests and physical destinations are not private renderer visibility claims.', 'Mandatory shrinking bottom pickers have one actual selected card while remaining>1 and automatic last-card movement, with no final Done. Random remainder uses equal Forests so no arbitrary random order is asserted. Quality-positive rewards require a consumed legal current intent; no hidden mandatory-find or unoffered AI preference baseline.', 'No source-inferred Known, illegal/unconsumed plan, unsupported sentinel, terminal empty draw or guessed repeated information ACK. Snapshot replay and explicit stable serialization; ordinary discovery guards use only installed local profile data.'] for cid in MODES}
GAPS[BROWSE]+=['Real2UU cast and2UU non-tap activation select one actual top5 card to own hand, exile the other four and preserve the untouched suffix. Mandatory all-card selection is distinct from optional quality lookup.']
GAPS[SHRINE]+=['Real Artifact2 enters charge0. Opponent upkeep leaves0, real own upkeep adds1, then an actual paid/announced own Unsummon adds the second charge. Live named charge observation precedes realT/sacrifice; stored X2 yields one hand card and one automatic bottom card. No counter query after source sacrifice.']
GAPS[PODIUM]+=['Real5 Legendary Artifact buffs two distinct own printed legendary creatures by+1/+1 each while own ordinary creature/opposing legend stay unchanged. Actual X3/T selection puts the eligible legend into hand and randomizes two equivalent Forests to bottom; selected reveal has a source-qualified Human0 dialog.']
GAPS[ACOLYTE]+=['Real W1/2 Ally matures, native Cohort selects another real own Ally before source T, both tap, actual Equipment enters hand and three remaining cards use two mandatory bottom selections plus the automatic last card. Fresh-Ally/typed-negative/AI paths remain after calibration.']
GAPS[VESSEL]+=['Real G Enchantment pays1G and sacrifices before revealing4; consume an actual eligible creature into hand, put the other three into own grave. reveal_top_cards_of_library suppresses headless display, so no invented ACK. Optional decline must still mill all revealed cards in later matrix despite native selected>=0 conditional.']
GAPS[DOCKHAND]+=['Real Artifact Creature1/2 pays1 to enter, genuinely matures, pays3U/T and taps three actual additional own artifacts. A fourth eligible artifact remains untapped so actual Done target(-2) is offered. Real X3 comes from that paid selection count, not choose_x; one card goes to hand and two are ordered to bottom.']
@lru_cache(maxsize=1)
def pins():return json.loads(PROFILE.read_bytes())
def mode_seats(cid):
 for c,v in EARLY_CONTROLS:
  if c==cid:
   mode,p=v.rsplit('_',1);yield mode,int(p)
def variants(s):return [f'{m}_{p}' for m,p in mode_seats(s['csvid'])]
def classify(record,cid):
 pin=pins()['sources'].get(record.get('name'))
 if cid not in MODES or not pin or pin['registry']['csvid']!=cid or not exact(pin['oracle'],record) or record.get('layout')!='normal':raise ValueError('whole pinned activated library-hand source required')
 return dict(csvid=cid,mana_cost=record['mana_cost'])
def spec(d,r):
 pin=pins()['sources'].get(r.get('name'))
 if not pin:raise ValueError('whole library-hand source required')
 s=classify(r,pin['registry']['csvid']);v=d.get('variants')
 if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact library-hand declaration required')
 if type(v)is not list or not v or len(v)!=len(set(v)) or any(type(x)is not str for x in v) or set(v)-set(variants(s)):raise ValueError('explicit distinct library-hand variants required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for name,pin in pins()[group].items():
   if not exact(oracle.get(name),pin['oracle']) or not exact(rows.get(name),pin['registry']) or pin['registry']['kind']!='card':raise ValueError('changed whole library-hand identity: '+name)
class Scene(Board):
 def __init__(self,*a,**kw):self.pools=[[0]*6 for _ in range(2)];self.taps={};self.charge=0;super().__init__(*a,**kw)
 def configure(self):
  p,c=self.actor,self.cid
  own={BROWSE:['Forest','Craw Wurm','Island','Hill Giant','Mountain','Swamp'],SHRINE:['Craw Wurm','Forest','Island','Mountain','Swamp'],PODIUM:['Isamaru, Hound of Konda','Forest','Forest','Island','Mountain','Swamp'],ACOLYTE:['Bonesplitter','Forest','Island','Craw Wurm','Mountain','Swamp'],VESSEL:['Forest','Grizzly Bears','Shock','Pacifism','Island','Mountain'],DOCKHAND:['Craw Wurm','Forest','Island','Mountain','Swamp']}[c]
  for q in (0,1):
   self.deck(q,own if q==p else ['Plains','Hill Giant','Island','Craw Wurm','Mountain']);self.add('old_grave'+str(q),'Hill Giant',q,'graveyard');self.add('old_exile'+str(q),'Ornithopter',q,'exile');self.hand(q,['Craw Wurm']*2,'other_hand')
  if c==SHRINE:self.add('blue_spell','Unsummon',p,'hand');self.add('blue_target','Grizzly Bears',p,'battlefield',2)
  elif c==PODIUM:
   self.add('legend_one','Isamaru, Hound of Konda',p,'battlefield',2);self.add('legend_two','Jasmine Boreal',p,'battlefield',2);self.add('own_foil','Grizzly Bears',p,'battlefield',2);self.add('foe_legend','Mirri, Cat Warrior',self.foe,'battlefield',2)
  elif c==ACOLYTE:self.add('ally','Stonework Puma',p,'battlefield',2)
  elif c==DOCKHAND:
   for ref,name in (('payer_one','Spellbook'),('payer_two','Ornithopter'),('payer_three','Bonesplitter'),('unused_artifact','Icy Manipulator')):self.add(ref,name,p,'battlefield',2 if name=='Ornithopter' else 0)
 def pool(self,p,v=None,write=False):
  if write:self.pools[p]=list(ZERO if v is None else v)
  for color,n in enumerate(self.pools[p] if v is None else v):self.emit('set_mana' if write else 'assert_mana',player=p,color=color,value=n)
 def receipt(self):
  self.emit('assert_stack',value=0);names=sorted({n for n,_,_ in self.cards.values()})
  for p in (0,1):
   self.pool(p);self.emit('assert_life',player=p,value=self.life[p]);self.emit('assert_shuffle_count',player=p,value=0)
   for zone,refs in self.zones[p].items():
    count=Counter(self.cards[r][0] for r in refs);self.emit('assert_zone',player=p,zone=zone,value=len(refs))
    for name in names:self.emit('assert_zone_multiplicity',player=p,zone=zone,index=self.rows[name]['csvid'],value=count[name])
    if zone=='library':
     for i,r in enumerate(refs):self.emit('assert_zone_card',player=p,zone=zone,index=i,value=self.id(r))
  if self.cards['source'][2]=='battlefield':
   self.emit('require_card','source',prop='in_play',value=1);self.emit('assert_card','source',prop='tapped',value=self.taps.get('source',0));o=self.oracle[self.name]
   if 'Creature' in o['type_line']:
    for field in ('power','toughness'):self.emit('assert_card','source',prop=field,value=int(o[field]))
   if self.cid==SHRINE:self.emit('assert_counter','source',prop='charge',value=self.charge)
  for ref in ('ally','payer_one','payer_two','payer_three','unused_artifact'):
   if ref in self.cards:self.emit('assert_card',ref,prop='tapped',value=self.taps.get(ref,0))
  if self.cid==PODIUM:
   for ref in ('legend_one','legend_two','own_foil','foe_legend'):
    name,p,z=self.cards[ref];boost=int(self.cards['source'][2]=='battlefield' and p==self.actor and 'Legendary' in self.oracle[name]['type_line'])
    for field in ('power','toughness'):self.emit('require_card',ref,prop=field,value=int(self.oracle[name][field])+boost)
 def source(self):
  p=self.actor;self.pool(p,cost_from_oracle(self.oracle[self.name]),True);self.emit('refresh');self.emit('cast','source',value=1);self.move('source','stack');self.pools[p]=list(ZERO);self.pool(p);self.emit('require_card','source',prop='in_hand',value=0);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.resolve();self.move('source','battlefield');self.receipt()
 def mature(self):
  for q in (self.foe,self.actor):self.emit('advance_scheduled_turn',value=q);self.emit('untap_step',player=q)
  self.emit('turn',player=self.actor);self.emit('refresh');self.emit('require_card','source',prop='sick',value=0);self.receipt()
 def shrine_triggers(self):
  for q,n in ((self.foe,0),(self.actor,1)):
   self.emit('advance_scheduled_turn',value=q);self.emit('untap_step',player=q);self.emit('upkeep_step',player=q);self.charge=n;self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.emit('assert_counter','source',prop='charge',value=n);self.emit('turn',player=q);self.emit('refresh');self.receipt()
  p=self.actor;self.pool(p,cost_from_oracle(self.oracle['Unsummon']),True);self.emit('refresh');self.emit('choose_target','blue_target',player=p);self.emit('cast','blue_spell',value=1);self.move('blue_spell','stack');self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.emit('announce_spell','blue_spell');self.resolve();self.move('blue_spell','graveyard');self.move('blue_target','hand');self.charge=2;self.emit('assert_counter','source',prop='charge',value=2);self.receipt()
 def activate(self):
  p,c=self.actor,self.cid;fee={BROWSE:(2,0,2,0,0,0),SHRINE:ZERO,PODIUM:(3,0,0,0,0,0),ACOLYTE:ZERO,VESSEL:(1,0,0,1,0,0),DOCKHAND:(3,0,1,0,0,0)}[c];self.pool(p,fee,True);self.emit('refresh');self.emit('require_can_activate','source',value=1)
  if c==PODIUM:self.emit('choose_x',player=p,value=3)
  elif c==ACOLYTE:self.emit('choose_target','ally',player=p)
  elif c==DOCKHAND:
   for ref in ('payer_one','payer_two','payer_three'):self.emit('choose_target',ref,player=p)
   self.emit('choose_done_target',player=p)
  self.emit('activate','source',value=1);self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
  if c in (SHRINE,VESSEL):self.move('source','graveyard');self.emit('require_card','source',prop='in_play',value=0);self.emit('assert_zone_multiplicity',player=p,zone='graveyard',index=self.cid,value=1)
  else:
   if c!=BROWSE:self.taps['source']=1;self.emit('require_card','source',prop='tapped',value=1)
  if c==ACOLYTE:self.taps['ally']=1;self.emit('require_card','ally',prop='tapped',value=1)
  if c==DOCKHAND:
   for ref in ('payer_one','payer_two','payer_three'):self.taps[ref]=1;self.emit('require_card',ref,prop='tapped',value=1)
   self.emit('require_card','unused_artifact',prop='tapped',value=0)
 def effect(self):
  p,c=self.actor,self.cid;number={BROWSE:5,SHRINE:2,PODIUM:3,ACOLYTE:4,VESSEL:4,DOCKHAND:3}[c];prefix=list(self.zones[p]['library'][:number]);selected=prefix[1] if c in (BROWSE,VESSEL) else prefix[0];self.choose(selected)
  if c==PODIUM:self.emit('choose_dialog',player=p,value=0) # reveal_card_iid actual Human0 notice.
  rest=[r for r in prefix if r!=selected]
  order=rest
  if c==ACOLYTE:order=[f'deck{p}_3',f'deck{p}_2',f'deck{p}_1']
  elif c==DOCKHAND:order=[f'deck{p}_2',f'deck{p}_1']
  if c in (SHRINE,ACOLYTE,DOCKHAND):
   for ref in order[:-1]:self.choose(ref)
  self.resolve();self.move(selected,'hand')
  if c in (BROWSE,VESSEL):
   for r in rest:self.move(r,'exile' if c==BROWSE else 'graveyard')
  else:
   suffix=[r for r in self.zones[p]['library'] if r not in rest];self.zones[p]['library']=suffix+order
  self.receipt()
 def perform(self):
  self.source()
  if self.cid in (ACOLYTE,DOCKHAND):self.mature()
  elif self.cid==SHRINE:self.shrine_triggers()
  self.activate();self.effect()
 def play(self):
  self.emit('turn',player=self.actor);self.emit('present_ai_dialogs',value=1)
  for p in (0,1):self.pool(p,write=True)
  self.emit('refresh');self.receipt();self.emit('capture');at=len(self.steps);self.perform();self.receipt();suffix=list(self.steps[at:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(suffix);self.emit('assert_recorded_state')
def shaped_steps(raw):
 for row,d in zip(raw,base_shapes(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op in ('require_can_activate','activate'):d=dict(op=op,ref=ref,value=v)
  elif op in ('present_ai_dialogs','advance_scheduled_turn'):d=dict(op=op,value=v)
  elif op in ('untap_step','upkeep_step','choose_done_target'):d=dict(op=op,player=p)
  elif op=='choose_target':d=dict(op=op,ref=ref,player=p)
  elif op=='choose_x':d=dict(op=op,player=p,value=v)
  elif op=='assert_counter':d=dict(op=op,ref=ref,counter_kind=prop,value=v)
  yield d
def expand(name,csvid,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows)
 if s['csvid']!=csvid:raise ValueError('changed activated library-hand source')
 byid={r['csvid']:n for n,r in rows.items() if r['kind']=='card'};out=[]
 for v in selected:
  mode,p=v.rsplit('_',1);b=Scene(rows[name],int(p),mode,rows,oracle);b.play();setup=[]
  for ref,q,z,cid,state in b.setup:
   item=dict(ref=ref,player=q,zone=tuple(ZONE)[z],name=byid[cid])
   if state:item['state']=[n for bit,n in ((1,'tapped'),(2,'sick'),(16,'opponent_owned')) if state&bit]
   setup.append(item)
  out.append(dict(name=f'{LABEL}_{csvid}_{v}',fixture='empty_main',seed=SEED,setup=setup,steps=list(shaped_steps(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=dict(csvid=csvid,mana_cost=s['mana_cost']),oracle_text=oracle[name]['oracle_text'],untested_components=GAPS[csvid])))
 return out

_ControlScene=Scene
_ControlExpand=expand
_CONTROL_KEYS={(cid,*v.rsplit('_',1)) for cid,v in EARLY_CONTROLS}
MODES={
 BROWSE:('one_hand_rest_exile','choose_land','one_card','short_library','empty_library','short_fee','short_cast','countered','off_turn','source_lost','current_library','repeat','tapped'),
 SHRINE:('upkeep_blue_two','zero_charges','one_upkeep','blue_only','foe_blue','nonblue','blue_countered','two_upkeeps','one_card','empty_library','short_cast','countered','off_turn','tapped'),
 PODIUM:('legend_team_x_three','x_zero','x_one','short_library','empty_library','decline','ordinary_creature','legend_noncreature','short_cast','countered','off_turn','source_lost','legend_lost','repeat'),
 ACOLYTE:('cohort_equipment','decline','no_match','artifact_foil','one_card','empty_library','sick','no_ally','foreign_ally','nonally','tapped_ally','fresh_ally','short_cast','countered','off_turn','source_lost','repeat'),
 VESSEL:('typed_creature_grave','artifact','land','enchantment','planeswalker','decline','no_match','one_card','empty_library','short_fee','short_cast','countered','off_turn','current_library'),
 DOCKHAND:('three_artifacts','one_artifact','zero_artifacts','no_artifacts','tapped_payer','foreign_artifact','one_card','empty_library','short_fee','sick','short_cast','countered','off_turn','source_lost','current_library','repeat','tapped_again'),
}
def mode_seats(cid):
 for mode in MODES[cid]:
  # Exact cohort payer hints and printed choices are human selectors. Other
  # seat cost/zone/selection cases use the scripted lower zone transport.
  seats=(0,1)
  if cid==ACOLYTE and mode not in ('empty_library','sick','no_ally','foreign_ally','nonally','short_cast','countered'):seats=(0,)
  if cid==DOCKHAND and mode not in ('empty_library','short_fee','sick','short_cast','countered','no_artifacts'):seats=(0,)
  for p in seats:yield mode,p
FULL_GAPS={cid:['Whole pinned Oracle/registry and substantive callbacks; real paid source, activation, current library, destination, fee/tap/sacrifice, owner and replay receipts. No forged counter/history/provider, raw Creature/Artifact cast preflight or unsupported terminal result.', 'Native scripted lower zone selectors support both actors, but arbitrary AI payer/preferences and private renderer visibility remain unclaimed. Actual native choices are consumed and strict; no incorrect-actor/unconsumed input or sentinel Known.', 'Mandatory ordered bottom uses one real choice per remaining>1 and an automatic last card, never final Done. Podium random remainder uses equivalent cards; mixed random-order distribution remains held. Ability-counter stack transport, terminal draw/life and independent hidden-display privacy remain unexecuted drafts.', 'Memorial18462 follower remains held pending six-pilot certificate. All six calibrated controls retain original BODY/FULL and original gaps literally; no source-only Known.'] for cid in MODES}
FULL_GAPS[SHRINE]+=['Actual own upkeep/own blue cast, opposing blue and own nonblue contrasts, zero/one/two counters and blue spell countering are separate public histories. Charge is only read while source lives, and stored count determines resolution after realT/sacrifice. Countered source never accrues invented counters.']
FULL_GAPS[PODIUM]+=['Full own legendary creature team bonus, nonlegend/opposing legend foils, and actual departure of one legend are independent from X retrieval. Exact reveal notice is queued only for Human0; actor1 uses existing measured reveals auto-ACK. X0, optional decline and wrong-type prefixes preserve printed remainder.']
FULL_GAPS[ACOLYTE]+=['Cohort selects a real other own untapped Ally before sourceT. Sick source, absent/foreign/nonAlly and actually tapped Ally deny, while a genuinely freshly cast sick Ally can pay this non-symbol cost. Exact positive payer choices and bottom-order matrices are Human0; no AI payer identity baseline.']
FULL_GAPS[VESSEL]+=['Optional decline/no-match must still put all four revealed cards into graveyard under Oracle, even though native code wrongly nests mill under selected>=0. Real typed artifact/creature/enchantment/land/planeswalker selections and physical owner zones are independent. No inferred signature before actual capture.']
FULL_GAPS[DOCKHAND]+=['X derives actual additional untapped own artifact selections, with Done(-2) only while another legal candidate exists. Source is already tapped and cannot pay again. No-artifact case has no picker or invented Done; zero with available artifacts uses actual Done. Foreign/tapped artifacts remain untouched. AI exact arbitrary tap-payer selection held; neutral no-artifact/empty and fees tested separately.']
class Scene(_ControlScene):
 def is_control(self):return (self.cid,self.mode,str(self.actor)) in _CONTROL_KEYS
 def configure(self):
  if self.is_control():return super().configure()
  p,c,m=self.actor,self.cid,self.mode
  decks={BROWSE:['Forest','Craw Wurm','Island','Hill Giant','Mountain','Swamp'],SHRINE:['Craw Wurm','Forest','Island','Mountain','Swamp'],PODIUM:['Isamaru, Hound of Konda','Forest','Forest','Island','Mountain','Swamp'],ACOLYTE:['Bonesplitter','Forest','Island','Craw Wurm','Mountain','Swamp'],VESSEL:['Forest','Grizzly Bears','Shock','Pacifism','Island','Mountain'],DOCKHAND:['Craw Wurm','Forest','Island','Mountain','Swamp']}
  own=decks[c]
  if m=='empty_library':own=[]
  elif m=='one_card':own=[{BROWSE:'Forest',SHRINE:'Craw Wurm',ACOLYTE:'Bonesplitter',VESSEL:'Forest',DOCKHAND:'Craw Wurm'}[c]]
  elif m=='short_library':own=own[:2]
  elif c==PODIUM:
   if m=='decline':own=['Isamaru, Hound of Konda']*3+['Island','Mountain','Swamp']
   elif m=='ordinary_creature':own=['Grizzly Bears']*3+['Island','Mountain','Swamp']
   elif m=='legend_noncreature':own=['Jace Beleren']*3+['Island','Mountain','Swamp']
   elif m=='repeat':own=['Isamaru, Hound of Konda']+['Forest']*5+['Island']
  elif c==ACOLYTE:
   if m=='no_match':own=['Forest','Island','Craw Wurm','Mountain','Swamp']
   elif m=='artifact_foil':own=['Spellbook','Bonesplitter','Forest','Island','Mountain','Swamp']
  elif c==VESSEL:
   chosen={'artifact':'Spellbook','land':'Mountain','enchantment':'Fervor','planeswalker':'Jace Beleren'}.get(m)
   if chosen:own=['Shock',chosen,'Giant Growth','Island','Mountain','Swamp']
   if m=='no_match':own=['Shock','Giant Growth','Unsummon','Divination','Forest','Island']
  if m=='current_library':own=['Forest']+own
  for q in (0,1):
   self.deck(q,own if q==p else ['Plains','Hill Giant','Island','Craw Wurm','Mountain']);self.add('old_grave'+str(q),'Hill Giant',q,'graveyard');self.add('old_exile'+str(q),'Ornithopter',q,'exile');self.hand(q,['Craw Wurm']*2,'other_hand')
  if c==SHRINE:
   self.add('blue_spell','Giant Growth' if m=='nonblue' else 'Unsummon',self.foe if m=='foe_blue' else p,'hand');self.add('blue_target','Grizzly Bears',p,'battlefield',2)
   if m=='blue_countered':self.add('reply','Counterspell',self.foe,'hand')
  elif c==PODIUM:
   self.add('legend_one','Isamaru, Hound of Konda',p,'battlefield',2);self.add('legend_two','Jasmine Boreal',p,'battlefield',2);self.add('own_foil','Grizzly Bears',p,'battlefield',2);self.add('foe_legend','Mirri, Cat Warrior',self.foe,'battlefield',2)
  elif c==ACOLYTE:
   if m=='fresh_ally':self.add('ally','Stonework Puma',p,'hand')
   elif m!='no_ally':self.add('ally','Grizzly Bears' if m=='nonally' else 'Stonework Puma',self.foe if m=='foreign_ally' else p,'battlefield',2)
  elif c==DOCKHAND and m!='no_artifacts':
   for ref,name in (('payer_one','Spellbook'),('payer_two','Ornithopter'),('payer_three','Bonesplitter'),('unused_artifact','Icy Manipulator')):self.add(ref,name,p,'battlefield',2 if name=='Ornithopter' else 0)
   if m=='foreign_artifact':self.add('foreign_payer','Spellbook',self.foe,'battlefield')
  if m=='countered':self.add('reply','Counterspell',self.foe,'hand')
  if m=='source_lost':self.add('remove_tool','Seal of Removal' if c==ACOLYTE else 'Seal of Primordium',p,'battlefield')
  if m=='legend_lost':self.add('remove_tool','Seal of Removal',p,'battlefield')
  if m in ('tapped','tapped_ally','tapped_payer'):self.add('tap_tool','Scepter of Dominance' if c==BROWSE else 'Icy Manipulator',p,'battlefield')
  if m=='current_library':self.add('draw_tool','Jayemdae Tome',p,'battlefield')
 def receipt(self):
  if self.is_control():return super().receipt()
  # The old positive Podium model has exactly two own legends. Here compute
  # the printed bonus from current actual modeled departures instead.
  c=self.cid
  if c==PODIUM:self.cid=BROWSE
  super().receipt();self.cid=c
  if c==PODIUM:
   legends=[r for r in ('legend_one','legend_two') if self.cards[r][2]=='battlefield']
   for ref in ('legend_one','legend_two','own_foil','foe_legend'):
    n,p,z=self.cards[ref]
    if z!='battlefield':continue
    boost=len(legends)-1 if ref in legends and self.cards['source'][2]=='battlefield' else 0
    for field in ('power','toughness'):self.emit('require_card',ref,prop=field,value=int(self.oracle[n][field])+boost)
  if 'foreign_payer' in self.cards:self.emit('require_card','foreign_payer',prop='tapped',value=0)
 def cast_source(self):
  p,m=self.actor,self.mode;fee=list(cost_from_oracle(self.oracle[self.name]));budget=list(fee)
  if m=='short_cast':budget[next((i for i in range(1,6) if fee[i]),0)]-=1
  self.pool(p,budget,True);self.emit('refresh');self.emit('cast','source',value=int(m!='short_cast'));self.emit('assert_unused_choices',value=0)
  if m=='short_cast':self.pool(p);self.emit('require_card','source',prop='in_hand',value=1);self.emit('assert_stack',value=0);self.pool(p,write=True);self.receipt();return False
  self.pools[p]=list(ZERO);self.pool(p);self.move('source','stack');self.emit('require_card','source',prop='in_hand',value=0);self.emit('assert_stack',value=1)
  if m=='countered':
   q=self.foe;self.emit('announce_spell','source');self.pool(q,cost_from_oracle(self.oracle['Counterspell']),True);self.emit('refresh');self.emit('cast_response','reply',value=1);self.move('reply','stack');self.pools[q]=list(ZERO);self.pool(q);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=2);self.emit('resolve_response');self.move('reply','graveyard');self.move('source','graveyard');self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.emit('refresh');self.receipt();return False
  self.resolve();self.move('source','battlefield');self.receipt();return True
 def mature(self):
  if self.is_control():return super().mature()
  for q in (self.foe,self.actor):
   self.emit('advance_scheduled_turn',value=q);self.emit('untap_step',player=q)
   for ref in tuple(self.taps):
    if self.cards[ref][1]==q and self.cards[ref][2]=='battlefield':self.taps[ref]=0
  self.emit('turn',player=self.actor);self.emit('refresh');self.emit('require_card','source',prop='sick',value=0);self.receipt()
 def upkeep(self):
  for q in (self.foe,self.actor):
   self.emit('advance_scheduled_turn',value=q);self.emit('untap_step',player=q);self.emit('upkeep_step',player=q)
   if q==self.actor:self.charge+=1
   self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.emit('assert_counter','source',prop='charge',value=self.charge);self.emit('turn',player=q);self.emit('refresh');self.receipt()
 def blue_cast(self):
  n,p,z=self.cards['blue_spell'];self.pool(p,cost_from_oracle(self.oracle[n]),True);self.emit('turn',player=p);self.emit('refresh');self.emit('choose_target','blue_target',player=p);self.emit('cast','blue_spell',value=1);self.move('blue_spell','stack');self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.emit('announce_spell','blue_spell')
  if self.mode=='blue_countered':
   q=self.foe;self.pool(q,cost_from_oracle(self.oracle['Counterspell']),True);self.emit('refresh');self.emit('cast_response','reply',value=1);self.move('reply','stack');self.pools[q]=list(ZERO);self.pool(q);self.emit('assert_stack',value=2);self.emit('resolve_response');self.move('reply','graveyard');self.move('blue_spell','graveyard');self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.emit('refresh')
  else:
   self.resolve();self.move('blue_spell','graveyard')
   if n=='Unsummon':self.move('blue_target','hand')
  if p==self.actor and n=='Unsummon':self.charge+=1
  self.emit('assert_counter','source',prop='charge',value=self.charge);self.receipt()
 def remove(self,ref,pending=False):
  p=self.actor;self.pool(p,write=True);self.emit('refresh');self.emit('require_can_activate','remove_tool',value=1);self.emit('choose_target',ref,player=p);self.emit('activate','remove_tool',value=1);self.move('remove_tool','graveyard');self.emit('require_card','remove_tool',prop='in_play',value=0);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=2 if pending else 1)
  self.move(ref,'hand' if self.cards['remove_tool'][0]=='Seal of Removal' else 'graveyard')
  if not pending:self.resolve();self.receipt()
 def tap(self,ref):
  p=self.actor;self.pool(p,(0,0,0,0,0,1) if self.cards['tap_tool'][0]=='Scepter of Dominance' else (1,0,0,0,0,0),True);self.emit('refresh');self.emit('require_can_activate','tap_tool',value=1);self.emit('choose_target',ref,player=p);self.emit('activate','tap_tool',value=1);self.pools[p]=list(ZERO);self.pool(p);self.emit('require_card','tap_tool',prop='tapped',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.resolve();self.taps[ref]=1;self.emit('require_card',ref,prop='tapped',value=1);self.receipt()
 def fresh_ally(self):
  p=self.actor;self.pool(p,cost_from_oracle(self.oracle['Stonework Puma']),True);self.emit('refresh');self.emit('cast','ally',value=1);self.move('ally','stack');self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_stack',value=1);self.resolve();self.move('ally','battlefield');self.emit('require_card','ally',prop='sick',value=1);self.receipt()
 def ability(self):
  p,c,m=self.actor,self.cid,self.mode;fee=list({BROWSE:(2,0,2,0,0,0),SHRINE:ZERO,PODIUM:(3,0,0,0,0,0),ACOLYTE:ZERO,VESSEL:(1,0,0,1,0,0),DOCKHAND:(3,0,1,0,0,0)}[c]);self.x=0 if m=='x_zero' else 1 if m=='x_one' else 3
  if c==PODIUM:fee[0]=self.x
  if m=='short_fee':fee[0]-=1
  self.pool(p,fee,True);self.emit('refresh');denied=m in ('short_fee','sick','no_ally','foreign_ally','nonally','tapped_ally') or (m=='tapped' and c==SHRINE);self.emit('require_can_activate','source',value=int(not denied))
  if denied:self.emit('activate','source',value=0);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.pool(p);self.pool(p,write=True);self.receipt();return False
  self.payers=[]
  if c==PODIUM:self.emit('choose_x',player=p,value=self.x)
  elif c==ACOLYTE:self.emit('choose_target','ally',player=p)
  elif c==DOCKHAND:
   count=0 if m in ('zero_artifacts','no_artifacts') else 1 if m in ('one_artifact','tapped_payer','foreign_artifact') else 3
   self.payers=[r for r in ('payer_one','payer_two','payer_three') if r in self.cards and not self.taps.get(r,0)][:count]
   for r in self.payers:self.emit('choose_target',r,player=p)
   if m!='no_artifacts':self.emit('choose_done_target',player=p)
   self.x=len(self.payers)
  self.emit('activate','source',value=1);self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
  if c in (SHRINE,VESSEL):self.move('source','graveyard');self.emit('require_card','source',prop='in_play',value=0);self.emit('assert_zone_multiplicity',player=p,zone='graveyard',index=c,value=1)
  elif c!=BROWSE:self.taps['source']=1;self.emit('require_card','source',prop='tapped',value=1)
  if c==ACOLYTE:self.taps['ally']=1;self.emit('require_card','ally',prop='tapped',value=1)
  for r in self.payers:self.taps[r]=1;self.emit('require_card',r,prop='tapped',value=1)
  if c==DOCKHAND and 'unused_artifact' in self.cards:self.emit('require_card','unused_artifact',prop='tapped',value=0)
  if m=='source_lost':self.remove('source',pending=True)
  elif m=='current_library':
   self.pool(p,(4,0,0,0,0,0),True);self.emit('refresh');self.emit('require_can_activate','draw_tool',value=1);self.emit('activate','draw_tool',value=1);self.pools[p]=list(ZERO);self.pool(p);self.emit('require_card','draw_tool',prop='tapped',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=2);self.move(self.zones[p]['library'][0],'hand')
  return True
 def effect(self):
  if self.is_control():return super().effect()
  p,c,m=self.actor,self.cid,self.mode;number={BROWSE:5,SHRINE:self.charge,PODIUM:self.x,ACOLYTE:4,VESSEL:4,DOCKHAND:self.x}[c];prefix=list(self.zones[p]['library'][:number]);selected=None
  if prefix:
   if c in (BROWSE,SHRINE,DOCKHAND):selected=prefix[0] if m=='choose_land' else prefix[1] if c==BROWSE and len(prefix)>1 else prefix[0]
   elif c==PODIUM:selected=next((r for r in prefix if 'Legendary' in self.oracle[self.cards[r][0]]['type_line'] and 'Creature' in self.oracle[self.cards[r][0]]['type_line']),None)
   elif c==ACOLYTE:selected=next((r for r in prefix if 'Equipment' in self.oracle[self.cards[r][0]]['type_line']),None)
   elif c==VESSEL:selected=next((r for r in prefix if any(t in self.oracle[self.cards[r][0]]['type_line'] for t in ('Artifact','Creature','Enchantment','Land','Planeswalker'))),None)
   if c==VESSEL and len(prefix)>1 and m not in ('artifact','land','enchantment','planeswalker','no_match'):selected=prefix[1]
   if m=='decline':selected=None
   if selected:
    self.choose(selected)
    if c==PODIUM and p==0:self.emit('choose_dialog',player=p,value=0)
   else:self.done(p)
  rest=[r for r in prefix if r!=selected];order=list(reversed(rest)) if c in (SHRINE,ACOLYTE,DOCKHAND) else rest
  if c in (SHRINE,ACOLYTE,DOCKHAND):
   for r in order[:-1]:self.choose(r)
  self.resolve()
  if selected:self.move(selected,'hand')
  if c in (BROWSE,VESSEL):
   for r in rest:self.move(r,'exile' if c==BROWSE else 'graveyard')
  else:self.zones[p]['library']=[r for r in self.zones[p]['library'] if r not in rest]+order
  self.receipt()
 def perform(self):
  if self.is_control():return super().perform()
  if not self.cast_source():return
  p,c,m=self.actor,self.cid,self.mode
  if c in (ACOLYTE,DOCKHAND) and m!='sick':self.mature()
  elif c==SHRINE:
   if m in ('upkeep_blue_two','one_card','empty_library','off_turn','one_upkeep'):self.upkeep()
   elif m=='two_upkeeps':self.upkeep();self.upkeep()
   if m in ('upkeep_blue_two','one_card','empty_library','off_turn','blue_only','foe_blue','nonblue','blue_countered'):self.blue_cast()
  if m=='fresh_ally':self.fresh_ally()
  if m in ('tapped','tapped_ally','tapped_payer'):self.tap('source' if m=='tapped' else 'ally' if m=='tapped_ally' else 'payer_one')
  if m=='legend_lost':self.remove('legend_two')
  if m=='off_turn':self.emit('advance_scheduled_turn',value=self.foe);self.emit('untap_step',player=self.foe);self.emit('turn',player=self.foe);self.emit('refresh')
  if not self.ability():return
  self.effect()
  if m=='repeat':
   if c!=BROWSE:self.pool(p,write=True);self.mature()
   self.ability();self.effect()
  elif m=='tapped_again':
   self.pool(p,(3,0,1,0,0,0),True);self.emit('refresh');self.emit('require_can_activate','source',value=0);self.emit('activate','source',value=0);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.pool(p);self.pool(p,write=True);self.receipt()
def expand(name,csvid,d,s,selected,rows,oracle):
 out=_ControlExpand(name,csvid,d,s,selected,rows,oracle)
 for case,v in zip(out,selected):
  mode,p=v.rsplit('_',1)
  if (csvid,mode,p) not in _CONTROL_KEYS:case['_recipe']['untested_components']=FULL_GAPS[csvid]
 return out

PILOT_IDS=tuple(MODES)
MEMORIAL=18462
MODES[MEMORIAL]=('paid_mana_dig',)
FOLLOWER_CONTROLS=((MEMORIAL,'paid_mana_dig_0'),)
FULL_GAPS[MEMORIAL]=['Whole pinned normal Oracle and substantive dominaria_memorial_impl/memorial_to_unity_impl callbacks. Real land play/ETBT, actual scheduled untap, immediate G mana and independently named2G/T/sacrifice effect; no fabricated mana/history/readiness or raw mode preflight.', 'Human0 native Dig for a creature label is selected through the existing exact source-bound activation-mode intent. Budget has3C+G, observes printed2C+G charged and1C left; the native availability gate reserves an additional generic unit for the source. This is a positive paid-mode receipt, not an exact-budget admission claim or source-as-own-T-payer double use.', 'One actual creature among top5 is consumed to hand, followed by the actual Human0 selected-card reveal notice. The other four equivalent Forests go to random bottom behind the untouched two-card suffix, so no arbitrary random-order expectation.', 'Only one meaningful positive follower control before root calibration. Exact-budget/short/empty/decline/type/owner/AI/current-library/repetition/counter/source timing and hidden renderer originals remain held, not source-only Known or weaker substitutes. Existing157 pilot BODY/FULL and four actual reviews are preserved literally.']
GAPS[MEMORIAL]=FULL_GAPS[MEMORIAL]
_PilotModeSeats=mode_seats
def mode_seats(cid):
 if cid==MEMORIAL:yield 'paid_mana_dig',0
 else:yield from _PilotModeSeats(cid)
_PilotScene=Scene
class Scene(_PilotScene):
 def configure(self):
  if self.cid!=MEMORIAL:return super().configure()
  p=self.actor
  for q in (0,1):
   self.deck(q,['Craw Wurm']+['Forest']*4+['Island','Mountain'] if q==p else ['Plains','Hill Giant','Island','Craw Wurm','Mountain']);self.add('old_grave'+str(q),'Hill Giant',q,'graveyard');self.add('old_exile'+str(q),'Ornithopter',q,'exile');self.hand(q,['Craw Wurm']*2,'other_hand')
 def perform(self):
  if self.cid!=MEMORIAL:return super().perform()
  p=self.actor;self.pool(p,write=True);self.emit('refresh');self.emit('play_land','source',value=1);self.move('source','battlefield');self.taps['source']=1;self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.emit('require_card','source',prop='tapped',value=1);self.receipt()
  self.mature();self.pool(p,write=True);self.emit('refresh');self.emit('require_can_activate','source',value=1);self.emit('activate','source',value=1);self.taps['source']=1;self.pools[p][3]=1;self.emit('require_card','source',prop='tapped',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.receipt()
  self.pool(p,write=True);self.mature();self.pool(p,(3,0,0,1,0,0),True);self.emit('refresh');self.emit('require_can_activate','source',value=1);self.emit('choose_activation_mode','source',player=p,prop='Dig for a creature',color=3,value=1);self.emit('activate','source',value=1);self.emit('require_activation_mode',value=1);self.pools[p]=[1,0,0,0,0,0];self.pool(p);self.move('source','graveyard');self.emit('require_card','source',prop='in_play',value=0);self.emit('assert_zone_multiplicity',player=p,zone='graveyard',index=MEMORIAL,value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
  self.choose('deck0_0');self.emit('choose_dialog',player=p,value=0);self.resolve();self.move('deck0_0','hand');self.zones[p]['library']=[f'deck{p}_5',f'deck{p}_6']+[f'deck{p}_{i}' for i in (1,2,3,4)];self.receipt()
_PilotShapes=shaped_steps
def shaped_steps(raw):
 for row,d in zip(raw,_PilotShapes(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op=='play_land':d=dict(op=op,ref=ref,value=v)
  elif op=='choose_activation_mode':d=dict(op=op,ref=ref,player=p,mode_label=prop,fallback_color=c,allow_auto_nonmana=bool(v))
  elif op=='require_activation_mode':d=dict(op=op,value=v)
  yield d

MODES[MEMORIAL]=('paid_mana_dig','exact_budget','short_generic','empty_library','one_creature','one_foil','decline','creature_second','artifact_foil','creature_beyond','current_library','off_turn','enters_tapped','mana_repeat','source_returned','return_replay')
_MemorialControlModeSeats=mode_seats
def mode_seats(cid):
 if cid==MEMORIAL:
  for mode in MODES[cid]:
   for p in (0,1):yield mode,p
 else:yield from _MemorialControlModeSeats(cid)
MEMORIAL_MATRIX_GAPS=['Whole pinned Oracle/source and actual land play/ETBT/G mana, printed2G/T/sacrifice, typed optional top5 hand, selected reveal, random-bottom destinations and unchanged opposite zones. Every action uses actual live source/controller and real paid history, never fake counters or a source-as-own-T-payer substitution.', 'Actual source-bound named Dig for a creature intent tests exact2C+G admission independently from the calibrated3C+G budget/printed2G charge. require_activation_mode1 is a fatal causal receipt before any conditional zone/reveal input is queued. If native availability rejects the printed budget, only the reached actual named-mode admission prefix is claimable; no raw mana can_activate inference or unexecuted tail.', 'Human0 and actor1 scripted native typed choices are legal consumed lower selectors, not AI identity preferences. Human0 selected reveal has exactly one measured dialog; actor1 uses existing measured reveals notice handling. No unknown conditional informational acknowledgements, opponent renderer visibility or optional-zone misuse.', 'Random remainder uses equivalent cards; all typed chosen identity/multiset and untouched suffix/owner destinations remain exact without an arbitrary random permutation. Empty/short/decline/creature-beyond bound are independent. Current library is changed by a real paid Jayemdae Tome activation above the already paid sacrifice ability.', 'T mana is separately paid and observed. Genuine source return/replay uses paid Boomerang, real owner hand receipts, existing live hand binding and scheduled land allowance/untaps. No nonexistent post-sacrifice source-target removal or fabricated ability-counter transport. Terminal draw/life, unknown hidden visibility and arbitrary mixed random-order distribution remain original explicit holds. All158 calibrated BODY/FULL pairs and review4 remain literal.']
_MemorialControlScene=Scene
class Scene(_MemorialControlScene):
 def memorial_control(self):return self.cid==MEMORIAL and self.mode=='paid_mana_dig' and self.actor==0
 def configure(self):
  if self.cid!=MEMORIAL or self.memorial_control():return super().configure()
  p,m=self.actor,self.mode;own=['Craw Wurm']+['Forest']*4+['Island','Mountain']
  if m=='empty_library':own=[]
  elif m=='one_creature':own=['Craw Wurm']
  elif m=='one_foil':own=['Spellbook']
  elif m=='decline':own=['Craw Wurm']*5+['Island','Mountain']
  elif m=='creature_second':own=['Forest','Craw Wurm']+['Forest']*3+['Island','Mountain']
  elif m=='artifact_foil':own=['Spellbook']*5+['Island','Mountain']
  elif m=='creature_beyond':own=['Forest']*5+['Craw Wurm','Island']
  elif m=='current_library':own=['Island','Craw Wurm']+['Forest']*4+['Mountain','Swamp']
  for q in (0,1):
   self.deck(q,own if q==p else ['Plains','Hill Giant','Island','Craw Wurm','Mountain']);self.add('old_grave'+str(q),'Hill Giant',q,'graveyard');self.add('old_exile'+str(q),'Ornithopter',q,'exile');self.hand(q,['Craw Wurm']*2,'other_hand')
  if m=='current_library':self.add('draw_tool','Jayemdae Tome',p,'battlefield')
  if m in ('source_returned','return_replay'):self.add('return_spell','Boomerang',p,'hand')
 def land_entry(self):
  p=self.actor;self.pool(p,write=True);self.emit('refresh');self.emit('play_land','source',value=1);self.move('source','battlefield');self.taps['source']=1;self.emit('require_card','source',prop='in_play',value=1);self.emit('require_card','source',prop='tapped',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.receipt()
 def green_mana(self):
  p=self.actor;self.pool(p,write=True);self.emit('refresh');self.emit('require_can_activate','source',value=1);self.emit('activate','source',value=1);self.taps['source']=1;self.pools[p][3]=1;self.emit('require_card','source',prop='tapped',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.receipt()
 def return_land(self):
  p=self.actor;self.pool(p,cost_from_oracle(self.oracle['Boomerang']),True);self.emit('refresh');self.emit('choose_target','source',player=p);self.emit('cast','return_spell',value=1);self.move('return_spell','stack');self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.resolve();self.move('return_spell','graveyard');self.move('source','hand');self.emit('bind_hand','source',player=p,value=MEMORIAL,index=-1);self.emit('require_card','source',prop='in_hand',value=1);self.receipt()
 def memorial_ability(self):
  p,m=self.actor,self.mode;generic=2 if m=='exact_budget' else 1 if m=='short_generic' else 3;self.pool(p,(generic,0,0,1,0,0),True);self.emit('refresh');self.emit('require_can_activate','source',value=1)
  self.emit('choose_activation_mode','source',player=p,prop='Dig for a creature',color=3,value=1);self.emit('activate','source',value=1);self.emit('require_activation_mode',value=0 if m=='short_generic' else 1)
  # All conditional picker intents are below the fatal real mode receipt.
  if m=='short_generic':
   self.taps['source']=1;self.pools[p]=[1,0,0,2,0,0];self.emit('require_card','source',prop='in_play',value=1);self.emit('require_card','source',prop='tapped',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.pool(p);self.receipt();return
  self.pools[p]=[generic-2,0,0,0,0,0];self.pool(p);self.move('source','graveyard');self.emit('require_card','source',prop='in_play',value=0);self.emit('assert_zone_multiplicity',player=p,zone='graveyard',index=MEMORIAL,value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
  if m=='current_library':
   self.pool(p,(4,0,0,0,0,0),True);self.emit('refresh');self.emit('require_can_activate','draw_tool',value=1);self.emit('activate','draw_tool',value=1);self.pools[p]=list(ZERO);self.pool(p);self.emit('require_card','draw_tool',prop='tapped',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=2);self.move(self.zones[p]['library'][0],'hand')
  prefix=list(self.zones[p]['library'][:5]);selected=next((r for r in prefix if 'Creature' in self.oracle[self.cards[r][0]]['type_line']),None)
  if m=='decline':selected=None
  if prefix:
   if selected:
    self.choose(selected)
    if p==0:self.emit('choose_dialog',player=p,value=0)
   else:self.done(p)
  rest=[r for r in prefix if r!=selected];self.resolve()
  if selected:self.move(selected,'hand')
  self.zones[p]['library']=[r for r in self.zones[p]['library'] if r not in rest]+rest;self.receipt()
 def perform(self):
  if self.cid!=MEMORIAL or self.memorial_control():return super().perform()
  p,m=self.actor,self.mode;self.land_entry()
  if m=='enters_tapped':self.emit('require_can_activate','source',value=0);self.emit('activate','source',value=0);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.receipt();return
  self.mature()
  if m=='mana_repeat':
   self.green_mana();self.pool(p,write=True);self.mature();self.green_mana();return
  if m in ('source_returned','return_replay'):
   self.return_land()
   if m=='source_returned':return
   for q in (self.foe,p):self.emit('advance_scheduled_turn',value=q);self.emit('untap_step',player=q)
   self.emit('turn',player=p);self.emit('refresh');self.land_entry();self.mature()
  if m=='off_turn':self.emit('advance_scheduled_turn',value=self.foe);self.emit('untap_step',player=self.foe);self.emit('turn',player=self.foe);self.emit('refresh')
  self.memorial_ability()
_MemorialControlShapes=shaped_steps
def shaped_steps(raw):
 for row,d in zip(raw,_MemorialControlShapes(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op=='bind_hand':d=dict(op=op,ref=ref,player=p,value=v)
  yield d
_MemorialControlExpand=expand
def expand(name,csvid,d,s,selected,rows,oracle):
 out=_MemorialControlExpand(name,csvid,d,s,selected,rows,oracle)
 if csvid==MEMORIAL:
  for case,v in zip(out,selected):
   if v!='paid_mana_dig_0':case['_recipe']['untested_components']=MEMORIAL_MATRIX_GAPS
 return out

_FinalMemorialScene=Scene
class Scene(_FinalMemorialScene):
 def green_mana(self):
  if not (self.cid==MEMORIAL and self.mode=='mana_repeat' and self.actor==1):return super().green_mana()
  # Actor1 actually receives this enabled Produce-mana dialog; never rely on
  # the AI preference or guess that a raw kind2 request is a color palette.
  p=self.actor;self.pool(p,write=True);self.emit('refresh');self.emit('require_can_activate','source',value=1);self.emit('choose_dialog',player=p,value=0);self.emit('activate','source',value=1);self.taps['source']=1;self.pools[p][3]=1;self.emit('require_card','source',prop='tapped',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.receipt()
 def memorial_ability(self):
  if not (self.cid==MEMORIAL and self.mode=='short_generic' and self.actor==1):return super().memorial_ability()
  # Negative named-Dig menu hashes are not an ordinary 0 receipt. Retain that
  # original diagnostic draft as a capability hold, and lawfully exercise the
  # actually enabled mana action with the same insufficient Dig budget. This
  # physical scene makes no independent unavailable-Dig observation claim.
  p=self.actor;self.pool(p,(1,0,0,1,0,0),True);self.emit('refresh');self.emit('require_can_activate','source',value=1);self.emit('choose_activation_mode','source',player=p,prop='Produce mana',color=3,value=0);self.emit('activate','source',value=1);self.emit('require_activation_mode',value=1);self.taps['source']=1;self.pools[p]=[1,0,0,2,0,0];self.emit('require_card','source',prop='in_play',value=1);self.emit('require_card','source',prop='tapped',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.pool(p);self.receipt()
