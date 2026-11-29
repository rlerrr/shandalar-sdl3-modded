"""Whole pinned characteristic creature size rules."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle
FAMILY='activated_power_toughness_switch_rules';PREFIX='ActivatedPowerToughnessSwitchRulesRecipe';SEED=9763
PROFILE=Path(__file__).parent/'data/activated_power_toughness_switch_rules_wave9_profiles.json'
IDS={5768:'discard_one_self_switch',7092:'pay_three_generic_self_switch',8806:'tap_target_creature_switch',7512:'pay_one_red_all_creatures_switch'}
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
  c,p,q=self.csvid,self.owner,self.foe;self.switched=set();self.source_damage=0;self.add('own','Goblin Piker',p,'battlefield');self.add('foreign','Horned Turtle',q,'battlefield');self.add('noncreature','Spellbook',p,'battlefield')
  if c==5768:self.add('discarded','Forest',p,'hand')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def stats(self,r='source'):
  d=self.oracle[self.objects[r]['name']];a,b=int(d['power']),int(d['toughness']);return (b,a) if r in self.switched else (a,b)
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p);self.emit('assert_zone',player=p,zone=1,value=sum(o['zone']=='battlefield' and o['player']==p for o in self.objects.values()))
  for r in ('source','own','foreign'):
   if self.objects[r]['zone']=='battlefield':
    for prop,v in zip(('power','toughness'),self.stats(r)):self.observe(r,prop,v)
  if self.objects['source']['zone']=='battlefield':self.observe('source','tapped',self.tapped['source']);self.observe('source','damage',self.source_damage)
 def next_turn(self):
  assert self.wallet==[list(ZERO),list(ZERO)];self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current);self.switched.clear();self.source_damage=0
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=0
  self.done()
 def enter(self,r):
  self.move(r,'battlefield');self.tapped[r]=0;self.emit('bind_permanent',r,player=self.objects[r]['player'],value=self.rows[self.objects[r]['name']]['csvid'],index=-1);self.emit('require_card',r,prop='in_play',value=1)
 def run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done();self.cast_paid('source');self.settle();self.enter('source');self.done();self.next_turn();self.next_turn()
  fee=[3,0,0,0,0,0] if c==7092 else [1,0,0,0,1,0] if c==7512 else list(ZERO);self.fund(p,fee)
  if c==5768:self.emit('discard_policy',value=1)
  if c==8806:self.emit('choose_target','own',player=p)
  self.emit('activate','source',value=1);self.wallet[p]=list(ZERO)
  if c==5768:self.move('discarded','graveyard')
  if c==8806:self.tapped['source']=1
  self.emit('assert_stack',value=1);self.emit('assert_choices_consumed');self.state();self.settle();self.switched.update(('source','own','foreign') if c==7512 else ('own',) if c==8806 else ('source',));self.done()
  if k=='count_changed':self.emit('cleanup');self.switched.clear();self.done();self.next_turn();self.next_turn()
  r='own' if c==8806 else 'source';power=self.stats(r)[0];self.emit('begin_attackers');self.emit('attack',r,value=1);self.tapped[r]=1;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.life[q]-=power;self.done()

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
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines()+['Pilot actually casts and matures source, then pays exact discardONEcard/noMana,3generic, TAP/target or1R cost. Costs and choices checked before real resolution; independent printed bases switch once untilEOT, optional actual cleanup restores them, real subsequent attack deals actual switched or restored power. Merfolk shared Dwarven callback retains2U Merfolk identity. Mannichi global source/own/opponent unequal P/T, physical noncreature exclusion, both-seat exact mana/zone/library/life receipts.'],untested_components=['Full batch063 expansion-plan obligations before enrollment. No synthetic switch/discard/type/keyword/life/history.'])))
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


_SwitchPilotBoard=Board
_SwitchPilotExpand=expand
COMMON=('source_paid','source_countered','source_short_generic','fresh','tapped','offturn','repeat_twice','repeat_three','repeat_cleanup','ability_countered','source_lost_pending','source_bounced_pending','source_bounced_after','source_destroyed_after','source_exiled_after','source_replayed_after','counter_before','counter_after','pump_before','pump_after','unequal_before','unequal_after','aura_before','aura_after','humility_before','humility_after','humility_restore','lignify_before','lignify_after','cleanup','next_turn','combat','other_switch_before','other_switch_after','negative_toughness','zero_toughness','control_return','respond_to_pump')
MATRIX_MODES={c:COMMON for c in IDS}
for c in (5768,8806,7512):MATRIX_MODES[c]+=('source_short_color',)
MATRIX_MODES[5768]+=('empty_hand','discard_pending_cost')
MATRIX_MODES[7092]+=('short_activation','colored_generic')
MATRIX_MODES[7512]+=('short_activation','wrong_activation_color','global_protected','entry_pending','entry_after','foreign_lost_pending','noncreature','animate_before','animate_after')
MATRIX_MODES[8806]+=('target_self','target_foreign','target_probes','target_lost_pending','target_protected_pending','repeat_untap','tapped_again_denied')

def variants(s):return [f'{k}_{p}' for k in ('condition','count_changed',*MATRIX_MODES[s['csvid']]) for p in (0,1)]

class SwitchMatrix(MatrixLifecycle,_SwitchPilotBoard):
 def build(self):
  _SwitchPilotBoard.build(self);self.matrix_init();self.mods={};self.counters={};self.auras={};self.blanked=set();self.frogs=set();self.scimitar=False;self.switched=set();self.ability_target='own';self.valid_ref=True;c,k,p,q=self.csvid,self.mode,self.owner,self.foe
  if k=='empty_hand':self.drop('discarded')
  if c==5768 and k in ('repeat_twice','repeat_three','repeat_cleanup'):
   for i in range(1,3 if k=='repeat_three' else 2):self.add('fuel'+str(i),'Forest',p,'hand')
  if k=='source_countered':self.add('counter','Counterspell',q,'hand')
  if k in ('tapped','repeat_untap','tapped_again_denied') or c==8806 and k in ('repeat_twice','repeat_three','repeat_cleanup'):self.add('untapper','Twiddle',p,'hand')
  if c==8806 and k=='repeat_three':self.add('untapper2','Twiddle',p,'hand')
  if k=='ability_countered':self.add('answer','Bind',q,'hand')
  if k in ('source_lost_pending','source_bounced_pending','source_bounced_after','source_destroyed_after','source_exiled_after','source_replayed_after'):self.add('answer','Murder' if k in ('source_lost_pending','source_destroyed_after') else 'Swords to Plowshares' if k=='source_exiled_after' else 'Boomerang',q,'hand')
  if k=='respond_to_pump':self.add('parent_pump','Giant Growth',q,'hand')
  if k=='target_lost_pending':self.add('answer','Boomerang',q,'hand')
  if k=='target_protected_pending':self.add('answer',"Ranger's Guile",q,'hand');self.ability_target='foreign'
  if k=='foreign_lost_pending':self.add('answer','Boomerang',q,'hand')
  if k in ('counter_before','counter_after'):self.add('layer','Burst of Strength',p,'hand')
  if k in ('pump_before','pump_after'):self.add('layer','Giant Growth',p,'hand')
  if k in ('unequal_before','unequal_after'):self.add('layer','Fists of the Anvil',p,'hand')
  if k in ('aura_before','aura_after'):self.add('layer','Holy Strength',p,'hand')
  if k.startswith('humility_'):self.add('blank','Humility',p,'hand')
  if k=='humility_restore':self.add('restore','Disenchant',q if c==5768 else p,'hand')
  if k in ('lignify_before','lignify_after'):self.add('blank','Lignify',p,'hand')
  if k in ('other_switch_before','other_switch_after'):self.add('other_switch','Twisted Image',p,'hand')
  if k=='negative_toughness':self.add('layer','Disfigure',p,'hand');self.ability_target='foreign' if c==8806 else 'own'
  if k=='zero_toughness':self.add('layer','Shrivel',p,'hand');self.ability_target='foreign' if c==8806 else 'own'
  if k=='control_return':self.add('theft','Confiscate',q,'hand');self.add('restore','Disenchant',p,'hand')
  if k=='control_return' and c==5768:self.add('foreign_fuel','Forest',q,'hand')
  if k=='global_protected':self.add('hexproof','Troll Ascetic',q,'battlefield');self.add('shroud','Kodama of the North Tree',q,'battlefield')
  if k in ('entry_pending','entry_after'):self.add('addition','Hussar Patrol',q if k=='entry_pending' else p,'hand')
  if k in ('animate_before','animate_after'):self.add('scimitar','Ensouled Scimitar',p,'battlefield')
  if k=='target_self':self.ability_target='source'
  if k=='target_foreign':self.ability_target='foreign'
 def type_line(self,r):return ('Artifact Creature — Spirit' if r=='scimitar' and self.scimitar else self.oracle[self.objects[r]['name']]['type_line'])
 def is_creature(self,r):return 'Creature' in self.type_line(r)
 def stats(self,r='source'):
  d=self.oracle[self.objects[r]['name']];a,b=(int(d[k]) for k in ('power','toughness')) if 'power' in d else (1,5)
  if self.humility:a=b=1
  elif r in self.blanked:a,b=0,4
  elif r in self.frogs:a=b=1
  elif r=='scimitar' and self.scimitar:a,b=1,5
  x,y=self.mods.get(r,(0,0));n=self.counters.get(r,0);a+=x+n;b+=y+n
  for aura,target in self.auras.items():
   if target==r and self.objects[aura]['zone']=='battlefield' and self.objects[aura]['name']=='Holy Strength':a+=1;b+=2
  return (b,a) if r in self.switched else (a,b)
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p);self.emit('assert_zone',player=p,zone=1,value=sum(o['zone']=='battlefield' and o['player']==p for o in self.objects.values()))
  for r,o in self.objects.items():
   if o['zone']!='battlefield' or not self.is_creature(r):continue
   vals=dict(zip(('power','toughness'),self.stats(r)))
   if r=='source':vals.update(tapped=self.tapped[r],damage=self.source_damage,plus1_counters=self.counters.get(r,0))
   for prop,v in vals.items():
    if r=='source' and not self.valid_ref:self.emit('assert_matching_permanents',player=o['player'],index=self.csvid,prop=prop,value=v)
    else:self.observe(r,prop,v)
 def move(self,r,zone,controller=None):
  super().move(r,zone,controller)
  if zone!='battlefield':
   self.switched.discard(r);self.mods.pop(r,None);self.counters.pop(r,None);self.blanked.discard(r);self.frogs.discard(r)
   for a,t in list(self.auras.items()):
    if t==r and self.objects[a]['zone']=='battlefield':self.move(a,'graveyard')
 def account_deaths(self):
  for r,o in list(self.objects.items()):
   if o['zone']=='battlefield' and self.is_creature(r) and self.stats(r)[1]<=0:self.move(r,'graveyard')
 def cleanup_model(self):self.switched.clear();self.mods.clear();self.frogs.clear();self.source_damage=0;self.scimitar=False;self.account_deaths()
 def next_turn(self):
  assert self.wallet==[list(ZERO),list(ZERO)];self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current);self.cleanup_model()
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=0
  self.done()
 def activation_fee(self):return [3,0,0,0,0,0] if self.csvid==7092 else [1,0,0,0,1,0] if self.csvid==7512 else list(ZERO)
 def activation(self,*,actor=None,target=None,expected=True,settle=True,response=False,fuel='discarded',fee=None):
  c=self.csvid;p=self.objects['source']['player'] if actor is None else actor;target=self.ability_target if target is None else target;self.fund(p,self.activation_fee() if fee is None else fee)
  if c==5768:self.emit('discard_policy',value=1)
  if c==7092 and self.mode=='colored_generic' and p==0:
   for _ in range(3):self.emit('choose_mana',player=p,color=3)
  if c==8806 and expected:self.emit('choose_target',target,player=p)
  self.emit('activate_response' if response else 'activate','source',value=int(expected))
  if not expected:self.emit('assert_stack',value=0);self.emit('assert_choices_consumed');self.done();return
  self.wallet[p]=list(ZERO);self.stack+=1
  if c==5768:self.move(fuel,'graveyard')
  if c==8806:self.tapped['source']=1
  self.emit('assert_stack',value=self.stack);self.emit('assert_choices_consumed');self.state()
  if settle:self.settle(response=response);self.apply_switch(target);self.done()
 def apply_switch(self,target=None):
  refs=[r for r,o in self.objects.items() if o['zone']=='battlefield' and self.is_creature(r)] if self.csvid==7512 else [target or self.ability_target] if self.csvid==8806 else ['source']
  for r in refs:
   if self.objects[r]['zone']=='battlefield':
    if r in self.switched:self.switched.remove(r)
    else:self.switched.add(r)
  self.account_deaths()
 def layer_target(self):return 'foreign' if self.mode in ('negative_toughness','zero_toughness') and self.csvid in (7512,8806) else self.ability_target if self.csvid==8806 else 'source'
 def layer(self):
  k=self.mode;r=self.layer_target();self.cast_paid('layer',targets=() if k=='zero_toughness' else (r,));self.settle()
  if k.startswith('aura_'):self.enter('layer');self.auras['layer']=r
  else:
   self.move('layer','graveyard')
   if k.startswith('counter_'):self.counters[r]=self.counters.get(r,0)+1;self.tapped[r]=0
   elif k=='zero_toughness':
    for ref,o in self.objects.items():
     if o['zone']=='battlefield' and self.is_creature(ref):self.mods[ref]=(-1,-1)
   else:self.mods[r]=(-2,-2) if k=='negative_toughness' else (4,0) if k.startswith('unequal_') else (3,3)
  self.account_deaths();self.done()
 def blank(self):
  self.cast_paid('blank',targets=() if self.mode.startswith('humility_') else (self.layer_target(),));self.settle();self.move('blank','battlefield');self.tapped['blank']=0
  if self.mode.startswith('humility_'):self.humility=True
  else:self.blanked.add(self.layer_target());self.auras['blank']=self.layer_target()
  self.account_deaths()
  if self.objects['blank']['zone']=='battlefield':self.emit('bind_permanent','blank',player=self.objects['blank']['player'],value=self.rows[self.objects['blank']['name']]['csvid'],index=-1)
  self.done()
 def other_switch(self):
  r=self.layer_target();self.cast_paid('other_switch',targets=(r,));self.settle();self.move('other_switch','graveyard');self.draw(self.owner,1)
  if r in self.switched:self.switched.remove(r)
  else:self.switched.add(r)
  self.account_deaths();self.done()
 def priority_answer(self,ref,targets=()):
  actor=self.objects[ref]['player']
  if actor==1:self.cast_paid(ref,targets=targets)
  else:
   self.fund(actor,self.cost(ref));self.emit('choose_priority',ref,player=actor)
   for t in targets:self.emit('choose_target',t,player=actor)
  self.settle();self.wallet[actor]=list(ZERO)
 def untap_source(self,ref='untapper'):
  self.cast_paid(ref,targets=('source',));self.emit('choose_dialog',player=self.objects[ref]['player'],value=1);self.settle();self.move(ref,'graveyard');self.tapped['source']=0;self.done()
 def animate_scimitar(self):
  p=self.objects['scimitar']['player'];self.fund(p,[3,0,0,0,0,0]);self.emit('choose_activation_mode','scimitar',player=p,prop='Animate',value=1,index=0);self.emit('activate','scimitar',value=1);self.emit('require_activation_mode',value=1);self.wallet[p]=list(ZERO);self.emit('assert_stack',value=1);self.settle();self.scimitar=True;self.done()
 def combat(self):
  r=self.ability_target if self.csvid==8806 else 'source';p=self.objects[r]['player'];power=max(0,self.stats(r)[0]);self.emit('begin_attackers');self.emit('attack',r,value=1);self.tapped[r]=1;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.life[1-p]-=power;self.done()
 def run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if k.startswith('source_short_'):
   fee=self.cost('source');fee[0 if k.endswith('generic') else next(i for i in range(1,6) if fee[i])]-=1;self.fund(p,fee);self.emit('cast','source',value=0);self.emit('require_card','source',prop='in_hand',value=1);self.done();return
  self.cast_paid('source')
  if k=='source_countered':self.cast_paid('counter',response=True);self.settle(response=True);self.move('counter','graveyard');self.move('source','graveyard');self.done();return
  self.settle();self.enter('source');self.done()
  if k=='source_paid':return
  if k!='fresh':self.next_turn();self.next_turn()
  if k=='offturn':self.next_turn()
  if k=='fresh':self.activation(expected=c!=8806);return
  if k=='empty_hand':self.activation(expected=False);return
  if k in ('short_activation','wrong_activation_color'):
   fee=self.activation_fee();fee[0]-=int(k=='short_activation')
   if k=='wrong_activation_color':fee[4]=0;fee[2]=1
   self.activation(expected=False,fee=fee);return
  if k=='colored_generic':self.activation(fee=[0,0,0,3,0,0]);return
  if k=='tapped':
   self.cast_paid('untapper',targets=('source',));self.emit('choose_dialog',player=p,value=0);self.settle();self.move('untapper','graveyard');self.tapped['source']=1;self.done();self.activation(expected=c!=8806);return
  if k=='target_probes':
   for r,v in (('source',1),('own',1),('foreign',1),('noncreature',0)):self.emit('probe_activation_target','source',other=r,value=v,index=-1)
   self.activation();return
  if k=='control_return':
   self.next_turn();self.cast_paid('theft',targets=('source',));self.settle();self.enter('theft');self.objects['source']['player']=q;self.valid_ref=False;self.done();self.emit('bind_permanent','source',player=q,value=c,index=-1);self.valid_ref=True;self.next_turn();self.next_turn();self.activation(actor=q,fuel='foreign_fuel' if c==5768 else 'discarded');self.cast_paid('restore',targets=('theft',));self.settle();self.move('restore','graveyard');self.move('theft','graveyard');self.objects['source']['player']=p;self.valid_ref=False;self.done();self.emit('bind_permanent','source',player=p,value=c,index=-1);self.valid_ref=True;return
  if k.endswith('_before') and k.split('_')[0] in ('counter','pump','unequal','aura') or k in ('negative_toughness','zero_toughness'):self.layer()
  if k in ('humility_before','lignify_before'):self.blank();self.activation(expected=k=='lignify_before' and c==8806);return
  if k=='other_switch_before':self.other_switch()
  if k=='animate_before':self.animate_scimitar()
  if k=='respond_to_pump':
   self.cast_paid('parent_pump',targets=('foreign',));self.activation(settle=False,response=True);self.settle(response=True);self.move('parent_pump','graveyard');self.mods['foreign']=(3,3);self.apply_switch();self.done();return
  if k in ('ability_countered','source_lost_pending','source_bounced_pending','target_lost_pending','target_protected_pending','entry_pending','foreign_lost_pending','discard_pending_cost'):
   self.activation(settle=False)
   if k=='discard_pending_cost':self.settle();self.apply_switch();self.done();return
   target='source' if k.startswith('source_') else 'own' if k=='target_lost_pending' else 'foreign'
   if k=='entry_pending':self.priority_answer('addition');self.enter('addition')
   else:
    self.priority_answer('answer',() if k=='ability_countered' else (target,));self.move('answer','graveyard')
    if k=='ability_countered':self.draw(q,1);self.done();return
    if k=='target_protected_pending':self.mods['foreign']=(1,1)
    else:self.move(target,'graveyard' if k=='source_lost_pending' else 'hand')
   if k!='target_protected_pending':self.apply_switch()
   self.done();return
  self.activation()
  if k in ('repeat_twice','repeat_three','repeat_cleanup','repeat_untap','tapped_again_denied'):
   if k=='tapped_again_denied':self.activation(expected=False);return
   for i in range(1,3 if k=='repeat_three' else 2):
    if c==8806:self.untap_source('untapper2' if i==2 else 'untapper')
    self.activation(fuel='fuel'+str(i))
   if k=='repeat_cleanup':self.emit('cleanup');self.cleanup_model();self.done()
   return
  if k in ('source_bounced_after','source_destroyed_after','source_exiled_after','source_replayed_after'):
   power=max(0,self.stats()[0]);self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard')
   if k=='source_exiled_after':self.life[p]+=power
   self.move('source','graveyard' if k=='source_destroyed_after' else 'exile' if k=='source_exiled_after' else 'hand');self.done()
   if k=='source_replayed_after':self.emit('bind_hand','source',player=p,value=c,index=-1);self.cast_paid('source');self.settle();self.enter('source');self.done()
   return
  if k.endswith('_after') and k.split('_')[0] in ('counter','pump','unequal','aura'):self.layer();return
  if k in ('humility_after','humility_restore','lignify_after'):
   self.blank()
   if k=='humility_restore':self.cast_paid('restore',targets=('blank',));self.settle();self.move('restore','graveyard');self.move('blank','graveyard');self.humility=False;self.done()
   return
  if k=='other_switch_after':self.other_switch();return
  if k in ('cleanup','next_turn'):
   if k=='cleanup':self.emit('cleanup');self.cleanup_model();self.done()
   else:self.next_turn()
   return
  if k=='entry_after':self.cast_paid('addition');self.settle();self.enter('addition');self.done();return
  if k=='animate_after':self.animate_scimitar();return
  if k=='combat':self.combat()

def Board(c,name,mode,owner,rows,oracle):return (SwitchMatrix if mode in MATRIX_MODES[c] else _SwitchPilotBoard)(c,name,mode,owner,rows,oracle)

def expand(name,c,d,s,selected,rows,oracle):
 out=_SwitchPilotExpand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if row['_recipe']['variant'].rsplit('_',1)[0] in MATRIX_MODES[c]:
   row['_recipe']['covered_clauses']=d['oracle_text'].splitlines()+['Actual discard/mana/tap/global switch, costs before resolution and retained after counter, repeat parity, fresh/tapped/offturn/short/wrong-color restrictions, exact self/own/foreign/protected/current creature scopes. Committed ability counter and pending target/source changes; present-at-resolution versus later creatures, source lifecycle/control, real unequal modifiers/Auras/counters/base setting/other switch order, zero/negative toughness death and correct EOT expiry/actual combat.']
   row['_recipe']['untested_components']=['All16 pilot002 literal BODY/FULL rows retained; pilot0018 invalid post-cleanup phase inputs never executed. No synthetic switches/types/counters/life/history; no missing/unimplemented witnesses. Stifle/Trickbind absent pinned Oracle; actual Bind used. Arbitrary multiplayer and discretionary AI combat allocation outside scope.']
 return out

_SwitchOperations=operations
def operations(raw):
 for s in raw:
  if s[0]=='activate_response':yield dict(op=s[0],ref=s[1],value=s[5])
  elif s[0]=='probe_activation_target':yield dict(op=s[0],ref=s[1],other=s[2],value=s[5],index=s[7])
  else:yield from _SwitchOperations([s])
