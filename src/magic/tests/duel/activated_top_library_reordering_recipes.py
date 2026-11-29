"""Paid repeatable library reordering with explicit native owner/count menus."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import json
from recipes import cost_from_oracle
from hand_and_library_choice_spells_recipes import _CalibratedScene as Board,exact,shaped_steps as base_shapes
FAMILY='activated_top_library_reordering';LABEL='ActivatedTopLibraryReorderingRecipe';SEED=9026
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json');ZONE=dict(hand=0,battlefield=1,library=2,graveyard=3,exile=4);ZERO=(0,)*6
TOP,AUGURY,SOOTHSAYING,DEALER,SORAMARO=1543,1910,4612,6183,7626
MODES={TOP:('reorder','draw_self_top'),AUGURY:('other_owner',),SOOTHSAYING:('x_three','shuffle'),DEALER:('global_wizards',),SORAMARO:('hand_three',)}
EARLY_CONTROLS=((TOP,'reorder_0'),(TOP,'draw_self_top_1'),(AUGURY,'other_owner_0'),(AUGURY,'other_owner_1'),(SOOTHSAYING,'x_three_0'),(SOOTHSAYING,'shuffle_1'),(DEALER,'global_wizards_0'),(SORAMARO,'hand_three_0'))
GAPS={cid:['Whole pinned source and witness Oracle/registry. Actual legal-main paid source, printed activated costs and native source callback; no fake counter/history/readiness/callback or raw Artifact/Creature CAN_CAST prerequisite.', 'Eight control cases only before root calibration. Actual human0 mixed ordering is observable; native AI has no reorder picker, so actor1 uses equivalent prefix cards with independent owner/count/payment/source receipts and no arbitrary strategy or visibility expectation.', 'Helper clamps to real library length: zero has no prompt; singleton is informational show_deck Done, not optional-zone cancellation. Those bounded variants wait for matrix calibration; no guessed conditional or repeated ACK.', 'Complete fee/timing/tap/count/zone/order/ownership/replay and all printed modes remain full-matrix intentions; this sparse control packet does not claim every rider or negative is already captured.'] for cid in MODES}
GAPS[TOP]+=['Controls separately pay1 to reorder own top3 without tapping and use the genuine free T draw/self-owner-top mode. Foreign control/source-left/pending object identity boundaries remain exact held full-matrix drafts.']
GAPS[AUGURY]+=['Target-player selection is actual activation input. Both actors target the opponent, with human0 explicit mixed target order and AI1 homogeneous target prefix. No reveal-to-opponent renderer claim.']
GAPS[SOOTHSAYING]+=['Human0 pays the actual activation X3 through native DIALOG and X choice. Actor1 uses the separate printed3UU Shuffle mode with exact shuffle count/multiset; no guessed deterministic shuffle order.']
GAPS[DEALER]+=['Source is actually paid and matured with real scheduled turns/untaps. Global Wizard count includes source plus one own and one opposing real Wizard; typed nonWizard foils and resolution-time count changes wait for matrix.']
GAPS[SORAMARO]+=['Actual current hand3 after paid source defines the human chosen prefix; opposing hand2 is not counted. Printed1U has no T cost, so activation is lawful immediately after source entry. Resolution-time hand changes wait for matrix.']
@lru_cache(maxsize=1)
def pins():return json.loads(PROFILE.read_bytes())
def mode_seats(cid):
 for c,v in EARLY_CONTROLS:
  if c==cid:
   mode,p=v.rsplit('_',1);yield mode,int(p)
def variants(s):return [f'{mode}_{p}' for mode,p in mode_seats(s['csvid'])]
def classify(record,cid):
 pin=pins()['sources'].get(record.get('name'))
 if cid not in MODES or not pin or pin['registry']['csvid']!=cid or not exact(pin['oracle'],record) or record.get('layout')!='normal':raise ValueError('whole pinned library reorder source required')
 return dict(csvid=cid,mana_cost=record['mana_cost'])
def spec(d,r):
 pin=pins()['sources'].get(r.get('name'))
 if not pin:raise ValueError('whole reorder source required')
 s=classify(r,pin['registry']['csvid']);v=d.get('variants')
 if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact reorder declaration required')
 if type(v)is not list or not v or len(v)!=len(set(v)) or any(type(x)is not str for x in v) or set(v)-set(variants(s)):raise ValueError('explicit distinct reorder variants required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for name,pin in pins()[group].items():
   if not exact(oracle.get(name),pin['oracle']) or not exact(rows.get(name),pin['registry']) or pin['registry']['kind']!='card':raise ValueError('changed whole reorder identity: '+name)
class Scene(Board):
 def __init__(self,*a,**kw):self.pools=[[0]*6 for _ in range(2)];self.shuffles=[0,0];self.tapped=False;super().__init__(*a,**kw)
 def configure(self):
  p=self.actor;self.target=self.foe if self.cid==AUGURY else p
  for q in (0,1):
   selected=q==self.target
   deck=(['Forest','Island','Craw Wurm','Mountain','Swamp'] if p==0 else ['Forest','Forest','Forest','Mountain','Swamp']) if selected else ['Plains','Hill Giant','Island','Craw Wurm','Mountain']
   self.deck(q,deck);self.add('old_grave'+str(q),'Hill Giant',q,'graveyard');self.add('old_exile'+str(q),'Ornithopter',q,'exile')
   self.hand(q,['Craw Wurm']*(3 if q==p and self.cid==SORAMARO else 2),'other_hand')
  if self.cid==DEALER:
   self.add('own_wizard','Prodigal Sorcerer',p,'battlefield',2);self.add('foe_wizard','Prodigal Sorcerer',self.foe,'battlefield',2)
 def pool(self,p,v=None,write=False):
  if write:self.pools[p]=list(ZERO if v is None else v)
  for color,n in enumerate(self.pools[p] if v is None else v):self.emit('set_mana' if write else 'assert_mana',player=p,color=color,value=n)
 def receipt(self):
  self.emit('assert_stack',value=0);names=sorted({n for n,_,_ in self.cards.values()})
  for p in (0,1):
   self.pool(p);self.emit('assert_life',player=p,value=self.life[p]);self.emit('assert_shuffle_count',player=p,value=self.shuffles[p])
   for zone,refs in self.zones[p].items():
    count=Counter(self.cards[r][0] for r in refs);self.emit('assert_zone',player=p,zone=zone,value=len(refs))
    for name in names:self.emit('assert_zone_multiplicity',player=p,zone=zone,index=self.rows[name]['csvid'],value=count[name])
    if zone=='library' and not self.shuffles[p]:
     for i,r in enumerate(refs):self.emit('assert_zone_card',player=p,zone=zone,index=i,value=self.id(r))
  if self.cards['source'][2]=='battlefield':
   self.emit('require_card','source',prop='in_play',value=1);self.emit('assert_card','source',prop='tapped',value=int(self.tapped))
   record=self.oracle[self.name]
   if 'Creature' in record['type_line']:
    self.emit('assert_card','source',prop='power',value=int(record['power']));self.emit('assert_card','source',prop='toughness',value=int(record['toughness']))
 def play_source(self):
  p=self.actor;self.pool(p,cost_from_oracle(self.oracle[self.name]),True);self.emit('refresh');self.emit('cast','source',value=1);self.move('source','stack');self.pools[p]=list(ZERO);self.pool(p);self.emit('require_card','source',prop='in_hand',value=0);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.resolve();self.move('source','battlefield');self.receipt()
 def mature(self):
  for q in (self.foe,self.actor):self.emit('advance_scheduled_turn',value=q);self.emit('untap_step',player=q)
  self.emit('turn',player=self.actor);self.emit('refresh');self.emit('require_card','source',prop='sick',value=0);self.receipt()
 def activation(self):
  p=self.actor;fee=ZERO;mode=self.mode
  if self.cid==TOP and mode=='reorder':fee=(1,0,0,0,0,0)
  elif self.cid==AUGURY:fee=(3,0,0,0,0,0)
  elif self.cid==SOOTHSAYING:fee=(3,0,2,0,0,0) if mode=='shuffle' else (3,0,0,0,0,0)
  elif self.cid==SORAMARO:fee=(1,0,1,0,0,0)
  self.pool(p,fee,True);self.emit('refresh');self.emit('require_can_activate','source',value=1)
  if self.cid==TOP:self.emit('choose_dialog',player=p,value=int(mode=='draw_self_top'))
  if self.cid==SOOTHSAYING:
   self.emit('choose_dialog',player=p,value=int(mode!='shuffle'))
   if mode=='x_three':self.emit('choose_x',player=p,value=3)
  if self.cid==AUGURY:self.emit('choose_player',player=p,value=self.target)
  self.emit('activate','source',value=1);self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
  if self.cid==DEALER or mode=='draw_self_top':self.tapped=True;self.emit('require_card','source',prop='tapped',value=1)
  if mode not in ('shuffle','draw_self_top') and p==0:
   self.choose(f'deck{self.target}_2');self.choose(f'deck{self.target}_1');self.done()
  self.resolve()
  if mode=='draw_self_top':
   first=self.zones[p]['library'][0];self.move(first,'hand');self.move('source','library');self.zones[p]['library'].remove('source');self.zones[p]['library'].insert(0,'source')
  elif mode=='shuffle':self.shuffles[p]+=1
  elif p==0:self.zones[self.target]['library'][:3]=[f'deck{self.target}_1',f'deck{self.target}_2',f'deck{self.target}_0']
  if mode not in ('shuffle','draw_self_top') and p==0:self.emit('assert_offered_count',value=3)
  self.receipt()
 def perform(self):
  self.play_source()
  if self.cid==DEALER:self.mature()
  self.activation()
 def play(self):
  self.emit('turn',player=self.actor);self.emit('present_ai_dialogs',value=1)
  for p in (0,1):self.pool(p,write=True)
  self.emit('refresh');self.receipt();self.emit('capture');at=len(self.steps);self.perform();self.receipt();suffix=list(self.steps[at:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(suffix);self.emit('assert_recorded_state')
def shaped_steps(raw):
 for row,d in zip(raw,base_shapes(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op in ('require_can_activate','activate'):d=dict(op=op,ref=ref,value=v)
  elif op in ('present_ai_dialogs','advance_scheduled_turn'):d=dict(op=op,value=v)
  elif op=='untap_step':d=dict(op=op,player=p)
  elif op=='choose_x':d=dict(op=op,player=p,value=v)
  yield d
def expand(name,csvid,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows)
 if s['csvid']!=csvid:raise ValueError('changed reorder source')
 byid={r['csvid']:n for n,r in rows.items() if r['kind']=='card'};out=[]
 for v in selected:
  mode,p=v.rsplit('_',1);b=Scene(rows[name],int(p),mode,rows,oracle);b.play();setup=[]
  for ref,q,z,cid,state in b.setup:
   item=dict(ref=ref,player=q,zone=tuple(ZONE)[z],name=byid[cid])
   if state:item['state']=[n for bit,n in ((1,'tapped'),(2,'sick'),(16,'opponent_owned')) if state&bit]
   setup.append(item)
  out.append(dict(name=f'{LABEL}_{csvid}_{v}',fixture='empty_main',seed=SEED,setup=setup,steps=list(shaped_steps(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=dict(csvid=csvid,mana_cost=s['mana_cost']),oracle_text=oracle[name]['oracle_text'],untested_components=GAPS[csvid])))
 return out

# Calibrated controls remain literal; only disjoint new variants use this model.
_ControlScene=Scene
_ControlExpand=expand
_CONTROL_KEYS={(cid,*v.rsplit('_',1)) for cid,v in EARLY_CONTROLS}
MODES={
 TOP:('reorder','draw_self_top','empty_library','one_card','two_cards','repeat','tapped_reorder','tapped_draw','draw_recast','source_lost','short_cast','countered','off_turn'),
 AUGURY:('other_owner','own_owner','empty_library','one_card','two_cards','repeat','short_fee','short_cast','countered','off_turn'),
 SOOTHSAYING:('x_three','shuffle','x_zero','zero_pool','x_one','x_five','short_library','empty_library','repeat','shuffle_empty','short_cast','countered','off_turn'),
 DEALER:('global_wizards','own_wizards','opponent_wizards','nonwizard_foils','short_library','empty_library','repeat','sick','tapped_again','count_shrinks','source_lost','short_cast','countered','off_turn'),
 SORAMARO:('hand_three','hand_zero','hand_one','hand_four','opponent_only','short_library','empty_library','repeat','short_fee','short_cast','countered','off_turn','hand_changes','tapped_usable'),
}
FULL_GAPS={cid:['Whole printed Oracle, real legal-main paid source and activated fees/targets/native choices. Actual source countering, payment and supported owner/count/order/tap/sickness/replay boundaries; no fake history/counter/provider or unsupported raw cast preflight.', 'Human0 mixed-prefix order and actual offered count are independent; native AI receives no reorder intent except the unconditional real singleton informational Done. Homogeneous AI prefixes avoid arbitrary policy/order claims; no renderer visibility claim.', 'Zero/singleton requests use source-qualified actual counts only. Unknown conditional informational ACK and terminal empty draw remain explicit unsupported drafts, never rules/protocol Known.', 'Pending count/source changes use actual paid/sacrificed native permanents above the real activation. No unsupported response-spell envelope or future-slot binding. Gilt-Leaf Seer9154 remains held until pilot certification.'] for cid in MODES}
FULL_GAPS[TOP]+=['Actual T draw puts the same source on its owner library; real draw/rebind/paid recast and source destruction above activation are observed. Foreign-controlled Top with distinct original owner is retained as a separate control-change draft; same-owner controls do not claim that unexecuted branch.']
FULL_GAPS[DEALER]+=['Wizard counts use both controllers and actual typed foils. Real Seal of Removal above pending activation changes the resolution count or removes the source; the sacrificed Seal and returned creature zones are independently observed.']
FULL_GAPS[SORAMARO]+=['Actual own current hand, not opposing hand, determines X. Real paid Jayemdae Tome above the pending activation draws one and changes the resolution amount; its tap/payment/draw are separate receipts.']
def mode_seats(cid):
 for mode in MODES[cid]:
  for p in (0,1):yield mode,p
class Scene(_ControlScene):
 def is_control(self):return (self.cid,self.mode,str(self.actor)) in _CONTROL_KEYS
 def configure(self):
  if self.is_control():return super().configure()
  p,m,c=self.actor,self.mode,self.cid
  self.target=self.foe if c==AUGURY and m!='own_owner' else p
  self.initial_wizards=3 if c==DEALER else 0
  if c==DEALER and m in ('nonwizard_foils','sick','empty_library','tapped_again'):self.initial_wizards=1
  hands=3
  if c==SORAMARO:hands={'hand_zero':0,'opponent_only':0,'hand_one':1,'hand_four':4,'hand_changes':2}.get(m,3)
  for q in (0,1):
   if q==self.target:
    deck=['Forest','Island','Craw Wurm','Plains','Mountain','Swamp','Hill Giant'] if p==0 else ['Forest']*5+['Mountain','Swamp']
    if m in ('empty_library','shuffle_empty'):deck=[]
    elif m=='one_card':deck=deck[:1]
    elif m=='two_cards':deck=deck[:2]
    elif m=='short_library':deck=deck[:2]
   else:deck=['Plains','Hill Giant','Island','Craw Wurm','Mountain']
   self.deck(q,deck);self.add('old_grave'+str(q),'Hill Giant',q,'graveyard');self.add('old_exile'+str(q),'Ornithopter',q,'exile')
   self.hand(q,['Craw Wurm']*(hands if q==p else 4 if m=='opponent_only' else 2),'other_hand')
  if c==DEALER:
   extras=self.initial_wizards-1
   for i in range(extras):
    q=p if m=='own_wizards' else self.foe if m=='opponent_wizards' else p if i==0 else self.foe
    self.add('wizard'+str(i),'Prodigal Sorcerer',q,'battlefield',2)
   if m=='nonwizard_foils':
    self.add('own_foil','Grizzly Bears',p,'battlefield',2);self.add('foe_foil','Grizzly Bears',self.foe,'battlefield',2)
  if m=='countered':self.add('reply','Counterspell',self.foe,'hand')
  if m in ('tapped_reorder','tapped_draw','tapped_usable'):self.add('tap_tool','Icy Manipulator',p,'battlefield')
  if m in ('count_shrinks','source_lost'):
   self.add('remove_tool','Seal of Removal' if c==DEALER else 'Seal of Primordium',p,'battlefield')
  if m=='hand_changes':self.add('draw_tool','Jayemdae Tome',p,'battlefield')
  if m=='draw_recast':self.add('draw_spell','Divination',p,'hand')
 def cast_source(self):
  p,m=self.actor,self.mode;fee=list(cost_from_oracle(self.oracle[self.name]));budget=list(fee)
  if m=='short_cast':budget[next((i for i in range(1,6) if fee[i]),0)]-=1
  self.pool(p,budget,True);self.emit('refresh');self.emit('cast','source',value=int(m!='short_cast'));self.emit('assert_unused_choices',value=0)
  if m=='short_cast':
   self.pool(p);self.emit('require_card','source',prop='in_hand',value=1);self.emit('assert_stack',value=0);self.pool(p,write=True);self.receipt();return False
  self.pools[p]=list(ZERO);self.pool(p);self.move('source','stack');self.emit('require_card','source',prop='in_hand',value=0);self.emit('assert_stack',value=1)
  if m=='countered':
   q=self.foe;self.emit('announce_spell','source');self.pool(q,cost_from_oracle(self.oracle['Counterspell']),True);self.emit('refresh');self.emit('cast_response','reply',value=1);self.move('reply','stack');self.pools[q]=list(ZERO);self.pool(q);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=2);self.emit('resolve_response');self.move('reply','graveyard');self.move('source','graveyard');self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.emit('refresh');self.receipt();return False
  self.resolve();self.move('source','battlefield');self.tapped=False;self.receipt();return True
 def tap_source(self):
  p=self.actor;self.pool(p,(1,0,0,0,0,0),True);self.emit('refresh');self.emit('require_can_activate','tap_tool',value=1);self.emit('choose_target','source',player=p);self.emit('activate','tap_tool',value=1);self.pools[p]=list(ZERO);self.pool(p);self.emit('require_card','tap_tool',prop='tapped',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.resolve();self.tapped=True;self.emit('require_card','source',prop='tapped',value=1);self.receipt()
 def amount(self):
  c,m=self.cid,self.mode
  if c in (TOP,AUGURY):return 3
  if c==SOOTHSAYING:return {'x_zero':0,'zero_pool':0,'x_one':1,'x_five':5,'short_library':5}.get(m,3)
  if c==DEALER:return sum('Wizard' in self.oracle[n]['type_line'] and z=='battlefield' for n,p,z in self.cards.values())
  return len(self.zones[self.actor]['hand'])
 def response(self):
  p,m=self.actor,self.mode
  if m in ('count_shrinks','source_lost'):
   target='wizard0' if m=='count_shrinks' else 'source';self.pool(p,write=True);self.emit('refresh');self.emit('require_can_activate','remove_tool',value=1);self.emit('choose_target',target,player=p);self.emit('activate','remove_tool',value=1);self.move('remove_tool','graveyard');self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=2)
   self.move(target,'hand' if self.cid==DEALER else 'graveyard')
   self.emit('assert_zone_multiplicity',player=p,zone='graveyard',index=self.id('remove_tool'),value=1)
  if m=='hand_changes':
   self.pool(p,(4,0,0,0,0,0),True);self.emit('refresh');self.emit('require_can_activate','draw_tool',value=1);self.emit('activate','draw_tool',value=1);self.pools[p]=list(ZERO);self.pool(p);self.emit('require_card','draw_tool',prop='tapped',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=2);self.move(self.zones[p]['library'][0],'hand')
 def reorder_choices(self,n):
  p=self.actor;refs=list(self.zones[self.target]['library'][:n])
  if len(refs)==1:self.done(p)
  elif len(refs)>1 and p==0:
   chosen=[refs[-1]]+([refs[1]] if len(refs)>2 else [])
   for r in chosen:self.choose(r);refs.remove(r);refs.insert(0,r)
   self.done();self.zones[self.target]['library'][:len(refs)]=refs
  return len(refs)
 def activate_full(self):
  p,m,c=self.actor,self.mode,self.cid;draw=c==TOP and m in ('draw_self_top','draw_recast','source_lost');shuffle=c==SOOTHSAYING and m in ('shuffle','shuffle_empty');x=self.amount();fee=list(ZERO)
  if c==TOP and not draw:fee[0]=1
  elif c==AUGURY:fee[0]=3
  elif c==SOOTHSAYING:fee=[3,0,2,0,0,0] if shuffle else [x,0,0,0,0,0]
  elif c==SORAMARO:fee=[1,0,1,0,0,0]
  if m=='x_zero':fee[0]=1 # Surplus1 remains after the printed X0 payment.
  if m=='short_fee':fee[next((i for i in range(1,6) if fee[i]),0)]-=1
  if m=='tapped_draw':fee=list(ZERO)
  self.pool(p,fee,True);self.emit('refresh');denied=m in ('sick','tapped_draw','short_fee')
  self.emit('require_can_activate','source',value=int(not denied))
  if denied:self.emit('activate','source',value=0);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.pool(p);self.pool(p,write=True);self.receipt();return
  if c==TOP:self.emit('choose_dialog',player=p,value=int(draw))
  elif c==SOOTHSAYING:
   self.emit('choose_dialog',player=p,value=int(not shuffle))
   if not shuffle:self.emit('choose_x',player=p,value=x)
  elif c==AUGURY:self.emit('choose_player',player=p,value=self.target)
  self.emit('activate','source',value=1);self.pools[p]=[1,0,0,0,0,0] if m=='x_zero' else list(ZERO);self.pool(p);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
  if c==DEALER or draw:self.tapped=True;self.emit('require_card','source',prop='tapped',value=1)
  self.response()
  count=0
  if not draw and not shuffle:count=self.reorder_choices(self.amount())
  self.resolve()
  if draw:
   self.move(self.zones[p]['library'][0],'hand')
   if self.cards['source'][2]=='battlefield':self.move('source','library');self.zones[p]['library'].remove('source');self.zones[p]['library'].insert(0,'source')
  elif shuffle:self.shuffles[p]+=1
  if count>1 and p==0:self.emit('assert_offered_count',value=count)
  self.receipt()
 def recast_top(self):
  p=self.actor;self.pool(p,cost_from_oracle(self.oracle['Divination']),True);self.emit('refresh');self.emit('cast','draw_spell',value=1);self.move('draw_spell','stack');self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.resolve();self.move('draw_spell','graveyard')
  for r in list(self.zones[p]['library'])[:2]:self.move(r,'hand')
  self.emit('bind_hand','source',player=p,index=-1,value=self.cid);self.receipt();self.cast_source();self.emit('require_card','source',prop='tapped',value=0)
 def perform(self):
  if self.is_control():return super().perform()
  if not self.cast_source():return
  if self.cid==DEALER and self.mode!='sick':self.mature()
  if self.mode in ('tapped_reorder','tapped_draw','tapped_usable'):self.tap_source()
  if self.mode=='off_turn':self.emit('advance_scheduled_turn',value=self.foe);self.emit('untap_step',player=self.foe);self.emit('turn',player=self.foe);self.emit('refresh')
  self.activate_full()
  if self.mode=='repeat':
   if self.cid==DEALER:self.tapped=False;self.mature()
   self.activate_full()
  elif self.mode=='tapped_again':
   self.emit('require_can_activate','source',value=0);self.emit('activate','source',value=0);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.receipt()
  elif self.mode=='draw_recast':self.recast_top()
_ControlShapes=shaped_steps
def shaped_steps(raw):
 for row,d in zip(raw,_ControlShapes(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op=='choose_target':d=dict(op=op,ref=ref,player=p)
  elif op=='bind_hand':d=dict(op=op,ref=ref,player=p,index=i,value=v)
  yield d
def expand(name,csvid,d,s,selected,rows,oracle):
 out=_ControlExpand(name,csvid,d,s,selected,rows,oracle)
 for case,v in zip(out,selected):
  mode,p=v.rsplit('_',1)
  if (csvid,mode,p) not in _CONTROL_KEYS:case['_recipe']['untested_components']=FULL_GAPS[csvid]
 return out

# Exact fixed-two follower; all prior five-pilot variants remain unchanged.
SEER=9154
MODES[SEER]=('reorder','empty_library','one_card','repeat','short_fee','sick','tapped_again','short_cast','countered','off_turn')
FOLLOWER_CONTROLS=((SEER,'reorder_0'),(SEER,'reorder_1'))
FULL_GAPS[SEER]=['Whole pinned Gilt-Leaf Seer2G2/2 Elf Shaman. Real legal-main paid source, genuine maturity and printed G plus T activation; actual native fixed-two own-library reordering, exact fee/tap/count/owner destinations and replay.', 'Human0 supplies source-qualified mixed ordering; AI1 uses equivalent prefix cards and has no unoffered reorder input. Singleton actual show_deck has one measured Done for the acting player; zero has no prompt. No renderer/private-visibility or arbitrary AI strategy claim.', 'Real source Counterspell/shortage, unavailable G, sick/tapped admission, real scheduled untap/repeat and legal offturn activation are distinct receipts. Unknown conditional informational ACK and terminal empty draw are not claimed.']
GAPS[SEER]=FULL_GAPS[SEER]
_PilotScene=Scene
class Scene(_PilotScene):
 def amount(self):return 2 if self.cid==SEER else super().amount()
 def activate_full(self):
  if self.cid!=SEER:return super().activate_full()
  p,m=self.actor,self.mode;fee=[0,0,0,0 if m=='short_fee' else 1,0,0];self.pool(p,fee,True);self.emit('refresh');denied=m in ('short_fee','sick');self.emit('require_can_activate','source',value=int(not denied))
  if denied:self.emit('activate','source',value=0);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.pool(p);self.pool(p,write=True);self.receipt();return
  self.emit('activate','source',value=1);self.pools[p]=list(ZERO);self.pool(p);self.emit('require_card','source',prop='tapped',value=1);self.tapped=True;self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);count=self.reorder_choices(2);self.resolve()
  if count>1 and p==0:self.emit('assert_offered_count',value=2)
  self.receipt()
 def perform(self):
  if self.cid!=SEER:return super().perform()
  if not self.cast_source():return
  if self.mode!='sick':self.mature()
  if self.mode=='off_turn':self.emit('advance_scheduled_turn',value=self.foe);self.emit('untap_step',player=self.foe);self.emit('turn',player=self.foe);self.emit('refresh')
  self.activate_full()
  if self.mode=='repeat':self.tapped=False;self.mature();self.activate_full()
  elif self.mode=='tapped_again':self.pool(self.actor,(0,0,0,1,0,0),True);self.emit('refresh');self.emit('require_can_activate','source',value=0);self.emit('activate','source',value=0);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.pool(self.actor);self.pool(self.actor,write=True);self.receipt()
