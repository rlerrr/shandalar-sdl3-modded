"""Paid graveyard/library restoration controls, with whole pinned Oracle."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import json
from recipes import cost_from_oracle
from hand_and_library_choice_spells_recipes import _CalibratedScene as Board,exact,shaped_steps as base_shapes
FAMILY='graveyard_library_restoration_effects';LABEL='GraveyardLibraryRestorationEffectsRecipe';SEED=9031
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json');ZONE=dict(hand=0,battlefield=1,library=2,graveyard=3,exile=4);ZERO=(0,)*6
ACADEMY,CROSSROADS,HUA,REVIVAL,GROTTO,STRONGHOLD,FORGOTTEN,DIGGER=8474,4484,4333,11647,6307,3452,15906,2349
LANDS=(ACADEMY,GROTTO,STRONGHOLD);LEGENDS=(ACADEMY,HUA,STRONGHOLD)
MODES={ACADEMY:('artifact_top_mana_legend',),CROSSROADS:('creature_top_repeat',),HUA:('before_attackers_top_legend',),REVIVAL:('green_and_life_owners',),GROTTO:('zombie_top_mana',),STRONGHOLD:('creature_top_mana_legend',),FORGOTTEN:('owner_top_bottom_spirits',),DIGGER:('actual_latest_to_bottom',)}
EARLY_CONTROLS=tuple((cid,m[0]+'_0') for cid,m in MODES.items())
GAPS={cid:['Controls-first: one actual Human0 whole-rule positive/card. Root calibrates actual menus/target/payment/notice transport before a broader matrix. No source-only inferred Known or forced AI identity.', 'Whole pinned source Oracle/registry and bounded witnesses. Seeded graves receive the existing native prepare_graveyard_abilities at empty stack before any real cast/activation; no fabricated callback, history, counters or live object.', 'Original short/typed/owner/current-zone/pending-target/source-loss/replay boundaries remain explicit for calibrated expansion. Generic land can_activate alone is not specific return-mode availability; unoffered mode/AI/default-mana strategies are not rules Known.', 'No hidden mandatory-find or unused-choice/sentinel baseline, guessed information ACK, terminal result-1, generic offturn-Sorcery bypass or unsupported private-state observation.'] for cid in MODES}
GAPS[GROTTO]+=['Printed Zombie card includes nonpermanent Changeling Nameless Inversion9218, but source uses TYPE_PERMANENT. Preserve that exact original Oracle intent with a specific offered-mode/selector observation hold if Return is absent; do not force an illegal grave choice, substitute a creature for that clause or baseline automatic mana.']
GAPS[REVIVAL]+=['The control exercises both actual Phyrexian payments: Green with native choose_number0 and zero life loss; zero Green with native choose_number1 and actual2-life loss. Both-grave player target then native legal grave selection preserve original-owner library, not caster library. AI life policy/terminal choices remain held.']
GAPS[FORGOTTEN]+=['Source creates actual Spirit18829, whose shared token Oracle is blue; Not Forgotten independently forces WHITE32,1/1,Flying. Both top and bottom plus independent owner and two real tokens are required. Rebind equivalent live token ordinals after creation, never future slots; settled dead tokens cease.', 'Flying is proved by actual matured token attack against a real ground blocker, actual rejected ground block and native unblocked damage1. No fabricated token/keyword or raw unsupported Flying property.']
GAPS[HUA]+=['Own-turn-before-attackers control uses actual legal main phase/maturity. Opponent turn and actual after-declaration denials remain original matrix intentions. Legendary uniqueness uses a second real paid copy and ordinary native sacrifice choice, not seeded duplicate cleanup.']
GAPS[DIGGER]+=['Untargeted top grave is established by an actual paid Shock resolving to graveyard after older cards; no grave-index setter. Empty grave activation should lawfully do nothing after2 payment; its original source-risk branch awaits an actual bounded capture, never a source-only crash Known.']
@lru_cache(maxsize=1)
def pins():return json.loads(PROFILE.read_bytes())
def mode_seats(cid):
 for mode in MODES[cid]:yield mode,0
def variants(s):return [f'{mode}_{p}' for mode,p in mode_seats(s['csvid'])]
def classify(r,cid):
 p=pins()['sources'].get(r.get('name'))
 if cid not in MODES or not p or p['registry']['csvid']!=cid or not exact(p['oracle'],r) or r.get('layout')!='normal':raise ValueError('whole pinned restoration source required')
 return dict(csvid=cid,mana_cost=r['mana_cost'])
def spec(d,r):
 p=pins()['sources'].get(r.get('name'))
 if not p:raise ValueError('whole source required')
 s=classify(r,p['registry']['csvid']);v=d.get('variants')
 if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact restoration declaration required')
 if type(v)is not list or not v or len(v)!=len(set(v)) or any(type(x)is not str for x in v) or set(v)-set(variants(s)):raise ValueError('explicit distinct supported variants required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for n,p in pins()[group].items():
   if not exact(oracle.get(n),p['oracle']) or not exact(rows.get(n),p['registry']) or p['registry']['kind']!='card':raise ValueError('changed whole restoration identity: '+n)
class Scene(Board):
 def __init__(self,*a,**kw):self.pools=[[0]*6 for _ in range(2)];self.taps={};self.tokens=[];super().__init__(*a,**kw)
 def configure(self):
  p,c=self.actor,self.cid
  for q in (0,1):
   self.deck(q,['Forest','Island','Mountain','Plains','Craw Wurm']);self.hand(q,['Hill Giant'],'other_hand');self.add('old_grave'+str(q),'Grizzly Bears',q,'graveyard');self.add('old_exile'+str(q),'Ornithopter',q,'exile')
  target='Spellbook' if c==ACADEMY else 'Walking Corpse' if c==GROTTO else 'Craw Wurm';self.add('target',target,p,'graveyard')
  if c in LEGENDS:self.add('legend_copy',self.name,p,'hand')
  if c in LANDS:self.add('spend','Mind Stone',p,'hand')
  if c in (REVIVAL,FORGOTTEN):self.add('followup',self.name,p,'hand');self.add('foreign_target','Spellbook',self.foe,'graveyard')
  if c==FORGOTTEN:self.add('ground','Grizzly Bears',self.foe,'battlefield',2)
  if c==DIGGER:self.add('shock','Shock',p,'hand')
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
    if z in ('library','graveyard'):
     for i,r in enumerate(refs):self.emit('assert_zone_card',player=p,zone=z,index=i,value=self.id(r))
  for ref,(n,p,z) in self.cards.items():
   if z!='battlefield':continue
   self.emit('require_card',ref,prop='in_play',value=1);self.emit('assert_card',ref,prop='tapped',value=self.taps.get(ref,0))
   if ref not in self.tokens and 'Creature' in self.oracle[n]['type_line']:
    for field in ('power','toughness'):self.emit('require_card',ref,prop=field,value=int(self.oracle[n][field]))
  if self.tokens:
   for prop,v in (('power',1),('toughness',1),('color',32),('token',1),('subtype_Spirit',1)):self.emit('assert_matching_permanents',player=self.actor,index=18829,prop=prop,value=v)
 def restore_top(self,ref,bottom=False):
  p=self.cards[ref][1];self.move(ref,'library')
  if not bottom:self.zones[p]['library'].remove(ref);self.zones[p]['library'].insert(0,ref)
 def cast_paid(self,ref='source',legend_choice=False):
  n,p,_=self.cards[ref];self.pool(p,cost_from_oracle(self.oracle[n]),True);self.emit('refresh');self.emit('cast',ref,value=1);self.move(ref,'stack');self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
  if legend_choice:self.emit('choose_target','source',player=p)
  self.resolve();self.move(ref,'battlefield')
  if legend_choice:self.move('source','graveyard');self.taps[ref]=0
  self.receipt()
 def mature(self):
  for q in (self.foe,self.actor):self.emit('advance_scheduled_turn',value=q);self.emit('untap_step',player=q)
  for r in self.taps:self.taps[r]=0
  self.emit('turn',player=self.actor);self.emit('refresh')
 def source_entry(self):
  if self.cid in LANDS:
   self.emit('play_land','source',value=1);self.move('source','battlefield');self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.emit('require_card','source',prop='tapped',value=0);self.receipt()
  else:self.cast_paid()
  if self.cid==HUA:self.mature();self.emit('require_card','source',prop='sick',value=0)
 def return_activation(self,ref='target'):
  p,c=self.actor,self.cid;fee=(2,0,1,0,0,0) if c==ACADEMY else (2,1,0,0,0,0) if c==STRONGHOLD else (0,1,0,0,0,0) if c in (CROSSROADS,GROTTO) else ZERO
  self.pool(p,fee,True);self.emit('refresh');self.emit('require_can_activate','source',value=1)
  if c in LANDS:self.emit('choose_dialog',player=p,value=1)
  self.choose(ref);self.emit('activate','source',value=1);self.pools[p]=[1,0,0,0,0,0] if c in (ACADEMY,STRONGHOLD) else list(ZERO);self.pool(p)
  if c in LANDS or c==HUA:self.taps['source']=1;self.emit('require_card','source',prop='tapped',value=1)
  self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.resolve();self.restore_top(ref);self.receipt();self.pool(p,write=True)
 def land_mana(self):
  p=self.actor;self.mature();self.pool(p,(1,0,0,0,0,0),True);self.emit('refresh');self.emit('require_can_activate','source',value=1);self.emit('activate','source',value=1);self.taps['source']=1;self.pools[p]=[2,0,0,0,0,0];self.pool(p);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0)
  self.emit('cast','spend',value=1);self.move('spend','stack');self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.resolve();self.move('spend','battlefield');self.receipt()
 def legend_duplicate(self):
  p=self.actor;self.mature()
  if self.cid in LANDS:
   self.emit('choose_target','source',player=p);self.emit('play_land','legend_copy',value=1);self.move('legend_copy','battlefield');self.move('source','graveyard');self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.emit('refresh');self.receipt()
  else:self.cast_paid('legend_copy',True)
 def two_grave_spell(self,ref,target,*,life_payment=False,bottom=False):
  p,c=self.actor,self.cid;owner=self.cards[target][1]
  self.pool(p,ZERO if life_payment else (0,0,0,1,0,0) if c==REVIVAL else (1,0,0,0,0,1),True);self.emit('refresh')
  if c==REVIVAL:self.emit('choose_number',player=p,value=int(life_payment))
  self.emit('choose_player',player=p,value=owner);self.choose(target);self.emit('cast',ref,value=1);self.move(ref,'stack');self.pools[p]=list(ZERO);self.pool(p)
  if life_payment:self.life[p]-=2;self.emit('assert_life',player=p,value=self.life[p])
  self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
  if c==FORGOTTEN:self.emit('choose_dialog',player=p,value=int(bottom))
  self.resolve();self.restore_top(target,bottom);self.move(ref,'graveyard')
  if c==FORGOTTEN:
   r='spirit'+str(len(self.tokens));self.cards[r]=('Spirit',p,'battlefield');self.zones[p]['battlefield'].append(r);self.tokens.append(r)
   for i,t in enumerate(self.tokens):self.emit('bind_permanent',t,player=p,value=18829,index=i)
  self.receipt()
 def spirit_flying(self):
  self.mature();p=self.actor;self.emit('begin_attackers');self.emit('attack','spirit0',value=1);self.taps['spirit0']=1;self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('block','ground',other='spirit0',value=0);self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.life[self.foe]-=1;self.emit('end_combat');self.receipt()
 def digger(self):
  p=self.actor;self.pool(p,cost_from_oracle(self.oracle['Shock']),True);self.emit('refresh');self.emit('choose_player',player=p,value=self.foe);self.emit('cast','shock',value=1);self.move('shock','stack');self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_unused_choices',value=0);self.resolve();self.move('shock','graveyard');self.life[self.foe]-=2;self.receipt()
  self.pool(p,(2,0,0,0,0,0),True);self.emit('refresh');self.emit('require_can_activate','source',value=1);self.emit('activate','source',value=1);self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.resolve();self.restore_top('shock',True);self.receipt()
 def perform(self):
  c=self.cid
  if c in (REVIVAL,FORGOTTEN):
   self.two_grave_spell('source','foreign_target');self.two_grave_spell('followup','target',life_payment=c==REVIVAL,bottom=c==FORGOTTEN)
   if c==FORGOTTEN:self.spirit_flying()
   return
  self.source_entry()
  if c==DIGGER:self.digger();return
  self.return_activation()
  if c==CROSSROADS:self.return_activation('old_grave0')
  if c in LANDS:self.land_mana()
  if c in LEGENDS:self.legend_duplicate()
 def play(self):
  self.emit('turn',player=self.actor);self.emit('present_ai_dialogs',value=1)
  for p in (0,1):self.pool(p,write=True)
  self.emit('prepare_graveyard_abilities');self.emit('refresh');self.receipt();self.emit('capture');at=len(self.steps);self.perform();suffix=list(self.steps[at:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(suffix);self.emit('assert_recorded_state')
def shaped_steps(raw):
 for row,d in zip(raw,base_shapes(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op in ('require_can_activate','activate','attack','play_land'):d=dict(op=op,ref=ref,value=v)
  elif op in ('present_ai_dialogs','advance_scheduled_turn'):d=dict(op=op,value=v)
  elif op in ('untap_step','upkeep_step'):d=dict(op=op,player=p)
  elif op=='choose_target':d=dict(op=op,ref=ref,player=p)
  elif op=='choose_number':d=dict(op=op,player=p,value=v)
  elif op=='bind_permanent':d=dict(op=op,ref=ref,player=p,value=v,index=i)
  elif op=='block':d=dict(op=op,ref=ref,other=other,value=v)
  elif op=='assert_matching_permanents':d=dict(op=op,player=p,index=i,property=prop,value=v)
  yield d
def expand(name,csvid,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows)
 if s['csvid']!=csvid:raise ValueError('changed restoration source')
 byid={r['csvid']:n for n,r in rows.items() if r['kind']=='card'};out=[]
 for v in selected:
  mode,p=v.rsplit('_',1);b=Scene(rows[name],int(p),mode,rows,oracle);b.play();setup=[]
  for ref,q,z,cid,state in b.setup:
   item=dict(ref=ref,player=q,zone=tuple(ZONE)[z],name=byid[cid])
   if state:item['state']=[n for bit,n in ((1,'tapped'),(2,'sick'),(16,'opponent_owned')) if state&bit]
   setup.append(item)
  out.append(dict(name=f'{LABEL}_{csvid}_{v}',fixture='empty_main',seed=SEED,setup=setup,steps=list(shaped_steps(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=dict(csvid=csvid,mana_cost=s['mana_cost']),oracle_text=oracle[name]['oracle_text'],untested_components=GAPS[csvid])))
 return out

# Calibrated controls remain literal, independent of these additive branches.
_ControlScene=Scene;_ControlExpand=expand
_CONTROL_KEYS=frozenset((c,mode,0) for c,modes in MODES.items() for mode in modes)
_EXTRA={
 ACADEMY:('mirror','artifact_creature','artifact_land','typed_filters','empty_library','exact_fee','tapped_again','mana_only','target_lost','grave_shift','source_lost'),
 CROSSROADS:('mirror','typed_filters','empty_library','tapped_usable','short_fee','countered','target_lost','grave_shift','source_lost','return_then_draw'),
 HUA:('mirror','typed_filters','empty_library','sick','opponent_turn','after_attackers','tapped_again','countered','target_lost','grave_shift','source_lost'),
 REVIVAL:('mirror','land_own','artifact_creature_other','empty_owner_library','life_only','target_lost','countered','off_turn'),
 GROTTO:('mirror','typed_filters','empty_library','tapped_again','mana_only','target_lost','grave_shift','source_lost'),
 STRONGHOLD:('mirror','typed_filters','empty_library','exact_fee','tapped_again','mana_only','target_lost','grave_shift','source_lost'),
 FORGOTTEN:('mirror','land_top','artifact_creature_bottom','empty_owner_library','target_lost','countered','token_dies','short_cast'),
 DIGGER:('mirror','empty_grave','empty_library','tapped_usable','short_fee','source_lost','top_changes','two_returns','countered')}
MODES={c:modes+_EXTRA[c] for c,modes in MODES.items()}
NOVEL_CONTROLS=((ACADEMY,'artifact_creature_0'),(CROSSROADS,'return_then_draw_0'),(HUA,'mirror_1'),(REVIVAL,'land_own_0'),(GROTTO,'typed_filters_0'),(STRONGHOLD,'mirror_1'),(FORGOTTEN,'artifact_creature_bottom_0'),(DIGGER,'top_changes_0'))
FULL_GAPS={c:GAPS[c]+['Additive full matrix preserves all8 actual calibrated BODY/FULL and old profile fields. Every novel case needs its own actual capture; no inferred signature, passing tail or AI strategy Known.', 'Short-fee, sickness and phase negatives explicitly test source-qualified native admission and stop there, without queuing conditional selectors. Generic land availability is not a return-mode query; unoffered exclusive-nonpermanent Grotto intent remains held.', 'Grotto typed-filter scene includes a legal Walking Corpse, consumes that actual target and observes Nameless Inversion in the same offered grave through the existing native legality mask. It does not attempt an illegal card choice or use the unoffered-mode hold as Known.', 'Targets/libraries/grave history change only through real paid casts/activations: Crypt exile, Green-paid Noxious lower-grave return, Boomerang source return, paid Tome draw and actual Shock. Terminal life, arbitrary AI policy, hidden find and absent information/sentinel contracts remain original holds.'] for c in MODES}
def mode_seats(cid):
 for mode in MODES[cid]:yield mode,1 if mode=='mirror' else 0
class Scene(_ControlScene):
 def is_control(self):return (self.cid,self.mode,self.actor) in _CONTROL_KEYS
 def drop(self,ref):
  if ref not in self.cards:return
  n,p,z=self.cards.pop(ref)
  if z in ZONE:self.zones[p][z].remove(ref)
  self.setup=[s for s in self.setup if s[0]!=ref]
 def replace(self,ref,name):
  _,p,z=self.cards[ref];self.cards[ref]=(name,p,z);self.setup=[(r,q,t,self.rows[name]['csvid'] if r==ref else cid,state) for r,q,t,cid,state in self.setup]
 def configure(self):
  super().configure()
  if self.is_control() or self.mode=='mirror':return
  c,m,p=self.cid,self.mode,self.actor
  for r in ('legend_copy','spend','followup','ground','shock'):self.drop(r)
  self.spell_target='target' if m=='land_own' else 'foreign_target'
  if m=='artifact_creature':self.replace('target','Ornithopter')
  elif m=='artifact_land':self.replace('target','Darksteel Citadel')
  elif m=='land_own':self.replace('target','Forest')
  elif m=='land_top':self.replace('foreign_target','Forest')
  elif m in ('artifact_creature_other','artifact_creature_bottom'):self.replace('foreign_target','Ornithopter')
  if m in ('empty_library','empty_owner_library'):
   q=self.cards[self.spell_target][1] if m=='empty_owner_library' else p
   for r in list(self.zones[q]['library']):self.drop(r)
  if m=='empty_grave':
   for r in list(self.zones[p]['graveyard']):self.drop(r)
  if m=='typed_filters':
   self.add('foil_artifact','Ornithopter' if c==ACADEMY else 'Spellbook',p,'graveyard');self.add('foil_land','Forest',p,'graveyard')
   if c==GROTTO:self.add('kindred_zombie','Nameless Inversion',p,'graveyard')
  if m=='mana_only':self.add('spend','Mind Stone',p,'hand')
  if m=='countered':self.add('reply','Counterspell',self.foe,'hand')
  if m=='target_lost':self.add('crypt',"Tormod's Crypt",p,'battlefield')
  if m=='grave_shift':self.add('shift_spell','Noxious Revival',p,'hand')
  if m=='source_lost':self.add('bounce','Boomerang',p,'hand')
  if m=='tapped_usable':self.add('tap_tool','Scepter of Dominance',p,'battlefield')
  if m=='return_then_draw':self.add('draw_tool','Jayemdae Tome',p,'battlefield')
  if m in ('top_changes','two_returns'):self.add('shock','Shock',p,'hand')
  if m=='two_returns':self.add('shock2','Shock',p,'hand')
  if m=='token_dies':self.add('air','Air Elemental',self.foe,'battlefield',2)
 def source_entry(self):
  if not self.is_control() and self.mode=='sick':self.cast_paid();return
  return super().source_entry()
 def return_activation(self,ref='target'):
  if self.is_control():return super().return_activation(ref)
  if ref=='old_grave0':ref='old_grave'+str(self.actor)
  self.begin_return(ref);self.resolve();self.restore_top(ref);self.receipt();self.pool(self.actor,write=True)
 def begin_return(self,ref='target'):
  p,c=self.actor,self.cid;fee=[2,0,1,0,0,0] if c==ACADEMY else [2,1,0,0,0,0] if c==STRONGHOLD else [0,1,0,0,0,0] if c in (CROSSROADS,GROTTO) else list(ZERO)
  if self.mode=='exact_fee':fee[0]-=1
  self.pool(p,fee,True);self.emit('refresh');self.emit('require_can_activate','source',value=1)
  if c in (ACADEMY,STRONGHOLD) or (c==GROTTO and p==0):self.emit('choose_dialog',player=p,value=1)
  self.choose(ref);self.emit('activate','source',value=1);self.pools[p]=[int(c in (ACADEMY,STRONGHOLD) and self.mode!='exact_fee'),0,0,0,0,0];self.pool(p)
  if c in LANDS or c==HUA:self.taps['source']=1;self.emit('require_card','source',prop='tapped',value=1)
  self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
 def tap_usable(self):
  p=self.actor;self.pool(p,(0,0,0,0,0,1),True);self.emit('refresh');self.emit('require_can_activate','tap_tool',value=1);self.emit('choose_target','source',player=p);self.emit('activate','tap_tool',value=1);self.taps['tap_tool']=1;self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_unused_choices',value=0);self.resolve();self.taps['source']=1;self.emit('require_card','source',prop='tapped',value=1)
 def crypt_response(self,owner):
  p=self.actor;self.pool(p,write=True);self.emit('refresh');self.emit('require_can_activate','crypt',value=1);self.emit('choose_player',player=p,value=owner);self.emit('activate','crypt',value=1);self.move('crypt','graveyard');self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=2)
  for r in list(self.zones[owner]['graveyard']):self.move(r,'exile')
 def shift_response(self):
  p=self.actor;self.pool(p,(0,0,0,1,0,0),True);self.emit('refresh');self.emit('choose_number',player=p,value=0);self.emit('choose_player',player=p,value=p);self.choose('old_grave'+str(p));self.emit('cast','shift_spell',value=1);self.move('shift_spell','stack');self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=2);self.restore_top('old_grave'+str(p));self.move('shift_spell','graveyard')
 def bounce_response(self):
  p=self.actor;self.pool(p,(0,0,2,0,0,0),True);self.emit('refresh');self.emit('choose_target','source',player=p);self.emit('cast','bounce',value=1);self.move('bounce','stack');self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=2);self.move('source','hand');self.taps['source']=0;self.move('bounce','graveyard')
 def actual_shock(self,ref='shock',pending=False):
  p=self.actor;self.pool(p,cost_from_oracle(self.oracle['Shock']),True);self.emit('refresh');self.emit('choose_player',player=p,value=self.foe);self.emit('cast',ref,value=1);self.move(ref,'stack');self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=2 if pending else 1);self.move(ref,'graveyard');self.life[self.foe]-=2
  if not pending:self.resolve();self.receipt()
 def typed_observation(self,refs):
  self.emit('assert_offered_count',value=len(refs))
  for r in refs:
   n=self.cards[r][0];o=self.oracle[n];legal='Artifact' in o['type_line'] if self.cid==ACADEMY else ('Zombie' in o['type_line'] or 'Changeling' in o['keywords']) if self.cid==GROTTO else 'Creature' in o['type_line']
   self.emit('assert_offered_legal_card',index=self.rows[n]['csvid'],value=int(legal))
 def simple_return(self):
  m,p=self.mode,self.actor;refs=list(self.zones[p]['graveyard']);self.begin_return()
  if m=='target_lost':self.crypt_response(p)
  elif m=='grave_shift':self.shift_response()
  elif m=='source_lost':self.bounce_response()
  self.resolve()
  if self.cards['target'][2]=='graveyard':self.restore_top('target')
  if m=='typed_filters':self.typed_observation(refs)
  self.receipt();self.pool(p,write=True)
  if m=='tapped_again':self.emit('require_can_activate','source',value=0);self.emit('assert_stack',value=0);self.receipt()
  if m=='return_then_draw':
   self.pool(p,(4,0,0,0,0,0),True);self.emit('refresh');self.emit('require_can_activate','draw_tool',value=1);self.emit('activate','draw_tool',value=1);self.taps['draw_tool']=1;self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_unused_choices',value=0);self.resolve();self.move(self.zones[p]['library'][0],'hand');self.receipt()
 def cast_pending(self):
  p,c=self.actor,self.cid;life=c==REVIVAL and self.mode=='life_only';fee=ZERO if life else (0,0,0,1,0,0) if c==REVIVAL else cost_from_oracle(self.oracle[self.name])
  if self.mode=='off_turn':self.emit('turn',player=self.foe)
  self.pool(p,fee,True);self.emit('refresh')
  if c==REVIVAL:self.emit('choose_number',player=p,value=int(life))
  if c in (REVIVAL,FORGOTTEN):self.emit('choose_player',player=p,value=self.cards[self.spell_target][1]);self.choose(self.spell_target)
  self.emit('cast','source',value=1);self.move('source','stack');self.pools[p]=list(ZERO);self.pool(p)
  if life:self.life[p]-=2;self.emit('assert_life',player=p,value=self.life[p])
  self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
 def counter_source(self):
  self.cast_pending();q=self.foe;self.emit('announce_spell','source');self.pool(q,cost_from_oracle(self.oracle['Counterspell']),True);self.emit('refresh');self.emit('cast_response','reply',value=1);self.move('reply','stack');self.pools[q]=list(ZERO);self.pool(q);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=2);self.emit('resolve_response');self.move('reply','graveyard');self.move('source','graveyard');self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.emit('refresh');self.receipt()
 def add_spirit(self):
  p=self.actor;r='spirit'+str(len(self.tokens));self.cards[r]=('Spirit',p,'battlefield');self.zones[p]['battlefield'].append(r);self.tokens.append(r)
  for i,t in enumerate(self.tokens):self.emit('bind_permanent',t,player=p,value=18829,index=i)
 def spell_once(self):
  self.cast_pending();ref=self.spell_target;owner=self.cards[ref][1];bottom=self.mode=='artifact_creature_bottom'
  if self.mode=='target_lost':self.crypt_response(owner)
  elif self.cid==FORGOTTEN:self.emit('choose_dialog',player=self.actor,value=int(bottom))
  self.resolve()
  if self.cards[ref][2]=='graveyard':
   self.restore_top(ref,bottom)
   if self.cid==FORGOTTEN:self.add_spirit()
  self.move('source','graveyard');self.receipt()
  if self.mode=='token_dies':
   self.mature();self.emit('begin_attackers');self.emit('attack','spirit0',value=1);self.taps['spirit0']=1;self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('block','air',other='spirit0',value=1);self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.move('spirit0','ceased');self.tokens.remove('spirit0');self.emit('end_combat');self.receipt();self.emit('assert_card','air',prop='damage',value=1)
 def dig_once(self,*,response=None):
  p=self.actor;self.pool(p,(2,0,0,0,0,0),True);self.emit('refresh');self.emit('require_can_activate','source',value=1);self.emit('activate','source',value=1);self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
  if response=='shock':self.actual_shock(pending=True)
  elif response=='bounce':self.bounce_response()
  latest=self.zones[p]['graveyard'][-1] if self.zones[p]['graveyard'] else None;self.resolve()
  if latest:self.restore_top(latest,True)
  self.receipt()
 def perform(self):
  if self.is_control() or self.mode=='mirror':return super().perform()
  p,c,m=self.actor,self.cid,self.mode
  if m=='countered':self.counter_source();return
  if m=='short_cast':
   fee=list(cost_from_oracle(self.oracle[self.name]));fee[5]-=1;self.pool(p,fee,True);self.emit('refresh');self.emit('cast','source',value=0);self.emit('assert_unused_choices',value=0);self.pool(p);self.emit('require_card','source',prop='in_hand',value=1);self.pool(p,write=True);self.receipt();return
  if c in (REVIVAL,FORGOTTEN):self.spell_once();return
  self.source_entry()
  if m=='mana_only':self.land_mana();return
  if m=='tapped_usable':self.tap_usable()
  if m in ('short_fee','sick','opponent_turn','after_attackers'):
   if m=='opponent_turn':self.emit('advance_scheduled_turn',value=self.foe);self.emit('untap_step',player=self.foe);self.emit('turn',player=self.foe)
   elif m=='after_attackers':self.emit('begin_attackers');self.emit('finish_attackers');self.resolve()
   self.pool(p,(1,0,0,0,0,0) if c==DIGGER else ZERO,True);self.emit('refresh');self.emit('require_can_activate','source',value=0);self.emit('assert_stack',value=0);self.pool(p,write=True)
   if m=='after_attackers':self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.emit('end_combat')
   self.receipt();return
  if c==DIGGER:
   if m=='two_returns':
    for r in ('shock','shock2'):self.actual_shock(r);self.dig_once()
   else:self.dig_once(response='shock' if m=='top_changes' else 'bounce' if m=='source_lost' else None)
   return
  self.simple_return()
 def play(self):
  if not self.is_control() and self.mode=='typed_filters':self.emit('observe_search_filters',value=1)
  super().play()
_ControlShapes=shaped_steps
def shaped_steps(raw):
 for row,d in zip(raw,_ControlShapes(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op=='assert_offered_legal_card':d=dict(op=op,index=i,value=v)
  yield d
def expand(name,csvid,d,s,selected,rows,oracle):
 out=_ControlExpand(name,csvid,d,s,selected,rows,oracle)
 for case,v in zip(out,selected):
  mode,p=v.rsplit('_',1)
  if (csvid,mode,int(p)) not in _CONTROL_KEYS:case['_recipe']['untested_components']=FULL_GAPS[csvid]
 return out
