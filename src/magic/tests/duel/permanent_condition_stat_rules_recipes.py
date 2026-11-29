"""Whole pinned characteristic creature size rules."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle
FAMILY='permanent_condition_stat_rules';PREFIX='PermanentConditionStatRulesRecipe';SEED=9052
PROFILE=Path(__file__).parent/'data/permanent_condition_stat_rules_wave9_profiles.json'
IDS={10795:'forest_bonus',1326:'mountain_and_plains',14521:'red_or_white_first_strike',14167:'artifact_trample',16345:'artifact_deathtouch',16382:'artifact_power_flying',16416:'artifact_size',18926:'artifact_power'}
MODES=('condition',)
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,printed_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),effect=IDS[c],printed_keywords=o['keywords'])
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in IDS or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole conditional mana source required')
 return parameters(o,c)
def variants(s):return [f'{k}_{p}' for k in MODES+(("keyword_transport",) if s['csvid'] in (14521,14167,16345,16382) else ()) for p in (0,1)]
def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or d.get('variants')!=variants(s):raise ValueError('Exact whole conditional mana matrix required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for n,p in profiles()[group].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned conditional mana source/witness '+n)








BONUS={10795:(1,2),1326:(2,2),14521:(1,0),14167:(2,0),16345:(1,0),16382:(1,0),16416:(1,1),18926:(1,0)}
class Board(Ledger):
 def build(self):
  c,p,q=self.csvid,self.owner,self.foe
  if c==10795:self.add('enabler','Forest',p,'battlefield')
  elif c==1326:self.add('enabler','Mountain',p,'battlefield');self.add('enabler2','Plains',p,'battlefield')
  else:self.add('enabler','Rhox War Monk' if c==14521 else 'Spellbook',p,'battlefield')
  if self.mode=='keyword_transport':
   self.add('blocker','Wall of Tanglecord' if c==16345 else 'Grizzly Bears' if c==14167 else 'Hill Giant',q,'battlefield')
   if c==14167:self.add('kill','Murder',p,'hand')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def cost(self,r):return cost_from_oracle(self.oracle[self.objects[r]['name']])
 def stats(self):
  o=self.oracle[self.name];a,b=BONUS[self.csvid];return int(o['power'])+a,int(o['toughness'])+b
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
  if self.objects['source']['zone']=='battlefield':
   self.emit('require_card','source',prop='in_play',value=1)
   for prop,v in zip(('power','toughness'),self.stats()):self.observe('source',prop,v)
   self.observe('source','tapped',self.tapped['source'])
 def next_turn(self):
  assert self.wallet==[list(ZERO),list(ZERO)]
  self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current)
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=0
  self.done()
 def run(self):
  p,q,c=self.owner,self.foe,self.csvid;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done();self.cast_paid('source');self.settle();self.move('source','battlefield');self.tapped['source']=0;self.emit('bind_permanent','source',player=p,value=c,index=-1);self.observe('source','sick',1);self.done()
  if self.mode!='keyword_transport':return
  self.next_turn();self.next_turn();self.observe('source','sick',0);self.emit('begin_attackers');self.emit('attack','source',value=1);self.tapped['source']=1;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('block','blocker',other='source',value=int(c!=16382));self.emit('advance_combat')
  if c==14167:
   self.emit('require_card','source',prop='blocked',value=1);self.cast_paid('kill',targets=('blocker',));self.settle();self.move('kill','graveyard');self.move('blocker','graveyard');self.emit('require_card','blocker',prop='in_play',value=0);self.emit('require_card','source',prop='blocked',value=1)
  self.emit('combat_damage');self.settle();self.emit('end_combat');self.emit('require_card','source',prop='in_play',value=1);self.observe('source','damage',0)
  if c in (14521,16345):self.move('blocker','graveyard');self.emit('require_card','blocker',prop='in_play',value=0)
  else:self.life[q]-=self.stats()[0]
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
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=['Positive pilots only. Exact printed cost and base stats plus independently pinned conditional bonuses. Real own artifact, Forest, distinct Mountain/Plains or red/white multicolored enabler. Both actors. Four compound transports: actual first strike into3/3, deathtouch into0/6, flying rejects a ground block, and actual still-blocked trample after paid Murder removes the sole blocker; no optional damage allocation assumed. Exact wallets/life/zones/libraries and source tap/P/T receipts.'],untested_components=['Full absent/foreign/wrong-type/number/self/control/enabler changes, independent Nacatl clauses, dual-type lands, actual source lifecycle and costs, counter/pump layers, and keyword loss/restoration must expand before enrollment. No live coverage yet. No synthetic history/keywords/attachments or raw availability Known.'])))
 return out



# Independent condition matrices; sealed pilot FULL and BODY remain literal.
_PilotConditionBoard=Board
_PilotConditionExpand=expand
_EARLY={c:tuple(variants({'csvid':c})) for c in IDS}
ARTIFACT_IDS={14167,16345,16382,16416,18926}
COMMON=('absent','foreign','wrong_kind','enabler_hand','enabler_grave','enabler_tapped','many','enabler_added','enabler_bounced','enabler_replayed','enabler_destroyed','enabler_control_return','source_bounce_replay','source_control_return','source_countered','short_color','counter_layer','pump_expiry','pending_remove')
MATRIX_MODES={c:COMMON for c in IDS}
for _c in IDS:
 if _c in (14167,14521,16345,16382):MATRIX_MODES[_c]+=('short_generic',)
 if _c in ARTIFACT_IDS:MATRIX_MODES[_c]+=('artifact_creature','self_artifact_expiry','pending_add')
 if _c in (14167,14521,16345,16382,18926):MATRIX_MODES[_c]+=('keyword_absent','keyword_removed','keyword_restored')
 if _c==10795:MATRIX_MODES[_c]+=('dual_taiga','wrong_land_subtype')
 if _c==1326:MATRIX_MODES[_c]+=('mountain_only','plains_only','dual_plateau','dual_taiga','mountain_removed','plains_removed','dual_removed')
 if _c==14521:MATRIX_MODES[_c]+=('red_only','white_only','both_colors','mana_land_colorless','self_white','self_white_cleanup')
def variants(s):return list(_EARLY[s['csvid']])+[f'{k}_{p}' for k in MATRIX_MODES[s['csvid']] for p in (0,1)]

class ConditionMatrix(Ledger):
 def build(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe
  self.counter_bonus=0;self.pump_bonus=0;self.source_artifact=False;self.source_white=False;self.source_ref_valid=True
  absent=k in ('absent','enabler_added','keyword_absent','self_white','self_white_cleanup','self_artifact_expiry','pending_add')
  enabler='Forest' if c==10795 else 'Mountain' if c==1326 else 'Rhox War Monk' if c==14521 else 'Spellbook'
  if k=='wrong_kind':enabler='Island' if c in (10795,1326) else 'Grizzly Bears'
  if k=='artifact_creature':enabler='Hedron Crawler'
  if k=='dual_taiga':enabler='Taiga'
  if k in ('dual_plateau','dual_removed'):enabler='Plateau'
  if k=='wrong_land_subtype':enabler='Plateau'
  if k=='plains_only':enabler='Plains'
  if k=='red_only':enabler='Furnace Whelp'
  if k=='both_colors':enabler='Skyknight Legionnaire'
  if k=='mana_land_colorless':enabler='Mountain'
  seat=q if k=='foreign' else p;zone='hand' if absent or k=='enabler_hand' else 'graveyard' if k=='enabler_grave' else 'battlefield'
  self.add('enabler',enabler,seat,zone)
  if zone=='battlefield':self.tapped['enabler']=int(k=='enabler_tapped')
  if c==1326 and k not in ('dual_plateau','dual_removed','dual_taiga','mountain_only','plains_only','wrong_kind'):
   self.add('enabler2','Plains',seat,zone);self.tapped['enabler2']=int(k=='enabler_tapped')
  if k=='many':
   self.add('extra_enabler',enabler,p,'battlefield')
   if c==1326:self.add('extra_plains','Plains',p,'battlefield')
  if k in ('enabler_bounced','enabler_replayed','source_bounce_replay','keyword_removed','keyword_restored','mountain_removed','plains_removed','dual_removed','self_artifact_expiry','pending_remove'):self.add('answer','Boomerang',q,'hand')
  if k=='enabler_destroyed':self.add('answer','Stone Rain' if c in (10795,1326) else 'Murder' if c==14521 else 'Disenchant',q,'hand')
  if k=='source_countered':self.add('counter','Counterspell',q,'hand')
  if k in ('enabler_control_return','source_control_return'):self.add('theft','Confiscate',q,'hand');self.add('return','Disenchant',p,'hand')
  if k in ('counter_layer','pump_expiry'):self.add('layer','Burst of Strength' if k=='counter_layer' else 'Giant Growth',p,'hand');self.add('answer','Boomerang',q,'hand')
  if k.startswith('keyword'):
   self.add('blocker','Wall of Tanglecord' if c==16345 else 'Grizzly Bears' if c==14167 else 'Hill Giant',q,'battlefield')
   if c==14167:self.add('kill','Murder',p,'hand')
  if k in ('self_white','self_white_cleanup'):self.add('lace','Purelace',p,'hand');self.add('blocker','Hill Giant',q,'battlefield')
  if k=='self_artifact_expiry':self.add('coating','Liquimetal Coating',p,'hand')
  if k=='pending_add':self.add('flash','Shimmer Myr',p,'hand')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def cost(self,r):
  o=self.oracle[self.objects[r]['name']]
  return list(ZERO) if o['mana_cost']=='{0}' else cost_from_oracle(o)
 def qualifies(self,kind):
  controller=self.objects['source']['player']
  for r,o in self.objects.items():
   if o['zone']!='battlefield' or o['player']!=controller:continue
   oracle=self.oracle[o['name']]
   if kind=='artifact' and ('Artifact' in oracle['type_line'] or r=='source' and self.source_artifact):return True
   if kind in ('Forest','Mountain','Plains') and 'Land' in oracle['type_line'] and kind in oracle['type_line'].split():return True
   if kind=='red_or_white' and (set(oracle['colors'])&{'R','W'} or r=='source' and self.source_white):return True
  return False
 def enabled(self):return self.qualifies('artifact' if self.csvid in ARTIFACT_IDS else 'red_or_white' if self.csvid==14521 else 'Forest' if self.csvid==10795 else 'Mountain')
 def stats(self):
  c=self.csvid;o=self.oracle[self.name];a,b=BONUS[c]
  if c==1326:a=b=int(self.qualifies('Mountain'))+int(self.qualifies('Plains'))
  elif not self.enabled():a=b=0
  layer=self.counter_bonus+self.pump_bonus;return int(o['power'])+a+layer,int(o['toughness'])+b+layer
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
  if self.objects['source']['zone']=='battlefield':
   for prop,value in zip(('power','toughness','tapped','plus1_counters'),(*self.stats(),self.tapped['source'],self.counter_bonus)):
    if self.source_ref_valid:self.emit('require_card','source',prop='in_play',value=1);self.observe('source',prop,value)
    else:self.emit('assert_matching_permanents',player=self.objects['source']['player'],index=self.csvid,prop=prop,value=value)
 def next_turn(self):
  assert self.wallet==[list(ZERO),list(ZERO)]
  self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current);self.source_artifact=False;self.pump_bonus=0
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=0
  self.done()
 def enter(self,r):
  self.move(r,'battlefield');self.tapped[r]=0;self.emit('bind_permanent',r,player=self.objects[r]['player'],value=self.rows[self.objects[r]['name']]['csvid'],index=-1);self.emit('require_card',r,prop='in_play',value=1)
 def permanent(self,r):self.cast_paid(r);self.settle();self.enter(r);self.done()
 def add_enabler(self,r='enabler'):
  self.emit('bind_hand',r,player=self.owner,value=self.rows[self.objects[r]['name']]['csvid'],index=-1)
  if 'Land' in self.oracle[self.objects[r]['name']]['type_line']:self.emit('play_land',r,value=1);self.enter(r);self.done()
  else:self.permanent(r)
 def bounce(self,r):
  self.cast_paid('answer',targets=(r,));self.settle();self.move('answer','graveyard');self.move(r,'hand')
  if r=='source':self.counter_bonus=self.pump_bonus=0;self.source_artifact=self.source_white=False
  self.done()
 def attack_and_damage(self):
  c=self.csvid;self.next_turn();self.next_turn();self.observe('source','sick',0);power,tough=self.stats();enabled=self.enabled()
  self.emit('begin_attackers');self.emit('attack','source',value=1);self.tapped['source']=1;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('block','blocker',other='source',value=int(c!=16382));self.emit('advance_combat')
  if c==14167:
   self.emit('require_card','source',prop='blocked',value=1);self.cast_paid('kill',targets=('blocker',));self.settle();self.move('kill','graveyard');self.move('blocker','graveyard');self.emit('require_card','blocker',prop='in_play',value=0);self.emit('require_card','source',prop='blocked',value=1)
  self.emit('combat_damage');self.settle();self.emit('end_combat')
  if c in (14167,16382):
   if c==16382 or enabled:self.life[self.foe]-=power
   self.observe('source','damage',0)
  elif c==16345:
   self.observe('source','damage',0)
   if enabled:self.move('blocker','graveyard');self.emit('require_card','blocker',prop='in_play',value=0)
   else:self.emit('require_card','blocker',prop='in_play',value=1);self.observe('blocker','damage',power)
  elif c==14521 and enabled:
   self.move('blocker','graveyard');self.emit('require_card','blocker',prop='in_play',value=0);self.observe('source','damage',0)
  else:
   self.move('source','graveyard');self.emit('require_card','source',prop='in_play',value=0);self.emit('require_card','blocker',prop='in_play',value=1);self.observe('blocker','damage',power)
  self.done()
 def run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe
  self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if k.startswith('short_'):
   pool=self.cost('source');pool[0 if k=='short_generic' else next(i for i in range(1,6) if pool[i])]-=1;self.wallet[p]=pool;self.fund(p,pool);self.emit('cast','source',value=0);self.emit('require_card','source',prop='in_hand',value=1);self.done();return
  self.cast_paid('source')
  if k=='source_countered':self.cast_paid('counter',response=True);self.settle(response=True);self.move('counter','graveyard');self.move('source','graveyard');self.done();return
  if k=='pending_remove':self.cast_paid('answer',response=True,targets=('enabler',));self.settle(response=True);self.move('answer','graveyard');self.move('enabler','hand')
  elif k=='pending_add':self.cast_paid('flash',response=True);self.settle(response=True);self.enter('flash')
  else:self.settle()
  self.enter('source');self.observe('source','sick',1);self.done()
  if k=='enabler_added':
   self.add_enabler()
   if 'enabler2' in self.objects:self.next_turn();self.next_turn();self.add_enabler('enabler2')
   return
  if k in ('enabler_bounced','enabler_replayed','keyword_removed','keyword_restored','mountain_removed','plains_removed','dual_removed','counter_layer','pump_expiry'):
   if k in ('counter_layer','pump_expiry'):
    self.cast_paid('layer',targets=('source',));self.settle();self.move('layer','graveyard')
    if k=='counter_layer':self.counter_bonus=1
    else:self.pump_bonus=3
    self.done()
   self.bounce('enabler2' if k=='plains_removed' else 'enabler')
   if k in ('enabler_replayed','keyword_restored','counter_layer','pump_expiry'):self.add_enabler()
   if k in ('counter_layer','pump_expiry'):self.emit('cleanup');self.pump_bonus=0;self.done();return
  if k=='enabler_destroyed':self.cast_paid('answer',targets=('enabler',));self.settle();self.move('answer','graveyard');self.move('enabler','graveyard');self.done();return
  if k=='source_bounce_replay':self.bounce('source');self.emit('bind_hand','source',player=p,value=c,index=-1);self.permanent('source');return
  if k in ('enabler_control_return','source_control_return'):
   target='source' if k=='source_control_return' else 'enabler';self.cast_paid('theft',targets=(target,));self.settle();self.move('theft','battlefield');self.tapped['theft']=0;self.objects[target]['player']=q
   if target=='source':self.source_ref_valid=False
   self.emit('bind_permanent','theft',player=q,value=self.rows['Confiscate']['csvid'],index=-1);self.done();self.cast_paid('return',targets=('theft',));self.settle();self.move('return','graveyard');self.move('theft','graveyard');self.objects[target]['player']=p;self.done();return
  if k=='self_artifact_expiry':
   self.permanent('coating');self.emit('choose_target','source',player=p);self.emit('activate','coating',value=1);self.tapped['coating']=1;self.emit('assert_stack',value=1);self.state();self.emit('assert_choices_consumed');self.settle();self.source_artifact=True;self.done();self.bounce('coating');self.emit('cleanup');self.source_artifact=False;self.done();return
  if k in ('self_white','self_white_cleanup'):
   self.cast_paid('lace',targets=('source',));self.settle();self.move('lace','graveyard');self.source_white=True;self.done()
   if k=='self_white_cleanup':self.emit('cleanup');self.done()
  if k.startswith('keyword') or k in ('self_white','self_white_cleanup'):self.attack_and_damage()

def Board(c,name,mode,owner,rows,oracle):return (_PilotConditionBoard if f'{mode}_{owner}' in _EARLY[c] else ConditionMatrix)(c,name,mode,owner,rows,oracle)
def expand(name,c,d,s,selected,rows,oracle):
 out=_PilotConditionExpand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if row['_recipe']['variant'] not in _EARLY[c]:
   row['_recipe']['covered_clauses']=d['oracle_text'].splitlines()+['Independent printed base stats and condition bonuses; current controller, real permanent type/color, self qualification, Nacatl independent Mountain/Plains clauses. Exact source/enabler/response costs, physical owner zones, ordered libraries and real combat effects. Real source control/bounce/counter, enabler add/remove/replay/control return, pending spell conditions, counter and temporary layers with cleanup.']
   row['_recipe']['untested_components']=['Original24 pilot BODY/FULL retained verbatim. No synthetic keyword/type/color/counter/attachment/history. Self-artifact is a real Coating activation followed by Coating bounce and actual cleanup; source-white is actual Purelace, whose color change is not until end of turn. Keyword witnesses use actual combat and mandatory blocked-with-no-blocker trample, not discretionary living-blocker allocation. Arbitrary multiplayer and hidden UI presentation are outside scope.']
 return out
