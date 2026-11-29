"""Whole pinned graveyard return abilities through their real native actions."""
from collections import Counter
from functools import lru_cache
import json
from pathlib import Path
from death_counter_trigger_recipes import exact
from recipes import cost_from_oracle
from upkeep_followup_movement_and_control_recipes import Scene as Board,ZONE,shaped_steps as base_shaped_steps

FAMILY='activated_graveyard_reanimation'
LABEL='ActivatedGraveyardReanimationRecipe'
SEED=9005
NECRO,SKELETON,NIGHTMARE,REBIRTH,DARETTI,SEDRIS=4092,11165,3546,8259,14451,10058
ZERO=(0,)*6
MODES={
 NECRO:('haste_attack','grave_position','enemy_end','sick','tapped','short_fee','enemy_only','grave_shroud'),
 SKELETON:('paid_return','normal_cast','real_death','repeat','short_fee','wrong_color','anytime','shroud_nontarget','cage'),
 NIGHTMARE:('return','repeat','borrowed_source','sorcery_denied','no_sacrifice','wrong_grave','wrong_type','grave_shroud'),
 REBIRTH:('cast_three','cast_zero','cast_boundary','forecast','forecast_once','forecast_reset','forecast_wrong_grave','forecast_main'),
 DARETTI:('plus_zero','plus_one','plus_two','minus_return','minus_no_sacrifice','once_turn','emblem_artifact','emblem_creature'),
 SEDRIS:('haste_attack','end_exile','death_exile','bounce_exile','wrong_type','wrong_grave','sorcery_denied','provider_removed'),
}
FILES={NECRO:'urza_destiny.c',SKELETON:'m11.c',NIGHTMARE:'exodus.c',REBIRTH:'dissension.c',DARETTI:'commander_2014.c',SEDRIS:'shards_of_alara.c'}
GAPS={
 NECRO:['The real cleanup/end-turn dispatch witnesses the next end-step sacrifice; no intervening priority window within that trigger is claimed.'],
 SKELETON:['The API reference is an asserted graveyard index, never a live instance. Pending-zone assertions preserve Oracle effect timing even if native payment removes the source early.'],
 NIGHTMARE:['Cross-owner source bounce is observed through actual Confiscate and its original owner hand; logical ability-stack controller attribution is not separately observable.'],
 REBIRTH:['Forecast reveal visibility and response-time targeting are not separately exposed: the native source selects its target during resolution. Actual hand ability, fee, upkeep/once-turn restriction and returned identity remain asserted.'],
 DARETTI:['Commander deck-construction designation has no existing fixture observer. All three printed loyalty modes use actual loyalty accrued on real turns. Native minus-two target selection occurs at resolution, so response-time target timing is an explicit gap.'],
 SEDRIS:['The production source exposes a battlefield proxy instead of granting graveyard Unearth; Oracle graveyard activation is required before dependent actions. No proxy substitution or artificial ability grant is used. Logical ability controller attribution is not separately inspected.'],
}
PROFILE=Path(__file__).with_name('data')/f'{FAMILY}_wave9_profiles.json'
@lru_cache(maxsize=1)
def pins():return json.loads(PROFILE.read_bytes())
def mode_seats(cid):
 for mode in MODES[cid]:
  for actor in (0,1):yield mode,actor
def shape(record,cid):
 pin=pins()['sources'].get(record.get('name'))
 if cid not in MODES or not pin or pin['registry']['csvid']!=cid or not exact(pin['oracle'],record) or record.get('layout')!='normal':
  raise ValueError('complete pinned normal graveyard return source required')
 return dict(csvid=cid,cost=cost_from_oracle(record))
def variants(s):return [f'{m}_{p}' for m,p in mode_seats(s['csvid'])]
def spec(declaration,record):
 pin=pins()['sources'].get(record.get('name'))
 if not pin:raise ValueError('missing graveyard return pin')
 s=shape(record,pin['registry']['csvid']);chosen=declaration.get('variants')
 if declaration.get('family')!=FAMILY or type(declaration.get('version')) is not int or declaration['version']!=2 or declaration.get('oracle_text')!=record['oracle_text'] or not exact(declaration.get('params'),s):
  raise ValueError('whole pinned graveyard return declaration required')
 if type(chosen) is not list or not chosen or len(chosen)!=len(set(chosen)) or any(type(v)is not str for v in chosen) or set(chosen)-set(variants(s)):
  raise ValueError('explicit distinct graveyard return variants required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for name,pin in pins()[group].items():
   if not exact(oracle.get(name),pin['oracle']) or not exact(rows.get(name),pin['registry']):raise ValueError('changed graveyard return identity: '+name)

class Scene(Board):
 def require(self,ref,prop,value):self.emit('require_card',ref,prop=prop,value=value)
 def zone_card(self,ref,*,index=None):
  name,owner,zone=self.cards[ref]
  self.emit('assert_zone_card',player=owner,zone=zone,index=self.zones[owner][zone].index(ref) if index is None else index,value=self.id(ref))
 def bind(self,ref,alias='returned',*,tapped=0,sick=1):
  name,owner,_=self.cards[ref]
  # Require ordinary visible identity before a binder can turn a missing effect into a harness error.
  self.emit('assert_zone_multiplicity',player=owner,zone='battlefield',index=self.id(ref),value=1)
  self.emit('bind_permanent',alias,player=owner,index=-1,value=self.id(ref))
  self.require(alias,'in_play',1)
  for k,v in [('csvid',self.id(ref)),('tapped',tapped)]:self.prop(alias,k,v)
  if 'Creature' in self.oracle[name]['type_line']:
   for k,v in [('sick',sick),('power',int(self.oracle[name]['power'])),('toughness',int(self.oracle[name]['toughness']))]:self.prop(alias,k,v)
 def end(self):
  for p in (0,1):self.mana(p)
  self.emit('cleanup');self.resolve()
 def grave_query(self,ref,budget,expected):
  owner=self.cards[ref][1];self.zone_card(ref)
  self.emit('prepare_graveyard_abilities');self.mana(owner,budget,write=True);self.emit('refresh')
  self.emit('require_can_activate_graveyard',ref,value=int(expected))
 def grave_activate(self,ref,budget):
  self.grave_query(ref,budget,True);owner=self.cards[ref][1]
  self.emit('choose_dialog',player=owner,value=1)
  self.emit('activate_graveyard',ref,value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
  self.mana(owner)
  # Return is an effect, not a removal activation cost. Never normalize this to GAPAID_REMOVE.
  self.zone_card(ref)
 def control_owner(self,ref,new_owner):
  name,old,zone=self.cards[ref];self.zones[old][zone].remove(ref);self.zones[new_owner][zone].append(ref);self.cards[ref]=name,new_owner,zone
 def response_combat(self):
  for op in ('begin_attackers','finish_attackers','begin_blockers','advance_combat'):self.emit(op)
 def finish_empty_combat(self):
  self.emit('combat_damage');self.resolve();self.emit('end_combat')
 def attack(self,ref,amount):
  self.emit('begin_attackers');self.emit('attack',ref,value=1);self.prop(ref,'attacking',1)
  for op in ('finish_attackers','begin_blockers','advance_combat','combat_damage'):self.emit(op)
  self.resolve();self.emit('end_combat');self.life[self.foe]-=amount

 def necromancer(self):
  mode=self.mode;positive=mode in ('haste_attack','grave_position','enemy_end')
  if mode=='grave_position':self.add('first_grave','Plains',self.actor,'graveyard')
  self.add('target','Hill Giant',self.foe if mode=='enemy_only' else self.actor,'graveyard')
  if mode=='grave_shroud':self.add('shroud','Silent Gravestone',self.foe,'battlefield')
  self.cast_permanent()
  if mode!='sick':self.next_own_main()
  if mode=='enemy_end':self.next_main(self.foe)
  if mode=='tapped':self.attack('source',1);self.prop('source','tapped',1)
  fee=ZERO if mode=='short_fee' else (0,1,0,0,0,0)
  self.mana(self.actor,fee,write=True);self.emit('refresh')
  self.emit('require_can_activate','source',value=int(positive))
  if not positive:
   self.emit('activate','source',value=0);self.mana(self.actor,fee);self.mana(self.actor,write=True);return
  self.emit('choose_zone_card',player=self.actor,value=self.id('target'))
  self.emit('activate','source',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.mana(self.actor)
  self.move('source','graveyard');self.prop('source','in_play',0);self.zone_card('target');self.resolve()
  self.move('target','battlefield');self.bind('target',sick=0)
  if mode=='haste_attack':self.attack('returned',3)
  self.end();self.move('target','graveyard');self.prop('returned','in_play',0)

 def skeleton(self):
  mode=self.mode
  if mode not in ('normal_cast','real_death','repeat'):
   self.setup=[(r,p,3 if r=='source' else z,c,s) for r,p,z,c,s in self.setup];self.move('source','graveyard')
  if mode in ('real_death','repeat'):self.add('shock','Shock',self.foe,'hand')
  if mode=='repeat':self.add('second_shock','Shock',self.foe,'hand')
  if mode=='shroud_nontarget':self.add('shroud','Silent Gravestone',self.foe,'battlefield')
  if mode=='cage':self.add('cage',"Grafdigger's Cage",self.foe,'battlefield')
  if mode in ('normal_cast','real_death','repeat'):
   self.cast_permanent();self.stats('source')
   if mode=='normal_cast':return
   self.cast_spell('shock',target='source');self.move('source','graveyard')
  if mode=='anytime':self.next_main(self.foe)
  fee=(0,1,0,0,0,0) if mode=='short_fee' else (1,0,0,0,1,0) if mode=='wrong_color' else (1,1,0,0,0,0)
  if mode in ('short_fee','wrong_color'):
   self.grave_query('source',fee,False);self.emit('activate_graveyard','source',value=0);self.mana(self.actor,fee);self.mana(self.actor,write=True);return
  self.grave_activate('source',fee);self.resolve()
  if mode=='cage':self.zone_card('source');return
  self.move('source','battlefield');self.bind('source',tapped=1)
  if mode=='repeat':
   self.cast_spell('second_shock',target='returned');self.move('source','graveyard');self.zone_card('source',index=0)
   self.grave_activate('source',fee);self.resolve();self.move('source','battlefield');self.bind('source','returned_again',tapped=1)

 def nightmare(self):
  mode=self.mode;user=self.foe if mode=='borrowed_source' else self.actor
  if mode!='no_sacrifice':self.add('cost','Suntail Hawk',user,'battlefield')
  name='Spellbook' if mode=='wrong_type' else 'Hill Giant'
  self.add('target',name,self.foe if mode=='wrong_grave' else user,'graveyard')
  if mode=='repeat':self.add('second','Grizzly Bears',user,'graveyard')
  if mode=='grave_shroud':self.add('shroud','Silent Gravestone',self.foe,'battlefield')
  if mode=='borrowed_source':self.add('steal','Confiscate',self.foe,'hand')
  self.cast_permanent();provider='source'
  if mode=='borrowed_source':
   self.next_main(self.foe);self.cast_permanent('steal',target='source');self.control_owner('source',self.foe)
   self.emit('bind_permanent','borrowed',player=self.foe,index=-1,value=self.cid);provider='borrowed'
  if mode=='sorcery_denied':self.response_combat()
  good=mode in ('return','repeat','borrowed_source')
  self.emit('require_can_activate',provider,value=int(good))
  if not good:
   self.emit('activate',provider,value=0)
   if mode=='sorcery_denied':self.finish_empty_combat()
   return
  def use(target,cost):
   self.emit('choose_zone_card',player=user,value=self.id(target))
   if user==0:self.emit('choose_target','returned' if cost=='target' else cost,player=user)
   self.emit('activate',provider,value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
   self.move(cost,'graveyard');self.move('source','hand')
   if user!=self.actor:
    self.control_owner('source',self.actor);self.move('steal','graveyard')
   self.zone_card('source');self.zone_card(target);self.resolve();self.move(target,'battlefield');self.bind(target,'returned' if target=='target' else 'returned_second')
  use('target','cost')
  if mode=='repeat':
   self.emit('bind_hand','source',player=self.actor,index=-1,value=self.cid);self.cast_permanent();use('second','target')

 def forecast_upkeep(self):
  self.next_main(self.foe);self.emit('advance_turn');self.emit('untap_step',player=self.actor);self.emit('upkeep_step',player=self.actor);self.resolve()
 def rebirth(self):
  mode=self.mode
  self.add('target','Suntail Hawk',self.foe if mode=='forecast_wrong_grave' else self.actor,'graveyard')
  if mode=='cast_three':
   self.add('second','Raging Goblin',self.actor,'graveyard');self.add('third','Elvish Mystic',self.actor,'graveyard')
  if mode in ('cast_boundary','forecast_reset','forecast_once'):
   self.add('second','Grizzly Bears' if mode=='cast_boundary' else 'Raging Goblin',self.actor,'graveyard')
   self.add('wrong','Spellbook',self.actor,'graveyard')
  if mode.startswith('cast_'):
   selected=() if mode=='cast_zero' else ('target','second','third') if mode=='cast_three' else ('target',)
   def choose():
    for ref in selected:self.emit('choose_zone_card',player=self.actor,value=self.id(ref))
    # The selector loops up to min(3, total grave count), including ineligible foils.
    if len(selected)<min(3,len(self.zones[self.actor]['graveyard'])):self.emit('choose_zone',player=self.actor,value=-1)
   self.cast('source',setup_choice=choose);self.resolve();self.move('source','graveyard')
   for ref in selected:self.move(ref,'battlefield');self.bind(ref,'returned_'+ref,sick=0 if ref=='second' and mode=='cast_three' else 1)
   return
  if mode!='forecast_main':self.forecast_upkeep()
  fee=(5,0,0,0,0,1);good=mode not in ('forecast_main','forecast_wrong_grave')
  self.mana(self.actor,fee,write=True);self.emit('refresh');self.emit('require_can_activate_hand','source',value=int(good))
  if not good:
   self.emit('activate_hand','source',value=0);self.mana(self.actor,fee);self.mana(self.actor,write=True);return
  def forecast(ref):
   self.emit('choose_dialog',player=self.actor,value=1);self.emit('activate_hand','source',value=1)
   self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.prop('source','in_hand',1);self.mana(self.actor)
   self.emit('choose_zone_card',player=self.actor,value=self.id(ref));self.resolve();self.move(ref,'battlefield');self.bind(ref,'forecast_'+ref,sick=0 if ref=='second' else 1)
  forecast('target')
  if mode in ('forecast_once','forecast_reset'):
   self.mana(self.actor,fee,write=True);self.emit('refresh');self.emit('can_activate_hand','source',value=0);self.mana(self.actor,fee);self.mana(self.actor,write=True)
  if mode=='forecast_reset':
   self.forecast_upkeep();self.mana(self.actor,fee,write=True);self.emit('refresh');self.emit('require_can_activate_hand','source',value=1);forecast('second')

 def loyalty(self,label,delta):
  self.emit('can_activate','source',value=1);self.emit('choose_activation_mode','source',player=self.actor,prop=label,value=1)
  self.emit('activate','source',value=1);self.emit('require_activation_mode',value=1);self.emit('assert_stack',value=1)
  self.loyal+=delta;self.emit('assert_counter','source',prop='loyalty',value=self.loyal)
 def daretti(self):
  mode=self.mode;n=2 if mode=='plus_two' else 1 if mode=='plus_one' else 0
  if n:
   self.add('discard_one','Mountain',self.actor,'hand')
   if n==2:self.add('discard_two','Island',self.actor,'hand')
   self.select_library([('draw_one','Plains'),('draw_two','Swamp'),('behind','Forest')])
  if mode=='minus_return':self.add('cost','Darksteel Myr',self.actor,'battlefield')
  if mode.startswith('minus_'):self.add('target','Ornithopter',self.actor,'graveyard')
  if mode.startswith('emblem_'):self.add('cost','Lotus Petal' if mode=='emblem_artifact' else 'Ornithopter',self.actor,'battlefield')
  if mode=='emblem_creature':self.add('kill','Shock',self.foe,'hand')
  self.cast_permanent();self.loyal=3;self.emit('assert_counter','source',prop='loyalty',value=3)
  if mode.startswith('minus_'):
   self.loyalty('Sac & return artifact',-2)
   self.zone_card('target')
   if mode=='minus_return':
    self.prop('cost','in_play',1)
    if self.actor==0:self.emit('choose_target','cost',player=self.actor)
    self.emit('choose_zone_card',player=self.actor,value=self.id('target'))
   self.resolve()
   if mode=='minus_return':self.move('cost','graveyard');self.move('target','battlefield');self.bind('target')
   return
  if mode.startswith('emblem_'):
   for i in range(4):
    self.loyalty('Discard & draw',2)
    self.resolve()
    if i<3:self.next_own_main()
   self.next_own_main();self.loyalty('Emblem',-10);self.resolve()
   self.emit('bind_internal_effect','emblem',player=self.actor,value=14452)
   if mode=='emblem_artifact':
    self.emit('choose_color',player=self.actor,value=4);self.emit('activate','cost',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0)
    self.mana(self.actor,(0,0,0,0,1,0));self.mana(self.actor,write=True)
   else:
    self.cast_spell('kill',target='cost')
   self.move('cost','graveyard');self.zone_card('cost');self.end();self.move('cost','battlefield')
   # Zone/multiplicity plus all-matching public properties avoid binding a missing return.
   self.emit('assert_zone_multiplicity',player=self.actor,zone='battlefield',index=self.id('cost'),value=1)
   self.emit('assert_matching_permanents',player=self.actor,index=self.id('cost'),prop='tapped',value=0)
   if mode=='emblem_creature':
    self.emit('assert_matching_permanents',player=self.actor,index=self.id('cost'),prop='power',value=0)
    self.emit('assert_matching_permanents',player=self.actor,index=self.id('cost'),prop='toughness',value=2)
   return
  self.loyalty('Discard & draw',2)
  for ref in ('discard_one','discard_two')[:n]:self.emit('choose_zone_card',player=self.actor,value=self.id(ref))
  self.resolve()
  for ref in ('discard_one','discard_two')[:n]:self.move(ref,'graveyard')
  for ref in ('draw_one','draw_two')[:n]:self.move(ref,'hand')
  if mode=='once_turn':self.emit('can_activate','source',value=0)

 def sedris(self):
  mode=self.mode
  self.add('target','Plains' if mode=='wrong_type' else 'Hill Giant',self.foe if mode=='wrong_grave' else self.actor,'graveyard')
  # Independently implemented Unearth creates the real Rules Engine proxy; the vanilla Giant has no native ability.
  self.add('native_unearth','Dregscape Zombie',self.actor,'graveyard')
  if mode in ('bounce_exile','provider_removed'):self.add('bounce','Unsummon',self.actor,'hand')
  if mode=='death_exile':self.add('kill','Murder',self.foe,'hand')
  self.cast_permanent()
  if mode=='provider_removed':self.cast_spell('bounce',target='source');self.move('source','hand')
  if mode=='sorcery_denied':self.response_combat()
  good=mode not in ('wrong_type','wrong_grave','sorcery_denied','provider_removed')
  fee=(2,1,0,0,0,0)
  self.grave_query('target',fee,good)
  if not good:
   self.emit('activate_graveyard','target',value=0);self.mana(self.cards['target'][1],fee);self.mana(self.cards['target'][1],write=True)
   if mode=='sorcery_denied':self.finish_empty_combat()
   return
  self.emit('choose_dialog',player=self.actor,value=1);self.emit('activate_graveyard','target',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.mana(self.actor)
  self.zone_card('target');self.resolve();self.move('target','battlefield');self.bind('target',sick=0)
  if mode=='haste_attack':self.attack('returned',3)
  if mode=='death_exile':self.cast_spell('kill',target='returned')
  elif mode=='bounce_exile':self.cast_spell('bounce',target='returned')
  else:self.end()
  self.move('target','exile');self.prop('returned','in_play',0)

 def play(self):
  self.emit('turn',player=self.actor);self.emit('present_ai_dialogs',value=1)
  for p in (0,1):self.mana(p,write=True)
  {NECRO:self.necromancer,SKELETON:self.skeleton,NIGHTMARE:self.nightmare,REBIRTH:self.rebirth,DARETTI:self.daretti,SEDRIS:self.sedris}[self.cid]()
  self.receipts();self.emit('present_ai_dialogs',value=0)

def shaped_steps(raw):
 for row,step in zip(raw,base_shaped_steps(raw)):
  op,ref,other,prop,player,value,zone,index,color=row
  if op=='choose_activation_mode':step=dict(op=op,ref=ref,player=player,mode_label=prop,allow_auto_nonmana=bool(value),fallback_color=color)
  elif op=='bind_internal_effect':step=dict(op=op,ref=ref,player=player,value=value)
  elif op in ('can_activate_hand','require_can_activate_hand','activate_hand','require_can_activate','require_card','can_activate_graveyard','require_can_activate_graveyard','activate_graveyard'):step['value']=value
  yield step
def expand(name,csvid,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows)
 if csvid!=s['csvid']:raise ValueError('graveyard return source identity changed')
 names={r['csvid']:n for n,r in rows.items() if r['kind'] in ('card','token')};zones=tuple(ZONE);out=[]
 for variant in selected:
  mode,actor=variant.rsplit('_',1);scene=Scene(rows[name],int(actor),mode,rows,oracle);scene.play();setup=[]
  for ref,p,z,cid,state in scene.setup:
   obj=dict(ref=ref,player=p,zone=zones[z],name=names[cid])
   if state:obj['state']=[{1:'tapped',32:'token'}[state]]
   setup.append(obj)
  out.append(dict(name=f'{LABEL}_{csvid}_{variant}',card=name,fixture='empty_main',seed=SEED,setup=setup,steps=list(shaped_steps(scene.steps)),
   _recipe=dict(family=FAMILY,version=2,variant=variant,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS.get(csvid,[]))))
 return out


"""Append-only whole-Oracle compositions; calibrated six-card scene code remains intact."""
ORIGINAL=frozenset(MODES)
CHAMPION,STRAY,CHRONO,DOOMED,DREAMS,SHRIKE,CARETAKER=14233,13675,8503,6122,1903,9779,670
BOMBER,PHOENIX,RETAINERS,NECROSAVANT,NIM,NOREST,ORDER=10297,11292,4223,2750,6744,3832,9621
ADVOCATE,REVIVALIST,SAFFI,SCARECRONE,SEKKI,SORIN,STRANDS=5992,8998,8650,9864,7739,12265,3044
WHIP,TEMPLE,MASTERPIECE,GHOULSTEED,WANDERER,LILIANA,RUMORS,WHISPER,WINDGRACE=13598,15792,15831,15833,16895,16961,17902,18560,19101
MODES.update({
 CHAMPION:('raid_return','no_raid','opponent_raid','cannot_block'),STRAY:('one','two','zero','short_fee','sick'),
 CHRONO:('return_skip','normal','short_fee'),DOOMED:('return','sick','short_fee','enemy_only'),
 DREAMS:('white','black','wrong_color','bounce_exile','upkeep_paid','upkeep_declined'),
 SHRIKE:('normal_flying','aura','aura_declined','short_hybrid'),CARETAKER:('upkeep_return','main_denied','foe_upkeep'),
 BOMBER:('normal_hit','unearth_hit','unearth_expiry','sorcery_denied'),PHOENIX:('normal_flying_haste','metalcraft','two_artifacts','main_denied'),
 RETAINERS:('return','wrong_legend','foe_turn','after_attackers'),NECROSAVANT:('return_upkeep','no_sacrifice','main_denied'),
 NIM:('upkeep_return','self_sacrifice','artifact_power','main_denied'),NOREST:('died_this_turn','old_grave','discarded','expired'),
 ORDER:('return','not_tapped','mv4_denied','short_fee'),ADVOCATE:('three_cards','short_foe_grave','foe_noncreatures','sick'),
 REVIVALIST:('rebel','non_rebel','short_fee','sick'),SAFFI:('dies','bounce','expired','foreign_target'),
 SCARECRONE:('return','draw_self','return_repeat','draw_short'),SEKKI:('prevent_two','lethal_creates_eight','sacrifice_eight','seven_denied'),
 SORIN:('token_lifelink','emblem_team','ultimate_three','ultimate_indestructible'),STRANDS:('return','no_swamp','short_fee','enemy_swamp'),
 WHIP:('return_haste_lifelink','bounce_exile','team_lifelink','sorcery_denied'),TEMPLE:('return','short_fee','normal_mana','anytime'),
 MASTERPIECE:('discard_return','short_discard','normal_flying','hand_power'),GHOULSTEED:('discard_return','short_discard','normal','short_fee'),
 WANDERER:('return_empty','return_one','two_cards_denied','sorcery_denied','normal_tapped'),
 LILIANA:('counter_one','counter_zero','destroy_marked','ultimate_all'),RUMORS:('return_league','wrong_watermark','short_fee','opponent_grave'),
 WHISPER:('self_and_other','one_creature','sick','wrong_grave'),WINDGRACE:('plus_land','plus_nonland','plus_empty','minus_zero','minus_two','ultimate_zero','ultimate_targets')})
FILES.update({CHAMPION:'khans_of_tarkir.c',STRAY:'born_of_the_gods.c',CHRONO:'time_spiral.c',DOOMED:'onslaught.c',DREAMS:'ice_age.c',SHRIKE:'eventide.c',CARETAKER:'legends.c',BOMBER:'alara_reborn.c',PHOENIX:'scars_of_mirrodin.c',RETAINERS:'portal_1_2_3k.c',NECROSAVANT:'visions.c',NIM:'mirrodin.c',NOREST:'urza_saga.c',ORDER:'shadowmoor.c',ADVOCATE:'judgement.c',REVIVALIST:'future_sight.c',SAFFI:'time_spiral.c',SCARECRONE:'eventide.c',SEKKI:'saviors_of_kamigawa.c',SORIN:'dark_ascension.c',STRANDS:'weatherlight.c',WHIP:'theros.c',TEMPLE:'shadows_over_innistrad.c',MASTERPIECE:'shadows_over_innistrad.c',GHOULSTEED:'shadows_over_innistrad.c',WANDERER:'amonkhet.c',LILIANA:'amonkhet.c',RUMORS:'unstable.c',WHISPER:'dominaria.c',WINDGRACE:'commander_2018.c'})
GAPS.update({
 STRAY:['The functioning battlefield X-return mode is observed, including legal X0. Printed graveyard 5BB top-library mode is a source-proven test-bridge gap: GA_PUT_ON_TOP_OF_DECK is handled by production RulesEngine but omitted from the current graveyard API mask. A separate paid follow-up fixture remains outstanding; it is not a known game bug.'],
 PHOENIX:['The source implements an automatic upkeep callback rather than the printed activated graveyard action. Correct target-specific activation is required after the actual upkeep, with zero mana during automatic processing; later effects are unreached if availability is missing.'],
 NIM:['Native source implements an automatic upkeep callback instead of the printed activated ability. The correct activated graveyard action is required before dependent return/sacrifice; no invented permission or callback is used.'],
 NECROSAVANT:['Native AI has an automatic upkeep callback while human has a real graveyard activated path. Correct post-upkeep activation is required for both actors, without offering mana to the automatic callback.'],
 SHRIKE:['Concrete hybrid paths use actual white or black mana; human X1 and optional Aura enter through native payment and resolution inputs. Automated discretionary X1 is held because its input is not independently calibrated; both actors retain X0/no-Aura and ordinary flying paths. No information-slot setter or legal AI-choice baseline is used.'],
 WINDGRACE:['Commander deck-construction designation is not exposed by the duel fixture. All three loyalty modes use real accumulated loyalty and actual targets/token combat. The automated nonland-discard +2 path is held because the native AI strategy restricts its selector to lands; human nonland and both-controller land discards are covered. No illegal choice or AI preference is baselined.'],
 RUMORS:['Printed League watermark identity is sourced independently from the Unstable printing. No synthetic watermark or altered selection predicate is used.'],
})
_pilot_mode_seats=mode_seats
def mode_seats(cid):
 for mode in MODES[cid]:
  for actor in ((0,) if (cid==SHRIKE and mode=='aura' or cid==WINDGRACE and mode=='plus_nonland') else (0,1)):yield mode,actor
_ordinary_cost=cost_from_oracle
def cost_from_oracle(record):
 if record['name']=='Drownyard Temple':return [0]*6
 if record['name']=='Evershrike':return [3,0,0,0,0,2]
 return _ordinary_cost(record)
PilotScene=Scene
class Scene(PilotScene):
 def cast(self,ref,*args,**kwargs):
  if self.cards[ref][0]!='Evershrike':return super().cast(ref,*args,**kwargs)
  p=self.cards[ref][1];self.mana(p,(3,0,0,0,0,2),write=True);self.emit('refresh');self.emit('cast',ref,value=1)
  self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.prop(ref,'in_hand',0);self.mana(p)
 def grave_source(self):
  self.setup=[(r,p,3 if r=='source' else z,c,s) for r,p,z,c,s in self.setup];self.move('source','graveyard')
 def match(self,ref,prop,value):
  self.emit('assert_matching_permanents',player=self.cards[ref][1],index=self.id(ref),prop=prop,value=value)
 def tokens(self,name,quantity,*,power=1,toughness=1,color=None):
  start=sum(n==name and p==self.actor and z=='battlefield' for n,p,z in self.cards.values())
  for i in range(start,start+quantity):
   ref=f'{name.lower().replace(" ","_")}_{i}';self.cards[ref]=name,self.actor,'battlefield';self.zones[self.actor]['battlefield'].append(ref)
  for prop,value in [('token',1),('power',power),('toughness',toughness)]+([] if color is None else [('color',color)]):
   self.emit('assert_matching_permanents',player=self.actor,index=self.rows[name]['csvid'],prop=prop,value=value)
 def pending(self,fee=ZERO,*,provider='source',allowed=True,choices=None,label=None):
  self.mana(self.actor,fee,write=True);self.emit('refresh');self.emit('require_can_activate',provider,value=int(allowed))
  if label:self.emit('choose_activation_mode',provider,player=self.actor,prop=label,value=1)
  if choices:choices()
  self.emit('activate',provider,value=int(allowed))
  if label:self.emit('require_activation_mode',value=1)
  self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=int(allowed))
  self.mana(self.actor,ZERO if allowed else fee)
  if not allowed:self.mana(self.actor,write=True)
 def mature(self):self.next_own_main()
 def upkeep_now(self,owner=None):
  owner=self.actor if owner is None else owner
  if owner==self.actor:self.next_main(self.foe)
  self.emit('advance_turn');self.emit('untap_step',player=owner);self.emit('upkeep_step',player=owner);self.resolve()
 def returned(self,ref='target',*,tapped=0,haste=False,bind=True):
  self.move(ref,'battlefield');self.match(ref,'tapped',tapped)
  if 'Creature' in self.oracle[self.cards[ref][0]]['type_line']:
   for prop in ('power','toughness'):self.match(ref,prop,int(self.oracle[self.cards[ref][0]][prop]))
  if bind:self.bind(ref,tapped=tapped,sick=0 if haste else 1)
 def flying(self):
  self.add('flyer','Suntail Hawk',self.foe,'battlefield')
  self.mature();self.next_main(self.foe)
  self.emit('begin_attackers');self.emit('attack','flyer',value=1);self.emit('finish_attackers');self.emit('begin_blockers')
  self.emit('block','source',other='flyer',value=1);self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.emit('end_combat')
  self.move('flyer','graveyard');self.prop('source','in_play',1);self.prop('source','damage',1)
 def automatic_grave_return(self):
  if self.cid==PHOENIX and self.mode=='metalcraft' or self.cid==NIM and (self.mode in ('upkeep_return','self_sacrifice')) or self.cid==NECROSAVANT and self.mode=='return_upkeep' and self.actor==1:
   return self.paid_legacy_upkeep_return()
  cid,mode=self.cid,self.mode;self.grave_source()
  normal=mode in ('normal','normal_flying','hand_power','normal_tapped','normal_mana','normal_flying_haste','artifact_power','cannot_block')
  if normal:
   self.setup=[(r,p,0 if r=='source' else z,c,s) for r,p,z,c,s in self.setup];self.move('source','hand')
  if cid in (MASTERPIECE,GHOULSTEED):
   count=3 if cid==MASTERPIECE else 2
   if mode=='short_discard':count-=1
   if normal:count=2 if mode=='hand_power' else 0
   for i in range(count):self.add(f'discard_{i}','Forest',self.actor,'hand')
   if cid==MASTERPIECE and mode=='hand_power':self.add('opponent_held','Island',self.foe,'hand')
  if cid==WANDERER:
   for i in range(2 if mode=='two_cards_denied' else 1 if mode=='return_one' else 0):self.add(f'held_{i}','Forest',self.actor,'hand')
  if cid in (NECROSAVANT,NIM) and mode not in ('no_sacrifice','self_sacrifice','artifact_power'):
   self.add('cost','Suntail Hawk',self.actor,'battlefield')
  if cid in (PHOENIX,NIM) and mode!='normal_flying_haste':
   for i in range(2 if cid==NIM or mode=='two_artifacts' else 3):self.add(f'artifact_{i}','Darksteel Relic',self.actor,'battlefield')
   if cid==NIM and mode=='artifact_power':self.add('enemy_artifact','Darksteel Relic',self.foe,'battlefield')
  if cid==CHAMPION and mode in ('raid_return','opponent_raid'):
   self.add('attacker','Grizzly Bears',self.foe if mode=='opponent_raid' else self.actor,'battlefield')
  if normal:
   if cid==TEMPLE:
    self.emit('play_land','source',value=1);self.move('source','battlefield');self.emit('activate','source',value=1);self.emit('assert_stack',value=0)
    self.mana(self.actor,(1,0,0,0,0,0));self.mana(self.actor,write=True);return
   self.cast_permanent();self.prop('source','tapped',int(cid==WANDERER))
   if cid not in (NIM,MASTERPIECE):self.stats('source')
   if cid==NIM:self.prop('source','power',6);self.prop('source','toughness',1);return
   if cid==MASTERPIECE:
    for prop in ('power','toughness'):self.prop('source',prop,7-len(self.zones[self.actor]['hand']))
   if cid in (MASTERPIECE,PHOENIX):
    if cid==PHOENIX:self.prop('source','sick',0);self.attack('source',4)
    self.flying()
   if cid==CHAMPION:
    self.add('enemy','Grizzly Bears',self.foe,'battlefield');self.next_main(self.foe)
    self.emit('begin_attackers');self.emit('attack','enemy',value=1);self.emit('finish_attackers');self.emit('begin_blockers');self.emit('block','source',other='enemy',value=0)
    self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.emit('end_combat');self.life[self.actor]-=2
   return
  if cid==CHAMPION and mode in ('raid_return','opponent_raid'):
   self.emit('prepare_graveyard_abilities')
   attacker=self.actor if mode=='raid_return' else self.foe
   if attacker==self.foe:self.next_main(self.foe)
   self.emit('begin_attackers');self.emit('attack','attacker',value=1);self.emit('finish_attackers');self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.emit('end_combat');self.life[1-attacker]-=2
  if cid in (NECROSAVANT,NIM,PHOENIX) and mode!='main_denied':self.upkeep_now()
  combat=mode=='sorcery_denied'
  if combat:self.response_combat()
  if cid==TEMPLE and mode=='anytime':self.next_main(self.foe)
  fees={CHAMPION:(1,1,0,0,0,0),CHRONO:(1,0,0,0,0,1),PHOENIX:(4,0,0,0,0,0),NECROSAVANT:(3,2,0,0,0,0),NIM:(0,2,0,0,0,0),TEMPLE:(3,0,0,0,0,0),MASTERPIECE:(3,0,1,0,0,0),GHOULSTEED:(2,1,0,0,0,0),WANDERER:(2,1,0,0,0,0)}
  fee=fees[cid];allowed=mode not in ('short_fee','short_discard','two_cards_denied','sorcery_denied','no_raid','opponent_raid','two_artifacts','main_denied','no_sacrifice')
  if mode=='short_fee':fee=tuple(n-int(i==0) for i,n in enumerate(fee))
  self.grave_query('source',fee,allowed)
  if not allowed:
   self.emit('activate_graveyard','source',value=0);self.mana(self.actor,fee);self.mana(self.actor,write=True)
   if combat:self.finish_empty_combat()
   return
  self.emit('choose_dialog',player=self.actor,value=1)
  if cid==NECROSAVANT and self.actor==0:self.emit('choose_target','cost',player=self.actor)
  if cid in (MASTERPIECE,GHOULSTEED):
   self.emit('discard_policy',value=1)
  self.emit('activate_graveyard','source',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.mana(self.actor);self.zone_card('source')
  if cid==NECROSAVANT:self.move('cost','graveyard')
  if cid in (MASTERPIECE,GHOULSTEED):
   for i in range(3 if cid==MASTERPIECE else 2):self.move(f'discard_{i}','graveyard')
   self.emit('discard_policy',value=0)
  if cid==NIM and mode!='self_sacrifice' and self.actor==0:self.emit('choose_target','cost',player=self.actor)
  self.resolve();self.move('source','battlefield')
  if cid==NIM:
   if mode=='self_sacrifice':self.move('source','graveyard')
   else:self.move('cost','graveyard')
  else:
   self.match('source','tapped',int(cid in (CHRONO,TEMPLE,MASTERPIECE,GHOULSTEED,WANDERER)))
   if 'Creature' in self.oracle[self.name]['type_line']:
    for prop in ('power','toughness'):self.match('source',prop,int(self.oracle[self.name][prop])-(len(self.zones[self.actor]['hand']) if cid==MASTERPIECE else 0))
  if cid==CHRONO:
   for player in (self.foe,self.foe,self.actor):self.emit('advance_scheduled_turn',value=player);self.emit('untap_step',player=player)

 def paid_legacy_upkeep_return(self):
  cid,mode=self.cid,self.mode;self.grave_source()
  if cid in (NIM,NECROSAVANT) and mode!='self_sacrifice':self.add('cost','Suntail Hawk',self.actor,'battlefield')
  if cid in (NIM,PHOENIX):
   for i in range(2 if cid==NIM else 3):self.add(f'artifact_{i}','Darksteel Relic',self.actor,'battlefield')
  fee={PHOENIX:(4,0,0,0,0,0),NIM:(0,2,0,0,0,0),NECROSAVANT:(3,2,0,0,0,0)}[cid]
  lands=[]
  for name,count in [('Wastes',fee[0]),('Swamp',fee[1])]:
   for i in range(count):
    ref=f'upkeep_{name.lower()}_{i}';self.add(ref,name,self.actor,'battlefield');lands.append(ref)
  if cid==NIM and mode=='upkeep_return' and self.actor==1:self.add('entry_witness',"Ajani's Welcome",self.actor,'battlefield')
  self.emit('prepare_graveyard_abilities');self.next_main(self.foe)
  self.emit('advance_turn');self.emit('untap_step',player=self.actor)
  for player in (0,1):self.mana(player)
  self.zone_card('source');self.emit('choose_dialog',player=self.actor,value=0)
  if self.actor==0:
   for ref in lands:self.emit('choose_mana_source',ref)
   if cid==NIM and mode=='upkeep_return':self.emit('choose_target','cost',player=0)
   if cid==NIM and mode=='self_sacrifice':self.emit('choose_target_card',player=0,index=0,value=6744)
  self.emit('upkeep_step',player=self.actor);self.resolve();self.mana(self.actor)
  for ref in lands:self.prop(ref,'tapped',1)
  self.move('source','battlefield')
  if cid in (NIM,NECROSAVANT):
   if mode=='self_sacrifice' or cid==NIM and mode=='upkeep_return' and self.actor==1:self.move('source','graveyard')
   else:self.move('cost','graveyard')
  if cid==NIM and mode=='upkeep_return' and self.actor==1:self.life[self.actor]+=1
  if self.cards['source'][2]=='battlefield':
   self.match('source','tapped',0)
   for prop in ('power','toughness'):self.match('source',prop,int(self.oracle[self.name][prop])+(2 if cid==NIM and prop=='power' else 0))
   if cid==PHOENIX:self.match('source','sick',0)
 def typed_return(self):
  cid,mode=self.cid,self.mode
  target='Isamaru, Hound of Konda' if cid==RETAINERS else 'Centaur Courser' if cid==ORDER else 'Defiant Falcon' if cid==REVIVALIST else 'Ornithopter' if cid==SCARECRONE else 'Walking Corpse' if mode=='black' else 'Suntail Hawk' if cid==DREAMS else 'Hill Giant'
  if mode in ('wrong_legend','non_rebel','mv4_denied','wrong_color'):target='Hill Giant'
  if mode=='wrong_grave':target='Hill Giant'
  self.add('target',target,self.foe if mode in ('enemy_only','wrong_grave') else self.actor,'graveyard')
  if cid==STRANDS:self.add('cost','Swamp' if mode!='no_swamp' else 'Forest',self.foe if mode=='enemy_swamp' else self.actor,'battlefield',state=1)
  if cid==WHISPER and mode!='one_creature':self.add('cost','Suntail Hawk',self.actor,'battlefield')
  if cid==WHIP and mode=='team_lifelink':self.add('team','Grizzly Bears',self.actor,'battlefield')
  if cid in (DREAMS,WHIP) and mode in ('bounce_exile',):self.add('bounce','Unsummon',self.actor,'hand')
  if cid==ADVOCATE:
   for i,name in enumerate(('Grizzly Bears','Suntail Hawk','Hill Giant') if mode!='foe_noncreatures' else ('Forest','Island','Shock')):
    if i<2 and mode=='short_foe_grave' or mode!='short_foe_grave':self.add(f'foe_grave_{i}',name,self.foe,'graveyard')
  if cid==DREAMS and mode.startswith('upkeep_'):
   for i in range(2):self.add(f'upkeep_mana_{i}','Wastes',self.actor,'battlefield')
  self.cast_permanent()
  if cid in (DOOMED,ORDER,REVIVALIST,ADVOCATE,SCARECRONE,CARETAKER,WHISPER) and mode!='sick':self.mature()
  if cid==CARETAKER and mode!='main_denied':self.upkeep_now(self.foe if mode=='foe_upkeep' else self.actor)
  if cid==RETAINERS and mode=='foe_turn':self.next_main(self.foe)
  combat=mode in ('sorcery_denied','after_attackers')
  if combat:self.response_combat()
  if cid==ORDER and mode!='not_tapped':self.attack('source',1)
  if cid==WHIP and mode=='team_lifelink':self.attack('team',2);self.life[self.actor]+=2;return
  fee={DOOMED:(0,1,0,0,0,0),RETAINERS:ZERO,ORDER:(1,0,0,0,0,2),REVIVALIST:(6,0,0,0,0,0),STRANDS:(0,2,0,0,0,0),WHISPER:ZERO,CARETAKER:ZERO,ADVOCATE:ZERO,SCARECRONE:(4,0,0,0,0,0),WHIP:(2,2,0,0,0,0),DREAMS:(1,0,1,0,0,0)}[cid]
  allowed=mode not in ('sick','short_fee','enemy_only','wrong_legend','foe_turn','after_attackers','not_tapped','mv4_denied','non_rebel','no_swamp','enemy_swamp','one_creature','wrong_grave','short_foe_grave','main_denied','foe_upkeep','sorcery_denied','wrong_color')
  if mode=='short_fee':fee=tuple(n-int(i==next(j for j,v in enumerate(fee) if v)) for i,n in enumerate(fee))
  def choices():
   if cid in (CARETAKER,STRANDS) and self.actor==0:self.emit('choose_target','source' if cid==CARETAKER else 'cost',player=0)
   if cid==WHISPER and self.actor==0:
    self.emit('choose_target','source',player=0);self.emit('choose_target','cost',player=0)
   self.emit('choose_zone_card',player=self.actor,value=self.id('target'))
   if cid==ADVOCATE:
    for i in range(3):self.emit('choose_zone_card',player=self.actor,value=self.id(f'foe_grave_{i}'))
  self.pending(fee,allowed=allowed,choices=choices if allowed else None,label='Reanimate an artifact creature' if cid==SCARECRONE and allowed else None)
  if not allowed:
   if combat:self.finish_empty_combat()
   return
  if cid in (DOOMED,RETAINERS,CARETAKER,WHISPER):self.move('source','graveyard')
  if cid in (ADVOCATE,REVIVALIST,SCARECRONE,WHIP):self.prop('source','tapped',1)
  if cid==ORDER:self.prop('source','tapped',0)
  if cid in (STRANDS,WHISPER):self.move('cost','graveyard')
  if cid==STRANDS:self.life[self.actor]-=2
  self.resolve();self.returned(haste=cid==WHIP)
  if cid==ADVOCATE:
   for i in range(3):self.move(f'foe_grave_{i}','hand')
  if cid==WHIP:
   if mode=='return_haste_lifelink':self.attack('returned',3);self.life[self.actor]+=3
   if mode=='bounce_exile':self.cast_spell('bounce',target='returned')
   else:self.end()
   self.move('target','exile')
  if cid==DREAMS and mode=='bounce_exile':self.cast_spell('bounce',target='returned');self.move('target','exile')
  if cid==DREAMS and mode.startswith('upkeep_'):
   self.next_main(self.foe);self.emit('advance_turn');self.emit('untap_step',player=self.actor)
   self.mana(self.actor);self.emit('choose_dialog',player=self.actor,value=int(mode=='upkeep_declined'))
   if mode=='upkeep_paid' and self.actor==0:
    for i in range(2):self.emit('choose_mana_source',f'upkeep_mana_{i}')
   self.emit('upkeep_step',player=self.actor);self.resolve();self.mana(self.actor)
   for i in range(2):self.prop(f'upkeep_mana_{i}','tapped',int(mode=='upkeep_paid'))
   if mode=='upkeep_declined':self.move('target','exile')
   else:self.emit('assert_counter','returned',prop='age',value=1)
  if cid==SCARECRONE and mode=='return_repeat':
   self.mature();self.add('second','Darksteel Myr',self.actor,'graveyard')
   self.pending(fee,choices=lambda:self.emit('choose_zone_card',player=self.actor,value=self.id('second')),label='Reanimate an artifact creature');self.resolve();self.returned('second',bind=False)

 def stray(self):
  mode=self.mode;n=2 if mode=='two' else 0 if mode=='zero' else 1
  for i in range(n):self.add(f'cost_{i}','Grizzly Bears' if i==0 else 'Suntail Hawk',self.actor,'battlefield');self.add(f'target_{i}','Hill Giant' if i==0 else 'Centaur Courser',self.actor,'graveyard')
  self.cast_permanent()
  if mode!='sick':self.mature()
  allowed=mode not in ('sick','short_fee');fee=(3,1 if mode=='short_fee' else 2,0,0,0,0)
  def choices():
   for i in range(n):self.emit('choose_zone_card',player=self.actor,value=self.id(f'target_{i}'))
   if self.actor==0:
    for i in range(n):self.emit('choose_target',f'cost_{i}',player=0)
  self.pending(fee,allowed=allowed,choices=choices if allowed else None)
  if not allowed:return
  for i in range(n):self.move(f'cost_{i}','graveyard')
  self.prop('source','tapped',1);self.resolve()
  for i in range(n):self.returned(f'target_{i}',bind=False)

 def scarecrow_draw(self):
  self.cast_permanent();fee=ZERO if self.mode=='draw_short' else (1,0,0,0,0,0)
  allowed=self.mode!='draw_short'
  def choice():
   if self.actor==0:self.emit('choose_target','source',player=0)
  self.pending(fee,allowed=allowed,choices=choice if allowed else None,label='Sac & draw' if allowed else None)
  if not allowed:return
  self.move('source','graveyard');self.resolve();self.move('own_top','hand')

 def no_rest(self):
  mode=self.mode;self.add('old','Grizzly Bears',self.actor,'graveyard')
  if mode in ('died_this_turn','expired'):
   self.add('victim','Suntail Hawk',self.actor,'battlefield');self.add('shock','Shock',self.foe,'hand')
  if mode=='discarded':
   self.add('victim','Suntail Hawk',self.actor,'hand');self.add('discard','Ravenous Rats',self.foe,'hand')
  self.cast_permanent()
  if mode in ('died_this_turn','expired'):self.cast_spell('shock',target='victim');self.move('victim','graveyard')
  if mode=='discarded':
   self.next_main(self.foe);self.emit('discard_policy',value=1);self.cast('discard');self.resolve();self.move('discard','battlefield');self.emit('discard_policy',value=0);self.move('victim','graveyard')
  if mode=='expired':self.mature()
  self.pending();self.move('source','graveyard');self.resolve()
  if mode=='died_this_turn':self.move('victim','hand')

 def saffi(self):
  mode=self.mode;self.add('target','Suntail Hawk',self.foe if mode=='foreign_target' else self.actor,'battlefield')
  self.add('spell','Unsummon' if mode=='bounce' else 'Shock',self.foe,'hand');self.cast_permanent()
  if mode=='foreign_target':
   self.emit('can_target_creature','source',other='target',value=1);self.emit('probe_activation_target','source',other='target',index=-1,value=1);self.emit('assert_unused_choices',value=0);return
  self.pending(choices=lambda:self.emit('choose_target','target',player=self.actor));self.move('source','graveyard');self.resolve()
  if mode=='expired':self.end();self.emit('turn',player=self.actor)
  self.cast_spell('spell',target='target')
  if mode=='bounce':self.move('target','hand')
  elif mode=='expired':self.move('target','graveyard')
  else:self.match('target','tapped',0);self.match('target','power',1);self.match('target','toughness',1)

 def shrike(self):
  mode=self.mode
  if mode=='normal_flying':self.cast_permanent();self.flying();return
  self.grave_source()
  if mode=='aura':self.add('aura','Holy Strength',self.actor,'hand')
  fee=(0,1,0,0,0,0) if mode=='short_hybrid' else (1,2,0,0,0,0) if mode=='aura' else (0,0,0,0,0,2)
  self.grave_query('source',fee,mode!='short_hybrid')
  if mode=='short_hybrid':self.emit('activate_graveyard','source',value=0);self.mana(self.actor,fee);self.mana(self.actor,write=True);return
  self.emit('choose_dialog',player=self.actor,value=1)
  if self.actor==0:self.emit('choose_x',player=0,value=int(mode=='aura'))
  self.emit('activate_graveyard','source',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.mana(self.actor);self.zone_card('source')
  if mode=='aura':self.emit('choose_zone_card',player=self.actor,value=self.id('aura'))
  self.resolve()
  if mode=='aura':
   self.move('source','battlefield');self.move('aura','battlefield');self.match('source','power',5);self.match('source','toughness',6)
  else:self.move('source','exile')

 def bomber(self):
  mode=self.mode
  if mode=='normal_hit':self.cast_permanent();self.mature();provider='source'
  else:
   self.grave_source()
   if mode=='sorcery_denied':
    self.response_combat();self.grave_query('source',(3,1,0,0,1,0),False);self.emit('activate_graveyard','source',value=0);self.mana(self.actor,(3,1,0,0,1,0));self.mana(self.actor,write=True);self.finish_empty_combat();return
   self.grave_activate('source',(3,1,0,0,1,0));self.resolve();self.move('source','battlefield');self.bind('source',sick=0);provider='returned'
  if mode=='unearth_expiry':self.end();self.move('source','exile');return
  self.add('ground','Grizzly Bears',self.foe,'battlefield')
  self.emit('begin_attackers');self.emit('attack',provider,value=1);self.emit('finish_attackers');self.emit('begin_blockers');self.emit('block','ground',other=provider,value=0)
  self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.emit('end_combat');self.life[self.foe]-=2
  self.move('source','graveyard' if mode=='normal_hit' else 'exile');self.tokens('Goblin',2,color=16)

 def rumors(self):
  mode=self.mode;name=self.name
  self.add('target','Hill Giant' if mode=='wrong_watermark' else name,self.foe if mode=='opponent_grave' else self.actor,'graveyard')
  self.cast_permanent();fee=(2 if mode=='short_fee' else 3,1,0,0,0,0);allowed=mode=='return_league'
  self.pending(fee,allowed=allowed,choices=(lambda:(self.emit('choose_target','source',player=self.actor),self.emit('choose_zone_card',player=self.actor,value=self.id('target')))) if allowed else None)
  if allowed:self.move('source','exile');self.resolve();self.returned(bind=False)

 def sekki(self):
  mode=self.mode;self.add('shock','Shock',self.foe,'hand')
  if mode!='prevent_two':
   for i in range(2):self.add(f'bolt_{i}','Lightning Bolt',self.foe,'hand')
  if mode=='seven_denied':self.add('last','Geistflame',self.foe,'hand');self.add('kill','Murder',self.foe,'hand')
  self.cast_permanent();self.emit('assert_counter','source',prop='plus1',value=8)
  spells=['shock'] if mode=='prevent_two' else ['bolt_0','bolt_1','last'] if mode=='seven_denied' else ['shock','bolt_0','bolt_1']
  amount=0
  for ref in spells:
   self.cast_spell(ref,target='source');amount+=1 if ref=='last' else 2 if ref=='shock' else 3
   if amount<8:self.emit('assert_counter','source',prop='plus1',value=8-amount);self.prop('source','damage',0)
  self.tokens('Spirit',amount,color=0)
  if mode=='prevent_two':return
  if mode=='seven_denied':self.cast_spell('kill',target='source')
  self.move('source','graveyard')
  if mode=='lethal_creates_eight':return
  for i in range(amount):self.emit('bind_permanent_copy',f'spirit_{i}',player=self.actor,index=i,value=self.rows['Spirit']['csvid'])
  self.grave_query('source',ZERO,mode!='seven_denied')
  if mode=='seven_denied':self.emit('activate_graveyard','source',value=0);return
  self.emit('choose_dialog',player=self.actor,value=1)
  if self.actor==0:
   for i in range(8):self.emit('choose_target',f'spirit_{i}',player=0)
  self.emit('activate_graveyard','source',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.resolve()
  for i in range(8):self.move(f'spirit_{i}','exile');self.zones[self.actor]['exile'].remove(f'spirit_{i}');del self.cards[f'spirit_{i}']
  self.move('source','battlefield');self.match('source','power',8);self.match('source','toughness',8)

 def walker_mode(self,label,delta,choices=None):
  self.emit('can_activate','source',value=1);self.emit('choose_activation_mode','source',player=self.actor,prop=label,value=1)
  if choices:choices()
  self.emit('activate','source',value=1);self.emit('require_activation_mode',value=1);self.emit('assert_stack',value=1)
  self.loyal+=delta
  if self.loyal:self.emit('assert_counter','source',prop='loyalty',value=self.loyal)
  else:self.move('source','graveyard')
 def walker(self):
  cid,mode=self.cid,self.mode
  if cid==SORIN:
   if mode=='token_lifelink':self.add('fury','Vampiric Fury',self.actor,'hand')
   if mode=='emblem_team':self.add('ally','Grizzly Bears',self.actor,'battlefield');self.add('enemy','Grizzly Bears',self.foe,'battlefield')
   if mode.startswith('ultimate_'):
    for ref,name in [('victim_a','Hill Giant'),('victim_b','Grizzly Bears'),('victim_c','Darksteel Myr' if mode=='ultimate_indestructible' else 'Jace Beleren')]:self.add(ref,name,self.foe,'battlefield')
    self.add('ownership_probe','Devastation Tide',self.actor,'hand')
  elif cid==LILIANA:
   if mode in ('counter_one','destroy_marked'):self.add('victim','Hill Giant',self.foe,'battlefield')
   if mode=='ultimate_all':
    for ref,name in [('first','Hill Giant'),('second','Suntail Hawk'),('foil','Forest')]:self.add(ref,name,self.actor,'graveyard')
    self.add('enemy_grave','Grizzly Bears',self.foe,'graveyard')
  else:
   self.select_library([(f'draw_{i}',name) for i,name in enumerate(('Plains','Island','Mountain','Swamp','Forest','Plains','Island','Mountain'))])
   if mode in ('plus_land','plus_nonland'):self.add('discard','Forest' if mode=='plus_land' else 'Shock',self.actor,'hand')
   if mode.startswith('ultimate_'):
    for i,name in enumerate(('Forest','Island','Swamp')):self.add(f'discard_{i}',name,self.actor,'hand')
   if mode in ('minus_zero','minus_two'):
    self.add('first','Forest',self.actor,'graveyard');self.add('second','Island',self.actor,'graveyard');self.add('foil','Hill Giant',self.actor,'graveyard')
   if mode=='ultimate_targets':
    self.add('victim_a','Hill Giant',self.foe,'battlefield');self.add('victim_b','Howling Mine',self.foe,'battlefield');self.add('blocker','Wall of Wood',self.foe,'battlefield');self.add('forest','Forest',self.foe,'battlefield')
  self.cast_permanent();self.loyal=int(self.oracle[self.name]['loyalty']);self.emit('assert_counter','source',prop='loyalty',value=self.loyal)
  if cid==SORIN:
   if mode=='emblem_team':
    self.walker_mode('Emblem',-2);self.resolve();self.prop('ally','power',3);self.prop('ally','toughness',2);self.prop('enemy','power',2);self.attack('ally',3);return
   count=1 if mode=='token_lifelink' else 3
   for i in range(count):
    self.walker_mode('Generate a Vampire',1);self.resolve();self.tokens('Vampire',1,color=2)
    if i<count-1:self.mature()
   if mode=='token_lifelink':
    self.mature();self.emit('bind_permanent','vampire',player=self.actor,index=-1,value=self.rows['Vampire']['csvid']);self.cast_spell('fury')
    self.emit('assert_matching_permanents',player=self.actor,index=self.rows['Vampire']['csvid'],prop='power',value=3)
    self.attack('vampire',3);self.life[self.actor]+=3;return
   self.mature()
   def targets():
    for ref in ('victim_a','victim_b','victim_c'):self.emit('choose_target',ref,player=self.actor)
   self.walker_mode('Kill permanents',-6,targets);self.resolve()
   for ref in ('victim_a','victim_b','victim_c'):
    if ref=='victim_c' and mode=='ultimate_indestructible':self.prop(ref,'in_play',1);continue
    self.control_owner(ref,self.actor)
   # Exact per-controller public receipts precede a real nontargeted ownership probe.
   self.receipts();self.cast_spell('ownership_probe')
   for ref in ('victim_a','victim_b','victim_c'):self.move(ref,'hand');self.control_owner(ref,self.foe)
   for i in range(3):
    ref=f'vampire_{i}';self.zones[self.actor]['battlefield'].remove(ref);del self.cards[ref]
   return
  if cid==LILIANA:
   if mode in ('counter_one','destroy_marked'):
    self.walker_mode('Put a -1/-1 counter',2,lambda:self.emit('choose_target','victim',player=self.actor));self.resolve();self.emit('assert_counter','victim',prop='minus1',value=1)
    self.prop('victim','power',2);self.prop('victim','toughness',2)
    if mode=='destroy_marked':
     self.mature();self.walker_mode('Destroy creature with -1/-1 counter',-3,lambda:self.emit('choose_target','victim',player=self.actor));self.resolve();self.move('victim','graveyard')
    return
   for i in range(3 if mode=='ultimate_all' else 1):
    self.walker_mode('Put a -1/-1 counter',2);self.resolve()
    if mode=='ultimate_all':self.mature()
   if mode=='counter_zero':return
   self.walker_mode('Reanimate all',-10);self.resolve();self.returned('first',bind=False);self.returned('second',bind=False);return
  if mode.startswith('plus_'):
   self.walker_mode('Discard and Draw',2)
   if mode!='plus_empty':self.emit('choose_zone_card',player=self.actor,value=self.id('discard'))
   self.resolve()
   if mode!='plus_empty':self.move('discard','graveyard')
   for i in range(2 if mode=='plus_land' else 1):self.move(f'draw_{i}','hand')
   return
  if mode.startswith('minus_'):
   def select():
    if mode=='minus_zero':self.emit('choose_zone',player=self.actor,value=-1)
    else:
     self.emit('choose_zone_card',player=self.actor,value=self.id('first'));self.emit('choose_zone_card',player=self.actor,value=self.id('second'))
   self.walker_mode('Reanimate lands',-3,select);self.resolve()
   if mode=='minus_two':self.returned('first',bind=False);self.returned('second',bind=False)
   return
  for i in range(3):
   self.walker_mode('Discard and Draw',2);self.emit('choose_zone_card',player=self.actor,value=self.id(f'discard_{i}'));self.resolve();self.move(f'discard_{i}','graveyard')
   for j in range(2):self.move(f'draw_{2*i+j}','hand')
   self.mature()
  def targets():
   if mode=='ultimate_targets':self.emit('choose_target','victim_a',player=self.actor);self.emit('choose_target','victim_b',player=self.actor)
   self.emit('choose_done_target',player=self.actor)
  self.walker_mode('Destroy and make cats',-11,targets);self.resolve()
  if mode=='ultimate_targets':self.move('victim_a','graveyard');self.move('victim_b','graveyard')
  self.tokens('Cat',6,power=2,toughness=2,color=8)
  self.emit('assert_matching_permanents',player=self.actor,index=self.rows['Cat']['csvid'],prop='subtype_Warrior',value=1)
  if mode=='ultimate_targets':
   self.mature();self.emit('bind_permanent_copy','cat',player=self.actor,index=0,value=self.rows['Cat']['csvid'])
   self.emit('begin_attackers');self.emit('attack','cat',value=1);self.emit('finish_attackers');self.emit('begin_blockers');self.emit('block','blocker',other='cat',value=0)
   self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.emit('end_combat');self.life[self.foe]-=2

 def play(self):
  if self.cid in ORIGINAL:return super().play()
  self.emit('turn',player=self.actor);self.emit('present_ai_dialogs',value=1)
  for p in (0,1):self.mana(p,write=True)
  if self.cid in (CHAMPION,CHRONO,PHOENIX,NECROSAVANT,NIM,TEMPLE,MASTERPIECE,GHOULSTEED,WANDERER):self.automatic_grave_return()
  elif self.cid==STRAY:self.stray()
  elif self.cid==SHRIKE:self.shrike()
  elif self.cid==NOREST:self.no_rest()
  elif self.cid==SAFFI:self.saffi()
  elif self.cid==BOMBER:self.bomber()
  elif self.cid==RUMORS:self.rumors()
  elif self.cid==SEKKI:self.sekki()
  elif self.cid==SCARECRONE and self.mode.startswith('draw'):self.scarecrow_draw()
  elif self.cid in (SORIN,LILIANA,WINDGRACE):self.walker()
  else:self.typed_return()
  self.receipts();self.emit('present_ai_dialogs',value=0)

_pilot_shaped_steps=shaped_steps
def shaped_steps(raw):
 for row,step in zip(raw,_pilot_shaped_steps(raw)):
  op,ref,other,prop,player,value,zone,index,color=row
  if op=='discard_policy':step=dict(op=op,value=value)
  elif op=='advance_scheduled_turn':step=dict(op=op,value=value)
  elif op=='probe_activation_target':step=dict(op=op,ref=ref,other=other,index=index,value=value)
  elif op=='choose_done_target':step=dict(op=op,player=player)
  elif op=='choose_mana_source':step=dict(op=op,ref=ref)
  elif op=='choose_target_card':step=dict(op=op,player=player,index=index,value=value)
  yield step
