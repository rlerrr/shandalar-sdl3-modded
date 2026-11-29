"""Whole pinned characteristic creature size rules."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle
FAMILY='hybrid_creature_payment_and_combat_rules';PREFIX='HybridCreaturePaymentAndCombatRulesRecipe';SEED=9864
PROFILE=Path(__file__).parent/'data/hybrid_creature_payment_and_combat_rules_wave9_profiles.json'
IDS={7780:'single_hybrid_first_strike',1421:'triple_hybrid_swampwalk_forestwalk',9571:'double_hybrid_cannot_block_or_be_blocked',9757:'triple_hybrid_self_switch_with_hybrid_activation'}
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





















COLORS={'B':1,'U':2,'G':3,'R':4,'W':5}
PAYS={7780:('R','W',1),1421:('B','G',3),9571:('U','B',2),9757:('U','R',3)}
class Board(Ledger):
 def build(self):
  c,p,q=self.csvid,self.owner,self.foe;self.swapped=False;self.source_damage=0;self.damage={};self.add('own','Grizzly Bears',p,'battlefield');self.add('foe','Goblin Piker' if c==7780 else 'Horned Turtle',q,'battlefield')
  if c==1421:self.add('walk_land','Forest' if self.mode=='condition' else 'Swamp',q,'battlefield')
  if c==9571:self.add('untapper','Twiddle',p,'hand')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def pay_color(self):return PAYS[self.csvid][int(self.mode=='count_changed')]
 def cost(self,r):
  if r=='source':fee=list(ZERO);fee[COLORS[self.pay_color()]]=PAYS[self.csvid][2];return fee
  return cost_from_oracle(self.oracle[self.objects[r]['name']])
 def stats(self,r='source'):
  d=self.oracle[self.objects[r]['name']];a,b=int(d['power']),int(d['toughness']);return (b,a) if r=='source' and self.swapped else (a,b)
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p);self.emit('assert_zone',player=p,zone=1,value=sum(o['zone']=='battlefield' and o['player']==p for o in self.objects.values()))
  for r in ('source','own','foe'):
   if self.objects[r]['zone']=='battlefield':
    for prop,v in zip(('power','toughness','tapped','damage'),(*self.stats(r),self.tapped[r],self.damage.get(r,0))):self.observe(r,prop,v)
  if self.objects['source']['zone']=='battlefield':self.observe('source','color',sum(1<<COLORS[x] for x in self.oracle[self.name]['colors']))
 def next_turn(self):
  assert self.wallet==[list(ZERO),list(ZERO)];self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current);self.swapped=False;self.damage.clear()
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=0
  self.done()
 def enter(self,r):
  self.move(r,'battlefield');self.tapped[r]=0;self.emit('bind_permanent',r,player=self.objects[r]['player'],value=self.rows[self.objects[r]['name']]['csvid'],index=-1);self.emit('require_card',r,prop='in_play',value=1)
 def run(self):
  c,p,q=self.csvid,self.owner,self.foe;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done();self.cast_paid('source');self.settle();self.enter('source');self.done();self.next_turn();self.next_turn()
  if c==9757:
   fee=list(ZERO);fee[COLORS[self.pay_color()]]=1;self.fund(p,fee);self.emit('activate','source',value=1);self.wallet[p]=list(ZERO);self.emit('assert_stack',value=1);self.emit('assert_choices_consumed');self.settle();self.swapped=True;self.done()
  self.emit('begin_attackers');self.emit('attack','source',value=1);self.tapped['source']=1;self.emit('finish_attackers');self.settle();self.emit('begin_blockers')
  if c in (7780,1421,9571):self.emit('block','foe',other='source',value=int(c==7780))
  self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat')
  if c==7780:self.move('foe','graveyard')
  else:self.life[q]-=self.stats()[0]
  self.done()
  if c==9571:
   self.next_turn();self.cast_paid('untapper',targets=('source',));self.emit('choose_dialog',player=p,value=1);self.settle();self.move('untapper','graveyard');self.tapped['source']=0;self.done();self.emit('begin_attackers');self.emit('attack','foe',value=1);self.tapped['foe']=1;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('block','source',other='foe',value=0);self.emit('block','own',other='foe',value=1);self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.damage['own']=1;self.damage['foe']=2;self.done()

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
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines()+['Pilot actual two uniquely payable single-color hybrid source paths and both Crag Puca activation paths. Correct printed P/T and BOTH printed colors remain independent of payment. Boros first-strike1/1 kills real2/1 before retaliation, survives damage0; Hag3/2 denies ground blocks separately with opposingForest orSwamp; Ink2/1 actually attacks through deniedblock then real Twiddle untaps it, actual opposingTurtleattack cannotbe blocked by Ink while ownBear legallyblocks/takes1 and deals2; Puca paysactual1Uor1R, becomes4/2 and reallyattacks4. Exact physical fees/ownerzones/controller/library/life are independent.'],untested_components=['Full batch064 expansion-plan obligations before enrollment. No invented hybrid payment dialog, partial Oracle or fake rule state.'])))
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


_HybridPilotBoard=Board
_HybridPilotExpand=expand
class _PucaWorld(_HybridPilotBoard):
 def build(self):
  p,q=self.owner,self.foe;self.source_damage=0;self.add('own','Goblin Piker',p,'battlefield');self.add('foreign','Horned Turtle',q,'battlefield');self.add('noncreature','Spellbook',p,'battlefield')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def cost(self,r):
  if r!='source':return cost_from_oracle(self.oracle[self.objects[r]['name']])
  fee=list(ZERO)
  if self.mode=='source_other':fee[4]=3
  elif self.mode=='source_mixed':fee[2]=1;fee[4]=2
  elif self.mode=='source_mixed_other':fee[2]=2;fee[4]=1
  else:fee[2]=3
  return fee
_SwitchPilotBoard=_PucaWorld

class _PucaSwitch(MatrixLifecycle,_SwitchPilotBoard):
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


COMMON=('paid','payment_other','payment_mixed','source_short','source_wrong_color','source_colorless','source_countered','source_bounced','source_replayed','source_destroyed','source_exiled','counter_layer','pump_expiry','humility','humility_restore','lignify','recolor','control_return','control_combat','attack_unblocked','attack_blocked','defend','defend_fresh','defend_tapped','keyword_lost_attack','keyword_restored_attack','keyword_lost_defend','lignify_keyword')
MATRIX_MODES={c:COMMON for c in (7780,1421,9571)}
MATRIX_MODES[7780]=tuple(k for k in MATRIX_MODES[7780] if k!='payment_mixed')
MATRIX_MODES[7780]+=('first_strike_peer','first_strike_peer_defend')
MATRIX_MODES[1421]+=('no_walk_land','forest_only','swamp_only','both_walk_lands','own_land_only','nonbasic_forest','nonbasic_swamp','land_type_removed','land_type_union','remove_before_block','add_before_block','defend_own_land')
MATRIX_MODES[9571]+=('lost_unblockable','lost_cannot_block','restored_unblockable','restored_cannot_block')
MATRIX_MODES[9757]=('source_paid','source_countered','source_short_color','source_wrong_color','source_other','source_mixed','source_mixed_other','activation_other','fresh','tapped','offturn','repeat_twice','repeat_three','repeat_cleanup','ability_countered','source_lost_pending','source_bounced_pending','source_bounced_after','source_destroyed_after','source_exiled_after','source_replayed_after','counter_before','counter_after','pump_before','pump_after','unequal_before','unequal_after','aura_before','aura_after','humility_before','humility_after','humility_restore','lignify_before','lignify_after','cleanup','next_turn','combat','other_switch_before','other_switch_after','negative_toughness','zero_toughness','control_return','respond_to_pump','short_activation','wrong_activation_color')

def variants(s):return [f'{k}_{p}' for k in ('condition','count_changed',*MATRIX_MODES[s['csvid']]) for p in (0,1)]

class PucaMatrix(_PucaSwitch):
 def build(self):
  super().build()
  if self.mode in ('negative_toughness','zero_toughness'):
   name='Last Gasp' if self.mode=='negative_toughness' else 'Disfigure';self.objects['layer']['name']=name;self.setup=[(r,p,z,self.rows[name]['csvid'] if r=='layer' else i,f) for r,p,z,i,f in self.setup]
 def activation_fee(self):
  fee=list(ZERO);fee[4 if self.mode=='activation_other' else 2]=1;return fee
 def layer(self):
  if self.mode not in ('negative_toughness','zero_toughness'):return super().layer()
  self.cast_paid('layer',targets=('source',));self.settle();self.move('layer','graveyard');v=-3 if self.mode=='negative_toughness' else -2;self.mods['source']=(v,v);self.account_deaths();self.done()
 def state(self):
  super().state()
  if self.objects['source']['zone']=='battlefield':
   if self.valid_ref:self.observe('source','color',20)
   else:self.emit('assert_matching_permanents',player=self.objects['source']['player'],index=self.csvid,prop='color',value=20)
 def run(self):
  if self.mode in ('short_activation','wrong_activation_color','source_wrong_color'):
   p=self.owner;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
   if self.mode=='source_wrong_color':self.fund(p,[0,0,0,3,0,0]);self.emit('cast','source',value=0);self.emit('require_card','source',prop='in_hand',value=1);self.done();return
   self.cast_paid('source');self.settle();self.enter('source');self.done();self.activation(expected=False,fee=[0,0,0,int(self.mode=='wrong_activation_color'),0,0]);return
  return super().run()

class HybridMatrix(MatrixLifecycle,_HybridPilotBoard):
 def build(self):
  _HybridPilotBoard.build(self);self.matrix_init();self.damage={};self.auras={};self.lignified=False;self.land_types={};c,k,p,q=self.csvid,self.mode,self.owner,self.foe
  if k=='source_countered':self.add('counter','Counterspell',q,'hand')
  if k in ('source_bounced','source_replayed','source_destroyed','source_exiled'):self.add('answer','Murder' if k=='source_destroyed' else 'Swords to Plowshares' if k=='source_exiled' else 'Boomerang',q,'hand')
  if k in ('counter_layer','first_strike_peer','first_strike_peer_defend'):self.add('layer','Burst of Strength',p,'hand')
  if k=='pump_expiry':self.add('layer','Giant Growth',p,'hand')
  if k in ('humility','humility_restore','keyword_lost_attack','keyword_restored_attack','keyword_lost_defend','lost_unblockable','lost_cannot_block','restored_unblockable','restored_cannot_block'):self.add('blank','Humility',p,'hand')
  if k in ('humility_restore','keyword_restored_attack','restored_unblockable','restored_cannot_block'):self.add('restore','Disenchant',p,'hand')
  if k in ('lignify','lignify_keyword'):self.add('blank','Lignify',p,'hand')
  if k=='lignify_keyword':self.add('aura','Holy Strength',p,'hand')
  if k=='recolor':self.add('lens','Distorting Lens',p,'battlefield') if c==9571 and p==1 else self.add('lace','Thoughtlace',p,'hand')
  if k.startswith('control_'):self.add('theft','Confiscate',q,'hand');self.add('restore','Disenchant',p,'hand')
  if k=='defend_tapped' and c!=9571:self.add('untapper','Twiddle',p,'hand')
  if k in ('first_strike_peer','first_strike_peer_defend'):self.rename('foe','Boros Swiftblade')
  if c==1421:
   if k in ('no_walk_land','own_land_only','add_before_block','attack_blocked'):self.drop('walk_land')
   if k in ('own_land_only','defend_own_land','control_combat'):self.add('own_walk_land','Forest',p,'battlefield')
   if k in ('forest_only','land_type_removed','land_type_union','remove_before_block'):self.rename('walk_land','Forest')
   if k=='nonbasic_forest':self.rename('walk_land','Taiga')
   if k=='nonbasic_swamp':self.rename('walk_land','Badlands')
   if k=='both_walk_lands':self.add('other_walk_land','Forest',q,'battlefield')
   if k in ('land_type_removed','land_type_union','remove_before_block'):
    self.add('land_change','Evil Presence' if k=='land_type_union' else 'Spreading Seas',p,'hand');self.add('land_restore','Disenchant',p,'hand')
   if k=='add_before_block':self.add('land_addition','Forest',q,'hand');self.add('scout','Sakura-Tribe Scout',q,'battlefield')
   if 'own_walk_land' in self.objects:self.tapped['own_walk_land']=1
 def rename(self,r,name):
  self.objects[r]['name']=name;self.setup=[(a,p,z,self.rows[name]['csvid'] if a==r else i,f) for a,p,z,i,f in self.setup]
 def cost(self,r):
  if r!='source':return cost_from_oracle(self.oracle[self.objects[r]['name']])
  a,b,n=PAYS[self.csvid];fee=list(ZERO)
  if self.mode=='payment_other':fee[COLORS[b]]=n
  elif self.mode=='payment_mixed' and n>1:fee[COLORS[a]]=1;fee[COLORS[b]]=n-1
  else:fee[COLORS[a]]=n
  return fee
 def stats(self,r='source'):
  o=self.oracle[self.objects[r]['name']];a,b=int(o['power']),int(o['toughness'])
  if self.humility:a=b=1
  elif r=='source' and self.lignified:a,b=0,4
  if r=='source':a+=self.counter_bonus+self.pump_bonus;b+=self.counter_bonus+self.pump_bonus
  for aura,target in self.auras.items():
   if target==r and self.objects[aura]['zone']=='battlefield' and self.objects[aura]['name']=='Holy Strength':a+=1;b+=2
  return a,b
 def active(self):return not self.humility and not self.lignified
 def first(self,r):return not self.humility and not (r=='source' and self.lignified) and any(k in self.oracle[self.objects[r]['name']]['keywords'] for k in ('First strike','Double strike'))
 def double(self,r):return not self.humility and not (r=='source' and self.lignified) and 'Double strike' in self.oracle[self.objects[r]['name']]['keywords']
 def walks(self,defender):
  return self.csvid==1421 and self.active() and any(o['zone']=='battlefield' and o['player']==defender and 'Land' in self.oracle[o['name']]['type_line'] and bool(self.land_types.get(r,set(self.oracle[o['name']]['type_line'].split(' — ',1)[-1].split()))&{'Forest','Swamp'}) for r,o in self.objects.items())
 def unblockable(self,defender):return self.active() and self.csvid==9571 or self.walks(defender)
 def can_block_source(self):return not(self.csvid==9571 and self.active()) and not self.tapped['source']
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p);self.emit('assert_zone',player=p,zone=1,value=sum(o['zone']=='battlefield' and o['player']==p for o in self.objects.values()))
  for r in ('source','own','foe','scout'):
   if self.objects.get(r,{}).get('zone')!='battlefield':continue
   vals=dict(zip(('power','toughness'),self.stats(r)));vals.update(tapped=self.tapped[r],damage=self.damage.get(r,0))
   if r=='source':vals['plus1_counters']=self.counter_bonus
   for prop,v in vals.items():
    if r=='source' and not self.valid_ref:self.emit('assert_matching_permanents',player=self.objects[r]['player'],index=self.csvid,prop=prop,value=v)
    else:self.observe(r,prop,v)
  if self.objects['source']['zone']=='battlefield':
   color=sum(1<<COLORS[x] for x in self.color_overrides.get('source',self.oracle[self.name]['colors']))
   if self.valid_ref:self.observe('source','color',color)
   else:self.emit('assert_matching_permanents',player=self.objects['source']['player'],index=self.csvid,prop='color',value=color)
 def receipts(self,pools=(ZERO,ZERO)):
  from collections import Counter
  start=len(self.steps);super().receipts(pools);counts=Counter((o['player'],self.rows['Island' if self.land_types[r]=={'Island'} else 'Swamp']['csvid'] if r in self.land_types else self.rows[o['name']]['csvid']) for r,o in self.objects.items() if o['zone']=='battlefield');seen=set()
  for i in range(start,len(self.steps)):
   s=list(self.steps[i])
   if s[0]=='assert_zone_multiplicity' and s[6]==1:pair=s[4],s[7];s[5]=counts[pair];seen.add(pair);self.steps[i]=tuple(s)
  for p,c in sorted(counts.keys()-seen):self.emit('assert_zone_multiplicity',player=p,zone=1,index=c,value=counts[p,c])
 def cleanup_model(self):self.damage.clear();self.pump_bonus=0;self.source_damage=0
 def next_turn(self):
  assert self.wallet==[list(ZERO),list(ZERO)];self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current);self.cleanup_model()
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=0
  self.done()
 def move(self,r,zone,controller=None):
  super().move(r,zone,controller)
  if zone!='battlefield':
   self.land_types.pop(r,None)
   for aura,target in list(self.auras.items()):
    if target==r and self.objects[aura]['zone']=='battlefield':self.move(aura,'graveyard')
 def blank(self):
  if self.mode=='lignify_keyword':self.cast_paid('aura',targets=('source',));self.settle();self.enter('aura');self.auras['aura']='source';self.done()
  self.cast_paid('blank',targets=('source',) if self.objects['blank']['name']=='Lignify' else ());self.settle();self.enter('blank')
  if self.objects['blank']['name']=='Humility':self.humility=True
  else:self.lignified=True;self.auras['blank']='source'
  self.done()
 def restore(self):self.cast_paid('restore',targets=('blank',));self.settle();self.move('restore','graveyard');self.move('blank','graveyard');self.humility=False;self.done()
 def land_change(self):
  self.cast_paid('land_change',targets=('walk_land',));self.settle();self.enter('land_change');self.auras['land_change']='walk_land';self.land_types['walk_land']={'Swamp'} if self.mode=='land_type_union' else {'Island'}
  if self.mode!='land_type_union':self.draw(self.owner,1)
  self.done()
 def fight(self,attacker,blocker=None):
  blocked=blocker is not None;participants=[attacker]+([blocker] if blocked else []);stage_first=any(self.first(r) for r in participants)
  for first_stage in ([True,False] if stage_first else [False]):
   hits=[]
   for r in participants:
    if self.objects[r]['zone']!='battlefield' or not (self.first(r) if first_stage else not self.first(r) or self.double(r)):continue
    power=max(0,self.stats(r)[0]);other=blocker if r==attacker else attacker
    if not blocked:self.life[1-self.objects[r]['player']]-=power
    elif self.objects[other]['zone']=='battlefield':hits.append((other,power))
   for r,n in hits:self.damage[r]=self.damage.get(r,0)+n
   for r in participants:
    if self.objects[r]['zone']=='battlefield' and self.damage.get(r,0)>=self.stats(r)[1]:self.move(r,'graveyard')
 def combat(self,*,defend=False,force_unblocked=False,mature=True):
  if mature:self.next_turn();self.next_turn()
  p=self.objects['source']['player'];q=1-p
  if defend:
   if self.current!=q:self.next_turn()
   if self.mode=='defend_tapped':
    self.cast_paid('untapper',targets=('source',));self.emit('choose_dialog',player=self.owner,value=0);self.settle();self.move('untapper','graveyard');self.tapped['source']=1;self.done()
   attacker='foe';self.emit('begin_attackers');self.emit('attack',attacker,value=1);self.tapped[attacker]=1;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');legal=self.can_block_source();self.emit('block','source',other=attacker,value=int(legal));blocker='source' if legal else 'own'
   if not legal:self.emit('block','own',other=attacker,value=1)
  else:
   attacker='source';self.emit('begin_attackers');self.emit('attack',attacker,value=1);self.tapped[attacker]=1;self.emit('finish_attackers');self.settle()
   if self.mode=='remove_before_block':self.land_change()
   if self.mode=='add_before_block':
    self.emit('choose_zone_card',player=q,value=self.rows['Forest']['csvid']);self.emit('activate','scout',value=1);self.tapped['scout']=1;self.emit('assert_stack',value=1);self.settle();self.enter('land_addition');self.done()
   self.emit('begin_blockers');legal=not self.unblockable(q) and not force_unblocked
   if not force_unblocked:self.emit('block','foe',other=attacker,value=int(legal))
   blocker='foe' if legal else None
  self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.fight(attacker,blocker);self.done()
 def run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if k in ('source_short','source_wrong_color','source_colorless'):
   fee=self.cost('source')
   if k=='source_short':fee[next(i for i in range(1,6) if fee[i])]-=1
   elif k=='source_colorless':fee=[PAYS[c][2],0,0,0,0,0]
   else:fee=list(ZERO);fee[next(i for i in range(1,6) if i not in [COLORS[x] for x in PAYS[c][:2]])]=PAYS[c][2]
   self.fund(p,fee);self.emit('cast','source',value=0);self.emit('require_card','source',prop='in_hand',value=1);self.done();return
  self.cast_paid('source')
  if k=='source_countered':self.cast_paid('counter',response=True);self.settle(response=True);self.move('counter','graveyard');self.move('source','graveyard');self.done();return
  self.settle();self.enter('source');self.done()
  if k in ('paid','payment_other','payment_mixed'):return
  if k in ('source_bounced','source_replayed','source_destroyed','source_exiled'):
   power=max(0,self.stats()[0]);self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard')
   if k=='source_exiled':self.life[p]+=power
   self.move('source','graveyard' if k=='source_destroyed' else 'exile' if k=='source_exiled' else 'hand');self.done()
   if k=='source_replayed':self.emit('bind_hand','source',player=p,value=c,index=-1);self.cast_paid('source');self.settle();self.enter('source');self.done()
   return
  if k in ('counter_layer','pump_expiry','first_strike_peer','first_strike_peer_defend'):
   self.cast_paid('layer',targets=('source',));self.settle();self.move('layer','graveyard')
   if k=='pump_expiry':self.pump_bonus=3
   else:self.counter_bonus=1;self.tapped['source']=0
   self.done()
   if k=='pump_expiry':self.emit('cleanup');self.cleanup_model();self.done();return
   if k=='counter_layer':return
  if k in ('humility','humility_restore','keyword_lost_attack','keyword_restored_attack','keyword_lost_defend','lost_unblockable','lost_cannot_block','restored_unblockable','restored_cannot_block','lignify','lignify_keyword'):
   self.blank()
   if k in ('humility_restore','keyword_restored_attack','restored_unblockable','restored_cannot_block'):self.restore()
   if k in ('humility','humility_restore','lignify'):return
  if k=='recolor':
   if 'lens' in self.objects:self.emit('choose_target','source',player=p);self.emit('activate','lens',value=1);self.tapped['lens']=1;self.emit('assert_stack',value=1);self.emit('choose_color',player=p,value=2);self.settle()
   else:self.cast_paid('lace',targets=('source',));self.settle();self.move('lace','graveyard')
   self.color_overrides['source']={'U'};self.done();return
  if k.startswith('control_'):
   self.next_turn();self.cast_paid('theft',targets=('source',));self.settle();self.enter('theft');self.objects['source']['player']=q;self.valid_ref=False;self.done();self.emit('bind_permanent','source',player=q,value=c,index=-1);self.valid_ref=True
   if k=='control_combat':
    # The new defender may legally decline a block; Hag additionally has an own Forest there.
    self.next_turn();self.next_turn();self.emit('begin_attackers');self.emit('attack','source',value=1);self.tapped['source']=1;self.emit('finish_attackers');self.settle();self.emit('begin_blockers')
    if c in (1421,9571):self.emit('block','own',other='source',value=0)
    self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.life[p]-=self.stats()[0];self.done()
   self.cast_paid('restore',targets=('theft',));self.settle();self.move('restore','graveyard');self.move('theft','graveyard');self.objects['source']['player']=p;self.valid_ref=False;self.done();self.emit('bind_permanent','source',player=p,value=c,index=-1);self.valid_ref=True;return
  if k in ('land_type_removed','land_type_union'):
   self.land_change();self.combat();self.cast_paid('land_restore',targets=('land_change',));self.settle();self.move('land_restore','graveyard');self.move('land_change','graveyard');self.land_types.clear();self.done();return
  defend=k in ('defend','defend_fresh','defend_tapped','keyword_lost_defend','lost_cannot_block','restored_cannot_block','first_strike_peer_defend','defend_own_land')
  self.combat(defend=defend,force_unblocked=k=='attack_unblocked',mature=k!='defend_fresh')

def Board(c,name,mode,owner,rows,oracle):
 return (PucaMatrix if c==9757 else HybridMatrix)(c,name,mode,owner,rows,oracle) if mode in MATRIX_MODES[c] else _HybridPilotBoard(c,name,mode,owner,rows,oracle)

def expand(name,c,d,s,selected,rows,oracle):
 out=_HybridPilotExpand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if row['_recipe']['variant'].rsplit('_',1)[0] in MATRIX_MODES[c]:
   row['_recipe']['covered_clauses']=d['oracle_text'].splitlines()+['True single/mixed hybrid payments, printed color independent of payment, physical source/counter/removal/control/layer/Humility/Lignify roles. Actual attack and defense first-strike phases, both landwalk types with current defending-controller/basic/nonbasic/type changes before blocks, separate cannot-block/cannot-be-blocked clauses and restoration. Puca actual hybrid activation/response/Bind/repeat/expiry/unequal modifiers and zero/negative toughness; no substitute printed identity from shared callback.']
   row['_recipe']['untested_components']=['All16 pilot001 literal BODY/FULL rows retained. Single exact funded hybrid distributions only; no guessed unoffered payment menu, discretionary AI preference or synthetic rules state. Arbitrary multiplayer and unforced multiple-blocker allocation outside scope.']
 return out

_HybridMatrixOperations=operations
def operations(raw):
 for s in raw:
  if s[0]=='activate_response':yield dict(op=s[0],ref=s[1],value=s[5])
  else:yield from _HybridMatrixOperations([s])
