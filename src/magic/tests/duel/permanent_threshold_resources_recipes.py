"""Whole pinned conditional and granted mana sources."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle
FAMILY='permanent_threshold_resources';PREFIX='PermanentThresholdResourcesRecipe';SEED=9047
PROFILE=Path(__file__).parent/'data/permanent_threshold_resources_wave9_profiles.json'
IDS={11311:'metalcraft',9587:'two_black',9592:'two_red',10846:'four_foreign_lands'}
MODES=('threshold',)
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
  if c==11311:self.add('artifact0','Spellbook',p,'battlefield');self.add('artifact1','Darksteel Relic',p,'battlefield');self.add('spender','Shock',p,'hand')
  if c==9587:self.add('qualifier0','Carrion Feeder',p,'battlefield');self.add('qualifier1','Festering Goblin',p,'battlefield')
  if c==9592:self.add('qualifier0','Raging Goblin',p,'battlefield');self.add('qualifier1','Furnace Whelp',p,'battlefield')
  if c==10846:
   for r,n in (('victim','Blinkmoth Well'),('land0','Forest'),('land1','Island'),('land2','Mountain')):self.add(r,n,q,'battlefield')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def cost(self,r):
  o=self.oracle[self.objects[r]['name']]
  return list(ZERO) if o['mana_cost'] in ('','{0}') else cost_from_oracle(o)
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
 def next_turn(self):
  assert self.wallet==[list(ZERO),list(ZERO)]
  self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current)
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=0
  self.done()
 def run(self):
  p,q,c=self.owner,self.foe,self.csvid;self.current=p;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if c==11311:self.cast_paid('source');self.settle();self.move('source','battlefield')
  else:self.emit('play_land','source',value=1);self.move('source','battlefield')
  tapped=int(c in (9587,9592));self.tapped['source']=tapped;self.emit('bind_permanent','source',player=p,value=c,index=-1);self.emit('require_card','source',prop='tapped',value=tapped);self.done()
  if tapped:self.next_turn();self.next_turn();self.emit('require_card','source',prop='tapped',value=0)
  if c==11311:
   self.emit('choose_color',player=p,value=4);self.emit('activate','source',value=1);self.emit('require_card','source',prop='tapped',value=1);self.wallet[p][4]=1;self.tapped['source']=1;self.emit('assert_stack',value=0);self.done();self.emit('choose_player',player=p,value=q);self.emit('cast','spender',value=1);self.emit('require_card','spender',prop='in_hand',value=0);self.move('spender','stack');self.wallet[p]=list(ZERO);self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.settle();self.move('spender','graveyard');self.life[q]-=2;self.done();return
  color=1 if c==9587 else 4 if c==9592 else 0;self.wallet[p][color]=1;self.fund(p,self.wallet[p]);label='Opponent loses 1 life' if c==9587 else 'Shuffle' if c==9592 else 'Destroy a nonbasic land';self.emit('choose_activation_mode','source',player=p,prop=label,color=color,value=1)
  if c==10846:self.emit('choose_target','victim',player=p)
  self.emit('activate','source',value=1);self.emit('require_activation_mode',value=1);self.wallet[p]=list(ZERO);self.tapped['source']=1;self.stack=1
  if c==10846:self.move('source','graveyard');self.emit('require_card','source',prop='in_play',value=0)
  else:self.emit('require_card','source',prop='tapped',value=1)
  self.emit('assert_stack',value=1);self.state();self.emit('assert_choices_consumed');self.settle()
  if c==9587:self.life[q]-=1
  elif c==9592:self.shuffles[p]+=1;self.ordered[p]=False
  else:self.move('victim','graveyard')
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
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=['Threshold transport pilots only. Actual source play/free Mox cast. Mox itself plus two controlled artifacts enables realR spent on Shock. Swamp/Mountain really enter tapped and reach actual next-own untap, then printed1 colored mana and tap activate their two-controlled-colored-permanent effects. Edge really pays1/taps/sacrifices itself with four opposing lands and destroys an actual opposing nonbasic land. Exact pools, life, physical zones, pending stack and ordered or shuffled library membership remain independent.'],untested_components=['Full matrix required before enrollment: all printed ordinary mana modes, costs, below/exact/above thresholds and foreign controls, qualifying-permanent changes, tax, source lifecycle and activation responses. Mox legendary lifecycle and alternate colors remain expansion work. No unoffered input or AI preference is Known.'])))
 return out


_ThresholdPilotBoard=Board
COMMON=('entry','bounce_replay','removed','tax','opposing_turn','tapped_denied')
LAND=('wrong_turn_land','second_land_denied','ordinary_mana')
MOX=('zero_support','one_support','foreign_support','wrong_support_type','above_threshold','qualifier_removed','qualifier_added','restore_threshold','black','blue','green','white','repeat','countered','legendary')
COLORED=LAND+('below_threshold','zero_qualifiers','foreign_qualifier','wrong_color','noncreature_color','above_threshold','qualifier_removed','qualifier_added','restore_threshold','short_fee','ordinary_with_fee','ability_countered','source_bounced_pending','threshold_lost_pending','repeat')
EDGE=LAND+('below_threshold','zero_qualifiers','above_threshold','own_land_contrast','qualifier_added','short_fee','ordinary_with_fee','ability_countered','target_bounced','indestructible','own_target','self_target','threshold_lost_pending')
def variants(s):
 c=s['csvid'];modes=MODES+COMMON+(MOX if c==11311 else EDGE if c==10846 else COLORED)
 return [f'{k}_{p}' for k in modes for p in ((0,) if k=='legendary' or c in (9587,9592) and k=='ordinary_with_fee' else (0,1))]

class MatrixBoard(_ThresholdPilotBoard):
 def build(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe
  if c==11311:
   if k!='zero_support':self.add('artifact0','Spellbook',p,'battlefield')
   if k not in ('zero_support','one_support'):self.add('artifact1','Grizzly Bears' if k=='wrong_support_type' else 'Darksteel Relic',q if k=='foreign_support' else p,'hand' if k=='qualifier_added' else 'battlefield')
   if k=='above_threshold':self.add('extra','Expedition Map',p,'battlefield')
   if k=='repeat':self.add('spender','Shock',p,'hand');self.add('spender2','Shock',p,'hand')
   if k=='legendary':self.add('second_mox',self.name,p,'hand')
  elif c in (9587,9592):
   if k!='zero_qualifiers':self.add('qualifier0','Carrion Feeder' if c==9587 else 'Raging Goblin',p,'battlefield')
   if k not in ('zero_qualifiers','below_threshold'):
    name=('Seal of Doom' if c==9587 else 'Fervor') if k=='noncreature_color' else 'Grizzly Bears' if k=='wrong_color' else 'Festering Goblin' if c==9587 else 'Furnace Whelp'
    self.add('qualifier1',name,q if k=='foreign_qualifier' else p,'hand' if k=='qualifier_added' else 'battlefield')
   if k=='above_threshold':self.add('extra','Seal of Doom' if c==9587 else 'Fervor',p,'battlefield')
  else:
   if k!='zero_qualifiers':
    self.add('victim','Darksteel Citadel' if k=='indestructible' else 'Swamp' if k=='self_target' else 'Blinkmoth Well',p if k=='own_target' else q,'battlefield')
    count=2 if k in ('below_threshold','own_land_contrast') else 3
    for i,n in enumerate(('Forest','Island','Mountain')[:count]):self.add(f'land{i}',n,q,'hand' if k=='qualifier_added' and i==2 else 'battlefield')
    if k in ('above_threshold','own_target'):self.add('extra','Plains',q,'battlefield')
    if k=='own_land_contrast':
     for i,n in enumerate(('Forest','Island','Mountain','Plains')):self.add(f'own{i}',n,p,'battlefield')
  if k in ('bounce_replay','qualifier_removed','restore_threshold','threshold_lost_pending','source_bounced_pending','target_bounced'):self.add('answer','Boomerang',q if k in ('threshold_lost_pending','source_bounced_pending','target_bounced') else p,'hand')
  if k=='removed':self.add('answer','Shatter' if c==11311 else 'Stone Rain',p,'hand')
  if k in ('ability_countered','countered'):self.add('counter','Counterspell' if k=='countered' else 'Voidslime',q,'hand')
  if k=='tax':self.add('taxer','Suppression Field',p,'hand')
  if k=='tapped_denied':self.add('carrier','Icy Manipulator',q,'battlefield')
  if k=='second_land_denied':self.add('second','Forest',p,'hand')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def state(self):
  super().state()
  for r in ('source','second_mox'):
   if r in self.objects and self.objects[r]['zone']=='battlefield':self.observe(r,'tapped',self.tapped[r])
 def opening(self):
  self.current=self.owner;self.emit('turn',player=self.current);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
 def enter(self,r,tapped=0):
  self.move(r,'battlefield');self.tapped[r]=tapped;self.emit('bind_permanent',r,player=self.objects[r]['player'],value=self.rows[self.objects[r]['name']]['csvid'],index=-1);self.emit('require_card',r,prop='tapped',value=tapped)
 def entry(self):
  if self.csvid==11311:self.cast_paid('source');self.settle()
  else:self.emit('play_land','source',value=1)
  self.enter('source',int(self.csvid in (9587,9592)));self.done()
 def own_next(self):self.next_turn();self.next_turn()
 def ready_source(self):
  if self.csvid in (9587,9592):self.own_next();self.emit('require_card','source',prop='tapped',value=0)
 def spell_permanent(self,r):self.cast_paid(r);self.settle();self.enter(r);self.done()
 def bounce(self,r):
  self.cast_paid('answer',targets=(r,));self.settle();self.move('answer','graveyard');self.move(r,'hand');self.emit('bind_hand',r,player=self.objects[r]['player'],value=self.rows[self.objects[r]['name']]['csvid'],index=-1);self.done()
 def mox(self,color=4,r='source'):
  p=self.owner;self.emit('choose_color',player=p,value=color);self.emit('activate',r,value=1);self.emit('require_card',r,prop='tapped',value=1);self.tapped[r]=1;self.wallet[p][color]+=1;self.emit('assert_stack',value=0);self.done()
 def mox_denied(self):self.emit('activate','source',value=0);self.emit('require_card','source',prop='tapped',value=0);self.emit('assert_stack',value=0);self.done()
 def spend_shock(self,r):
  p=self.owner;self.emit('choose_player',player=p,value=self.foe);self.emit('cast',r,value=1);self.emit('require_card',r,prop='in_hand',value=0);self.move(r,'stack');self.wallet[p]=list(ZERO);self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.settle();self.move(r,'graveyard');self.life[self.foe]-=2;self.done()
 def land_mana(self,*,intent=False,request_value=False,funded=False):
  p,c=self.owner,self.csvid;color=1 if c==9587 else 4 if c==9592 else 0
  if funded:self.wallet[p][color]=1;self.fund(p,self.wallet[p])
  if intent:
   label=('Opponent loses 1 life' if c==9587 else 'Shuffle' if c==9592 else 'Destroy a nonbasic land') if request_value else 'Get mana';self.emit('choose_activation_mode','source',player=p,prop=label,color=color,value=int(request_value))
   if c==10846 and request_value and 'victim' in self.objects:self.emit('choose_target','victim',player=p)
  self.emit('activate','source',value=1)
  if intent:self.emit('require_activation_mode',value=0 if request_value else 1)
  self.emit('require_card','source',prop='tapped',value=1);self.tapped['source']=1;self.wallet[p][color]+=1;self.emit('assert_stack',value=0);self.done()
 def value_effect(self):
  p,q,c,k=self.owner,self.foe,self.csvid,self.mode;color=1 if c==9587 else 4 if c==9592 else 0
  self.wallet[p]=[2 if k=='tax' else 0,0,0,0,0,0];self.wallet[p][color]+=1;self.fund(p,self.wallet[p]);self.emit('choose_activation_mode','source',player=p,prop='Opponent loses 1 life' if c==9587 else 'Shuffle' if c==9592 else 'Destroy a nonbasic land',color=color,value=1)
  if c==10846:self.emit('choose_target','source' if k=='self_target' else 'victim',player=p)
  self.emit('activate','source',value=1);self.emit('require_activation_mode',value=1);self.wallet[p]=list(ZERO);self.tapped['source']=1;self.stack=1
  if c==10846:self.move('source','graveyard');self.emit('require_card','source',prop='in_play',value=0)
  else:self.emit('require_card','source',prop='tapped',value=1)
  self.emit('assert_stack',value=1);self.state();self.emit('assert_choices_consumed')
  if k=='ability_countered':self.cast_paid('counter');self.settle();self.move('counter','graveyard')
  elif k in ('source_bounced_pending','target_bounced','threshold_lost_pending'):
   r='source' if k=='source_bounced_pending' else 'victim' if k=='target_bounced' else 'land0' if c==10846 else 'qualifier0';self.cast_paid('answer',targets=(r,));self.settle();self.move('answer','graveyard');self.move(r,'hand');self.emit('bind_hand',r,player=self.objects[r]['player'],value=self.rows[self.objects[r]['name']]['csvid'],index=-1)
  else:self.settle()
  if k!='ability_countered':
   if c==9587:self.life[q]-=1
   elif c==9592:self.shuffles[p]+=1;self.ordered[p]=False
   elif k not in ('target_bounced','indestructible','self_target'):self.move('victim','graveyard')
  self.done()
 def run(self):
  p,q,c,k=self.owner,self.foe,self.csvid,self.mode;self.opening()
  if k=='wrong_turn_land':self.current=q;self.emit('turn',player=q);self.emit('play_land','source',value=0);self.emit('require_card','source',prop='in_hand',value=1);self.done();return
  if k=='countered':self.cast_paid('source');self.cast_paid('counter',response=True);self.settle(response=True);self.move('source','graveyard');self.move('counter','graveyard');self.done();return
  self.entry()
  if k=='entry':return
  if k=='second_land_denied':self.emit('play_land','second',value=0);self.emit('require_card','second',prop='in_hand',value=1);self.done();return
  self.ready_source()
  if k=='removed':self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard');self.move('source','graveyard');self.done();return
  if k=='bounce_replay':
   self.bounce('source')
   if c!=11311:self.own_next()
   self.entry();self.ready_source()
  if k=='tax':self.spell_permanent('taxer')
  if k=='opposing_turn':self.next_turn()
  if k=='tapped_denied':
   self.wallet[q]=[1,0,0,0,0,0];self.fund(q,self.wallet[q]);self.emit('choose_target','source',player=q);self.emit('activate','carrier',value=1);self.wallet[q]=list(ZERO);self.tapped['carrier']=1;self.emit('assert_stack',value=1);self.settle();self.tapped['source']=1;self.done();self.emit('activate','source',value=0);self.done();return
  if c==11311:
   if k in ('zero_support','one_support','foreign_support','wrong_support_type'):self.mox_denied();return
   if k in ('qualifier_removed','restore_threshold'):
    self.bounce('artifact1');self.mox_denied()
    if k=='qualifier_removed':return
    self.spell_permanent('artifact1')
   if k=='qualifier_added':self.mox_denied();self.spell_permanent('artifact1')
   if k=='legendary':
    self.cast_paid('second_mox');self.emit('choose_target','source',player=p);self.settle();self.move('source','graveyard');self.enter('second_mox');self.done();self.mox(r='second_mox');return
   color={'black':1,'blue':2,'green':3,'white':5}.get(k,4);self.mox(color)
   if k=='repeat':self.spend_shock('spender');self.own_next();self.mox();self.spend_shock('spender2')
   return
  if k in ('ordinary_mana','ordinary_with_fee'):self.land_mana(intent=k=='ordinary_with_fee',funded=k=='ordinary_with_fee');return
  if k in ('below_threshold','zero_qualifiers','foreign_qualifier','wrong_color','own_land_contrast','short_fee'):self.land_mana(intent=True,request_value=True,funded=k!='short_fee');return
  if k in ('qualifier_removed','restore_threshold'):
   self.bounce('qualifier0')
   if k=='qualifier_removed':self.land_mana(intent=True,request_value=True,funded=True);return
   self.spell_permanent('qualifier0')
  if k=='qualifier_added':
   if c==10846:self.next_turn();self.emit('play_land','land2',value=1);self.enter('land2');self.done();self.next_turn()
   else:self.spell_permanent('qualifier1')
  self.value_effect()
  if k=='repeat':self.own_next();self.value_effect()

def Board(c,name,mode,owner,rows,oracle):return (_ThresholdPilotBoard if mode=='threshold' else MatrixBoard)(c,name,mode,owner,rows,oracle)
_ThresholdPilotExpand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_ThresholdPilotExpand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if not row['_recipe']['variant'].startswith('threshold_'):
   row['_recipe']['covered_clauses']=['Whole pinned Oracle and independently correct costs, effects and threshold roles. Actual free Mox casts, land plays/tapped entries, real turn advancement/untap, removal, replay, opposing turn and tap denial. Mox source counts as the third own artifact, below/above/foreign/wrong-type counts, actual supports removed/recast, all5 colors, mana tax exemption, repeated real mana spending and a real second same-name legend. Swamp/Mountain two own colored PERMANENTS, source colorlessness, zero/one/above/foreign/wrong-color/noncreature counts, actual qualifier additions/removal, exact colored fee/shortfall and ordinary mana, printed nonmana tax, repeat, source-lost/countered effects and threshold loss after activation. Edge four opposing lands independently from target control, below/above/own-land contrast, actual fourth land play, nonbasic restriction and legal self-target despite only opposing basic lands, printed1/T/self-sacrifice cost, ordinary C, exact tax, pending countering, target bounce/indestructible, and land-count loss after activation. All pools, life, physical owner zones, tap costs, pending stack, exact library membership and shuffle counts remain independent.']
   row['_recipe']['untested_components']=['Source control transfer, larger multiplayer tables, color/type-changing continuous effects and activation restriction replacements remain later work. Mox same-name legend selection is explicit for human0 only. Optional ordinary mode with sufficient value fee on Swamp/Mountain is explicit only for human0; an unoffered AI mode is not a rules expectation. No synthetic counters/history, output-derived expectation, preliminary availability result, unoffered input or arbitrary AI preference may be Known.']
 return out
