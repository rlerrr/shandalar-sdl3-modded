"""Real paid hand Transmute and whole-card normal top-library/land transports."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import json,re
from recipes import cost_from_oracle
from hand_and_library_choice_spells_recipes import _CalibratedScene as Board,exact,shaped_steps as base_shapes
FAMILY='transmute_library_exchange_riders';LABEL='TransmuteLibraryExchangeRidersRecipe';SEED=9025
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json');ZONE=dict(hand=0,battlefield=1,library=2,graveyard=3,exile=4);ZERO=(0,)*6
INFILTRATOR,MACHINATIONS,DRIFT,TOLARIA=7818,7819,7828,9042
MODES={INFILTRATOR:('transmute',),MACHINATIONS:('top3_own',),DRIFT:('transmute',),TOLARIA:('transmute','land_mana')}
HITS={INFILTRATOR:'Grizzly Bears',MACHINATIONS:'Divination',DRIFT:'Divination',TOLARIA:'Ornithopter'}
EARLY_CONTROLS=((INFILTRATOR,'transmute_0'),(INFILTRATOR,'transmute_1'),(MACHINATIONS,'top3_own_0'),(MACHINATIONS,'top3_own_1'),(DRIFT,'transmute_0'),(TOLARIA,'transmute_0'),(TOLARIA,'land_mana_0'),(TOLARIA,'land_mana_1'))
GAPS={cid:['Whole pinned source/witness Oracle and registry, substantive Transmute/native source callbacks. Actual paid hand ability discards the real source, then an actually consumed same-mana-value library intent yields the card in its owner hand and a real shuffle; no manufactured callback, RulesEngine, source flag/history or cost shortcut.', 'Eight sparse controls across four released pilots before a larger matrix. Real legal-main source actions, actual offered menus, source-qualified own selections and exact public ownership/destination/cost. Hidden-zone search is not a mandatory-find claim without consumed intent, and legal AI preference/fail-to-find is never a Known.', 'Printed reveal remains whole Oracle; functional chosen identity and destination are observed. Opponent renderer visibility of a reveal is not exposed by the current observer. No guessed/repeated informational ACK, forced absent choice, sentinel or raw Creature CAN_CAST signature. Snapshot replay and explicit serialization.'] for cid in MODES}
GAPS[INFILTRATOR]+=['Real1UB Transmute and MV2 creature reward are mirrored in the early controls. Normal paid UB1/3 unblockable creature, other MV2 card types, timing/budget/decline and full combat boundaries remain full-matrix intentions after actual calibration.']
GAPS[MACHINATIONS]+=['Early actual paid2B source targets its controller, exiles one of the actual top3, then explicitly reorders the human mixed remainder or leaves equivalent Forests to native AI order. Full opposite-target ownership Oracle stays correct even though native source initializes deck/count from caster; no source-only Known or illegal target-deck selection is staged as a substitute. Its1BB/MV3 Transmute and all legal zero/multiple/short/target/order boundaries wait for full matrix.']
GAPS[DRIFT]+=['Actual1UU Transmute selects a MV3 noncreature reward. Normal paid2U0/5 Defender/Flying remains exact whole Oracle; actual attack rejection with a competing legal attacker and real airborne blocking are full-matrix intentions, not claimed by the hand activation control.']
GAPS[TOLARIA]+=['Actual1UU Transmute selects a nonland MV0 Ornithopter rather than treating all zero-value matches as lands. Separate both-seat real play_land enters tapped, denies immediate mana, then actual scheduled turns/untap permit exactly U from native tap ability. No irrelevant setup battlefield lands inflate lands_played, no zero-cost spell-cast substitute, and no fake tap/untap/sickness state.']
@lru_cache(maxsize=1)
def pins():return json.loads(PROFILE.read_bytes())
def mode_seats(cid):
 for mode in MODES[cid]:
  for p in ((0,) if cid==DRIFT or cid==TOLARIA and mode=='transmute' else (0,1)):yield mode,p
def variants(s):return [f'{mode}_{p}' for mode,p in mode_seats(s['csvid'])]
def transmute_fee(record):
 match=re.search(r'Transmute ((?:\{[^{}]+\})+)',record['oracle_text'])
 if not match:raise ValueError('printed Transmute fee required')
 return cost_from_oracle(dict(mana_cost=match[1]))
def reviewed_mana_value(record):
 if record['mana_cost'] in ('','{0}'):return 0
 return sum(cost_from_oracle(record))
def classify(record,cid):
 pin=pins()['sources'].get(record.get('name'))
 if cid not in MODES or not pin or pin['registry']['csvid']!=cid or not exact(pin['oracle'],record) or record.get('layout')!='normal':raise ValueError('whole pinned Transmute source required')
 return dict(csvid=cid,mana_cost=record['mana_cost'])
def spec(d,r):
 pin=pins()['sources'].get(r.get('name'))
 if not pin:raise ValueError('whole Transmute source required')
 s=classify(r,pin['registry']['csvid']);v=d.get('variants')
 if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact Transmute declaration required')
 if type(v)is not list or not v or len(v)!=len(set(v)) or any(type(x)is not str for x in v) or set(v)-set(variants(s)):raise ValueError('explicit distinct Transmute variants required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for name,p in pins()[group].items():
   if not exact(oracle.get(name),p['oracle']) or not exact(rows.get(name),p['registry']) or p['registry']['kind']!='card':raise ValueError('changed whole Transmute identity: '+name)
class Scene(Board):
 def __init__(self,*a,**kw):self.pools=[[0]*6 for _ in range(2)];self.shuffles=[0,0];self.tapped=False;super().__init__(*a,**kw)
 def configure(self):
  p=self.actor
  for q in (0,1):
   if self.mode=='top3_own' and q==p:deck=['Forest','Island' if p==0 else 'Forest','Craw Wurm','Mountain','Swamp']
   elif q==p and self.mode=='transmute':deck=['Forest',HITS[self.cid],'Hill Giant','Island','Craw Wurm']
   else:deck=['Plains','Hill Giant','Island','Craw Wurm','Mountain']
   self.deck(q,deck);self.add('old_grave'+str(q),'Hill Giant',q,'graveyard');self.add('old_exile'+str(q),'Ornithopter',q,'exile');self.add('other_hand'+str(q),'Hill Giant',q,'hand')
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
  if self.cards['source'][2]=='battlefield':self.emit('require_card','source',prop='in_play',value=1);self.emit('assert_card','source',prop='tapped',value=int(self.tapped))
 def transmute(self):
  p=self.actor;self.pool(p,transmute_fee(self.oracle[self.name]),True);self.emit('refresh');self.emit('require_can_activate_hand','source',value=1);self.emit('choose_dialog',player=p,value=1);self.emit('activate_hand','source',value=1);self.pools[p]=list(ZERO);self.move('source','graveyard');self.pool(p);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.emit('assert_zone_multiplicity',player=p,zone='graveyard',index=self.cid,value=1);self.emit('assert_zone_multiplicity',player=p,zone='hand',index=self.cid,value=0);self.choose(f'deck{p}_1');self.resolve();self.move(f'deck{p}_1','hand');self.shuffles[p]=1;self.receipt()
 def top3(self):
  p=self.actor;self.pool(p,cost_from_oracle(self.oracle[self.name]),True);self.emit('refresh');self.emit('choose_player',player=p,value=p);self.emit('cast','source',value=1);self.move('source','stack');self.pools[p]=list(ZERO);self.pool(p);self.emit('require_card','source',prop='in_hand',value=0);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.choose(f'deck{p}_2');self.done()
  if p==0:self.choose(f'deck{p}_1');self.done()
  self.resolve();self.move('source','graveyard');self.move(f'deck{p}_2','exile')
  if p==0:self.zones[p]['library'][:2]=[f'deck{p}_1',f'deck{p}_0']
  self.receipt()
 def land(self):
  p=self.actor;self.emit('play_land','source',value=1);self.move('source','battlefield');self.tapped=True;self.emit('require_card','source',prop='in_play',value=1);self.receipt();self.emit('require_can_activate','source',value=0);self.emit('activate','source',value=0);self.emit('assert_unused_choices',value=0);self.emit('advance_scheduled_turn',value=self.foe);self.emit('untap_step',player=self.foe);self.emit('advance_scheduled_turn',value=p);self.emit('untap_step',player=p);self.emit('turn',player=p);self.emit('refresh');self.tapped=False;self.receipt();self.emit('require_can_activate','source',value=1);self.emit('activate','source',value=1);self.tapped=True;self.pools[p][2]=1;self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.receipt()
 def perform(self):
  {'transmute':self.transmute,'top3_own':self.top3,'land_mana':self.land}[self.mode]()
 def play(self):
  self.emit('turn',player=self.actor);self.emit('present_ai_dialogs',value=1)
  for p in (0,1):self.pool(p,write=True)
  self.emit('refresh');self.receipt();self.emit('capture');at=len(self.steps);self.perform();self.receipt();suffix=list(self.steps[at:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(suffix);self.emit('assert_recorded_state')
def shaped_steps(raw):
 for row,d in zip(raw,base_shapes(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op in ('require_can_activate_hand','activate_hand','require_can_activate','activate','play_land'):d=dict(op=op,ref=ref,value=v)
  elif op=='present_ai_dialogs':d=dict(op=op,value=v)
  elif op=='advance_scheduled_turn':d=dict(op=op,value=v)
  elif op=='untap_step':d=dict(op=op,player=p)
  yield d
def expand(name,csvid,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows)
 if s['csvid']!=csvid:raise ValueError('changed Transmute source')
 byid={r['csvid']:n for n,r in rows.items() if r['kind']=='card'};out=[]
 for v in selected:
  mode,p=v.rsplit('_',1);b=Scene(rows[name],int(p),mode,rows,oracle);b.play();setup=[]
  for ref,q,z,cid,state in b.setup:
   item=dict(ref=ref,player=q,zone=tuple(ZONE)[z],name=byid[cid])
   if state:item['state']=[n for bit,n in ((1,'tapped'),(2,'sick'),(16,'opponent_owned')) if state&bit]
   setup.append(item)
  out.append(dict(name=f'{LABEL}_{csvid}_{v}',fixture='empty_main',seed=SEED,setup=setup,steps=list(shaped_steps(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=dict(csvid=csvid,mana_cost=s['mana_cost']),oracle_text=oracle[name]['oracle_text'],untested_components=GAPS[csvid])))
 return out

# Full four-pilot matrix after all8 real transport controls passed.
HAND_MODES=('transmute','transmute_alt','transmute_decline','transmute_none','transmute_short_generic','transmute_short_color','transmute_offturn','transmute_stack')
MODES={INFILTRATOR:HAND_MODES+('transmute_grave_exiled','normal_cast','unblockable_ground','unblockable_air','normal_countered','normal_short'),MACHINATIONS:HAND_MODES+('top3_own','top3_other','top3_zero','top3_all','top3_empty','top3_one','top3_two','normal_countered','normal_short'),DRIFT:HAND_MODES+('normal_cast','defender','air_block','ground_block','normal_countered','normal_short'),TOLARIA:HAND_MODES+('transmute_grave_exiled','land_mana','land_reenter','land_offturn')}
ALT_HITS={INFILTRATOR:'Counterspell',MACHINATIONS:'Wind Drake',DRIFT:'Wind Drake',TOLARIA:'Forest'}
def mode_seats(cid):
 for mode in MODES[cid]:
  for p in (0,1):yield mode,p
_ControlsScene=Scene
class Scene(_ControlsScene):
 def __init__(self,*a,**kw):self.sick=True;self.damage=0;super().__init__(*a,**kw)
 def erase(self,ref):
  n,p,z=self.cards.pop(ref);self.zones[p][z].remove(ref);self.setup=[s for s in self.setup if s[0]!=ref]
 def replace_deck(self,p,names):
  for ref in list(self.zones[p]['library']):self.erase(ref)
  self.deck(p,names)
 def configure(self):
  super().configure();m,p=self.mode,self.actor
  if m in ('transmute','top3_own','land_mana'):return
  if m.startswith('transmute'):
   deck=['Forest',HITS[self.cid],'Hill Giant','Island','Craw Wurm']
   if m=='transmute_alt':deck=['Mountain' if self.cid==TOLARIA else 'Forest',ALT_HITS[self.cid],HITS[self.cid],'Island','Craw Wurm']
   elif m=='transmute_none':deck=['Hill Giant','Craw Wurm','Divination','Grizzly Bears','Wind Drake'] if self.cid==TOLARIA else ['Forest','Hill Giant','Island','Craw Wurm','Mountain']
   self.replace_deck(p,deck)
   if m=='transmute_stack':self.add('growth','Giant Growth',p,'hand');self.add('witness','Grizzly Bears',p,'battlefield')
   elif m=='transmute_grave_exiled':self.add('crypt',"Tormod's Crypt",p,'battlefield')
  elif m.startswith('top3_'):
   target=self.foe if m=='top3_other' else p
   prefix=['Forest','Island' if p==0 else 'Forest','Craw Wurm']
   if m=='top3_zero' and p==1:prefix=['Forest']*3
   if m=='top3_empty':deck=[]
   elif m=='top3_one':deck=['Craw Wurm']
   elif m=='top3_two':deck=['Forest','Craw Wurm']
   else:deck=prefix+['Mountain','Swamp']
   self.replace_deck(target,deck)
   if m=='top3_other':self.replace_deck(p,prefix+['Plains','Hill Giant'])
  if m=='normal_countered':self.add('reply','Counterspell',self.foe,'hand')
  elif m in ('unblockable_ground','unblockable_air'):
   self.add('blocker','Grizzly Bears' if m=='unblockable_ground' else 'Air Elemental',self.foe,'battlefield');self.add('other_attacker','Squire',p,'battlefield')
  elif m=='defender':self.add('other_attacker','Grizzly Bears',p,'battlefield')
  elif m in ('air_block','ground_block'):self.add('attacker','Air Elemental' if m=='air_block' else 'Grizzly Bears',self.foe,'battlefield')
  elif m=='land_reenter':self.add('bounce','Boomerang',p,'hand')
 def receipt(self):
  super().receipt()
  if self.cards['source'][2]=='battlefield' and 'Creature' in self.oracle[self.name]['type_line']:
   for stat in ('power','toughness'):self.emit('assert_card','source',prop=stat,value=int(self.oracle[self.name][stat]))
   if self.sick is not None:self.emit('assert_card','source',prop='sick',value=int(self.sick))
   self.emit('assert_card','source',prop='damage',value=self.damage)
 def cast_witness(self,ref,targets=(),*,response=False):
  n,p,z=self.cards[ref];self.pool(p,cost_from_oracle(self.oracle[n]),True);self.emit('refresh')
  for target in targets:self.emit('choose_target',target,player=p)
  self.emit('cast_response' if response else 'cast',ref,value=1);self.move(ref,'stack');self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=2 if response else 1)
 def transmute(self):
  if self.mode=='transmute':return super().transmute()
  p,m=self.actor,self.mode;fee=transmute_fee(self.oracle[self.name]);negative=m in ('transmute_short_generic','transmute_short_color','transmute_offturn','transmute_stack')
  if m=='transmute_offturn':self.emit('advance_scheduled_turn',value=self.foe);self.emit('untap_step',player=self.foe);self.emit('turn',player=self.foe)
  elif m=='transmute_stack':self.cast_witness('growth',('witness',))
  if m=='transmute_short_generic':fee[0]-=1
  elif m=='transmute_short_color':fee[next(i for i in range(1,6) if fee[i])]-=1;fee[0]+=5
  self.pool(p,fee,True);self.emit('refresh');self.emit('require_can_activate_hand','source',value=int(not negative))
  if negative:
   self.emit('activate_hand','source',value=0);self.pool(p);self.emit('assert_unused_choices',value=0);self.pool(p,write=True)
   if m=='transmute_stack':self.emit('assert_stack',value=1);self.resolve();self.move('growth','graveyard')
   self.receipt();return
  self.emit('choose_dialog',player=p,value=1);self.emit('activate_hand','source',value=1);self.move('source','graveyard');self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.emit('assert_zone_multiplicity',player=p,zone='graveyard',index=self.cid,value=1);self.emit('assert_zone_multiplicity',player=p,zone='hand',index=self.cid,value=0)
  exiled=[]
  if m=='transmute_grave_exiled':
   self.emit('require_can_activate','crypt',value=1);self.emit('choose_player',player=p,value=p);self.emit('activate','crypt',value=1);self.move('crypt','graveyard');self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=2);exiled=list(self.zones[p]['graveyard'])
  decline=m in ('transmute_decline','transmute_none')
  if decline:self.emit('choose_optional_zone',player=p,value=self.rows[HITS[self.cid]]['csvid'])
  else:self.choose(f'deck{p}_1')
  self.resolve()
  for ref in exiled:self.move(ref,'exile')
  if not decline:self.move(f'deck{p}_1','hand')
  self.shuffles[p]=1;self.receipt()
 def normal_pending(self):
  p=self.actor;fee=cost_from_oracle(self.oracle[self.name]);short=self.mode=='normal_short'
  if short:fee[next(i for i in range(1,6) if fee[i])]-=1;fee[0]+=5
  self.pool(p,fee,True);self.emit('refresh')
  if self.cid==MACHINATIONS and not short:self.emit('choose_player',player=p,value=p)
  self.emit('cast','source',value=int(not short));self.emit('assert_unused_choices',value=0)
  if short:
   self.emit('require_card','source',prop='in_hand',value=1);self.pool(p);self.pool(p,write=True);self.receipt();return False
  self.move('source','stack');self.pools[p]=list(ZERO);self.pool(p);self.emit('require_card','source',prop='in_hand',value=0);self.emit('assert_stack',value=1);return True
 def mature(self):
  self.emit('advance_scheduled_turn',value=self.foe);self.emit('untap_step',player=self.foe);self.emit('advance_scheduled_turn',value=self.actor);self.emit('untap_step',player=self.actor);self.emit('turn',player=self.actor);self.emit('refresh');self.sick=False;self.tapped=False;self.emit('require_card','source',prop='sick',value=0)
 def normal(self):
  if not self.normal_pending():return
  if self.mode=='normal_countered':
   self.emit('announce_spell','source');self.cast_witness('reply',response=True);self.emit('resolve_response');self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.move('reply','graveyard');self.move('source','graveyard');self.receipt();return
  self.resolve();self.move('source','battlefield');self.receipt();m=self.mode
  if m in ('unblockable_ground','unblockable_air','defender'):
   self.mature();self.emit('begin_attackers');self.emit('attack','source',value=int(m!='defender'))
   if m!='defender':self.tapped=True
   self.emit('attack','other_attacker',value=1);self.emit('finish_attackers');self.emit('begin_blockers')
   if m!='defender':self.emit('block','blocker',other='source',value=0);self.emit('block','blocker',other='other_attacker',value=1)
   self.emit('advance_combat');self.emit('combat_damage')
   if m=='defender':self.life[self.foe]-=2
   else:self.life[self.foe]-=1;self.move('other_attacker','graveyard')
   self.emit('end_combat');self.emit('refresh');self.emit('assert_stack',value=0);self.emit('assert_unused_choices',value=0);self.receipt()
  elif m in ('air_block','ground_block'):
   self.emit('advance_scheduled_turn',value=self.foe);self.emit('untap_step',player=self.foe);self.emit('turn',player=self.foe);self.emit('refresh');self.sick=None;self.emit('begin_attackers');self.emit('attack','attacker',value=1);self.emit('finish_attackers');self.emit('begin_blockers');self.emit('block','source',other='attacker',value=1);self.emit('advance_combat');self.emit('combat_damage');self.damage=int(self.oracle[self.cards['attacker'][0]]['power']);self.emit('end_combat');self.emit('refresh');self.emit('assert_stack',value=0);self.emit('assert_unused_choices',value=0);self.receipt()
 def top3(self):
  if self.mode=='top3_own':return super().top3()
  p,m=self.actor,self.mode;q=self.foe if m=='top3_other' else p;self.pool(p,cost_from_oracle(self.oracle[self.name]),True);self.emit('refresh');self.emit('choose_player',player=p,value=q);self.emit('cast','source',value=1);self.move('source','stack');self.pools[p]=list(ZERO);self.pool(p);self.emit('require_card','source',prop='in_hand',value=0);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);prefix=list(self.zones[q]['library'][:3]);selected=[]
  if m=='top3_all':selected=list(prefix)
  elif m=='top3_one':selected=list(prefix)
  elif m=='top3_two':selected=prefix[1:2]
  elif m=='top3_other':selected=prefix[2:3]
  for ref in selected:self.choose(ref)
  remaining=[ref for ref in prefix if ref not in selected]
  if remaining:self.done()
  if len(remaining)==1:self.done()
  elif len(remaining)>1 and p==0:self.choose(remaining[1]);self.done()
  self.resolve();self.move('source','graveyard')
  for ref in selected:self.move(ref,'exile')
  if len(remaining)>1 and p==0:
   ordered=[remaining[1],remaining[0],*remaining[2:]];self.zones[q]['library'][:len(remaining)]=ordered
  self.receipt()
 def ready_land(self):
  self.emit('advance_scheduled_turn',value=self.foe);self.emit('untap_step',player=self.foe);self.emit('advance_scheduled_turn',value=self.actor);self.emit('untap_step',player=self.actor);self.emit('turn',player=self.actor);self.emit('refresh');self.tapped=False;self.receipt()
 def land(self):
  if self.mode=='land_mana':return super().land()
  p=self.actor;self.emit('play_land','source',value=1);self.move('source','battlefield');self.tapped=True;self.emit('require_card','source',prop='in_play',value=1);self.receipt()
  if self.mode=='land_reenter':
   self.cast_witness('bounce',('source',));self.resolve();self.move('bounce','graveyard');self.move('source','hand');self.emit('bind_hand','source',player=p,index=-1,value=self.cid);self.receipt();self.ready_land();self.emit('play_land','source',value=1);self.move('source','battlefield');self.tapped=True;self.emit('require_card','source',prop='in_play',value=1);self.receipt()
  self.ready_land()
  if self.mode=='land_offturn':self.emit('advance_scheduled_turn',value=self.foe);self.emit('untap_step',player=self.foe);self.emit('turn',player=self.foe);self.emit('refresh');self.receipt()
  self.emit('require_can_activate','source',value=1);self.emit('activate','source',value=1);self.tapped=True;self.pools[p][2]+=1;self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.receipt()
 def perform(self):
  if self.mode.startswith('transmute'):return self.transmute()
  if self.mode.startswith('top3_'):return self.top3()
  if self.mode.startswith('land_'):return self.land()
  return self.normal()

_control_shapes=shaped_steps
def shaped_steps(raw):
 for row,d in zip(raw,_control_shapes(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op=='choose_target':d=dict(op=op,ref=ref,player=p)
  elif op=='bind_hand':d=dict(op=op,ref=ref,player=p,index=i,value=v)
  elif op in ('attack','block'):d=dict(op=op,ref=ref,value=v,**(dict(other=other) if op=='block' else {}))
  yield d
