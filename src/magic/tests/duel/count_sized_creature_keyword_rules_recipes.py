"""Whole pinned characteristic creature size rules."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle
FAMILY='count_sized_creature_keyword_rules';PREFIX='CountSizedCreatureKeywordRulesRecipe';SEED=9057
PROFILE=Path(__file__).parent/'data/count_sized_creature_keyword_rules_wave9_profiles.json'
IDS={13985:'own_swamps',15256:'own_lands_power',11685:'all_grave_artifacts',16902:'own_grave_instant_sorcery_power_flying',4393:'own_creatures_flying',3413:'own_grave_creatures_flying',9580:'own_white_permanents_vigilance',11802:'own_forests_hexproof'}
MODES=('condition',)
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,printed_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),effect=IDS[c],printed_keywords=o['keywords'])
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in IDS or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole conditional mana source required')
 return parameters(o,c)
def variants(s):return [f'{k}_{p}' for k in ('condition','count_changed') for p in (0,1)]

def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or d.get('variants')!=variants(s):raise ValueError('Exact whole conditional mana matrix required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for n,p in profiles()[group].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned conditional mana source/witness '+n)













FLYING={16902,4393,3413}
class Board(Ledger):
 def build(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.source_damage=0;self.pump_bonus=0
  if c in (13985,11802,15256):
   names=('Swamp','Swamp','Forest') if c==13985 else ('Forest','Forest','Swamp') if c==11802 else ('Forest','Plains','Swamp')
   for i,n in enumerate(names):self.add(f'own{i}',n,p,'battlefield')
   for i in range(3):self.add(f'foreign{i}','Forest' if c==11802 else 'Swamp',q,'battlefield')
   if k=='count_changed':self.add('change','Boomerang',p,'hand')
   if k=='count_changed' and c==11802:self.add('own_pump','Giant Growth',p,'hand')
  elif c==9580:
   self.add('own0','Seal of Cleansing',p,'battlefield');self.add('own1','Rhox Faithmender',p,'battlefield');self.add('nonqualifying','Grizzly Bears',p,'battlefield');self.add('foreign0','Rhox Faithmender',q,'battlefield')
   if k=='count_changed':self.add('change','Boomerang',p,'hand')
  elif c==4393:
   self.add('own0','Grizzly Bears',p,'battlefield');self.add('own1','Grizzly Bears',p,'battlefield');self.add('nonqualifying','Spellbook',p,'battlefield');self.add('foreign0','Hill Giant',q,'battlefield')
   if k=='count_changed':self.add('change','Murder',q,'hand')
  elif c==3413:
   self.add('corpse0','Grizzly Bears',p,'graveyard');self.add('corpse1','Hill Giant',p,'graveyard');self.add('nonqualifying','Spellbook',p,'graveyard');self.add('foreign0','Grizzly Bears',q,'graveyard');self.add('own0','Grizzly Bears',p,'battlefield')
   if k=='count_changed':self.add('change','Murder',q,'hand')
  elif c==16902:
   self.add('grave0','Shock',p,'graveyard');self.add('grave1','Divination',p,'graveyard');self.add('nonqualifying','Grizzly Bears',p,'graveyard');self.add('foreign0','Shock',q,'graveyard')
   if k=='count_changed':self.add('change','Divination',p,'hand')
  else:
   self.add('grave0','Spellbook',p,'graveyard');self.add('grave1','Darksteel Myr',q,'graveyard');self.add('nonqualifying','Grizzly Bears',p,'graveyard');self.add('own0','Millstone',p,'battlefield')
   if k=='count_changed':self.add('change','Shatter',p,'hand')
  if c in FLYING:self.add('ground','Hill Giant',q,'battlefield')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def cost(self,r):return cost_from_oracle(self.oracle[self.objects[r]['name']])
 def stats(self):
  c,p=self.csvid,self.objects['source']['player'];v=0
  for o in self.objects.values():
   typ=self.oracle[o['name']]['type_line'];own=o['player']==p;bf=o['zone']=='battlefield';grave=o['zone']=='graveyard'
   if c==13985:v+=int(own and bf and 'Land' in typ and 'Swamp' in typ)
   elif c==11802:v+=int(own and bf and 'Land' in typ and 'Forest' in typ)
   elif c==15256:v+=int(own and bf and 'Land' in typ)
   elif c==9580:v+=int(own and bf and 'W' in self.oracle[o['name']]['colors'])
   elif c==4393:v+=int(own and bf and 'Creature' in typ)
   elif c==3413:v+=int(own and grave and 'Creature' in typ)
   elif c==16902:v+=int(own and grave and ('Instant' in typ or 'Sorcery' in typ))
   else:v+=int(grave and 'Artifact' in typ)
  return v+self.pump_bonus,(4 if c in (15256,16902) else v)+self.pump_bonus
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
  if self.objects['source']['zone']=='battlefield':
   self.emit('require_card','source',prop='in_play',value=1)
   for prop,v in zip(('power','toughness','tapped','damage'),(*self.stats(),self.tapped['source'],self.source_damage)):self.observe('source',prop,v)
 def next_turn(self):
  assert self.wallet==[list(ZERO),list(ZERO)];self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current);self.source_damage=0;self.pump_bonus=0
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=0
  self.done()
 def run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done();self.cast_paid('source');self.settle();self.move('source','battlefield');self.tapped['source']=0;self.emit('bind_permanent','source',player=p,value=c,index=-1);self.observe('source','sick',1);self.done()
  if k=='count_changed':
   self.cast_paid('change',targets=() if c==16902 else ('own0',));self.settle();self.move('change','graveyard')
   if c==16902:self.draw(p,2)
   else:self.move('own0','hand' if c in (13985,11802,15256,9580) else 'graveyard')
   self.done()
   if c==11802:self.cast_paid('own_pump',targets=('source',));self.settle();self.move('own_pump','graveyard');self.pump_bonus=3;self.done();self.emit('cleanup');self.pump_bonus=0;self.done()
  self.next_turn();self.next_turn();self.observe('source','sick',0);power=self.stats()[0];self.emit('begin_attackers');self.emit('attack','source',value=1);self.tapped['source']=int(c!=9580);self.emit('finish_attackers');self.settle();self.emit('begin_blockers')
  if c in FLYING:self.emit('block','ground',other='source',value=0)
  self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.life[q]-=power;self.done()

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
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines()+['Positive pilots establish independent physical counts, real source fees, actual paid qualifying count changes and combat. Flying actually rejects a ground blocker, vigilance attacks untapped, own targeted pump legally affects hexproof then expires.'],untested_components=['Full zero/one/many, current-controller and ownership contrasts, present/pending additions/removal, source lifecycle/cost/layers/Humility/color/type changes, actual foreign target exclusion for hexproof and airborne blocking/keyword loss before enrollment. No synthetic count/type/life/power/history and no raw preliminary availability is Known.'])))
 return out



_KeywordOriginalBoard=Board
_KeywordOriginalExpand=expand
def variants(s):return [f'{k}_{p}' for k in ('condition','count_changed') for p in (0,1)]+([f'{k}_{p}' for k in ('hexproof_opposing_target','donate_return') for p in (0,1)] if s['csvid']==11802 else [])
class HexproofTransport(_KeywordOriginalBoard):
 def build(self):
  _KeywordOriginalBoard.build(self);self.valid_ref=True;p,q=self.owner,self.foe
  self.add('pyro','Prodigal Pyromancer',q if self.mode=='hexproof_opposing_target' else p,'battlefield')
  if self.mode=='donate_return':self.add('donation','Donate',p,'hand');self.add('brand','Gruul Charm',p,'hand');self.add('new_controller_pump','Giant Growth',q,'hand')
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
  if self.objects['source']['zone']=='battlefield':
   for prop,v in zip(('power','toughness','tapped','damage'),(*self.stats(),self.tapped['source'],self.source_damage)):
    if self.valid_ref:self.emit('require_card','source',prop='in_play',value=1);self.observe('source',prop,v)
    else:self.emit('assert_matching_permanents',player=self.objects['source']['player'],index=self.csvid,prop=prop,value=v)
 def donate(self):
  p=self.owner;self.fund(p,self.cost('donation'));self.emit('choose_player',player=p,value=self.foe);self.emit('choose_target','source',player=p);self.emit('cast','donation',value=1);self.move('donation','stack');self.wallet[p]=list(ZERO);self.stack+=1;self.emit('require_card','donation',prop='in_hand',value=0);self.emit('assert_stack',value=self.stack);self.mana('assert_mana',p);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed');self.settle();self.move('donation','graveyard');self.objects['source']['player']=self.foe;self.valid_ref=False;self.done();self.emit('bind_permanent','source',player=self.foe,value=self.csvid,index=-1);self.valid_ref=True
 def run(self):
  p,q=self.owner,self.foe;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done();self.cast_paid('source');self.settle();self.move('source','battlefield');self.tapped['source']=0;self.emit('bind_permanent','source',player=p,value=self.csvid,index=-1);self.done()
  if self.mode=='donate_return':self.donate()
  self.next_turn();self.next_turn();actor=self.objects['pyro']['player'];victim=1-actor
  self.emit('probe_activation_target','pyro',other='source',index=-1,value=0);self.emit('choose_player',player=actor,value=victim);self.emit('activate','pyro',value=1);self.tapped['pyro']=1;self.emit('assert_stack',value=1);self.emit('assert_choices_consumed');self.settle();self.life[victim]-=1;self.done()
  if self.mode=='donate_return':
   self.cast_paid('new_controller_pump',targets=('source',));self.settle();self.move('new_controller_pump','graveyard');self.pump_bonus=3;self.done();self.emit('choose_dialog',player=p,value=1);self.cast_paid('brand');self.settle();self.move('brand','graveyard');self.objects['source']['player']=p;self.valid_ref=False;self.done();self.emit('bind_permanent','source',player=p,value=self.csvid,index=-1);self.valid_ref=True;self.emit('cleanup');self.pump_bonus=0;self.done()
def Board(c,name,mode,owner,rows,oracle):return (HexproofTransport if mode in ('hexproof_opposing_target','donate_return') else _KeywordOriginalBoard)(c,name,mode,owner,rows,oracle)
def expand(name,c,d,s,selected,rows,oracle):
 out=_KeywordOriginalExpand(name,c,d,s,selected,rows,oracle)
 for r in out:
  if r['_recipe']['variant'].rsplit('_',1)[0] in ('hexproof_opposing_target','donate_return'):
   r['_recipe']['covered_clauses']=d['oracle_text'].splitlines()+['Actual opposing Prodigal Pyromancer target-definition rejects protected source, followed by its real legal player-targeted activation for1 damage/tap. Actual own Donate chooses target player first and owned hexproof creature second, transfers source to opponent with3Forests; original owner now becomes excluded by hexproof. Actual new-controller Giant Growth legally targets source for6/6, nontargeted Gruul Charm returns it to true owner for5/5 until cleanup restores2/2. Exact fees, life, owner zones and current-controller counts remain independent.']
   r['_recipe']['untested_components']=['All32 original pilot rows retained. Target probe must be supported/unique; ambiguous or unsupported is not false. No illegal protected-target choice is queued; raw preliminary availability failures are not Known. Full matrices still required before enrollment.']
 return out


_KeywordPilotFactory=Board
_KeywordPilotExpand=expand
COMMON=('zero','one','many','late_add','late_remove','pending_remove','source_bounced','source_replayed','source_countered','source_destroyed','source_exiled','short_color','counter_layer','pump_expiry','humility','humility_before','humility_zero','control_return','control_other_count','combat_blocked','multiple_sources')
MATRIX_MODES={c:COMMON for c in IDS}
for c in IDS:
 if c!=11685:MATRIX_MODES[c]+=('short_generic',)
 if c not in (13985,11802,15256):MATRIX_MODES[c]+=('pending_add',)
 if c in FLYING or c in (9580,11802):MATRIX_MODES[c]+=('keyword_lost','keyword_restored')
 if c in (13985,11802,15256):MATRIX_MODES[c]+=('nonbasic_land',)
MATRIX_MODES[9580]+=('white_source_recolored','white_other_recolored')
MATRIX_MODES[4393]+=('artifact_creature',)
MATRIX_MODES[11685]+=('foreign_only',)
def variants(s):
 c=s['csvid'];pilot=('condition','count_changed')+(('hexproof_opposing_target','donate_return') if c==11802 else ())
 return [f'{k}_{p}' for k in (*pilot,*MATRIX_MODES[c]) for p in (0,1)]

class KeywordMatrix(_KeywordOriginalBoard):
 def drop(self,r):self.objects.pop(r);self.setup=[s for s in self.setup if s[0]!=r];self.tapped.pop(r,None)
 def rename_fixture(self,r,name):
  self.objects[r]['name']=name;self.setup=[(a,p,z,self.rows[name]['csvid'] if a==r else i,f) for a,p,z,i,f in self.setup]
 def build(self):
  _KeywordOriginalBoard.build(self);c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.counter_bonus=0;self.humility=False;self.valid_ref=True;self.color_overrides={}
  own=[r for r,o in self.objects.items() if r!='source' and self.qualifies(r,o)]
  if k in ('zero','humility_zero','one','foreign_only'):
   selected=own[int(k=='one'):] if k!='foreign_only' else [r for r in own if self.objects[r]['player']==p]
   for r in selected:self.drop(r)
  if k=='many':
   extra=2 if c in (15256,9580,4393) else 3
   for i in range(extra):self.add(f'extra{i}',self.qualifying_name(),p,self.qualifying_zone())
  if k=='control_other_count':
   for i in range(2):self.add(f'foreign_extra{i}',self.qualifying_name(),q,self.qualifying_zone())
  if k in ('late_add','pending_add'):
   name='Swamp' if c==13985 else 'Forest' if c in (11802,15256) else ('Aven Mindcensor' if k=='pending_add' else 'Seal of Cleansing') if c==9580 else ('Ashcoat Bear' if k=='pending_add' else 'Grizzly Bears') if c==4393 else 'Murder' if c==3413 else 'Shock' if c==16902 else 'Shatter'
   self.add('addition',name,q if c==3413 else p,'hand')
  if k in ('late_remove','pending_remove'):
   if c in (3413,16902,11685):self.add('crypt',"Tormod's Crypt",p,'battlefield')
   else:self.add('removal','Boomerang',q,'hand')
  if k in ('source_bounced','source_replayed','source_destroyed'):self.add('answer','Murder' if k=='source_destroyed' else 'Boomerang',p if c==11802 else q,'hand')
  if k=='source_exiled':self.add('answer','Final Judgment',p,'hand')
  if k=='source_countered':self.add('counter','Counterspell',q,'hand')
  if k in ('counter_layer','pump_expiry'):self.add('layer','Burst of Strength' if k=='counter_layer' else 'Giant Growth',p,'hand')
  if k in ('humility','humility_before','humility_zero','keyword_lost','keyword_restored'):self.add('blank','Humility',p,'hand')
  if k=='keyword_restored':self.add('restore','Disenchant',p,'hand')
  if k=='keyword_lost' and c==11802:self.add('kill','Murder',q,'hand')
  if k=='keyword_restored' and c==11802:self.add('pyro','Prodigal Pyromancer',q,'battlefield')
  if k.startswith('control_'):
   if c==11802:self.add('donation','Donate',p,'hand');self.add('return','Gruul Charm',p,'hand')
   else:self.add('theft','Confiscate',q,'hand');self.add('return','Disenchant',p,'hand')
  if k=='combat_blocked':self.add('wall','Wall of Tanglecord',q,'battlefield')
  if k=='multiple_sources':self.add('source2',self.name,p,'hand')
  if k=='nonbasic_land':self.rename_fixture('own0','Badlands' if c==13985 else 'Taiga' if c==11802 else 'Darksteel Citadel')
  if k=='artifact_creature':self.rename_fixture('own0','Darksteel Myr')
  if k in ('white_source_recolored','white_other_recolored'):self.add('lace','Deathlace' if k=='white_source_recolored' else 'Purelace',p,'hand')
  if k.startswith('short_'):
   for r,o in self.objects.items():
    if o['player']==p and o['zone']=='battlefield' and 'Land' in self.oracle[o['name']]['type_line']:self.tapped[r]=1
 def qualifying_name(self):return 'Swamp' if self.csvid==13985 else 'Forest' if self.csvid in (11802,15256) else 'Seal of Cleansing' if self.csvid==9580 else 'Grizzly Bears' if self.csvid in (4393,3413) else 'Shock' if self.csvid==16902 else 'Spellbook'
 def qualifying_zone(self):return 'graveyard' if self.csvid in (3413,16902,11685) else 'battlefield'
 def qualifies(self,r,o):
  c,p=self.csvid,self.objects['source']['player'];typ=self.oracle[o['name']]['type_line'];own=o['player']==p;bf=o['zone']=='battlefield';grave=o['zone']=='graveyard'
  if c==13985:return own and bf and 'Land' in typ and 'Swamp' in typ
  if c==11802:return own and bf and 'Land' in typ and 'Forest' in typ
  if c==15256:return own and bf and 'Land' in typ
  if c==9580:return own and bf and 'W' in self.color_overrides.get(r,self.oracle[o['name']]['colors'])
  if c==4393:return own and bf and 'Creature' in typ
  if c==3413:return own and grave and 'Creature' in typ
  if c==16902:return own and grave and ('Instant' in typ or 'Sorcery' in typ)
  return grave and 'Artifact' in typ
 def stats(self):
  v=1 if self.humility else sum(bool(self.qualifies(r,o)) for r,o in self.objects.items());t=1 if self.humility else 4 if self.csvid in (15256,16902) else v;bonus=self.counter_bonus+self.pump_bonus;return v+bonus,t+bonus
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
  if self.objects['source']['zone']=='battlefield':
   for prop,v in zip(('power','toughness','tapped','damage','plus1_counters'),(*self.stats(),self.tapped['source'],self.source_damage,self.counter_bonus)):
    if self.valid_ref:self.emit('require_card','source',prop='in_play',value=1);self.observe('source',prop,v)
    else:self.emit('assert_matching_permanents',player=self.objects['source']['player'],index=self.csvid,prop=prop,value=v)
  if self.objects.get('source2',{}).get('zone')=='battlefield':
   for prop,v in zip(('power','toughness'),self.stats()):self.observe('source2',prop,v-self.counter_bonus-self.pump_bonus)
 def enter(self,r):
  self.move(r,'battlefield');self.tapped[r]=0;n=self.objects[r]['name'];p=self.objects[r]['player'];count=sum(o['name']==n and o['player']==p and o['zone']=='battlefield' for o in self.objects.values());self.emit('bind_permanent_copy' if count>1 else 'bind_permanent',r,player=p,value=self.rows[n]['csvid'],index=count-1 if count>1 else -1);self.emit('require_card',r,prop='in_play',value=1)
 def account_death(self):
  if self.objects['source']['zone']=='battlefield' and self.stats()[1]<=0:self.move('source','graveyard')
 def source_resolved(self):
  self.move('source','battlefield');self.tapped['source']=0;self.account_death()
  if self.objects['source']['zone']!='battlefield':self.done();return False
  self.emit('bind_permanent','source',player=self.owner,value=self.csvid,index=-1);self.observe('source','sick',1);self.done();return True
 def addition(self,*,response=False):
  c,p=self.csvid,self.owner
  if c in (13985,11802,15256):self.emit('play_land','addition',value=1);self.enter('addition')
  elif c in (9580,4393):self.cast_paid('addition',response=response);self.settle(response=response);self.enter('addition')
  else:
   self.cast_paid('addition',response=response,targets=('own0',) if c in (3413,11685) else (),player_target=self.foe if c==16902 else None);self.settle(response=response);self.move('addition','graveyard')
   if c in (3413,11685):self.move('own0','graveyard')
   else:self.life[self.foe]-=2
  if not response:self.done()
 def removal(self,*,response=False):
  c,p=self.csvid,self.owner
  if c in (3413,16902,11685):
   self.emit('choose_player',player=p,value=p);self.emit('activate_response' if response else 'activate','crypt',value=1);self.stack+=1;self.emit('assert_stack',value=self.stack);self.emit('assert_choices_consumed');self.settle(response=response);self.move('crypt','graveyard')
   for r,o in self.objects.items():
    if o['player']==p and o['zone']=='graveyard':self.move(r,'exile')
  else:self.cast_paid('removal',targets=('own0',),response=response);self.settle(response=response);self.move('removal','graveyard');self.move('own0','hand')
  self.account_death()
  if not response:self.done()
 def combat(self,*,blocked=False):
  c,p,q=self.csvid,self.owner,self.foe;self.next_turn();self.next_turn();flies=c in FLYING and not self.humility;vigilance=c==9580 and not self.humility;power=self.stats()[0]
  if blocked and flies:self.fund(q,[0,0,0,1,0,0]);self.emit('activate','wall',value=1);self.wallet[q]=list(ZERO);self.emit('assert_stack',value=1);self.emit('assert_choices_consumed');self.settle();self.done()
  self.emit('begin_attackers');self.emit('attack','source',value=1);self.tapped['source']=int(not vigilance);self.emit('finish_attackers');self.settle();self.emit('begin_blockers')
  legal=blocked or c in FLYING and self.humility
  if blocked:self.emit('block','wall',other='source',value=1)
  elif c in FLYING:self.emit('block','ground',other='source',value=int(not flies))
  self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat')
  if blocked:self.observe('wall','damage',power)
  elif legal:self.move('source','graveyard');self.move('ground','graveyard')
  else:self.life[q]-=power
  self.done()
 def run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if k in ('humility_before','humility_zero'):self.cast_paid('blank');self.settle();self.enter('blank');self.humility=True;self.done()
  if k.startswith('short_'):
   fee=self.cost('source');fee[0 if k=='short_generic' else next(i for i in range(1,6) if fee[i])]-=1;self.fund(p,fee);self.emit('cast','source',value=0);self.emit('require_card','source',prop='in_hand',value=1);self.done();return
  self.cast_paid('source');self.state()
  if k=='source_countered':self.cast_paid('counter',response=True);self.settle(response=True);self.move('counter','graveyard');self.move('source','graveyard');self.done();return
  if k=='pending_add':self.addition(response=True)
  elif k=='pending_remove':self.removal(response=True)
  else:self.settle()
  if not self.source_resolved():return
  if k=='late_add':self.addition();return
  if k=='late_remove':self.removal();return
  if k in ('source_bounced','source_replayed','source_destroyed','source_exiled'):
   self.cast_paid('answer',targets=() if k=='source_exiled' else ('source',));self.settle();self.move('answer','graveyard')
   if k=='source_exiled':
    for r,o in self.objects.items():
     if o['zone']=='battlefield' and 'Creature' in self.oracle[o['name']]['type_line']:self.move(r,'exile')
   else:self.move('source','graveyard' if k=='source_destroyed' else 'hand')
   self.done()
   if k=='source_replayed':self.emit('bind_hand','source',player=p,value=c,index=-1);self.cast_paid('source');self.settle();self.source_resolved()
   return
  if k in ('counter_layer','pump_expiry'):
   self.cast_paid('layer',targets=('source',));self.settle();self.move('layer','graveyard')
   if k=='counter_layer':self.counter_bonus=1
   else:self.pump_bonus=3
   self.done();self.emit('cleanup');self.pump_bonus=0;self.done();return
  if k in ('humility','keyword_lost','keyword_restored'):
   self.cast_paid('blank');self.settle();self.enter('blank');self.humility=True;self.done()
   if k=='humility':return
   if k=='keyword_restored':self.cast_paid('restore',targets=('blank',));self.settle();self.move('restore','graveyard');self.move('blank','graveyard');self.humility=False;self.done()
   if c==11802:
    if k=='keyword_lost':self.cast_paid('kill',targets=('source',));self.settle();self.move('kill','graveyard');self.move('source','graveyard');self.done()
    else:self.next_turn();self.next_turn();self.emit('probe_activation_target','pyro',other='source',index=-1,value=0);self.emit('choose_player',player=q,value=p);self.emit('activate','pyro',value=1);self.tapped['pyro']=1;self.emit('assert_stack',value=1);self.emit('assert_choices_consumed');self.settle();self.life[p]-=1;self.done()
   else:self.combat()
   return
  if k.startswith('control_'):
   if c==11802:HexproofTransport.donate(self)
   else:
    self.next_turn();self.cast_paid('theft',targets=('source',));self.settle();self.objects['source']['player']=q;self.enter('theft');self.valid_ref=False;self.done();self.emit('bind_permanent','source',player=q,value=c,index=-1);self.valid_ref=True
   if c==11802:self.emit('choose_dialog',player=p,value=1)
   self.cast_paid('return',targets=() if c==11802 else ('theft',));self.settle();self.move('return','graveyard')
   if c!=11802:self.move('theft','graveyard')
   self.objects['source']['player']=p;self.valid_ref=False;self.done();self.emit('bind_permanent','source',player=p,value=c,index=-1);self.valid_ref=True;return
  if k=='multiple_sources':self.cast_paid('source2');self.settle();self.enter('source2');self.done();return
  if k=='combat_blocked':self.combat(blocked=True);return
  if k in ('white_source_recolored','white_other_recolored'):
   ref='source' if k=='white_source_recolored' else 'nonqualifying';self.cast_paid('lace',targets=(ref,));self.settle();self.move('lace','graveyard');self.color_overrides[ref]={'B' if k=='white_source_recolored' else 'W'};self.done();self.combat()

def Board(c,name,mode,owner,rows,oracle):return (KeywordMatrix if mode in MATRIX_MODES[c] else _KeywordPilotFactory)(c,name,mode,owner,rows,oracle)
def expand(name,c,d,s,selected,rows,oracle):
 out=_KeywordPilotExpand(name,c,d,s,selected,rows,oracle)
 for r in out:
  if r['_recipe']['variant'].rsplit('_',1)[0] in MATRIX_MODES[c]:
   r['_recipe']['covered_clauses']=d['oracle_text'].splitlines()+['Independent current-controller/own-versus-all-grave count and printed toughness; exact zero/one/many/self and qualifying/nonqualifying physical zones. Actual count additions/removal present/pending, paid source lifecycle/controller/cost/counter/pump/cleanup/Humility, real nonbasic land/artifact-creature/color changes and combat. Flying versus real paid Reach and ground denial, vigilance untapped versus Humility tap, hexproof own legal control/target versus real opposing exclusion and loss/restoration.']
   r['_recipe']['untested_components']=['All36 original pilot002 BODY/FULL rows retained. No synthetic count/type/color/life/keyword/counter/history. Zero-toughness death uses physical zones without binding an absent source. Unsupported target probes or unforced AI choices are never Known. Arbitrary multiplayer and pending land additions without a qualified instant transport remain outside scope.']
 return out

# The response activation schema deliberately accepts exactly these fields.
_KeywordMatrixOperations=operations
def operations(raw):
 for s in raw:
  if s[0]=='activate_response':yield dict(op=s[0],ref=s[1],value=s[5])
  else:yield from _KeywordMatrixOperations([s])
