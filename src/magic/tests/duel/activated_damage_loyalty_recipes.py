"""Whole pinned planeswalker modes through paid loyalty and actual turn buildup."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import json
from upkeep_mandatory_payments_recipes import PaidBoard,ZONES,ZERO
from death_counter_trigger_recipes import exact
from recipes import cost_from_oracle
AJANI,CHANDRA,KOTH,UGIN,SORIN=9910,9095,11289,14646,15963
FAMILY='activated_damage_loyalty'
PREFIX='ActivatedDamageLoyaltyRecipe'
SEED=9004
SOURCES={AJANI:'shards_of_alara.c',CHANDRA:'lorwyn.c',KOTH:'scars_of_mirrodin.c',UGIN:'fate_reforged.c',SORIN:'shadows_over_innistrad.c'}
MODES={
 AJANI:('lock_foe','lock_own','lock_ready','helix_player','helix_creature','lands_foe','lands_own'),
 CHANDRA:('ping_player','ping_walker','x_lethal','x_nonlethal','x_zero','ultimate'),
 KOTH:('animate_own','animate_foe','mana','emblem_player','emblem_creature'),
 UGIN:('damage_player','damage_creature','exile_two','exile_zero','ultimate_empty','ultimate_two','ultimate_seven'),
 SORIN:('reveal_land','reveal_spell','reveal_x','x_creature','x_walker','x_zero','tokens_own_high','tokens_foe_high')}
HUMAN_ONLY={(CHANDRA,'x_nonlethal'),(CHANDRA,'x_zero'),(SORIN,'x_creature'),(SORIN,'x_walker'),(SORIN,'x_zero'),
            (UGIN,'exile_two'),(UGIN,'exile_zero'),(UGIN,'ultimate_two'),(UGIN,'ultimate_seven')}
CONTROLS=((AJANI,'lock_foe',0),(AJANI,'lands_foe',1),(CHANDRA,'x_lethal',0),(CHANDRA,'ultimate',1),
 (KOTH,'animate_foe',0),(KOTH,'emblem_creature',1),(UGIN,'exile_two',0),(UGIN,'ultimate_empty',1),
 (SORIN,'x_walker',0),(SORIN,'tokens_foe_high',1))
BEAR,WALL,PINGER='Grizzly Bears','Dazzling Ramparts','Prodigal Sorcerer'
FOREST,ISLAND,MOUNTAIN='Forest','Island','Mountain'
BOLT,JACE,DREAMS='Lightning Bolt','Jace Beleren','Underworld Dreams'
VAMPIRE='Vampire Knight'
GAPS={
 str(KOTH):['An actual created internal Koth emblem is bound by identity and activated through its real callback. Chosen Mountain tap costs, recipients and effects are asserted. This bridge does not establish logical Mountain stack/damage-source attribution.'],
 str(CHANDRA):['Human0 covers chosen nonlethal X and legal X0. The automated callback provides no number input; its unoffered discretionary-X controls are held, not forced or treated as rules failures. The matching lethal target2/2 control uses its native chosen2.'],
 str(SORIN):['Human0 covers all selected X quantities, creature/planeswalker targets and X0. Automated discretionary X branches are held; no fake number input or AI-strategy baseline is authored.'],
 str(UGIN):['Human0 covers colored-MV exile X0/X2 and actual optional two/seven permanent placement. The automated X/placement choices have no independently offered choice protocol and are held. Both actors exercise damage and the exact seven-card draw with no eligible hand permanent.'],
}


class Board(PaidBoard):
 def __init__(self,*args):
  super().__init__(*args);self.loyalty=int(self.oracle[self.name]['loyalty']);self.current=self.owner;self.animated=set();self.token_count=0
 def resolve(self):
  self.emit('resolve');self.emit('refresh');self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed');self.emit('assert_stack',value=0)
 def counter(self,ref,value):self.emit('assert_counter',ref=ref,prop='loyalty',value=value)
 def state(self,owner_pool=ZERO):
  self.emit('assert_unused_choices',value=0)
  if self.objects['source']['zone']=='battlefield':self.counter('source',self.loyalty)
  super().state(owner_pool)
 def start(self):self.begin_source();self.complete_source();self.state()
 def mode_intent(self,label):self.emit('choose_activation_mode',ref='source',player=self.owner,prop=label,value=1)
 def activate_mode(self,label,delta,*,target=None,player_target=None,number=None):
  self.emit('can_activate',ref='source',value=1);self.mode_intent(label)
  if target:self.emit('choose_target',ref=target,player=self.owner)
  if player_target is not None:self.emit('choose_player',player=self.owner,value=player_target)
  if number is not None and self.owner==0:self.emit('choose_number',player=0,value=number)
  if self.csvid==SORIN and label=='Reveal & damage' and self.owner==0:self.emit('choose_dialog',player=0,value=0) # real DLG_MSG reveal OK
  self.emit('activate',ref='source',value=1);self.emit('require_activation_mode',value=1);self.emit('assert_stack',value=1)
  self.loyalty+=delta
  if self.loyalty:
   self.counter('source',self.loyalty)
  else:
   self.move('source','graveyard');self.observe('source','in_play',0)
  self.mana('assert_mana',self.owner)
  self.resolve()
  if self.objects['source']['zone']=='battlefield':self.emit('can_activate',ref='source',value=0)
 def advance(self):
  self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.animated.clear()
 def next_own(self):
  self.advance();self.advance();self.emit('turn',player=self.owner);self.state()
 def next_for(self,actor):
  self.advance()
  if self.current!=actor:self.advance()
 def paid(self,ref,*,actor=None,target=None,player_target=None,permanent=False,existing=False):
  actor=self.owner if actor is None else actor
  if not existing:self.fund(actor,self.cost(ref))
  if target:self.emit('choose_target',ref=target,player=actor)
  if player_target is not None:self.emit('choose_player',player=actor,value=player_target)
  self.emit('cast',ref=ref,value=1);self.emit('assert_stack',value=1);self.mana('assert_mana',actor);self.resolve()
  self.move(ref,'battlefield' if permanent else 'graveyard')
 def tap_pinger(self,ref,actor):
  self.emit('choose_player',player=actor,value=1-actor);self.emit('activate',ref=ref,value=1);self.resolve();self.life[1-actor]-=1;self.observe(ref,'tapped',1)
 def ajani(self):
  lock=self.mode.startswith('lock_')
  actor=self.owner if self.mode=='lock_own' else self.foe
  self.add('permanent',FOREST if self.mode=='lock_ready' or self.mode.startswith('lands_') else PINGER,actor,'battlefield')
  if self.mode=='helix_creature':self.add('victim',BEAR,self.foe,'battlefield')
  if self.mode.startswith('lands_'):
   for ref,name,seat in (('own_land',FOREST,self.owner),('foe_basic',ISLAND,self.foe),('foe_dual','Tundra',self.foe),('immune','Darksteel Citadel',self.foe)):
    self.add(ref,name,seat,'battlefield')
  self.start()
  if lock:
   if self.mode!='lock_ready':self.tap_pinger('permanent',actor)
   self.activate_mode('Lock down card',1,target='permanent');self.observe('permanent','tapped',int(self.mode!='lock_ready'));self.state()
   self.next_for(actor);self.observe('permanent','tapped',int(self.mode!='lock_ready'));self.state()
   self.next_for(actor);self.observe('permanent','tapped',0);self.state();return
  if self.mode.startswith('helix_'):
   self.activate_mode('Lightning Helix',-2,target='victim' if self.mode=='helix_creature' else None,player_target=self.foe if self.mode=='helix_player' else None)
   self.life[self.owner]+=3
   if self.mode=='helix_player':self.life[self.foe]-=3
   else:self.move('victim','graveyard')
   self.state();return
  for _ in range(4):self.activate_mode('Lock down card',1,target='own_land');self.state();self.next_own()
  victim=self.owner if self.mode=='lands_own' else self.foe
  self.activate_mode('Nuke lands',-7,player_target=victim)
  for ref,obj in list(self.objects.items()):
   if obj['player']==victim and obj['zone']=='battlefield' and 'Land' in self.oracle[obj['name']]['type_line'] and ref!='immune':self.move(ref,'graveyard')
  self.observe('immune','in_play',1);self.state()
 def chandra(self):
  if self.mode=='ping_walker':self.add('walker',JACE,self.foe,'battlefield')
  if self.mode.startswith('x_'):self.add('victim',WALL if self.mode=='x_nonlethal' else BEAR,self.foe,'battlefield')
  if self.mode=='ultimate':
   self.add('victim',BEAR,self.foe,'battlefield');self.add('wall',WALL,self.foe,'battlefield');self.add('own',BEAR,self.owner,'battlefield')
  self.start()
  if self.mode.startswith('ping_'):
   self.activate_mode('1 damage',1,target='walker' if self.mode=='ping_walker' else None,player_target=self.foe if self.mode=='ping_player' else None)
   if self.mode=='ping_walker':self.counter('walker',2)
   else:self.life[self.foe]-=1
   self.state();return
  if self.mode.startswith('x_'):
   amount=0 if self.mode=='x_zero' else 3 if self.mode=='x_nonlethal' else 2
   self.activate_mode('Damage a creature',-amount,target='victim',number=amount)
   if amount==2:self.move('victim','graveyard')
   else:self.observe('victim','damage',amount)
   self.state();return
  for _ in range(2):self.activate_mode('1 damage',1,player_target=self.foe);self.life[self.foe]-=1;self.state();self.next_own()
  self.activate_mode('10 damage',-8,player_target=self.foe);self.life[self.foe]-=10
  self.move('victim','graveyard');self.move('wall','graveyard');self.state()
 def animate_mountain(self,ref):
  self.activate_mode('Animate a land',1,target=ref);self.animated.add(ref)
  self.observe(ref,'tapped',0);self.observe(ref,'power',4);self.observe(ref,'toughness',4)
  for prop,value in (('color',16),('subtype_Elemental',1)):
   self.emit('assert_matching_permanents',player=self.objects[ref]['player'],index=self.rows[self.objects[ref]['name']]['csvid'],prop=prop,value=value)
  self.state()
 def koth(self):
  self.add('mountain',MOUNTAIN,self.owner,'battlefield');self.add('wrong',FOREST,self.owner,'battlefield');self.add('foe_mountain',MOUNTAIN,self.foe,'battlefield')
  if self.mode.startswith('animate_'):self.add('bolt',BOLT,self.owner if self.mode=='animate_own' else self.foe,'hand');self.add('probe','Murder',self.owner,'hand')
  if self.mode=='mana':self.add('bolt',BOLT,self.owner,'hand');self.add('dual','Volcanic Island',self.owner,'battlefield');self.add('second',MOUNTAIN,self.owner,'battlefield');self.add('spend','Seismic Assault',self.owner,'hand')
  if self.mode=='emblem_creature':self.add('victim',WALL,self.foe,'battlefield')
  self.start()
  if self.mode.startswith('animate_'):
   ref='mountain' if self.mode=='animate_own' else 'foe_mountain';actor=self.objects[ref]['player']
   self.emit('activate',ref=ref,value=1);self.mana('assert_mana',actor,[0,0,0,0,1,0]);self.paid('bolt',actor=actor,player_target=1-actor,existing=True);self.life[1-actor]-=3
   self.observe(ref,'tapped',1);self.animate_mountain(ref);self.emit('can_target_creature',ref='probe',other=ref,value=1)
   self.advance();self.emit('can_target_creature',ref='probe',other=ref,value=0);self.state();return
  if self.mode=='mana':
   self.emit('activate',ref='mountain',value=1);self.mana('assert_mana',self.owner,[0,0,0,0,1,0]);self.paid('bolt',player_target=self.foe,existing=True);self.life[self.foe]-=3;self.observe('mountain','tapped',1)
   self.activate_mode('Produce mana',-2);self.state([0,0,0,0,3,0]);self.paid('spend',permanent=True,existing=True);self.state();return
  for _ in range(2):self.animate_mountain('mountain');self.next_own()
  self.activate_mode('Emblem',-5)
  self.emit('bind_internal_effect',ref='emblem',player=self.owner,value=11290)
  self.emit('can_activate',ref='emblem',value=1)
  self.emit('choose_target',ref='mountain',player=self.owner)
  if self.mode=='emblem_creature':self.emit('choose_target',ref='victim',player=self.owner)
  else:self.emit('choose_player',player=self.owner,value=self.foe)
  self.emit('activate',ref='emblem',value=1);self.emit('assert_stack',value=1);self.observe('mountain','tapped',1);self.resolve()
  if self.mode=='emblem_creature':self.observe('victim','damage',1)
  else:self.life[self.foe]-=1
  # With the only own Mountain now tapped, neither a Forest nor an opposing
  # Mountain pays the printed controlled-Mountain cost.
  self.emit('can_activate',ref='emblem',value=0);self.state()
 def ugin(self):
  ultimate=self.mode.startswith('ultimate_')
  if ultimate:
   amount=2 if self.mode=='ultimate_two' else 7 if self.mode=='ultimate_seven' else 0
   self.deck(self.owner,(FOREST,)*amount+('Reach Through Mists',)*(7-amount)+(ISLAND,MOUNTAIN,FOREST))
  else:
   self.add('victim',BEAR,self.foe,'battlefield')
  if self.mode.startswith('exile_'):
   self.add('own_bear',BEAR,self.owner,'battlefield');self.add('above','Hill Giant',self.foe,'battlefield');self.add('colorless','Darksteel Relic',self.owner,'battlefield');self.add('arbor','Dryad Arbor',self.foe,'battlefield');self.add('land',FOREST,self.owner,'battlefield')
  self.start()
  if self.mode.startswith('damage_'):
   self.activate_mode('3 damage to creature or player',2,target='victim' if self.mode=='damage_creature' else None,player_target=self.foe if self.mode=='damage_player' else None)
   if self.mode=='damage_creature':self.move('victim','graveyard')
   else:self.life[self.foe]-=3
   self.state();return
  if self.mode.startswith('exile_'):
   amount=2 if self.mode=='exile_two' else 0
   self.activate_mode('Exile permanents',-amount,number=amount)
   self.move('arbor','exile')
   if amount==2:self.move('victim','exile');self.move('own_bear','exile')
   self.state();return
  for _ in range(2):self.activate_mode('3 damage to creature or player',2,player_target=self.foe);self.life[self.foe]-=3;self.state();self.next_own()
  self.emit('can_activate',ref='source',value=1);self.mode_intent('Ultimatum');self.emit('activate',ref='source',value=1);self.emit('require_activation_mode',value=1);self.loyalty-=10;self.counter('source',self.loyalty)
  amount=2 if self.mode=='ultimate_two' else 7 if self.mode=='ultimate_seven' else 0
  for _ in range(amount):self.emit('choose_zone_card',player=self.owner,value=self.rows[FOREST]['csvid'])
  self.resolve();self.life[self.owner]+=7;self.draw(self.owner,7)
  for i in range(amount):self.move(f'library_{self.owner}_{i}','battlefield')
  self.emit('can_activate',ref='source',value=0);self.state()
 def sorin(self):
  tokens=self.mode.startswith('tokens_')
  if self.mode in ('reveal_land','reveal_spell','reveal_x'):
   top=FOREST if self.mode=='reveal_land' else 'Murder' if self.mode=='reveal_spell' else 'Fireball'
   self.deck(self.owner,(top,ISLAND,MOUNTAIN));self.add('draw_observer',DREAMS,self.foe,'battlefield')
  if self.mode in ('x_creature','x_zero'):self.add('victim',BEAR,self.foe,'battlefield')
  if self.mode=='x_walker':self.add('victim',JACE,self.foe,'battlefield')
  if tokens:
   self.deck(self.owner,(FOREST,FOREST,FOREST,ISLAND,MOUNTAIN));self.add('gain',"Chaplain's Blessing" if self.mode=='tokens_own_high' else "Whitesun's Passage",self.owner if self.mode=='tokens_own_high' else self.foe,'hand')
   self.add('vampire_witness','Vampiric Fury',self.owner,'hand');self.add('combat_blocker',BEAR,self.foe,'battlefield')
  self.start()
  if self.mode.startswith('reveal_'):
   self.activate_mode('Reveal & damage',1);self.draw(self.owner,1)
   self.life[self.foe]-=0 if self.mode=='reveal_land' else 3 if self.mode=='reveal_spell' else 1
   self.state();return
  if self.mode.startswith('x_'):
   amount=0 if self.mode=='x_zero' else 3 if self.mode=='x_walker' else 2
   self.activate_mode('Damage creature or pwalker',-amount,target='victim',number=amount)
   self.life[self.owner]+=amount
   if amount:self.move('victim','graveyard')
   else:self.observe('victim','damage',0)
   self.state();return
  actor=self.owner if self.mode=='tokens_own_high' else self.foe
  self.paid('gain',actor=actor);self.life[actor]+=5;self.state()
  for _ in range(3):self.activate_mode('Reveal & damage',1);self.draw(self.owner,1);self.state();self.next_own()
  self.activate_mode('Make Vampire Knights',-9)
  self.token_count=max(self.life)
  for i in range(self.token_count):
   ref=f'vampire_{i}';self.objects[ref]=dict(name=VAMPIRE,player=self.owner,zone='battlefield')
  self.emit('bind_permanent_copy',ref='vampire',player=self.owner,value=self.rows[VAMPIRE]['csvid'])
  for prop,value in (('token',1),('color',2),('subtype_Knight',1),('power',1),('toughness',1)):
   self.emit('assert_matching_permanents',player=self.owner,index=self.rows[VAMPIRE]['csvid'],prop=prop,value=value)
  self.state();self.next_own()
  # Base 1/1 Knight/color/count receipts above precede the real Vampire-only
  # spell. Its printed +2/+0 proves the otherwise-unavailable Vampire subtype.
  self.paid('vampire_witness')
  self.emit('assert_matching_permanents',player=self.owner,index=self.rows[VAMPIRE]['csvid'],prop='power',value=3)
  self.emit('assert_matching_permanents',player=self.owner,index=self.rows[VAMPIRE]['csvid'],prop='toughness',value=1)
  self.emit('bind_permanent_copy',ref='vampire_blocked',player=self.owner,value=self.rows[VAMPIRE]['csvid'],index=1)
  self.emit('begin_attackers')
  for ref in ('vampire','vampire_blocked'):self.emit('attack',ref=ref,value=1)
  self.emit('finish_attackers');self.resolve();self.emit('begin_blockers')
  self.emit('block',ref='combat_blocker',other='vampire_blocked',value=1)
  self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.emit('end_combat')
  # First strike kills the 2/2 Bear before its retaliation; lifelink gains3
  # from each Vampire while only the unblocked creature damages the player.
  self.move('combat_blocker','graveyard');self.life[self.foe]-=3;self.life[self.owner]+=6
  self.observe('vampire_blocked','in_play',1);self.observe('vampire_blocked','damage',0);self.state()
  self.advance()
  for prop,value in (('power',1),('toughness',1)):
   self.emit('assert_matching_permanents',player=self.owner,index=self.rows[VAMPIRE]['csvid'],prop=prop,value=value)
  self.state()
 def run(self):
  for actor in (0,1):self.mana('set_mana',actor)
  self.emit('present_ai_dialogs',value=1)
  {AJANI:self.ajani,CHANDRA:self.chandra,KOTH:self.koth,UGIN:self.ugin,SORIN:self.sorin}[self.csvid]()
  if self.mode==MODES[self.csvid][0] and self.owner==0:
   run=list(self.steps);blank=('', '', '', 0, 0, 0, 0, 0)
   self.steps=[('capture',*blank),*run,('record_state',*blank),('restore',*blank),*run,('assert_recorded_state',*blank)]


ABLAZE,PYROMASTER,FIREBRAND,BOLAS,MARKOV=10520,13272,11790,10180,10668
PYROGENIUS,TORCH,GODPHARAOH,SAMUT,ANGRATH,RAL=16315,16316,17181,17214,18153,19467
PILOTS=set(MODES)
FOLLOWERS={
 ABLAZE:('red_player','red_creature','nonred','empty','wheel','ultimate','ultimate_decline'),
 PYROMASTER:('ping_player','ping_creature','exile_play','exile_expiry','ultimate'),
 FIREBRAND:('ping_player','ping_creature','copy_next','copy_expiry','ultimate','ultimate_zero'),
 BOLAS:('destroy_foe','destroy_own','destroy_indestructible','steal','ultimate','ultimate_short'),
 MARKOV:('damage_player','damage_creature','life_ten','ultimate'),
 PYROGENIUS:('damage_player','damage_creature','ultimate_player','ultimate_walker'),
 TORCH:('exile_land','exile_decline','exile_cast','mana','damage_creature','emblem_spell','emblem_creature','emblem_opponent'),
 GODPHARAOH:('steal_cast','steal_expiry','hand_two','damage_player','damage_creature','damage_walker','ultimate'),
 SAMUT:('double_strike','zero_targets','damage_one','damage_split','tutor_two','tutor_decline'),
 ANGRATH:('damage_player','damage_walker','return_pirate','ultimate'),
 RAL:('look_first','look_second','look_short','damage_mixed','damage_foe_only','emblem_spell','emblem_creature'),
}
SOURCES.update({ABLAZE:'zendikar.c',PYROMASTER:'m14.c',FIREBRAND:'m12.c',BOLAS:'conflux.c',MARKOV:'zendikar.c',
 PYROGENIUS:'kaladesh.c',TORCH:'kaladesh.c',GODPHARAOH:'hour_of_devastation.c',SAMUT:'hour_of_devastation.c',
 ANGRATH:'rivals_of_ixalan.c',RAL:'guilds_of_ravnica.c'})
HUMAN_ONLY|={(ABLAZE,'nonred'),(FIREBRAND,'ultimate_zero'),(TORCH,'exile_decline'),(TORCH,'exile_cast'),(SAMUT,'tutor_decline')}
GAPS.update({
 str(ABLAZE):['Actor0 selects an actual nonred discard. Actor1 applies a red-only automated selector with no offered nonred decision; that discretionary selection is held. Ultimate uses real graveyard selection/casting; opportunities to respond between all simultaneously cast spells remain unobserved.'],
 str(PYROMASTER):['The actual optional creature target and one lasting block-denial combat are covered. Visibility of the top-ten reveal is not inferred from zone changes.'],
 str(FIREBRAND):['Human0 covers the legal zero-target ultimate. Actor1 preselects the opposing player before its target dialog, so an unoffered zero-target AI strategy is held. Retargeting the copied spell is not needed for targetless Reach Through Mists.'],
 str(MARKOV):['Actual scheduled-turn, opposing-land tap and ordered hand/library observations preserve Oracle next-turn timing. The current driver has no independent decision-authority observer for who controls the target player; no turn/control flag is seeded.'],
 str(TORCH):['Human0 covers the actual immediate-cast and decline dialog; the engine currently grants a later permission rather than performing the chosen immediate cast. AI discretionary acceptance/decline is held instead of forcing unoffered choices.'],
 str(SAMUT):['The one-target damage control uses two native per-point selections of the same player, expressing one legal two-damage recipient. The split control uses two distinct recipients. Human0 covers optional zero-card search; automated search strategy is not forced.'],
})


class FollowerBoard(Board):
 def act(self,label,delta,*,targets=(),players=(),plans=(),pool=ZERO,zone_actor=None):
  self.emit('can_activate',ref='source',value=1);self.mode_intent(label)
  for kind,v in plans:
   if kind=='target':self.emit('choose_target',ref=v,player=self.owner)
   elif kind=='player':self.emit('choose_player',player=self.owner,value=v)
   elif kind=='zone_card':self.emit('choose_zone_card',player=self.owner if zone_actor is None else zone_actor,value=self.rows[v]['csvid'])
   elif kind=='zone':self.emit('choose_zone',player=self.owner,value=v)
   elif kind=='dialog':self.emit('choose_dialog',player=self.owner,value=v)
   elif kind=='done':self.emit('choose_done_target',player=self.owner)
   elif kind=='cancel':self.emit('choose_cancel_target',player=self.owner)
   else:raise ValueError(kind)
  for target in targets:self.emit('choose_target',ref=target,player=self.owner)
  for player in players:self.emit('choose_player',player=self.owner,value=player)
  self.emit('activate',ref='source',value=1);self.emit('require_activation_mode',value=1);self.emit('assert_stack',value=1)
  self.loyalty+=delta
  if self.loyalty:self.counter('source',self.loyalty)
  else:self.move('source','graveyard');self.observe('source','in_play',0)
  self.mana('assert_mana',self.owner,pool);self.resolve()
  if self.objects['source']['zone']=='battlefield':self.emit('can_activate',ref='source',value=0)
 def spell(self,ref,*,actor=None,player_target=None,trigger_player=None):
  actor=self.owner if actor is None else actor
  self.fund(actor,self.cost(ref))
  if player_target is not None:self.emit('choose_player',player=actor,value=player_target)
  self.emit('cast',ref=ref,value=1);self.emit('assert_stack',value=1);self.mana('assert_mana',actor)
  if trigger_player is not None:self.emit('choose_player',player=self.owner,value=trigger_player)
  self.emit('announce_spell',ref=ref);self.resolve()
  self.move(ref,'graveyard' if any(t in self.oracle[self.objects[ref]['name']]['type_line'] for t in ('Instant','Sorcery')) else 'battlefield')
 def exile_permission(self,csvid,allowed,*,owner=None,use=False):
  owner=self.owner if owner is None else owner
  self.emit('can_play_exiled',player=self.owner,index=csvid,zone=owner+1,value=int(allowed))
  if use:self.emit('play_exiled',player=self.owner,index=csvid,zone=owner+1,value=1);self.resolve()
 def combat(self,attacker,*,blocker=None,block_allowed=True):
  self.emit('begin_attackers');self.emit('attack',ref=attacker,value=1);self.emit('finish_attackers');self.resolve();self.emit('begin_blockers')
  if blocker:self.emit('block',ref=blocker,other=attacker,value=int(block_allowed))
  self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.emit('end_combat')
 def chandra_ablaze(self):
  if self.mode in ('red_player','red_creature','nonred'):self.add('discard',FOREST if self.mode=='nonred' else BOLT,self.owner,'hand')
  if self.mode=='red_creature':self.add('victim',BEAR,self.foe,'battlefield')
  if self.mode=='wheel':
   for i in range(2):self.add(f'own_hand_{i}',FOREST,self.owner,'hand');self.add(f'foe_hand_{i}',ISLAND,self.foe,'hand')
   self.deck(self.owner,(FOREST,)*3+(ISLAND,));self.deck(self.foe,(ISLAND,)*3+(FOREST,))
  if self.mode.startswith('ultimate'):
   self.add('grave_bolt',BOLT,self.owner,'graveyard');self.add('grave_hammer','Volcanic Hammer',self.owner,'graveyard');self.add('wrong_grave','Reach Through Mists',self.owner,'graveyard')
  self.start()
  if self.mode in ('red_player','red_creature','nonred','empty'):
   plans=[('target','victim')] if self.mode=='red_creature' else [('player',self.foe)]
   if self.mode!='empty':plans.append(('zone_card',self.objects['discard']['name']))
   self.act('Discard & damage',1,plans=plans)
   if self.mode!='empty':self.move('discard','graveyard')
   if self.mode=='red_player':self.life[self.foe]-=4
   if self.mode=='red_creature':self.move('victim','graveyard')
   self.state();return
  if self.mode=='wheel':
   # discard() offers only human0 a card selector; the AI uses its real
   # interchangeable-card random discard path. APNAP changes whose hand0 is.
   self.act('All discard & draw 3',-2,plans=[('zone_card',FOREST if self.owner==0 else ISLAND)]*2,zone_actor=0)
   for ref,obj in self.objects.items():
    if obj['zone']=='hand':self.move(ref,'graveyard')
   self.draw(self.owner,3);self.draw(self.foe,3);self.state();return
  for _ in range(2):self.act('Discard & damage',1,players=(self.foe,));self.state();self.next_own()
  plans=[('zone',-1)] if self.mode=='ultimate_decline' else [('zone_card',BOLT),('zone_card','Volcanic Hammer'),('player',self.foe),('player',self.foe)]
  self.act('Play spells from grave',-7,plans=plans)
  if self.mode=='ultimate':self.life[self.foe]-=6
  self.state()
 def chandra_pyromaster(self):
  if self.mode=='ping_creature':self.add('victim',BEAR,self.foe,'battlefield');self.add('attacker',BEAR,self.owner,'battlefield')
  if self.mode.startswith('exile'):self.deck(self.owner,('Reach Through Mists',FOREST,ISLAND))
  if self.mode=='ultimate':self.deck(self.owner,('Reach Through Mists',)+(FOREST,)*9+(ISLAND,)*5)
  self.start()
  if self.mode.startswith('ping'):
   plans=[('player',self.foe)]+([('target','victim')] if self.mode=='ping_creature' else [])
   self.act('Ping player & creature',1,plans=plans);self.life[self.foe]-=1
   if self.mode=='ping_creature':
    self.observe('victim','damage',1);self.combat('attacker',blocker='victim',block_allowed=False);self.life[self.foe]-=2
   self.state();return
  if self.mode.startswith('exile'):
   self.act('Exile top card',0);top=self.library[self.owner][0];self.move(top,'exile');self.state()
   if self.mode=='exile_expiry':self.advance();self.fund(self.owner,[0,0,1,0,0,0]);self.exile_permission(self.rows['Reach Through Mists']['csvid'],False);self.state([0,0,1,0,0,0]);return
   self.fund(self.owner,[0,0,1,0,0,0]);self.exile_permission(self.rows['Reach Through Mists']['csvid'],True,use=True);self.move(top,'graveyard');self.draw(self.owner,1);self.state();return
  for _ in range(3):self.act('Ping player & creature',1,players=(self.foe,));self.life[self.foe]-=1;self.state();self.next_own()
  plans=[('zone',0),('zone_card','Reach Through Mists')]
  self.act('Exile 10 & copy 3 times',-7,plans=plans)
  for ref in list(self.library[self.owner])[:10]:self.move(ref,'exile')
  self.draw(self.owner,3);self.state()
 def chandra_firebrand(self):
  if self.mode=='ping_creature':self.add('victim',BEAR,self.foe,'battlefield')
  if self.mode.startswith('copy'):
   self.add('instant','Reach Through Mists',self.owner,'hand');self.add('second','Reach Through Mists',self.owner,'hand');self.deck(self.owner,(FOREST,)*5)
  if self.mode=='ultimate':
   for i in range(5):self.add(f'wall_{i}',WALL,self.foe,'battlefield')
  self.start()
  if self.mode.startswith('ping'):
   self.act('Ping creature or player',1,targets=('victim',) if self.mode=='ping_creature' else (),players=(self.foe,) if self.mode=='ping_player' else ())
   if self.mode=='ping_creature':self.observe('victim','damage',1)
   else:self.life[self.foe]-=1
   self.state();return
  if self.mode.startswith('copy'):
   self.act('Copy spell',-2);self.state()
   if self.mode=='copy_expiry':self.next_own()
   self.spell('instant');self.draw(self.owner,1 if self.mode=='copy_expiry' else 2);self.state()
   self.spell('second');self.draw(self.owner,1);self.state();return
  for _ in range(3):self.act('Ping creature or player',1,players=(self.foe,));self.life[self.foe]-=1;self.state();self.next_own()
  plans=[('cancel',0)] if self.mode=='ultimate_zero' else ([('player',self.foe)] if self.owner==0 else [])+[('target',f'wall_{i}') for i in range(5)]
  self.act('6 damage to 6 targets',-6,plans=plans)
  if self.mode=='ultimate':
   self.life[self.foe]-=6
   for i in range(5):self.observe(f'wall_{i}','damage',6)
  self.state()
 def nicol_bolas(self):
  if self.mode.startswith('destroy'):
   self.add('victim','Darksteel Relic' if self.mode=='destroy_indestructible' else FOREST,self.owner if self.mode=='destroy_own' else self.foe,'battlefield')
  if self.mode=='steal':self.add('victim',BEAR,self.foe,'battlefield')
  if self.mode.startswith('ultimate'):
   for i in range(2):self.add(f'build_{i}',FOREST,self.owner,'battlefield')
   count=3 if self.mode=='ultimate_short' else 7
   for i in range(count):self.add(f'foe_land_{i}',FOREST,self.foe,'battlefield');self.add(f'foe_hand_{i}',ISLAND,self.foe,'hand')
  self.start()
  if self.mode.startswith('destroy'):
   self.act('Destroy noncreature',3,targets=('victim',))
   if self.mode!='destroy_indestructible':self.move('victim','graveyard')
   self.state();return
  if self.mode=='steal':
   self.act('Gain control',-2,targets=('victim',));self.objects['victim']['player']=self.owner
   self.emit('bind_permanent_copy',ref='victim',player=self.owner,value=self.rows[BEAR]['csvid']);self.observe('victim','power',2);self.state();return
  for i in range(2):self.act('Destroy noncreature',3,targets=(f'build_{i}',));self.move(f'build_{i}','graveyard');self.state();self.next_own()
  self.emit('can_activate',ref='source',value=1);self.mode_intent('7 damage, discard 7, sac 7');self.emit('choose_player',player=self.owner,value=self.foe)
  if self.foe==0:
   for _ in range(count):self.emit('choose_zone_card',player=0,value=self.rows[ISLAND]['csvid'])
   for i in range(count):self.emit('choose_target',ref=f'foe_land_{i}',player=self.foe)
  self.emit('activate',ref='source',value=1);self.emit('require_activation_mode',value=1);self.loyalty-=9;self.counter('source',self.loyalty);self.resolve()
  self.life[self.foe]-=7
  for i in range(count):self.move(f'foe_land_{i}','graveyard');self.move(f'foe_hand_{i}','graveyard')
  self.state()
 def sorin_markov(self):
  if self.mode=='damage_creature':self.add('victim',BEAR,self.foe,'battlefield')
  if self.mode=='ultimate':self.add('foe_land',MOUNTAIN,self.foe,'battlefield');self.deck(self.foe,(FOREST,ISLAND,MOUNTAIN))
  self.start()
  if self.mode.startswith('damage'):
   self.act('Damage & gain life',2,targets=('victim',) if self.mode=='damage_creature' else (),players=(self.foe,) if self.mode=='damage_player' else ())
   self.life[self.owner]+=2
   if self.mode=='damage_creature':self.move('victim','graveyard')
   else:self.life[self.foe]-=2
   self.state();return
  if self.mode=='life_ten':self.act('Set life to 10',-3);self.life[self.foe]=10;self.state();return
  for _ in range(2):self.act('Damage & gain life',2,players=(self.foe,));self.life[self.owner]+=2;self.life[self.foe]-=2;self.state();self.next_own()
  self.act('Mindslaver (approx.)',-7);self.state()
  # This exercises the real scheduled selector. Oracle does not award Sorin's
  # controller an extra turn or tap the target's lands before that next turn.
  self.emit('advance_scheduled_turn',value=self.foe);self.observe('foe_land','tapped',0);self.state()
 def chandra_pyrogenius(self):
  if self.mode=='damage_creature':self.add('victim',BEAR,self.foe,'battlefield')
  if self.mode.startswith('ultimate'):
   self.add('victim',BEAR,self.foe,'battlefield');self.add('wall',WALL,self.foe,'battlefield');self.add('own',BEAR,self.owner,'battlefield')
   if self.mode=='ultimate_walker':self.add('walker',JACE,self.foe,'battlefield')
  self.start()
  if self.mode=='damage_player':self.act('2 damages to opponent',2);self.life[self.foe]-=2;self.state();return
  if self.mode=='damage_creature':self.act('4 damage to target creature',-3,targets=('victim',));self.move('victim','graveyard');self.state();return
  for _ in range(3):self.act('2 damages to opponent',2);self.life[self.foe]-=2;self.state();self.next_own()
  self.act('6 damage to opp and opp creatures',-10,targets=('walker',) if self.mode=='ultimate_walker' else (),players=(self.foe,) if self.mode=='ultimate_player' else ())
  self.move('victim','graveyard');self.observe('wall','damage',6)
  if self.mode=='ultimate_walker':self.move('walker','graveyard')
  else:self.life[self.foe]-=6
  self.state()
 def chandra_torch(self):
  if self.mode.startswith('exile'):
   self.deck(self.owner,(FOREST if self.mode=='exile_land' else 'Reach Through Mists',ISLAND,MOUNTAIN))
  if self.mode=='mana':self.add('spend','Lightning Strike',self.owner,'hand')
  if self.mode=='damage_creature':self.add('victim',BEAR,self.foe,'battlefield')
  if self.mode.startswith('emblem'):
   self.deck(self.owner,(FOREST,)*3+(ISLAND,)*5)
   self.add('trigger',BEAR if self.mode=='emblem_creature' else 'Reach Through Mists',self.foe if self.mode=='emblem_opponent' else self.owner,'hand')
   if self.mode=='emblem_opponent':self.deck(self.foe,(MOUNTAIN,ISLAND))
  self.start()
  if self.mode.startswith('exile'):
   plans=([('dialog',0)] if self.owner==0 else [])+([] if self.mode=='exile_land' else [('dialog',1 if self.mode=='exile_decline' else 0)])
   pool=ZERO if self.mode=='exile_land' else [0,0,1,0,0,0]
   if self.mode!='exile_land':self.fund(self.owner,pool)
   self.act('Exile top card',1,plans=plans,pool=pool);top=self.library[self.owner][0];self.move(top,'exile')
   if self.mode=='exile_cast':self.move(top,'graveyard');self.draw(self.owner,1);self.state()
   else:self.life[self.foe]-=2;self.state(pool)
   return
  if self.mode=='mana':
   self.act('Produce RR',1);self.state([0,0,0,0,2,0])
   # The actual human generic cost UI spends one of the two red mana.
   if self.owner==0:self.emit('choose_mana',player=0,color=4)
   self.paid('spend',player_target=self.foe,existing=True);self.life[self.foe]-=3;self.state();return
  if self.mode=='damage_creature':self.act('4 damage to target creature',-3,targets=('victim',));self.move('victim','graveyard');self.state();return
  for _ in range(3):
   self.act('Exile top card',1,plans=[('dialog',0)] if self.owner==0 else []);self.move(self.library[self.owner][0],'exile');self.life[self.foe]-=2;self.state();self.next_own()
  self.act('Emblem',-7)
  self.spell('trigger',actor=self.foe if self.mode=='emblem_opponent' else self.owner,trigger_player=None if self.mode=='emblem_opponent' else self.foe)
  if self.mode!='emblem_opponent':self.life[self.foe]-=5
  if self.mode!='emblem_creature':self.draw(self.foe if self.mode=='emblem_opponent' else self.owner,1)
  self.state()
 def nicol_god_pharaoh(self):
  if self.mode.startswith('steal'):
   self.deck(self.foe,(FOREST,'Reach Through Mists',ISLAND));self.deck(self.owner,(MOUNTAIN,FOREST))
  if self.mode=='hand_two':
   for i in range(2):self.add(f'foe_hand_{i}',FOREST,self.foe,'hand')
  if self.mode=='damage_creature':self.add('victim',BEAR,self.foe,'battlefield')
  if self.mode=='damage_walker':self.add('victim',JACE,self.foe,'battlefield')
  if self.mode=='ultimate':
   for ref,name,seat in (('foe_bear',BEAR,self.foe),('foe_enchant','Fervor',self.foe),('foe_immune','Darksteel Relic',self.foe),('foe_land',FOREST,self.foe),('own_bear',BEAR,self.owner),('own_enchant','Fervor',self.owner)):self.add(ref,name,seat,'battlefield')
  self.start()
  if self.mode.startswith('steal'):
   self.emit('can_activate',ref='source',value=1);self.mode_intent('Steal a spell');self.emit('choose_player',player=self.owner,value=self.foe)
   for p in (self.owner,self.foe):self.emit('choose_zone',player=p,value=0)
   self.emit('activate',ref='source',value=1);self.emit('require_activation_mode',value=1);self.loyalty+=2;self.counter('source',self.loyalty);self.resolve()
   first,spell=self.library[self.foe][:2];self.move(first,'exile');self.move(spell,'exile');self.state()
   if self.mode=='steal_expiry':self.advance();self.exile_permission(self.rows['Reach Through Mists']['csvid'],False,owner=self.foe);self.state();return
   self.exile_permission(self.rows['Reach Through Mists']['csvid'],True,owner=self.foe,use=True);self.move(spell,'graveyard');self.draw(self.owner,1);self.state();return
  if self.mode=='hand_two':
   self.emit('can_activate',ref='source',value=1);self.mode_intent('Opponents exile from hand')
   for _ in range(2):self.emit('choose_zone_card',player=self.foe,value=self.rows[FOREST]['csvid'])
   self.emit('activate',ref='source',value=1);self.emit('require_activation_mode',value=1);self.loyalty+=1;self.counter('source',self.loyalty);self.resolve()
   for i in range(2):self.move(f'foe_hand_{i}','exile')
   self.state();return
  if self.mode.startswith('damage'):
   self.act('Deal 7 damage',-4,targets=('victim',) if self.mode!='damage_player' else (),players=(self.foe,) if self.mode=='damage_player' else ())
   if self.mode=='damage_player':self.life[self.foe]-=7
   else:self.move('victim','graveyard')
   self.state();return
  for _ in range(5):self.act('Opponents exile from hand',1);self.state();self.next_own()
  self.act('Exile opponents stuff',-12)
  for ref in ('foe_bear','foe_enchant','foe_immune'):self.move(ref,'exile')
  self.state()
 def samut(self):
  if self.mode=='double_strike' or self.mode.startswith('tutor'):self.add('attacker',BEAR,self.owner,'battlefield')
  if self.mode=='damage_split':self.add('victim',BEAR,self.foe,'battlefield')
  if self.mode.startswith('tutor'):self.deck(self.owner,(BEAR,JACE,FOREST,FOREST))
  self.start()
  if self.mode=='double_strike':
   self.act('Give Double Strike',1,targets=('attacker',));self.combat('attacker');self.life[self.foe]-=4;self.state();self.advance();self.advance();self.emit('turn',player=self.owner);self.combat('attacker');self.life[self.foe]-=2;self.state();return
  if self.mode=='zero_targets':self.act('Give Double Strike',1);self.state();return
  if self.mode.startswith('damage'):
   plans=[('player',self.foe),('player',self.foe)] if self.mode=='damage_one' else [('target','victim'),('player',self.foe)]
   self.act('Deal 2 damage',-2,plans=plans);self.life[self.foe]-=2 if self.mode=='damage_one' else 1
   if self.mode=='damage_split':self.observe('victim','damage',1)
   self.state();return
  for _ in range(3):self.act('Give Double Strike',1,targets=('attacker',));self.state();self.next_own()
  plans=[('zone',-1)] if self.mode=='tutor_decline' else [('zone_card',BEAR),('zone_card',JACE)]
  self.act('Tutor Creatures and/or Planeswalkers',-7,plans=plans)
  if self.mode=='tutor_two':
   for ref in list(self.library[self.owner])[:2]:self.move(ref,'battlefield')
   self.emit('bind_permanent_copy',ref='searched_walker',player=self.owner,value=self.rows[JACE]['csvid']);self.counter('searched_walker',3)
  self.emit('assert_shuffle_count',player=self.owner,value=1)
  # Remaining cards are identical Forests; the declined branch deliberately
  # does not assert a post-shuffle order of heterogeneous unchosen cards.
  if self.mode=='tutor_decline':
   saved=self.library[self.owner];self.library[self.owner]=[];self.receipts();self.library[self.owner]=saved
  else:self.state()
 def angrath(self):
  if self.mode in ('damage_player','damage_walker','ultimate'):
   self.add('victim','Hill Giant',self.foe,'battlefield');self.add('wall',WALL,self.foe,'battlefield');self.add('own',BEAR,self.owner,'battlefield')
   if self.mode=='damage_walker':self.add('walker',JACE,self.foe,'battlefield')
   if self.mode=='ultimate':self.add('immune','Darksteel Gargoyle',self.foe,'battlefield')
  if self.mode=='return_pirate':self.add('pirate','Pirate Ship',self.owner,'graveyard');self.add('wrong',BEAR,self.owner,'graveyard');self.add('foreign','Pirate Ship',self.foe,'graveyard');self.add('island_witness',ISLAND,self.owner,'battlefield')
  self.start()
  if self.mode.startswith('damage'):
   self.act('1 damage to opp and opp creatures',2,targets=('walker',) if self.mode=='damage_walker' else (),players=(self.foe,) if self.mode=='damage_player' else ())
   if self.mode=='damage_player':self.life[self.foe]-=1
   else:self.counter('walker',2)
   self.observe('victim','damage',1);self.observe('wall','damage',1);self.observe('own','damage',0);self.state();return
  if self.mode=='return_pirate':
   self.act('Resurrect a Pirate',-3,plans=[('zone_card','Pirate Ship')]);self.move('pirate','battlefield');self.state();return
  for _ in range(3):
   self.act('1 damage to opp and opp creatures',2,players=(self.foe,));self.life[self.foe]-=1;self.state();self.next_own()
  self.act('Wipe creatures & damage',-11)
  self.move('victim','graveyard');self.move('wall','graveyard');self.life[self.foe]-=6;self.observe('immune','in_play',1);self.state()
 def ral(self):
  if self.mode.startswith('look'):self.deck(self.owner,(BEAR,) if self.mode=='look_short' else (BEAR,FOREST,ISLAND))
  if self.mode.startswith('damage'):
   self.add('victim',WALL,self.foe,'battlefield')
   for seat,prefix in ((self.foe,'foe'),(self.owner,'own')):
    if seat==self.owner and self.mode=='damage_foe_only':continue
    for i,(name,zone) in enumerate((('Reach Through Mists','graveyard'),(BOLT,'graveyard'),('Murder','exile'),('Volcanic Hammer','exile'),('Fervor','graveyard'),(BEAR,'exile'))):self.add(f'{prefix}_{i}',name,seat,zone)
  if self.mode.startswith('emblem'):
   self.deck(self.owner,(FOREST,)*6+(ISLAND,)*5);self.add('trigger','Reach Through Mists' if self.mode=='emblem_spell' else BEAR,self.owner,'hand')
  self.start()
  if self.mode.startswith('look'):
   top=list(self.library[self.owner]);chosen=1 if self.mode=='look_second' else 0
   self.act('Check the first two cards of your deck',1,plans=[('zone',chosen)])
   self.move(top[chosen],'hand')
   if len(top)>1:self.move(top[1-chosen],'graveyard')
   self.state();return
  if self.mode.startswith('damage'):
   self.act('Damage target creature',-3,targets=('victim',));self.observe('victim','damage',0 if self.mode=='damage_foe_only' else 4);self.state();return
  for _ in range(3):
   top=list(self.library[self.owner]);self.act('Check the first two cards of your deck',1,plans=[('zone',0)]);self.move(top[0],'hand');self.move(top[1],'graveyard');self.state();self.next_own()
  self.act('Emblem',-8)
  self.spell('trigger',trigger_player=self.foe if self.mode=='emblem_spell' else None)
  if self.mode=='emblem_spell':self.life[self.foe]-=4;self.draw(self.owner,3)
  self.state()
 def run(self):
  for actor in (0,1):self.mana('set_mana',actor)
  self.emit('present_ai_dialogs',value=1)
  {ABLAZE:self.chandra_ablaze,PYROMASTER:self.chandra_pyromaster,FIREBRAND:self.chandra_firebrand,
   BOLAS:self.nicol_bolas,MARKOV:self.sorin_markov,PYROGENIUS:self.chandra_pyrogenius,TORCH:self.chandra_torch,
   GODPHARAOH:self.nicol_god_pharaoh,SAMUT:self.samut,ANGRATH:self.angrath,RAL:self.ral}[self.csvid]()


PROFILE=Path(__file__).with_name('data')/'activated_damage_loyalty_wave9_profiles.json'
PENDING_VARIANTS={str(cid):[mode+'_1' for cid2,mode in sorted(HUMAN_ONLY) if cid==cid2] for cid in SOURCES}

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())

def classify(record,csvid):
 pin=profiles()['sources'].get(record.get('name',''))
 if csvid not in SOURCES or not pin or pin['registry']['csvid']!=csvid or not exact(pin['oracle'],record):
  raise ValueError('complete pinned loyalty card required')
 if record.get('layout')!='normal' or not record.get('loyalty') or 'Planeswalker' not in record.get('type_line',''):
  raise ValueError('normal printed planeswalker required')
 return dict(csvid=csvid,printed_cost=cost_from_oracle(record),starting_loyalty=int(record['loyalty']),
  keywords=record.get('keywords',[]),activated_lines=record['oracle_text'].splitlines())

def variants(shape):
 cid=shape['csvid'];modes=MODES[cid] if cid in PILOTS else FOLLOWERS[cid]
 return [mode+'_'+str(seat) for mode in modes for seat in (0,1) if not(seat==1 and (cid,mode) in HUMAN_ONLY)]

def require_variants(shape,selected):
 if not exact(selected,variants(shape)):raise ValueError('complete loyalty variants required')

def spec(declaration,record):
 pin=profiles()['sources'].get(record.get('name','')) if record else None
 if not pin:raise ValueError('complete pinned loyalty card required')
 shape=classify(record,pin['registry']['csvid'])
 if declaration.get('family')!=FAMILY or type(declaration.get('version')) is not int or declaration['version']!=2 or declaration.get('oracle_text')!=record['oracle_text'] or not exact(declaration.get('params'),shape):
  raise ValueError('complete version2 loyalty recipe required')
 require_variants(shape,declaration.get('variants'));return dict(shape,family=FAMILY)

def validate_witnesses(oracle,rows):
 data=profiles()
 if set(data)!={'sources','witnesses','runtime_effects'} or {p['registry']['csvid'] for p in data['sources'].values()}!=set(SOURCES):raise ValueError('complete loyalty pins required')
 for name,pin in (data['sources']|data['witnesses']).items():
  row=rows.get(name,{})
  if not exact(oracle.get(name),pin['oracle']) or not exact(row,pin['registry']) or row.get('kind')!='card' or oracle[name].get('layout') not in ('normal','token') or oracle[name].get('card_faces') or oracle[name].get('layout')=='token' and name!=VAMPIRE:
   raise ValueError('pinned loyalty source/witness changed: '+name)
  if name in data['sources']:classify(oracle[name],row['csvid'])
 from generate_cases import registry
 registered={row['csvid']:row for row in registry()}
 for pin in data['runtime_effects'].values():
  row=pin['registry']
  if row['kind']!='internal' or not exact(registered.get(row['csvid']),row):raise ValueError('actual internal emblem identity changed')

def trial(csvid,name,variant,rows,oracle):
 mode,seat=variant.rsplit('_',1);board=(Board if csvid in PILOTS else FollowerBoard)(csvid,name,mode,int(seat),rows,oracle);board.run()
 if csvid in FOLLOWERS and variant==FOLLOWERS[csvid][0]+'_0':
  run=list(board.steps);blank=('','','',0,0,0,0,0)
  board.steps=[('capture',*blank),*run,('record_state',*blank),('restore',*blank),*run,('assert_recorded_state',*blank)]
 return board

def setup_record(row, zone_names, names):
    ref, player, zone, csvid, state = row
    entry = dict(ref=ref, player=player, zone=zone_names[zone], name=names[csvid])
    if state:
        assert state == 16
        entry['state'] = ['opponent_owned']
    return entry


def action(row, zone_names):
    op, ref, other, prop, player, value, zone, index, color = row
    entry = dict(op=op)
    if ref:
        entry['ref'] = ref
    if other:
        entry['other'] = other
    if prop:
        entry['property'] = prop
    if op in {'untap_step', 'upkeep_step', 'draw_step'}:
        return dict(op=op, player=player)
    if op == 'choose_mana_source':
        return dict(op=op, ref=ref)
    if op == 'choose_trigger_source':
        return dict(op=op, ref=ref, player=player)
    if op == 'assert_shuffle_count':
        return dict(op=op, player=player, value=value)
    if op in ('begin_required_attackers',):
        return dict(op=op)
    if op in ('can_finish_attackers','require_activation_mode'):
        return dict(op=op,value=value)
    if op=='bind_internal_effect':
        return dict(op=op,ref=ref,player=player,value=value)
    if op in ('can_play_exiled','play_exiled'):
        return dict(op=op,player=player,index=index,value=value,owner=zone-1)
    if op=='choose_done_target':
        return dict(op=op,player=player)
    if op=='assert_counter':
        return dict(op=op,ref=ref,counter_kind=prop,value=value)
    if op=='choose_activation_mode':
        return dict(op=op,ref=ref,player=player,mode_label=prop,fallback_color=color,allow_auto_nonmana=bool(value))
    if op == 'advance_scheduled_turn':
        return dict(op=op, value=value)
    entry.update(player=player, value=value, zone=zone_names[zone], index=index, color=color)
    return entry



def expand(name,csvid,declaration,shape,selected,rows,oracle):
 require_variants(shape,selected);validate_witnesses(oracle,rows)
 if classify(oracle[name],csvid)!={key:shape[key] for key in ('csvid','printed_cost','starting_loyalty','keywords','activated_lines')}:raise ValueError('exact registered loyalty card required')
 zones={code:name for name,code in ZONES.items()};names={row['csvid']:name for name,row in rows.items()};cases=[]
 for variant in selected:
  board=trial(csvid,name,variant,rows,oracle)
  recipe=dict(family=FAMILY,version=2,variant=variant,params=declaration['params'],oracle_text=declaration['oracle_text'])
  if str(csvid) in GAPS:recipe['untested_components']=GAPS[str(csvid)]
  cases.append(dict(name=f'{PREFIX}_{csvid}_{variant}',card=name,fixture='empty_main',seed=SEED,
   setup=[setup_record(row,zones,names) for row in board.setup],steps=[action(row,zones) for row in board.steps],_recipe=recipe))
 return cases
