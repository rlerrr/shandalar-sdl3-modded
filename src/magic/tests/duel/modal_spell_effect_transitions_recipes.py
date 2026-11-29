"""Whole-Oracle fixed-cost modal spells; real menus, payments and effects."""
from collections import Counter
from copy import deepcopy
from functools import lru_cache
from pathlib import Path
import json
from recipes import step,cost_from_oracle
from death_counter_trigger_recipes import exact
from upkeep_mandatory_payments_recipes import PaidBoard,ZERO,ZONES
from death_trigger_zone_transitions_recipes import Board as ReceiptBoard,operations

FAMILY='modal_spell_effect_transitions';PREFIX='ModalSpellEffectTransitionsRecipe';SEED=9009
PROFILE=Path(__file__).parent/'data'/f'{FAMILY}_wave9_profiles.json'
HULL,AZORIUS,SELESNYA,ORZHOV,MARDU,SIMIC,AUSTERE,WRETCHED=5244,12661,12814,13024,14317,13056,9067,15548
MODES={HULL:('artifact','enchantment','both','lost_artifact','lost_enchantment','short','countered','replay'),
 AZORIUS:('draw','lifelink','top_attacker','top_blocker','top_stolen','lost_target','expiry','short','countered','replay'),
 SELESNYA:('pump','trample','exile_five','exile_grown','exile_four','knight','vigilance','expiry','short','replay'),
 ORZHOV:('bounce','bounce_auras','kill','kill_grown','reanimate_zero','reanimate_one','grave_boundary','lost_target','short','replay'),
 MARDU:('damage','damage_survives','tokens','first_strike','expiry','duress','duress_empty','short','replay'),
 SIMIC:('pump','bounce','hexproof_creature','hexproof_artifact','own_target','expiry','lost_target','short','replay'),
 AUSTERE:('pair01','pair02','pair03','pair12','pair13','pair23','short','countered','replay'),
 WRETCHED:('draw3_self','draw3_foe','shrink3','raise3','mixed','lost_shrink','short','countered','replay')}
HUMAN_ONLY={(SELESNYA,'trample')}
GAPS={c:['Whole printed modes are exercised with independently pinned Oracle effects. Arbitrary multiplayer and unrestricted priority sequencing are unobserved. Native UI annotations are not Oracle legality rules.'] for c in MODES}
GAPS[SELESNYA]+=['Single-blocker Trample combat is human0 through the existing native default assignment path; arbitrary/manual and AI1 allocation choices are unobserved. Both actors exercise pump, exile and real Knight modes.']
GAPS[MARDU]+=['Headless hand-reveal visibility is not inferred from zone movement. Actual opponent restriction, offered eligible selection and resulting discard are observed.']
GAPS[AUSTERE]+=['The AI fixture gives every typed destruction category more opposing than own objects, so strategic raw availability is not assumed on an indifferent board.']
GAPS[WRETCHED]+=['AI repeat-shrink uses distinct legal creatures; a native strategic same-target avoidance is not asserted as Oracle illegality. Repeated modes and same-player draw are exercised for both actors.']

class Board(ReceiptBoard):
 def __init__(self,c,name,mode,owner,rows,oracle):
  PaidBoard.__init__(self,c,name,mode,owner,rows,oracle)
  self.wallet=[list(ZERO),list(ZERO)];self.owners={'source':owner};self.tapped={};self.damage={};self.plus={};self.buffs={};self.permanent_buffs={};self.zombies=set();self.token_meta={};self.bound=set();self.athreos_creature=False;self.haunted=False;self.current=owner
  self.mode_key=('both' if c==HULL else 'pair01' if c==AUSTERE else 'mixed' if c==WRETCHED else 'draw' if c==AZORIUS else 'pump' if c in (SELESNYA,SIMIC) else 'bounce' if c==ORZHOV else 'tokens') if mode in ('replay','countered','short') else mode
  for p in (0,1):
   for i in range(8):self.add(f'deck{p}_{i}','Forest',p,'library')
  if mode=='countered':self.add('counter','Counterspell',self.foe,'hand')
  if mode in ('lost_artifact','lost_enchantment','lost_target','lost_shrink'):self.add('answer','Evacuation' if c==WRETCHED and owner==1 and mode=='lost_shrink' else 'Boomerang',owner,'hand')
  self.build()
  self.setup=[(r,p,z,i,(1 if p==owner and mode=='short' else 8) if z==1 else flags) for r,p,z,i,flags in self.setup]
  for r,o in self.objects.items():
   self.owners.setdefault(r,o['player'])
   if o['zone']=='battlefield':self.tapped[r]=int(mode=='short' and o['player']==owner)
 def stats(self,r):
  a,b=super().stats(r);x,y=self.permanent_buffs.get(r,(0,0));return a+x,b+y
 def build(self):
  c,p,q,m=self.csvid,self.owner,self.foe,self.mode_key
  if c==HULL:
   self.add('artifact','Spellbook',q,'battlefield');self.add('enchantment','Fervor',q,'battlefield')
  elif c==AZORIUS:
   self.add('ally','Sage of Lat-Nam',p,'battlefield');self.add('victim','Wirewood Elf',q,'battlefield')
   if m in ('lifelink','expiry'):self.add('ally2','Elvish Mystic',p,'battlefield')
   if m=='top_stolen':self.add('theft','Control Magic',p,'hand')
  elif c==SELESNYA:
   self.add('ally','Wirewood Elf',p,'battlefield');self.add('blocker','Sage of Lat-Nam',q,'battlefield')
   self.add('victim','Mardu Roughrider' if m=='exile_five' else 'Furnace Whelp' if m=='exile_grown' else 'Wirewood Elf',q,'battlefield')
   if m in ('exile_grown','exile_four'):self.add('growth','Giant Growth',p,'hand')
  elif c==ORZHOV:
   if m.startswith('reanimate') or m=='grave_boundary':self.add('corpse','Dryad Arbor' if m=='reanimate_zero' else 'Kami of False Hope' if m=='reanimate_one' else 'Sage of Lat-Nam',p,'graveyard')
   else:self.add('host','Sage of Lat-Nam',p if m.startswith('bounce') else q,'battlefield')
   if m in ('bounce_auras','bounce') or self.mode=='replay':
    if m=='bounce_auras' or self.mode=='replay':self.add('aura','Holy Strength',p,'hand');self.add('foe_aura','Weakness',q,'hand')
   if m=='kill_grown':self.add('growth','Giant Growth',p,'hand')
  elif c==MARDU:
   self.add('victim','Dazzling Ramparts' if m=='damage_survives' else 'Sage of Lat-Nam',q,'battlefield')
   if m in ('first_strike','expiry'):self.add('blocker','Elvish Mystic',q,'battlefield')
   if m.startswith('duress'):
    self.add('hand_land','Forest',q,'hand');self.add('hand_creature','Dazzling Ramparts',q,'hand')
    if m=='duress':self.add('discard','Naturalize',q,'hand')
  elif c==SIMIC:
   self.add('ally','Sage of Lat-Nam',p,'battlefield')
   if m in ('bounce','lost_target'):self.add('victim','Wirewood Elf',q,'battlefield')
   if m in ('hexproof_creature','own_target','expiry'):self.add('probe','Murder',p if m=='own_target' else q,'hand')
   if m=='hexproof_artifact':self.add('artifact','Spellbook',p,'battlefield');self.add('probe','Naturalize',q,'hand')
  elif c==AUSTERE:
   for seat in (p,q):
    for ref,name in (('artifact','Spellbook'),('enchantment','Fervor'),('small','Loxodon Smiter'),('large','Furnace Whelp')):self.add(ref+str(seat),name,seat,'battlefield')
   for ref,name in (('artifact_extra','Spellbook'),('shield','Darksteel Relic'),('enchantment_extra','Underworld Dreams'),('small_extra','Wirewood Elf'),('small_extra2','Sage of Lat-Nam'),('large_extra','Mardu Roughrider')):self.add(ref,name,q,'battlefield')
   self.add('overlap','Darksteel Myr',p,'battlefield')
  elif c==WRETCHED:
   for i in range(3):self.add('victim'+str(i),'Dazzling Ramparts',q,'battlefield')
   for i,name in enumerate(('Sage of Lat-Nam','Wirewood Elf','Furnace Whelp')):self.add('corpse'+str(i),name,p,'graveyard')
 def begin(self):
  self.emit('turn',player=self.owner);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO)
 def advance(self):
  assert not any(map(sum,self.wallet));self.emit('advance_turn');self.current=1-self.current;self.buffs.clear();self.damage.clear()
 def ready(self,seat):
  for _ in range(2 if self.current==seat else 1):self.advance()
  self.emit('untap_step',player=seat)
  for r,o in self.objects.items():
   if self.alive(r) and o['player']==seat:self.tapped[r]=0
  self.emit('turn',player=seat)
 def die(self,r):
  self.move(r,'ceased' if r in self.token_meta else 'graveyard');self.damage.pop(r,None);self.buffs.pop(r,None);self.permanent_buffs.pop(r,None)
 def source_pending(self,modes,targets=()):
  p=self.owner;self.fund(p,self.cost('source'))
  for i in modes:self.emit('choose_dialog',player=p,value=i)
  for kind,value in targets:
   if kind=='target':self.emit('choose_target',ref=value,player=p)
   elif kind=='player':self.emit('choose_player',player=p,value=value)
   elif kind=='grave':self.emit('choose_zone_card',player=p,value=self.rows[self.objects[value]['name']]['csvid'])
  self.emit('cast',ref='source',value=1);self.wallet[p]=list(ZERO);self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',p)
 def settle_source(self):self.resolve_plain();self.move('source','graveyard')
 def answer(self,target):
  self.fund(self.owner,self.cost('answer'));self.emit('choose_target',ref=target,player=self.owner);self.emit('cast_response',ref='answer',value=1);self.wallet[self.owner]=list(ZERO);self.emit('assert_stack',value=2);self.emit('resolve_response');self.emit('refresh');self.move('answer','graveyard');self.move('source','graveyard');self.move(target,'hand');self.buffs.pop(target,None)
 def counter(self):
  self.fund(self.foe,self.cost('counter'));self.emit('cast_response',ref='counter',value=1);self.wallet[self.foe]=list(ZERO);self.emit('assert_stack',value=2);self.emit('resolve_response');self.emit('refresh');self.move('source','graveyard');self.move('counter','graveyard');self.state();self.finish()
 def short(self):
  fee=self.cost('source');fee[next(i for i,x in enumerate(fee) if x)]-=1;self.fund(self.owner,fee);self.emit('cast',ref='source',value=0);self.state();self.finish()
 def done(self):self.state();self.finish()
 def start_attack(self,refs,seat):
  self.emit('begin_attackers')
  for r in refs:self.emit('attack',ref=r,value=1);self.tapped[r]=1
  self.emit('finish_attackers');self.resolve_plain();self.finish()
 def damage_end(self):self.emit('advance_combat');self.emit('combat_damage');self.resolve_plain();self.emit('end_combat')
 def token(self,name,count,power,toughness,color):
  refs=[]
  for _ in range(count):
   r='token'+str(len(self.token_meta));self.objects[r]=dict(name=name,player=self.owner,zone='battlefield');self.owners[r]=self.owner;self.token_meta[r]=dict(power=power,toughness=toughness,color=color);self.tapped[r]=0;refs.append(r)
  self.emit('assert_zone_multiplicity',player=self.owner,zone=1,index=self.rows[name]['csvid'],value=count)
  for i,r in enumerate(refs):self.emit('bind_permanent_copy',ref=r,player=self.owner,value=self.rows[name]['csvid'],index=i)
  for prop,val in (('power',power),('toughness',toughness),('color',color),('token',1),('subtype_'+name,1)):self.emit('assert_matching_permanents',player=self.owner,index=self.rows[name]['csvid'],prop=prop,value=val)
  return refs
 def to_top(self,r):self.move(r,'library');self.library[self.owners[r]].insert(0,r)
 def hull(self):
  m=self.mode_key;both=m in ('both','lost_artifact','lost_enchantment');mode=2 if both else 0 if m=='artifact' else 1;targets=[('target','artifact'),('target','enchantment')] if both else [('target','artifact' if mode==0 else 'enchantment')]
  self.source_pending([mode],targets)
  if self.mode=='countered':self.counter();return
  if m.startswith('lost_'):
   missing='artifact' if m=='lost_artifact' else 'enchantment';self.answer(missing);self.die('enchantment' if missing=='artifact' else 'artifact')
  else:
   self.settle_source()
   for _,r in targets:self.die(r)
  self.done()
 def azorius(self):
  p,q,m=self.owner,self.foe,self.mode_key
  if m in ('lifelink','expiry'):self.ready(p)
  if m in ('top_attacker','lost_target'):self.ready(q);self.start_attack(['victim'],q)
  if m=='top_blocker':self.ready(p);self.start_attack(['ally'],p);self.emit('begin_blockers');self.emit('block',ref='victim',other='ally',value=1);self.emit('advance_combat');self.resolve_plain()
  if m=='top_stolen':
   self.spell('theft','victim');self.move('theft','battlefield');self.tapped['theft']=0;self.rebind('victim',p);self.done();self.ready(p);self.start_attack(['victim'],p)
  selected=0 if m in ('lifelink','expiry') else 2 if m.startswith('top_') or m=='lost_target' else 1
  self.source_pending([selected],[('target','victim')] if selected==2 else [])
  if self.mode=='countered':self.counter();return
  if m=='lost_target':self.answer('victim')
  else:
   self.settle_source()
   if selected==1:self.draw(p,1)
   if selected==2:
    self.to_top('victim')
    if m=='top_stolen':self.move('theft','graveyard')
  self.done()
  if m in ('lifelink','expiry'):
   if m=='expiry':self.ready(p)
   self.start_attack(['ally','ally2'],p);self.emit('begin_blockers');self.damage_end();self.life[q]-=2
   if m=='lifelink':self.life[p]+=2
   self.done()
  elif selected==2:
   if m!='top_blocker':self.emit('begin_blockers');self.damage_end()
   else:self.emit('combat_damage');self.resolve_plain();self.emit('end_combat')
   self.done()
 def selesnya(self):
  p,q,m=self.owner,self.foe,self.mode_key
  if m in ('pump','trample','expiry'):self.ready(p)
  if m in ('exile_grown','exile_four'):self.spell('growth','victim');self.buffs['victim']=(3,3);self.done()
  if m=='exile_four':
   self.fund(p,self.cost('source'));self.emit('can_cast',ref='source',value=1);self.emit('choose_dialog',player=p,value=1);self.emit('cast',ref='source',value=0);self.done();return
  mode=1 if m.startswith('exile') else 2 if m in ('knight','vigilance') else 0;self.source_pending([mode],[('target','victim' if mode==1 else 'ally')] if mode!=2 else []);self.settle_source()
  if mode==0:self.buffs['ally']=(2,2)
  elif mode==1:self.move('victim','exile');self.buffs.pop('victim',None)
  else:tokens=self.token('Knight',1,2,2,32)
  self.done()
  if m=='trample':
   self.start_attack(['ally'],p);self.emit('begin_blockers');self.emit('block',ref='blocker',other='ally',value=1);self.emit('advance_combat');self.emit('combat_damage');self.resolve_plain();self.emit('end_combat');self.die('blocker');self.damage['ally']=1;self.life[q]-=1;self.done()
  elif m=='vigilance':
   self.ready(p);self.emit('begin_attackers');self.emit('attack',ref=tokens[0],value=1);self.tapped[tokens[0]]=0;self.emit('finish_attackers');self.resolve_plain();self.emit('begin_blockers');self.damage_end();self.life[q]-=2;self.done()
  elif m=='expiry':self.advance();self.done()
 def orzhov(self):
  p,q,m=self.owner,self.foe,self.mode_key
  if m=='grave_boundary':self.fund(p,self.cost('source'));self.emit('can_cast',ref='source',value=0);self.done();return
  if 'aura' in self.objects:
   self.spell('aura','host');self.move('aura','battlefield');self.tapped['aura']=0;self.permanent_buffs['host']=(1,2);self.ready(q);self.spell('foe_aura','host');self.move('foe_aura','battlefield');self.tapped['foe_aura']=0;self.permanent_buffs['host']=(-1,1);self.done();self.advance()
  if m=='kill_grown':self.spell('growth','host');self.buffs['host']=(3,3);self.done()
  mode=2 if m.startswith('reanimate') else 1 if m.startswith('kill') or m=='lost_target' else 0
  target='corpse' if mode==2 else 'host';tough=self.stats('host')[1] if mode==1 else 0;self.source_pending([mode], [('grave' if mode==2 else 'target',target)])
  if m=='lost_target':self.answer('host');self.done();return
  self.settle_source()
  if mode==0:
   self.move('host','hand');self.permanent_buffs.pop('host',None)
   if 'aura' in self.objects:self.move('aura','hand');self.move('foe_aura','graveyard')
  elif mode==1:self.die('host');self.life[p]-=tough
  else:self.rebind('corpse',p)
  self.done()
 def mardu(self):
  p,q,m=self.owner,self.foe,self.mode_key
  if m=='first_strike':self.ready(q);self.start_attack(['blocker'],q)
  mode=2 if m.startswith('duress') else 0 if m.startswith('damage') else 1;self.source_pending([mode],[('target','victim')] if mode==0 else [])
  if mode==2:self.emit('choose_zone_card' if m=='duress' else 'choose_zone',player=p,value=self.rows['Naturalize']['csvid'] if m=='duress' else -1)
  self.settle_source()
  if mode==0:
   if m=='damage_survives':self.damage['victim']=4
   else:self.die('victim')
  elif mode==1:tokens=self.token('Warrior',2,1,1,32)
  elif m=='duress':self.move('discard','graveyard')
  self.done()
  if m=='first_strike':
   self.emit('begin_blockers');self.emit('block',ref=tokens[0],other='blocker',value=1);self.damage_end();self.die('blocker');self.done()
  elif m=='expiry':
   self.ready(p);self.start_attack([tokens[0]],p);self.emit('begin_blockers');self.emit('block',ref='blocker',other=tokens[0],value=1);self.damage_end();self.die('blocker');self.die(tokens[0]);self.done()
 def simic(self):
  p,q,m=self.owner,self.foe,self.mode_key;mode=2 if m in ('bounce','lost_target') else 1 if m in ('hexproof_creature','hexproof_artifact','own_target','expiry') else 0
  self.source_pending([mode],[('target','victim' if mode==2 else 'ally')] if mode!=1 else [])
  if m=='lost_target':self.answer('victim');self.done();return
  self.settle_source()
  if mode==0:self.buffs['ally']=(3,3)
  elif mode==2:self.move('victim','hand')
  self.done()
  if mode==1:
   actor=self.objects['probe']['player'];self.fund(actor,self.cost('probe'))
   if m=='hexproof_artifact':self.emit('can_cast',ref='probe',value=0)
   else:self.emit('can_target_creature',ref='probe',other='ally',value=int(m=='own_target'))
   self.fund(actor,ZERO)
   if m=='own_target':self.spell('probe','ally');self.die('ally');self.done()
   elif m=='expiry':self.advance();self.fund(actor,self.cost('probe'));self.emit('can_target_creature',ref='probe',other='ally',value=1);self.fund(actor,ZERO);self.done()
  elif mode==0:self.advance();self.done()
 def austere(self):
  pair=[int(x) for x in self.mode_key[-2:]];self.source_pending(pair)
  if self.mode=='countered':self.counter();return
  self.settle_source()
  for r,o in list(self.objects.items()):
   if not self.alive(r) or r in ('shield','overlap'):continue
   rec=self.oracle[o['name']];types=rec['type_line'];mv=rec['cmc'];kill=0 in pair and 'Artifact' in types or 1 in pair and 'Enchantment' in types or 'Creature' in types and (2 in pair and mv<=3 or 3 in pair and mv>=4)
   if kill:self.die(r)
  self.done()
 def wretched(self):
  p,q,m=self.owner,self.foe,self.mode_key
  if m.startswith('draw3'):modes=[0,0,0];targets=[('player',q if m=='draw3_foe' else p)]*3
  elif m=='shrink3':modes=[1,1,1];targets=[('target','victim'+str(i)) for i in range(3)]
  elif m=='raise3':modes=[2,2,2];targets=[('grave','corpse'+str(i)) for i in range(3)]
  else:modes=[0,1,2];targets=[('player',p),('target','victim0'),('grave','corpse0')]
  self.source_pending(modes,targets)
  if self.mode=='countered':self.counter();return
  if m=='lost_shrink':
   if p==1:
    # A real nontargeted response avoids the source's retained untargetable flag.
    self.fund(p,self.cost('answer'));self.emit('cast_response',ref='answer',value=1);self.wallet[p]=list(ZERO);self.emit('assert_stack',value=2);self.emit('resolve_response');self.emit('refresh');self.move('answer','graveyard');self.move('source','graveyard')
    for i in range(3):self.move('victim'+str(i),'hand')
   else:self.answer('victim0')
  else:self.settle_source()
  for mode,(kind,r) in zip(modes,targets):
   if mode==0:self.draw(r,1);self.life[r]-=1
   elif mode==1 and self.alive(r):self.buffs[r]=(-2,-2)
   elif mode==2:self.move(r,'hand')
  self.done()
 def run(self):
  self.begin()
  if self.mode=='short':self.short();return
  method={HULL:self.hull,AZORIUS:self.azorius,SELESNYA:self.selesnya,ORZHOV:self.orzhov,MARDU:self.mardu,SIMIC:self.simic,AUSTERE:self.austere,WRETCHED:self.wretched}[self.csvid]
  if self.mode=='replay':
   cut=len(self.steps);method();tail=deepcopy(self.steps[cut:]);blank=('','','',0,0,0,0,0);self.steps[cut:]=[('capture',*blank),*tail,('record_state',*blank),('ai_roundtrip',*blank),('restore',*blank),*deepcopy(tail),('assert_recorded_state',*blank)]
  else:method()

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,source_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),model='fixed_cost_whole_modal_ordered_effects')
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in MODES or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o):raise ValueError('Exact whole pinned modal primary required')
 return parameters(o,c)
def variants(shape):return [m+'_'+str(p) for m in MODES[shape['csvid']] for p in (0,1) if not(p==1 and (shape['csvid'],m) in HUMAN_ONLY)]
def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));shape=classify(o,p['registry']['csvid']) if p else None;v=d.get('variants')
 if not shape or d.get('family')!=FAMILY or d.get('version')!=2 or type(d.get('version'))is not int or not exact(d.get('params'),shape) or d.get('oracle_text')!=o['oracle_text'] or not isinstance(v,list) or not v or len(v)!=len(set(v)) or set(v)-set(variants(shape)):raise ValueError('Exact explicit whole modal declaration required')
 return dict(shape,family=FAMILY)
def validate_witnesses(oracle,rows):
 for role in ('sources','witnesses'):
  for n,p in profiles()[role].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned '+n)
 for n,p in profiles()['tokens'].items():
  if not exact(rows.get(n),p['registry']):raise ValueError('Changed creator token identity '+n)
def expand(name,c,d,shape,selected,rows,oracle):
 validate_witnesses(oracle,rows);ids={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  mode,p=v.rsplit('_',1);b=Board(c,name,mode,int(p),rows,oracle);b.run();out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=ids[i],player=p,zone=zones[z],**({'state':['untapped' if flags==8 else 'tapped']} if z==1 else {})) for r,p,z,i,flags in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines(),untested_components=GAPS[c])))
 return out

# Private additive follower dispatch; the calibrated pilot prefix stays exact.
_PilotBoard=Board
from modal_spell_effect_transition_followers import Board as _FollowerBoard,MODES as _FOLLOWER_MODES,HUMAN_ONLY as _FOLLOWER_HUMAN_ONLY,GAPS as _FOLLOWER_GAPS
MODES.update(_FOLLOWER_MODES);HUMAN_ONLY.update(_FOLLOWER_HUMAN_ONLY);GAPS.update(_FOLLOWER_GAPS)
def Board(c,*args,**kwargs):return (_FollowerBoard if c in _FOLLOWER_MODES else _PilotBoard)(c,*args,**kwargs)
