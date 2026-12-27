"""Whole pinned characteristic creature size rules."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle
FAMILY='sacrifice_resource_mana_permanent_rules';PREFIX='SacrificeResourceManaPermanentRulesRecipe';SEED=10268
PROFILE=Path(__file__).parent/'data/sacrifice_resource_mana_permanent_rules_wave9_profiles.json'
IDS={1805:'one_tap_self_to_two_one_color',1423:'tap_self_to_any_color',7078:'controlled_artifact_to_two_colorless',5057:'controlled_creature_to_any_color',16013:'one_red_self_to_four_red',8158:'hybrid_self_to_any_color',2059:'tap_forest_to_three_red_green',6389:'tap_forest_to_three_red_green'}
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
  if c in (2059,6389):
   self.add('fuel','Forest' if self.mode=='condition' else 'Taiga',p,'battlefield');self.add('wrong_land','Mountain',p,'battlefield');self.add('foreign_forest','Forest',q,'battlefield')
  if c in (7078,5057):self.add('foreign_artifact','Spellbook',q,'battlefield')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def cost(self,r):
  if self.oracle[self.objects[r]['name']]['mana_cost']=='{0}':return list(ZERO)
  if r=='source' and self.csvid==8158:fee=list(ZERO);fee[4 if self.mode=='condition' else 3]=1;return fee
  return cost_from_oracle(self.oracle[self.objects[r]['name']])
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p);self.emit('assert_zone',player=p,zone=1,value=sum(o['zone']=='battlefield' and o['player']==p for o in self.objects.values()))
  for r,o in self.objects.items():
   if o['zone']!='battlefield':continue
   self.emit('require_card',r,prop='in_play',value=1);self.observe(r,'tapped',self.tapped[r]);d=self.oracle[o['name']]
   if 'Creature' in d['type_line']:self.observe(r,'power',int(d['power']));self.observe(r,'toughness',int(d['toughness']));self.observe(r,'damage',0)
 def enter(self,r):self.move(r,'battlefield');self.tapped[r]=0;self.emit('bind_permanent',r,player=self.objects[r]['player'],value=self.rows[self.objects[r]['name']]['csvid'],index=-1);self.emit('require_card',r,prop='in_play',value=1)
 def next_turn(self):
  assert self.wallet==[list(ZERO),list(ZERO)];self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current)
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=0
  self.done()
 def input(self):return [1,0,0,0,0,0] if self.csvid==1805 else [1,0,0,0,1,0] if self.csvid==16013 else list(ZERO)
 def run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done();self.cast_paid('source');self.settle();self.enter('source');self.done()
  if c in (2059,6389) or c in (7078,16013) and k=='condition':self.next_turn();self.next_turn()
  self.fund(p,self.input())
  cost='source' if c in (1805,1423,7078,16013,8158) else 'own' if c==5057 else 'fuel'
  if c in (7078,5057,2059,6389) and p==0:self.emit('choose_target',cost,player=p)
  if c in (1805,1423,5057,8158):self.emit('choose_color',player=p,value=5 if k=='condition' else 2)
  if c in (2059,6389):
   for color in ((4,4,4) if k=='condition' else (3,4,3)):self.emit('choose_color',player=p,value=color)
  self.emit('activate','source',value=1);self.wallet[p]=list(ZERO);self.move(cost,'graveyard')
  if c in (1805,1423,5057,8158):self.wallet[p][5 if k=='condition' else 2]=2 if c==1805 else 1
  elif c==7078:self.wallet[p][0]=2
  elif c==16013:self.wallet[p][4]=4
  else:self.wallet[p][4]=3 if k=='condition' else 1;self.wallet[p][3]=0 if k=='condition' else 2;self.tapped['source']=1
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
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines()+['Real paid casting, immediate no-stack mana, actual fees/tap/sacrifice and owner-zone/P/T/life/library receipts. Whole printed source identity; basic and nonbasic Forest fuel, two real hybrid payments, colored outputs and mixed R/G distribution.'],untested_components=['Full batch068 expansion-plan obligations before enrollment.'])))
 return out



_SacrificePilotBoard=Board
_SacrificePilotExpand=expand
_HybridPilotBoard=_SacrificePilotBoard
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

COMMON=('paid','source_countered','source_bounced','source_replayed','source_destroyed','source_exiled','fresh','mature','offturn','tapped','spend','cleanup','repeat_denied','ability_counter_denied','suppression','damping','heartstone','control','control_return','recolor','humility','humility_restore')
CREATURES={2059,6389,8158};WOODS={2059,6389};ARTIFACTS={1423,1805,7078,5057};ANY_COLOR={1423,1805,5057,8158};FLEX=ANY_COLOR|WOODS
MATRIX_MODES={c:COMMON for c in IDS}
for c in CREATURES:MATRIX_MODES[c]+=('counter_layer','pump_expiry','lignify','lignify_restore','attack','defend','source_short','source_wrong_color')
for c in ANY_COLOR:MATRIX_MODES[c]+=('black','blue','green','red','white')
for c in (1805,16013):MATRIX_MODES[c]+=('short_input','colored_generic')
MATRIX_MODES[16013]+=('wrong_input',)
for c in WOODS:MATRIX_MODES[c]+=('all_green','two_red_one_green','one_red_two_green','empty_cost','foreign_cost','nonmatching_cost','type_removed','type_restore','cost_tapped','indestructible_cost','protected_cost','repeat','repeat_spend','repeat_tapped_denied','conditional_cost_control')
MATRIX_MODES[8158]+=('payment_other','source_colorless','protected_cost')
MATRIX_MODES[5057]+=('empty_cost','foreign_cost','nonmatching_cost','artifact_creature_cost','indestructible_cost','protected_cost','other_controlled_cost','repeat','repeat_spend','repeat_empty_denied','animated_self_cost','conditional_cost_control')
MATRIX_MODES[7078]+=('other_cost','artifact_creature_cost','indestructible_cost','type_added','protected_cost','repeat','repeat_spend','animated','animated_fresh','conditional_cost_control')
MATRIX_MODES[1805]+=('animated','animated_fresh')
MATRIX_MODES[1423]+=('animated_zero_dies',)
for c in FLEX:MATRIX_MODES[c]+=('auto_palette_control',)
COLORS={'B':1,'U':2,'G':3,'R':4,'W':5}
HUMAN_IRONWORKS={'other_cost','artifact_creature_cost','indestructible_cost','type_added','protected_cost','repeat','repeat_spend'}
def seats(c,k):
 if k=='auto_palette_control':return (1,)
 if c==7078 and k in HUMAN_IRONWORKS:return (0,)
 if c in (1423,1805,8158) and k=='damping':return (1,)
 return (0,1)
def variants(s):
 c=s['csvid'];return [f'{k}_{p}' for k in ('condition','count_changed',*MATRIX_MODES[c]) for p in ((0,1) if k in ('condition','count_changed') else seats(c,k))]

class SacrificeMatrix(HybridMatrix):
 def build(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.matrix_init();self.damage={};self.auras={};self.lignified=False;self.land_types={};self.added_artifacts=set();self.animated=False;self.fresh_source=True;self.auto_palette=False;actor=q if k.startswith('control') else p
  self.add('own','Grizzly Bears',actor,'battlefield');self.add('foe','Horned Turtle',1-actor,'battlefield')
  if c in WOODS:
   if k not in ('empty_cost','foreign_cost','nonmatching_cost'):self.add('fuel','Taiga' if k in ('mature','all_green','cost_tapped','repeat','repeat_spend','type_removed','type_restore') else 'Forest',actor,'battlefield');self.tapped['fuel']=1
   self.add('foreign_fuel','Forest',1-actor,'battlefield');self.tapped['foreign_fuel']=1
   self.add('wrong_land','Mountain',actor,'battlefield');self.tapped['wrong_land']=1
   if k in ('repeat','repeat_spend','repeat_tapped_denied'):self.add('fuel2','Forest',actor,'hand' if p==1 else 'battlefield');self.tapped['fuel2']=1
   if k in ('type_removed','type_restore'):self.add('seas','Spreading Seas',p,'hand');self.add('restore_type','Disenchant',p,'hand')
   if k=='indestructible_cost':self.add('land_shield','Terra Eternal',p,'hand')
   if k=='protected_cost':self.add('land_shield','Spiritual Asylum',actor,'hand')
  if c==5057:
   if k in ('empty_cost','foreign_cost','nonmatching_cost','animated_self_cost'):self.drop('own');self.add('noncreature','Spellbook',actor,'battlefield')
   if k in ('artifact_creature_cost','indestructible_cost','protected_cost'):self.rename('own','Darksteel Myr' if k=='indestructible_cost' else 'Ornithopter')
   if k=='other_controlled_cost':self.objects['own']['player']=q;self.owners['own']=q;self.setup=[(r,q if r=='own' else a,z,i,f) for r,a,z,i,f in self.setup];self.add('theft_cost','Confiscate',p,'hand')
   if k in ('repeat','repeat_spend'):self.add('fuel2','Goblin Piker',actor,'hand')
   if k=='protected_cost':self.add('shield',"Alexi's Cloak",q,'hand')
  if c==7078 and k in HUMAN_IRONWORKS:
   self.add('fuel','Goblin Piker' if k=='type_added' else 'Ornithopter' if k in ('artifact_creature_cost','protected_cost') else 'Darksteel Relic' if k=='indestructible_cost' else 'Spellbook',actor,'battlefield')
   if k=='type_added':self.add('coating','Liquimetal Coating',q,'battlefield')
   if k=='protected_cost':self.add('shield',"Alexi's Cloak",q,'hand')
   if k in ('repeat','repeat_spend'):self.add('fuel2','Spellbook',actor,'hand')
  if c==8158 and k=='protected_cost':self.add('shield',"Alexi's Cloak",q,'hand')
  if c in ARTIFACTS:self.add('foreign_artifact','Spellbook',1-actor,'battlefield')
  if k.startswith('animated'):self.add('march','March of the Machines',q,'hand')
  if k in ('tapped','cost_tapped'):self.add('tapper','Scepter of Dominance' if c==16013 else 'Icy Manipulator',q,'battlefield')
  if k in ('repeat','repeat_spend') and c in WOODS:self.add('untapper','Seeker of Skybreak',q,'battlefield')
  if k=='source_countered':self.add('counter','Counterspell',q,'hand')
  if k in ('source_bounced','source_replayed','source_destroyed','source_exiled'):self.add('answer','Murder' if c in CREATURES else 'Naturalize',q,'hand') if k=='source_destroyed' else self.add('answer','Utter End' if k=='source_exiled' else 'Boomerang',q,'hand')
  if k in ('counter_layer','pump_expiry'):self.add('layer','Burst of Strength' if k=='counter_layer' else 'Giant Growth',p,'hand')
  if k in ('humility','humility_restore','lignify','lignify_restore'):self.add('blank','Lignify' if k.startswith('lignify') else 'Humility',p,'hand')
  if k in ('humility_restore','lignify_restore'):self.add('restore','Disenchant',p,'hand')
  if k.startswith('control'):self.add('theft','Confiscate',q,'hand');self.add('restore','Disenchant',p,'hand')
  if k in ('suppression','damping','heartstone'):self.add('modifier',{'suppression':'Suppression Field','damping':'Damping Matrix','heartstone':'Heartstone'}[k],q,'hand')
  if k=='ability_counter_denied':self.add('counter_ability','Squelch',q,'hand')
  if k=='recolor':self.add('lens','Distorting Lens',q,'battlefield')
  if k in ('spend','cleanup','repeat_spend'):self.add('spender',self.spend_name(),actor,'hand')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def cost(self,r):
  if r=='source' and self.csvid==8158:fee=list(ZERO);fee[3 if self.mode=='payment_other' else 4]=1;return fee
  o=self.oracle[self.objects[r]['name']];return list(ZERO) if o.get('mana_cost') in ('','{0}') else cost_from_oracle(o)
 def output(self):
  c,k=self.csvid,self.mode;v=list(ZERO)
  if c in ANY_COLOR:v[{'black':1,'blue':2,'green':3,'red':4,'white':5}.get(k,4)]=2 if c==1805 else 1
  elif c==7078:v[0]=2
  elif c==16013:v[4]=4
  else:v[3]=3 if k=='all_green' else 1 if k=='two_red_one_green' else 2 if k=='one_red_two_green' else 0;v[4]=3-v[3]
  return v
 def base_fee(self):return [1,0,0,0,0,0] if self.csvid==1805 else [1,0,0,0,1,0] if self.csvid==16013 else list(ZERO)
 def activation_fee(self):return self.base_fee()
 def spend_name(self):return 'Hill Giant' if self.csvid==16013 or self.csvid in WOODS else 'Goblin Piker' if self.csvid==1805 else ('Thran Dynamo' if self.mode=='repeat_spend' else 'Mind Stone') if self.csvid==7078 else 'Raging Goblin'
 def stats(self,r='source'):
  o=self.oracle[self.objects[r]['name']]
  if self.animated and 'Artifact' in o['type_line'] and 'Creature' not in o['type_line']:a=b=int(o['cmc'])
  else:a,b=int(o['power']),int(o['toughness'])
  if self.humility:a=b=1
  elif r=='source' and self.lignified:a,b=0,4
  if r=='source':a+=self.counter_bonus+self.pump_bonus;b+=self.counter_bonus+self.pump_bonus
  return a,b
 def is_creature(self,r):return 'Creature' in self.oracle[self.objects[r]['name']]['type_line'] or self.animated and 'Artifact' in self.oracle[self.objects[r]['name']]['type_line']
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p);self.emit('assert_zone',player=p,zone=1,value=sum(o['zone']=='battlefield' and o['player']==p for o in self.objects.values()))
  for r,o in self.objects.items():
   if o['zone']!='battlefield':continue
   vals={'tapped':self.tapped[r]}
   if self.is_creature(r):vals.update(zip(('power','toughness'),self.stats(r)));vals['damage']=self.damage.get(r,0)
   if r=='source':vals['color']=sum(1<<COLORS[x] for x in self.color_overrides.get(r,self.oracle[self.name]['colors']));vals['plus1_counters']=self.counter_bonus
   for prop,v in vals.items():
    if r=='source' and not self.valid_ref:self.emit('assert_matching_permanents',player=o['player'],index=self.csvid,prop=prop,value=v)
    else:self.emit('require_card',r,prop='in_play',value=1);self.observe(r,prop,v)
  for r in self.added_artifacts:
   if self.objects[r]['zone']=='battlefield':self.emit('assert_matching_permanents',player=self.objects[r]['player'],index=self.rows[self.objects[r]['name']]['csvid'],prop='artifact',value=1)
 def receipts(self,pools=(ZERO,ZERO)):
  start=len(self.steps);super().receipts(pools)
  if self.auto_palette:
   p=self.objects['source']['player'];self.steps[start:]=[s for s in self.steps[start:] if not(s[0]=='assert_mana' and s[4]==p)]
   self.emit('assert_mana_total',player=p,value=sum(pools[p]))
   for color in ((0,1,2,5) if self.csvid in WOODS else (0,)):self.emit('assert_mana',player=p,color=color,value=0)
 def cleanup_model(self):super().cleanup_model();self.added_artifacts.clear()
 def next_turn(self):
  assert self.wallet==[list(ZERO),list(ZERO)];self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current);self.cleanup_model()
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=0
  if self.objects['source']['zone']=='battlefield' and self.current==self.objects['source']['player']:self.fresh_source=False
  self.done()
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
  if topup:v=self.wallet[p].copy();v[0]+=max(0,sum(fee)-sum(v));self.fund(p,v)
  after,clicks=self.pay_from_pool(p,fee)
  for col in clicks:self.emit('choose_mana',player=p,color=col)
  self.emit('cast',r,value=1);self.move(r,'stack');self.wallet[p]=after;self.emit('assert_stack',value=1);self.mana('assert_mana',p,after);self.emit('assert_choices_consumed');self.settle();self.enter(r);self.done()
 def selected_cost(self):return 'fuel' if self.csvid in WOODS or self.csvid==7078 and self.mode in HUMAN_IRONWORKS else 'own' if self.csvid==5057 and self.mode!='animated_self_cost' else 'source'
 def allowed(self):
  c,k=self.csvid,self.mode
  if self.objects['source']['zone']!='battlefield' or (self.humility or self.lignified) and self.is_creature('source'):return False
  if c in WOODS or c in (1423,1805):
   if self.tapped['source'] or self.fresh_source and self.is_creature('source'):return False
  return k not in ('empty_cost','foreign_cost','nonmatching_cost','type_removed','short_input','wrong_input')
 def activate_mana(self,*,existing=False,cost_ref=None,expected=None):
  c,k=self.csvid,self.mode;p=self.objects['source']['player'];fee=self.activation_fee();pool=fee.copy()
  if k=='suppression':pool[0]+=2
  if k=='colored_generic':pool[0]-=1;pool[2]+=1
  if k=='short_input':pool[0]=0
  if k=='wrong_input':pool=[2,0,0,0,0,0] if c==16013 else list(ZERO)
  if not existing:self.fund(p,pool)
  ok=self.allowed() if expected is None else expected;cost=cost_ref or self.selected_cost()
  if not ok:self.emit('activate','source',value=0);self.emit('assert_stack',value=0);self.emit('assert_choices_consumed');self.done();return False
  after,clicks=self.pay_from_pool(p,fee);conditional=k in ('damping','conditional_cost_control') and p==0 and c in (7078,5057,2059,6389)
  if conditional:
   prompt='Select an artifact to sacrifice.' if c==7078 else 'Select a creature to sacrifice.' if c==5057 else 'Select a Forest to sacrifice'
   self.emit('choose_target_if_offered',cost,player=p,prop=prompt,value=self.rows[self.objects[cost]['name']]['csvid'])
  elif p==0 and c in (7078,5057,2059,6389):self.emit('choose_target',cost,player=p)
  auto=p==1 and c in FLEX and k in ('damping','auto_palette_control');self.auto_palette=auto
  if auto:self.emit('present_ai_dialogs',value=0)
  output=self.output()
  if c==1805:
   for col in clicks:self.emit('choose_mana',player=p,color=col)
  if not auto:
   if c in ANY_COLOR:self.emit('choose_color',player=p,value=next(i for i,n in enumerate(output) if n))
   if c in WOODS:
    for col in (3,4):
     for _ in range(output[col]):self.emit('choose_color',player=p,value=col)
  if c!=1805:
   for col in clicks:self.emit('choose_mana',player=p,color=col)
  if conditional:self.emit('seal_conditional_choice')
  self.emit('activate','source',value=1)
  if conditional:self.emit('finish_conditional_choice',value=1 if k=='conditional_cost_control' else -1)
  self.wallet[p]=[a+b for a,b in zip(after,output)];self.move(cost,'graveyard')
  if c in WOODS:self.tapped['source']=1
  self.emit('assert_stack',value=0);self.emit('assert_choices_consumed');self.done();return True
 def tap_real(self,r='source'):
  q=self.objects['tapper']['player'];self.fund(q,[0,0,0,0,0,1] if self.objects['tapper']['name']=='Scepter of Dominance' else [1,0,0,0,0,0]);self.emit('choose_target',r,player=q);self.emit('activate','tapper',value=1);self.wallet[q]=list(ZERO);self.tapped['tapper']=1;self.emit('assert_stack',value=1);self.settle();self.tapped[r]=1;self.done()
 def untap_real(self):
  q=self.objects['untapper']['player'];self.emit('choose_target','source',player=q);self.emit('activate','untapper',value=1);self.tapped['untapper']=1;self.emit('assert_stack',value=1);self.settle();self.tapped['source']=0;self.done()
 def run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if k in ('source_short','source_wrong_color','source_colorless'):
   fee=self.cost('source')
   if k=='source_short':fee[0 if fee[0] else next(i for i in range(1,6) if fee[i])]-=1
   elif k=='source_colorless':fee=[1,0,0,0,0,0]
   else:fee=[sum(fee),0,0,0,0,0]
   self.fund(p,fee);self.emit('cast','source',value=0);self.emit('require_card','source',prop='in_hand',value=1);self.done();return
  self.cast_paid('source')
  if k=='source_countered':self.cast_paid('counter',response=True);self.settle(response=True);self.move('counter','graveyard');self.move('source','graveyard');self.done();return
  self.settle();self.enter('source');self.done()
  if k in ('paid','payment_other'):return
  if k in ('source_bounced','source_replayed','source_destroyed','source_exiled'):
   self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard');self.move('source','graveyard' if k=='source_destroyed' else 'exile' if k=='source_exiled' else 'hand');self.done()
   if k=='source_replayed':self.emit('bind_hand','source',player=p,value=c,index=-1);self.cast_paid('source');self.settle();self.enter('source');self.done()
   return
  if k in ('counter_layer','pump_expiry'):
   self.cast_paid('layer',targets=('source',));self.settle();self.move('layer','graveyard');self.counter_bonus=int(k=='counter_layer');self.pump_bonus=3 if k=='pump_expiry' else 0;self.done()
   if k=='pump_expiry':self.emit('cleanup');self.cleanup_model();self.done();return
  if k in ('humility','humility_restore','lignify','lignify_restore'):
   if c in CREATURES:self.next_turn();self.next_turn()
   self.blank()
   if not k.endswith('restore') or c in CREATURES:self.activate_mana()
   if not k.endswith('restore'):return
   # Noncreatures can still produce while Humility is present; their self-sacrifice has already ended the source.
   if self.objects['source']['zone']!='battlefield':return
   self.cast_paid('restore',targets=('blank',));self.settle();self.move('restore','graveyard');self.move('blank','graveyard');self.humility=False;self.lignified=False;self.done()
  if k.startswith('control'):
   self.next_turn();self.cast_paid('theft',targets=('source',));self.settle();self.enter('theft');self.objects['source']['player']=q;self.auras['theft']='source';self.valid_ref=False;self.done();self.emit('bind_permanent','source',player=q,value=c,index=-1);self.valid_ref=True;self.fresh_source=True
   if k=='control_return':
    self.next_turn();self.cast_paid('restore',targets=('theft',));self.settle();self.move('restore','graveyard');self.move('theft','graveyard');self.objects['source']['player']=p;self.valid_ref=False;self.done();self.emit('bind_permanent','source',player=p,value=c,index=-1);self.valid_ref=True;return
  if k not in ('fresh','animated_fresh','animated_self_cost','animated_zero_dies'):self.next_turn();self.next_turn()
  if k=='offturn':self.next_turn()
  if k in ('attack','defend'):self.combat(defend=k=='defend',mature=False);return
  if k in ('suppression','damping','heartstone','protected_cost','indestructible_cost'):
   r='modifier' if k in ('suppression','damping','heartstone') else 'land_shield' if c in WOODS else 'shield' if k=='protected_cost' else None
   if r:
    if self.current!=self.objects[r]['player']:self.next_turn()
    self.cast_paid(r,targets=(self.selected_cost(),) if r=='shield' else ());self.settle();self.enter(r)
    if r=='shield':self.auras[r]=self.selected_cost()
    self.done()
  if k=='recolor':self.emit('choose_target','source',player=q);self.emit('activate','lens',value=1);self.tapped['lens']=1;self.emit('assert_stack',value=1);self.emit('choose_color',player=q,value=2);self.settle();self.color_overrides['source']={'U'};self.done()
  if k=='type_added':self.emit('choose_target','fuel',player=q);self.emit('activate','coating',value=1);self.tapped['coating']=1;self.emit('assert_stack',value=1);self.settle();self.added_artifacts.add('fuel');self.done()
  if k=='other_controlled_cost':self.cast_paid('theft_cost',targets=('own',));self.settle();self.enter('theft_cost');self.objects['own']['player']=p;self.auras['theft_cost']='own';self.emit('bind_permanent','own',player=p,value=self.rows['Grizzly Bears']['csvid'],index=-1);self.done()
  if k in ('type_removed','type_restore'):
   self.cast_paid('seas',targets=('fuel',));self.settle();self.enter('seas');self.auras['seas']='fuel';self.land_types['fuel']={'Island'};self.draw(p,1);self.done()
   if k=='type_restore':self.cast_paid('restore_type',targets=('seas',));self.settle();self.move('restore_type','graveyard');self.move('seas','graveyard');self.land_types.clear();self.done()
  if k.startswith('animated'):
   if self.current!=q:self.next_turn()
   self.cast_paid('march');self.settle();self.enter('march');self.animated=True
   for r,o in list(self.objects.items()):
    if o['zone']=='battlefield' and self.is_creature(r) and self.stats(r)[1]==0:self.move(r,'graveyard')
   self.done()
  if 'tapper' in self.objects:self.tap_real('fuel' if k=='cost_tapped' else 'source')
  if not self.activate_mana():return
  if k in ('spend','cleanup'):self.cash_cast('spender',topup=c in WOODS)
  if k=='cleanup':self.emit('cleanup');self.cleanup_model();self.done();return
  if k=='ability_counter_denied':self.fund(q,self.cost('counter_ability'));self.emit('cast','counter_ability',value=0);self.emit('require_card','counter_ability',prop='in_hand',value=1);self.done();return
  if k in ('repeat','repeat_spend'):
   if c in WOODS:
    if p==1:self.emit('play_land','fuel2',value=1);self.enter('fuel2');self.done()
    self.untap_real();self.activate_mana(existing=True,cost_ref='fuel2')
   elif c==7078:self.cash_cast('fuel2');self.activate_mana(existing=True,cost_ref='fuel2')
   else:self.cash_cast('fuel2',topup=True);self.activate_mana(existing=True,cost_ref='fuel2')
   if k=='repeat_spend':self.cash_cast('spender',topup=True)
   return
  if c in WOODS and p==1 and k=='repeat_tapped_denied':self.emit('play_land','fuel2',value=1);self.enter('fuel2');self.done()
  if k in ('repeat_denied','repeat_tapped_denied','repeat_empty_denied'):self.activate_mana(existing=True,expected=False)

def Board(c,name,mode,owner,rows,oracle):return SacrificeMatrix(c,name,mode,owner,rows,oracle) if mode in MATRIX_MODES[c] else _SacrificePilotBoard(c,name,mode,owner,rows,oracle)
_SacrificeOperations=operations
def operations(raw):
 for s in raw:
  if s[0]=='choose_target_if_offered':yield dict(op=s[0],ref=s[1],player=s[4],prompt=s[3],value=s[5])
  elif s[0]=='seal_conditional_choice':yield dict(op=s[0])
  elif s[0]=='finish_conditional_choice':yield dict(op=s[0],value=s[5])
  elif s[0]=='assert_mana_total':yield dict(op=s[0],player=s[4],value=s[5])
  else:yield from _SacrificeOperations([s])
def expand(name,c,d,s,selected,rows,oracle):
 out=_SacrificePilotExpand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if row['_recipe']['variant'].rsplit('_',1)[0] in MATRIX_MODES[c]:row['_recipe']['covered_clauses']=d['oracle_text'].splitlines()+['Whole source identity and actual source casting, generic/colored/hybrid inputs, five colors or all four red/green distributions, actual resource sacrifices, spending/repeat/no-stack/counter attempt, current types/controller/shroud/indestructible/timing/animation/lifecycle/blank/restore/modifier exceptions.'];row['_recipe']['untested_components']=['32 literal pilots retained. AI sacrifice resources uniquely eligible; specific additional Ironworks costs use the human chooser. Self-sacrifice any-color Damping uses seat1 automatic palette, exact total and permitted-color bounds plus actual costs; paired positive controls prevent treating missing transport as bugs. Arbitrary multiplayer excluded.']
 return out

def payment_mode(c,k,p):return p==1 and c in FLEX and k in ('damping','auto_palette_control')
class PaymentMatrix(SacrificeMatrix):
 def tap_payment_fuel(self):
  self.cast_paid('payment_tapper',targets=('fuel',));self.emit('choose_dialog',player=self.foe,value=0);self.settle();self.move('payment_tapper','graveyard');self.tapped['fuel']=1;self.payment_tapped=True;self.done()
 def build(self):
  super().build()
  if payment_mode(self.csvid,self.mode,self.owner):
   self.add('mana_spell','Blaze',self.owner,'hand');self.payment_tapped=False
   if self.csvid in WOODS:self.drop('wrong_land');self.add('payment_tapper','Twiddle',self.foe,'hand')
 def activate_mana(self,*,existing=False,cost_ref=None,expected=None):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe
  if not payment_mode(c,k,p):return super().activate_mana(existing=existing,cost_ref=cost_ref,expected=expected)
  if self.current!=p:self.next_turn()
  if c in WOODS and not self.payment_tapped:self.tap_payment_fuel()
  fee=[0,0,0,0,1,0] if c==1423 else self.base_fee();self.fund(p,fee);x=1 if c==1423 else sum(self.output())-1
  # Pay the fixed red symbol before Blaze asks for X.
  if c==1805:self.emit('choose_dialog',player=p,value=0)
  if c in WOODS:
   # The first mana is automatically assigned to red.
   for _ in range(2):self.emit('choose_color',player=p,value=4)
  self.emit('choose_x_if_offered','mana_spell',player=p,prop='Choose X',value=x,index=self.rows['Blaze']['csvid']);self.emit('choose_player',player=p,value=q)
  self.emit('seal_conditional_choice')
  self.emit('cast','mana_spell',value=1);self.emit('finish_conditional_choice',value=-1)
  self.wallet[p]=list(ZERO);self.move(self.selected_cost(),'graveyard')
  if c in WOODS:self.tapped['source']=1
  self.move('mana_spell','stack');self.stack=1;self.emit('assert_stack',value=1);self.emit('assert_choices_consumed');self.state();self.settle();self.move('mana_spell','graveyard');self.life[q]-=x;self.done();return True
def Board(c,name,mode,owner,rows,oracle):return PaymentMatrix(c,name,mode,owner,rows,oracle) if mode in MATRIX_MODES[c] else _SacrificePilotBoard(c,name,mode,owner,rows,oracle)
_PaymentOperations=operations
def operations(raw):
 for s in raw:
  if s[0]=='choose_x_if_offered':yield dict(op=s[0],ref=s[1],player=s[4],prompt=s[3],value=s[5],source_csvid=s[7])
  else:yield from _PaymentOperations([s])
_PaymentExpand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_PaymentExpand(name,c,d,s,selected,rows,oracle)
 for row in out:
  k,p=row['_recipe']['variant'].rsplit('_',1)
  if payment_mode(c,k,int(p)):row['_recipe']['covered_clauses']=d['oracle_text'].splitlines()+['Actual Blaze casting, paid entirely from the real source mana ability plus its own prepared activation fee. Closed exact X frame carries the real player target only when offered. Entire generated pool is consumed, actual sacrifice/tap/ownership and Blaze stack/graveyard and damage are independent expectations. Forest fuel is actually tapped using opposing Icy Manipulator and other own lands excluded, so it cannot fund the spell.'];row['_recipe']['untested_components']=['An arbitrary AI palette is not Oracle. Required spell payment consumes every generated mana without prescribing a preferred remaining color. Correct-source casting availability is tested by an actual complete cast attempt, not a preliminary can-cast probe. No implicit or unused color choices, harness failures or preferences Known.']
 return out

MATRIX_MODES[1423]=tuple(k for k in MATRIX_MODES[1423] if k!='damping')

_PetalPaymentExpand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_PetalPaymentExpand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if c==1423 and row['_recipe']['variant']=='auto_palette_control_1':row['_recipe']['covered_clauses']=d['oracle_text'].splitlines()+['Actual Lotus Petal mana ability pays the generic X1 component of a real Blaze cast. One prepared red pays the fixed red symbol; actual tap/sacrifice produces the other mana, both mana are spent, Blaze deals1 and goes to its owner graveyard. Exact conditional X frame carries only the real player target; native generic payment chooses the produced color automatically.'];row['_recipe']['untested_components']=['Petal under Damping Matrix is not included: the existing released conditional input API cannot root a color choice occurring before X. No raw availability or unscripted choice is classified Known. Other complete source, cost, color, spending, timing, animation and lifecycle matrix cases remain independent.']
 return out

_TimingExpand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_TimingExpand(name,c,d,s,selected,rows,oracle)
 for row in out:
  k,p=row['_recipe']['variant'].rsplit('_',1)
  if payment_mode(c,k,int(p)) and c in WOODS:row['_recipe']['covered_clauses']=d['oracle_text'].splitlines()+['Actual legal-main Blaze X2 cast must use the real source mana ability and spend all three produced mana. An actual opposing Twiddle taps the sole own Forest immediately before payment; no other owned land is present. Damping does not prohibit casting that Instant. Actual source tap, Forest sacrifice, physical ownership, no residual mana, Blaze stack/graveyard and2 player damage remain independent expectations.'];row['_recipe']['untested_components']=['The exact closed X frame carries only the actual player target. No unscripted/unconsumed choices or AI palette preference is accepted. All source-controller payment probes return to that controller main phase after an opposing modifier cast.']
 return out
