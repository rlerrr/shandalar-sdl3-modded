"""Paid replacement pilots; complete Oracle stays independent of engine behavior."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle
FAMILY='graveyard_library_replacement_riders'
PREFIX='GraveyardLibraryReplacementRidersRecipe'
SEED=9035
PROFILE=Path(__file__).parent/'data'/f'{FAMILY}_wave9_profiles.json'
LENG,WEAPON,PULMONIC,WHEEL,PROGENITUS,BLIGHTSTEEL,ACADEMY,NEXUS,DARKSTEEL,CHOSEN=140,5394,8644,9715,10187,11419,16162,18968,6871,10621
CONTROLS={c:'paid_replacement_0' for c in (LENG,WEAPON,PULMONIC,WHEEL,PROGENITUS,BLIGHTSTEEL,ACADEMY,NEXUS,DARKSTEEL,CHOSEN)}
GAPS={c:[
 'Partial representative pilot only. Whole pinned Oracle is retained, including untested riders. Complete matrix, both owners, source loss, optional decline, alternate origins, counter, fees and replay remain required before whole-card enrollment.',
 'Only real cast, activation, sacrifice-cost or opponent-effect discard reaches replacement. No zone/effect/history setter creates a replacement event. Both default wallets cleared; actual physical identities, exact mana and resulting zones are independent Oracle expectations.',
 'Reveal visibility and arbitrary AI choices are not inferred from final library contents. No runtime/input failure may become a Known.'
 ] for c in CONTROLS}
GAPS[LENG]+=['This pilot accepts the real discard trigger to put one effect-discarded card on top. No-maximum-hand retention and cost-versus-effect distinctions remain mandatory.']
GAPS[PULMONIC]+=['The source and opposing Sliver choose the library. The friendly sibling declines.']
GAPS[PROGENITUS]+=['Fling sacrifice is an additional cost and does not target the sacrificed creature; protection from everything is preserved. Combat, protection and other graveyard origins remain matrix obligations.']
GAPS[BLIGHTSTEEL]+=['Fling is the damage source, so its damage is ordinary life loss, without inheriting infect. Trample, infect, paid indestructibility contrast and other origins remain mandatory.']
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,printed_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),control_model='paid_graveyard_library_replacement')
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in CONTROLS or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact normal whole replacement card required')
 return parameters(o,c)
def variants(s):return [CONTROLS[s['csvid']]]+(['flying_and_sibling_0'] if s['csvid']==PULMONIC else [])
def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or d.get('variants')!=variants(s):raise ValueError('Exact explicit replacement pilot required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for role in ('sources','witnesses'):
  for n,p in profiles()[role].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned '+n)
class Board(Ledger):
 def build(self):
  c=self.csvid
  for p,names in ((0,('Island','Forest','Swamp')),(1,('Plains','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{p}_{i}',n,p,'library')
  if c in (LENG,ACADEMY):
   self.add('discarded','Grizzly Bears',0,'hand');self.add('probe','Mind Rot',1,'hand')
   if c==ACADEMY:self.add('mana_probe','Bonesplitter',0,'hand')
  if c==WEAPON:
   self.add('victim','Grizzly Bears',1,'battlefield');self.add('probe','Naturalize',0,'hand')
  if c in (PROGENITUS,BLIGHTSTEEL,DARKSTEEL,CHOSEN):self.add('probe','Fling',0,'hand')
  if c==PULMONIC:self.add('probe','Murder',0,'hand')
  if c==WHEEL:self.add('victim','Grizzly Bears',0,'battlefield');self.add('probe','Murder',0,'hand')
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
 def cost(self,r):
  if self.csvid==WHEEL and r=='source':return [0,0,0,2,0,0]
  if self.csvid in (BLIGHTSTEEL,DARKSTEEL) and r=='source':
   amount=12 if self.csvid==BLIGHTSTEEL else 11
   assert self.oracle[self.name]['mana_cost']=='{'+str(amount)+'}'
   return [amount,0,0,0,0,0]
  return cost_from_oracle(self.oracle[self.objects[r]['name']])
 def place_library(self,r,*,top=False,shuffle=False):
  p=self.owners[r];self.move(r,'library');self.library[p].insert(0,r) if top else self.library[p].append(r)
  if shuffle:self.shuffles[p]+=1;self.ordered[p]=False
 def enter_paid(self):
  if self.csvid==ACADEMY:
   self.emit('play_land',ref='source',value=1)
  else:self.cast_paid('source',player_target=0 if self.csvid==WHEEL else None);self.settle()
  self.enter('source');self.done()
 def discard_effect(self):
  if self.csvid==ACADEMY:
   self.emit('activate',ref='source',value=1);self.wallet[0]=[1,0,0,0,0,0];self.tapped['source']=1
   self.mana('assert_mana',0,self.wallet[0]);self.observe('source','tapped',1);self.emit('assert_stack',value=0)
   self.emit('cast',ref='mana_probe',value=1);self.move('mana_probe','stack');self.wallet[0]=list(ZERO);self.stack=1
   self.emit('require_card',ref='mana_probe',prop='in_hand',value=0);self.mana('assert_mana',0);self.settle();self.enter('mana_probe');self.done()
  self.emit('turn',player=1);self.cast_paid('probe',player_target=0)
  self.emit('choose_zone_card',player=0,value=self.rows['Grizzly Bears']['csvid'])
  if self.csvid==LENG:self.emit('choose_trigger_source',ref='source',player=0)
  else:self.emit('choose_dialog',player=0,value=0);self.emit('choose_dialog',player=0,value=0)
  self.settle();self.move('probe','graveyard');self.place_library('discarded',top=True);self.done()
 def weapon(self):
  fee=[0,1,1,1,1,1];self.fund(0,fee);self.emit('choose_target',ref='victim',player=0);self.emit('activate',ref='source',value=1)
  self.wallet[0]=list(ZERO);self.stack=1;self.mana('assert_mana',0);self.emit('assert_stack',value=1)
  self.settle();self.move('victim','exile');self.observe('source','tapped',0);self.done()
  self.cast_paid('probe',targets=('source',));self.emit('choose_dialog',player=0,value=0);self.settle();self.move('probe','graveyard');self.place_library('source',shuffle=True);self.done()
 def sacrifice(self):
  fee=self.cost('probe');self.fund(0,fee)
  self.emit('choose_target',ref='source',player=0);self.emit('choose_player',player=0,value=1)
  if self.csvid!=CHOSEN:self.emit('choose_dialog',player=0,value=0)
  self.emit('cast',ref='probe',value=1);self.move('probe','stack');self.wallet[0]=list(ZERO);self.stack=1
  self.emit('require_card',ref='probe',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',0);self.emit('assert_choices_consumed')
  self.place_library('source',shuffle=self.csvid!=CHOSEN);self.settle();self.move('probe','graveyard')
  self.life[1]-=int(self.oracle[self.name]['power']);self.done()
 def wheel(self):
  self.cast_paid('probe',targets=('victim',));self.emit('choose_dialog',player=0,value=0);self.emit('choose_dialog',player=0,value=0);self.settle();self.place_library('victim');self.place_library('probe');self.done()
 def pulmonic(self):
  self.observe('source','power',3);self.observe('source','toughness',3)
  self.cast_paid('probe',targets=('source',));self.emit('choose_dialog',player=0,value=0);self.settle()
  self.move('probe','graveyard');self.place_library('source',top=True);self.done()
  self.emit('assert_zone_multiplicity',player=0,zone=0,index=self.csvid,value=0);self.emit('assert_zone_multiplicity',player=0,zone=1,index=self.csvid,value=0)
  self.mana('assert_mana',0);self.mana('assert_mana',1);self.emit('assert_life',player=0,value=20);self.emit('assert_life',player=1,value=20)
  self.emit('assert_zone_multiplicity',player=0,zone=3,index=self.rows['Murder']['csvid'],value=1)
  self.emit('assert_stack',value=0);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
 def run(self):
  self.emit('turn',player=0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if self.csvid==NEXUS:
   self.cast_paid('source');self.emit('choose_dialog',player=0,value=0);self.settle();self.place_library('source',shuffle=True);self.done()
   self.emit('advance_scheduled_turn',value=0);self.emit('advance_scheduled_turn',value=1);self.done();return
  self.enter_paid()
  if self.csvid in (LENG,ACADEMY):self.discard_effect()
  elif self.csvid==WEAPON:self.weapon()
  elif self.csvid in (PROGENITUS,BLIGHTSTEEL,DARKSTEEL,CHOSEN):self.sacrifice()
  elif self.csvid==WHEEL:self.wheel()
  else:self.pulmonic()
def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  k,p=v.rsplit('_',1);b=Board(c,name,k,int(p),rows,oracle);b.run()
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=['Actual paid representative replacement route; explicit remaining clauses in gaps'],untested_components=GAPS[c])))
 return out
def operations(raw):
 for item in raw:
  if item[0]=='advance_scheduled_turn':yield dict(op=item[0],value=item[5])
  else:yield from inherited_operations([item])

_PilotBoard=Board
class SliverSiblingBoard(_PilotBoard):
 def build(self):
  super().build();self.add('sibling','Metallic Sliver',0,'battlefield');self.add('contrast','Grizzly Bears',0,'battlefield');self.add('wall','Wall of Stone',1,'battlefield')
 def run(self):
  self.emit('turn',player=0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done();self.enter_paid()
  self.emit('begin_attackers');self.emit('attack',ref='sibling',value=1);self.emit('attack',ref='contrast',value=1);self.emit('finish_attackers');self.emit('begin_blockers')
  self.emit('block',ref='wall',other='sibling',value=0);self.emit('block',ref='wall',other='contrast',value=1)
  self.emit('advance_combat');self.emit('combat_damage');self.emit('refresh');self.emit('end_combat');self.life[1]-=1
  self.emit('require_card',ref='sibling',prop='in_play',value=1);self.emit('require_card',ref='wall',prop='in_play',value=1);self.observe('wall','damage',2);self.done()
  self.cast_paid('probe',targets=('sibling',));self.emit('choose_dialog',player=0,value=1);self.settle()
  self.move('probe','graveyard');self.move('sibling','graveyard');self.done()
  self.emit('assert_zone_multiplicity',player=0,zone=0,index=self.rows['Metallic Sliver']['csvid'],value=0);self.emit('assert_zone_multiplicity',player=0,zone=1,index=self.rows['Metallic Sliver']['csvid'],value=0)
  self.emit('require_card',ref='source',prop='in_play',value=1);self.mana('assert_mana',0);self.mana('assert_mana',1)
  self.emit('assert_zone_multiplicity',player=0,zone=3,index=self.rows['Murder']['csvid'],value=1)
  self.emit('assert_stack',value=0);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
def Board(c,name,mode,*args):return (SliverSiblingBoard if mode=='flying_and_sibling' else _PilotBoard)(c,name,mode,*args)

"""Append real cost, counter, lifecycle and distinct graveyard-origin boundaries."""
from copy import deepcopy
SELF_SHUFFLE={WEAPON,PROGENITUS,BLIGHTSTEEL,DARKSTEEL,NEXUS}
ORIGIN_CARDS=SELF_SHUFFLE|{CHOSEN,PULMONIC}
MATRIX={c:(['second_land'] if c==ACADEMY else ['short_fee','countered'] if c==NEXUS else ['short_fee','countered','cleanup'])+['replay']+(['milled','discarded'] if c in ORIGIN_CARDS else [])+(['exiled_hand'] if c in SELF_SHUFFLE|{CHOSEN} else []) for c in CONTROLS}
_control_variants=variants
def variants(s):return _control_variants(s)+[m+'_0' for m in MATRIX[s['csvid']]]
_before_matrix_board=Board
class MatrixBoard(_PilotBoard):
 def build(self):
  k=self.mode
  if k in ('milled','discarded','exiled_hand'):
   if k=='milled':
    self.objects['source']['zone']='library';self.setup=[(r,p,2 if r=='source' else z,c,f) for r,p,z,c,f in self.setup];self.library[0].append('source')
    self.add('miller','Codex Shredder',0,'hand')
   else:
    for i,n in enumerate(('Island','Forest','Swamp')):self.add('deck0_'+str(i),n,0,'library')
    self.add('probe','Mind Rot' if k=='discarded' else 'Castigate',1,'hand')
   for i,n in enumerate(('Plains','Mountain','Island')):self.add('deck1_'+str(i),n,1,'library')
   return
  super().build()
  if k=='countered':self.add('counter','Counterspell',1,'hand')
  if k=='second_land':self.add('first','Forest',0,'hand')
 def opening(self,actor=0):
  self.emit('turn',player=actor);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
 def countered(self):
  self.cast_paid('source',player_target=0 if self.csvid==WHEEL else None)
  self.cast_paid('counter',response=True)
  if self.csvid in SELF_SHUFFLE:self.emit('choose_dialog',player=0,value=0)
  self.settle(response=True);self.move('counter','graveyard')
  if self.csvid in SELF_SHUFFLE:self.place_library('source',shuffle=True)
  else:self.move('source','graveyard')
  self.done()
  if self.csvid==NEXUS:
   self.emit('advance_scheduled_turn',value=1);self.emit('advance_scheduled_turn',value=0);self.done()
 def milled(self):
  self.cast_paid('miller');self.settle();self.enter('miller');self.done()
  for p in (1,0):self.emit('advance_turn');self.emit('untap_step',player=p);self.emit('turn',player=p)
  self.emit('choose_dialog',player=0,value=0);self.emit('choose_player',player=0,value=0);self.emit('activate',ref='miller',value=1);self.stack=1;self.tapped['miller']=1
  self.emit('assert_stack',value=1);self.mana('assert_mana',0)
  if self.csvid in SELF_SHUFFLE:self.emit('choose_dialog',player=0,value=0)
  self.settle()
  if self.csvid in SELF_SHUFFLE:self.place_library('source',shuffle=True)
  else:self.move('source','graveyard')
  self.observe('miller','tapped',1);self.done()
 def from_hand(self):
  self.cast_paid('probe',player_target=0)
  self.emit('choose_zone_card',player=0 if self.mode=='discarded' else 1,value=self.csvid)
  if self.mode=='discarded' and self.csvid in SELF_SHUFFLE:self.emit('choose_dialog',player=0,value=0)
  self.settle();self.move('probe','graveyard')
  if self.mode=='exiled_hand':self.move('source','exile')
  elif self.csvid in SELF_SHUFFLE:self.place_library('source',shuffle=True)
  else:self.move('source','graveyard')
  self.done()
 def run(self):
  k=self.mode
  if k=='replay':
   _PilotBoard.run(self);tail=deepcopy(self.steps);blank=('','','',0,0,0,0,0)
   self.steps=[('capture',*blank),*tail,('record_state',*blank),('ai_roundtrip',*blank),('restore',*blank),*deepcopy(tail),('assert_recorded_state',*blank)];return
  self.opening(1 if k in ('discarded','exiled_hand') else 0)
  if k=='short_fee':
   pool=self.cost('source');color=0 if pool[0] else next(i for i in range(1,6) if pool[i]);pool[color]-=1
   self.fund(0,pool);self.wallet[0]=pool;self.emit('cast',ref='source',value=0);self.emit('require_card',ref='source',prop='in_hand',value=1);self.done()
  elif k=='countered':self.countered()
  elif k=='cleanup':self.enter_paid();self.emit('cleanup');self.emit('refresh');self.inspect_source();self.done()
  elif k=='second_land':
   self.emit('play_land',ref='first',value=1);self.enter('first');self.done();self.emit('play_land',ref='source',value=0);self.emit('require_card',ref='source',prop='in_hand',value=1);self.done()
  elif k=='milled':self.milled()
  else:self.from_hand()
def Board(c,name,mode,*args):return (MatrixBoard(c,name,mode,*args) if mode in MATRIX[c] else _before_matrix_board(c,name,mode,*args))

"""Printed riders, optional choices, controller scope and owner-relative movement."""
from upkeep_mandatory_payments_recipes import OPS
OPS.update({'assert_poison','probe_activation_target','can_target_creature','ai_turns'})
RIDERS={
 LENG:['decline_effect','own_effect','discard_cost','no_maximum','hand_scope','source_lost'],
 ACADEMY:['decline_effect','own_effect','discard_cost','source_lost'],
 WEAPON:['target_artifact','target_enchantment','target_land','short_black','short_blue','short_green','short_red','short_white','shroud_probe','repeat_activation','donated_source'],
 PULMONIC:['enemy_sliver_flying','enemy_sliver_death','flying_source_lost','exiled_battlefield'],
 WHEEL:['enchanted_opponent','hand_origin','library_origin','exile_unaffected','source_lost'],
 PROGENITUS:['protection_red','protection_colorless','protection_targets','protection_equipment','unblockable','fogged','borrowed_sacrifice'],
 DARKSTEEL:['indestructible','lethal_damage','trample','fogged','exiled_battlefield','borrowed_sacrifice'],
 BLIGHTSTEEL:['indestructible','lethal_damage','trample','fogged','exiled_battlefield','borrowed_sacrifice'],
 CHOSEN:['ordinary_death','combat','fogged','exiled_battlefield','borrowed_sacrifice'],
 NEXUS:['opponent_turn','two_extra_turns'],
}
_matrix_variants=variants
def variants(s):return _matrix_variants(s)+[m+'_'+str(1 if m=='no_maximum' else 0) for m in RIDERS[s['csvid']]]
_before_rider_board=Board
class RiderBoard(_PilotBoard):
 def build(self):
  c,k=self.csvid,self.mode;self.poison=[0,0]
  if k in ('no_maximum','hand_scope'):
   for p in (0,1):
    for i in range(12):self.add(f'deck{p}_{i}','Craw Wurm',p,'library')
    for i in range(8 if p==1 else 1):self.add(f'cargo{p}_{i}','Craw Wurm',p,'hand')
   return
  if k=='borrowed_sacrifice':
   self.objects['source'].update(player=1,zone='library');self.owners['source']=1
   self.setup=[(r,1 if r=='source' else p,2 if r=='source' else z,cid,f) for r,p,z,cid,f in self.setup];self.library[1].append('source')
   self.add('tutor','Bribery',0,'hand');self.add('probe','Fling',0,'hand')
  for p,names in ((0,('Island','Forest','Swamp')),(1,('Plains','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{p}_{i}',n,p,'library')
  if k=='borrowed_sacrifice':return
  if c in (LENG,ACADEMY):
   self.add('discarded','Grizzly Bears',0,'hand')
   if k=='discard_cost':self.add('cost_source','Noose Constrictor',0,'battlefield')
   else:self.add('probe','Mind Rot',0 if k=='own_effect' else 1,'hand')
   if k=='source_lost':self.add('removal','Naturalize' if c==LENG else 'Stone Rain',0,'hand')
  elif c==WEAPON:
   name={'target_artifact':'Spellbook','target_enchantment':'Glorious Anthem','target_land':'Forest','shroud_probe':'Blastoderm'}.get(k,'Grizzly Bears')
   self.add('victim',name,1,'battlefield')
   if k=='repeat_activation':self.add('second_victim','Hill Giant',1,'battlefield')
   if k=='donated_source':self.add('gift','Donate',0,'hand');self.add('removal','Naturalize',1,'hand')
  elif c==WHEEL:
   if k=='library_origin':self.add('miller','Codex Shredder',0,'hand')
   elif k in ('hand_origin','enchanted_opponent'):
    self.add('discarded','Grizzly Bears',1 if k=='enchanted_opponent' else 0,'hand');self.add('probe','Mind Rot',0 if k=='enchanted_opponent' else 1,'hand')
   else:
    self.add('victim','Grizzly Bears',0,'battlefield');self.add('probe','Swords to Plowshares' if k=='exile_unaffected' else 'Murder',0,'hand')
    if k=='source_lost':self.add('removal','Naturalize',0,'hand')
  elif c==PULMONIC:
   if k in ('enemy_sliver_flying','enemy_sliver_death'):self.add('sibling','Metallic Sliver',1,'battlefield')
   if k=='enemy_sliver_flying':self.add('wall','Wall of Stone',0,'battlefield')
   if k=='enemy_sliver_death':self.add('probe','Murder',0,'hand')
   if k=='flying_source_lost':
    self.add('sibling','Metallic Sliver',0,'battlefield');self.add('wall','Wall of Stone',1,'battlefield');self.add('removal','Unsummon',0,'hand')
   if k=='exiled_battlefield':self.add('probe','Swords to Plowshares',0,'hand')
  elif c==NEXUS:
   if k=='two_extra_turns':self.add('second',self.name,0,'hand')
  elif k in ('trample','fogged','unblockable','combat'):
   self.add('wall','Wall of Stone',1,'battlefield')
   if k=='fogged':self.add('fog','Fog',1,'hand')
  elif k in ('indestructible','ordinary_death','exiled_battlefield','lethal_damage'):
   self.add('probe',{'indestructible':'Murder','ordinary_death':'Murder','exiled_battlefield':'Swords to Plowshares','lethal_damage':'Shivan Meteor'}[k],0,'hand')
  elif k in ('protection_red','protection_colorless','protection_targets','protection_equipment'):
   self.add('contrast','Grizzly Bears',0,'battlefield')
   if k=='protection_targets':
    self.add('red','Shock',0,'hand');self.add('colorless','Scour from Existence',0,'hand');self.add('aura','Pacifism',0,'hand')
   elif k=='protection_equipment':self.add('equipment','Bonesplitter',0,'hand')
   else:self.add('probe','Pyroclasm' if k=='protection_red' else "Kozilek's Return",0,'hand')
 def state(self):
  super().state()
  for p in (0,1):self.emit('assert_poison',player=p,value=self.poison[p])
 def opening(self,actor=0):
  self.emit('turn',player=actor);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
 def place_library(self,r,*,top=False,shuffle=False):
  p=self.owners[r]
  if self.objects[r]['zone']=='library':self.move(r,'hand')
  self.objects[r]['player']=p
  super().place_library(r,top=top,shuffle=shuffle)
 def hand_limit(self):
  self.emit('advance_turn');self.emit('turn',player=self.owner);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  self.enter_paid();self.emit('ai_turns',value=2);self.draw(0,1);self.draw(1,1)
  if self.mode=='hand_scope':
   for i in (0,1):self.move('cargo1_'+str(i),'graveyard')
  self.emit('refresh');self.done()
 def effect_discard(self):
  k,c=self.mode,self.csvid
  if k=='source_lost':
   self.cast_paid('removal',targets=('source',));self.settle();self.move('removal','graveyard');self.move('source','graveyard');self.done()
  if k=='discard_cost':
   self.emit('choose_zone_card',player=0,value=self.rows['Grizzly Bears']['csvid']);self.emit('activate',ref='cost_source',value=1);self.stack=1
   self.move('discarded','graveyard');self.settle();self.observe('cost_source','power',3);self.observe('cost_source','toughness',3);self.done();return
  actor=self.objects['probe']['player'];self.emit('turn',player=actor);self.cast_paid('probe',player_target=0)
  self.emit('choose_zone_card',player=0,value=self.rows['Grizzly Bears']['csvid'])
  top=k=='own_effect' and c==LENG
  if top:self.emit('choose_trigger_source',ref='source',player=0)
  if k=='decline_effect' and c==ACADEMY:self.emit('choose_dialog',player=0,value=1)
  self.settle();self.move('probe','graveyard')
  if top:self.place_library('discarded',top=True)
  else:self.move('discarded','graveyard')
  self.done()
 def weapon(self):
  k=self.mode;fee=[0,1,1,1,1,1]
  if k=='donated_source':
   self.emit('choose_player',player=0,value=1);self.cast_paid('gift',targets=('source',));self.settle();self.move('gift','graveyard');self.objects['source']['player']=1
   self.emit('bind_permanent',ref='source',player=1,value=self.csvid,index=-1);self.done()
   self.cast_paid('removal',targets=('source',));self.emit('choose_dialog',player=0,value=0);self.settle();self.move('removal','graveyard');self.place_library('source',shuffle=True);self.done();return
  if k.startswith('short_'):
   pool=fee.copy();pool[{'black':1,'blue':2,'green':3,'red':4,'white':5}[k[6:]]]=0;self.fund(0,pool);self.wallet[0]=pool
   self.emit('activate',ref='source',value=0);self.mana('assert_mana',0,pool);self.emit('assert_stack',value=0);self.done();return
  if k=='shroud_probe':
   self.fund(0,fee);self.wallet[0]=fee.copy();self.emit('probe_activation_target',ref='source',other='victim',index=-1,value=0);self.emit('probe_activation_target',ref='source',other='source',index=-1,value=1);self.done();return
  for target in (('victim','second_victim') if k=='repeat_activation' else ('victim',)):
   self.fund(0,fee);self.emit('choose_target',ref=target,player=0);self.emit('activate',ref='source',value=1);self.wallet[0]=list(ZERO);self.stack=1
   self.mana('assert_mana',0);self.emit('assert_stack',value=1);self.settle();self.move(target,'exile');self.observe('source','tapped',0);self.done()
 def wheel(self):
  k=self.mode
  if k in ('hand_origin','enchanted_opponent'):
   actor=self.objects['probe']['player'];target=1-actor;self.emit('turn',player=actor);self.cast_paid('probe',player_target=target)
   if target==0:self.emit('choose_zone_card',player=0,value=self.rows['Grizzly Bears']['csvid'])
   self.emit('choose_dialog',player=0,value=0);self.settle();self.move('probe','graveyard');self.place_library('discarded');self.done()
  elif k=='library_origin':
   self.cast_paid('miller');self.settle();self.enter('miller');self.done()
   self.emit('choose_dialog',player=0,value=0);self.emit('choose_player',player=0,value=0);self.emit('activate',ref='miller',value=1);self.stack=1;self.tapped['miller']=1
   self.emit('choose_dialog',player=0,value=0);self.settle();first=self.library[0].pop(0);self.library[0].append(first);self.done()
  elif k=='exile_unaffected':
   self.cast_paid('probe',targets=('victim',));self.emit('choose_dialog',player=0,value=0);self.settle();self.move('victim','exile');self.life[0]+=2;self.place_library('probe');self.done()
  else:
   self.cast_paid('removal',targets=('source',));self.emit('choose_dialog',player=0,value=0);self.settle();self.place_library('source');self.move('removal','graveyard');self.done()
   self.cast_paid('probe',targets=('victim',));self.settle();self.move('victim','graveyard');self.move('probe','graveyard');self.done()
 def sliver(self):
  k=self.mode
  if k=='enemy_sliver_death':
   self.cast_paid('probe',targets=('sibling',));self.emit('choose_dialog',player=1,value=0);self.settle()
   self.move('probe','graveyard');self.place_library('sibling',top=True);self.done()
   self.emit('assert_zone_multiplicity',player=1,zone=0,index=self.rows['Metallic Sliver']['csvid'],value=0);self.emit('assert_zone_multiplicity',player=1,zone=1,index=self.rows['Metallic Sliver']['csvid'],value=0)
   self.emit('assert_zone_multiplicity',player=0,zone=3,index=self.rows['Murder']['csvid'],value=1);self.emit('assert_stack',value=0);self.emit('assert_choices_consumed');return
  if k=='exiled_battlefield':return self.creature_removal()
  if k=='flying_source_lost':
   self.cast_paid('removal',targets=('source',));self.settle();self.move('source','hand');self.move('removal','graveyard');self.done()
  else:self.emit('advance_turn');self.emit('untap_step',player=1);self.emit('turn',player=1)
  self.emit('begin_attackers');self.emit('attack',ref='sibling',value=1);self.emit('finish_attackers');self.emit('begin_blockers');self.emit('block',ref='wall',other='sibling',value=int(k=='flying_source_lost'))
  self.emit('advance_combat');self.emit('combat_damage');self.emit('refresh');self.emit('end_combat')
  if k=='enemy_sliver_flying':self.life[0]-=1
  else:self.observe('wall','damage',1)
  self.done()
 def combat(self):
  c,k=self.csvid,self.mode
  for p in (1,0):self.emit('advance_turn');self.emit('untap_step',player=p);self.emit('turn',player=p)
  self.emit('begin_attackers');self.emit('attack',ref='source',value=1);self.emit('finish_attackers');self.emit('begin_blockers')
  blocked=c!=PROGENITUS;self.emit('block',ref='wall',other='source',value=int(blocked))
  if k=='fogged':self.cast_paid('fog');self.settle();self.move('fog','graveyard')
  self.emit('advance_combat');self.emit('combat_damage');self.emit('refresh');self.emit('end_combat')
  if k!='fogged':
   if c==PROGENITUS:self.life[1]-=10
   elif c==CHOSEN:self.observe('wall','damage',2)
   else:
    self.move('wall','graveyard')
    if c==BLIGHTSTEEL:self.poison[1]=3
    else:self.life[1]-=3
  self.emit('require_card',ref='source',prop='in_play',value=1);self.done()
 def creature_removal(self):
  k=self.mode
  if k=='lethal_damage':self.emit('choose_dialog',player=0,value=0)
  self.cast_paid('probe',targets=('source',));self.settle();self.move('probe','graveyard')
  if k=='exiled_battlefield':self.move('source','exile');self.life[0]+=int(self.oracle[self.name]['power'])
  elif k=='ordinary_death':self.place_library('source')
  else:
   self.emit('require_card',ref='source',prop='in_play',value=1);self.observe('source','damage',13 if k=='lethal_damage' else 0)
  self.done()
 def protection(self):
  k=self.mode
  if k in ('protection_red','protection_colorless'):
   self.cast_paid('probe');self.settle();self.move('probe','graveyard');self.move('contrast','graveyard');self.emit('require_card',ref='source',prop='in_play',value=1);self.observe('source','damage',0);self.done()
  elif k=='protection_targets':
   for ref in ('red','colorless','aura'):
    fee=self.cost(ref);self.fund(0,fee);self.wallet[0]=fee.copy();self.emit('can_target_creature',ref=ref,other='source',value=0);self.emit('can_target_creature',ref=ref,other='contrast',value=1);self.done()
   self.fund(0,ZERO);self.wallet[0]=list(ZERO);self.done()
  else:
   self.cast_paid('equipment');self.settle();self.enter('equipment');self.fund(0,[1,0,0,0,0,0]);self.wallet[0]=[1,0,0,0,0,0]
   self.emit('probe_activation_target',ref='equipment',other='source',index=-1,value=0);self.emit('probe_activation_target',ref='equipment',other='contrast',index=-1,value=1);self.done()
 def borrowed(self):
  self.cast_paid('tutor');self.emit('choose_zone_card',player=0,value=self.csvid);self.settle();self.move('tutor','graveyard');self.enter('source',controller=0);self.ordered[1]=False;self.shuffles[1]+=1;self.done()
  self.fund(0,self.cost('probe'));self.emit('choose_target',ref='source',player=0);self.emit('choose_player',player=0,value=1)
  if self.csvid in SELF_SHUFFLE:self.emit('choose_dialog',player=1,value=0)
  self.emit('cast',ref='probe',value=1);self.move('probe','stack');self.wallet[0]=list(ZERO);self.stack=1;self.emit('assert_stack',value=1);self.emit('require_card',ref='probe',prop='in_hand',value=0);self.mana('assert_mana',0)
  self.place_library('source',shuffle=self.csvid in SELF_SHUFFLE);self.settle();self.move('probe','graveyard');self.life[1]-=int(self.oracle[self.name]['power']);self.done()
 def nexus(self):
  self.cast_paid('source');self.emit('choose_dialog',player=0,value=0);self.settle();self.place_library('source',shuffle=True);self.done()
  if self.mode=='two_extra_turns':
   self.cast_paid('second');self.emit('choose_dialog',player=0,value=0);self.settle();self.place_library('second',shuffle=True);self.done()
  for p in (0,0,1):self.emit('advance_scheduled_turn',value=p)
  self.done()
 def run(self):
  k,c=self.mode,self.csvid
  if k in ('no_maximum','hand_scope'):return self.hand_limit()
  self.opening(1 if k=='opponent_turn' else 0)
  if k=='borrowed_sacrifice':return self.borrowed()
  if c==NEXUS:return self.nexus()
  if c==WHEEL and k=='enchanted_opponent':
   self.cast_paid('source',player_target=1);self.settle();self.enter('source');self.done()
  else:self.enter_paid()
  if c in (LENG,ACADEMY):self.effect_discard()
  elif c==WEAPON:self.weapon()
  elif c==WHEEL:self.wheel()
  elif c==PULMONIC:self.sliver()
  elif k.startswith('protection_'):self.protection()
  elif k in ('trample','fogged','unblockable','combat'):self.combat()
  else:self.creature_removal()
def Board(c,name,mode,*args):return RiderBoard(c,name,mode,*args) if mode in RIDERS[c] else _before_rider_board(c,name,mode,*args)
_before_rider_operations=operations
def operations(raw):
 for x in raw:
  if x[0] in ('assert_poison',):yield dict(op=x[0],player=x[4],value=x[5])
  elif x[0]=='ai_turns':yield dict(op=x[0],value=x[5])
  elif x[0]=='probe_activation_target':yield dict(op=x[0],ref=x[1],other=x[2],index=x[7],value=x[5])
  elif x[0]=='can_target_creature':yield dict(op=x[0],ref=x[1],other=x[2],value=x[5])
  else:yield from _before_rider_operations([x])

"""Close printed infect, hybrid-payment, source-loss and replacement timing boundaries."""
ADDONS={LENG:['hand_source_lost'],ACADEMY:['tapped_mana'],WEAPON:['self_exile'],WHEEL:['white_payment','mixed_payment'],BLIGHTSTEEL:['infect_counters','replacement_not_death'],DARKSTEEL:['replacement_not_death'],PROGENITUS:['replacement_not_death'],CHOSEN:['replacement_not_death']}
for c,modes in ADDONS.items():RIDERS[c].extend(modes)
def variants(s):return _matrix_variants(s)+[m+'_'+str(1 if m in ('no_maximum','hand_source_lost') else 0) for m in RIDERS[s['csvid']]]
_before_final_board=Board
class FinalBoundaryBoard(RiderBoard):
 def build(self):
  c,k=self.csvid,self.mode
  if k=='replacement_not_death':
   self.poison=[0,0]
   for p,names in ((0,('Island','Forest','Swamp')),(1,('Plains','Mountain','Island'))):
    for i,n in enumerate(names):self.add(f'deck{p}_{i}',n,p,'library')
   self.add('artist','Zulaport Cutthroat',0,'battlefield');self.add('normal','Grizzly Bears',0,'battlefield');self.add('prelude','Murder',0,'hand');self.add('probe','Murder' if c==CHOSEN else 'Fling',0,'hand');return
  if k=='hand_source_lost':
   self.mode='no_maximum';super().build();self.mode=k;self.add('removal','Naturalize',0,'hand');return
  super().build()
  if k=='tapped_mana':self.add('spender','Bonesplitter',0,'hand')
  if k=='infect_counters':self.add('tree','Tree of Redemption',1,'battlefield')
 def cost(self,r):
  if r=='source' and self.mode in ('white_payment','mixed_payment'):return [0,0,0,0,0,2] if self.mode=='white_payment' else [0,0,0,1,0,1]
  return super().cost(r)
 def run(self):
  c,k=self.csvid,self.mode
  if k=='hand_source_lost':
   self.emit('advance_turn');self.emit('turn',player=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done();self.enter_paid()
   self.cast_paid('removal',targets=('source',));self.settle();self.move('source','graveyard');self.move('removal','graveyard');self.done()
   self.emit('ai_turns',value=2);self.draw(0,1);self.draw(1,1)
   for i in (0,1):self.move('cargo1_'+str(i),'graveyard')
   self.emit('refresh');self.done();return
  self.opening();self.enter_paid()
  if k in ('white_payment','mixed_payment'):return
  if k=='tapped_mana':
   self.emit('activate',ref='source',value=1);self.wallet[0]=[1,0,0,0,0,0];self.mana('assert_mana',0,self.wallet[0]);self.emit('activate',ref='source',value=0);self.mana('assert_mana',0,self.wallet[0]);self.observe('source','tapped',1)
   self.emit('cast',ref='spender',value=1);self.move('spender','stack');self.wallet[0]=list(ZERO);self.stack=1;self.settle();self.enter('spender');self.done();return
  if k=='self_exile':
   self.fund(0,[0,1,1,1,1,1]);self.emit('choose_target',ref='source',player=0);self.emit('activate',ref='source',value=1);self.wallet[0]=list(ZERO);self.stack=1;self.settle();self.move('source','exile');self.done();return
  if k=='infect_counters':
   for p in (1,0):self.emit('advance_turn');self.emit('untap_step',player=p);self.emit('turn',player=p)
   self.emit('begin_attackers');self.emit('attack',ref='source',value=1);self.emit('finish_attackers');self.emit('begin_blockers');self.emit('block',ref='tree',other='source',value=1);self.emit('advance_combat');self.emit('combat_damage');self.emit('refresh');self.emit('end_combat')
   self.emit('require_card',ref='tree',prop='in_play',value=1);self.observe('tree','minus1_counters',11);self.observe('tree','power',-11);self.observe('tree','toughness',2);self.observe('tree','damage',0);self.observe('source','damage',0);self.done();return
  # The same real nontargeted life trigger is first qualified by an ordinary death.
  self.cast_paid('prelude',targets=('normal',));self.settle();self.move('normal','graveyard');self.move('prelude','graveyard');self.life[0]+=1;self.life[1]-=1;self.done()
  if c==CHOSEN:
   self.cast_paid('probe',targets=('source',));self.settle();self.move('probe','graveyard');self.place_library('source')
  else:
   self.fund(0,self.cost('probe'));self.emit('choose_target',ref='source',player=0);self.emit('choose_player',player=0,value=1);self.emit('choose_dialog',player=0,value=0)
   self.emit('cast',ref='probe',value=1);self.move('probe','stack');self.wallet[0]=list(ZERO);self.stack=1;self.emit('assert_stack',value=1);self.mana('assert_mana',0)
   self.place_library('source',shuffle=True);self.settle();self.move('probe','graveyard');self.life[1]-=int(self.oracle[self.name]['power'])
  # Replacement prevents the source from dying, so the witness cannot trigger again.
  self.done()
def Board(c,name,mode,*args):return FinalBoundaryBoard(c,name,mode,*args) if mode in ADDONS.get(c,()) else _before_final_board(c,name,mode,*args)
