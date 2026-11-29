"""Actual paid typed removal and source-attributed damage controls."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import json
from library_search_recipes import wave6_exact as exact
from mass_owner_hand_return_recipes import Board as Ledger,price
FAMILY='targeted_removal_damage_riders';PREFIX='TargetedRemovalDamageRidersRecipe'
PROFILE=Path(__file__).parent/'data/targeted_removal_damage_riders_wave9_profiles.json'
KINDS={2163:'Wall_MV',11993:'land_and_creature',12252:'land_and_Humans',15979:'exile_controller',16561:'artifact_condition',17544:'land_and_all'}
CONTROLS={c:'effect_0' for c in KINDS}
WITNESSES={'Wall of Roots','Mountain','Armored Cancrix','Elite Vanguard','Glory Seeker','Grizzly Bears','Bonesplitter','Sol Ring','Darksteel Myr','Jace Beleren','Plains','Island'}
STATIC={'Grizzly Bears','Glory Seeker','Elite Vanguard','Armored Cancrix'}
GAPS=['Sparse six actual positive controls precede the complete matrix; no additional variants or actual failure claims are inferred before root capture.','Whole Oracle typed removal and independent damage clauses are retained; remaining target/controller/owner/prevention/partial-target/counter/replay and regeneration intentions await calibrated controls. No fabricated counter/history/type state.','Normal paid main turns and exact pools are explicit for every Sorcery or permanent. Actor-specific optional menus and AI preferences are never assumed to be rules obligations.','No named Wall observer exists. Current Word control uses a real normal pinned Wall; future same-object dual-type target and no-regeneration compositions must establish real legal offers before any dependent inputs. Unsupported originals remain held.','Actual paid Jace enters with real loyalty3 before Star; no loyalty setter or dead-counter sentinel. Damage20 is observed on surviving indestructible Darksteel Myr independently of lethal zones.','No unsupported damage-object response hook, unconsumed-choice known or bare can_cast result substitutes for actual paid spell and physical effects. Root alone captures Native/Wasm.']
@lru_cache(None)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(o,cid=None):
 pin=profiles()['sources'].get(o.get('name'))
 if not pin or not exact(pin['oracle'],o) or o.get('layout')!='normal':raise ValueError('whole pinned normal source required')
 c=pin['registry']['csvid']
 if c not in KINDS or cid not in (None,c):raise ValueError('source identity mismatch')
 return dict(schema=1,csvid=c,kind=KINDS[c],printed_cost=o['mana_cost'],normal_mana=price(o),clauses=[o['oracle_text']])
def variants(p):return [CONTROLS[p['csvid']]]
def spec(d,o):
 p=classify(o)
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),p) or d.get('oracle_text')!=o['oracle_text']:raise ValueError('whole exact removal-damage declaration required')
 return dict(p,family=FAMILY)
def validate_witnesses(o,rows):
 data=profiles()
 if set(data)!={'sources','witnesses'} or set(data['witnesses'])!=WITNESSES:raise ValueError('complete source/witness pins required')
 for group,pins in data.items():
  for n,pin in pins.items():
   r=rows.get(n,{})
   if not exact(pin['oracle'],o.get(n)) or not exact(pin['registry'],r) or r.get('kind')!='card' or r.get('handler') in (None,'NULL','0') or r.get('handler')=='card_dummy' and n not in STATIC:raise ValueError('implemented source/witness changed: '+n)
   if o[n].get('layout')!='normal':raise ValueError('normal source/witness required')
   if group=='sources':classify(o[n])
class Board(Ledger):
 def build(self):
  p,q,k=self.owner,self.foe,self.p['kind'];target='Wall of Roots' if k=='Wall_MV' else 'Bonesplitter' if k=='exile_controller' else 'Grizzly Bears' if k=='artifact_condition' else 'Mountain'
  self.add(target,'victim',q,tapped=target=='Mountain')
  if k=='land_and_creature':self.add('Armored Cancrix','second',q)
  if k=='artifact_condition':self.add('Sol Ring','condition',p,tapped=True)
  if k=='land_and_Humans':
   self.add('Elite Vanguard','own_Human',p);self.add('Elite Vanguard','foe_Human',q);self.add('Glory Seeker','surviving_Human',q);self.add('Grizzly Bears','non_Human',p)
  if k=='land_and_all':
   self.add('Grizzly Bears','own_creature',p);self.add('Grizzly Bears','foe_creature',q);self.add('Darksteel Myr','survivor',q);self.add('Jace Beleren','walker',q,'hand');self.cards['walker']['loyalty']=3
  for pl in (0,1):
   for i,n in enumerate(('Plains','Mountain','Island')):self.add(n,'library'+str(pl)+'_'+str(i),pl,'library')
  self.seen={(self.zone_player(c),c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values()}
 def prepare(self):
  if self.p['kind']=='land_and_all':
   self.emit('turn',player=self.foe,value=0);self.play('walker',destination='battlefield');self.emit('assert_counter',ref='walker',counter_kind='loyalty',value=3);self.emit('turn',player=self.owner,value=0)
 def source_price(self):return list(self.p['normal_mana'])
 def source_cast(self):
  p=self.owner;self.fund(p,self.source_price());self.emit('choose_target',player=p,ref='victim')
  if self.p['kind']=='land_and_creature':self.emit('choose_target',player=p,ref='second')
  self.emit('cast',ref='source',value=1);self.emit('assert_choices_consumed');self.emit('require_card',ref='source',property='in_hand',value=0);self.cards['source']['zone']='stack';self.stack=1;self.pools[p]=[0]*6;self.emit('assert_stack',value=1);self.money()
 def hit(self,ref,amount):
  c=self.cards[ref];c['damage']+=amount
  if c['damage']>=self.stats(c,'toughness') and 'Indestructible' not in self.o[c['name']].get('keywords',[]):c.update(zone='graveyard',tapped=False,damage=0)
 def apply_source(self):
  p,q,k=self.owner,self.foe,self.p['kind'];self.emit('announce_spell',ref='source');self.settle();self.cards['victim'].update(zone='exile' if k=='exile_controller' else 'graveyard',tapped=False,damage=0)
  if k=='Wall_MV':self.life[q]-=int(self.o[self.cards['victim']['name']]['cmc'])
  elif k=='land_and_creature':self.hit('second',13)
  elif k=='land_and_Humans':
   for ref in ('own_Human','foe_Human','surviving_Human'):self.hit(ref,1)
  elif k=='exile_controller':self.life[q]-=2
  elif k=='artifact_condition':self.life[q]-=3
  elif k=='land_and_all':
   for ref in ('own_creature','foe_creature','survivor'):self.hit(ref,20)
   self.cards['walker'].update(zone='graveyard',loyalty=0)
  self.finish('source');self.receipts()
 def receipts(self):
  self.emit('assert_choices_consumed');self.emit('assert_stack',value=self.stack);self.money();counts=Counter((self.zone_player(c),c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values() if c['zone']!='stack');self.seen|=set(counts)
  for pl in (0,1):
   self.emit('assert_life',player=pl,value=self.life[pl])
   for z in ('hand','battlefield','graveyard','exile','library'):self.emit('assert_zone',player=pl,zone=z,value=sum(n for(who,zone,_),n in counts.items() if who==pl and zone==z))
   for i,c in enumerate(c for c in self.cards.values() if c['owner']==pl and c['zone']=='library'):self.emit('assert_zone_card',player=pl,zone='library',index=i,value=self.rows[c['name']]['csvid'])
  for pl,z,cid in sorted(self.seen):self.emit('assert_zone_multiplicity',player=pl,zone=z,index=cid,value=counts[pl,z,cid])
  for ref,c in self.cards.items():
   if c['zone']!='battlefield':continue
   self.emit('assert_card',ref=ref,property='tapped',value=int(c['tapped']))
   if self.typ(c,'Creature'):
    for prop in ('power','toughness'):self.emit('assert_card',ref=ref,property=prop,value=self.stats(c,prop))
    self.emit('assert_card',ref=ref,property='damage',value=c['damage'])
   if c.get('loyalty') is not None:self.emit('assert_counter',ref=ref,counter_kind='loyalty',value=c['loyalty'])
   if ref in ('own_Human','foe_Human','surviving_Human','non_Human'):self.emit('assert_matching_permanents',player=c['player'],index=self.rows[c['name']]['csvid'],property='subtype_Human',value=int(ref!='non_Human'))
def one_case(name,cid,d,p,v,rows,o):
 if v not in variants(p):raise ValueError('positive controls only until calibration')
 b=Board(name,p,'control',0,rows,o);b.emit('turn',player=0,value=0);b.fund(0,[0]*6);b.fund(1,[0]*6);b.prepare();b.receipts();b.source_cast();b.apply_source()
 return dict(name=f'{PREFIX}_{cid}_{v}',card=name,fixture='empty_main',seed=123,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=p['clauses'],untested_components=GAPS))
def expand(name,cid,d,p,selected,rows,o):
 if cid!=p['csvid'] or not selected or len(set(selected))!=len(selected) or set(selected)-set(variants(p)):raise ValueError('distinct declared controls required')
 validate_witnesses(o,rows);return [one_case(name,cid,d,p,v,rows,o) for v in selected]

# The six captured controls stay literal; only additive scenes use this matrix.
pilot_case=one_case
WITNESSES|={'Counterspell','Boomerang','Safe Passage','Heroic Intervention','Disenchant','Murder','Wings of Velis Vel','Clergy of the Holy Nimbus','Wall of Swords','Shield Sphere','Darksteel Citadel','Darksteel Ingot','Amoeboid Changeling','Memnite'}
STATIC|={'Memnite','Wall of Swords'}
COMMON=('effect_1','unfunded_0','wrong_color_1','countered_0','target_removed_0','prevention_0','target_hexproof_0','replay_0','own_target_0','foreign_0','indestructible_0','invalid_type_0','cleanup_0')
EXTRA={2163:('high_MV_0','zero_MV_0','regeneration_boundary_0'),11993:('second_removed_0',),12252:('no_Humans_0','changeling_0'),15979:(),16561:('no_artifact_0','foe_artifact_0','artifact_removed_0','last_artifact_target_0'),17544:()}
MATRIX_GAPS=['All six played controls retain exact BODY/FULL metadata and actions. Source-specific paid owner/target/response/prevention/type/condition/cleanup and replay contrasts are additive.','Safe Passage protects its player and creatures only, never planeswalkers. Star planeswalker still takes20 under that shield; a real all-targets-illegal Heroic Intervention response must prevent the spell from resolving at all.','Maw has two mandatory independently legal targets; real Boomerang removes one while the other instruction still resolves. Source temporarily excludes its first target from the second selector: same dual-type object intention remains held, never forced as an illegal native selection.','Word regeneration uses human0 Clergy, real Wings granting all creature types, a paid Murder automatic-regeneration control, real sampled Goblin type and4/4 receipts, and a fatal source-specific admission safety guard before dependent target inputs. No absent Wall alias or AI1 mandatory-regeneration witness is normalized into a known.','No simulated damage window, terminal player result, dead-counter sentinel, callback/history/type/counter setter, optional-unused known or AI strategy baseline. Source-specific failed fatal admission/prerequisite only scopes its actually executed prefix.']
def variants(p):return [CONTROLS[p['csvid']]]+list(COMMON)+list(EXTRA[p['csvid']])
class MatrixBoard(Board):
 def remove(self,ref):self.cards.pop(ref,None);self.setup=[c for c in self.setup if c['ref']!=ref]
 def replace(self,ref,name):
  c=self.cards[ref];c.update(name=name,power=int(self.o[name].get('power','0') or '0'),toughness=int(self.o[name].get('toughness','0') or '0'));next(x for x in self.setup if x['ref']==ref)['name']=name
 def move_controller(self,ref,seat):
  self.cards[ref].update(player=seat,owner=seat);next(x for x in self.setup if x['ref']==ref)['player']=seat
 def build(self):
  super().build();p,q,k,m=self.owner,self.foe,self.p['kind'],self.mode;self.keep_target=False
  if m=='own_target':self.move_controller('victim',p)
  if m=='foreign':self.cards['victim']['owner']=p;next(x for x in self.setup if x['ref']=='victim')['state']=['opponent_owned']+(['tapped'] if self.cards['victim']['tapped'] else [])
  if m=='indestructible':
   self.replace('victim','Darksteel Myr' if k in ('Wall_MV','artifact_condition') else 'Darksteel Ingot' if k=='exile_controller' else 'Darksteel Citadel');self.keep_target=k!='exile_controller'
   if k=='Wall_MV':self.move_controller('victim',p);self.add('Wings of Velis Vel','wings',p,'hand')
  if m=='invalid_type':self.replace('victim','Grizzly Bears' if k=='exile_controller' else 'Bonesplitter')
  if m=='high_MV':self.replace('victim','Wall of Swords')
  if m=='zero_MV':self.replace('victim','Shield Sphere')
  if m=='regeneration_boundary':self.replace('victim','Clergy of the Holy Nimbus');self.move_controller('victim',p);self.add('Wings of Velis Vel','wings',p,'hand');self.add('Murder','reg_control',p,'hand')
  if m=='no_Humans':
   for ref in ('own_Human','foe_Human','surviving_Human'):self.replace(ref,'Grizzly Bears')
  if m=='changeling':self.replace('own_Human','Amoeboid Changeling')
  if m=='no_artifact':self.remove('condition')
  if m=='foe_artifact':self.move_controller('condition',q)
  if m=='last_artifact_target':self.remove('condition');self.replace('victim','Memnite');self.move_controller('victim',p)
  if m in ('countered','target_removed','second_removed','prevention','target_hexproof','artifact_removed'):
   self.add({'countered':'Counterspell','target_removed':'Boomerang','second_removed':'Boomerang','prevention':'Safe Passage','target_hexproof':'Heroic Intervention','artifact_removed':'Disenchant'}[m],'response',p if m=='artifact_removed' else q,'hand')
  self.seen={(self.zone_player(c),c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values()}
 def is_human(self,c):return 'Human' in self.o[c['name']]['type_line'].partition('\u2014')[2].split() or 'Changeling' in self.o[c['name']].get('keywords',[])
 def prepare(self):
  super().prepare()
  if 'wings' in self.cards:
   self.play('wings',target='victim');self.cards['victim'].update(power=4,toughness=4);self.emit('assert_card',ref='victim',property='power',value=4);self.emit('assert_card',ref='victim',property='toughness',value=4);self.emit('assert_matching_permanents',player=self.owner,index=self.rows[self.cards['victim']['name']]['csvid'],property='subtype_Goblin',value=1)
  if 'reg_control' in self.cards:
   self.play('reg_control',target='victim');self.cards['victim']['tapped']=True;self.emit('require_card',ref='victim',property='in_play',value=1);self.receipts()
 def source_cast(self,allowed=True):
  p=self.owner;due=self.source_price();pool=[0]*6 if self.mode=='unfunded' else [sum(due),0,0,0,0,0] if self.mode=='wrong_color' else due;self.fund(p,pool)
  if allowed:
   if 'wings' in self.cards:self.emit('require_can_cast',ref='source',value=1)
   self.emit('choose_target',player=p,ref='victim')
   if self.p['kind']=='land_and_creature':self.emit('choose_target',player=p,ref='second')
  self.emit('cast',ref='source',value=int(allowed));self.emit('assert_choices_consumed');self.emit('require_card',ref='source',property='in_hand',value=int(not allowed))
  if allowed:self.cards['source']['zone']='stack';self.stack=1;self.pools[p]=[0]*6
  self.emit('assert_stack',value=self.stack);self.money()
 def receipts(self):
  # Same physical ledger as the control, with actual replacement Human identity.
  old=[]
  for ref,c in self.cards.items():
   if ref in ('own_Human','foe_Human','surviving_Human','non_Human') and c['zone']=='battlefield':old.append((ref,c))
  cut=len(self.steps);super().receipts();generated=self.steps[cut:];self.steps=self.steps[:cut]+[s for s in generated if not(s['op']=='assert_matching_permanents' and s.get('property')=='subtype_Human')]
  for ref,c in old:self.emit('assert_matching_permanents',player=c['player'],index=self.rows[c['name']]['csvid'],property='subtype_Human',value=int(self.is_human(c)))
 def apply_source(self):
  p,q,k,m=self.owner,self.foe,self.p['kind'],self.mode;self.emit('announce_spell',ref='source')
  if 'response' in self.cards:
   target='victim' if m=='target_removed' else 'second' if m=='second_removed' else 'condition' if m=='artifact_removed' else None
   self.cast('response',target=target,response=True);self.settle(response=True);self.finish('response')
   if m in ('target_removed','second_removed'):self.cards[target].update(zone='hand',tapped=False,damage=0,counters=0,boost=0)
   if m=='artifact_removed':self.cards['condition'].update(zone='graveyard',tapped=False)
  else:self.settle()
  resolves=m not in ('countered','target_hexproof') and (m!='target_removed' or k=='land_and_creature');land_legal=m!='target_removed';second_legal=m!='second_removed';shield=q if m=='prevention' else None
  if resolves:
   victim=self.cards['victim'];controller=victim['player'];amount=int(self.o[victim['name']]['cmc'])
   if land_legal and not self.keep_target:victim.update(zone='exile' if k=='exile_controller' else 'graveyard',tapped=False,damage=0)
   if k=='Wall_MV' and controller!=shield:self.life[controller]-=amount
   elif k=='land_and_creature' and second_legal and self.cards['second']['player']!=shield:self.hit('second',13)
   elif k=='land_and_Humans':
    for ref,c in self.cards.items():
     if c['zone']=='battlefield' and self.typ(c,'Creature') and self.is_human(c) and c['player']!=shield:self.hit(ref,1)
   elif k=='exile_controller' and controller!=shield:self.life[controller]-=2
   elif k=='artifact_condition' and controller!=shield and any(c['zone']=='battlefield' and c['player']==p and self.typ(c,'Artifact') for c in self.cards.values()):self.life[controller]-=3
   elif k=='land_and_all':
    for ref,c in self.cards.items():
     if c['zone']=='battlefield' and self.typ(c,'Creature') and c['player']!=shield:self.hit(ref,20)
    # Safe Passage does not protect planeswalkers.
    if self.cards['walker']['zone']=='battlefield':self.cards['walker'].update(zone='graveyard',loyalty=0)
  self.finish('source');self.receipts()
  if m=='cleanup':
   self.emit('cleanup');self.emit('refresh')
   for c in self.cards.values():
    if c['zone']=='battlefield':c['damage']=0
   self.receipts()
def matrix_case(name,cid,d,p,v,rows,o):
 mode,seat=v.rsplit('_',1);b=MatrixBoard(name,p,mode,int(seat),rows,o);b.emit('turn',player=b.owner,value=0);b.fund(0,[0]*6);b.fund(1,[0]*6);b.prepare();b.receipts();denied=mode in ('unfunded','wrong_color','invalid_type');b.source_cast(allowed=not denied)
 if denied:b.receipts()
 else:
  cut=len(b.steps);b.apply_source()
  if mode=='replay':
   suffix=b.steps[cut:];b.steps=b.steps[:cut]+[dict(op='capture')]+suffix+[dict(op='record_state'),dict(op='restore'),dict(op='ai_roundtrip')]+suffix+[dict(op='assert_recorded_state')]
 if cid==17544 and mode in ('target_removed','target_hexproof'):
  last=max(i for i,s in enumerate(b.steps) if s['op']=='assert_counter' and s.get('ref')=='walker');b.steps.insert(last,dict(op='require_card',ref='walker',property='in_play',value=1))
 return dict(name=f'{PREFIX}_{cid}_{v}',card=name,fixture='empty_main',seed=123,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=p['clauses'],untested_components=GAPS+MATRIX_GAPS))
def one_case(name,cid,d,p,v,rows,o):return pilot_case(name,cid,d,p,v,rows,o) if v==CONTROLS[cid] else matrix_case(name,cid,d,p,v,rows,o)
