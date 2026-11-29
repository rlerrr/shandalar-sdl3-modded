"""Whole-card maintenance costs and upkeep-triggered permanent riders."""

from collections import Counter
from functools import lru_cache
import json
from pathlib import Path

from upkeep_mandatory_payments_recipes import PaidBoard, ZONES, ZERO
from death_counter_trigger_recipes import exact


MOGIS, TOMBS, STASIS, GITROG = 13752, 2757, 233, 15984
PREFIX = 'MaintenanceUpkeepRecipe'
SEED = 9002
MODES = {MOGIS: ('pay', 'damage', 'empty', 'low', 'threshold', 'indestructible'),
         TOMBS: ('both_pay', 'decline', 'own_decline', 'empty'),
         STASIS: ('paid', 'short', 'decline'),
         GITROG: ('upkeep_pay', 'no_land', 'mill_own', 'mill_foe', 'extra_lands', 'deathtouch')}
CONTROLS = ((MOGIS, 'pay', 0), (MOGIS, 'threshold', 1),
            (TOMBS, 'both_pay', 0), (TOMBS, 'own_decline', 1),
            (STASIS, 'paid', 0), (STASIS, 'short', 1),
            (GITROG, 'upkeep_pay', 0), (GITROG, 'mill_own', 1))
SOURCES = {MOGIS: 'born_of_the_gods.c', TOMBS: 'visions.c', STASIS: 'unlimited.c', GITROG: 'shadows_over_innistrad.c'}
FOREST, ISLAND, PLAINS = 'Forest', 'Island', 'Plains'
BEAR, WALL, RELIC = 'Grizzly Bears', 'Dazzling Ramparts', 'Darksteel Relic'
MILL, KILL, BREAK = 'Tome Scour', 'Murder', 'Disenchant'
DREAMS, FERVOR, BOMBARDMENT = 'Underworld Dreams', 'Fervor', 'Goblin Bombardment'
GAPS = {
    '15984': ['Additional land plays use production reassessment through refresh between the ordinary land actions.',
              'Land movement from the battlefield and library is covered. A separate hand-discard movement is untested.'],
    '13752': ['Devotion is observed by real target eligibility and stats. The incarnate internal data row is excluded from original-CSVID battlefield receipts while active.'],
}


class Board(PaidBoard):
    def __init__(self, *args):
        super().__init__(*args)
        self.incarnate = False

    def inspect_source(self):
        if self.csvid == MOGIS:
            self.observe('source', 'in_play', 1)
        else:
            super().inspect_source()

    def receipts(self, pools=(ZERO, ZERO)):
        begin = len(self.steps)
        super().receipts(pools)
        if self.csvid == MOGIS and self.incarnate:
            self.steps[begin:] = [row for row in self.steps[begin:]
                                 if not (row[0] == 'assert_zone_multiplicity' and row[4] == self.owner
                                         and row[6] == ZONES['battlefield'] and row[7] == MOGIS)]
            self.observe('source', 'in_play', 1)
            count = sum(obj['player'] == self.owner and obj['zone'] == 'battlefield' for obj in self.objects.values())
            self.emit('assert_zone', player=self.owner, zone=ZONES['battlefield'], value=count)

    def state(self, owner_pool=ZERO):
        self.emit('assert_unused_choices', value=0)
        super().state(owner_pool)

    def resolve(self):
        self.emit('resolve')
        self.emit('refresh')
        self.emit('assert_unused_choices', value=0)
        self.emit('assert_choices_consumed')
        self.emit('assert_stack')

    def paid(self, ref, *, player=None, target=None, player_target=None):
        actor = self.owner if player is None else player
        self.fund(actor, self.cost(ref))
        if target:
            self.emit('choose_target', ref=target, player=actor)
        if player_target is not None:
            self.emit('choose_player', player=actor, value=player_target)
        self.emit('cast', ref=ref, value=1)
        self.emit('assert_stack', value=1)
        self.mana('assert_mana', actor)
        self.resolve()
        self.move(ref, 'graveyard')

    def add_tapped(self, ref, name, player):
        self.add(ref, name, player, 'battlefield')
        self.setup[-1] = (*self.setup[-1][:-1], 1)

    def sacrifice(self, ref, player):
        if player == 0:
            self.emit('choose_target', ref=ref, player=player)

    def mogis(self):
        has_creature = self.mode in ('pay', 'damage')
        pay = self.mode == 'pay'
        for i in range(2 if has_creature else 0):
            self.add(f'fodder_{i}', BEAR, self.foe, 'battlefield')
        self.add('probe', KILL, self.foe, 'hand')
        if self.mode in ('low', 'threshold'):
            self.add('three_black', DREAMS, self.owner, 'battlefield')
            self.add('one_red', FERVOR, self.owner, 'battlefield')
            if self.mode == 'threshold':
                self.add('seventh', BOMBARDMENT, self.owner, 'battlefield')
                self.add('remove', BREAK, self.owner, 'hand')
                self.incarnate = True
        if self.mode == 'indestructible':
            self.add('destroy', BREAK, self.foe, 'hand')
        self.start_paid_source()
        high = self.mode == 'threshold'
        self.emit('can_target_creature', ref='probe', other='source', value=int(high))
        if high:
            for prop, value in (('power', 7), ('toughness', 5)):
                self.observe('source', prop, value)
            self.paid('remove', target='seventh')
            self.move('seventh', 'graveyard')
            self.incarnate = False
            self.emit('can_target_creature', ref='probe', other='source', value=0)
            self.state()
        if self.mode == 'indestructible':
            self.paid('destroy', player=self.foe, target='source')
            self.observe('source', 'in_play', 1)
            self.state()
        self.prepare_upkeep(self.foe)
        self.emit('choose_dialog', player=self.foe, value=int(not pay))
        if pay:
            self.sacrifice('fodder_0', self.foe)
        self.upkeep(self.foe)
        if pay:
            self.move('fodder_0', 'graveyard')
        else:
            self.life[self.foe] -= 2
        self.state()
        self.prepare_upkeep(self.owner)
        self.upkeep(self.owner)
        self.state()

    def tombs(self):
        if self.mode != 'empty':
            for player in (0, 1):
                for i in range(2):
                    self.add(f'fodder_{player}_{i}', BEAR, player, 'battlefield')
        self.start_paid_source()
        for player in (self.foe, self.owner):
            self.prepare_upkeep(player)
            alive = self.objects['source']['zone'] == 'battlefield'
            decline = self.mode == 'empty' or self.mode == 'decline' or (self.mode == 'own_decline' and player == self.owner)
            if alive and self.mode != 'empty':
                self.emit('choose_dialog', player=player, value=int(decline))
                if not decline:
                    self.sacrifice(f'fodder_{player}_0', player)
            self.upkeep(player)
            if alive:
                if decline:
                    self.move('source', 'graveyard')
                    self.life[player] -= 5
                else:
                    self.move(f'fodder_{player}_0', 'graveyard')
            self.state()

    def stasis(self):
        for player in (0, 1):
            self.add_tapped(f'stuck_land_{player}', FOREST, player)
            self.add_tapped(f'stuck_creature_{player}', BEAR, player)
            self.add_tapped(f'stuck_artifact_{player}', RELIC, player)
        payable = self.mode != 'short'
        if payable:
            self.add('fee_island', ISLAND, self.owner, 'battlefield')
        self.start_paid_source()
        self.prepare_upkeep(self.foe)
        for ref in ('land', 'creature', 'artifact'):
            self.observe(f'stuck_{ref}_{self.foe}', 'tapped', 1)
        self.upkeep(self.foe)
        self.state()
        self.prepare_upkeep(self.owner)
        for ref in ('land', 'creature', 'artifact'):
            self.observe(f'stuck_{ref}_{self.owner}', 'tapped', 1)
        if payable:
            self.emit('choose_dialog', player=self.owner, value=int(self.mode == 'decline'))
            if self.mode == 'paid' and self.owner == 0:
                self.emit('choose_mana_source', ref='fee_island')
        self.upkeep(self.owner)
        if self.mode != 'paid':
            self.move('source', 'graveyard')
        if payable:
            self.observe('fee_island', 'tapped', int(self.mode == 'paid'))
        self.state()
        if self.mode != 'paid':
            self.prepare_upkeep(self.foe)
            for ref in ('land', 'creature', 'artifact'):
                self.observe(f'stuck_{ref}_{self.foe}', 'tapped', 0)
            self.upkeep(self.foe)
            self.state()

    def gitrog(self):
        if self.mode in ('upkeep_pay', 'deathtouch'):
            self.add('fee', FOREST, self.owner, 'battlefield')
        if self.mode != 'extra_lands':
            self.add('foe_land', FOREST, self.foe, 'battlefield')
        if self.mode == 'deathtouch':
            self.add('wall', WALL, self.foe, 'battlefield')
        if self.mode.startswith('mill_'):
            self.add('mill', MILL, self.owner, 'hand')
            self.deck(self.owner if self.mode == 'mill_own' else self.foe,
                      (FOREST, ISLAND, BEAR, 'Spellbook', 'Hill Giant', PLAINS, FOREST))
            self.deck(self.foe if self.mode == 'mill_own' else self.owner, (FOREST, FOREST))
        else:
            self.deck(self.owner, (PLAINS, ISLAND, FOREST))
        if self.mode == 'extra_lands':
            for i in range(3):
                self.add(f'land_{i}', FOREST, self.owner, 'hand')
        self.start_paid_source()
        if self.mode.startswith('mill_'):
            player = self.owner if self.mode == 'mill_own' else self.foe
            self.paid('mill', player_target=player)
            for i in range(5):
                self.move(f'library_{player}_{i}', 'graveyard')
            if player == self.owner:
                self.draw(self.owner, 1)
            self.state()
            return
        if self.mode == 'extra_lands':
            for i in range(3):
                if i:
                    self.emit('refresh')
                self.emit('play_land', ref=f'land_{i}', value=int(i < 2))
                self.emit('assert_stack', value=0)
                if i < 2:
                    self.move(f'land_{i}', 'battlefield')
                self.state()
            return
        self.check_other_upkeep()
        self.prepare_upkeep(self.owner)
        if self.mode != 'no_land':
            self.sacrifice('fee', self.owner)
        self.upkeep(self.owner)
        if self.mode == 'no_land':
            self.move('source', 'graveyard')
        else:
            self.move('fee', 'graveyard')
            self.draw(self.owner, 1)
        self.state()
        if self.mode == 'deathtouch':
            self.emit('turn', player=self.owner)
            self.emit('begin_attackers')
            self.emit('attack', ref='source', value=1)
            self.declaration_end()
            self.emit('begin_blockers')
            self.emit('block', ref='wall', other='source', value=1)
            self.emit('advance_combat')
            self.emit('combat_damage')
            self.resolve()
            self.emit('end_combat')
            self.move('wall', 'graveyard')
            self.observe('source', 'damage', 0)
            self.state()

    def run(self):
        for player in (0, 1):
            self.mana('set_mana', player)
        self.emit('present_ai_dialogs', value=1)
        {MOGIS: self.mogis, TOMBS: self.tombs, STASIS: self.stasis, GITROG: self.gitrog}[self.csvid]()



MINION, BOLAS, PALLADIA, PIT, MESA, WITCH = 2037, 733, 737, 3534, 2590, 359
THELON, TOURACH, VAEVICTIS, WATERSPOUT = 1829, 1839, 834, 2811
WOEBRINGER, QUELLER, XATHRID, YAWGMOTH, EARTHLINK, GLACIERS = 8011, 10713, 10488, 548, 1907, 1952
FAMILY = 'maintenance_upkeep'
PROFILE = Path(__file__).with_name('data') / 'maintenance_upkeep_wave9_profiles.json'
PILOTS = dict(MODES)
FOLLOWERS = {
    MINION: ('paid', 'short', 'decline', 'ability_own', 'ability_foe'),
    BOLAS: ('paid', 'short', 'decline', 'combat', 'noncombat', 'self_damage'),
    PALLADIA: ('paid', 'short', 'decline', 'trample'),
    PIT: ('paid', 'short', 'decline', 'combat', 'noncombat'),
    MESA: ('no_pegasus', 'token_paid', 'flying'),
    WITCH: ('paid', 'decline', 'end_step'),
    THELON: ('paid', 'short', 'decline', 'entry_damage', 'entry_counter', 'foe_entry', 'wrong_land'),
    TOURACH: ('paid', 'short', 'decline', 'entry_damage', 'entry_counter', 'foe_entry', 'wrong_land'),
    VAEVICTIS: ('paid', 'short', 'decline', 'pump_colors', 'flying'),
    WATERSPOUT: ('island', 'nonbasic', 'foreign_owner', 'wrong_type', 'tapped', 'flying'),
    WOEBRINGER: ('foe_pay', 'own_self', 'foe_empty', 'flying'),
    QUELLER: ('artifact', 'land', 'enchantment', 'creature', 'decline'),
    XATHRID: ('pay', 'empty', 'zero_power', 'trample'),
    YAWGMOTH: ('pay', 'empty', 'decline', 'first_strike'),
    EARTHLINK: ('paid', 'short', 'decline', 'own_death', 'foe_death'),
    GLACIERS: ('paid', 'short', 'decline'),
}
MODES.update(FOLLOWERS)
SOURCES.update({MINION:'ice_age.c', BOLAS:'legends.c', PALLADIA:'legends.c', PIT:'exodus.c', MESA:'mirage.c',
    WITCH:'the_dark.c', THELON:'fallen_empires.c', TOURACH:'fallen_empires.c', VAEVICTIS:'legends.c',
    WATERSPOUT:'visions.c', WOEBRINGER:'ravnica.c', QUELLER:'zendikar.c', XATHRID:'m10.c',
    YAWGMOTH:'antiquities.c', EARTHLINK:'ice_age.c', GLACIERS:'ice_age.c'})
SWAMP, MOUNTAIN, FLYER, GIFT = 'Swamp', 'Mountain', 'Welkin Tern', 'Hermetic Study'
PEGASUS, WURM, ANGEL, PINGER = 'Pegasus', 'Spined Wurm', 'Serra Angel', 'Prodigal Sorcerer'
FEES = {MINION:(SWAMP,SWAMP), BOLAS:(ISLAND,SWAMP,MOUNTAIN), PALLADIA:(MOUNTAIN,FOREST,PLAINS),
    PIT:(SWAMP,SWAMP), THELON:(FOREST,), TOURACH:(SWAMP,), VAEVICTIS:(SWAMP,MOUNTAIN,FOREST),
    EARTHLINK:(FOREST,FOREST), GLACIERS:(PLAINS,ISLAND)}
GAPS.update({
    str(WITCH): ['The real beginning-of-combat and end-step paths cover idle, attacked, tapped, defender and summoning-sick creatures on the active side. Extra-combat and opposing-side timing permutations are untested.'],
    str(QUELLER): ['Creature, artifact, land, enchantment and explicit decline are exercised. The planeswalker type and nonpermanent card-type UI choices are untested.'],
    str(MESA): ['Token identity, color, size, actual Flying and sacrifice payment are observed. No Pegasus subtype characteristic alias exists; the generated token identity supplies that independently pinned type.'],
    str(WATERSPOUT): ['Untapped basic/nonbasic Islands, foreign ownership, wrong subtype and a genuinely skipped untap are covered. No cancellation is forced into an automated target picker.'],
    str(BOLAS): ['Combat, granted noncombat and self-damage boundaries use real damage and exact hand conservation. The identical two-card hand deliberately avoids claiming an AI discard preference.'],
})


class MaintenanceBoard(Board):
    """New sources only; the corrected four-card Board remains unchanged."""

    def add_fee(self):
        fee = FEES[self.csvid]
        if self.mode == 'short':
            fee = fee[:-1]
        self.fee_refs = []
        for i, name in enumerate(fee):
            ref = f'fee_{i}'
            self.add(ref, name, self.owner, 'battlefield')
            self.fee_refs.append(ref)

    def fee_upkeep(self):
        self.check_other_upkeep()
        self.prepare_upkeep(self.owner)
        if self.mode != 'short':
            self.emit('choose_dialog', player=self.owner, value=int(self.mode == 'decline'))
            if self.mode != 'decline' and self.owner == 0:
                for ref in self.fee_refs:
                    self.emit('choose_mana_source', ref=ref)
        self.upkeep(self.owner)
        unpaid = self.mode in ('short', 'decline')
        if unpaid:
            if self.csvid == MINION:
                self.life[self.owner] -= 2
            else:
                self.move('source', 'graveyard')
        for ref in self.fee_refs:
            self.observe(ref, 'tapped', int(not unpaid))
        self.state()

    def own_main(self):
        # Phase handoff after the actual own upkeep, with history and costs intact.
        self.emit('turn', player=self.owner)

    def attack_source(self, *, blocker=None, legal=False, power=None, trample=False, first_strike=False,
                      exile=False, before_damage=None):
        self.own_main()
        self.emit('begin_attackers')
        self.emit('attack', ref='source', value=1)
        self.declaration_end()
        self.emit('begin_blockers')
        if blocker:
            self.emit('block', ref=blocker, other='source', value=int(legal))
        self.emit('advance_combat')
        self.observe('source', 'blocked', int(legal))
        if before_damage:
            before_damage()
        self.emit('combat_damage')
        self.resolve()
        self.emit('end_combat')
        amount = int(self.oracle[self.name]['power']) if power is None else power
        if legal:
            record = self.oracle[self.objects[blocker]['name']]
            toughness, strength = int(record['toughness']), int(record['power'])
            if exile or amount >= toughness:
                self.move(blocker, 'exile' if exile else 'graveyard')
            else:
                self.observe(blocker, 'damage', amount)
            self.observe('source', 'damage', 0 if first_strike and amount >= toughness else strength)
            if trample:
                self.life[self.foe] -= max(0, amount-toughness)
        else:
            self.life[self.foe] -= amount

    def aura(self):
        self.own_main()
        self.fund(self.owner, self.cost('gift'))
        self.emit('choose_target', ref='source', player=self.owner)
        self.emit('cast', ref='gift', value=1)
        self.mana('assert_mana', self.owner)
        self.resolve()
        self.move('gift', 'battlefield')
        self.observe('gift', 'in_play', 1)
        self.observe('source', 'tapped', 0)

    def minion(self):
        ability = self.mode.startswith('ability_')
        if ability:
            self.add('victim', WALL, self.owner if self.mode == 'ability_own' else self.foe, 'battlefield')
        self.add_fee()
        self.start_paid_source()
        self.fee_upkeep()
        if ability:
            self.own_main()
            self.emit('can_activate', ref='source', value=1)
            self.emit('choose_target', ref='victim', player=self.owner)
            self.emit('activate', ref='source', value=1)
            self.observe('source', 'tapped', 1)
            self.resolve()
            self.observe('victim', 'power', 3)
            self.observe('victim', 'toughness', 5)
            self.emit('can_activate', ref='source', value=0)
            self.state()
            self.emit('advance_turn')
            self.observe('victim', 'power', 0)
            self.observe('victim', 'toughness', 7)
            self.state()

    def bolas_or_pit(self):
        bolas = self.csvid == BOLAS
        rider = self.mode in ('combat', 'noncombat', 'self_damage')
        if rider:
            if bolas:
                for i in range(2):
                    self.add(f'hand_{i}', FOREST, self.foe, 'hand')
                self.add('own_hand', 'Spellbook', self.owner, 'hand')
                self.add('blocker', BEAR, self.foe, 'battlefield')
            else:
                self.add('victim', WALL, self.foe, 'battlefield')
            if self.mode != 'combat':
                self.add('gift', GIFT, self.owner, 'hand')
        self.add_fee()
        self.start_paid_source()
        self.fee_upkeep()
        if not rider:
            return
        discard = bolas and self.mode != 'self_damage'
        def discards():
            if discard and self.foe == 0:
                for _ in range(2):
                    self.emit('choose_zone_card', player=0, value=self.rows[FOREST]['csvid'])
        if self.mode == 'combat':
            self.attack_source(blocker='blocker' if bolas else 'victim', legal=not bolas,
                               first_strike=not bolas, exile=not bolas, before_damage=discards)
        else:
            self.aura()
            if bolas:
                target = self.owner if self.mode == 'self_damage' else self.foe
                self.emit('choose_player', player=self.owner, value=target)
            else:
                self.emit('choose_target', ref='victim', player=self.owner)
            self.emit('activate', ref='gift', value=1)
            self.observe('source', 'tapped', 1)
            discards()
            self.resolve()
            if bolas:
                self.life[target] -= 1
            else:
                self.move('victim', 'exile')
        if discard:
            for i in range(2):
                self.move(f'hand_{i}', 'graveyard')
        self.state()

    def elder(self):
        rider = self.mode in ('trample', 'flying', 'pump_colors')
        if rider:
            self.add('blocker', FLYER if self.mode == 'trample' else BEAR, self.foe, 'battlefield')
        self.add_fee()
        self.start_paid_source()
        self.fee_upkeep()
        if self.mode == 'pump_colors':
            self.own_main()
            for i, color in enumerate((1,4,3), 1):
                pool = [0]*6
                pool[color] = 1
                self.fund(self.owner, pool)
                self.emit('can_activate', ref='source', value=1)
                if self.owner==0:
                    # Production tries B, then R, then G. Cancel only the
                    # genuinely unpayable preceding costs, retaining the paid
                    # printed-color activation and all three +1/+0 receipts.
                    for _ in range(0 if color==1 else 1 if color==4 else 2):
                        self.emit('choose_cancel_mana',player=0)
                self.emit('activate', ref='source', value=1)
                self.mana('assert_mana', self.owner)
                self.resolve()
                self.observe('source', 'power', 7+i)
                self.observe('source', 'toughness', 7)
            self.state()
            self.emit('advance_turn')
            self.observe('source', 'power', 7)
            self.state()
        elif rider:
            self.attack_source(blocker='blocker', legal=self.mode == 'trample', trample=self.mode == 'trample')
            self.state()

    def mesa(self):
        token = self.mode != 'no_pegasus'
        if self.mode == 'flying':
            self.add('ground', BEAR, self.foe, 'battlefield')
        self.start_paid_source()
        if token:
            for i in range(2):
                # Pay generic from a colorless pool in the human fixture.
                # A colored generic pool requires a separate manual payment UI.
                self.fund(self.owner, [1,0,0,0,0,1] if self.owner==0 else [0,0,0,1,0,1])
                self.emit('activate', ref='source', value=1)
                self.mana('assert_mana', self.owner)
                self.resolve()
            for i in range(2):
                ref = f'pegasus_{i}'
                self.objects[ref] = dict(name=PEGASUS, player=self.owner, zone='battlefield')
                self.emit('bind_permanent_copy', ref=ref, player=self.owner, value=self.rows[PEGASUS]['csvid'], index=i)
                self.observe(ref, 'power', 1)
                self.observe(ref, 'toughness', 1)
            for prop,value in (('token',1),('color',32)):
                self.emit('assert_matching_permanents', player=self.owner, index=self.rows[PEGASUS]['csvid'], prop=prop, value=value)
            self.state()
        self.check_other_upkeep()
        self.prepare_upkeep(self.owner)
        if token:
            self.sacrifice('pegasus_0', self.owner)
        self.upkeep(self.owner)
        if token:
            # Tokens cease to exist after sacrifice; no token card enters the graveyard.
            self.objects.pop('pegasus_0')
            self.emit('bind_permanent_copy', ref='survivor', player=self.owner, value=self.rows[PEGASUS]['csvid'])
            if self.mode == 'flying':
                self.own_main()
                self.emit('begin_attackers')
                self.emit('attack', ref='survivor', value=1)
                self.declaration_end()
                self.emit('begin_blockers')
                self.emit('block', ref='ground', other='survivor', value=0)
                self.emit('advance_combat')
                self.emit('combat_damage')
                self.resolve()
                self.emit('end_combat')
                self.life[self.foe] -= 1
        else:
            self.move('source', 'graveyard')
        self.state()

    def witch(self):
        end = self.mode == 'end_step'
        if end:
            self.add('idle', BEAR, self.owner, 'battlefield')
            self.add('defender', WALL, self.owner, 'battlefield')
            self.add('tapped', PINGER, self.owner, 'battlefield')
            self.add('attacker', ANGEL, self.owner, 'battlefield')
            self.add('fresh', BEAR, self.owner, 'hand')
        self.start_paid_source()
        if end:
            self.own_main()
            self.pending_cast('fresh', player=self.owner)
            self.resolve()
            self.move('fresh','battlefield')
            self.emit('choose_player', player=self.owner, value=self.foe)
            self.emit('activate', ref='tapped', value=1)
            self.resolve()
            self.life[self.foe] -= 1
            self.emit('begin_required_attackers')
            self.emit('attack', ref='attacker', value=1)
            self.declaration_end()
            self.complete_combat(attacker='attacker')
            self.observe('attacker', 'tapped', 0)
            self.observe('tapped', 'tapped', 1)
            self.emit('advance_turn')
            self.move('idle','graveyard')
            for ref in ('defender','fresh','attacker','tapped'):
                self.observe(ref,'in_play',1)
            self.state()
        else:
            self.check_other_upkeep()
            self.prepare_upkeep(self.owner)
            self.emit('choose_dialog', player=self.owner, value=int(self.mode=='decline'))
            self.upkeep(self.owner)
            if self.mode=='paid':
                self.life[self.owner] -= 2
            else:
                self.move('source','graveyard')
            self.state()

    def chant(self):
        if self.mode in ('paid','short','decline'):
            self.add_fee()
            self.start_paid_source()
            self.fee_upkeep()
            return
        actor = self.foe if self.mode=='foe_entry' else self.owner
        counter = self.mode=='entry_counter'
        matching = SWAMP if self.csvid==THELON else FOREST
        self.add('entrant', PLAINS if self.mode=='wrong_land' else matching, actor,'hand')
        if counter:
            self.add('recipient', BEAR, actor,'battlefield')
        self.start_paid_source()
        if actor==self.foe:
            self.prepare_upkeep(actor)
            self.upkeep(actor)
            self.emit('turn',player=actor)
        if counter:
            self.emit('choose_dialog',player=actor,value=0)
            self.emit('choose_target',ref='recipient',player=actor)
        self.emit('play_land',ref='entrant',value=1)
        self.emit('refresh')
        self.emit('assert_unused_choices')
        self.emit('assert_stack')
        self.move('entrant','battlefield')
        if counter:
            self.observe('recipient','minus1_counters',1)
            self.observe('recipient','power',1)
            self.observe('recipient','toughness',1)
        elif self.mode!='wrong_land':
            self.life[actor]-=3
        self.state()

    def waterspout(self):
        good = self.mode not in ('wrong_type','tapped')
        name = ISLAND if self.mode=='island' else FOREST if self.mode=='wrong_type' else 'Tundra'
        self.add('island',name,self.owner,'battlefield',opponent_owned=self.mode=='foreign_owner')
        if self.mode=='tapped':
            self.setup[-1]=(*self.setup[-1][:-1],1)
            self.add('stasis','Stasis',self.owner,'battlefield')
        if self.mode=='flying':
            self.add('ground',BEAR,self.foe,'battlefield')
        self.start_paid_source()
        self.check_other_upkeep()
        self.prepare_upkeep(self.owner)
        if good:
            self.emit('choose_target',ref='island',player=self.owner)
        self.upkeep(self.owner)
        if good:
            self.move('island','hand')
            if self.mode=='foreign_owner':
                self.objects['island']['player']=self.foe
        else:
            self.move('source','graveyard')
            if self.mode=='tapped':
                self.move('stasis','graveyard')
        self.state()
        if self.mode=='foreign_owner':
            self.emit('assert_zone_multiplicity',player=self.owner,zone=ZONES['battlefield'],index=self.rows[name]['csvid'],value=0)
            self.emit('assert_zone_multiplicity',player=self.foe,zone=ZONES['hand'],index=self.rows[name]['csvid'],value=1)
        if self.mode=='flying':
            self.attack_source(blocker='ground')
            self.state()

    def woebringer(self):
        if self.mode!='foe_empty':
            for i in range(2):
                self.add(f'fodder_{i}',BEAR,self.foe,'battlefield')
        if self.mode=='flying':
            self.add('haste',FERVOR,self.owner,'battlefield')
        self.start_paid_source()
        if self.mode=='flying':
            self.attack_source(blocker='fodder_0')
            self.state()
        self.prepare_upkeep(self.foe)
        if self.mode!='foe_empty':
            self.sacrifice('fodder_0',self.foe)
        self.upkeep(self.foe)
        if self.mode=='foe_empty':
            self.move('source','graveyard')
        else:
            self.move('fodder_0','graveyard')
        self.state()
        if self.mode=='own_self':
            self.prepare_upkeep(self.owner)
            self.sacrifice('source',self.owner)
            self.upkeep(self.owner)
            self.move('source','graveyard')
            self.state()

    def queller(self):
        types={'artifact':(1,RELIC),'land':(2,FOREST),'enchantment':(3,FERVOR),'creature':(0,BEAR)}
        if self.mode!='decline':
            choice,name=types[self.mode]
            if self.mode!='creature':
                self.add('own_payment',name,self.owner,'battlefield')
            self.add('foe_payment',name,self.foe,'battlefield')
        else:
            choice=5
        self.start_paid_source()
        self.check_other_upkeep()
        self.prepare_upkeep(self.owner)
        if self.owner==0:
            self.emit('choose_trigger_source',ref='source',player=0)
        self.emit('choose_dialog',player=self.owner,value=choice)
        if self.mode!='decline':
            self.sacrifice('source' if self.mode=='creature' else 'own_payment',self.owner)
            self.sacrifice('foe_payment',self.foe)
        self.upkeep(self.owner)
        if self.mode!='decline':
            self.move('source' if self.mode=='creature' else 'own_payment','graveyard')
            self.move('foe_payment','graveyard')
        self.state()

    def xathrid(self):
        pay=self.mode!='empty'
        if pay:
            self.add('payment',WALL if self.mode=='zero_power' else WURM,self.owner,'battlefield')
        if self.mode=='trample':
            self.add('blocker',FLYER,self.foe,'battlefield')
        self.start_paid_source()
        self.check_other_upkeep()
        self.prepare_upkeep(self.owner)
        if pay:
            self.sacrifice('payment',self.owner)
        self.upkeep(self.owner)
        if pay:
            self.move('payment','graveyard')
            self.life[self.foe]-=0 if self.mode=='zero_power' else 5
            self.observe('source','tapped',0)
        else:
            self.life[self.owner]-=7
            self.observe('source','tapped',1)
        self.state()
        if self.mode=='trample':
            self.attack_source(blocker='blocker',legal=True,trample=True)
            self.state()

    def yawgmoth(self):
        pay=self.mode in ('pay','first_strike')
        available=self.mode!='empty'
        if available:
            self.add('payment',RELIC,self.owner,'battlefield')
        if self.mode=='first_strike':
            self.add('blocker',FLYER,self.foe,'battlefield')
        self.start_paid_source()
        self.check_other_upkeep()
        self.prepare_upkeep(self.owner)
        # Seat0's original nonpayment outcome is already correct. The
        # callback's wrong-seat availability query offers no menu here;
        # pay/first_strike independently retain that genuine payment defect.
        if available and not (self.owner==0 and self.mode=='decline'):
            self.emit('choose_dialog',player=self.owner,value=int(not pay))
            if pay:
                self.sacrifice('payment',self.owner)
        self.upkeep(self.owner)
        if pay:
            self.move('payment','graveyard')
            self.observe('source','tapped',0)
        else:
            self.life[self.owner]-=2
            self.observe('source','tapped',1)
        self.state()
        if self.mode=='first_strike':
            self.attack_source(blocker='blocker',legal=True,first_strike=True)
            self.state()

    def earthlink(self):
        death=self.mode.endswith('_death')
        actor=self.owner if self.mode=='own_death' else self.foe
        self.add_fee()
        if death:
            self.add('victim',WALL,actor,'battlefield')
            self.add('kill',KILL,self.owner,'hand')
            # All own land choices have the same physical card identity.
            if actor==self.foe:
                self.add('land',FOREST,actor,'battlefield')
        self.start_paid_source()
        self.fee_upkeep()
        if death:
            self.own_main()
            self.fund(self.owner,self.cost('kill'))
            self.emit('choose_target',ref='victim',player=self.owner)
            self.emit('cast',ref='kill',value=1)
            self.mana('assert_mana',self.owner)
            self.sacrifice('fee_0' if actor==self.owner else 'land',actor)
            self.resolve()
            self.move('kill','graveyard')
            self.move('victim','graveyard')
            self.move('fee_0' if actor==self.owner else 'land','graveyard')
            self.state()

    def glaciers(self):
        # The only own white-producing land is the physical Mountain. This
        # removes legal AI substitution between a Plains and converted Mountain.
        for player in (0,1):
            self.add(f'mountain_{player}',MOUNTAIN,player,'battlefield')
        self.fee_refs=['mountain_'+str(self.owner)]
        if self.mode!='short':
            self.add('fee_blue',ISLAND,self.owner,'battlefield')
            self.fee_refs.append('fee_blue')
        self.start_paid_source()
        def tap_probe(player,expected):
            self.emit('activate',ref=f'mountain_{player}',value=1)
            pool=[0]*6
            pool[expected]=1
            self.mana('assert_mana',player,pool)
            self.mana('set_mana',player)
            self.emit('refresh')
        for player in (0,1):
            tap_probe(player,5)
        self.fee_upkeep()
        self.observe(f'mountain_{self.foe}','tapped',0)
        tap_probe(self.foe,5 if self.mode=='paid' else 4)
        if self.mode!='paid':
            self.observe(f'mountain_{self.owner}','tapped',0)
            tap_probe(self.owner,4)
        self.state()

    def receipts(self,pools=(ZERO,ZERO)):
        if self.csvid!=GLACIERS or self.objects['source']['zone']!='battlefield':
            return super().receipts(pools)
        # A live type-changing effect changes the engine-facing land data row.
        # Preserve the physical Mountain setup and payment/production assertions.
        previous={ref:obj['name'] for ref,obj in self.objects.items() if obj['name']==MOUNTAIN and obj['zone']=='battlefield'}
        for ref in previous:
            self.objects[ref]['name']=PLAINS
        try:
            super().receipts(pools)
        finally:
            for ref,name in previous.items():
                self.objects[ref]['name']=name

    def run(self):
        for player in (0,1):
            self.mana('set_mana',player)
        self.emit('present_ai_dialogs',value=1)
        actions={MINION:self.minion,BOLAS:self.bolas_or_pit,PIT:self.bolas_or_pit,PALLADIA:self.elder,
            VAEVICTIS:self.elder,MESA:self.mesa,WITCH:self.witch,THELON:self.chant,TOURACH:self.chant,
            WATERSPOUT:self.waterspout,WOEBRINGER:self.woebringer,QUELLER:self.queller,
            XATHRID:self.xathrid,YAWGMOTH:self.yawgmoth,EARTHLINK:self.earthlink,GLACIERS:self.glaciers}
        actions[self.csvid]()


@lru_cache(maxsize=1)
def profiles():
    return json.loads(PROFILE.read_bytes())


def classify(record, csvid):
    pin = profiles()['sources'].get(record.get('name', ''))
    if (not pin or pin['registry']['csvid'] != csvid or csvid not in SOURCES
            or not exact(pin['oracle'], record) or record.get('layout') != 'normal' or record.get('card_faces')):
        raise ValueError('complete pinned upkeep rules required')
    return dict(csvid=csvid, printed_cost=record['mana_cost'], keywords=list(record['keywords']))


def variants(shape):
    csvid = shape['csvid']
    modes = MODES[csvid]
    return [f'{mode}_{seat}' for mode in modes for seat in (0, 1)]


def require_variants(shape, selected):
    if (type(selected) is not list or not selected or any(type(item) is not str for item in selected)
            or len(selected) != len(set(selected)) or set(selected) - set(variants(shape))):
        raise ValueError('distinct upkeep rules variants required')


def spec(declaration, record):
    pin = profiles()['sources'].get(record.get('name', '')) if record else None
    if not pin:
        raise ValueError('complete pinned upkeep rules required')
    shape = classify(record, pin['registry']['csvid'])
    if (declaration.get('family') != FAMILY or type(declaration.get('version')) is not int
            or declaration['version'] != 2 or declaration.get('oracle_text') != record['oracle_text']
            or not exact(declaration.get('params'), shape)):
        raise ValueError('complete version 2 upkeep rules recipe required')
    require_variants(shape, declaration.get('variants'))
    return dict(shape, family=FAMILY)


def validate_witnesses(oracle, rows):
    pins = profiles()
    if (set(pins) != {'sources', 'witnesses'} or set(SOURCES) != {entry['registry']['csvid'] for entry in pins['sources'].values()}
            or not pins['witnesses']):
        raise ValueError('complete upkeep rules source and witness pins required')
    for name, pin in (pins['sources'] | pins['witnesses']).items():
        row = rows.get(name, {})
        if (not exact(oracle.get(name), pin['oracle']) or not exact(row, pin['registry'])
                or row.get('kind') != 'card' or oracle[name].get('layout') not in ('normal','token') or oracle[name].get('card_faces')
                or (oracle[name].get('layout') == 'token' and name != PEGASUS)):
            raise ValueError('pinned upkeep rules card changed: ' + name)
        if name in pins['sources']:
            classify(oracle[name], row['csvid'])


def trial(csvid, name, variant, rows, oracle):
    mode, seat = variant.rsplit('_', 1)
    builder = Board if csvid in PILOTS else MaintenanceBoard
    board = builder(csvid, name, mode, int(seat), rows, oracle)
    board.run()
    if csvid in FOLLOWERS and variant == FOLLOWERS[csvid][0] + '_0':
        run = list(board.steps)
        board.steps = [('capture', '', '', '', 0, 0, 0, 0, 0), *run,
                       ('record_state', '', '', '', 0, 0, 0, 0, 0),
                       ('restore', '', '', '', 0, 0, 0, 0, 0), *run,
                       ('assert_recorded_state', '', '', '', 0, 0, 0, 0, 0)]
    return board


def setup_record(row, zone_names, names):
    ref, player, zone, csvid, state = row
    entry = dict(ref=ref, player=player, zone=zone_names[zone], name=names[csvid])
    if state:
        assert state in (1,16)
        entry['state'] = ['tapped' if state==1 else 'opponent_owned']
    return entry


def action(row, zone_names):
    op, ref, other, prop, player, value, zone, index, color = row
    entry = dict(op=op)
    if op == 'begin_required_attackers':
        return entry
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
    if op == 'play_land':
        return dict(op=op,ref=ref,value=value)
    if op == 'advance_scheduled_turn':
        return dict(op=op, value=value)
    entry.update(player=player, value=value, zone=zone_names[zone], index=index, color=color)
    return entry


def expand(name, csvid, declaration, shape, selected, rows, oracle):
    require_variants(shape, selected)
    validate_witnesses(oracle, rows)
    if classify(oracle[name], csvid) != {key: shape[key] for key in ('csvid', 'printed_cost', 'keywords')}:
        raise ValueError('exact registered upkeep rules card required')
    zones = {code: name for name, code in ZONES.items()}
    name_by_id = {row['csvid']: name for name, row in rows.items()}
    cases = []
    for variant in selected:
        board = trial(csvid, name, variant, rows, oracle)
        recipe = dict(family=FAMILY, version=2, variant=variant, params=declaration['params'],
                      oracle_text=declaration['oracle_text'])
        if str(csvid) in GAPS:
            recipe['untested_components'] = GAPS[str(csvid)]
        cases.append(dict(name=f'{PREFIX}_{csvid}_{variant}', card=name, fixture='empty_main', seed=SEED,
                          setup=[setup_record(row, zones, name_by_id) for row in board.setup],
                          steps=[action(row, zones) for row in board.steps], _recipe=recipe))
    return cases
