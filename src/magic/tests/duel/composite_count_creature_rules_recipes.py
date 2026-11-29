"""Whole pinned characteristic creature size rules."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle
FAMILY='composite_count_creature_rules';PREFIX='CompositeCountCreatureRulesRecipe';SEED=9158
PROFILE=Path(__file__).parent/'data/composite_count_creature_rules_wave9_profiles.json'
IDS={3006:'own_untapped_artifact_creature_land_union',3479:'all_shadow_creatures_power',6274:'all_zombies_battlefield_and_grave',9106:'own_forests_plus_treefolk_conditional_trample'}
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
  if c==3006:
   self.add('own0','Forest',p,'battlefield');self.add('own1','Plains',p,'battlefield');self.add('bear0','Grizzly Bears',p,'battlefield');self.add('bear1','Grizzly Bears',p,'battlefield');self.add('myr','Darksteel Myr',p,'battlefield');self.add('artifact','Spellbook',p,'battlefield');self.add('nonqualifying','Seal of Fire',p,'battlefield');self.add('grave_artifact','Spellbook',p,'graveyard');self.add('foreign0','Grizzly Bears',q,'battlefield');self.add('foreign1','Forest',q,'battlefield')
   if k=='count_changed':self.add('prune','Naturalize',p,'hand')
  elif c==3479:
   self.add('own0','Soltari Trooper',p,'battlefield');self.add('own1','Soltari Trooper',p,'battlefield');self.add('foreign0','Soltari Trooper',q,'battlefield');self.add('grave_shadow','Soltari Trooper',p,'graveyard');self.add('nonqualifying','Grizzly Bears',p,'battlefield');self.add('ground','Hill Giant',q,'battlefield')
   if k=='count_changed':self.add('change','Murder',q,'hand')
  elif c==6274:
   self.add('own0','Scathe Zombies',p,'battlefield');self.add('own1','Scathe Zombies',p,'battlefield');self.add('foreign0','Scathe Zombies',q,'battlefield');self.add('grave0','Scathe Zombies',p,'graveyard');self.add('grave1','Scathe Zombies',q,'graveyard');self.add('nonqualifying','Grizzly Bears',p,'battlefield')
   if k=='count_changed':self.add('change','Boomerang',p,'hand')
  else:
   self.add('forest0','Forest',p,'battlefield');self.add('forest1','Forest',p,'battlefield');self.add('own0','Dungrove Elder',p,'battlefield');self.add('foreign0','Dungrove Elder',q,'battlefield');self.add('nonqualifying','Grizzly Bears',p,'battlefield');self.add('wall','Wall of Tanglecord',q,'battlefield');self.add('clear','Murder',p,'hand')
   for i in range(3):self.add(f'foreign_forest{i}','Forest',q,'battlefield')
   if k=='count_changed':self.add('change','Boomerang',p,'hand')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def cost(self,r):return cost_from_oracle(self.oracle[self.objects[r]['name']])
 def has_type(self,o,t):return t in self.oracle[o['name']]['type_line']
 def has_subtype(self,o,t):
  line=self.oracle[o['name']]['type_line'];return t in (line.split(' — ',1)[1].split() if ' — ' in line else [])
 def stats(self):
  c,p=self.csvid,self.objects['source']['player'];v=0
  for r,o in self.objects.items():
   if c==3006:v+=int(o['player']==p and o['zone']=='battlefield' and not self.tapped.get(r,0) and any(self.has_type(o,t) for t in ('Artifact','Creature','Land')))
   elif c==3479:v+=int(o['zone']=='battlefield' and self.has_type(o,'Creature') and 'Shadow' in self.oracle[o['name']]['keywords'])
   elif c==6274:v+=int(o['zone'] in ('battlefield','graveyard') and self.has_subtype(o,'Zombie'))
   elif o['player']==p and o['zone']=='battlefield':v+=int(self.has_type(o,'Land') and self.has_subtype(o,'Forest'))+int(self.has_subtype(o,'Treefolk'))
  return v,1 if c==3479 else v
 def tramples(self):
  p=self.objects['source']['player'];return any(r!='source' and o['player']==p and o['zone']=='battlefield' and self.has_subtype(o,'Treefolk') for r,o in self.objects.items())
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
  if self.objects['source']['zone']=='battlefield':
   self.emit('require_card','source',prop='in_play',value=1)
   for prop,v in zip(('power','toughness','tapped','damage'),(*self.stats(),self.tapped['source'],self.source_damage)):self.observe('source',prop,v)
 def next_turn(self):
  assert self.wallet==[list(ZERO),list(ZERO)];self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current);self.source_damage=0
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=0
  self.done()
 def run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done();self.cast_paid('source');self.settle();self.move('source','battlefield');self.tapped['source']=0;self.emit('bind_permanent','source',player=p,value=c,index=-1);self.done()
  if k=='count_changed' and c!=3006:self.cast_paid('change',targets=('own0',));self.settle();self.move('change','graveyard');self.move('own0','graveyard' if c==3479 else 'hand');self.done()
  self.next_turn();self.next_turn()
  if k=='count_changed' and c==3006:
   self.emit('activate','own0',value=1);self.tapped['own0']=1;self.wallet[p]=[0,0,0,1,0,0];self.emit('assert_stack',value=0);self.emit('assert_choices_consumed');self.done();self.cast_paid('prune',targets=('artifact',));self.settle();self.move('prune','graveyard');self.move('artifact','graveyard');self.done()
  self.emit('begin_attackers');self.emit('attack','source',value=1);self.tapped['source']=1;power=self.stats()[0];trample=self.tramples() if c==9106 else False;self.emit('finish_attackers');self.settle();self.emit('begin_blockers')
  if c==3479:self.emit('block','ground',other='source',value=0)
  if c==9106:self.emit('block','wall',other='source',value=1)
  self.emit('advance_combat')
  if c==9106:self.cast_paid('clear',targets=('wall',));self.settle();self.move('clear','graveyard');self.move('wall','graveyard');self.observe('source','blocked',1);self.done()
  self.emit('combat_damage');self.settle();self.emit('end_combat')
  if c!=9106 or trample:self.life[q]-=power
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
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines()+['Positive pilots independently count untapped physical A/C/L once, all live shadow creatures including self with fixed toughness1, live plus both-grave Zombie cards including self, and own Forests PLUS own Treefolk including source. Real paid qualifying changes, source maturation and actual combat. Maraxus loses a count when it taps to attack; actual Forest mana activation and Naturalize remove two more. Dourbark actual own Dungrove bounce removes another Treefolk and conditional trample, so after real blocker destruction it stays blocked and deals0; positive trample control deals4.'],untested_components=['Full zero/one/many, own/foreign/current-controller and live/grave/hand/untapped scopes, real type/keyword changes present/pending, source lifecycle/cost/layers/counters/pump/Humility and Shadow legal block/defense before enrollment. No synthetic tap/type/keyword/count/life/history and no raw preliminary availability or AI allocation preference is Known.'])))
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


_MixedPilotBoard=Board
_MixedPilotExpand=expand
COMMON=('zero','one','many','late_add','late_remove','pending_add','pending_remove','source_bounced','source_replayed','source_destroyed','source_exiled','source_countered','short_color','short_generic','counter_layer','pump_expiry','humility','humility_before','humility_zero','control_return','control_other_count')
MATRIX_MODES={c:COMMON for c in IDS}
for c in (3479,6274,9106):MATRIX_MODES[c]+=('multiple_sources',)
MATRIX_MODES[3006]+=('tap_self','untap_self','tapped_others','creature_untap','tap_to_zero','attack_to_zero','tokens')
MATRIX_MODES[3479]+=('shadow_added_other','shadow_lost_other','shadow_block','defend_nonshadow','defend_shadow','keyword_lost','keyword_restored','changeling_not_shadow')
MATRIX_MODES[6274]+=('death_transition','changeling_live','changeling_grave','grave_exile','reanimate','mill','discard','lignify_zombie','tokens','token_dies')
MATRIX_MODES[9106]+=('lignify_other','animated_forest_treefolk','kindred_trample','keyword_lost','keyword_restored','changeling_live','changeling_grave')
def variants(s):return [f'{k}_{p}' for k in ('condition','count_changed',*MATRIX_MODES[s['csvid']]) for p in (0,1)]

class MixedMatrix(MatrixLifecycle,_MixedPilotBoard):
 def qualifies(self,r):
  o=self.objects[r];p=self.objects['source']['player'];c=self.csvid
  if c==3006:return o['player']==p and o['zone']=='battlefield' and not self.tapped.get(r,0) and any(t in self.type_line(r) for t in ('Artifact','Creature','Land'))
  if c==3479:return o['zone']=='battlefield' and self.shadow(r)
  if c==6274:return o['zone'] in ('battlefield','graveyard') and self.subtype(r,'Zombie')
  return o['player']==p and o['zone']=='battlefield' and ('Land' in self.type_line(r) and self.subtype(r,'Forest') or self.subtype(r,'Treefolk'))
 def member_name(self):return {3006:'Grizzly Bears',3479:'Soltari Trooper',6274:'Scathe Zombies',9106:'Forest'}[self.csvid]
 def build(self):
  _MixedPilotBoard.build(self);self.matrix_init();c,k,p,q=self.csvid,self.mode,self.owner,self.foe;qualified=[r for r in self.objects if r!='source' and self.qualifies(r)]
  if k in ('zero','one','humility_zero','tap_to_zero','attack_to_zero'):
   for r in qualified[int(k=='one'):]:self.drop(r)
  if k=='many':
   for i in range(3):self.add(f'extra{i}',self.member_name(),p,'battlefield')
  if k=='control_other_count':
   for i in range(2):self.add(f'foreign_extra{i}',self.member_name(),q,'battlefield')
  if k=='late_add':self.add('addition',self.member_name(),p,'hand')
  if k=='pending_add':
   if c==3006:self.add('addition','Ashcoat Bear',p,'hand')
   if c==3479:self.add('addition','Shadow Rift',p,'hand')
   if c==6274:self.add('addition','Nameless Inversion',p,'hand')
   if c==9106:self.add('amoeboid','Amoeboid Changeling',p,'battlefield')
  if k in ('late_remove','pending_remove'):
   if k=='pending_remove' and c==6274:self.add('crypt',"Tormod's Crypt",p,'battlefield')
   else:self.add('removal','Murder' if c==3479 else 'Boomerang',q if c==3479 else p,'hand')
  if k in ('tap_self','untap_self','tap_to_zero'):self.add('twiddle','Twiddle',p,'hand')
  if k=='untap_self':self.add('twiddle2','Twiddle',p,'hand')
  if k in ('tapped_others','creature_untap'):
   self.tapped['bear0']=self.tapped['myr']=1
   if k=='tapped_others':self.tapped['own0']=1
   else:self.add('vitalize','Vitalize',p,'hand')
  if k=='shadow_added_other':self.add('shadow_spell','Shadow Rift',p,'hand')
  if k in ('shadow_lost_other','lignify_zombie','lignify_other','animated_forest_treefolk','kindred_trample'):self.add('lignify','Lignify',p,'hand')
  if k=='animated_forest_treefolk':self.add('animate','Natural Affinity',p,'hand')
  if k=='kindred_trample':self.drop('own0');self.add('lignified','Hill Giant',q,'battlefield')
  if k in ('changeling_live','changeling_grave','changeling_not_shadow'):self.add('changeling','Nameless Inversion' if k=='changeling_grave' and c==6274 else 'Mothdust Changeling',p,'graveyard' if k=='changeling_grave' else 'battlefield')
  if k=='death_transition':self.add('kill','Murder',q,'hand')
  if k=='grave_exile':self.add('crypt',"Tormod's Crypt",p,'battlefield')
  if k=='reanimate':self.add('zombify','Zombify',p,'hand')
  if k=='mill':
   self.add('millstone','Millstone',p,'battlefield');self.add('mill_zombie','Scathe Zombies',p,'library');s=self.setup.pop();i=next(i for i,z in enumerate(self.setup) if z[1]==p and z[2]==ZONES['library']);self.setup.insert(i,s);self.library[p].remove('mill_zombie');self.library[p].insert(0,'mill_zombie')
  if k=='discard':self.add('hand_zombie','Scathe Zombies',p,'hand');self.add('discarder','Mind Rot',q,'hand')
  if k in ('tokens','token_dies'):self.add('token_spell','Moan of the Unhallowed',p,'hand')
  if k=='token_dies':self.add('kill_token','Murder',q,'hand')
  self.setup_common()
 def before_source(self):
  if self.csvid==9106 and self.mode=='pending_add':self.next_turn();self.next_turn()
 def stats(self):
  if self.humility:a=b=1
  else:
   c,p=self.csvid,self.objects['source']['player']
   if c==9106:a=sum(int('Land' in self.type_line(r) and self.subtype(r,'Forest'))+int(self.subtype(r,'Treefolk')) for r,o in self.objects.items() if o['player']==p and o['zone']=='battlefield')
   else:a=sum(bool(self.qualifies(r)) for r in self.objects)
   b=1 if c==3479 else a
  v=self.counter_bonus+self.pump_bonus;return a+v,b+v
 def tramples(self):
  return not self.humility and any(r!='source' and o['zone']=='battlefield' and o['player']==self.objects['source']['player'] and self.subtype(r,'Treefolk') for r,o in self.objects.items())
 def add_count(self,*,response=False):
  c,p=self.csvid,self.owner
  if c==9106 and not response:self.emit('play_land','addition',value=1);self.enter('addition')
  elif c==9106 and response:
   self.emit('choose_target','nonqualifying',player=p);self.emit('choose_dialog',player=p,value=0);self.emit('activate_response','amoeboid',value=1);self.tapped['amoeboid']=1;self.stack+=1;self.emit('assert_stack',value=self.stack);self.emit('assert_choices_consumed');self.settle(response=True);self.type_overrides['nonqualifying']={'ALL'}
  elif c==3479 and response:self.cast_paid('addition',targets=('nonqualifying',),response=True);self.settle(response=True);self.move('addition','graveyard');self.shadow_added.add('nonqualifying');self.draw(p,1)
  elif c==6274 and response:self.cast_paid('addition',targets=('nonqualifying',),response=True);self.settle(response=True);self.move('addition','graveyard');self.move('nonqualifying','graveyard')
  else:self.cast_paid('addition',response=response);self.settle(response=response);self.enter('addition')
  if not response:self.done()
 def crypt(self,*,response=False):
  p=self.owner;self.emit('choose_player',player=p,value=p);self.emit('activate_response' if response else 'activate','crypt',value=1);self.stack+=1;self.emit('assert_stack',value=self.stack);self.emit('assert_choices_consumed');self.settle(response=response);self.move('crypt','graveyard')
  for r,o in self.objects.items():
   if o['player']==p and o['zone']=='graveyard':self.move(r,'exile')
  self.account_death()
 def remove_count(self,*,response=False):
  if self.csvid==6274 and response:self.crypt(response=True)
  else:
   ref='artifact' if self.csvid==3006 else 'own0';self.cast_paid('removal',targets=(ref,),response=response);self.settle(response=response);self.move('removal','graveyard');self.move(ref,'graveyard' if self.csvid==3479 else 'hand');self.account_death()
  if not response:self.done()
 def cast_lignify(self,ref):
  self.cast_paid('lignify',targets=(ref,));self.settle();self.enter('lignify');self.type_overrides[ref]={'Treefolk'};self.no_abilities.add(ref);self.observe(ref,'power',0);self.observe(ref,'toughness',4);self.done()
 def twiddle(self,r,untap=False):
  self.cast_paid(r,targets=('source',));self.emit('choose_dialog',player=self.owner,value=int(untap));self.settle();self.move(r,'graveyard');self.tapped['source']=int(not untap);self.account_death();self.done()
 def combat(self,*,shadow_block=False,ground_block=False,clear=False):
  c,p,q=self.csvid,self.owner,self.foe;self.next_turn();self.next_turn();self.emit('begin_attackers');self.emit('attack','source',value=1);self.tapped['source']=1;power=self.stats()[0];trample=self.tramples() if c==9106 else False;self.emit('finish_attackers');self.settle();self.emit('begin_blockers')
  if c==3479:self.emit('block','foreign0' if shadow_block else 'ground',other='source',value=int(shadow_block or ground_block))
  if clear:self.emit('block','wall',other='source',value=1)
  self.emit('advance_combat')
  if clear:self.cast_paid('clear',targets=('wall',));self.settle();self.move('clear','graveyard');self.move('wall','graveyard');self.observe('source','blocked',1);self.done()
  self.emit('combat_damage');self.settle();self.emit('end_combat')
  if c==3479 and (shadow_block or ground_block):self.move('source','graveyard');self.move('foreign0' if shadow_block else 'ground','graveyard')
  elif not clear or trample:self.life[q]-=power
  self.done()
 def extra_run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe
  if k in ('tap_self','untap_self','tap_to_zero'):
   self.twiddle('twiddle')
   if k=='untap_self':self.twiddle('twiddle2',True)
   return
  if k=='attack_to_zero':self.next_turn();self.next_turn();self.emit('begin_attackers');self.emit('attack','source',value=1);self.tapped['source']=1;self.emit('finish_attackers');self.settle();self.account_death();self.done();return
  if k=='creature_untap':
   self.cast_paid('vitalize');self.settle();self.move('vitalize','graveyard')
   for r,o in self.objects.items():
    if o['zone']=='battlefield' and o['player']==p and self.creature(r):self.tapped[r]=0
   self.done();return
  if k in ('tokens','token_dies'):
   self.cast_paid('token_spell');self.settle();self.move('token_spell','graveyard');refs=self.make_tokens('Zombie',2,2,2,2)
   for r in refs:self.observe(r,'power',2);self.observe(r,'toughness',2)
   self.done()
   if k=='token_dies':self.cast_paid('kill_token',targets=(refs[0],));self.settle();self.move('kill_token','graveyard');self.move(refs[0],'ceased');self.done()
   return
  if k=='shadow_added_other':self.cast_paid('shadow_spell',targets=('nonqualifying',));self.settle();self.move('shadow_spell','graveyard');self.shadow_added.add('nonqualifying');self.draw(p,1);self.done();self.emit('cleanup');self.cleanup_model();self.done();return
  if k in ('shadow_lost_other','lignify_zombie','lignify_other'):self.cast_lignify('own0' if k!='lignify_other' else 'nonqualifying');return
  if k=='animated_forest_treefolk':
   self.cast_paid('animate');self.settle();self.move('animate','graveyard');self.animated_lands=True;self.done();self.observe('own0','power',2);self.observe('own0','toughness',2);self.cast_lignify('forest0');self.observe('own0','power',2);self.observe('own0','toughness',2);self.emit('cleanup');self.animated_lands=False;self.type_overrides.pop('forest0');self.no_abilities.discard('forest0');self.move('lignify','graveyard');self.next_turn();return
  if k=='kindred_trample':self.cast_lignify('lignified');self.combat(clear=True);return
  if k=='shadow_block':self.combat(shadow_block=True);return
  if k in ('defend_nonshadow','defend_shadow'):
   self.next_turn();r='ground' if k=='defend_nonshadow' else 'foreign0';self.emit('begin_attackers');self.emit('attack',r,value=1);self.tapped[r]=1;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('block','source',other=r,value=int(k=='defend_shadow'));self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat')
   if k=='defend_shadow':self.move('source','graveyard');self.move(r,'graveyard')
   else:self.life[p]-=3
   self.done();return
  if k in ('keyword_lost','keyword_restored'):
   self.cast_paid('blank');self.settle();self.enter('blank');self.humility=True;self.done()
   if k=='keyword_restored':self.cast_paid('restore',targets=('blank',));self.settle();self.move('restore','graveyard');self.move('blank','graveyard');self.humility=False;self.done()
   self.combat(ground_block=c==3479 and k=='keyword_lost',clear=c==9106);return
  if k=='death_transition':self.cast_paid('kill',targets=('own0',));self.settle();self.move('kill','graveyard');self.move('own0','graveyard');self.done();return
  if k=='grave_exile':self.crypt();self.done();return
  if k=='reanimate':self.emit('choose_zone_card',player=p,value=self.rows['Scathe Zombies']['csvid']);self.cast_paid('zombify');self.settle();self.move('zombify','graveyard');self.enter('grave0');self.done();return
  if k=='mill':self.fund(p,[2,0,0,0,0,0]);self.emit('choose_player',player=p,value=p);self.emit('activate','millstone',value=1);self.wallet[p]=list(ZERO);self.tapped['millstone']=1;self.emit('assert_stack',value=1);self.emit('assert_choices_consumed');self.settle();self.move('mill_zombie','graveyard');self.move(f'deck{p}_0','graveyard');self.done();return
  if k=='discard':self.next_turn();self.emit('discard_policy',value=1);self.cast_paid('discarder',player_target=p);self.settle();self.move('discarder','graveyard');self.move('hand_zombie','graveyard');self.done()

def Board(c,name,mode,owner,rows,oracle):return (MixedMatrix if mode in MATRIX_MODES[c] else _MixedPilotBoard)(c,name,mode,owner,rows,oracle)
def expand(name,c,d,s,selected,rows,oracle):
 out=_MixedPilotExpand(name,c,d,s,selected,rows,oracle)
 for r in out:
  if r['_recipe']['variant'].rsplit('_',1)[0] in MATRIX_MODES[c]:
   r['_recipe']['covered_clauses']=d['oracle_text'].splitlines()+['Independent own untapped physical-type union, current Shadow creature ability, all live/grave Zombie cards and separate own Forest-plus-Treefolk terms. Full source/controller/lifecycle/cost/layers and actual additions/removal present/pending; real mana/tap/untap, keyword/type/Changeling/Kindred, grave exile/reanimation/mill/discard, created tokens and conditional trample/Shadow combat.']
   r['_recipe']['untested_components']=['All16 original pilot BODY/FULL rows retained. No synthetic type/keyword/history/count/life/tap. Tokens are modeled from creator Oracle; a dead token ceases rather than remaining as a graveyard card. Land subtype Forest survives creature-subtype Lignify while animated. Arbitrary multiplayer and unforced AI allocation are outside scope.']
 return out
_MixedMatrixOperations=operations
def operations(raw):
 for s in raw:
  if s[0]=='activate_response':yield dict(op=s[0],ref=s[1],value=s[5])
  else:yield from _MixedMatrixOperations([s])
