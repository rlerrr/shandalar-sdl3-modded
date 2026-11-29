"""Whole pinned characteristic creature size rules."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle
FAMILY='equipment_support_creature_rules';PREFIX='EquipmentSupportCreatureRulesRecipe';SEED=9561
PROFILE=Path(__file__).parent/'data/equipment_support_creature_rules_wave9_profiles.json'
IDS={10497:'other_own_kor_per_attached_equipment',6616:'own_equip_cost_reduction_and_equipped_soldier_knight_union',7104:'equipped_own_cat_boost_double_strike_vigilance',11424:'tap_attach_own_equipment_to_own_creature'}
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
  c,p,q=self.csvid,self.owner,self.foe;self.source_damage=0;self.attachments={};self.add('equipment','Bone Saw',p,'hand');self.add('foreign_equipment','Bone Saw',q,'battlefield');self.add('nonmember','Grizzly Bears',p,'battlefield')
  self.add('ally','Kor Line-Slinger' if c==10497 else 'Elite Vanguard' if c==6616 else 'Silvercoat Lion' if c==7104 else 'Grizzly Bears',p,'battlefield');self.add('foreign_ally','Kor Line-Slinger' if c==10497 else 'Elite Vanguard' if c==6616 else 'Silvercoat Lion' if c==7104 else 'Grizzly Bears',q,'battlefield')
  if c==6616:self.add('knight','Knight Errant',p,'battlefield');self.add('foreign_knight','Knight Errant',q,'battlefield')
  if self.mode=='count_changed' and c!=11424:self.add('change','Disenchant',p,'hand')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def cost(self,r):return list(ZERO) if self.objects[r]['name']=='Bone Saw' else cost_from_oracle(self.oracle[self.objects[r]['name']])
 def equipped(self):return any(o['zone']=='battlefield' and self.attachments.get(r)=='source' for r,o in self.objects.items())
 def stats(self,ref='source'):
  o=self.objects[ref];a,b=int(self.oracle[o['name']]['power']),int(self.oracle[o['name']]['toughness']);own=o['player']==self.objects['source']['player'];typ=self.oracle[o['name']]['type_line'].split(' — ',1)[-1].split();c=self.csvid;e=self.equipped()
  if c==10497 and ref!='source' and own and 'Kor' in typ and e:a+=2;b+=2
  if c==6616 and own and e and ('Soldier' in typ or 'Knight' in typ):a+=1;b+=1
  if c==7104 and own and e and 'Cat' in typ:a+=2;b+=2
  a+=sum(o['zone']=='battlefield' and self.attachments.get(r)==ref for r,o in self.objects.items() if o['name']=='Bone Saw');return a,b
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p);self.emit('assert_zone',player=p,zone=1,value=sum(o['zone']=='battlefield' and o['player']==p for o in self.objects.values()))
  for ref in ('source','ally','foreign_ally','nonmember','knight','foreign_knight'):
   if self.objects.get(ref,{}).get('zone')=='battlefield':
    for prop,v in zip(('power','toughness'),self.stats(ref)):self.observe(ref,prop,v)
  if self.objects['source']['zone']=='battlefield':self.observe('source','tapped',self.tapped['source']);self.observe('source','damage',self.source_damage)
 def next_turn(self):
  assert self.wallet==[list(ZERO),list(ZERO)];self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current);self.source_damage=0
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=0
  self.done()
 def enter(self,r):
  self.move(r,'battlefield');self.tapped[r]=0;o=self.objects[r];count=sum(x['zone']=='battlefield' and x['player']==o['player'] and x['name']==o['name'] for x in self.objects.values());self.emit('bind_permanent_copy' if count>1 else 'bind_permanent',r,player=o['player'],value=self.rows[o['name']]['csvid'],index=count-1 if count>1 else -1);self.emit('require_card',r,prop='in_play',value=1)
 def run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done();self.cast_paid('source');self.settle();self.enter('source');self.done();self.cast_paid('equipment');self.settle();self.enter('equipment');self.done()
  if c==11424:
   self.next_turn();self.next_turn();self.emit('choose_target','equipment',player=p);self.emit('choose_target','source' if k=='count_changed' else 'ally',player=p);self.emit('activate','source',value=1);self.tapped['source']=1
  else:
   self.fund(p,[int(c!=6616),0,0,0,0,0]);self.emit('choose_target','source',player=p);self.emit('activate','equipment',value=1);self.wallet[p]=list(ZERO)
  self.emit('assert_stack',value=1);self.emit('assert_choices_consumed');self.settle();self.attachments['equipment']='source' if c!=11424 or k=='count_changed' else 'ally';self.done()
  if k=='count_changed' and c!=11424:self.cast_paid('change',targets=('equipment',));self.settle();self.move('change','graveyard');self.move('equipment','graveyard');self.done()
  if c!=11424:self.next_turn();self.next_turn()
  attacker='source' if c==7104 else 'ally';power=self.stats(attacker)[0];double=c==7104 and self.equipped();self.emit('begin_attackers');self.emit('attack',attacker,value=1);self.tapped[attacker]=int(c!=7104);self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.life[q]-=power*(2 if double else 1);self.done()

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
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines()+['Pilot pays actual source and Bone Saw cast0. Armament other-own-Kor bonus, Steelshaper equip1to0 plus own Soldier/Knight union including self, Raksha own-Cat/self boost+actual double-strike untapped attack12 versus3, Brass actual tap/two-own-target attach to self or Bear with same-turn Bear attack. Separate BoneSaw +1P modifier, contrary own nonmembers and opposing members, exact physical zones/wallets/library/life.'],untested_components=['Full supplemental four-card support-expansion-plan obligations before enrollment. No synthetic attach/counters/type/life/history/keyword or unqualified raw availability Known.'])))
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


_SupportPilotBoard=Board
_SupportPilotExpand=expand
TEAM=(10497,6616,7104)
BASE=('source_bounced','source_replayed','source_destroyed','source_exiled','source_countered','short_generic','humility_before','control_return','multiple_sources','lignify_source')
MATRIX_MODES={c:BASE for c in IDS}
for c in TEAM:MATRIX_MODES[c]+=('zero','one','two','many','late_remove','equip_move','foreign_attach','pending_attach','pending_detach','counter_layer','pump_expiry','humility','humility_restore','control_other_count','short_color','changeling','type_added','combat_team')
MATRIX_MODES[10497]=tuple(k for k in MATRIX_MODES[10497] if k!='short_generic')
MATRIX_MODES[7104]=tuple(k for k in MATRIX_MODES[7104] if k!='multiple_sources')+('keyword_lost','keyword_restored','combat_self')
MATRIX_MODES[6616]+=('equip_two_fee','equip_zero_floor','equip_reduced_short','foreign_fee','humility_fee_restore','kindred_noncreature')
MATRIX_MODES[10497]+=('two_equipped_sources',)
MATRIX_MODES[11424]+=('activate_other','activate_self','fresh_denied','tapped_denied','repeat_untap','response_attach','recipient_lost','equipment_lost','source_lost','humility_disabled','humility_restore','combat_attached')

def variants(s):return [f'{k}_{p}' for k in ('condition','count_changed',*MATRIX_MODES[s['csvid']]) for p in (0,1)]

class SupportMatrix(MatrixLifecycle,_SupportPilotBoard):
 def build(self):
  _SupportPilotBoard.build(self);self.matrix_init();self.setup_done=False;self.ally_pump=0;self.aux_gear=[];c,k,p,q=self.csvid,self.mode,self.owner,self.foe
  if c in TEAM:
   self.setup_gear=['equipment']
   if k=='zero':self.setup_gear=[]
   if k in ('two','many'):
    for i in range(1 if k=='two' else 2):r=f'extra_gear{i}';self.add(r,'Bone Saw',p,'hand');self.setup_gear.append(r)
  else:self.setup_gear=[]
  if k in ('late_remove','pending_detach'):self.add('removal','Disenchant',p if k=='late_remove' else q,'hand')
  if k in ('foreign_attach','pending_attach'):self.add('magnet','Magnetic Theft',q,'hand')
  if k in ('pending_attach','pending_detach'):self.add('growth','Giant Growth',p,'hand')
  if k in ('humility_restore','humility_fee_restore','humility_disabled'):self.add('blank','Humility',p,'hand');self.add('restore','Disenchant',p,'hand')
  if k=='changeling':self.add('changeling','Mothdust Changeling',p,'battlefield')
  if k=='type_added':self.add('amoeboid','Amoeboid Changeling',p,'battlefield')
  if k=='control_other_count':self.add('extra_member','Kor Line-Slinger' if c==10497 else 'Elite Vanguard' if c==6616 else 'Silvercoat Lion',q,'battlefield')
  if k in ('equip_two_fee','equip_reduced_short'):self.add('priced','Bloodforged Battle-Axe',p,'hand')
  if k=='equip_zero_floor':self.add('priced','Shuko',p,'hand')
  if k=='humility_fee_restore':self.add('second_gear','Bone Saw',p,'hand');self.add('third_gear','Bonesplitter',p,'hand')
  if k=='kindred_noncreature':self.add('kindred',"Veteran's Armaments",p,'hand')
  if k=='two_equipped_sources':self.add('source2',self.name,p,'hand');self.add('second_gear','Bone Saw',p,'hand')
  if k=='repeat_untap':self.add('untapper','Twiddle',p,'hand')
  if k=='response_attach':self.add('growth','Giant Growth',p,'hand')
  if k in ('recipient_lost','equipment_lost','source_lost'):self.add('answer','Boomerang' if k=='recipient_lost' else 'Disenchant' if k=='equipment_lost' else 'Murder',q,'hand')
  if k=='lignify_source':self.add('lignify','Lignify',p,'hand')
  self.setup_common()
 def alive_lords(self):return [r for r,o in self.objects.items() if o['zone']=='battlefield' and o['name']==self.name and not self.humility and r not in self.no_abilities]
 def eq_count(self,ref='source'):return sum(o['zone']=='battlefield' and self.attachments.get(r)==ref and self.subtype(r,'Equipment') for r,o in self.objects.items())
 def equipped(self):return bool(self.eq_count())
 def stats(self,ref='source'):
  o=self.objects[ref];a,b=(1,1) if self.humility else (0,4) if ref in self.no_abilities else (int(self.oracle[o['name']]['power']),int(self.oracle[o['name']]['toughness']));c=self.csvid
  for lord in self.alive_lords():
   if o['player']!=self.objects[lord]['player'] or not self.creature(ref):continue
   n=self.eq_count(lord)
   v=2*n if c==10497 and ref!=lord and self.subtype(ref,'Kor') else 1 if c==6616 and n and (self.subtype(ref,'Soldier') or self.subtype(ref,'Knight')) else 2 if c==7104 and n and self.subtype(ref,'Cat') else 0;a+=v;b+=v
  for r,x in self.objects.items():
   if x['zone']=='battlefield' and self.attachments.get(r)==ref:a+=2 if x['name'] in ('Bonesplitter','Bloodforged Battle-Axe') else 1 if x['name'] in ('Bone Saw','Shuko') else 0
  if ref=='source':a+=self.counter_bonus+self.pump_bonus;b+=self.counter_bonus+self.pump_bonus
  if ref=='ally':a+=self.ally_pump;b+=self.ally_pump
  return a,b
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p);self.emit('assert_zone',player=p,zone=1,value=sum(o['player']==p and o['zone']=='battlefield' for o in self.objects.values()))
  for r,o in self.objects.items():
   if o['zone']!='battlefield' or not self.creature(r):continue
   for prop,v in zip(('power','toughness'),self.stats(r)):
    if r=='source' and not self.valid_ref:self.emit('assert_matching_permanents',player=o['player'],index=self.csvid,prop=prop,value=v)
    else:self.observe(r,prop,v)
  if self.objects['source']['zone']=='battlefield' and self.valid_ref:self.observe('source','tapped',self.tapped['source']);self.observe('source','damage',self.source_damage);self.observe('source','plus1_counters',self.counter_bonus)
 def move(self,r,zone,controller=None):
  super().move(r,zone,controller)
  if zone!='battlefield':
   self.attachments.pop(r,None)
   for a,t in list(self.attachments.items()):
    if t==r:
     if self.subtype(a,'Aura') and self.objects[a]['zone']=='battlefield':self.move(a,'graveyard')
     else:self.attachments.pop(a,None)
 def enter(self,r):
  MatrixLifecycle.enter(self,r)
  if r=='theft':self.attachments[r]='source'
 def equip(self,r,target='source',deny=False):
  import re
  printed=int(re.search(r'\nEquip \{(\d+)\}',self.oracle[self.objects[r]['name']]['oracle_text'])[1]);actor=self.objects[r]['player'];reduction=sum(self.objects[x]['player']==actor for x in self.alive_lords()) if self.csvid==6616 else 0;fee=max(0,printed-reduction);self.fund(actor,[0 if deny else fee,0,0,0,0,0])
  if r=='priced' and self.mode=='equip_zero_floor' and actor==0:self.emit('choose_x',player=actor,value=0)
  if not deny:self.emit('choose_target',target,player=actor)
  self.emit('activate',r,value=int(not deny));self.emit('assert_stack',value=int(not deny));self.emit('assert_choices_consumed')
  if not deny:self.wallet[actor]=list(ZERO);self.settle();self.attachments[r]=target
  self.done()
 def source_resolved(self):
  if not MatrixLifecycle.source_resolved(self):return False
  if not self.setup_done:
   self.setup_done=True
   if self.csvid==11424:self.cast_paid('equipment');self.settle();self.enter('equipment');self.done()
   for r in self.setup_gear:self.cast_paid(r);self.settle();self.enter(r);self.done();self.equip(r)
  return True
 def before_source(self):
  if self.mode=='type_added':self.next_turn();self.next_turn()
 def cleanup_model(self):MatrixLifecycle.cleanup_model(self);self.ally_pump=0
 def control_extra(self):
  if self.csvid==6616:self.equip('foreign_equipment','foreign_ally')
 def remove_count(self,*,response=False):
  self.cast_paid('removal',targets=('equipment',),response=response);self.settle(response=response);self.move('removal','graveyard');self.move('equipment','graveyard');self.done()
 def double(self,ref):return self.csvid==7104 and any(self.eq_count(l) and self.objects[l]['player']==self.objects[ref]['player'] and self.subtype(ref,'Cat') for l in self.alive_lords())
 def combat(self,ref='ally'):
  self.next_turn();self.next_turn();p,q=self.owner,self.foe;power=self.stats(ref)[0];double=self.double(ref);vig=ref=='source' and self.csvid==7104 and ref in self.alive_lords();self.emit('begin_attackers');self.emit('attack',ref,value=1);self.tapped[ref]=int(not vig);self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.life[q]-=power*(2 if double else 1);self.done()
 def activate_squire(self,target='ally',*,response=False,settle=True):
  p=self.owner;self.emit('choose_target','equipment',player=p);self.emit('choose_target',target,player=p);self.emit('activate_response' if response else 'activate','source',value=1);self.tapped['source']=1;self.stack+=1;self.emit('assert_stack',value=self.stack);self.emit('assert_choices_consumed')
  if settle:
   self.settle(response=response);self.attachments['equipment']=target
   if not response:self.done()
 def extra_run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe
  if k=='late_remove':self.cast_paid('removal',targets=('equipment',));self.settle();self.move('removal','graveyard');self.move('equipment','graveyard');self.done();return
  if k=='equip_move':self.equip('equipment','ally');self.equip('equipment');return
  if k in ('foreign_attach','pending_attach','pending_detach'):
   response=k.startswith('pending_')
   if response:self.cast_paid('growth',targets=('ally',))
   if k=='pending_detach':self.cast_paid('removal',targets=('equipment',),response=True);self.settle(response=True);self.move('removal','graveyard');self.move('equipment','graveyard')
   else:self.cast_paid('magnet',targets=('foreign_equipment','source'),response=response);self.settle(response=response);self.move('magnet','graveyard');self.attachments['foreign_equipment']='source'
   if response:self.move('growth','graveyard');self.ally_pump=3
   self.done()
   if response:self.emit('cleanup');self.cleanup_model();self.done()
   return
  if k in ('humility_restore','humility_disabled','humility_fee_restore','keyword_lost','keyword_restored'):
   if c==11424:self.next_turn();self.next_turn()
   self.cast_paid('blank');self.settle();self.enter('blank');self.humility=True;self.done()
   if k=='humility_disabled':self.emit('activate','source',value=0);self.emit('assert_stack',value=0);self.emit('assert_choices_consumed');self.done();return
   if k=='humility_fee_restore':self.cast_paid('second_gear');self.settle();self.enter('second_gear');self.done();self.equip('second_gear')
   if k!='keyword_lost':self.cast_paid('restore',targets=('blank',));self.settle();self.move('restore','graveyard');self.move('blank','graveyard');self.humility=False;self.done()
   if k=='humility_fee_restore':self.cast_paid('third_gear');self.settle();self.enter('third_gear');self.done();self.equip('third_gear')
   elif c==11424:self.activate_squire()
   elif k.startswith('keyword_'):self.combat('source')
   return
  if k=='type_added':self.emit('choose_target','nonmember',player=p);self.emit('choose_dialog',player=p,value=0);self.emit('activate','amoeboid',value=1);self.tapped['amoeboid']=1;self.emit('assert_stack',value=1);self.emit('assert_choices_consumed');self.settle();self.type_overrides['nonmember']={'ALL'};self.done();self.emit('cleanup');self.type_overrides.clear();self.done();return
  if k in ('equip_two_fee','equip_zero_floor','equip_reduced_short'):self.cast_paid('priced');self.settle();self.enter('priced');self.done();self.equip('priced',deny=k=='equip_reduced_short');return
  if k=='kindred_noncreature':self.cast_paid('kindred');self.settle();self.enter('kindred');self.done();return
  if k=='foreign_fee':self.next_turn();self.equip('foreign_equipment','foreign_ally');return
  if k=='two_equipped_sources':self.cast_paid('source2');self.settle();self.enter('source2');self.done();self.cast_paid('second_gear');self.settle();self.enter('second_gear');self.done();self.equip('second_gear','source2');return
  if k=='lignify_source':self.cast_paid('lignify',targets=('source',));self.settle();self.enter('lignify');self.attachments['lignify']='source';self.no_abilities.add('source');self.type_overrides['source']={'Treefolk'};self.done();return
  if k in ('combat_team','combat_self'):self.combat('source' if k=='combat_self' else 'ally');return
  if k=='fresh_denied':self.emit('require_card','source',prop='sick',value=1);self.emit('activate','source',value=0);self.emit('assert_stack',value=0);self.emit('assert_choices_consumed');self.done();return
  if k in ('activate_other','activate_self','tapped_denied','repeat_untap','response_attach','recipient_lost','equipment_lost','source_lost','combat_attached'):
   self.next_turn();self.next_turn()
   if k=='response_attach':self.cast_paid('growth',targets=('ally',));self.activate_squire(response=True);self.move('growth','graveyard');self.ally_pump=3;self.done();self.emit('cleanup');self.cleanup_model();self.done();return
   if k in ('recipient_lost','equipment_lost','source_lost'):
    self.activate_squire(settle=False);target='ally' if k=='recipient_lost' else 'equipment' if k=='equipment_lost' else 'source'
    if q==1:self.cast_paid('answer',targets=(target,))
    else:self.fund(q,self.cost('answer'));self.emit('choose_priority','answer',player=q);self.emit('choose_target',target,player=q)
    self.settle();self.wallet[q]=list(ZERO);self.move('answer','graveyard');self.move(target,'hand' if k=='recipient_lost' else 'graveyard')
    if k=='source_lost':self.attachments['equipment']='ally'
    self.done();return
   self.activate_squire('source' if k=='activate_self' else 'ally')
   if k=='tapped_denied':self.emit('activate','source',value=0);self.emit('assert_stack',value=0);self.emit('assert_choices_consumed');self.done()
   if k=='repeat_untap':self.cast_paid('untapper',targets=('source',));self.emit('choose_dialog',player=p,value=1);self.settle();self.move('untapper','graveyard');self.tapped['source']=0;self.done();self.activate_squire('source')
   if k=='combat_attached':self.combat('ally')

def Board(c,name,mode,owner,rows,oracle):return (SupportMatrix if mode in MATRIX_MODES[c] else _SupportPilotBoard)(c,name,mode,owner,rows,oracle)
def expand(name,c,d,s,selected,rows,oracle):
 out=_SupportPilotExpand(name,c,d,s,selected,rows,oracle)
 for r in out:
  if r['_recipe']['variant'].rsplit('_',1)[0] in MATRIX_MODES[c]:
   r['_recipe']['covered_clauses']=d['oracle_text'].splitlines()+['Independent other-own-Kor coefficient, equipped Soldier-or-Knight creature union and equip-cost floor, own-Cat/self bonus+Double Strike+Vigilance, real tap/two-own-target Equipment attachment. Full source/controller/cost/lifecycle/layer/Humility, equip0/1/2/many/transfer/foreign/response, real activated target/source loss and fresh/tapped/untap/repeat guards.']
   r['_recipe']['untested_components']=['All16 qualified pilot002 BODY/FULL rows retained; old Kor Cartographer fixture shuffle plans retired and never Known. No synthetic state/history/attach. Pending activation response uses established human choose_priority versus AI committed ordinary Instant path, with exact paid costs and actual stack drain. Arbitrary multiplayer and discretionary living-blocker allocation outside scope.']
 return out
_SupportMatrixOperations=operations
def operations(raw):
 for s in raw:
  if s[0]=='activate_response':yield dict(op=s[0],ref=s[1],value=s[5])
  else:yield from _SupportMatrixOperations([s])
