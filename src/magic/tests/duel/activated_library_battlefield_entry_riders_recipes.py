"""Batch029 initial actual paid library-to-battlefield controls."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import json
from recipes import cost_from_oracle
from hand_and_library_choice_spells_recipes import _CalibratedScene as Board,exact,shaped_steps as base_shapes
FAMILY='activated_library_battlefield_entry_riders';LABEL='ActivatedLibraryBattlefieldEntryRidersRecipe';SEED=9029
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json');ZONE=dict(hand=0,battlefield=1,library=2,graveyard=3,exile=4);ZERO=(0,)*6
ZOOLOGIST,RAID,MAYAEL,MUZZIO=5761,9568,10011,14047
MODES={ZOOLOGIST:('creature_entry',),RAID:('green_haste_next_end',),MAYAEL:('power_five_ordered',),MUZZIO:('artifact_max_four',)}
EARLY_CONTROLS=tuple((cid,modes[0]+'_0') for cid,modes in MODES.items())
GAPS={cid:['Batch029 controls-first packet with complete pinned source/witness Oracle and substantive callbacks. One Human0 positive control per source; expanded matrices wait for actual root calibration. No source-only Known or unsupported checkpoint/baseline assumptions.', 'Real source cast fees, native paid activation/readiness, actual bounded library selection and unique existing permanent binding. Correct battlefield destination is independent of temporary hand transport in native helpers. No fabricated cast/ETB/history/counter/MV/power or future-slot reference.', 'Optional typed lookup may decline. A positive reward needs a consumed legal native choice, not a compulsory hidden find. Mandatory bottom selections shrink until one remains automatically, with no final Done. Opponent/AI preferences and private renderer visibility are not inferred.', 'Full negative/short/empty/owner/current-library/reuse/fee/source-loss/counter/timing and both-seat originals remain explicit in unsupported-intents.json, to be qualified after positive controls. No terminal result-1, unsupported sentinel, repeated speculative information ACK or protocol/unused Known.'] for cid in MODES}
GAPS[ZOOLOGIST]+=['Native source directly shows the known singleton before creature-versus-noncreature dispatch. Draft queues one actual-source-qualified Human0 Done; root control capture must calibrate its precise notice order. Any speculative duplicate display is a capability boundary, never guessed repeated acknowledgements.']
GAPS[RAID]+=['Printed source3R/G and activation2R/G are paid separately using unambiguous Red-only then Green-only pools; no automatic two-color preference is asserted. Native charge_mana_hybrid auto-selects its sole legal option and therefore no unoffered payment dialog is queued.', 'Full printed haste is exercised by an actual fresh native attack, and next-end sacrifice by the real cleanup→end_turn_phase path plus resolution. No setter or direct destroy substitutes for these riders. Post-beginning-of-end-step priority original remains held if not naturally expressible.', 'Native branch has no explicit reveal display call. Correct printed reveal intention remains recorded, while actual battlefield/grave destinations are observable. No invented reveal notice or private renderer receipt.']
GAPS[MAYAEL]+=['The printed filter is creature power>=5, independently of mana value or toughness. Fire Elemental5/4 is selected while Air Elemental4/4 is a foil. Actual rest uses native ordered bottom.']
GAPS[MUZZIO]+=['Look count is greatest mana value among real own artifacts at resolution, not their number or total, and not source creature mana value. Own Icy Manipulator4, Bonesplitter1 and Ornithopter0 establish X4 while opposing artifact cannot increase it. Native helper hand transport is followed by real put_into_play, with final battlefield reward required.']
@lru_cache(maxsize=1)
def pins():return json.loads(PROFILE.read_bytes())
def mode_seats(cid):
 for mode in MODES[cid]:yield mode,0
def variants(s):return [f'{mode}_{p}' for mode,p in mode_seats(s['csvid'])]
def classify(record,cid):
 pin=pins()['sources'].get(record.get('name'))
 if cid not in MODES or not pin or pin['registry']['csvid']!=cid or not exact(pin['oracle'],record) or record.get('layout')!='normal':raise ValueError('whole pinned library battlefield entry source required')
 return dict(csvid=cid,mana_cost=record['mana_cost'])
def spec(d,r):
 pin=pins()['sources'].get(r.get('name'))
 if not pin:raise ValueError('whole pinned source required')
 s=classify(r,pin['registry']['csvid']);v=d.get('variants')
 if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact library battlefield declaration required')
 if type(v)is not list or not v or len(v)!=len(set(v)) or any(type(x)is not str for x in v) or set(v)-set(variants(s)):raise ValueError('explicit distinct supported draft variants required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for name,pin in pins()[group].items():
   if not exact(oracle.get(name),pin['oracle']) or not exact(rows.get(name),pin['registry']) or pin['registry']['kind']!='card':raise ValueError('changed whole library battlefield identity: '+name)
class Scene(Board):
 def __init__(self,*a,**kw):self.pools=[[0]*6 for _ in range(2)];self.taps={};super().__init__(*a,**kw)
 def configure(self):
  p,c=self.actor,self.cid
  own=['Air Elemental','Fire Elemental','Forest','Island','Mountain','Plains'] if c==MAYAEL else ['Grizzly Bears','Spellbook','Forest','Island','Mountain','Plains'] if c==MUZZIO else ['Craw Wurm','Forest','Island','Mountain','Plains']
  for q in (0,1):
   self.deck(q,own if q==p else ['Plains','Hill Giant','Island','Craw Wurm','Mountain']);self.hand(q,['Craw Wurm']*2,'other_hand');self.add('old_grave'+str(q),'Hill Giant',q,'graveyard');self.add('old_exile'+str(q),'Ornithopter',q,'exile')
  if c==MUZZIO:
   for ref,name in (('own_max','Icy Manipulator'),('own_low','Bonesplitter'),('own_zero','Ornithopter')):self.add(ref,name,p,'battlefield',2 if name=='Ornithopter' else 0)
   self.add('foreign_foil','Jayemdae Tome',self.foe,'battlefield')
 def pool(self,p,v=None,write=False):
  if write:self.pools[p]=list(ZERO if v is None else v)
  for color,n in enumerate(self.pools[p] if v is None else v):self.emit('set_mana' if write else 'assert_mana',player=p,color=color,value=n)
 def receipt(self):
  self.emit('assert_stack',value=0);names=sorted({n for n,_,_ in self.cards.values()})
  for p in (0,1):
   self.pool(p);self.emit('assert_life',player=p,value=self.life[p]);self.emit('assert_shuffle_count',player=p,value=0)
   for zone,refs in self.zones[p].items():
    counts=Counter(self.cards[r][0] for r in refs);self.emit('assert_zone',player=p,zone=zone,value=len(refs))
    for name in names:self.emit('assert_zone_multiplicity',player=p,zone=zone,index=self.rows[name]['csvid'],value=counts[name])
    if zone=='library':
     for i,r in enumerate(refs):self.emit('assert_zone_card',player=p,zone=zone,index=i,value=self.id(r))
  for ref,(name,p,z) in self.cards.items():
   if z!='battlefield':continue
   self.emit('require_card',ref,prop='in_play',value=1);self.emit('assert_card',ref,prop='tapped',value=self.taps.get(ref,0))
   if 'Creature' in self.oracle[name]['type_line']:
    for field in ('power','toughness'):self.emit('require_card',ref,prop=field,value=int(self.oracle[name][field]))
 def source(self):
  p=self.actor;fee=(3,0,0,0,1,0) if self.cid==RAID else cost_from_oracle(self.oracle[self.name]);self.pool(p,fee,True);self.emit('refresh');self.emit('cast','source',value=1);self.move('source','stack');self.pools[p]=list(ZERO);self.pool(p);self.emit('require_card','source',prop='in_hand',value=0);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.resolve();self.move('source','battlefield');self.receipt()
 def mature(self):
  for q in (self.foe,self.actor):self.emit('advance_scheduled_turn',value=q);self.emit('untap_step',player=q)
  self.emit('turn',player=self.actor);self.emit('refresh');self.emit('require_card','source',prop='sick',value=0);self.receipt()
 def ability(self):
  p,c=self.actor,self.cid;fee={ZOOLOGIST:(3,0,0,1,0,0),RAID:(2,0,0,1,0,0),MAYAEL:(3,0,0,1,1,1),MUZZIO:(3,0,1,0,0,0)}[c];self.pool(p,fee,True);self.emit('refresh');self.emit('require_can_activate','source',value=1);self.emit('activate','source',value=1);self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
  if c!=RAID:self.taps['source']=1;self.emit('require_card','source',prop='tapped',value=1)
 def deployment(self):
  p,c=self.actor,self.cid;number={ZOOLOGIST:1,RAID:1,MAYAEL:5,MUZZIO:4}[c];prefix=list(self.zones[p]['library'][:number]);selected=prefix[1] if c in (MAYAEL,MUZZIO) else prefix[0];rest=[r for r in prefix if r!=selected]
  if c==ZOOLOGIST:self.done(p)
  elif c in (MAYAEL,MUZZIO):
   self.choose(selected)
   for r in list(reversed(rest))[:-1]:self.choose(r)
  self.resolve();self.move(selected,'battlefield');self.emit('bind_permanent',selected,player=p,value=self.id(selected),index=-1);self.emit('require_card',selected,prop='in_play',value=1)
  if c in (MAYAEL,MUZZIO):self.zones[p]['library']=[r for r in self.zones[p]['library'] if r not in rest]+list(reversed(rest))
  self.receipt();return selected
 def raid_riders(self,ref):
  p=self.actor;self.emit('turn',player=p);self.emit('begin_attackers');self.emit('attack',ref,value=1);self.taps[ref]=1;self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.life[self.foe]-=6;self.emit('end_combat');self.receipt();self.emit('cleanup');self.resolve();self.move(ref,'graveyard');self.receipt()
 def perform(self):
  self.source()
  if self.cid!=RAID:self.mature()
  self.ability();chosen=self.deployment()
  if self.cid==RAID:self.raid_riders(chosen)
 def play(self):
  self.emit('turn',player=self.actor);self.emit('present_ai_dialogs',value=1)
  for p in (0,1):self.pool(p,write=True)
  self.emit('refresh');self.receipt();self.emit('capture');at=len(self.steps);self.perform();self.receipt();suffix=list(self.steps[at:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(suffix);self.emit('assert_recorded_state')
def shaped_steps(raw):
 for row,d in zip(raw,base_shapes(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op in ('require_can_activate','activate','attack'):d=dict(op=op,ref=ref,value=v)
  elif op in ('present_ai_dialogs','advance_scheduled_turn'):d=dict(op=op,value=v)
  elif op in ('untap_step','upkeep_step'):d=dict(op=op,player=p)
  elif op=='bind_permanent':d=dict(op=op,ref=ref,player=p,value=v,index=i)
  yield d
def expand(name,csvid,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows)
 if s['csvid']!=csvid:raise ValueError('changed library battlefield source')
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
 ZOOLOGIST:('creature_entry','land_top','spell_top','one_card','empty_library','short_fee','short_cast','countered','sick','tapped_again','source_lost','current_library','repeat','off_turn','persistent'),
 RAID:('green_haste_next_end','red_activation','land_top','spell_top','one_card','empty_library','short_fee','short_cast','countered','repeat','source_lost','returned_before_end','blocked','current_library','off_turn','tapped'),
 MAYAEL:('power_five_ordered','high_toughness_foil','decline','no_match','one_eligible','one_ineligible','creature_beyond','empty_library','short_fee','short_cast','countered','sick','tapped_again','source_lost','current_library','repeat','off_turn','persistent'),
 MUZZIO:('artifact_max_four','artifact_creature','max_one','no_artifacts','foe_only','decline','no_match','one_card','empty_library','short_fee','short_cast','countered','sick','tapped_again','source_lost','max_departed','current_library','repeat','off_turn','persistent'),
}
NEW_CONTROLS=((ZOOLOGIST,'land_top_0'),(RAID,'red_activation_0'),(MAYAEL,'high_toughness_foil_0'),(MUZZIO,'max_one_0'))
def mode_seats(cid):
 for mode in MODES[cid]:
  for p in ((0,) if mode in ('source_lost','current_library','returned_before_end','blocked','tapped','max_departed') else (0,1)):yield mode,p
FULL_GAPS={cid:['Whole pinned source/witness Oracle and substantive native callbacks. Actual legal-main source cast, printed mana/hybrid/T costs, current bounded library, typed optional selection, owner/controller destinations, live entered object and independent P/T, exact remainder and snapshot replay. No fabricated history/counter/threshold/X/readiness/ETB/callback or source-only Known.', 'All four calibrated controls retain exact BODY/FULL and original gaps. Expanded lower native zone selectors and direct singleton show_deck support actual actor-stamped requests for either seat; positive choices must be consumed, not inferred from AI preference or a mandatory hidden find. No mask-1/unused/protocol Known.', 'Mandatory bottom uses actual shrinking selections while remaining>1 and automatic last-card movement; no final Done. No arbitrary AI order or private renderer visibility claim. Empty/short/current-resolution library and source departure are independent.', 'Human0 complex ordinary response/source-return/current-library/tap/bounce combat scenes use existing qualified native actions. Unqualified actor1 priority/menu versions remain original held intents rather than guessed inputs or weaker observations. Terminal draw/life, generic offturn source-cast denial and ability-counter transport remain explicit holds.'] for cid in MODES}
FULL_GAPS[ZOOLOGIST]+=['One native show_deck notice is queued only when a real top card exists, followed by mandatory creature entry or noncreature grave movement. It is never a quality optional cancel. Repeat uses real source untap and distinct entered creature IDs, and normal creatures persist through real end turn.']
FULL_GAPS[RAID]+=['Actual source3R or3G and activation2G or2R are funded separately as one legal hybrid option. Both-color ambiguous payment-menu original remains held pending an observed input contract, without changing either printed alternative.', 'Successful creature entry has actual immediate haste combat and normal nontoken grave sacrifice at next end step; blocked CW survives2 marked damage then sacrifices, opposing blocker dies normally. Offturn entry sacrifices at that next opposing end step without an illegal offturn attack. A real returned creature stays in owner hand through expiry, and source departure does not cancel the paid effect or delayed rider.', 'Native branch lacks an explicit reveal display call; full printed reveal intention remains recorded. No fabricated display input, renderer receipt, direct destroy or sickness/attack setter. Unknown post-beginning-of-end-step priority remains held.']
FULL_GAPS[MAYAEL]+=['Independent printed creature power>=5, not mana value/toughness: Fire Elemental5/4 qualifies, Air Elemental4/4 and Wall of Stone0/8 are foils. Optional decline/no match bottoms all five. Existing live binder observes actual native battlefield reward and never substitutes hand/free cast.']
FULL_GAPS[MUZZIO]+=['Look X is maximum mana value of currently controlled artifacts, not count/sum/source creature/opposing artifact. Real own highest artifact destruction above the pending ability changes X4Ã¢â€ â€™1; no own artifacts gives0. Selected Artifact Creature and noncreature artifact both enter, and helper temporary-hand transport is not the final reward.', 'Decline/no-match intended Oracle remains no reward and full ordered bottom, even if the substantive callback mishandles helper negative returns. Any actual ordinary/crash result requires exact clean capture and source/platform review; no inferred signatures, invalid input or synthetic fallback.']
def printed_mana_value(record):
 return 0 if record['mana_cost']=='{0}' else sum(cost_from_oracle(record))
class Scene(_ControlScene):
 def is_control(self):return (self.cid,self.mode,str(self.actor)) in _CONTROL_KEYS
 def configure(self):
  if self.is_control():return super().configure()
  p,c,m=self.actor,self.cid,self.mode
  own=['Air Elemental','Fire Elemental','Forest','Island','Mountain','Plains'] if c==MAYAEL else ['Grizzly Bears','Spellbook','Forest','Island','Mountain','Plains'] if c==MUZZIO else ['Craw Wurm','Forest','Island','Mountain','Plains']
  if m=='empty_library':own=[]
  elif m=='land_top':own[0]='Forest'
  elif m=='spell_top':own[0]='Counterspell'
  elif m=='one_card':own=['Spellbook' if c==MUZZIO else 'Craw Wurm']
  elif c==MAYAEL:
   if m=='one_eligible':own=['Fire Elemental']
   elif m=='one_ineligible':own=['Air Elemental']
   elif m=='high_toughness_foil':own[0]='Wall of Stone'
   elif m=='decline':own=['Fire Elemental']*5+['Forest','Island']
   elif m=='no_match':own=['Air Elemental','Wall of Stone','Grizzly Bears','Forest','Island','Mountain']
   elif m=='creature_beyond':own=['Air Elemental']*5+['Fire Elemental','Forest']
   elif m=='repeat':own=['Air Elemental','Fire Elemental','Forest','Island','Mountain','Craw Wurm','Plains']
  elif c==MUZZIO:
   if m=='artifact_creature':own[1]='Ornithopter'
   elif m=='max_one':own=['Ornithopter','Grizzly Bears','Forest','Island','Mountain','Plains']
   elif m=='max_departed':own=['Spellbook','Grizzly Bears','Forest','Island','Mountain','Plains']
   elif m=='decline':own=['Spellbook']*4+['Forest','Island']
   elif m=='no_match':own=['Grizzly Bears','Forest','Island','Mountain','Plains','Forest']
   elif m=='repeat':own=['Grizzly Bears','Mind Stone','Forest','Island','Spellbook','Mountain','Plains']
  elif m=='repeat':own=['Craw Wurm','Fire Elemental','Forest','Island','Mountain','Plains']
  if m=='current_library':own=['Forest']+own
  for q in (0,1):
   self.deck(q,own if q==p else ['Plains','Hill Giant','Island','Craw Wurm','Mountain']);self.hand(q,['Craw Wurm']*2,'other_hand');self.add('old_grave'+str(q),'Hill Giant',q,'graveyard');self.add('old_exile'+str(q),'Ornithopter',q,'exile')
  if c==MUZZIO:
   if m not in ('no_artifacts','foe_only'):
    payers=(('own_low','Bonesplitter'),('own_zero','Spellbook')) if m=='max_one' else (('own_max','Icy Manipulator'),('own_low','Bonesplitter'),('own_zero','Spellbook' if m=='artifact_creature' else 'Ornithopter'))
    for ref,name in payers:self.add(ref,name,p,'battlefield',2 if name=='Ornithopter' else 0)
   self.add('foreign_foil','Jayemdae Tome',self.foe,'battlefield')
  if m=='countered':self.add('reply','Counterspell',self.foe,'hand')
  if m=='current_library':self.add('draw_tool','Jayemdae Tome',p,'battlefield')
  if m in ('source_lost','max_departed','returned_before_end'):self.add('remove_tool','Seal of Primordium' if m=='max_departed' or c==RAID and m=='source_lost' else 'Seal of Removal',p,'battlefield')
  if m=='blocked':self.add('blocker','Grizzly Bears',self.foe,'battlefield',2)
  if m=='tapped':self.add('tap_tool','Scepter of Dominance',p,'battlefield')
 def cast_source(self):
  p,c,m=self.actor,self.cid,self.mode;fee=list((3,0,0,1,0,0) if c==RAID and m=='red_activation' else (3,0,0,0,1,0) if c==RAID else cost_from_oracle(self.oracle[self.name]));budget=list(fee)
  if m=='short_cast':budget[next((i for i in range(1,6) if fee[i]),0)]-=1
  self.pool(p,budget,True);self.emit('refresh');self.emit('cast','source',value=int(m!='short_cast'));self.emit('assert_unused_choices',value=0)
  if m=='short_cast':self.emit('require_card','source',prop='in_hand',value=1);self.pool(p);self.emit('assert_stack',value=0);self.pool(p,write=True);self.receipt();return False
  self.move('source','stack');self.pools[p]=list(ZERO);self.pool(p);self.emit('require_card','source',prop='in_hand',value=0);self.emit('assert_stack',value=1)
  if m=='countered':
   q=self.foe;self.emit('announce_spell','source');self.pool(q,cost_from_oracle(self.oracle['Counterspell']),True);self.emit('refresh');self.emit('cast_response','reply',value=1);self.move('reply','stack');self.pools[q]=list(ZERO);self.pool(q);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=2);self.emit('resolve_response');self.move('reply','graveyard');self.move('source','graveyard');self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.emit('refresh');self.receipt();return False
  self.resolve();self.move('source','battlefield');self.receipt();return True
 def mature(self):
  if self.is_control():return super().mature()
  for q in (self.foe,self.actor):
   self.emit('advance_scheduled_turn',value=q);self.emit('untap_step',player=q)
   for r in tuple(self.taps):
    if self.cards[r][1]==q and self.cards[r][2]=='battlefield':self.taps[r]=0
  self.emit('turn',player=self.actor);self.emit('refresh');self.emit('require_card','source',prop='sick',value=0);self.receipt()
 def remove(self,ref,pending=False):
  p=self.actor;self.pool(p,write=True);self.emit('refresh');self.emit('require_can_activate','remove_tool',value=1);self.emit('choose_target',ref,player=p);self.emit('activate','remove_tool',value=1);self.move('remove_tool','graveyard');self.emit('require_card','remove_tool',prop='in_play',value=0);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=2 if pending else 1)
  dest='graveyard' if self.cards['remove_tool'][0]=='Seal of Primordium' else 'hand';self.move(ref,dest);self.taps[ref]=0
  if not pending:self.resolve();self.receipt()
 def tap_source(self):
  p=self.actor;self.pool(p,(0,0,0,0,0,1),True);self.emit('refresh');self.emit('require_can_activate','tap_tool',value=1);self.emit('choose_target','source',player=p);self.emit('activate','tap_tool',value=1);self.taps['tap_tool']=1;self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.resolve();self.taps['source']=1;self.emit('require_card','source',prop='tapped',value=1);self.receipt()
 def ability(self,second=False):
  if self.is_control():return super().ability()
  p,c,m=self.actor,self.cid,self.mode;fee=list({ZOOLOGIST:(3,0,0,1,0,0),RAID:(2,0,0,1,0,0),MAYAEL:(3,0,0,1,1,1),MUZZIO:(3,0,1,0,0,0)}[c])
  if c==RAID and (m=='red_activation' or second):fee=[2,0,0,0,1,0]
  if m=='short_fee':fee[0]-=1
  self.pool(p,fee,True);self.emit('refresh');denied=m in ('short_fee','sick');self.emit('require_can_activate','source',value=int(not denied))
  if denied:
   self.emit('activate','source',value=0)
   if c!=RAID:self.emit('require_card','source',prop='tapped',value=0)
   self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.pool(p);self.pool(p,write=True);self.receipt();return False
  self.emit('activate','source',value=1);self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
  if c!=RAID:self.taps['source']=1;self.emit('require_card','source',prop='tapped',value=1)
  if m=='source_lost':self.remove('source',pending=True)
  elif m=='max_departed':self.remove('own_max',pending=True)
  elif m=='current_library':
   self.pool(p,(4,0,0,0,0,0),True);self.emit('refresh');self.emit('require_can_activate','draw_tool',value=1);self.emit('activate','draw_tool',value=1);self.taps['draw_tool']=1;self.pools[p]=list(ZERO);self.pool(p);self.emit('require_card','draw_tool',prop='tapped',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=2);self.move(self.zones[p]['library'][0],'hand')
  return True
 def deployment(self):
  if self.is_control():return super().deployment()
  p,c,m=self.actor,self.cid,self.mode
  if c==MUZZIO:number=max((printed_mana_value(self.oracle[n]) for n,q,z in self.cards.values() if q==p and z=='battlefield' and 'Artifact' in self.oracle[n]['type_line']),default=0)
  else:number=5 if c==MAYAEL else 1
  prefix=list(self.zones[p]['library'][:number]);selected=None
  if prefix:
   if c==ZOOLOGIST:self.done(p)
   if c in (ZOOLOGIST,RAID):selected=prefix[0] if 'Creature' in self.oracle[self.cards[prefix[0]][0]]['type_line'] else None
   elif c==MAYAEL:selected=next((r for r in prefix if 'Creature' in self.oracle[self.cards[r][0]]['type_line'] and int(self.oracle[self.cards[r][0]]['power'])>=5),None)
   else:selected=next((r for r in prefix if 'Artifact' in self.oracle[self.cards[r][0]]['type_line']),None)
   if m=='decline':selected=None
   if c in (MAYAEL,MUZZIO):
    if selected:self.choose(selected)
    else:self.done(p)
  rest=[r for r in prefix if r!=selected]
  if c in (MAYAEL,MUZZIO):
   for r in list(reversed(rest))[:-1]:self.choose(r)
  self.resolve()
  if selected:
   self.move(selected,'battlefield');self.taps[selected]=0;self.emit('bind_permanent',selected,player=p,value=self.id(selected),index=-1);self.emit('require_card',selected,prop='in_play',value=1)
   if c!=RAID and 'Creature' in self.oracle[self.cards[selected][0]]['type_line']:self.emit('require_card',selected,prop='sick',value=1)
  if c in (ZOOLOGIST,RAID):
   if prefix and not selected:self.move(prefix[0],'graveyard')
  else:self.zones[p]['library']=[r for r in self.zones[p]['library'] if r not in rest]+list(reversed(rest))
  if m=='source_lost' and self.cards['source'][2]=='hand':self.emit('bind_hand','source',player=p,value=c,index=-1)
  if len(prefix)==1 and c in (MAYAEL,MUZZIO):
   self.emit('assert_offered_count',value=1);self.emit('assert_offered_legal_card',index=self.id(prefix[0]),value=int(selected is not None))
  self.receipt();return selected
 def raid_end(self,refs):
  p,m=self.actor,self.mode;refs=[r for r in refs if r]
  if refs and m!='off_turn':
   self.emit('turn',player=p);self.emit('begin_attackers')
   for r in refs:self.emit('attack',r,value=1);self.taps[r]=1
   self.emit('finish_attackers');self.resolve();self.emit('begin_blockers')
   if m=='blocked':self.emit('block','blocker',other=refs[0],value=1)
   self.emit('advance_combat');self.emit('combat_damage');self.resolve()
   if m=='blocked':self.move('blocker','graveyard')
   else:self.life[self.foe]-=sum(int(self.oracle[self.cards[r][0]]['power']) for r in refs)
   self.emit('end_combat')
   if m=='blocked':self.emit('assert_card',refs[0],prop='damage',value=2)
   self.receipt()
  if m=='returned_before_end' and refs:self.remove(refs[0]);refs=[]
  self.emit('cleanup');self.resolve()
  for r in refs:self.move(r,'graveyard')
  self.receipt()
 def perform(self):
  if self.is_control():return super().perform()
  self.emit('observe_search_filters',value=1)
  if not self.cast_source():return
  p,c,m=self.actor,self.cid,self.mode
  if c!=RAID and m!='sick':self.mature()
  if m=='tapped':self.tap_source()
  if m=='off_turn':self.emit('advance_scheduled_turn',value=self.foe);self.emit('untap_step',player=self.foe);self.emit('turn',player=self.foe);self.emit('refresh')
  if not self.ability():return
  chosen=[self.deployment()]
  if m=='repeat':
   if c!=RAID:self.pool(p,write=True);self.mature()
   self.ability(second=True);chosen.append(self.deployment())
  if c==RAID:self.raid_end(chosen)
  elif m=='tapped_again':
   self.pool(p,{ZOOLOGIST:(3,0,0,1,0,0),MAYAEL:(3,0,0,1,1,1),MUZZIO:(3,0,1,0,0,0)}[c],True);self.emit('refresh');self.emit('require_can_activate','source',value=0);self.emit('activate','source',value=0);self.emit('require_card','source',prop='tapped',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.pool(p);self.pool(p,write=True);self.receipt()
  elif m=='persistent':self.emit('cleanup');self.resolve();self.receipt()
_ControlShapes=shaped_steps
def shaped_steps(raw):
 for row,d in zip(raw,_ControlShapes(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op=='choose_target':d=dict(op=op,ref=ref,player=p)
  elif op=='block':d=dict(op=op,ref=ref,other=other,value=v)
  elif op=='bind_hand':d=dict(op=op,ref=ref,player=p,value=v,index=i)
  yield d
def expand(name,csvid,d,s,selected,rows,oracle):
 out=_ControlExpand(name,csvid,d,s,selected,rows,oracle)
 for case,v in zip(out,selected):
  mode,p=v.rsplit('_',1)
  if (csvid,mode,p) not in _CONTROL_KEYS:case['_recipe']['untested_components']=FULL_GAPS[csvid]
 return out
