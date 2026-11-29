"""Whole-Oracle combat damage, public resource and passive-rider calibration."""
from functools import lru_cache
from pathlib import Path
import json
from death_counter_trigger_recipes import exact
from recipes import cost_from_oracle
from upkeep_followup_movement_and_control_recipes import Scene as Board,ZONE,shaped_steps as base_steps
FAMILY='combat_damage_resource_riders';LABEL='CombatDamageResourceRidersRecipe';SEED=9007
PURPOSE,DRAGON,MANTLE,VOROSH,NEEDLE,BLACKGUARD,COMPANION,BLADEMASTER=967,6512,10519,8878,9830,9402,16950,12229
ZERO=(0,)*6
MODES={
 PURPOSE:('player_hit','creature_hit','opposing_hit','noncombat','removed','multiple_hits'),
 DRAGON:('wheel','empty_hands','unequal_hands','blocked','flying_ground','other_attacker'),
 MANTLE:('own_host','foreign_host','blocked','removed','noncombat','repeat'),
 VOROSH:('paid','declined','unaffordable','wrong_color','blocked','repeat','noncombat'),
 NEEDLE:('one_card','short_hand','wither_contact','blocked_survive','noncombat','other_attacker'),
 BLACKGUARD:('rogue_entry','self_no_counter','nonrogue_entry','countered_nonrogue','opposing_rogue','flying_ground','noncombat'),
 COMPANION:('own_land','foe_land','own_creature','foe_creature','untapped_legal','blocked','noncombat'),
 BLADEMASTER:('unblocked','blocked','first_strike_kills','pump_cleanup','other_attacker','noncombat','repeat'),
}
PROFILE=Path(__file__).with_name('data')/f'{FAMILY}_wave9_profiles.json'
GAPS={
 DRAGON:['Library exhaustion/game-loss is not part of this initial combat pilot; each actual seven-card draw has at least eight distinct seeded cards.'],
 VOROSH:['A real human payment Cancel witnesses legal optional decline; no AI payment strategy is asserted. Other modes mirror both controllers.'],
 BLACKGUARD:['The unique-name discard fixture removes any dependence on an unoffered AI choice. Counters are acquired only through actual paid Rogue entry or Hunger of the Howlpack with no preceding creature death.'],
 COMPANION:['The noncombat no-offer probe uses a legal optional target intent and explicit unused1 receipt, independently asserting the target stays tapped. It is never a strict unconsumed-plan known.'],
}
@lru_cache(maxsize=1)
def pins():return json.loads(PROFILE.read_bytes())
def mode_seats(cid):
 for mode in MODES[cid]:
  for p in ((0,) if cid==VOROSH and mode=='declined' else (0,1)):yield mode,p
def variants(s):return [f'{m}_{p}' for m,p in mode_seats(s['csvid'])]
def shape(record,cid):
 pin=pins()['sources'].get(record.get('name'))
 if cid not in MODES or not pin or pin['registry']['csvid']!=cid or not exact(record,pin['oracle']) or record.get('layout')!='normal':raise ValueError('whole pinned normal combat resource source required')
 return dict(csvid=cid,cost=cost_from_oracle(record))
def spec(d,record):
 pin=pins()['sources'].get(record.get('name'))
 if not pin:raise ValueError('missing whole combat resource source')
 s=shape(record,pin['registry']['csvid']);v=d.get('variants')
 if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or d.get('oracle_text')!=record['oracle_text'] or not exact(d.get('params'),s):raise ValueError('exact whole combat resource declaration required')
 if type(v)is not list or not v or len(v)!=len(set(v)) or any(type(x)is not str for x in v) or set(v)-set(variants(s)):raise ValueError('distinct explicit combat resource variants required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for n,p in pins()[group].items():
   if not exact(oracle.get(n),p['oracle']) or not exact(rows.get(n),p['registry']):raise ValueError('changed combat resource identity: '+n)
class Scene(Board):
 def require(self,ref,prop,value):self.emit('require_card',ref,prop=prop,value=value)
 def counters(self,ref,n):self.prop(ref,'plus1_counters',n)
 def stat(self,ref,power,toughness,*,damage=None):
  self.require(ref,'in_play',1);self.prop(ref,'power',power);self.prop(ref,'toughness',toughness)
  if damage is not None:self.prop(ref,'damage',damage)
 def next_main(self,p):
  assert p==1-self.current,('real next turn',self.current,p)
  self.emit('advance_turn');self.current=p;self.emit('untap_step',player=p);self.emit('turn',player=p)
 def age(self):
  for _ in range(2):
   self.next_main(1-self.current)
   if self.current==self.actor:return
 def discard_same(self,seat,count):
  refs=[r for r in self.zones[seat]['hand'] if self.cards[r][0]=='Forest']
  for ref in refs[:count]:self.move(ref,'graveyard')
 def hand_forests(self,seat,count):
  for i in range(count):self.add('hand'+str(seat)+'_'+str(i),'Forest',seat,'hand')
 def grow(self,ref,*,counter=False):
  self.add('growth','Hunger of the Howlpack' if counter else 'Giant Growth',self.cards[ref][1],'hand')
  self.cast_spell('growth',target=ref)
  if counter:self.counters(ref,1)
 def remove_provider(self):
  self.add('remove','Disenchant',self.foe,'hand');self.cast_spell('remove',target='source');self.move('source','graveyard')
 def tap_target(self,ref):
  self.add('tapper','Icy Manipulator',self.actor,'hand');self.cast_permanent('tapper')
  self.mana(self.actor,(1,0,0,0,0,0),write=True);self.emit('refresh');self.emit('require_can_activate','tapper',value=1)
  self.emit('choose_target',ref,player=self.actor);self.emit('activate','tapper',value=1);self.emit('assert_unused_choices',value=0);self.mana(self.actor)
  self.resolve();self.prop(ref,'tapped',1)
 def combat(self,attackers,*,who=None,blocker=None,block_allowed=True,before_damage=None,unused=0):
  who=self.actor if who is None else who
  assert self.current==who,('combat on actual active turn',self.current,who)
  self.emit('turn',player=who);self.emit('begin_attackers')
  for ref in attackers:self.emit('attack',ref,value=1)
  self.emit('finish_attackers');self.emit('begin_blockers')
  if blocker:self.emit('block',blocker,other=attackers[0],value=int(block_allowed))
  self.emit('advance_combat')
  if before_damage:before_damage()
  self.emit('combat_damage');self.emit('resolve');self.emit('assert_unused_choices',value=unused);self.emit('assert_stack',value=0);self.emit('refresh')
  # Caller checks actual fee pools before clearing only known leftover fixture pools.
 def end(self):self.emit('end_combat')
 def noncombat(self,ref,*,amount,after_cast=None,unused=0):
  caster=self.cards[ref][1];self.add('fire',"Soul's Fire",caster,'hand')
  self.mana(caster,(2,0,0,0,1,0),write=True);self.emit('refresh')
  self.emit('choose_target',ref,player=caster);self.emit('choose_player',player=caster,value=1-caster)
  self.emit('cast','fire',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.prop('fire','in_hand',0);self.mana(caster)
  if after_cast:after_cast()
  self.emit('resolve');self.emit('assert_unused_choices',value=unused);self.emit('assert_stack',value=0);self.emit('refresh')
  self.move('fire','graveyard');self.life[1-caster]-=amount
 def play(self):
  self.current=self.actor
  self.emit('turn',player=self.actor)
  for p in (0,1):self.mana(p,write=True)
  self.emit('discard_policy',value=1)
  if self.cid==PURPOSE:self.purpose()
  elif self.cid==DRAGON:self.dragon()
  elif self.cid==MANTLE:self.mantle()
  elif self.cid==VOROSH:self.vorosh()
  elif self.cid==NEEDLE:self.needle()
  elif self.cid==BLACKGUARD:self.blackguard()
  elif self.cid==COMPANION:self.companion()
  elif self.cid==BLADEMASTER:self.blademaster()
  self.receipts();self.emit('discard_policy',value=0)
 def purpose(self):
  mode=self.mode;seat=self.foe if mode=='opposing_hit' else self.actor
  self.add('attacker','Hill Giant',seat,'battlefield')
  if mode=='creature_hit':self.add('blocker','Yoked Ox',self.foe,'battlefield')
  if mode=='multiple_hits':self.add('second','Grizzly Bears',self.actor,'battlefield')
  self.cast_permanent()
  if mode=='removed':self.remove_provider()
  if mode=='noncombat':self.noncombat('attacker',amount=3);return
  if mode=='opposing_hit':self.next_main(self.foe)
  self.combat(['attacker','second'] if mode=='multiple_hits' else ['attacker'],who=seat,blocker='blocker' if mode=='creature_hit' else None)
  amount=5 if mode=='multiple_hits' else 3
  if mode=='creature_hit':self.prop('blocker','damage',3)
  else:self.life[1-seat]-=amount
  if mode not in ('opposing_hit','removed'):self.life[self.actor]+=amount
  self.end()
 def replace_library(self,p,names):
  for ref in list(self.zones[p]['library']):
   self.setup=[r for r in self.setup if r[0]!=ref];del self.cards[ref]
  self.zones[p]['library']=[]
  for i,name in enumerate(names):self.add('deck'+str(p)+'_'+str(i),name,p,'library')
 def dragon(self):
  mode=self.mode;deck=['Forest','Island','Swamp','Mountain','Plains','Grizzly Bears','Hill Giant','Spellbook']
  for p in (0,1):self.replace_library(p,deck)
  own=0 if mode=='empty_hands' else 1 if mode=='unequal_hands' else 2
  foe=0 if mode=='empty_hands' else 3 if mode=='unequal_hands' else 2
  self.hand_forests(self.actor,own);self.hand_forests(self.foe,foe)
  if mode in ('blocked','flying_ground'):self.add('blocker','Giant Spider' if mode=='blocked' else 'Grizzly Bears',self.foe,'battlefield')
  if mode=='other_attacker':self.add('other','Hill Giant',self.foe,'battlefield')
  self.cast_permanent();self.stat('source',5,5);self.age()
  if mode=='other_attacker':
   self.next_main(self.foe);self.combat(['other'],who=self.foe);self.life[self.actor]-=3;self.end();return
  blocked=mode=='blocked';self.combat(['source'],blocker='blocker' if mode in ('blocked','flying_ground') else None,block_allowed=blocked)
  if blocked:self.move('blocker','graveyard');self.prop('source','damage',2)
  else:
   self.life[self.foe]-=5
   for p in (0,1):
    for ref in list(self.zones[p]['hand']):self.move(ref,'graveyard')
    for ref in list(self.zones[p]['library'])[:7]:self.move(ref,'hand')
  self.end()
 def mantle(self):
  mode=self.mode;controller=self.foe if mode=='foreign_host' else self.actor
  self.add('host','Hill Giant',controller,'battlefield')
  if mode=='blocked':self.add('blocker','Giant Spider',self.foe,'battlefield')
  self.cast_permanent(target='host');self.stat('host',6,6)
  if mode=='removed':self.remove_provider();self.stat('host',3,3)
  if mode=='noncombat':self.noncombat('host',amount=6);return
  if controller==self.foe:self.next_main(self.foe)
  amount=3 if mode=='removed' else 6
  self.combat(['host'],who=controller,blocker='blocker' if mode=='blocked' else None)
  if mode=='blocked':self.move('blocker','graveyard');self.prop('host','damage',2)
  else:
   self.life[1-controller]-=amount
   if mode!='removed':self.life[controller]*=2
  self.end()
  if mode=='repeat':
   self.age();self.combat(['host']);self.life[self.foe]-=6;self.life[self.actor]*=2;self.end()
 def vorosh(self):
  mode=self.mode
  if mode=='declined':
   self.add('waste1','Wastes',self.actor,'battlefield');self.add('waste2','Wastes',self.actor,'battlefield');self.add('green','Forest',self.actor,'battlefield')
  if mode=='blocked':self.add('blocker','Giant Spider',self.foe,'battlefield')
  self.cast_permanent();self.stat('source',6,6);self.counters('source',0);self.age()
  positive=mode in ('paid','repeat')
  pool=(2,0,0,1,0,0) if positive or mode in ('blocked','noncombat') else (2,0,0,0,1,0) if mode=='wrong_color' else ZERO
  def funding():
   self.mana(self.actor,pool,write=True);self.emit('refresh')
   if mode=='declined':self.emit('choose_cancel_mana',player=self.actor)
  if mode=='noncombat':
   self.noncombat('source',amount=6,after_cast=funding);self.mana(self.actor,pool);self.mana(self.actor,write=True);self.counters('source',0);return
  self.combat(['source'],blocker='blocker' if mode=='blocked' else None,before_damage=funding)
  if mode=='blocked':self.move('blocker','graveyard');self.prop('source','damage',2)
  else:self.life[self.foe]-=6
  self.mana(self.actor,ZERO if positive else pool);self.mana(self.actor,write=True)
  self.counters('source',6 if positive else 0);self.stat('source',12 if positive else 6,12 if positive else 6);self.end()
  if mode=='repeat':
   self.age();self.mana(self.actor,(2,0,0,1,0,0),write=True);self.emit('refresh');self.combat(['source']);self.mana(self.actor)
   self.life[self.foe]-=12;self.counters('source',12);self.stat('source',18,18);self.end()
 def needle(self):
  mode=self.mode;self.hand_forests(self.foe,3 if mode=='short_hand' else 2)
  if mode in ('wither_contact','blocked_survive'):self.add('blocker','Giant Spider',self.foe,'battlefield')
  if mode=='other_attacker':self.add('other','Hill Giant',self.actor,'battlefield')
  self.cast_permanent();self.stat('source',1,1);self.age()
  if mode in ('short_hand','blocked_survive'):self.grow('source');self.stat('source',4,4)
  if mode=='noncombat':self.noncombat('source',amount=1);return
  other=mode=='other_attacker';blocked=mode in ('wither_contact','blocked_survive');amount=3 if other else 4 if mode=='short_hand' else 1
  self.combat(['other' if other else 'source'],blocker='blocker' if blocked else None)
  if mode=='wither_contact':
   self.move('source','graveyard');self.prop('blocker','minus1_counters',1);self.stat('blocker',1,3,damage=0)
  elif mode=='blocked_survive':self.move('blocker','graveyard');self.prop('source','damage',2)
  else:
   self.life[self.foe]-=amount
   if not other:self.discard_same(self.foe,min(amount,len(self.zones[self.foe]['hand'])))
  self.end()
 def blackguard(self):
  mode=self.mode;self.hand_forests(self.foe,2);self.hand_forests(self.actor,2 if mode=='opposing_rogue' else 0)
  if mode in ('nonrogue_entry','countered_nonrogue'):self.add('entrant','Hill Giant',self.actor,'hand')
  elif mode not in ('self_no_counter','flying_ground'):self.add('entrant','Prickly Boggart',self.foe if mode=='opposing_rogue' else self.actor,'hand')
  if mode=='flying_ground':self.add('blocker','Grizzly Bears',self.foe,'battlefield')
  self.cast_permanent();self.counters('source',0);self.stat('source',1,1)
  if 'entrant' in self.cards:
   if mode=='opposing_rogue':self.next_main(self.foe)
   self.cast_permanent('entrant');entry_counter=int(mode not in ('nonrogue_entry','countered_nonrogue','opposing_rogue'))
   self.counters('entrant',entry_counter)
   if mode in ('countered_nonrogue','opposing_rogue'):self.grow('entrant',counter=True)
   n=3 if mode in ('nonrogue_entry','countered_nonrogue') else 1
   final=n+(1 if mode in ('countered_nonrogue','opposing_rogue') else entry_counter);self.stat('entrant',final,final)
  self.age()
  ref='source' if mode in ('self_no_counter','flying_ground') else 'entrant'
  if mode=='noncombat':self.noncombat(ref,amount=2);return
  who=self.foe if mode=='opposing_rogue' else self.actor
  if who==self.foe:self.next_main(self.foe)
  amount=1 if ref=='source' else 4 if mode=='countered_nonrogue' else 3 if mode=='nonrogue_entry' else 2
  self.combat([ref],who=who,blocker='blocker' if mode=='flying_ground' else None,block_allowed=False)
  self.life[1-who]-=amount
  if mode in ('rogue_entry','countered_nonrogue'):self.discard_same(self.foe,1)
  self.end()
 def companion(self):
  mode=self.mode;name='Hill Giant' if mode in ('own_creature','foe_creature') else 'Forest'
  seat=self.foe if mode in ('foe_land','foe_creature') else self.actor
  self.add('target',name,seat,'battlefield')
  if mode=='blocked':self.add('blocker','Giant Spider',self.foe,'battlefield')
  self.cast_permanent();self.stat('source',3,1);self.age()
  if mode!='untapped_legal':self.tap_target('target')
  if mode=='noncombat':
   self.noncombat('source',amount=3,after_cast=lambda:self.emit('choose_optional_target','target',player=self.actor),unused=1)
   self.prop('target','tapped',1);return
  blocked=mode=='blocked'
  def choose():
   if not blocked:self.emit('choose_target','target',player=self.actor)
  self.combat(['source'],blocker='blocker' if blocked else None,before_damage=choose)
  if blocked:self.move('source','graveyard');self.prop('blocker','damage',3)
  else:self.life[self.foe]-=3
  self.prop('target','tapped',int(blocked));self.end()
 def blademaster(self):
  mode=self.mode
  if mode in ('blocked','first_strike_kills'):self.add('blocker','Yoked Ox' if mode=='blocked' else 'Suntail Hawk',self.foe,'battlefield')
  if mode=='other_attacker':self.add('other','Hill Giant',self.actor,'battlefield')
  self.cast_permanent();self.stat('source',1,1);self.counters('source',0);self.age()
  if mode=='pump_cleanup':self.grow('source');self.stat('source',4,4)
  if mode=='noncombat':self.noncombat('source',amount=1);self.counters('source',0);return
  blocked=mode in ('blocked','first_strike_kills');other=mode=='other_attacker'
  self.combat(['other' if other else 'source'],blocker='blocker' if blocked else None)
  if mode=='blocked':self.prop('blocker','damage',2);self.prop('source','damage',0)
  elif mode=='first_strike_kills':self.move('blocker','graveyard');self.prop('source','damage',0)
  else:self.life[self.foe]-=3 if other or mode!='pump_cleanup' else 9
  counters=0 if blocked or other else 2
  self.counters('source',counters);self.stat('source',6 if mode=='pump_cleanup' else 1+counters,6 if mode=='pump_cleanup' else 1+counters);self.end()
  if mode=='pump_cleanup':self.emit('cleanup');self.resolve();self.stat('source',3,3);self.counters('source',2)
  if mode=='repeat':
   self.age();self.combat(['source']);self.life[self.foe]-=7;self.counters('source',4);self.stat('source',5,5);self.end()
def shaped_steps(raw):
 for row,step in zip(raw,base_steps(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op in ('discard_policy',):step=dict(op=op,value=v)
  elif op in ('choose_cancel_mana',):step=dict(op=op,player=p)
  elif op in ('require_card','require_can_activate'):step['value']=v
  yield step
def expand(name,csvid,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows)
 if s['csvid']!=csvid:raise ValueError('combat resource source CSVID changed')
 names={r['csvid']:n for n,r in rows.items() if r['kind'] in ('card','token')};out=[]
 for variant in selected:
  mode,p=variant.rsplit('_',1);scene=Scene(rows[name],int(p),mode,rows,oracle);scene.play();setup=[]
  for ref,p,z,cid,state in scene.setup:
   v=dict(ref=ref,player=p,zone=tuple(ZONE)[z],name=names[cid])
   if state:v['state']=[{1:'tapped',32:'token'}[state]]
   setup.append(v)
  out.append(dict(name=f'{LABEL}_{csvid}_{variant}',card=name,fixture='empty_main',seed=SEED,setup=setup,steps=list(shaped_steps(scene.steps)),_recipe=dict(family=FAMILY,version=2,variant=variant,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS.get(csvid,[]))))
 return out

"""Additive full-cohort extension; the calibrated pilot prefix remains byte exact."""
ORIGINAL=frozenset(MODES)
MODES.update({
1065:('own_hit','opposing_hit','multiple','blocked','noncombat'),3743:('own_host','foreign_host','blocked','noncombat'),
4970:('paid','declined','unaffordable','blocked','flying_ground'),4975:('paid','declined','unaffordable','blocked','flying_ground'),5094:('paid','declined','unaffordable','blocked','flying_ground'),5159:('paid','declined','unaffordable','blocked','flying_ground'),
5704:('paid','declined','blocked','noncombat'),6368:('self_sacrifice','other_sacrifice','creature_contact','cannot_block','noncombat'),6398:('reveal_two','reveal_one','zero','blocked','flying_ground'),6550:('attack_contact','block_contact','noncombat','flying_ground'),6785:('unblocked','blocked_draw','other_attacker','noncombat'),7274:('attack_contact','block_contact','noncombat'),7316:('own_hit','multiple','blocked','opposing_hit','noncombat'),7338:('attack_contact','block_contact','noncombat'),7548:('retain_spend','multiple','blocked','noncombat'),7909:('own_host','foreign_host','declined','wrong_grave','wrong_type','noncombat'),7926:('own_host','foreign_host','flying_ground','blocked','noncombat','removed'),8029:('team','trample','fully_blocked','noncombat'),8047:('two_lands','foe_only','land_creature','blocked','noncombat'),8809:('haste_contact','first_strike_kill','flying_ground','noncombat'),8817:('paid','unaffordable','blocked','noncombat','flying_ground'),9541:('chosen_exile','empty_hand','cannot_be_blocked','noncombat'),10641:('counter_and_activate','declined','no_counter','noncombat','opposing_contact'),10833:('own_swamp','foe_swamp','no_swamp','declined','noncombat'),11603:('sacrifice','declined','blocked','noncombat'),11733:('nonzero_mana_value','zero_mana_value','empty_hand','blocked','noncombat','flying_ground'),11881:('sweep','empty_board','flying_ground','blocked','noncombat'),11916:('own_attacker','opposing_attacker','wrong_player','noncombat'),12093:('two_cards','three_cards','blocked','noncombat','repeat','flying_ground'),13131:('countered','no_counter','opposing_countered','declined','noncombat'),13232:('retaliation','spirit_flying','vigilance_protection','protection_damage','noncombat'),13886:('sacrifice','declined','blocked','noncombat','own_only_legality'),13934:('sacrifice','declined','blocked','noncombat','own_only_legality'),14344:('warrior','nonwarrior','opposing_warrior','declined','noncombat'),14624:('sweep','empty_board','flying_ground','blocked','noncombat'),15141:('two_creatures','foe_only','deathtouch','noncombat'),15312:('team_first_strike','self_only','blocked','other_attacker','noncombat','flying_ground'),16363:('energy','flying_ground','blocked','trample','noncombat','repeat'),16626:('chosen_opponent','chosen_self','other_creature','opposing_creature','noncombat'),16975:('low_hand','high_hand','tribal_first_strike','self_first_strike','opposing_minotaur','noncombat'),17336:('sacrifice','cat_dragon','trample','token_flying','noncombat'),18548:('discard','empty_draw','blocked','noncombat','flying_ground'),
})
_old_mode_seats=mode_seats
HUMAN_DECLINES={5704,7909,10641,10833,11603,13131,13886,13934}
def mode_seats(cid):
 if cid in ORIGINAL:yield from _old_mode_seats(cid);return
 for mode in MODES[cid]:
  for p in ((0,) if (mode=='declined' and cid in HUMAN_DECLINES or cid==6368 and mode=='other_sacrifice' or cid==11603 and mode=='sacrifice') else (0,1)):yield mode,p
_original_cost=cost_from_oracle
def cost_from_oracle(record):
 if record['name']=='Ghastlord of Fugue':return [0,5,0,0,0,0]
 return _original_cost(record)
GAPS.update({
6398:['Identical Forest reveal cards avoid an unoffered AI strategy assumption. X uses the native variable payment.'],
7548:['Generated green mana is observed across combat/main and spent on real creatures. Automatic EOT pool expiry is outside the cleanup helper model.'],
8047:['Sand is registered token CSVID18812; source Oracle specifies 1/1 colorless. No separate Sand Oracle record or named subtype_Sand observer exists.'],
7909:['Optional graveyard Cancel decline is human-only.'],5704:['Optional trigger decline is human-only.'],10641:['Optional quest decline is human-only; real combat acquires all counters.'],10833:['Optional discard decline is human-only.'],11603:['Optional outer decline is human-only; sacrifice uses the actual inner dialog.'],13131:['Optional draw decline is human-only; actual paid Hunger acquires counters with no prior creature death.'],13886:['Optional Aura sacrifice decline is human-only.'],13934:['Optional Aura sacrifice decline is human-only.'],17336:['One eligible creature forces sacrifice; tokens have native identity/color/P/T and actual Flying combat receipts.'],
})
_PilotScene=Scene
class Scene(_PilotScene):
 def play(self):
  if self.cid in ORIGINAL:return super().play()
  self.current=self.actor;self.emit('turn',player=self.actor)
  for p in (0,1):self.mana(p,write=True)
  self.emit('discard_policy',value=1)
  handlers={1065:self.larceny,3743:self.urge,4970:self.invasion,4975:self.invasion,5094:self.invasion,5159:self.invasion,5704:self.spark,6368:self.drinker,6398:self.hollow,6550:self.freeze,6785:self.strider,7274:self.freeze,7316:self.will,7338:self.freeze,7548:self.sakiko,7909:self.thirst,7926:self.pollen,8029:self.borb,8047:self.dune,8809:self.mirri,8817:self.oros,9541:self.ghastlord,10641:self.quest,10833:self.nulls,11603:self.scamp,11733:self.scythe,11881:self.sweep,11916:self.curse,12093:self.sturmgeist,13131:self.bred,13232:self.teysa,13886:self.sac_aura,13934:self.sac_aura,14344:self.raiders,14624:self.sweep,15141:self.marauder,15312:self.drana,16363:self.voyager,16626:self.saskia,16975:self.neheb,17336:self.wasitora,18548:self.urgoros}
  handlers[self.cid]();self.receipts();self.emit('discard_policy',value=0)
 def draw(self,p,ref=None):self.move(ref or self.zones[p]['library'][0],'hand')
 def optional(self,ref='source'):
  if self.actor==0:self.emit('choose_trigger',ref,player=0)
 def target_zone(self,ref,chooser=None):self.emit('choose_zone_card',player=self.actor if chooser is None else chooser,value=self.id(ref))
 def token(self,name,count,*,seat=None,power=1,toughness=1,color=8):
  seat=self.actor if seat is None else seat;cid=self.rows[name]['csvid']
  self.emit('assert_zone_multiplicity',player=seat,zone='battlefield',index=cid,value=count)
  if count:
   for prop,v in [('token',1),('power',power),('toughness',toughness),('color',color)]:self.emit('assert_matching_permanents',player=seat,index=cid,prop=prop,value=v)
   for i in range(count):
    ref=f'token_{cid}_{i}';assert ref not in self.cards;self.cards[ref]=(name,seat,'battlefield');self.zones[seat]['battlefield'].append(ref)
 def bind_token(self,name,ref='created'):
  self.emit('bind_permanent_copy',ref,player=self.actor,index=0,value=self.rows[name]['csvid']);return ref
 def creature_fire(self,ref,target,amount):
  caster=self.cards[ref][1];self.add('fire',"Soul's Fire",caster,'hand')
  self.cast('fire',target=ref,setup_choice=lambda:self.emit('choose_target',target,player=caster));self.resolve();self.move('fire','graveyard');self.prop(target,'damage',amount)
 def hit(self,ref='source',amount=None,*,blocker=None,legal=True,choices=None,who=None):
  who=self.actor if who is None else who
  self.combat([ref],who=who,blocker=blocker,block_allowed=legal,before_damage=choices)
  if amount is not None:self.life[1-who]-=amount
 def aura(self,host='host'):self.cast_permanent(target=host)
 def actual_pool_cast(self,ref,remaining=ZERO,*,generic_green=False):
  p=self.cards[ref][1]
  if generic_green and p==0:self.emit('choose_mana',player=p,color=3)
  self.emit('cast',ref,value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.prop(ref,'in_hand',0);self.mana(p,remaining)
  self.resolve();self.move(ref,'battlefield' if 'Creature' in self.oracle[self.cards[ref][0]]['type_line'] else 'graveyard')
 def larceny(self):
  mode=self.mode;other=mode=='opposing_hit';seat=self.foe if other else self.actor
  self.add('host','Hill Giant',seat,'battlefield');self.hand_forests(1-seat,3)
  if mode=='multiple':self.add('other','Grizzly Bears',self.actor,'battlefield')
  if mode=='blocked':self.add('blocker','Yoked Ox',self.foe,'battlefield')
  self.cast_permanent();self.age()
  if mode=='noncombat':self.noncombat('host',amount=3);return
  if other:self.next_main(self.foe)
  self.combat(['host','other'] if mode=='multiple' else ['host'],who=seat,blocker='blocker' if mode=='blocked' else None)
  if mode=='blocked':self.prop('blocker','damage',3)
  else:self.life[1-seat]-=5 if mode=='multiple' else 3
  if not other and mode!='blocked':self.discard_same(self.foe,2 if mode=='multiple' else 1)
  self.end()
 def urge(self):
  seat=self.foe if self.mode=='foreign_host' else self.actor
  self.add('host','Hill Giant',seat,'battlefield');self.add('land','Forest',1-seat,'battlefield')
  if self.mode=='blocked':self.add('blocker','Yoked Ox',self.foe,'battlefield')
  self.aura();self.stat('host',3,3);self.age()
  if self.mode=='noncombat':self.noncombat('host',amount=3);return
  if seat==self.foe:self.next_main(self.foe)
  def choose():
   if self.mode!='blocked' and 1-seat==0:self.emit('choose_target','land',player=0)
  self.hit('host',None if self.mode=='blocked' else 3,who=seat,blocker='blocker' if self.mode=='blocked' else None,choices=choose)
  if self.mode=='blocked':self.prop('blocker','damage',3)
  else:self.move('land','graveyard')
  self.end()
 def invasion(self):
  cid,mode=self.cid,self.mode;color={4970:1,4975:4,5094:3,5159:5}[cid];fee=[2,0,0,0,0,0];fee[color]=1;fee=tuple(fee)
  if cid in (4970,4975):
   for ref,name in [('green','Grizzly Bears'),('green2','Giant Growth'),('dual','Watchwolf'),('foil','Hill Giant'),('land','Forest')]:self.add(ref,name,self.foe,'hand')
  else:
   self.add('own_green','Grizzly Bears',self.actor,'battlefield');self.add('foe_green','Grizzly Bears',self.foe,'battlefield');self.add('colorless','Forest',self.foe,'battlefield')
  if mode=='blocked':self.add('blocker','Giant Spider',self.foe,'battlefield')
  if mode=='flying_ground':self.add('blocker','Yoked Ox',self.foe,'battlefield')
  self.cast_permanent();self.stat('source',6,6);self.age()
  def choose():
   if mode in ('paid','declined','flying_ground'):
    self.mana(self.actor,fee,write=True);self.emit('choose_dialog',player=self.actor,value=int(mode=='declined'))
    if mode!='declined':self.emit('choose_color',player=self.actor,value=3)
  self.hit(amount=None if mode=='blocked' else 6,blocker='blocker' if mode in ('blocked','flying_ground') else None,legal=mode!='flying_ground',choices=choose)
  if mode=='blocked':self.move('blocker','graveyard');self.prop('source','damage',2)
  if mode in ('paid','flying_ground'):
   if cid==4970:
    for ref in ('green','green2','dual'):self.move(ref,'graveyard')
   elif cid==4975:self.life[self.foe]-=3
   elif cid==5094:self.token('Saproling',3)
   else:self.life[self.actor]+=3
  if mode=='declined':self.mana(self.actor,fee);self.mana(self.actor,write=True)
  else:self.mana(self.actor)
  self.end()
 def spark(self):
  self.add('target','Yoked Ox',self.foe,'battlefield')
  if self.mode=='blocked':self.add('blocker','Yoked Ox',self.foe,'battlefield')
  self.cast_permanent();self.age()
  if self.mode=='noncombat':self.noncombat('source',amount=1);self.prop('target','damage',0);return
  def choose():
   if self.mode=='paid':self.optional();self.emit('choose_target','target',player=self.actor)
  self.hit(amount=None if self.mode=='blocked' else 1,blocker='blocker' if self.mode=='blocked' else None,choices=choose)
  self.prop('target','damage',int(self.mode=='paid'))
  if self.mode=='blocked':self.prop('blocker','damage',1)
  self.end()
 def drinker(self):
  mode=self.mode
  if mode=='other_sacrifice':self.add('cost','Spellbook',self.actor,'battlefield')
  if mode=='creature_contact':self.add('blocker','Yoked Ox',self.foe,'battlefield')
  if mode=='cannot_block':self.add('foe','Hill Giant',self.foe,'battlefield')
  self.cast_permanent();self.age()
  if mode=='noncombat':self.noncombat('source',amount=5);self.require('source','in_play',1);return
  if mode=='cannot_block':self.next_main(self.foe);self.hit('foe',3,who=self.foe,blocker='source',legal=False);self.require('source','in_play',1);self.end();return
  def choose():
   if self.actor==0:self.emit('choose_target','cost' if mode=='other_sacrifice' else 'source',player=0)
  self.hit(amount=None if mode=='creature_contact' else 5,blocker='blocker' if mode=='creature_contact' else None,choices=choose)
  if mode=='creature_contact':self.move('blocker','graveyard')
  self.move('cost' if mode=='other_sacrifice' else 'source','graveyard');self.end()
 def hollow(self):
  self.hand_forests(self.foe,3)
  if self.mode in ('blocked','flying_ground'):self.add('blocker','Yoked Ox' if self.mode=='flying_ground' else 'Giant Spider',self.foe,'battlefield')
  self.cast_permanent();self.age();x={'reveal_two':2,'reveal_one':1,'zero':0,'blocked':0,'flying_ground':1}[self.mode]
  def choose():
   if self.mode=='blocked':return
   self.mana(self.actor,(x,0,0,0,0,0),write=True);self.optional();self.emit('choose_x',player=self.actor,value=x)
   if x:
    for i in range(x):self.target_zone('hand'+str(self.foe)+'_'+str(i),self.foe)
    self.target_zone('hand'+str(self.foe)+'_0')
  self.hit(amount=None if self.mode=='blocked' else 2,blocker='blocker' if self.mode in ('blocked','flying_ground') else None,legal=self.mode!='flying_ground',choices=choose)
  if self.mode=='blocked':self.move('source','graveyard');self.prop('blocker','damage',2)
  elif x:self.discard_same(self.foe,1)
  self.mana(self.actor);self.end()
 def freeze(self):
  mode=self.mode;kite=self.cid==6550
  self.add('target','Phyrexian Walker' if mode=='block_contact' else 'Wall of Air' if kite else 'Yoked Ox',self.foe,'battlefield')
  if mode=='flying_ground':self.add('ground','Grizzly Bears',self.foe,'battlefield')
  self.cast_permanent();self.age()
  if mode=='noncombat':self.creature_fire('source','target',2);self.prop('target','tapped',0);return
  if mode=='flying_ground':self.hit(amount=2,blocker='ground',legal=False);self.prop('target','damage',0);self.end();return
  if mode=='block_contact':self.next_main(self.foe);self.hit('target',who=self.foe,blocker='source');self.prop('source','damage',0)
  else:self.hit(blocker='target');self.prop('source','damage',1 if kite else 0)
  self.prop('target','damage',2);self.prop('target','tapped',1);self.end()
  if self.current==self.foe:self.next_main(self.actor)
  self.next_main(self.foe);self.prop('target','tapped',1)
  self.next_main(self.actor);self.next_main(self.foe);self.prop('target','tapped',0)
 def strider(self):
  mode=self.mode
  if mode=='blocked_draw':self.add('blocker','Yoked Ox',self.foe,'battlefield')
  if mode=='other_attacker':self.add('other','Hill Giant',self.actor,'battlefield')
  self.cast_permanent();self.age()
  if mode=='noncombat':self.noncombat('source',amount=1);self.counters('source',0);return
  def drawn():
   if mode=='blocked_draw':self.draw(self.actor);self.emit('assert_zone_multiplicity',player=self.actor,zone='hand',index=self.id('own_top'),value=1)
  self.hit('other' if mode=='other_attacker' else 'source',None if mode=='blocked_draw' else 3 if mode=='other_attacker' else 1,blocker='blocker' if mode=='blocked_draw' else None,choices=drawn)
  n=int(mode=='unblocked');self.counters('source',n);self.stat('source',1+n,1+n)
  if mode=='blocked_draw':self.prop('blocker','damage',1)
  self.end()
 def will(self):
  mode=self.mode;seat=self.foe if mode=='opposing_hit' else self.actor
  self.add('host','Hill Giant',seat,'battlefield');self.add('idle','Grizzly Bears',self.actor,'battlefield')
  self.add('own_land','Forest',self.actor,'battlefield');self.add('foe_land','Mountain',self.foe,'battlefield')
  if mode=='blocked':self.add('blocker','Yoked Ox',self.foe,'battlefield')
  self.cast_permanent();self.age();self.tap_target('own_land')
  if mode=='noncombat':self.noncombat('host',amount=3);self.prop('own_land','tapped',1);self.prop('foe_land','tapped',0);return
  if seat==self.foe:self.next_main(self.foe)
  self.combat(['host','idle'] if mode=='multiple' else ['host'],who=seat,blocker='blocker' if mode=='blocked' else None)
  positive=mode in ('own_hit','multiple')
  if mode=='blocked':self.prop('blocker','damage',3)
  else:self.life[1-seat]-=5 if mode=='multiple' else 3
  self.prop('own_land','tapped',int(not positive));self.prop('foe_land','tapped',int(positive));self.end()
 def sakiko(self):
  mode=self.mode;self.add('host','Hill Giant',self.actor,'battlefield')
  for i in range(2 if mode=='multiple' else 1):self.add('spend'+str(i),'Trained Armodon',self.actor,'hand')
  if mode=='blocked':self.add('blocker','Yoked Ox',self.foe,'battlefield')
  self.cast_permanent();self.age()
  if mode=='noncombat':self.noncombat('host',amount=3);self.mana(self.actor);return
  self.combat(['host','source'] if mode=='multiple' else ['host'],blocker='blocker' if mode=='blocked' else None)
  amount=0 if mode=='blocked' else 6 if mode=='multiple' else 3;self.life[self.foe]-=amount
  if mode=='blocked':self.prop('blocker','damage',3)
  self.mana(self.actor,(0,0,0,amount,0,0));self.end();self.mana(self.actor,(0,0,0,amount,0,0))
  if amount:
   for i in range(amount//3):self.actual_pool_cast('spend'+str(i),(0,0,0,amount-3*(i+1),0,0),generic_green=True)
  else:self.emit('cast','spend0',value=0);self.mana(self.actor)
 def thirst(self):
  mode=self.mode;seat=self.foe if mode=='foreign_host' else self.actor
  self.add('host','Hill Giant',seat,'battlefield');self.add('return','Forest' if mode=='wrong_type' else 'Grizzly Bears',self.foe if mode=='wrong_grave' else self.actor,'graveyard')
  self.aura();self.age()
  if mode=='noncombat':self.noncombat('host',amount=3);return
  if seat==self.foe:self.next_main(self.foe)
  def choose():
   if mode in ('own_host','foreign_host'):self.target_zone('return')
   elif mode=='declined':self.emit('choose_zone',player=self.actor,value=-1)
  self.hit('host',3,who=seat,choices=choose)
  if mode in ('own_host','foreign_host'):self.move('return','hand')
  self.end()
 def pollen(self):
  mode=self.mode;seat=self.foe if mode=='foreign_host' else self.actor
  self.add('host','Hill Giant',seat,'battlefield')
  if mode in ('blocked','flying_ground'):self.add('blocker','Giant Spider' if mode=='blocked' else 'Grizzly Bears',self.foe,'battlefield')
  self.aura();self.age()
  if mode=='removed':self.remove_provider()
  if mode=='noncombat':self.noncombat('host',amount=3);self.token('Saproling',0);return
  if seat==self.foe:self.next_main(self.foe)
  self.hit('host',None if mode=='blocked' else 3,who=seat,blocker='blocker' if mode in ('blocked','flying_ground') else None,legal=mode!='flying_ground')
  if mode=='blocked':self.prop('host','damage',2);self.prop('blocker','damage',3)
  self.token('Saproling',0 if mode in ('blocked','removed') else 3);self.end()
 def borb(self):
  mode=self.mode;self.add('idle','Grizzly Bears',self.actor,'battlefield');self.add('foil','Grizzly Bears',self.foe,'battlefield')
  if mode in ('trample','fully_blocked'):self.add('blocker','Yoked Ox',self.foe,'battlefield')
  self.cast_permanent();self.age()
  if mode=='fully_blocked':self.grow('blocker');self.stat('blocker',3,7)
  if mode=='noncombat':self.noncombat('source',amount=6);self.counters('source',0);self.counters('idle',0);return
  self.hit(amount=2 if mode=='trample' else None if mode=='fully_blocked' else 6,blocker='blocker' if mode in ('trample','fully_blocked') else None)
  n=int(mode!='fully_blocked');self.counters('source',n);self.counters('idle',n);self.counters('foil',0);self.stat('source',6+n,7+n);self.stat('idle',2+n,2+n)
  if mode=='trample':self.move('blocker','graveyard')
  if mode=='fully_blocked':self.prop('blocker','damage',6);self.prop('source','damage',3)
  self.end()
 def dune(self):
  mode=self.mode
  for i in range(2 if mode=='two_lands' else 1 if mode=='land_creature' else 0):self.add('land'+str(i),'Forest',self.actor,'battlefield')
  if mode=='land_creature':self.add('arbor','Dryad Arbor',self.actor,'battlefield')
  self.add('foe_land','Forest',self.foe,'battlefield')
  if mode=='blocked':self.add('blocker','Yoked Ox',self.foe,'battlefield')
  self.cast_permanent();self.age()
  if mode=='noncombat':self.noncombat('source',amount=3);self.token('Sand',0,color=0);return
  self.hit(amount=None if mode=='blocked' else 3,blocker='blocker' if mode=='blocked' else None)
  self.token('Sand',2 if mode in ('two_lands','land_creature') else 0,color=0)
  if mode=='blocked':self.prop('blocker','damage',3)
  self.end()
 def mirri(self):
  mode=self.mode;self.add('blocker','Suntail Hawk' if mode=='first_strike_kill' else 'Grizzly Bears' if mode=='flying_ground' else 'Wall of Air',self.foe,'battlefield')
  self.cast_permanent();self.prop('source','sick',0)
  if mode=='noncombat':self.creature_fire('source','blocker',3);self.counters('source',0);return
  self.hit(amount=3 if mode=='flying_ground' else None,blocker='blocker',legal=mode!='flying_ground')
  n=int(mode!='flying_ground');self.counters('source',n);self.stat('source',3+n,2+n,damage=0 if mode!='haste_contact' else 1)
  if mode=='first_strike_kill':self.move('blocker','graveyard')
  if mode=='haste_contact':self.prop('blocker','damage',3)
  self.end()
 def oros(self):
  mode=self.mode
  for ref,name,p in [('green','Grizzly Bears',self.actor),('foe','Hill Giant',self.foe),('white','Yoked Ox',self.foe),('dual','Watchwolf',self.actor),('indestructible','Darksteel Myr',self.actor)]:self.add(ref,name,p,'battlefield')
  if mode in ('blocked','flying_ground'):self.add('blocker','Yoked Ox' if mode=='flying_ground' else 'Giant Spider',self.foe,'battlefield')
  self.cast_permanent();self.age()
  def fee():
   if mode in ('paid','flying_ground','noncombat'):self.mana(self.actor,(2,0,0,0,0,1),write=True)
  if mode=='noncombat':self.noncombat('source',amount=6,after_cast=fee);self.mana(self.actor,(2,0,0,0,0,1));self.mana(self.actor,write=True)
  else:
   self.hit(amount=None if mode=='blocked' else 6,blocker='blocker' if mode in ('blocked','flying_ground') else None,legal=mode!='flying_ground',choices=fee)
   if mode=='blocked':self.move('blocker','graveyard');self.prop('source','damage',2)
   self.end()
  if mode in ('paid','flying_ground'):self.move('green','graveyard');self.move('foe','graveyard');self.prop('indestructible','damage',3)
  else:self.prop('indestructible','damage',0)
  self.prop('white','damage',0);self.prop('dual','damage',0);self.mana(self.actor)
 def ghastlord(self):
  mode=self.mode
  if mode!='empty_hand':self.hand_forests(self.foe,2)
  if mode=='cannot_be_blocked':self.add('blocker','Air Elemental',self.foe,'battlefield')
  self.mana(self.actor,(0,5,0,0,0,0),write=True);self.emit('refresh');self.emit('cast','source',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.prop('source','in_hand',0);self.mana(self.actor);self.resolve();self.move('source','battlefield');self.age()
  if mode=='noncombat':self.noncombat('source',amount=4);return
  self.hit(amount=4,blocker='blocker' if mode=='cannot_be_blocked' else None,legal=False,choices=(lambda:self.target_zone('hand'+str(self.foe)+'_0')) if mode!='empty_hand' else None)
  if mode!='empty_hand':self.move('hand'+str(self.foe)+'_0','exile')
  self.end()
 def quest(self):
  mode=self.mode;seat=self.foe if mode=='opposing_contact' else self.actor
  self.add('host','Hill Giant',seat,'battlefield');self.add('blocker','Yoked Ox',1-seat,'battlefield');self.add('recipient','Grizzly Bears',self.actor,'battlefield')
  self.cast_permanent();self.age();self.emit('assert_counter','source',prop='quest',value=0)
  if mode=='no_counter':self.emit('can_activate','source',value=0);return
  if mode=='noncombat':self.creature_fire('host','blocker',3);self.emit('assert_counter','source',prop='quest',value=0);return
  if seat==self.foe:self.next_main(self.foe)
  self.hit('host',who=seat,blocker='blocker',choices=self.optional if mode=='counter_and_activate' else None)
  self.prop('blocker','damage',3);n=int(mode=='counter_and_activate');self.emit('assert_counter','source',prop='quest',value=n);self.end()
  if n:
   self.emit('require_can_activate','source',value=1);self.emit('choose_target','recipient',player=self.actor);self.emit('activate','source',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.move('source','graveyard');self.counters('recipient',0);self.resolve();self.counters('recipient',4);self.stat('recipient',6,6)
 def nulls(self):
  mode=self.mode;self.hand_forests(self.foe,2)
  if mode in ('own_swamp','declined','noncombat','foe_swamp'):self.add('swamp','Swamp',self.foe if mode=='foe_swamp' else self.actor,'battlefield')
  self.cast_permanent();self.age()
  if mode=='noncombat':self.noncombat('source',amount=2);return
  self.hit(amount=2,choices=self.optional if mode=='own_swamp' else None)
  if mode=='own_swamp':self.discard_same(self.foe,1)
  self.end()
 def scamp(self):
  mode=self.mode
  if mode=='blocked':self.add('blocker','Yoked Ox',self.foe,'battlefield')
  self.cast_permanent();self.age()
  if mode=='noncombat':self.noncombat('source',amount=1);return
  def choices():
   if mode=='sacrifice':self.optional();self.emit('choose_dialog',player=self.actor,value=0)
  self.hit(amount=None if mode=='blocked' else 4 if mode=='sacrifice' else 1,blocker='blocker' if mode=='blocked' else None,choices=choices)
  if mode=='sacrifice':self.move('source','graveyard')
  if mode=='blocked':self.prop('blocker','damage',1)
  self.end()
 def scythe(self):
  mode=self.mode
  if mode!='empty_hand':self.add('discard','Hill Giant' if mode=='nonzero_mana_value' else 'Forest',self.foe,'hand')
  if mode in ('blocked','flying_ground'):self.add('blocker','Yoked Ox' if mode=='flying_ground' else 'Giant Spider',self.foe,'battlefield')
  self.cast_permanent();self.age()
  if mode=='noncombat':self.noncombat('source',amount=4);return
  active=mode in ('nonzero_mana_value','zero_mana_value','flying_ground')
  self.hit(amount=None if mode=='blocked' else 8 if mode=='nonzero_mana_value' else 4,blocker='blocker' if mode in ('blocked','flying_ground') else None,legal=mode!='flying_ground')
  if active:self.move('discard','graveyard')
  if mode=='blocked':self.move('blocker','graveyard');self.prop('source','damage',2)
  self.end()
 def sweep(self):
  mode=self.mode;amount=6 if self.cid==11881 else 4;sweep=6 if self.cid==11881 else 1
  self.add('own','Grizzly Bears',self.actor,'battlefield')
  if mode!='empty_board':self.add('small','Suntail Hawk',self.foe,'battlefield');self.add('survivor','Darksteel Myr',self.foe,'battlefield')
  if mode in ('blocked','flying_ground'):self.add('blocker','Giant Spider' if mode=='blocked' else 'Yoked Ox',self.foe,'battlefield')
  self.cast_permanent();self.age()
  if mode=='noncombat':self.noncombat('source',amount=amount);self.prop('small','damage',0);self.prop('survivor','damage',0);return
  self.hit(amount=None if mode=='blocked' else amount,blocker='blocker' if mode in ('blocked','flying_ground') else None,legal=mode!='flying_ground')
  if mode=='blocked':self.move('blocker','graveyard');self.prop('source','damage',2)
  elif mode!='empty_board':
   self.move('small','graveyard');self.prop('survivor','damage',sweep)
   if mode=='flying_ground':
    if sweep>=4:self.move('blocker','graveyard')
    else:self.prop('blocker','damage',1)
  self.prop('own','damage',0);self.end()
 def curse(self):
  mode=self.mode;foe_attack=mode=='opposing_attacker';who=self.foe if foe_attack else self.actor;enchanted=self.actor if mode in ('opposing_attacker','wrong_player') else self.foe
  self.add('host','Hill Giant',who,'battlefield');self.cast('source',setup_choice=lambda:self.emit('choose_player',player=self.actor,value=enchanted));self.resolve();self.move('source','battlefield');self.age()
  if mode=='noncombat':self.noncombat('host',amount=3);self.counters('host',0);return
  if foe_attack:self.next_main(self.foe)
  self.hit('host',3,who=who);n=int(mode!='wrong_player');self.counters('host',n);self.stat('host',3+n,3+n);self.end()
 def sturmgeist(self):
  mode=self.mode;self.hand_forests(self.actor,3 if mode=='three_cards' else 2);self.add('second_draw','Forest',self.actor,'library')
  if mode in ('blocked','flying_ground'):self.add('blocker','Yoked Ox' if mode=='flying_ground' else 'Giant Spider',self.foe,'battlefield')
  self.cast_permanent();n=3 if mode=='three_cards' else 2;self.stat('source',n+int(mode=='noncombat'),n+int(mode=='noncombat'));self.age()
  if mode=='noncombat':self.noncombat('source',amount=n);self.stat('source',n,n);return
  self.hit(amount=None if mode=='blocked' else n,blocker='blocker' if mode in ('blocked','flying_ground') else None,legal=mode!='flying_ground')
  if mode=='blocked':self.move('source','graveyard');self.prop('blocker','damage',n)
  else:self.draw(self.actor);n+=1;self.stat('source',n,n)
  self.end()
  if mode=='repeat':self.age();self.hit(amount=n);self.draw(self.actor);self.stat('source',n+1,n+1);self.end()
 def bred(self):
  mode=self.mode;seat=self.foe if mode=='opposing_countered' else self.actor
  self.add('host','Grizzly Bears',seat,'battlefield');self.cast_permanent()
  if mode!='no_counter':self.grow('host',counter=True)
  self.age();n=2 if mode=='no_counter' else 3
  if mode=='noncombat':self.noncombat('host',amount=n);return
  if seat==self.foe:self.next_main(self.foe)
  self.hit('host',n,who=seat,choices=self.optional if mode=='countered' else None)
  if mode=='countered':self.draw(self.actor)
  self.end()
 def teysa(self):
  mode=self.mode;self.add('attacker','Craw Wurm' if mode=='protection_damage' else 'Hill Giant',self.foe,'battlefield')
  if mode=='vigilance_protection':self.add('probe','Prodigal Sorcerer',self.foe,'battlefield');self.add('spell_probe','Unsummon',self.foe,'hand')
  if mode=='spirit_flying':self.add('ground','Grizzly Bears',self.foe,'hand')
  self.cast_permanent();self.age()
  if mode=='vigilance_protection':
   self.emit('can_target_creature','probe',other='source',value=0);self.emit('can_target_creature','spell_probe',other='source',value=1)
   self.hit(amount=4,blocker='attacker',legal=False);self.prop('source','tapped',0);self.token('Spirit',0,color=34);self.end();return
  self.next_main(self.foe)
  if mode=='protection_damage':
   self.hit('attacker',who=self.foe,blocker='source');self.move('attacker','graveyard');self.stat('source',4,4,damage=0);self.token('Spirit',0,color=34);self.end();return
  if mode=='noncombat':self.noncombat('attacker',amount=3);self.require('attacker','in_play',1);self.token('Spirit',0,color=34);return
  self.hit('attacker',3,who=self.foe);self.move('attacker','graveyard');self.token('Spirit',1,color=34);self.end()
  if mode=='spirit_flying':self.cast_permanent('ground');self.next_main(self.actor);self.bind_token('Spirit');self.hit('created',1,blocker='ground',legal=False);self.end()
 def sac_aura(self):
  mode=self.mode;self.add('host','Hill Giant',self.actor,'hand' if mode=='own_only_legality' else 'battlefield');self.add('foreign','Hill Giant',self.foe,'battlefield')
  self.add('destroy','Spellbook' if self.cid==13886 else 'Trade Routes',self.foe,'battlefield')
  if mode=='blocked':self.add('blocker','Yoked Ox',self.foe,'battlefield')
  if mode=='own_only_legality':
   self.mana(self.actor,cost_from_oracle(self.oracle[self.name]),write=True);self.emit('refresh');self.emit('require_can_cast','source',value=0);self.mana(self.actor,cost_from_oracle(self.oracle[self.name]));self.mana(self.actor,write=True);self.cast_permanent('host')
  self.aura();self.stat('host',4,4);self.age()
  if mode=='noncombat':self.noncombat('host',amount=4);self.require('source','in_play',1);return
  def choices():
   if mode in ('sacrifice','own_only_legality'):self.optional();self.emit('choose_target','destroy',player=self.actor)
  self.hit('host',None if mode=='blocked' else 4,blocker='blocker' if mode=='blocked' else None,choices=choices)
  if mode in ('sacrifice','own_only_legality'):self.move('source','graveyard');self.move('destroy','graveyard');self.stat('host',3,3)
  if mode=='blocked':self.move('blocker','graveyard')
  self.end()
 def raiders(self):
  mode=self.mode;seat=self.foe if mode=='opposing_warrior' else self.actor
  self.add('host','Hill Giant' if mode=='nonwarrior' else 'Canyon Minotaur',seat,'battlefield');self.add('idle','Grizzly Bears',self.actor,'battlefield');self.cast_permanent();self.stat('idle',3,2);self.stat('host',3 if seat==self.foe else 4,3);self.age()
  amount=3 if seat==self.foe else 4
  if mode=='noncombat':self.noncombat('host',amount=amount);return
  if seat==self.foe:self.next_main(self.foe)
  def choices():
   if mode in ('warrior','declined'):self.emit('choose_dialog',player=self.actor,value=int(mode=='declined'))
  self.hit('host',amount,who=seat,choices=choices)
  if mode=='warrior':self.life[self.actor]-=1;self.draw(self.actor)
  self.end()
 def marauder(self):
  mode=self.mode
  for i in range(2):self.add('dead'+str(i),'Grizzly Bears',self.foe if mode=='foe_only' else self.actor,'graveyard')
  self.add('land','Forest',self.actor,'graveyard')
  if mode=='deathtouch':self.add('blocker','Yoked Ox',self.foe,'battlefield')
  self.cast_permanent();self.age()
  if mode=='noncombat':self.noncombat('source',amount=1);return
  self.hit(amount=None if mode=='deathtouch' else 1 if mode=='foe_only' else 3,blocker='blocker' if mode=='deathtouch' else None)
  if mode=='deathtouch':self.move('blocker','graveyard');self.prop('source','damage',0)
  self.end()
 def drana(self):
  mode=self.mode;self.add('other','Hill Giant',self.actor,'battlefield');self.add('idle','Grizzly Bears',self.actor,'battlefield')
  if mode in ('blocked','flying_ground'):self.add('blocker','Yoked Ox' if mode=='flying_ground' else 'Wall of Air',self.foe,'battlefield')
  self.cast_permanent();self.age()
  if mode=='noncombat':self.noncombat('source',amount=2);self.counters('source',0);self.counters('other',0);return
  self.combat(['source','other'] if mode=='team_first_strike' else ['other'] if mode=='other_attacker' else ['source'],blocker='blocker' if mode in ('blocked','flying_ground') else None,block_allowed=mode!='flying_ground')
  n=int(mode not in ('blocked','other_attacker'));self.counters('source',n);self.counters('other',int(mode=='team_first_strike'));self.counters('idle',0)
  if mode=='blocked':self.prop('source','damage',1);self.prop('blocker','damage',2)
  else:self.life[self.foe]-=6 if mode=='team_first_strike' else 3 if mode=='other_attacker' else 2
  self.end()
 def voyager(self):
  mode=self.mode
  if mode in ('blocked','trample','flying_ground'):self.add('blocker','Yoked Ox' if mode=='flying_ground' else 'Giant Spider',self.foe,'battlefield')
  self.cast_permanent();self.age();self.emit('assert_energy',player=self.actor,value=0)
  if mode=='trample':self.grow('source')
  if mode=='noncombat':self.noncombat('source',amount=2);self.emit('assert_energy',player=self.actor,value=0);return
  amount=0 if mode=='blocked' else 1 if mode=='trample' else 2
  self.hit(amount=amount,blocker='blocker' if mode in ('blocked','trample','flying_ground') else None,legal=mode!='flying_ground');self.emit('assert_energy',player=self.actor,value=amount)
  if mode=='trample':self.move('blocker','graveyard');self.prop('source','damage',2)
  elif mode=='blocked':self.prop('blocker','damage',2);self.prop('source','damage',2)
  self.end()
  if mode=='repeat':self.age();self.hit(amount=2);self.emit('assert_energy',player=self.actor,value=4);self.end()
 def saskia(self):
  mode=self.mode;chosen=self.actor if mode=='chosen_self' else self.foe;seat=self.foe if mode=='opposing_creature' else self.actor
  if mode in ('other_creature','opposing_creature'):self.add('other','Hill Giant',seat,'battlefield')
  self.cast('source');self.emit('choose_player',player=self.actor,value=chosen);self.resolve();self.move('source','battlefield');self.prop('source','sick',0)
  ref='other' if mode in ('other_creature','opposing_creature') else 'source'
  if ref=='other':self.age()
  if mode=='noncombat':self.noncombat('source',amount=3);return
  if seat==self.foe:self.next_main(self.foe)
  self.hit(ref,3,who=seat)
  if seat==self.actor:self.life[chosen]-=3
  if ref=='source':self.prop('source','tapped',0)
  self.end()
 def neheb(self):
  mode=self.mode;self.hand_forests(self.actor,2 if mode in ('high_hand','opposing_minotaur') else 1);self.hand_forests(self.foe,2)
  self.add('tribal','Hurloon Minotaur',self.foe if mode=='opposing_minotaur' else self.actor,'battlefield');self.add('foil','Grizzly Bears',self.actor,'battlefield')
  if mode in ('tribal_first_strike','self_first_strike'):self.add('blocker','Hill Giant',self.foe,'battlefield')
  self.cast_permanent();low=mode not in ('high_hand','opposing_minotaur','noncombat');self.stat('source',4 if low else 2,2);self.stat('tribal',4 if low else 2,3);self.stat('foil',2,2);self.age()
  if mode=='noncombat':self.noncombat('source',amount=4);return
  if mode in ('tribal_first_strike','self_first_strike'):
   ref='source' if mode=='self_first_strike' else 'tribal';self.hit(ref,blocker='blocker');self.move('blocker','graveyard');self.prop(ref,'damage',0);self.end();return
  if mode=='opposing_minotaur':self.next_main(self.foe);self.hit('tribal',2,who=self.foe);self.end();return
  self.hit(amount=4 if low else 2);self.discard_same(self.actor,1);self.discard_same(self.foe,1);self.stat('source',4,2);self.stat('tribal',4,3);self.end()
 def wasitora(self):
  mode=self.mode
  if mode=='sacrifice':self.add('cost','Grizzly Bears',self.foe,'battlefield')
  if mode=='trample':self.add('blocker','Giant Spider',self.foe,'battlefield')
  if mode=='token_flying':self.add('ground','Grizzly Bears',self.foe,'hand')
  self.cast_permanent();self.age()
  if mode=='noncombat':self.noncombat('source',amount=5);self.token('Cat Dragon',0,power=3,toughness=3,color=26);return
  def choose():
   if mode=='sacrifice' and self.foe==0:self.emit('choose_target','cost',player=0)
  self.hit(amount=1 if mode=='trample' else 5,blocker='blocker' if mode=='trample' else None,choices=choose)
  if mode=='sacrifice':self.move('cost','graveyard')
  if mode=='trample':self.move('blocker','graveyard');self.prop('source','damage',2)
  self.token('Cat Dragon',int(mode!='sacrifice'),power=3,toughness=3,color=26);self.end()
  if mode=='token_flying':self.next_main(self.foe);self.cast_permanent('ground');self.next_main(self.actor);self.bind_token('Cat Dragon');self.hit('created',3,blocker='ground',legal=False);self.end()
 def urgoros(self):
  mode=self.mode
  if mode!='empty_draw':self.hand_forests(self.foe,2)
  if mode in ('blocked','flying_ground'):self.add('blocker','Yoked Ox' if mode=='flying_ground' else 'Giant Spider',self.foe,'battlefield')
  self.cast_permanent();self.age()
  if mode=='noncombat':self.noncombat('source',amount=4);return
  self.hit(amount=None if mode=='blocked' else 4,blocker='blocker' if mode in ('blocked','flying_ground') else None,legal=mode!='flying_ground')
  if mode=='blocked':self.move('blocker','graveyard');self.prop('source','damage',2)
  elif mode=='empty_draw':self.draw(self.actor)
  else:self.discard_same(self.foe,1)
  self.end()
_pilot_shaped_steps=shaped_steps
def shaped_steps(raw):
 for row,step in zip(raw,_pilot_shaped_steps(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op in ('choose_x','assert_energy'):step=dict(op=op,player=p,value=v)
  elif op=='choose_mana':step=dict(op=op,player=p,color=c)
  elif op=='bind_permanent_copy':step=dict(op=op,ref=ref,player=p,index=i,value=v)
  elif op=='can_target_creature':step=dict(op=op,ref=ref,other=other,value=v)
  yield step
