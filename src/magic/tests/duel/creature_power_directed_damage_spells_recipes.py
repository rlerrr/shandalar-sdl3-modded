"""Paid directed noncombat damage attributed to a real controlled creature."""
from functools import lru_cache
from pathlib import Path
import json
from death_counter_trigger_recipes import exact
from changeling_type_layer_riders_recipes import _ControlBoard as PaidBoard
from revealed_library_permanent_entry_recipes import _PilotBoard as ReceiptBoard
from modal_selected_effect_sets_recipes import operations
from upkeep_mandatory_payments_recipes import ZERO,ZONES
FAMILY='creature_power_directed_damage_spells';PREFIX='CreaturePowerDirectedDamageSpellsRecipe';SEED=9022
PROFILE=Path(__file__).parent/'data'/f'{FAMILY}_wave9_profiles.json'
FIRE,HAMMER,WING,TAIL,WAY,IGNITION=10071,13702,11411,15049,16457,15095
CONTROLS={FIRE:'creature_survivor_0',HAMMER:'distinct_survivor_0',WING:'flying_survivor_0',TAIL:'enemy_survivor_0',WAY:'vigilance_damage_0',IGNITION:'other_group_0'}
MODES={c:{0:(v[:-2],),1:()} for c,v in CONTROLS.items()}
GAPS={c:[
 'Early real positive controls only, not a complete pilot certificate. Whole pinned Oracle and actual selected creature damage source/power are independent of native output. Complete mirrored/negative/countered/payment/target-response/replay matrix follows actual calibration; the exact Sorcery alias follower remains held.',
 'Real primary spell is paid at a legal actual own-main boundary; the selected physically live creature deals one-way noncombat damage, with no reciprocal damage. No power/counter/life setter, fabricated damage packet or generic target-legality probe.',
 'Actual target sequence is controlled creature first, then real legal recipient when the spell targets one. No invented target slots for untargeted group recipients. Strict consumption stays mandatory; no unused-input, AI strategy or preliminary callback policy becomes a rules Known.',
 'Immediate post-resolution printed damage expectations are retained. No preemptive Shock carrier or fake settlement. Any actual pending boundary needs separate source/capture qualification before classification; a Damage901 object alone is not evidence damage was dealt.',
 'Current controls use human0. Full scope must qualify other actor inputs, allowed source/destination controllers, current-power changes, creature-source lifelink/deathtouch/protection attribution and real late target illegality. Unsupported hidden/offturn-Sorcery/terminal/generic-selector intentions remain explicit holds.'
 ] for c in MODES}
GAPS[WAY]+=['Actual mature creature receives the printed grants, deals noncombat damage and makes a real untapped unblocked Vigilance attack. This early control does not prove Trample through blocking or its expiry; those full-matrix obligations remain printed/correct, never inferred from an unblocked attack or raw stored keyword.']
GAPS[WING]+=['Actual Air Elemental is a printed4/4 Flying survivor. No ground-recipient intent is forced; raw CAN_CAST currently checking only the first source is not treated as proof a legal second target exists.']
GAPS[HAMMER]+=['Both selected creatures are physically distinct. Native AI preliminary second-target opponent preference is strategy; own-recipient legality is a later actual human positive, not a raw AI availability baseline.']
GAPS[IGNITION]+=['Only the controlled damage-source creature is selected. Own other creature, enemy creature and opponent are hit, selected source/caster life/noncreature artifact are excluded. Avoid lethal player totals/terminal observer sentinels in initial calibration.']

class Board(PaidBoard):
 def build(self):
  p,q=self.owner,self.foe
  self.add('dealer','Armored Cancrix' if self.csvid==IGNITION else 'Grizzly Bears',p,'battlefield')
  self.add('victim','Siege Mastodon' if self.csvid==IGNITION else 'Air Elemental' if self.csvid==WING else 'Armored Cancrix',q,'battlefield')
  if self.csvid==IGNITION:self.add('friendly','Hill Giant',p,'battlefield');self.add('artifact','Spellbook',p,'battlefield')
  self.deck(p,['Forest','Island','Mountain','Plains']);self.deck(q,['Mountain','Plains','Forest','Island'])
 def done(self):ReceiptBoard.done(self)
 def cast_effect(self):
  self.fund(self.owner,self.cost('source'));self.emit('choose_target',ref='dealer',player=self.owner)
  if self.csvid!=IGNITION:self.emit('choose_target',ref='victim',player=self.owner)
  self.emit('cast',ref='source',value=1);self.move('source','stack');self.wallet[self.owner]=list(ZERO);self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',self.owner);self.resolve_plain();self.move('source','graveyard')
 def run(self):
  self.begin()
  if self.csvid==WAY:self.ready(self.owner)
  self.damage['dealer']=0;self.done();self.cast_effect();power=self.stats('dealer')[0];self.damage['victim']=power
  if self.csvid==IGNITION:self.damage['friendly']=power;self.life[self.foe]-=power
  self.done()
  if self.csvid==WAY:
   self.emit('begin_attackers');self.emit('attack',ref='dealer',value=1);self.tapped['dealer']=0;self.observe('dealer','tapped',0);self.emit('finish_attackers');self.resolve_plain();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.resolve_plain();self.emit('end_combat');self.life[self.foe]-=power;self.done()

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,source_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),model='real_paid_controlled_creature_power_directed_noncombat_damage')
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in MODES or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole normal creature-directed damage spell required')
 return parameters(o,c)
def variants(s):return [m+'_'+str(p) for p in (0,1) for m in MODES[s['csvid']][p]]
def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None;v=d.get('variants')
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or not isinstance(v,list) or not v or len(v)!=len(set(v)) or set(v)-set(variants(s)):raise ValueError('Exact whole creature-directed damage declaration required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for role in ('sources','witnesses'):
  for n,p in profiles()[role].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned '+n)
def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);ids={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  mode,p=v.rsplit('_',1);b=Board(c,name,mode,int(p),rows,oracle);b.run();out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=ids[i],player=p,zone=zones[z],**({'state':['untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines(),untested_components=GAPS[c])))
 return out

from copy import deepcopy
_ControlBoard=Board
MATRIX={
 FIRE:('creature_survivor','player','planeswalker','self_recipient','own_recipient','power_response','source_bounced','victim_bounced','own_hexproof','lifelink','deathtouch','protection_from_dealer','zero_power','no_owned','offturn_response','countered','short','replay'),
 HAMMER:('distinct_survivor','own_recipient','no_second','no_owned','power_response','source_bounced','victim_bounced','lifelink','deathtouch','protection_from_dealer','countered','short','replay'),
 WING:('flying_survivor','own_flying','self_recipient','loses_flying','power_response','source_bounced','victim_bounced','recipient_hexproof','lifelink','deathtouch','protection_from_dealer','no_owned','countered','short','replay'),
 TAIL:('enemy_survivor','no_enemy','no_owned','power_response','source_bounced','victim_bounced','lifelink','deathtouch','protection_from_dealer','offturn_response','countered','short','replay'),
 WAY:('vigilance_damage','trample_block','expiry','victim_bounced','source_bounced','power_response','lifelink','deathtouch','protection_from_dealer','no_enemy','no_owned','countered','short','replay'),
 IGNITION:('other_group','solo','zero_power','power_response','source_bounced','untargeted_hexproof','untargeted_protection_red','protection_from_dealer','lifelink','deathtouch','no_owned','countered','short','replay')}
MODES={c:{p:tuple(v) for p in (0,1)} for c,v in MATRIX.items()};MODES[HAMMER][0]+=('own_only',)

class PilotBoard(_ControlBoard):
 def build(self):
  p,q,c,m=self.owner,self.foe,self.csvid,self.mode;self.key=CONTROLS[c][:-2] if m in ('countered','short','replay') else m;k=self.key;self.loyalty={};self.nature_granted=False
  dealer='Ornithopter' if k=='zero_power' else 'Child of Night' if k=='lifelink' else 'Typhoid Rats' if k=='deathtouch' else 'Hill Giant' if k=='protection_from_dealer' and c in (WING,WAY) else 'Grizzly Bears' if k=='protection_from_dealer' else 'Air Elemental' if k=='self_recipient' and c==WING else 'Armored Cancrix' if c==IGNITION else 'Grizzly Bears'
  self.add('dealer',dealer,q if k=='no_owned' else p,'battlefield')
  if k not in ('player','self_recipient','no_second','solo'):
   victim='Jace Beleren' if k=='planeswalker' else 'Spectral Lynx' if k=='protection_from_dealer' and c not in (WING,WAY) else 'Voice of Law' if k=='protection_from_dealer' else 'Gladecover Scout' if k=='untargeted_hexproof' else 'Silver Knight' if k=='untargeted_protection_red' else 'Siege Mastodon' if c==IGNITION else 'Air Elemental' if c==WING else 'Armored Cancrix'
   self.add('victim',victim,p if k in ('own_recipient','own_flying','own_only','no_enemy') else q,'hand' if k=='planeswalker' else 'battlefield')
  if k=='own_recipient' and c==HAMMER:self.add('enemy_guard','Siege Mastodon',q,'battlefield')
  if k in ('no_owned','no_second','own_only'):self.add('artifact','Spellbook',p,'battlefield')
  if c==IGNITION and k not in ('no_owned','solo'):self.add('friendly','Hill Giant',p,'battlefield');self.add('artifact','Spellbook',p,'battlefield')
  if c==WAY and k in ('trample_block','expiry'):self.add('blocker','Darksteel Myr',q,'battlefield')
  if k in ('power_response','own_hexproof','recipient_hexproof','source_bounced','victim_bounced','loses_flying'):
   name='Giant Growth' if k=='power_response' else "Ranger's Guile" if k in ('own_hexproof','recipient_hexproof') else 'Humble' if k=='loses_flying' else 'Boomerang';self.add('answer',name,q if k=='recipient_hexproof' else p,'hand')
  if k=='offturn_response':self.add('parent','Spellbook',q,'hand')
  if m=='countered':self.add('counter','Counterspell',q,'hand')
  self.deck(p,['Forest','Island','Mountain','Plains']);self.deck(q,['Mountain','Plains','Forest','Island'])
 def done(self):
  super().done()
  for r,n in self.loyalty.items():
   if self.alive(r):self.emit('assert_counter',ref=r,prop='loyalty',value=n)
 def advance(self):super().advance();self.basept.clear();self.nature_granted=False
 def has(self,r,trait):return trait in self.oracle[self.objects[r]['name']].get('keywords',[])
 def protected(self,r):
  colors={'B':'black','U':'blue','G':'green','R':'red','W':'white'};text=self.oracle[self.objects[r]['name']]['oracle_text'].lower();return any('protection from '+colors[x] in text for x in self.oracle[self.objects['dealer']['name']]['colors'])
 def pending_spell(self,response=False):
  self.fund(self.owner,self.cost('source'));self.emit('choose_target',ref='dealer',player=self.owner)
  if self.csvid!=IGNITION:
   if self.key=='player':self.emit('choose_player',player=self.owner,value=self.foe)
   else:self.emit('choose_target',ref='dealer' if self.key=='self_recipient' else 'victim',player=self.owner)
  self.emit('cast_response' if response else 'cast',ref='source',value=1);self.move('source','stack');self.wallet[self.owner]=list(ZERO);self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=2 if response else 1);self.mana('assert_mana',self.owner)
 def resolve_parent(self):
  self.emit('resolve_response');self.emit('refresh');self.move('source','graveyard');self.enter('parent')
 def response(self):
  k=self.key;r='dealer' if k in ('power_response','own_hexproof','source_bounced') else 'victim';p=self.objects['answer']['player'];self.fund(p,self.cost('answer'));self.emit('choose_target',ref=r,player=p);self.emit('cast_response',ref='answer',value=1);self.wallet[p]=list(ZERO);self.emit('assert_stack',value=2);self.emit('resolve_response');self.emit('refresh');self.move('answer','graveyard');self.move('source','graveyard')
  if k=='power_response':self.buffs[r]=(3,3)
  elif k in ('own_hexproof','recipient_hexproof'):self.buffs[r]=(1,1)
  elif k=='loses_flying':self.basept[r]=(0,1)
  else:self.move(r,'hand');self.damage.pop(r,None)
 def apply_damage(self,r,amount):
  amount=max(0,amount)
  if self.protected(r):amount=0
  if r in self.loyalty:
   self.loyalty[r]-=amount
   if self.loyalty[r]<=0:self.die(r)
  else:
   self.damage[r]=self.damage.get(r,0)+amount
   if amount>0 and (self.damage[r]>=self.stats(r)[1] or self.has('dealer','Deathtouch')) and not self.has(r,'Indestructible'):self.die(r)
  if self.has('dealer','Lifelink'):self.life[self.owner]+=amount
 def account_effect(self):
  c,k=self.csvid,self.key
  if not self.alive('dealer') or self.objects['dealer']['player']!=self.owner:return
  if c==WAY:self.nature_granted=True
  amount=max(0,self.stats('dealer')[0])
  if c==IGNITION:
   # The one chosen dealer is excluded; all other actual creatures are hit.
   for r,o in self.objects.items():
    if r!='dealer' and self.alive(r) and self.creature(r):self.apply_damage(r,amount)
   self.life[self.foe]-=amount
   if self.has('dealer','Lifelink'):self.life[self.owner]+=amount
  elif k=='player':
   self.life[self.foe]-=amount
   if self.has('dealer','Lifelink'):self.life[self.owner]+=amount
  else:
   r='dealer' if k=='self_recipient' else 'victim'
   if not self.alive(r) or k in ('recipient_hexproof','loses_flying'):return
   self.apply_damage(r,amount)
 def nature_combat(self):
  k=self.key
  if not self.alive('dealer') or not self.nature_granted:return
  if k=='expiry':self.advance();self.nature_granted=False;self.ready(self.owner)
  if k not in ('vigilance_damage','trample_block','expiry','victim_bounced'):return
  self.emit('begin_attackers');self.emit('attack',ref='dealer',value=1);self.tapped['dealer']=int(not self.nature_granted);self.observe('dealer','tapped',self.tapped['dealer']);self.emit('finish_attackers');self.resolve_plain();self.emit('begin_blockers')
  if k in ('trample_block','expiry'):self.emit('block',ref='blocker',other='dealer',value=1)
  self.emit('advance_combat');self.emit('combat_damage');self.resolve_plain();self.emit('end_combat');power=max(0,self.stats('dealer')[0])
  if k=='trample_block':self.damage['blocker']=1;self.life[self.foe]-=power-1
  elif k=='expiry':self.damage['blocker']=power
  else:self.life[self.foe]-=power
  self.damage.setdefault('dealer',0)
  self.done()
 def short_source(self):
  fee=self.cost('source');fee[next(i for i in range(1,6) if fee[i])]-=1;self.fund(self.owner,fee);self.emit('cast',ref='source',value=0);self.mana('assert_mana',self.owner,fee);self.fund(self.owner,ZERO);self.done()
 def scene(self):
  c,k=self.csvid,self.key
  if k=='planeswalker':
   self.ready(self.foe);self.actual_cast('victim');self.enter('victim');self.loyalty['victim']=int(self.oracle[self.objects['victim']['name']]['loyalty']);self.done()
  if c==WAY:self.ready(self.owner)
  if k=='offturn_response':
   self.ready(self.foe);self.fund(self.foe,self.cost('parent'));self.emit('cast',ref='parent',value=1);self.move('parent','stack');self.wallet[self.foe]=list(ZERO);self.emit('assert_stack',value=1);self.mana('assert_mana',self.foe)
  self.damage['dealer']=0
  if k=='offturn_response':self.state()
  else:self.done()
  if self.mode=='short':self.short_source();return
  if k in ('no_owned','no_enemy','no_second'):
   self.fund(self.owner,self.cost('source'));self.emit('cast',ref='source',value=0);self.mana('assert_mana',self.owner,self.cost('source'));self.fund(self.owner,ZERO);self.done();return
  self.pending_spell(k=='offturn_response')
  if self.mode=='countered':self.counter();return
  if 'answer' in self.objects:self.response()
  elif k=='offturn_response':self.resolve_parent()
  else:self.resolve_plain();self.move('source','graveyard')
  self.account_effect();self.done()
  if c==WAY:self.nature_combat()
  if k in ('power_response','own_hexproof','recipient_hexproof','loses_flying'):self.advance();self.basept.clear();self.done()
 def run(self):
  self.begin()
  if self.mode=='replay':
   cut=len(self.steps);self.scene();tail=deepcopy(self.steps[cut:]);blank=('','','',0,0,0,0,0);self.steps[cut:]=[('capture',*blank),*tail,('record_state',*blank),('ai_roundtrip',*blank),('restore',*blank),*deepcopy(tail),('assert_recorded_state',*blank)]
  else:self.scene()

def Board(c,name,mode,owner,*args,**kwargs):return (_ControlBoard if mode==CONTROLS[c][:-2] else PilotBoard)(c,name,mode,owner,*args,**kwargs)

_PilotBoardFactory=Board
PILOT_IDS=tuple(MODES)
INSTINCT=18657
FOLLOWER_CONTROLS={INSTINCT:'enemy_survivor_0'}
FOLLOWER_MODES={INSTINCT:{0:('enemy_survivor',),1:()}}
MODES.update(FOLLOWER_MODES)
GAPS[INSTINCT]=list(GAPS[TAIL])+['Actual Aggressive Instinct is a1G Sorcery using the same substantive Tail Slash callback. No2R/Instant alias normalization: its actual printed cost, legal own main, controlled first creature and opposing second creature are distinct current inputs. Fixed payment/two target sequence has no actor-specific menu branch; the mirrored complete matrix follows the initial paid human control.']

def Board(c,*args,**kwargs):return (_ControlBoard if c==INSTINCT else _PilotBoardFactory)(c,*args,**kwargs)

FOLLOWER_MATRIX=('enemy_survivor','no_enemy','no_owned','power_response','source_bounced','victim_bounced','lifelink','deathtouch','protection_from_dealer','own_hexproof','recipient_hexproof','countered','short','replay')
FOLLOWER_MODES={INSTINCT:{p:FOLLOWER_MATRIX for p in (0,1)}};MODES.update(FOLLOWER_MODES)

class FollowerBoard(PilotBoard):
 def build(self):
  original=self.mode
  # Only the appended alias needs a default key; accepted six constructors
  # and their exact setup/input sequence stay untouched.
  if original in ('countered','short','replay'):self.mode='enemy_survivor'
  super().build();self.mode=original
  if original=='countered':self.add('counter','Counterspell',self.foe,'hand')
  if self.key=='protection_from_dealer':
   for ref,name in (('dealer','Hill Giant'),('victim','Voice of Law')):
    self.objects[ref]['name']=name;self.setup=[(r,p,z,self.rows[name]['csvid'] if r==ref else i,f) for r,p,z,i,f in self.setup]
  # New no-damage paths assert the untouched recipient's real damage field;
  # never rely only on the fact that a high-toughness creature survives.
  if 'victim' in self.objects and self.alive('victim'):self.damage['victim']=0

def Board(c,name,mode,owner,*args,**kwargs):
 if c==INSTINCT:return (_ControlBoard if mode=='enemy_survivor' else FollowerBoard)(c,name,mode,owner,*args,**kwargs)
 return _PilotBoardFactory(c,name,mode,owner,*args,**kwargs)
