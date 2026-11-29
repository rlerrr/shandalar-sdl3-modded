"""Whole pinned characteristic creature size rules."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle
FAMILY='size_and_keyword_creature_rules';PREFIX='SizeAndKeywordCreatureRulesRecipe';SEED=9360
PROFILE=Path(__file__).parent/'data/size_and_keyword_creature_rules_wave9_profiles.json'
IDS={5046:'own_land_characteristic_trample',8470:'opposing_nonbasic_power_trample',13559:'own_instant_sorcery_grave_power_flying_trample',4045:'all_other_flying_creature_boost_flying_vigilance',10872:'all_aura_boost_lower_power_block_restriction',16142:'own_grave_creature_card_boost',15714:'own_wastes_named_land_boost_colorless_trample',19632:'own_gate_boost_two_gate_vigilance_trample'}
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

















class Board(Ledger):
 def build(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.source_damage=0
  if c==5046:
   for i,n in enumerate(('Forest','Island','Mountain')):self.add(f'own{i}',n,p,'battlefield')
   self.add('foreign0','Forest',q,'battlefield');self.add('foreign1','Island',q,'battlefield')
  elif c==8470:
   self.add('own0','Taiga',q,'battlefield');self.add('foreign1','Badlands',q,'battlefield');self.add('basic','Forest',q,'battlefield');self.add('own_nonbasic','Taiga',p,'battlefield');self.add('own_nonbasic2','Badlands',p,'battlefield')
  elif c==13559:
   self.add('grave0','Shock',p,'graveyard');self.add('grave1','Divination',p,'graveyard');self.add('nonqualifying','Spellbook',p,'graveyard');self.add('own0','Grizzly Bears',p,'battlefield');self.add('ground','Hill Giant',q,'battlefield')
   for i,n in enumerate(('Shock','Divination','Boomerang')):self.add(f'foreign_grave{i}',n,q,'graveyard')
   if k=='count_changed':self.add('change','Shock',p,'hand')
  elif c==4045:
   self.add('own0','Wydwen, the Biting Gale',p,'battlefield');self.add('own1','Faerie Swarm',p,'battlefield');self.add('foreign0','Wydwen, the Biting Gale',q,'battlefield');self.add('grave_flier','Wydwen, the Biting Gale',p,'graveyard');self.add('nonqualifying','Grizzly Bears',p,'battlefield');self.add('ground','Hill Giant',q,'battlefield')
  elif c==10872:
   self.add('own0','Forest',p,'battlefield');self.add('bear','Grizzly Bears',p,'battlefield');self.add('ground','Hill Giant',q,'battlefield');self.add('growth','Wild Growth',p,'hand');self.add('own_aura','Holy Strength',p,'hand');self.add('foreign_aura','Holy Strength',q,'hand');self.add('non_aura','Spellbook',p,'battlefield');self.add('grave_aura','Holy Strength',p,'graveyard')
   if k=='count_changed':self.add('change','Disenchant',p,'hand')
  elif c==16142:
   self.add('own0','Grizzly Bears',p,'battlefield');self.add('grave0','Grizzly Bears',p,'graveyard');self.add('grave1','Grizzly Bears',p,'graveyard');self.add('nonqualifying','Spellbook',p,'graveyard');self.add('foreign0','Grizzly Bears',q,'graveyard');self.add('foreign1','Grizzly Bears',q,'graveyard')
   if k=='count_changed':self.add('change','Murder',p,'hand')
  elif c==15714:
   self.add('own0','Wastes',p,'battlefield');self.add('own1','Wastes',p,'battlefield');self.add('nonqualifying','Forest',p,'battlefield')
   for i in range(3):self.add(f'foreign{i}','Wastes',q,'battlefield')
  else:
   self.add('own0','Azorius Guildgate',p,'battlefield');self.add('own1','Rakdos Guildgate',p,'battlefield');self.add('non_gate','Forest',p,'battlefield');self.add('foreign0','Azorius Guildgate',q,'battlefield');self.add('foreign1','Rakdos Guildgate',q,'battlefield')
  if k=='count_changed' and c not in (13559,10872,16142):self.add('change','Boomerang',p,'hand')
  if c in (5046,8470,13559,15714,19632):self.add('blocker','Wall of Tanglecord',q,'battlefield');self.add('clear','Murder',p,'hand')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def cost(self,r):return [5,0,0,0,0,0] if r=='source' and self.csvid==15714 else cost_from_oracle(self.oracle[self.objects[r]['name']])
 def subtype(self,o,t):return t in self.oracle[o['name']]['type_line'].split(' — ',1)[-1].split()
 def land(self,o):return 'Land' in self.oracle[o['name']]['type_line']
 def creature(self,o):return 'Creature' in self.oracle[o['name']]['type_line']
 def gates(self):return sum(o['zone']=='battlefield' and o['player']==self.objects['source']['player'] and self.land(o) and self.subtype(o,'Gate') for o in self.objects.values())
 def vigilance(self):return self.csvid==4045 or self.csvid==19632 and self.gates()>=2
 def trample(self):return self.csvid in (5046,8470,13559,15714) or self.csvid==19632 and self.gates()>=2
 def stats(self):
  c,p=self.csvid,self.objects['source']['player'];v=0
  for r,o in self.objects.items():
   typ=self.oracle[o['name']]['type_line'];bf=o['zone']=='battlefield';own=o['player']==p
   if c==5046:v+=int(bf and own and self.land(o))
   elif c==8470:v+=int(bf and not own and self.land(o) and 'Basic' not in typ)
   elif c==13559:v+=int(own and o['zone']=='graveyard' and any(t in typ for t in ('Instant','Sorcery')))
   elif c==4045:v+=int(r!='source' and bf and self.creature(o) and 'Flying' in self.oracle[o['name']]['keywords'])
   elif c==10872:v+=int(bf and self.subtype(o,'Aura'))
   elif c==16142:v+=int(own and o['zone']=='graveyard' and self.creature(o))
   elif c==15714:v+=int(bf and own and self.land(o) and o['name']=='Wastes')
  if c==19632:v=self.gates()
  if c==5046:return v,v
  if c in (8470,13559):return v,3
  v+={4045:3,10872:2,16142:1,15714:4,19632:2}[c];return v,v
 def enter(self,r):
  self.move(r,'battlefield');self.tapped[r]=0;o=self.objects[r];count=sum(x['zone']=='battlefield' and x['player']==o['player'] and x['name']==o['name'] for x in self.objects.values());self.emit('bind_permanent_copy' if count>1 else 'bind_permanent',r,player=o['player'],value=self.rows[o['name']]['csvid'],index=count-1 if count>1 else -1);self.emit('require_card',r,prop='in_play',value=1)
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p);self.emit('assert_zone',player=p,zone=ZONES['battlefield'],value=sum(o['zone']=='battlefield' and o['player']==p for o in self.objects.values()))
  if self.objects['source']['zone']=='battlefield':
   self.emit('require_card','source',prop='in_play',value=1)
   for prop,v in zip(('power','toughness','tapped','damage'),(*self.stats(),self.tapped['source'],self.source_damage)):self.observe('source',prop,v)
 def next_turn(self):
  assert self.wallet==[list(ZERO),list(ZERO)];self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current);self.source_damage=0
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=0
  self.done()
 def aura_setup(self):
  for r,target in (('growth','own0'),('own_aura','bear')):self.cast_paid(r,targets=(target,));self.settle();self.enter(r);self.done()
  self.next_turn();self.cast_paid('foreign_aura',targets=('ground',));self.settle();self.enter('foreign_aura');self.observe('ground','power',4);self.observe('ground','toughness',5);self.done();self.next_turn()
 def run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if c==10872:self.aura_setup()
  self.cast_paid('source');self.settle();self.enter('source');self.done()
  if k=='count_changed':
   target='ground' if c==13559 else 'growth' if c==10872 else 'own0';self.cast_paid('change',targets=(target,));self.settle();self.move('change','graveyard')
   if c==13559:self.observe('ground','damage',2)
   else:self.move(target,'graveyard' if c in (10872,16142) else 'hand')
   self.done()
  self.next_turn();self.next_turn();power=self.stats()[0];vigilance=self.vigilance();trample=self.trample()
  if c==13559:self.fund(q,[0,0,0,1,0,0]);self.emit('activate','blocker',value=1);self.wallet[q]=list(ZERO);self.emit('assert_stack',value=1);self.emit('assert_choices_consumed');self.settle();self.done()
  self.emit('begin_attackers');self.emit('attack','source',value=1);self.tapped['source']=int(not vigilance);self.emit('finish_attackers');self.settle();self.emit('begin_blockers')
  if c in (4045,13559):self.emit('block','ground',other='source',value=0)
  if c==10872:self.emit('block','ground',other='source',value=int(k=='count_changed'))
  if c in (5046,8470,13559,15714,19632):self.emit('block','blocker',other='source',value=1)
  self.emit('advance_combat')
  if c in (5046,8470,13559,15714,19632):self.cast_paid('clear',targets=('blocker',));self.settle();self.move('clear','graveyard');self.move('blocker','graveyard');self.observe('source','blocked',1);self.done();power=self.stats()[0]
  self.emit('combat_damage');self.settle();self.emit('end_combat')
  if c==10872 and k=='count_changed':self.move('source','graveyard');self.observe('ground','damage',4)
  elif trample or c in (4045,10872,16142):self.life[q]-=power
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
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines()+['Pilot independently counts own lands, foreign nonbasics, own instant/sorcery grave cards, global other fliers, all real attached Auras, own grave creature cards, own named Wastes lands and own Gates. Real paid count changes and maturation; actual Flying ground denial, reach activation+block+paid blocker removal for Trample, vigilance untapped attacks, Gate2to1 keyword loss, and Gnarlid less-than/equality power blocks.'],untested_components=['Full eight-card expansion-plan obligations before enrollment. No synthetic attach/type/color/name/keyword/count/life/history; no unsupported raw availability or AI allocation Known.'])))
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
  card=self.oracle[o['name']];line=card['type_line'];printed=line.split(' — ',1)[1].split() if ' — ' in line else [];land_type=t in ('Plains','Island','Swamp','Mountain','Forest')
  if o['zone']=='battlefield' and r in self.type_overrides and not land_type:return t in self.type_overrides[r] or 'ALL' in self.type_overrides[r]
  return ('Changeling' in card['keywords'] and not land_type) or t in printed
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
 def before_source(self):pass
 def run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if k in ('humility_before','humility_zero'):self.cast_paid('blank');self.settle();self.enter('blank');self.humility=True;self.done()
  if k.startswith('short_'):
   fee=self.cost('source');fee[0 if k=='short_generic' else next(i for i in range(1,6) if fee[i])]-=1;self.fund(p,fee);self.emit('cast','source',value=0);self.emit('require_card','source',prop='in_hand',value=1);self.done();return
  self.before_source();self.cast_paid('source');self.state()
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


_SizePilotBoard=Board
_SizePilotExpand=expand
COMMON=('zero','one','many','late_add','late_remove','pending_add','pending_remove','source_bounced','source_replayed','source_destroyed','source_exiled','source_countered','short_generic','counter_layer','pump_expiry','humility','humility_before','humility_zero','control_return','control_other_count','lignify_source','combat_unblocked')
MATRIX_MODES={c:COMMON for c in IDS}
for c in IDS:
 if c!=15714:MATRIX_MODES[c]+=('short_color',)
 if c not in (4045,5046):MATRIX_MODES[c]+=('multiple_sources',)
 if c!=16142:MATRIX_MODES[c]+=('keyword_lost','keyword_restored')
 if c in (5046,8470,13559,15714,19632):MATRIX_MODES[c]+=('combat_removed',)
for c in (5046,8470,15714,19632):MATRIX_MODES[c]+=('land_type_change','artifact_land','land_creature')
for c in (13559,16142):MATRIX_MODES[c]+=('grave_exile','foreign_grave_exile','grave_return','mill','discard','kindred_instant','token_dies','animated_land_dies')
MATRIX_MODES[13559]+=('spell_copy',)
MATRIX_MODES[16142]+=('reanimate',)
MATRIX_MODES[4045]+=('flying_added','flying_removed','tokens','noncreature_flying','defend_after_attack')
MATRIX_MODES[10872]+=('block_equal','block_greater','aura_loss_before_block','aura_add_before_block')
MATRIX_MODES[15714]+=('short_colorless','mixed_colorless_fee','other_colorless_land')
MATRIX_MODES[19632]+=('gate_zero_attack','gate_one_attack','gate_three_attack','defend_after_attack','one_gate_defend','control_combat','other_gate_name')

def variants(s):return [f'{k}_{p}' for k in ('condition','count_changed',*MATRIX_MODES[s['csvid']]) for p in (0,1)]

class SizeMatrix(MatrixLifecycle,_SizePilotBoard):
 def build(self):
  _SizePilotBoard.build(self);self.matrix_init();self.attachments={};self.land_overrides={};self.flying_added=set();self.source_lignified=False;c,k,p,q=self.csvid,self.mode,self.owner,self.foe
  qual=[r for r in self.objects if r!='source' and self.qualifies(r)]
  if c==10872:
   self.aura_refs=[('growth','own0'),('own_aura','bear'),('foreign_aura','ground')]
   if k=='aura_add_before_block':self.drop('growth');self.aura_refs=self.aura_refs[1:]
   if k in ('zero','one','humility_zero'):
    keep=int(k=='one')
    for r,t in self.aura_refs[keep:]:self.drop(r)
    self.aura_refs=self.aura_refs[:keep]
   if k in ('many','control_other_count'):
    for i in range(2):r=f'extra_aura{i}';self.add(r,'Holy Strength',p if k=='many' else q,'hand');self.aura_refs.append((r,'bear' if k=='many' else 'ground'))
  else:
   if k in ('zero','one','humility_zero','gate_zero_attack','gate_one_attack','one_gate_defend'):
    for r in qual[int(k in ('one','gate_one_attack','one_gate_defend')):]:self.drop(r)
   if k in ('many','control_other_count','gate_three_attack'):
    seat=q if k=='control_other_count' or c==8470 else p;zone='graveyard' if c in (13559,16142) else 'battlefield'
    for i in range(1 if k=='gate_three_attack' else 3):self.add(f'extra{i}',self.member_name(),seat,zone)
  if k=='late_add':self.add('addition',self.member_name() if c not in (10872,13559,16142) else 'Feral Invocation' if c==10872 else 'Boomerang' if c==13559 else 'Murder',q if c==8470 else p,'hand')
  if k=='pending_add':
   n='Feral Invocation' if c==10872 else 'Jump' if c==4045 else 'Boomerang' if c==13559 else 'Murder' if c==16142 else self.member_name();seat=q if c==8470 else p;self.add('addition',n,seat,'hand')
   if c in (5046,8470,15714,19632):self.add('scout','Sakura-Tribe Scout',seat,'battlefield')
  if k in ('late_remove','pending_remove','grave_exile','foreign_grave_exile'):
   if c in (13559,16142):self.add('crypt',"Tormod's Crypt",q if k=='foreign_grave_exile' else p,'battlefield')
   else:self.add('removal','Disenchant' if c==10872 else 'Boomerang',p,'hand')
  if k=='lignify_source':self.add('lignify','Lignify',p,'hand')
  if k=='land_type_change':self.add('type_aura','Evil Presence',p,'hand');self.add('restore_type','Disenchant',p,'hand')
  if k in ('artifact_land','land_creature'):self.add('typed_land','Darksteel Citadel' if k=='artifact_land' else 'Dryad Arbor',q if c==8470 else p,'battlefield')
  if k in ('grave_return','reanimate'):self.add('retrieval','Regrowth' if k=='grave_return' else 'Zombify',p,'hand')
  if k=='kindred_instant':self.add('kindred','Nameless Inversion',p,'graveyard')
  if k=='mill':
   self.add('millstone','Millstone',p,'battlefield');self.add('millcard','Shock' if c==13559 else 'Grizzly Bears',p,'library');s=self.setup.pop();i=next(i for i,z in enumerate(self.setup) if z[1]==p and z[2]==ZONES['library']);self.setup.insert(i,s);self.library[p].remove('millcard');self.library[p].insert(0,'millcard')
  if k=='discard':self.add('discarded','Shock' if c==13559 else 'Grizzly Bears',p,'hand');self.add('discarder','Mind Rot',q,'hand')
  if k=='token_dies':self.add('tokens','Raise the Alarm',p,'hand');self.add('kill_token','Murder',p,'hand')
  if k=='animated_land_dies':self.add('animate','Natural Affinity',p,'hand');self.add('animated_land','Forest',p,'battlefield');self.add('kill_land','Murder',p,'hand')
  if k=='spell_copy':self.add('copied_spell','Shock',p,'hand');self.add('copier','Twincast',p,'hand')
  if k=='flying_added':self.add('jump','Jump',p,'hand')
  if k=='flying_removed':self.add('lignify','Lignify',p,'hand')
  if k=='tokens':self.add('tokens','Midnight Haunting',p,'hand')
  if k=='noncreature_flying':self.add('vehicle','Sky Skiff',q,'battlefield')
  if k in ('block_equal','block_greater'):self.add('block_pump','Burst of Strength' if k=='block_equal' else 'Giant Growth',p,'hand')
  if k in ('aura_loss_before_block','aura_add_before_block'):self.add('block_aura','Disenchant' if k=='aura_loss_before_block' else 'Feral Invocation',p,'hand')
  if k=='keyword_lost' and c==10872:self.add('post_blank_pump','Giant Growth',p,'hand')
  if k=='other_colorless_land':self.add('other_land',"Urza's Mine",p,'battlefield')
  if k=='other_gate_name':self.add('other_gate','Gateway Plaza',p,'battlefield')
  if k in ('defend_after_attack','one_gate_defend') and c==19632:self.add('ground','Hill Giant',q,'battlefield')
  if k=='control_combat':self.drop('foreign1');self.add('control_blocker','Tree of Redemption',p,'battlefield');self.add('control_clear','Murder',q,'hand')
  self.setup_common()
 def member_name(self):return {5046:'Forest',8470:'Taiga',13559:'Shock',4045:'Faerie Swarm',10872:'Holy Strength',16142:'Grizzly Bears',15714:'Wastes',19632:'Azorius Guildgate'}[self.csvid]
 def creature(self,r):return MatrixLifecycle.creature(self,r)
 def land(self,r):return 'Land' in self.type_line(r)
 def subtype(self,r,t):
  if r in self.land_overrides:return t in self.land_overrides[r]
  return MatrixLifecycle.subtype(self,r,t)
 def flies(self,r):return self.creature(r) and not self.humility and r not in self.no_abilities and ('Flying' in self.oracle[self.objects[r]['name']]['keywords'] or r in self.flying_added)
 def gates(self):return sum(o['zone']=='battlefield' and o['player']==self.objects['source']['player'] and self.land(r) and self.subtype(r,'Gate') for r,o in self.objects.items())
 def qualifies(self,r):
  o=self.objects[r];c=self.csvid;p=self.objects['source']['player'];typ=self.type_line(r);own=o['player']==p;bf=o['zone']=='battlefield'
  if c==5046:return bf and own and self.land(r)
  if c==8470:return bf and not own and self.land(r) and 'Basic' not in typ
  if c==13559:return own and o['zone']=='graveyard' and any(t in typ for t in ('Instant','Sorcery'))
  if c==4045:return r!='source' and bf and self.flies(r)
  if c==10872:return bf and self.subtype(r,'Aura')
  if c==16142:return own and o['zone']=='graveyard' and 'Creature' in typ
  if c==15714:return bf and own and self.land(r) and o['name']=='Wastes'
  return bf and own and self.land(r) and self.subtype(r,'Gate')
 def stats(self):
  if self.humility:a=b=1
  elif self.source_lignified:a,b=0,4
  else:
   c=self.csvid;v=sum(bool(self.qualifies(r)) for r in self.objects)
   if c==5046:a=b=v
   elif c in (8470,13559):a,b=v,3
   else:a=b=v+{4045:3,10872:2,16142:1,15714:4,19632:2}[c]
  v=self.counter_bonus+self.pump_bonus;return a+v,b+v
 def vigilance(self):return not self.humility and not self.source_lignified and (self.csvid==4045 or self.csvid==19632 and self.gates()>=2)
 def trample(self):return not self.humility and not self.source_lignified and (self.csvid in (5046,8470,13559,15714) or self.csvid==19632 and self.gates()>=2)
 def cost(self,r):return ([1,0,0,4,0,0] if self.mode=='mixed_colorless_fee' else [5,0,0,0,0,0]) if self.csvid==15714 and self.objects[r]['name']==self.name else _SizePilotBoard.cost(self,r)
 def move(self,r,zone,controller=None):
  super().move(r,zone,controller)
  if zone!='battlefield':
   self.attachments.pop(r,None);self.land_overrides.pop(r,None)
   for a,t in list(self.attachments.items()):
    if t==r and self.objects[a]['zone']=='battlefield':self.move(a,'graveyard')
 def receipts(self,pools=(ZERO,ZERO)):
  from collections import Counter
  start=len(self.steps);super().receipts(pools);counts=Counter((o['player'],self.rows['Swamp']['csvid'] if r in self.land_overrides else self.rows[o['name']]['csvid']) for r,o in self.objects.items() if o['zone']=='battlefield');seen=set()
  for i in range(start,len(self.steps)):
   s=list(self.steps[i])
   if s[0]=='assert_zone_multiplicity' and s[6]==1:pair=s[4],s[7];s[5]=counts[pair];seen.add(pair);self.steps[i]=tuple(s)
  for p,c in sorted(counts.keys()-seen):self.emit('assert_zone_multiplicity',player=p,zone=1,index=c,value=counts[p,c])
 def before_source(self):
  if self.csvid==10872:
   for seat in (self.owner,self.foe):
    if self.current!=seat:self.next_turn()
    for r,t in self.aura_refs:
     if self.objects[r]['player']==seat:self.cast_paid(r,targets=(t,));self.settle();self.enter(r);self.attachments[r]=t;self.done()
   self.next_turn()
  if self.mode=='pending_add' and self.csvid in (5046,8470,15714,19632):self.next_turn();self.next_turn()
  if self.mode=='flying_removed':self.next_turn();self.next_turn()
 def cast_paid(self,r,**kw):
  if r=='source' and self.mode=='mixed_colorless_fee' and self.owner==0:
   for _ in range(4):self.emit('choose_mana',player=0,color=3)
  return super().cast_paid(r,**kw)
 def cleanup_model(self):MatrixLifecycle.cleanup_model(self);self.flying_added.clear()
 def crypt(self,*,response=False):
  p=self.objects['crypt']['player'];self.emit('choose_player',player=p,value=p);self.emit('activate_response' if response else 'activate','crypt',value=1);self.stack+=1;self.emit('assert_stack',value=self.stack);self.emit('assert_choices_consumed');self.settle(response=response);self.move('crypt','graveyard')
  for r,o in self.objects.items():
   if o['player']==p and o['zone']=='graveyard':self.move(r,'exile')
 def add_count(self,*,response=False):
  c,p=self.csvid,self.owner
  if c in (5046,8470,15714,19632):
   seat=self.objects['addition']['player']
   if response:self.emit('activate_response','scout',value=1);self.tapped['scout']=1;self.stack+=1;self.emit('assert_stack',value=self.stack);self.emit('choose_zone_card',player=seat,value=self.rows[self.objects['addition']['name']]['csvid']);self.settle(response=True)
   else:
    if c==8470:self.next_turn()
    self.emit('play_land','addition',value=1)
   self.enter('addition');self.tapped['addition']=int(c==19632);self.observe('addition','tapped',self.tapped['addition'])
  elif c in (13559,16142):self.cast_paid('addition',targets=('own0',),response=response);self.settle(response=response);self.move('addition','graveyard');self.move('own0','hand' if c==13559 else 'graveyard')
  elif c==4045:
   if response:self.cast_paid('addition',targets=('nonqualifying',),response=True);self.settle(response=True);self.move('addition','graveyard');self.flying_added.add('nonqualifying')
   else:self.cast_paid('addition');self.settle();self.enter('addition')
  else:self.cast_paid('addition',targets=('bear',),response=response);self.settle(response=response);self.enter('addition');self.attachments['addition']='bear'
  if not response:self.done()
 def remove_count(self,*,response=False):
  if self.csvid in (13559,16142):self.crypt(response=response)
  else:self.cast_paid('removal',targets=('growth' if self.csvid==10872 else 'own0',),response=response);self.settle(response=response);self.move('removal','graveyard');self.move('growth' if self.csvid==10872 else 'own0','graveyard' if self.csvid==10872 else 'hand');self.account_death()
  if not response:self.done()
 def combat(self,*,clear=False,ground=False,gnarlid_mode=None,mature=True):
  if mature:self.next_turn();self.next_turn()
  c,p,q=self.csvid,self.owner,self.foe
  if clear and c==13559 and not self.humility:self.fund(q,[0,0,0,1,0,0]);self.emit('activate','blocker',value=1);self.wallet[q]=list(ZERO);self.emit('assert_stack',value=1);self.emit('assert_choices_consumed');self.settle();self.done()
  self.emit('begin_attackers');self.emit('attack','source',value=1);self.tapped['source']=int(not self.vigilance());self.emit('finish_attackers');self.settle()
  if gnarlid_mode in ('block_equal','block_greater'):
   self.cast_paid('block_pump',targets=('ground',));self.settle();self.move('block_pump','graveyard');self.observe('ground','power',5 if gnarlid_mode=='block_equal' else 7)
  if gnarlid_mode in ('aura_loss_before_block','aura_add_before_block'):
   target='growth' if gnarlid_mode=='aura_loss_before_block' else 'bear';self.cast_paid('block_aura',targets=(target,));self.settle()
   if gnarlid_mode=='aura_loss_before_block':self.move('block_aura','graveyard');self.move('growth','graveyard')
   else:self.enter('block_aura');self.attachments['block_aura']='bear'
   self.done()
  self.emit('begin_blockers');blocked=clear or ground
  if clear:self.emit('block','blocker',other='source',value=1)
  if ground:self.emit('block','ground',other='source',value=1)
  if gnarlid_mode:
   blocked=gnarlid_mode in ('block_equal','block_greater','aura_loss_before_block','keyword_lost');self.emit('block','ground',other='source',value=int(blocked))
  self.emit('advance_combat')
  if clear:self.cast_paid('clear',targets=('blocker',));self.settle();self.move('clear','graveyard');self.move('blocker','graveyard');self.observe('source','blocked',1);self.done()
  power=self.stats()[0];trample=self.trample();self.emit('combat_damage');self.settle();self.emit('end_combat')
  if ground or gnarlid_mode=='keyword_lost':
   if gnarlid_mode=='keyword_lost':self.move('ground','graveyard');self.source_damage=2
   else:self.move('ground','graveyard');self.move('source','graveyard')
  elif gnarlid_mode in ('block_equal','block_greater','aura_loss_before_block'):self.move('source','graveyard');self.observe('ground','damage',power)
  elif not blocked or trample:self.life[q]-=power
  self.done()
 def created_tokens(self,flying=False):
  self.cast_paid('tokens');self.settle();self.move('tokens','graveyard');n='Spirit' if flying else 'Soldier';refs=self.make_tokens(n,2,1,1,32)
  for r in refs:self.observe(r,'power',1);self.observe(r,'toughness',1)
  return refs
 def control_extra(self):
  if self.mode!='control_combat':return
  self.next_turn();self.next_turn();p=self.foe;self.emit('begin_attackers');self.emit('attack','source',value=1);self.tapped['source']=1;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('block','control_blocker',other='source',value=1);self.emit('advance_combat');self.cast_paid('control_clear',targets=('control_blocker',));self.settle();self.move('control_clear','graveyard');self.move('control_blocker','graveyard');self.observe('source','blocked',1);self.emit('combat_damage');self.settle();self.emit('end_combat');self.done()
 def run(self):
  if self.mode=='short_colorless':
   p=self.owner;self.emit('turn',player=p);self.fund(0,ZERO);self.fund(1,ZERO);self.fund(p,[0,0,0,5,0,0]);self.done();self.emit('cast','source',value=0);self.emit('require_card','source',prop='in_hand',value=1);self.done();return
  MatrixLifecycle.run(self)
 def extra_run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe
  if k=='lignify_source':self.cast_paid('lignify',targets=('source',));self.settle();self.enter('lignify');self.attachments['lignify']='source';self.type_overrides['source']={'Treefolk'};self.no_abilities.add('source');self.source_lignified=True;self.done();return
  if k=='land_type_change':self.cast_paid('type_aura',targets=('own0',));self.settle();self.enter('type_aura');self.attachments['type_aura']='own0';self.land_overrides['own0']={'Swamp'};self.done();self.cast_paid('restore_type',targets=('type_aura',));self.settle();self.move('restore_type','graveyard');self.move('type_aura','graveyard');self.land_overrides.clear();self.done();return
  if k in ('grave_exile','foreign_grave_exile'):self.crypt();self.done();return
  if k in ('grave_return','reanimate'):
   self.emit('choose_zone_card',player=p,value=self.rows[self.objects['grave0']['name']]['csvid']);self.cast_paid('retrieval');self.settle();self.move('retrieval','graveyard')
   if k=='grave_return':self.move('grave0','hand')
   else:self.enter('grave0')
   self.done();return
  if k=='mill':self.fund(p,[2,0,0,0,0,0]);self.emit('choose_player',player=p,value=p);self.emit('activate','millstone',value=1);self.wallet[p]=list(ZERO);self.tapped['millstone']=1;self.emit('assert_stack',value=1);self.emit('assert_choices_consumed');self.settle();self.move('millcard','graveyard');self.move(f'deck{p}_0','graveyard');self.done();return
  if k=='discard':
   self.next_turn();self.emit('discard_policy',value=1);cards=[r for r,o in self.objects.items() if o['player']==p and o['zone']=='hand'];assert len(cards)<=2;self.cast_paid('discarder',player_target=p);self.settle();self.move('discarder','graveyard')
   for r in cards:self.move(r,'graveyard')
   self.done();return
  if k=='token_dies':refs=self.created_tokens();self.done();self.cast_paid('kill_token',targets=(refs[0],));self.settle();self.move('kill_token','graveyard');self.move(refs[0],'ceased');self.done();return
  if k=='animated_land_dies':self.cast_paid('animate');self.settle();self.move('animate','graveyard');self.animated_lands=True;self.done();self.cast_paid('kill_land',targets=('animated_land',));self.settle();self.move('kill_land','graveyard');self.move('animated_land','graveyard');self.done();self.emit('cleanup');self.animated_lands=False;self.done();return
  if k=='spell_copy':self.cast_paid('copied_spell',player_target=q);self.emit('announce_spell','copied_spell');self.cast_paid('copier',response=True);self.emit('choose_player',player=p,value=q);self.settle(response=True);self.move('copied_spell','graveyard');self.move('copier','graveyard');self.life[q]-=4;self.done();return
  if k=='flying_added':self.cast_paid('jump',targets=('nonqualifying',));self.settle();self.move('jump','graveyard');self.flying_added.add('nonqualifying');self.done();self.emit('cleanup');self.cleanup_model();self.done();return
  if k=='flying_removed':
   self.cast_paid('lignify',targets=('own0',));self.settle();self.enter('lignify');self.attachments['lignify']='own0';self.type_overrides['own0']={'Treefolk'};self.no_abilities.add('own0');self.observe('own0','power',0);self.observe('own0','toughness',4);self.emit('begin_attackers');self.emit('attack','own0',value=1);self.tapped['own0']=1;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('block','ground',other='own0',value=1);self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.observe('own0','damage',3);self.observe('ground','damage',0);self.done();return
  if k=='tokens':self.created_tokens(True);self.done();return
  if k in ('keyword_lost','keyword_restored'):
   self.cast_paid('blank');self.settle();self.enter('blank');self.humility=True;self.done()
   if k=='keyword_restored':self.cast_paid('restore',targets=('blank',));self.settle();self.move('restore','graveyard');self.move('blank','graveyard');self.humility=False;self.done()
   if c==10872:
    if k=='keyword_lost':self.next_turn();self.next_turn();self.cast_paid('post_blank_pump',targets=('source',));self.settle();self.move('post_blank_pump','graveyard');self.pump_bonus=3;self.done()
    self.combat(gnarlid_mode=k,mature=k!='keyword_lost');return
   self.combat(clear=c!=4045,ground=c==4045 and k=='keyword_lost');return
  if k in ('combat_unblocked','combat_removed','gate_zero_attack','gate_one_attack','gate_three_attack'):self.combat(clear=k!='combat_unblocked');return
  if k in ('block_equal','block_greater','aura_loss_before_block','aura_add_before_block'):self.combat(gnarlid_mode=k);return
  if k in ('defend_after_attack','one_gate_defend'):
   self.combat();vigilance=self.vigilance();self.next_turn();self.emit('begin_attackers');self.emit('attack','ground',value=1);self.tapped['ground']=1;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('block','source',other='ground',value=int(vigilance));self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat')
   if vigilance:self.move('ground','graveyard');self.source_damage=3
   else:self.life[p]-=3
   self.done()

def Board(c,name,mode,owner,rows,oracle):return (SizeMatrix if mode in MATRIX_MODES[c] else _SizePilotBoard)(c,name,mode,owner,rows,oracle)
def expand(name,c,d,s,selected,rows,oracle):
 out=_SizePilotExpand(name,c,d,s,selected,rows,oracle)
 for r in out:
  if r['_recipe']['variant'].rsplit('_',1)[0] in MATRIX_MODES[c]:
   r['_recipe']['covered_clauses']=d['oracle_text'].splitlines()+['Independent current-controller land/basic/name/Gate, grave card-type, current Flying creature and actual attached Aura counts. Zero/one/many, real changes present/pending, source/lifecycle/control/fees/layers/counters/pump/Humility. True colorless-payment contrasts, real temporary land types retaining names/supertypes, grave return/exile/mill/discard/tokens/animated-land death/transient spell copies, Flying/Trample/Vigilance and lower/equal/greater-power block boundaries.']
   r['_recipe']['untested_components']=['Original32 pilot BODY/FULL rows retained. No synthetic attach/type/name/keyword/count/history/life; real creator-spell token Oracle sets white Spirit1/1 despite shared token printing color. Temporary land active faces are projected only for physical-zone observer, retaining independent logical names/supertypes. Arbitrary multiplayer and discretionary living-blocker damage allocation outside scope.']
 return out
_SizeMatrixOperations=operations
def operations(raw):
 for s in raw:
  if s[0]=='activate_response':yield dict(op=s[0],ref=s[1],value=s[5])
  else:yield from _SizeMatrixOperations([s])
