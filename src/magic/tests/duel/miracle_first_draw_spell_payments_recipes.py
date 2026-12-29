"""Normal and actual first-draw Miracle casting, with real costs and effects."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import json,re
from death_counter_trigger_recipes import exact
from buyback_remaining_compositions_recipes import Board as PaidBoard
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from activated_graveyard_retrieval_recipes import setup_record,action
from recipes import cost_from_oracle
FAMILY='miracle_first_draw_spell_payments';PREFIX='MiracleFirstDrawSpellPaymentsRecipe';SEED=9033
PROFILE=Path(__file__).with_name('data')/'miracle_first_draw_spell_payments_wave9_profiles.json'
BONFIRE,REVENGE,MASTERY,TERMINUS,ENTREAT=12318,12449,12482,12483,19089
SOURCES=(BONFIRE,REVENGE,MASTERY,TERMINUS,ENTREAT)
VARIANTS={c:('paid_0',) for c in SOURCES}
GAPS=['Five controls only, each normal paid casting plus a real first-draw Miracle cast. Broader zero/second-draw/Pass/counter/colored/actor/multiple-target matrix waits for actual calibration.',
 'The Miracle control is drawn by actual paid Reach Through Mists, after real scheduled-turn reset with no earlier draw. It leaves the real Miracle fee in the pool before native draw resolution. No synthetic first-draw/permission/history flags and no draw_step empty-pool bypass.',
 'The native Miracle cast resolves inside its draw trigger; no fabricated pending spell or unexposed inner counter/target-loss response window is claimed.',
 'Revenge compulsory blocking uses actual begin_blockers→TRIGGER_MUST_BLOCK and blocking_count. A unique legal blocker is selected with existing wildcard chooser -1, so chooser authority is explicitly unasserted; no manual block command substitutes for compulsion. Unsupported generic finish-blocker rejection remains held.',
 'All optional AI decisions and larger-X grave selector capacity remain explicit unqualified intents, never prospective Known failures or unconsumed input baselines. The current Entreat controls each request exactly X1 and one actual grave target.']
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(r,c):
 p=profiles()['sources'].get(r.get('name',''))
 if c not in SOURCES or not p or p['registry']['csvid']!=c or not exact(p['oracle'],r) or r.get('layout')!='normal' or 'Miracle' not in r.get('keywords',[]):raise ValueError('whole pinned normal Miracle source required')
 match=re.search(r'^Miracle ((?:\{[0-9XBUGRW]+\})+)',r['oracle_text'],re.M)
 if not match:raise ValueError('complete Miracle fee clause required')
 return dict(csvid=c,normal_printed_cost=r['mana_cost'],miracle_printed_cost=match[1],normal_X1=cost_from_oracle(dict(mana_cost=r['mana_cost'].replace('{X}','{1}'))),miracle_X1=cost_from_oracle(dict(mana_cost=match[1].replace('{X}','{1}'))),oracle_text=r['oracle_text'],keywords=r['keywords'])
def variants(s):return list(VARIANTS[s['csvid']])
def require_variants(s,v):
 if not exact(v,variants(s)):raise ValueError('exact Miracle control declarations required')
def spec(d,r):
 p=profiles()['sources'].get(r.get('name','')) if r else None
 if not p:raise ValueError('pinned Miracle source required')
 s=classify(r,p['registry']['csvid'])
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact version2 whole Miracle recipe required')
 require_variants(s,d.get('variants'));return dict(s,family=FAMILY)
def validate_witnesses(o,rows):
 p=profiles()
 if set(p)!={'sources','witnesses'} or {v['registry']['csvid'] for v in p['sources'].values()}!=set(SOURCES):raise ValueError('complete five-Miracle profile required')
 for n,v in (p['sources']|p['witnesses']).items():
  if not exact(v,dict(oracle=o.get(n),registry=rows.get(n))) or rows[n]['kind']!='card' or o[n]['layout']!='normal':raise ValueError('whole source/witness drift '+n)
  if n in p['sources']:classify(o[n],rows[n]['csvid'])
def own_homes(root=None):
 root=Path(root) if root is not None else Path(__file__).with_name('data')/'cases/cards';out={}
 for c in SOURCES:
  found=list((root/f'{c//100:03d}').glob(f'{c:05d}-*.json'))
  if len(found)!=1:raise ValueError('exact own declared CSVID home required '+str(c))
  row=json.loads(found[0].read_bytes())
  if row.get('csvid')!=c or len(row.get('recipes',[]))!=1 or row['recipes'][0].get('family')!=FAMILY:raise ValueError('own home declaration drift')
  out[c]=row
 return out
class Board(PaidBoard):
 def build(self):
  p,q,c=self.owner,self.foe,self.csvid;self.ordered=[True,True];self.bump={}
  self.add('miracle',self.name,p,'library')
  for a in (0,1):
   for i in range(2):self.add(f'forest_{a}_{i}','Forest',a,'library')
  self.add('draw_spell','Reach Through Mists',p,'hand')
  if c==BONFIRE:
   self.add('own','Grizzly Bears',p,'battlefield');self.add('foe','Armored Cancrix',q,'battlefield')
  elif c==REVENGE:
   self.add('own','Grizzly Bears',p,'battlefield');self.add('blocker','Grizzly Bears',q,'battlefield');self.add('blocker2','Grizzly Bears',q,'hand')
  elif c==TERMINUS:
   self.add('own','Grizzly Bears',p,'battlefield');self.add('foe','Grizzly Bears',q,'battlefield');self.add('new','Hill Giant',p,'hand');self.add('artifact','Spellbook',p,'battlefield')
  elif c==ENTREAT:
   self.add('first','Grizzly Bears',p,'graveyard');self.add('second','Hill Giant',p,'graveyard')
 def state(self):
  self.emit('assert_unused_choices',value=0);universe=sorted({self.rows[o['name']]['csvid'] for o in self.objects.values()})
  for p in (0,1):
   self.emit('assert_life',player=p,value=self.life[p]);self.mana('assert_mana',p,self.pools[p]);self.emit('assert_shuffle_count',player=p,value=self.shuffles[p]);counts=Counter((self.rows[o['name']]['csvid'],'hand' if o['zone']=='pending' else o['zone']) for o in self.objects.values() if o['player']==p)
   for cid in universe:
    for z,num in ZONES.items():self.emit('assert_zone_multiplicity',player=p,zone=num,index=cid,value=counts[cid,z])
   for i,r in enumerate(self.library[p]):self.emit('assert_zone_card',player=p,zone=2,index=i,value=self.rows[self.objects[r]['name']]['csvid'])
  for r,obj in self.objects.items():
   if obj['zone']!='battlefield':continue
   self.observe(r,'in_play',1);self.observe(r,'tapped',int(self.tapped[r]));rec=self.oracle[obj['name']]
   if 'Creature' in rec['type_line']:
    dp,dt=self.bump.get(r,(0,0));self.observe(r,'power',int(rec['power'])+dp);self.observe(r,'toughness',int(rec['toughness'])+dt);self.observe(r,'damage',self.damage.get(r,0))
 def bind(self,r):
  obj=self.objects[r];ordinal=sum(v['name']==obj['name'] and v['player']==obj['player'] and v['zone']=='battlefield' for k,v in self.objects.items() if k!=r);self.emit('bind_permanent_copy',ref=r,player=obj['player'],value=self.rows[obj['name']]['csvid'],index=ordinal)
 def advance(self,actor):
  for p in (0,1):self.fund(p,ZERO)
  self.emit('advance_scheduled_turn',value=actor);self.current=actor;self.emit('untap_step',player=actor);self.emit('turn',player=actor);self.bump.clear();self.damage.clear()
  for r,obj in self.objects.items():
   if obj['zone']=='battlefield' and obj['player']==actor:self.tapped[r]=False
 def creature(self,r):
  p=self.objects[r]['player'];self.fund(p,self.cost(r));self.emit('cast',ref=r,value=1);self.emit('require_card',ref=r,prop='in_hand',value=0);self.pools[p]=list(ZERO);self.move(r,'pending');self.settle();self.move(r,'battlefield');self.tapped[r]=False;self.bind(r);self.state()
 def targets(self,miracle):
  c,p,q=self.csvid,self.owner,self.foe
  if c==BONFIRE:self.emit('choose_x',player=p,value=1 if miracle else 2);self.emit('choose_player',player=p,value=q)
  elif c==REVENGE:self.emit('choose_target',ref='own',player=p)
  elif c==ENTREAT:
   self.emit('choose_zone_card',player=p,value=self.rows['Hill Giant' if miracle else 'Grizzly Bears']['csvid'])
   if not miracle:self.emit('choose_x',player=p,value=1)
 def effect(self,miracle):
  c,p,q=self.csvid,self.owner,self.foe;r='miracle' if miracle else 'source';self.move(r,'exile' if c==MASTERY else 'graveyard')
  if c==BONFIRE:self.life[q]-=1;self.damage['foe']=self.damage.get('foe',0)+1
  elif c==REVENGE:self.bump['own']=(6,6)
  elif c==TERMINUS:
   for target in (['new'] if miracle else ['own','foe']):self.move(target,'library')
  elif c==ENTREAT:
   target='second' if miracle else 'first';self.move(target,'battlefield');self.tapped[target]=False;self.bind(target)
 def normal(self):
  p=self.owner;self.fund(p,classify(self.oracle[self.name],self.csvid)['normal_X1']);self.targets(False);self.emit('cast',ref='source',value=1);self.emit('require_card',ref='source',prop='in_hand',value=0);self.pools[p]=list(ZERO);self.move('source','pending');self.emit('assert_stack',value=1);self.state();self.settle();self.effect(False);self.state()
 def first_draw_miracle(self):
  p=self.owner;fee=classify(self.oracle[self.name],self.csvid)['miracle_X1'];budget=list(fee);budget[2]+=1;self.fund(p,budget);self.emit('cast',ref='draw_spell',value=1);self.emit('require_card',ref='draw_spell',prop='in_hand',value=0);self.move('draw_spell','pending');self.pools[p]=list(fee);self.emit('assert_stack',value=1);self.state()
  self.emit('choose_dialog',player=p,value=0);self.targets(True);self.settle();self.pools[p]=list(ZERO);self.move('draw_spell','graveyard');self.effect(True);self.state()
 def revenge_combat(self,blocker):
  p=self.owner;self.emit('begin_attackers');self.emit('attack',ref='own',value=1);self.tapped['own']=True;self.emit('finish_attackers');self.settle();self.emit('choose_target',ref=blocker,player=-1);self.emit('begin_blockers');self.observe(blocker,'blocking_count',1);self.emit('advance_combat');self.observe('own','blocked',1);self.emit('combat_damage');self.settle();self.emit('end_combat_step',value=0);self.move(blocker,'graveyard');self.damage['own']=2;self.life[self.foe]-=6;self.state()
 def run(self):
  self.begin();p,q,c=self.owner,self.foe,self.csvid;self.advance(q);self.advance(p);self.normal()
  if c==REVENGE:
   self.revenge_combat('blocker');self.advance(q);self.creature('blocker2');self.advance(p);self.state()
  elif c==MASTERY:self.advance(p);self.advance(q);self.advance(p);self.state()
  elif c==TERMINUS:self.creature('new')
  self.first_draw_miracle()
  if c==REVENGE:self.revenge_combat('blocker2');self.advance(q);self.state()
  elif c==MASTERY:self.advance(p);self.advance(q);self.state()
def trial(c,n,v,rows,o):
 mode,p=v.rsplit('_',1);b=Board(c,n,mode,int(p),rows,o);b.run();return b
def expand(n,c,d,s,chosen,rows,o):
 require_variants(s,chosen);validate_witnesses(o,rows);names={r['csvid']:n for n,r in rows.items()};zones={i:z for z,i in ZONES.items()};out=[]
 for v in chosen:
  b=trial(c,n,v,rows,o);out.append(dict(name=f'{PREFIX}_{c}_{v}',card=n,fixture='empty_main',seed=SEED,setup=[setup_record(r,zones,names) for r in b.setup],steps=[dict(op=r[0],ref=r[1],value=r[5]) if r[0]=='activate_response' else dict(op=r[0],value=r[5]) if r[0]=='end_combat_step' else action(r,zones) for r in b.steps],_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=list(GAPS))))
 return out

# Each captured paid_0 control above stays on its original path and metadata.
FULLMODES={c:['normal_1','normal_short_0','normal_short_1','miracle_1','pass_0','miracle_short_0','miracle_wrong_color_0','second_draw_0','next_turn_reset_0','opponent_turn_0','normal_counter_0','pass_then_normal_0'] for c in SOURCES}
FULLMODES[BONFIRE]+=['normal_x0_0','normal_x2_0','miracle_x0_0','miracle_x2_0','normal_walker_0','miracle_walker_0','miracle_own_target_0','normal_foreign_owner_0','normal_target_left_0']
FULLMODES[REVENGE]+=['normal_foe_0','miracle_foe_0','expiry_0','normal_lure_eligible_0','normal_target_left_0']
FULLMODES[MASTERY]+=['miracle_repeat_0']
FULLMODES[TERMINUS]+=['normal_owner_0','miracle_owner_0','normal_indestructible_0','miracle_empty_0']
FULLMODES[ENTREAT]+=['normal_x0_0','normal_x2_0','miracle_x0_0','miracle_x2_0','normal_filter_0','miracle_filter_0','normal_foe_only_0','normal_zero_empty_0','normal_targets_exiled_0']
HELD_VARIANTS={c:{'next_turn_reset_0'}|({'miracle_repeat_0'} if c==MASTERY else set()) for c in SOURCES}
VARIANTS={c:tuple(v for v in ('paid_0',*FULLMODES[c]) if v not in HELD_VARIANTS[c]) for c in SOURCES}
FULLGAPS=['Complete pinned Oracle, actual printed normal/Miracle fees, real first-draw history and physical effects are retained. Normal Bonfire chooses the aggregate XX input; Miracle Bonfire chooses single X, without changing Oracle X or fee budgets.',
 'Miracle casts synchronously within the real draw callback. Inner Miracle counter/target-loss response, exact grave-target partial invalidation inside that callback and arbitrary between-trigger priority remain original unsupported intents; normal pending spells do exercise real response/counter/removal.',
 'Actual unconditional human/AI offered Cast/Pass and grave/target/X selections are scripted. No optional AI preference is a rules Known; protocol or unoffered input failures require fixture qualification.',
 'Compulsory Lure blocks use the real MUST_BLOCK event with unique legal recipients and wildcard chooser; chooser authority itself is not asserted. No unsupported can_finish_blockers claim or manual all-blocker declaration replaces the printed requirement.',
 'Owner-bottom tests use one creature per owner or interchangeable identities. Arbitrary ordering of several distinct same-owner cards, unmeasured token replacement interactions and post-game terminal tails remain explicit scope limits.']
class MatrixBoard(Board):
 def build(self):
  c,m,p,q=self.csvid,self.mode,self.owner,self.foe;self.ordered=[True,True];self.bump={};self.current=p;self.loyalty={};self.x=0 if 'x0' in m or m=='normal_zero_empty' else 2 if 'x2' in m else 1;self.own_target='blocker' if c==REVENGE and m.endswith('_foe') else 'own';self.will_extra_from=None
  if m in ('second_draw','next_turn_reset'):self.add('primer','Forest',p,'library')
  self.add('miracle',self.name,p,'library')
  if m=='miracle_repeat':self.add('miracle2',self.name,p,'library')
  for a in (0,1):
   for i in range(2):self.add(f'forest_{a}_{i}','Forest',a,'library')
  self.add('draw_spell','Reach Through Mists',p,'hand')
  if m in ('second_draw','next_turn_reset','miracle_repeat'):self.add('draw_spell2','Reach Through Mists',p,'hand')
  if c==BONFIRE:
   self.add('own','Grizzly Bears',p,'battlefield');self.add('foe','Armored Cancrix',q,'battlefield')
   if 'walker' in m or m=='normal_target_left':self.add('walker','Jace Beleren',q,'hand')
   if m=='miracle_own_target':self.burn_player=p
   else:self.burn_player=q
  elif c==REVENGE:
   self.add('own','Grizzly Bears',p,'battlefield');self.add('blocker','Grizzly Bears',q,'battlefield')
   if m=='normal_lure_eligible':self.add('spider','Giant Spider',q,'battlefield');self.add('jump','Jump',p,'hand')
   if m=='expiry':self.add('growth','Giant Growth',p,'hand')
  elif c==TERMINUS:
   if m!='miracle_empty':
    self.add('own','Darksteel Myr' if m=='normal_indestructible' else 'Grizzly Bears',p,'battlefield');self.add('foe','Grizzly Bears',q,'battlefield')
   self.add('artifact','Spellbook',p,'battlefield')
  elif c==ENTREAT:
   if m not in ('normal_foe_only','normal_zero_empty'):self.add('first','Grizzly Bears',p,'graveyard')
   if 'filter' in m or m in ('normal_foe_only','normal_zero_empty'):
    self.add('land','Forest',p,'graveyard');self.add('book','Spellbook',p,'graveyard');self.add('foreign','Hill Giant',q,'graveyard')
   else:self.add('second','Hill Giant',p,'graveyard')
   if m=='normal_targets_exiled':self.add('crypt',"Tormod's Crypt",p,'battlefield')
  if m=='normal_counter':self.add('answer','Counterspell',q,'hand')
  if m=='normal_target_left':self.add('answer',"Hero's Downfall" if c==BONFIRE else 'Murder',p,'hand')
  if m in ('normal_owner','miracle_owner','normal_foreign_owner'):self.add('donate','Donate',p,'hand')
 def state(self):
  super().state()
  for r,n in self.loyalty.items():
   if self.objects[r]['zone']=='battlefield':self.emit('assert_counter',ref=r,prop='loyalty',value=n)
 def price(self,miracle=False):
  printed=classify(self.oracle[self.name],self.csvid)['miracle_printed_cost' if miracle else 'normal_printed_cost'];return cost_from_oracle(dict(mana_cost=printed.replace('{X}','{'+str(self.x)+'}')))
 def target_inputs(self,miracle=False):
  c,p=self.csvid,self.owner
  if c==BONFIRE:
   # Normal cc[1]=-1 charges aggregate variable mana before multi_x_spell(/2).
   self.emit('choose_x',player=p,value=self.x if miracle else 2*self.x)
   if 'walker' in self.objects:self.emit('choose_target',ref='walker',player=p)
   else:self.emit('choose_player',player=p,value=self.burn_player)
  elif c==REVENGE:self.emit('choose_target',ref=self.own_target,player=p)
  elif c==ENTREAT and self.x>0:
   for r in ('first','second')[:self.x]:self.emit('choose_zone_card',player=p,value=self.rows[self.objects[r]['name']]['csvid'])
   if not miracle:self.emit('choose_x',player=p,value=self.x)
 def apply(self,r,miracle=False):
  c,p=self.csvid,self.owner;self.move(r,'exile' if c==MASTERY else 'graveyard')
  if c==BONFIRE:
   controller=self.objects['walker']['player'] if 'walker' in self.objects else self.burn_player
   if 'walker' in self.objects:self.loyalty['walker']-=self.x
   else:self.life[controller]-=self.x
   for ref,obj in self.objects.items():
    if obj['zone']=='battlefield' and obj['player']==controller and 'Creature' in self.oracle[obj['name']]['type_line']:
     amount=self.damage.get(ref,0)+self.x
     if amount>=int(self.oracle[obj['name']]['toughness']):self.move(ref,'graveyard')
     else:self.damage[ref]=amount
  elif c==REVENGE:self.bump[self.own_target]=(6,6)
  elif c==TERMINUS:
   for ref,obj in list(self.objects.items()):
    if obj['zone']=='battlefield' and 'Creature' in self.oracle[obj['name']]['type_line']:self.move(ref,'library')
  elif c==ENTREAT:
   for ref in ('first','second')[:self.x]:self.move(ref,'battlefield');self.tapped[ref]=False;self.bind(ref)
  elif c==MASTERY:self.will_extra_from=self.current
 def witness_spell(self,r,*,target=None):
  p=self.objects[r]['player'];self.fund(p,self.cost(r))
  if self.objects[r]['name']=='Donate':self.emit('choose_player',player=p,value=self.foe)
  if target:self.emit('choose_target',ref=target,player=p)
  self.emit('cast',ref=r,value=1);self.emit('require_card',ref=r,prop='in_hand',value=0);self.pools[p]=list(ZERO);self.move(r,'pending');self.settle();self.move(r,'graveyard')
 def ordinary(self,r='source'):
  c,m,p=self.csvid,self.mode,self.owner;budget=self.price()
  if m=='normal_short':
   budget=list(budget);i=next(i for i,n in enumerate(budget) if n and (i>0 if c in (BONFIRE,ENTREAT) else True));budget[i]-=1;self.fund(p,budget);self.emit('cast',ref=r,value=0);self.observe(r,'in_hand',1);self.emit('assert_stack',value=0);self.state();return
  if m=='normal_foe_only':
   # Enough mana for X=1, but the opponent's creature isn't a legal target.
   # X=0 still resolves and leaves both generic mana and the creature untouched.
   self.x=0
   self.fund(p,budget);self.emit('cast',ref=r,value=1)
   self.pools[p]=[2,0,0,0,0,0];self.move(r,'pending');self.emit('assert_stack',value=1);self.state()
   self.settle();self.apply(r);self.state();return
  self.fund(p,budget)
  if 'filter' in m:self.emit('observe_search_filters',value=1)
  self.target_inputs();self.emit('cast',ref=r,value=1);self.emit('require_card',ref=r,prop='in_hand',value=0);self.pools[p]=list(ZERO);self.move(r,'pending');self.emit('assert_stack',value=1);self.state()
  if m in ('normal_counter','normal_target_left','normal_targets_exiled'):
   self.emit('announce_spell',ref=r)
   if m=='normal_targets_exiled':
    self.emit('require_can_activate',ref='crypt',value=1);self.emit('choose_player',player=p,value=p);self.emit('activate_response',ref='crypt',value=1);self.emit('resolve_response');self.emit('refresh');self.move('crypt','graveyard')
    for ref,obj in self.objects.items():
     if obj['zone']=='graveyard' and obj['player']==p:self.move(ref,'exile')
   else:
    actor=self.objects['answer']['player'];self.fund(actor,self.cost('answer'))
    if m=='normal_target_left':self.emit('choose_target',ref='walker' if c==BONFIRE else 'own',player=actor)
    self.emit('cast_response',ref='answer',value=1);self.pools[actor]=list(ZERO);self.emit('resolve_response');self.emit('refresh');self.move('answer','graveyard')
    if m=='normal_target_left':self.move('walker' if c==BONFIRE else 'own','graveyard')
   self.move(r,'graveyard');self.state();return
  self.settle();self.apply(r);self.state()
  if 'filter' in m:self.filter_receipt()
 def filter_receipt(self):
  self.emit('assert_offered_legal_card',index=self.rows['Grizzly Bears']['csvid'],value=1)
  for n in ('Forest','Spellbook'):self.emit('assert_offered_legal_card',index=self.rows[n]['csvid'],value=0)
 def draw_once(self,draw_ref,source_ref='miracle',*,cast=True,offer=True,primer=False):
  c,m,p=self.csvid,self.mode,self.owner;fee=list(ZERO) if primer else self.price(True)
  if m=='miracle_short' and not primer:
   i=next(i for i,n in enumerate(fee) if n and (i>0 if c in (BONFIRE,ENTREAT) else True));fee[i]-=1
  if m=='miracle_wrong_color' and not primer:
   i=next(i for i,n in enumerate(fee) if i and n);fee[i]-=1;fee[0]+=1
  budget=list(fee);budget[2]+=1;self.fund(p,budget);self.emit('cast',ref=draw_ref,value=1);self.emit('require_card',ref=draw_ref,prop='in_hand',value=0);self.pools[p]=list(fee);self.move(draw_ref,'pending');self.emit('assert_stack',value=1);self.state()
  if offer and not primer:
   self.emit('choose_dialog',player=p,value=0 if cast else 1)
   if cast:
    if 'filter' in m:self.emit('observe_search_filters',value=1)
    self.target_inputs(True)
  self.settle();self.move(draw_ref,'graveyard')
  if primer:self.move('primer','hand')
  elif cast and offer:self.pools[p]=list(ZERO);self.apply(source_ref,True)
  else:self.move(source_ref,'hand')
  self.state()
  if cast and offer and 'filter' in m:self.filter_receipt()
 def donate(self):
  self.witness_spell('donate',target='own');self.objects['own']['player']=self.foe;self.bind('own');self.state()
 def schedule_tail(self,actor):
  # An actual scheduled turn already enters MAIN1. Do not overwrite its extra/normal provenance.
  for player in (0,1):self.fund(player,ZERO)
  self.emit('advance_scheduled_turn',value=actor);self.current=actor;self.bump.clear();self.damage.clear()
 def mastery_tail(self,*,only_extra=False):
  advance=self.schedule_tail if self.mode=='opponent_turn' else self.advance
  previous=self.will_extra_from;advance(self.owner)
  if not only_extra:
   advance(1-previous)
   if 1-previous==self.owner:advance(self.foe)
  self.state()
 def combat(self,*,lure=True,expiry=False):
  p=self.owner;blocker='spider' if self.mode=='normal_lure_eligible' else 'blocker';self.emit('begin_attackers');self.emit('attack',ref='own',value=1);self.tapped['own']=True;self.emit('finish_attackers');self.settle()
  if lure:self.emit('choose_target',ref=blocker,player=-1)
  self.emit('begin_blockers')
  if lure:
   self.observe(blocker,'blocking_count',1)
   if blocker=='spider':self.observe('blocker','blocking_count',0)
  else:self.observe(blocker,'blocking_count',0);self.emit('block',ref=blocker,other='own',value=1)
  self.emit('advance_combat');self.observe('own','blocked',1);self.emit('combat_damage');self.settle();self.emit('end_combat_step',value=0);rec=self.oracle[self.objects[blocker]['name']];power=2+self.bump.get('own',(0,0))[0];toughness=int(rec['toughness']);self.move(blocker,'graveyard');self.damage['own']=int(rec['power'])
  if not expiry:self.life[self.foe]-=power-toughness
  self.state()
 def run(self):
  self.begin();c,m,p,q=self.csvid,self.mode,self.owner,self.foe;self.advance(q);self.advance(p)
  if 'walker' in self.objects:
   self.advance(q);self.creature('walker');self.loyalty['walker']=3;self.advance(p);self.state()
  if 'donate' in self.objects:self.donate()
  if m=='normal_lure_eligible':self.witness_spell('jump',target='own')
  if m.startswith('normal'):
   self.ordinary()
   if c==REVENGE and m=='normal_lure_eligible':self.combat()
   if c==MASTERY and m=='normal':self.mastery_tail()
   return
  if m=='opponent_turn':self.advance(q)
  if m in ('second_draw','next_turn_reset'):
   self.draw_once('draw_spell',primer=True,offer=False,cast=False)
   if m=='next_turn_reset':self.advance(q);self.advance(p)
   self.draw_once('draw_spell2',cast=m=='next_turn_reset',offer=m=='next_turn_reset')
  else:self.draw_once('draw_spell',cast=m not in ('pass','pass_then_normal','miracle_short','miracle_wrong_color'),offer=m not in ('miracle_short','miracle_wrong_color'))
  if m=='pass_then_normal':
   self.emit('bind_hand_copy',ref='miracle',player=p,value=c,index=1);self.ordinary('miracle')
  if c==REVENGE and m=='expiry':
   self.advance(q);self.advance(p);self.witness_spell('growth',target='own');self.bump['own']=(3,3);self.state();self.combat(lure=False,expiry=True)
  if c==MASTERY and self.will_extra_from is not None:
   if m=='miracle_repeat':
    self.mastery_tail(only_extra=True);self.draw_once('draw_spell2','miracle2');self.advance(p);self.advance(q);self.state()
   else:self.mastery_tail()

def trial(c,n,v,rows,o):
 mode,p=v.rsplit('_',1);b=(Board if mode=='paid' else MatrixBoard)(c,n,mode,int(p),rows,o);b.run();return b
def expand(n,c,d,s,chosen,rows,o):
 require_variants(s,chosen);validate_witnesses(o,rows);names={r['csvid']:n for n,r in rows.items()};zones={i:z for z,i in ZONES.items()};out=[]
 for v in chosen:
  b=trial(c,n,v,rows,o);out.append(dict(name=f'{PREFIX}_{c}_{v}',card=n,fixture='empty_main',seed=SEED,setup=[setup_record(r,zones,names) for r in b.setup],steps=[dict(op=r[0],ref=r[1],value=r[5]) if r[0]=='activate_response' else dict(op=r[0],value=r[5]) if r[0]=='end_combat_step' else action(r,zones) for r in b.steps],_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=list(GAPS if v=='paid_0' else FULLGAPS))))
 return out
