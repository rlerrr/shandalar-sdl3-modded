"""Whole pinned characteristic creature size rules."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle
FAMILY='static_spell_casting_cost_and_permission_rules';PREFIX='StaticSpellCastingCostAndPermissionRulesRecipe';SEED=10066
PROFILE=Path(__file__).parent/'data/static_spell_casting_cost_and_permission_rules_wave9_profiles.json'
IDS={6681:'controller_cannot_cast_creatures',3043:'controller_cannot_cast_creatures',7198:'all_only_own_turn_spells',6387:'all_noncreature_tax',15249:'all_noncreature_tax_and_flying',12275:'all_noncreature_tax_and_first_strike',10796:'all_nonartifact_tax',16109:'controller_creature_tax'}
MODES=('condition',)
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,printed_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),effect=IDS[c],printed_keywords=o['keywords'])
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in IDS or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole static casting source required')
 return parameters(o,c)
def variants(s):return [f'{k}_{p}' for k in ('condition','count_changed') for p in (0,1)]

def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or d.get('variants')!=variants(s):raise ValueError('Exact whole static casting matrix required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for n,p in profiles()[group].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned static casting source/witness '+n)























TAXES={6387,15249,12275,10796,16109}
class Board(Ledger):
 def build(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.damage={};self.add('foe','Goblin Piker',q,'battlefield')
  if c==7198:self.add('own_spell','Shock',p,'hand');self.add('foe_spell','Shock',q,'hand')
  else:
   creature=k=='condition' if c in (6681,3043,10796,16109) else k=='count_changed';name='Grizzly Bears' if creature else 'Spellbook' if c==10796 else 'Shock';self.add('target',name,p,'hand')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def taxed(self,r):
  if self.objects['source']['zone']!='battlefield':return False
  o=self.oracle[self.objects[r]['name']];creature='Creature' in o['type_line'];artifact='Artifact' in o['type_line'];return (self.csvid in (6387,15249,12275) and not creature) or (self.csvid==10796 and not artifact) or (self.csvid==16109 and creature and self.objects[r]['player']==self.objects['source']['player'])
 def cost(self,r):
  o=self.oracle[self.objects[r]['name']];fee=list(ZERO) if o['mana_cost']=='{0}' else cost_from_oracle(o);fee[0]+=int(self.taxed(r));return fee
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p);self.emit('assert_zone',player=p,zone=1,value=sum(o['zone']=='battlefield' and o['player']==p for o in self.objects.values()))
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and 'Creature' in self.oracle[o['name']]['type_line']:
    d=self.oracle[o['name']]
    for prop,v in zip(('power','toughness','tapped','damage'),(int(d['power']),int(d['toughness']),self.tapped[r],self.damage.get(r,0))):self.observe(r,prop,v)
 def enter(self,r):self.move(r,'battlefield');self.tapped[r]=0;self.emit('bind_permanent',r,player=self.objects[r]['player'],value=self.rows[self.objects[r]['name']]['csvid'],index=-1);self.emit('require_card',r,prop='in_play',value=1)
 def next_turn(self):
  assert self.wallet==[list(ZERO),list(ZERO)];self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current);self.damage.clear()
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=0
  self.done()
 def combat_keyword(self):
  self.next_turn();self.next_turn();self.emit('begin_attackers');self.emit('attack','source',value=1);self.tapped['source']=1;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('block','foe',other='source',value=int(self.csvid==12275));self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat')
  if self.csvid==12275:self.move('foe','graveyard')
  else:self.life[self.foe]-=2
  self.done()
 def run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done();self.cast_paid('source');self.settle();self.enter('source');self.done()
  if c==7198:
   if k=='count_changed':self.next_turn()
   allowed=self.current;denied=1-allowed;r='own_spell' if allowed==p else 'foe_spell';d='foe_spell' if allowed==p else 'own_spell';self.cast_paid(r,player_target=denied);self.state();self.emit('assert_stack',value=1);self.fund(denied,self.cost(d));self.emit('cast_response',d,value=0);self.emit('require_card',d,prop='in_hand',value=1);self.emit('assert_stack',value=1);self.emit('assert_choices_consumed');self.state();self.settle();self.move(r,'graveyard');self.life[denied]-=2;self.done();return
  if c in (6681,3043) and k=='condition':self.fund(p,self.cost('target'));self.emit('cast','target',value=0);self.emit('require_card','target',prop='in_hand',value=1);self.done();return
  if c in TAXES and k=='condition':fee=self.cost('target');fee[0]-=1;self.fund(p,fee);self.emit('cast','target',value=0);self.emit('require_card','target',prop='in_hand',value=1);self.done()
  target=self.oracle[self.objects['target']['name']];self.cast_paid('target',player_target=q if target['name']=='Shock' else None);self.settle()
  if 'Creature' in target['type_line'] or 'Artifact' in target['type_line']:self.enter('target')
  else:self.move('target','graveyard');self.life[q]-=2
  self.done()
  if c in (15249,12275) and k=='count_changed':self.combat_keyword()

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
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines()+['Eight whole sources with actual paid source entry and physical printed identity. Taxed spell first fails at exact base mana, then pays actual extra generic; exempt creature/artifact/noncreature counterpart pays base. Own-creature prohibition distinguishes real creature denial versus legal Shock. Dosan proves both players current-turn Shock and opposite-seat response denial while real spell remains pending. Wingmare actually denies ground block and hits2; Thalia actually first-strikes Piker before retaliation.'],untested_components=['Full batch066 expansion-plan obligations before enrollment. Shared Thorn handler is not a substitute for whole creature or printed keyword.'])))
 return out



_StaticPilotBoard=Board
_StaticPilotExpand=expand
_HybridPilotBoard=_StaticPilotBoard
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

COMMON=('paid','source_countered','source_bounced','source_replayed','source_destroyed','source_exiled','counter_layer','pump_expiry','source_pending','pending_add','pending_remove','humility','humility_restore','lignify','lignify_restore','control_return','control_probe','control_new','probe_instant','probe_sorcery','probe_artifact','probe_enchantment','probe_creature','probe_artifact_creature','probe_land','probe_opposing','probe_offturn_instant','ability_exempt','trigger_exempt','before_source_probe','source_removed_before_probe','source_returned_before_probe','reduction','reduction_floor','reduction_before_source','own_turn_response')
MATRIX_MODES={c:COMMON for c in IDS}
for c in TAXES:MATRIX_MODES[c]+=('cumulative_tax',)
MATRIX_MODES[7198]+=('offturn_flash_creature','opposing_turn_creature','opposing_turn_sorcery')
KEYWORD_MODES=('attack_unblocked','attack_blocked','defend','defend_fresh','defend_tapped','keyword_lost_attack','keyword_restored_attack','keyword_lost_defend','lignify_keyword','lignify_restored_attack','control_combat')
for c in (15249,12275):MATRIX_MODES[c]+=KEYWORD_MODES
MATRIX_MODES[15249]+=('flying_air_attack','flying_reach_attack','flying_air_defend','flying_lost_defend')
MATRIX_MODES[12275]+=('first_strike_peer','first_strike_peer_defend')
def variants(s):return [f'{k}_{p}' for k in ('condition','count_changed',*MATRIX_MODES[s['csvid']]) for p in (0,1)]

class StaticMatrix(HybridMatrix):
 def build(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.matrix_init();self.damage={};self.auras={};self.lignified=False;self.land_types={};self.add('own','Grizzly Bears',p,'battlefield');self.add('foe','Goblin Piker',q,'battlefield')
  self.add('probe',self.probe_name(),q if k in ('probe_opposing','probe_offturn_instant','control_new','offturn_flash_creature','opposing_turn_creature','opposing_turn_sorcery') else p,'hand')
  if k in ('humility_restore','lignify_restore','control_probe'):self.add('probe2',self.probe_name(),p,'hand')
  if k=='source_countered':self.add('counter','Counterspell',q,'hand')
  if k in ('source_bounced','source_replayed','source_removed_before_probe','source_returned_before_probe','pending_remove'):self.add('answer','Boomerang',p,'hand')
  if k in ('source_destroyed','source_exiled'):self.add('answer','Murder' if k=='source_destroyed' else 'Swords to Plowshares',q,'hand')
  if k in ('counter_layer','first_strike_peer','first_strike_peer_defend'):self.add('layer','Burst of Strength',p,'hand')
  if k=='pump_expiry':self.add('layer','Giant Growth',p,'hand')
  if k in ('humility','humility_restore','keyword_lost_attack','keyword_restored_attack','keyword_lost_defend'):self.add('blank','Humility',p,'hand')
  if k in ('lignify','lignify_restore','lignify_keyword','lignify_restored_attack','flying_lost_defend'):self.add('blank','Lignify',p,'hand')
  if k in ('humility_restore','lignify_restore','keyword_restored_attack','lignify_restored_attack'):self.add('restore','Disenchant',p,'hand')
  if k=='lignify_keyword':self.add('aura','Holy Strength',p,'hand')
  if k.startswith('control_'):self.add('theft','Confiscate',q,'hand');self.add('restore','Disenchant',p,'hand')
  if k=='defend_tapped':self.add('untapper','Twiddle',p,'hand')
  if k in ('flying_air_attack','flying_air_defend','flying_lost_defend'):self.rename('foe','Wind Drake')
  if k=='flying_reach_attack':self.rename('foe','Giant Spider')
  if k in ('first_strike_peer','first_strike_peer_defend'):self.rename('foe','Boros Swiftblade')
  if k=='pending_add':self.add('amulet','Quicksilver Amulet',p,'battlefield')
  if k=='cumulative_tax':self.add('sphere','Sphere of Resistance',p,'hand')
  if k.startswith('reduction'):self.add('helm','Helm of Awakening',p,'hand')
  if k=='reduction_floor':self.add('helm2','Helm of Awakening',p,'hand')
  if k in ('source_pending','probe_offturn_instant','offturn_flash_creature','own_turn_response'):self.add('parent','Shock',q if k=='source_pending' else p,'hand')
  if k=='offturn_flash_creature':self.add('orrery','Vedalken Orrery',q,'battlefield')
  if k=='ability_exempt':self.add('ability','Prodigal Sorcerer',q if c==7198 else p,'battlefield')
  if k=='trigger_exempt':self.add('warden','Soul Warden',q,'battlefield')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def probe_name(self):
  k,c=self.mode,self.csvid
  if k=='pending_remove' and c in (6681,3043):return 'Shock'
  names={'probe_instant':'Shock','probe_sorcery':'Lava Spike','probe_artifact':'Spellbook','probe_enchantment':'Fervor','probe_creature':'Grizzly Bears','probe_artifact_creature':'Copper Myr','probe_land':'Forest','probe_offturn_instant':'Shock','offturn_flash_creature':'Grizzly Bears','opposing_turn_creature':'Grizzly Bears','opposing_turn_sorcery':'Lava Spike','source_removed_before_probe':'Grizzly Bears','source_returned_before_probe':'Grizzly Bears','control_probe':'Grizzly Bears','control_new':'Grizzly Bears','source_pending':'Shock','own_turn_response':'Shock'}
  if k in names:return names[k]
  if k=='pending_add':return 'Grizzly Bears'
  return 'Grizzly Bears' if c in (6681,3043,10796,16109) else 'Shock'
 def active(self):return self.objects['source']['zone']=='battlefield' and not self.humility and not self.lignified
 def taxed(self,r):
  if not self.active():return False
  o=self.oracle[self.objects[r]['name']];creature='Creature' in o['type_line'];artifact='Artifact' in o['type_line'];return (self.csvid in (6387,15249,12275) and not creature) or (self.csvid==10796 and not artifact) or (self.csvid==16109 and creature and self.objects[r]['player']==self.objects['source']['player'])
 def cost(self,r):
  o=self.oracle[self.objects[r]['name']];v=list(ZERO) if o.get('mana_cost') in ('{0}','') else cost_from_oracle(o)
  if 'Land' not in o['type_line']:v[0]=max(0,v[0]+int(self.taxed(r))+int(self.objects.get('sphere',{}).get('zone')=='battlefield')-sum(self.objects.get(h,{}).get('zone')=='battlefield' for h in ('helm','helm2')))
  return v
 def allowed(self,r):
  if not self.active():return True
  seat=self.objects[r]['player'];creature='Creature' in self.oracle[self.objects[r]['name']]['type_line'];return not((self.csvid in (6681,3043) and seat==self.objects['source']['player'] and creature) or (self.csvid==7198 and seat!=self.current))
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p);self.emit('assert_zone',player=p,zone=1,value=sum(o['zone']=='battlefield' and o['player']==p for o in self.objects.values()))
  for r,o in self.objects.items():
   if o['zone']!='battlefield' or 'Creature' not in self.oracle[o['name']]['type_line']:continue
   vals=dict(zip(('power','toughness'),self.stats(r)));vals.update(tapped=self.tapped[r],damage=self.damage.get(r,0))
   if r=='source':vals['plus1_counters']=self.counter_bonus
   for prop,v in vals.items():
    if r=='source' and not self.valid_ref:self.emit('assert_matching_permanents',player=o['player'],index=self.csvid,prop=prop,value=v)
    else:self.observe(r,prop,v)
  if self.objects['source']['zone']=='battlefield':
   color=sum(1<<{'B':1,'U':2,'G':3,'R':4,'W':5}[x] for x in self.oracle[self.name]['colors']);self.emit('assert_matching_permanents',player=self.objects['source']['player'],index=self.csvid,prop='color',value=color);self.emit('assert_matching_permanents',player=self.objects['source']['player'],index=self.csvid,prop='artifact',value=int('Artifact' in self.oracle[self.name]['type_line']))
 def enter(self,r):
  MatrixLifecycle.enter(self,r)
  if self.objects.get('warden',{}).get('zone')=='battlefield' and r!='warden' and 'Creature' in self.oracle[self.objects[r]['name']]['type_line']:self.life[self.objects['warden']['player']]+=1
 def return_blank(self):
  self.cast_paid('restore',targets=('blank',));self.settle();self.move('restore','graveyard');self.move('blank','graveyard');self.humility=False;self.lignified=False;self.done()
 def denied(self,r,*,response=False):
  p=self.objects[r]['player'];self.fund(p,self.cost(r));self.emit('cast_response' if response else 'cast',r,value=0);self.emit('require_card',r,prop='in_hand',value=1);self.emit('assert_choices_consumed')
  if response:self.state();self.emit('assert_stack',value=1)
  else:self.done()
 def finish_probe(self,r):
  o=self.oracle[self.objects[r]['name']]
  if any(t in o['type_line'] for t in ('Creature','Artifact','Enchantment')):self.enter(r)
  else:self.move(r,'graveyard');self.life[1-self.objects[r]['player']]-=3 if o['name']=='Lava Spike' else 2
  self.done()
 def probe(self,r='probe',*,response=False):
  if not self.allowed(r):self.denied(r,response=response);return False
  o=self.oracle[self.objects[r]['name']];p=self.objects[r]['player']
  if 'Land' in o['type_line']:self.emit('play_land',r,value=1);self.enter(r);self.done();return True
  self.cast_paid(r,response=response,player_target=1-p if o['name'] in ('Shock','Lava Spike') else None)
  if response:self.settle(response=True);self.move(r,'graveyard');self.life[1-p]-=2;return True
  self.settle();self.finish_probe(r);return True
 def keyword(self,r,k):return not self.humility and not(r=='source' and self.lignified) and k in self.oracle[self.objects[r]['name']]['keywords']
 def can_block(self,blocker,attacker):return not self.tapped[blocker] and (not self.keyword(attacker,'Flying') or self.keyword(blocker,'Flying') or self.keyword(blocker,'Reach'))
 def combat(self,*,defend=False,force_unblocked=False,mature=True):
  if mature:self.next_turn();self.next_turn()
  p=self.objects['source']['player'];q=1-p
  if defend:
   if self.current!=q:self.next_turn()
   if self.mode=='defend_tapped':self.cast_paid('untapper',targets=('source',));self.emit('choose_dialog',player=self.owner,value=0);self.settle();self.move('untapper','graveyard');self.tapped['source']=1;self.done()
   attacker='foe';self.emit('begin_attackers');self.emit('attack',attacker,value=1);self.tapped[attacker]=1;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');legal=self.can_block('source',attacker);self.emit('block','source',other=attacker,value=int(legal));blocker='source' if legal else None
   if not legal and self.can_block('own',attacker):self.emit('block','own',other=attacker,value=1);blocker='own'
  else:
   attacker='source';self.emit('begin_attackers');self.emit('attack',attacker,value=1);self.tapped[attacker]=1;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');legal=self.can_block('foe',attacker) and not force_unblocked
   if not force_unblocked:self.emit('block','foe',other=attacker,value=int(legal))
   blocker='foe' if legal else None
  self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.fight(attacker,blocker);self.done()
 def run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if k=='before_source_probe':self.probe();return
  if k=='reduction_before_source':self.cast_paid('helm');self.settle();self.enter('helm');self.done()
  if k=='pending_add':
   self.cast_paid('probe');self.state();self.emit('assert_stack',value=1);self.fund(p,[4,0,0,0,0,0]);self.emit('activate_response','amulet',value=1);self.wallet[p]=list(ZERO);self.tapped['amulet']=1;self.emit('assert_stack',value=2);self.emit('choose_zone_card',player=p,value=c);self.settle(response=True);self.enter('source');self.finish_probe('probe');return
  self.cast_paid('source')
  if k=='source_countered':self.cast_paid('counter',response=True);self.settle(response=True);self.move('counter','graveyard');self.move('source','graveyard');self.done();self.probe();return
  if k=='source_pending':self.cast_paid('parent',response=True,player_target=p);self.settle(response=True);self.move('parent','graveyard');self.life[p]-=2;self.enter('source');self.done();return
  self.settle();self.enter('source');self.done()
  if k in ('paid','source_pending','trigger_exempt'):return
  if k in ('source_bounced','source_replayed','source_destroyed','source_exiled','source_removed_before_probe','source_returned_before_probe'):
   power=max(0,self.stats()[0])
   if k in ('source_destroyed','source_exiled') and self.current!=q:self.next_turn()
   self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard')
   if k=='source_exiled':self.life[p]+=power
   self.move('source','graveyard' if k=='source_destroyed' else 'exile' if k=='source_exiled' else 'hand');self.done()
   if self.current!=p:self.next_turn()
   if k in ('source_replayed','source_returned_before_probe'):self.emit('bind_hand','source',player=p,value=c,index=-1);self.cast_paid('source');self.settle();self.enter('source');self.done()
   if k in ('source_removed_before_probe','source_returned_before_probe'):self.probe()
   return
  if k in ('counter_layer','pump_expiry','first_strike_peer','first_strike_peer_defend'):
   self.cast_paid('layer',targets=('source',));self.settle();self.move('layer','graveyard')
   if k=='pump_expiry':self.pump_bonus=3
   else:self.counter_bonus=1;self.tapped['source']=0
   self.done()
   if k=='pump_expiry':self.emit('cleanup');self.cleanup_model();self.done();return
   if k=='counter_layer':self.probe();return
  if 'blank' in self.objects:
   self.blank()
   if k in ('humility','humility_restore','lignify','lignify_restore'):
    self.probe()
    if k.endswith('restore'):self.return_blank();self.probe('probe2')
    return
   if k in ('keyword_restored_attack','lignify_restored_attack'):self.return_blank()
  if k in ('reduction','reduction_floor','cumulative_tax'):
   for r in (('sphere',) if k=='cumulative_tax' else ('helm','helm2') if k=='reduction_floor' else ('helm',)):self.cast_paid(r);self.settle();self.enter(r);self.done()
   self.probe();return
  if k=='reduction_before_source':self.probe();return
  if k.startswith('control_'):
   self.next_turn();self.cast_paid('theft',targets=('source',));self.settle();self.enter('theft');self.objects['source']['player']=q;self.valid_ref=False;self.done();self.emit('bind_permanent','source',player=q,value=c,index=-1);self.valid_ref=True
   if k=='control_new':self.probe();return
   self.next_turn()
   if k=='control_probe':self.probe()
   if k=='control_combat':self.next_turn();self.combat(force_unblocked=True)
   if self.current!=p:self.next_turn()
   self.cast_paid('restore',targets=('theft',));self.settle();self.move('restore','graveyard');self.move('theft','graveyard');self.objects['source']['player']=p;self.valid_ref=False;self.done();self.emit('bind_permanent','source',player=p,value=c,index=-1);self.valid_ref=True
   if k=='control_probe':self.probe('probe2')
   return
  if k=='pending_remove':
   if not self.allowed('probe'):return self.probe()
   o=self.oracle[self.objects['probe']['name']];self.cast_paid('probe',player_target=q if o['name']=='Shock' else None);self.state();self.emit('assert_stack',value=1);self.cast_paid('answer',response=True,targets=('source',));self.settle(response=True);self.move('answer','graveyard');self.move('source','hand');self.finish_probe('probe');return
  if k in ('probe_offturn_instant','offturn_flash_creature'):
   self.cast_paid('parent',player_target=q);responded=self.probe(response=True)
   if not responded:self.settle()
   self.move('parent','graveyard');self.life[q]-=2;self.done();return
  if k=='own_turn_response':
   self.cast_paid('parent',player_target=q);responded=self.probe(response=True)
   if not responded:self.settle()
   self.move('parent','graveyard');self.life[q]-=2;self.done();return
  if k=='ability_exempt':
   actor=self.objects['ability']['player'];self.emit('choose_player',player=actor,value=1-actor);self.emit('activate','ability',value=1);self.tapped['ability']=1;self.emit('assert_stack',value=1);self.settle();self.life[1-actor]-=1;self.done();return
  if k in ('probe_opposing','opposing_turn_creature','opposing_turn_sorcery'):self.next_turn();self.probe();return
  if k.startswith('probe_'):self.probe();return
  defend=k in ('defend','defend_fresh','defend_tapped','keyword_lost_defend','first_strike_peer_defend','flying_air_defend','flying_lost_defend')
  self.combat(defend=defend,force_unblocked=k=='attack_unblocked',mature=k!='defend_fresh')

def Board(c,name,mode,owner,rows,oracle):return StaticMatrix(c,name,mode,owner,rows,oracle) if mode in MATRIX_MODES[c] else _StaticPilotBoard(c,name,mode,owner,rows,oracle)
_StaticOperations=operations
def operations(raw):
 for s in raw:
  if s[0] in ('play_land','activate_response'):yield dict(op=s[0],ref=s[1],value=s[5])
  else:yield from _StaticOperations([s])
def expand(name,c,d,s,selected,rows,oracle):
 out=_StaticPilotExpand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if row['_recipe']['variant'].rsplit('_',1)[0] in MATRIX_MODES[c]:row['_recipe']['covered_clauses']=d['oracle_text'].splitlines()+['Whole printed identity and static rule. Both spell casters/types/current controllers, source absent/hand/pending/return/loss/restore, exact tax/source/reduction/additive costs and legal base exemptions. Real lands/activated/triggered effects, cast timing, pending add/remove and actual printed flying/first-strike attack/defense/layers/removal/restoration.'];row['_recipe']['untested_components']=['All32 pilot001 literal BODY/FULL rows retained. Arbitrary multiplayer and discretionary multi-blocker allocation outside scope. No synthetic permission, payment, keywords, counters, life, damage, type or controller state.']
 return out
