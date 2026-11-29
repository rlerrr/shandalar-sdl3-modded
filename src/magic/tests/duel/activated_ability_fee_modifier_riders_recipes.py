"""Actual activation-price modifiers and native whole-card rider actions."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import json
from death_counter_trigger_recipes import exact
from buyback_remaining_compositions_recipes import Board as PaidBoard
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from activated_graveyard_retrieval_recipes import setup_record,action
from recipes import cost_from_oracle
FAMILY='activated_ability_fee_modifier_riders';PREFIX='ActivatedAbilityFeeModifierRidersRecipe';SEED=9031
PROFILE=Path(__file__).with_name('data')/'activated_ability_fee_modifier_riders_wave9_profiles.json'
HEART,TRAINING,FAMILIAR,POWER,FIELD=3377,11065,19558,517,7975
SOURCES=(HEART,TRAINING,FAMILIAR,POWER,FIELD)
COMMON=('paid_0','existing_0','existing_1','new_0','new_1','opponent_0','opponent_1','short_0','short_1','wrong_color_0','wrong_color_1','artifact_0','artifact_1','enchantment_0','enchantment_1','zero_mana_0','colored_0','removed_0','removed_1','countered_0','countered_1','replay_0','response_0','reanimated_0','stacked_0','combined_0','min_one_0')
VARIANTS={c:COMMON for c in (HEART,TRAINING,FAMILIAR,FIELD)}
VARIANTS[FAMILIAR]+= ('adapt_no_permission_0','adapt_expired_0','adapt_new_object_0','adapt_foe_target_0','adapt_tapped_0')
VARIANTS[FIELD]=tuple('nonmana_0' if v=='min_one_0' else v for v in COMMON)+('loyalty_0','land_nonmana_0')
VARIANTS[POWER]=('paid_0','one_aura_0','foreign_host_0','min_one_0','short_0','wrong_color_0','colored_0','unaffected_0','removed_0','host_left_0','countered_0','response_0','replay_0','stacked_0','combined_0','no_artifact_0','fizzle_0')
MATRIX_GAPS=['Whole Oracle remains authoritative. Five calibrated controls keep their exact historical drafting annotations; fulfilled holds are superseded only by explicit new canonical cases.',
 'Provider/native modifier slots and the targetted Adapt legacy are created only by actual paid game actions. No runtime flag, counter, history, attach or arbitrary callback is injected.',
 'Power Artifact caster/mode and mana-color/loyalty selections use human0 actual supported input. Unoffered AI optional choices and arbitrary ability-parent priority remain held, never Known.',
 'The human0 provider-bounce response uses the accepted ordinary cast/resolve transport above an actual pending activation. cast_response is reserved for a real pending spell. No nonhuman response path is inferred.',
 'Suppression Field includes all nonmana abilities, including enchantment/loyalty/land. Human Jace actual offered Both players draw mode, Greed and Maze witnesses preserve correct fees; source filtering is not Oracle authority.',
 'Multiplayer, external Aura-moving/type-changing layers, off-battlefield creature-card activation protocols and high-copy bit-slot capacity remain explicit unavailable intents. Only actual outcomes can qualify source defects.']
GAPS=['Controls-first native calibration only. Full negative/colored/type/actor/reanimation/removal/replay matrix remains planned, not claimed captured.',
 'Actual source callbacks alone install and remove activation-cost flags. No flags, counters, tapped/history or targetted legacy are written by the driver. Adapt permission is observed only through real paid counter/P-T effects.',
 'Unmeasured optional human/AI mode or mana-color menus remain held. Monolith Get-mana/Untap and external Aura-moving/type-changing paths need actual offered input; no strategy or unused-choice Known.',
 'Printed Suppression Field includes enchantment and loyalty nonmana abilities. Those full-matrix intents remain correct even if the native type filter is too narrow; current control proves tap nonmana tax and true mana exemption.',
 'Multiplayer, arbitrary ability-parent priority, off-battlefield creature-card activation protocols and high-copy native bit-slot capacity remain explicit unsupported intents. No weaker substitutes or terminal result claims.']
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(r,c):
 pin=profiles()['sources'].get(r.get('name',''))
 if c not in SOURCES or not pin or pin['registry']['csvid']!=c or not exact(pin['oracle'],r) or r['layout']!='normal':raise ValueError('whole pinned activation-price primary required')
 return dict(csvid=c,model={HEART:'bilateral_creature_minus1_min1',TRAINING:'own_creature_minus2_min1',FAMILIAR:'own_creature_minus2_and_next_Adapt',POWER:'attached_artifact_minus2_min1',FIELD:'bilateral_nonmana_plus2_mana_exempt'}[c],cost=cost_from_oracle(r),oracle_text=r['oracle_text'],keywords=r['keywords'],power=r.get('power'),toughness=r.get('toughness'))
def variants(s):return list(VARIANTS[s['csvid']])
def require_variants(s,v):
 if not exact(v,variants(s)):raise ValueError('exact declared activation-price variants required')
def spec(d,r):
 pin=profiles()['sources'].get(r.get('name','')) if r else None
 if not pin:raise ValueError('source pin required')
 s=classify(r,pin['registry']['csvid'])
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact version2 whole activation-price recipe required')
 require_variants(s,d.get('variants'));return dict(s,family=FAMILY)
def validate_witnesses(o,rows):
 p=profiles()
 if set(p)!={'sources','witnesses'} or {v['registry']['csvid'] for v in p['sources'].values()}!=set(SOURCES):raise ValueError('complete five-primary profile required')
 for n,v in (p['sources']|p['witnesses']).items():
  if not exact(v,dict(oracle=o.get(n),registry=rows.get(n))) or rows[n]['kind']!='card' or o[n]['layout']!='normal':raise ValueError('whole source/witness drift '+n)
  if n in p['sources']:classify(o[n],rows[n]['csvid'])
def own_homes(root=None):
 root=Path(root) if root is not None else Path(__file__).with_name('data')/'cases/cards';out={}
 for c in SOURCES:
  found=list((root/f'{c//100:03d}').glob(f'{c:05d}-*.json'))
  if len(found)!=1:raise ValueError('exact own declared card home required '+str(c))
  row=json.loads(found[0].read_bytes())
  if row.get('csvid')!=c or len(row.get('recipes',[]))!=1 or row['recipes'][0].get('family')!=FAMILY:raise ValueError('own home declaration drift')
  out[c]=row
 return out

def ability_fee(c,base,controller,provider,kind,*,enchanted=False,copies=1,mana=False):
 out=list(base);discount=0
 if c==FIELD:
  if not mana:out[0]+=2
 elif c==HEART and 'Creature' in kind:discount=copies
 elif c in (TRAINING,FAMILIAR) and controller==provider and 'Creature' in kind:discount=2*copies
 elif c==POWER and enchanted and 'Artifact' in kind:discount=2*copies
 out[0]=max(0,out[0]-discount)
 if sum(base)>0 and sum(out)==0:out[0]=1
 return out
class Board(PaidBoard):
 def build(self):
  self.aura_count=0;p,q,c=self.owner,self.foe,self.csvid
  for a in (0,1):
   for i,n in enumerate(('Forest','Island','Mountain','Plains')*2):self.add(f'deck_{a}_{i}',n,a,'library')
  if c in (HEART,TRAINING):
   self.add('mage','Azure Mage',p,'hand');self.add('foe_mage','Azure Mage',q,'hand');self.add('construct','Voltaic Construct',p,'hand')
  elif c==FAMILIAR:self.add('eel','Skitter Eel',p,'hand')
  elif c==POWER:self.add('tome','Jayemdae Tome',p,'hand');self.add('source2',self.name,p,'hand')
  elif c==FIELD:self.add('ping','Prodigal Sorcerer',p,'hand');self.add('lotus','Gilded Lotus',p,'hand')
 def state(self):
  self.emit('assert_unused_choices',value=0);universe=sorted({self.rows[o['name']]['csvid'] for o in self.objects.values()})
  for p in (0,1):
   self.emit('assert_life',player=p,value=self.life[p]);self.mana('assert_mana',p,self.pools[p]);self.emit('assert_shuffle_count',player=p,value=0);counts=Counter((self.rows[o['name']]['csvid'],'hand' if o['zone']=='pending' else o['zone']) for o in self.objects.values() if o['player']==p);self.emit('assert_zone',player=p,zone=0,value=sum(o['player']==p and o['zone'] in ('hand','pending') for o in self.objects.values()))
   for cid in universe:
    for z,num in ZONES.items():self.emit('assert_zone_multiplicity',player=p,zone=num,index=cid,value=counts[cid,z])
   for i,r in enumerate(self.library[p]):self.emit('assert_zone_card',player=p,zone=2,index=i,value=self.rows[self.objects[r]['name']]['csvid'])
  for r,obj in self.objects.items():
   if obj['zone']!='battlefield':continue
   self.observe(r,'in_play',1);self.observe(r,'tapped',int(self.tapped[r]));rec=self.oracle[obj['name']]
   if 'Creature' in rec['type_line']:
    self.observe(r,'power',int(rec['power'])+self.counters[r]);self.observe(r,'toughness',int(rec['toughness'])+self.counters[r]);self.observe(r,'damage',0);self.emit('assert_counter',ref=r,prop='plus1',value=self.counters[r])
 def advance(self,actor):
  for p in (0,1):self.fund(p,ZERO)
  self.emit('advance_scheduled_turn',value=actor);self.current=actor;self.emit('untap_step',player=actor);self.emit('turn',player=actor)
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==actor:self.tapped[r]=False
 def cast_paid(self,r,*,target=None):
  p=self.objects[r]['player'];self.fund(p,self.cost(r))
  if target:self.emit('choose_target',ref=target,player=p)
  self.emit('cast',ref=r,value=1);self.emit('require_card',ref=r,prop='in_hand',value=0);self.pools[p]=list(ZERO);self.move(r,'pending');self.emit('assert_stack',value=1);self.state();self.emit('announce_spell',ref=r);self.settle();obj=self.objects[r];ordinal=sum(o['name']==obj['name'] and o['player']==p and o['zone']=='battlefield' for k,o in self.objects.items() if k!=r);self.move(r,'battlefield');self.tapped[r]=False;self.emit('bind_permanent_copy',ref=r,player=p,value=self.rows[obj['name']]['csvid'],index=ordinal)
  if self.csvid==POWER and r in ('source','source2'):self.aura_count+=1
  self.state()
 def activate_paid(self,r,base,*,target=None,target_player=None,tap=False,mana=False,color=None):
  obj=self.objects[r];p=obj['player'];kind=self.oracle[obj['name']]['type_line'];budget=ability_fee(self.csvid,base,p,self.owner,kind,enchanted=r=='tome',copies=self.aura_count if self.csvid==POWER else 1,mana=mana);self.fund(p,budget);self.emit('require_can_activate',ref=r,value=1)
  if target:self.emit('choose_target',ref=target,player=p)
  if target_player is not None:self.emit('choose_player',player=p,value=target_player)
  if color is not None:self.emit('choose_color',player=p,value=color)
  self.emit('activate',ref=r,value=1);self.pools[p]=list(ZERO)
  if tap:self.tapped[r]=True
  if mana:self.emit('refresh');self.emit('assert_stack',value=0)
  else:self.emit('assert_stack',value=1);self.settle()
  return budget
 def attack_construct(self):
  self.emit('begin_attackers');self.emit('attack',ref='construct',value=1);self.tapped['construct']=True;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat_step',value=0);self.life[self.foe]-=2;self.state()
 def run(self):
  self.begin();c,p,q=self.csvid,self.owner,self.foe
  if c in (HEART,TRAINING):
   self.cast_paid('mage');self.cast_paid('construct');self.advance(q);self.cast_paid('foe_mage');self.advance(p);self.cast_paid('source')
   self.activate_paid('mage',[3,0,1,0,0,0]);self.move(self.library[p][0],'hand');self.state();self.activate_paid('foe_mage',[3,0,1,0,0,0]);self.move(self.library[q][0],'hand');self.state();self.attack_construct();self.fund(p,ZERO);self.emit('can_activate',ref='construct',value=0);self.activate_paid('construct',[2,0,0,0,0,0],target='construct');self.tapped['construct']=False;self.state()
  elif c==FAMILIAR:
   self.cast_paid('source');self.cast_paid('eel');self.activate_paid('eel',[2,0,1,0,0,0]);self.counters['eel']+=2;self.state();self.advance(q);self.advance(p);self.activate_paid('source',ZERO,target='eel',tap=True);self.state();self.activate_paid('eel',[2,0,1,0,0,0]);self.counters['eel']+=2;self.state();self.activate_paid('eel',[2,0,1,0,0,0]);self.state()
  elif c==POWER:
   self.cast_paid('tome');self.cast_paid('source',target='tome');self.activate_paid('tome',[4,0,0,0,0,0],tap=True);self.move(self.library[p][0],'hand');self.state();self.advance(q);self.advance(p);self.cast_paid('source2',target='tome');self.fund(p,ZERO);self.emit('can_activate',ref='tome',value=0);self.activate_paid('tome',[4,0,0,0,0,0],tap=True);self.move(self.library[p][0],'hand');self.state()
  elif c==FIELD:
   self.cast_paid('ping');self.cast_paid('source');self.advance(q);self.advance(p);self.activate_paid('ping',ZERO,target_player=q,tap=True);self.life[q]-=1;self.state();self.cast_paid('lotus');self.activate_paid('lotus',ZERO,tap=True,mana=True,color=2);self.pools[p][2]=3;self.state()
class MatrixBoard(Board):
 def build(self):
  self.aura_count=0;self.attachments={};self.extra_providers=[];self.pumps={};self.incarnations={};self.permission=None;c,m,p,q=self.csvid,self.mode,self.owner,self.foe
  for a in (0,1):
   for i,n in enumerate(('Forest','Island','Mountain','Plains')*2):self.add(f'deck_{a}_{i}',n,a,'library')
  name='Jayemdae Tome' if c==POWER else 'Azure Mage'
  if m in ('artifact','unaffected'):name='Jayemdae Tome'
  if m=='enchantment':name='Greed'
  if m=='zero_mana':name='Gilded Lotus' if c==FIELD else 'Prodigal Sorcerer'
  if m=='colored':name="Executioner's Capsule" if c==POWER else 'Shivan Dragon'
  if c==POWER and m=='wrong_color':name="Executioner's Capsule"
  if m=='min_one':name='Voltaic Construct'
  if m=='nonmana':name='Prodigal Sorcerer'
  if m=='loyalty':name='Jace Beleren'
  if m=='land_nonmana':name='Maze of Ith'
  if m.startswith('adapt_'):name='Skitter Eel'
  if m=='no_artifact':name='Grizzly Bears'
  actor=q if m in ('opponent','foreign_host','adapt_foe_target') else p;self.actor=actor;self.add('test',name,actor,'graveyard' if m=='reanimated' else 'hand');self.incarnations['test']=0
  if name=="Executioner's Capsule":self.add('victim','Runeclaw Bear',q,'battlefield')
  if m in ('removed','replay','response','host_left','adapt_new_object'):self.add('bounce','Boomerang',p,'hand')
  if m=='adapt_new_object':self.add('prep','Travel Preparations',p,'hand')
  if m=='countered':self.add('answer','Counterspell',q,'hand')
  if m=='fizzle':self.add('answer','Disenchant',p,'hand')
  if m=='reanimated':self.add('raise','Zombify',p,'hand')
  if m=='stacked':self.add('source2',self.name,p,'hand')
  if m=='combined':self.add('secondary','Suppression Field' if c==POWER else 'Training Grounds' if c in (HEART,FIELD) else 'Heartstone',p,'hand')
  if m=='unaffected':self.add('other','Jayemdae Tome',p,'hand')
  if m=='land_nonmana':self.add('attacker','Grizzly Bears',p,'hand')
 def state(self):
  self.emit('assert_unused_choices',value=0);universe=sorted({self.rows[o['name']]['csvid'] for o in self.objects.values()})
  for p in (0,1):
   self.emit('assert_life',player=p,value=self.life[p]);self.mana('assert_mana',p,self.pools[p]);self.emit('assert_shuffle_count',player=p,value=0);counts=Counter((self.rows[o['name']]['csvid'],'hand' if o['zone']=='pending' else o['zone']) for o in self.objects.values() if o['player']==p);self.emit('assert_zone',player=p,zone=0,value=sum(o['player']==p and o['zone'] in ('hand','pending') for o in self.objects.values()))
   for cid in universe:
    for z,num in ZONES.items():self.emit('assert_zone_multiplicity',player=p,zone=num,index=cid,value=counts[cid,z])
   for i,r in enumerate(self.library[p]):self.emit('assert_zone_card',player=p,zone=2,index=i,value=self.rows[self.objects[r]['name']]['csvid'])
  for r,obj in self.objects.items():
   if obj['zone']!='battlefield':continue
   self.observe(r,'in_play',1);self.observe(r,'tapped',int(self.tapped[r]));rec=self.oracle[obj['name']]
   if 'Creature' in rec['type_line']:
    self.observe(r,'power',int(rec['power'])+self.counters[r]+self.pumps.get(r,0));self.observe(r,'toughness',int(rec['toughness'])+self.counters[r]);self.observe(r,'damage',0);self.emit('assert_counter',ref=r,prop='plus1',value=self.counters[r])
   if 'Planeswalker' in rec['type_line']:self.emit('assert_counter',ref=r,prop='loyalty',value=self.loyalty.get(r,int(rec['loyalty'])))
 def advance(self,actor):
  super().advance(actor);self.pumps.clear();self.permission=None
 def enter(self,r):
  obj=self.objects[r];ordinal=sum(o['name']==obj['name'] and o['player']==obj['player'] and o['zone']=='battlefield' for k,o in self.objects.items() if k!=r);self.move(r,'battlefield');self.tapped[r]=False;self.incarnations[r]=self.incarnations.get(r,0)+1;self.emit('bind_permanent_copy',ref=r,player=obj['player'],value=self.rows[obj['name']]['csvid'],index=ordinal)
  if self.csvid==POWER and r in ('source','source2'):self.attachments[r]=('test',self.incarnations['test'])
 def bounced(self,r):
  self.move(r,'hand');self.tapped[r]=False;self.counters[r]=0;self.pumps.pop(r,None);self.incarnations[r]=self.incarnations.get(r,0)+1;self.emit('bind_hand_copy',ref=r,player=self.true_owner[r],value=self.rows[self.objects[r]['name']]['csvid'])
  for a,(host,stamp) in list(self.attachments.items()):
   if a==r:self.attachments.pop(a)
   elif host==r:self.move(a,'graveyard');self.attachments.pop(a)
 def spell_start(self,r,*,targets=(),zone_pick=None,response=False,stack=1,announce=True):
  p=self.objects[r]['player'];self.fund(p,self.cost(r))
  if zone_pick is not None:self.emit('choose_zone_card',player=p,value=zone_pick)
  for target in targets:self.emit('choose_target',ref=target,player=p)
  self.emit('cast_response' if response else 'cast',ref=r,value=1);self.emit('require_card',ref=r,prop='in_hand',value=0);self.pools[p]=list(ZERO);self.move(r,'pending');self.emit('assert_stack',value=stack);self.state()
  if announce:self.emit('announce_spell',ref=r)
 def spell_finish(self,r):
  self.settle();rec=self.oracle[self.objects[r]['name']]
  if any(x in rec['type_line'].split(' — ')[0] for x in ('Creature','Artifact','Enchantment','Planeswalker')):self.enter(r)
  else:self.move(r,'graveyard')
 def cast_test(self):self.spell_start('test');self.spell_finish('test');self.state()
 def cast_provider(self,r='source'):
  targets=('test',) if self.csvid==POWER and r in ('source','source2') else ();self.spell_start(r,targets=targets);self.spell_finish(r)
  if r=='secondary':self.extra_providers.append((r,FIELD if self.csvid==POWER else TRAINING if self.csvid in (HEART,FIELD) else HEART))
  self.state()
 def basis(self,r='test'):
  name=self.objects[r]['name']
  return {'Azure Mage':[3,0,1,0,0,0],'Jayemdae Tome':[4,0,0,0,0,0],'Greed':[0,1,0,0,0,0],'Prodigal Sorcerer':list(ZERO),'Gilded Lotus':list(ZERO),'Shivan Dragon':[0,0,0,0,1,0],"Executioner's Capsule":[1,1,0,0,0,0],'Voltaic Construct':[2,0,0,0,0,0],'Skitter Eel':[2,0,1,0,0,0],'Jace Beleren':list(ZERO),'Maze of Ith':list(ZERO)}[name]
 def price(self,r='test'):
  base=self.basis(r) if r!='source' else list(ZERO);obj=self.objects[r];actor=obj['player'];typ=self.oracle[obj['name']]['type_line'];mana=obj['name']=='Gilded Lotus';tax=discount=0;providers=[('source',self.csvid),*self.extra_providers]
  if 'source2' in self.objects:providers.append(('source2',self.csvid))
  for ref,c in providers:
   if self.objects[ref]['zone']!='battlefield':continue
   if c==FIELD:
    if not mana:tax+=2
   elif c==HEART and 'Creature' in typ:discount+=1
   elif c in (TRAINING,FAMILIAR) and actor==self.owner and 'Creature' in typ:discount+=2
   elif c==POWER and 'Artifact' in typ and self.attachments.get(ref)==(r,self.incarnations.get(r,0)):discount+=2
  out=list(base);out[0]=max(0,out[0]+tax-discount)
  if discount and sum(base)+tax>0 and sum(out)==0:out[0]=1
  return out
 def act_start(self,r='test',*,target=None,mode_label=None):
  obj=self.objects[r];p=obj['player'];budget=self.price(r);self.fund(p,budget);self.emit('require_can_activate',ref=r,value=1)
  if mode_label:self.emit('choose_activation_mode',ref=r,player=p,prop=mode_label)
  if target:self.emit('choose_target',ref=target,player=p)
  if obj['name']=='Prodigal Sorcerer':self.emit('choose_player',player=p,value=1-p)
  if obj['name']=="Executioner's Capsule":self.emit('choose_target',ref='victim',player=p)
  if obj['name']=='Gilded Lotus':self.emit('choose_color',player=p,value=2)
  self.emit('activate',ref=r,value=1)
  if mode_label:self.emit('require_activation_mode',value=1)
  self.pools[p]=list(ZERO)
  if r=='source' or obj['name'] in ('Jayemdae Tome','Prodigal Sorcerer',"Executioner's Capsule",'Gilded Lotus','Maze of Ith'):self.tapped[r]=True
  if obj['name']=='Greed':self.life[p]-=2
  if obj['name']=='Jace Beleren':self.loyalty[r]=self.loyalty.get(r,int(self.oracle[obj['name']]['loyalty']))+2
  self.emit('assert_stack',value=0 if obj['name']=='Gilded Lotus' else 1)
  if obj['name']=='Gilded Lotus':self.pools[p][2]+=3
  self.mana('assert_mana',p,self.pools[p]);return budget
 def effect(self,r='test',*,target=None):
  obj=self.objects[r];name=obj['name'];p=obj['player']
  if r=='source':self.permission=(target,self.incarnations[target])
  elif name in ('Azure Mage','Jayemdae Tome','Greed'):self.move(self.library[p][0],'hand')
  elif name=='Jace Beleren':
   for a in (0,1):self.move(self.library[a][0],'hand')
  elif name=='Prodigal Sorcerer':self.life[1-p]-=1
  elif name=='Shivan Dragon':self.pumps[r]=self.pumps.get(r,0)+1
  elif name=='Voltaic Construct':self.tapped[target or r]=False
  elif name=='Maze of Ith':self.tapped[target]=False
  elif name=='Skitter Eel':
   permitted=self.permission==(r,self.incarnations[r])
   if self.counters[r]==0 or permitted:self.counters[r]+=2
   if permitted:self.permission=None
  elif name=="Executioner's Capsule":
   self.move(r,'graveyard');self.incarnations[r]+=1;self.move('victim','graveyard')
   for a,(host,stamp) in list(self.attachments.items()):
    if host==r:self.move(a,'graveyard');self.attachments.pop(a)
 def act(self,r='test',*,target=None,mode_label=None):
  self.act_start(r,target=target,mode_label=mode_label)
  if self.objects[r]['name']=='Gilded Lotus':self.emit('refresh')
  else:self.settle()
  self.effect(r,target=target);self.state()
 def ready(self):
  if self.objects['test']['name'] in ('Prodigal Sorcerer','Voltaic Construct','Skitter Eel') or self.tapped['test']:self.advance(self.foe);self.advance(self.owner)
 def bounce(self,target='source',*,pending=False):
  self.spell_start('bounce',targets=(target,),stack=2 if pending else 1,announce=not pending);self.spell_finish('bounce');self.bounced(target)
 def counter_provider(self):
  self.spell_start('source',targets=('test',) if self.csvid==POWER else ());self.spell_start('answer',response=True,stack=2,announce=False);self.emit('resolve_response');self.emit('refresh');self.emit('assert_stack',value=0);self.move('source','graveyard');self.move('answer','graveyard');self.state()
 def min_one(self):
  self.advance(self.foe);self.advance(self.owner);self.emit('begin_attackers');self.emit('attack',ref='test',value=1);self.tapped['test']=True;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat_step',value=0);self.life[self.foe]-=2;self.state();self.fund(self.actor,ZERO);self.emit('can_activate',ref='test',value=0);self.act(target='test')
 def adapt_scene(self):
  p,q,m=self.owner,self.foe,self.mode;self.cast_provider()
  if self.actor!=p:self.advance(self.actor)
  self.cast_test();self.act()
  if m=='adapt_no_permission':self.act();return
  if self.current!=p:self.advance(p)
  else:self.advance(q);self.advance(p)
  self.act('source',target='test')
  if m=='adapt_tapped':self.emit('can_activate',ref='source',value=0)
  if m=='adapt_expired':self.advance(q);self.advance(p)
  elif m=='adapt_new_object':
   self.bounce('test');self.state();self.cast_test();self.spell_start('prep',targets=('test','source'));self.spell_finish('prep');self.counters['test']+=1;self.counters['source']+=1;self.state()
  self.act()
 def land_scene(self):
  p,q=self.owner,self.foe;self.spell_start('attacker');self.spell_finish('attacker');self.emit('play_land',ref='test',value=1);self.enter('test');self.cast_provider();self.advance(q);self.advance(p);self.emit('begin_attackers');self.emit('attack',ref='attacker',value=1);self.tapped['attacker']=True;self.emit('finish_attackers');self.settle();self.act(target='attacker');self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat_step',value=0);self.state()
 def run(self):
  self.begin();c,m,p,q=self.csvid,self.mode,self.owner,self.foe
  if m.startswith('adapt_'):self.adapt_scene();return
  if m=='land_nonmana':self.land_scene();return
  if m=='no_artifact':
   self.cast_test();self.fund(p,self.cost('source'));self.emit('cast',ref='source',value=0);self.emit('require_card',ref='source',prop='in_hand',value=1);self.emit('assert_stack',value=0);self.state();return
  before=c==POWER or m in ('existing','countered')
  if before:
   if self.actor!=p:self.advance(self.actor)
   self.cast_test()
   if self.current!=p:self.advance(p)
  if m=='countered':self.counter_provider()
  elif m=='fizzle':
   self.spell_start('source',targets=('test',));self.spell_start('answer',targets=('test',),response=True,stack=2,announce=False);self.emit('resolve_response');self.emit('refresh');self.emit('assert_stack',value=0);self.move('source','graveyard');self.move('test','graveyard');self.move('answer','graveyard');self.state();return
  else:self.cast_provider()
  if not before:
   if m=='reanimated':
    self.spell_start('raise',zone_pick=self.rows[self.objects['test']['name']]['csvid']);self.spell_finish('raise');self.enter('test');self.state()
   else:
    if self.actor!=p:self.advance(self.actor)
    self.cast_test()
  if m=='min_one':self.min_one();return
  if m in ('stacked','combined'):self.cast_provider('source2' if m=='stacked' else 'secondary')
  if m=='unaffected':
   self.spell_start('other');self.spell_finish('other');self.act('other');self.act();return
  if m=='host_left':
   self.bounce('test');self.state();self.cast_test()
  elif m=='removed':self.bounce();self.state()
  self.ready()
  if m in ('short','wrong_color'):
   bad=self.price();color=(0 if bad[0]>0 else next(i for i in range(1,6) if bad[i])) if m=='short' else next(i for i in range(1,6) if bad[i]);bad[color]-=1
   if m=='wrong_color':bad[0]+=1
   self.fund(self.actor,bad);self.emit('can_activate',ref='test',value=0);self.state()
  # DIALOG CAN_ACTIVATE checks mode availability, not full mana affordability; paid loyalty action below is decisive.
  mode='Both players draw' if m=='loyalty' else None
  if m=='response':
   self.act_start();self.bounce(pending=True);self.effect();self.state();self.ready();self.act();return
  self.act(mode_label=mode)
  if m=='replay':
   self.bounce();self.state();self.cast_provider();self.ready();self.act()
def trial(c,n,v,rows,o):
 mode,p=v.rsplit('_',1);b=(Board if v=='paid_0' else MatrixBoard)(c,n,mode,int(p),rows,o);b.run();return b
def expand(n,c,d,s,chosen,rows,o):
 require_variants(s,chosen);validate_witnesses(o,rows);names={r['csvid']:n for n,r in rows.items()};zones={i:z for z,i in ZONES.items()};out=[]
 for v in chosen:
  b=trial(c,n,v,rows,o);out.append(dict(name=f'{PREFIX}_{c}_{v}',card=n,fixture='empty_main',seed=SEED,setup=[setup_record(r,zones,names) for r in b.setup],steps=[dict(op=r[0],value=r[5]) if r[0]=='end_combat_step' else action(r,zones) for r in b.steps],_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=list(GAPS if v=='paid_0' else MATRIX_GAPS))))
 return out
