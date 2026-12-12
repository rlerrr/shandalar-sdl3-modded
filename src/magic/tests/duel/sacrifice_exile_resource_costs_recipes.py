"""Whole pinned sacrifice/exile costs and resource transitions."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle
FAMILY='sacrifice_exile_resource_costs';PREFIX='SacrificeExileResourceCostsRecipe';SEED=9045
PROFILE=Path(__file__).parent/'data/sacrifice_exile_resource_costs_wave9_profiles.json'
IDS={307:'exile_storage',3854:'sac_black_mana',17000:'brick_mana',17217:'desert_grave_exile'}
MODES=('paid_cost',)
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,printed_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),effect=IDS[c],printed_keywords=o['keywords'])
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in IDS or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole resource-cost source required')
 return parameters(o,c)
def variants(s):return [f'{k}_{p}' for k in MODES for p in (0,1)]
def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or d.get('variants')!=variants(s):raise ValueError('Exact whole resource-cost matrix required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for n,p in profiles()[group].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned resource-cost source/witness '+n)

class Board(Ledger):
 def build(self):
  p,q,c=self.owner,self.foe,self.csvid
  if c in (307,3854):self.add('fodder','Grizzly Bears',p,'battlefield')
  if c==307:self.add('spender','Expedition Map',p,'hand')
  if c==3854:
   self.add('spender','Hymn to Tourach',p,'hand');self.add('discard0','Forest',q,'hand');self.add('discard1','Plains',q,'hand')
  if c==17000:self.add('spender','Shock',p,'hand')
  if c==17217:self.add('grave0','Forest',p,'graveyard');self.add('grave1','Shock',q,'graveyard');self.add('grave2','Grizzly Bears',p,'graveyard')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def cost_choice(self,r):
  if self.owner==0 or self.csvid==307:self.emit('choose_target',r,player=self.owner)
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
 def next_turn(self):
  self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current)
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=0
  self.done()
 def run(self):
  p,q,c=self.owner,self.foe,self.csvid;self.current=p;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if c==17000:self.cast_paid('source');self.settle();self.move('source','battlefield')
  else:self.emit('play_land','source',value=1);self.move('source','battlefield')
  self.tapped['source']=0;self.emit('bind_permanent','source',player=p,value=c,index=-1);self.emit('assert_stack',value=0);self.observe('source','tapped',0);self.done()
  if c==307:
   self.emit('assert_counter','source',prop='storage',value=0);self.emit('choose_activation_mode','source',player=p,prop='Exile a creature',color=0,value=1);self.cost_choice('fodder');self.emit('activate','source',value=1);self.emit('require_activation_mode',value=1);self.tapped['source']=1;self.move('fodder','exile');self.emit('assert_stack',value=1);self.emit('assert_counter','source',prop='storage',value=0);self.state();self.settle();self.emit('assert_counter','source',prop='storage',value=1);self.done();self.next_turn();self.next_turn();self.emit('activate','source',value=1);self.wallet[p][0]=1;self.tapped['source']=1;self.emit('assert_stack',value=0);self.emit('assert_counter','source',prop='storage',value=1)
  elif c==3854:
   self.emit('choose_activation_mode','source',player=p,prop='Sac a creature and add BB',color=0,value=0);self.cost_choice('fodder');self.emit('activate','source',value=1);self.emit('require_activation_mode',value=1);self.move('fodder','graveyard');self.wallet[p][1]=2;self.tapped['source']=1;self.emit('assert_stack',value=0)
  elif c==17000:
   self.wallet[p]=[2,0,0,0,0,0];self.fund(p,self.wallet[p]);self.emit('choose_color',player=p,value=4);self.emit('activate','source',value=1);self.wallet[p]=[0,0,0,0,1,0];self.tapped['source']=1;self.emit('assert_stack',value=0)
  else:
   self.wallet[p]=[2,0,0,0,0,0];self.fund(p,self.wallet[p]);self.emit('choose_activation_mode','source',player=p,prop='Sac a desert and exile graveyards',color=0,value=1);self.cost_choice('source');self.emit('activate','source',value=1);self.emit('require_activation_mode',value=1);self.wallet[p]=list(ZERO);self.move('source','graveyard');self.emit('require_card','source',prop='in_play',value=0);self.emit('assert_stack',value=1);self.state();self.settle()
   for r,o in list(self.objects.items()):
    if o['zone']=='graveyard':self.move(r,'exile')
   self.done();return
  self.mana('assert_mana',p,self.wallet[p]);self.observe('source','tapped',1);self.done()
  # Spend only the mana actually produced, without replacing its pool.
  if c in (3854,17000):self.emit('choose_player',player=p,value=q)
  self.emit('cast','spender',value=1);self.move('spender','stack');self.wallet[p]=list(ZERO);self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.settle()
  if c==307:self.move('spender','battlefield');self.tapped['spender']=0
  else:
   self.move('spender','graveyard')
   if c==17000:self.life[q]-=2
   else:
    for r in ('discard0','discard1'):self.move(r,'graveyard')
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
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=['Transport pilot only: real source cast or land play, exact2 mana fees when printed, actual creature exile/sacrifice or self-Desert sacrifice as costs. Pending versus immediate mana distinguishes resource costs from storage or all-graveyard resolution effects. Produced C/BB/R is actually spent on Map/Hymn/Shock without pool replacement. Correct storage retention, source/creature zones, life, all physical owner zones and ordered libraries remain independent. Named-mode guards stop unavailable-mode bugs before unexecuted costs or effects are claimed.'],untested_components=['Whole pinned sources require full matrices before enrollment. City AI creature admission, zero/multiple storage and mana modes; Tower ordinary C, alternate sacrifice targets and legendary lifecycle; Pyramid actual3-use brick threshold and3-mana mode (no current brick observer alias); Grounds ordinary C, other Desert costs and graveyard responses. No unoffered input or H may be Known.'])))
 return out


_PilotBoard=Board
class PyramidLimitBoard(_PilotBoard):
 def build(self):
  super().build();self.add('spender1','Shock',self.owner,'hand');self.add('spender2','Shock',self.owner,'hand');self.add('triple_spender','Ball Lightning',self.owner,'hand')
 def run(self):
  super().run();p,q=self.owner,self.foe
  for i in (1,2):
   self.next_turn();self.next_turn();self.wallet[p]=[2,0,0,0,0,0];self.fund(p,self.wallet[p]);self.emit('choose_color',player=p,value=4);self.emit('activate','source',value=1);self.tapped['source']=1;self.wallet[p]=[0,0,0,0,1,0];self.emit('assert_stack',value=0);self.mana('assert_mana',p,self.wallet[p]);self.observe('source','tapped',1);self.done();self.emit('choose_player',player=p,value=q);self.emit('cast',f'spender{i}',value=1);self.move(f'spender{i}','stack');self.wallet[p]=list(ZERO);self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.settle();self.move(f'spender{i}','graveyard');self.life[q]-=2;self.done()
  self.next_turn();self.next_turn();self.wallet[p]=[3,0,0,0,0,0];self.fund(p,self.wallet[p]);self.emit('choose_activation_mode','source',player=p,prop='Get 3 mana',color=4,value=0);self.emit('choose_color',player=p,value=4);self.emit('activate','source',value=1);self.emit('require_activation_mode',value=1);self.wallet[p][4]=3;self.tapped['source']=1;self.emit('assert_stack',value=0);self.mana('assert_mana',p,self.wallet[p]);self.done();self.emit('cast','triple_spender',value=1);self.move('triple_spender','stack');self.wallet[p][4]=0;self.emit('assert_stack',value=1);self.mana('assert_mana',p,self.wallet[p]);self.settle();self.move('triple_spender','battlefield');self.tapped['triple_spender']=0;self.done()
def variants(s):return [f'{k}_{p}' for k in MODES+(('brick_three',) if s['csvid']==17000 else ()) for p in (0,1)]
def Board(c,name,mode,owner,rows,oracle):return (PyramidLimitBoard if mode=='brick_three' else _PilotBoard)(c,name,mode,owner,rows,oracle)
_Expand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_Expand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if row['_recipe']['variant'].startswith('brick_three_'):
   row['_recipe']['covered_clauses']=['Actual paid Pyramid cast and three distinct real2-mana/T activations, each producingR spent on its own real Shock, across genuine next-own-untap cycles. After the third brick-producing use, the actual Get 3 mana mode is selected with3C held in reserve: activation must be free and immediately produceRRR while preserving all3C. The actual RRR is spent on Ball Lightning without pool replacement, leaving exactly3C. No direct brick counter alias or synthetic counter/history is used.']
   row['_recipe']['untested_components']=['Threshold transport pilot only: full pre-three-mode denial, zero-reserve3-mana, colors, tax, source lifecycle and optional modes still require expansion. Other three resource cards remain original pilots.']
 return out


_BaseBoard=Board
COMMON=('entry','bounce_replay','removed','tax','opposing_turn','tapped_denied')
LAND=('wrong_turn_land','second_land_denied','ordinary_mana')
EXTRA={307:LAND+('zero_mana','two_storage','ability_countered','source_bounced_pending','shroud_cost','indestructible_cost','fresh_cost','foreign_fodder'),3854:LAND+('ordinary_with_creature','no_creature_sac','wrong_cost_type','shroud_cost','indestructible_cost','fresh_cost','foreign_fodder'),17000:('insufficient_cast','countered','one_mana_denied','before_three','zero_reserve','optional_one_after_three','reset_bricks','black','blue','green','white','three_black','three_blue','three_green','three_white'),17217:LAND+('ability_countered','grave_added_pending','grave_removed_pending','empty_graves','other_desert','foreign_desert','one_mana_fallback','source_bounced_other_desert')}
def variants(s):
 modes=MODES+(('brick_three',) if s['csvid']==17000 else ())+COMMON+EXTRA[s['csvid']]
 return [f'{k}_{p}' for k in modes for p in ((0,) if k in ('other_desert','source_bounced_other_desert') else (0,1))]
class ExpandedBoard(_PilotBoard):
 def build(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.storage=0;self.bricks=0
  if c in (307,3854) and not (c==307 and k=='zero_mana' or c==3854 and k in ('ordinary_mana','no_creature_sac')):
   name='Blastoderm' if k=='shroud_cost' else 'Darksteel Myr' if k=='indestructible_cost' else 'Spellbook' if k=='wrong_cost_type' else 'Grizzly Bears';self.add('fodder',name,p,'hand' if k=='fresh_cost' else 'battlefield')
  if k=='foreign_fodder':self.add('foreign','Hill Giant',q,'battlefield')
  if k=='two_storage':self.add('fodder2','Hill Giant',p,'battlefield');self.add('spender','Mind Stone',p,'hand')
  if c==17000 and k in ('before_three','zero_reserve','optional_one_after_three','reset_bricks','three_black','three_blue','three_green','three_white'):
   for i in range(3):self.add(f'spender{i}','Shock',p,'hand')
   if k in ('zero_reserve','optional_one_after_three'):self.add('triple_spender','Ball Lightning',p,'hand')
   if k=='optional_one_after_three':self.add('mixed_spender','Incinerate',p,'hand')
  if c==17217 and k!='empty_graves':
   for r,n,seat in (('grave0','Forest',p),('grave1','Shock',q),('grave2','Grizzly Bears',p),('grave3','Spellbook',q),('grave4','Fervor',p)):self.add(r,n,seat,'graveyard')
  if k in ('other_desert','source_bounced_other_desert','foreign_desert'):self.add('other_desert','Desert',q if k=='foreign_desert' else p,'battlefield')
  if k in ('bounce_replay','source_bounced_pending','source_bounced_other_desert','reset_bricks'):self.add('answer','Boomerang',q if k.startswith('source_bounced') else p,'hand')
  if k=='removed':self.add('answer','Shatter' if c==17000 else 'Stone Rain',p,'hand')
  if k=='ability_countered':self.add('answer','Voidslime',q,'hand')
  if k=='grave_added_pending':self.add('answer','Shock',q,'hand')
  if k=='grave_removed_pending':self.add('crypt',"Tormod's Crypt",q,'battlefield')
  if k=='countered':self.add('counter','Counterspell',q,'hand')
  if k=='tax':self.add('taxer','Suppression Field',p,'hand')
  if k=='tapped_denied':self.add('carrier','Icy Manipulator',q,'battlefield')
  if k=='second_land_denied':self.add('second','Forest',p,'hand')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def state(self):
  super().state()
  if self.objects['source']['zone']=='battlefield':
   self.observe('source','tapped',self.tapped['source'])
   if self.csvid==307:self.emit('assert_counter','source',prop='storage',value=self.storage)
 def opening(self):
  self.current=self.owner;self.emit('turn',player=self.current);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
 def entry(self):
  p,c=self.owner,self.csvid
  if c==17000:self.cast_paid('source');self.settle();self.move('source','battlefield')
  else:self.emit('play_land','source',value=1);self.move('source','battlefield')
  self.storage=0;self.bricks=0;self.tapped['source']=0;self.emit('bind_permanent','source',player=p,value=c,index=-1);self.emit('assert_stack',value=0);self.done()
 def own_next(self):self.next_turn();self.next_turn()
 def bounce(self):
  self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard');self.move('source','hand');self.emit('bind_hand','source',player=self.owner,value=self.csvid,index=-1);self.done()
 def tap_source(self):
  q=self.foe;self.wallet[q]=[1,0,0,0,0,0];self.fund(q,self.wallet[q]);self.emit('choose_target','source',player=q);self.emit('activate','carrier',value=1);self.wallet[q]=list(ZERO);self.tapped['carrier']=1;self.emit('assert_stack',value=1);self.mana('assert_mana',q);self.settle();self.tapped['source']=1;self.done()
 def city_store(self,r='fodder'):
  p,k=self.owner,self.mode;self.wallet[p]=[2 if k=='tax' else 0,0,0,0,0,0];self.fund(p,self.wallet[p]);self.emit('choose_activation_mode','source',player=p,prop='Exile a creature',color=0,value=1);self.cost_choice(r);self.emit('activate','source',value=1);self.emit('require_activation_mode',value=1);self.wallet[p]=list(ZERO);self.move(r,'exile');self.tapped['source']=1;self.stack=1;self.emit('assert_stack',value=1);self.state();self.emit('assert_choices_consumed')
  if k in ('ability_countered','source_bounced_pending'):
   self.cast_paid('answer',targets=('source',) if k=='source_bounced_pending' else ());self.settle();self.move('answer','graveyard')
   if k=='source_bounced_pending':self.move('source','hand');self.emit('bind_hand','source',player=p,value=self.csvid,index=-1)
  else:self.settle()
  if k!='ability_countered' and self.objects['source']['zone']=='battlefield':self.storage+=1
  self.done()
 def produce_city(self):
  self.emit('activate','source',value=1);self.tapped['source']=1;self.wallet[self.owner][0]+=self.storage;self.emit('require_card','source',prop='tapped',value=1);self.emit('assert_stack',value=0);self.done()
 def tower(self,ordinary=False,fallback=False):
  p=self.owner
  if fallback:self.emit('choose_activation_mode','source',player=p,prop='Sac a creature and add BB',color=0,value=0)
  elif 'fodder' in self.objects:self.emit('choose_activation_mode','source',player=p,prop='Add 1' if ordinary else 'Sac a creature and add BB',color=0,value=0)
  if not ordinary and not fallback:self.cost_choice('fodder')
  self.emit('activate','source',value=1)
  if fallback or 'fodder' in self.objects:self.emit('require_activation_mode',value=0 if fallback else 1)
  self.tapped['source']=1;self.wallet[p][0 if ordinary or fallback else 1]+=1 if ordinary or fallback else 2
  if not ordinary and not fallback:self.move('fodder','graveyard')
  self.emit('assert_stack',value=0);self.done()
 def pyramid_one(self,color=4,*,short=False,request_three=False):
  p=self.owner;fund=1 if short else 3 if request_three else 2;self.wallet[p]=[fund,0,0,0,0,0];self.fund(p,self.wallet[p]);intent=p==0 or short or self.mode=='tax'
  if intent:self.emit('choose_activation_mode','source',player=p,prop='Get 3 mana' if request_three else 'Get 1 Mana',color=color,value=0)
  self.emit('choose_color',player=p,value=color);self.emit('activate','source',value=0 if short else 1)
  if intent:self.emit('require_activation_mode',value=0)
  if short:self.emit('require_card','source',prop='tapped',value=0)
  else:self.tapped['source']=1;self.wallet[p][0]-=2;self.wallet[p][color]+=1;self.bricks+=1;self.emit('require_card','source',prop='tapped',value=1)
  self.emit('assert_stack',value=0);self.done()
 def spend(self,r,kind='shock'):
  p=self.owner
  if kind in ('shock','incinerate'):self.emit('choose_player',player=p,value=self.foe)
  self.emit('cast',r,value=1);self.move(r,'stack');self.wallet[p]=list(ZERO);self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.settle()
  if kind in ('shock','incinerate'):self.move(r,'graveyard');self.life[self.foe]-=2 if kind=='shock' else 3
  else:self.move(r,'battlefield');self.tapped[r]=0
  self.done()
 def grow_pyramid(self,count=3):
  for i in range(count):
   if i:self.own_next()
   self.pyramid_one();self.spend(f'spender{i}')
 def pyramid_three(self,color=4,*,reserve=True):
  p=self.owner;self.wallet[p]=[3 if reserve else 0,0,0,0,0,0];self.fund(p,self.wallet[p]);self.emit('choose_activation_mode','source',player=p,prop='Get 3 mana',color=color,value=0);self.emit('choose_color',player=p,value=color);self.emit('activate','source',value=1);self.emit('require_activation_mode',value=1 if reserve or p==1 else 0);self.tapped['source']=1;self.wallet[p][color]+=3;self.emit('assert_stack',value=0);self.done()
 def grounds(self):
  p,k=self.owner,self.mode;fee=4 if k=='tax' else 2;self.wallet[p]=[fee,0,0,0,0,0];self.fund(p,self.wallet[p]);cost='other_desert' if k in ('other_desert','source_bounced_other_desert') else 'source';self.emit('choose_activation_mode','source',player=p,prop='Sac a desert and exile graveyards',color=0,value=1);self.cost_choice(cost);self.emit('activate','source',value=1);self.emit('require_activation_mode',value=1);self.wallet[p]=list(ZERO);self.tapped['source']=1;self.move(cost,'graveyard');self.stack=1
  if cost=='source':self.emit('require_card','source',prop='in_play',value=0)
  self.emit('assert_stack',value=1);self.state();self.emit('assert_choices_consumed')
  if k in ('ability_countered','grave_added_pending','source_bounced_other_desert'):
   self.cast_paid('answer',targets=('source',) if k=='source_bounced_other_desert' else (),player_target=p if k=='grave_added_pending' else None);self.settle();self.move('answer','graveyard')
   if k=='grave_added_pending':self.life[p]-=2
   if k=='source_bounced_other_desert':self.move('source','hand');self.emit('bind_hand','source',player=p,value=self.csvid,index=-1)
  elif k=='grave_removed_pending':
   self.emit('choose_player',player=self.foe,value=p);self.emit('activate','crypt',value=1);self.move('crypt','graveyard');self.emit('assert_stack',value=2);self.state();self.settle()
  else:self.settle()
  if k!='ability_countered':
   for r,o in list(self.objects.items()):
    if o['zone']=='graveyard':self.move(r,'exile')
  self.done()
 def run(self):
  p,c,k=self.owner,self.csvid,self.mode;self.opening()
  if k=='wrong_turn_land':self.current=self.foe;self.emit('turn',player=self.current);self.emit('play_land','source',value=0);self.emit('require_card','source',prop='in_hand',value=1);self.done();return
  if k=='insufficient_cast':self.emit('cast','source',value=0);self.emit('require_card','source',prop='in_hand',value=1);self.done();return
  if k=='countered':self.cast_paid('source');self.cast_paid('counter',response=True);self.settle(response=True);self.move('source','graveyard');self.move('counter','graveyard');self.done();return
  self.entry()
  if k=='entry':return
  if k=='second_land_denied':self.emit('play_land','second',value=0);self.emit('require_card','second',prop='in_hand',value=1);self.done();return
  if k=='removed':self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard');self.move('source','graveyard');self.done();return
  if k=='bounce_replay':
   self.bounce()
   if c!=17000:self.own_next()
   self.entry()
  if k=='tax':self.cast_paid('taxer');self.settle();self.move('taxer','battlefield');self.tapped['taxer']=0;self.done()
  if k=='opposing_turn':self.next_turn()
  if k=='fresh_cost':self.cast_paid('fodder');self.settle();self.move('fodder','battlefield');self.tapped['fodder']=0;self.emit('bind_permanent','fodder',player=p,value=self.rows['Grizzly Bears']['csvid'],index=-1);self.observe('fodder','sick',1);self.done()
  if k=='tapped_denied':
   self.tap_source();self.wallet[p]=[2 if c in (17000,17217) else 0,0,0,0,0,0];self.fund(p,self.wallet[p]);self.emit('activate','source',value=0);self.done();return
  if c==307:
   if k=='zero_mana':self.produce_city();return
   self.city_store()
   if k in ('ability_countered','source_bounced_pending'):return
   if k=='two_storage':self.own_next();self.city_store('fodder2')
   self.own_next();self.produce_city()
   if k=='two_storage':self.spend('spender','artifact')
   return
  if c==3854:self.tower(ordinary=k in ('ordinary_mana','ordinary_with_creature'),fallback=k in ('no_creature_sac','wrong_cost_type'));return
  if c==17217:
   if k in ('ordinary_mana','one_mana_fallback'):
    self.wallet[p]=[1 if k=='one_mana_fallback' else 0,0,0,0,0,0];self.fund(p,self.wallet[p])
    if k=='one_mana_fallback':self.emit('choose_activation_mode','source',player=p,prop='Sac a desert and exile graveyards',color=0,value=1)
    self.emit('activate','source',value=1)
    if k=='one_mana_fallback':self.emit('require_activation_mode',value=0)
    self.wallet[p][0]+=1;self.tapped['source']=1;self.emit('assert_stack',value=0);self.done();return
   self.grounds();return
  color={'black':1,'blue':2,'green':3,'white':5,'three_black':1,'three_blue':2,'three_green':3,'three_white':5}.get(k,4)
  if k=='one_mana_denied':self.pyramid_one(short=True);return
  if k in ('before_three','zero_reserve','optional_one_after_three','reset_bricks','three_black','three_blue','three_green','three_white'):
   self.grow_pyramid(2 if k=='before_three' else 3);self.own_next()
   if k=='reset_bricks':self.bounce();self.entry();self.pyramid_one(request_three=True);return
   if k=='before_three':self.pyramid_one(request_three=True);return
   if k=='optional_one_after_three':
    self.wallet[p]=[3,0,0,0,0,0];self.fund(p,self.wallet[p]);self.emit('choose_activation_mode','source',player=p,prop='Get 1 Mana',color=4,value=0);self.emit('choose_color',player=p,value=4);self.emit('activate','source',value=1);self.emit('require_activation_mode',value=1);self.wallet[p]=[1,0,0,0,1,0];self.tapped['source']=1;self.bricks+=1;self.emit('assert_stack',value=0);self.done();self.spend('mixed_spender','incinerate');self.own_next()
   self.pyramid_three(color,reserve=k!='zero_reserve')
   if k in ('zero_reserve','optional_one_after_three'):self.emit('cast','triple_spender',value=1);self.move('triple_spender','stack');self.wallet[p][4]=0;self.emit('assert_stack',value=1);self.mana('assert_mana',p,self.wallet[p]);self.settle();self.move('triple_spender','battlefield');self.tapped['triple_spender']=0;self.done()
   return
  self.pyramid_one(color)
def Board(c,name,mode,owner,rows,oracle):return _BaseBoard(c,name,mode,owner,rows,oracle) if mode in ('paid_cost','brick_three') else ExpandedBoard(c,name,mode,owner,rows,oracle)
_ResourceExpand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_ResourceExpand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if row['_recipe']['variant'].rsplit('_',1)[0] not in ('paid_cost','brick_three'):
   row['_recipe']['covered_clauses']=['Whole pinned resource costs with real source play/cast, source removal/bounce/replay, opposing turn, actual tap denial, exact printed fees and mana-ability tax exception. City costs use actual shrouded/indestructible/fresh/owned creatures; real zero/one/two storage transitions, countered/source-lost activation and retained mana. Tower ordinary C versus actual legal creature sacrifice forBB, missing/wrong-type cost and foreign ownership contrast. Pyramid real paid brick history, all5 output colors, pre-three admission fallback, exact1-mana denial, post-three zero fee/reserve/optional paid1 mode, source reset and real spending. Grounds real self/other Desert cost, foreign Desert exclusion, all graveyard card types, empty/changed graveyards and countered effect. All mana, life, physical zones and ordered libraries remain independent. Fatal guards stop genuine rule bugs before unexecuted tails; no manual counter/history or unoffered input is Known.']
   row['_recipe']['untested_components']=['Matrix runtime pending. Other-Desert selection is explicit only for seat0; seat1 auto cost preferences are not Oracle expectations. Tower legendary-choice transport, source control transfer and stacked resource multipliers remain later work. Brick counter lacks an alias, so real accumulation, threshold, reset and outputs observe its operational value.']
 return out


EXTRA[307]+= ('mana_with_creature',)
_ResourceBoard=Board
class CityManaContrast(ExpandedBoard):
 def run(self):
  self.opening();self.entry();p=self.owner;self.emit('choose_activation_mode','source',player=p,prop='Get mana',color=0,value=0);self.emit('activate','source',value=1);self.emit('require_activation_mode',value=1);self.tapped['source']=1;self.emit('assert_stack',value=0);self.emit('require_card','source',prop='tapped',value=1);self.done()
def Board(c,name,mode,owner,rows,oracle):return CityManaContrast(c,name,mode,owner,rows,oracle) if mode=='mana_with_creature' else _ResourceBoard(c,name,mode,owner,rows,oracle)
