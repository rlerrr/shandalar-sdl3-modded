"""Whole pinned Cycling compositions through actual RulesEngine hand actions."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import json
from death_counter_trigger_recipes import exact
from buyback_remaining_compositions_recipes import Board as PaidBoard
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from activated_graveyard_retrieval_recipes import setup_record,action
from recipes import cost_from_oracle
FAMILY='advanced_cycling_compositions';PREFIX='AdvancedCyclingCompositionsRecipe';SEED=9032
PROFILE=Path(__file__).with_name('data')/'advanced_cycling_compositions_wave9_profiles.json'
DIRGE,TUSKER,SILENCE,MONITOR,HOMING,WRAITH,SARC,HOLLOW=6115,6196,10044,17023,8944,9033,17074,17150
SLIDE,BOON,RIFT=6053,6186,6199
INITIAL=(DIRGE,TUSKER,SILENCE,MONITOR,HOMING,WRAITH,SARC,HOLLOW)
ADDITIONAL=(SLIDE,BOON,RIFT)
SOURCES=INITIAL+ADDITIONAL
VARIANTS={c:('paid_0',) for c in SOURCES}
FEES={DIRGE:'{1}{B}',TUSKER:'{2}{G}',SILENCE:'{5}{G}{W}{U}',MONITOR:'{3}{G}',HOMING:'{3}',HOLLOW:'{2}'}
GAPS=['Controls-first eight-card calibration. Complete actor/short-fee/filter/cleanup/normal-versus-cycle matrix remains planned; no capture claimed.',
 'Additional independently distinct global Cycling watchers6053/6186/6199 require three actual expansion controls before their complements or enrollment; they are not aliases or numeric followers.',
 'Native Cycling rewards can be synchronous or combined with the draw. Separate triggered-parent response/target-lock pauses and unoffered AI optional branches remain held; no fabricated stack/history/flags.',
 'Tusker and Monitor retain correct search-before-draw Oracle. Current controls deliberately use homogeneous lands so post-shuffle identity is deterministic; they do not establish trigger ordering. Original heterogeneous ordering intents remain held until a legal existing selector contract is qualified.',
 'Sarcophagus uses ordinary live-provider activation for its actual grave-card menu/payment. The Flashback-specific cast_graveyard API is not a general Cycling permission oracle; inner cast response priority is unobserved.',
 'Street Wraith final-life/game-exit tails and unoffered AI preferences are held, never prospective Known failures. Existing fixture availability grants only its real mapped challenge14.']
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(r,c):
 pin=profiles()['sources'].get(r.get('name',''))
 if c not in SOURCES or not pin or pin['registry']['csvid']!=c or not exact(pin['oracle'],r) or r.get('layout')!='normal':raise ValueError('whole pinned normal Cycling composition required')
 return dict(csvid=c,cost=cost_from_oracle(r),cycling_cost=FEES.get(c),cycling_payment=cost_from_oracle(dict(mana_cost=FEES[c])) if c in FEES else None,life_fee=2 if c==WRAITH else 0,oracle_text=r['oracle_text'],keywords=r['keywords'],power=r.get('power'),toughness=r.get('toughness'))
def variants(s):return list(VARIANTS[s['csvid']])
def require_variants(s,v):
 if not exact(v,variants(s)):raise ValueError('exact declared whole Cycling variants required')
def spec(d,r):
 pin=profiles()['sources'].get(r.get('name','')) if r else None
 if not pin:raise ValueError('pinned Cycling source required')
 s=classify(r,pin['registry']['csvid'])
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact version2 Cycling recipe required')
 require_variants(s,d.get('variants'));return dict(s,family=FAMILY)
def validate_witnesses(o,rows):
 p=profiles()
 if set(p)!={'sources','witnesses'} or {v['registry']['csvid'] for v in p['sources'].values()}!=set(SOURCES):raise ValueError('complete eight-source Cycling profile required')
 for n,v in (p['sources']|p['witnesses']).items():
  if not exact(v,dict(oracle=o.get(n),registry=rows.get(n))) or rows[n]['kind']!='card' or o[n]['layout']!='normal':raise ValueError('whole source/witness drift '+n)
  if n in p['sources']:classify(o[n],rows[n]['csvid'])
def own_homes(root=None):
 root=Path(root) if root is not None else Path(__file__).with_name('data')/'cases/cards';out={}
 for c in SOURCES:
  found=list((root/f'{c//100:03d}').glob(f'{c:05d}-*.json'))
  if len(found)!=1:raise ValueError('exact own declared home required '+str(c))
  row=json.loads(found[0].read_bytes())
  if row.get('csvid')!=c or len(row.get('recipes',[]))!=1 or row['recipes'][0].get('family')!=FAMILY:raise ValueError('own home declaration drift')
  out[c]=row
 return out

class Board(PaidBoard):
 def build(self):
  self.ordered=[True,True];c,p,q=self.csvid,self.owner,self.foe
  for a in (0,1):
   names=('Mountain','Mountain') if a==p and c==TUSKER else ('Desert','Desert') if a==p and c==MONITOR else ('Plated Sliver','Winged Sliver','Forest') if a==p and c==HOMING else ('Forest','Island','Mountain')
   for i,n in enumerate(names):self.add(f'deck_{a}_{i}',n,a,'library')
  if c in INITIAL and c!=SARC:self.add('source2',self.name,p,'hand')
  if c==HOLLOW:self.add('source3',self.name,p,'hand')
  if c in (DIRGE,WRAITH):
   self.add('attacker','Grizzly Bears',p,'battlefield');self.add('blocker','Grizzly Bears',q,'battlefield')
   if c==WRAITH:self.add('swamp','Swamp',q,'battlefield')
  if c==SILENCE:
   for i in range(3):self.add('attacker'+str(i),'Grizzly Bears',q,'battlefield')
  if c==SARC or c in ADDITIONAL:self.add('cycler','Desert Cerodon',p,'hand')
  if c in (SLIDE,BOON):self.add('watched','Grizzly Bears',p,'battlefield')
 def state(self):
  self.emit('assert_unused_choices',value=0);universe=sorted({self.rows[o['name']]['csvid'] for o in self.objects.values()})
  for p in (0,1):
   self.emit('assert_life',player=p,value=self.life[p]);self.mana('assert_mana',p,self.pools[p]);self.emit('assert_shuffle_count',player=p,value=self.shuffles[p]);counts=Counter((self.rows[o['name']]['csvid'],'hand' if o['zone']=='pending' else o['zone']) for o in self.objects.values() if o['player']==p)
   self.emit('assert_zone',player=p,zone=0,value=sum(o['player']==p and o['zone'] in ('hand','pending') for o in self.objects.values()))
   for cid in universe:
    for z,num in ZONES.items():self.emit('assert_zone_multiplicity',player=p,zone=num,index=cid,value=counts[cid,z])
   if self.ordered[p]:
    for i,r in enumerate(self.library[p]):self.emit('assert_zone_card',player=p,zone=2,index=i,value=self.rows[self.objects[r]['name']]['csvid'])
  for r,o in self.objects.items():
   if o['zone']!='battlefield':continue
   self.observe(r,'in_play',1);self.observe(r,'tapped',int(self.tapped[r]));rec=self.oracle[o['name']]
   if 'Creature' in rec['type_line']:
    self.observe(r,'power',int(rec['power'])+self.counters[r]);self.observe(r,'toughness',int(rec['toughness'])+self.counters[r]);self.observe(r,'damage',0)
   if self.csvid==BOON and r=='watched':self.emit('assert_counter',ref=r,prop='plus1',value=self.counters[r])
 def age_to(self,actor):
  for p in (0,1):self.fund(p,ZERO)
  self.emit('advance_scheduled_turn',value=actor);self.current=actor;self.emit('untap_step',player=actor);self.emit('turn',player=actor)
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==actor:self.tapped[r]=False
 def bind(self,r):
  obj=self.objects[r];ordinal=sum(o['name']==obj['name'] and o['player']==obj['player'] and o['zone']=='battlefield' for k,o in self.objects.items() if k!=r)
  self.emit('bind_permanent_copy',ref=r,player=obj['player'],value=self.rows[obj['name']]['csvid'],index=ordinal)
 def cast_paid(self,r,*,fee=None,target=None):
  p=self.objects[r]['player'];fee=list(self.cost(r) if fee is None else fee);self.fund(p,fee)
  if target:self.emit('choose_target',ref=target,player=p)
  self.emit('cast',ref=r,value=1);self.emit('require_card',ref=r,prop='in_hand',value=0);self.pools[p]=list(ZERO);self.move(r,'pending');self.emit('assert_stack',value=1);self.state();self.settle()
  permanent=any(t in self.oracle[self.objects[r]['name']]['type_line'] for t in ('Creature','Artifact','Enchantment','Planeswalker'));self.move(r,'battlefield' if permanent else 'graveyard')
  if permanent:self.tapped[r]=False;self.bind(r)
 def cycle_start(self,r,fee,*,life=0,before_activate=None,after_activate=None,observe_pending=True):
  p=self.objects[r]['player'];self.fund(p,fee);self.emit('require_can_activate_hand',ref=r,value=1);self.emit('choose_dialog',player=p,value=1)
  if before_activate:before_activate()
  self.emit('activate_hand',ref=r,value=1);self.pools[p]=list(ZERO);self.life[p]-=life;self.move(r,'graveyard');self.emit('assert_stack',value=1)
  if after_activate:after_activate()
  if observe_pending:self.state()
 def finish_cycle(self,*,draw=True):
  self.settle()
  if draw:self.move(self.library[self.owner][0],'hand')
 def attack(self,r,*,blocked=False):
  p,q=self.owner,self.foe;self.emit('begin_attackers');self.emit('attack',ref=r,value=1);self.tapped[r]=True;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('block',ref='blocker',other=r,value=int(blocked));self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat_step',value=0)
  if not blocked:self.life[q]-=int(self.oracle[self.objects[r]['name']]['power'])
 def run(self):
  self.begin();c,p,q=self.csvid,self.owner,self.foe
  if c==DIRGE:
   self.age_to(q);self.age_to(p);self.cast_paid('source');self.attack('attacker');self.state();self.age_to(q);self.age_to(p)
   self.cycle_start('source2',classify(self.oracle[self.name],c)['cycling_payment']);self.emit('choose_target',ref='attacker',player=p);self.finish_cycle();self.attack('attacker');self.state()
  elif c==TUSKER:
   self.cast_paid('source');self.state();self.cycle_start('source2',[2,0,0,1,0,0]);self.emit('choose_dialog',player=p,value=0);self.emit('choose_zone_card',player=p,value=self.rows['Mountain']['csvid']);self.finish_cycle();self.move(self.library[p][0],'hand');self.shuffles[p]+=1;self.state()
  elif c==MONITOR:
   self.cast_paid('source');self.state();self.cycle_start('source2',[3,0,0,1,0,0]);self.emit('choose_dialog',player=p,value=0);self.emit('choose_dialog',player=p,value=0);self.emit('choose_zone_card',player=p,value=self.rows['Desert']['csvid']);self.settle();land=self.library[p][0];self.move(land,'battlefield');self.tapped[land]=False;self.bind(land);self.move(self.library[p][0],'hand');self.shuffles[p]+=1;self.state()
  elif c==SILENCE:
   self.age_to(q);self.emit('begin_attackers')
   for i in range(3):self.emit('attack',ref='attacker'+str(i),value=1);self.tapped['attacker'+str(i)]=True
   self.emit('finish_attackers');self.settle();self.cast_paid('source',target='attacker0');self.move('attacker0','exile');self.state();self.cycle_start('source2',[5,0,1,1,0,1]);self.emit('choose_target',ref='attacker1',player=p);self.emit('choose_target',ref='attacker2',player=p);self.finish_cycle();self.move('attacker1','exile');self.move('attacker2','exile');self.state();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat_step',value=0);self.state()
  elif c==HOMING:
   self.cast_paid('source');self.state();self.cycle_start('source2',[3,0,0,0,0,0]);self.emit('choose_zone_card',player=p,value=self.rows['Plated Sliver']['csvid']);self.finish_cycle(draw=False);self.move('deck_0_0','hand');self.emit('bind_hand_copy',ref='deck_0_0',player=p,value=self.rows['Plated Sliver']['csvid'],index=0);self.shuffles[p]+=1;self.ordered[p]=False;self.state()
   self.cycle_start('deck_0_0',[3,0,0,0,0,0]);self.emit('choose_zone_card',player=p,value=self.rows['Winged Sliver']['csvid']);self.finish_cycle(draw=False);self.move('deck_0_1','hand');self.shuffles[p]+=1;self.ordered[p]=True;self.state()
  elif c==WRAITH:
   self.cast_paid('source');self.state();self.cycle_start('source2',ZERO,life=2);self.finish_cycle();self.state();self.age_to(q);self.age_to(p);self.attack('source');self.state()
  elif c==SARC:
   self.cast_paid('source');self.state();self.cycle_start('cycler',[0,0,0,0,1,0]);self.finish_cycle();self.state();self.fund(p,self.cost('cycler'));self.emit('require_can_activate',ref='source',value=1);self.emit('choose_zone_card',player=p,value=self.rows['Desert Cerodon']['csvid']);self.emit('activate',ref='source',value=1);self.pools[p]=list(ZERO);self.settle();self.move('cycler','battlefield');self.tapped['cycler']=False;self.bind('cycler');self.state();self.emit('destroy',ref='cycler');self.settle();self.move('cycler','exile');self.state()
  elif c in ADDITIONAL:
   self.cast_paid('source');self.state()
   def choices():
    if c in (SLIDE,RIFT):self.emit('choose_dialog',player=p,value=0)
    if c in (SLIDE,BOON):self.emit('choose_target',ref='watched',player=p)
    else:self.emit('choose_player',player=p,value=q)
   def effect():
    if c==SLIDE:self.move('watched','exile')
    elif c==BOON:self.counters['watched']+=1
   self.cycle_start('cycler',[int(c==RIFT),0,0,0,1,0],before_activate=choices,after_activate=effect,observe_pending=c!=RIFT);self.finish_cycle()
   if c==RIFT:self.life[q]-=2
   self.state()
   if c==SLIDE:
    self.age_to(q);self.move('watched','battlefield');self.tapped['watched']=False;self.bind('watched');self.state()
  elif c==HOLLOW:
   self.cast_paid('source');self.state();self.cycle_start('source2',[2,0,0,0,0,0]);self.finish_cycle();self.state();self.cast_paid('source3',fee=[3,0,0,0,0,0]);self.state()
def trial(c,n,v,rows,o):
 mode,p=v.rsplit('_',1);b=Board(c,n,mode,int(p),rows,o);b.run();return b
def expand(n,c,d,s,chosen,rows,o):
 require_variants(s,chosen);validate_witnesses(o,rows);names={r['csvid']:n for n,r in rows.items()};zones={i:z for z,i in ZONES.items()};out=[]
 for v in chosen:
  b=trial(c,n,v,rows,o);out.append(dict(name=f'{PREFIX}_{c}_{v}',card=n,fixture='empty_main',seed=SEED,setup=[setup_record(r,zones,names) for r in b.setup],steps=[dict(op=r[0],value=r[5]) if r[0]=='end_combat_step' else action(r,zones) for r in b.steps],_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=list(GAPS))))
 return out

# The captured eleven controls above stay byte-for-byte on their original path.
# Matrix expectations below are derived independently from complete Oracle.
DIRECT=(DIRGE,TUSKER,SILENCE,MONITOR,HOMING,WRAITH,HOLLOW)
FULLMODES={c:['normal_1','cast_short_0','counter_0'] for c in SOURCES}
for c in DIRECT:
 FULLMODES[c]+=['cycle_1','cancel_0','repeat_0','offturn_0','plain_discard_0','reducer_0']
 if c!=WRAITH:FULLMODES[c]+=['short_0','short_1']
 if c in (DIRGE,TUSKER,SILENCE,MONITOR):FULLMODES[c]+=['wrong_color_0','wrong_color_1']
FULLMODES[DIRGE]+=['decline_0','no_target_0','fear_black_0','fear_artifact_0','expiry_0']
FULLMODES[TUSKER]+=['decline_0','basic_filter_0','fail_find_0']
FULLMODES[MONITOR]+=['decline_0','basic_0','land_filter_0','fail_find_0']
FULLMODES[SILENCE]+=['zero_0','one_0','stop_one_0','nonattacker_0']
FULLMODES[HOMING]+=['grant_0','grant_1','grant_foe_0','provider_removed_0','sliver_filter_0']
FULLMODES[WRAITH]+=['no_swamp_0','nonbasic_swamp_0','tax_0','tax_short_0','insufficient_life_0']
FULLMODES[HOLLOW]+=['discard_history_0','foe_discard_0','two_history_0','three_history_0','history_reset_0']
FULLMODES[SARC]+=['grave_1','plain_discard_0','death_0','mill_0','spell_resolve_0','foreign_card_0','noncycling_0','provider_removed_0','wrong_fee_0']
for c in ADDITIONAL:FULLMODES[c]+=['cycle_1','foreign_cycle_0','decline_0','plain_discard_0','provider_removed_0','repeat_0']
FULLMODES[SLIDE]+=['foe_target_0','source_lost_0']
FULLMODES[BOON]+=['foe_target_0','multiple_0']
FULLMODES[RIFT]+=['own_player_0','creature_0','multiple_0','no_fee_0']
VARIANTS={c:('paid_0',*FULLMODES[c]) for c in SOURCES}
FULLGAPS=['Correct complete Oracle is retained. Actual casts, physical fees/zones, typed targets/searches, real Cycling and source-specific reward/replacement/history paths are exercised; no synthetic counters, effects, ability grants or turn history.',
 'Separate targetted cycling-trigger/parent response pauses and exact trigger-stack ordering remain original unsupported intents. Homogeneous land controls and deterministic remainder multisets do not establish shuffle randomness distribution or a separately observable search-before-draw trigger pause.',
 'Optional AI choices are never inferred as policy rules. Actual unconditional hand-menu/dialog inputs are scripted; automatic native library selection uses a unique eligible card and no unoffered zone intent. Human-only declines/basic-versus-Desert choices remain explicit.',
 'Sarcophagus inner grave-cast response priority and Street Wraith game-ending last-life continuation are held. No unsupported raw can_cast or aggregate hand-proxy query is used as an affordability oracle.',
 'Foreign Sliver grant admission is checked only with one actual foreign Sliver hand source, a live RulesEngine proxy and funded3; an isolated no-provider negative removes the actual provider rather than mistaking another hand ability for per-card legality.']

class MatrixBoard(Board):
 def build(self):
  c,m,p,q=self.csvid,self.mode,self.owner,self.foe;self.ordered=[True,True];self.unbound=set();self.delta={};self.current=p
  for a in (0,1):
   names=('Forest','Forest','Forest')
   if a==p and c==TUSKER:names=('Taiga','Mountain','Taiga') if m=='basic_filter' else ('Taiga','Taiga') if m=='fail_find' else ('Mountain','Mountain','Mountain')
   if a==p and c==MONITOR:names=('Desert','Desert','Desert') if m!='basic' else ('Forest','Forest','Forest')
   if a==p and c==MONITOR and m=='land_filter':names=('Taiga','Desert','Taiga')
   if a==p and c==MONITOR and m=='fail_find':names=('Taiga','Taiga')
   if a==p and c==HOMING:names=('Plated Sliver','Forest','Forest')
   if a==p and c==HOMING and m.startswith('grant'):names=('Winged Sliver','Forest','Forest')
   if a==q and c==HOMING and m=='grant_foe':names=('Winged Sliver','Forest','Forest')
   if a==p and m=='repeat' and c==TUSKER:names=('Mountain',)*4
   if a==p and m=='repeat' and c==MONITOR:names=('Desert',)*4
   if a==p and m=='repeat' and c==HOMING:names=('Plated Sliver','Plated Sliver','Forest','Forest')
   if a==p and c==SARC and m=='mill':names=('Desert Cerodon','Desert Cerodon','Forest')
   for i,n in enumerate(names):self.add(f'deck_{a}_{i}',n,a,'library')
  if m=='counter':self.add('answer','Counterspell',q,'hand')
  if m=='repeat':self.add('repeat',self.name if c in DIRECT else 'Desert Cerodon',p,'hand')
  if m=='reducer':self.add('reducer','Fluctuator',p,'hand')
  if m in ('tax','tax_short'):self.add('tax','Suppression Field',p,'hand')
  if c==DIRGE:
   if m!='no_target':self.add('watched','Grizzly Bears',p,'battlefield')
   if m.startswith('fear') or m=='expiry':self.add('blocker','Scathe Zombies' if m=='fear_black' else 'Ornithopter' if m=='fear_artifact' else 'Grizzly Bears',q,'battlefield')
  if c==SILENCE:
   count=0 if m in ('zero','nonattacker') else 1 if m=='one' else 2
   for i in range(count):self.add('victim'+str(i),'Grizzly Bears',q,'battlefield')
   self.add('bystander','Hill Giant',q,'battlefield')
  if c==HOMING and (m.startswith('grant') or m=='provider_removed'):
   self.add('granted','Plated Sliver',q if m=='grant_foe' else p,'hand')
   if m=='provider_removed':self.add('remove','Murder',p,'hand')
  if c==WRAITH and m in ('no_swamp','nonbasic_swamp'):
   self.add('blocker','Grizzly Bears',q,'battlefield')
   if m=='nonbasic_swamp':self.add('swamp','Badlands',q,'battlefield')
  if c==WRAITH and m=='insufficient_life':
   for i in range(6):self.add('bolt'+str(i),'Lightning Bolt',p,'hand')
   self.add('dart','Lava Dart',p,'hand')
  if c in ADDITIONAL or c==SARC:
   self.add('cycler','Desert Cerodon',q if m in ('foreign_cycle','foreign_card') else p,'graveyard' if c==SARC and m in ('grave','wrong_fee','noncycling') else 'hand')
   if c==SARC and m=='noncycling':self.objects['cycler']['name']='Grizzly Bears';self.setup[-1]=('cycler',p,ZONES['graveyard'],self.rows['Grizzly Bears']['csvid'],0)
  if c in (SLIDE,BOON):self.add('watched','Grizzly Bears',q if m=='foe_target' else p,'battlefield')
  if c==RIFT and m=='creature':self.add('watched','Armored Cancrix',q,'battlefield')
  if c in (BOON,RIFT) and m=='multiple':self.add('source2',self.name,p,'hand')
  if m in ('provider_removed','source_lost') and c!=HOMING:self.add('remove','Disenchant',p,'hand')
  if m in ('plain_discard','discard_history','foe_discard','two_history','three_history','history_reset'):
   seat=q if m=='foe_discard' else p;self.add('outlet','Tireless Tribe',seat,'hand')
   if c not in ADDITIONAL and c!=SARC:
    if c==HOLLOW:
     for i in range(3 if m=='three_history' else 2 if m=='two_history' else 1):self.add('fodder'+str(i),'Forest',seat,'hand')
    elif m=='plain_discard':pass
  if c==SARC and m=='mill':self.add('mill_spell','Thought Scour',p,'hand')
  if c==SARC and m=='spell_resolve':self.add('cycle_spell','Expunge',p,'hand');self.add('victim','Grizzly Bears',q,'battlefield')
 def age_to(self,actor):
  super().age_to(actor);self.delta.clear();self.damage.clear()
 def state(self):
  self.emit('assert_unused_choices',value=0);universe=sorted({self.rows[o['name']]['csvid'] for o in self.objects.values()})
  for p in (0,1):
   self.emit('assert_life',player=p,value=self.life[p]);self.mana('assert_mana',p,self.pools[p]);self.emit('assert_shuffle_count',player=p,value=self.shuffles[p]);counts=Counter((self.rows[o['name']]['csvid'],'hand' if o['zone']=='pending' else o['zone']) for o in self.objects.values() if o['player']==p)
   for cid in universe:
    for z,num in ZONES.items():self.emit('assert_zone_multiplicity',player=p,zone=num,index=cid,value=counts[cid,z])
   if self.ordered[p]:
    for i,r in enumerate(self.library[p]):self.emit('assert_zone_card',player=p,zone=2,index=i,value=self.rows[self.objects[r]['name']]['csvid'])
  for r,o in self.objects.items():
   if o['zone']!='battlefield' or r in self.unbound:continue
   self.observe(r,'in_play',1);self.observe(r,'tapped',int(self.tapped[r]));rec=self.oracle[o['name']]
   if 'Creature' in rec['type_line']:
    dp,dt=self.delta.get(r,(0,0));self.observe(r,'power',int(rec['power'])+self.counters[r]+dp);self.observe(r,'toughness',int(rec['toughness'])+self.counters[r]+dt);self.observe(r,'damage',self.damage.get(r,0))
    if self.csvid==BOON and r=='watched':self.emit('assert_counter',ref=r,prop='plus1',value=self.counters[r])
 def spell(self,r,*,target=None,player_target=None,destination=None,damage=0):
  seat=self.objects[r]['player'];self.fund(seat,self.cost(r))
  if target:self.emit('choose_target',ref=target,player=seat)
  if player_target is not None:self.emit('choose_player',player=seat,value=player_target)
  self.emit('cast',ref=r,value=1);self.emit('require_card',ref=r,prop='in_hand',value=0);self.pools[seat]=list(ZERO);self.move(r,'pending');self.settle();permanent=any(t in self.oracle[self.objects[r]['name']]['type_line'] for t in ('Creature','Artifact','Enchantment','Planeswalker'));self.move(r,destination or ('battlefield' if permanent else 'graveyard'))
  if permanent:self.bind(r)
  if damage:self.life[player_target]-=damage
 def cycle_fee(self,c=None):
  c=self.csvid if c is None else c
  return list(ZERO) if c==WRAITH else cost_from_oracle(dict(mana_cost=FEES[c])) if c in FEES else [0,0,0,0,1,0]
 def cycle(self,r='source',*,reward=True):
  c,m,p,q=self.csvid,self.mode,self.owner,self.foe;actor=self.objects[r]['player'];fee=self.cycle_fee();watcher=c in ADDITIONAL and self.objects['source']['zone']=='battlefield';times=2 if watcher and m=='multiple' else 1
  if m=='reducer':fee[0]=max(0,fee[0]-2)
  if m=='tax':fee[0]+=2
  if watcher and c==RIFT and m!='no_fee':
   if actor==p:fee[0]+=times
   else:self.fund(p,[times,0,0,0,0,0])
  self.fund(actor,fee);self.emit('require_can_activate_hand',ref=r,value=1);self.emit('choose_dialog',player=actor,value=0 if m=='cancel' else 1)
  if m=='cancel':self.emit('activate_hand',ref=r,value=0);self.emit('assert_stack',value=0);self.state();return
  if watcher:
   for _ in range(times):
    if c in (SLIDE,RIFT) and m!='no_fee':self.emit('choose_dialog',player=p,value=int(m=='decline'))
    if m=='decline':
     if c==BOON:self.emit('choose_cancel_target',player=p)
    elif c in (SLIDE,BOON):self.emit('choose_target',ref='watched',player=p)
    elif m!='no_fee':
     if m=='creature':self.emit('choose_target',ref='watched',player=p)
     else:self.emit('choose_player',player=p,value=p if m=='own_player' else q)
  self.emit('activate_hand',ref=r,value=1);self.move(r,'graveyard');self.pools[actor]=list(ZERO)
  if c==WRAITH:self.life[actor]-=2
  if watcher and c==RIFT and m=='decline':self.pools[actor][0]=fee[0]
  if watcher and c==RIFT and actor!=p and m!='decline':self.pools[p]=list(ZERO)
  if watcher and c==SLIDE and m!='decline':self.move('watched','exile')
  if watcher and c==BOON and m!='decline':self.counters['watched']+=times
  self.emit('assert_stack',value=1)
  if not(watcher and c==RIFT):self.state()
  search=None
  if reward and c==DIRGE and m!='no_target':self.emit('choose_cancel_target' if m=='decline' else 'choose_target',player=actor,**({} if m=='decline' else dict(ref='watched')))
  if reward and c==TUSKER:
   if actor==0:self.emit('choose_dialog',player=actor,value=int(m=='decline'))
   if m!='decline':search='Mountain'
  if reward and c==MONITOR:
   self.emit('choose_dialog',player=actor,value=int(m=='decline'))
   if m!='decline':
    if actor==0:self.emit('choose_dialog',player=actor,value=int(m=='basic'))
    search='Forest' if m=='basic' else 'Desert'
  if reward and c==HOMING:search='Winged Sliver' if m.startswith('grant') else 'Plated Sliver'
  if search and (actor==0 or (actor==1 and (c,m) in ((TUSKER,'cycle'),(MONITOR,'cycle'),(HOMING,'cycle'),(HOMING,'grant'),(HOMING,'grant_foe')))):
   self.emit('choose_optional_zone' if m=='fail_find' else 'choose_zone_card',player=actor,value=self.rows['Taiga' if m=='fail_find' else search]['csvid'])
  if reward and c==SILENCE:
   victims=[ref for ref in self.objects if ref.startswith('victim') and self.objects[ref]['zone']=='battlefield']
   if m in ('zero','nonattacker'):victims=[]
   if m=='stop_one':victims=victims[:1]
   for victim in victims:self.emit('choose_target',ref=victim,player=actor)
   if m in ('zero','stop_one') and any(ref.startswith('victim') for ref in self.objects):self.emit('choose_cancel_target',player=actor)
  self.settle()
  if reward and c==SILENCE:
   for victim in victims:self.move(victim,'exile')
  if search and m!='fail_find':
   found=next(ref for ref in self.library[actor] if self.objects[ref]['name']==search);self.move(found,'battlefield' if c==MONITOR else 'hand')
   if c==MONITOR:self.bind(found)
  if search:self.shuffles[actor]+=1;self.ordered[actor]=len({self.objects[r]['name'] for r in self.library[actor]})<=1
  if c!=HOMING:self.move(self.library[actor][0],'hand')
  if watcher and c==RIFT and m not in ('decline','no_fee'):
   if m=='creature':self.damage['watched']=2*times
   else:self.life[p if m=='own_player' else q]-=2*times
  self.state()
 def discard(self,r):
  p=self.objects[r]['player'];self.fund(p,ZERO);self.emit('require_can_activate',ref='outlet',value=1)
  if p==0:self.emit('choose_zone_card',player=p,value=self.rows[self.objects[r]['name']]['csvid'])
  self.emit('activate',ref='outlet',value=1);self.move(r,'exile' if self.csvid==SARC and self.objects['source']['zone']=='battlefield' and 'Cycling' in self.oracle[self.objects[r]['name']].get('keywords',[]) else 'graveyard');self.settle();a,b=self.delta.get('outlet',(0,0));self.delta['outlet']=(a,b+4);self.state()
 def remove_provider(self):
  self.spell('remove',target='source');self.move('source','graveyard');self.state()
 def return_slide(self):
  self.age_to(1-self.current);self.move('watched','battlefield');self.tapped['watched']=False
  if self.objects['watched']['player']==self.owner:self.bind('watched')
  else:self.unbound.add('watched')
  self.state()
 def set_attackers(self):
  if self.current!=self.foe:self.age_to(self.foe)
  self.emit('begin_attackers')
  for r in self.objects:
   if r.startswith('victim'):self.emit('attack',ref=r,value=1);self.tapped[r]=True
  self.emit('finish_attackers');self.settle()
 def normal(self):
  c,m,p=self.csvid,self.mode,self.owner
  if c==SILENCE:self.set_attackers()
  fee=self.cost('source')
  if m=='cast_short':
   fee=list(fee);i=next(i for i,n in enumerate(fee) if n);fee[i]-=1;self.fund(p,fee);self.emit('cast',ref='source',value=0);self.observe('source','in_hand',1);self.emit('assert_stack',value=0);self.state();return
  if m=='counter':
   self.fund(p,fee)
   if c==SILENCE:self.emit('choose_target',ref='victim0',player=p)
   self.emit('cast',ref='source',value=1);self.emit('require_card',ref='source',prop='in_hand',value=0);self.pools[p]=list(ZERO);self.move('source','pending');self.emit('announce_spell',ref='source');self.fund(self.foe,[0,0,2,0,0,0]);self.emit('cast_response',ref='answer',value=1);self.pools[self.foe]=list(ZERO);self.emit('resolve_response');self.emit('refresh');self.move('source','graveyard');self.move('answer','graveyard');self.state();return
  self.cast_paid('source',target='victim0' if c==SILENCE else None)
  if c==SILENCE:self.move('victim0','exile')
  self.state()
 def combat(self,ref,blocked):
  self.emit('begin_attackers');self.emit('attack',ref=ref,value=1);self.tapped[ref]=True;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('block',ref='blocker',other=ref,value=int(blocked));self.emit('advance_combat')
  self.emit('combat_damage');self.settle();self.emit('end_combat_step',value=0)
  if not blocked:self.life[self.foe]-=int(self.oracle[self.objects[ref]['name']]['power'])
  else:
   power=int(self.oracle[self.objects[ref]['name']]['power']);other=int(self.oracle[self.objects['blocker']['name']]['power'])
   if power>=int(self.oracle[self.objects['blocker']['name']]['toughness']):self.move('blocker','graveyard')
   else:self.damage['blocker']=power
   if other>=int(self.oracle[self.objects[ref]['name']]['toughness']):self.move(ref,'graveyard')
   else:self.damage[ref]=other
  self.state()
 def run(self):
  self.begin();c,m,p,q=self.csvid,self.mode,self.owner,self.foe
  if m in ('normal','cast_short','counter'):self.normal();return
  if m in ('short','wrong_color','tax_short'):
   if m=='tax_short':self.cast_paid('tax');fee=[1,0,0,0,0,0]
   else:
    fee=self.cycle_fee();i=next(i for i,n in enumerate(fee) if n and (i>0 if m=='wrong_color' else True));fee[i]-=1
    if m=='wrong_color':fee[0]+=1
   self.fund(p,fee);self.emit('can_activate_hand',ref='source',value=0);self.emit('assert_stack',value=0);self.state();return
  if m=='insufficient_life':
   for i in range(6):self.spell('bolt'+str(i),player_target=p,damage=3)
   self.spell('dart',player_target=p,damage=1);self.fund(p,ZERO);self.emit('can_activate_hand',ref='source',value=0);self.state();return
  if m=='plain_discard' and c not in ADDITIONAL and c!=SARC:
   self.cast_paid('outlet');self.discard('source');return
  if c in ADDITIONAL:
   self.cast_paid('source')
   if m=='multiple':self.cast_paid('source2')
   if m=='provider_removed':self.remove_provider()
   if m=='plain_discard':self.cast_paid('outlet');self.discard('cycler');return
   self.cycle('cycler')
   if c==SLIDE and m!='decline':
    if m=='source_lost':self.remove_provider()
    self.return_slide()
   if m=='repeat':
    self.emit('bind_hand_copy',ref='repeat',player=p,value=self.rows['Desert Cerodon']['csvid'],index=0);self.cycle('repeat')
    if c==SLIDE:self.return_slide()
   return
  if c==SARC:self.sarcophagus();return
  if c==HOLLOW and m in ('discard_history','foe_discard','two_history','three_history','history_reset'):
   actor=q if m=='foe_discard' else p
   if actor!=p:self.age_to(actor)
   self.cast_paid('outlet');count=3 if m=='three_history' else 2 if m=='two_history' else 1
   if actor!=p:self.age_to(p)
   for i in range(count):self.discard('fodder'+str(i))
   if m=='history_reset':self.age_to(q);self.age_to(p)
   self.cast_paid('source',fee=[5 if m in ('foe_discard','history_reset') else max(0,5-2*count),0,0,0,0,0]);self.state();return
  if c==HOMING and (m.startswith('grant') or m=='provider_removed'):
   self.cast_paid('source')
   if m=='provider_removed':self.remove_provider();self.fund(p,[3,0,0,0,0,0]);self.emit('can_activate_hand',ref='granted',value=0);self.state();return
   actor=self.objects['granted']['player'];self.fund(actor,[3,0,0,0,0,0]);self.emit('require_can_activate_hand',ref='granted',value=1);self.cycle('granted');return
  if c==WRAITH and m in ('no_swamp','nonbasic_swamp'):
   self.cast_paid('source');self.age_to(q);self.age_to(p);self.combat('source',m=='no_swamp');return
  if m in ('reducer','tax'):self.cast_paid('reducer' if m=='reducer' else 'tax')
  if c==DIRGE and m in ('fear_black','fear_artifact','expiry'):self.age_to(q);self.age_to(p)
  if m=='offturn':self.age_to(q)
  if c==SILENCE:self.set_attackers()
  if m in ('basic_filter','land_filter','sliver_filter','fail_find'):self.emit('observe_search_filters',value=1)
  self.cycle()
  if m=='basic_filter':self.emit('assert_offered_legal_card',index=self.rows['Mountain']['csvid'],value=1);self.emit('assert_offered_legal_card',index=self.rows['Taiga']['csvid'],value=0)
  if m=='land_filter':self.emit('assert_offered_legal_card',index=self.rows['Desert']['csvid'],value=1);self.emit('assert_offered_legal_card',index=self.rows['Taiga']['csvid'],value=0)
  if m=='sliver_filter':self.emit('assert_offered_legal_card',index=self.rows['Plated Sliver']['csvid'],value=1);self.emit('assert_offered_legal_card',index=self.rows['Forest']['csvid'],value=0)
  if m=='repeat':self.cycle('repeat')
  if c==DIRGE and m in ('fear_black','fear_artifact','expiry'):
   if m=='expiry':self.age_to(q);self.age_to(p)
   self.combat('watched',True)
 def sarcophagus(self):
  m,p,q=self.mode,self.owner,self.foe;self.cast_paid('source');self.state()
  if m=='plain_discard':self.cast_paid('outlet');self.discard('cycler');return
  if m=='spell_resolve':self.spell('cycle_spell',target='victim',destination='exile');self.move('victim','graveyard');self.state();return
  if m=='mill':
   # Two actual top cycling cards are milled by the paid spell; the draw is a
   # third Forest.  No direct mill or replacement flag is dispatched.
   self.spell('mill_spell',player_target=p);self.move('deck_0_0','exile');self.move('deck_0_1','exile');self.move('deck_0_2','hand');self.state();return
  if m=='foreign_card':
   self.age_to(q);self.cast_paid('cycler');self.emit('destroy',ref='cycler');self.settle();self.move('cycler','graveyard');self.state();return
  if m in ('death','provider_removed'):
   self.cast_paid('cycler')
   if m=='provider_removed':self.remove_provider()
   self.emit('destroy',ref='cycler');self.settle();self.move('cycler','graveyard' if m=='provider_removed' else 'exile');self.state();return
  if m in ('noncycling','wrong_fee'):
   self.fund(p,[5,0,0,0,1,0] if m=='noncycling' else [6,0,0,0,0,0]);self.emit('can_activate',ref='source',value=0);self.state();return
  if m=='grave':
   self.fund(p,self.cost('cycler'));self.emit('require_can_activate',ref='source',value=1)
   self.emit('choose_zone_card',player=p,value=self.rows['Desert Cerodon']['csvid'])
   self.emit('activate',ref='source',value=1);self.pools[p]=list(ZERO);self.settle();self.move('cycler','battlefield');self.bind('cycler');self.state()

def trial(c,n,v,rows,o):
 mode,p=v.rsplit('_',1);b=(Board if mode=='paid' else MatrixBoard)(c,n,mode,int(p),rows,o);b.run();return b
def expand(n,c,d,s,chosen,rows,o):
 require_variants(s,chosen);validate_witnesses(o,rows);names={r['csvid']:n for n,r in rows.items()};zones={i:z for z,i in ZONES.items()};out=[]
 for v in chosen:
  b=trial(c,n,v,rows,o);out.append(dict(name=f'{PREFIX}_{c}_{v}',card=n,fixture='empty_main',seed=SEED,setup=[setup_record(r,zones,names) for r in b.setup],steps=[dict(op=r[0],value=r[5]) if r[0]=='end_combat_step' else action(r,zones) for r in b.steps],_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=list(GAPS if v=='paid_0' else FULLGAPS))))
 return out
