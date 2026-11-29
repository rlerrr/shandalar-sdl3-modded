"""Paid bounded target-library inspection and printed physical rider controls."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import json
from recipes import cost_from_oracle
from hand_and_library_choice_spells_recipes import _CalibratedScene as Board,exact,shaped_steps as base_shapes
FAMILY='activated_target_library_inspection';LABEL='ActivatedTargetLibraryInspectionRecipe';SEED=9027
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json');ZONE=dict(hand=0,battlefield=1,library=2,graveyard=3,exile=4);ZERO=(0,)*6
WAND,INFORMANT,WITCH,MOONRING=2809,7897,7985,9608
MODES={WAND:('pay_nonland',),INFORMANT:('mill_nonland',),WITCH:('exile_second',),MOONRING:('blue_two_look',)}
EARLY_CONTROLS=((WAND,'pay_nonland_0'),(INFORMANT,'mill_nonland_0'),(WITCH,'exile_second_0'),(MOONRING,'blue_two_look_0'))
GAPS={cid:['Whole pinned source/witness Oracle and registry, substantive live source callback. Real legal-main source payment or land play, actual printed activation cost and consumed native selection; no forged callback/history/subtype/readiness/counter.', 'Four positive Human0 controls only before root calibration. Full printed rider, own/opponent scope, fee/empty/decline/timing/replay and actor1 paths remain explicit matrix intentions; Rootwater Mystic3550 follower is held.', 'Exact offered count/card means the actual native chooser request contents after a consumed source-qualified selection. It is not a claim about opponent renderer or private information visibility. Known nonempty source states permit one measured notice; no repeated speculative ACK, optional-zone misuse or source-only Known.', 'Legal unoffered AI preferences are not Oracle failures. Preserve AI selector/dialog-policy and separate mode-observer limits instead of forcing absent choices or certifying unused plans. Snapshot replay and stable explicit serialization.'] for cid in MODES}
GAPS[WAND]+=['Actual Artifact2 cast and free T target-opponent activation are followed by one show_deck Done then actual Pay2life dialog0. Exact actor life18 and target-owner nonland library-to-grave movement are independent. Land/decline/low-life/repeat and AI policy remain after calibration.']
GAPS[INFORMANT]+=['Actual printed1{U/B}1/2 source uses the uniquely affordable U vector1C1U, then genuine maturity and2 plus T. Human show_deck selection itself means mill, not an ACK before a second dialog. B payment and unoffered AI optional strategies remain full-matrix drafts.']
GAPS[WITCH]+=['Actual B1/1 source uses printed1 plus a real own Grizzly Bears sacrifice before selecting the actual opponent. Human chooses the second of the actual top2 to exile, with no shuffle. Own-player illegal-target-mask negative is an observer hold; no illegal scripted click or raw availability Known.']
GAPS[MOONRING]+=['Real Land-Island play enters tapped, followed by actual scheduled untaps and two real own blue permanents. Offered Look control funds2U and expects1U left under printedU cost, then exact opponent top1 request with unchanged library. Global query is mana_producer, so unoffered lower-budget/blue-threshold mode denial is not inferred. Separate T mana and other riders wait for matrix.']
@lru_cache(maxsize=1)
def pins():return json.loads(PROFILE.read_bytes())
def mode_seats(cid):
 for c,v in EARLY_CONTROLS:
  if c==cid:
   mode,p=v.rsplit('_',1);yield mode,int(p)
def variants(s):return [f'{m}_{p}' for m,p in mode_seats(s['csvid'])]
def classify(record,cid):
 pin=pins()['sources'].get(record.get('name'))
 if cid not in MODES or not pin or pin['registry']['csvid']!=cid or not exact(pin['oracle'],record) or record.get('layout')!='normal':raise ValueError('whole pinned target-library source required')
 return dict(csvid=cid,mana_cost=record['mana_cost'])
def spec(d,r):
 pin=pins()['sources'].get(r.get('name'))
 if not pin:raise ValueError('whole target-library source required')
 s=classify(r,pin['registry']['csvid']);v=d.get('variants')
 if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact target-library declaration required')
 if type(v)is not list or not v or len(v)!=len(set(v)) or any(type(x)is not str for x in v) or set(v)-set(variants(s)):raise ValueError('explicit distinct target-library variants required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for name,pin in pins()[group].items():
   if not exact(oracle.get(name),pin['oracle']) or not exact(rows.get(name),pin['registry']) or pin['registry']['kind']!='card':raise ValueError('changed whole target-library identity: '+name)
def source_fee(record):
 if record['mana_cost']=='{1}{U/B}':return [1,0,1,0,0,0]
 return cost_from_oracle(record)
class Scene(Board):
 def __init__(self,*a,**kw):self.pools=[[0]*6 for _ in range(2)];self.tapped=False;super().__init__(*a,**kw)
 def configure(self):
  p=self.actor;self.target=self.foe
  for q in (0,1):
   deck=(['Island','Craw Wurm','Swamp','Hill Giant','Mountain'] if self.cid==WITCH else ['Craw Wurm','Forest','Island','Hill Giant','Swamp']) if q==self.target else ['Plains','Hill Giant','Island','Craw Wurm','Mountain']
   self.deck(q,deck);self.add('old_grave'+str(q),'Hill Giant',q,'graveyard');self.add('old_exile'+str(q),'Ornithopter',q,'exile');self.hand(q,['Craw Wurm']*2,'other_hand')
  if self.cid==WITCH:self.add('payer','Grizzly Bears',p,'battlefield',2)
  if self.cid==MOONRING:self.add('blue_one','Prodigal Sorcerer',p,'battlefield',2);self.add('blue_two','Wind Drake',p,'battlefield',2)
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
   self.emit('require_card','source',prop='in_play',value=1);self.emit('assert_card','source',prop='tapped',value=int(self.tapped))
   record=self.oracle[self.name]
   if 'Creature' in record['type_line']:
    self.emit('assert_card','source',prop='power',value=int(record['power']));self.emit('assert_card','source',prop='toughness',value=int(record['toughness']))
 def source(self):
  p=self.actor
  if self.cid==MOONRING:
   self.emit('play_land','source',value=1);self.move('source','battlefield');self.tapped=True;self.emit('require_card','source',prop='tapped',value=1);self.receipt()
  else:
   self.pool(p,source_fee(self.oracle[self.name]),True);self.emit('refresh');self.emit('cast','source',value=1);self.move('source','stack');self.pools[p]=list(ZERO);self.pool(p);self.emit('require_card','source',prop='in_hand',value=0);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.resolve();self.move('source','battlefield');self.receipt()
 def mature(self):
  for p in (self.foe,self.actor):self.emit('advance_scheduled_turn',value=p);self.emit('untap_step',player=p)
  self.tapped=False;self.emit('turn',player=self.actor);self.emit('refresh')
  if self.cid==INFORMANT:self.emit('require_card','source',prop='sick',value=0)
  self.emit('require_card','source',prop='tapped',value=0);self.receipt()
 def activation(self):
  p,c=self.actor,self.cid;fee={WAND:ZERO,INFORMANT:(2,0,0,0,0,0),WITCH:(1,0,0,0,0,0),MOONRING:(0,0,2,0,0,0)}[c];self.pool(p,fee,True);self.emit('refresh');self.emit('require_can_activate','source',value=1)
  if c==WITCH:self.emit('choose_target','payer',player=p)
  if c==MOONRING:self.emit('choose_dialog',player=p,value=1)
  self.emit('choose_player',player=p,value=self.target);self.emit('activate','source',value=1);self.pools[p]=[0,0,1,0,0,0] if c==MOONRING else list(ZERO);self.pool(p)
  if c==WITCH:
   self.move('payer','graveyard');self.emit('require_card','payer',prop='in_play',value=0);self.emit('assert_zone_multiplicity',player=p,zone='graveyard',index=self.id('payer'),value=1)
  else:self.tapped=True;self.emit('require_card','source',prop='tapped',value=1)
  self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
  ref=f'deck{self.target}_{1 if c==WITCH else 0}'
  if c in (WAND,MOONRING):self.done(p)
  else:self.choose(ref)
  if c==WAND:self.emit('choose_dialog',player=p,value=0)
  self.resolve()
  if c==WAND:self.life[p]-=2
  if c!=MOONRING:self.move(ref,'exile' if c==WITCH else 'graveyard')
  self.emit('assert_offered_count',value=2 if c==WITCH else 1)
  # The exact current native request, not an opponent-renderer visibility claim.
  offered=[f'deck{self.target}_0',f'deck{self.target}_1'] if c==WITCH else [f'deck{self.target}_0']
  for i,r in enumerate(offered):self.emit('assert_offered_card',index=i,value=self.id(r))
  self.receipt()
 def perform(self):
  self.source()
  if self.cid in (INFORMANT,MOONRING):self.mature()
  self.activation()
 def play(self):
  self.emit('turn',player=self.actor);self.emit('present_ai_dialogs',value=1)
  for p in (0,1):self.pool(p,write=True)
  self.emit('refresh');self.receipt();self.emit('capture');at=len(self.steps);self.perform();self.receipt();suffix=list(self.steps[at:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(suffix);self.emit('assert_recorded_state')
def shaped_steps(raw):
 for row,d in zip(raw,base_shapes(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op in ('require_can_activate','activate','play_land'):d=dict(op=op,ref=ref,value=v)
  elif op in ('present_ai_dialogs','advance_scheduled_turn'):d=dict(op=op,value=v)
  elif op=='untap_step':d=dict(op=op,player=p)
  elif op=='choose_target':d=dict(op=op,ref=ref,player=p)
  elif op=='assert_offered_card':d=dict(op=op,index=i,value=v)
  yield d
def expand(name,csvid,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows)
 if s['csvid']!=csvid:raise ValueError('changed target-library source')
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
 WAND:('pay_nonland','decline','land_top','artifact_top','own_target','empty_library','one_card','repeat','tapped_again','source_lost','short_cast','countered','off_turn'),
 INFORMANT:('mill_nonland','mill_land','decline','own_target','black_payment','empty_library','one_card','repeat','short_fee','sick','tapped_again','source_lost','short_cast','countered','off_turn'),
 WITCH:('exile_second','exile_first','one_card','empty_library','sac_self','repeat','short_fee','short_cast','countered','off_turn','sac_tapped','sac_shroud','foreign_payer_foil','noncreature_foil','not_search'),
 MOONRING:('blue_two_look','own_target','empty_library','one_card','repeat','off_turn','mana','one_blue_mana','opponent_blue_mana','nonblue_mana','enters_tapped'),
}
def mode_seats(cid):
 for mode in MODES[cid]:
  seats=(0,1)
  if cid==INFORMANT and mode not in ('empty_library','short_fee','sick','short_cast','countered'):seats=(0,)
  if cid==WITCH and mode not in ('sac_self','one_card','empty_library','short_fee','short_cast','countered','off_turn'):seats=(0,)
  for p in seats:yield mode,p
FULL_GAPS={cid:['Whole pinned Oracle/registry, real legal-main paid source or real Land-Island play. Actual printed costs, native menus and physical owner/library/grave/exile/tap/life/count/source/replay receipts; no forged counters/history/readiness/provider or raw cast preflight.', 'Exact native request count/card is an actual consumed callback output, not private renderer visibility. Only source-qualified fixed-count informational acknowledgements are queued. Empty library produces no notice; no guessed conditional ACK or optional-zone misuse.', 'Generic Creature/Artifact/Sorcery offturn cast rejection and terminal empty draw remain adapter holds. Positive offturn activated abilities use actual scheduled opponent main; all normal source casts occur in the actual controller main.', 'Mystic3550 remains held until pilot calibration. No source-only signatures, AI strategy baselines, incorrect-actor/unconsumed/illegal-input Known or weakened printed expectations.'] for cid in MODES}
FULL_GAPS[WAND]+=['Hosted do_dialog routes to a real scripted player-stamped dialog before AI preference, so both seats may lawfully choose Pay2 or Pass. Land top has no life-payment dialog. Source destruction while activation is pending does not cancel its paid effect; exact life18 and target owner destinations remain required.']
FULL_GAPS[INFORMANT]+=['Native IS_AI skips the human show_deck optional mill selector. Exact mill/decline/own-target/B-payment/repeat/source-left/land choices are Human0; actor1 independently tests real paid hybrid U source/countering, genuine shortage/sickness and deterministic empty-library activation. Original AI exact-choice intents are held instead of forcing unoffered hints or claiming a lawful keep as a bug.']
FULL_GAPS[WITCH]+=['Human sacrifice is selected before player target; AI positive uses the Witch as its only own creature and no guessed payer hint. Native AI top-card preference is given two equivalent eligible Forests or a single Forest; selected identity/order is not an AI strategy rule.', 'Real tapped or printed-Shroud creatures may be sacrificed as costs, since sacrifice is not targeting. Own actual creature is sacrificed while foreign/noncreature foils survive. Aven Mindcensor checks that looking at top2 is not a library search; chosen card remains lawful in both bounded/expanded native offers.', 'Printed opponent-only negative player-mask remains an explicit observation hold; no illegal own-player scripted click. Whole Oracle targets the actual opponent in all supported positive scenes.']
FULL_GAPS[MOONRING]+=['Real ETBT/land allowance and U mana are independent from Look. Positive Look funds2U to reach the native gate and expects printed U charge with1U left, with two actual own blue permanents. AI source chooses Look directly and has no Human DIALOG; its actual singleton notice remains player-stamped.', 'One-blue/opponent-only/nonblue scenes exercise the always-legal normal T mana ability at zero floating funds. They do not claim independent unavailable-Look mode proof, since global availability is mana_producer and its native preliminary Look gate testsUU. Those original printed-U/blue-threshold negative mode drafts remain explicit holds.']
class Scene(_ControlScene):
 def is_control(self):return (self.cid,self.mode,str(self.actor)) in _CONTROL_KEYS
 def configure(self):
  if self.is_control():return super().configure()
  p,c,m=self.actor,self.cid,self.mode;self.target=p if m=='own_target' else self.foe
  for q in (0,1):
   deck=(['Island','Craw Wurm','Swamp','Hill Giant','Mountain'] if c==WITCH else ['Craw Wurm','Hill Giant','Island','Forest','Swamp']) if q==self.target else ['Plains','Hill Giant','Island','Craw Wurm','Mountain']
   if c==WITCH and p==1 and q==self.target:deck=['Forest','Forest','Swamp','Hill Giant','Mountain']
   if q==self.target:
    if m=='empty_library':deck=[]
    elif m=='one_card':deck=deck[:1]
    elif m in ('land_top','mill_land'):deck[0]='Forest'
    elif m=='artifact_top':deck[0]='Spellbook'
   self.deck(q,deck);self.add('old_grave'+str(q),'Hill Giant',q,'graveyard');self.add('old_exile'+str(q),'Ornithopter',q,'exile');self.hand(q,['Craw Wurm']*2,'other_hand')
  if c==WITCH and p==0 and m!='sac_self':
   self.add('payer','Deadly Insect' if m=='sac_shroud' else 'Grizzly Bears',p,'battlefield',2)
   if m=='repeat':self.add('payer2','Grizzly Bears',p,'battlefield',2)
   if m=='sac_tapped':self.add('tap_tool','Icy Manipulator',p,'battlefield')
   if m=='foreign_payer_foil':self.add('foreign_foil','Grizzly Bears',self.foe,'battlefield',2)
   if m=='noncreature_foil':self.add('type_foil','Spellbook',p,'battlefield')
   if m=='not_search':self.add('search_foil','Aven Mindcensor',p,'battlefield',2)
  if c==MOONRING:
   blue_owner=self.foe if m=='opponent_blue_mana' else p
   if m=='nonblue_mana':self.add('nonblue_one','Grizzly Bears',p,'battlefield',2);self.add('nonblue_two','Ornithopter',p,'battlefield',2)
   else:
    self.add('blue_one','Prodigal Sorcerer',blue_owner,'battlefield',2)
    if m!='one_blue_mana':self.add('blue_two','Wind Drake',blue_owner,'battlefield',2)
  if m=='countered':self.add('reply','Counterspell',self.foe,'hand')
  if m=='source_lost':self.add('remove_tool','Seal of Primordium' if c==WAND else 'Seal of Removal',p,'battlefield')
 def cast_source(self):
  p,m,c=self.actor,self.mode,self.cid
  if c==MOONRING:return super().source()
  fee=source_fee(self.oracle[self.name]);fee=[1,1,0,0,0,0] if m=='black_payment' else list(fee);budget=list(fee)
  if m=='short_cast':budget[next((i for i in range(1,6) if fee[i]),0)]-=1
  self.pool(p,budget,True);self.emit('refresh');self.emit('cast','source',value=int(m!='short_cast'));self.emit('assert_unused_choices',value=0)
  if m=='short_cast':self.pool(p);self.emit('require_card','source',prop='in_hand',value=1);self.emit('assert_stack',value=0);self.pool(p,write=True);self.receipt();return False
  self.pools[p]=list(ZERO);self.pool(p);self.move('source','stack');self.emit('require_card','source',prop='in_hand',value=0);self.emit('assert_stack',value=1)
  if m=='countered':
   q=self.foe;self.emit('announce_spell','source');self.pool(q,cost_from_oracle(self.oracle['Counterspell']),True);self.emit('refresh');self.emit('cast_response','reply',value=1);self.move('reply','stack');self.pools[q]=list(ZERO);self.pool(q);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=2);self.emit('resolve_response');self.move('reply','graveyard');self.move('source','graveyard');self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.emit('refresh');self.receipt();return False
  self.resolve();self.move('source','battlefield');self.receipt();return True
 def tap_payer(self):
  p=self.actor;self.pool(p,(1,0,0,0,0,0),True);self.emit('refresh');self.emit('require_can_activate','tap_tool',value=1);self.emit('choose_target','payer',player=p);self.emit('activate','tap_tool',value=1);self.pools[p]=list(ZERO);self.pool(p);self.emit('require_card','tap_tool',prop='tapped',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.resolve();self.emit('require_card','payer',prop='tapped',value=1);self.receipt()
 def source_response(self):
  p=self.actor;self.pool(p,write=True);self.emit('refresh');self.emit('require_can_activate','remove_tool',value=1);self.emit('choose_target','source',player=p);self.emit('activate','remove_tool',value=1);self.move('remove_tool','graveyard');self.emit('require_card','remove_tool',prop='in_play',value=0);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=2);self.move('source','graveyard' if self.cid==WAND else 'hand')
 def ability(self,second=False):
  p,m,c=self.actor,self.mode,self.cid;fee=list({WAND:ZERO,INFORMANT:(2,0,0,0,0,0),WITCH:(1,0,0,0,0,0),MOONRING:(0,0,2,0,0,0)}[c])
  if m=='short_fee':fee[0]-=1
  self.pool(p,fee,True);self.emit('refresh');denied=m in ('short_fee','sick');self.emit('require_can_activate','source',value=int(not denied))
  if denied:self.emit('activate','source',value=0);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.pool(p);self.pool(p,write=True);self.receipt();return
  payer=None
  if c==WITCH:
   payer='source' if p==1 or m=='sac_self' else 'payer2' if second else 'payer'
   if p==0:self.emit('choose_target',payer,player=p)
  if c==MOONRING and p==0:self.emit('choose_dialog',player=p,value=1)
  self.emit('choose_player',player=p,value=self.target);self.emit('activate','source',value=1);self.pools[p]=[0,0,1,0,0,0] if c==MOONRING else list(ZERO);self.pool(p)
  if c==WITCH:self.move(payer,'graveyard');self.emit('require_card',payer,prop='in_play',value=0);self.emit('assert_zone_multiplicity',player=p,zone='graveyard',index=self.id(payer),value=sum(self.id(r)==self.id(payer) for r in self.zones[p]['graveyard']))
  else:self.tapped=True;self.emit('require_card','source',prop='tapped',value=1)
  self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
  if m=='source_lost':self.source_response()
  prefix=list(self.zones[self.target]['library'][:2 if c==WITCH else 1]);selected=None;pay=False
  if prefix:
   if c==WITCH:
    selected=prefix[0] if m=='exile_first' or p==1 else prefix[-1];self.choose(selected)
   elif c==INFORMANT:
    if p!=0:raise ValueError('unoffered AI optional choice must remain held')
    if m=='decline':self.done(p)
    else:selected=prefix[0];self.choose(selected)
   else:
    self.done(p)
    if c==WAND and 'Land' not in self.oracle[self.cards[prefix[0]][0]]['type_line']:
     pay=m!='decline';self.emit('choose_dialog',player=p,value=int(not pay))
     if pay:selected=prefix[0]
  self.resolve()
  if selected is not None:self.move(selected,'exile' if c==WITCH else 'graveyard')
  if pay:self.life[p]-=2
  if prefix:
   self.emit('assert_offered_count',value=len(prefix))
   for i,r in enumerate(prefix):self.emit('assert_offered_card',index=i,value=self.id(r))
  self.receipt()
 def mana_mode(self):
  p=self.actor;self.pool(p,write=True);self.emit('refresh');self.emit('require_can_activate','source',value=1);self.emit('activate','source',value=1);self.tapped=True;self.pools[p][2]=1;self.emit('require_card','source',prop='tapped',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.receipt()
 def perform(self):
  if self.is_control():return super().perform()
  if self.cid==MOONRING:self.cast_source()
  elif not self.cast_source():return
  c,m,p=self.cid,self.mode,self.actor
  if c==MOONRING and m=='enters_tapped':self.emit('require_can_activate','source',value=0);self.emit('activate','source',value=0);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.receipt();return
  if c in (INFORMANT,MOONRING) and m!='sick':self.mature()
  if m=='sac_tapped':self.tap_payer()
  if m=='off_turn':self.emit('advance_scheduled_turn',value=self.foe);self.emit('untap_step',player=self.foe);self.emit('turn',player=self.foe);self.emit('refresh')
  if c==MOONRING and m in ('mana','one_blue_mana','opponent_blue_mana','nonblue_mana'):self.mana_mode();return
  self.ability()
  if m=='repeat':
   if c!=WITCH:self.pool(p,write=True);self.mature()
   self.ability(second=True)
  elif m=='tapped_again':
   self.pool(p,(2,0,0,0,0,0) if c==INFORMANT else ZERO,True);self.emit('refresh');self.emit('require_can_activate','source',value=0);self.emit('activate','source',value=0);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.pool(p);self.pool(p,write=True);self.receipt()
_ControlShapes=shaped_steps
def shaped_steps(raw):
 for row,d in zip(raw,_ControlShapes(raw)):
  yield d
def expand(name,csvid,d,s,selected,rows,oracle):
 out=_ControlExpand(name,csvid,d,s,selected,rows,oracle)
 for case,v in zip(out,selected):
  mode,p=v.rsplit('_',1)
  if (csvid,mode,p) not in _CONTROL_KEYS:case['_recipe']['untested_components']=FULL_GAPS[csvid]
 return out

MYSTIC=3550
MODES[MYSTIC]=('look_other',)
FOLLOWER_CONTROLS=((MYSTIC,'look_other_0'),)
FULL_GAPS[MYSTIC]=['Whole pinned Rootwater Mystic U1/1 Merfolk Wizard. Actual paid legal-main U source then printed1U non-tap activation targets the real opponent and returns an actual native top1 request; consume exactly one source-qualified Done and independently require unchanged physical libraries/hands/graves/exile/life, exact fee and untapped source.', 'One Human0 follower control only before root calibration; both-seat/own-target/empty/current-top/repeat/shortage/counter/source/tapped boundaries remain explicit matrix intentions. Native request contents are not a renderer visibility or compulsory hidden-zone find claim.', 'No forged callback/history/state/counter, raw Creature cast preflight, guessed conditional or repeated ACK, optional-zone misuse, inferred source-only Known or AI preference baseline. All90 certified pilot BODY/FULL pairs remain literal.']
GAPS[MYSTIC]=FULL_GAPS[MYSTIC]
_PilotModeSeats=mode_seats
def mode_seats(cid):
 if cid==MYSTIC:yield 'look_other',0
 else:yield from _PilotModeSeats(cid)
_PilotScene=Scene
class Scene(_PilotScene):
 def inspect(self):
  p=self.actor;self.pool(p,(1,0,1,0,0,0),True);self.emit('refresh');self.emit('require_can_activate','source',value=1);self.emit('choose_player',player=p,value=self.target);self.emit('activate','source',value=1);self.pools[p]=list(ZERO);self.pool(p);self.emit('require_card','source',prop='tapped',value=0);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
  self.done(p);self.resolve();self.emit('assert_offered_count',value=1);self.emit('assert_offered_card',index=0,value=self.id(self.zones[self.target]['library'][0]));self.receipt()
 def perform(self):
  if self.cid!=MYSTIC:return super().perform()
  if self.cast_source():self.inspect()

MODES[MYSTIC]=('look_other','look_own','empty_library','one_card','repeat','tapped_usable','short_fee','short_generic','short_cast','countered','off_turn','source_lost','top_changed')
_MysticControlModeSeats=mode_seats
def mode_seats(cid):
 if cid==MYSTIC:
  for mode in MODES[cid]:
   for p in (0,1):yield mode,p
 else:yield from _MysticControlModeSeats(cid)
MYSTIC_FULL_GAPS=['Whole pinned U1/1 Merfolk Wizard and printed1U non-tap targeted top1 inspection. Real paid source, exact mana, own/opposing target, empty/singleton/current top, real repeated fees, countering/source return/offturn and actual Icy-tapped source are independent physical/native request receipts.', 'Both actors receive only the unconditional actual show_deck request when the known target library is nonempty; one measured Done and native offered count/card are function outputs, not opponent renderer/private-visibility or AI preference claims. Empty library has no request; unknown conditional information ACK remains held.', 'A real paid Jayemdae Tome activation by the targeted player above the pending inspection draws one actual card and changes that player library top before resolution. The source controller still looks at exactly the current top1; independent paid4/tap/draw/target hand/library and no-draw-by-Mystic receipts are preserved.', 'No counterfeit history/counters/callbacks, fake tapped/sick state, raw Creature CAN_CAST preflight, guessed optional or repeated notice, terminal empty-draw result or source-only Known. All91 previously captured BODY/FULL pairs and the existing Thoughtpicker review remain literal.']
_MysticControlScene=Scene
class Scene(_MysticControlScene):
 def configure(self):
  if self.cid!=MYSTIC or self.mode=='look_other' and self.actor==0:return super().configure()
  mode=self.mode
  if mode=='look_own':self.mode='own_target'
  super().configure();self.mode=mode
  if mode=='tapped_usable':self.add('tap_tool','Icy Manipulator',self.actor,'battlefield')
  elif mode=='top_changed':self.add('draw_tool','Jayemdae Tome',self.target,'battlefield')
 def tap_mystic(self):
  p=self.actor;self.pool(p,(1,0,0,0,0,0),True);self.emit('refresh');self.emit('require_can_activate','tap_tool',value=1);self.emit('choose_target','source',player=p);self.emit('activate','tap_tool',value=1);self.pools[p]=list(ZERO);self.pool(p);self.emit('require_card','tap_tool',prop='tapped',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.resolve();self.tapped=True;self.emit('require_card','source',prop='tapped',value=1);self.receipt()
 def inspect_full(self):
  p,m=self.actor,self.mode;budget=[1,0,1,0,0,0]
  if m=='short_fee':budget[2]=0
  elif m=='short_generic':budget[0]=0
  self.pool(p,budget,True);self.emit('refresh');denied=m in ('short_fee','short_generic');self.emit('require_can_activate','source',value=int(not denied))
  if denied:self.emit('activate','source',value=0);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.pool(p);self.pool(p,write=True);self.receipt();return
  self.emit('choose_player',player=p,value=self.target);self.emit('activate','source',value=1);self.pools[p]=list(ZERO);self.pool(p);self.emit('require_card','source',prop='tapped',value=int(self.tapped));self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
  if m=='source_lost':self.source_response()
  elif m=='top_changed':
   q=self.target;self.pool(q,(4,0,0,0,0,0),True);self.emit('refresh');self.emit('require_can_activate','draw_tool',value=1);self.emit('activate','draw_tool',value=1);self.pools[q]=list(ZERO);self.pool(q);self.emit('require_card','draw_tool',prop='tapped',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=2);self.move(self.zones[q]['library'][0],'hand')
  refs=list(self.zones[self.target]['library'][:1])
  if refs:self.done(p)
  self.resolve()
  if refs:self.emit('assert_offered_count',value=1);self.emit('assert_offered_card',index=0,value=self.id(refs[0]))
  self.receipt()
 def perform(self):
  if self.cid!=MYSTIC or self.mode=='look_other' and self.actor==0:return super().perform()
  if not self.cast_source():return
  if self.mode=='tapped_usable':self.tap_mystic()
  if self.mode=='off_turn':self.emit('advance_scheduled_turn',value=self.foe);self.emit('untap_step',player=self.foe);self.emit('turn',player=self.foe);self.emit('refresh')
  self.inspect_full()
  if self.mode=='repeat':self.inspect_full()
_MysticControlExpand=expand
def expand(name,csvid,d,s,selected,rows,oracle):
 out=_MysticControlExpand(name,csvid,d,s,selected,rows,oracle)
 if csvid==MYSTIC:
  for case,v in zip(out,selected):
   if v!='look_other_0':case['_recipe']['untested_components']=MYSTIC_FULL_GAPS
 return out
