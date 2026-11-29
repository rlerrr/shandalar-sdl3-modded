"""Whole pinned characteristic creature size rules."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle
FAMILY='scaled_count_and_attachment_creature_rules';PREFIX='ScaledCountAndAttachmentCreatureRulesRecipe';SEED=9461
PROFILE=Path(__file__).parent/'data/scaled_count_and_attachment_creature_rules_wave9_profiles.json'
IDS={9327:'other_own_giant_times_four_trample',11117:'own_mountain_toughness_only',11267:'attached_equipment_power_times_two_trample',6712:'attached_equipment_both_axes_times_two',14925:'attached_aura_both_axes_times_two',7095:'own_artifact_power_only',15890:'own_equipment_power_only',18525:'own_basic_island_power_only_flying'}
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
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.source_damage=0;self.attachments={}
  if c==9327:
   self.add('own0','Hill Giant',p,'battlefield');self.add('own1','Hill Giant',p,'battlefield');self.add('foreign0','Hill Giant',q,'battlefield');self.add('nonqualifying','Grizzly Bears',p,'battlefield')
  elif c==11117:
   self.add('own0','Badlands',p,'battlefield');self.add('own1','Mountain',p,'battlefield');self.add('own2','Mountain',p,'battlefield');self.add('nonqualifying','Forest',p,'battlefield')
   for i in range(3):self.add(f'foreign{i}','Mountain',q,'battlefield')
  elif c==18525:
   for i in range(3):self.add(f'own{i}','Island',p,'battlefield');self.add(f'foreign{i}','Island',q,'battlefield')
   self.add('nonbasic_island','Tropical Island',p,'battlefield');self.add('other_basic','Wastes',p,'battlefield');self.add('ground','Hill Giant',q,'battlefield')
  elif c==7095:
   self.add('own0','Spellbook',p,'battlefield');self.add('own1','Spellbook',p,'battlefield');self.add('myr','Darksteel Myr',p,'battlefield');self.add('foreign0','Spellbook',q,'battlefield');self.add('foreign1','Spellbook',q,'battlefield');self.add('nonqualifying','Seal of Fire',p,'battlefield')
  elif c==15890:
   self.add('own0','Bone Saw',p,'battlefield');self.add('own1','Bonesplitter',p,'battlefield');self.add('foreign0','Bone Saw',q,'battlefield');self.add('other_artifact','Darksteel Myr',p,'battlefield');self.add('other_artifact2','Spellbook',p,'battlefield')
  elif c in (11267,6712):self.add('equipment','Bone Saw',p,'hand');self.add('other_equipment','Bonesplitter',p,'battlefield');self.add('foreign_equipment','Bone Saw',q,'battlefield')
  else:self.add('own_aura','Holy Strength',p,'hand');self.add('foreign_aura','Pacifism',q,'hand');self.add('other_equipment','Bonesplitter',p,'battlefield');self.add('grave_aura','Holy Strength',p,'graveyard')
  if k=='count_changed':self.add('change','Disenchant' if c in (11267,6712,14925) else 'Naturalize' if c==7095 else 'Boomerang',p,'hand')
  if c in (9327,11267):self.add('blocker','Wall of Tanglecord',q,'battlefield');self.add('clear','Murder',p,'hand')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def cost(self,r):return list(ZERO) if self.objects[r]['name']=='Bone Saw' else cost_from_oracle(self.oracle[self.objects[r]['name']])
 def subtype(self,o,t):return t in self.oracle[o['name']]['type_line'].split(' — ',1)[-1].split()
 def stats(self):
  c,p=self.csvid,self.objects['source']['player'];v=0
  for r,o in self.objects.items():
   if o['zone']!='battlefield':continue
   typ=self.oracle[o['name']]['type_line'];own=o['player']==p
   if c==9327:v+=int(r!='source' and own and self.subtype(o,'Giant'))
   elif c==11117:v+=int(own and 'Land' in typ and self.subtype(o,'Mountain'))
   elif c==18525:v+=int(own and 'Basic' in typ and 'Land' in typ and self.subtype(o,'Island'))
   elif c==7095:v+=int(own and 'Artifact' in typ)
   elif c==15890:v+=int(own and self.subtype(o,'Equipment'))
   elif c in (11267,6712):v+=int(self.subtype(o,'Equipment') and self.attachments.get(r)=='source')
   else:v+=int(self.subtype(o,'Aura') and self.attachments.get(r)=='source')
  a,b={9327:(4,4),11117:(4,4),18525:(0,4),7095:(3,6),15890:(2,3),11267:(1,1),6712:(2,2),14925:(2,3)}[c]
  if c==9327:a+=4*v;b+=4*v
  elif c==11117:b+=v
  elif c in (18525,7095,15890):a+=v
  else:
   a+=2*v
   if c!=11267:b+=2*v
  if self.objects.get('equipment',{}).get('zone')=='battlefield' and self.attachments.get('equipment')=='source':a+=1
  if self.objects.get('own_aura',{}).get('zone')=='battlefield' and self.attachments.get('own_aura')=='source':a+=1;b+=2
  return a,b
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
 def run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done();self.cast_paid('source');self.settle();self.enter('source');self.done()
  if c in (11267,6712):
   self.cast_paid('equipment');self.settle();self.enter('equipment');self.done();self.fund(p,[1,0,0,0,0,0]);self.emit('choose_target','source',player=p);self.emit('activate','equipment',value=1);self.wallet[p]=list(ZERO);self.emit('assert_stack',value=1);self.emit('assert_choices_consumed');self.settle();self.attachments['equipment']='source';self.done()
  if c==14925:
   self.cast_paid('own_aura',targets=('source',));self.settle();self.enter('own_aura');self.attachments['own_aura']='source';self.done();self.next_turn();self.cast_paid('foreign_aura',targets=('source',));self.settle();self.enter('foreign_aura');self.attachments['foreign_aura']='source';self.done();self.next_turn()
  if k=='count_changed':
   r='equipment' if c in (11267,6712) else 'foreign_aura' if c==14925 else 'own0';self.cast_paid('change',targets=(r,));self.settle();self.move('change','graveyard');self.move(r,'graveyard' if c in (11267,6712,14925,7095) else 'hand');self.done()
  self.next_turn();self.next_turn();power=self.stats()[0];denied=c==14925 and k=='condition';self.emit('begin_attackers');self.emit('attack','source',value=int(not denied))
  if denied:self.done();return
  self.tapped['source']=1;self.emit('finish_attackers');self.settle();self.emit('begin_blockers')
  if c==18525:self.emit('block','ground',other='source',value=0)
  if c in (9327,11267):self.emit('block','blocker',other='source',value=1)
  self.emit('advance_combat')
  if c in (9327,11267):self.cast_paid('clear',targets=('blocker',));self.settle();self.move('clear','graveyard');self.move('blocker','graveyard');self.observe('source','blocked',1);self.done()
  self.emit('combat_damage');self.settle();self.emit('end_combat');self.life[q]-=power;self.done()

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
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines()+['Pilot independently separates fixed axes and per-member coefficients, own versus foreign artifacts/equipment/basic-Island/Mountain/other-Giant scopes and actually attached Equipment/Auras regardless controller. Real Bone Saw cast0+equip1, actual own Holy Strength and opposing Pacifism, actual removal and source-size effects include each witness modifier separately. Real maturation, Flying ground denial, Trample after actual blocker removal, and Pacifism attack-denial/removal control.'],untested_components=['Full eight-card expansion-plan obligations before enrollment. No synthetic attach/type/name/keyword/count/life/history, no unsupported raw availability or discretionary AI allocation Known.'])))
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


_ScaledPilotBoard=Board
_ScaledPilotExpand=expand
ATTACHED=(11267,6712,14925)
COMMON=('zero','one','many','late_add','late_remove','source_bounced','source_replayed','source_destroyed','source_exiled','source_countered','short_color','counter_layer','pump_expiry','humility','humility_before','humility_zero','control_return','control_other_count','multiple_sources','lignify_source','combat_unblocked')
MATRIX_MODES={c:COMMON for c in IDS}
for c in IDS:
 if c not in (11267,18525):MATRIX_MODES[c]+=('short_generic',)
 if c not in ATTACHED:MATRIX_MODES[c]+=('pending_add','pending_remove')
for c in (9327,11267,18525):MATRIX_MODES[c]+=('keyword_lost','keyword_restored')
for c in (9327,11267):MATRIX_MODES[c]+=('combat_removed',)
for c in (11267,6712):MATRIX_MODES[c]+=('two_attachments','equip_move','foreign_attach','pending_attach','pending_detach','equip_short')
MATRIX_MODES[14925]+=('two_attachments','aura_move','aura_on_other','foreign_attach','pending_attach','pending_detach','pacifism_attack')
MATRIX_MODES[9327]+=('changeling_live','kindred_grave','type_added','type_removed')
MATRIX_MODES[11117]+=('land_type_removed','artifact_land','land_creature')
MATRIX_MODES[18525]+=('land_type_removed','basic_type_added','nonbasic_type_change','artifact_land','land_creature')
MATRIX_MODES[7095]+=('artifact_added','artifact_creature','artifact_token','animated_land_dies')
MATRIX_MODES[15890]+=('artifact_added','equipment_copy','equipped_count')

def variants(s):return [f'{k}_{p}' for k in ('condition','count_changed',*MATRIX_MODES[s['csvid']]) for p in (0,1)]

class ScaledMatrix(MatrixLifecycle,_ScaledPilotBoard):
 def build(self):
  _ScaledPilotBoard.build(self);self.matrix_init();self.setup_done=False;self.source_lignified=False;self.land_overrides={};self.artifact_added=set();self.attachments={};self.source_equipment=[];self.source_auras=[];c,k,p,q=self.csvid,self.mode,self.owner,self.foe
  if c in (11267,6712):
   self.source_equipment=['equipment']
   if k in ('zero','humility_zero','equip_short'):self.source_equipment=[]
   if k in ('many','two_attachments'):
    for i in range(2 if k=='many' else 1):r=f'extra_equipment{i}';self.add(r,'Bone Saw',p,'hand');self.source_equipment.append(r)
  elif c==14925:
   self.source_auras=['own_aura','foreign_aura']
   if k in ('zero','one','humility_zero','combat_unblocked'):
    keep=int(k in ('one','combat_unblocked'))
    for r in self.source_auras[keep:]:self.drop(r)
    self.source_auras=self.source_auras[:keep]
   if k=='many':
    for i in range(2):r=f'extra_aura{i}';self.add(r,'Holy Strength',p,'hand');self.source_auras.append(r)
   if k in ('aura_move','aura_on_other'):self.add('partner','Grizzly Bears',p,'battlefield')
   if k=='aura_move':self.add('guildmage','Simic Guildmage',p,'battlefield')
  else:
   qual=[r for r in self.objects if r!='source' and self.qualifies(r)]
   if k in ('zero','one','humility_zero'):
    for r in qual[int(k=='one'):]:self.drop(r)
   if k in ('many','control_other_count'):
    for i in range(3):self.add(f'extra{i}',self.member_name(),q if k=='control_other_count' else p,'battlefield')
  if k=='late_add':self.add('addition','Bone Saw' if c in (11267,6712) else 'Feral Invocation' if c==14925 else self.member_name(),p,'hand')
  if k=='pending_add':
   self.add('addition',self.member_name() if c in (11117,18525,15890) else 'Shimmer Myr' if c==7095 else 'Amoeboid Changeling',p,'hand' if c!=9327 else 'battlefield')
   if c in (11117,18525):self.add('scout','Sakura-Tribe Scout',p,'battlefield')
   if c==15890:self.add('flash_myr','Shimmer Myr',p,'battlefield')
  if k in ('late_remove','pending_remove'):self.add('removal','Disenchant' if c in ATTACHED else 'Boomerang',p,'hand')
  if k in ('equip_move','foreign_attach','pending_attach','pending_detach') and c in (11267,6712):self.add('partner','Grizzly Bears',p,'battlefield')
  if k in ('foreign_attach','pending_attach'):
   if c in (11267,6712):self.add('magnet','Magnetic Theft',q,'hand')
   else:self.add('flash_aura','Feral Invocation',q,'hand')
  if k in ('pending_attach','pending_detach'):self.add('pending_pump','Giant Growth',p,'hand')
  if k=='pending_detach':self.add('detach','Disenchant',q,'hand')
  if k in ('changeling_live','kindred_grave'):self.add('changeling','Mothdust Changeling' if k=='changeling_live' else 'Nameless Inversion',p,'battlefield' if k=='changeling_live' else 'graveyard')
  if k in ('type_added','type_removed'):self.add('amoeboid','Amoeboid Changeling',p,'battlefield')
  if k in ('land_type_removed','basic_type_added','nonbasic_type_change'):
   self.add('type_aura','Evil Presence' if k=='land_type_removed' else 'Spreading Seas',p,'hand');self.add('restore_type','Disenchant',p,'hand')
  if k in ('artifact_land','land_creature'):self.add('typed_land','Darksteel Citadel' if k=='artifact_land' else 'Dryad Arbor',p,'battlefield')
  if k=='artifact_added':self.add('coating','Liquimetal Coating',p,'battlefield')
  if k=='artifact_added' and c==15890:self.add('not_artifact','Grizzly Bears',p,'battlefield')
  if k=='artifact_creature':self.add('extra_myr','Darksteel Myr',p,'battlefield')
  if k=='artifact_token':self.add('sire','Myr Sire',p,'battlefield');self.add('kill_sire','Murder',p,'hand')
  if k=='animated_land_dies':self.add('animate','Natural Affinity',p,'hand');self.add('animated_land','Seat of the Synod',p,'battlefield');self.add('kill_land','Murder',p,'hand')
  if k=='equipment_copy':self.add('axe','Bloodforged Battle-Axe',p,'hand')
  if k=='equipped_count':self.add('partner','Grizzly Bears',p,'battlefield')
  if k=='lignify_source':self.add('lignify','Lignify',p,'hand')
  self.setup_common()
 def cost(self,r):return list(ZERO) if self.oracle[self.objects[r]['name']]['mana_cost']=='{0}' else _ScaledPilotBoard.cost(self,r)
 def type_line(self,r):return ('Artifact ' if r in self.artifact_added else '')+MatrixLifecycle.type_line(self,r)
 def subtype(self,r,t):return t in self.land_overrides[r] if r in self.land_overrides else MatrixLifecycle.subtype(self,r,t)
 def qualifies(self,r,ref='source'):
  o=self.objects[r];p=self.objects[ref]['player'];c=self.csvid;typ=self.type_line(r)
  if o['zone']!='battlefield':return False
  if c==9327:return r!=ref and o['player']==p and self.subtype(r,'Giant')
  if c==11117:return o['player']==p and 'Land' in typ and self.subtype(r,'Mountain')
  if c==18525:return o['player']==p and 'Basic' in typ and 'Land' in typ and self.subtype(r,'Island')
  if c==7095:return o['player']==p and 'Artifact' in typ
  if c==15890:return o['player']==p and self.subtype(r,'Equipment')
  return self.attachments.get(r)==ref and self.subtype(r,'Aura' if c==14925 else 'Equipment')
 def member_name(self):return {9327:'Hill Giant',11117:'Mountain',18525:'Island',7095:'Spellbook',15890:'Bone Saw'}.get(self.csvid,'Bone Saw')
 def stats(self,ref='source'):
  c=self.csvid;v=sum(bool(self.qualifies(r,ref)) for r in self.objects)
  if self.humility:a=b=1
  elif self.source_lignified and ref=='source':a,b=0,4
  else:
   a,b={9327:(4,4),11117:(4,4),18525:(0,4),7095:(3,6),15890:(2,3),11267:(1,1),6712:(2,2),14925:(2,3)}[c]
   if c==9327:a+=4*v;b+=4*v
   elif c==11117:b+=v
   elif c in (18525,7095,15890):a+=v
   else:a+=2*v;b+=0 if c==11267 else 2*v
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and self.attachments.get(r)==ref:
    x,y={'Bone Saw':(1,0),'Bonesplitter':(2,0),'Bloodforged Battle-Axe':(2,0),'Holy Strength':(1,2),'Feral Invocation':(2,2)}.get(o['name'],(0,0));a+=x;b+=y
  if ref=='source':a+=self.counter_bonus+self.pump_bonus;b+=self.counter_bonus+self.pump_bonus
  return a,b
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p);self.emit('assert_zone',player=p,zone=1,value=sum(o['player']==p and o['zone']=='battlefield' for o in self.objects.values()))
  for ref in ('source','source2'):
   if self.objects.get(ref,{}).get('zone')!='battlefield':continue
   vals=(*self.stats(ref),self.tapped[ref],self.source_damage if ref=='source' else 0,self.counter_bonus if ref=='source' else 0)
   for prop,v in zip(('power','toughness','tapped','damage','plus1_counters'),vals):
    if ref=='source' and not self.valid_ref:self.emit('assert_matching_permanents',player=self.objects[ref]['player'],index=self.csvid,prop=prop,value=v)
    else:self.emit('require_card',ref,prop='in_play',value=1);self.observe(ref,prop,v)
 def move(self,r,zone,controller=None):
  super().move(r,zone,controller)
  if zone!='battlefield':
   self.attachments.pop(r,None);self.land_overrides.pop(r,None);self.artifact_added.discard(r)
   for a,t in list(self.attachments.items()):
    if t==r:
     if self.subtype(a,'Aura') and self.objects[a]['zone']=='battlefield':self.move(a,'graveyard')
     else:self.attachments.pop(a,None)
 def enter(self,r):
  MatrixLifecycle.enter(self,r)
  if r=='theft':self.attachments[r]='source'
 def receipts(self,pools=(ZERO,ZERO)):
  from collections import Counter
  start=len(self.steps);super().receipts(pools);counts=Counter((o['player'],self.rows['Swamp' if self.land_overrides[r]=={'Swamp'} else 'Island']['csvid'] if r in self.land_overrides else self.rows[o['name']]['csvid']) for r,o in self.objects.items() if o['zone']=='battlefield');seen=set()
  for i in range(start,len(self.steps)):
   s=list(self.steps[i])
   if s[0]=='assert_zone_multiplicity' and s[6]==1:pair=s[4],s[7];s[5]=counts[pair];seen.add(pair);self.steps[i]=tuple(s)
  for p,c in sorted(counts.keys()-seen):self.emit('assert_zone_multiplicity',player=p,zone=1,index=c,value=counts[p,c])
 def equip(self,r,target='source',fee=1):
  p=self.objects[r]['player'];self.fund(p,[fee,0,0,0,0,0]);self.emit('choose_target',target,player=p);self.emit('activate',r,value=1);self.wallet[p]=list(ZERO);self.emit('assert_stack',value=1);self.emit('assert_choices_consumed');self.settle();self.attachments[r]=target;self.done()
 def source_resolved(self):
  if not MatrixLifecycle.source_resolved(self):return False
  if self.setup_done:return True
  self.setup_done=True
  for r in self.source_equipment:self.cast_paid(r);self.settle();self.enter(r);self.done();self.equip(r)
  if self.csvid==14925:
   for seat in (self.owner,self.foe):
    if self.current!=seat:self.next_turn()
    for r in self.source_auras:
     if self.objects[r]['player']==seat:
      target='partner' if self.mode=='aura_on_other' and r=='own_aura' else 'source';self.cast_paid(r,targets=(target,));self.settle();self.enter(r);self.attachments[r]=target;self.done()
   self.next_turn()
  return True
 def before_source(self):
  if self.mode in ('type_added','type_removed') or self.mode=='pending_add' and self.csvid in (9327,11117,18525):self.next_turn();self.next_turn()
 def add_count(self,*,response=False):
  c,p=self.csvid,self.owner
  if c in (11117,18525):
   if response:self.emit('activate_response','scout',value=1);self.tapped['scout']=1;self.stack+=1;self.emit('assert_stack',value=self.stack);self.emit('choose_zone_card',player=p,value=self.rows[self.objects['addition']['name']]['csvid']);self.settle(response=True)
   else:self.emit('play_land','addition',value=1)
   self.enter('addition')
  elif c==9327 and response:self.emit('choose_target','nonqualifying',player=p);self.emit('choose_dialog',player=p,value=0);self.emit('activate_response','addition',value=1);self.tapped['addition']=1;self.stack+=1;self.emit('assert_stack',value=self.stack);self.emit('assert_choices_consumed');self.settle(response=True);self.type_overrides['nonqualifying']={'ALL'}
  elif c==14925:self.cast_paid('addition',targets=('source',));self.settle();self.enter('addition');self.attachments['addition']='source'
  else:
   self.cast_paid('addition',response=response);self.settle(response=response);self.enter('addition')
   if c in (11267,6712):self.done();self.equip('addition')
  if not response:self.done()
 def remove_count(self,*,response=False):
  ref='equipment' if self.csvid in (11267,6712) else 'foreign_aura' if self.csvid==14925 else 'own0';self.cast_paid('removal',targets=(ref,),response=response);self.settle(response=response);self.move('removal','graveyard');self.move(ref,'graveyard' if self.csvid in ATTACHED else 'hand')
  if not response:self.done()
 def trample(self):return self.csvid in (9327,11267) and not self.humility and not self.source_lignified
 def combat(self,*,clear=False,ground=False):
  self.next_turn();self.next_turn();p,q=self.owner,self.foe;self.emit('begin_attackers');self.emit('attack','source',value=1);self.tapped['source']=1;self.emit('finish_attackers');self.settle();self.emit('begin_blockers')
  if clear:self.emit('block','blocker',other='source',value=1)
  if ground:self.emit('block','ground',other='source',value=1)
  self.emit('advance_combat')
  if clear:self.cast_paid('clear',targets=('blocker',));self.settle();self.move('clear','graveyard');self.move('blocker','graveyard');self.observe('source','blocked',1);self.done()
  power=self.stats()[0];self.emit('combat_damage');self.settle();self.emit('end_combat')
  if ground:self.move('source','graveyard');self.move('ground','graveyard')
  elif not clear or self.trample():self.life[q]-=power
  if self.mode=='equipment_copy':self.objects['axe_copy']=dict(name='Bloodforged Battle-Axe',player=p,zone='battlefield');self.owners['axe_copy']=p;self.tapped['axe_copy']=0;self.emit('bind_permanent_copy','axe_copy',player=p,value=self.rows['Bloodforged Battle-Axe']['csvid'],index=1)
  self.done()
 def extra_run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe
  if k=='equip_short':self.cast_paid('equipment');self.settle();self.enter('equipment');self.done();self.emit('activate','equipment',value=0);self.emit('assert_stack',value=0);self.emit('assert_choices_consumed');self.done();return
  if k=='equip_move':self.equip('equipment','partner');self.observe('partner','power',3);self.equip('equipment');self.observe('partner','power',2);self.done();return
  if k in ('foreign_attach','pending_attach','pending_detach'):
   response=k.startswith('pending_')
   if response:self.cast_paid('pending_pump',targets=('source',))
   if k=='pending_detach':ref='own_aura' if c==14925 else 'equipment';self.cast_paid('detach',targets=(ref,),response=True);self.settle(response=True);self.move('detach','graveyard');self.move(ref,'graveyard')
   elif c in (11267,6712):self.cast_paid('magnet',targets=('foreign_equipment','source'),response=response);self.settle(response=response);self.move('magnet','graveyard');self.attachments['foreign_equipment']='source'
   else:self.cast_paid('flash_aura',targets=('source',),response=response);self.settle(response=response);self.enter('flash_aura');self.attachments['flash_aura']='source'
   if response:self.move('pending_pump','graveyard');self.pump_bonus=3
   self.done()
   if response:self.emit('cleanup');self.cleanup_model();self.done()
   return
  if k=='aura_move':
   for target in ('partner','source'):
    self.fund(p,[1,0,1,0,0,0]);self.emit('choose_target','own_aura',player=p);self.emit('choose_target',target,player=p);self.emit('activate','guildmage',value=1);self.wallet[p]=list(ZERO);self.emit('assert_stack',value=1);self.emit('assert_choices_consumed');self.settle();self.attachments['own_aura']=target;self.observe('partner','power',3 if target=='partner' else 2);self.observe('partner','toughness',4 if target=='partner' else 2);self.done()
   return
  if k=='aura_on_other':self.observe('partner','power',3);self.observe('partner','toughness',4);self.done();return
  if k in ('type_added','type_removed'):
   r='nonqualifying' if k=='type_added' else 'own0';self.emit('choose_target',r,player=p);self.emit('choose_dialog',player=p,value=int(k=='type_removed'));self.emit('activate','amoeboid',value=1);self.tapped['amoeboid']=1;self.emit('assert_stack',value=1);self.emit('assert_choices_consumed');self.settle();self.type_overrides[r]={'ALL'} if k=='type_added' else set();self.done();self.emit('cleanup');self.type_overrides.clear();self.done();return
  if k in ('land_type_removed','basic_type_added','nonbasic_type_change'):
   ref='own0' if k=='land_type_removed' else 'other_basic' if k=='basic_type_added' else 'nonbasic_island';self.cast_paid('type_aura',targets=(ref,));self.settle();self.enter('type_aura');self.attachments['type_aura']=ref;self.land_overrides[ref]={'Swamp'} if k=='land_type_removed' else {'Island'}
   if k!='land_type_removed':self.draw(p,1)
   self.done();self.cast_paid('restore_type',targets=('type_aura',));self.settle();self.move('restore_type','graveyard');self.move('type_aura','graveyard');self.land_overrides.clear();self.done();return
  if k=='artifact_added':
   ref='nonqualifying' if c==7095 else 'not_artifact';self.emit('choose_target',ref,player=p);self.emit('activate','coating',value=1);self.tapped['coating']=1;self.emit('assert_stack',value=1);self.emit('assert_choices_consumed');self.settle();self.artifact_added.add(ref);self.done();self.emit('cleanup');self.artifact_added.clear();self.done();return
  if k=='artifact_token':
   self.cast_paid('kill_sire',targets=('sire',));self.settle();self.move('kill_sire','graveyard');self.move('sire','graveyard');self.objects['created_myr']=dict(name='Myr',player=p,zone='battlefield');self.owners['created_myr']=p;self.tapped['created_myr']=0;self.token_meta['created_myr']=dict(power=1,toughness=1,color=0);self.emit('bind_permanent_copy','created_myr',player=p,value=self.rows['Myr']['csvid'],index=0)
   for prop,v in (('token',1),('artifact',1),('color',0),('power',1),('toughness',1)):self.emit('assert_matching_permanents',player=p,index=self.rows['Myr']['csvid'],prop=prop,value=v)
   self.done();return
  if k=='animated_land_dies':self.cast_paid('animate');self.settle();self.move('animate','graveyard');self.animated_lands=True;self.done();self.cast_paid('kill_land',targets=('animated_land',));self.settle();self.move('kill_land','graveyard');self.move('animated_land','graveyard');self.done();self.emit('cleanup');self.animated_lands=False;self.done();return
  if k=='equipped_count':self.equip('own0','partner');return
  if k=='equipment_copy':
   self.cast_paid('axe');self.settle();self.enter('axe');self.done();self.equip('axe',fee=2);self.combat();return
  if k=='lignify_source':self.cast_paid('lignify',targets=('source',));self.settle();self.enter('lignify');self.attachments['lignify']='source';self.type_overrides['source']={'Treefolk'};self.source_lignified=True;self.no_abilities.add('source');self.done();return
  if k in ('keyword_lost','keyword_restored'):
   self.cast_paid('blank');self.settle();self.enter('blank');self.humility=True;self.done()
   if k=='keyword_restored':self.cast_paid('restore',targets=('blank',));self.settle();self.move('restore','graveyard');self.move('blank','graveyard');self.humility=False;self.done()
   self.combat(clear=c!=18525,ground=c==18525 and k=='keyword_lost');return
  if k=='pacifism_attack':self.next_turn();self.next_turn();self.emit('begin_attackers');self.emit('attack','source',value=0);self.done();return
  if k in ('combat_unblocked','combat_removed'):self.combat(clear=k=='combat_removed')

def Board(c,name,mode,owner,rows,oracle):return (ScaledMatrix if mode in MATRIX_MODES[c] else _ScaledPilotBoard)(c,name,mode,owner,rows,oracle)
def expand(name,c,d,s,selected,rows,oracle):
 out=_ScaledPilotExpand(name,c,d,s,selected,rows,oracle)
 for r in out:
  if r['_recipe']['variant'].rsplit('_',1)[0] in MATRIX_MODES[c]:
   r['_recipe']['covered_clauses']=d['oracle_text'].splitlines()+['Independent fixed axes/coefficient4/2/1 and other-self/own/foreign/basic-land/attached-versus-controlled scopes. Real paid source/equip/Auras, transfer away-back and cross-controller attachments, present/pending changes, source lifecycle/current-controller/cost/counter/pump/Humility and actual type/token/copy/Flying/Trample contrasts.']
   r['_recipe']['untested_components']=['All32 original pilot BODY/FULL rows retained. No synthetic attach/type/name/history/count/life/keyword. Actual Simic Guildmage Aura-only branch requires no counters in fixture. Land active faces project only physical observer, independent original Basic supertype retained. Aura Finesse/Crown of the Ages/Sea\'s Claim missing pinned Oracle and skipped. Arbitrary multiplayer and discretionary living-blocker allocation outside scope.']
 return out
_ScaledMatrixOperations=operations
def operations(raw):
 for s in raw:
  if s[0]=='activate_response':yield dict(op=s[0],ref=s[1],value=s[5])
  else:yield from _ScaledMatrixOperations([s])
