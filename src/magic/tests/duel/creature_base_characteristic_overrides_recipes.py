"""Real paid base-P/T, ability, color and subtype overrides with independent layers."""
from functools import lru_cache
from pathlib import Path
import json,re
from recipes import step
from death_counter_trigger_recipes import exact
from upkeep_mandatory_payments_recipes import ZERO
from revealed_library_permanent_entry_recipes import _PilotBoard as ReceiptBoard
from changeling_type_layer_riders_recipes import _ControlBoard as PaidTypeBoard
from modal_selected_effect_sets_recipes import operations as inherited_operations
FAMILY='creature_base_characteristic_overrides';PREFIX='CreatureBaseCharacteristicOverridesRecipe';SEED=9021
PROFILE=Path(__file__).parent/'data'/f'{FAMILY}_wave9_profiles.json'
HUMILITY,HUMBLE,OMNI,MIRROR,GIGA,FROG,JEST,DANCE=3173,3808,8247,9212,10935,11862,14155,14878
CONTROLS={HUMILITY:'continuous_layers_0',HUMBLE:'grounded_0',OMNI:'retains_flying_0',MIRROR:'own_x2_0',GIGA:'real_counter_0',FROG:'ability_color_type_0',JEST:'opposing_team_0',DANCE:'flying_replacement_0'}
MODES={c:{0:(v[:-2],),1:()} for c,v in CONTROLS.items()}
TYPE_SAMPLE=('Elf','Goblin','Human','Dragon','Zombie','Warrior','Construct','Bird','Frog','Illusion','Elephant','Bear','Drake')
GAPS={c:[
 'Whole pinned Oracle drives base-P/T replacement independently of native source output. Real additive Aura/pump effects and actual counters remain additional; type/color/ability changes are separate printed clauses, never inferred from the base P/T result.',
 'Only physically live creature subtype aliases/color masks are observed. Named samples do not restrict all creature types; no generic hidden/hand/grave subtype or raw target-legality probe, fake native effect or characteristic setter is used.',
 'Real spell/ability payment, target/target-player picker, ordinary legal own-main entries and completed combat/cleanup are explicit. Both seeded pools clear before action costs. Rebind actual moved objects; no dead ref or pending damage object substitutes for settled outcomes.',
 'Actual supplied human inputs only in early paid controls; mirrored/full paths await calibration. Native AI availability/strategy or an unoffered target/menu never establishes Oracle illegality. No protocol/strict-unused knowns.',
 'Representative real Flying and source-specific nonmana tap activation test consequences of losing abilities. Arbitrary all-ability enumeration, multiplayer, type/color-CDA dependencies and unrestricted priority timing are not inferred from generic queries.'
 ] for c in MODES}
GAPS[HUMILITY]+=['Actual paid Modular Worker enters before Humility, retaining its earned plus1 counter on top of base1/1. Paid Disenchant removes the real static source and restores printed P/T and real Prodigal ability; no seeded counter or manual humiliation flag.']
GAPS[HUMBLE]+=['Actual Wind Drake becomes0/1 without Flying and is legally blocked by a ground creature in completed combat. Ordinary printed subtype and blue color remain; no Frog/color change is attributed to Humble.']
GAPS[OMNI]+=['Actual mature tap/target changes the selected creature to Frog3/3 while retaining original blue color and Flying. Ground blocking rejection proves retained Flying. Creature subtype replacement is distinct from ability removal.']
GAPS[MIRROR]+=['Actual numeric-X activation intent is supplied at the existing activated payment path; Source2W enters for real. X2 affects only current own creatures, preserving opposing/noncreature guards. Legal humanX0 and AI zero-strategy remain later matrix/explicit policy boundaries.']
GAPS[GIGA]+=['Actual paid Modular Worker plus1 survives base7/7 as8/8, then1/1 after real cleanup. Printed own-controller targeting and generic1 cost stay independent of base-setting success.']
GAPS[FROG]+=['Actual Furnace Whelp has a funded nativeR activated ability before/after expiry. During the true paid effect its ability is unavailable, it is blue and Frog1/1; original red Dragon2/2 returns after cleanup. No generic can_target surrogate.']
GAPS[JEST]+=['Actual selected opposing player current creatures become blue Frogs1/1; own creature and noncreature artifact are independent guards. Later entries/static versus snapshot boundaries remain full-matrix obligations.']
GAPS[DANCE]+=['Actual own Prodigal becomes blue Dragon Illusion4/4, loses original tap ability and gains Flying for real combat. Ground blocker rejection and later restored original Human/activation distinguish replacement from a simple pump.']

class Board(PaidTypeBoard):
 def build(self):
  p,q,c=self.owner,self.foe,self.csvid;self.colors={};self.removed=set();self.humility_active=False
  if c==HUMILITY:
   self.add('drake','Wind Drake',p,'battlefield');self.add('tim','Prodigal Sorcerer',p,'battlefield');self.add('enemy','Wirewood Guardian',q,'battlefield');self.add('worker','Arcbound Worker',p,'hand');self.add('remove','Disenchant',p,'hand')
  elif c==HUMBLE:self.add('victim','Wind Drake',p,'battlefield');self.add('blocker','Armored Cancrix',q,'battlefield')
  elif c==OMNI:self.add('victim','Wind Drake',p,'battlefield');self.add('blocker','Armored Cancrix',q,'battlefield')
  elif c==MIRROR:self.add('ally','Wirewood Guardian',p,'battlefield');self.add('enemy','Armored Cancrix',q,'battlefield');self.add('artifact','Spellbook',p,'battlefield')
  elif c==GIGA:self.add('worker','Arcbound Worker',p,'hand');self.add('enemy','Armored Cancrix',q,'battlefield')
  elif c==FROG:self.add('victim','Furnace Whelp',p,'battlefield')
  elif c==JEST:self.add('victim','Furnace Whelp',q,'battlefield');self.add('second','Wirewood Guardian',q,'battlefield');self.add('own','Grizzly Bears',p,'battlefield');self.add('artifact','Spellbook',q,'battlefield')
  elif c==DANCE:self.add('victim','Prodigal Sorcerer',p,'battlefield');self.add('blocker','Armored Cancrix',q,'battlefield')
  self.deck(p,['Forest','Island','Mountain','Plains']);self.deck(q,['Mountain','Plains','Forest','Island'])
 def stats(self,r):
  if self.humility_active and self.alive(r) and self.creature(r):a,b=1,1
  elif r in self.basept:a,b=self.basept[r]
  elif r in self.token_meta:a,b=self.token_meta[r]['power'],self.token_meta[r]['toughness']
  else:o=self.oracle[self.objects[r]['name']];a,b=int(o['power']),int(o['toughness'])
  x,y=self.buffs.get(r,(0,0));u,v=self.permanent_buffs.get(r,(0,0));n=self.plus.get(r,0);return a+x+u+n,b+y+v+n
 def types(self,r):
  if r in self.type_effects:
   v=self.type_effects[r];return set(TYPE_SAMPLE) if v=='all' else set() if v=='none' else set(v)
  o=self.oracle.get(self.objects[r]['name'],{})
  if 'Changeling' in o.get('keywords',[]):return set(TYPE_SAMPLE)
  return {t for t in TYPE_SAMPLE if re.search(r'\b'+t+r'\b',o.get('type_line',''))}
 def color(self,r):
  return self.colors[r] if r in self.colors else sum({'B':2,'U':4,'G':8,'R':16,'W':32}[x] for x in self.oracle[self.objects[r]['name']]['colors'])
 def done(self):
  ReceiptBoard.done(self)
  for r,o in self.objects.items():
   if self.alive(r) and self.creature(r):
    self.emit('assert_matching_permanents',player=o['player'],index=self.rows[o['name']]['csvid'],prop='color',value=self.color(r))
    for t in TYPE_SAMPLE:self.emit('assert_matching_permanents',player=o['player'],index=self.rows[o['name']]['csvid'],prop='subtype_'+t,value=int(t in self.types(r)))
 def advance(self):
  super().advance();self.type_effects.clear();self.basept.clear();self.colors.clear();self.removed.clear()
 def expire(self):self.advance();self.done()
 def ability_query(self,r,value,fee=ZERO):
  p=self.objects[r]['player'];self.fund(p,fee);self.emit('require_can_activate',ref=r,value=value);self.fund(p,ZERO)
 def target_spell(self,target=None,player=None):
  self.fund(self.owner,self.cost('source'))
  if target:self.emit('choose_target',ref=target,player=self.owner)
  if player is not None:self.emit('choose_player',player=self.owner,value=player)
  self.emit('cast',ref='source',value=1);self.move('source','stack');self.wallet[self.owner]=list(ZERO);self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',self.owner);self.resolve_plain();self.move('source','graveyard')
 def combat(self,r,power,*,ground_block):
  self.emit('begin_attackers');self.emit('attack',ref=r,value=1);self.tapped[r]=1;self.emit('finish_attackers');self.resolve_plain();self.emit('begin_blockers');self.emit('block',ref='blocker',other=r,value=int(ground_block));self.emit('advance_combat');self.emit('combat_damage');self.resolve_plain();self.emit('end_combat')
  if ground_block:self.die(r);self.damage['blocker']=max(0,power)
  else:self.life[self.foe]-=power
  self.done()
 def humility(self):
  self.permanent('worker');self.ready(self.owner);self.ability_query('tim',1);self.actual_cast('source');self.enter('source');self.humility_active=True;self.ability_query('tim',0);self.done();self.actual_cast('remove','source');self.move('source','graveyard');self.humility_active=False;self.emit('refresh');self.done();self.ability_query('tim',1);self.done()
 def humble(self):
  self.ready(self.owner);self.done();self.target_spell('victim');self.basept['victim']=(0,1);self.removed.add('victim');self.done();self.combat('victim',0,ground_block=True)
 def frog(self):
  self.ready(self.owner);self.ability_query('victim',1,[0,0,0,0,1,0]);self.done();self.target_spell('victim');self.basept['victim']=(1,1);self.type_effects['victim']={'Frog'};self.colors['victim']=4;self.removed.add('victim');self.ability_query('victim',0,[0,0,0,0,1,0]);self.done();self.expire();self.ability_query('victim',1,[0,0,0,0,1,0]);self.done()
 def dance(self):
  self.ready(self.owner);self.ability_query('victim',1);self.done();self.target_spell('victim');self.basept['victim']=(4,4);self.type_effects['victim']={'Dragon','Illusion'};self.colors['victim']=4;self.removed.add('victim');self.ability_query('victim',0);self.done();self.combat('victim',4,ground_block=False);self.expire();self.ready(self.owner);self.ability_query('victim',1);self.done()
 def jest(self):
  self.done();self.target_spell(player=self.foe)
  for r in ('victim','second'):self.basept[r]=(1,1);self.type_effects[r]={'Frog'};self.colors[r]=4;self.removed.add(r)
  self.done();self.expire()
 def omni(self):
  self.permanent();self.ready(self.owner);self.activate_source(ZERO,target='victim');self.tapped['source']=1;self.basept['victim']=(3,3);self.type_effects['victim']={'Frog'};self.done();self.combat('victim',3,ground_block=False);self.expire()
 def giga(self):
  self.permanent('worker');self.permanent();self.observe('worker','sick',1);self.activate_source([1,0,0,0,0,0],target='worker');self.basept['worker']=(7,7);self.done();self.expire()
 def mirror(self):
  self.permanent();self.fund(self.owner,[2,0,0,0,0,0]);self.emit('choose_x',player=self.owner,value=2);self.emit('activate',ref='source',value=1);self.wallet[self.owner]=list(ZERO);self.emit('assert_stack',value=1);self.mana('assert_mana',self.owner);self.resolve_plain()
  for r in ('source','ally'):self.basept[r]=(2,2);self.type_effects[r]='all'
  self.done();self.expire()
 def run(self):self.begin();{HUMILITY:self.humility,HUMBLE:self.humble,OMNI:self.omni,MIRROR:self.mirror,GIGA:self.giga,FROG:self.frog,JEST:self.jest,DANCE:self.dance}[self.csvid]()

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,source_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),model='real_paid_creature_base_characteristic_overrides')
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in MODES or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole normal printed characteristic override source required')
 return parameters(o,c)
def variants(s):return [m+'_'+str(p) for p in (0,1) for m in MODES[s['csvid']][p]]
def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None;v=d.get('variants')
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or not isinstance(v,list) or not v or len(v)!=len(set(v)) or set(v)-set(variants(s)):raise ValueError('Exact whole characteristic declaration required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for role in ('sources','witnesses'):
  for n,p in profiles()[role].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned '+n)
def operations(raw):yield from inherited_operations(raw)
def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);ids={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in __import__('upkeep_mandatory_payments_recipes').ZONES.items()};out=[]
 for v in selected:
  mode,p=v.rsplit('_',1);b=Board(c,name,mode,int(p),rows,oracle);b.run();out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=ids[i],player=p,zone=zones[z],**({'state':['untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines(),untested_components=GAPS[c])))
 return out

from copy import deepcopy
_ControlBoard=Board
MATRIX={
 HUMILITY:('continuous_layers','later_entry','source_leaves','modifiers','combat','changeling_types','countered','short','replay'),
 HUMBLE:('grounded','enemy_target','ability','flying_expiry','changeling_types','lost_target','countered','short','replay'),
 OMNI:('retains_flying','enemy_target','self_target','counter_layer','ability_retained','fresh_denial','tapped_denial','lost_target','offturn','replay'),
 MIRROR:('own_x2','x1','x3','real_counter','late_entry','repeat_x','source_leaves','countered','short','replay'),
 GIGA:('real_counter','self_target','asymmetric_aura','repeat_target','short_activation','offturn','lost_target','source_leaves','countered','short','replay'),
 FROG:('ability_color_type','enemy_target','real_counter','real_aura','deathtouch_loss','subtypes','changeling_types','lost_target','countered','short','replay'),
 JEST:('opposing_team','own_team','empty_team','late_entry','real_counter','deathtouch_loss','changeling_types','countered','short','replay'),
 DANCE:('flying_replacement','real_counter','real_aura','ability_loss','ground_expiry','changeling_types','lost_target','countered','short','replay')}
MODES={c:{p:tuple(v) for p in (0,1)} for c,v in MATRIX.items()};MODES[MIRROR][0]+=('human_zero',)

class PilotBoard(_ControlBoard):
 def build(self):
  p,q,c,m=self.owner,self.foe,self.csvid,self.mode;self.key=CONTROLS[c][:-2] if m in ('countered','short','replay') else m;self.colors={};self.removed=set();self.humility_active=False;k=self.key
  if m=='countered':self.add('counter','Counterspell',q,'hand')
  if k in ('lost_target','source_leaves') and c in (OMNI,GIGA,MIRROR):self.add('seal','Seal of Removal',p,'hand')
  elif k=='lost_target':self.add('answer','Boomerang',p,'hand')
  if k in ('real_aura','asymmetric_aura','modifiers'):self.add('aura','Unholy Strength',p,'hand')
  if c==HUMILITY:
   self.add('drake','Turtleshell Changeling' if k=='changeling_types' else 'Wind Drake',p,'battlefield');self.add('tim','Prodigal Sorcerer',p,'battlefield');self.add('enemy','Wirewood Guardian',q,'battlefield');self.add('worker','Arcbound Worker',p,'hand');self.add('remove','Disenchant',p,'hand')
   if k=='later_entry':self.add('later','Furnace Whelp',p,'hand')
  elif c in (HUMBLE,FROG,DANCE):
   n='Turtleshell Changeling' if k=='changeling_types' else 'Typhoid Rats' if k=='deathtouch_loss' else 'Arcbound Worker' if k=='real_counter' else 'Prodigal Sorcerer' if k in ('ability','ability_loss','ground_expiry') else 'Wirewood Guardian' if k in ('subtypes','real_aura') else 'Furnace Whelp' if c==FROG else 'Wind Drake'
   self.add('victim',n,q if k=='enemy_target' else p,'hand' if k=='real_counter' else 'battlefield');self.add('blocker','Armored Cancrix',q,'battlefield')
  elif c==JEST:
   self.target_player=p if k in ('own_team','late_entry','real_counter') else q
   if k!='empty_team':self.add('victim','Typhoid Rats' if k=='deathtouch_loss' else 'Turtleshell Changeling' if k=='changeling_types' else 'Arcbound Worker' if k=='real_counter' else 'Furnace Whelp',self.target_player,'hand' if k=='real_counter' else 'battlefield');self.add('second','Wirewood Guardian',self.target_player,'battlefield')
   self.add('guard','Armored Cancrix',1-self.target_player,'battlefield');self.add('artifact','Spellbook',self.target_player,'battlefield')
   if k=='late_entry':self.add('later','Sage of Lat-Nam',self.target_player,'hand')
  elif c==OMNI:
   self.add('victim','Arcbound Worker' if k=='counter_layer' else 'Prodigal Sorcerer' if k=='ability_retained' else 'Wind Drake',q if k=='enemy_target' else p,'hand' if k=='counter_layer' else 'battlefield');self.add('blocker','Armored Cancrix',q,'battlefield')
  elif c==GIGA:
   self.add('worker','Arcbound Worker',p,'hand');self.add('enemy','Armored Cancrix',q,'battlefield')
  elif c==MIRROR:
   self.add('ally','Arcbound Worker' if k=='real_counter' else 'Wirewood Guardian',p,'hand' if k=='real_counter' else 'battlefield');self.add('enemy','Armored Cancrix',q,'battlefield');self.add('artifact','Spellbook',p,'battlefield')
   if k=='late_entry':self.add('later','Sage of Lat-Nam',p,'hand')
  self.deck(p,['Forest','Island','Mountain','Plains']);self.deck(q,['Mountain','Plains','Forest','Island'])
 def enter_paid(self,r):
  self.actual_cast(r);self.enter(r)
  if self.objects[r]['name']=='Arcbound Worker':self.plus[r]=1
  self.done()
 def prepare_seal(self):
  if 'seal' in self.objects:self.enter_paid('seal')
 def aura(self,r):self.actual_cast('aura',r);self.enter('aura');self.permanent_buffs[r]=(2,1);self.done()
 def pending(self,target=None,player=None):
  self.fund(self.owner,self.cost('source'))
  if target:self.emit('choose_target',ref=target,player=self.owner)
  if player is not None:self.emit('choose_player',player=self.owner,value=player)
  self.emit('cast',ref='source',value=1);self.move('source','stack');self.wallet[self.owner]=list(ZERO);self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',self.owner)
 def short_source(self):
  fee=self.cost('source');fee[next(i for i in range(1,6) if fee[i])]-=1;self.fund(self.owner,fee);self.emit('cast',ref='source',value=0);self.mana('assert_mana',self.owner,fee);self.fund(self.owner,ZERO);self.done()
 def permanent_source(self):
  if self.mode=='short':self.short_source();return False
  self.pending()
  if self.mode=='countered':self.counter();return False
  self.resolve_plain();self.enter('source');self.done();return True
 def seal_bounce(self,r):
  self.emit('choose_target',ref=r,player=self.owner);self.emit('activate',ref='seal',value=1);self.move('seal','graveyard');self.emit('assert_stack',value=2);self.mana('assert_mana',self.owner);self.resolve_plain();self.move(r,'hand');self.plus.pop(r,None);self.buffs.pop(r,None);self.basept.pop(r,None)
 def spell_bounce(self,r):
  self.fund(self.owner,self.cost('answer'));self.emit('choose_target',ref=r,player=self.owner);self.emit('cast_response',ref='answer',value=1);self.wallet[self.owner]=list(ZERO);self.emit('assert_stack',value=2);self.emit('resolve_response');self.emit('refresh');self.move('answer','graveyard');self.move(r,'hand');self.move('source','graveyard');self.plus.pop(r,None)
 def cast_effect(self,targets,*,player=None):
  if self.mode=='short':self.short_source();return False
  self.pending(target=targets[0] if targets else None,player=player)
  if self.mode=='countered':self.counter();return False
  if self.key=='lost_target':self.spell_bounce(targets[0]);self.done();return False
  self.resolve_plain();self.move('source','graveyard');return True
 def apply_replace(self,r,power,toughness,*,types=None,color=None,remove=False):
  self.basept[r]=(power,toughness)
  if types is not None:self.type_effects[r]=set(types)
  if color is not None:self.colors[r]=color
  if remove:self.removed.add(r)
 def general_combat(self,attacker,blocker,legal,*,dead=(),marked=None,loss=0):
  self.emit('begin_attackers');self.emit('attack',ref=attacker,value=1);self.tapped[attacker]=1;self.emit('finish_attackers');self.resolve_plain();self.emit('begin_blockers');self.emit('block',ref=blocker,other=attacker,value=int(legal));self.emit('advance_combat');self.emit('combat_damage');self.resolve_plain();self.emit('end_combat')
  for r in dead:self.die(r)
  self.damage.update(marked or {});self.life[1-self.objects[attacker]['player']]-=loss;self.done()
 def humility_matrix(self):
  k=self.key;self.enter_paid('worker');self.ready(self.owner)
  if self.mode=='short':self.short_source();return
  self.pending()
  if self.mode=='countered':self.counter();return
  self.resolve_plain();self.enter('source');self.humility_active=True;self.ability_query('tim',0);self.done()
  if k=='later_entry':self.enter_paid('later');self.ability_query('later',0,[0,0,0,0,1,0]);self.done()
  if k=='modifiers':self.aura('drake')
  if k=='combat':self.general_combat('drake','enemy',True,dead=('drake','enemy'))
  if k in ('source_leaves','changeling_types','modifiers','later_entry'):
   self.actual_cast('remove','source');self.move('source','graveyard');self.humility_active=False;self.done();self.ability_query('tim',1);self.done()
 def replace_matrix(self):
  c,k=self.csvid,self.key
  if k=='real_counter':self.enter_paid('victim')
  if k=='real_aura':self.aura('victim')
  if k in ('grounded','flying_expiry','deathtouch_loss','ground_expiry'):self.ready(self.owner)
  self.done()
  if not self.cast_effect(['victim']):return
  if c==HUMBLE:self.apply_replace('victim',0,1,remove=True)
  elif c==FROG:self.apply_replace('victim',1,1,types={'Frog'},color=4,remove=True)
  else:self.apply_replace('victim',4,4,types={'Dragon','Illusion'},color=4,remove=True)
  self.done()
  if k in ('ability','ability_loss'):self.ability_query('victim',0);self.done()
  if k=='grounded':self.general_combat('victim','blocker',True,dead=('victim',),marked={'blocker':0});return
  if k=='deathtouch_loss':self.general_combat('victim','blocker',True,dead=('victim',),marked={'blocker':1});return
  self.expire()
  if k=='flying_expiry':self.ready(self.owner);self.general_combat('victim','blocker',False,loss=2)
  if k=='ground_expiry':self.ready(self.owner);self.general_combat('victim','blocker',True,dead=('victim',),marked={'blocker':1})
 def jest_matrix(self):
  k=self.key
  if k=='real_counter':self.enter_paid('victim')
  if k=='deathtouch_loss':self.ready(self.target_player)
  self.done()
  if not self.cast_effect([],player=self.target_player):return
  targets=[r for r,o in self.objects.items() if self.alive(r) and self.creature(r) and o['player']==self.target_player]
  for r in targets:self.apply_replace(r,1,1,types={'Frog'},color=4,remove=True)
  self.done()
  if k=='late_entry':self.enter_paid('later');self.done()
  if k=='deathtouch_loss':self.general_combat('victim','guard',True,dead=('victim',),marked={'guard':1})
  self.expire()
 def omni_matrix(self):
  k=self.key
  if k=='counter_layer':self.enter_paid('victim')
  if not self.permanent_source():return
  self.prepare_seal()
  if k=='fresh_denial':self.emit('require_can_activate',ref='source',value=0);self.done();return
  self.ready(self.owner)
  if k=='offturn':self.ready(self.foe)
  r='source' if k=='self_target' else 'victim';self.fund(self.owner,ZERO);self.emit('choose_target',ref=r,player=self.owner);self.emit('activate',ref='source',value=1);self.tapped['source']=1;self.emit('assert_stack',value=1)
  if k=='lost_target':self.seal_bounce(r);self.done();return
  self.resolve_plain();self.apply_replace(r,3,3,types={'Frog'});self.done()
  if k=='ability_retained':self.ability_query(r,1);self.done()
  if k=='tapped_denial':self.emit('require_can_activate',ref='source',value=0);self.done()
  self.expire()
 def giga_matrix(self):
  k=self.key;self.enter_paid('worker')
  if not self.permanent_source():return
  self.prepare_seal()
  if k=='offturn':self.ready(self.foe)
  if k=='asymmetric_aura':self.aura('worker')
  if k=='short_activation':self.fund(self.owner,ZERO);self.emit('require_can_activate',ref='source',value=0);self.emit('activate',ref='source',value=0);self.done();return
  target='source' if k=='self_target' else 'worker'
  for _ in range(2 if k=='repeat_target' else 1):
   self.fund(self.owner,[1,0,0,0,0,0]);self.emit('choose_target',ref=target,player=self.owner);self.emit('activate',ref='source',value=1);self.wallet[self.owner]=list(ZERO);self.emit('assert_stack',value=1);self.mana('assert_mana',self.owner)
   if k in ('lost_target','source_leaves'):
    self.seal_bounce('source' if k=='source_leaves' else target)
    if k=='lost_target':self.done();return
   else:self.resolve_plain()
   if self.alive(target):self.apply_replace(target,7,7)
   self.done()
  self.expire()
 def mirror_matrix(self):
  k=self.key
  if k=='real_counter':self.enter_paid('ally')
  if not self.permanent_source():return
  self.prepare_seal()
  for x in (1,3) if k=='repeat_x' else (0 if k=='human_zero' else 1 if k=='x1' else 3 if k=='x3' else 2,):
   self.fund(self.owner,[x,0,0,0,0,0]);self.emit('choose_x',player=self.owner,value=x);self.emit('activate',ref='source',value=1);self.wallet[self.owner]=list(ZERO);self.emit('assert_stack',value=1);self.mana('assert_mana',self.owner)
   if k=='source_leaves':self.seal_bounce('source')
   else:self.resolve_plain()
   for r,o in self.objects.items():
    if self.alive(r) and self.creature(r) and o['player']==self.owner:self.basept[r]=(x,x);self.type_effects[r]='all'
   if x==0:
    for r in ('source','ally'):
     if self.alive(r) and self.stats(r)[1]<=0:self.die(r)
   self.done()
  if k=='late_entry':self.enter_paid('later');self.done()
  self.expire()
 def run(self):
  self.begin();method=self.humility_matrix if self.csvid==HUMILITY else self.replace_matrix if self.csvid in (HUMBLE,FROG,DANCE) else self.jest_matrix if self.csvid==JEST else self.omni_matrix if self.csvid==OMNI else self.giga_matrix if self.csvid==GIGA else self.mirror_matrix
  if self.mode=='replay':
   cut=len(self.steps);method();tail=deepcopy(self.steps[cut:]);blank=('','','',0,0,0,0,0);self.steps[cut:]=[('capture',*blank),*tail,('record_state',*blank),('ai_roundtrip',*blank),('restore',*blank),*deepcopy(tail),('assert_recorded_state',*blank)]
  else:method()

def Board(c,name,mode,owner,*args,**kwargs):return (_ControlBoard if mode==CONTROLS[c][:-2] else PilotBoard)(c,name,mode,owner,*args,**kwargs)

_PilotBoardFactory=Board
PILOT_IDS=tuple(MODES)
OVINIZE,SERENDIB,GODHEAD,BIOMASS,TUSKS=8818,8844,9551,12892,15603
FOLLOWER_CONTROLS={OVINIZE:'grounded_0',SERENDIB:'retains_flying_0',GODHEAD:'other_layers_0',BIOMASS:'own_x2_0',TUSKS:'ability_color_type_0'}
FOLLOWER_MODES={c:{0:(v[:-2],),1:()} for c,v in FOLLOWER_CONTROLS.items()};MODES.update(FOLLOWER_MODES)
for c in FOLLOWER_MODES:GAPS[c]=list(GAPS[HUMBLE][:5])
GAPS[OVINIZE]+=['Actual printed1U peer of Humble: base0/1 and ability removal without subtype/color replacement. Real ground blocking, independent physical damage and later cleanup, not a raw generic target probe.']
GAPS[SERENDIB]+=['Actual printed1UU Serendib delegates Sorceress Queen native callback. No alias1BB normalization: actual own-main Source cast and mature tap cost precede selected OTHER creature0/2. Target retains printed color/subtypes/abilities; source-self negative remains a target-offer capability boundary, never forced illegal selection.']
GAPS[GODHEAD]+=['All five actual hybridWU pips may be paid withU5. That unique payable vector requires no hybrid-choice dialog; Source stays printed4/4 Flying while OTHER creatures become base1/1. Actual paid Worker plus1 stays additional. Paid Murder removes real Source and restores other creatures; Source has no protection from black.']
GAPS[BIOMASS]+=['Actual carddata cc[1]=0, so the core does not request X; native callback first hybrid_casting pays two realGU pips, then charge_mana(C,-1) takes one explicit numeric-X intent. UniqueU2 vector needs no hybrid dialog. Correct printedX+twohybrid fee, actual pools and Source infoSlot/effects are independent; no inferred extra-X charge or repeated hints.']
GAPS[TUSKS]+=['ActualU changes selected creature to greenElephant base3/3 and removes abilities, independently of color/type/basePT modifiers. Real funded Furnace WhelpR ability before/after expiry contrasts its unavailability during the printed effect; arbitrary all-abilities enumeration remains unobserved.']

class FollowerBoard(PilotBoard):
 def build(self):
  p,q,c=self.owner,self.foe,self.csvid;self.colors={};self.removed=set();self.humility_active=False;self.godhead_active=False
  if c==OVINIZE:self.add('victim','Wind Drake',p,'battlefield');self.add('blocker','Armored Cancrix',q,'battlefield')
  elif c==SERENDIB:self.add('victim','Wind Drake',p,'battlefield');self.add('blocker','Armored Cancrix',q,'battlefield')
  elif c==GODHEAD:
   self.add('ally','Wirewood Guardian',p,'battlefield');self.add('blocker','Armored Cancrix',q,'battlefield');self.add('worker','Arcbound Worker',p,'hand');self.add('remove','Murder',p,'hand')
  elif c==BIOMASS:
   self.add('ally','Wirewood Guardian',p,'battlefield');self.add('enemy','Armored Cancrix',q,'battlefield');self.add('artifact','Spellbook',p,'battlefield');self.add('worker','Arcbound Worker',p,'hand')
  elif c==TUSKS:self.add('victim','Furnace Whelp',p,'battlefield')
  self.deck(p,['Forest','Island','Mountain','Plains']);self.deck(q,['Mountain','Plains','Forest','Island'])
 def cost(self,r):
  if r=='source' and self.csvid==GODHEAD:return [0,0,5,0,0,0]
  if r=='source' and self.csvid==BIOMASS:return [2,0,2,0,0,0]
  return super().cost(r)
 def stats(self,r):
  if self.godhead_active and r!='source' and self.alive(r) and self.creature(r):
   x,y=self.buffs.get(r,(0,0));u,v=self.permanent_buffs.get(r,(0,0));n=self.plus.get(r,0);return 1+x+u+n,1+y+v+n
  return super().stats(r)
 def serendib(self):
  self.permanent();self.ready(self.owner);self.activate_source(ZERO,target='victim');self.tapped['source']=1;self.basept['victim']=(0,2);self.done();self.combat('victim',0,ground_block=False);self.expire()
 def godhead(self):
  self.enter_paid('worker');self.actual_cast('source');self.enter('source');self.godhead_active=True;self.done();self.ready(self.owner);self.combat('source',4,ground_block=False);self.actual_cast('remove','source');self.move('source','graveyard');self.godhead_active=False;self.done()
 def biomass(self):
  self.enter_paid('worker');self.done();self.fund(self.owner,self.cost('source'));self.emit('choose_x',player=self.owner,value=2);self.emit('cast',ref='source',value=1);self.move('source','stack');self.wallet[self.owner]=list(ZERO);self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',self.owner);self.resolve_plain();self.move('source','graveyard')
  for r in ('ally','worker'):self.basept[r]=(2,2)
  self.done();self.expire()
 def tusks(self):
  self.ready(self.owner);self.ability_query('victim',1,[0,0,0,0,1,0]);self.done();self.target_spell('victim');self.basept['victim']=(3,3);self.type_effects['victim']={'Elephant'};self.colors['victim']=8;self.removed.add('victim');self.ability_query('victim',0,[0,0,0,0,1,0]);self.done();self.expire();self.ability_query('victim',1,[0,0,0,0,1,0]);self.done()
 def run(self):
  self.begin();(_ControlBoard.humble if self.csvid==OVINIZE else FollowerBoard.serendib if self.csvid==SERENDIB else FollowerBoard.godhead if self.csvid==GODHEAD else FollowerBoard.biomass if self.csvid==BIOMASS else FollowerBoard.tusks)(self)

def Board(c,*args,**kwargs):return (FollowerBoard if c in FOLLOWER_MODES else _PilotBoardFactory)(c,*args,**kwargs)

_FollowerControlBoard=FollowerBoard
FOLLOWER_MATRIX={
 OVINIZE:('grounded','enemy_target','ability','flying_expiry','changeling_types','lost_target','countered','short','replay'),
 SERENDIB:('retains_flying','enemy_target','counter_layer','asymmetric_aura','no_other_creature','fresh_denial','tapped_denial','lost_target','offturn','countered','short','replay'),
 GODHEAD:('other_layers','white_payment','mixed_payment','later_entry','real_aura','abilities_retained','flying_retained','countered','short','wrong_color','replay'),
 BIOMASS:('own_x2','green_payment','mixed_payment','x3','late_entry','real_aura','countered','short','replay'),
 TUSKS:('ability_color_type','enemy_target','real_counter','real_aura','deathtouch_loss','changeling_types','lost_target','countered','short','replay')}
FOLLOWER_MODES={c:{p:tuple(v) for p in (0,1)} for c,v in FOLLOWER_MATRIX.items()};FOLLOWER_MODES[GODHEAD][0]+=('multiple_vectors',);FOLLOWER_MODES[BIOMASS][0]+=('human_zero','multiple_vectors');MODES.update(FOLLOWER_MODES)

class FullFollowerBoard(_FollowerControlBoard):
 def build(self):
  c,p,q,m=self.csvid,self.owner,self.foe,self.mode;self.key=FOLLOWER_CONTROLS[c][:-2] if m in ('countered','short','replay') else m;k=self.key;self.colors={};self.removed=set();self.humility_active=False;self.godhead_active=False;self.x=0 if k=='human_zero' else 3 if k=='x3' else 2
  if m=='countered':self.add('counter','Counterspell',q,'hand')
  if k in ('real_aura','asymmetric_aura'):self.add('aura','Unholy Strength',p,'hand')
  if k=='lost_target':self.add('seal' if c==SERENDIB else 'answer','Seal of Removal' if c==SERENDIB else 'Boomerang',p,'hand')
  if c in (OVINIZE,TUSKS):
   n='Turtleshell Changeling' if k=='changeling_types' else 'Arcbound Worker' if k=='real_counter' else 'Typhoid Rats' if k=='deathtouch_loss' else 'Prodigal Sorcerer' if k=='ability' else 'Wirewood Guardian' if k=='real_aura' else 'Wind Drake' if c==OVINIZE else 'Furnace Whelp';self.add('victim',n,q if k=='enemy_target' else p,'hand' if k=='real_counter' else 'battlefield');self.add('blocker','Armored Cancrix',q,'battlefield')
  elif c==SERENDIB:
   if k!='no_other_creature':self.add('victim','Arcbound Worker' if k=='counter_layer' else 'Wind Drake',q if k=='enemy_target' else p,'hand' if k=='counter_layer' else 'battlefield');self.add('blocker','Armored Cancrix',q,'battlefield')
  elif c==GODHEAD:
   self.add('ally','Wind Drake' if k=='flying_retained' else 'Wirewood Guardian',p,'battlefield');self.add('blocker','Armored Cancrix',q,'battlefield');self.add('worker','Arcbound Worker',p,'hand');self.add('remove','Murder',p,'hand')
   if k=='later_entry':self.add('later','Sage of Lat-Nam',p,'hand')
   if k=='abilities_retained':self.add('tim','Prodigal Sorcerer',p,'battlefield')
  elif c==BIOMASS:
   self.add('ally','Wirewood Guardian',p,'battlefield');self.add('enemy','Armored Cancrix',q,'battlefield');self.add('artifact','Spellbook',p,'battlefield');self.add('worker','Arcbound Worker',p,'hand')
   if k=='late_entry':self.add('later','Sage of Lat-Nam',p,'hand')
  self.deck(p,['Forest','Island','Mountain','Plains']);self.deck(q,['Mountain','Plains','Forest','Island'])
 def cost(self,r):
  if r=='source' and self.csvid==GODHEAD:return [0,0,0,0,0,5] if self.key=='white_payment' else [0,0,3,0,0,2] if self.key in ('mixed_payment','multiple_vectors') else [0,0,5,0,0,0]
  if r=='source' and self.csvid==BIOMASS:return [self.x,0,0,2,0,0] if self.key=='green_payment' else [self.x,0,1,1,0,0] if self.key in ('mixed_payment','multiple_vectors') else [self.x,0,2,0,0,0]
  return super().cost(r)
 def replace_follower(self):
  c,k=self.csvid,self.key
  if k=='real_counter':self.enter_paid('victim')
  if k=='real_aura':self.aura('victim')
  if k in ('grounded','flying_expiry','deathtouch_loss'):self.ready(self.owner)
  self.done()
  if not self.cast_effect(['victim']):return
  self.apply_replace('victim',0 if c==OVINIZE else 3,1 if c==OVINIZE else 3,types=None if c==OVINIZE else {'Elephant'},color=None if c==OVINIZE else 8,remove=True);self.done()
  if k=='ability':self.ability_query('victim',0);self.done()
  if k=='grounded':self.general_combat('victim','blocker',True,dead=('victim',),marked={'blocker':0});return
  if k=='deathtouch_loss':self.general_combat('victim','blocker',True,marked={'victim':2,'blocker':3})
  self.expire()
  if k=='flying_expiry':self.ready(self.owner);self.general_combat('victim','blocker',False,loss=2)
 def serendib_matrix(self):
  k=self.key
  if k=='counter_layer':self.enter_paid('victim')
  if not self.permanent_source():return
  self.prepare_seal()
  if k=='fresh_denial':self.emit('require_can_activate',ref='source',value=0);self.done();return
  self.ready(self.owner)
  if k=='no_other_creature':self.observe('source','sick',0);self.emit('require_can_activate',ref='source',value=0);self.done();return
  if k=='offturn':self.ready(self.foe)
  if k=='asymmetric_aura':self.aura('victim')
  self.fund(self.owner,ZERO);self.emit('choose_target',ref='victim',player=self.owner);self.emit('activate',ref='source',value=1);self.tapped['source']=1;self.emit('assert_stack',value=1)
  if k=='lost_target':self.seal_bounce('victim');self.done();return
  self.resolve_plain();self.basept['victim']=(0,2);self.done()
  if k=='tapped_denial':self.emit('require_can_activate',ref='source',value=0);self.done()
  self.expire()
 def hybrid_cast(self):
  c,k=self.csvid,self.key;fee=self.cost('source')
  if self.mode=='short' or k=='wrong_color':
   pool=[0,0,4,0,0,0] if c==GODHEAD and k!='wrong_color' else [0,0,0,5,0,0] if c==GODHEAD else [self.x,0,1,0,0,0];self.fund(self.owner,pool);self.emit('cast',ref='source',value=0);self.mana('assert_mana',self.owner,pool);self.fund(self.owner,ZERO);self.done();return False
  pool=[0,0,5,0,0,5] if c==GODHEAD and k=='multiple_vectors' else [self.x,0,2,2,0,0] if c==BIOMASS and k=='multiple_vectors' else list(fee);self.fund(self.owner,pool)
  if k=='multiple_vectors':
   # The native hybrid helper menu precedes the manual-X callback charge.
   hybridfee=list(fee);hybridfee[0]=0;self.emit('choose_payment',player=self.owner,value=sum(n<<(4*i) for i,n in enumerate(hybridfee)))
  if c==BIOMASS:self.emit('choose_x',player=self.owner,value=self.x)
  self.emit('cast',ref='source',value=1);self.move('source','stack');self.wallet[self.owner]=[a-b for a,b in zip(pool,fee)];self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',self.owner,self.wallet[self.owner])
  if self.mode=='countered':self.counter();return False
  self.resolve_plain()
  if c==BIOMASS:self.move('source','graveyard')
  else:self.enter('source');self.godhead_active=True
  return True
 def clear_observed_surplus(self):
  if any(self.wallet[self.owner]):self.fund(self.owner,ZERO)
 def godhead_matrix(self):
  k=self.key;self.enter_paid('worker')
  if not self.hybrid_cast():return
  self.done();self.clear_observed_surplus()
  if k=='later_entry':self.enter_paid('later')
  if k=='real_aura':self.aura('worker')
  if k=='abilities_retained':self.ability_query('tim',1);self.done()
  if k=='flying_retained':self.ready(self.owner);self.general_combat('ally','blocker',False,loss=1)
  self.actual_cast('remove','source');self.move('source','graveyard');self.godhead_active=False;self.done()
 def biomass_matrix(self):
  k=self.key;self.enter_paid('worker')
  if k=='real_aura':self.aura('worker')
  self.done()
  if not self.hybrid_cast():return
  for r,o in self.objects.items():
   if self.alive(r) and self.creature(r) and o['player']==self.owner:self.basept[r]=(self.x,self.x)
  if self.x==0:
   for r,o in self.objects.items():
    if self.alive(r) and self.creature(r) and self.stats(r)[1]<=0:self.die(r)
  self.done();self.clear_observed_surplus()
  if k=='late_entry':self.enter_paid('later');self.done()
  self.expire()
 def run(self):
  self.begin();method=self.replace_follower if self.csvid in (OVINIZE,TUSKS) else self.serendib_matrix if self.csvid==SERENDIB else self.godhead_matrix if self.csvid==GODHEAD else self.biomass_matrix
  if self.mode=='replay':
   cut=len(self.steps);method();tail=deepcopy(self.steps[cut:]);blank=('','','',0,0,0,0,0);self.steps[cut:]=[('capture',*blank),*tail,('record_state',*blank),('ai_roundtrip',*blank),('restore',*blank),*deepcopy(tail),('assert_recorded_state',*blank)]
  else:method()

def Board(c,name,mode,owner,*args,**kwargs):
 if c in FOLLOWER_MODES:return (_FollowerControlBoard if mode==FOLLOWER_CONTROLS[c][:-2] else FullFollowerBoard)(c,name,mode,owner,*args,**kwargs)
 return _PilotBoardFactory(c,name,mode,owner,*args,**kwargs)

_AcceptedOperations=operations
def operations(raw):
 for x in raw:
  if x[0]=='choose_payment':yield step('choose_payment',player=x[4],value=x[5])
  else:yield from _AcceptedOperations([x])
