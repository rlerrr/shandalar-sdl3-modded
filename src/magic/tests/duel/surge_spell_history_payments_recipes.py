"""Pre-authored actual Surge controls; private source draft, not canonical enrollment."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import json,re
from death_counter_trigger_recipes import exact
from buyback_remaining_compositions_recipes import Board as PaidBoard
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from activated_graveyard_retrieval_recipes import setup_record,action
from recipes import cost_from_oracle
FAMILY='surge_spell_history_payments';PREFIX='SurgeSpellHistoryPaymentsRecipe';SEED=9028
PROFILE=Path(__file__).with_name('data')/'surge_spell_history_payments_wave9_profiles.json'
ANALYSIS,MEMBRANE,TITANS,FREERUNNER,AVENGER=15572,15574,15599,15606,15622
SOURCES=(ANALYSIS,MEMBRANE,TITANS,FREERUNNER,AVENGER)
COMMON=('surge_0','surge_1','normal_0','normal_1','choose_surge_0','choose_normal_0','wrong_color_0','wrong_color_1','foe_history_0','foe_history_1','expired_0','expired_1','countered_history_0','counter_source_0','replay_0','creature_history_0')
VARIANTS={c:COMMON+(('no_history_0','no_history_1') if c!=TITANS else ('zero_X_0','zero_targets_0','one_target_0','partial_0')) for c in SOURCES}
VARIANTS[ANALYSIS]+= ('foe_target_0',)
VARIANTS[MEMBRANE]+= ('foe_host_0','removed_0','fizzle_0')
MATRIX_GAPS=['Whole pinned printed contracts remain authoritative. The calibrated five control BODY/FULL rows retain their original historical untested-component fields; the coverage contract supersedes fulfilled drafting holds for these new cases.',
 'No teammate exists in the two-seat driver. Actor1 optional full-wallet Surge-versus-normal policy is held; real reduced-only and no-history normal casts are covered for both actors.',
 'Fall of the Titans short requestedX2 is not rewritten as a smaller affordableX. Generalized variable partial-payment rejection, mixed-color alternative generic allocation and foreign-owner spell casting remain explicit held drafts.',
 'Actual Menace two-blocker point choices are supplied for human0; AI retains its native legal assignment. Duplicate interchangeable blocker identities are not asserted.',
 'Generic offturn-Sorcery rejection, multiplayer teammate history, copied-spell history and arbitrary nested priority are unsupported intents; no flags/history/counters are fabricated.']
GAPS=['Private pre-authoring only: one real positive control per whole card. There is no canonical generation, engine result, checkpoint claim, baseline or runtime signature in this draft.',
 'A real paid Shock first establishes own cast history through native announcement and resolution. No history/counters/flags are seeded. Fixed Surge controls fund only the printed reduced fee and use no unoffered menu; earlier calibrated Reckless Bushwhacker/Tyrant helpers use this same native path. Fall of the Titans has its own actual dialog and real X payment request.',
 'Normal/no-history/opponent-only/expired/countered earlier casts, legal payment shortages, actual normal-versus-Surge choice and replay remain explicit next calibrated matrix intents. No teammate exists in the two-seat driver; the printed teammate clause is preserved but not simulated.',
 'Actor1 unoffered optional policy, generalized nested priority, terminal game exits and generic offturn-Sorcery rejection are held. All positive Aura/creature casts are on the legal active own main. No copied effects are treated as casts.',
 'Fall X0/zero-one targets/partial invalidation retain printed up-to-two contract but need actual offered Done/X calibration. No attempted X2 short wallet will be silently rewritten as a legal smallerX or classified by raw CAN_CAST.',
 'Menace two-blocker damage uses a choice-independent surviving-count invariant with two interchangeable Grizzly Bears. Which legal blocker receives excess damage is not asserted. One-block denial is a distinct future scene, never presumed provisional admission.',
 'Aura tapped state comes from actual declared attacks; actual scheduled turns and real untap processing observe the lock. Flying uses an actual ground rejection and Reach blocker; no synthetic keyword/tap/stat state.']
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(r,c):
 pin=profiles()['sources'].get(r.get('name',''))
 if c not in SOURCES or not pin or pin['registry']['csvid']!=c or not exact(pin['oracle'],r) or r['layout']!='normal':raise ValueError('whole pinned Surge primary required')
 surge=re.search(r'Surge ((?:\{[^}]+\})+)',r['oracle_text'])
 if not surge:raise ValueError('printed Surge fee required')
 fee=surge[1];base=cost_from_oracle(dict(r,mana_cost=r['mana_cost'].replace('{X}','{0}')));reduced=cost_from_oracle(dict(mana_cost=fee.replace('{X}','{0}')))
 return dict(csvid=c,model={ANALYSIS:'actual_cast_history_target_player_draw2',MEMBRANE:'actual_cast_history_Aura_untap_lock',TITANS:'actual_cast_history_XXR_or_XR_two_target_damage',FREERUNNER:'actual_cast_history_creature_Menace',AVENGER:'actual_cast_history_creature_Flying'}[c],printed_cost=r['mana_cost'],base=base,surge_cost=fee,surge_base=reduced,normal_x_count=r['mana_cost'].count('{X}'),surge_x_count=fee.count('{X}'),oracle_text=r['oracle_text'],keywords=r['keywords'],power=r.get('power'),toughness=r.get('toughness'))
def variants(s):return list(VARIANTS[s['csvid']])
def require_variants(s,v):
 if not exact(v,variants(s)):raise ValueError('exact pre-author Surge control scope required')
def spec(d,r):
 pin=profiles()['sources'].get(r.get('name','')) if r else None
 if not pin:raise ValueError('source pin required')
 s=classify(r,pin['registry']['csvid'])
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact version2 Surge recipe required')
 require_variants(s,d.get('variants'));return dict(s,family=FAMILY)
def validate_witnesses(o,rows):
 p=profiles()
 if set(p)!={'sources','witnesses'} or {v['registry']['csvid'] for v in p['sources'].values()}!=set(SOURCES):raise ValueError('complete five-primary profile required')
 for n,v in (p['sources']|p['witnesses']).items():
  if not exact(v,dict(oracle=o.get(n),registry=rows.get(n))) or rows[n]['kind']!='card' or o[n]['layout']!='normal':raise ValueError('whole source/witness drift '+n)
  if n in p['sources']:classify(o[n],rows[n]['csvid'])
class Board(PaidBoard):
 def build(self):
  self.damage={};self.ignored_refs=set();p,q,c=self.owner,self.foe,self.csvid
  self.add('history','Shock',p,'hand')
  for a in (0,1):
   for i,n in enumerate(('Forest','Island','Mountain','Plains')*2):self.add(f'deck_{a}_{i}',n,a,'library')
  if c==MEMBRANE:self.add('host','Runeclaw Bear',p,'battlefield');self.add('independent','Grizzly Bears',p,'battlefield')
  elif c==TITANS:self.add('damage_target','Runeclaw Bear',q,'battlefield')
  elif c==FREERUNNER:
   for i in range(2):self.add('guard'+str(i),'Grizzly Bears',q,'battlefield')
  elif c==AVENGER:self.add('ground','Grizzly Bears',q,'battlefield');self.add('reach','Giant Spider',q,'battlefield')
 def state(self):
  self.emit('assert_unused_choices',value=0);universe=sorted({self.rows[o['name']]['csvid'] for o in self.objects.values()})
  for p in (0,1):
   self.emit('assert_life',player=p,value=self.life[p]);self.mana('assert_mana',p,self.pools[p]);self.emit('assert_shuffle_count',player=p,value=self.shuffles[p]);counts=Counter((self.rows[o['name']]['csvid'],'hand' if o['zone']=='pending' else o['zone']) for o in self.objects.values() if o['player']==p);self.emit('assert_zone',player=p,zone=0,value=sum(o['player']==p and o['zone'] in ('hand','pending') for o in self.objects.values()))
   for c in universe:
    for z,num in ZONES.items():self.emit('assert_zone_multiplicity',player=p,zone=num,index=c,value=counts[c,z])
   for i,r in enumerate(self.library[p]):self.emit('assert_zone_card',player=p,zone=2,index=i,value=self.rows[self.objects[r]['name']]['csvid'])
  for r,obj in self.objects.items():
   if obj['zone']!='battlefield' or r in self.ignored_refs:continue
   self.observe(r,'in_play',1);self.observe(r,'tapped',int(self.tapped[r]));rec=self.oracle[obj['name']]
   if 'Creature' in rec['type_line']:
    self.observe(r,'power',int(rec['power']));self.observe(r,'toughness',int(rec['toughness']));self.observe(r,'damage',self.damage.get(r,0))
 def advance(self,actor):
  for p in (0,1):self.fund(p,ZERO)
  self.emit('advance_scheduled_turn',value=actor);self.current=actor;self.emit('untap_step',player=actor);self.emit('turn',player=actor);self.damage.clear()
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==actor and not (self.csvid==MEMBRANE and r=='host' and self.objects['source']['zone']=='battlefield'):self.tapped[r]=False
 def prior_cast(self):
  p,q=self.owner,self.foe;self.fund(p,self.cost('history'));self.emit('choose_player',player=p,value=q);self.emit('cast',ref='history',value=1);self.emit('require_card',ref='history',prop='in_hand',value=0);self.pools[p]=list(ZERO);self.move('history','pending');self.emit('assert_stack',value=1);self.state();self.emit('announce_spell',ref='history');self.settle();self.move('history','graveyard');self.life[q]-=2;self.state()
 def pay_source(self):
  p,q,c=self.owner,self.foe,self.csvid;shape=classify(self.oracle[self.name],c);budget=list(shape['surge_base'])
  if c==TITANS:budget[0]+=2
  self.fund(p,budget)
  if c==TITANS:
   self.emit('choose_dialog',player=p,value=0);self.emit('choose_x',player=p,value=2);self.emit('choose_target',ref='damage_target',player=p);self.emit('choose_player',player=p,value=q)
  elif c==ANALYSIS:self.emit('choose_player',player=p,value=p)
  elif c==MEMBRANE:self.emit('choose_target',ref='host',player=p)
  self.emit('cast',ref='source',value=1);self.emit('require_card',ref='source',prop='in_hand',value=0);self.pools[p]=list(ZERO);self.move('source','pending');self.emit('assert_stack',value=1);self.state();self.emit('announce_spell',ref='source');self.settle();permanent=c in (MEMBRANE,FREERUNNER,AVENGER);self.move('source','battlefield' if permanent else 'graveyard')
  if permanent:self.emit('bind_permanent_copy',ref='source',player=p,value=c)
  if c==ANALYSIS:
   for _ in range(2):self.move(self.library[p][0],'hand')
  elif c==TITANS:self.move('damage_target','graveyard');self.life[q]-=2
  self.state()
 def start_attack(self,attackers):
  self.emit('begin_attackers')
  for r in attackers:self.emit('attack',ref=r,value=1);self.tapped[r]=True
  self.emit('finish_attackers');self.settle();self.emit('begin_blockers')
 def finish_combat(self):
  self.emit('advance_combat')
  if self.csvid==FREERUNNER and self.owner==0:
   for _ in range(3):self.emit('choose_target',ref='guard0',player=self.owner)
  self.emit('combat_damage');self.settle();self.emit('end_combat')
 def riders(self):
  c,p,q=self.csvid,self.owner,self.foe
  if c==MEMBRANE:
   self.start_attack(('host','independent'));self.finish_combat();self.life[q]-=4;self.state();self.advance(q);self.state();self.advance(p);self.state()
  elif c==FREERUNNER:
   self.advance(q);self.advance(p);self.start_attack(('source',));self.emit('block',ref='guard0',other='source',value=1);self.emit('block',ref='guard1',other='source',value=1);self.finish_combat();self.move('source','graveyard');self.move('guard0','graveyard');self.ignored_refs.update(('guard0','guard1'));self.state()
  elif c==AVENGER:
   self.advance(q);self.advance(p);self.start_attack(('source',));self.emit('block',ref='ground',other='source',value=0);self.emit('block',ref='reach',other='source',value=1);self.finish_combat();self.damage.update(source=2,reach=3);self.state()
 def run(self):
  self.begin()
  if self.csvid==MEMBRANE:self.advance(self.foe);self.advance(self.owner)
  self.prior_cast();self.pay_source();self.riders()
class MatrixBoard(Board):
 def build(self):
  super().build();m,p,q,c=self.mode,self.owner,self.foe,self.csvid
  if m=='foe_history':
   self.objects['history']['player']=q;self.true_owner['history']=q;self.setup=[(r,q,z,cid,st) if r=='history' else (r,a,z,cid,st) for r,a,z,cid,st in self.setup]
  if m in ('countered_history','counter_source'):self.add('answer','Counterspell',q,'hand')
  if m in ('partial','fizzle'):self.add('bounce','Unsummon',q if m=='partial' else p,'hand')
  if m=='removed':self.add('remove','Disenchant',p,'hand')
  if m=='replay':
   self.add('recover','Regrowth' if c in (ANALYSIS,TITANS) else 'Boomerang',p,'hand')
   if c==TITANS:self.add('damage_target2','Runeclaw Bear',q,'battlefield')
  if m=='creature_history':self.add('history_creature','Grizzly Bears',p,'hand')
  if m=='foe_host':
   self.objects['host']['player']=q;self.true_owner['host']=q;self.setup=[(r,q,z,cid,st) if r=='host' else (r,a,z,cid,st) for r,a,z,cid,st in self.setup]
 def history_spell(self,*,counter=False,creature=False):
  r='history_creature' if creature else 'history';p=self.objects[r]['player'];q=1-p;self.fund(p,self.cost(r))
  if not creature:self.emit('choose_player',player=p,value=q)
  self.emit('cast',ref=r,value=1);self.emit('require_card',ref=r,prop='in_hand',value=0);self.pools[p]=list(ZERO);self.move(r,'pending');self.emit('assert_stack',value=1);self.state();self.emit('announce_spell',ref=r)
  if counter:
   self.fund(q,self.cost('answer'));self.emit('cast_response',ref='answer',value=1);self.pools[q]=list(ZERO);self.emit('resolve_response');self.emit('refresh');self.emit('assert_stack',value=0);self.move('answer','graveyard');self.move(r,'graveyard')
  else:
   self.settle();self.move(r,'battlefield' if creature else 'graveyard')
   if creature:self.emit('bind_permanent_copy',ref=r,player=p,value=self.rows[self.objects[r]['name']]['csvid'])
   else:self.life[q]-=2
  self.state()
 def source_cast(self,*,normal=False,menu=None,counter=False,second=False):
  c,p,q,m=self.csvid,self.owner,self.foe,self.mode;shape=classify(self.oracle[self.name],c);x=0 if m=='zero_X' else 2
  cost=list(shape['base'] if normal else shape['surge_base']);cost[0]+=x*(shape['normal_x_count'] if normal else shape['surge_x_count'])
  budget=list(cost)
  if menu==0:
   budget=list(shape['base']);budget[0]+=x*shape['normal_x_count']
  self.fund(p,budget)
  if menu is not None:self.emit('choose_dialog',player=p,value=menu)
  elif c==TITANS and not normal:self.emit('choose_dialog',player=p,value=0)
  if c==TITANS:
   self.emit('choose_x',player=p,value=x)
   if m=='zero_targets':self.emit('choose_done_target',player=p)
   elif m=='one_target':self.emit('choose_player',player=p,value=q);self.emit('choose_done_target',player=p)
   else:self.emit('choose_target',ref='damage_target2' if second else 'damage_target',player=p);self.emit('choose_player',player=p,value=q)
  elif c==ANALYSIS:self.emit('choose_player',player=p,value=q if m=='foe_target' else p)
  elif c==MEMBRANE:self.emit('choose_target',ref='host',player=p)
  self.emit('cast',ref='source',value=1);self.emit('require_card',ref='source',prop='in_hand',value=0);self.pools[p]=[a-b for a,b in zip(budget,cost)];self.move('source','pending');self.emit('assert_stack',value=1);self.state();self.emit('announce_spell',ref='source')
  if counter:
   self.fund(q,self.cost('answer'));self.emit('cast_response',ref='answer',value=1);self.pools[q]=list(ZERO);self.emit('resolve_response');self.emit('refresh');self.emit('assert_stack',value=0);self.move('answer','graveyard');self.move('source','graveyard');self.state();return
  bounced=None
  if m in ('partial','fizzle'):
   bounced='damage_target' if m=='partial' else 'host';a=self.objects['bounce']['player'];self.fund(a,self.cost('bounce'));self.emit('choose_target',ref=bounced,player=a);self.emit('cast_response',ref='bounce',value=1);self.pools[a]=list(ZERO);self.emit('resolve_response');self.emit('refresh');self.emit('assert_stack',value=0);self.move('bounce','graveyard');self.move(bounced,'hand');self.emit('bind_hand_copy',ref=bounced,player=self.true_owner[bounced],value=self.rows[self.objects[bounced]['name']]['csvid'])
  else:self.settle()
  permanent=c in (MEMBRANE,FREERUNNER,AVENGER) and m!='fizzle';self.move('source','battlefield' if permanent else 'graveyard');self.tapped['source']=False
  if permanent:self.emit('bind_permanent_copy',ref='source',player=p,value=c)
  if c==ANALYSIS:
   target=q if m=='foe_target' else p
   for _ in range(2):self.move(self.library[target][0],'hand')
  elif c==TITANS:
   if m not in ('zero_X','zero_targets','one_target','partial'):self.move('damage_target2' if second else 'damage_target','graveyard')
   if m not in ('zero_X','zero_targets'):self.life[q]-=x
  self.state()
 def rejected(self):
  shape=classify(self.oracle[self.name],self.csvid);budget=list(shape['surge_base'])
  if self.mode=='wrong_color':
   for color in range(1,6):
    if budget[color]:budget[0]+=budget[color];budget[color]=0
  self.fund(self.owner,budget);self.emit('cast',ref='source',value=0);self.emit('require_card',ref='source',prop='in_hand',value=1);self.emit('assert_stack',value=0);self.state()
 def recover(self):
  p,c=self.owner,self.csvid;self.fund(p,self.cost('recover'))
  if c in (ANALYSIS,TITANS):self.emit('choose_zone_card',player=p,value=c)
  else:self.emit('choose_target',ref='source',player=p)
  self.emit('cast',ref='recover',value=1);self.pools[p]=list(ZERO);self.move('recover','pending');self.emit('announce_spell',ref='recover');self.settle();self.move('recover','graveyard');self.move('source','hand');self.emit('bind_hand_copy',ref='source',player=p,value=c);self.observe('source','in_hand',1);self.state()
 def run(self):
  self.begin();m,c,p,q=self.mode,self.csvid,self.owner,self.foe
  if c==MEMBRANE and m in ('surge','foe_host','removed'):self.advance(q);self.advance(p)
  if m not in ('normal','no_history'):
   self.history_spell(counter=m=='countered_history',creature=m=='creature_history')
  if m=='expired':self.advance(q);self.advance(p);self.state()
  if m=='wrong_color' or (c!=TITANS and m in ('no_history','foe_history','expired')):self.rejected();return
  normal=m in ('normal','choose_normal') or (c==TITANS and m in ('foe_history','expired'))
  menu=0 if m=='choose_surge' else 1 if m=='choose_normal' else None
  self.source_cast(normal=normal,menu=menu,counter=m=='counter_source')
  if m=='replay':self.recover();self.source_cast(second=True)
  elif m=='surge':self.riders()
  elif m=='removed':
   self.fund(p,self.cost('remove'));self.emit('choose_target',ref='source',player=p);self.emit('cast',ref='remove',value=1);self.pools[p]=list(ZERO);self.move('remove','pending');self.emit('announce_spell',ref='remove');self.settle();self.move('remove','graveyard');self.move('source','graveyard');self.state();self.start_attack(('host','independent'));self.finish_combat();self.life[q]-=4;self.state();self.advance(q);self.advance(p);self.state()
  elif m=='foe_host':
   self.advance(q);self.start_attack(('host',));self.finish_combat();self.life[p]-=2;self.state();self.advance(p);self.advance(q);self.state()
def trial(c,n,v,rows,o):
 mode,p=v.rsplit('_',1);b=(Board if v=='surge_0' else MatrixBoard)(c,n,mode,int(p),rows,o);b.run();return b
def expand(n,c,d,s,chosen,rows,o):
 require_variants(s,chosen);validate_witnesses(o,rows);names={r['csvid']:n for n,r in rows.items()};zones={i:z for z,i in ZONES.items()};out=[]
 for v in chosen:
  b=trial(c,n,v,rows,o);out.append(dict(name=f'{PREFIX}_{c}_{v}',card=n,fixture='empty_main',seed=SEED,setup=[setup_record(r,zones,names) for r in b.setup],steps=[action(r,zones) for r in b.steps],_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=list(GAPS if v=='surge_0' else MATRIX_GAPS))))
 return out
