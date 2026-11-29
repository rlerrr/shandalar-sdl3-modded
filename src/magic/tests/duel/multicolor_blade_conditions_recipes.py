"""Whole pinned characteristic creature size rules."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle
FAMILY='multicolor_blade_conditions';PREFIX='MulticolorBladeConditionsRecipe';SEED=9151
PROFILE=Path(__file__).parent/'data/multicolor_blade_conditions_wave9_profiles.json'
IDS={10285:'other_multicolor_deathtouch',10294:'other_multicolor_haste',10322:'other_multicolor_shroud'}
MODES=('condition',)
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








import re
class Board(Ledger):
 def build(self):
  self.add('enabler','Rhox War Monk',self.owner,'battlefield')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def cost(self,r):
  o=self.oracle[self.objects[r]['name']]
  if r=='source':
   first,alternate,fixed=re.fullmatch(r'{([BUGRW])/([BUGRW])}{([BUGRW])}',o['mana_cost']).groups();assert first!=fixed and alternate!=fixed;pool=list(ZERO);colors={'B':1,'U':2,'G':3,'R':4,'W':5};pool[colors[first]]+=1;pool[colors[fixed]]+=1;return pool
  return cost_from_oracle(o)
 def stats(self):
  o=self.oracle[self.name];enabled=self.objects['enabler']['zone']=='battlefield' and self.objects['enabler']['player']==self.owner
  return int(o['power'])+int(enabled),int(o['toughness'])+int(enabled)
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
  if self.objects['source']['zone']=='battlefield':
   power,toughness=self.stats();self.observe('source','power',power);self.observe('source','toughness',toughness);self.observe('source','tapped',self.tapped['source'])
 def run(self):
  p,q,c=self.owner,self.foe,self.csvid;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done();self.cast_paid('source');self.settle();self.move('source','battlefield');self.tapped['source']=0;self.emit('bind_permanent','source',player=p,value=c,index=-1);self.emit('require_card','source',prop='in_play',value=1)
  if c!=10294:self.observe('source','sick',1)
  self.done()
  if c==10294:
   self.emit('begin_attackers');self.emit('attack','source',value=1);self.tapped['source']=1;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.life[q]-=3;self.done()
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
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=['Transport pilots only: actual paid source cast through the first printed hybrid color plus the fixed color, with alternate hybrid color unavailable. Grixis paysUB, Jund paysBR, Naya paysRG. An actual own Rhox battlefield fixture is another multicolored permanent; each source must be printed2/1 plus1/1 =3/2. Jund actually attacks fresh under its conditional haste and deals3 with no fake maturity step. Exact pools/life, whole Oracle/registry pins, owner physical zones, tap state and libraries remain independent. Naya is never targeted while its shroud is enabled.'],untested_components=['Full matrices required before enrollment: absent/foreign/mono/self enablers, condition changes/control/lifecycle, alternate hybrid path, printed conditional deathtouch/shroud combat or targeting and lost/restored haste, counters/pump layers when legal. No illegal shroud target plan or unforced AI preference is Known. Original four-card cohort and its16-case pilot remain frozen and disjoint; this is the explicit supplemental three-card lane.'])))
 return out

# Successor matrices; all previously sealed pilot rows retain their literal FULL.
_MatrixPilotBoard=Board
_MatrixPilotExpand=expand
_MATRIX_OLD={c:tuple(variants({'csvid':c})) for c in IDS}
_COMMON_MATRIX=('absent','foreign','wrong_kind','many','enabler_hand','enabler_grave','enabler_tapped','enabler_cast','enabler_bounce_replay','source_bounce_replay','source_countered','short_color','pump_expiry','counter_layer','enabler_control_return')
_MATRIX_MODES={c:_COMMON_MATRIX for c in IDS}
for _c in IDS:
 if _c in (10242,10285,10294,10322):_MATRIX_MODES[_c]+=('alternate_hybrid',)
 if _c in (6857,10242):_MATRIX_MODES[_c]+=('keyword_absent','keyword_removed','keyword_restored')
 if _c==6857:_MATRIX_MODES[_c]+=('equip_other','equipment_destroyed','equipment_bounced')
 if _c==12653:_MATRIX_MODES[_c]+=('vigilance_absent','vigilance_restored','short_generic')
 if _c==10285:_MATRIX_MODES[_c]+=('deathtouch','deathtouch_absent','deathtouch_removed','deathtouch_restored')
 if _c==10294:_MATRIX_MODES[_c]+=('haste_absent','haste_removed','haste_restored')
 if _c==10322:_MATRIX_MODES[_c]+=('shroud_late','shroud_mono','shroud_removed','shroud_restored')

def variants(s):return list(_MATRIX_OLD[s['csvid']])+[f'{k}_{p}' for k in _MATRIX_MODES[s['csvid']] for p in (0,1)]

class ConditionMatrixBoard(Ledger):
 def build(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe
  self.equipped=False;self.counter_bonus=0;self.pump_bonus=0
  absent=k in ('absent','keyword_absent','vigilance_absent','deathtouch_absent','haste_absent','shroud_late','shroud_mono','pump_expiry','counter_layer')
  enabler='Bonesplitter' if c==6857 else 'Spellbook' if c==10129 else 'Azorius Guildgate' if c==12653 else 'Rhox War Monk'
  if k=='wrong_kind':enabler='Grizzly Bears' if c!=12653 else 'Plains'
  zone='hand' if absent or k in ('enabler_hand','enabler_cast') or c==6857 else 'graveyard' if k=='enabler_grave' else 'battlefield'
  if c==6857 and k=='enabler_grave':zone='graveyard'
  seat=q if k=='foreign' else p
  if c==6857 and k=='foreign':zone='battlefield'
  self.add('enabler',enabler,seat,zone)
  if zone=='battlefield':self.tapped['enabler']=int(k=='enabler_tapped' or enabler=='Azorius Guildgate')
  if k=='many':self.add('extra_enabler','Spellbook' if c==6857 else enabler,p,'battlefield');self.tapped['extra_enabler']=int(enabler=='Azorius Guildgate')
  if k in ('enabler_bounce_replay','keyword_removed','keyword_restored','vigilance_restored','deathtouch_removed','deathtouch_restored','haste_removed','haste_restored','shroud_removed','shroud_restored','equipment_bounced'):
   self.add('answer','Boomerang',q,'hand')
  if k=='source_bounce_replay':self.add('answer','Boomerang',q,'hand')
  if k=='source_countered':self.add('counter','Counterspell',q,'hand')
  if k in ('pump_expiry','counter_layer'):self.add('layer','Giant Growth' if k=='pump_expiry' else 'Burst of Strength',p,'hand')
  if k=='enabler_control_return':self.add('theft','Confiscate',q,'hand');self.add('return','Disenchant',p,'hand')
  if k=='equipment_destroyed':self.add('answer','Disenchant',q,'hand')
  if k=='equip_other':self.add('recipient','Grizzly Bears',p,'battlefield')
  if k in ('keyword_absent','keyword_removed','keyword_restored'):self.add('blocker','Hill Giant',q,'battlefield')
  if k.startswith('deathtouch'):self.add('blocker','Wall of Tanglecord',q,'battlefield')
  if c==10322 and k in ('shroud_late','shroud_mono','pump_expiry','counter_layer'):
   self.add('flash','Ashcoat Bear' if k=='shroud_mono' else 'Fleetfeather Cockatrice',p,'hand')
  if c==10322 and k.startswith('shroud'):self.add('kill','Murder',q,'hand');self.add('own_probe','Giant Growth',p,'hand')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def cost(self,r):
  import re
  o=self.oracle[self.objects[r]['name']]
  if r=='source' and '/' in o['mana_cost']:
   a,b,f=re.fullmatch(r'{([BUGRW])/([BUGRW])}{([BUGRW])}',o['mana_cost']).groups();pool=list(ZERO);colors={'B':1,'U':2,'G':3,'R':4,'W':5};pool[colors[b if self.mode=='alternate_hybrid' else a]]+=1;pool[colors[f]]+=1;return pool
  return list(ZERO) if o['mana_cost']=='{0}' else cost_from_oracle(o)
 def enabled(self):
  if self.csvid==6857:return self.equipped
  for r,o in self.objects.items():
   if r=='source' or o['zone']!='battlefield' or o['player']!=self.objects['source']['player']:continue
   oracle=self.oracle[o['name']]
   if self.csvid==10129 and 'Artifact' in oracle['type_line']:return True
   if self.csvid==12653 and 'Gate' in oracle.get('subtypes',[]) :return True
   if self.csvid==12653 and 'Gate' in oracle['type_line'].split():return True
   if self.csvid not in (10129,12653) and len(oracle['colors'])>1:return True
  return False
 def stats(self):
  o=self.oracle[self.name];b=int(self.enabled() and self.csvid!=12653);layer=self.counter_bonus+self.pump_bonus
  return int(o['power'])+b+layer+2*int(self.equipped),int(o['toughness'])+b+layer
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
  if self.objects['source']['zone']=='battlefield':
   self.emit('require_card','source',prop='in_play',value=1)
   for prop,value in zip(('power','toughness'),self.stats()):self.observe('source',prop,value)
   self.observe('source','tapped',self.tapped['source']);self.observe('source','plus1_counters',self.counter_bonus)
 def next_turn(self):
  assert self.wallet==[list(ZERO),list(ZERO)]
  self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current)
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=0
  self.done()
 def permanent(self,r,*,response=False):
  self.cast_paid(r,response=response);self.settle(response=response);self.move(r,'battlefield');self.tapped[r]=int(self.objects[r]['name']=='Azorius Guildgate');self.emit('bind_permanent',r,player=self.objects[r]['player'],value=self.rows[self.objects[r]['name']]['csvid'],index=-1);self.emit('require_card',r,prop='in_play',value=1);self.done()
 def equip(self,target='source'):
  p=self.owner;self.fund(p,[1,0,0,0,0,0]);self.emit('choose_target',target,player=p);self.emit('activate','enabler',value=1);self.wallet[p]=list(ZERO);self.emit('assert_stack',value=1);self.state();self.emit('assert_choices_consumed');self.settle();self.equipped=target=='source';self.done()
 def bounce(self,r):
  self.cast_paid('answer',targets=(r,));self.settle();self.move('answer','graveyard');self.move(r,'hand')
  if self.csvid==6857:self.equipped=False
  self.done()
 def replay_enabler(self):
  self.emit('bind_hand','enabler',player=self.owner,value=self.rows[self.objects['enabler']['name']]['csvid'],index=-1)
  if self.objects['enabler']['name']=='Azorius Guildgate':
   self.emit('play_land','enabler',value=1);self.move('enabler','battlefield');self.tapped['enabler']=1;self.emit('bind_permanent','enabler',player=self.owner,value=self.rows['Azorius Guildgate']['csvid'],index=-1);self.done()
  else:self.permanent('enabler')
  if self.csvid==6857:self.equip()
 def unblocked(self,*,allowed=True):
  power=self.stats()[0];self.emit('begin_attackers');self.emit('attack','source',value=int(allowed))
  if allowed:self.tapped['source']=int(not (self.csvid==12653 and self.enabled()))
  self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat')
  if allowed:self.life[self.foe]-=power
  self.done()
 def combat(self):
  c=self.csvid;enabled=self.enabled();self.next_turn();self.next_turn();self.observe('source','sick',0);power=self.stats()[0]
  self.emit('begin_attackers');self.emit('attack','source',value=1);self.tapped['source']=1;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('block','blocker',other='source',value=1);self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat')
  if c==10285:
   if enabled:self.move('blocker','graveyard');self.emit('require_card','blocker',prop='in_play',value=0)
   else:self.emit('require_card','blocker',prop='in_play',value=1);self.observe('blocker','damage',power)
   self.observe('source','damage',0)
  elif enabled:
   self.move('blocker','graveyard');self.emit('require_card','blocker',prop='in_play',value=0);self.observe('source','damage',0)
  else:
   self.move('source','graveyard');self.emit('require_card','source',prop='in_play',value=0);self.emit('require_card','blocker',prop='in_play',value=1);self.observe('blocker','damage',power)
  self.done()
 def run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe
  self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if k in ('short_color','short_generic'):
   pool=self.cost('source');pool[0 if k=='short_generic' else next(i for i in range(1,6) if pool[i])]-=1;self.wallet[p]=pool;self.fund(p,pool);self.emit('cast','source',value=0);self.emit('require_card','source',prop='in_hand',value=1);self.done();return
  self.cast_paid('source')
  if k=='source_countered':
   self.cast_paid('counter',response=True);self.settle(response=True);self.move('counter','graveyard');self.move('source','graveyard');self.done();return
  self.settle();self.move('source','battlefield');self.tapped['source']=0;self.emit('bind_permanent','source',player=p,value=c,index=-1);self.done()
  if c==6857 and k not in ('absent','foreign','wrong_kind','enabler_hand','enabler_grave','keyword_absent','short_color','pump_expiry','counter_layer'):
   self.permanent('enabler');self.equip()
  if k=='enabler_cast':
   if c!=6857:self.replay_enabler()
   return
  if k in ('enabler_bounce_replay','keyword_removed','keyword_restored','vigilance_restored','deathtouch_removed','deathtouch_restored','haste_removed','haste_restored','shroud_removed','shroud_restored','equipment_bounced'):
   self.bounce('enabler')
   if k in ('enabler_bounce_replay','keyword_restored','vigilance_restored','deathtouch_restored','haste_restored','shroud_restored','equipment_bounced'):self.replay_enabler()
   if k in ('enabler_bounce_replay','equipment_bounced'):return
  if k=='source_bounce_replay':
   # Naya starts enabled, so remove the enabler first with the same physical answer.
   if c==10322:
    # This mode is built without an active enabler below; no illegal target is queued.
    assert not self.enabled()
   self.bounce('source');self.emit('bind_hand','source',player=p,value=c,index=-1);self.permanent('source');return
  if k in ('pump_expiry','counter_layer'):
   self.cast_paid('layer',targets=('source',));self.settle();self.move('layer','graveyard')
   if k=='pump_expiry':self.pump_bonus=3
   else:self.counter_bonus=1
   self.done()
   if c==10322:self.permanent('flash')
   else:self.replay_enabler()
   self.emit('cleanup');self.pump_bonus=0;self.done();return
  if k=='enabler_control_return':
   self.cast_paid('theft',targets=('enabler',));self.settle();self.move('theft','battlefield');self.tapped['theft']=0;self.objects['enabler']['player']=q;self.emit('bind_permanent','theft',player=q,value=self.rows['Confiscate']['csvid'],index=-1);self.done()
   self.cast_paid('return',targets=('theft',));self.settle();self.move('return','graveyard');self.move('theft','graveyard');self.objects['enabler']['player']=p;self.done();return
  if k=='equip_other':self.equip('recipient');self.observe('recipient','power',4);self.observe('recipient','toughness',2);return
  if k=='equipment_destroyed':self.cast_paid('answer',targets=('enabler',));self.settle();self.move('answer','graveyard');self.move('enabler','graveyard');self.equipped=False;self.done();return
  if k.startswith('keyword') or k.startswith('deathtouch'):self.combat();return
  if k.startswith('vigilance'):self.next_turn();self.next_turn();self.unblocked();return
  if k.startswith('haste'):self.unblocked(allowed=self.enabled());return
  if k in ('shroud_late','shroud_mono'):
   self.cast_paid('kill',targets=('source',));self.cast_paid('flash',response=True);self.settle(response=True);self.move('flash','battlefield');self.tapped['flash']=0;self.move('kill','graveyard')
   if k=='shroud_mono':self.move('source','graveyard');self.emit('require_card','source',prop='in_play',value=0)
   self.done();return
  if k in ('shroud_removed','shroud_restored'):
   # Generic target-definition receipts are supplementary; actual late-target
   # resolution above and actual legal kill after removal carry the clause.
   for r in ('kill','own_probe'):self.emit('can_target_creature',r,other='source',value=int(not self.enabled()))
   if k=='shroud_removed':self.cast_paid('kill',targets=('source',));self.settle();self.move('kill','graveyard');self.move('source','graveyard');self.emit('require_card','source',prop='in_play',value=0);self.done()
   return

# Naya source bounce is only scripted with its condition disabled.
_ConditionMatrixBuild=ConditionMatrixBoard.build
def _matrix_build(self):
 _ConditionMatrixBuild(self)
 if self.csvid==10322 and self.mode=='source_bounce_replay':
  self.objects['enabler']['zone']='hand';self.setup=[(r,p,0 if r=='enabler' else z,i,f) for r,p,z,i,f in self.setup]
ConditionMatrixBoard.build=_matrix_build

def Board(c,name,mode,owner,rows,oracle):return (_MatrixPilotBoard if f'{mode}_{owner}' in _MATRIX_OLD[c] else ConditionMatrixBoard)(c,name,mode,owner,rows,oracle)
def expand(name,c,d,s,selected,rows,oracle):
 out=_MatrixPilotExpand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if row['_recipe']['variant'] not in _MATRIX_OLD[c]:
   row['_recipe']['covered_clauses']=d['oracle_text'].splitlines()+['Independent printed base/conditional/Equipment/counter/temporary layers; actual paid source, enabler, answer and attachment actions. Both seats; actual absent/foreign/wrong-kind/hand/grave/many/tapped enablers, condition addition/removal/replay and controller changes. Exact wallets, physical owner zones, libraries and combat life/damage/tap receipts.']
   row['_recipe']['untested_components']=['Earlier pilot BODY/FULL retained verbatim. No synthetic keyword, attachment, P/T, damage or history mutations. Shroud uses real initially legal Murder followed by actual flash multicolor versus monocolor creature; no illegal targeted action is queued. Supplementary native target-definition probes alone do not qualify a Known. Living-blocker discretionary damage allocation and arbitrary multiplayer remain outside this matrix.']
 return out
