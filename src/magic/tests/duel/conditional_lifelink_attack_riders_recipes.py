"""Whole pinned characteristic creature size rules."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle
FAMILY='conditional_lifelink_attack_riders';PREFIX='ConditionalLifelinkAttackRidersRecipe';SEED=9053
PROFILE=Path(__file__).parent/'data/conditional_lifelink_attack_riders_wave9_profiles.json'
IDS={12540:'plains_bonus_activated_lifelink',10123:'red_haste_white_lifelink',6698:'equipped_bonus_vigilance',10828:'plains_first_strike_lifelink',11374:'equipped_first_strike_lifelink',14504:'white_or_black_lifelink',15088:'enchantment_bonus_lifelink',16152:'another_vampire_haste_printed_lifelink'}
MODES=('condition',)
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,printed_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),effect=IDS[c],printed_keywords=o['keywords'])
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in IDS or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole conditional mana source required')
 return parameters(o,c)
def variants(s):return [f'condition_{p}' for p in (0,1)]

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
  c,p,q=self.csvid,self.owner,self.foe;self.equipped=False
  if c in (6698,11374):self.add('equipment','Bonesplitter',p,'hand')
  else:self.add('enabler',{12540:'Plains',10123:'Skyknight Legionnaire',10828:'Plains',14504:'Rhox War Monk',15088:'Seal of Cleansing',16152:'Vampire Nighthawk'}[c],p,'battlefield')
  if c in (10828,11374,12540):self.add('blocker','Furnace Whelp' if c==10828 else 'Hill Giant',q,'battlefield')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def cost(self,r):return cost_from_oracle(self.oracle[self.objects[r]['name']])
 def stats(self):
  o=self.oracle[self.name];b=int(self.csvid in (12540,15088) or self.csvid==6698 and self.equipped);return int(o['power'])+b+2*int(self.equipped),int(o['toughness'])+b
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
  c,p,q=self.csvid,self.owner,self.foe;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done();self.cast_paid('source');self.settle();self.move('source','battlefield');self.tapped['source']=0;self.emit('bind_permanent','source',player=p,value=c,index=-1)
  if c not in (10123,16152):self.observe('source','sick',1)
  self.done()
  if c in (6698,11374):
   self.cast_paid('equipment');self.settle();self.move('equipment','battlefield');self.tapped['equipment']=0;self.emit('bind_permanent','equipment',player=p,value=self.rows['Bonesplitter']['csvid'],index=-1);self.done();self.fund(p,[1,0,0,0,0,0]);self.emit('choose_target','source',player=p);self.emit('activate','equipment',value=1);self.wallet[p]=list(ZERO);self.emit('assert_stack',value=1);self.state();self.emit('assert_choices_consumed');self.settle();self.equipped=True;self.done()
  if c not in (10123,16152):self.next_turn();self.next_turn();self.observe('source','sick',0)
  if c==12540:
   self.fund(p,[0,0,0,0,0,1]);self.emit('activate','source',value=1);self.wallet[p]=list(ZERO);self.emit('assert_stack',value=1);self.state();self.emit('assert_choices_consumed');self.settle();self.done()
  power=self.stats()[0];self.emit('begin_attackers');self.emit('attack','source',value=1);self.tapped['source']=int(c!=6698);self.emit('finish_attackers');self.settle();self.emit('begin_blockers')
  if 'blocker' in self.objects:self.emit('block','blocker',other='source',value=int(c!=12540))
  self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.emit('require_card','source',prop='in_play',value=1);self.observe('source','damage',0)
  if c in (10828,11374):self.move('blocker','graveyard');self.emit('require_card','blocker',prop='in_play',value=0)
  else:self.life[q]-=power
  if c!=6698:self.life[p]+=power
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
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=['Positive actual combat transport pilots only. Whole printed Oracle/cost/base stats remain independent. Cliffrunner owns red+white Skyknight and really attacks fresh5 gaining5; Markov owns another Vampire Nighthawk and really attacks fresh4 gaining4, with its lifelink printed unconditionally. Arctic with real Plains is3/2; after actual maturity a real paidW activation resolves and its flying rejects a ground block, dealing/gaining3. Sejiri has real Plains and actually first-strikes2/2 Whelp, gaining2 and taking0. Abzan owns a white Rhox and really deals/gains3. Blood-Cursed owns an actual Seal enchantment and is4/3, deals/gains4. Real paid Bonesplitter cast alone does not equip: actual1-mana equip makes Leonin4/4 (printed1/3+conditional1/1+Equipment2/0) and Sunspear4/2 (no conditional size bonus). Mature Leonin attacks untapped for4; Sunspear first-strikes3/3 Giant for4, gains4 and takes0. No enabler grants the observed source keyword to other creatures.'],untested_components=['Full absent/foreign/wrong-type/color/self/another and independent Cliffrunner red/white clauses, actual equipment move/removal, costs/source/enabler/control/lifecycle, lifelink/haste/first-strike/vigilance lost/restored, Arctic activation timing/cost/expiry/repeat and legal layers/cleanup must expand before enrollment. No synthetic keyword/history/attachment or raw availability Known.'])))
 return out



_CombatPilotBoard=Board
_CombatPilotExpand=expand
COMMON=('absent','foreign','wrong_kind','enabler_hand','enabler_grave','enabler_tapped','many','enabler_added','enabler_bounced','enabler_replayed','enabler_destroyed','enabler_control_return','source_bounce_replay','source_control_damage','source_countered','short_color','short_generic','counter_layer','pump_expiry','humility','lifelink_blocked','lifelink_noncombat')
MATRIX_MODES={c:COMMON for c in IDS}
EQUIPPED={6698,11374}
for c in IDS:
 if c in EQUIPPED:MATRIX_MODES[c]+=('equipment_present','equip_other','equip_move_back','equipment_bounced','equipment_replayed','equipment_stolen_return','equip_short','pending_equip_bounce','source_replay_equip')
 else:MATRIX_MODES[c]+=('pending_remove',)
 if c in (10123,16152):MATRIX_MODES[c]+=('haste_absent','haste_removed','haste_restored')
 if c in (10828,11374):MATRIX_MODES[c]+=('first_strike_absent','first_strike_removed','first_strike_restored')
 if c in (12540,10828):MATRIX_MODES[c]+=('dual_plains','white_nonland')
 if c==12540:MATRIX_MODES[c]+=('ability_no_plains','ability_repeat','ability_expiry','ability_fresh','ability_short','ability_wrong_color','ability_other_turn','ability_response','ability_pending_remove','ability_replay')
 if c==10123:MATRIX_MODES[c]+=('red_only','white_only','both_colors','mana_land_colorless','self_red','self_white')
 if c==14504:MATRIX_MODES[c]+=('white_only','black_only','both_colors','self_white','self_black')
 if c==16152:MATRIX_MODES[c]+=('other_foreign','mature_no_other')
def variants(s):return [f'condition_{p}' for p in (0,1)]+[f'{k}_{p}' for k in MATRIX_MODES[s['csvid']] for p in (0,1)]

class CombatMatrix(Ledger):
 def build(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe
  self.equipped=False;self.counter_bonus=0;self.pump_bonus=0;self.active_lifelink=False;self.humility=False;self.source_colors=None;self.source_ref_valid=True
  absent=k in ('absent','enabler_added','haste_absent','first_strike_absent','ability_no_plains','mature_no_other','self_red','self_white','self_black')
  name={12540:'Plains',10123:'Skyknight Legionnaire',6698:'Bonesplitter',10828:'Plains',11374:'Bonesplitter',14504:'Rhox War Monk',15088:'Seal of Cleansing',16152:'Vampire Nighthawk'}[c]
  if k=='wrong_kind':name='Island' if c in (12540,10828) else 'Grizzly Bears'
  if k=='dual_plains':name='Plateau'
  if k=='white_nonland':name='Rhox War Monk'
  if k=='red_only':name='Furnace Whelp'
  if k=='white_only':name='Rhox War Monk'
  if k=='black_only':name='Vampire Nighthawk'
  if k=='both_colors':name='Skyknight Legionnaire' if c==10123 else 'Cartel Aristocrat'
  if k=='mana_land_colorless':name='Mountain'
  seat=q if k in ('foreign','other_foreign') else p
  zone='hand' if absent or k=='enabler_hand' or c in EQUIPPED else 'graveyard' if k=='enabler_grave' else 'battlefield'
  if c in EQUIPPED:
   if k in ('foreign','equipment_present'):zone='battlefield'
   if k=='enabler_grave':zone='graveyard'
  self.add('enabler',name,seat,zone)
  if zone=='battlefield':self.tapped['enabler']=int(k in ('enabler_tapped','short_color','short_generic','ability_short','ability_wrong_color'))
  if k=='many':self.add('extra_enabler','Spellbook' if c in EQUIPPED else name,p,'battlefield')
  if k in ('enabler_bounced','enabler_replayed','source_bounce_replay','source_replay_equip','equipment_bounced','equipment_replayed','haste_removed','haste_restored','first_strike_removed','first_strike_restored','pending_remove','pending_equip_bounce','ability_pending_remove','ability_replay','counter_layer','pump_expiry'):self.add('answer','Boomerang',q,'hand')
  if k=='enabler_destroyed':self.add('answer','Stone Rain' if c in (12540,10828) else 'Disenchant' if c in EQUIPPED or c==15088 else 'Murder',q,'hand')
  if k=='source_countered':self.add('counter','Counterspell',q,'hand')
  if k in ('enabler_control_return','source_control_damage','equipment_stolen_return'):self.add('theft','Confiscate',q,'hand');self.add('return','Disenchant',p,'hand')
  if k in ('counter_layer','pump_expiry'):self.add('layer','Burst of Strength' if k=='counter_layer' else 'Giant Growth',p,'hand')
  if k=='humility':self.add('blank','Humility',p,'hand')
  if k in ('self_red','self_white','self_black'):self.add('lace',{'self_red':'Chaoslace','self_white':'Purelace','self_black':'Deathlace'}[k],p,'hand')
  if k in ('equip_other','equip_move_back'):self.add('recipient','Grizzly Bears',p,'battlefield')
  if k.startswith('first_strike'):self.add('blocker','Furnace Whelp' if c==10828 else 'Hill Giant',q,'battlefield')
  if k in ('lifelink_blocked','lifelink_noncombat','source_control_damage'):self.add('wall','Wall of Tanglecord',p if k=='source_control_damage' else q,'battlefield')
  if k in ('lifelink_noncombat','source_control_damage'):self.add('bite','Rabid Bite',q if k=='source_control_damage' else p,'hand')
  if k=='ability_response':self.add('parent','Shock',q,'hand')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def cost(self,r):
  o=self.oracle[self.objects[r]['name']]
  return list(ZERO) if o['mana_cost']=='{0}' else cost_from_oracle(o)
 def permanents(self):return [(r,self.oracle[o['name']]) for r,o in self.objects.items() if o['zone']=='battlefield' and o['player']==self.objects['source']['player']]
 def controls_color(self,colors):return any(set(self.source_colors if r=='source' and self.source_colors is not None else o['colors'])&set(colors) for r,o in self.permanents())
 def plains(self):return any('Land' in o['type_line'] and 'Plains' in o['type_line'].split() for r,o in self.permanents())
 def other_vampire(self):return any(r!='source' and 'Vampire' in o['type_line'].split() for r,o in self.permanents())
 def enchantment(self):return any('Enchantment' in o['type_line'] for r,o in self.permanents())
 def lifelink(self):
  if self.humility:return False
  return {12540:lambda:self.active_lifelink,10123:lambda:self.controls_color('W'),6698:lambda:False,10828:self.plains,11374:lambda:self.equipped,14504:lambda:self.controls_color('WB'),15088:self.enchantment,16152:lambda:True}[self.csvid]()
 def haste(self):return not self.humility and (self.csvid==10123 and self.controls_color('R') or self.csvid==16152 and self.other_vampire())
 def first_strike(self):return not self.humility and (self.csvid==10828 and self.plains() or self.csvid==11374 and self.equipped)
 def vigilance(self):return not self.humility and self.csvid==6698 and self.equipped
 def stats(self):
  c=self.csvid;o=self.oracle[self.name];a=b=1 if self.humility else None
  if not self.humility:
   bonus=int(c==12540 and self.plains() or c==15088 and self.enchantment() or c==6698 and self.equipped);a=int(o['power'])+bonus;b=int(o['toughness'])+bonus
  v=self.counter_bonus+self.pump_bonus;return a+v+2*int(self.equipped),b+v
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
  if self.objects['source']['zone']=='battlefield':
   for prop,v in zip(('power','toughness','tapped','plus1_counters'),(*self.stats(),self.tapped['source'],self.counter_bonus)):
    if self.source_ref_valid:self.emit('require_card','source',prop='in_play',value=1);self.observe('source',prop,v)
    else:self.emit('assert_matching_permanents',player=self.objects['source']['player'],index=self.csvid,prop=prop,value=v)
 def cleanup_model(self):self.active_lifelink=False;self.pump_bonus=0
 def next_turn(self):
  assert self.wallet==[list(ZERO),list(ZERO)]
  self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current);self.cleanup_model()
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=0
  self.done()
 def mature(self):self.next_turn();self.next_turn();self.observe('source','sick',0)
 def enter_card(self,r):
  self.move(r,'battlefield');self.tapped[r]=0;self.emit('bind_permanent',r,player=self.objects[r]['player'],value=self.rows[self.objects[r]['name']]['csvid'],index=-1);self.emit('require_card',r,prop='in_play',value=1)
 def permanent(self,r):self.cast_paid(r);self.settle();self.enter_card(r);self.done()
 def add_enabler(self):
  self.emit('bind_hand','enabler',player=self.owner,value=self.rows[self.objects['enabler']['name']]['csvid'],index=-1)
  if 'Land' in self.oracle[self.objects['enabler']['name']]['type_line']:self.emit('play_land','enabler',value=1);self.enter_card('enabler');self.done()
  else:self.permanent('enabler')
 def equip(self,target='source',*,late_bounce=False):
  p=self.owner;self.fund(p,[1,0,0,0,0,0]);self.emit('choose_target',target,player=p);self.emit('activate','enabler',value=1);self.wallet[p]=list(ZERO);self.stack=1;self.emit('assert_stack',value=1);self.state();self.emit('assert_choices_consumed')
  if late_bounce:
   self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard');self.move('source','hand');self.equipped=False;self.done();return
  self.settle();self.equipped=target=='source';self.done()
  if 'recipient' in self.objects:self.observe('recipient','power',2+(0 if self.equipped else 2));self.observe('recipient','toughness',2)
 def bounce(self,r):
  self.cast_paid('answer',targets=(r,));self.settle();self.move('answer','graveyard');self.move(r,'hand')
  if r=='source':self.counter_bonus=self.pump_bonus=0;self.active_lifelink=False;self.source_colors=None
  if r=='source' or r=='enabler' and self.csvid in EQUIPPED:self.equipped=False
  self.done()
 def activate_lifelink(self,*,pending=False):
  p=self.objects['source']['player'];self.fund(p,[0,0,0,0,0,1]);self.emit('activate','source',value=1);self.wallet[p]=list(ZERO);self.stack+=1;self.emit('assert_stack',value=self.stack);self.state();self.emit('assert_choices_consumed')
  if pending:return
  self.settle();self.active_lifelink=True;self.done()
 def unblocked(self,*,allowed=True,wall=False):
  p=self.objects['source']['player'];q=1-p;power=self.stats()[0];gain=self.lifelink()
  if wall and self.csvid==12540:
   self.fund(q,[0,0,0,1,0,0]);self.emit('activate','wall',value=1);self.wallet[q]=list(ZERO);self.emit('assert_stack',value=1);self.state();self.emit('assert_choices_consumed');self.settle();self.done()
  self.emit('begin_attackers');self.emit('attack','source',value=int(allowed))
  if allowed:self.tapped['source']=int(not self.vigilance())
  self.emit('finish_attackers');self.settle();self.emit('begin_blockers')
  if wall and allowed:self.emit('block','wall',other='source',value=1)
  self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat')
  if allowed:
   if wall:self.observe('wall','damage',power)
   else:self.life[q]-=power
   if gain:self.life[p]+=power
   self.observe('source','damage',0)
  self.done()
 def blocked_first_strike(self):
  c=self.csvid;power=self.stats()[0];gain=self.lifelink();first=self.first_strike();self.emit('begin_attackers');self.emit('attack','source',value=1);self.tapped['source']=1;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('block','blocker',other='source',value=1);self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat')
  if gain:self.life[self.owner]+=power
  if first:
   self.move('blocker','graveyard');self.emit('require_card','blocker',prop='in_play',value=0);self.observe('source','damage',0)
  else:
   self.move('source','graveyard');self.emit('require_card','source',prop='in_play',value=0)
   if c==10828:self.move('blocker','graveyard');self.emit('require_card','blocker',prop='in_play',value=0)
   else:self.observe('blocker','damage',power)
  self.done()
 def bite_damage(self):
  power=self.stats()[0];gain=self.lifelink();p=self.objects['source']['player'];self.cast_paid('bite',targets=('source','wall'));self.settle();self.move('bite','graveyard');self.observe('wall','damage',power);self.observe('source','damage',0)
  if gain:self.life[p]+=power
  self.done()
 def run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if k.startswith('short_'):
   pool=self.cost('source');pool[0 if k=='short_generic' else next(i for i in range(1,6) if pool[i])]-=1;self.wallet[p]=pool;self.fund(p,pool);self.emit('cast','source',value=0);self.emit('require_card','source',prop='in_hand',value=1);self.done();return
  self.cast_paid('source')
  if k=='source_countered':self.cast_paid('counter',response=True);self.settle(response=True);self.move('source','graveyard');self.move('counter','graveyard');self.done();return
  if k=='pending_remove':self.cast_paid('answer',response=True,targets=('enabler',));self.settle(response=True);self.move('answer','graveyard');self.move('enabler','hand')
  else:self.settle()
  self.enter_card('source');self.done()
  equipment_ready=c in EQUIPPED and k not in ('absent','foreign','wrong_kind','enabler_hand','enabler_grave','enabler_added','first_strike_absent','equipment_present','equip_short','pending_equip_bounce')
  if equipment_ready:self.permanent('enabler');self.equip()
  if k=='equip_short':
   self.permanent('enabler');self.fund(p,ZERO);self.emit('activate','enabler',value=0);self.emit('assert_stack',value=0);self.done();return
  if k=='pending_equip_bounce':self.permanent('enabler');self.equip(late_bounce=True);return
  if k=='enabler_added':
   self.add_enabler()
   if c in EQUIPPED:self.equip()
  if k in ('enabler_bounced','enabler_replayed','equipment_bounced','equipment_replayed','haste_removed','haste_restored','first_strike_removed','first_strike_restored','counter_layer','pump_expiry'):
   if k in ('counter_layer','pump_expiry'):
    self.cast_paid('layer',targets=('source',));self.settle();self.move('layer','graveyard')
    if k=='counter_layer':self.counter_bonus=1
    else:self.pump_bonus=3
    self.done()
   self.bounce('enabler')
   if k in ('enabler_replayed','equipment_replayed','haste_restored','first_strike_restored','counter_layer','pump_expiry'):
    self.add_enabler()
    if c in EQUIPPED:self.equip()
   if k in ('counter_layer','pump_expiry'):self.emit('cleanup');self.cleanup_model();self.done()
  if k=='enabler_destroyed':
   self.cast_paid('answer',targets=('enabler',));self.settle();self.move('answer','graveyard');self.move('enabler','graveyard')
   if c in EQUIPPED:self.equipped=False
   self.done()
  if k in ('source_bounce_replay','source_replay_equip','ability_replay'):
   self.bounce('source');self.emit('bind_hand','source',player=p,value=c,index=-1);self.permanent('source')
   if k=='source_replay_equip':self.equip()
  if k in ('enabler_control_return','equipment_stolen_return','source_control_damage'):
   target='source' if k=='source_control_damage' else 'enabler';self.cast_paid('theft',targets=(target,));self.settle();self.move('theft','battlefield');self.tapped['theft']=0;self.objects[target]['player']=q
   if target=='source':self.source_ref_valid=False
   self.emit('bind_permanent','theft',player=q,value=self.rows['Confiscate']['csvid'],index=-1);self.done()
   if target=='source':
    self.emit('bind_permanent','source',player=q,value=c,index=-1);self.source_ref_valid=True
    if c==12540:self.activate_lifelink()
    self.bite_damage()
   self.cast_paid('return',targets=('theft',));self.settle();self.move('return','graveyard');self.move('theft','graveyard');self.objects[target]['player']=p
   if target=='source':self.emit('bind_permanent','source',player=p,value=c,index=-1)
   self.done()
   if target=='source':return
  if k in ('equip_other','equip_move_back'):
   self.equip('recipient')
   if k=='equip_move_back':self.equip()
  if k in ('self_red','self_white','self_black'):
   self.cast_paid('lace',targets=('source',));self.settle();self.move('lace','graveyard');self.source_colors=set({'self_red':'R','self_white':'W','self_black':'B'}[k]);self.done()
  if k=='humility':self.cast_paid('blank');self.settle();self.move('blank','battlefield');self.tapped['blank']=0;self.humility=True;self.done()
  if k in ('ability_short','ability_wrong_color'):
   self.wallet[p]=list(ZERO) if k=='ability_short' else [0,0,0,1,0,0];self.fund(p,self.wallet[p]);self.emit('activate','source',value=0);self.emit('assert_stack',value=0);self.done();return
  if k=='ability_fresh':self.activate_lifelink();self.unblocked(allowed=False);self.mature();self.unblocked();return
  if k.startswith('haste_') or c==10123 and k in ('red_only','self_red'):
   self.unblocked(allowed=bool(self.haste()));return
  if c==10123 and k in ('white_only','self_white','mana_land_colorless'):self.unblocked(allowed=False)
  if k=='lifelink_noncombat':
   if c==12540:self.activate_lifelink()
   self.bite_damage();return
  self.mature()
  if k.startswith('first_strike_'):self.blocked_first_strike();return
  if c==12540 and k.startswith('ability_'):
   if k=='ability_other_turn':self.next_turn()
   if k=='ability_response':
    self.cast_paid('parent',player_target=p);self.activate_lifelink(pending=True);self.settle();self.move('parent','graveyard');self.life[p]-=2;self.active_lifelink=True;self.done();self.unblocked();return
   if k=='ability_pending_remove':
    self.activate_lifelink(pending=True);self.cast_paid('answer',targets=('enabler',));self.settle();self.move('answer','graveyard');self.move('enabler','hand');self.active_lifelink=True;self.done()
   else:self.activate_lifelink()
   if k=='ability_repeat':self.activate_lifelink()
   if k=='ability_expiry':self.emit('cleanup');self.cleanup_model();self.done();self.next_turn();self.next_turn()
   if k=='ability_other_turn':self.next_turn();self.unblocked();return
  if c==12540 and k=='lifelink_blocked':self.activate_lifelink()
  self.unblocked(wall=k=='lifelink_blocked')

def Board(c,name,mode,owner,rows,oracle):return (_CombatPilotBoard if mode=='condition' else CombatMatrix)(c,name,mode,owner,rows,oracle)
def expand(name,c,d,s,selected,rows,oracle):
 out=_CombatPilotExpand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if not row['_recipe']['variant'].startswith('condition_'):
   row['_recipe']['covered_clauses']=d['oracle_text'].splitlines()+['Independent condition/color/type/own/another boundaries, printed stats, paid source/enabler/equipment and real control/lifecycle histories. Actual lifelink through blocked, unblocked and noncombat damage credits the current creature controller. Independent haste/first strike/vigilance, exact wallet/life/physical owner zones and libraries. Real counters, pump expiry and Humility layers.']
   row['_recipe']['untested_components']=['All16 original pilot BODY/FULL rows retained verbatim. Arctic actual W lifelink activation is independent of Plains, can repeat without multiplying life, works fresh and in response, and expires through real cleanup/turn progress. No synthetic type/color/keyword/counter/history or illegal choices are Known. Arctic other-turn activation is verified by real paid admission and subsequent actual expiry; arbitrary multiplayer and unforced AI preference remain outside scope.']
 return out
