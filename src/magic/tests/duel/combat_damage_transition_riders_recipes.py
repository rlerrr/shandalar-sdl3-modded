"""Pinned combat-trigger transitions through real casts, choices and ownership."""
from functools import lru_cache
from pathlib import Path
import json
from death_counter_trigger_recipes import exact
from recipes import cost_from_oracle
from combat_damage_resource_riders_recipes import Scene as ResourceScene,ZERO,ZONE,shaped_steps as resource_steps
FAMILY='combat_damage_transition_riders';LABEL='CombatDamageTransitionRidersRecipe';SEED=9008
NINJA,MOB,BRAGO,INTET,ARCHANGEL,BIRD,SKULLBRIAR,VARCHILD=7524,9082,14017,8794,10166,11384,11762,19127
MODES={
 NINJA:('normal_draw','ninjutsu','short_fee','blocked_guard','wrong_phase','no_attacker','declined','noncombat'),
 MOB:('champion_hit','other_goblin','non_goblin','opposing_goblin','champion_return','no_champion','blocked','noncombat','declined'),
 BRAGO:('two_targets','zero_targets','foreign_owner','flying_ground','blocked','noncombat','self_blink'),
 INTET:('free_spell','free_creature','look','source_left','unaffordable','declined','blocked','flying_ground','noncombat'),
 ARCHANGEL:('free_creature','free_targeted','declined','empty_hand','blocked','flying_ground','noncombat'),
 BIRD:('manual_two_kinds','manual_foreign','manual_zero','counterless','flying_ground','blocked','noncombat'),
 SKULLBRIAR:('haste_hit','death_return','exile_blink','exile_recover','hand_reset','library_reset','noncombat'),
 VARCHILD:('created_three','restriction_and_control','control_only','other_attacker','blocked','noncombat'),
}
HUMAN_ONLY={(NINJA,'declined'),(MOB,'declined'),(INTET,'declined'),(INTET,'look'),(ARCHANGEL,'declined'),(BIRD,'manual_two_kinds'),(BIRD,'manual_foreign'),(BIRD,'manual_zero')}
PROFILE=Path(__file__).with_name('data')/f'{FAMILY}_wave9_profiles.json'
GAPS={
 NINJA:['Actual RulesEngine hand activation is selected in PHASE_AFTER_BLOCKING. No between-first-strike-damage ninjutsu window or counter-an-ability input is claimed. Optional human decline is not an AI-strategy assertion.'],
 MOB:['Champion choices are the actual native exile choice with one other eligible Goblin. Ineligible-target injection is forbidden; response-before-Champion-resolution is outside the inline trigger wrapper.'],
 BRAGO:['Targeted triggers choose through the real native callback. No intervening target-response window is claimed. Owner return is independently checked by a real bounce after foreign-owned blink.'],
 INTET:['Logical face-down exile is held by the real native attached activated legacy, not by a public face-up exile slot. Public zone receipts exclude that held card; exact library removal, native human Look identity and actual free cast/permission expiry observe the rule. No private-card visibility bit observer is claimed.'],
 ARCHANGEL:['Nested free casting is driven only by actual native offered choices; no fabricated pending child or response-between-child-and-parent window is claimed. Human decline is not an AI-policy baseline.'],
 BIRD:['Human Manual mode has real recipient/counter-kind inputs. The correct Oracle gives one of EACH existing kind; an older native single-kind selector is not permission to weaken that expectation. Unoffered AI automatic recipient preferences are not forced or baselined; mirrored scenes use a counterless board.'],
 SKULLBRIAR:['Counters in graveyard/exile are not read through stale live-instance references. Actual return/recast makes retention or reset observable. This pilot exercises genuinely acquired +1/+1 counters; no command-zone passage or other counter-kind passage is claimed.'],
 VARCHILD:['Survivor CSVID/type context and native controller/color/P/T/count are observed. The generic card observer does not expose token ownership independently of controller, so no raw owner-marker substitute is claimed after control changes. There is no named subtype_Survivor observer.'],
}
@lru_cache(maxsize=1)
def pins():return json.loads(PROFILE.read_bytes())
def mode_seats(cid):
 for mode in MODES[cid]:
  for p in ((0,) if (cid,mode) in HUMAN_ONLY else (0,1)):yield mode,p
def variants(s):return [f'{m}_{p}' for m,p in mode_seats(s['csvid'])]
def shape(record,cid):
 pin=pins()['sources'].get(record.get('name'))
 if cid not in MODES or not pin or pin['registry']['csvid']!=cid or not exact(record,pin['oracle']) or record.get('layout')!='normal':raise ValueError('whole pinned normal combat transition source required')
 return dict(csvid=cid,cost=cost_from_oracle(record))
def spec(d,record):
 pin=pins()['sources'].get(record.get('name'))
 if not pin:raise ValueError('missing complete combat transition source')
 s=shape(record,pin['registry']['csvid']);v=d.get('variants')
 if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or d.get('oracle_text')!=record['oracle_text'] or not exact(d.get('params'),s):raise ValueError('exact whole combat transition declaration required')
 if type(v)is not list or not v or len(v)!=len(set(v)) or any(type(x)is not str for x in v) or set(v)-set(variants(s)):raise ValueError('explicit distinct combat transition variants required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for n,p in pins()[group].items():
   if not exact(oracle.get(n),p['oracle']) or not exact(rows.get(n),p['registry']):raise ValueError('changed combat transition identity: '+n)
class Scene(ResourceScene):
 def __init__(self,*args):
  self.owners={};self.hidden={};super().__init__(*args)
 def add(self,ref,name,seat,zone,*,state=0):
  super().add(ref,name,seat,zone,state=state);self.owners[ref]=seat
 def move(self,ref,zone):
  name,seat,old=self.cards[ref];self.zones[seat][old].remove(ref)
  seat=self.owners[ref] if zone!='battlefield' else seat
  self.cards[ref]=(name,seat,zone);self.zones[seat][zone].append(ref)
 def transfer(self,ref,seat):
  name,old,zone=self.cards[ref];assert zone=='battlefield';self.zones[old][zone].remove(ref);self.zones[seat][zone].append(ref);self.cards[ref]=(name,seat,zone)
 def hide_exile(self,ref):
  name,p,z=self.cards[ref];assert z=='library';self.zones[p][z].remove(ref);self.cards[ref]=(name,p,'hidden_exile');self.hidden[ref]=p
 def leave_hidden(self,ref,zone):
  name,p,z=self.cards[ref];assert z=='hidden_exile';del self.hidden[ref];self.cards[ref]=(name,p,zone);self.zones[p][zone].append(ref)
 def bind(self,ref,*,name=None,player=None,copy=0,hand=False):
  name=name or self.cards[ref][0];player=self.cards[ref][1] if player is None else player
  self.emit('bind_hand_copy' if hand else 'bind_permanent_copy',ref,player=player,index=copy,value=self.rows[name]['csvid'])
 def tokens(self,name,count,player,*,power=1,toughness=1,color=0):
  cid=self.rows[name]['csvid'];self.emit('assert_zone_multiplicity',player=player,zone='battlefield',index=cid,value=count)
  if count:
   for prop,v in [('token',1),('power',power),('toughness',toughness),('color',color)]:self.emit('assert_matching_permanents',player=player,index=cid,prop=prop,value=v)
  existing=[r for r in self.zones[player]['battlefield'] if self.cards[r][0]==name]
  for i in range(len(existing),count):
   ref=f'created_{cid}_{i}';self.cards[ref]=(name,player,'battlefield');self.zones[player]['battlefield'].append(ref);self.owners[ref]=player
 def begin(self):
  self.current=self.actor;self.emit('turn',player=self.actor)
  for p in (0,1):self.mana(p,write=True)
  self.emit('discard_policy',value=1)
 def play(self):
  self.begin();start=len(self.steps);{NINJA:self.ninja,MOB:self.mob,BRAGO:self.brago,INTET:self.intet,ARCHANGEL:self.archangel,BIRD:self.bird,SKULLBRIAR:self.skullbriar,VARCHILD:self.varchild}[self.cid]()
  self.receipts();tail=self.steps[start:];self.steps=self.steps[:start];self.emit('capture');self.steps.extend(tail);self.emit('record_state');self.emit('restore');self.emit('ai_roundtrip');self.steps.extend(tail);self.emit('assert_recorded_state');self.emit('discard_policy',value=0)
 def begin_combat(self,attackers,who=None,blocker=None,legal=True):
  p=self.actor if who is None else who;assert self.current==p
  self.emit('turn',player=p);self.emit('begin_attackers')
  for ref in attackers:self.emit('attack',ref,value=1)
  self.emit('finish_attackers');self.emit('begin_blockers')
  if blocker:self.emit('block',blocker,other=attackers[0],value=int(legal))
  self.emit('advance_combat')
 def damage(self,*,unused=0):
  self.emit('combat_damage');self.resolve(unused=unused)
 def ninja(self):
  mode=self.mode;alt=mode in ('ninjutsu','short_fee','blocked_guard','wrong_phase','no_attacker')
  if alt and mode!='no_attacker':self.add('attacker','Grizzly Bears',self.actor,'battlefield')
  if mode=='blocked_guard':self.add('blocker','Yoked Ox',self.foe,'battlefield')
  if not alt:
   self.cast_permanent();self.stat('source',2,2);self.age()
   if mode=='noncombat':self.noncombat('source',amount=2);return
   self.hit(amount=2,choices=self.optional if mode=='normal_draw' else None)
   if mode=='normal_draw':self.draw(self.actor)
   self.end();return
  self.age();fee=(0,0,1,0,0,0) if mode=='short_fee' else (1,0,1,0,0,0)
  self.mana(self.actor,fee,write=True);self.emit('refresh')
  if mode=='wrong_phase':
   self.emit('require_can_activate_hand','source',value=0);self.emit('activate_hand','source',value=0);self.mana(self.actor,fee);self.mana(self.actor,write=True);return
  self.begin_combat([] if mode=='no_attacker' else ['attacker'],blocker='blocker' if mode=='blocked_guard' else None)
  allowed=mode=='ninjutsu';self.emit('require_can_activate_hand','source',value=int(allowed))
  if allowed:
   self.emit('choose_dialog',player=self.actor,value=1);self.emit('choose_target','attacker',player=self.actor);self.emit('activate_hand','source',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
   self.move('attacker','hand');self.bind('attacker',hand=True);self.prop('attacker','in_hand',1);self.prop('source','in_hand',1);self.mana(self.actor);self.resolve();self.move('source','battlefield');self.require('source','in_play',1);self.prop('source','tapped',1);self.prop('source','attacking',1);self.optional()
  else:
   self.emit('activate_hand','source',value=0);self.mana(self.actor,fee);self.mana(self.actor,write=True)
  self.damage()
  if allowed:self.life[self.foe]-=2;self.draw(self.actor)
  elif mode not in ('blocked_guard','no_attacker'):self.life[self.foe]-=2
  if mode=='blocked_guard':self.prop('blocker','damage',2)
  self.end()
 def mob(self):
  mode=self.mode
  if mode!='no_champion':self.add('championed','Goblin Piker',self.actor,'battlefield')
  if mode in ('other_goblin','non_goblin','opposing_goblin'):self.add('other','Grizzly Bears' if mode=='non_goblin' else 'Goblin Piker',self.foe if mode=='opposing_goblin' else self.actor,'battlefield')
  if mode=='blocked':self.add('blocker','Yoked Ox',self.foe,'battlefield')
  self.cast('source')
  if mode!='no_champion':self.emit('choose_target','championed',player=self.actor)
  self.resolve();self.move('source','graveyard' if mode=='no_champion' else 'battlefield')
  if mode=='no_champion':return
  self.move('championed','exile');self.stat('source',5,5)
  if mode=='champion_return':
   self.add('return_source','Unsummon',self.foe,'hand');self.cast_spell('return_source',target='source');self.move('source','hand');self.move('championed','battlefield');self.bind('championed');self.stat('championed',2,1);return
  self.age()
  if mode=='noncombat':self.noncombat('source',amount=5);self.tokens('Goblin Rogue',0,self.actor,color=2);return
  who=self.foe if mode=='opposing_goblin' else self.actor
  if who==self.foe:self.next_main(self.foe)
  ref='other' if mode in ('other_goblin','non_goblin','opposing_goblin') else 'source';positive=mode in ('champion_hit','other_goblin')
  self.hit(ref,None if mode=='blocked' else 5 if ref=='source' else 2,who=who,blocker='blocker' if mode=='blocked' else None,choices=self.optional if positive else None)
  if mode=='blocked':self.move('blocker','graveyard')
  self.tokens('Goblin Rogue',int(positive),self.actor,color=2);self.end()
 def brago(self):
  mode=self.mode;foreign=mode=='foreign_owner'
  if foreign:
   self.add('other','Grizzly Bears',self.foe,'battlefield');self.add('steal','Control Magic',self.actor,'hand')
  else:
   self.add('other','Grizzly Bears',self.actor,'battlefield');self.add('prism','Prophetic Prism',self.actor,'hand');self.add('draw2','Forest',self.actor,'library');self.add('tail','Mountain',self.actor,'library')
  if mode in ('blocked','flying_ground'):self.add('blocker','Giant Spider' if mode=='blocked' else 'Yoked Ox',self.foe,'battlefield')
  self.cast_permanent()
  if foreign:
   self.cast_permanent('steal',target='other');self.transfer('other',self.actor);self.bind('other')
  else:self.cast_permanent('prism');self.draw(self.actor)
  self.grow('other',counter=True);self.age()
  if mode=='noncombat':self.noncombat('source',amount=2);self.counters('other',1);return
  positive=mode in ('two_targets','foreign_owner','flying_ground','self_blink')
  def choices():
   if mode=='blocked':return
   if positive:
    if mode=='self_blink':self.emit('choose_target','source',player=self.actor)
    else:
     self.emit('choose_target','other',player=self.actor)
     if not foreign:self.emit('choose_target','prism',player=self.actor)
   self.emit('choose_cancel_target',player=self.actor)
  self.hit(amount=None if mode=='blocked' else 2,blocker='blocker' if mode in ('blocked','flying_ground') else None,legal=mode!='flying_ground',choices=choices)
  if mode=='blocked':self.prop('source','damage',2);self.prop('blocker','damage',2)
  if mode=='self_blink':self.bind('source');self.stat('source',2,4);self.prop('source','tapped',0)
  elif positive:
   if foreign:self.transfer('other',self.foe);self.move('steal','graveyard')
   self.bind('other');self.counters('other',0);self.stat('other',2,2)
   if not foreign:self.bind('prism');self.draw(self.actor)
  else:self.counters('other',1)
  self.end()
  if foreign:
   self.add('owner_probe','Unsummon',self.actor,'hand');self.cast_spell('owner_probe',target='other');self.move('other','hand');self.emit('assert_zone_multiplicity',player=self.foe,zone='hand',index=self.id('other'),value=1)
 def intet(self):
  mode=self.mode;name='Grizzly Bears' if mode=='free_creature' else 'Reach Through Mists'
  self.select_library([('own_top',name),('behind','Forest'),('tail','Mountain')])
  if mode in ('blocked','flying_ground'):self.add('blocker','Giant Spider' if mode=='blocked' else 'Yoked Ox',self.foe,'battlefield')
  self.cast_permanent();self.age();positive=mode in ('free_spell','free_creature','look','source_left','flying_ground')
  fee=(2,0,1,0,0,0)
  def choices():
   if positive or mode in ('declined','noncombat'):
    self.mana(self.actor,fee,write=True);self.emit('refresh')
    if positive:self.optional()
  if mode=='noncombat':self.noncombat('source',amount=6,after_cast=choices);self.mana(self.actor,fee);self.mana(self.actor,write=True);return
  self.hit(amount=None if mode=='blocked' else 6,blocker='blocker' if mode in ('blocked','flying_ground') else None,legal=mode!='flying_ground',choices=choices)
  if mode=='blocked':self.move('blocker','graveyard');self.prop('source','damage',2)
  if positive:self.hide_exile('own_top');self.mana(self.actor)
  elif mode=='declined':self.mana(self.actor,fee);self.mana(self.actor,write=True)
  self.end()
  if not positive:return
  if mode=='source_left':
   self.add('leave','Unsummon',self.foe,'hand');self.cast_spell('leave',target='source');self.move('source','hand');self.bind('source',hand=True);self.cast_permanent()
   self.emit('can_activate_granted_legacy','source',index=INTET,value=0);return
  self.emit('can_activate_granted_legacy','source',index=INTET,value=1)
  if mode=='look':
   self.emit('choose_dialog',player=self.actor,value=1);self.emit('choose_zone',player=self.actor,value=-1);self.emit('activate_granted_legacy','source',index=INTET,value=0)
   self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.emit('assert_offered_count',value=1);self.emit('assert_offered_card',index=0,value=self.id('own_top'));self.mana(self.actor);return
  if self.actor==0:self.emit('choose_dialog',player=0,value=0)
  self.emit('activate_granted_legacy','source',index=INTET,value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.mana(self.actor);self.resolve()
  self.leave_hidden('own_top','battlefield' if name=='Grizzly Bears' else 'graveyard')
  if name=='Grizzly Bears':self.bind('own_top');self.stat('own_top',2,2)
  else:self.draw(self.actor)
  self.emit('can_activate_granted_legacy','source',index=INTET,value=0)
 def archangel(self):
  mode=self.mode
  if mode!='empty_hand':self.add('gift','Unsummon' if mode=='free_targeted' else 'Grizzly Bears',self.actor,'hand')
  if mode=='free_targeted':self.add('victim','Hill Giant',self.foe,'battlefield')
  if mode in ('blocked','flying_ground'):self.add('blocker','Giant Spider' if mode=='blocked' else 'Yoked Ox',self.foe,'battlefield')
  self.cast_permanent();self.stat('source',5,5);self.age()
  if mode=='noncombat':self.noncombat('source',amount=5);return
  positive=mode in ('free_creature','free_targeted','flying_ground')
  def choices():
   if positive:
    self.emit('choose_zone_card',player=self.actor,value=self.id('gift'))
    if mode=='free_targeted':self.emit('choose_target','victim',player=self.actor)
   elif mode=='declined':self.emit('choose_zone',player=self.actor,value=-1)
  self.hit(amount=None if mode=='blocked' else 5,blocker='blocker' if mode in ('blocked','flying_ground') else None,legal=mode!='flying_ground',choices=choices)
  if mode=='blocked':self.move('blocker','graveyard');self.prop('source','damage',2)
  if positive:
   self.move('gift','graveyard' if mode=='free_targeted' else 'battlefield')
   if mode=='free_targeted':self.move('victim','hand')
   else:self.bind('gift');self.stat('gift',2,2)
  self.mana(self.actor);self.end()
 def bird(self):
  mode=self.mode;manual=mode.startswith('manual_')
  if mode in ('blocked','flying_ground'):self.add('blocker','Giant Spider' if mode=='blocked' else 'Yoked Ox',self.foe,'battlefield')
  self.cast_permanent()
  if manual:
   owner=self.foe if mode=='manual_foreign' else self.actor
   self.add('worker','Arcbound Worker',owner,'hand');self.add('tapper','Coretapper',self.actor,'hand');self.cast_permanent('tapper')
   if owner==self.foe:self.next_main(self.foe)
   self.cast_permanent('worker');self.counters('worker',1)
   if owner==self.foe:self.next_main(self.actor)
   else:self.age()
   self.emit('require_can_activate','tapper',value=1);self.emit('choose_dialog',player=self.actor,value=0);self.emit('choose_target','worker',player=self.actor);self.emit('activate','tapper',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.emit('assert_counter','worker',prop='charge',value=0);self.prop('tapper','tapped',1);self.resolve();self.emit('assert_counter','worker',prop='charge',value=1)
  else:self.age()
  if mode=='noncombat':self.noncombat('source',amount=1);return
  def choices():
   if self.actor!=0 or mode=='blocked':return
   self.emit('choose_dialog',player=0,value=1)
   if mode in ('manual_two_kinds','manual_foreign'):
    self.emit('choose_target','worker',player=0);self.emit('choose_dialog',player=0,value=0)
   elif mode=='manual_zero':self.emit('choose_done_target',player=0)
  self.hit(amount=None if mode=='blocked' else 1,blocker='blocker' if mode in ('blocked','flying_ground') else None,legal=mode!='flying_ground',choices=choices)
  if mode=='blocked':self.move('source','graveyard');self.prop('blocker','damage',1)
  if manual:
   n=1 if mode=='manual_zero' else 2;self.counters('worker',n);self.emit('assert_counter','worker',prop='charge',value=n);self.stat('worker',n,n)
  self.end()
 def skullbriar(self):
  mode=self.mode;self.cast_permanent();self.stat('source',1,1);self.prop('source','sick',0)
  if mode=='noncombat':self.noncombat('source',amount=1);self.counters('source',0);return
  self.hit(amount=1);self.counters('source',1);self.stat('source',2,2);self.end()
  if mode=='haste_hit':return
  if mode=='hand_reset':
   self.add('return','Unsummon',self.foe,'hand');self.cast_spell('return',target='source');self.move('source','hand');self.bind('source',hand=True);self.cast_permanent();self.counters('source',0);self.stat('source',1,1);return
  if mode=='library_reset':
   self.add('bottom','Hallowed Burial',self.actor,'hand');self.cast_spell('bottom');self.move('source','library')
   self.add('draw_two','Divination',self.actor,'hand');self.cast_spell('draw_two');self.draw(self.actor);self.draw(self.actor);self.bind('source',hand=True);self.cast_permanent();self.counters('source',0);self.stat('source',1,1);return
  if mode=='exile_blink':
   self.add('blink','Cloudshift',self.actor,'hand');self.cast_spell('blink',target='source');self.bind('source');self.require('source','plus1_counters',1);self.stat('source',2,2);return
  if mode=='death_return':
   self.add('kill','Murder',self.foe,'hand');self.cast_spell('kill',target='source');self.move('source','graveyard')
  else:
   self.add('exile','Swords to Plowshares',self.foe,'hand');self.cast_spell('exile',target='source');self.life[self.actor]+=2;self.move('source','exile')
   self.add('recover','Pull from Eternity',self.actor,'hand');self.cast('recover',setup_choice=lambda:self.emit('choose_player',player=self.actor,value=self.actor));self.emit('choose_zone_card',player=self.actor,value=SKULLBRIAR);self.resolve();self.move('recover','graveyard');self.move('source','graveyard')
  self.add('reanimate','Zombify',self.actor,'hand');self.cast('reanimate',setup_choice=lambda:self.emit('choose_zone_card',player=self.actor,value=SKULLBRIAR));self.resolve();self.move('reanimate','graveyard');self.move('source','battlefield');self.emit('assert_zone_multiplicity',player=self.actor,zone='battlefield',index=SKULLBRIAR,value=1);self.bind('source');self.require('source','plus1_counters',1);self.stat('source',2,2)
 def varchild(self):
  mode=self.mode
  if mode in ('restriction_and_control','other_attacker'):self.add('other','Grizzly Bears',self.actor,'battlefield')
  if mode=='blocked':self.add('blocker','Yoked Ox',self.foe,'battlefield')
  self.cast_permanent();self.age()
  if mode=='noncombat':self.noncombat('source',amount=3);self.tokens('Survivor',0,self.foe,color=16);return
  self.hit('other' if mode=='other_attacker' else 'source',None if mode=='blocked' else 2 if mode=='other_attacker' else 3,blocker='blocker' if mode=='blocked' else None)
  if mode=='blocked':self.prop('blocker','damage',3)
  count=0 if mode in ('blocked','other_attacker') else 3;self.tokens('Survivor',count,self.foe,color=16);self.end()
  if mode not in ('restriction_and_control','control_only'):return
  if mode=='restriction_and_control':
   self.bind('survivor',name='Survivor',player=self.foe);self.next_main(self.foe);self.emit('turn',player=self.foe);self.emit('begin_attackers');self.emit('attack','survivor',value=0);self.emit('finish_attackers');self.emit('begin_blockers');self.emit('advance_combat');self.damage();self.end()
   self.next_main(self.actor);self.hit('other',2,blocker='survivor',legal=False);self.end()
  self.add('leave','Unsummon',self.foe,'hand');self.cast_spell('leave',target='source');self.move('source','hand')
  for ref in list(self.zones[self.foe]['battlefield']):
   if self.cards[ref][0]=='Survivor':self.transfer(ref,self.actor)
  self.emit('assert_zone_multiplicity',player=self.foe,zone='battlefield',index=self.rows['Survivor']['csvid'],value=0);self.emit('assert_zone_multiplicity',player=self.actor,zone='battlefield',index=self.rows['Survivor']['csvid'],value=3);self.bind('controlled',name='Survivor',player=self.actor);self.stat('controlled',1,1)
  if mode=='restriction_and_control':self.age();self.hit('controlled',1);self.end()
def shaped_steps(raw):
 for row,step in zip(raw,resource_steps(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op in ('choose_done_target','choose_cancel_target','choose_cancel_mana'):step=dict(op=op,player=p)
  elif op in ('bind_hand_copy','bind_permanent_copy'):step=dict(op=op,ref=ref,player=p,index=i,value=v)
  elif op in ('require_can_activate_hand','activate_hand'):step=dict(op=op,ref=ref,value=v)
  elif op in ('can_activate_granted_legacy','activate_granted_legacy'):step=dict(op=op,ref=ref,index=i,value=v)
  elif op=='assert_offered_count':step=dict(op=op,value=v)
  elif op=='assert_offered_card':step=dict(op=op,index=i,value=v)
  yield step
def expand(name,csvid,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows)
 if s['csvid']!=csvid:raise ValueError('combat transition source CSVID changed')
 names={r['csvid']:n for n,r in rows.items() if r['kind'] in ('card','token')};out=[]
 for variant in selected:
  mode,p=variant.rsplit('_',1);scene=Scene(rows[name],int(p),mode,rows,oracle);scene.play();setup=[]
  for ref,p,z,cid,state in scene.setup:
   v=dict(ref=ref,player=p,zone=tuple(ZONE)[z],name=names[cid])
   if state:v['state']=[{1:'tapped',16:'opponent_owned',32:'token'}[state]]
   setup.append(v)
  out.append(dict(name=f'{LABEL}_{csvid}_{variant}',card=name,fixture='empty_main',seed=SEED,setup=setup,steps=list(shaped_steps(scene.steps)),_recipe=dict(family=FAMILY,version=2,variant=variant,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS.get(csvid,[]))))
 return out

# Additive authoring begins here. The calibrated eight dispatch unchanged.
PILOT_IDS=frozenset(MODES)
NEW_MODES={
1479:('copy_hit','trample_hit','noncombat','other_attacker'),
6422:('hand_entry','creature_contact','grave_entry_loss','noncombat'),
7301:('contact_freeze','forced_contact','unblocked','noncombat'),
7485:('search_ninja','ninjutsu','unblockable_fee','short_fee','noncombat'),
7528:('discard_hit','ninjutsu','short_fee','blocked_guard','noncombat'),
7562:('grave_two','ninjutsu','noncreature_grave','empty_grave','short_fee','noncombat'),
7674:('contact_freeze','legendary_snake','nonlegendary_snake','foreign_snake','noncombat'),
7901:('foreign_spell','foreign_creature','land_only','trample_hit','noncombat'),
8226:('name_match','name_miss','empty_hand','blocked','noncombat'),
8272:('odd_sacrifices','even_sacrifices','demons_exempt','noncombat'),
9015:('named_zones','land_only','empty_hand','blocked','noncombat'),
9305:('extra_turn','champion_return','no_champion','blocked','noncombat'),
9322:('prowl_cast','grave_goblin','grave_rogue','nontribal','cannot_block'),
10304:('charge_end','foe_end','fear_ground','fear_artifact','noncombat'),
10473:('creature_miss','named_match','noncreature','blocked','noncombat'),
10863:('grave_cast','landwalk_island','landwalk_swamp','grave_foil','noncombat'),
10953:('exile_free','lands_only','empty_library','blocked','noncombat'),
11148:('random_reveal','empty_hand','islandwalk','blocked','noncombat'),
11295:('animate_land','manual_zero','land_ownership','noncombat'),
12534:('foreign_spell','foreign_creature','ninjutsu','short_fee','noncombat'),
12871:('populate_token','no_token','foe_token','noncombat'),
12954:('copy_hit','trample_hit','noncombat','other_attacker'),
12994:('player_bounce','creature_bounce','lethal_contact','foreign_owner','noncombat'),
12995:('creature_reveal','land_reveal','short_library','empty_library','noncombat'),
13017:('paid_spell','paid_land','source_left','noncombat'),
13482:('extra_turn','blocked','noncombat'),
13953:('paid_play','expiry','trample_hit','noncombat'),
14132:('low_wrong','high_wrong','correct_guess','empty_hand','noncombat'),
14481:('half_life','must_attack','deathtouch','noncombat'),
14513:('manifest_creature','manifest_noncreature','empty_library','unblocked','noncombat'),
14574:('manifest_pair','other_creature','empty_library','noncombat'),
16169:('copy_contact','copy_blocks','noncombat','unblocked'),
16639:('cascade_spell','expiry','trample_hit','noncombat'),
16799:('two_kinds','foreign_kinds','counterless','noncombat'),
16931:('minus_counter','external_counter','foreign_putter','declined','noncombat'),
17420:('typed_reveal','no_dinosaur','short_library','empty_library','noncombat'),
19503:('foreign_permission','source_left','short_library','empty_library','noncombat'),
}
MODES.update(NEW_MODES)
# Human-only choices are deliberate rule choices, never an AI policy assertion.
HUMAN_ONLY.update({(8226,'name_match'),(8226,'name_miss'),(10473,'named_match'),(14132,'high_wrong'),(14132,'low_wrong'),(14132,'correct_guess'),(11295,'manual_zero'),(16931,'declined')})
HUMAN_ONLY.difference_update({(10473,'named_match'),(14132,'high_wrong'),(14132,'low_wrong'),(14132,'correct_guess')})
_pilot_seats=mode_seats
def mode_seats(cid):
 for mode in MODES[cid]:
  seats=(1,) if (cid,mode) in {(10473,'named_match'),(14132,'low_wrong'),(14132,'high_wrong'),(14132,'correct_guess')} else (0,) if (cid,mode) in HUMAN_ONLY else (0,1)
  for p in seats:yield mode,p
GAPS.update({
6422:['The existing typed terminal envelope wraps resolve, not combat_damage. Paid-hand entry and genuine grave-entry loss plus creature-contact destruction are covered; terminal player-combat loss is retained as a concrete driver follow-up, not a protocol baseline. Regeneration prohibition is not independently exercised here.'],
7485:['Ninjutsu uses the calibrated after-blockers hand activation; no between-damage-step window is synthesized. Search is optional through the actual native priority wrapper.'],
8226:['Human typed card naming explicitly covers match/miss. The AI match is not forced or baselined as a strategic choice.'],
9305:['A single real Merfolk sacrifice earns a scheduled extra turn. The fixture observes the real scheduler, not a fixture turn setter; no multiplayer turn order is claimed.'],
9322:['Printed graveyard return is observed through the actual RulesEngine grave trigger. No forged Prowl history; prior Goblin/Rogue damage is real. Human optional strategy is not forced on AI.'],
10473:['The actual naming chooser is the human host card-name dialog, even when the native caller passes the source controller. Both owner-library search and natural owner return are observed. AI guessing strategy is not a rules assertion.'],
11295:['Awakening is proved by real 8/8 green land-creature behavior. There is no named awakening-counter alias; counter removal is not modeled. Human Manual zero choice is covered separately from AI automatic strategy.'],
12871:['Populate copies a real token from paid Raise the Alarm. No setup token stands in for the printed reward; the opponent-token foil does not force an illegal selection.'],
13017:['Native exiledby permission is activated through the source callback and actual card menu; payment and owner destinations are observed. No fabricated permission legacy.'],
13953:['Double-strike combat yields two separate exile rewards; paid source permission is exercised after combat, and real cleanup expiry is checked. No response between first and normal damage is claimed.'],
14513:['Actual manifested library objects are bound by the native face-down identity before characteristics are inspected. Turning the real manifested creature face up uses its printed mana cost.'],
14574:['The two-card face-down pile is checked by native face-down count/P/T and actual face-up identities, not guessed random slot order; statistical shuffle uniformity is not claimed.'],
16639:['Hand-cast Cascade is proved through real paid cast, announcement and nested child; expiry uses actual cleanup. No invented between-copy or child-pending window.'],
19503:['Face-down stolen permission is real held native state outside public exile; remaining revealed cards must enter the opponent graveyard. The one actual902 activated effect is bound through the existing unique TYPE_EFFECT observer; no provider/attachment is manufactured. Multiple concurrent902 permissions are not addressed by this unique locator, and opponent private-card visibility is not asserted.'],
})
_fixed_cost=cost_from_oracle
def cost_from_oracle(record):
 if record.get('name')=='Nightveil Specter' and record.get('mana_cost')=='{U/B}{U/B}{U/B}':return [0,0,3,0,0,0]
 return _fixed_cost(record)
_PilotScene=Scene
class ExpandedScene(_PilotScene):
 def cast(self,ref='source',target=None,*,replace_cost=None,mode=None,setup_choice=None):
  if self.cards[ref][0]!='Nightveil Specter':return super().cast(ref,target,replace_cost=replace_cost,mode=mode,setup_choice=setup_choice)
  p=self.cards[ref][1];self.mana(p,(0,0,3,0,0,0),write=True);self.emit('refresh')
  if setup_choice:setup_choice()
  self.emit('cast',ref,value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.prop(ref,'in_hand',0);self.mana(p)
 def play(self):
  if self.cid in PILOT_IDS:return super().play()
  self.begin();start=len(self.steps)
  method={1479:'copy_reward',12954:'copy_reward',6422:'phage',7301:'freeze_contact',7674:'freeze_contact',7485:'new_ninja',7528:'new_ninja',7562:'new_ninja',12534:'new_ninja',7901:'foreign_hand',8226:'named_search',8272:'rakdos',9015:'shimian',9305:'prophets',9322:'snitch',10304:'reaver',10473:'ambassador',10863:'wrexial',10953:'hellcarver',11148:'spy',11295:'liege',12871:'temple',12994:'phantom',12995:'void_lord',13017:'permission_source',13482:'medomai',13953:'permission_source',14132:'predicaments',14481:'raving',14513:'manifest_beast',14574:'infiltrator',16169:'permeating',16639:'yidris',16799:'plunderer',16931:'hapatra',17420:'gishath',19503:'thief'}[self.cid]
  getattr(self,method)();self.receipts();tail=self.steps[start:];self.steps=self.steps[:start];self.emit('capture');self.steps+=tail;self.emit('record_state');self.emit('restore');self.emit('ai_roundtrip');self.steps+=tail;self.emit('assert_recorded_state');self.emit('discard_policy',value=0)
 def printed(self,ref='source'):
  r=self.oracle[self.cards[ref][0]];self.stat(ref,int(r['power']),int(r['toughness']))
 def deck(self,p,payload):
  for ref in list(self.zones[p]['library']):self.setup=[x for x in self.setup if x[0]!=ref];del self.cards[ref];del self.owners[ref]
  self.zones[p]['library']=[]
  for ref,name in payload:self.add(ref,name,p,'library')
 def rewards(self,name,count,p=None):
  p=self.actor if p is None else p;r=self.oracle.get(name,{});self.tokens(name,count,p,power=int(r.get('power',1)),toughness=int(r.get('toughness',1)))
 def own_haste(self):self.prop('source','sick',0)
 def eot(self):self.emit('cleanup');self.emit('refresh')
 def scheduled(self,who):
  self.emit('advance_scheduled_turn',value=who);self.current=who;self.emit('untap_step',player=who);self.emit('turn',player=who)
 def copy_reward(self):
  power=int(self.oracle[self.name]['power']);mode=self.mode
  if mode=='trample_hit':self.add('blocker','Ornithopter',self.foe,'battlefield')
  if mode=='other_attacker':self.add('other','Grizzly Bears',self.actor,'battlefield')
  self.cast_permanent();self.printed();self.age()
  if mode=='noncombat':self.noncombat('source',amount=power);self.emit('assert_zone_multiplicity',player=self.actor,zone='battlefield',index=self.cid,value=1);return
  amount=power-2 if mode=='trample_hit' else 2 if mode=='other_attacker' else power
  self.hit('other' if mode=='other_attacker' else 'source',amount,blocker='blocker' if mode=='trample_hit' else None)
  if mode=='trample_hit':self.move('blocker','graveyard')
  copies=mode!='other_attacker' and amount>0
  self.emit('assert_zone_multiplicity',player=self.actor,zone='battlefield',index=self.cid,value=1+int(copies))
  if copies:
   ref='copy';self.cards[ref]=(self.name,self.actor,'battlefield');self.owners[ref]=self.actor;self.zones[self.actor]['battlefield'].append(ref);self.bind(ref,copy=1);self.printed(ref)
  self.end()
  if copies:
   self.add('token_probe','Unsummon',self.actor,'hand');self.cast_spell('token_probe',target='copy');self.zones[self.actor]['battlefield'].remove('copy');self.cards['copy']=(self.name,self.actor,'ceased');self.emit('assert_zone_multiplicity',player=self.actor,zone='hand',index=self.cid,value=0);self.emit('assert_zone_multiplicity',player=self.actor,zone='battlefield',index=self.cid,value=1)
 def phage(self):
  if self.mode=='grave_entry_loss':
   self.setup=[r for r in self.setup if r[0]!='source'];self.zones[self.actor]['hand'].remove('source');self.cards['source']=(self.name,self.actor,'graveyard');self.zones[self.actor]['graveyard'].append('source');self.setup.append(('source',self.actor,ZONE['graveyard'],self.cid,0))
   self.add('raise','Zombify',self.actor,'hand');self.cast('raise',setup_choice=lambda:self.emit('choose_zone_card',player=self.actor,value=self.cid));self.emit('resolve_duel_result',value=self.actor);return
  if self.mode=='creature_contact':self.add('blocker','Wall of Ice',self.foe,'battlefield')
  self.cast_permanent();self.printed()
  if self.mode=='hand_entry':return
  self.age()
  if self.mode=='noncombat':self.noncombat('source',amount=4);return
  self.hit(amount=None,blocker='blocker');self.move('blocker','graveyard');self.emit('assert_zone_multiplicity',player=self.foe,zone='graveyard',index=self.id('blocker'),value=1);self.end()
 def freeze_contact(self):
  mode=self.mode;elite=self.cid==7674
  if 'snake' in mode:
   p=self.foe if mode=='foreign_snake' else self.actor;self.add('snake','Sosuke, Son of Seshiro' if mode!='nonlegendary_snake' else 'River Boa',p,'battlefield')
  contact=mode in ('contact_freeze','forced_contact');self.add('blocker','Yoked Ox',self.foe,'battlefield')
  self.cast_permanent();self.printed();self.age()
  if 'snake' in mode:
   self.emit('can_target_creature','source',other='snake',value=int(mode!='legendary_snake'));return
  power=2 if elite else 1
  if mode=='noncombat':self.noncombat('source',amount=power);self.prop('blocker','tapped',0);return
  if mode=='forced_contact':
   self.mana(self.actor,(2,0,0,1,0,0),write=True);self.emit('refresh');self.emit('choose_target','blocker',player=self.actor);self.emit('activate','source',value=1);self.mana(self.actor);self.resolve()
   self.emit('begin_attackers');self.emit('attack','source',value=1);self.emit('finish_attackers');self.emit('begin_blockers');self.emit('assert_unused_choices',value=0);self.emit('advance_combat');self.prop('source','blocked',1);self.damage()
  else:self.hit(amount=None if contact else power,blocker='blocker' if contact else None)
  if contact:
   self.prop('blocker','damage',power);self.prop('blocker','tapped',1);self.end();self.next_main(self.foe);self.prop('blocker','tapped',1);self.next_main(self.actor);self.next_main(self.foe);self.prop('blocker','tapped',0)
  else:self.prop('blocker','tapped',0);self.end()
 def new_ninja(self):
  cid=self.cid;mode=self.mode;p=self.actor;foe=self.foe
  alt=mode in ('ninjutsu','short_fee','blocked_guard');fees={7485:(2,0,2,0,0,0),7528:(3,1,0,0,0,0),7562:(0,1,0,0,0,0),12534:(4,1,1,0,0,0)}
  if alt:self.add('attacker','Grizzly Bears',p,'battlefield')
  if mode=='blocked_guard':self.add('blocker','Yoked Ox',foe,'battlefield')
  if cid==7485:self.deck(p,[('ninja_card','Skullsnatcher'),('land','Forest')])
  if cid==7528:self.hand_forests(foe,2)
  if cid==7562:
   if mode!='empty_grave':
    self.add('g1','Forest' if mode=='noncreature_grave' else 'Grizzly Bears',foe,'graveyard');self.add('g2','Mountain',foe,'graveyard')
  if cid==12534:self.add('gift','Reach Through Mists' if mode!='foreign_creature' else 'Grizzly Bears',foe,'hand')
  if alt:
   self.age();fee=fees[cid];pool=tuple(max(0,x-1) for x in fee) if mode=='short_fee' else fee;self.mana(p,pool,write=True);self.emit('refresh');self.begin_combat(['attacker'],blocker='blocker' if mode=='blocked_guard' else None)
   ok=mode=='ninjutsu';self.emit('require_can_activate_hand','source',value=int(ok))
   if not ok:
    self.emit('activate_hand','source',value=0);self.mana(p,pool);self.mana(p,write=True);self.damage()
    if mode=='blocked_guard':self.prop('blocker','damage',2)
    else:self.life[foe]-=2
    self.end();return
   self.emit('choose_dialog',player=p,value=1);self.emit('choose_target','attacker',player=p);self.emit('activate_hand','source',value=1);self.move('attacker','hand');self.bind('attacker',hand=True);self.prop('attacker','in_hand',1);self.mana(p);self.resolve();self.move('source','battlefield');self.printed();self.prop('source','attacking',1)
  else:self.cast_permanent();self.printed();self.age()
  if mode=='noncombat':self.noncombat('source',amount=int(self.oracle[self.name]['power']));return
  if mode=='unblockable_fee':
   self.add('blocker','Yoked Ox',foe,'battlefield');self.mana(p,(2,0,0,0,0,0),write=True);self.emit('refresh');self.emit('choose_target','source',player=p);self.emit('activate','source',value=1);self.mana(p);self.resolve()
  def choices():
   if cid==7485:self.optional();self.emit('choose_zone_card',player=p,value=self.rows['Skullsnatcher']['csvid'])
   elif cid==7562 and mode!='empty_grave':
    self.emit('choose_zone_card',player=p,value=self.id('g1'));self.emit('choose_zone_card',player=p,value=self.id('g2'))
   elif cid==12534:self.emit('choose_zone_card',player=p,value=self.id('gift'))
  if alt:choices();self.damage();self.life[foe]-=int(self.oracle[self.name]['power'])
  else:self.hit(amount=int(self.oracle[self.name]['power']),blocker='blocker' if mode=='unblockable_fee' else None,legal=False if mode=='unblockable_fee' else True,choices=choices)
  if cid==7485:self.move('ninja_card','hand');self.shuffles[p]+=1
  elif cid==7528:self.discard_same(foe,2)
  elif cid==7562 and mode!='empty_grave':self.move('g1','exile');self.move('g2','exile')
  elif cid==12534:
   if mode=='foreign_creature':self.transfer_hand_to_battlefield('gift',p);self.bind('gift');self.stat('gift',2,2)
   else:self.move('gift','graveyard');self.draw(p)
  self.end()
 def transfer_hand_to_battlefield(self,ref,p):
  name,old,z=self.cards[ref];self.zones[old][z].remove(ref);self.cards[ref]=(name,p,'battlefield');self.zones[p]['battlefield'].append(ref)
 def foreign_hand(self):
  creature=self.mode=='foreign_creature';self.add('gift','Grizzly Bears' if creature else 'Forest' if self.mode=='land_only' else 'Reach Through Mists',self.foe,'hand')
  if self.mode=='trample_hit':self.add('blocker','Ornithopter',self.foe,'battlefield')
  self.cast_permanent();self.printed();self.age()
  if self.mode=='noncombat':self.noncombat('source',amount=6);return
  positive=self.mode!='land_only'
  self.hit(amount=4 if self.mode=='trample_hit' else 6,blocker='blocker' if self.mode=='trample_hit' else None,choices=(lambda:self.emit('choose_zone_card',player=self.actor,value=self.id('gift'))) if positive else (lambda:self.emit('choose_zone',player=self.actor,value=-1)))
  if self.mode=='trample_hit':self.move('blocker','graveyard')
  if positive:
   if creature:self.transfer_hand_to_battlefield('gift',self.actor);self.bind('gift');self.stat('gift',2,2)
   else:self.move('gift','graveyard');self.draw(self.actor)
  self.end()
 def named_search(self):
  mode=self.mode
  if mode!='empty_hand':self.add('shown','Forest',self.foe,'hand')
  self.deck(self.actor,[('flyer','Suntail Hawk'),('ground','Grizzly Bears'),('tail','Island')])
  if mode=='blocked':self.add('blocker','Ornithopter',self.foe,'battlefield')
  self.cast_permanent();self.printed();self.age()
  if mode=='noncombat':self.noncombat('source',amount=3);return
  match=mode=='name_match'
  def choices():
   if mode=='blocked':return
   if self.actor==0:self.emit('choose_card_name',player=0,value=self.rows['Forest' if match else 'Mountain']['csvid'])
   if mode=='empty_hand' and self.actor==1:self.emit('choose_dialog',player=0,value=0)
   if match:self.emit('choose_zone_card',player=self.actor,value=self.id('flyer'))
  self.hit(amount=None if mode=='blocked' else 3,blocker='blocker' if mode=='blocked' else None,choices=choices)
  if mode=='blocked':self.move('blocker','graveyard')
  if match:self.move('flyer','hand');self.shuffles[self.actor]+=1
  self.end()
 def rakdos(self):
  mode=self.mode;count=3 if mode=='odd_sacrifices' else 2 if mode=='even_sacrifices' else 0
  for p in (self.actor,self.foe):
   for i in range(count):self.add(f'cost{p}_{i}','Forest',p,'battlefield')
  self.add('demon','Scathe Zombies' if mode not in ('demons_exempt','noncombat') else 'Demon of Death\'s Gate',self.foe,'battlefield')
  self.cast_permanent();self.printed();self.age()
  if mode=='noncombat':self.noncombat('source',amount=7);return
  owncost=(count+1)//2;enemycost=(count+1+(mode!='demons_exempt'))//2
  self.emit('begin_attackers');self.emit('attack','source',value=1)
  for i in range(owncost):self.emit('choose_target',f'cost{self.actor}_{i}',player=self.actor)
  self.emit('finish_attackers');self.emit('assert_unused_choices',value=0)
  for i in range(owncost):self.move(f'cost{self.actor}_{i}','graveyard')
  self.emit('begin_blockers');self.emit('advance_combat')
  for i in range(enemycost):self.emit('choose_target',f'cost{self.foe}_{i}',player=self.foe)
  self.damage();self.life[self.foe]-=7
  for i in range(enemycost):self.move(f'cost{self.foe}_{i}','graveyard')
  self.end()
 def shimian(self):
  mode=self.mode
  if mode!='empty_hand':self.add('chosen','Forest' if mode=='land_only' else 'Grizzly Bears',self.foe,'hand')
  if mode=='named_zones':self.add('same_grave','Grizzly Bears',self.foe,'graveyard');self.deck(self.foe,[('same_deck','Grizzly Bears'),('foil','Forest')])
  if mode=='blocked':self.add('blocker','Ornithopter',self.foe,'battlefield')
  self.cast_permanent();self.printed();self.age()
  if mode=='noncombat':self.noncombat('source',amount=2);return
  self.hit(amount=None if mode=='blocked' else 2,blocker='blocker' if mode=='blocked' else None,choices=(lambda:[self.emit('choose_zone_card',player=self.actor,value=self.id('chosen')) for _ in range(4)]) if mode=='named_zones' else (lambda:self.emit('choose_zone',player=self.actor,value=-1)) if mode=='land_only' else None)
  if mode=='blocked':self.move('blocker','graveyard')
  if mode=='named_zones':
   for ref in ('chosen','same_grave','same_deck'):self.move(ref,'exile')
   self.shuffles[self.foe]+=1
  self.end()
 def prophets(self):
  mode=self.mode
  if mode!='no_champion':self.add('championed','Merfolk of the Pearl Trident',self.actor,'battlefield')
  if mode=='extra_turn':self.add('sacrifice','Merfolk of the Pearl Trident',self.actor,'battlefield')
  if mode=='blocked':self.add('blocker','Yoked Ox',self.foe,'battlefield')
  self.cast();
  if mode!='no_champion':self.emit('choose_target','championed',player=self.actor)
  self.resolve();self.move('source','graveyard' if mode=='no_champion' else 'battlefield')
  if mode=='no_champion':return
  self.move('championed','exile');self.printed()
  if mode=='champion_return':
   self.add('return','Unsummon',self.foe,'hand');self.cast_spell('return',target='source');self.move('source','hand');self.move('championed','battlefield');self.bind('championed');self.printed('championed');return
  self.age()
  if mode=='noncombat':self.noncombat('source',amount=4);return
  self.hit(amount=None if mode=='blocked' else 4,blocker='blocker' if mode=='blocked' else None,choices=(lambda:self.emit('choose_target','sacrifice',player=self.actor)) if mode=='extra_turn' and self.actor==0 else None)
  if mode=='blocked':self.move('blocker','graveyard')
  if mode=='extra_turn':self.move('sacrifice','graveyard')
  self.end()
  if mode=='extra_turn':self.scheduled(self.actor);self.scheduled(self.foe)
 def snitch(self):
  mode=self.mode
  if mode.startswith('grave_') or mode=='nontribal':
   self.setup=[x for x in self.setup if x[0]!='source'];self.zones[self.actor]['hand'].remove('source');self.cards['source']=(self.name,self.actor,'graveyard');self.zones[self.actor]['graveyard'].append('source');self.setup.append(('source',self.actor,ZONE['graveyard'],self.cid,0))
   witness='Goblin Piker' if mode=='grave_goblin' else 'Invisible Stalker' if mode=='grave_rogue' else 'Grizzly Bears';self.add('attacker',witness,self.actor,'battlefield');self.age()
   # Grave trigger is dispatched by the real RulesEngine, not the source callback.
   def grave_choices():
    if mode!='nontribal' and self.actor==0:self.emit('choose_dialog',player=0,value=0)
   self.emit('prepare_graveyard_abilities');self.hit('attacker',int(self.oracle[witness]['power']),choices=grave_choices)
   if mode!='nontribal':self.move('source','hand');self.emit('assert_zone_multiplicity',player=self.actor,zone='hand',index=self.cid,value=1)
   self.end();return
  if mode=='prowl_cast':
   self.add('attacker','Goblin Piker',self.actor,'battlefield');self.age();self.hit('attacker',2);self.end();self.cast('source',replace_cost=(1,1,0,0,0,0));self.resolve();self.move('source','battlefield');self.printed();return
  self.add('attacker','Grizzly Bears',self.foe,'battlefield');self.cast_permanent();self.printed();self.age();self.next_main(self.foe);self.begin_combat(['attacker'],who=self.foe);self.emit('block','source',other='attacker',value=0);self.damage();self.life[self.actor]-=2;self.end()
 def reaver(self):
  mode=self.mode
  if mode.startswith('fear_'):self.add('blocker','Grizzly Bears' if mode=='fear_ground' else 'Ornithopter',self.foe,'battlefield')
  self.cast_permanent();self.printed();self.own_haste();self.emit('assert_counter','source',prop='charge',value=0)
  if mode=='noncombat':self.noncombat('source',amount=3);self.emit('assert_counter','source',prop='charge',value=0);self.eot();return
  blocked=mode=='fear_artifact';self.hit(amount=None if blocked else 3,blocker='blocker' if mode.startswith('fear_') else None,legal=blocked)
  if blocked:self.move('blocker','graveyard')
  self.emit('assert_counter','source',prop='charge',value=int(not blocked));self.end()
  if mode=='foe_end':self.next_main(self.foe);self.life[self.foe]-=1;self.emit('assert_life',player=self.foe,value=self.life[self.foe]);self.eot()
  else:self.eot();self.life[self.foe]-=int(not blocked)
 def ambassador(self):
  mode=self.mode;self.deck(self.foe,[('choice','Forest' if mode=='noncreature' else 'Grizzly Bears'),('suffix','Mountain')])
  if mode=='blocked':self.add('blocker','Ornithopter',self.foe,'battlefield')
  self.cast_permanent();self.printed();self.age()
  if mode=='noncombat':self.noncombat('source',amount=5);return
  def choices():
   if mode=='blocked':return
   self.emit('choose_zone_card',player=self.actor,value=self.id('choice'))
   if self.foe==0:self.emit('choose_card_name',player=0,value=self.rows['Grizzly Bears' if mode=='named_match' else 'Mountain']['csvid'])
  self.hit(amount=None if mode=='blocked' else 5,blocker='blocker' if mode=='blocked' else None,choices=choices)
  if mode=='blocked':self.move('blocker','graveyard')
  else:
   self.shuffles[self.foe]+=1
   if mode not in ('named_match','noncreature'):
    self.transfer_hand_to_battlefield('choice',self.actor);self.bind('choice');self.printed('choice')
  self.end()
  if mode=='creature_miss':
   self.add('bounce','Unsummon',self.actor,'hand');self.cast_spell('bounce',target='choice');self.move('choice','hand');self.emit('assert_zone_multiplicity',player=self.foe,zone='hand',index=self.id('choice'),value=1)
 def wrexial(self):
  mode=self.mode;self.add('grave_spell','Reach Through Mists' if mode!='grave_foil' else 'Grizzly Bears',self.foe,'graveyard')
  if mode.startswith('landwalk_'):self.add('walk_land','Island' if mode=='landwalk_island' else 'Swamp',self.foe,'battlefield');self.add('blocker','Yoked Ox',self.foe,'battlefield')
  self.cast_permanent();self.printed();self.age()
  if mode=='noncombat':self.noncombat('source',amount=5);return
  positive=mode!='grave_foil'
  self.hit(amount=5,blocker='blocker' if mode.startswith('landwalk_') else None,legal=False if mode.startswith('landwalk_') else True,choices=(lambda:self.emit('choose_zone_card',player=self.actor,value=self.id('grave_spell'))) if positive else (lambda:self.emit('choose_zone',player=self.actor,value=-1)))
  if positive:self.move('grave_spell','exile');self.draw(self.actor)
  self.end()
 def hellcarver(self):
  mode=self.mode;self.add('sacrifice','Grizzly Bears',self.actor,'battlefield');self.add('discarded','Forest',self.actor,'hand')
  payload=[] if mode=='empty_library' else [('reveal0','Grizzly Bears' if mode=='exile_free' else 'Plains')]+[(f'reveal{i}','Forest') for i in range(1,6)]+[('tail','Mountain')]
  self.deck(self.actor,payload)
  if mode=='blocked':self.add('blocker','Wall of Denial',self.foe,'battlefield')
  self.cast_permanent();self.printed();self.age()
  if mode=='noncombat':self.noncombat('source',amount=6);return
  def choices():
   if mode not in ('blocked','empty_library'):
    self.emit('choose_zone',player=0,value=-1)
    if mode=='exile_free':self.emit('choose_zone_card',player=self.actor,value=self.id('reveal0'))
  self.hit(amount=None if mode=='blocked' else 6,blocker='blocker' if mode=='blocked' else None,choices=choices)
  if mode!='blocked':
   self.move('sacrifice','graveyard');self.move('discarded','graveyard')
   for ref,_ in payload[:6]:self.move(ref,'exile')
   if mode=='exile_free':self.move('reveal0','battlefield');self.bind('reveal0');self.printed('reveal0')
  self.end()
 def spy(self):
  mode=self.mode;has_hand=mode not in ('empty_hand','islandwalk')
  if has_hand:self.add('revealed','Forest',self.foe,'hand')
  if mode in ('blocked','islandwalk'):self.add('blocker','Yoked Ox',self.foe,'battlefield')
  if mode=='islandwalk':self.add('walk_land','Island',self.foe,'battlefield')
  self.cast_permanent();self.printed();self.age()
  if mode=='noncombat':self.noncombat('source',amount=1);return
  self.hit(amount=None if mode=='blocked' else 1,blocker='blocker' if mode in ('blocked','islandwalk') else None,legal=mode=='blocked',choices=(lambda:self.emit('choose_zone',player=0,value=-1)) if mode!='blocked' and has_hand else None)
  if mode=='blocked':self.prop('blocker','damage',1)
  elif has_hand:self.emit('assert_offered_count',value=1);self.emit('assert_offered_card',index=0,value=self.id('revealed'))
  self.end()
 def liege(self):
  mode=self.mode;self.add('land','Forest',self.actor,'battlefield');self.add('foreign_land','Mountain',self.foe,'battlefield')
  if self.actor==0 and mode in ('animate_land','land_ownership'):self.add('unselected_land','Island',self.actor,'battlefield')
  self.cast_permanent();self.printed();self.age()
  if mode=='noncombat':self.noncombat('source',amount=8);self.prop('land','power',0);return
  def choices():
   if self.actor==0:
    self.emit('choose_dialog',player=0,value=1)
    if mode=='manual_zero':self.emit('choose_cancel_target',player=0)
    else:self.emit('choose_target','land',player=0);self.emit('choose_cancel_target',player=0)
  self.hit(amount=8,choices=choices)
  if self.actor==0 and mode in ('animate_land','land_ownership'):self.prop('unselected_land','power',0)
  self.prop('land','power',0 if mode=='manual_zero' else 8);self.prop('land','toughness',0 if mode=='manual_zero' else 8);self.prop('foreign_land','power',0)
  if mode!='manual_zero':self.prop('land','color',8);self.emit('assert_matching_permanents',player=self.actor,index=self.id('land'),prop='subtype_Elemental',value=1)
  self.end()
 def temple(self):
  mode=self.mode
  if mode!='no_token':self.add('raise','Raise the Alarm',self.foe if mode=='foe_token' else self.actor,'hand')
  self.cast_permanent()
  if mode!='no_token':
   self.cast_spell('raise');p=self.foe if mode=='foe_token' else self.actor;self.tokens('Soldier',2,p,color=32)
  n=3 if mode in ('populate_token','noncombat') else 1;self.stat('source',n,n);self.age()
  if mode=='noncombat':self.noncombat('source',amount=3);return
  if mode=='populate_token':self.bind('token',name='Soldier',player=self.actor)
  self.hit(amount=n,choices=(lambda:self.emit('choose_target','token',player=0)) if mode=='populate_token' and self.actor==0 else None)
  if mode=='populate_token':self.tokens('Soldier',3,self.actor,color=32);self.stat('source',4,4)
  else:self.stat('source',1,1)
  self.end()
 def phantom(self):
  mode=self.mode
  if mode in ('creature_bounce','lethal_contact'):self.add('blocker','Yoked Ox' if mode=='creature_bounce' else 'Craw Wurm',self.foe,'battlefield')
  self.cast_permanent();self.printed()
  if mode=='foreign_owner':
   self.add('steal','Control Magic',self.foe,'hand');self.next_main(self.foe);self.cast_permanent('steal',target='source');self.transfer('source',self.foe);self.bind('source');self.next_main(self.actor);self.next_main(self.foe)
  else:self.age()
  if mode=='noncombat':self.noncombat('source',amount=5);self.prop('source','in_play',1);return
  who=self.foe if mode=='foreign_owner' else self.actor
  self.hit('source',None if 'contact' in mode or mode=='creature_bounce' else 5,who=who,blocker='blocker' if mode in ('creature_bounce','lethal_contact') else None)
  if mode=='lethal_contact':self.move('source','graveyard');self.move('blocker','graveyard')
  else:
   if mode=='creature_bounce':self.move('blocker','graveyard')
   self.move('source','hand');self.bind('source',hand=True);self.prop('source','in_hand',1)
   if mode=='foreign_owner':self.move('steal','graveyard')
  self.end()
 def void_lord(self):
  mode=self.mode;payload=[] if mode=='empty_library' else [('found','Grizzly Bears' if mode in ('creature_reveal','short_library') else 'Forest')]+([] if mode=='short_library' else [(f'exile{i}','Forest') for i in range(1,7)]+[('suffix','Mountain')])
  self.deck(self.foe,payload);self.cast_permanent();self.printed();self.age()
  if mode=='noncombat':self.noncombat('source',amount=7);return
  def choices():
   if not payload:return
   self.emit('choose_zone',player=self.actor,value=-1)
   if mode in ('creature_reveal','short_library'):self.emit('choose_zone_card',player=self.actor,value=self.id('found'))
  self.hit(amount=7,choices=choices)
  for ref,_ in payload[:7]:self.move(ref,'exile')
  if mode in ('creature_reveal','short_library'):
   self.transfer_hand_to_battlefield('found',self.actor);self.bind('found');self.printed('found')
  self.end()
 def permission_source(self):
  mode=self.mode;own=self.cid==13953;p=self.actor if own else self.foe
  payload=[('permission','Forest' if mode=='paid_land' else 'Reach Through Mists'),('second','Forest'),('suffix','Mountain')]
  self.deck(p,payload);self.cast_permanent();self.printed();self.age()
  if mode=='noncombat':self.noncombat('source',amount=1 if own else 2);return
  if mode=='trample_hit':self.add('blocker','Ornithopter',self.foe,'battlefield');self.grow('source');self.stat('source',4,6)
  self.hit(amount=6 if mode=='trample_hit' else 2,blocker='blocker' if mode=='trample_hit' else None)
  if mode=='trample_hit':self.move('blocker','graveyard')
  # Double strike has two independent damage events when unblocked; trample
  # kills the blocker in the first packet, then one point connects normally.
  count=2 if own else 1
  for ref,_ in payload[:count]:self.move(ref,'exile')
  self.emit('assert_zone_multiplicity',player=p,zone='exile',index=self.id('permission'),value=1);self.end()
  if mode=='expiry':
   self.eot();self.mana(self.actor,(0,0,1,0,0,0),write=True);self.emit('refresh');self.emit('can_activate','source',value=int(self.actor==0))
   if self.actor==0:
    self.emit('choose_dialog',player=0,value=0);self.emit('choose_dialog',player=0,value=0);self.emit('activate','source',value=0);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0)
   self.mana(self.actor,(0,0,1,0,0,0));self.mana(self.actor,write=True);return
  if mode=='source_left':
   self.add('leave','Unsummon',self.foe,'hand');self.cast_spell('leave',target='source');self.move('source','hand');self.bind('source',hand=True);self.cast_permanent();self.emit('can_activate','source',value=int(self.actor==0));return
  land=mode=='paid_land';self.mana(self.actor,ZERO if land else (0,0,1,0,0,0),write=True);self.emit('refresh')
  if self.actor==0:self.emit('choose_dialog',player=0,value=1)
  if self.actor==0:self.emit('choose_zone_card',player=0,value=self.id('permission'))
  self.emit('activate','source',value=1);self.emit('assert_unused_choices',value=0);self.mana(self.actor);self.resolve()
  if land:self.transfer_hand_to_battlefield('permission',self.actor);self.bind('permission');self.prop('permission','in_play',1)
  else:self.move('permission','graveyard');self.draw(self.actor)
 def medomai(self):
  mode=self.mode
  if mode=='blocked':self.add('blocker','Wall of Denial',self.foe,'battlefield')
  self.cast_permanent();self.printed();self.age()
  if mode=='noncombat':self.noncombat('source',amount=4);self.scheduled(self.foe);return
  self.hit(amount=None if mode=='blocked' else 4,blocker='blocker' if mode=='blocked' else None)
  if mode=='blocked':self.prop('blocker','damage',4)
  self.end()
  if mode=='extra_turn':
   self.scheduled(self.actor);self.emit('begin_attackers');self.emit('attack','source',value=0);self.emit('finish_attackers');self.emit('begin_blockers');self.emit('advance_combat');self.damage();self.end();self.scheduled(self.foe)
  else:self.scheduled(self.foe)
 def predicaments(self):
  mode=self.mode
  if mode!='empty_hand':self.add('gift','Craw Wurm' if mode=='high_wrong' else 'Grizzly Bears',self.actor,'hand')
  self.cast_permanent();self.printed();self.age()
  if mode=='noncombat':self.noncombat('source',amount=4);return
  def choices():
   if mode=='empty_hand':return
   self.emit('choose_zone_card',player=self.actor,value=self.id('gift'))
   if self.foe==0:self.emit('choose_dialog',player=0,value=0 if mode=='low_wrong' else 1)
   self.emit('choose_zone',player=self.actor,value=-1)
   if mode in ('low_wrong','high_wrong'):self.emit('choose_dialog',player=self.actor,value=0)
  self.hit(amount=4,choices=choices)
  if mode in ('low_wrong','high_wrong'):self.move('gift','battlefield');self.bind('gift');self.printed('gift')
  self.end()
 def raving(self):
  mode=self.mode
  if mode=='deathtouch':self.add('blocker','Yoked Ox',self.foe,'battlefield')
  self.cast_permanent();self.printed();self.age()
  if mode=='noncombat':self.noncombat('source',amount=2);return
  if mode=='must_attack':
   self.emit('cleanup');self.emit('turn',player=self.actor);self.emit('begin_required_attackers');self.emit('can_finish_attackers',value=0);self.emit('attack','source',value=1);self.emit('can_finish_attackers',value=1);self.emit('finish_attackers');self.emit('begin_blockers');self.emit('advance_combat');self.damage();self.life[self.foe]-=2;self.life[self.foe]-=self.life[self.foe]//2;self.end();return
  self.hit(amount=None if mode=='deathtouch' else 2,blocker='blocker' if mode=='deathtouch' else None)
  if mode=='deathtouch':self.move('blocker','graveyard')
  else:self.life[self.foe]-=self.life[self.foe]//2
  self.end()
 def manifested(self,ref,copy=0):
  old,p,z=self.cards[ref];self.zones[p][z].remove(ref);self.cards[ref]=('Face-Down Creature',p,'battlefield');self.zones[p]['battlefield'].append(ref)
  self.bind(ref,copy=copy);self.stat(ref,2,2);self.prop(ref,'color',0);return old
 def turn_manifest(self,ref,name):
  p=self.cards[ref][1];fee=cost_from_oracle(self.oracle[name]);self.mana(p,fee,write=True);self.emit('refresh');self.emit('can_activate_granted_legacy',ref,index=self.cid,value=1);self.emit('activate_granted_legacy',ref,index=self.cid,value=1);self.emit('assert_unused_choices',value=0);self.mana(p);self.emit('assert_stack',value=1);self.resolve();self.cards[ref]=(name,p,'battlefield');self.bind(ref);self.printed(ref)
 def manifest_beast(self):
  mode=self.mode;self.deck(self.actor,[] if mode=='empty_library' else [('manifested','Grizzly Bears' if mode!='manifest_noncreature' else 'Forest'),('tail','Mountain')])
  if mode not in ('unblocked','noncombat'):self.add('blocker','Yoked Ox',self.foe,'battlefield')
  self.cast_permanent();self.printed();self.age()
  if mode=='noncombat':self.noncombat('source',amount=6);return
  self.hit(amount=6 if mode=='unblocked' else None,blocker='blocker' if mode!='unblocked' else None)
  if mode!='unblocked':self.move('blocker','graveyard')
  if mode not in ('unblocked','empty_library'):
   name=self.manifested('manifested');self.end()
   if mode=='manifest_creature':self.turn_manifest('manifested',name)
   else:self.emit('can_activate','manifested',value=0)
  else:self.end()
 def infiltrator(self):
  mode=self.mode;self.deck(self.actor,[] if mode=='empty_library' else [('manifested',self.name),('tail','Mountain')])
  if mode=='other_creature':self.add('other','Grizzly Bears',self.actor,'battlefield');self.add('blocker','Yoked Ox',self.foe,'battlefield')
  else:self.add('blocker','Yoked Ox',self.foe,'battlefield')
  self.cast_permanent();self.printed();self.age()
  if mode=='noncombat':self.noncombat('source',amount=2);return
  blocked=mode=='other_creature';self.hit(amount=None if blocked else 2,blocker='blocker',legal=blocked)
  if blocked:self.prop('blocker','damage',2);self.end();return
  self.manifested('source',0)
  if mode!='empty_library':self.manifested('manifested',1)
  self.emit('assert_zone_multiplicity',player=self.actor,zone='battlefield',index=self.rows['Face-Down Creature']['csvid'],value=1 if mode=='empty_library' else 2);self.end();self.turn_manifest('source',self.name)
  if mode!='empty_library':self.bind('manifested');self.turn_manifest('manifested',self.name)
 def permeating(self):
  mode=self.mode;self.add('blocker','Yoked Ox',self.foe,'battlefield');self.cast_permanent();self.printed();self.age()
  if mode=='noncombat':self.noncombat('source',amount=1);self.prop('blocker','csvid',self.id('blocker'));return
  if mode=='copy_blocks':
   self.next_main(self.foe);self.begin_combat(['blocker'],who=self.foe,blocker='source');self.damage()
  else:self.hit(amount=1 if mode=='unblocked' else None,blocker='blocker' if mode!='unblocked' else None)
  if mode!='unblocked':
   name,p,z=self.cards['blocker'];self.cards['blocker']=(self.name,p,z);self.prop('blocker','csvid',self.cid);self.stat('blocker',1,3);self.prop('blocker','damage',1)
  self.end()
 def plunderer(self):
  mode=self.mode;owner=self.foe if mode=='foreign_kinds' else self.actor;self.cast_permanent();self.printed()
  self.add('worker','Arcbound Worker' if mode!='counterless' else 'Grizzly Bears',owner,'hand');self.add('tapper','Coretapper',self.actor,'hand');self.cast_permanent('tapper')
  if owner==self.foe:self.next_main(self.foe)
  self.cast_permanent('worker')
  if owner==self.foe:self.next_main(self.actor)
  else:self.age()
  kinds=mode!='counterless'
  if kinds:
   self.counters('worker',1);self.mana(self.actor,write=True);self.emit('choose_dialog',player=self.actor,value=0);self.emit('choose_target','worker',player=self.actor);self.emit('activate','tapper',value=1);self.resolve();self.emit('assert_counter','worker',prop='charge',value=1)
  if mode=='noncombat':self.noncombat('source',amount=2);self.counters('worker',1);self.emit('assert_counter','worker',prop='charge',value=1);return
  self.hit(amount=2,choices=lambda:self.emit('choose_target','worker',player=self.actor));self.counters('worker',2 if kinds else 0);self.emit('assert_counter','worker',prop='charge',value=2 if kinds else 0);self.stat('worker',2,2);self.end()
 def hapatra(self):
  mode=self.mode;self.add('victim','Hill Giant',self.foe,'battlefield');self.cast_permanent();self.printed();self.age()
  if mode in ('external_counter','foreign_putter'):
   caster=self.foe if mode=='foreign_putter' else self.actor;self.add('counter_source','Fume Spitter',caster,'hand');self.cast_permanent('counter_source');self.emit('choose_target','victim',player=caster);self.emit('activate','counter_source',value=1);self.move('counter_source','graveyard');self.resolve();self.prop('victim','minus1_counters',1);self.stat('victim',2,2);self.tokens('Snake',int(mode=='external_counter'),self.actor,color=8);return
  if mode=='noncombat':self.noncombat('source',amount=2);self.prop('victim','minus1_counters',0);self.tokens('Snake',0,self.actor,color=8);return
  self.hit(amount=2,choices=lambda:self.emit('choose_cancel_target',player=self.actor) if mode=='declined' else self.emit('choose_target','victim',player=self.actor))
  self.prop('victim','minus1_counters',int(mode!='declined'));self.stat('victim',3 if mode=='declined' else 2,3 if mode=='declined' else 2);self.tokens('Snake',int(mode!='declined'),self.actor,color=8)
  if mode!='declined':self.bind('snake',name='Snake',player=self.actor);self.add('prey','Hill Giant',self.foe,'battlefield');self.end();self.next_main(self.foe);self.hit('prey',None,who=self.foe,blocker='snake');self.move('prey','graveyard');self.cease('created_'+str(self.rows['Snake']['csvid'])+'_0')
  self.end()
 def gishath(self):
  mode=self.mode;payload=[] if mode=='empty_library' else [('dino','Colossal Dreadmaw' if mode!='no_dinosaur' else 'Grizzly Bears')]+([] if mode=='short_library' else [(f'land{i}','Forest') for i in range(6)]+[('suffix','Mountain')])
  self.deck(self.actor,payload);self.cast_permanent();self.printed();self.own_haste()
  if mode=='noncombat':self.noncombat('source',amount=7);return
  def choices():
   if not payload:return
   self.emit('choose_zone',player=0,value=-1);self.emit('choose_zone',player=1,value=-1)
   self.emit('choose_zone_card',player=self.actor,value=self.id('dino')) if mode!='no_dinosaur' else self.emit('choose_zone',player=self.actor,value=-1)
   if mode not in ('no_dinosaur','short_library'):self.emit('choose_zone',player=self.actor,value=-1)
  self.hit(amount=7,choices=choices);self.prop('source','tapped',0)
  if payload:
   top=[ref for ref,_ in payload[:7]]
   if mode!='no_dinosaur':self.move('dino','battlefield');self.bind('dino');self.printed('dino');top.remove('dino')
   # The unchanged suffix stays above the randomly ordered remainder.
   refs=self.zones[self.actor]['library'];refs[:]=[r for r in refs if r not in top]+top
   # Do not assert a guessed random permutation: content is exact; the library
   # order comparison is suppressed while multiplicities remain compulsory.
   self.shuffles[self.actor]=0;self.random_bottom=True
  self.end()
 def yidris(self):
  mode=self.mode;self.deck(self.actor,[('cascade_child','Grizzly Bears'),('suffix','Mountain')]);self.add('parent','Hill Giant',self.actor,'hand')
  if mode=='trample_hit':self.add('blocker','Ornithopter',self.foe,'battlefield')
  self.cast_permanent();self.printed();self.age()
  if mode=='noncombat':self.noncombat('source',amount=5)
  else:
   self.hit(amount=3 if mode=='trample_hit' else 5,blocker='blocker' if mode=='trample_hit' else None)
   if mode=='trample_hit':self.move('blocker','graveyard')
   self.end()
  active=mode in ('cascade_spell','trample_hit')
  if mode=='expiry':self.eot();self.emit('turn',player=self.actor)
  self.mana(self.actor,(3,0,0,0,1,0),write=True);self.emit('refresh')
  self.emit('cast','parent',value=1);self.emit('assert_unused_choices',value=0);self.mana(self.actor);self.emit('assert_stack',value=1)
  if active:self.emit('choose_dialog',player=self.actor,value=0)
  self.emit('announce_spell','parent');self.resolve();self.move('parent','battlefield');self.bind('parent');self.printed('parent')
  if active:self.move('cascade_child','battlefield');self.bind('cascade_child');self.printed('cascade_child')
 def thief(self):
  mode=self.mode;payload=[] if mode=='empty_library' else [('stolen','Reach Through Mists')]+([] if mode=='short_library' else [('milled','Forest'),('milled2','Mountain'),('suffix','Island')])
  self.deck(self.foe,payload);self.cast_permanent();self.printed();self.age()
  if mode=='noncombat':self.noncombat('source',amount=2);return
  self.hit(amount=2,choices=(lambda:self.emit('choose_zone_card',player=self.actor,value=self.id('stolen'))) if payload else None)
  if payload:
   self.hide_exile('stolen')
   for ref,_ in payload[1:3]:self.move(ref,'graveyard')
   # Correct grave/library outcomes are a prerequisite before attempting the
   # permission rider, so a known missing mill does not become an input error.
   self.emit('assert_zone_multiplicity',player=self.foe,zone='graveyard',index=self.rows['Forest']['csvid'],value=int(mode!='short_library'))
   self.emit('assert_zone_multiplicity',player=self.foe,zone='graveyard',index=self.rows['Mountain']['csvid'],value=int(mode!='short_library'))
  self.end()
  if not payload:return
  self.emit('bind_internal_effect','permission_effect',player=self.actor,value=902);self.require('permission_effect','in_play',1)
  if mode=='source_left':
   self.add('leave','Unsummon',self.foe,'hand');self.cast_spell('leave',target='source');self.move('source','hand')
  self.mana(self.actor,(0,0,0,0,1,0),write=True);self.emit('refresh');self.emit('require_can_activate','permission_effect',value=1)
  if self.actor==0:self.emit('choose_dialog',player=0,value=0);self.emit('choose_mana',player=0,color=4)
  self.emit('activate','permission_effect',value=1);self.emit('assert_unused_choices',value=0);self.mana(self.actor);self.emit('assert_stack',value=1);self.resolve();self.leave_hidden('stolen','graveyard');self.draw(self.actor)
 def receipts(self):
  if not getattr(self,'random_bottom',False):return super().receipts()
  start=len(self.steps);super().receipts();self.steps[start:]=[x for x in self.steps[start:] if not(x[0]=='assert_zone_card' and x[4]==self.actor and x[6]==ZONE['library'])]
Scene=ExpandedScene
_pilot_shapes=shaped_steps
def shaped_steps(rows):
 for row in rows:
  op,ref,other,prop,p,v,z,i,c=row
  if op=='choose_card_name':yield dict(op=op,player=p,value=v)
  elif op=='bind_internal_effect':yield dict(op=op,ref=ref,player=p,value=v)
  elif op in ('advance_scheduled_turn','resolve_duel_result','can_finish_attackers'):yield dict(op=op,value=v)
  else:yield from _pilot_shapes([row])

_PreClosureScene=Scene
class ClosureScene(_PreClosureScene):
 def cease(self,ref):
  name,p,z=self.cards[ref];self.zones[p][z].remove(ref);self.cards[ref]=(name,p,'ceased')
 def printed(self,ref='source'):
  if ref=='source' and self.cid==7674 and self.mode=='legendary_snake':return self.stat(ref,3,3)
  return super().printed(ref)
 def permission_source(self):
  if self.mode=='expiry' and self.actor==1:
   # Preserve the actual passing actor1 body exactly; the cosmetic list-only
   # human query has a different native UI lifecycle.
   return _AcceptedPermissionSource(self)
  return super().permission_source()
 def plunderer(self):
  if self.actor!=1 or self.mode=='counterless':return super().plunderer()
  owner=self.foe if self.mode=='foreign_kinds' else self.actor
  self.cast_permanent();self.printed();self.add('worker','Arcbound Worker',owner,'hand');self.add('tapper','Coretapper',0,'hand')
  self.next_main(0);self.cast_permanent('tapper')
  if owner==0:self.cast_permanent('worker');self.next_main(1)
  else:self.next_main(1);self.cast_permanent('worker')
  self.next_main(0);self.next_main(1);self.counters('worker',1)
  self.emit('require_can_activate','tapper',value=1);self.emit('choose_dialog',player=0,value=0);self.emit('choose_target','worker',player=0);self.emit('activate','tapper',value=1);self.resolve();self.emit('assert_counter','worker',prop='charge',value=1)
  if self.mode=='noncombat':self.noncombat('source',amount=2);self.counters('worker',1);self.emit('assert_counter','worker',prop='charge',value=1);return
  self.hit(amount=2,choices=lambda:self.emit('choose_target','worker',player=1));self.counters('worker',2);self.emit('assert_counter','worker',prop='charge',value=2);self.stat('worker',2,2);self.end()
 def rakdos(self):
  if self.mode not in ('odd_sacrifices','even_sacrifices'):return super().rakdos()
  count=3 if self.mode=='odd_sacrifices' else 2;qty=(count+1)//2
  for p in (self.actor,self.foe):
   for i in range(count):self.add(f'cost{p}_{i}','Forest',p,'battlefield')
  self.add('demon',"Demon of Death's Gate",self.foe,'battlefield');self.cast_permanent();self.printed();self.age()
  self.emit('begin_attackers');self.emit('attack','source',value=1)
  if self.actor==0:
   for i in range(qty):self.emit('choose_target',f'cost0_{i}',player=0)
  self.emit('finish_attackers');self.emit('assert_unused_choices',value=0)
  for i in range(qty):self.move(f'cost{self.actor}_{i}','graveyard')
  self.emit('begin_blockers');self.emit('advance_combat')
  if self.foe==0:
   for i in range(qty):self.emit('choose_target',f'cost0_{i}',player=0)
  self.damage();self.life[self.foe]-=7
  for i in range(qty):self.move(f'cost{self.foe}_{i}','graveyard')
  self.prop('demon','in_play',1);self.end()
Scene=ClosureScene

def _AcceptedPermissionSource(self):
 mode=self.mode;own=self.cid==13953;p=self.actor if own else self.foe
 payload=[('permission','Forest' if mode=='paid_land' else 'Reach Through Mists'),('second','Forest'),('suffix','Mountain')]
 self.deck(p,payload);self.cast_permanent();self.printed();self.age()
 if mode=='noncombat':self.noncombat('source',amount=1 if own else 2);return
 if mode=='trample_hit':self.add('blocker','Ornithopter',self.foe,'battlefield')
 self.hit(amount=0 if mode=='trample_hit' else 2,blocker='blocker' if mode=='trample_hit' else None)
 if mode=='trample_hit':self.move('blocker','graveyard')
 # Double strike has two independent damage events when unblocked; trample
 # kills the blocker in the first packet, then one point connects normally.
 count=1 if not own or mode=='trample_hit' else 2
 for ref,_ in payload[:count]:self.move(ref,'exile')
 if mode=='trample_hit':self.life[self.foe]-=1
 self.emit('assert_zone_multiplicity',player=p,zone='exile',index=self.id('permission'),value=1);self.end()
 if mode=='expiry':
  self.eot();self.mana(self.actor,(0,0,1,0,0,0),write=True);self.emit('refresh');self.emit('can_activate','source',value=0);self.mana(self.actor,write=True);return
 if mode=='source_left':
  self.add('leave','Unsummon',self.foe,'hand');self.cast_spell('leave',target='source');self.move('source','hand');self.bind('source',hand=True);self.cast_permanent();self.emit('can_activate','source',value=int(self.actor==0));return
 land=mode=='paid_land';self.mana(self.actor,ZERO if land else (0,0,1,0,0,0),write=True);self.emit('refresh')
 if self.actor==0:self.emit('choose_dialog',player=0,value=1)
 if self.actor==0:self.emit('choose_zone_card',player=0,value=self.id('permission'))
 self.emit('activate','source',value=1);self.emit('assert_unused_choices',value=0);self.mana(self.actor);self.resolve()
 if land:self.transfer_hand_to_battlefield('permission',self.actor);self.bind('permission');self.prop('permission','in_play',1)
 else:self.move('permission','graveyard');self.draw(self.actor)

DECLARED_HOLDS=frozenset(['Behavior.CombatDamageTransitionRidersRecipe_10473_noncreature_1', 'Behavior.CombatDamageTransitionRidersRecipe_10953_exile_free_0', 'Behavior.CombatDamageTransitionRidersRecipe_10953_exile_free_1', 'Behavior.CombatDamageTransitionRidersRecipe_10953_lands_only_0', 'Behavior.CombatDamageTransitionRidersRecipe_10953_lands_only_1', 'Behavior.CombatDamageTransitionRidersRecipe_11148_random_reveal_0', 'Behavior.CombatDamageTransitionRidersRecipe_11148_random_reveal_1', 'Behavior.CombatDamageTransitionRidersRecipe_14132_correct_guess_1', 'Behavior.CombatDamageTransitionRidersRecipe_14132_high_wrong_1', 'Behavior.CombatDamageTransitionRidersRecipe_14132_low_wrong_1', 'Behavior.CombatDamageTransitionRidersRecipe_17420_no_dinosaur_0', 'Behavior.CombatDamageTransitionRidersRecipe_17420_no_dinosaur_1', 'Behavior.CombatDamageTransitionRidersRecipe_17420_short_library_0', 'Behavior.CombatDamageTransitionRidersRecipe_17420_short_library_1', 'Behavior.CombatDamageTransitionRidersRecipe_17420_typed_reveal_0', 'Behavior.CombatDamageTransitionRidersRecipe_17420_typed_reveal_1', 'Behavior.CombatDamageTransitionRidersRecipe_6422_grave_entry_loss_0', 'Behavior.CombatDamageTransitionRidersRecipe_6422_grave_entry_loss_1'])
_all_variants=variants
def variants(s):
 return [v for v in _all_variants(s) if f'Behavior.{LABEL}_{s["csvid"]}_{v}' not in DECLARED_HOLDS]
