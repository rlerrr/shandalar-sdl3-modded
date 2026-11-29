"""Paid native damage grants with real source, host, cost and upkeep worlds."""
from upkeep_followup_movement_and_control_recipes import Scene as Board

ACID,CAUTERY,ARBALEST,FIREHEART,STAFF=3337,8754,11278,10624,9449
ZERO=(0,)*6
MODES={
 ACID:('player','creature','walker','enemy_grant','self_sacrifice','short_fee','provider_removed'),
 CAUTERY:('damage_player','damage_creature','prevent_player','prevent_sliver','prevent_walker','expired_shield','enemy_grant','short_fee'),
 ARBALEST:('player','creature','walker','sick','untap_locked','manual_untap','retarget','foreign_host'),
 FIREHEART:('own_land','enemy_land','provider_removed','already_blazing','two_lands','short_fee','repeat_upkeep','counter_removed'),
 STAFF:('player','creature','death_untap','enemy_death','auto_own','auto_enemy','auto_decline','non_shaman','host_lifelink'),
}
GAPS={
 ACID:['The real global grant and its printed cost/damage are observed. This pilot has no independent color/protection/lifelink discriminator for the sacrificed Sliver damage source.'],
 CAUTERY:['Next-one prevention is witnessed by an actual Shock; forbidden non-Sliver prevention-recipient UI is not separately probed.'],
 ARBALEST:['Native Equipment provider callback expresses the actual host tap and effect. Logical ability-stack controller attribution is not claimed.'],
 STAFF:['Planeswalker targeting is held for subsequent expansion; ordinary player and creature targets plus independent host lifelink are covered. Native provider proxy does not prove logical stack-controller attribution.'],
}

def mode_seats(cid):
    for mode in MODES[cid]:
        for actor in ((0,) if cid==STAFF and mode=='auto_decline' else (0,1)):
            yield mode,actor

class PilotScene(Board):
    def counter(self,ref,kind,value):self.emit('assert_counter',ref,prop=kind,value=value)
    def require(self,ref,prop,value):self.emit('require_card',ref,prop=prop,value=value)
    def cycle(self,player):
        self.next_main(1-player);self.next_main(player)
    def own_upkeep(self,player):
        self.emit('advance_turn');self.emit('untap_step',player=player)
        self.emit('upkeep_step',player=player);self.resolve()
    def add_walker(self):
        self.add('walker','Jace Beleren',self.foe,'battlefield')
        self.counter('walker','loyalty',3)
    def select(self,ref,chooser):
        if isinstance(ref,int):self.emit('choose_player',player=chooser,value=ref)
        else:self.emit('choose_target',ref,player=chooser)
    def damage(self,ref,amount,*,walker=False):
        if isinstance(ref,int):
            self.life[ref]-=amount;self.emit('assert_life',player=ref,value=self.life[ref])
        elif walker:self.counter(ref,'loyalty',3-amount)
        else:self.require(ref,'damage',amount)
    def linked(self,user,cost,target,fee,*,prevent=False,allowed=True):
        self.mana(user,(fee,0,0,0,0,0),write=True);self.emit('refresh')
        self.emit('can_activate_linked_legacy','source',player=user,index=1,value=int(allowed))
        if allowed:
            self.emit('choose_target',cost,player=user)
            if self.cid==CAUTERY:self.emit('choose_dialog',player=user,value=0 if prevent else 1)
            self.select(target,user)
        self.emit('activate_linked_legacy','source',player=user,index=1,value=int(allowed))
        self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=int(allowed))
        self.mana(user,ZERO if allowed else (fee,0,0,0,0,0))
        if allowed:
            self.move(cost,'graveyard')
            self.emit('assert_zone_multiplicity',player=user,zone='graveyard',index=self.id(cost),value=1)
        else:self.mana(user,write=True)

    def sliver(self):
        mode=self.mode
        self.add('ally','Sliver Construct',self.actor,'battlefield')
        self.add('enemy','Sliver Construct',self.foe,'battlefield')
        if mode in ('creature','damage_creature'):self.add('victim','Hill Giant',self.foe,'battlefield')
        if mode in ('walker','prevent_walker'):self.add_walker()
        if mode=='provider_removed':self.add('bounce','Unsummon',self.actor,'hand')
        if mode.startswith('prevent') or mode=='expired_shield':self.add('shock','Shock',self.foe,'hand')
        self.cast_permanent()
        user=self.foe if mode=='enemy_grant' else self.actor
        cost='source' if mode=='self_sacrifice' else 'enemy' if user==self.foe else 'ally'
        fee=2 if self.cid==ACID else 1
        if mode=='provider_removed':
            self.cast_spell('bounce',target='source');self.move('source','hand')
            self.linked(user,cost,self.foe,fee,allowed=False);return
        if mode=='short_fee':
            self.linked(user,cost,self.foe,fee-1,allowed=False);return
        prevent=mode.startswith('prevent') or mode=='expired_shield'
        target='walker' if mode in ('walker','prevent_walker') else 'victim' if mode in ('creature','damage_creature') else 'source' if mode=='prevent_sliver' else self.actor if prevent or mode=='enemy_grant' else self.foe
        self.linked(user,cost,target,fee,prevent=prevent)
        self.resolve()
        if not prevent:
            self.damage(target,2 if self.cid==ACID else 1,walker=target=='walker');return
        if mode=='expired_shield':
            self.emit('cleanup');self.emit('turn',player=self.actor)
        if isinstance(target,int):self.cast_spell('shock',target_player=target)
        else:self.cast_spell('shock',target=target)
        remaining=2 if mode=='expired_shield' else 1
        if target=='source':self.require('source','in_play',1);self.damage(target,remaining)
        else:self.damage(target,remaining,walker=target=='walker')

    def equip(self,target):
        self.mana(self.actor,(4,0,0,0,0,0),write=True);self.emit('refresh')
        self.emit('choose_dialog',player=self.actor,value=0);self.emit('choose_target',target,player=self.actor)
        self.emit('activate','source',value=1);self.emit('assert_unused_choices',value=0)
        self.emit('assert_stack',value=1);self.mana(self.actor);self.resolve()
    def ping(self,host,target,*,user=None,allowed=True):
        user=self.actor if user is None else user
        fee=0 if self.cid==ARBALEST else 2
        self.mana(user,(fee,0,0,0,0,0),write=True);self.emit('refresh')
        self.emit('can_activate','source',value=int(allowed))
        if allowed:
            self.emit('choose_dialog',player=self.actor,value=1)
            self.select(target,user)
        self.emit('activate','source',value=int(allowed));self.emit('assert_unused_choices',value=0)
        self.emit('assert_stack',value=int(allowed));self.mana(user,ZERO if allowed else (fee,0,0,0,0,0))
        if allowed:self.prop(host,'tapped',1);self.resolve()
        else:self.mana(user,write=True)
    def arbalest(self):
        mode=self.mode
        self.add('host','Hill Giant',self.actor,'hand' if mode=='sick' else 'battlefield')
        if mode=='creature':self.add('victim','Hill Giant',self.foe,'battlefield')
        if mode=='walker':self.add_walker()
        if mode=='manual_untap':self.add('twiddle','Twiddle',self.actor,'hand')
        if mode=='retarget':self.add('other','Hill Giant',self.actor,'battlefield')
        if mode=='foreign_host':
            self.add('steal','Control Magic',self.foe,'hand');self.add('bounce','Unsummon',self.actor,'hand')
        self.cast_permanent()
        if mode=='sick':self.cast_permanent('host')
        self.equip('host')
        user=self.actor;host='host'
        if mode=='foreign_host':
            self.next_main(self.foe);self.cast_permanent('steal',target='host')
            name,owner,zone=self.cards['host'];self.zones[owner][zone].remove('host');self.zones[self.foe][zone].append('host')
            self.cards['host']=name,self.foe,zone
            self.emit('bind_permanent','current_host',player=self.foe,index=-1,value=self.id('host'))
            # New control requires a real full cycle before a tap ability.
            self.cycle(self.foe);user=self.foe;host='current_host'
        if mode=='sick':self.prop('host','sick',1)
        target='victim' if mode=='creature' else 'walker' if mode=='walker' else 1-user
        self.ping(host,target,user=user,allowed=mode!='sick')
        if mode=='sick':return
        self.damage(target,2,walker=target=='walker')
        if mode in ('untap_locked','retarget'):
            if mode=='retarget':self.equip('other')
            self.cycle(self.actor)
            self.prop('host','tapped',int(mode!='retarget'))
            if mode=='retarget':self.prop('other','tapped',0)
        if mode=='manual_untap':
            self.cast('twiddle',target='host');self.emit('choose_dialog',player=self.actor,value=1)
            self.resolve();self.move('twiddle','graveyard');self.prop('host','tapped',0)
            self.ping('host',self.foe);self.damage(self.foe,2)
        if mode=='foreign_host':
            self.emit('turn',player=self.actor);self.cast_spell('bounce',target=host)
            self.zones[self.foe]['battlefield'].remove('host');self.zones[self.actor]['hand'].append('host')
            self.cards['host']=name,self.actor,'hand';self.move('steal','graveyard')

    def mark(self,land,*,allowed=True,budget=(1,0,0,0,2,0)):
        self.mana(self.actor,budget,write=True);self.emit('refresh')
        self.emit('can_activate','source',value=int(allowed))
        if allowed:self.emit('choose_target',land,player=self.actor)
        self.emit('activate','source',value=int(allowed));self.emit('assert_unused_choices',value=0)
        self.emit('assert_stack',value=int(allowed));self.mana(self.actor,ZERO if allowed else budget)
        if allowed:
            self.counter(land,'blaze',0);self.resolve();self.counter(land,'blaze',1)
        else:self.mana(self.actor,write=True)
    def fireheart(self):
        mode=self.mode
        owner=self.actor if mode in ('own_land','repeat_upkeep') else self.foe
        self.add('land','Mountain',owner,'battlefield',state=1)
        if mode=='two_lands':self.add('second','Island',self.actor,'battlefield',state=1)
        if mode=='provider_removed':self.add('bounce','Unsummon',self.actor,'hand')
        if mode=='counter_removed':self.add('hexmage','Vampire Hexmage',self.actor,'battlefield')
        self.cast_permanent()
        self.mark('land',allowed=mode!='short_fee',budget=(0,0,0,0,2,0) if mode=='short_fee' else (1,0,0,0,2,0))
        if mode=='short_fee':self.counter('land','blaze',0);return
        if mode=='already_blazing':
            self.mark('land',allowed=False);self.counter('land','blaze',1)
        if mode=='two_lands':self.mark('second')
        if mode=='provider_removed':self.cast_spell('bounce',target='source');self.move('source','hand')
        if mode=='counter_removed':
            self.emit('choose_target','land',player=self.actor);self.emit('activate','hexmage',value=1)
            self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
            self.move('hexmage','graveyard');self.resolve();self.counter('land','blaze',0)
        # Actual opponent and owner upkeeps; only a burning land's controller
        # takes damage. A source that has departed cannot end that grant.
        self.own_upkeep(self.foe)
        if owner==self.foe and mode!='counter_removed':self.life[self.foe]-=1
        self.emit('assert_life',player=self.foe,value=self.life[self.foe])
        self.own_upkeep(self.actor)
        if owner==self.actor:self.life[self.actor]-=1
        if mode=='two_lands':self.life[self.actor]-=1
        self.emit('assert_life',player=self.actor,value=self.life[self.actor])
        if mode=='repeat_upkeep':
            self.own_upkeep(self.foe);self.own_upkeep(self.actor);self.life[self.actor]-=1
            self.emit('assert_life',player=self.actor,value=self.life[self.actor])

    def staff(self):
        mode=self.mode
        automatic=mode.startswith('auto') or mode=='non_shaman'
        owner=self.foe if mode=='auto_enemy' else self.actor
        host_name='Vampire Hexmage' if automatic and mode!='non_shaman' else 'Child of Night' if mode=='host_lifelink' else 'Hill Giant'
        self.add('host',host_name,owner,'hand' if automatic else 'battlefield')
        if mode=='creature':self.add('victim','Hill Giant',self.foe,'battlefield')
        if mode in ('death_untap','enemy_death'):
            self.add('victim','Suntail Hawk',self.actor if mode=='death_untap' else self.foe,'battlefield')
        self.cast_permanent()
        if automatic:
            if owner==self.foe:self.next_main(self.foe)
            self.cast('host')
            if mode not in ('auto_decline','non_shaman') and self.actor==0:self.emit('choose_trigger','source',player=self.actor)
            self.resolve();self.move('host','battlefield')
            if mode in ('auto_decline','non_shaman'):
                self.mana(self.actor,(2,0,0,0,0,0),write=True);self.emit('refresh')
                self.emit('can_activate','source',value=0);self.prop('host','tapped',0)
                self.mana(self.actor,(2,0,0,0,0,0));self.mana(self.actor,write=True);return
            self.cycle(owner)
        else:self.equip('host')
        target='victim' if mode in ('creature','death_untap','enemy_death') else 1-owner
        self.ping('host',target,user=owner)
        if mode in ('death_untap','enemy_death'):
            self.move('victim','graveyard')
            self.emit('assert_zone_multiplicity',player=self.cards['victim'][1],zone='graveyard',index=self.id('victim'),value=1)
            self.prop('host','tapped',0)
            self.ping('host',1-owner,user=owner);self.damage(1-owner,1)
        else:
            self.damage(target,1)
            if mode=='host_lifelink':self.life[owner]+=1;self.emit('assert_life',player=owner,value=self.life[owner])

    def play(self):
        self.emit('turn',player=self.actor);self.emit('present_ai_dialogs',value=1)
        for p in (0,1):self.mana(p,write=True)
        {ACID:self.sliver,CAUTERY:self.sliver,ARBALEST:self.arbalest,FIREHEART:self.fireheart,STAFF:self.staff}[self.cid]()
        self.receipts();self.emit('present_ai_dialogs',value=0)


"""Whole-card damage grant followers; calibrated five scenes remain intact."""
from functools import lru_cache
import json
from pathlib import Path
from death_counter_trigger_recipes import exact
from recipes import cost_from_oracle
from upkeep_followup_movement_and_control_recipes import shaped_steps as base_shaped_steps,ZONE

FAMILY='activated_damage_granted';LABEL='ActivatedDamageGrantedRecipe';SEED=9004
PROFILE=Path(__file__).with_name('data')/f'{FAMILY}_wave9_profiles.json'
ORIGINAL=frozenset(MODES)
TORCH,FUSILLADE,EQUENAUT,FIST,VOLLEY,PSIONIC,QUILLED,TITAN,QUIVER,ARROWS=10507,7843,8211,14118,13746,8641,8645,13578,12294,15400
MODES.update({
 TORCH:('player','creature','walker','vampire','zombie','ground','host_lifelink'),
 FUSILLADE:('player','creature','artifact','land','future','expiry','enemy_only'),
 EQUENAUT:('attacking','blocking','unenchanted','other_aura','foreign_aura','flying'),
 FIST:('player','creature','walker','foreign_only','short_fee','host_lifelink'),
 VOLLEY:('player','creature','artifact','future','expiry','enemy_only'),
 PSIONIC:('player','creature','survive_self','enemy_grant','sick','tapped','provider_removed'),
 QUILLED:('attacking','blocking','noncombat','sick','enemy_grant','provider_removed'),
 TITAN:('player','creature','walker','enemy_only','sick','wrong_color'),
 QUIVER:('player','creature','wolf_three','wolf_one','sick','tapped'),
 ARROWS:('colorless','colored','prevented','sick','short_fee','foreign_host'),
})
GAPS.update({
 FUSILLADE:['The actual unique native902 global is bound after paid resolution; no logical granted-ability stack-controller attribution is inferred from this representation.'],
 VOLLEY:['The actual unique native902 global is bound after paid resolution; no logical granted-ability stack-controller attribution is inferred from this representation.'],
 QUIVER:['The real three-damage Werewolf mode uses an independently pinned Changeling. A forbidden non-Werewolf recipient offer is not injected.'],
})

class Scene(PilotScene):
    def play(self):
        if self.cid in ORIGINAL:return super().play()
        self.emit('turn',player=self.actor);self.emit('present_ai_dialogs',value=1)
        for p in (0,1):self.mana(p,write=True)
        {TORCH:self.torch,FUSILLADE:self.mass_grant,VOLLEY:self.mass_grant,EQUENAUT:self.equenaunt,FIST:self.fist,
         PSIONIC:self.psionic,QUILLED:self.quilled,TITAN:self.titan,QUIVER:self.quiver,ARROWS:self.arrows}[self.cid]()
        self.receipts();self.emit('present_ai_dialogs',value=0)

    def gear(self,host,fee):
        self.mana(self.actor,(fee,0,0,0,0,0),write=True);self.emit('refresh')
        self.emit('choose_dialog',player=self.actor,value=0);self.emit('choose_target',host,player=self.actor)
        self.emit('activate','source',value=1);self.emit('assert_unused_choices',value=0)
        self.emit('assert_stack',value=1);self.mana(self.actor);self.resolve()

    def start_battle(self,who,attacker,*,blocker=None,legal=True):
        self.emit('turn',player=who);self.emit('begin_attackers');self.emit('attack',attacker,value=1)
        self.emit('finish_attackers');self.emit('begin_blockers')
        if blocker:self.emit('block',blocker,other=attacker,value=int(legal))
        self.emit('advance_combat')
    def finish_battle(self):
        self.emit('combat_damage');self.resolve();self.emit('end_combat')

    def ordinary(self,host,target,fee=ZERO,*,user=None,choice=None,allowed=True):
        user=self.actor if user is None else user
        self.mana(user,fee,write=True);self.emit('refresh');self.emit('can_activate','source',value=int(allowed))
        if allowed:
            if choice is not None:self.emit('choose_dialog',player=self.actor,value=choice)
            self.select(target,user)
        self.emit('activate','source',value=int(allowed));self.emit('assert_unused_choices',value=0)
        self.emit('assert_stack',value=int(allowed));self.mana(user,ZERO if allowed else fee)
        if allowed:self.prop(host,'tapped',1)
        else:self.mana(user,write=True)

    def torch(self):
        mode=self.mode
        self.add('host','Child of Night' if mode=='host_lifelink' else 'Hill Giant',self.actor,'battlefield')
        if mode=='creature':self.add('victim','Hill Giant',self.foe,'battlefield')
        if mode=='walker':self.add_walker()
        if mode in ('vampire','zombie','ground'):
            self.add('blocker','Child of Night' if mode=='vampire' else 'Walking Corpse' if mode=='zombie' else 'Grizzly Bears',self.foe,'battlefield')
        self.cast_permanent();self.gear('host',1)
        if mode in ('vampire','zombie','ground'):
            legal=mode=='ground';self.start_battle(self.actor,'host',blocker='blocker',legal=legal)
            self.finish_battle()
            if legal:self.move('blocker','graveyard');self.prop('host','damage',2)
            else:self.life[self.foe]-=3
            return
        target='victim' if mode=='creature' else 'walker' if mode=='walker' else self.foe
        self.ordinary('host',target,choice=1)
        self.move('source','graveyard');self.emit('assert_zone_multiplicity',player=self.actor,zone='graveyard',index=TORCH,value=1)
        self.resolve();self.damage(target,2,walker=target=='walker')
        if mode=='host_lifelink':self.emit('assert_life',player=self.actor,value=20)

    def mass_grant(self):
        mode=self.mode
        host_name='Spellbook' if mode=='artifact' else 'Wastes' if mode=='land' else 'Hill Giant'
        if mode!='enemy_only':self.add('host',host_name,self.actor,'battlefield',state=int(mode=='future'))
        self.add('enemy','Hill Giant',self.foe,'battlefield')
        if mode=='future':self.add('future','Glasses of Urza' if self.cid==FUSILLADE else 'Raging Goblin',self.actor,'hand')
        self.cast_spell('source')
        # Only one actual902 exists: normal setup witnesses create none and
        # this paid spell creates the real global. No source link is invented.
        self.emit('bind_internal_effect','global_grant',player=self.actor,value=902)
        if mode=='future':self.cast_permanent('future')
        if mode=='expiry':self.emit('cleanup');self.emit('refresh')
        denied=mode in ('future','expiry','enemy_only') or self.cid==VOLLEY and mode=='artifact'
        self.emit('can_activate','global_grant',value=int(not denied))
        if denied:return
        target='enemy' if mode=='creature' else self.foe
        self.emit('choose_target','host',player=self.actor);self.select(target,self.actor)
        self.emit('activate','global_grant',value=1);self.emit('assert_unused_choices',value=0)
        self.emit('assert_stack',value=1);self.prop('host','tapped',1);self.mana(self.actor)
        self.resolve();self.damage(target,1)

    def combat_target_board(self,*,attacking=True,enemy_grant=False):
        self.add('victim','Hill Giant',self.actor if enemy_grant else self.foe,'battlefield')
        if not attacking:self.add('attacker','Craw Wurm',self.actor,'battlefield')
    def quilled(self):
        mode=self.mode;user=self.foe if mode=='enemy_grant' else self.actor
        self.add('activator','Sliver Construct',user,'hand' if mode=='sick' else 'battlefield')
        self.combat_target_board(attacking=mode!='blocking',enemy_grant=mode=='enemy_grant')
        if mode=='provider_removed':self.add('bounce','Unsummon',self.actor,'hand')
        self.cast_permanent()
        if mode=='sick':self.cast_permanent('activator')
        if mode=='provider_removed':self.cast_spell('bounce',target='source');self.move('source','hand')
        if mode!='noncombat':
            self.start_battle(self.actor if mode in ('blocking','enemy_grant') else self.foe,
                              'attacker' if mode=='blocking' else 'victim',blocker='victim' if mode=='blocking' else None)
        allowed=mode not in ('noncombat','sick','provider_removed')
        self.emit('can_activate_linked_legacy','source',player=user,index=1,value=int(allowed))
        if not allowed:return
        self.emit('choose_target','activator',player=user);self.emit('choose_target','victim',player=user)
        self.emit('activate_linked_legacy','source',player=user,index=1,value=1)
        self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.prop('activator','tapped',1)
        self.resolve();self.damage('victim',1)
        self.finish_battle()
        if mode=='blocking':self.move('victim','graveyard');self.prop('attacker','damage',3)
        else:self.life[self.foe if mode=='enemy_grant' else self.actor]-=3

    def psionic(self):
        mode=self.mode;user=self.foe if mode=='enemy_grant' else self.actor
        self.add('activator','Sliver Construct',user,'hand' if mode=='sick' else 'battlefield',state=int(mode=='tapped'))
        self.add('victim','Hill Giant',1-user,'battlefield')
        if mode=='survive_self':self.add('growth','Giant Growth',user,'hand')
        if mode=='provider_removed':self.add('bounce','Unsummon',self.actor,'hand')
        self.cast_permanent()
        if mode=='sick':self.cast_permanent('activator')
        if mode=='survive_self':self.cast_spell('growth',target='activator')
        if mode=='provider_removed':self.cast_spell('bounce',target='source');self.move('source','hand')
        allowed=mode not in ('sick','tapped','provider_removed')
        self.emit('can_activate_linked_legacy','source',player=user,index=1,value=int(allowed))
        if not allowed:return
        target='victim' if mode in ('creature','survive_self') else 1-user
        self.emit('choose_target','activator',player=user);self.select(target,user)
        self.emit('activate_linked_legacy','source',player=user,index=1,value=1)
        self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.prop('activator','tapped',1)
        self.resolve()
        if mode=='survive_self':
            self.prop('activator','power',5);self.prop('activator','toughness',5);self.prop('activator','damage',3)
        else:
            self.move('activator','graveyard');self.emit('assert_zone_multiplicity',player=user,zone='graveyard',index=self.id('activator'),value=1)
            self.prop('activator','in_play',0)
        self.damage(target,2)

    def equenaunt(self):
        mode=self.mode;caster=self.foe if mode=='foreign_aura' else self.actor
        self.add('aura','Holy Strength',caster,'hand')
        if mode=='other_aura':self.add('other','Hill Giant',self.actor,'battlefield')
        self.combat_target_board(attacking=mode!='blocking')
        self.cast_permanent()
        if mode!='unenchanted':
            if caster==self.foe:self.next_main(self.foe)
            self.cast_permanent('aura',target='other' if mode=='other_aura' else 'source')
        if caster==self.foe:self.next_main(self.actor)
        else:self.cycle(self.actor)
        enchanted=mode not in ('unenchanted','other_aura')
        if mode=='flying':
            self.start_battle(self.actor,'source',blocker='victim',legal=False);self.finish_battle();self.life[self.foe]-=3
            return
        self.start_battle(self.actor if mode=='blocking' else self.foe,'attacker' if mode=='blocking' else 'victim',blocker='victim' if mode=='blocking' else None)
        self.emit('can_activate','source',value=int(enchanted))
        if not enchanted:
            self.finish_battle();self.life[self.actor]-=3;return
        self.emit('choose_target','victim',player=self.actor);self.emit('activate','source',value=1)
        self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.prop('source','tapped',1)
        self.resolve();self.damage('victim',2)
        self.finish_battle()
        if mode=='blocking':self.move('victim','graveyard');self.prop('attacker','damage',3)
        else:self.life[self.actor]-=3

    def fist(self):
        mode=self.mode;own=mode!='foreign_only'
        if own:self.add('host','Child of Night' if mode=='host_lifelink' else 'Hill Giant',self.actor,'battlefield')
        self.add('victim','Hill Giant',self.foe,'battlefield')
        if mode=='walker':self.add_walker()
        if not own:
            cost=cost_from_oracle(self.oracle[self.name]);self.mana(self.actor,cost,write=True);self.emit('refresh')
            self.emit('require_can_cast','source',value=0);self.emit('cast','source',value=0)
            self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.mana(self.actor,cost);self.mana(self.actor,write=True)
            return
        self.cast_permanent(target='host');base=2 if mode=='host_lifelink' else 3
        self.prop('host','power',base+2)
        fee=ZERO if mode=='short_fee' else (0,0,0,0,1,0)
        self.mana(self.actor,fee,write=True);self.emit('refresh');self.emit('can_activate','source',value=int(mode!='short_fee'))
        if mode=='short_fee':return
        target='victim' if mode=='creature' else 'walker' if mode=='walker' else self.foe
        self.select(target,self.actor);self.emit('activate','source',value=1)
        self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.mana(self.actor)
        self.move('source','graveyard');self.prop('host','power',base)
        self.emit('assert_zone_multiplicity',player=self.actor,zone='graveyard',index=FIST,value=1)
        self.resolve();self.damage(target,2,walker=target=='walker')
        if mode=='host_lifelink':self.emit('assert_life',player=self.actor,value=20)

    def titan(self):
        mode=self.mode
        if mode!='enemy_only':self.add('human','Benalish Veteran',self.actor,'hand' if mode=='sick' else 'battlefield')
        self.add('enemy_human','Benalish Veteran',self.foe,'battlefield')
        self.add('nonhuman','Grizzly Bears',self.actor,'battlefield')
        if mode=='creature':self.add('victim','Hill Giant',self.foe,'battlefield')
        if mode=='walker':self.add_walker()
        self.cast_permanent()
        if mode=='sick':self.cast_permanent('human')
        fee=(0,0,0,0,0,1) if mode=='wrong_color' else (0,0,0,0,1,0)
        self.mana(self.actor,fee,write=True);self.emit('refresh')
        allowed=mode not in ('enemy_only','sick','wrong_color')
        self.emit('can_activate','source',value=int(allowed))
        if not allowed:self.mana(self.actor,fee);self.mana(self.actor,write=True);return
        target='victim' if mode=='creature' else 'walker' if mode=='walker' else self.foe
        self.emit('choose_target','human',player=self.actor);self.select(target,self.actor)
        self.emit('activate','source',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
        self.mana(self.actor);self.prop('human','tapped',1);self.resolve();self.damage(target,1,walker=target=='walker')

    def quiver(self):
        mode=self.mode
        self.add('host','Hill Giant',self.actor,'hand' if mode=='sick' else 'battlefield',state=int(mode=='tapped'))
        if mode=='creature':self.add('victim','Hill Giant',self.foe,'battlefield')
        if mode.startswith('wolf'):self.add('victim','Chameleon Colossus',self.foe,'battlefield')
        self.cast_permanent()
        if mode=='sick':self.cast_permanent('host')
        self.gear('host',5)
        allowed=mode not in ('sick','tapped')
        target='victim' if mode in ('creature','wolf_three','wolf_one') else self.foe
        self.ordinary('host',target,choice=2 if mode=='wolf_three' else 1,allowed=allowed)
        if not allowed:return
        self.resolve();self.damage(target,3 if mode=='wolf_three' else 1)

    def arrows(self):
        mode=self.mode
        self.add('host','Hill Giant',self.actor,'hand' if mode=='sick' else 'battlefield')
        self.add('victim','Grizzly Bears' if mode=='colored' else 'Ornithopter',self.foe,'battlefield')
        if mode=='prevented':self.add('passage','Safe Passage',self.foe,'hand')
        if mode=='foreign_host':self.add('steal','Control Magic',self.foe,'hand')
        self.cast_permanent()
        if mode=='sick':self.cast_permanent('host')
        self.gear('host',2)
        if mode=='prevented':self.cast_spell('passage')
        user=self.actor;host='host'
        if mode=='foreign_host':
            self.next_main(self.foe);self.cast_permanent('steal',target='host')
            n,p,z=self.cards['host'];self.zones[p][z].remove('host');self.zones[self.foe][z].append('host');self.cards['host']=n,self.foe,z
            self.emit('bind_permanent','current_host',player=self.foe,index=-1,value=self.id('host'))
            self.cycle(self.foe);user=self.foe;host='current_host'
        fee=(1,0,0,0,0,0) if mode=='short_fee' else (2,0,0,0,0,0)
        allowed=mode not in ('short_fee','sick')
        # The damage fee equals equip2; use a genuine after-blockers window
        # uniformly so equip availability cannot invalidate a tap denial.
        self.emit('turn',player=user);self.emit('begin_attackers');self.emit('finish_attackers')
        self.emit('begin_blockers');self.emit('advance_combat')
        self.ordinary(host,'victim',fee,user=user,choice=1,allowed=allowed)
        if not allowed:self.finish_battle();return
        self.resolve();self.damage('victim',0 if mode=='prevented' else 1)
        self.prop('victim','tapped',int(mode not in ('colored','prevented')))
        self.finish_battle()

@lru_cache(maxsize=1)
def pins():return json.loads(PROFILE.read_bytes())
def classify(record,csvid):
    p=pins()['sources'].get(record.get('name'))
    if csvid not in MODES or not p or p['registry']['csvid']!=csvid or not exact(record,p['oracle']) or record.get('layout')!='normal':raise ValueError('whole pinned damage-grant Oracle required')
    return dict(csvid=csvid,cost=cost_from_oracle(record))
def variants(shape):return [f'{mode}_{actor}' for mode,actor in mode_seats(shape['csvid'])]
def spec(d,record):
    p=pins()['sources'].get(record.get('name'))
    if not p:raise ValueError('pinned source required')
    shape=classify(record,p['registry']['csvid']);v=d.get('variants')
    if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or d.get('oracle_text')!=record['oracle_text'] or not exact(d.get('params'),shape):raise ValueError('typed complete damage grant declaration required')
    if type(v) is not list or not v or any(type(x) is not str for x in v) or len(v)!=len(set(v)) or set(v)-set(variants(shape)):raise ValueError('distinct supported variants required')
    return dict(shape,family=FAMILY)
def validate_witnesses(oracle,rows):
    effect=pins()['native_effects']['global_902']
    if not exact(effect['registry'],rows.get('static host effect')) or effect['registry']['csvid']!=902 or effect['native_type_value']!=128:raise ValueError('unique native activated effect identity changed')
    for group in ('sources','witnesses'):
        for n,p in pins()[group].items():
            r=rows.get(n,{})
            if not exact(oracle.get(n),p['oracle']) or not exact(r,p['registry']) or r.get('kind') not in ('card','token') or r.get('handler') in (None,'NULL','0') or group=='sources' and r['handler']=='manalinkeh_card_dummy':raise ValueError('source/witness identity changed: '+n)
def shaped_steps(rows):
    for raw,step in zip(rows,base_shaped_steps(rows)):
        op,ref,other,prop,player,value,zone,index,color=raw
        if op in ('can_activate_linked_legacy','activate_linked_legacy'):step=dict(op=op,ref=ref,player=player,index=index,value=value)
        elif op=='bind_internal_effect':step=dict(op=op,ref=ref,player=player,value=value)
        elif op in ('require_card','require_can_cast'):step['value']=value
        elif op in ('choose_target','choose_trigger'):step['player']=player
        yield step
def expand(name,csvid,d,shape,selected,rows,oracle):
    validate_witnesses(oracle,rows)
    if csvid!=shape['csvid']:raise ValueError('source identity changed')
    names={r['csvid']:n for n,r in rows.items() if r['kind'] in ('card','token')};zones=tuple(ZONE);cases=[]
    for variant in selected:
        mode,seat=variant.rsplit('_',1);s=Scene(rows[name],int(seat),mode,rows,oracle);s.play();setup=[]
        for ref,player,zone,cid,state in s.setup:
            item=dict(ref=ref,player=player,zone=zones[zone],name=names[cid])
            if state:item['state']=[{1:'tapped',32:'token'}[state]]
            setup.append(item)
        cases.append(dict(name=f'{LABEL}_{csvid}_{variant}',card=name,fixture='empty_main',seed=SEED,setup=setup,steps=list(shaped_steps(s.steps)),
          _recipe=dict(family=FAMILY,version=2,variant=variant,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS.get(csvid,[]))))
    return cases
