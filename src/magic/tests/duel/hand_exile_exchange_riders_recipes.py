"""Real paid hand exile/exchange and source-linked public return receipts."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import json
from recipes import cost_from_oracle
from hand_and_library_choice_spells_recipes import _CalibratedScene as Board,exact,shaped_steps as base_shapes
FAMILY='hand_exile_exchange_riders';LABEL='HandExileExchangeRidersRecipe';SEED=9023
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json');ZONE=dict(hand=0,battlefield=1,library=2,graveyard=3,exile=4);ZERO=(0,)*6
JAR,SUPPRESS,RACK,BROKER=4019,5441,3268,12889
MODES={JAR:('swap_restore',),SUPPRESS:('next_target_end',),RACK:('exchange',),BROKER:('linked_return',)}
CONTROLS={cid:modes[0]+'_0' for cid,modes in MODES.items()}
EARLY_CONTROLS=((JAR,'swap_restore_0'),(SUPPRESS,'next_target_end_0'),(RACK,'exchange_0'),(RACK,'exchange_1'),(BROKER,'linked_return_0'),(BROKER,'linked_return_1'))
GAPS={cid:['Whole pinned source/witness Oracle and substantive callbacks. Actual legal paid entry, real activation mana/tap/sacrifice, physical hand/library/grave/public exile counts and source-linked return. No manufactured callbacks/legacies/history, exiledby links or reward setters.','Hidden exile is observed through lawful public counts and later public returned hand/library identities. No direct other-player face-down identity, renderer visibility or fabricated face-down flag is claimed. Snapshot replay and explicit deterministic serialization.','Early four-pilot controls plus modal human/AI mirrors only; full supported cost/target/count/source-lifetime/mode/timing matrix remains after actual calibration. Magus8600 remains follower-held. Protocol, unused-plan/sentinel and AI preference failures never become rules knowns.'] for cid in MODES}
GAPS[JAR]+=['Actual paid5 Artifact thenT+sacrifice precedes real APNAP hand exile/draw7. Real end_turn_phase discards current hands and returns only the original linked cards; preexisting exile is separate. Twenty-card decks avoid terminal draw. Face-down identities are not queried while held; return public multisets are exact.']
GAPS[SUPPRESS]+=['Actual paid2B legal main Sorcery targets the opponent. Current-turn EOT must not restore; real scheduled next target turn/untap then end_turn_phase restores once. Hidden exile identity is not inspected. Own-target timing, larger hand and countered/lost-target drafts remain full-pilot intentions.']
GAPS[RACK]+=['Real paid2 entry then1+T. Human0 selects Forest/Island and Done from a larger hand, then chooses exact top order through the real move-to-front/Done loop. AI1 selects two identical Forests and Done, and its unoffered reorder choice stays unconstrained. Printed put-into-hand is distinct from drawing; first controls prove public hand/library replacement, with a real draw-trigger contrast retained for full matrix rather than normalizing native draw_cards. Atomic transient face-down exile/look has no direct mid-resolution visibility observer.']
GAPS[BROKER]+=['Actual paid1UB0/3 creature and genuine scheduled-turn/untap maturity, realT draw1 then hand exile, realUB+T linked return. Source DIALOG defaults autochoose_if_1=0, so both actors have an explicit Draw and exile mode. Human0 Show exiled cards while tapped intentionally returns activate0 without mana/tap change, and human return uses the actual Zone menu; AI returns its sole linked card without that human picker. Look permission is exercised only by its actual human mode, not unsupported renderer assertions.']
@lru_cache(maxsize=1)
def pins():return json.loads(PROFILE.read_bytes())
def mode_seats(cid):
 for mode in MODES[cid]:
  for p in ((0,1) if cid in (RACK,BROKER) else (0,)):yield mode,p
def variants(s):return [f'{m}_{p}' for m,p in mode_seats(s['csvid'])]
def classify(record,cid):
 pin=pins()['sources'].get(record.get('name'))
 if cid not in MODES or not pin or pin['registry']['csvid']!=cid or not exact(pin['oracle'],record) or record.get('layout')!='normal':raise ValueError('whole pinned hand-exile source required')
 return dict(csvid=cid,mana_cost=record['mana_cost'])
def spec(d,r):
 pin=pins()['sources'].get(r.get('name'))
 if not pin:raise ValueError('whole hand-exile source required')
 s=classify(r,pin['registry']['csvid']);v=d.get('variants')
 if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact hand-exile declaration required')
 if type(v)is not list or not v or len(v)!=len(set(v)) or any(type(x)is not str for x in v) or set(v)-set(variants(s)):raise ValueError('explicit distinct hand-exile variants required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for n,p in pins()[group].items():
   if not exact(oracle.get(n),p['oracle']) or not exact(rows.get(n),p['registry']) or p['registry']['kind']!='card':raise ValueError('changed whole hand-exile identity: '+n)
class Scene(Board):
 def __init__(self,*a,**kw):self.pools=[[0]*6 for _ in range(2)];self.hidden=[False,False];self.tapped={};super().__init__(*a,**kw);self.cursor=self.actor
 def configure(self):
  p=self.actor
  for q in (0,1):self.deck(q,['Craw Wurm']*20);self.add('old_grave'+str(q),'Hill Giant',q,'graveyard');self.add('old_exile'+str(q),'Ornithopter',q,'exile')
  if self.cid==JAR:
   for q in (0,1):self.add('original_forest'+str(q),'Forest',q,'hand');self.add('original_island'+str(q),'Island',q,'hand')
  elif self.cid==SUPPRESS:self.add('own_foil','Craw Wurm',p,'hand');self.add('original_forest','Forest',self.foe,'hand');self.add('original_island','Island',self.foe,'hand')
  elif self.cid==RACK:
   self.add('selected0','Forest',p,'hand');self.add('selected1','Island' if p==0 else 'Forest',p,'hand');self.add('retained','Mountain' if p==0 else 'Island',p,'hand')
  else:self.add('cargo','Forest',p,'hand')
 def pool(self,p,v=None,write=False):
  if write:self.pools[p]=list(ZERO if v is None else v)
  for c,n in enumerate(self.pools[p] if v is None else v):self.emit('set_mana' if write else 'assert_mana',player=p,color=c,value=n)
 def receipt(self):
  self.emit('assert_stack',value=0);names=sorted({n for n,_,_ in self.cards.values()})
  for p in (0,1):
   self.pool(p);self.emit('assert_life',player=p,value=self.life[p]);self.emit('assert_shuffle_count',player=p,value=0)
   for z,refs in self.zones[p].items():
    count=Counter(self.cards[r][0] for r in refs);self.emit('assert_zone',player=p,zone=z,value=len(refs))
    if z=='exile' and self.hidden[p]:continue
    for n in names:self.emit('assert_zone_multiplicity',player=p,zone=z,index=self.rows[n]['csvid'],value=count[n])
    if z=='library':
     for i,r in enumerate(refs):self.emit('assert_zone_card',player=p,zone=z,index=i,value=self.id(r))
  if self.cards['source'][2]=='battlefield':
   self.emit('require_card','source',prop='in_play',value=1)
   if 'Creature' in self.oracle[self.name]['type_line']:
    for prop in ('power','toughness'):self.emit('assert_card','source',prop=prop,value=int(self.oracle[self.name][prop]))
   self.emit('assert_card','source',prop='tapped',value=int(self.tapped.get('source',False)))
 def paid_source(self,target=None):
  p=self.actor;self.pool(p,cost_from_oracle(self.oracle[self.name]),True);self.emit('refresh')
  if target is not None:self.emit('choose_player',player=p,value=target)
  self.emit('cast','source',value=1);self.move('source','stack');self.pools[p]=list(ZERO);self.pool(p);self.emit('require_card','source',prop='in_hand',value=0);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
 def entry(self):
  self.paid_source();self.resolve();self.move('source','battlefield');self.tapped['source']=False;self.receipt()
 def new_turn(self,p):
  assert p==1-self.cursor;self.emit('advance_scheduled_turn',value=p);self.cursor=p;self.emit('untap_step',player=p)
  if self.cards['source'][2]=='battlefield' and p==self.actor:self.tapped['source']=False
 def end_step(self):self.emit('cleanup');self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.emit('refresh')
 def jar(self):
  self.entry();p=self.actor;self.emit('require_can_activate','source',value=1);self.emit('activate','source',value=1);self.move('source','graveyard');self.emit('assert_card','source',prop='in_play',value=0);self.pool(p);self.emit('assert_stack',value=1);self.emit('assert_unused_choices',value=0);original={q:list(self.zones[q]['hand']) for q in (0,1)}
  for q in (0,1):
   for ref in original[q]:self.move(ref,'exile')
   self.hidden[q]=True
   for _ in range(7):self.move(self.zones[q]['library'][0],'hand')
  self.resolve();self.receipt()
  # new_discard_all invokes the real human mandatory hand selector once per
  # current hand card. AI1 uses its native random path; no AI input is forced.
  for _ in range(7):self.emit('choose_zone_card',player=0,value=self.rows['Craw Wurm']['csvid'])
  self.end_step()
  for q in (0,1):
   for ref in list(self.zones[q]['hand']):self.move(ref,'graveyard')
   for ref in original[q]:self.move(ref,'hand')
   self.hidden[q]=False
  self.receipt();self.new_turn(self.foe);self.end_step();self.receipt()
 def suppress(self):
  q=self.foe;self.paid_source(target=q);self.resolve();self.move('source','graveyard');original=list(self.zones[q]['hand'])
  for ref in original:self.move(ref,'exile')
  self.hidden[q]=True;self.receipt();self.end_step();self.receipt();self.new_turn(q);self.receipt();self.end_step()
  for ref in original:self.move(ref,'hand')
  self.hidden[q]=False;self.receipt();self.new_turn(self.actor);self.end_step();self.receipt()
 def rack(self):
  p=self.actor;self.entry();self.pool(p,[1,0,0,0,0,0],True);self.emit('refresh');self.emit('require_can_activate','source',value=1);self.emit('activate','source',value=1);self.tapped['source']=True;self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.choose('selected0');self.choose('selected1');self.done()
  for ref in ('selected0','selected1'):self.move(ref,'exile')
  for _ in range(2):self.move(self.zones[p]['library'][0],'hand')
  if p==0:self.choose('selected0');self.done()
  self.resolve()
  for ref in ('selected0','selected1'):self.move(ref,'library');self.zones[p]['library'].remove(ref)
  self.zones[p]['library'][0:0]=['selected0','selected1'];self.receipt()
 def broker(self):
  p=self.actor;self.entry();self.emit('assert_card','source',prop='sick',value=1);self.new_turn(self.foe);self.new_turn(p);self.emit('turn',player=p);self.emit('refresh');self.emit('require_card','source',prop='sick',value=0);self.emit('require_can_activate','source',value=1);self.emit('choose_dialog',player=p,value=0);self.emit('activate','source',value=1);self.tapped['source']=True;self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.pool(p);self.choose('cargo');self.move(self.zones[p]['library'][0],'hand');self.move('cargo','exile');self.hidden[p]=True;self.resolve();self.receipt()
  if p==0:
   # Oracle permits the controller to look; native Show is a UI-only action,
   # deliberately cancelling activation without a second tap or mana charge.
   self.emit('require_can_activate','source',value=1);self.emit('choose_dialog',player=p,value=2);self.choose('cargo');self.emit('activate','source',value=0);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.pool(p);self.emit('assert_card','source',prop='tapped',value=1);self.receipt()
  self.new_turn(self.foe);self.new_turn(p);self.emit('turn',player=p);self.pool(p,[0,1,1,0,0,0],True);self.emit('refresh');self.emit('require_can_activate','source',value=1);self.emit('choose_dialog',player=p,value=1);self.emit('activate','source',value=1);self.tapped['source']=True;self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
  if p==0:self.choose('cargo')
  self.resolve();self.move('cargo','hand');self.hidden[p]=False;self.receipt()
 def perform(self):{JAR:self.jar,SUPPRESS:self.suppress,RACK:self.rack,BROKER:self.broker}[self.cid]()
 def play(self):
  self.emit('turn',player=self.actor);self.emit('present_ai_dialogs',value=1)
  for p in (0,1):self.pool(p,write=True)
  self.emit('refresh');self.receipt();self.emit('capture');at=len(self.steps);self.perform();self.receipt();suffix=list(self.steps[at:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(suffix);self.emit('assert_recorded_state')
def shaped_steps(raw):
 for row,d in zip(raw,base_shapes(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op in ('require_can_activate','can_activate','activate'):d=dict(op=op,ref=ref,value=v)
  elif op=='advance_scheduled_turn':d=dict(op=op,value=v)
  elif op=='untap_step':d=dict(op=op,player=p)
  elif op=='present_ai_dialogs':d=dict(op=op,value=v)
  yield d
def expand(name,csvid,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows)
 if s['csvid']!=csvid:raise ValueError('changed hand-exile source')
 byid={r['csvid']:n for n,r in rows.items() if r['kind']=='card'};out=[]
 for v in selected:
  mode,p=v.rsplit('_',1);b=Scene(rows[name],int(p),mode,rows,oracle);b.play();setup=[]
  for ref,q,z,cid,state in b.setup:
   item=dict(ref=ref,player=q,zone=tuple(ZONE)[z],name=byid[cid])
   if state:item['state']=[n for bit,n in ((1,'tapped'),(2,'sick'),(16,'opponent_owned')) if state&bit]
   setup.append(item)
  out.append(dict(name=f'{LABEL}_{csvid}_{v}',card=name,fixture='empty_main',seed=SEED,setup=setup,steps=list(shaped_steps(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[csvid])))
 return out

# Additive calibrated matrix: preserve every original control operation and FULL row.
_ControlScene=Scene
_CONTROL_MODE={c:v[0] for c,v in MODES.items()}
MODES={JAR:('swap_restore','empty','one','asymmetric','late_draw','short_fee','countered'),SUPPRESS:('next_target_end','own_target','empty','one','late_card','short_fee','countered'),RACK:('exchange','zero','one','three','put_not_draw','short_fee','countered'),BROKER:('linked_return','drawn_card','sick','tapped','source_lost','short_fee','countered')}
def mode_seats(cid):
 for mode in MODES[cid]:
  for p in ((1,) if cid==BROKER and mode=='tapped' else (0,1)):yield mode,p

class Scene(_ControlScene):
 def __init__(self,*a,**kw):self.defer_damage=False;super().__init__(*a,**kw)
 def erase(self,ref):
  n,p,z=self.cards.pop(ref);self.zones[p][z].remove(ref);self.setup=[s for s in self.setup if s[0]!=ref]
 def rename_card(self,ref,name):
  _,p,z=self.cards[ref];self.cards[ref]=(name,p,z);self.setup=[(r,q,zz,self.rows[name]['csvid'] if r==ref else cid,st) for r,q,zz,cid,st in self.setup]
 def configure(self):
  super().configure();m,p=self.mode,self.actor
  if m==_CONTROL_MODE[self.cid]:return
  if m=='countered':self.add('reply','Counterspell',self.foe,'hand');return
  if self.cid==JAR:
   if m in ('empty','one','asymmetric'):
    for q in (0,1):
     for r in list(self.zones[q]['hand']):
      if r!='source':self.erase(r)
     ns=[] if m=='empty' else ['Forest'] if m=='one' or q==p else ['Forest','Island','Mountain']
     for i,n in enumerate(ns):self.add(f'original{q}_{i}',n,q,'hand')
   elif m=='late_draw':self.rename_card(f'deck{p}_0','Ancestral Recall')
  elif self.cid==SUPPRESS:
   if m=='empty':
    for r in list(self.zones[self.foe]['hand']):self.erase(r)
   elif m=='one':self.erase('original_island')
   elif m=='late_card':self.add('tome','Jayemdae Tome',self.foe,'battlefield')
  elif self.cid==RACK:
   if m=='three':self.add('selected2','Swamp' if p==0 else 'Forest',p,'hand');self.add('unselected','Craw Wurm',p,'hand')
   elif m=='put_not_draw':
    self.add('dreams','Underworld Dreams',self.foe,'battlefield');self.add('draw_witness','Ancestral Recall',p,'hand');self.add('damage_carrier','Shock',p,'hand')
  elif self.cid==BROKER and m=='source_lost':self.add('cargo2','Island',p,'hand');self.add('bounce','Unsummon',p,'hand')
 def receipt(self):
  at=len(self.steps);super().receipt()
  if self.defer_damage:self.steps[at:]=[s for s in self.steps[at:] if s[0]!='assert_life']
 def cast_extra(self,ref,*,target=None,target_ref=None):
  n,p,z=self.cards[ref];self.pool(p,cost_from_oracle(self.oracle[n]),True);self.emit('refresh')
  if target is not None:self.emit('choose_player',player=p,value=target)
  if target_ref is not None:self.emit('choose_target',ref=target_ref,player=p)
  self.emit('cast',ref,value=1);self.move(ref,'stack');self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.resolve();self.move(ref,'graveyard')
 def short(self):
  p=self.actor
  if self.cid==RACK:
   self.entry();self.emit('require_can_activate','source',value=0);self.emit('activate','source',value=0);self.emit('assert_unused_choices',value=0);self.receipt();return
  fee=cost_from_oracle(self.oracle[self.name]);color=next((c for c in range(1,6) if fee[c]),0);fee[color]-=1;self.pool(p,fee,True);self.emit('refresh');self.emit('cast','source',value=0);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.pool(p);self.emit('assert_card','source',prop='in_hand',value=1);self.pool(p,write=True);self.receipt()
 def countered(self):
  p=self.actor;q=self.foe;self.paid_source(target=q if self.cid==SUPPRESS else None);self.emit('announce_spell','source');self.pool(q,cost_from_oracle(self.oracle['Counterspell']),True);self.emit('refresh');self.emit('cast_response','reply',value=1);self.move('reply','stack');self.pools[q]=list(ZERO);self.pool(q);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=2);self.emit('resolve_response');self.move('reply','graveyard');self.move('source','graveyard');self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.emit('refresh');self.receipt()
 def jar_matrix(self):
  p=self.actor;self.entry();self.emit('require_can_activate','source',value=1);self.emit('activate','source',value=1);self.move('source','graveyard');self.emit('assert_card','source',prop='in_play',value=0);self.emit('assert_stack',value=1);self.pool(p);original={q:list(self.zones[q]['hand']) for q in (0,1)}
  for q in (0,1):
   for r in original[q]:self.move(r,'exile')
   self.hidden[q]=True
   self.draw(q,7)
  self.resolve();self.receipt()
  if self.mode=='late_draw':
   ref=f'deck{p}_0';self.emit('bind_hand',ref,player=p,index=-1,value=self.rows['Ancestral Recall']['csvid']);self.cast_extra(ref,target=p);self.draw(p,3);self.receipt()
  for r in self.zones[0]['hand']:self.emit('choose_zone_card',player=0,value=self.id(r))
  self.end_step()
  for q in (0,1):
   for r in list(self.zones[q]['hand']):self.move(r,'graveyard')
   for r in original[q]:self.move(r,'hand')
   self.hidden[q]=False
  self.receipt();self.new_turn(self.foe);self.end_step();self.receipt()
 def suppress_matrix(self):
  p=self.actor;q=p if self.mode=='own_target' else self.foe;self.paid_source(target=q);self.resolve();self.move('source','graveyard');original=list(self.zones[q]['hand'])
  for r in original:self.move(r,'exile')
  self.hidden[q]=True;self.receipt()
  if self.mode=='late_card':
   self.pool(q,[4,0,0,0,0,0],True);self.emit('refresh');self.emit('require_can_activate','tome',value=1);self.emit('activate','tome',value=1);self.pools[q]=list(ZERO);self.pool(q);self.emit('assert_stack',value=1);self.resolve();self.draw(q,1);self.receipt()
  self.end_step();self.receipt();self.new_turn(self.foe);self.receipt();self.end_step()
  if q==p:self.receipt();self.new_turn(p);self.receipt();self.end_step()
  for r in original:self.move(r,'hand')
  self.hidden[q]=False;self.receipt();self.new_turn(1-self.cursor);self.end_step();self.receipt()
 def rack_matrix(self):
  p=self.actor;self.entry();self.pool(p,[1,0,0,0,0,0],True);self.emit('refresh');self.emit('require_can_activate','source',value=1);self.emit('activate','source',value=1);self.tapped['source']=True;self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
  selected=[] if self.mode=='zero' else ['selected0'] if self.mode=='one' else ['selected0','selected1','selected2'] if self.mode=='three' else ['selected0','selected1']
  for r in selected:self.choose(r);self.move(r,'exile')
  self.done();self.draw(p,len(selected))
  if len(selected)==1:self.done()
  elif selected and p==0:
   # put_on_top reverses the selected prefix; move Island forward first,
   # then Forest, to retain the intended Forest/Island/Swamp order.
   if self.mode=='three':self.choose(selected[1])
   self.choose(selected[0]);self.done()
  if self.mode=='put_not_draw':self.defer_damage=True
  self.resolve()
  for r in selected:self.move(r,'library');self.zones[p]['library'].remove(r)
  self.zones[p]['library'][0:0]=selected;self.receipt()
  if self.mode=='put_not_draw':
   # Printed replacement is PUT, not DRAW. A separate actual Recall establishes
   # the opponent draw-damage witness; Shock plus real EOT settles damage.
   self.cast_extra('draw_witness',target=p);self.draw(p,3);self.cast_extra('damage_carrier',target=self.foe);self.end_step();self.life[p]=17;self.life[self.foe]=18;self.defer_damage=False;self.receipt()
 def mature(self):self.new_turn(self.foe);self.new_turn(self.actor);self.emit('turn',player=self.actor);self.emit('refresh');self.emit('require_card','source',prop='sick',value=0)
 def broker_draw(self,ref):
  p=self.actor;self.emit('require_can_activate','source',value=1);self.emit('choose_dialog',player=p,value=0);self.emit('activate','source',value=1);self.tapped['source']=True;self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.pool(p);self.choose(ref);self.draw(p,1);self.move(ref,'exile');self.hidden[p]=True;self.resolve();self.receipt()
 def broker_return(self,ref):
  p=self.actor;self.pool(p,[0,1,1,0,0,0],True);self.emit('refresh');self.emit('require_can_activate','source',value=1);self.emit('choose_dialog',player=p,value=1);self.emit('activate','source',value=1)
  # A successful paid T return must actually tap. Stop the missing-link path
  # before adding a retrieval intent or claiming any dependent tail.
  if self.mode=='source_lost' and p==0:self.emit('require_card','source',prop='tapped',value=1)
  self.tapped['source']=True;self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
  if p==0:self.choose(ref)
  self.resolve();self.move(ref,'hand');self.receipt()
 def broker_matrix(self):
  p=self.actor;self.entry()
  if self.mode=='sick':self.emit('assert_card','source',prop='sick',value=1);self.emit('require_can_activate','source',value=0);self.emit('activate','source',value=0);self.emit('assert_unused_choices',value=0);self.receipt();return
  self.mature();ref=f'deck{p}_0' if self.mode=='drawn_card' else 'cargo';self.broker_draw(ref)
  if self.mode=='tapped':self.emit('require_can_activate','source',value=0);self.emit('activate','source',value=0);self.emit('assert_unused_choices',value=0);self.receipt()
  if self.mode=='source_lost':
   self.cast_extra('bounce',target_ref='source');self.move('source','hand');self.emit('bind_hand','source',player=p,index=-1,value=self.cid);self.entry();self.mature();self.broker_draw('cargo2');self.mature();self.broker_return('cargo2');return
  self.mature();self.broker_return(ref);self.hidden[p]=False;self.receipt()
 def perform(self):
  if self.mode==_CONTROL_MODE[self.cid]:return super().perform()
  if self.mode=='short_fee':return self.short()
  if self.mode=='countered':return self.countered()
  {JAR:self.jar_matrix,SUPPRESS:self.suppress_matrix,RACK:self.rack_matrix,BROKER:self.broker_matrix}[self.cid]()

_control_shapes=shaped_steps
def shaped_steps(raw):
 for row,d in zip(raw,_control_shapes(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op=='bind_hand':d=dict(op=op,ref=ref,player=p,index=i,value=v)
  elif op=='choose_target':d=dict(op=op,ref=ref,player=p)
  yield d

# Released follower control: the calibrated Jar effect through a real creature.
MAGUS=8600
MODES[MAGUS]=('swap_restore',)
GAPS[MAGUS]=['Whole pinned Magus of the Jar Oracle and substantive callback; actual3UU3/3 creature cast, real scheduled-turn/untap maturity and native tap+sacrifice. Each actual hand is exiled face down and seven cards drawn; real end_turn_phase discards current hands and restores only this effect linked originals.', 'Face-down identities are not queried while held. Public counts and returned identities are exact; human0 supplies each real discard picker, AI1 has homogeneous legal temporary cards. No forged sickness, tap, history, legacy or exile link.', 'Released early follower control0 only; full Magus mirrored count/cost/timing/temporary-hand matrix waits for root actual calibration. Existing four-pilot cases and three actual reviews are preserved exactly.']
FOLLOWER_CONTROLS=((MAGUS,'swap_restore_0'),)
_pilot_mode_seats=mode_seats
def mode_seats(cid):
 if cid==MAGUS:yield 'swap_restore',0
 else:yield from _pilot_mode_seats(cid)
_PilotScene=Scene
class Scene(_PilotScene):
 def configure(self):
  if self.cid!=MAGUS:return super().configure()
  for q in (0,1):
   self.deck(q,['Craw Wurm']*20);self.add('old_grave'+str(q),'Hill Giant',q,'graveyard');self.add('old_exile'+str(q),'Ornithopter',q,'exile');self.add('original_forest'+str(q),'Forest',q,'hand');self.add('original_island'+str(q),'Island',q,'hand')
 def entry(self):
  super().entry()
  if self.cid==MAGUS:
   self.emit('require_card','source',prop='sick',value=1);self.new_turn(self.foe);self.new_turn(self.actor);self.emit('turn',player=self.actor);self.emit('refresh');self.emit('require_card','source',prop='sick',value=0)
 def perform(self):
  if self.cid==MAGUS:return _ControlScene.jar(self)
  return super().perform()

# Additive Magus matrix after the actual paid/matured human control passed.
MODES[MAGUS]=('swap_restore','empty','one','asymmetric','late_draw','short_fee','countered','sick','tapped')
_follower_control_seats=mode_seats
def mode_seats(cid):
 if cid==MAGUS:
  for mode in MODES[cid]:
   for p in (0,1):yield mode,p
 else:yield from _follower_control_seats(cid)
_FollowerControlScene=Scene
class Scene(_FollowerControlScene):
 def configure(self):
  super().configure()
  if self.cid!=MAGUS:return
  m,p=self.mode,self.actor
  if m in ('empty','one','asymmetric'):
   for q in (0,1):
    for ref in list(self.zones[q]['hand']):
     if ref!='source':self.erase(ref)
    ns=[] if m=='empty' else ['Forest'] if m=='one' or q==p else ['Forest','Island','Mountain']
    for i,name in enumerate(ns):self.add(f'original{q}_{i}',name,q,'hand')
  elif m=='late_draw':self.rename_card(f'deck{p}_0','Ancestral Recall')
  elif m=='countered':self.add('reply','Counterspell',self.foe,'hand')
  elif m=='tapped':self.add('icy','Icy Manipulator',self.foe,'battlefield')
 def perform(self):
  if self.cid!=MAGUS or self.mode=='swap_restore':return super().perform()
  if self.mode=='short_fee':return self.short()
  if self.mode=='countered':return self.countered()
  if self.mode=='sick':
   _ControlScene.entry(self);self.emit('require_card','source',prop='sick',value=1);self.emit('require_can_activate','source',value=0);self.emit('activate','source',value=0);self.emit('assert_unused_choices',value=0);self.receipt();return
  if self.mode=='tapped':
   self.entry();q=self.foe;self.pool(q,[1,0,0,0,0,0],True);self.emit('refresh');self.emit('require_can_activate','icy',value=1);self.emit('choose_target','source',player=q);self.emit('activate','icy',value=1);self.pools[q]=list(ZERO);self.pool(q);self.emit('assert_card','icy',prop='tapped',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.resolve();self.tapped['source']=True;self.emit('require_card','source',prop='tapped',value=1);self.emit('require_can_activate','source',value=0);self.emit('activate','source',value=0);self.emit('assert_unused_choices',value=0);self.receipt();return
  return self.jar_matrix()
