"""Whole pinned characteristic creature size rules."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle
FAMILY='graveyard_creature_size_rules';PREFIX='GraveyardCreatureSizeRulesRecipe';SEED=9050
PROFILE=Path(__file__).parent/'data/graveyard_creature_size_rules_wave9_profiles.json'
IDS={5607:'all_sorcery_graves',5728:'all_land_graves',10305:'all_card_graves',13102:'opponent_creature_bonus'}
MODES=('size_control',)
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,printed_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),effect=IDS[c],printed_keywords=o['keywords'])
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in IDS or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole conditional mana source required')
 return parameters(o,c)
def variants(s):return [f'{k}_{p}' for k in MODES for p in (0,1)]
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
  p,q,c=self.owner,self.foe,self.csvid
  plan=(('grave0','Divination',p),('grave1','Lava Spike',q),('wrong0','Shock',p),('wrong1','Hill Giant',q)) if c==5607 else (('grave0','Forest',p),('grave1','Mountain',q),('grave2','Island',p),('wrong0','Shock',p),('wrong1','Hill Giant',q)) if c==5728 else (('grave0','Grizzly Bears',p),('grave1','Forest',q),('grave2','Shock',p),('grave3','Fervor',q)) if c==10305 else (('grave0','Grizzly Bears',q),('grave1','Hill Giant',q),('own_creature','Darksteel Myr',p),('wrong','Shock',q))
  for r,n,seat in plan:self.add(r,n,seat,'graveyard')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def expected_size(self):
  c=self.csvid
  if c==10305:return sum(o['zone']=='graveyard' for o in self.objects.values())
  kind='Sorcery' if c==5607 else 'Land' if c==5728 else 'Creature'
  return (1 if c==13102 else 0)+sum(o['zone']=='graveyard' and (c!=13102 or o['player']==self.foe) and kind in self.oracle[o['name']]['type_line'] for o in self.objects.values())
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
  if self.objects['source']['zone']=='battlefield':
   for stat in ('power','toughness'):self.observe('source',stat,self.expected_size())
 def run(self):
  p,q,c=self.owner,self.foe,self.csvid;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done();self.cast_paid('source');self.settle();self.move('source','battlefield');self.tapped['source']=0;self.emit('bind_permanent','source',player=p,value=c,index=-1);self.emit('require_card','source',prop='in_play',value=1);self.observe('source','tapped',0)
  if c!=5607:self.observe('source','sick',1)
  self.done()
  if c==5607:
   # Haste is an actual fresh attack, not an implementation sickness flag.
   self.emit('begin_attackers');self.emit('attack','source',value=1);self.tapped['source']=1;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.life[q]-=self.expected_size();self.observe('source','tapped',1);self.done()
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
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=['Transport pilot only: real paid source casts with exact printed mana and physical grave fixtures. Magnivore counts two Sorceries across both graves, excluding Instant/Creature, and immediately attacks with printed haste to deal2 without a fake maturity step. Terravore counts three Lands across both graves, excluding Instant/Creature. Lord counts all four cards across both graves regardless of type. Wight begins with printed1/1 and adds2 for opposing grave Creatures only, excluding own Creature/opposing Instant. Independent expected P/T comes only from pinned Oracle types, ownership and zones. Full fees/pools, life, physical owner zones, ordered libraries, source tap state and both size stats are retained.'],untested_components=['Full matrices required before enrollment: zero/one/many and changed resource counts, card types and current-controller/opponent roles, actual grave additions/removal/return/exile, source lifecycle, zero-toughness deaths, counter/pump layers and printed combat keywords. Terravore trample needs actual excess combat damage; Magnivore haste needs denied/changed-control contrasts. Wight printed1 plus bonus differs from a characteristic*/size setter and must retain its printed base at zero opposing creatures. No size/type/MV/history setter or AI preference is Known.'])))
 return out


_GraveSizePilotBoard=Board
def variants(s):return [f'{k}_{p}' for k in MODES+(('blocker_removed',) if s['csvid'] in (5728,13102) else ()) for p in (0,1)]
class BlockerRemovedBoard(_GraveSizePilotBoard):
 def build(self):super().build();self.add('blocker','Furnace Whelp',self.foe,'battlefield');self.add('answer','Murder',self.owner,'hand')
 def next_turn(self):
  assert self.wallet==[list(ZERO),list(ZERO)]
  self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current)
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=0
  self.done()
 def run(self):
  super().run();self.next_turn();self.next_turn();self.observe('source','sick',0);self.emit('begin_attackers');self.emit('attack','source',value=1);self.tapped['source']=1;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('block','blocker',other='source',value=1);self.emit('advance_combat');self.emit('require_card','source',prop='blocked',value=1)
  self.cast_paid('answer',targets=('blocker',));self.settle();self.move('answer','graveyard');self.move('blocker','graveyard');self.emit('require_card','blocker',prop='in_play',value=0);self.emit('require_card','source',prop='blocked',value=1);self.done();self.emit('combat_damage');self.settle();self.emit('end_combat')
  if self.csvid==5728:self.life[self.foe]-=self.expected_size()
  self.observe('source','damage',0);self.done()

def Board(c,name,mode,owner,rows,oracle):return (BlockerRemovedBoard if mode=='blocker_removed' else _GraveSizePilotBoard)(c,name,mode,owner,rows,oracle)
_GraveSizePilotExpand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_GraveSizePilotExpand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if row['_recipe']['variant'].startswith('blocker_removed_'):
   row['_recipe']['covered_clauses']=['Transport trample/nontrample control after actual paid source cast and next-own maturity. A real opposing2/2 Flying Whelp blocks the attacking source. Actual advance_combat commits blocked1 before a real paid Murder removes the sole blocker in the after-blocking window. Fatal guards observe the blocker gone and source STILL blocked1. Terravore3/3 has trample and no remaining blocker, so all3 combat damage must be assigned to defending player; there is no living blocker to overassign damage to and no autonomous AI allocation expectation. Wight lacks trample, remains blocked and deals0 player damage despite having no blocker now. The dead opposing Whelp really increases Wight from3/3 to4/4; Murder Instant and Creature graves do not change Terravore land count3. Source takes0 damage. Exact paid fees, resource types/roles, P/T, life, physical zones and libraries remain independent.']
   row['_recipe']['untested_components']=['Full four-card matrices remain required. Trample damage with a remaining blocker and optional overassignment is not fixed to an unforced AI preference. Resource counts, source lifecycle and counter/pump layers remain expansion. All8 original BODY/FULL rows stay literal. No fake blocked flag, damage, characteristic or combat history is assigned.']
 return out


_OriginalGraveSizeBoard=Board
COMMON=('insufficient_cast','short_generic','countered','bounce_replay','removed','counter_cleanup','pump_expiry','counter_resource_change','pump_resource_change','pending_resource_added','fresh_attack','control_changed','control_returned','recovery','changed_control_attack')
RESOURCES=('zero','one','many','foreign_only','own_only','mixed_nonmatching','count_not_mv','own_added','opponent_added','opponent_removed','own_removed','both_graves_exiled')
def variants(s):
 c=s['csvid'];modes=MODES+(('blocker_removed',) if c in (5728,13102) else ('extended_blocker_removed',))+COMMON+RESOURCES
 return [f'{k}_{p}' for k in modes for p in (0,1)]
class MatrixBoard(_GraveSizePilotBoard):
 def build(self):
  p,q,c,k=self.owner,self.foe,self.csvid,self.mode;self.counter=0;self.pump=0;self.source_global=False
  plans={5607:[('grave0','Divination',p),('grave1','Lava Spike',q),('wrong0','Shock',p),('wrong1','Hill Giant',q)],5728:[('grave0','Forest',p),('grave1','Mountain',q),('grave2','Island',p),('wrong0','Shock',p),('wrong1','Hill Giant',q)],10305:[('grave0','Grizzly Bears',p),('grave1','Forest',q),('grave2','Shock',p),('grave3','Fervor',q)],13102:[('grave0','Grizzly Bears',q),('grave1','Hill Giant',q),('own_creature','Darksteel Myr',p),('wrong','Shock',q)]}
  plan=plans[c]
  if k=='zero':plan=[]
  elif k=='one':plan=[('grave0','Divination' if c==5607 else 'Forest' if c==5728 else 'Grizzly Bears',q if c==13102 else p)]
  elif k=='many':plan=plan+[('extra0','Regrowth' if c==5607 else 'Plains' if c==5728 else 'Divination' if c==10305 else 'Shivan Dragon',q if c in (5728,13102) else p)]+([('extra1','Stone Rain',q)] if c==5607 else [('extra1','Hedron Crawler',q)] if c==10305 else [])
  elif k in ('foreign_only','own_only'):
   kind='Sorcery' if c==5607 else 'Land' if c==5728 else 'Creature';plan=[(r,n,(q if k=='foreign_only' else p) if c==10305 or kind in self.oracle[n]['type_line'] else seat) for r,n,seat in plan]
  elif k=='mixed_nonmatching':plan=[('wrong0','Shock',p),('wrong1','Hill Giant',q)]+([('wrong2','Forest',p)] if c in (10305,13102) else [])
  elif k=='count_not_mv':plan=[('grave0','Wrath of God',p),('grave1','Regrowth',q)] if c==5607 else [('grave0','Darksteel Citadel',p),('grave1','Blinkmoth Well',q),('grave2','Forest',p)] if c==5728 else [('grave0','Darksteel Myr',p),('grave1','Darksteel Citadel',q),('grave2','Suppression Field',p),('grave3','Inspiration',q)] if c==10305 else [('grave0','Grizzly Bears',q),('grave1','Shivan Dragon',q),('own_creature','Darksteel Myr',p)]
  for r,n,seat in plan:self.add(r,n,seat,'graveyard')
  if k in ('own_added','opponent_added'):
   caster=p if k=='own_added' else q;self.add('addition','Lava Spike' if c==5607 else 'Forest' if c==5728 else 'Shock' if c==10305 else 'Grizzly Bears',caster,'hand')
   if c in (5728,13102):self.add('answer','Stone Rain' if c==5728 else 'Murder',1-caster,'hand')
  if k=='pending_resource_added':self.add('addition','Shock',p,'hand')
  if k in ('opponent_removed','own_removed','counter_resource_change','pump_resource_change'):self.add('crypt',"Tormod's Crypt",p if c==13102 and k.endswith('resource_change') else q,'battlefield')
  if k=='both_graves_exiled':self.add('crypt0',"Tormod's Crypt",p,'battlefield');self.add('crypt1',"Tormod's Crypt",q,'battlefield')
  if k in ('counter_cleanup','counter_resource_change'):self.add('layer','Burst of Strength',p,'hand')
  if k in ('pump_expiry','pump_resource_change'):self.add('layer','Giant Growth',p,'hand')
  if k=='bounce_replay':self.add('answer','Boomerang',q,'hand')
  if k=='removed':self.add('answer','Murder',q,'hand')
  if k=='countered':self.add('counter','Counterspell',q,'hand')
  if k=='extended_blocker_removed':self.add('blocker','Furnace Whelp',q,'battlefield');self.add('answer','Murder',p,'hand')
  if k in ('control_changed','control_returned','changed_control_attack'):self.add('answer','Control Magic',q,'hand')
  if k=='control_returned':self.add('restore','Disenchant',p,'hand')
  if k=='recovery':self.add('answer','Regrowth',p,'hand')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def expected_size(self):
  c=self.csvid;controller=self.objects['source']['player']
  if c==10305:return sum(o['zone']=='graveyard' for o in self.objects.values())
  kind='Sorcery' if c==5607 else 'Land' if c==5728 else 'Creature'
  return (1 if c==13102 else 0)+sum(o['zone']=='graveyard' and (c!=13102 or o['player']==1-controller) and kind in self.oracle[o['name']]['type_line'] for o in self.objects.values())
 def total(self):return self.expected_size()+self.counter+self.pump
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
  if self.objects['source']['zone']=='battlefield':
   for prop,value in (('power',self.total()),('toughness',self.total()),('tapped',self.tapped['source']),('plus1_counters',self.counter)):
    if self.source_global:self.emit('assert_matching_permanents',player=self.objects['source']['player'],prop=prop,index=self.csvid,value=value)
    else:self.observe('source',prop,value)
 def opening(self):
  self.current=self.owner;self.emit('turn',player=self.current);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
 def death_check(self):
  if self.objects['source']['zone']=='battlefield' and self.total()<=0:self.move('source','graveyard');self.emit('require_card','source',prop='in_play',value=0)
  elif self.objects['source']['zone']=='battlefield' and not self.source_global:self.emit('require_card','source',prop='in_play',value=1)
 def enter_source(self):
  self.move('source','battlefield');self.tapped['source']=0;self.counter=0;self.pump=0;self.death_check()
  if self.objects['source']['zone']=='battlefield':
   self.emit('bind_permanent','source',player=self.objects['source']['player'],value=self.csvid,index=-1)
   if self.csvid!=5607:self.observe('source','sick',1)
  self.done()
 def cast_source(self):self.cast_paid('source');self.settle();self.enter_source()
 def next_turn(self):
  assert self.wallet==[list(ZERO),list(ZERO)]
  self.emit('advance_turn');self.current=1-self.current;self.pump=0;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current)
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=0
  self.death_check();self.done()
 def crypt(self,r,target):
  caster=self.objects[r]['player'];self.emit('choose_player',player=caster,value=target);self.emit('activate',r,value=1);self.move(r,'graveyard');self.emit('assert_stack',value=1);self.state();self.emit('assert_choices_consumed');self.settle()
  for ref,o in list(self.objects.items()):
   if o['zone']=='graveyard' and o['player']==target:self.move(ref,'exile')
  self.death_check();self.done()
 def add_resource(self):
  p,c=self.owner,self.csvid;caster=self.objects['addition']['player']
  if caster!=p:self.next_turn()
  if c==5728:self.emit('play_land','addition',value=1);self.move('addition','battlefield');self.tapped['addition']=0
  else:
   self.cast_paid('addition',player_target=1-caster if c in (5607,10305) else None);self.settle()
   if c in (5607,10305):self.move('addition','graveyard');self.life[1-caster]-=3 if c==5607 else 2
   else:self.move('addition','battlefield');self.tapped['addition']=0
  if c in (5728,13102):self.emit('bind_permanent','addition',player=caster,value=self.rows[self.objects['addition']['name']]['csvid'],index=-1)
  self.done()
  if c in (5728,13102):
   if c==5728:self.next_turn()
   self.cast_paid('answer',targets=('addition',));self.settle();self.move('addition','graveyard');self.move('answer','graveyard');self.done()
 def layer(self):
  self.cast_paid('layer',targets=('source',));self.settle();self.move('layer','graveyard')
  if self.objects['layer']['name']=='Burst of Strength':self.counter+=1;self.tapped['source']=0
  else:self.pump+=3
  self.done()
 def attack(self,accepted=True):
  self.emit('begin_attackers');self.emit('attack','source',value=int(accepted));self.emit('require_card','source',prop='attacking',value=int(accepted));self.tapped['source']=int(accepted);self.emit('finish_attackers');self.settle()
  if accepted:self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.life[1-self.objects['source']['player']]-=self.total()
  self.done()
 def blocker_removed(self):
  self.next_turn();self.next_turn();self.emit('begin_attackers');self.emit('attack','source',value=1);self.tapped['source']=1;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('block','blocker',other='source',value=1);self.emit('advance_combat');self.emit('require_card','source',prop='blocked',value=1);self.cast_paid('answer',targets=('blocker',));self.settle();self.move('answer','graveyard');self.move('blocker','graveyard');self.emit('require_card','source',prop='blocked',value=1);self.done();self.emit('combat_damage');self.settle();self.emit('end_combat');self.done()
 def control(self):
  self.next_turn();self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','battlefield');self.tapped['answer']=0;self.objects['source']['player']=self.foe;self.source_global=True;self.done()
  if self.mode=='control_returned':self.cast_paid('restore',targets=('answer',));self.settle();self.move('restore','graveyard');self.move('answer','graveyard');self.objects['source']['player']=self.owner;self.done()
  if self.mode=='changed_control_attack':
   self.emit('bind_permanent','source',player=self.foe,value=self.csvid,index=-1);self.source_global=False;self.attack(self.csvid==5607)
 def recover(self):
  r='own_creature' if self.csvid==13102 else 'grave0';self.emit('choose_zone_card',player=self.owner,value=self.rows[self.objects[r]['name']]['csvid']);self.cast_paid('answer');self.settle();self.move('answer','graveyard');self.move(r,'hand');self.done()
 def run(self):
  p,q,c,k=self.owner,self.foe,self.csvid,self.mode;self.opening()
  if k in ('insufficient_cast','short_generic'):
   self.wallet[p]=self.cost('source');self.wallet[p][0 if k=='short_generic' else next(i for i in range(1,6) if self.wallet[p][i])]-=1;self.fund(p,self.wallet[p]);self.emit('cast','source',value=0);self.emit('require_card','source',prop='in_hand',value=1);self.done();return
  if k=='countered':self.cast_paid('source');self.cast_paid('counter',response=True);self.settle(response=True);self.move('source','graveyard');self.move('counter','graveyard');self.done();return
  if k=='pending_resource_added':self.cast_paid('source');self.cast_paid('addition',response=True,player_target=q);self.settle(response=True);self.move('addition','graveyard');self.life[q]-=2;self.enter_source();return
  self.cast_source()
  if self.objects['source']['zone']!='battlefield':return
  if k in ('zero','one','many','foreign_only','own_only','mixed_nonmatching','count_not_mv'):return
  if k in ('own_added','opponent_added'):self.add_resource();return
  if k in ('opponent_removed','own_removed'):self.crypt('crypt',q if k=='opponent_removed' else p);return
  if k=='both_graves_exiled':self.crypt('crypt0',p);self.crypt('crypt1',q);return
  if k in ('counter_cleanup','pump_expiry','counter_resource_change','pump_resource_change'):
   self.layer()
   if k.endswith('resource_change'):self.crypt('crypt',q if c==13102 else p);return
   self.emit('cleanup');self.emit('refresh');self.pump=0;self.death_check();self.done();return
  if k=='removed':self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard');self.move('source','graveyard');self.done();return
  if k=='bounce_replay':self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard');self.move('source','hand');self.emit('bind_hand','source',player=p,value=c,index=-1);self.done();self.cast_source();return
  if k=='fresh_attack':self.attack(c==5607);return
  if k=='extended_blocker_removed':self.blocker_removed();return
  if k in ('control_changed','control_returned','changed_control_attack'):self.control();return
  if k=='recovery':self.recover();return

def Board(c,name,mode,owner,rows,oracle):return _OriginalGraveSizeBoard(c,name,mode,owner,rows,oracle) if mode in MODES+('blocker_removed',) else MatrixBoard(c,name,mode,owner,rows,oracle)
_GraveMatrixExpand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_GraveMatrixExpand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if row['_recipe']['variant'].rsplit('_',1)[0] not in MODES+('blocker_removed',):
   row['_recipe']['covered_clauses']=['Whole pinned grave-size rules with independent Sorcery/Land/all-card versus opposing-Creature counts, Wight printed1/1, zero/one/many, own/foreign, nonmatching types, dual types and mana-value contrasts. Actual paid casts/shortfalls/countering/source removal/bounce/replay; real spells, land plays, destruction, grave exile/recovery, current-controller and Aura-return effects, and answer-spell chronology. Actual counter and temporary pump layers, changing resources while buffed and cleanup. Actual fresh/changed-controller haste attack versus denial without haste; still-blocked after sole blocker removal, mandatory trample versus no player damage for nontrample. No direct size/type/history/blocked/damage setter; exact mana, life, counters/P/T/tap state, physical owner zones and ordered libraries.']
   row['_recipe']['untested_components']=['Trample with a remaining living blocker and optional overassignment is outside qualified allocation scope; no unforced AI preference is Oracle. Multiple same-name sources, arbitrary type exchanges, replacements and multiplayer remain later work. Control changes use global matching observations and exact zones until an actual attack requires rebind. All12 original BODY/FULL rows remain literal; no H, unused input or raw availability result is Known.']
 return out
