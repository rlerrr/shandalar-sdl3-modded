"""Private real upkeep, library, keyword, copy and control pilot boards."""

from functools import lru_cache
import json
from pathlib import Path

from death_counter_trigger_recipes import exact
from recipes import cost_from_oracle
from upkeep_followup_movement_and_control_recipes import Scene as UpkeepScene, shaped_steps as base_shaped_steps, ZONE, ZERO

FAMILY = 'upkeep_control_and_selection'
LABEL = 'UpkeepControlAndSelectionRecipe'
SEED = 902
PROFILE = Path(__file__).with_name('data') / f'{FAMILY}_wave9_profiles.json'



KINDRED, EFFORT, CRYPTOPLASM, DOMINUS = 12146, 7800, 11436, 9765
MODES = {
    KINDRED: ('matched_five', 'ordered_bottom', 'wrong_type', 'short', 'empty', 'decline_look', 'decline_card', 'foe_upkeep'),
    EFFORT: ('flying', 'fear', 'first_strike', 'double_strike', 'landwalk', 'protection',
             'trample', 'vigilance', 'expired', 'foe_upkeep', 'enemy_scope'),
    CRYPTOPLASM: ('own_copy', 'foreign_copy', 'copy_again', 'decline', 'foe_upkeep'),
    DOMINUS: ('blue_creature', 'red_land', 'mixed_artifact', 'expiry', 'flying',
              'own_target', 'decline', 'foe_upkeep'),
}
DONORS = {
    'flying': 'Wind Drake', 'fear': 'Severed Legion', 'first_strike': 'Youthful Knight',
    'double_strike': 'Fencing Ace', 'landwalk': 'River Boa', 'protection': 'White Knight',
    'trample': 'War Mammoth', 'vigilance': 'Steadfast Guard',
}

ORIGINAL = frozenset(MODES)
EFREET, ERHNAM, PAGE, GABRIEL, PRESERVE, GATE, HALFDANE = 10394,416,10272,644,4476,6670,664
HOKORI, WILDS, KARONA, TAX, GUILE, NARCOLEPSY, OATH = 7488,13304,6543,710,3204,10998,3524
PRECOG, PUCA, RAT, WATERS, SANDS, TIDAL, MAMMOTH = 3232,9635,8273,4747,2773,13649,4789
CHAOS, ORRERY, ADVOKIST = 1887,16392,16619
MODES.update({
    EFREET: ('own_only','three_indestructible','foe_upkeep'),
    ERHNAM: ('forestwalk','no_forest','wall_only','foe_upkeep'),
    PAGE: ('life','mill','keep','drain','empty_scan','foe_upkeep'),
    GABRIEL: ('flying','first_strike','trample','rampage','change_choice'),
    PRESERVE: ('both_creatures','noncreature','foe_upkeep'),
    GATE: ('artifact','creature','enchantment','land','nonpermanent','decline'),
    HALFDANE: ('own','foreign','pumped','next_upkeep'),
    HOKORI: ('both','land_creature','removed'),
    WILDS: ('land','nonland','foe_upkeep'),
    KARONA: ('fresh_attack','both_upkeeps','avatar_choice'),
    TAX: ('three','one','decline_search','equal'),
    GUILE: ('reverse','short','decline','foe_upkeep'),
    NARCOLEPSY: ('foreign','own','already_tapped'),
    OATH: ('owner_search','enemy_search','equal','decline','shroud'),
    PRECOG: ('bottom','keep','shroud','foe_upkeep'),
    PUCA: ('equal','lesser','ownership','decline','higher_only'),
    RAT: ('rat','decline','wrong_type','fear'),
    WATERS: ('both','land_creature','removed'),
    SANDS: ('toggle','other_upkeep','removed'),
    TIDAL: ('tap','untap','decline','both_upkeeps'),
    MAMMOTH: ('opponent_more','tie','own_more','foe_upkeep'),
    CHAOS: ('even','odd','fresh','old_haste','first_strike','shroud'),
    ORRERY: ('owner_draw','enemy_draw','held','additional_land','additional_land_enemy'),
    ADVOKIST: ('both','owner_only','enemy_only','decline','expiry'),
})



def seats(cid, mode):
    human_only = cid == KINDRED and mode in ('decline_look','decline_card') or cid in (GUILE,RAT,TIDAL,PUCA) and mode == 'decline' or cid == PRECOG and mode == 'keep'
    return (0,) if human_only else (0,1)


class Scene(UpkeepScene):
    def cast(self, ref, target=None, *, replace_cost=None, mode=None, setup_choice=None):
        if self.cid != DOMINUS or ref != 'source':
            return super().cast(ref, target, replace_cost=replace_cost, mode=mode, setup_choice=setup_choice)
        # Exactly one hybrid combination is affordable in each declared pool.
        if self.mode == 'red_land':
            payment = (0, 0, 0, 0, 5, 0)
        elif self.mode == 'mixed_artifact':
            payment = (0, 0, 3, 0, 2, 0)
        else:
            payment = (0, 0, 5, 0, 0, 0)
        assert self.oracle[self.name]['mana_cost'] == '{U/R}{U/R}{U/R}{U/R}{U/R}'
        self.mana(self.actor, payment, write=True)
        self.emit('refresh')
        self.emit('cast', ref, value=1)
        self.emit('assert_unused_choices', value=0)
        self.emit('assert_stack', value=1)
        self.prop(ref, 'in_hand', 0)
        self.mana(self.actor)

    def accept_trigger(self, identity='source'):
        if self.actor == 0:
            self.emit('choose_trigger', identity, player=self.actor)

    def battle(self, attacker, *, player=None, blocker=None, legal=True, damage=0, vigilant=False):
        who = self.actor if player is None else player
        self.emit('turn', player=who)
        self.emit('begin_attackers')
        self.emit('attack', attacker, value=1)
        self.prop(attacker, 'tapped', int(not vigilant))
        self.emit('finish_attackers')
        self.emit('begin_blockers')
        if blocker:
            self.emit('block', blocker, other=attacker, value=int(legal))
        self.emit('advance_combat')
        self.prop(attacker, 'blocked', int(bool(blocker) and legal))
        self.emit('combat_damage')
        self.resolve()
        self.emit('end_combat')
        self.life[1-who] -= damage

    def kindred(self):
        mode = self.mode
        self.add('host', 'Hill Giant', self.actor, 'battlefield')
        self.add('foe_host', 'Wind Drake', self.foe, 'battlefield')
        if mode == 'empty':
            payload = []
        elif mode == 'short':
            payload = [('found', 'Thundering Giant'), ('rest_0', 'Plains')]
        elif mode == 'ordered_bottom':
            payload = [('found','Thundering Giant'),('rest_0','Plains'),('rest_1','Island'),
                       ('rest_2','Lightning Bolt'),('rest_3','Giant Growth'),('behind','Forest')]
        elif mode == 'wrong_type':
            payload = [('wrong', 'Wind Drake'), *[(f'rest_{i}', 'Plains') for i in range(4)],
                       ('behind', 'Thundering Giant')]
        else:
            payload = [('found', 'Thundering Giant'), *[(f'rest_{i}', 'Plains') for i in range(4)],
                       ('behind', 'Island')]
        self.select_library(payload)
        self.cast_permanent(target='host')
        self.upkeep(self.foe)
        self.receipts()
        if mode == 'foe_upkeep':
            return
        accept = mode != 'decline_look'
        chosen = 'found' if mode in ('matched_five', 'ordered_bottom', 'short') else None
        viewed = self.zones[self.actor]['library'][:5]
        remainder = [ref for ref in viewed if ref != chosen]
        if mode == 'ordered_bottom':
            remainder.reverse()

        def choices():
            if not accept:
                return
            self.accept_trigger()
            if self.actor == 0 and viewed:
                if chosen:
                    self.emit('choose_zone_card', player=0, value=self.id(chosen))
                else:
                    self.emit('choose_zone', player=0, value=-1)
            # AI selects its matching creature directly. Both seats use the
            # actual ordered bottom selector for the remaining window.
            for ref in remainder[:-1]:
                self.emit('choose_zone_card', player=self.actor, value=self.id(ref))

        self.upkeep(self.actor, choices)
        if not accept:
            return
        if chosen:
            self.move(chosen, 'battlefield')
            self.emit('bind_permanent', chosen, player=self.actor, value=self.id(chosen), index=-1)
            self.stats(chosen)
        window = set(viewed)
        outside = [ref for ref in self.zones[self.actor]['library'] if ref not in window]
        self.zones[self.actor]['library'] = outside + remainder
        self.prop('host', 'power', 3)
        self.prop('host', 'toughness', 3)
        self.prop('foe_host', 'in_play', 1)

    def effort(self):
        mode = self.mode
        keyword = mode if mode in DONORS else 'flying'
        self.add('recipient', 'Hill Giant', self.actor, 'battlefield')
        self.add('donor', DONORS[keyword], self.foe if mode == 'enemy_scope' else self.actor, 'battlefield')
        if mode == 'foe_upkeep':
            self.add('attacker', 'Suntail Hawk', self.foe, 'battlefield')
        else:
            blocker = 'Hill Giant' if mode == 'first_strike' else 'Suntail Hawk' if mode == 'trample' else 'Scathe Zombies' if mode == 'protection' else 'Grizzly Bears'
            self.add('blocker', blocker, self.foe, 'battlefield')
        if mode == 'landwalk':
            self.add('island', 'Island', self.foe, 'battlefield')
        if mode == 'protection':
            self.add('black_probe', 'Disfigure', self.foe, 'hand')
        if mode == 'expired':
            self.add('bounce', 'Unsummon', self.actor, 'hand')
        self.cast_permanent()
        self.upkeep(self.foe)
        self.stats('recipient')
        if mode == 'foe_upkeep':
            self.battle('attacker', player=self.foe, blocker='recipient')
            self.move('attacker', 'graveyard')
            self.prop('recipient', 'damage', 1)
            return
        if mode == 'expired':
            self.cast_spell('bounce', target='donor')
            self.move('donor', 'hand')
        self.upkeep(self.actor)
        self.stats('recipient')
        if mode == 'protection':
            self.emit('can_target_creature', 'black_probe', other='recipient', value=0)
        if mode == 'double_strike':
            self.battle('recipient', damage=6)
            return
        if mode == 'vigilance':
            self.battle('recipient', damage=3, vigilant=True)
            return
        evasion = mode in ('flying', 'fear', 'landwalk', 'protection')
        hit = 3 if evasion else 2 if mode == 'trample' else 0
        self.battle('recipient', blocker='blocker', legal=not evasion, damage=hit)
        if evasion:
            self.prop('blocker', 'in_play', 1)
            self.prop('recipient', 'damage', 0)
        else:
            self.move('blocker', 'graveyard')
            self.prop('recipient', 'damage', 0 if mode == 'first_strike' else 1 if mode == 'trample' else 2)

    def cryptoplasm(self):
        mode = self.mode
        self.add('own_template', 'Hill Giant', self.actor, 'battlefield')
        self.add('foreign_template', 'Wind Drake', self.foe, 'battlefield')
        self.add('ground', 'Grizzly Bears', self.foe, 'battlefield')
        if mode == 'copy_again':
            self.add('printed_identity', self.name, self.actor, 'hand')
        self.cast_permanent()
        self.stats('source')
        self.upkeep(self.foe)
        self.stats('source')
        if mode == 'foe_upkeep':
            return
        target = 'foreign_template' if mode == 'foreign_copy' else 'own_template'

        def choose(first=True):
            if mode == 'decline':
                if self.actor == 1:
                    self.emit('choose_cancel_target', player=1)
                return
            self.accept_trigger('source' if first else 'printed_identity')
            self.emit('choose_target', target if first else 'foreign_template', player=self.actor)

        self.upkeep(self.actor, choose)
        if mode == 'decline':
            self.stats('source')
            return
        self.cards['source'] = self.cards[target][0], self.actor, 'battlefield'
        self.stats('source')
        if mode == 'copy_again':
            self.receipts()
            self.upkeep(self.foe)
            self.stats('source')
            self.upkeep(self.actor, lambda: choose(False))
            self.cards['source'] = 'Wind Drake', self.actor, 'battlefield'
            self.stats('source')
        if mode in ('foreign_copy', 'copy_again'):
            self.battle('source', blocker='ground', legal=False, damage=2)

    def moved_controller(self, ref, seat):
        name, prior, zone = self.cards[ref]
        assert zone == 'battlefield' and seat != prior
        self.zones[prior][zone].remove(ref)
        self.zones[seat][zone].append(ref)
        self.cards[ref] = name, seat, zone

    def spend_available(self, ref, *, target=None):
        if target:
            self.emit('choose_target', target, player=self.cards[ref][1])
        self.emit('cast', ref, value=1)
        self.emit('assert_unused_choices', value=0)
        self.mana(self.cards[ref][1])
        self.resolve()
        kind = self.oracle[self.cards[ref][0]]['type_line']
        self.move(ref, 'graveyard' if kind.startswith(('Instant', 'Sorcery')) else 'battlefield')

    def dominus(self):
        mode = self.mode
        owner = self.actor if mode == 'own_target' else self.foe
        victim = 'Forest' if mode == 'red_land' else 'Sol Ring' if mode == 'mixed_artifact' else 'Hill Giant'
        self.add('victim', victim, owner, 'battlefield')
        if mode == 'flying':
            self.add('ground', 'Grizzly Bears', self.foe, 'battlefield')
        if mode in ('red_land', 'mixed_artifact'):
            spender = 'Giant Growth' if mode == 'red_land' else 'Mind Stone'
            self.add('foe_spend', spender, self.foe, 'hand')
            self.add('own_spend', spender, self.actor, 'hand')
        self.cast_permanent()
        self.stats('source')
        self.upkeep(self.foe)
        if mode == 'foe_upkeep':
            self.prop('victim', 'in_play', 1)
            return
        if owner == self.foe:
            if victim == 'Hill Giant':
                self.battle('victim', player=self.foe, damage=3)
            else:
                self.emit('turn', player=self.foe)
                self.emit('activate', 'victim', value=1)
                self.mana(self.foe, (0, 0, 0, 1, 0, 0) if mode == 'red_land' else (2, 0, 0, 0, 0, 0))
                self.spend_available('foe_spend', target='source' if mode == 'red_land' else None)
            self.prop('victim', 'tapped', 1)

        def choose():
            if mode == 'decline':
                if self.actor == 1:
                    self.emit('choose_cancel_target', player=1)
                return
            self.accept_trigger()
            self.emit('choose_target', 'victim', player=self.actor)

        self.upkeep(self.actor, choose)
        if mode == 'decline':
            self.prop('victim', 'tapped', 1)
            return
        if owner == self.foe:
            self.moved_controller('victim', self.actor)
            self.emit('bind_permanent', 'borrowed', player=self.actor, value=self.id('victim'), index=-1)
        else:
            self.emit('bind_permanent', 'borrowed', player=self.actor, value=self.id('victim'), index=-1)
        self.prop('borrowed', 'tapped', 0)
        self.receipts()
        self.emit('turn', player=self.actor)
        if mode in ('red_land', 'mixed_artifact'):
            self.emit('activate', 'borrowed', value=1)
            self.mana(self.actor, (0, 0, 0, 1, 0, 0) if mode == 'red_land' else (2, 0, 0, 0, 0, 0))
            self.spend_available('own_spend', target='source' if mode == 'red_land' else None)
        elif mode == 'flying':
            self.battle('source', blocker='ground', legal=False, damage=4)
        else:
            self.battle('borrowed', damage=3)
        if mode == 'expiry':
            self.emit('advance_turn')
            self.moved_controller('victim', self.foe)
            self.receipts()
            self.emit('bind_permanent', 'restored', player=self.foe, value=self.id('victim'), index=-1)
            self.prop('restored','csvid',self.id('victim'))
            self.prop('restored','power',3)
            self.prop('restored','toughness',3)

    def library(self, player, payload):
        refs = set(self.zones[player]['library'])
        self.setup = [row for row in self.setup if row[0] not in refs]
        for ref in refs:
            del self.cards[ref]
        self.zones[player]['library'] = []
        for ref, name in payload:
            self.add(ref, name, player, 'library')

    def efreet(self):
        many = self.mode == 'three_indestructible'
        self.add('own_choice', 'Darksteel Relic' if many else 'Hill Giant', self.actor, 'battlefield')
        self.add('own_land', 'Forest', self.actor, 'battlefield')
        if many:
            self.add('enemy_a', 'Darksteel Myr', self.foe, 'battlefield')
            self.add('enemy_b', 'Darksteel Relic', self.foe, 'battlefield')
        self.cast_permanent()
        self.upkeep(self.foe)
        if self.mode == 'foe_upkeep':
            return
        def choose():
            self.emit('choose_target', 'own_choice', player=self.actor)
            if many:
                self.emit('choose_target', 'enemy_a', player=self.actor)
                self.emit('choose_target', 'enemy_b', player=self.actor)
        self.upkeep(self.actor, choose)
        if not many:
            self.move('own_choice', 'graveyard')
        self.prop('own_land', 'in_play', 1)
        self.stats('source')

    def erhnam(self):
        if self.mode != 'no_forest':
            self.add('forest', 'Forest', self.actor, 'battlefield')
        self.add('wall', 'Wall of Wood', self.actor, 'battlefield')
        self.add('recipient', 'Wall of Wood' if self.mode == 'wall_only' else 'Hill Giant', self.foe, 'battlefield')
        self.cast_permanent()
        self.upkeep(self.foe)
        if self.mode == 'foe_upkeep':
            return
        def choose():
            # The production AI selects the sole eligible non-Wall itself.
            if self.mode != 'wall_only' and self.actor == 0:
                self.emit('choose_target', 'recipient', player=self.actor)
        self.upkeep(self.actor, choose)
        if self.mode == 'wall_only':
            self.stats('recipient')
            return
        self.upkeep(self.foe)
        legal = self.mode == 'no_forest'
        self.battle('recipient', player=self.foe, blocker='wall', legal=legal, damage=0 if legal else 3)
        if legal:
            self.move('wall', 'graveyard')
        self.stats('recipient', damage=0)

    def page(self):
        self.select_library([] if self.mode == 'empty_scan' else [('top','Lightning Bolt'),('behind','Forest')])
        self.cast_permanent()
        self.upkeep(self.foe)
        if self.mode == 'foe_upkeep':
            return
        option = 0 if self.mode == 'life' else 2 if self.mode == 'drain' else 1
        def choose():
            self.emit('choose_dialog', player=self.actor, value=option)
            if option == 1 and self.mode != 'empty_scan':
                # The actual button labelled Into grave? means mill. Clicking
                # the displayed card keeps it on top.
                if self.mode == 'mill':
                    self.emit('choose_zone', player=self.actor, value=-1)
                else:
                    self.emit('choose_zone_card', player=self.actor, value=self.id('top'))
        self.upkeep(self.actor, choose)
        if self.mode == 'life':
            self.life[self.actor] += 2
        elif self.mode == 'drain':
            self.life[self.foe] -= 1
        elif self.mode == 'mill':
            self.move('top','graveyard')

    def gabriel(self):
        mode = self.mode
        self.add('blocker','Hill Giant' if mode == 'first_strike' else 'Grizzly Bears',self.foe,'battlefield')
        if mode == 'rampage':
            self.add('other_blocker','Wall of Ice',self.foe,'battlefield')
            self.add('bounce','Unsummon',self.actor,'hand')
        self.cast_permanent()
        self.upkeep(self.foe)
        choice = {'flying':0,'first_strike':1,'trample':2,'rampage':3,'change_choice':0}[mode]
        self.upkeep(self.actor,lambda: self.emit('choose_dialog',player=self.actor,value=choice))
        if mode == 'change_choice':
            self.upkeep(self.foe)
            self.upkeep(self.actor,lambda: self.emit('choose_dialog',player=self.actor,value=1))
        if mode == 'rampage':
            self.emit('turn',player=self.actor)
            self.emit('begin_attackers')
            self.emit('attack','source',value=1)
            self.emit('finish_attackers')
            self.emit('begin_blockers')
            self.emit('block','blocker',other='source',value=1)
            self.emit('block','other_blocker',other='source',value=1)
            self.emit('advance_combat')
            self.resolve()
            self.prop('source','power',7)
            self.prop('source','toughness',7)
            # A real paid bounce after the block trigger avoids allocating
            # combat damage to several blockers while preserving Rampage.
            self.cast_spell('bounce',target='source')
            self.move('source','hand')
            self.emit('combat_damage')
            self.resolve()
            self.emit('end_combat')
            return
        flying = mode == 'flying'
        trample = mode == 'trample'
        self.battle('source',blocker='blocker',legal=not flying,damage=4 if flying else 2 if trample else 0)
        if not flying:
            self.move('blocker','graveyard')
        self.prop('source','damage',2 if trample else 0)

    def game_preserve(self):
        self.library(self.actor,[('own_reveal','Hill Giant'),('own_behind','Forest')])
        self.library(self.foe,[('enemy_reveal','Lightning Bolt' if self.mode == 'noncreature' else 'Grizzly Bears'),
                               ('enemy_behind','Island')])
        self.cast_permanent()
        self.upkeep(self.foe)
        if self.mode == 'foe_upkeep':
            return
        def reveal_acknowledgments():
            if self.actor == 0:
                self.emit('choose_dialog',player=0,value=0)
                self.emit('choose_dialog',player=0,value=0)
        self.upkeep(self.actor,reveal_acknowledgments)
        if self.mode == 'both_creatures':
            self.move('own_reveal','battlefield')
            self.move('enemy_reveal','battlefield')
            for ref in ('own_reveal','enemy_reveal'):
                self.emit('bind_permanent',ref,player=self.cards[ref][1],value=self.id(ref),index=-1)
                self.stats(ref)

    def gate(self):
        chosen = {'artifact':'Darksteel Relic','creature':'Hill Giant','enchantment':'Fervor',
                  'land':'Forest','nonpermanent':'Lightning Bolt','decline':'Hill Giant'}[self.mode]
        for player in (self.actor,self.foe):
            self.library(player,[(f'card_{player}',chosen),(f'behind_{player}','Plains')])
        self.cast_permanent()
        def choice(player):
            self.emit('choose_zone',player=0,value=-1)
            if self.mode != 'nonpermanent':
                self.emit('choose_dialog',player=player,value=int(self.mode == 'decline'))
        for player in (self.foe,self.actor):
            self.upkeep(player,lambda player=player: choice(player))
            if self.mode not in ('decline','nonpermanent'):
                self.move(f'card_{player}','battlefield')
            self.receipts()

    def halfdane(self):
        self.add('own_template','Hill Giant',self.actor,'battlefield')
        self.add('enemy_template','Wind Drake',self.foe,'battlefield')
        if self.mode == 'pumped':
            self.add('growth','Oakenform',self.actor,'hand')
        self.cast_permanent()
        if self.mode == 'pumped':
            self.cast_permanent('growth',target='own_template')
        self.upkeep(self.foe)
        if self.mode == 'pumped':
            self.prop('own_template','power',6)
            self.prop('own_template','toughness',6)
        target = 'enemy_template' if self.mode in ('foreign','next_upkeep') else 'own_template'
        self.upkeep(self.actor,lambda: self.emit('choose_target',target,player=self.actor))
        size = 6 if self.mode == 'pumped' else 2 if target == 'enemy_template' else 3
        for prop in ('power','toughness'):
            self.prop('source',prop,size)
        self.receipts()
        self.upkeep(self.foe)
        for prop in ('power','toughness'):
            self.prop('source',prop,size)
        if self.mode == 'next_upkeep':
            self.upkeep(self.actor,lambda: self.emit('choose_target','own_template',player=self.actor))
            self.stats('source')

    def limited_untap(self):
        for player in (self.actor,self.foe):
            self.add(f'land_a_{player}','Dryad Arbor' if self.mode == 'land_creature' else 'Forest',player,'battlefield',state=1)
            self.add(f'land_b_{player}','Island',player,'battlefield',state=1)
            self.add(f'creature_{player}','Wind Drake',player,'battlefield',state=1)
            self.add(f'artifact_{player}','Darksteel Relic',player,'battlefield',state=1)
        if self.mode == 'removed':
            self.add('bounce','Boomerang',self.actor,'hand')
        self.cast_permanent()
        if self.mode == 'removed':
            self.cast_spell('bounce',target='source')
            self.move('source','hand')
        for player in (self.foe,self.actor):
            self.emit('advance_turn')
            self.emit('untap_step',player=player)
            restricted = self.mode != 'removed'
            for kind in ('land_a','land_b'):
                self.prop(f'{kind}_{player}','tapped',int(restricted))
            for kind in ('creature','artifact'):
                self.prop(f'{kind}_{player}','tapped',0)
            if restricted:
                self.emit('choose_target',f'land_a_{player}',player=player)
            self.emit('upkeep_step',player=player)
            self.resolve()
            self.prop(f'land_a_{player}','tapped',0)
            self.prop(f'land_b_{player}','tapped',int(restricted))

    def wilds(self):
        land = self.mode != 'nonland'
        self.select_library([('top','Forest' if land else 'Hill Giant'),('behind','Island')])
        self.cast_permanent()
        self.upkeep(self.foe)
        if self.mode == 'foe_upkeep':
            return
        def choose():
            if self.actor == 0:
                self.emit('choose_zone',player=0,value=-1)
        self.upkeep(self.actor,choose)
        if land:
            self.move('top','battlefield')

    def karona_attack(self, attacker, player, *, avatar=False):
        self.emit('turn',player=player)
        self.emit('begin_attackers')
        self.emit('attack',attacker,value=1)
        self.emit('choose_dialog',player=player,value=2)
        self.emit('choose_target',attacker if avatar else 'own_giant',player=player)
        self.emit('choose_dialog',player=player,value=0)
        self.emit('finish_attackers')
        self.resolve()
        for ref in ('own_giant','enemy_giant'):
            self.prop(ref,'power',3 if avatar else 6)
            self.prop(ref,'toughness',3 if avatar else 6)
        self.prop(attacker,'power',8 if avatar else 5)
        self.emit('begin_blockers')
        self.emit('advance_combat')
        self.emit('combat_damage')
        self.resolve()
        self.emit('end_combat')
        self.life[1-player] -= 8 if avatar else 5

    def karona(self):
        self.add('own_giant','Hill Giant',self.actor,'battlefield')
        self.add('enemy_giant','Hill Giant',self.foe,'battlefield')
        self.cast_permanent()
        if self.mode != 'both_upkeeps':
            self.karona_attack('source',self.actor,avatar=self.mode == 'avatar_choice')
            return
        self.upkeep(self.foe)
        self.moved_controller('source',self.foe)
        self.emit('bind_permanent','current',player=self.foe,value=self.id('source'),index=-1)
        self.prop('current','tapped',0)
        self.karona_attack('current',self.foe)
        self.upkeep(self.actor)
        self.moved_controller('source',self.actor)
        self.emit('bind_permanent','current',player=self.actor,value=self.id('source'),index=-1)
        self.prop('current','tapped',0)
        for ref in ('own_giant','enemy_giant'):
            self.stats(ref)
        self.karona_attack('current',self.actor)

    def land_tax(self):
        self.add('own_land','Mountain',self.actor,'battlefield')
        self.add('foe_land_a','Island',self.foe,'battlefield')
        if self.mode != 'equal':
            self.add('foe_land_b','Plains',self.foe,'battlefield')
        self.select_library([('forest','Forest'),('plains','Plains'),('island','Island'),('foil','Lightning Bolt')])
        self.cast_permanent()
        self.upkeep(self.foe)
        selected = ('forest','plains','island') if self.mode == 'three' else ('forest',) if self.mode == 'one' else ()
        def choose():
            if self.mode == 'equal':
                return
            self.accept_trigger()
            for ref in selected:
                self.emit('choose_zone_card',player=self.actor,value=self.id(ref))
            if len(selected) < 3:
                self.emit('choose_zone',player=self.actor,value=-1)
        self.upkeep(self.actor,choose)
        if self.mode != 'equal':
            for ref in selected:
                self.move(ref,'hand')
            self.shuffles[self.actor] += 1

    def guile(self):
        if self.actor == 1:
            payload = [(f'first_{i}','Forest') for i in range(2 if self.mode == 'short' else 3)]
            if self.mode != 'short':
                payload += [('behind','Island')]
        else:
            payload = [('first','Forest'),('second','Mountain'),('third','Lightning Bolt'),('behind','Island')]
            if self.mode == 'short':
                payload = payload[:2]
        self.select_library(payload)
        self.cast_permanent()
        self.upkeep(self.foe)
        if self.mode == 'foe_upkeep':
            return
        window = self.zones[self.actor]['library'][:3]
        order = list(reversed(window)) if self.actor == 0 else window
        def choose():
            if self.mode != 'decline':
                self.accept_trigger()
                if self.actor == 0:
                    # Each pick moves one card to the front of the unchanged
                    # window; Done then commits that complete order.
                    for ref in window[1:]:
                        self.emit('choose_zone_card',player=0,value=self.id(ref))
                    self.emit('choose_zone',player=0,value=-1)
        self.upkeep(self.actor,choose)
        if self.mode != 'decline':
            self.zones[self.actor]['library'][:len(order)] = order

    def narcolepsy(self):
        owner = self.foe if self.mode == 'foreign' else self.actor
        self.add('host','Hill Giant',owner,'battlefield',state=int(self.mode == 'already_tapped'))
        self.cast_permanent(target='host')
        for player in (self.foe,self.actor):
            self.emit('advance_turn')
            self.emit('untap_step',player=player)
            if player == owner:
                self.prop('host','tapped',0)
            self.emit('upkeep_step',player=player)
            self.resolve()
            self.prop('host','tapped',1)

    def oath(self):
        enemy_search = self.mode == 'enemy_search'
        needy = self.foe if enemy_search else self.actor
        rich = 1-needy
        self.add('poor_land','Forest',needy,'battlefield')
        self.add('rich_land_a','Island',rich,'battlefield')
        if self.mode != 'equal':
            self.add('rich_land_b','Plains',rich,'battlefield')
        if self.mode == 'shroud':
            self.add('mask','Ivory Mask',rich,'battlefield')
        for player in (self.actor,self.foe):
            self.library(player,[(f'find_{player}','Mountain'),(f'left_{player}','Forest')])
        self.cast_permanent()
        def choose(player):
            if player != needy or self.mode in ('equal','shroud'):
                return
            # This handler's outer search menu is owned by the enchantment
            # controller; the actual library selector belongs to the active seat.
            self.emit('choose_dialog',player=self.actor,value=int(self.mode == 'decline'))
            if self.mode != 'decline':
                self.emit('choose_zone_card',player=player,value=self.id(f'find_{player}'))
        for player in (self.foe,self.actor):
            self.upkeep(player,lambda player=player: choose(player))
            if player == needy and self.mode not in ('equal','shroud','decline'):
                self.move(f'find_{player}','battlefield')
                self.shuffles[player] += 1
            self.receipts()

    def precognition(self):
        self.library(self.actor,[('own_first','Forest'),('own_second','Plains')])
        self.library(self.foe,[('looked','Mountain'),('enemy_second','Island'),('enemy_third','Lightning Bolt')])
        if self.mode == 'shroud':
            self.add('mask','Ivory Mask',self.foe,'battlefield')
        self.cast_permanent()
        self.upkeep(self.foe)
        if self.mode == 'foe_upkeep':
            return
        def choose():
            if self.actor == 0 and self.mode != 'shroud':
                if self.mode == 'keep':
                    self.emit('choose_zone',player=0,value=-1)
                else:
                    self.emit('choose_zone_card',player=0,value=self.id('looked'))
        self.upkeep(self.actor,choose)
        if self.mode == 'bottom':
            self.zones[self.foe]['library'] = ['enemy_second','enemy_third','looked']

    def puca(self):
        self.add('mine','Hill Giant',self.actor,'battlefield')
        enemy = 'Giant Spider' if self.mode == 'equal' else 'Air Elemental' if self.mode == 'higher_only' else 'Wind Drake'
        self.add('theirs',enemy,self.foe,'battlefield')
        self.add('land_foil','Forest',self.foe,'battlefield')
        if self.mode == 'ownership':
            self.add('bounce_a','Unsummon',self.actor,'hand')
            self.add('bounce_b','Unsummon',self.actor,'hand')
        self.cast_permanent()
        self.upkeep(self.foe)
        def choose():
            if self.mode == 'decline':
                return
            self.accept_trigger()
            self.emit('choose_target','mine',player=self.actor)
            if self.mode != 'higher_only':
                self.emit('choose_target','theirs',player=self.actor)
        self.upkeep(self.actor,choose)
        if self.mode in ('decline','higher_only'):
            return
        self.moved_controller('mine',self.foe)
        self.moved_controller('theirs',self.actor)
        self.receipts()
        if self.mode == 'ownership':
            self.emit('bind_permanent','foreign_owned',player=self.actor,value=self.id('theirs'),index=-1)
            self.emit('bind_permanent','own_owned',player=self.foe,value=self.id('mine'),index=-1)
            self.emit('turn',player=self.actor)
            for spell,target,ref,owner in (('bounce_a','foreign_owned','theirs',self.foe),
                                            ('bounce_b','own_owned','mine',self.actor)):
                self.cast_spell(spell,target=target)
                name,controller,zone = self.cards[ref]
                self.zones[controller][zone].remove(ref)
                self.zones[owner]['hand'].append(ref)
                self.cards[ref] = name,owner,'hand'

    def ratcatcher(self):
        self.select_library([('find','Grizzly Bears' if self.mode == 'wrong_type' else 'Typhoid Rats'),
                             ('left','Forest')])
        if self.mode == 'fear':
            self.add('ground','Grizzly Bears',self.foe,'battlefield')
        self.cast_permanent()
        self.upkeep(self.foe)
        def choose():
            if self.mode == 'decline':
                return
            self.accept_trigger()
            if self.mode == 'wrong_type':
                self.emit('choose_zone',player=self.actor,value=-1)
            else:
                self.emit('choose_zone_card',player=self.actor,value=self.id('find'))
        self.upkeep(self.actor,choose)
        if self.mode != 'decline':
            self.shuffles[self.actor] += 1
            if self.mode != 'wrong_type':
                self.move('find','hand')
        if self.mode == 'fear':
            self.battle('source',blocker='ground',legal=False,damage=4)

    def sands(self):
        for player in (self.actor,self.foe):
            self.add(f'land_{player}','Forest',player,'battlefield',state=1)
            self.add(f'creature_{player}','Hill Giant',player,'battlefield',state=1)
            self.add(f'artifact_{player}','Darksteel Relic',player,'battlefield')
            self.add(f'enchantment_{player}','Fervor',player,'battlefield',state=1)
        if self.mode == 'removed':
            self.add('remove','Disenchant',self.actor,'hand')
        self.cast_permanent()
        if self.mode == 'removed':
            self.cast_spell('remove',target='source')
            self.move('source','graveyard')
        for player in (self.foe,self.actor):
            self.emit('advance_turn')
            self.emit('untap_step',player=player)
            for kind in ('land','creature','enchantment'):
                self.prop(f'{kind}_{player}','tapped',int(self.mode != 'removed'))
            self.prop(f'artifact_{player}','tapped',0)
            self.emit('upkeep_step',player=player)
            self.resolve()
            for kind in ('land','creature'):
                self.prop(f'{kind}_{player}','tapped',0)
            self.prop(f'artifact_{player}','tapped',int(self.mode != 'removed'))
            self.prop(f'enchantment_{player}','tapped',int(self.mode != 'removed'))
            if player == self.actor and self.mode != 'removed':
                self.prop('source','tapped',1)
            if self.mode == 'other_upkeep':
                return

    def tidal(self):
        self.add('target','Forest' if self.mode == 'both_upkeeps' else 'Darksteel Relic',
                 self.foe if self.mode == 'both_upkeeps' else self.actor,'battlefield',state=int(self.mode == 'untap'))
        self.cast_permanent()
        def choose(untap):
            if self.mode == 'decline':
                return
            self.accept_trigger()
            self.emit('choose_target','target',player=self.actor)
            self.emit('choose_dialog',player=self.actor,value=int(untap))
        self.upkeep(self.foe,lambda: choose(self.mode == 'untap'))
        self.prop('target','tapped',0 if self.mode in ('untap','decline') else 1)
        if self.mode == 'both_upkeeps':
            self.upkeep(self.actor,lambda: choose(True))
            self.prop('target','tapped',0)

    def mammoth(self):
        count = 2 if self.mode in ('opponent_more','foe_upkeep','own_more') else 1
        for i in range(count):
            self.add(f'enemy_{i}','Grizzly Bears',self.foe,'battlefield')
        if self.mode == 'own_more':
            self.add('ally_a','Hill Giant',self.actor,'battlefield')
            self.add('ally_b','Wind Drake',self.actor,'battlefield')
        self.cast_permanent()
        self.upkeep(self.foe)
        if self.mode == 'foe_upkeep':
            return
        self.upkeep(self.actor)
        if self.mode == 'opponent_more':
            self.moved_controller('source',self.foe)
            self.emit('bind_permanent','moved',player=self.foe,value=self.id('source'),index=-1)
            self.prop('moved','power',3)
            self.prop('moved','toughness',4)

    def chaos(self):
        mode = self.mode
        if mode in ('even','old_haste','first_strike','shroud'):
            self.add('extra_a','Forest',self.actor,'battlefield')
        if mode == 'shroud':
            self.add('mask','Ivory Mask',self.foe,'battlefield')
            self.add('extra_b','Darksteel Relic',self.foe,'battlefield')
        if mode == 'first_strike':
            self.add('blocker','Enormous Baloth',self.foe,'battlefield')
        self.cast_permanent()
        if mode == 'fresh':
            self.combat(self.actor,'source',allowed=False)
            return
        self.upkeep(self.foe)
        self.upkeep(self.actor)
        if mode in ('even','old_haste'):
            self.moved_controller('source',self.foe)
            self.emit('bind_permanent','moved',player=self.foe,value=self.id('source'),index=-1)
            if mode == 'old_haste':
                # Fixture main-phase selection preserves this real turn count;
                # no extra start-of-turn sickness reset precedes the attack.
                self.battle('moved',player=self.foe,damage=7)
        elif mode == 'first_strike':
            self.battle('source',blocker='blocker')
            self.move('blocker','graveyard')
            self.prop('source','damage',0)

    def orrery(self):
        mode = self.mode
        for player in (self.actor,self.foe):
            self.library(player,[(f'draw_{player}_{i}',name) for i,name in enumerate(('Forest','Plains','Island','Mountain'))])
        if mode in ('additional_land','additional_land_enemy'):
            who = self.foe if mode == 'additional_land_enemy' else self.actor
            for i,name in enumerate(('Forest','Island','Mountain')):
                self.add(f'land_{i}',name,who,'hand')
            self.add('other_held','Plains',1-who,'hand')
            self.cast_permanent()
            if who == self.foe:
                self.upkeep(self.foe)
            self.emit('turn',player=who)
            for i in range(3):
                if i:
                    self.emit('refresh')
                self.emit('play_land',f'land_{i}',value=int(i < 2))
                if i < 2:
                    self.move(f'land_{i}','battlefield')
            return
        if mode in ('enemy_draw','held'):
            self.add('own_held','Forest',self.actor,'hand')
        if mode in ('owner_draw','held'):
            self.add('enemy_held','Mountain',self.foe,'hand')
        self.cast_permanent()
        for player in (self.foe,self.actor):
            self.upkeep(player)
            if player == self.actor and mode == 'owner_draw' or player == self.foe and mode == 'enemy_draw':
                for i in range(3):
                    self.move(f'draw_{player}_{i}','hand')
            self.receipts()

    def advokist_attack(self, allowed):
        self.emit('turn',player=self.foe)
        self.emit('begin_attackers')
        for ref in ('enemy','enemy_other'):
            self.emit('attack',ref,value=int(allowed))
        self.emit('finish_attackers')
        self.emit('begin_blockers')
        self.emit('advance_combat')
        self.emit('combat_damage')
        self.resolve()
        self.emit('end_combat')
        if allowed:
            self.life[self.actor] -= (4 if self.mode in ('both','enemy_only','expiry') else 2) + 2

    def advokist(self):
        self.add('ally','Hill Giant',self.actor,'battlefield')
        self.add('enemy','Grizzly Bears',self.foe,'battlefield')
        self.add('enemy_other','Wind Drake',self.foe,'battlefield')
        self.cast_permanent()
        self.upkeep(self.foe)
        own = self.mode in ('both','owner_only','expiry')
        other = self.mode in ('both','enemy_only','expiry')
        def choose():
            if own:
                self.emit('choose_target','ally',player=self.actor)
            else:
                self.emit('choose_cancel_target',player=self.actor)
            if other:
                self.emit('choose_target','enemy',player=self.foe)
            else:
                self.emit('choose_cancel_target',player=self.foe)
        self.upkeep(self.actor,choose)
        for ref,accept,base in (('ally',own,3),('enemy',other,2)):
            self.emit('assert_counter',ref,prop='plus1',value=2*int(accept))
            self.prop(ref,'power',base+2*int(accept))
            self.prop(ref,'toughness',base+2*int(accept))
        self.upkeep(self.foe)
        self.advokist_attack(not other)
        if self.mode == 'expiry':
            # Run the upkeep that ends the restriction without renewing it.
            def decline():
                self.emit('choose_cancel_target',player=self.actor)
                self.emit('choose_cancel_target',player=self.foe)
            self.upkeep(self.actor,decline)
            self.next_main(self.foe)
            self.advokist_attack(True)


    def play(self):
        self.emit('turn', player=self.actor)
        self.emit('present_ai_dialogs', value=1)
        for player in (0, 1):
            self.mana(player, write=True)
        handlers = {KINDRED:self.kindred,EFFORT:self.effort,CRYPTOPLASM:self.cryptoplasm,DOMINUS:self.dominus,
            EFREET:self.efreet,ERHNAM:self.erhnam,PAGE:self.page,GABRIEL:self.gabriel,PRESERVE:self.game_preserve,
            GATE:self.gate,HALFDANE:self.halfdane,HOKORI:self.limited_untap,WILDS:self.wilds,KARONA:self.karona,
            TAX:self.land_tax,GUILE:self.guile,NARCOLEPSY:self.narcolepsy,OATH:self.oath,PRECOG:self.precognition,
            PUCA:self.puca,RAT:self.ratcatcher,WATERS:self.limited_untap,SANDS:self.sands,TIDAL:self.tidal,
            MAMMOTH:self.mammoth,CHAOS:self.chaos,ORRERY:self.orrery,ADVOKIST:self.advokist}
        handlers[self.cid]()
        self.receipts()
        self.emit('present_ai_dialogs', value=0)


GAPS = {
    EFFORT:['Islandwalk and protection from black are representative subtypes. Other landwalk and protection variants remain uncalibrated.'],
    EFREET:['All three selected targets in the random branch are independently indestructible; single-target destruction is checked separately. Distribution among several destructible targets remains uncalibrated.'],
    WILDS:['The handler offers only an informational top-card display and unconditionally puts a land into play. No actual input declines the printed optional placement; this absent optional choice is recorded as a source limitation.'],
    GUILE:['The manual seat proves a distinct complete reorder. The automatic seat uses homogeneous top cards, so its valid automatic ordering is not classified as a rules defect.'],
    CHAOS:['The immediate post-transfer Haste check selects the new controller main phase with turn(), retaining the real turn count and avoiding another sickness reset.'],
    ADVOKIST:['Attack restrictions are observed against the player with selected and unselected attacking creatures. A planeswalker destination is not claimed.'],
}

@lru_cache(maxsize=1)
def pins():
    return json.loads(PROFILE.read_bytes())


def mode_seats(cid):
    for mode in MODES[cid]:
        for actor in seats(cid,mode):
            yield mode,actor


def classify(record,csvid):
    item = pins()['sources'].get(record.get('name'))
    if (csvid not in MODES or not item or item['registry']['csvid'] != csvid
            or not exact(record,item['oracle']) or record.get('layout') != 'normal'):
        raise ValueError('complete pinned upkeep control and selection rules required')
    cost = [0,0,5,0,0,0] if csvid == DOMINUS else cost_from_oracle(record)
    return dict(csvid=csvid,cost=cost)


def variants(shape):
    return [f'{mode}_{actor}' for mode,actor in mode_seats(shape['csvid'])]


def spec(declaration,record):
    item = pins()['sources'].get(record.get('name'))
    if not item:
        raise ValueError('pinned upkeep source required')
    shape = classify(record,item['registry']['csvid'])
    chosen = declaration.get('variants')
    if (declaration.get('family') != FAMILY or type(declaration.get('version')) is not int
            or declaration['version'] != 2 or declaration.get('oracle_text') != record['oracle_text']
            or not exact(declaration.get('params'),shape)):
        raise ValueError('whole versioned upkeep control declaration required')
    if (type(chosen) is not list or not chosen or any(type(v) is not str for v in chosen)
            or len(chosen) != len(set(chosen)) or set(chosen)-set(variants(shape))):
        raise ValueError('explicit distinct upkeep variants required')
    return dict(shape,family=FAMILY)


def validate_witnesses(oracle,rows):
    for group in ('sources','witnesses'):
        for name,item in pins()[group].items():
            row=rows.get(name,{})
            if (not exact(oracle.get(name),item['oracle']) or not exact(row,item['registry'])
                    or row.get('kind') not in ('card','token') or row.get('handler') in (None,'NULL','0')
                    or group == 'sources' and (row['kind'] != 'card' or row['handler'] == 'manalinkeh_card_dummy')):
                raise ValueError(f'changed upkeep identity {name}')


def shaped_steps(rows):
    for raw,step in zip(rows,base_shaped_steps(rows)):
        if raw[0] == 'choose_cancel_target':
            step['player'] = raw[4]
        yield step


def expand(name,csvid,declaration,shape,selected,rows,oracle):
    validate_witnesses(oracle,rows)
    if shape['csvid'] != csvid:
        raise ValueError('upkeep source identity changed')
    names={row['csvid']:name for name,row in rows.items() if row['kind'] in ('card','token')}
    zones=tuple(ZONE)
    cases=[]
    for variant in selected:
        mode,seat=variant.rsplit('_',1)
        scene=Scene(rows[name],int(seat),mode,rows,oracle)
        scene.play()
        setup=[]
        for ref,player,zone,cid,state in scene.setup:
            card=dict(ref=ref,player=player,zone=zones[zone],name=names[cid])
            if state:
                card['state']=[{1:'tapped',32:'token'}[state]]
            setup.append(card)
        cases.append(dict(name=f'{LABEL}_{csvid}_{variant}',card=name,fixture='empty_main',seed=SEED,
            setup=setup,steps=list(shaped_steps(scene.steps)),
            _recipe=dict(family=FAMILY,version=2,variant=variant,params=declaration['params'],
                         oracle_text=declaration['oracle_text'],untested_components=GAPS.get(csvid,[]))))
    return cases
