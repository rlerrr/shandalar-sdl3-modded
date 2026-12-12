"""Paid whole-Oracle reveal counts: spells, tap mana, temporary stats and tax."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import json
from recipes import cost_from_oracle
from hand_and_library_choice_spells_recipes import _CalibratedScene as Board,exact,shaped_steps as base_shapes
FAMILY='hand_reveal_counted_effects';LABEL='HandRevealCountedEffectsRecipe';SEED=9015
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json')
ZONE=dict(hand=0,battlefield=1,library=2,graveyard=3,exile=4);ZERO=(0,)*6
CINDER,IVY,JASMINE,METAL,GODSPEAKER,GIFT,FROST,NIGHT=4184,4145,4186,4159,10050,4182,8411,4164
COMMON=('one','zero','three','mixed','manual_subset','short_mana','countered')
MODES={CINDER:COMMON+('creature','own_creature','planeswalker','target_lost'),IVY:COMMON+('own_creature','cleanup','fresh','tapped','short_fee'),JASMINE:COMMON,METAL:COMMON+('spend','fresh','tapped'),GODSPEAKER:COMMON+('spend','fresh','tapped'),GIFT:COMMON,FROST:COMMON+('tax_paid','tax_decline','short_fee','no_stack'),NIGHT:COMMON+('own_creature','cleanup','lethal','fresh','tapped','short_fee')}
GAPS={cid:['Whole pinned source and witnesses. Reveals leave cards in the logical hand; the paid original on stack is excluded. Exact source-paid mana, real entry, readiness, targets and resolution/replay are independent receipts. No stat/history/counter/callback setters.','Native reveal helper offers Auto/Manual only to player0; player1 automatically reveals all matching cards. A source-qualified informational show_deck is always chooser0. Manual subset is human-only; an unoffered AI subset strategy is not a rule failure.','The manual hand picker is broad and post-validates the chosen card. Its raw offer mask is not a typed rules legality receipt. Colorless lands and opposing matching cards are independent foils; multicolor cards count once.','Bounded hand/deck/life worlds; no terminal draw/result or visual secrecy claim. Every operation is serialized in explicit deterministic order.'] for cid in MODES}
GAPS[IVY]+=['Any creature on either side is a real target. +N/+N is temporary and independently expires at actual cleanup. A response spell on an Activation parent is not admitted by the current response bridge; that resolution-time hand-change/target-loss contrast remains an explicit draft.']
GAPS[NIGHT]+=['Any creature gets -N/-N, including actual lethal toughness and cleanup restoration of a surviving target. Activation-parent response contrast is explicitly held, not emulated.']
GAPS[METAL]+=['Actual tap ability produces2 colorless per artifact immediately with stack0. Source is already on battlefield; revealed artifact creatures count once. Actual produced mana pays a subsequent Mind Stone spell. Native advertised mana-count planning is not used as the effect observer.']
GAPS[GODSPEAKER]+=['Printed power5 threshold uses independent5/4,6/6 and4/4 hand witnesses; actual green mana can pay a real subsequent creature. No hidden-hand synthetic power modifier.']
GAPS[GIFT]+=['Own grave enchantments are returned by a nontargeted public-zone selection, with opposing grave and nonenchantment foils. A positive shrouded-grave contrast is held: native TUTOR_FROM_GRAVE rejects it before any selector, while the current conditional zone intent can only Cancel, not make a mandatory named find. No unused-input signature is certified. The source is a paid sorcery and is not revealed or returned. Mandatory no-return cancellation enforcement is held: raw required-bit0 alone is not a game outcome.']
GAPS[FROST]+=['Actual fresh creature pays2, reveals at activation and is sacrificed before the ability resolves against a real pending opposing spell. Parent auto-target context is used without an unoffered target intent. Printed X0 and exact/declined/insufficient tax are distinct. No Activation-parent or multiplayer counter target claim.']
@lru_cache(maxsize=1)
def pins():return json.loads(PROFILE.read_bytes())
def mode_seats(cid):
 for mode in MODES[cid]:
  for p in ((0,) if mode=='manual_subset' else (0,1)):yield mode,p
def variants(s):return [f'{m}_{p}' for m,p in mode_seats(s['csvid'])]
def classify(record,cid):
 pin=pins()['sources'].get(record.get('name'))
 if cid not in MODES or not pin or not exact(record,pin['oracle']) or pin['registry']['csvid']!=cid or record.get('layout')!='normal':raise ValueError('whole pinned reveal record required')
 return dict(csvid=cid,mana_cost=record['mana_cost'])
def spec(d,r):
 pin=pins()['sources'].get(r.get('name'))
 if not pin:raise ValueError('whole reveal source required')
 s=classify(r,pin['registry']['csvid']);v=d.get('variants')
 if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact reveal declaration required')
 if type(v)is not list or not v or len(v)!=len(set(v)) or any(type(x)is not str for x in v) or set(v)-set(variants(s)):raise ValueError('distinct supported variants required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for n,p in pins()[group].items():
   if not exact(oracle.get(n),p['oracle']) or not exact(rows.get(n),p['registry']) or p['registry']['kind']!='card':raise ValueError('changed complete reveal identity: '+n)
class Scene(Board):
 def __init__(self,*a,**kw):self.pools=[list(ZERO),list(ZERO)];self.temporary={};self.damage={};self.tapped=False;self.loyalty=3;super().__init__(*a,**kw)
 def configure(self):
  p,cid,m=self.actor,self.cid,self.mode
  normal={CINDER:'Lightning Bolt',IVY:'Grizzly Bears',JASMINE:'Healing Salve',METAL:'Spellbook',GODSPEAKER:'Spined Wurm',GIFT:'Grizzly Bears',FROST:'Counterspell',NIGHT:'Walking Corpse'}[cid]
  n=0 if m=='zero' else 3 if m in ('three','manual_subset','lethal') else 1
  matching=[normal]*n
  if m=='mixed':matching=['Ornithopter','Spellbook'] if cid==METAL else ['Spined Wurm','Colossal Dreadmaw'] if cid==GODSPEAKER else ['Nightveil Specter'] if cid in (FROST,NIGHT) else ['Fusion Elemental']
  self.hand(p,matching,prefix='reveal');self.reveal_refs=list(self.zones[p]['hand'])[1:];self.selected=self.reveal_refs[:1] if m=='manual_subset' else list(self.reveal_refs)
  self.hand(p,['Forest','Rumbling Baloth'] if cid==GODSPEAKER else ['Forest'],prefix='foil')
  self.hand(self.foe,[normal,normal],prefix='opponent')
  for q in (0,1):
   self.deck(q,['Island','Forest','Mountain','Plains','Swamp','Island','Forest','Mountain','Plains','Swamp','Forest','Island']);self.add('old_grave'+str(q),'Hill Giant',q,'graveyard');self.add('old_exile'+str(q),'Ornithopter',q,'exile')
  if cid in (IVY,NIGHT) or cid==CINDER and m in ('creature','own_creature','target_lost'):
   self.add('mark','Grizzly Bears' if m=='lethal' else 'Rumbling Baloth',p if m=='own_creature' else self.foe,'battlefield')
  if cid==CINDER and m=='planeswalker':self.add('walker','Jace Beleren',self.foe,'battlefield')
  if cid==GIFT:
   for i,name in enumerate(('Fervor','Pacifism','Bitterblossom')):self.add('return'+str(i),name,p,'graveyard')
   self.add('foe_enchantment','Fervor',self.foe,'graveyard')
   if m=='grave_shroud':self.add('shroud','Silent Gravestone',self.foe,'battlefield')
  if cid==FROST:self.add('parent','Divination',self.foe,'hand')
  if m=='countered':self.add('reply','Counterspell',self.foe,'hand')
  if m=='target_lost':self.add('response','Unsummon',self.foe,'hand')
  if m=='spend':
   self.add('spend','Mind Stone' if cid==METAL else 'Grizzly Bears',p,'hand')
   if cid==METAL:self.reveal_refs.append('spend');self.selected.append('spend')
 def alive(self,r):return r in self.cards and self.cards[r][2]=='battlefield'
 def pt(self,r):
  o=self.oracle[self.cards[r][0]];n=self.temporary.get(r,0);return [int(o[k])+n for k in ('power','toughness')]
 def stats(self,require=False):
  for r,(name,p,z) in self.cards.items():
   if z=='battlefield' and 'Creature' in self.oracle[name]['type_line']:
    for prop,v in zip(('power','toughness'),self.pt(r)):self.emit('require_card' if require else 'assert_card',r,prop=prop,value=v)
    self.emit('assert_card',r,prop='damage',value=self.damage.get(r,0))
  if self.alive('source'):self.emit('assert_card','source',prop='tapped',value=int(self.tapped))
  if self.alive('walker'):self.emit('assert_counter','walker',prop='loyalty',value=self.loyalty)
 def receipt(self):
  self.emit('assert_stack',value=0);names=sorted({n for n,_,_ in self.cards.values()})
  for p in (0,1):
   self.mana(p,self.pools[p]);self.emit('assert_life',player=p,value=self.life[p]);self.emit('assert_shuffle_count',player=p,value=0)
   for z,refs in self.zones[p].items():
    counts=Counter(self.cards[r][0] for r in refs);self.emit('assert_zone',player=p,zone=z,value=len(refs))
    for n in names:self.emit('assert_zone_multiplicity',player=p,zone=z,index=self.rows[n]['csvid'],value=counts[n])
    if z=='library':
     for i,r in enumerate(refs):self.emit('assert_zone_card',player=p,zone=z,index=i,value=self.id(r))
  self.stats()
 def cast(self,ref='source',target=None,response=False,denied=False,existing=False):
  name,p,_=self.cards[ref];fee=list(cost_from_oracle(self.oracle[name]))
  if denied:fee[next((i for i,v in enumerate(fee) if i and v),0)]-=1
  if not existing:self.mana(p,fee,True);self.pools[p]=list(fee)
  self.emit('refresh')
  if not response and not denied and 'Creature' not in self.oracle[name]['type_line'] and not (self.cid==METAL and ref=='spend'):self.emit('require_can_cast',ref,value=1) # Mind Stone's raw mana callback is not production artifact admission.
  if not denied and target is not None:self.emit('choose_player' if isinstance(target,int) else 'choose_target','' if isinstance(target,int) else target,player=p,value=target if isinstance(target,int) else 0)
  self.emit('cast_response' if response else 'cast',ref,value=int(not denied));self.emit('assert_unused_choices',value=0)
  if denied:self.mana(p,fee);self.mana(p,write=True);self.pools[p]=list(ZERO);return
  self.move(ref,'stack');self.emit('require_card',ref,prop='in_hand',value=0)
  self.pools[p]=[self.pools[p][i]-fee[i] for i in range(6)];self.mana(p,self.pools[p]);self.emit('assert_stack',value=2 if response else 1)
 def settle(self,ref,destination='graveyard'):
  self.resolve();self.move(ref,destination);self.emit('refresh')
 def reveal(self):
  if self.actor==0:
   self.emit('choose_dialog',player=0,value=1)
   for r in self.selected:self.choose(r,player=0)
   self.done(0)
  if self.selected:self.done(0)
  return len(self.selected)
 def mature(self):
  for q in (self.foe,self.actor):self.emit('advance_turn');self.emit('untap_step',player=q)
  self.emit('turn',player=self.actor);self.emit('refresh');self.emit('require_card','source',prop='sick',value=0)
 def source(self):
  target=None
  if self.cid==CINDER:target='walker' if self.mode=='planeswalker' else 'mark' if 'mark' in self.cards else self.foe
  self.cast(target=target,denied=self.mode=='short_mana')
  if self.mode=='short_mana':return False
  if self.mode=='countered':
   self.emit('announce_spell','source');self.cast('reply',response=True);self.emit('resolve_response');self.emit('assert_unused_choices',value=0);self.move('reply','graveyard');self.move('source','graveyard');return False
  if 'Creature' in self.oracle[self.name]['type_line']:self.settle('source','battlefield');self.stats(require=True)
  return True
 def spell_effect(self):
  if self.mode=='target_lost':
   self.emit('announce_spell','source');self.cast('response',target='mark',response=True);self.emit('resolve_response');self.emit('assert_unused_choices',value=0);self.move('mark','hand');self.move('response','graveyard');self.move('source','graveyard');return
  n=self.reveal()
  if self.cid==GIFT:
   for i in range(n):self.choose('return'+str(i));self.move('return'+str(i),'hand')
  self.settle('source')
  if self.cid==JASMINE:self.life[self.actor]+=2*n
  elif self.cid==CINDER:
   if 'mark' in self.cards:self.damage['mark']=n
   elif 'walker' in self.cards:self.loyalty-=n
   else:self.life[self.foe]-=n
 def seer(self):
  if self.mode!='fresh':self.mature()
  denied=self.mode in ('fresh','short_fee');fee=[2,1 if self.cid==NIGHT else 0,0,1 if self.cid==IVY else 0,0,0]
  if self.mode=='short_fee':fee[0]=1
  self.mana(self.actor,fee,True);self.emit('refresh');self.emit('require_can_activate','source',value=int(not denied))
  if not denied:self.emit('choose_target','mark',player=self.actor)
  self.emit('activate','source',value=int(not denied));self.emit('assert_unused_choices',value=0)
  if denied:self.mana(self.actor,fee);self.mana(self.actor,write=True);return
  self.tapped=True;self.mana(self.actor);self.emit('assert_stack',value=1);self.emit('assert_card','source',prop='tapped',value=1);self.stats()
  n=self.reveal();self.resolve();self.temporary['mark']=n if self.cid==IVY else -n
  if self.pt('mark')[1]<=0:self.move('mark','graveyard')
  self.emit('refresh');self.stats();self.receipt()
  if self.mode=='tapped':self.mana(self.actor,fee,True);self.emit('refresh');self.emit('require_can_activate','source',value=0);self.emit('activate','source',value=0);self.mana(self.actor,fee);self.mana(self.actor,write=True)
  if self.mode=='cleanup':self.emit('cleanup');self.temporary.clear();self.damage.clear();self.emit('refresh')
 def mana_effect(self):
  if self.mode!='fresh':self.mature()
  self.emit('require_can_activate','source',value=int(self.mode!='fresh'))
  if self.mode!='fresh':n=self.reveal()
  self.emit('activate','source',value=int(self.mode!='fresh'));self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0)
  if self.mode=='fresh':return
  self.tapped=True;color=0 if self.cid==METAL else 3;self.pools[self.actor][color]=n*(2 if self.cid==METAL else 1);self.mana(self.actor,self.pools[self.actor]);self.emit('assert_card','source',prop='tapped',value=1);self.receipt()
  if self.mode=='spend':
   if self.cid==GODSPEAKER:self.pools[self.actor][0]=1;self.mana(self.actor,self.pools[self.actor],True)
   self.cast('spend',existing=True);self.settle('spend','battlefield')
  if self.mode=='tapped':self.emit('require_can_activate','source',value=0);self.emit('activate','source',value=0);self.emit('assert_unused_choices',value=0)
  self.mana(self.actor,self.pools[self.actor]);self.mana(self.actor,write=True);self.pools[self.actor]=list(ZERO)
 def frost(self):
  if self.mode=='no_stack':self.mana(self.actor,[2,0,0,0,0,0],True);self.emit('refresh');self.emit('require_can_activate','source',value=0);self.emit('activate','source',value=0);self.mana(self.actor,[2,0,0,0,0,0]);self.mana(self.actor,write=True);return
  self.emit('turn',player=self.foe);self.cast('parent');self.emit('announce_spell','parent')
  fee=[1 if self.mode=='short_fee' else 2,0,0,0,0,0];self.mana(self.actor,fee,True);self.emit('refresh')
  if self.mode=='short_fee':
   self.emit('activate_response','source',value=0);self.mana(self.actor,fee);self.mana(self.actor,write=True);self.draw(self.foe,2);self.settle('parent');return
  n=self.reveal();self.emit('activate_response','source',value=1);self.emit('assert_unused_choices',value=0);self.move('source','graveyard');self.mana(self.actor);self.emit('assert_stack',value=2);self.emit('assert_zone_multiplicity',player=self.actor,zone='graveyard',index=self.cid,value=1)
  paid=self.mode=='tax_paid';offered=self.mode in ('tax_paid','tax_decline')
  if offered:self.pools[self.foe][0]=n;self.mana(self.foe,self.pools[self.foe],True);self.emit('choose_dialog',player=self.foe,value=0 if paid else 1)
  if paid or n==0:self.draw(self.foe,2)
  if paid:self.pools[self.foe][0]=0
  self.emit('resolve_response');self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.move('parent','graveyard');self.mana(self.foe,self.pools[self.foe]);self.mana(self.foe,write=True);self.pools[self.foe]=list(ZERO);self.emit('refresh')
 def perform(self):
  if not self.source():return
  if self.cid in (CINDER,JASMINE,GIFT):self.spell_effect()
  elif self.cid in (IVY,NIGHT):self.seer()
  elif self.cid in (METAL,GODSPEAKER):self.mana_effect()
  else:self.frost()
def shaped_steps(raw):
 for row,d in zip(raw,base_shapes(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op=='choose_target':d=dict(op=op,ref=ref,player=p)
  elif op in ('require_can_activate','activate','activate_response'):d=dict(op=op,ref=ref,value=v)
  elif op=='untap_step':d=dict(op=op,player=p)
  elif op=='assert_counter':d=dict(op=op,ref=ref,counter_kind=prop,value=v)
  yield d
def expand(name,csvid,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows)
 if csvid!=s['csvid']:raise ValueError('changed reveal source')
 out=[];byid={r['csvid']:n for n,r in rows.items() if r['kind']=='card'}
 for v in selected:
  mode,p=v.rsplit('_',1);b=Scene(rows[name],int(p),mode,rows,oracle);b.play();setup=[]
  for ref,owner,z,cid,state in b.setup:
   q=dict(ref=ref,player=owner,zone=tuple(ZONE)[z],name=byid[cid])
   if state:q['state']=['tapped']
   setup.append(q)
  out.append(dict(name=f'{LABEL}_{csvid}_{v}',card=name,fixture='empty_main',seed=SEED,setup=setup,steps=list(shaped_steps(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[csvid])))
 return out

# Exact four released followers; calibrated pilot dispatch and metadata stay intact.
PILOT_IDS=frozenset(MODES)
BRINE,BONES,SCENT_IVY,SCENT_NIGHT=4102,8410,4185,4187
MODES.update({BRINE:COMMON+('tax_paid','tax_decline','short_fee','no_stack','fresh','tapped'),BONES:COMMON+('own_grave','up_to_zero','grave_subset','short_fee','empty_graves'),SCENT_IVY:COMMON+('own_creature','cleanup','target_lost','resolution_draw'),SCENT_NIGHT:COMMON+('own_creature','cleanup','target_lost','resolution_draw','lethal')})
GAPS.update({cid:['Whole pinned Oracle/registry and substantive native callback. Real printed source cast, reveal filter/count, payment, targets, cost timing, resulting zones/stats and snapshot replay. No fake history/counter/callback or rule expectation derived from native outcomes.','Calibrated reveal primitive: human Manual subset only, Auto all matching for actor1, one informational reveal notice chooser0 for either actor. Broad copied-hand picker post-validates colors; displayed foils are not a typed legal-mask assertion.','Finite bounded deck/life; no terminal/multiplayer/secrecy observer claim, forced input or optional AI strategy known. Explicit deterministic ordering.'] for cid in (BRINE,BONES,SCENT_IVY,SCENT_NIGHT)})
GAPS[BRINE]+=['Actual2U tap response to a real pending opposing spell; reveal at ability resolution, including X0, insufficient/exact/declined tax, actual fresh/tapped fee denials. Additional response spell to this pending Activation remains the same explicit bridge gap as the pilot Seers; no manufactured parent context.']
GAPS[BONES]+=['Real1 mana, reveal as activation cost and sacrifice; up to X chosen public cards from one graveyard, including land/nonblack/artifact, own-only grave and lawful fewer/zero targets. First native availability and sacrifice require guards bound dependent actions if a correct Oracle action is refused.','When both graveyards have cards, the human chooses the opposing graveyard. Own-grave-while-opposing-grave-also-available selection remains an explicit unexecuted draft, not an unused/forced-player rule signature. Empty-grave zero-target availability is independently observable through the actual activation callback without queuing an unoffered target plan.']
GAPS[SCENT_IVY]+=['Paid G Instant, either controller creature, actual resolution-time reveal after paid Recall response, target loss, temporary +N/+N and cleanup. Source and helper spells on stack do not count as hand cards.']
GAPS[SCENT_NIGHT]+=['Paid1B Instant, either controller creature, actual resolution-time reveal after paid Recall response, target loss, temporary -N/-N, lethal toughness and cleanup. No raw living zero-toughness assumption.']
_PilotScene=Scene
class ExpandedScene(_PilotScene):
 def omit(self,ref):
  name,p,z=self.cards.pop(ref);self.zones[p][z].remove(ref);self.setup[:]=[s for s in self.setup if s[0]!=ref]
 def configure(self):
  if self.cid in PILOT_IDS:return super().configure()
  cid=self.cid;self.cid={BRINE:FROST,BONES:NIGHT,SCENT_IVY:IVY,SCENT_NIGHT:NIGHT}[cid]
  super().configure();self.cid=cid
  if cid==BONES:
   self.omit('mark');self.add('black_grave','Walking Corpse',self.actor,'graveyard')
   for i,name in enumerate(('Island','Shock','Spellbook')):self.add('exile_target'+str(i),name,self.actor if self.mode=='own_grave' else self.foe,'graveyard')
   if self.mode=='own_grave':
    for r in list(self.zones[self.foe]['graveyard']):self.omit(r)
   if self.mode=='empty_graves':
    for p in (0,1):
     for r in list(self.zones[p]['graveyard']):self.omit(r)
   if self.mode=='grave_subset':
    for i in range(2):
     r='extra_reveal'+str(i);self.add(r,'Walking Corpse',self.actor,'hand');self.reveal_refs.append(r);self.selected.append(r)
  if cid==BRINE and self.mode=='tapped':self.add('parent_again','Divination',self.foe,'hand')
  if cid in (SCENT_IVY,SCENT_NIGHT) and self.mode=='resolution_draw':
   self.add('draw_spell','Ancestral Recall',self.actor,'hand');name='Grizzly Bears' if cid==SCENT_IVY else 'Walking Corpse'
   for index in (0,2):
    r=self.zones[self.actor]['library'][index];old,p,z=self.cards[r];self.cards[r]=(name,p,z)
    self.setup[:]=[(ref,owner,zone,self.rows[name]['csvid'] if ref==r else csvid,state) for ref,owner,zone,csvid,state in self.setup]
 def source(self):
  if self.cid not in (SCENT_IVY,SCENT_NIGHT):return super().source()
  self.cast(target='mark',denied=self.mode=='short_mana')
  if self.mode=='short_mana':return False
  if self.mode=='countered':
   self.emit('announce_spell','source');self.cast('reply',response=True);self.emit('resolve_response');self.emit('assert_unused_choices',value=0);self.move('reply','graveyard');self.move('source','graveyard');return False
  return True
 def scent(self):
  m=self.mode
  if m=='target_lost':
   self.emit('announce_spell','source');self.cast('response',target='mark',response=True);self.emit('resolve_response');self.emit('assert_unused_choices',value=0);self.move('mark','hand');self.move('response','graveyard');self.move('source','graveyard');return
  if m=='resolution_draw':
   self.emit('announce_spell','source');self.cast('draw_spell',target=self.actor,response=True);drawn=self.draw(self.actor,3)
   for r in drawn:
    if self.oracle[self.cards[r][0]]['colors']==(['G'] if self.cid==SCENT_IVY else ['B']):self.selected.append(r)
  n=self.reveal()
  if m=='resolution_draw':self.emit('resolve_response');self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.move('draw_spell','graveyard');self.move('source','graveyard')
  else:self.settle('source')
  self.temporary['mark']=n if self.cid==SCENT_IVY else -n
  if self.pt('mark')[1]<=0:self.move('mark','graveyard')
  self.emit('refresh');self.stats();self.receipt()
  if m=='cleanup':self.emit('cleanup');self.temporary.clear();self.damage.clear();self.emit('refresh')
 def brine(self):
  m=self.mode
  if m!='fresh':self.mature()
  fee=[1 if m=='short_fee' else 2,0,1,0,0,0]
  if m=='no_stack':
   self.mana(self.actor,fee,True);self.emit('refresh');self.emit('require_can_activate','source',value=0);self.emit('activate','source',value=0);self.mana(self.actor,fee);self.mana(self.actor,write=True);return
  self.emit('turn',player=self.foe);self.cast('parent');self.emit('announce_spell','parent');self.mana(self.actor,fee,True);self.emit('refresh');denied=m in ('short_fee','fresh')
  self.emit('activate_response','source',value=int(not denied));self.emit('assert_unused_choices',value=0)
  if denied:
   self.mana(self.actor,fee);self.mana(self.actor,write=True);self.draw(self.foe,2);self.settle('parent');return
  self.tapped=True;self.mana(self.actor);self.emit('assert_card','source',prop='tapped',value=1);self.emit('assert_stack',value=2)
  n=self.reveal();paid=m=='tax_paid';offered=m in ('tax_paid','tax_decline')
  if offered:self.pools[self.foe][0]=n;self.mana(self.foe,self.pools[self.foe],True);self.emit('choose_dialog',player=self.foe,value=0 if paid else 1)
  if paid or n==0:self.draw(self.foe,2)
  if paid:self.pools[self.foe][0]=0
  self.emit('resolve_response');self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.move('parent','graveyard');self.mana(self.foe,self.pools[self.foe]);self.mana(self.foe,write=True);self.pools[self.foe]=list(ZERO);self.emit('refresh')
  if m=='tapped':
   self.cast('parent_again');self.emit('announce_spell','parent_again');self.mana(self.actor,fee,True);self.emit('activate_response','source',value=0);self.emit('assert_unused_choices',value=0);self.mana(self.actor,fee);self.mana(self.actor,write=True);self.draw(self.foe,2);self.settle('parent_again')
 def bones(self):
  m=self.mode;fee=[0 if m=='short_fee' else 1,0,0,0,0,0];self.mana(self.actor,fee,True);self.emit('refresh')
  if m=='short_fee':self.emit('require_can_activate','source',value=0);self.emit('activate','source',value=0);self.mana(self.actor);return
  self.emit('require_can_activate','source',value=1)
  n=self.reveal();targets=[] if m in ('zero','up_to_zero','empty_graves') else ['exile_target'+str(i) for i in range(1 if m=='grave_subset' else min(n,3))]
  if n and self.actor==0 and all(self.zones[p]['graveyard'] for p in (0,1)):self.emit('choose_dialog',player=self.actor,value=0)
  for r in targets:self.choose(r)
  if n and len(targets)<n and m!='empty_graves':self.done()
  self.emit('activate','source',value=1);self.emit('assert_unused_choices',value=0);self.move('source','graveyard');self.emit('require_card','source',prop='in_play',value=0);self.mana(self.actor);self.emit('assert_stack',value=1)
  self.emit('assert_zone_multiplicity',player=self.actor,zone='graveyard',index=self.cid,value=1)
  for r in targets:self.emit('assert_zone_multiplicity',player=self.cards[r][1],zone='graveyard',index=self.id(r),value=1)
  self.resolve()
  for r in targets:self.move(r,'exile')
 def perform(self):
  if self.cid in PILOT_IDS:return super().perform()
  if not self.source():return
  if self.cid==BRINE:self.brine()
  elif self.cid==BONES:self.bones()
  else:self.scent()
Scene=ExpandedScene
