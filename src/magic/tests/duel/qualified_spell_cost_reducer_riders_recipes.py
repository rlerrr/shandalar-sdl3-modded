"""Actual paid global casting discounts and independent whole-card riders."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import json,re
from death_counter_trigger_recipes import exact
from buyback_remaining_compositions_recipes import Board as PaidBoard
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from activated_graveyard_retrieval_recipes import setup_record,action
from recipes import cost_from_oracle
FAMILY='qualified_spell_cost_reducer_riders';PREFIX='QualifiedSpellCostReducerRidersRecipe';SEED=9030
PROFILE=Path(__file__).with_name('data')/'qualified_spell_cost_reducer_riders_wave9_profiles.json'
OMEN,KEY,ARBITER,DANITHA,FAMILIAR,OATH=8901,8904,8216,18380,18434,16760
SOURCES=(OMEN,KEY,ARBITER,DANITHA,FAMILIAR,OATH)
COMMON=('paid_0','paid_1','short_0','short_1','wrong_color_0','wrong_color_1','opponent_0','opponent_1','unrelated_0','unrelated_1','removed_0','removed_1','countered_0','countered_1','replay_0')
EXTRA={OMEN:('untapped_0','untapped_1','untap_restore_0','floor_0','floor_1','noncreature_0'),KEY:('creature_0','creature_1','enchantment_0','enchantment_1','sorcery_0','sorcery_1','instant_0','instant_1','artifact_creature_0','creature_artifact_0','floor_0','floor_1','stacked_0','activation_0'),ARBITER:('white_0','white_1','blue_0','blue_1','floor_0','floor_1','land_0','land_1','taxed_response_0','taxed_response_1','combined_0'),DANITHA:('non_aura_0','non_aura_1','floor_0','floor_1','unblocked_0','unblocked_1','equip_short_0','combined_0'),FAMILIAR:('legend_0','legend_1','saga_0','saga_1','both_historic_0','both_historic_1','floor_0','floor_1','stacked_0','activation_0'),OATH:('floor_0','floor_1','late_0','late_1','artifact_excluded_0','foe_creature_0','combined_0')}
VARIANTS={c:COMMON+EXTRA[c] for c in SOURCES}
MATRIX_GAPS=['Whole Oracle remains authoritative. Six calibrated control BODY/FULL rows retain their historical drafting annotations; fulfilled holds are superseded only by explicit new generated matrix cases.',
 'Cloud Key input uses its actual unconditional native five-option type dialog; no optional AI preference or unoffered input is a Known. Multiplayer, arbitrary nested priority, copied-provider legacy identity and generalized offturn-Sorcery rejection remain unsupported intents.',
 'Legendary duplicate providers are not illegally stacked. Actual nonlegendary duplicate Cloud Key/Familiar and distinct legal reducers test additive costs and floors; no synthetic static flags or tapped/history/counters are written.',
 'Saga witness remains layoutSaga. Its actual paid pending cast and paid Counterspell isolate historic admission; no claim of tested later Saga chapters. Mandatory effects and all retained resources are independently observed.',
 'Snow and all whole type/keyword/legendary clauses remain pinned. Unsupported direct subtype getters and arbitrary damage-assignment preference remain held; real gameplay observes supported riders.']
GAPS=['Controls-first Native calibration only. Full matrix not yet enrolled: all five Cloud Key type choices, normal/unrelated/opponent fee boundaries, short/colored-floor wallets, removal/stacking/replay remain preserved planned intents.',
 'Cloud Key chooses the actual offered type on resolution. Unoffered AI optional policy is held; no guessed strategy baseline or fabricated type/static flag.',
 'Legendary providers cannot be illegally stacked. Nonlegendary duplicate and distinct-reducer interactions require actual legal entries in a later matrix.',
 'Saga witness remains layoutSaga. Its actual paid pending spell is countered by a paid Counterspell, isolating historic casting cost without inventing chapter suppression or claiming chapter effects.',
 'Multiplayer, arbitrary nested priority, general offturn-Sorcery rejection, unsupported subtype/keyword getters and manual tapped/history/counter injection remain held. Correct printed riders use real combat/entry and supported counters.']
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(r,c):
 pin=profiles()['sources'].get(r.get('name',''))
 if c not in SOURCES or not pin or pin['registry']['csvid']!=c or not exact(pin['oracle'],r) or r['layout']!='normal':raise ValueError('whole pinned qualified reducer required')
 return dict(csvid=c,model={OMEN:'tapped_own_creature_minus2',KEY:'chosen_own_type_minus1',ARBITER:'own_white_and_blue_minus1_each_foe_plus1',DANITHA:'own_Aura_or_Equipment_minus1_with_combat_riders',FAMILIAR:'own_historic_union_minus1_with_Flying',OATH:'own_Planeswalker_minus1_and_ETB_own_creature_counters'}[c],cost=cost_from_oracle(r),oracle_text=r['oracle_text'],keywords=r['keywords'],type_line=r['type_line'],power=r.get('power'),toughness=r.get('toughness'))
def variants(s):return list(VARIANTS[s['csvid']])
def require_variants(s,v):
 if not exact(v,variants(s)):raise ValueError('exact declared qualified reducer variants required')
def spec(d,r):
 pin=profiles()['sources'].get(r.get('name','')) if r else None
 if not pin:raise ValueError('source pin required')
 s=classify(r,pin['registry']['csvid'])
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact version2 qualified reducer recipe required')
 require_variants(s,d.get('variants'));return dict(s,family=FAMILY)
def validate_witnesses(o,rows):
 p=profiles()
 if set(p)!={'sources','witnesses'} or {v['registry']['csvid'] for v in p['sources'].values()}!=set(SOURCES):raise ValueError('complete six-primary profile required')
 for n,v in (p['sources']|p['witnesses']).items():
  if not exact(v,dict(oracle=o.get(n),registry=rows.get(n))) or rows[n]['kind']!='card' or o[n]['layout'] not in ('normal','saga'):raise ValueError('whole source/witness drift '+n)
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

def fee(c,r,actor,provider,*,tapped=False,choice='Artifact'):
 price=cost_from_oracle(r);typ=r['type_line'];own=actor==provider;discount=0
 if c==ARBITER:
  if own:discount=int('W' in r['colors'])+int('U' in r['colors'])
  elif 'Land' not in typ.split(' \u2014 ')[0]:price[0]+=1
 elif own:
  if c==OMEN and tapped and 'Creature' in typ.split(' \u2014 ')[0]:discount=2
  elif c==KEY and choice in typ.split(' \u2014 ')[0].split():discount=1
  elif c==DANITHA and any(x in typ.partition(' \u2014 ')[2].split() for x in ('Aura','Equipment')):discount=1
  elif c==FAMILIAR and ('Artifact' in typ.split(' \u2014 ')[0] or 'Legendary' in typ.split(' \u2014 ')[0] or r['layout']=='saga' or 'Saga' in typ.partition(' \u2014 ')[2].split()):discount=1
  elif c==OATH and 'Planeswalker' in typ.split(' \u2014 ')[0]:discount=1
 price[0]=max(0,price[0]-discount);return price
class Board(PaidBoard):
 def build(self):
  self.damage={};self.oath_entered=False;p,q,c=self.owner,self.foe,self.csvid
  for a in (0,1):
   for i,n in enumerate(('Forest','Island','Mountain','Plains')*2):self.add(f'deck_{a}_{i}',n,a,'library')
  if c==OMEN:self.add('probe','Hill Giant',p,'hand')
  elif c==KEY:self.add('probe','Icy Manipulator',p,'hand')
  elif c==ARBITER:self.add('probe','Cloudblazer',p,'hand');self.add('foe_spell','Lightning Bolt',q,'hand')
  elif c==DANITHA:
   self.add('aura','Pacifism',p,'hand');self.add('equipment','Bonesplitter',p,'hand');self.add('locked','Hill Giant',q,'battlefield');self.add('blocker','Grizzly Bears',q,'battlefield')
  elif c==FAMILIAR:
   self.add('artifact','Icy Manipulator',p,'hand');self.add('legend','Jace Beleren',p,'hand');self.add('saga','History of Benalia',p,'hand');self.add('answer','Counterspell',q,'hand');self.add('ground','Grizzly Bears',q,'battlefield');self.add('reach','Giant Spider',q,'battlefield')
  elif c==OATH:self.add('ally','Grizzly Bears',p,'battlefield');self.add('other','Hill Giant',p,'battlefield');self.add('enemy','Runeclaw Bear',q,'battlefield');self.add('probe','Jace Beleren',p,'hand')
 def state(self):
  self.emit('assert_unused_choices',value=0);universe=sorted({self.rows[o['name']]['csvid'] for o in self.objects.values()})
  for p in (0,1):
   self.emit('assert_life',player=p,value=self.life[p]);self.mana('assert_mana',p,self.pools[p]);self.emit('assert_shuffle_count',player=p,value=0);counts=Counter((self.rows[o['name']]['csvid'],'hand' if o['zone']=='pending' else o['zone']) for o in self.objects.values() if o['player']==p);self.emit('assert_zone',player=p,zone=0,value=sum(o['player']==p and o['zone'] in ('hand','pending') for o in self.objects.values()))
   for cid in universe:
    for z,num in ZONES.items():self.emit('assert_zone_multiplicity',player=p,zone=num,index=cid,value=counts[cid,z])
   for i,r in enumerate(self.library[p]):self.emit('assert_zone_card',player=p,zone=2,index=i,value=self.rows[self.objects[r]['name']]['csvid'])
  for r,o in self.objects.items():
   if o['zone']!='battlefield':continue
   self.observe(r,'in_play',1);self.observe(r,'tapped',int(self.tapped[r]));rec=self.oracle[o['name']]
   if 'Creature' in rec['type_line']:
    self.observe(r,'power',int(rec['power'])+self.counters[r]);self.observe(r,'toughness',int(rec['toughness'])+self.counters[r]);self.observe(r,'damage',self.damage.get(r,0))
    if self.csvid==OATH and self.oath_entered:self.emit('assert_counter',ref=r,prop='plus1',value=self.counters[r])
   if 'Planeswalker' in rec['type_line']:self.emit('assert_counter',ref=r,prop='loyalty',value=int(rec['loyalty']))
 def advance(self,actor):
  for p in (0,1):self.fund(p,ZERO)
  self.emit('advance_scheduled_turn',value=actor);self.current=actor;self.emit('untap_step',player=actor);self.emit('turn',player=actor);self.damage.clear()
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==actor:self.tapped[r]=False
 def start_cast(self,r,budget,*,target=None,target_player=None):
  p=self.objects[r]['player'];self.fund(p,budget)
  if target:self.emit('choose_target',ref=target,player=p)
  if target_player is not None:self.emit('choose_player',player=p,value=target_player)
  self.emit('cast',ref=r,value=1);self.emit('require_card',ref=r,prop='in_hand',value=0);self.pools[p]=list(ZERO);self.move(r,'pending');self.emit('assert_stack',value=1);self.state();self.emit('announce_spell',ref=r)
 def finish_cast(self,r):
  self.settle();rec=self.oracle[self.objects[r]['name']];permanent=any(x in rec['type_line'].split(' \u2014 ')[0] for x in ('Artifact','Creature','Enchantment','Planeswalker'));self.move(r,'battlefield' if permanent else 'graveyard');self.tapped[r]=False
  if permanent:self.emit('bind_permanent_copy',ref=r,player=self.objects[r]['player'],value=self.rows[self.objects[r]['name']]['csvid'])
 def source(self):
  self.start_cast('source',self.cost('source'))
  if self.csvid==KEY:self.emit('choose_dialog',player=self.owner,value=4)
  self.finish_cast('source')
  if self.csvid==OATH:
   self.oath_entered=True
   for r,o in self.objects.items():
    if o['zone']=='battlefield' and o['player']==self.owner and 'Creature' in self.oracle[o['name']]['type_line']:self.counters[r]+=1
  self.state()
 def witness(self,r,*,target=None,target_player=None):
  obj=self.objects[r];budget=fee(self.csvid,self.oracle[obj['name']],obj['player'],self.owner,tapped=self.tapped['source']);self.start_cast(r,budget,target=target,target_player=target_player);self.finish_cast(r)
  if obj['name']=='Cloudblazer':
   self.life[obj['player']]+=2
   for _ in range(2):self.move(self.library[obj['player']][0],'hand')
  if obj['name']=='Lightning Bolt':self.life[target_player]-=3
  self.state()
 def attack(self):
  self.emit('begin_attackers');self.emit('attack',ref='source',value=1);self.tapped['source']=self.csvid!=DANITHA;self.observe('source','tapped',int(self.tapped['source']));self.emit('finish_attackers');self.settle();self.emit('begin_blockers')
 def combat_finish(self):self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat_step',value=0)
 def run(self):
  self.begin();self.source();c,p,q=self.csvid,self.owner,self.foe
  if c==OMEN:
   self.advance(q);self.advance(p);self.attack();self.combat_finish();self.life[q]-=3;self.state();self.witness('probe')
  elif c==KEY:self.witness('probe')
  elif c==ARBITER:self.witness('probe');self.witness('foe_spell',target_player=p)
  elif c==DANITHA:
   self.witness('aura',target='locked');self.witness('equipment');self.advance(q);self.advance(p);self.attack();self.emit('block',ref='blocker',other='source',value=1);self.combat_finish();self.move('blocker','graveyard');self.life[p]+=2;self.state()
  elif c==FAMILIAR:
   self.witness('artifact');self.witness('legend');self.start_cast('saga',fee(c,self.oracle[self.objects['saga']['name']],p,p));self.fund(q,self.cost('answer'));self.emit('cast_response',ref='answer',value=1);self.pools[q]=list(ZERO);self.emit('resolve_response');self.emit('refresh');self.emit('assert_stack',value=0);self.move('saga','graveyard');self.move('answer','graveyard');self.state();self.advance(q);self.advance(p);self.attack();self.emit('block',ref='ground',other='source',value=0);self.emit('block',ref='reach',other='source',value=1);self.combat_finish();self.move('source','graveyard');self.damage['reach']=2;self.state()
  elif c==OATH:self.witness('probe')
class MatrixBoard(Board):
 def build(self):
  super().build();c,m,p,q=self.csvid,self.mode,self.owner,self.foe;self.key_choice='Creature' if c==KEY and m in ('wrong_color','creature','creature_artifact') else {'enchantment':'Enchantment','sorcery':'Sorcery','instant':'Instant'}.get(m,'Artifact')
  default={OMEN:'Hill Giant',KEY:'Icy Manipulator',ARBITER:'Cloudblazer',DANITHA:'Arrest',FAMILIAR:'Icy Manipulator',OATH:'Jace Beleren'}
  name=default[c]
  if m=='unrelated':name={OMEN:'Icy Manipulator',KEY:'Hill Giant',ARBITER:'Hill Giant',DANITHA:'Icy Manipulator',FAMILIAR:'Hill Giant',OATH:'Hill Giant'}[c]
  if m=='floor':name={OMEN:'Grizzly Bears',KEY:'Bonesplitter',ARBITER:'Wall of Denial',DANITHA:'Pacifism',FAMILIAR:'Sol Ring',OATH:'Tibalt, the Fiend-Blooded'}[c]
  if c==KEY:name={'creature':'Hill Giant','wrong_color':'Hill Giant','enchantment':'Seal of Cleansing','sorcery':'Divination','instant':'Inspiration','artifact_creature':'Leaden Myr','creature_artifact':'Leaden Myr'}.get(m,name)
  if c==ARBITER:name={'white':'Disenchant','blue':'Divination','land':'Forest'}.get(m,name)
  if c==DANITHA and m=='non_aura':name='Seal of Cleansing'
  if c==FAMILIAR:name={'wrong_color':'Jace Beleren','legend':'Jace Beleren','saga':'History of Benalia','both_historic':'Memnarch'}.get(m,name)
  if c==OATH and m in ('late','foe_creature'):name='Grizzly Bears'
  if c==OATH and m=='combined':name='Gideon Jura'
  if c==OMEN and m=='noncreature':name='Divination'
  if c==DANITHA and m=='equip_short':name='Bonesplitter'
  self.test_owner=q if m in ('opponent','land','foe_creature') else p;self.add('test',name,self.test_owner,'hand')
  if c==DANITHA:self.test_target='locked'
  elif c==ARBITER and m=='white':self.add('victim','Icy Manipulator',q,'battlefield');self.test_target='victim'
  else:self.test_target=None
  if m in ('removed','replay'):self.add('bounce_source','Boomerang',p,'hand')
  if m in ('countered','taxed_response') or name=='History of Benalia':
   if 'answer' not in self.objects:self.add('answer','Counterspell',q,'hand')
  if m=='replay':self.add('test2','Gideon Jura' if c==OATH else name,p,'hand')
  if m=='stacked':self.add('duplicate',self.name,p,'hand')
  if m=='combined':self.add('secondary','Helm of Awakening' if c==OATH else 'Cloud Key',p,'hand')
  if m=='artifact_excluded':self.add('unaffected_artifact','Icy Manipulator',p,'battlefield')
  self.extra_providers=[]
 def source(self):
  p=self.owner;self.start_cast('source',self.cost('source'))
  if self.mode=='countered':
   self.fund(self.foe,self.cost('answer'));self.emit('cast_response',ref='answer',value=1);self.pools[self.foe]=list(ZERO);self.emit('resolve_response');self.emit('refresh');self.emit('assert_stack',value=0);self.move('source','graveyard');self.move('answer','graveyard');self.state();return
  if self.csvid==KEY:self.emit('choose_dialog',player=p,value=('Creature','Enchantment','Sorcery','Instant','Artifact').index(self.key_choice))
  self.finish_cast('source')
  if self.csvid==OATH:
   self.oath_entered=True
   for r,o in self.objects.items():
    if o['zone']=='battlefield' and o['player']==p and 'Creature' in self.oracle[o['name']]['type_line']:self.counters[r]+=1
  self.state()
 def finish_cast(self,r):
  self.settle();obj=self.objects[r];rec=self.oracle[obj['name']];permanent=any(x in rec['type_line'].split(' \u2014 ')[0] for x in ('Artifact','Creature','Enchantment','Planeswalker'));ordinal=sum(o['zone']=='battlefield' and o['player']==obj['player'] and o['name']==obj['name'] for k,o in self.objects.items() if k!=r);self.move(r,'battlefield' if permanent else 'graveyard');self.tapped[r]=False
  if permanent:self.emit('bind_permanent_copy',ref=r,player=obj['player'],value=self.rows[obj['name']]['csvid'],index=ordinal)
 def price(self,r):
  obj=self.objects[r];rec=self.oracle[obj['name']];base=cost_from_oracle(rec);price=list(base)
  if self.objects['source']['zone']=='battlefield':price[0]+=fee(self.csvid,rec,obj['player'],self.owner,tapped=self.tapped['source'],choice=self.key_choice)[0]-base[0]
  for ref,c,choice in self.extra_providers:
   if self.objects[ref]['zone']!='battlefield':continue
   if c=='helm':price[0]-=1
   else:price[0]+=fee(c,rec,obj['player'],self.owner,choice=choice)[0]-base[0]
  price[0]=max(0,price[0]);return price
 def effects(self,r,*,target=None,target_player=None):
  obj=self.objects[r];name=obj['name'];p=obj['player']
  if name in ('Cloudblazer','Divination','Inspiration'):
   a=p if target_player is None else target_player
   for _ in range(2):self.move(self.library[a][0],'hand')
   if name=='Cloudblazer':self.life[p]+=2
  elif name=='Disenchant':self.move(target,'graveyard')
  elif name=='Boomerang':
   self.move(target,'hand');self.emit('bind_hand_copy',ref=target,player=self.true_owner[target],value=self.rows[self.objects[target]['name']]['csvid'])
 def cast_test(self,r='test',*,counter=False):
  obj=self.objects[r];name=obj['name'];target=self.test_target if name in ('Arrest','Pacifism','Disenchant') else None;tp=obj['player'] if name=='Inspiration' else None;self.start_cast(r,self.price(r),target=target,target_player=tp)
  if counter or name=='History of Benalia':
   self.fund(self.foe,self.price('answer'));self.emit('cast_response',ref='answer',value=1);self.pools[self.foe]=list(ZERO);self.emit('resolve_response');self.emit('refresh');self.emit('assert_stack',value=0);self.move(r,'graveyard');self.move('answer','graveyard')
  else:self.finish_cast(r);self.effects(r,target=target,target_player=tp)
  self.state()
 def reject_test(self,budget):
  self.fund(self.test_owner,budget);self.emit('cast',ref='test',value=0);self.emit('require_card',ref='test',prop='in_hand',value=1);self.emit('assert_stack',value=0);self.state()
 def tap_omen(self):
  self.advance(self.foe);self.advance(self.owner);self.attack();self.combat_finish();self.life[self.foe]-=3;self.state()
 def remove_source(self):
  self.start_cast('bounce_source',self.price('bounce_source'),target='source');self.finish_cast('bounce_source');self.effects('bounce_source',target='source');self.state()
 def secondary(self):
  r='duplicate' if self.mode=='stacked' else 'secondary';name=self.objects[r]['name'];self.start_cast(r,self.price(r))
  choice='Creature' if self.csvid==ARBITER else 'Enchantment' if self.csvid==DANITHA else 'Artifact'
  if name=='Cloud Key':self.emit('choose_dialog',player=self.owner,value=('Creature','Enchantment','Sorcery','Instant','Artifact').index(choice))
  self.finish_cast(r);self.extra_providers.append((r,KEY,choice) if name=='Cloud Key' else (r,FAMILIAR,'Artifact') if self.mode=='stacked' else (r,'helm',''));self.state()
 def run(self):
  self.begin();self.source();m,c,p,q=self.mode,self.csvid,self.owner,self.foe
  if c==OMEN and m not in ('untapped','countered'):self.tap_omen()
  if m=='untap_restore':
   reduced=self.price('test');self.advance(q);self.advance(p);self.reject_test(reduced);self.cast_test();return
  if m in ('opponent','land','foe_creature'):self.advance(q)
  if m=='land':
   self.fund(q,ZERO);self.emit('play_land',ref='test',value=1);self.move('test','battlefield');self.emit('bind_permanent_copy',ref='test',player=q,value=self.rows['Forest']['csvid']);self.state();return
  if m=='short':
   budget=self.price('test');color=0 if budget[0]>0 else next(i for i in range(1,6) if budget[i]);budget[color]-=1;self.reject_test(budget);return
  if m=='wrong_color':
   budget=self.price('test');color=next(i for i in range(1,6) if budget[i]);budget[color]-=1;budget[0]+=1;self.reject_test(budget);return
  if m=='removed':
   reduced=self.price('test');self.remove_source();self.reject_test(reduced);self.cast_test();return
  if m in ('stacked','combined'):self.secondary()
  if m=='unblocked':
   self.advance(q);self.advance(p);self.attack();self.combat_finish();self.life[q]-=2;self.life[p]+=2;self.state();return
  if m=='artifact_excluded':self.emit('assert_counter',ref='unaffected_artifact',prop='plus1',value=0)
  self.cast_test(counter=m=='taxed_response')
  if m=='replay':
   self.remove_source();self.source()
   if c==OMEN:self.tap_omen()
   self.cast_test('test2')
  elif m=='activation':
   self.fund(p,[1,0,0,0,0,0]);self.emit('choose_target',ref='source',player=p);self.emit('activate',ref='test',value=1);self.pools[p]=list(ZERO);self.tapped['test']=True;self.settle();self.tapped['source']=True;self.state()
  elif m=='equip_short':
   self.fund(p,ZERO);self.emit('activate',ref='test',value=0);self.emit('assert_stack',value=0);self.state()
def trial(c,n,v,rows,o):
 mode,p=v.rsplit('_',1);b=(Board if mode=='paid' else MatrixBoard)(c,n,mode,int(p),rows,o);b.run();return b
def expand(n,c,d,s,chosen,rows,o):
 require_variants(s,chosen);validate_witnesses(o,rows);names={r['csvid']:n for n,r in rows.items()};zones={i:z for z,i in ZONES.items()};out=[]
 for v in chosen:
  b=trial(c,n,v,rows,o);out.append(dict(name=f'{PREFIX}_{c}_{v}',card=n,fixture='empty_main',seed=SEED,setup=[setup_record(r,zones,names) for r in b.setup],steps=[(dict(op=r[0],value=r[5]) if r[0]=='end_combat_step' else action(r,zones)) for r in b.steps],_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=list(GAPS if v=='paid_0' else MATRIX_GAPS))))
 return out
