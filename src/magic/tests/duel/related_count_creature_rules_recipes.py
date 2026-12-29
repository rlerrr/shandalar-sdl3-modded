"""Whole pinned characteristic creature size rules."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle
FAMILY='related_count_creature_rules';PREFIX='RelatedCountCreatureRulesRecipe';SEED=9259
PROFILE=Path(__file__).parent/'data/related_count_creature_rules_wave9_profiles.json'
IDS={1631:'own_soldier_or_warrior_union_plus_two',7107:'all_other_creatures_same_name',12630:'own_other_creatures_same_name',5713:'all_other_squirrels_plus_two',2172:'all_green_creatures_plus_one_toughness',3931:'own_forest_toughness_power_two',323:'own_forest_toughness_power_one',12061:'opposing_creatures_plus_three'}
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
  if c==1631:
   self.add('own0','Elite Vanguard',p,'battlefield');self.add('own1','Goblin Piker',p,'battlefield');self.add('other','Grizzly Bears',p,'battlefield');self.add('foreign0','Elite Vanguard',q,'battlefield');self.add('grave_member','Elite Vanguard',p,'graveyard')
  elif c in (7107,12630,5713):
   self.add('own0',self.name,p,'battlefield');self.add('own1',self.name,p,'battlefield');self.add('foreign0',self.name,q,'battlefield');self.add('other','Grizzly Bears',p,'battlefield');self.add('grave_member',self.name,p,'graveyard')
  elif c==2172:
   self.add('own0','Elvish Mystic',p,'battlefield');self.add('own1','Grizzly Bears',p,'battlefield');self.add('foreign0','Grizzly Bears',q,'battlefield');self.add('noncreature_green','Seal of Strength',q,'battlefield');self.add('grave_member','Grizzly Bears',p,'graveyard')
  elif c in (323,3931):
   self.add('own0','Forest',p,'battlefield');self.add('own1','Forest',p,'battlefield');self.add('nonforest','Island',p,'battlefield');self.add('grave_member','Forest',p,'graveyard');self.add('green_creature','Grizzly Bears',p,'battlefield')
   for i in range(3):self.add(f'foreign{i}','Forest',q,'battlefield')
  else:
   self.add('own0','Hill Giant',q,'battlefield');self.add('foreign1','Hill Giant',q,'battlefield');self.add('foreign2','Grizzly Bears',q,'battlefield');self.add('noncreature','Spellbook',q,'battlefield');self.add('own_creature','Grizzly Bears',p,'battlefield');self.add('grave_member','Grizzly Bears',q,'graveyard')
  if k=='count_changed':self.add('change','Boomerang',p,'hand')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def cost(self,r):return cost_from_oracle(self.oracle[self.objects[r]['name']])
 def sub(self,o,t):return t in self.oracle[o['name']]['type_line'].split(' — ',1)[-1].split()
 def stats(self):
  c,p=self.csvid,self.objects['source']['player'];v=0
  for r,o in self.objects.items():
   if o['zone']!='battlefield':continue
   creature='Creature' in self.oracle[o['name']]['type_line']
   if c==1631:v+=int(o['player']==p and (self.sub(o,'Soldier') or self.sub(o,'Warrior')))
   elif c in (7107,12630):v+=int(r!='source' and creature and o['name']==self.name and (c==7107 or o['player']==p))
   elif c==5713:v+=int(r!='source' and self.sub(o,'Squirrel'))
   elif c==2172:v+=int(creature and 'G' in self.oracle[o['name']]['colors'])
   elif c in (323,3931):v+=int(o['player']==p and 'Land' in self.oracle[o['name']]['type_line'] and self.sub(o,'Forest'))
   else:v+=int(creature and o['player']!=p)
  if c==2172:return 2,1+v
  if c in (323,3931):return (1 if c==323 else 2),v
  v+=3 if c==12061 else 2;return v,v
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
 def run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done();self.cast_paid('source');self.settle();self.move('source','battlefield');self.tapped['source']=0
  copies=sum(o['zone']=='battlefield' and o['player']==p and o['name']==self.name for o in self.objects.values());self.emit('bind_permanent_copy' if copies>1 else 'bind_permanent','source',player=p,value=c,index=copies-1 if copies>1 else -1);self.done()
  if k=='count_changed':self.cast_paid('change',targets=('own0',));self.settle();self.move('change','graveyard');self.move('own0','hand');self.done()
  self.next_turn();self.next_turn();self.emit('begin_attackers');self.emit('attack','source',value=1);self.tapped['source']=1;power=self.stats()[0];self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.life[q]-=power;self.done()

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
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines()+['Pilot independently counts Soldier-or-Warrior physical union, global versus own other names, global other Squirrels, global green creatures, own Forest toughness with fixed printed power, and opposing creatures. Real paid source/Boomerang, full zones/fees/libs/life, maturation and real combat.'],untested_components=['Full eight-card expansion-plan obligations before enrollment. Relentless Rats any-number clause is a deck-construction allowance outside duel parser. No synthetic rules/type/name/life/count or AI preference Known.'])))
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


_CountPilotBoard=Board
_CountPilotExpand=expand
COMMON=('zero','one','many','late_add','late_remove','pending_add','pending_remove','source_bounced','source_replayed','source_destroyed','source_exiled','source_countered','short_color','counter_layer','pump_expiry','humility','humility_before','humility_zero','control_return','control_other_count','multiple_sources','lignify_other','lignify_source','combat_blocked')
MATRIX_MODES={c:COMMON for c in IDS}
for c in IDS:
 if c!=323:MATRIX_MODES[c]+=('short_generic',)
for c in (1631,5713):MATRIX_MODES[c]+=('changeling_live','changeling_grave','type_added','type_removed','tokens','token_dies')
MATRIX_MODES[1631]+=('kindred_warrior','kindred_soldier')
for c in (7107,12630,5713):MATRIX_MODES[c]+=('copy_token','copy_token_dies','mirrorweave','same_type_other_name')
MATRIX_MODES[2172]+=('multicolor','recolor_source','recolor_other','recolor_zero','tokens','token_dies','animated_lands')
for c in (323,3931):MATRIX_MODES[c]+=('nonbasic_forest','forest_type_removed','animated_lands','land_creature')
MATRIX_MODES[12061]+=('tokens','token_dies','animated_lands','artifact_creature')
for c in (1631,5713):MATRIX_MODES[c]+=('shields_after',)

def variants(s):return [f'{k}_{p}' for k in ('condition','count_changed',*MATRIX_MODES[s['csvid']]) for p in (0,1)]

class CountMatrix(MatrixLifecycle,_CountPilotBoard):
 def cost(self,r):
  return [2,0,2,0,0,0] if self.objects[r]['name']=='Mirrorweave' else super().cost(r)
 def effective_name(self,r):return self.name_overrides.get(r,self.objects[r]['name'])
 def type_line(self,r):return self.oracle[self.effective_name(r)]['type_line']
 def subtype(self,r,t):
  if r in self.land_overrides and t in ('Plains','Island','Swamp','Mountain','Forest'):return t in self.land_overrides[r]
  card=self.oracle[self.effective_name(r)];line=card['type_line'];printed=line.split(' — ',1)[1].split() if ' — ' in line else [];land=t in ('Plains','Island','Swamp','Mountain','Forest')
  if self.objects[r]['zone']=='battlefield' and r in self.type_overrides and not land:return t in self.type_overrides[r] or 'ALL' in self.type_overrides[r]
  return ('Changeling' in card['keywords'] and not land) or t in printed
 def qualifies(self,r):
  o=self.objects[r];c=self.csvid;p=self.objects['source']['player']
  if o['zone']!='battlefield':return False
  if c==1631:return o['player']==p and (self.subtype(r,'Soldier') or self.subtype(r,'Warrior'))
  if c in (7107,12630):return r!='source' and self.creature(r) and self.effective_name(r)==self.effective_name('source') and (c==7107 or o['player']==p)
  if c==5713:return r!='source' and self.subtype(r,'Squirrel')
  if c==2172:return self.creature(r) and 'G' in self.color_overrides.get(r,self.oracle[self.effective_name(r)]['colors'])
  if c in (323,3931):return o['player']==p and 'Land' in self.type_line(r) and self.subtype(r,'Forest')
  return self.creature(r) and o['player']!=p
 def member_name(self):return {1631:'Elite Vanguard',7107:self.name,12630:self.name,5713:self.name,2172:'Grizzly Bears',323:'Forest',3931:'Forest',12061:'Hill Giant'}[self.csvid]
 def rename_fixture(self,r,name):
  self.objects[r]['name']=name;self.setup=[(a,p,z,self.rows[name]['csvid'] if a==r else i,f) for a,p,z,i,f in self.setup]
 def build(self):
  _CountPilotBoard.build(self);self.matrix_init();self.name_overrides={};self.land_overrides={};self.source_lignified=False;self.shields_toughness=0;c,k,p,q=self.csvid,self.mode,self.owner,self.foe;qual=[r for r in self.objects if r!='source' and self.qualifies(r)]
  if k in ('zero','one','humility_zero','recolor_zero'):
   for r in qual[int(k=='one'):]:self.drop(r)
  if k=='many':
   for i in range(3):self.add(f'extra{i}',self.member_name(),q if c==12061 else p,'battlefield')
  if k=='control_other_count':
   for i in range(2):self.add(f'foreign_extra{i}',self.member_name(),q,'battlefield')
  if k=='late_add':self.add('addition',self.member_name(),q if c==12061 else p,'hand')
  if k=='pending_add':
   n='Shields of Velis Vel' if c in (1631,5713) else 'Cackling Counterpart' if c in (7107,12630) else 'Forest' if c in (323,3931) else 'Ashcoat Bear';self.add('addition',n,q if c==12061 else p,'hand')
   if c in (323,3931):self.add('scout','Sakura-Tribe Scout',p,'battlefield')
  if k in ('late_remove','pending_remove'):self.add('removal','Boomerang',p,'hand')
  if k in ('lignify_other','lignify_source'):self.add('lignify','Lignify',p,'hand')
  if k in ('changeling_live','changeling_grave'):self.add('changeling','Mothdust Changeling',p,'graveyard' if k=='changeling_grave' else 'battlefield')
  if k in ('type_added','type_removed'):self.add('amoeboid','Amoeboid Changeling',p,'battlefield')
  if k in ('kindred_warrior','kindred_soldier'):self.add('kindred',"Obsidian Battle-Axe" if k=='kindred_warrior' else "Veteran's Armaments",p,'battlefield')
  if k in ('tokens','token_dies'):
   self.add('token_spell','Chatter of the Squirrel' if c==5713 else 'Hunting Triad' if c==2172 else 'Raise the Alarm',q if c==12061 else p,'hand')
  if k in ('token_dies','copy_token_dies'):self.add('kill_token','Murder',p,'hand')
  if k in ('copy_token','copy_token_dies'):self.add('copier','Cackling Counterpart',p,'hand')
  if k=='mirrorweave':self.add('weave','Mirrorweave',p,'hand')
  if k=='shields_after':self.add('shields','Shields of Velis Vel',p,'hand')
  if k=='same_type_other_name':self.add('different','Typhoid Rats' if c==7107 else 'Young Wolf' if c==12630 else 'Mothdust Changeling',p,'battlefield')
  if k=='multicolor':self.add('multicolor','Qasali Pridemage',q,'battlefield')
  if k.startswith('recolor_'):self.add('lace','Lifelace' if k=='recolor_other' else 'Thoughtlace',p,'hand')
  if k=='recolor_other':self.add('not_green','Hill Giant',q,'battlefield')
  if k=='nonbasic_forest':self.rename_fixture('own0','Taiga')
  if k=='forest_type_removed':self.add('type_aura','Evil Presence',p,'hand');self.add('restore_type','Disenchant',p,'hand')
  if k=='animated_lands':
   self.add('animate','Natural Affinity',p,'hand')
   if c in (2172,12061):self.add('own_land','Forest',p,'battlefield');self.add('foe_land','Forest',q,'battlefield')
  if k=='land_creature':self.rename_fixture('own0','Dryad Arbor')
  if k=='artifact_creature':self.add('artifact_creature','Darksteel Myr',q,'battlefield')
  if k=='combat_blocked':self.add('blocker','Tree of Redemption',q,'battlefield')
  self.setup_common()
 def stats(self):
  if self.humility:a=b=1
  elif self.source_lignified:a,b=0,4
  else:
   v=sum(bool(self.qualifies(r)) for r in self.objects);c=self.csvid
   if c==2172:a,b=2,1+v
   elif c in (323,3931):a,b=(1 if c==323 else 2),v
   else:a=b=v+(3 if c==12061 else 2)
  v=self.counter_bonus+self.pump_bonus;return a+v,b+v+self.shields_toughness
 def emit(self,op,ref='',other='',prop='',**kw):
  if op=='bind_permanent' and ref=='source' and self.objects[ref]['zone']=='battlefield':
   p=self.objects[ref]['player'];count=sum(o['zone']=='battlefield' and o['player']==p and self.effective_name(r)==self.name for r,o in self.objects.items())
   if count>1:op='bind_permanent_copy';kw['index']=count-1
  return super().emit(op,ref,other,prop,**kw)
 def source_resolved(self):
  self.move('source','battlefield');self.tapped['source']=0;self.account_death()
  if self.objects['source']['zone']!='battlefield':self.done();return False
  # The cast reference survives resolution. Rebinding by copy ordinal can
  # select a pre-existing creature that received a pump while this was pending.
  self.emit('require_card','source',prop='in_play',value=1);self.done();return True
 def receipts(self,pools=(ZERO,ZERO)):
  from collections import Counter
  start=len(self.steps);super().receipts(pools);actual=Counter((o['player'],self.rows['Swamp']['csvid'] if r in self.land_overrides else self.rows[self.effective_name(r)]['csvid']) for r,o in self.objects.items() if o['zone']=='battlefield');seen=set()
  for i in range(start,len(self.steps)):
   s=list(self.steps[i])
   if s[0]=='assert_zone_multiplicity' and s[6]==ZONES['battlefield']:pair=(s[4],s[7]);s[5]=actual[pair];seen.add(pair);self.steps[i]=tuple(s)
  for p,c in sorted(actual.keys()-seen):self.emit('assert_zone_multiplicity',player=p,zone=ZONES['battlefield'],index=c,value=actual[p,c])
 def before_source(self):
  if self.mode=='pending_add' and self.csvid in (323,3931) or self.mode in ('type_added','type_removed'):self.next_turn();self.next_turn()
 def copied_token(self,*,response=False,target='source',spell='copier'):
  self.cast_paid(spell,targets=(target,),response=response);self.settle(response=response);self.move(spell,'graveyard');r='created_copy';p=self.owner;self.objects[r]=dict(name=self.name,player=p,zone='battlefield');self.owners[r]=p;self.tapped[r]=0;self.token_meta[r]={};count=sum(o['zone']=='battlefield' and o['player']==p and self.effective_name(z)==self.name for z,o in self.objects.items());self.emit('assert_zone_multiplicity',player=p,zone=1,index=self.csvid,value=count+int(response));self.emit('bind_permanent_copy',r,player=p,value=self.csvid,index=count-1);self.emit('assert_matching_permanents',player=p,index=self.csvid,prop='artifact',value=0)
  for prop,v in zip(('power','toughness'),self.stats()):self.observe(r,prop,v)
  return r
 def add_count(self,*,response=False):
  c,p=self.csvid,self.owner
  if c in (323,3931):
   if response:self.emit('activate_response','scout',value=1);self.tapped['scout']=1;self.stack+=1;self.emit('assert_stack',value=self.stack);self.emit('choose_zone_card',player=p,value=self.rows['Forest']['csvid']);self.settle(response=True)
   else:self.emit('play_land','addition',value=1)
   self.enter('addition')
  elif response and c in (7107,12630):self.copied_token(response=True,target='own0',spell='addition')
  elif response and c in (1631,5713):
   self.cast_paid('addition',player_target=p,response=True);self.settle(response=True);self.move('addition','graveyard')
   for r,o in self.objects.items():
    if o['zone']=='battlefield' and o['player']==p and self.creature(r):self.type_overrides[r]={'ALL'}
  else:
   if c==12061 and not response:self.next_turn()
   self.cast_paid('addition',response=response);self.settle(response=response);self.enter('addition')
  if not response:self.done()
 def remove_count(self,*,response=False):
  self.cast_paid('removal',targets=('own0',),response=response);self.settle(response=response);self.move('removal','graveyard');self.move('own0','hand');self.account_death()
  if not response:self.done()
 def extra_run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe
  if k=='pending_add' and c in (1631,5713):self.emit('cleanup');self.type_overrides.clear();self.done();return
  if k=='shields_after':
   self.cast_paid('shields',player_target=p);self.settle();self.move('shields','graveyard')
   for r,o in self.objects.items():
    if o['zone']=='battlefield' and o['player']==p and self.creature(r):self.type_overrides[r]={'ALL'}
   self.shields_toughness=1;self.done();self.emit('cleanup');self.type_overrides.clear();self.shields_toughness=0;self.done();return
  if k in ('lignify_other','lignify_source'):
   r='source' if k=='lignify_source' else 'green_creature' if c in (323,3931) else 'own0';self.cast_paid('lignify',targets=(r,));self.settle();self.enter('lignify');self.type_overrides[r]={'Treefolk'};self.no_abilities.add(r);self.source_lignified=r=='source';self.observe(r,'power',0);self.observe(r,'toughness',4);self.done();return
  if k in ('type_added','type_removed'):
   r='other' if k=='type_added' else 'own0';self.emit('choose_target',r,player=p);self.emit('choose_dialog',player=p,value=int(k=='type_removed'));self.emit('activate','amoeboid',value=1);self.tapped['amoeboid']=1;self.emit('assert_stack',value=1);self.emit('assert_choices_consumed');self.settle();self.type_overrides[r]={'ALL'} if k=='type_added' else set();self.done();self.emit('cleanup');self.type_overrides.clear();self.done();return
  if k in ('copy_token','copy_token_dies'):
   r=self.copied_token();self.done()
   if k=='copy_token_dies':self.cast_paid('kill_token',targets=(r,));self.settle();self.move('kill_token','graveyard');self.move(r,'ceased');self.done()
   return
  if k=='mirrorweave':
   self.cast_paid('weave',targets=('source',));self.settle();self.move('weave','graveyard')
   for r,o in self.objects.items():
    if r!='source' and o['zone']=='battlefield' and self.creature(r):self.name_overrides[r]=self.name
   self.done();self.emit('cleanup');self.name_overrides.clear();self.done();return
  if k in ('tokens','token_dies'):
   self.cast_paid('token_spell');self.settle();self.move('token_spell','graveyard');n='Squirrel' if c==5713 else 'Elf Warrior' if c==2172 else 'Soldier';count=1 if c==5713 else 3 if c==2172 else 2;seat=q if c==12061 else p;refs=[]
   for i in range(count):
    r=f'created{i}';refs.append(r);self.objects[r]=dict(name=n,player=seat,zone='battlefield');self.owners[r]=seat;self.tapped[r]=0;self.token_meta[r]={};self.emit('bind_permanent_copy',r,player=seat,value=self.rows[n]['csvid'],index=i);self.emit('assert_matching_permanents',player=seat,index=self.rows[n]['csvid'],prop='token',value=1);self.observe(r,'power',1);self.observe(r,'toughness',1);self.observe(r,'color',8 if c in (5713,2172) else 32)
   self.done()
   if k=='token_dies':self.cast_paid('kill_token',targets=(refs[0],));self.settle();self.move('kill_token','graveyard');self.move(refs[0],'ceased');self.done()
   return
  if k.startswith('recolor_'):
   r='not_green' if k=='recolor_other' else 'source';self.cast_paid('lace',targets=(r,));self.settle();self.move('lace','graveyard');self.color_overrides[r]={'G'} if k=='recolor_other' else {'U'};self.done();return
  if k=='forest_type_removed':
   self.cast_paid('type_aura',targets=('own0',));self.settle();self.enter('type_aura');self.land_overrides['own0']={'Swamp'};self.done();self.cast_paid('restore_type',targets=('type_aura',));self.settle();self.move('restore_type','graveyard');self.move('type_aura','graveyard');self.land_overrides.clear();self.done();return
  if k=='animated_lands':self.cast_paid('animate');self.settle();self.move('animate','graveyard');self.animated_lands=True;self.done();self.emit('cleanup');self.animated_lands=False;self.done();return
  if k=='combat_blocked':
   self.next_turn();self.next_turn();power=self.stats()[0];self.emit('begin_attackers');self.emit('attack','source',value=1);self.tapped['source']=1;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('block','blocker',other='source',value=1);self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.observe('blocker','damage',power);self.done()

def Board(c,name,mode,owner,rows,oracle):return (CountMatrix if mode in MATRIX_MODES[c] else _CountPilotBoard)(c,name,mode,owner,rows,oracle)

def expand(name,c,d,s,selected,rows,oracle):
 out=_CountPilotExpand(name,c,d,s,selected,rows,oracle)
 for r in out:
  if r['_recipe']['variant'].rsplit('_',1)[0] in MATRIX_MODES[c]:
   r['_recipe']['covered_clauses']=d['oracle_text'].splitlines()+['Independent physical Soldier/Warrior union, global versus own other creature names, global other Squirrels, global green creatures, own Forest toughness and opposing-creature boosts. Zero/one/many, present/pending changes, source/controller/cost/layers/Humility/counters/pump, real type/color/Changeling/Kindred/name-copy/token/land/combat contrasts.']
   r['_recipe']['untested_components']=['Original32 pilot BODY/FULL rows retained. Relentless any-number deck construction lies outside duel parser. No synthetic rules state/history; temporary copies and land active faces are projected only for physical-zone observer while logical original owned cards are retained. Arbitrary multiplayer and unforced AI allocation outside scope.']
 return out
_CountMatrixOperations=operations
def operations(raw):
 for s in raw:
  if s[0]=='activate_response':yield dict(op=s[0],ref=s[1],value=s[5])
  else:yield from _CountMatrixOperations([s])
