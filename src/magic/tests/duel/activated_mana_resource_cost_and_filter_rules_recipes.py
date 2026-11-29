"""Whole pinned characteristic creature size rules."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle
FAMILY='activated_mana_resource_cost_and_filter_rules';PREFIX='ActivatedManaResourceCostAndFilterRulesRecipe';SEED=10167
PROFILE=Path(__file__).parent/'data/activated_mana_resource_cost_and_filter_rules_wave9_profiles.json'
IDS={3280:'tap_green_and_non_tap_red_white_filter',7337:'green_to_any_color',18454:'generic_green_to_any_color',4402:'black_tap_discard_to_triple_black',6906:'tap_sacrifice_artifact_to_double_red',5643:'discard_sacrifice_self_to_triple_black',6265:'sacrifice_controlled_goblin_to_red',5691:'tap_controlled_untapped_druid_to_green'}
MODES=('condition',)
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,printed_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),effect=IDS[c],printed_keywords=o['keywords'])
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in IDS or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole resource mana source required')
 return parameters(o,c)
def variants(s):return [f'{k}_{p}' for k in ('condition','count_changed') for p in (0,1)]

def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or d.get('variants')!=variants(s):raise ValueError('Exact whole resource mana matrix required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for n,p in profiles()[group].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned resource mana source/witness '+n)
























class Board(Ledger):
 def build(self):
  c,p,q=self.csvid,self.owner,self.foe;self.damage={};self.add('own','Grizzly Bears',p,'battlefield');self.add('foe','Goblin Piker',q,'battlefield')
  if c in (4402,5643):self.add('fuel','Spellbook',p,'hand')
  if c==6906:self.add('fuel','Spellbook',p,'battlefield');self.add('reserve','Spellbook',p,'battlefield');self.add('foreign_artifact','Spellbook',q,'battlefield')
  if c==6265 and not(p==1 and self.mode=='count_changed'):self.add('fuel','Goblin Piker',p,'battlefield')
  if c==6265 and p==1 and self.mode=='condition':self.add('typechanger','Amoeboid Changeling',q,'battlefield')
  if c==6906 and p==1 and self.mode=='condition':self.objects.pop('reserve');self.setup=[s for s in self.setup if s[0]!='reserve']
  if c==5691:self.add('druid','Elvish Mystic',p,'battlefield');self.add('foreign_druid','Elvish Mystic',q,'battlefield')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p);self.emit('assert_zone',player=p,zone=1,value=sum(o['zone']=='battlefield' and o['player']==p for o in self.objects.values()))
  for r,o in self.objects.items():
   if o['zone']!='battlefield':continue
   self.emit('require_card',r,prop='in_play',value=1);self.observe(r,'tapped',self.tapped[r])
   d=self.oracle[o['name']]
   if 'Creature' in d['type_line']:self.observe(r,'power',int(d['power']));self.observe(r,'toughness',int(d['toughness']));self.observe(r,'damage',self.damage.get(r,0))
 def enter(self,r):self.move(r,'battlefield');self.tapped[r]=0;self.emit('bind_permanent',r,player=self.objects[r]['player'],value=self.rows[self.objects[r]['name']]['csvid'],index=-1);self.emit('require_card',r,prop='in_play',value=1)
 def next_turn(self):
  assert self.wallet==[list(ZERO),list(ZERO)];self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current);self.damage.clear()
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=0
  self.done()
 def input(self):return [0,0,0,1,0,0] if self.csvid==7337 else [1,0,0,1,0,0] if self.csvid==18454 else [0,1,0,0,0,0] if self.csvid==4402 else [1,0,0,0,0,0] if self.csvid==3280 and self.mode=='count_changed' else list(ZERO)
 def run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done();self.cast_paid('source');self.settle();self.enter('source');self.done()
  if c==5691 or (c in (3280,4402,6906,5643) and k=='condition'):self.next_turn();self.next_turn()
  if c==6265 and p==1 and k=='condition':
   self.emit('choose_target','source',player=q);self.emit('choose_dialog',player=q,value=1);self.emit('activate','typechanger',value=1);self.tapped['typechanger']=1;self.emit('assert_stack',value=1);self.settle();self.emit('assert_matching_permanents',player=p,index=c,prop='subtype_Goblin',value=0);self.done()
  fee=self.input();self.fund(p,fee)
  if c in (4402,6906) and k=='count_changed':self.emit('activate','source',value=0);self.emit('assert_stack',value=0);self.done();return
  if c in (7337,18454):self.emit('choose_color',player=p,value=4 if k=='condition' else 2)
  if c==3280:self.emit('choose_color',player=p,value=3 if k=='condition' else 4)
  if c==4402:self.emit('discard_policy',value=1)
  if c==5643:self.emit('choose_zone_card',player=p,value=self.rows['Spellbook']['csvid'])
  cost='source' if c in (6265,5691) and k=='count_changed' and c==6265 or c==5691 and k=='condition' else 'druid' if c==5691 else 'fuel'
  if c==5691 or c in (6906,6265) and p==0:self.emit('choose_target',cost,player=p)
  self.emit('activate','source',value=1);self.wallet[p]=list(ZERO)
  color,amount=(4 if k=='condition' else 2,1) if c in (7337,18454) else ((3 if k=='condition' else 4),1) if c==3280 else (1,3) if c in (4402,5643) else (4,2) if c==6906 else (4,1) if c==6265 else (3,1)
  self.wallet[p][color]+=amount
  if c in (4402,6906) or c==3280 and k=='condition':self.tapped['source']=1
  if c in (4402,5643):self.move('fuel','graveyard')
  if c in (6906,6265):self.move(cost,'graveyard')
  if c==5643:self.move('source','graveyard')
  if c==5691:self.tapped[cost]=1
  self.emit('assert_stack',value=0);self.emit('assert_choices_consumed');self.done()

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
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines()+['Pilot eight whole mana creatures with real paid casting and independent P/T. Immediate zero-stack mana, actual input fees, real tap/discard/sacrifice costs and physical ownership receipts. Skyshroud actual tapG versus fresh nontap1-to-R, both any-color filters R versusU, Bog/Stoker mature success versus fresh denial, Overeager mature versus fresh sacrifice/discard, Skirk other versus self Goblin sacrifice, Seton self versus other controlled Druid tap. Envoy shares Nomadic callback but keeps printed3/2 and2G source cost.'],untested_components=['Full batch067 expansion-plan obligations before enrollment. No fake mana production/payment/history or substitution of shared handler identity.'])))
 return out



_ResourcePilotBoard=Board
_ResourcePilotExpand=expand
_HybridPilotBoard=_ResourcePilotBoard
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

COMMON=('paid','source_countered','source_bounced','source_replayed','source_destroyed','source_exiled','counter_layer','pump_expiry','humility','humility_restore','lignify','lignify_restore','fresh','mature','offturn','tapped','cleanup','spend','ability_counter_denied','suppression','damping','heartstone','control','control_return','recolor')
MATRIX_MODES={c:COMMON for c in IDS}
for c in (7337,18454):MATRIX_MODES[c]+=('black','blue','green','red','white','short_input','wrong_input','repeat','repeat_cleanup')
MATRIX_MODES[18454]+=('colored_generic',)
MATRIX_MODES[3280]+=('green_tap','white','green_fresh_denied','green_tapped_denied','green_repeat_denied','green_untap_repeat','green_offturn','filter_repeat','filter_white_tapped','colored_generic','short_input')
MATRIX_MODES[4402]+=('empty_cost','foreign_cost','repeat','repeat_cleanup','repeat_denied','short_input','wrong_input','protected_cost')
MATRIX_MODES[5643]+=('empty_cost','foreign_cost','repeat_denied','protected_cost')
MATRIX_MODES[6906]+=('empty_cost','foreign_cost','nonmatching_cost','artifact_creature_cost','indestructible_cost','type_added','protected_cost','repeat','repeat_denied')
MATRIX_MODES[6265]+=('other_cost','foreign_cost','nonmatching_cost','type_removed','protected_cost','repeat','repeat_denied')
MATRIX_MODES[5691]+=('other_cost','other_fresh_cost','empty_cost','foreign_cost','nonmatching_cost','type_removed','cost_tapped','source_tapped_other_cost','protected_cost','repeat','repeat_denied','repeat_untap','other_controlled_cost')
for c in (5691,6265,6906):MATRIX_MODES[c]+=('conditional_cost_control',)
def variants(s):return [f'{k}_{p}' for k in ('condition','count_changed',*MATRIX_MODES[s['csvid']]) for p in (0,1)]
COLORS={'B':1,'U':2,'G':3,'R':4,'W':5}

class ResourceMatrix(HybridMatrix):
 def build(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.matrix_init();self.damage={};self.auras={};self.lignified=False;self.land_types={};self.removed_types=set();self.added_artifacts=set();self.fresh_source=True;self.add('own','Grizzly Bears',p,'battlefield');self.add('foe','Horned Turtle',q,'battlefield');actor=q if k.startswith('control') else p
  if c in (4402,5643) and k not in ('empty_cost','foreign_cost'):self.add('fuel','Spellbook',actor,'hand')
  if c in (4402,5643) and k=='foreign_cost':self.add('foreign_fuel','Spellbook',1-actor,'hand')
  if c==4402 and k in ('repeat','repeat_cleanup'):self.add('fuel2','Spellbook',actor,'hand')
  if c==6906:
   if k not in ('empty_cost','foreign_cost'):self.add('fuel','Goblin Piker' if k in ('nonmatching_cost','type_added') else 'Ornithopter' if k in ('artifact_creature_cost','protected_cost') else 'Darksteel Relic' if k=='indestructible_cost' else 'Spellbook',actor,'battlefield')
   self.add('foreign_artifact','Spellbook',1-actor,'battlefield')
   if k=='repeat':self.add('fuel2','Spellbook',actor,'hand')
  if c==6265 and k in ('other_cost','repeat'):self.add('fuel','Goblin Piker',actor,'battlefield')
  if c==6265 and k=='repeat':self.add('fuel2','Goblin Piker',actor,'hand')
  if c==6265 and k=='foreign_cost':self.add('foreign_fuel','Goblin Piker',1-actor,'battlefield')
  if c==5691:
   self.add('foreign_druid','Elvish Mystic',1-actor,'battlefield')
   if k in ('other_cost','other_fresh_cost','cost_tapped','tapped','source_tapped_other_cost','repeat','repeat_denied','other_controlled_cost'):self.add('druid','Elvish Mystic',q if k=='other_controlled_cost' else actor,'hand' if k=='other_fresh_cost' else 'battlefield')
  lose=(c==6265 and k in ('other_cost','repeat','foreign_cost','nonmatching_cost','type_removed')) or (c==5691 and k in ('other_cost','other_fresh_cost','empty_cost','foreign_cost','nonmatching_cost','type_removed','cost_tapped','other_controlled_cost'))
  if lose:self.add('typechanger','Amoeboid Changeling',q,'battlefield')
  if k=='type_added':self.add('coating','Liquimetal Coating',q,'battlefield')
  if k in ('tapped','green_tapped_denied','filter_white_tapped','source_tapped_other_cost','cost_tapped'):self.add('tapper','Icy Manipulator',q,'battlefield')
  if k in ('repeat','repeat_cleanup','repeat_untap','green_untap_repeat') and c in (4402,6906,5691,3280):self.add('untapper','Seeker of Skybreak',q,'battlefield')
  if k=='source_countered':self.add('counter','Counterspell',q,'hand')
  if k in ('source_bounced','source_replayed','source_destroyed','source_exiled'):self.add('answer','Murder' if k=='source_destroyed' else 'Swords to Plowshares' if k=='source_exiled' else 'Boomerang',q,'hand')
  if k in ('counter_layer','pump_expiry'):self.add('layer','Burst of Strength' if k=='counter_layer' else 'Giant Growth',p,'hand')
  if k in ('humility','humility_restore','lignify','lignify_restore'):self.add('blank','Lignify' if k.startswith('lignify') else 'Humility',p,'hand')
  if k in ('humility_restore','lignify_restore'):self.add('restore','Disenchant',p,'hand')
  if k.startswith('control'):self.add('theft','Confiscate',q,'hand');self.add('restore','Disenchant',p,'hand')
  if k=='other_controlled_cost':self.add('theft_cost','Confiscate',p,'hand')
  if k in ('suppression','damping','heartstone'):self.add('modifier',{'suppression':'Suppression Field','damping':'Damping Matrix','heartstone':'Heartstone'}[k],q,'hand')
  if k=='protected_cost':self.add('shield',"Alexi's Cloak",q,'hand')
  if k=='ability_counter_denied':self.add('counter_ability','Squelch',q,'hand')
  if k=='recolor':self.add('lens','Distorting Lens',q if c==6906 and p==1 else p,'battlefield')
  if k in ('spend','cleanup','repeat_cleanup','green_repeat_denied') or k in ('repeat','filter_repeat') and c in (3280,7337,18454):self.add('spender',self.spend_name(),actor,'hand')
  if k=='repeat_cleanup' and c in (7337,18454):self.add('spender2',self.spend_name(),actor,'hand')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def green_mode(self):return self.csvid==3280 and self.mode in ('green_tap','green_fresh_denied','green_tapped_denied','green_repeat_denied','green_untap_repeat','green_offturn')
 def output(self):
  c,k=self.csvid,self.mode
  if c in (7337,18454):return {'black':1,'blue':2,'green':3,'red':4,'white':5}.get(k,4),1
  if c==3280:return (3 if self.green_mode() else 5 if k in ('white','filter_white_tapped','colored_generic') else 4),1
  return (1,3) if c in (4402,5643) else (4,2) if c==6906 else (4,1) if c==6265 else (3,1)
 def base_fee(self):
  c=self.csvid;return [0,0,0,1,0,0] if c==7337 else [1,0,0,1,0,0] if c==18454 else [0,1,0,0,0,0] if c==4402 else [1,0,0,0,0,0] if c==3280 and not self.green_mode() else list(ZERO)
 def activation_fee(self):
  v=self.base_fee()
  if self.csvid==18454 and self.objects.get('modifier',{}).get('zone')=='battlefield' and self.mode=='heartstone':v[0]=0
  return v
 def cost(self,r):
  o=self.oracle[self.objects[r]['name']];return list(ZERO) if o.get('mana_cost') in ('','{0}') else cost_from_oracle(o)
 def spend_name(self):
  color,n=self.output()
  if self.csvid==4402 and self.mode=='repeat_cleanup':return 'Sengir Vampire'
  return 'Scathe Zombies' if color==1 else 'Merfolk of the Pearl Trident' if color==2 else 'Elvish Mystic' if color==3 else 'Goblin Piker' if color==4 and n==2 else 'Raging Goblin' if color==4 else 'Elite Vanguard'
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p);self.emit('assert_zone',player=p,zone=1,value=sum(o['zone']=='battlefield' and o['player']==p for o in self.objects.values()))
  for r,o in self.objects.items():
   if o['zone']!='battlefield':continue
   if r=='source' and not self.valid_ref:
    for prop,v in zip(('power','toughness','tapped'),(*self.stats(r),self.tapped[r])):self.emit('assert_matching_permanents',player=o['player'],index=self.csvid,prop=prop,value=v)
    continue
   self.emit('require_card',r,prop='in_play',value=1);self.observe(r,'tapped',self.tapped[r])
   if 'Creature' in self.oracle[o['name']]['type_line']:
    for prop,v in zip(('power','toughness','damage'),(*self.stats(r),self.damage.get(r,0))):self.observe(r,prop,v)
   if r=='source':self.observe(r,'plus1_counters',self.counter_bonus);self.observe(r,'color',sum(1<<COLORS[x] for x in self.color_overrides.get(r,self.oracle[self.name]['colors'])))
   if r=='druid' and self.mode=='other_fresh_cost':self.observe(r,'sick',1)
  for r in self.removed_types:
   if self.objects[r]['zone']=='battlefield':self.emit('assert_matching_permanents',player=self.objects[r]['player'],index=self.rows[self.objects[r]['name']]['csvid'],prop='subtype_Goblin' if self.csvid==6265 else 'subtype_Centaur',value=0)
  for r in self.added_artifacts:
   if self.objects[r]['zone']=='battlefield':self.emit('assert_matching_permanents',player=self.objects[r]['player'],index=self.rows[self.objects[r]['name']]['csvid'],prop='artifact',value=1)
 def cleanup_model(self):super().cleanup_model();self.removed_types.clear();self.added_artifacts.clear()
 def next_turn(self):
  assert self.wallet==[list(ZERO),list(ZERO)];self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current);self.cleanup_model()
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=0
  if self.objects['source']['zone']=='battlefield' and self.current==self.objects['source']['player']:self.fresh_source=False
  self.done()
 def untap_real(self,r='source'):
  q=self.objects['untapper']['player'];self.emit('choose_target',r,player=q);self.emit('activate','untapper',value=1);self.tapped['untapper']=1;self.emit('assert_stack',value=1);self.settle();self.tapped[r]=0;self.done()
 def tap_real(self,r='source'):
  q=self.objects['tapper']['player'];self.fund(q,[1,0,0,0,0,0]);self.emit('choose_target',r,player=q);self.emit('activate','tapper',value=1);self.wallet[q]=list(ZERO);self.tapped['tapper']=1;self.emit('assert_stack',value=1);self.settle();self.tapped[r]=1;self.done()
 def remove_source_types(self):
  q=self.objects['typechanger']['player'];self.emit('choose_target','source',player=q);self.emit('choose_dialog',player=q,value=1);self.emit('activate','typechanger',value=1);self.tapped['typechanger']=1;self.emit('assert_stack',value=1);self.settle();self.removed_types.add('source');self.done()
 def pay_from_pool(self,p,fee):
  out=self.wallet[p].copy();clicks=[]
  for col in range(1,6):assert out[col]>=fee[col];out[col]-=fee[col]
  n=fee[0];paid=min(n,out[0]);out[0]-=paid;n-=paid
  for col in range(1,6):
   paid=min(n,out[col]);out[col]-=paid;n-=paid
   if p==0:clicks.extend([col]*paid)
  assert not n;return out,clicks
 def cash_cast(self,r,*,topup=False):
  p=self.objects[r]['player'];fee=self.cost(r)
  if topup:
   v=self.wallet[p].copy();needed=max(0,sum(fee)-sum(v));v[0]+=needed;self.fund(p,v)
  after,clicks=self.pay_from_pool(p,fee)
  for col in clicks:self.emit('choose_mana',player=p,color=col)
  self.emit('cast',r,value=1);self.move(r,'stack');self.wallet[p]=after;self.emit('assert_stack',value=1);self.mana('assert_mana',p,self.wallet[p]);self.emit('assert_choices_consumed');self.settle();self.enter(r);self.done()
 def selected_cost(self):
  if self.csvid==6906:return 'fuel'
  if self.csvid==6265:return 'fuel' if self.mode in ('other_cost','repeat') else 'source'
  if self.csvid==5691:return 'druid' if self.mode in ('other_cost','other_fresh_cost','cost_tapped','tapped','source_tapped_other_cost','other_controlled_cost') else 'source'
  return 'fuel'
 def production_allowed(self,fee):
  c,k=self.csvid,self.mode
  if self.objects['source']['zone']!='battlefield' or self.humility or self.lignified:return False
  if (c in (4402,6906) or self.green_mode()) and (self.fresh_source or self.tapped['source']):return False
  if k in ('empty_cost','foreign_cost','nonmatching_cost','type_removed','cost_tapped','short_input','wrong_input'):return False
  return True
 def activate_mana(self,*,existing=False,cost_ref=None,discard_ref='fuel',expected=None):
  c,k=self.csvid,self.mode;p=self.objects['source']['player'];fee=self.activation_fee();pool=fee.copy()
  if k=='heartstone' and c==18454:pool=self.base_fee()
  if k=='suppression' and c in (7337,18454,6906):pool[0]+=2
  if k=='colored_generic':pool=fee.copy();pool[0]-=1;pool[4]+=1
  if k=='short_input':pool=list(ZERO) if c!=18454 else [0,0,0,1,0,0]
  if k=='wrong_input':pool=[0,0,0,0,1,0] if c!=18454 else [1,0,0,0,1,0]
  if not existing:self.fund(p,pool)
  ok=self.production_allowed(fee) if expected is None else expected;cost=cost_ref or self.selected_cost()
  if not ok:self.emit('activate','source',value=0);self.emit('assert_stack',value=0);self.emit('assert_choices_consumed');self.done();return False
  after,clicks=self.pay_from_pool(p,fee);color,n=self.output()
  if c in (7337,18454,3280):self.emit('choose_color',player=p,value=color)
  for col in clicks:self.emit('choose_mana',player=p,color=col)
  if c==4402:
   ids=[self.rows[o['name']]['csvid'] for o in self.objects.values() if o['zone']=='hand' and o['player']==p];wanted=self.rows[self.objects[discard_ref]['name']]['csvid'];assert wanted in (min(ids),max(ids));self.emit('discard_policy',value=1 if wanted==min(ids) else 2)
  if c==5643:self.emit('choose_zone_card',player=p,value=self.rows[self.objects['fuel']['name']]['csvid'])
  conditional=k in ('damping','conditional_cost_control') and (c==5691 or c in (6906,6265) and p==0)
  if conditional:
   prompt='Select target permanent.' if c==5691 else 'Select a Goblin to sacrifice.' if c==6265 else 'Select a artifact card to sacrifice.'
   self.emit('choose_target_if_offered',cost,player=p,prop=prompt,value=self.rows[self.objects[cost]['name']]['csvid']);self.emit('seal_conditional_choice')
  elif c==5691 or c in (6906,6265) and p==0:self.emit('choose_target',cost,player=p)
  self.emit('activate','source',value=1)
  if conditional:self.emit('finish_conditional_choice',value=1 if k=='conditional_cost_control' else -1)
  self.wallet[p]=after;self.wallet[p][color]+=n
  if c in (4402,6906) or self.green_mode():self.tapped['source']=1
  if c in (4402,5643):self.move(discard_ref,'graveyard')
  if c in (6906,6265):self.move(cost,'graveyard')
  if c==5643:self.move('source','graveyard')
  if c==5691:self.tapped[cost]=1
  self.emit('assert_stack',value=0);self.emit('assert_choices_consumed');self.done();return True
 def run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done();self.cast_paid('source')
  if k=='source_countered':self.cast_paid('counter',response=True);self.settle(response=True);self.move('counter','graveyard');self.move('source','graveyard');self.done();return
  self.settle();self.enter('source');self.done()
  if k=='paid':return
  if k in ('source_bounced','source_replayed','source_destroyed','source_exiled'):
   power=max(0,self.stats()[0]);self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard')
   if k=='source_exiled':self.life[p]+=power
   self.move('source','graveyard' if k=='source_destroyed' else 'exile' if k=='source_exiled' else 'hand');self.done()
   if k=='source_replayed':self.emit('bind_hand','source',player=p,value=c,index=-1);self.cast_paid('source');self.settle();self.enter('source');self.done()
   return
  if k in ('counter_layer','pump_expiry'):
   self.cast_paid('layer',targets=('source',));self.settle();self.move('layer','graveyard')
   if k=='counter_layer':self.counter_bonus=1
   else:self.pump_bonus=3
   self.done()
   if k=='pump_expiry':self.emit('cleanup');self.cleanup_model();self.done();return
  if k in ('humility','humility_restore','lignify','lignify_restore'):
   self.blank();self.activate_mana()
   if not k.endswith('restore'):return
   self.cast_paid('restore',targets=('blank',));self.settle();self.move('restore','graveyard');self.move('blank','graveyard');self.humility=False;self.lignified=False;self.done()
  if k.startswith('control'):
   self.next_turn();self.cast_paid('theft',targets=('source',));self.settle();self.enter('theft');self.objects['source']['player']=q;self.auras['theft']='source';self.valid_ref=False;self.done();self.emit('bind_permanent','source',player=q,value=c,index=-1);self.valid_ref=True;self.fresh_source=True
   if k=='control_return':
    self.next_turn();self.cast_paid('restore',targets=('theft',));self.settle();self.move('restore','graveyard');self.move('theft','graveyard');self.objects['source']['player']=p;self.valid_ref=False;self.done();self.emit('bind_permanent','source',player=p,value=c,index=-1);self.valid_ref=True;return
  if k not in ('fresh','green_fresh_denied','other_fresh_cost') and not(c==3280 and k=='short_input'):self.next_turn();self.next_turn()
  if k in ('offturn','green_offturn'):self.next_turn()
  if k in ('suppression','damping','heartstone','protected_cost'):
   if self.current!=q:self.next_turn()
   r='shield' if k=='protected_cost' else 'modifier';target='fuel' if c==6906 and k=='protected_cost' else 'source';self.cast_paid(r,targets=(target,) if k=='protected_cost' else ());self.settle();self.enter(r)
   if k=='protected_cost':self.auras[r]=target
   self.done()
  if k=='recolor':
   painter=self.objects['lens']['player'];self.emit('choose_target','source',player=painter);self.emit('activate','lens',value=1);self.tapped['lens']=1;self.emit('assert_stack',value=1);self.emit('choose_color',player=painter,value=2);self.settle();self.color_overrides['source']={'U'};self.done()
  if k=='other_fresh_cost':self.cast_paid('druid');self.settle();self.enter('druid');self.done()
  if k=='other_controlled_cost':self.cast_paid('theft_cost',targets=('druid',));self.settle();self.enter('theft_cost');self.objects['druid']['player']=p;self.auras['theft_cost']='druid';self.emit('bind_permanent','druid',player=p,value=self.rows['Elvish Mystic']['csvid'],index=-1);self.done()
  if 'typechanger' in self.objects:self.remove_source_types()
  if k=='type_added':self.emit('choose_target','fuel',player=q);self.emit('activate','coating',value=1);self.tapped['coating']=1;self.emit('assert_stack',value=1);self.settle();self.added_artifacts.add('fuel');self.done()
  if 'tapper' in self.objects:self.tap_real('druid' if k=='cost_tapped' else 'source')
  if not self.activate_mana():return
  if k in ('spend','cleanup'):self.cash_cast('spender')
  if k=='cleanup':self.emit('cleanup');self.cleanup_model();self.done();return
  if k=='ability_counter_denied':self.fund(q,self.cost('counter_ability'));self.emit('cast','counter_ability',value=0);self.emit('require_card','counter_ability',prop='in_hand',value=1);self.done();return
  if k in ('repeat','filter_repeat','repeat_cleanup','repeat_untap','green_untap_repeat'):
   if c in (3280,7337,18454) and not self.green_mode():self.cash_cast('spender');self.activate_mana()
   elif c==4402:
    self.untap_real();self.activate_mana(existing=True,discard_ref='fuel2')
   elif c==6906:self.untap_real();self.cash_cast('fuel2');self.activate_mana(existing=True,cost_ref='fuel2')
   elif c==6265:self.cash_cast('fuel2',topup=True);self.activate_mana(existing=True,cost_ref='fuel2')
   elif c==5691:
    if k=='repeat_untap':self.untap_real();self.activate_mana(existing=True)
    else:self.activate_mana(existing=True,cost_ref='druid')
   else:self.untap_real();self.activate_mana(existing=True)
   if k=='repeat_cleanup':self.cash_cast('spender' if c==4402 else 'spender2');self.emit('cleanup');self.cleanup_model();self.done()
   return
  if c==5691 and k=='repeat_denied':self.activate_mana(existing=True,cost_ref='druid')
  if k=='green_repeat_denied':self.cash_cast('spender')
  if k in ('repeat_denied','green_repeat_denied'):self.activate_mana(existing=True,expected=False)

def Board(c,name,mode,owner,rows,oracle):return ResourceMatrix(c,name,mode,owner,rows,oracle) if mode in MATRIX_MODES[c] else _ResourcePilotBoard(c,name,mode,owner,rows,oracle)
def expand(name,c,d,s,selected,rows,oracle):
 out=_ResourcePilotExpand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if row['_recipe']['variant'].rsplit('_',1)[0] in MATRIX_MODES[c]:row['_recipe']['covered_clauses']=d['oracle_text'].splitlines()+['Whole casting identity and real typed mana/input/resource costs. Five outputs, both Skyshroud clauses, actual generated mana spent on real spells, repeat/untap/no-stack/counter denial, controller/type/protection/fresh/tapped/lifecycle/blank/restore and mana-ability modifier exceptions. Existing pools retained through resource operations; no synthetic production/payment/history.'];row['_recipe']['untested_components']=['All32 pilot002 literal BODY/FULL rows retained. Arbitrary multiplayer outside scope; AI sacrifices only uniquely eligible resources. Printed callbacks shared by aliases never replace Source whole identity.']
 return out

_ResourceOperations=operations
def operations(raw):
 for s in raw:
  if s[0]=='choose_target_if_offered':yield dict(op=s[0],ref=s[1],player=s[4],prompt=s[3],value=s[5])
  elif s[0]=='seal_conditional_choice':yield dict(op=s[0])
  elif s[0]=='finish_conditional_choice':yield dict(op=s[0],value=s[5])
  else:yield from _ResourceOperations([s])
