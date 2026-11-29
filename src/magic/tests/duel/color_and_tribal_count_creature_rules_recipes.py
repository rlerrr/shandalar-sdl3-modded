"""Whole pinned characteristic creature size rules."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle
FAMILY='color_and_tribal_count_creature_rules';PREFIX='ColorAndTribalCountCreatureRulesRecipe';SEED=9058
PROFILE=Path(__file__).parent/'data/color_and_tribal_count_creature_rules_wave9_profiles.json'
IDS={9504:'own_black_fear',9519:'own_green_hexproof',9530:'own_blue_flying',9564:'own_red_menace',6123:'all_clerics_damage_life_trigger',6179:'all_elves_trample',6232:'all_goblins_haste',2064:'other_rats_power'}
MODES=('condition',)
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,printed_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),effect=IDS[c],printed_keywords=o['keywords'])
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in IDS or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole conditional mana source required')
 return parameters(o,c)
def variants(s):return [f'{k}_{p}' for k in ('condition','count_changed') for p in (0,1)]

def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or d.get('variants')!=variants(s):raise ValueError('Exact whole conditional mana matrix required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for n,p in profiles()[group].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned conditional mana source/witness '+n)














COLORS={9504:'B',9519:'G',9530:'U',9564:'R'}
TRIBES={6123:'Cleric',6179:'Elf',6232:'Goblin',2064:'Rat'}
class Board(Ledger):
 def build(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.pump_bonus=0;self.source_damage=0
  if c in COLORS:
   seal,creature={9504:('Seal of Doom','Fume Spitter'),9519:('Seal of Primordium','Grizzly Bears'),9530:('Seal of Removal','Wall of Frost'),9564:('Seal of Fire','Hill Giant')}[c]
   self.add('own0',seal,p,'battlefield');self.add('own1',creature,p,'battlefield');self.add('foreign0',creature,q,'battlefield');self.add('nonqualifying','Spellbook',p,'battlefield')
   if k=='count_changed':self.add('change','Boomerang',p,'hand')
   if k=='count_changed' and c==9519:self.add('own_pump','Giant Growth',p,'hand')
  else:
   creature={6123:'Mother of Runes',6179:'Elvish Mystic',6232:'Mogg Fanatic',2064:'Typhoid Rats'}[c]
   self.add('own0',creature,p,'battlefield');self.add('own1',creature,p,'battlefield');self.add('foreign0',creature,q,'battlefield');self.add('nonqualifying','Grizzly Bears',p,'battlefield');self.add('grave_member',creature,p,'graveyard')
   if k=='count_changed':self.add('change','Murder',q,'hand')
  if c==9504:self.add('ground','Grizzly Bears',q,'battlefield')
  if c==9530:self.add('ground','Hill Giant',q,'battlefield')
  if c==9564:self.add('wall0','Wall of Tanglecord',q,'battlefield');self.add('wall1','Wall of Tanglecord',q,'battlefield')
  if c==6179:self.add('wall','Wall of Tanglecord',q,'battlefield');self.add('clear','Murder',p,'hand')
  if c==6123 and k=='count_changed':self.add('wall','Wall of Tanglecord',q,'battlefield');self.add('bite','Rabid Bite',p,'hand')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def cost(self,r):return cost_from_oracle(self.oracle[self.objects[r]['name']])
 def stats(self):
  c,p=self.csvid,self.objects['source']['player'];v=0
  for r,o in self.objects.items():
   if o['zone']!='battlefield':continue
   if c in COLORS:v+=int(o['player']==p and COLORS[c] in self.oracle[o['name']]['colors'])
   else:
    typ=self.oracle[o['name']]['type_line'];subtypes=typ.split(' — ',1)[1].split() if ' — ' in typ else []
    v+=int('Creature' in typ and TRIBES[c] in subtypes and not(c==2064 and r=='source'))
  return v+self.pump_bonus,(3 if c==2064 else v)+self.pump_bonus
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
  if self.objects['source']['zone']=='battlefield':
   self.emit('require_card','source',prop='in_play',value=1)
   for prop,v in zip(('power','toughness','tapped','damage'),(*self.stats(),self.tapped['source'],self.source_damage)):self.observe('source',prop,v)
 def next_turn(self):
  assert self.wallet==[list(ZERO),list(ZERO)];self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current);self.pump_bonus=0;self.source_damage=0
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=0
  self.done()
 def run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done();self.cast_paid('source');self.settle();self.move('source','battlefield');self.tapped['source']=0;self.emit('bind_permanent','source',player=p,value=c,index=-1);self.done()
  if k=='count_changed':
   self.cast_paid('change',targets=('own0',));self.settle();self.move('change','graveyard');self.move('own0','hand' if c in COLORS else 'graveyard');self.done()
   if c==9519:self.cast_paid('own_pump',targets=('source',));self.settle();self.move('own_pump','graveyard');self.pump_bonus=3;self.done();self.emit('cleanup');self.pump_bonus=0;self.done()
  if c!=6232:self.next_turn();self.next_turn()
  power=self.stats()[0]
  if c==6123 and k=='count_changed':self.cast_paid('bite',targets=('source','wall'));self.settle();self.move('bite','graveyard');self.life[p]+=power;self.observe('wall','damage',power);self.done()
  self.emit('begin_attackers');self.emit('attack','source',value=1);self.tapped['source']=1;self.emit('finish_attackers');self.settle();self.emit('begin_blockers')
  if c in (9504,9530):self.emit('block','ground',other='source',value=0)
  if c==9564:self.emit('block','wall0',other='source',value=1);self.emit('block','wall1',other='source',value=1)
  if c==6179:self.emit('block','wall',other='source',value=1)
  self.emit('advance_combat')
  if c==9564:
   self.observe('wall0','blocking_count',1);self.observe('wall1','blocking_count',1);self.observe('source','blocked',1);self.done();return
  if c==6179:self.cast_paid('clear',targets=('wall',));self.settle();self.move('clear','graveyard');self.move('wall','graveyard');self.observe('source','blocked',1);self.done()
  self.emit('combat_damage');self.settle();self.emit('end_combat');self.life[q]-=power
  if c==6123:self.life[p]+=power
  self.done()

def operations(raw):
 for s in raw:
  if s[0]=='choose_activation_mode':yield dict(op=s[0],ref=s[1],player=s[4],mode_label=s[3],fallback_color=s[8],allow_auto_nonmana=bool(s[5]))
  elif s[0]=='require_activation_mode':yield dict(op=s[0],value=s[5])
  elif s[0]=='assert_counter':yield dict(op=s[0],ref=s[1],counter_kind=s[3],value=s[5])
  else:yield from inherited_operations([s])
def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  k,p=v.rsplit('_',1);b=Board(c,name,k,int(p),rows,oracle);b.run()
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines()+['Independent own-color permanent and global creature-subtype counts, other-Rats self exclusion and printed toughness3. Actual paid source/count changes and real keyword transports: fear/flying ground denial, legal paired menace declarations, fresh haste attack, trample damage after a real blocker is destroyed, own-target hexproof pump and real damage-triggered life gain from combat and Rabid Bite.'],untested_components=['Full zero/one/many, own/foreign and current-controller contrasts, lifecycle/cost/layers/Humility/color/type/count transitions and keyword loss/restoration before enrollment. Menace pilot ends at valid paired declaration, leaving discretionary multi-block damage allocation unforced. Spirit-link damage trigger is not renamed lifelink. No synthetic life/count/type/power/history or raw preliminary availability is Known.'])))
 return out


# Embedded into each independent staged recipe; no shared live support file.
class MatrixLifecycle:
 def matrix_init(self):
  self.counter_bonus=0;self.pump_bonus=0;self.humility=False;self.valid_ref=True;self.source_damage=0;self.color_overrides={};self.type_overrides={};self.no_abilities=set();self.shadow_added=set();self.animated_lands=False
 def drop(self,r):
  self.objects.pop(r);self.setup=[s for s in self.setup if s[0]!=r];self.tapped.pop(r,None)
 def protected_source(self):return 'Hexproof' in self.oracle[self.name]['keywords']
 def setup_common(self):
  k,p,q=self.mode,self.owner,self.foe
  if k in ('source_bounced','source_replayed','source_destroyed'):self.add('answer','Murder' if k=='source_destroyed' else 'Boomerang',p if self.protected_source() else q,'hand')
  if k=='source_exiled':self.add('answer','Final Judgment',p,'hand')
  if k=='source_countered':self.add('counter','Counterspell',q,'hand')
  if k in ('counter_layer','pump_expiry'):self.add('layer','Burst of Strength' if k=='counter_layer' else 'Giant Growth',p,'hand')
  if k in ('humility','humility_before','humility_zero','keyword_lost','keyword_restored'):self.add('blank','Humility',p,'hand')
  if k=='keyword_restored':self.add('restore','Disenchant',p,'hand')
  if k.startswith('control_'):
   if self.protected_source():self.add('donation','Donate',p,'hand');self.add('return','Gruul Charm',p,'hand')
   else:self.add('theft','Confiscate',q,'hand');self.add('return','Disenchant',p,'hand')
  if k=='multiple_sources':self.add('source2',self.name,p,'hand')
  if k.startswith('short_'):
   for r,o in self.objects.items():
    if o['player']==p and o['zone']=='battlefield' and any(t in self.oracle[o['name']]['type_line'] for t in ('Land','Creature')):self.tapped[r]=1
 def type_line(self,r):return self.oracle[self.objects[r]['name']]['type_line']
 def creature(self,r):return 'Creature' in self.type_line(r) or self.animated_lands and 'Land' in self.type_line(r)
 def subtype(self,r,t):
  o=self.objects[r]
  if o['zone']=='battlefield' and r in self.type_overrides:return t in self.type_overrides[r]
  card=self.oracle[o['name']];line=card['type_line'];return 'Changeling' in card['keywords'] or t in (line.split(' — ',1)[1].split() if ' — ' in line else [])
 def shadow(self,r):return self.creature(r) and not self.humility and r not in self.no_abilities and ('Shadow' in self.oracle[self.objects[r]['name']]['keywords'] or r in self.shadow_added)
 def enter(self,r):
  self.move(r,'battlefield');self.tapped[r]=0;n=self.objects[r]['name'];p=self.objects[r]['player'];count=sum(o['name']==n and o['player']==p and o['zone']=='battlefield' for o in self.objects.values());self.emit('bind_permanent_copy' if count>1 else 'bind_permanent',r,player=p,value=self.rows[n]['csvid'],index=count-1 if count>1 else -1);self.emit('require_card',r,prop='in_play',value=1)
 def account_death(self):
  if self.objects['source']['zone']=='battlefield' and self.stats()[1]<=0:self.move('source','graveyard')
 def source_resolved(self):
  self.move('source','battlefield');self.tapped['source']=0;self.account_death()
  if self.objects['source']['zone']!='battlefield':self.done();return False
  self.emit('bind_permanent','source',player=self.owner,value=self.csvid,index=-1);self.done();return True
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p);self.emit('assert_zone',player=p,zone=ZONES['battlefield'],value=sum(o['player']==p and o['zone']=='battlefield' for o in self.objects.values()))
  if self.objects['source']['zone']=='battlefield':
   for prop,v in zip(('power','toughness','tapped','damage','plus1_counters'),(*self.stats(),self.tapped['source'],self.source_damage,self.counter_bonus)):
    if self.valid_ref:self.emit('require_card','source',prop='in_play',value=1);self.observe('source',prop,v)
    else:self.emit('assert_matching_permanents',player=self.objects['source']['player'],index=self.csvid,prop=prop,value=v)
  if self.objects.get('source2',{}).get('zone')=='battlefield':
   for prop,v in zip(('power','toughness'),self.stats()):self.observe('source2',prop,v-self.counter_bonus-self.pump_bonus)
 def cleanup_model(self):self.pump_bonus=0;self.source_damage=0;self.shadow_added.clear()
 def next_turn(self):
  assert self.wallet==[list(ZERO),list(ZERO)];self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current);self.cleanup_model()
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=0
  self.account_death();self.done()
 def give_source(self):
  p,q=self.owner,self.foe;self.fund(p,self.cost('donation'));self.emit('choose_player',player=p,value=q);self.emit('choose_target','source',player=p);self.emit('cast','donation',value=1);self.move('donation','stack');self.wallet[p]=list(ZERO);self.stack+=1;self.emit('require_card','donation',prop='in_hand',value=0);self.emit('assert_stack',value=self.stack);self.mana('assert_mana',p);self.emit('assert_choices_consumed');self.settle();self.move('donation','graveyard');self.objects['source']['player']=q;self.valid_ref=False;self.done();self.emit('bind_permanent','source',player=q,value=self.csvid,index=-1);self.valid_ref=True
 def control_extra(self):pass
 def run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if k in ('humility_before','humility_zero','damage_humility_before'):self.cast_paid('blank');self.settle();self.enter('blank');self.humility=True;self.done()
  if k.startswith('short_'):
   fee=self.cost('source');fee[0 if k=='short_generic' else next(i for i in range(1,6) if fee[i])]-=1;self.fund(p,fee);self.emit('cast','source',value=0);self.emit('require_card','source',prop='in_hand',value=1);self.done();return
  self.cast_paid('source');self.state()
  if k=='source_countered':self.cast_paid('counter',response=True);self.settle(response=True);self.move('counter','graveyard');self.move('source','graveyard');self.done();return
  if k=='pending_add':self.add_count(response=True)
  elif k=='pending_remove':self.remove_count(response=True)
  else:self.settle()
  if not self.source_resolved():return
  if k=='late_add':self.add_count();return
  if k=='late_remove':self.remove_count();return
  if k in ('source_bounced','source_replayed','source_destroyed','source_exiled'):
   self.cast_paid('answer',targets=() if k=='source_exiled' else ('source',));self.settle();self.move('answer','graveyard')
   if k=='source_exiled':
    for r,o in self.objects.items():
     if o['zone']=='battlefield' and self.creature(r):self.move(r,'exile')
   else:self.move('source','graveyard' if k=='source_destroyed' else 'hand')
   self.done()
   if k=='source_replayed':self.emit('bind_hand','source',player=p,value=c,index=-1);self.cast_paid('source');self.settle();self.source_resolved()
   return
  if k in ('counter_layer','pump_expiry'):
   self.cast_paid('layer',targets=('source',));self.settle();self.move('layer','graveyard')
   if k=='counter_layer':self.counter_bonus=1
   else:self.pump_bonus=3
   self.done();self.emit('cleanup');self.cleanup_model();self.account_death();self.done();return
  if k=='humility':self.cast_paid('blank');self.settle();self.enter('blank');self.humility=True;self.done();return
  if k.startswith('control_'):
   if self.protected_source():self.give_source()
   else:
    self.next_turn();self.cast_paid('theft',targets=('source',));self.settle();self.objects['source']['player']=q;self.enter('theft');self.valid_ref=False;self.done();self.emit('bind_permanent','source',player=q,value=c,index=-1);self.valid_ref=True
   self.control_extra()
   if self.protected_source():self.emit('choose_dialog',player=p,value=1)
   self.cast_paid('return',targets=() if self.protected_source() else ('theft',));self.settle();self.move('return','graveyard')
   if not self.protected_source():self.move('theft','graveyard')
   self.objects['source']['player']=p;self.valid_ref=False;self.done();self.emit('bind_permanent','source',player=p,value=c,index=-1);self.valid_ref=True;return
  if k=='multiple_sources':self.cast_paid('source2');self.settle();self.enter('source2');self.done();return
  self.extra_run()


_ColorPilotBoard=Board
_ColorPilotExpand=expand
COMMON=('zero','one','many','late_add','late_remove','pending_remove','source_bounced','source_replayed','source_destroyed','source_exiled','source_countered','short_color','short_generic','counter_layer','pump_expiry','humility','humility_before','humility_zero','control_return','control_other_count','multiple_sources','lignify_other')
MATRIX_MODES={c:COMMON for c in IDS}
for c in COLORS:MATRIX_MODES[c]+=('pending_add','multicolor','recolor_source','recolor_other','recolor_zero')
for c in TRIBES:MATRIX_MODES[c]+=('changeling_live','changeling_grave')
MATRIX_MODES[6179]+=('pending_add','trample_lost','tokens')
MATRIX_MODES[6232]+=('haste_fresh','haste_lost','haste_restored','tokens')
MATRIX_MODES[6123]+=('damage_twice','damage_prevented','damage_zero','damage_humility','damage_humility_before','control_damage')
MATRIX_MODES[9504]+=('fear_black','fear_artifact','keyword_lost','keyword_restored')
MATRIX_MODES[9530]+=('flying_reach','keyword_lost','keyword_restored')
MATRIX_MODES[9519]+=('keyword_lost','keyword_restored','tokens')
MATRIX_MODES[9564]+=('menace_single','menace_pair','keyword_lost','keyword_restored','tokens')
def variants(s):return [f'{k}_{p}' for k in ('condition','count_changed',*MATRIX_MODES[s['csvid']]) for p in (0,1)]

class ColorMatrix(MatrixLifecycle,_ColorPilotBoard):
 def qualifies(self,r):
  o=self.objects[r]
  if o['zone']!='battlefield':return False
  if self.csvid in COLORS:
   colors=self.color_overrides.get(r,self.oracle[o['name']]['colors']);return o['player']==self.objects['source']['player'] and COLORS[self.csvid] in colors
  return self.creature(r) and self.subtype(r,TRIBES[self.csvid]) and not(self.csvid==2064 and r=='source')
 def member_name(self):return {9504:'Seal of Doom',9519:'Seal of Primordium',9530:'Seal of Removal',9564:'Seal of Fire',6123:'Mother of Runes',6179:'Elvish Mystic',6232:'Mogg Fanatic',2064:'Typhoid Rats'}[self.csvid]
 def build(self):
  _ColorPilotBoard.build(self);self.matrix_init();self.power_delta=0;c,k,p,q=self.csvid,self.mode,self.owner,self.foe
  qualifying=[r for r in self.objects if r!='source' and self.qualifies(r)]
  if k in ('zero','one','humility_zero','recolor_zero'):
   for r in qualifying[int(k=='one'):]:self.drop(r)
  if k=='many':
   for i in range(3):self.add(f'extra{i}',self.member_name(),p,'battlefield')
  if k=='control_other_count':
   for i in range(2):self.add(f'foreign_extra{i}',self.member_name(),q,'battlefield')
  if k=='late_add':self.add('addition',self.member_name(),p,'hand')
  if k=='pending_add':self.add('addition',{9504:'Wydwen, the Biting Gale',9519:'Ashcoat Bear',9530:'Wydwen, the Biting Gale',9564:'Sulfur Elemental',6179:'Caller of the Claw'}[c],p,'hand')
  if k in ('late_remove','pending_remove'):self.add('removal','Boomerang' if c in COLORS else 'Murder',p if c in COLORS else q,'hand')
  if k in ('changeling_live','changeling_grave'):self.add('changeling','Mothdust Changeling',p,'battlefield' if k=='changeling_live' else 'graveyard')
  if k=='multicolor':
   n={9504:'Rakdos Guildmage',9519:'Qasali Pridemage',9530:'Dimir Cutpurse',9564:'Rakdos Guildmage'}[c];self.objects['own1']['name']=n;self.setup=[(r,a,z,self.rows[n]['csvid'] if r=='own1' else i,f) for r,a,z,i,f in self.setup]
  if k in ('recolor_source','recolor_zero','recolor_other'):self.add('lace',('Deathlace' if c==9530 else 'Thoughtlace') if k!='recolor_other' else {9504:'Deathlace',9519:'Lifelace',9530:'Thoughtlace',9564:'Chaoslace'}[c],p,'hand')
  if k=='lignify_other':self.add('lignify','Lignify',p,'hand')
  if k.startswith('control_') and c==6123:self.add('bite','Rabid Bite',q,'hand');self.add('tree','Tree of Redemption',p,'battlefield')
  if k in ('damage_twice','damage_prevented','damage_zero','damage_humility','damage_humility_before'):self.add('bite','Rabid Bite',p,'hand');self.add('tree','Tree of Redemption',q,'battlefield')
  if k=='damage_twice':self.add('bite2','Rabid Bite',p,'hand')
  if k in ('haste_lost','haste_restored','trample_lost','damage_humility','damage_humility_before'):self.add('blank','Humility',p,'hand')
  if k=='haste_restored':self.add('restore','Disenchant',p,'hand')
  if k=='damage_prevented':self.add('fog','Fog',p,'hand')
  if k=='damage_zero':
   self.add('zero_extra_cleric','Mother of Runes',p,'battlefield');self.add('shrink','Hydrosurge',p,'hand')
  if k=='fear_black':self.add('blocker','Typhoid Rats',q,'battlefield')
  if k=='fear_artifact':self.add('blocker','Wall of Tanglecord',q,'battlefield')
  if k=='flying_reach':self.add('blocker','Wall of Tanglecord',q,'battlefield')
  if k=='keyword_lost' and c==9519:self.add('kill','Murder',q,'hand')
  if k=='keyword_restored' and c==9519:self.add('pyro','Prodigal Pyromancer',q,'battlefield')
  if k=='menace_single' or k=='keyword_lost' and c==9564:self.drop('wall1');self.drop('foreign0')
  if k=='tokens':self.add('token_spell','Dragon Fodder' if c in (9564,6232) else 'Hunting Triad',p,'hand')
  self.setup_common()
 def stats(self):
  v=1 if self.humility else sum(bool(self.qualifies(r)) for r in self.objects);t=1 if self.humility else 3 if self.csvid==2064 else v;b=self.counter_bonus+self.pump_bonus;return v+b+self.power_delta,t+b
 def add_count(self,*,response=False):self.cast_paid('addition',response=response);self.settle(response=response);self.enter('addition');self.done() if not response else None
 def remove_count(self,*,response=False):
  self.cast_paid('removal',targets=('own0',),response=response);self.settle(response=response);self.move('removal','graveyard');self.move('own0','hand' if self.csvid in COLORS else 'graveyard');self.account_death()
  if not response:self.done()
 def control_extra(self):
  if self.csvid==6123:
   q=self.objects['source']['player'];power=self.stats()[0];self.cast_paid('bite',targets=('source','tree'));self.settle();self.move('bite','graveyard');self.life[q]+=power;self.observe('tree','damage',power);self.done()
 def combat(self,blocker=None,legal=None,remove=False,mature=True,prevent=False):
  c,p,q=self.csvid,self.owner,self.foe
  if mature:self.next_turn();self.next_turn()
  if blocker=='blocker' and c==9530 and not self.humility:self.fund(q,[0,0,0,1,0,0]);self.emit('activate','blocker',value=1);self.wallet[q]=list(ZERO);self.emit('assert_stack',value=1);self.emit('assert_choices_consumed');self.settle();self.done()
  if prevent:self.cast_paid('fog');self.settle();self.move('fog','graveyard');self.done()
  power=self.stats()[0];gain=c==6123 and not self.humility;trample=c==6179 and not self.humility;self.emit('begin_attackers');self.emit('attack','source',value=1);self.tapped['source']=1;self.emit('finish_attackers');self.settle();self.emit('begin_blockers')
  if blocker:self.emit('block',blocker,other='source',value=int(legal))
  self.emit('advance_combat')
  if remove:self.cast_paid('clear',targets=(blocker,));self.settle();self.move('clear','graveyard');self.move(blocker,'graveyard');self.observe('source','blocked',1);self.done()
  self.emit('combat_damage');self.settle();self.emit('end_combat')
  if not prevent:
   if blocker and legal:
    if remove:
     if trample:self.life[q]-=power
    elif self.objects[blocker]['name']=='Typhoid Rats':self.move(blocker,'graveyard');self.move('source','graveyard')
    elif self.humility:self.move(blocker,'graveyard');self.move('source','graveyard')
    else:self.observe(blocker,'damage',power)
   else:self.life[q]-=power
   if gain:self.life[p]+=power
  self.done()
 def extra_run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe
  if k=='lignify_other':
   ref='own1' if c in COLORS else 'own0';self.cast_paid('lignify',targets=(ref,));self.settle();self.enter('lignify');self.type_overrides[ref]={'Treefolk'};self.no_abilities.add(ref);self.observe(ref,'power',0);self.observe(ref,'toughness',4);self.done();return
  if k.startswith('recolor_'):
   ref='nonqualifying' if k=='recolor_other' else 'source';self.cast_paid('lace',targets=(ref,));self.settle();self.move('lace','graveyard');self.color_overrides[ref]={COLORS[c] if k=='recolor_other' else 'B' if c==9530 else 'U'};self.account_death();self.done();return
  if k=='tokens':
   self.cast_paid('token_spell');self.settle();self.move('token_spell','graveyard');goblins=c in (9564,6232);refs=self.make_tokens('Goblin' if goblins else 'Elf Warrior',2 if goblins else 3,1,1,16 if goblins else 8)
   for r in refs:self.observe(r,'power',1);self.observe(r,'toughness',1)
   self.done();return
  if k=='haste_fresh':self.combat(mature=False);return
  if k=='damage_humility_before':self.cast_paid('bite',targets=('source','tree'));self.settle();self.move('bite','graveyard');self.move('tree','graveyard');self.done();return
  if k in ('haste_lost','haste_restored','trample_lost','damage_humility'):
   self.cast_paid('blank');self.settle();self.enter('blank');self.humility=True;self.done()
   if k=='haste_restored':self.cast_paid('restore',targets=('blank',));self.settle();self.move('restore','graveyard');self.move('blank','graveyard');self.humility=False;self.done()
   if k=='haste_lost':self.emit('begin_attackers');self.emit('attack','source',value=0);self.done();return
   if k=='haste_restored':self.combat(mature=False);return
   if k=='trample_lost':self.combat('wall',True,remove=True);return
   self.cast_paid('bite',targets=('source','tree'));self.settle();self.move('bite','graveyard');self.move('tree','graveyard');self.done();return
  if k in ('damage_twice','damage_zero'):
   if k=='damage_zero':
    self.cast_paid('shrink',targets=('source',));self.settle();self.move('shrink','graveyard');self.power_delta=-5;self.done();self.cast_paid('bite',targets=('source','tree'));self.settle();self.move('bite','graveyard');self.observe('tree','damage',0);self.done();return
   for r in ('bite','bite2'):
    power=self.stats()[0];self.cast_paid(r,targets=('source','tree'));self.settle();self.move(r,'graveyard');self.life[p]+=power;self.observe('tree','damage',power if r=='bite' else 2*power);self.done()
   return
  if k=='damage_prevented':self.combat(prevent=True);return
  if k in ('fear_black','fear_artifact','flying_reach'):self.combat('blocker',True);return
  if k in ('menace_single','menace_pair'):
   self.next_turn();self.next_turn();self.emit('begin_attackers');self.emit('attack','source',value=1);self.tapped['source']=1;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('block','wall0',other='source',value=int(k=='menace_pair'))
   if k=='menace_pair':self.emit('block','wall1',other='source',value=1)
   self.emit('advance_combat')
   if k=='menace_pair':self.observe('source','blocked',1);self.done();return
   self.emit('combat_damage');self.settle();self.emit('end_combat');self.life[q]-=self.stats()[0];self.done();return
  if k in ('keyword_lost','keyword_restored'):
   self.cast_paid('blank');self.settle();self.enter('blank');self.humility=True;self.done()
   if k=='keyword_restored':self.cast_paid('restore',targets=('blank',));self.settle();self.move('restore','graveyard');self.move('blank','graveyard');self.humility=False;self.done()
   if c==9519:
    if k=='keyword_lost':self.cast_paid('kill',targets=('source',));self.settle();self.move('kill','graveyard');self.move('source','graveyard');self.done()
    else:self.next_turn();self.next_turn();self.emit('probe_activation_target','pyro',other='source',index=-1,value=0);self.emit('choose_player',player=q,value=p);self.emit('activate','pyro',value=1);self.tapped['pyro']=1;self.emit('assert_stack',value=1);self.emit('assert_choices_consumed');self.settle();self.life[p]-=1;self.done()
   elif c==9564:
    self.next_turn();self.next_turn();self.emit('begin_attackers');self.emit('attack','source',value=1);self.tapped['source']=1;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('block','wall0',other='source',value=1)
    if k=='keyword_restored':self.emit('block','wall1',other='source',value=1)
    self.emit('advance_combat');self.observe('source','blocked',1);self.done()
   else:self.combat('ground',k=='keyword_lost')

def Board(c,name,mode,owner,rows,oracle):return (ColorMatrix if mode in MATRIX_MODES[c] else _ColorPilotBoard)(c,name,mode,owner,rows,oracle)
def expand(name,c,d,s,selected,rows,oracle):
 out=_ColorPilotExpand(name,c,d,s,selected,rows,oracle)
 for r in out:
  if r['_recipe']['variant'].rsplit('_',1)[0] in MATRIX_MODES[c]:
   r['_recipe']['covered_clauses']=d['oracle_text'].splitlines()+['Exact own-color versus global live tribe counts, self inclusion/other-Rat exclusion and fixed toughness3; real qualifying changes present/pending, source/controller/lifecycle/cost/counter/pump/Humility. Actual multi-color/Lace/Lignify/Changeling/created tokens, fear/flying/hexproof/menace/haste/trample and damage-trigger contrasts.']
   r['_recipe']['untested_components']=['All32 original pilots retained. Token P/T expectations come from actual creator-spell Oracle, not the ambiguous pinned generic token printing. Menace paired declarations leave discretionary living-blocker allocation unforced. No synthetic type/color/history/life/keyword; raw preliminary availability alone is not Known. Arbitrary multiplayer and unqualified pending tribe additions remain outside scope.']
 return out
