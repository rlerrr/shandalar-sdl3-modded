"""Private paid activation pilots using real grant and attachment callbacks."""

from upkeep_followup_movement_and_control_recipes import Scene as Board


ARMOR, WHIP, BROOD, SCOURGE, MANTLE = 3083, 10259, 14079, 9865, 9709
MODES = {
    ARMOR: ('self', 'own_sliver', 'enemy_sliver', 'non_sliver', 'repeat', 'source_removed', 'source_recast'),
    WHIP: ('x_three', 'x_zero', 'repeat', 'retarget', 'unequipped', 'opposing_host'),
    BROOD: ('attach', 'foreign_aura', 'two_auras', 'repeat_pump', 'flying', 'no_attachment', 'aura_other'),
    SCOURGE: ('red', 'dual_red', 'dual_white', 'white', 'colorless', 'foreign_dual', 'removed'),
    MANTLE: ('paid', 'zero_mana', 'untapped', 'sick', 'repeat', 'retarget', 'opposing_host'),
}
ZERO = (0, 0, 0, 0, 0, 0)


class PilotScene(Board):
    def cast(self, ref, target=None, *, replace_cost=None, mode=None, setup_choice=None):
        if self.cid != SCOURGE or ref != 'source':
            return super().cast(ref, target, replace_cost=replace_cost, mode=mode, setup_choice=setup_choice)
        payment = (2, 0, 0, 0, 1, 0)
        assert self.oracle[self.name]['mana_cost'] == '{2}{R/W}'
        self.mana(self.actor, payment, write=True)
        self.emit('refresh')
        self.emit('choose_target', target, player=self.actor)
        self.emit('cast', ref, value=1)
        self.emit('assert_unused_choices', value=0)
        self.emit('assert_stack', value=1)
        self.prop(ref, 'in_hand', 0)
        self.mana(self.actor)

    def pt(self, ref, power, toughness):
        self.prop(ref, 'in_play', 1)
        self.prop(ref, 'power', power)
        self.prop(ref, 'toughness', toughness)

    def clean(self):
        self.emit('cleanup')
        self.emit('refresh')

    def combat_window(self, player=None):
        self.emit('turn', player=self.actor if player is None else player)
        self.emit('begin_attackers')
        self.emit('finish_attackers')
        self.emit('begin_blockers')
        self.emit('advance_combat')

    def end_empty_combat(self):
        self.emit('combat_damage')
        self.resolve()
        self.emit('end_combat')

    def attack(self, ref, player, amount, *, ground=None, lifelink=False):
        self.emit('turn', player=player)
        self.emit('begin_attackers')
        self.emit('attack', ref, value=1)
        self.emit('finish_attackers')
        self.emit('begin_blockers')
        if ground:
            self.emit('block', ground, other=ref, value=0)
        self.emit('advance_combat')
        self.emit('combat_damage')
        self.resolve()
        self.emit('end_combat')
        self.life[1-player] -= amount
        if lifelink:
            self.life[player] += amount

    def equip(self, target):
        fee = 1 if self.cid == WHIP else 0
        self.mana(self.actor, (fee, 0, 0, 0, 0, 0), write=True)
        self.emit('refresh')
        if self.cid == WHIP:
            self.emit('choose_dialog', player=self.actor, value=0)
        self.emit('choose_target', target, player=self.actor)
        self.emit('activate', 'source', value=1)
        self.emit('assert_unused_choices', value=0)
        self.emit('assert_stack', value=1)
        self.mana(self.actor)
        self.resolve()

    def change_host_controller(self):
        self.emit('advance_turn')
        self.emit('untap_step', player=self.foe)
        self.emit('turn', player=self.foe)
        self.cast_permanent('steal', target='host')
        name, prior, zone = self.cards['host']
        self.zones[prior][zone].remove('host')
        self.zones[self.foe][zone].append('host')
        self.cards['host'] = name, self.foe, zone
        self.emit('bind_permanent', 'current_host', player=self.foe, value=self.id('host'), index=-1)

    def return_host_to_owner(self):
        self.emit('turn',player=self.actor)
        self.cast_spell('bounce', target='current_host')
        name, controller, zone = self.cards['host']
        self.zones[controller][zone].remove('host')
        self.zones[self.actor]['hand'].append('host')
        self.cards['host'] = name, self.actor, 'hand'
        self.move('steal', 'graveyard')

    def armor(self):
        self.add('ally', 'Sliver Construct', self.actor, 'battlefield')
        self.add('not_sliver', 'Hill Giant', self.foe, 'battlefield')
        if self.mode != 'non_sliver':
            self.add('enemy', 'Sliver Construct', self.foe, 'battlefield')
        if self.mode in ('source_removed', 'source_recast'):
            self.add('bounce', 'Unsummon', self.actor, 'hand')
        self.cast_permanent()
        if self.mode in ('source_removed', 'source_recast'):
            self.cast_spell('bounce', target='source')
            self.move('source', 'hand')
            self.mana(self.actor, (2, 0, 0, 0, 0, 0), write=True)
            self.emit('refresh')
            self.emit('can_activate_linked_legacy', 'source', player=self.actor, index=1, value=0)
            self.emit('activate_linked_legacy', 'source', player=self.actor, index=1, value=0)
            self.mana(self.actor, (2, 0, 0, 0, 0, 0))
            self.mana(self.actor, write=True)
            if self.mode == 'source_removed':
                self.clean()
                self.emit('can_activate_linked_legacy', 'source', player=self.actor, index=1, value=0)
                return
            # Recast before cleanup so the old hidden native globals coexist
            # with the new live grants and must be rejected by provenance.
            self.cast_permanent()
        user = self.foe if self.mode in ('enemy_sliver', 'non_sliver') else self.actor
        selected = 'source' if self.mode == 'self' else 'enemy' if user == self.foe else 'ally'
        count = 2 if self.mode == 'repeat' else 1
        self.mana(user, (2*count, 0, 0, 0, 0, 0), write=True)
        self.emit('refresh')
        if self.mode == 'non_sliver':
            self.emit('can_activate_linked_legacy', 'source', player=user, index=1, value=0)
            self.emit('activate_linked_legacy', 'source', player=user, index=1, value=0)
            self.mana(user, (2, 0, 0, 0, 0, 0))
            self.mana(user, write=True)
            self.stats('not_sliver')
            return
        for i in range(count):
            self.emit('can_activate_linked_legacy', 'source', player=user, index=1, value=1)
            self.emit('choose_target', selected, player=user)
            self.emit('activate_linked_legacy', 'source', player=user, index=1, value=1)
            self.emit('assert_unused_choices', value=0)
            self.emit('assert_stack', value=1)
            self.mana(user, (2*(count-i-1), 0, 0, 0, 0, 0))
            self.pt(selected, 2, 2+i)
            self.resolve()
            self.prop(selected, 'in_play', 1)
            self.prop(selected, 'power', 2)
            self.emit('require_card' if i == 0 else 'assert_card', selected,
                      prop='toughness', value=3+i)
        self.stats('not_sliver')
        self.clean()
        for ref in ('source', 'ally', 'enemy'):
            if ref in self.cards:
                self.stats(ref)

    def whip_pump(self, target, amount, prior=0):
        self.mana(self.actor, (amount, 0, 0, 0, 0, 0), write=True)
        self.emit('refresh')
        self.emit('can_activate', 'source', value=1)
        self.emit('choose_dialog', player=self.actor, value=1)
        self.emit('choose_x', player=self.actor, value=amount)
        self.emit('activate', 'source', value=1)
        self.emit('assert_unused_choices', value=0)
        self.emit('assert_stack', value=1)
        self.mana(self.actor)
        self.pt(target, 3+prior, 3)
        self.resolve()
        self.pt(target, 3+prior+amount, 3)

    def whip(self):
        self.add('host', 'Hill Giant', self.actor, 'battlefield')
        self.add('other', 'Hill Giant', self.actor, 'battlefield')
        if self.mode == 'opposing_host':
            self.add('steal', 'Control Magic', self.foe, 'hand')
            self.add('bounce', 'Unsummon', self.actor, 'hand')
        self.cast_permanent()
        if self.mode == 'unequipped':
            self.combat_window()
            self.emit('can_activate', 'source', value=0)
            self.emit('activate', 'source', value=0)
            self.end_empty_combat()
            return
        self.equip('host')
        target = 'host'
        if self.mode == 'retarget':
            self.equip('other')
            target = 'other'
        if self.mode == 'opposing_host':
            self.change_host_controller()
            target = 'current_host'
        self.combat_window(self.foe if self.mode == 'opposing_host' else self.actor)
        if self.mode == 'repeat':
            self.whip_pump(target, 1)
            self.whip_pump(target, 2, prior=1)
        else:
            amount = 0 if self.mode == 'x_zero' else 3 if self.mode == 'x_three' else 2
            self.whip_pump(target, amount)
        self.end_empty_combat()
        self.clean()
        self.pt(target, 3, 3)
        self.stats('other' if target != 'other' else 'host')
        if self.mode == 'opposing_host':
            self.return_host_to_owner()

    def record_dragons(self, count):
        dragon = self.rows['Dragon']['csvid']
        for i in range(count):
            ref = f'dragon_{i}'
            if ref not in self.cards:
                self.cards[ref] = 'Dragon', self.actor, 'battlefield'
                self.zones[self.actor]['battlefield'].append(ref)
            self.emit('bind_permanent_copy', ref, player=self.actor, value=dragon, index=i)
            self.pt(ref, 2, 2)
        for prop, value in (('token', 1), ('color', 16), ('artifact', 0), ('subtype_Dragon', 1)):
            self.emit('assert_matching_permanents', prop=prop, player=self.actor, index=dragon, value=value)

    def brood(self):
        self.add('aura', 'Holy Strength', self.foe if self.mode == 'foreign_aura' else self.actor, 'hand')
        self.add('other', 'Hill Giant', self.actor, 'battlefield')
        if self.mode == 'two_auras':
            self.add('second_aura', 'Unholy Strength', self.actor, 'hand')
        if self.mode == 'no_attachment':
            self.add('enchantment', 'Fervor', self.actor, 'hand')
        if self.mode == 'flying':
            self.add('ground', 'Grizzly Bears', self.foe, 'battlefield')
        self.cast_permanent()
        if self.mode == 'no_attachment':
            self.cast_permanent('enchantment')
            self.stats('source')
        else:
            if self.mode == 'foreign_aura':
                self.next_main(self.foe)
            target = 'other' if self.mode == 'aura_other' else 'source'
            self.cast_permanent('aura', target=target)
            if self.mode == 'aura_other':
                self.pt('other', 4, 5)
                self.stats('source')
            else:
                self.pt('source', 3, 5)
        if self.mode in ('no_attachment', 'aura_other'):
            self.emit('assert_zone_multiplicity', player=self.actor, zone='battlefield', index=self.rows['Dragon']['csvid'], value=0)
            return
        count = 1
        self.record_dragons(count)
        if self.mode == 'two_auras':
            self.cast_permanent('second_aura', target='source')
            self.pt('source', 5, 6)
            count = 2
            self.record_dragons(count)
        if self.mode == 'flying':
            self.next_own_main()
        pumps = 2 if self.mode == 'repeat_pump' else 1
        self.mana(self.actor, (0, 0, 0, 0, pumps, 0), write=True)
        self.emit('refresh')
        for i in range(pumps):
            self.emit('can_activate', 'dragon_0', value=1)
            self.emit('activate', 'dragon_0', value=1)
            self.emit('assert_stack', value=1)
            self.mana(self.actor, (0, 0, 0, 0, pumps-i-1, 0))
            self.pt('dragon_0', 2+i, 2)
            self.resolve()
            self.pt('dragon_0', 3+i, 2)
        if count == 2:
            self.pt('dragon_1', 2, 2)
        if self.mode == 'flying':
            self.attack('dragon_0', self.actor, 3, ground='ground')
        self.clean()
        self.pt('dragon_0', 2, 2)

    def scourge(self):
        mode = self.mode
        host_name = 'Hill Giant' if mode in ('red', 'removed') else 'Silvercoat Lion' if mode == 'white' else 'Ornithopter' if mode == 'colorless' else 'Boros Recruit'
        host_owner = self.foe if mode == 'foreign_dual' else self.actor
        self.add('host', host_name, host_owner, 'battlefield')
        if mode == 'removed':
            self.add('remove', 'Disenchant', self.actor, 'hand')
        self.cast_permanent(target='host')
        red = mode not in ('white', 'colorless')
        white = mode in ('white', 'dual_red', 'dual_white', 'foreign_dual')
        base_power = int(self.oracle[host_name]['power'])
        base_toughness = int(self.oracle[host_name]['toughness'])
        boost = int(red) + int(white)
        self.pt('host', base_power+boost, base_toughness+boost)
        payment_color = 5 if mode in ('dual_white', 'white') else 4
        payment = [0]*6
        payment[payment_color] = 1
        self.mana(host_owner, tuple(payment), write=True)
        self.emit('refresh')
        self.emit('can_activate', 'source', value=int(red))
        self.emit('activate', 'source', value=int(red))
        self.emit('assert_unused_choices', value=0)
        self.emit('assert_stack', value=int(red))
        self.mana(host_owner, ZERO if red else tuple(payment))
        self.resolve()
        self.pt('host', base_power+boost+int(red), base_toughness+boost)
        self.mana(host_owner, write=True)
        if mode != 'colorless':
            self.attack('host', host_owner, base_power+boost+int(red), lifelink=white)
        self.clean()
        self.pt('host', base_power+boost, base_toughness+boost)
        if mode == 'removed':
            self.cast_spell('remove', target='source')
            self.move('source', 'graveyard')
            self.stats('host')

    def twiddle(self, target):
        self.cast('twiddle', target=target)
        self.emit('choose_dialog', player=self.actor, value=0)
        self.resolve()
        self.move('twiddle', 'graveyard')
        self.prop(target, 'tapped', 1)

    def mantle(self):
        mode = self.mode
        name = 'Raging Goblin' if mode == 'opposing_host' else 'Hill Giant'
        self.add('host', name, self.actor, 'hand' if mode == 'sick' else 'battlefield',
                 state=0 if mode in ('sick', 'untapped') else 1)
        if mode in ('sick', 'repeat'):
            self.add('twiddle', 'Twiddle', self.actor, 'hand')
        if mode == 'retarget':
            self.add('other', 'Hill Giant', self.actor, 'battlefield', state=1)
        if mode == 'opposing_host':
            self.add('steal', 'Control Magic', self.foe, 'hand')
            self.add('bounce', 'Unsummon', self.actor, 'hand')
        self.cast_permanent()
        if mode == 'sick':
            self.cast_permanent('host')
        self.equip('host')
        target = 'host'
        if mode == 'retarget':
            self.equip('other')
            target = 'other'
        if mode == 'sick':
            self.twiddle(target)
            self.prop(target, 'sick', 1)
        if mode == 'opposing_host':
            self.change_host_controller()
            target = 'current_host'
        self.combat_window(self.foe if mode == 'opposing_host' else self.actor)
        eligible = mode not in ('zero_mana', 'untapped', 'sick')
        user = self.foe if mode == 'opposing_host' else self.actor
        payments = 2 if mode == 'repeat' else 1
        base = 1 if mode == 'opposing_host' else 3
        for i in range(payments):
            if i:
                self.twiddle(target)
            fee = 0 if mode == 'zero_mana' else 3
            self.mana(user, (fee, 0, 0, 0, 0, 0), write=True)
            self.emit('refresh')
            self.emit('can_activate', 'source', value=int(eligible))
            self.emit('activate', 'source', value=int(eligible))
            self.emit('assert_unused_choices', value=0)
            self.emit('assert_stack', value=int(eligible))
            self.mana(user, ZERO if eligible else (fee, 0, 0, 0, 0, 0))
            if eligible:
                self.prop(target, 'tapped', 0)
                self.pt(target, base+2*i, base+2*i)
                self.resolve()
                self.pt(target, base+2*(i+1), base+2*(i+1))
            self.mana(user, write=True)
        self.end_empty_combat()
        self.clean()
        self.pt(target, base, base)
        if mode == 'opposing_host':
            self.return_host_to_owner()

    def play(self):
        self.emit('turn', player=self.actor)
        self.emit('present_ai_dialogs', value=1)
        for player in (0, 1):
            self.mana(player, write=True)
        {ARMOR: self.armor, WHIP: self.whip, BROOD: self.brood,
         SCOURGE: self.scourge, MANTLE: self.mantle}[self.cid]()
        self.receipts()
        self.emit('present_ai_dialogs', value=0)


"""Additional whole-card compositions; appended to the preserved pilot scene."""
from functools import lru_cache
import json
from pathlib import Path
from death_counter_trigger_recipes import exact
from recipes import cost_from_oracle
from upkeep_followup_movement_and_control_recipes import shaped_steps as base_shaped_steps, ZONE

FAMILY='activated_pump_granted_composition'
LABEL='ActivatedPumpGrantedCompositionRecipe'
SEED=903
PROFILE=Path(__file__).with_name('data')/f'{FAMILY}_wave9_profiles.json'
ORIGINAL=frozenset(MODES)
BARBED,SPECTRAL,BETROTHED,FIREWAKE,FLARING,FLOWSTONE,LAVACLAW,STONEWRIGHT,DRAGONRAGE=3086,6443,2942,8544,8209,3369,10791,12478,14540
MODES.update({
 BARBED:('self','own_sliver','enemy_sliver','repeat','non_sliver','source_removed'),
 SPECTRAL:('self','own_sliver','enemy_sliver','repeat','non_sliver','source_removed'),
 BETROTHED:('other_cost','host_cost','whole_team','foreign_host','tapped_cost_foil'),
 FIREWAKE:('own_cost','enemy_cost','source_cost','foreign_target','own_haste','enemy_haste'),
 FLARING:('pump','repeat','trample','unenchanted','other_aura','removed'),
 FLOWSTONE:('own','foreign','repeat','lethal','removed','zero_mana','wrong_color'),
 LAVACLAW:('animate_tapped','pump_three','pump_zero','mana_black','mana_red','attack','elemental'),
 STONEWRIGHT:('self','paired','repeat','no_partner','partner_removed','partner_enters','decline','control_loss'),
 DRAGONRAGE:('one','two','nonattacker','zero','opponent_attack','expiry'),
})
GAPS={
 ARMOR:['Positive effect gate stops dependent repeat/cleanup if actual native activated-legacy proxy loses callback dispatch. No unexecuted branch is claimed passed.'],
 SCOURGE:['Native provider callback tests actual host-funded fee/effect; logical ability-stack controller/source attribution and controller-sensitive responses are not established by this proxy.'],
 MANTLE:['Foreign host uses the native Equipment provider callback; logical ability-stack controller/source attribution is outside this fixture.'],
 STONEWRIGHT:['Real optional pairing can be declined via the actual cancellable recipient selector; the user-interface presentation of that optional choice is a new branch pending calibration.'],
 LAVACLAW:['Printed zero-X legality is retained. Automatic unspent-mana expiry is outside cleanup; receipts precede explicit pool clearing.'],
}

class Scene(PilotScene):
    def play(self):
        if self.cid in ORIGINAL:
            super().play()
            if self.cid==ARMOR and self.mode=='source_recast':
                assert self.steps[86][:2]==('cast','source')
                self.steps.insert(86,('bind_hand','source','','',self.actor,ARMOR,0,-1,0))
            return
        self.emit('turn',player=self.actor)
        self.emit('present_ai_dialogs',value=1)
        for p in (0,1):self.mana(p,write=True)
        {BARBED:self.sliver_value,SPECTRAL:self.sliver_value,BETROTHED:self.betrothed,
         FIREWAKE:self.firewake,FLARING:self.flaring,FLOWSTONE:self.flowstone,
         LAVACLAW:self.lavaclaw,STONEWRIGHT:self.stonewright,DRAGONRAGE:self.dragonrage}[self.cid]()
        self.receipts()
        self.emit('present_ai_dialogs',value=0)

    def effect_gate(self,ref,power,toughness):
        self.prop(ref,'in_play',1)
        self.emit('require_card',ref,prop='power',value=power)
        self.emit('require_card',ref,prop='toughness',value=toughness)

    def ordinary_activation(self,fee,*,provider='source',user=None,choices=None,expected=True):
        user=self.actor if user is None else user
        self.mana(user,fee,write=True)
        self.emit('refresh')
        self.emit('can_activate',provider,value=int(expected))
        if choices:choices()
        self.emit('activate',provider,value=int(expected))
        self.emit('assert_unused_choices',value=0)
        self.emit('assert_stack',value=int(expected))
        self.mana(user,ZERO if expected else fee)

    def sliver_value(self):
        self.add('ally','Sliver Construct',self.actor,'battlefield')
        self.add('foil','Hill Giant',self.foe,'battlefield')
        if self.mode!='non_sliver':self.add('enemy','Sliver Construct',self.foe,'battlefield')
        if self.mode=='source_removed':self.add('bounce','Unsummon',self.actor,'hand')
        self.cast_permanent()
        user=self.foe if self.mode in ('enemy_sliver','non_sliver') else self.actor
        if self.mode=='source_removed':
            self.cast_spell('bounce',target='source');self.move('source','hand')
        denied=self.mode in ('non_sliver','source_removed')
        count=2 if self.mode=='repeat' else 1
        self.mana(user,(2*count,0,0,0,0,0),write=True);self.emit('refresh')
        target='source' if self.mode=='self' else 'enemy' if user==self.foe else 'ally'
        for i in range(count):
            self.emit('can_activate_linked_legacy','source',player=user,index=1,value=int(not denied))
            if not denied:self.emit('choose_target',target,player=user)
            self.emit('activate_linked_legacy','source',player=user,index=1,value=int(not denied))
            self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=int(not denied))
            self.mana(user,(2*count if denied else 2*(count-i-1),0,0,0,0,0))
            if denied:break
            self.resolve()
            self.effect_gate(target,3+i,2+(i+1 if self.cid==SPECTRAL else 0))
        self.mana(user,write=True)
        self.clean()
        self.stats('ally');self.stats('foil')
        if not denied:self.stats(target)

    def betrothed(self):
        host_owner=self.foe if self.mode=='foreign_host' else self.actor
        self.add('host','Hill Giant',host_owner,'battlefield')
        self.add('cost','Silvercoat Lion',self.actor,'battlefield',state=int(self.mode=='tapped_cost_foil'))
        self.add('bench','Grizzly Bears',self.actor,'battlefield')
        self.add('foe','Hill Giant',self.foe,'battlefield')
        # Native sacrifice AI has no target offer. Give it one lawful cost;
        # other real owned creatures remain present as tapped/ineligible foils.
        if self.actor==1 and self.mode!='whole_team':
            selected_cost='host' if self.mode=='host_cost' else 'bench' if self.mode=='tapped_cost_foil' else 'cost'
            for i,(ref,seat,zone,cid,state) in enumerate(self.setup):
                if seat==self.actor and ref in ('host','cost','bench'):
                    self.setup[i]=(ref,seat,zone,cid,(state & ~1) if ref==selected_cost else (state | 1))
        self.cast_permanent(target='host')
        whole=self.mode=='whole_team'
        chosen='host' if self.mode=='host_cost' else 'bench' if self.mode=='tapped_cost_foil' else 'cost'
        self.emit('can_activate','source',value=1)
        self.emit('choose_dialog',player=self.actor,value=int(whole))
        if not whole and self.actor==0:self.emit('choose_target',chosen,player=self.actor)
        self.emit('activate','source',value=1)
        self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
        sacrificed='host' if whole else chosen
        self.move(sacrificed,'graveyard')
        self.emit('assert_zone_multiplicity',player=self.actor,zone='graveyard',index=self.id(sacrificed),value=1)
        if sacrificed=='host':self.move('source','graveyard')
        self.mana(self.actor);self.resolve()
        if whole:
            self.effect_gate('cost',4,2);self.pt('bench',4,2);self.stats('foe')
        elif sacrificed!='host':self.effect_gate('host',5,3)
        self.clean()
        for ref in ('host','cost','bench','foe'):
            if self.cards[ref][2]=='battlefield':self.stats(ref)

    def firewake(self):
        self.add('ally','Sliver Construct',self.actor,'battlefield')
        self.add('enemy','Sliver Construct',self.foe,'hand' if self.mode=='enemy_haste' else 'battlefield')
        self.add('foil','Hill Giant',self.foe,'battlefield')
        self.cast_permanent()
        self.prop('source','sick',0)
        if self.mode in ('own_haste','enemy_haste'):
            if self.mode=='enemy_haste':
                self.next_main(self.foe);self.cast_permanent('enemy');self.prop('enemy','sick',0)
                self.attack('enemy',self.foe,2)
            else:self.attack('source',self.actor,1)
            return
        user=self.foe if self.mode=='enemy_cost' else self.actor
        cost='enemy' if user==self.foe else 'source' if self.mode=='source_cost' else 'ally'
        target='enemy' if self.mode=='foreign_target' else 'ally' if cost=='source' else 'source'
        self.mana(user,(1,0,0,0,0,0),write=True);self.emit('refresh')
        self.emit('can_activate_linked_legacy','source',player=user,index=1,value=1)
        self.emit('choose_target',cost,player=user);self.emit('choose_target',target,player=user)
        self.emit('activate_linked_legacy','source',player=user,index=1,value=1)
        self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
        self.mana(user);self.move(cost,'graveyard')
        self.emit('assert_zone_multiplicity',player=user,zone='graveyard',index=self.id(cost),value=1)
        self.resolve()
        base=1 if target=='source' else 2
        self.effect_gate(target,base+2,base+2)
        self.clean();self.stats(target);self.stats('foil')

    def flaring(self):
        self.add('aura','Holy Strength',self.actor,'hand')
        self.add('other','Hill Giant',self.actor,'battlefield')
        if self.mode=='removed':self.add('remove','Disenchant',self.actor,'hand')
        if self.mode=='trample':self.add('blocker','Grizzly Bears',self.foe,'battlefield')
        self.cast_permanent()
        if self.mode!='unenchanted':self.cast_permanent('aura',target='other' if self.mode=='other_aura' else 'source')
        enchanted=self.mode not in ('unenchanted','other_aura')
        self.pt('source',5 if enchanted else 2,6 if enchanted else 2)
        if self.mode=='trample':self.next_own_main()
        n=2 if self.mode=='repeat' else 1
        for i in range(n):
            self.ordinary_activation((0,0,0,0,1,0),expected=enchanted)
            if enchanted:self.resolve();self.pt('source',6+i,6)
            else:self.mana(self.actor,write=True)
        if self.mode=='trample':
            self.emit('begin_attackers');self.emit('attack','source',value=1);self.emit('finish_attackers')
            self.emit('begin_blockers');self.emit('block','blocker',other='source',value=1)
            self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.emit('end_combat')
            self.move('blocker','graveyard');self.life[self.foe]-=4;self.prop('source','damage',2)
        self.clean()
        if self.mode=='removed':
            self.cast_spell('remove',target='aura');self.move('aura','graveyard');self.pt('source',2,2)
            self.emit('can_activate','source',value=0)
        else:self.pt('source',5 if enchanted else 2,6 if enchanted else 2)

    def flowstone(self):
        host_owner=self.foe if self.mode=='foreign' else self.actor
        self.add('host','Hill Giant',host_owner,'battlefield')
        if self.mode=='removed':self.add('remove','Disenchant',self.actor,'hand')
        self.cast_permanent(target='host')
        count=3 if self.mode=='lethal' else 2 if self.mode=='repeat' else 1
        denied=self.mode in ('zero_mana','wrong_color')
        for i in range(count):
            fee=(0,0,0,0,0,1) if self.mode=='wrong_color' else ZERO if self.mode=='zero_mana' else (0,0,0,0,1,0)
            self.ordinary_activation(fee,expected=not denied)
            if denied:self.mana(self.actor,write=True);break
            self.resolve()
            if self.mode=='lethal' and i==2:
                self.move('host','graveyard');self.move('source','graveyard')
                self.emit('assert_zone_multiplicity',player=host_owner,zone='graveyard',index=self.id('host'),value=1)
            else:self.pt('host',4+i,2-i)
        if self.mode=='removed':
            self.cast_spell('remove',target='source');self.move('source','graveyard');self.pt('host',4,2)
        self.clean()
        if self.cards['host'][2]=='battlefield':self.stats('host')

    def lavaclaw(self):
        self.add('land_probe','Stone-Seeder Hierophant',self.actor,'battlefield')
        if self.mode=='elemental':
            self.add('elemental','Earth Elemental',self.actor,'battlefield')
            self.add('coat','Coat of Arms',self.actor,'hand')
        self.emit('play_land','source',value=1);self.resolve();self.move('source','battlefield')
        self.prop('source','tapped',1)
        self.emit('can_target_creature','land_probe',other='source',value=0)
        if self.mode in ('mana_black','mana_red','attack'):self.next_own_main()
        if self.mode in ('mana_black','mana_red'):
            color=1 if self.mode=='mana_black' else 4
            self.emit('choose_color',player=self.actor,value=color)
            self.emit('activate','source',value=1);self.emit('assert_unused_choices',value=0)
            self.emit('assert_stack',value=0);self.prop('source','tapped',1)
            amount=[0]*6;amount[color]=1;self.mana(self.actor,tuple(amount));self.mana(self.actor,write=True)
            return
        self.mana(self.actor,(1,1,0,0,1,0),write=True);self.emit('refresh')
        self.emit('can_activate','source',value=1)
        if self.mode=='attack':self.emit('choose_dialog',player=self.actor,value=1)
        self.emit('activate','source',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
        self.mana(self.actor);self.resolve();self.pt('source',2,2)
        self.emit('can_target_creature','land_probe',other='source',value=1)
        self.prop('source','color',18)
        if self.mode=='elemental':
            self.cast_permanent('coat');self.pt('source',3,3);self.pt('elemental',5,6)
            self.emit('choose_target','source',player=self.actor);self.emit('choose_target','source',player=self.actor);self.emit('activate','land_probe',value=1)
            self.emit('assert_unused_choices',value=0);self.resolve();self.prop('source','tapped',0)
            self.clean();self.prop('source','csvid',LAVACLAW);self.stats('elemental')
            self.emit('can_target_creature','land_probe',other='source',value=0)
            return
        x=0 if self.mode=='pump_zero' else 3 if self.mode in ('pump_three','attack') else 2
        self.mana(self.actor,(x,0,0,0,0,0),write=True);self.emit('refresh');self.emit('can_activate','source',value=1)
        if self.mode=='attack':self.emit('choose_dialog',player=self.actor,value=1)
        self.emit('choose_x',player=self.actor,value=x);self.emit('activate','source',value=1)
        self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.mana(self.actor)
        self.resolve();self.pt('source',2+x,2)
        # A real land-only untap action remains legal while animated.
        self.emit('choose_target','source',player=self.actor);self.emit('choose_target','source',player=self.actor);self.emit('activate','land_probe',value=1)
        self.emit('assert_unused_choices',value=0);self.resolve();self.prop('source','tapped',0)
        if self.mode=='attack':self.attack('source',self.actor,2+x)
        self.clean();self.prop('source','csvid',LAVACLAW);self.prop('source','color',0)
        self.emit('can_target_creature','land_probe',other='source',value=0)

    def stonewright(self):
        if self.mode!='no_partner':self.add('host','Hill Giant',self.actor,'hand' if self.mode=='partner_enters' else 'battlefield')
        if self.mode=='partner_removed':self.add('bounce','Unsummon',self.actor,'hand')
        if self.mode=='control_loss':
            self.add('steal','Control Magic',self.foe,'hand');self.add('bounce','Unsummon',self.actor,'hand')
        self.cast('source')
        if self.mode not in ('no_partner','partner_enters'):
            if self.actor==0:self.emit('choose_trigger','source',player=self.actor)
            if self.mode=='decline':self.emit('choose_cancel_target',player=self.actor)
            else:self.emit('choose_target','host',player=self.actor)
        self.resolve();self.move('source','battlefield')
        if self.mode=='partner_enters':
            self.cast('host')
            if self.actor==0:self.emit('choose_trigger','source',player=self.actor)
            self.resolve();self.move('host','battlefield')
        if self.mode=='partner_removed':self.cast_spell('bounce',target='host');self.move('host','hand')
        if self.mode=='control_loss':self.change_host_controller()
        paired=self.mode not in ('no_partner','partner_removed','decline','control_loss')
        n=2 if self.mode=='repeat' else 1
        host=self.mode in ('paired','repeat','partner_enters')
        for i in range(n):
            def choices():self.emit('choose_dialog',player=self.actor,value=int(host))
            self.ordinary_activation((0,0,0,0,1,0),choices=choices if paired else None,expected=paired)
            if paired:
                self.resolve();self.pt('host' if host else 'source',(3 if host else 1)+i+1,3 if host else 1)
                self.stats('source' if host else 'host')
            else:self.mana(self.actor,write=True)
        self.clean();self.stats('source')
        if paired:self.stats('host')
        if self.mode=='control_loss':self.return_host_to_owner()

    def dragonrage(self):
        self.add('attacker','Hill Giant',self.actor,'battlefield')
        self.add('second','Grizzly Bears',self.actor,'battlefield')
        self.add('bench','Silvercoat Lion',self.actor,'battlefield')
        self.add('enemy','Hill Giant',self.foe,'battlefield')
        n=0 if self.mode in ('zero','opponent_attack') else 2 if self.mode=='two' else 1
        who=self.foe if self.mode=='opponent_attack' else self.actor
        self.emit('turn',player=who);self.emit('begin_attackers')
        if self.mode=='opponent_attack':self.emit('attack','enemy',value=1)
        for ref in ('attacker','second')[:n]:self.emit('attack',ref,value=1)
        self.emit('finish_attackers');self.emit('begin_blockers');self.emit('advance_combat')
        self.cast('source');self.resolve();self.move('source','graveyard')
        self.mana(self.actor,(0,0,0,0,n,0))
        self.emit('can_activate_granted_legacy','bench',index=DRAGONRAGE,value=0)
        if n:
            for i,ref in enumerate(('attacker','second')[:n]):
                self.emit('can_activate_granted_legacy',ref,index=DRAGONRAGE,value=1)
                self.emit('activate_granted_legacy',ref,index=DRAGONRAGE,value=1)
                self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
                self.mana(self.actor,(0,0,0,0,n-i-1,0));self.resolve()
                self.effect_gate(ref,4 if ref=='attacker' else 3,3 if ref=='attacker' else 2)
        self.emit('combat_damage');self.resolve();self.emit('end_combat')
        self.life[self.foe]-=(4 if n else 0)+(3 if n==2 else 0)
        if self.mode=='opponent_attack':self.life[self.actor]-=3
        self.clean()
        if self.mode=='expiry':
            self.mana(self.actor,(0,0,0,0,1,0),write=True);self.emit('refresh')
            self.emit('can_activate_granted_legacy','attacker',index=DRAGONRAGE,value=0)
            self.emit('activate_granted_legacy','attacker',index=DRAGONRAGE,value=0)
            self.mana(self.actor,(0,0,0,0,1,0));self.mana(self.actor,write=True)
        self.stats('attacker');self.stats('second');self.stats('bench')

@lru_cache(maxsize=1)
def pins():return json.loads(PROFILE.read_bytes())
def mode_seats(cid):
    for mode in MODES[cid]:
        for actor in (0,1):yield mode,actor
def classify(record,csvid):
    p=pins()['sources'].get(record.get('name'))
    if csvid not in MODES or not p or p['registry']['csvid']!=csvid or not exact(record,p['oracle']) or record.get('layout')!='normal':raise ValueError('complete pinned implemented granted composition required')
    return dict(csvid=csvid,cost=[2,0,0,0,1,0] if csvid==SCOURGE else [0]*6 if csvid==LAVACLAW else cost_from_oracle(record))
def variants(shape):return [f'{mode}_{actor}' for mode,actor in mode_seats(shape['csvid'])]
def spec(declaration,record):
    p=pins()['sources'].get(record.get('name'))
    if not p:raise ValueError('pinned source required')
    shape=classify(record,p['registry']['csvid']);v=declaration.get('variants')
    if declaration.get('family')!=FAMILY or type(declaration.get('version')) is not int or declaration['version']!=2 or declaration.get('oracle_text')!=record['oracle_text'] or not exact(declaration.get('params'),shape):raise ValueError('whole typed granted composition required')
    if type(v) is not list or not v or any(type(x) is not str for x in v) or len(v)!=len(set(v)) or set(v)-set(variants(shape)):raise ValueError('distinct supported explicit variants required')
    return dict(shape,family=FAMILY)
def validate_witnesses(oracle,rows):
    for group in ('sources','witnesses'):
        for name,p in pins()[group].items():
            row=rows.get(name,{})
            if not exact(oracle.get(name),p['oracle']) or not exact(row,p['registry']) or row.get('kind') not in ('card','token') or row.get('handler') in (None,'NULL','0') or group=='sources' and row['handler']=='manalinkeh_card_dummy':raise ValueError('changed source/witness '+name)
def shaped_steps(rows):
    for raw,step in zip(rows,base_shaped_steps(rows)):
        op,ref,other,prop,player,value,zone,index,color=raw
        if op in ('can_activate_linked_legacy','activate_linked_legacy'):
            step=dict(op=op,ref=ref,player=player,index=index,value=value)
        elif op in ('can_activate_granted_legacy','activate_granted_legacy'):
            step.update(index=index,value=value)
        elif op=='require_card':step['value']=value
        elif op in ('choose_trigger','choose_target','choose_x','choose_cancel_target'):
            step['player']=player
            if op=='choose_x':step['value']=value
        yield step
def expand(name,csvid,declaration,shape,selected,rows,oracle):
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
            _recipe=dict(family=FAMILY,version=2,variant=variant,params=declaration['params'],oracle_text=declaration['oracle_text'],untested_components=GAPS.get(csvid,[]))))
    return cases
