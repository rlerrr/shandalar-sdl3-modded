"""Whole-card upkeep sacrifice, conditional payment and phase riders."""

from collections import Counter
from functools import lru_cache
import json
from pathlib import Path

from generate_cases import OPS
from recipes import cost_from_oracle
from death_counter_trigger_recipes import exact


RIFT, AKUTA, ANOWON, ANURID = 4938, 7600, 10721, 5767
FOREST, ISLAND, MOUNTAIN, PLAINS, SWAMP = 'Forest', 'Island', 'Mountain', 'Plains', 'Swamp'
BOLT, BEAR, BOOK, GIANT = 'Lightning Bolt', 'Grizzly Bears', 'Spellbook', 'Hill Giant'
VAMPIRE, BLACK, MURDER = 'Child of Night', 'Scathe Zombies', 'Murder'
ZERO = [0] * 6
ZONES = {'hand': 0, 'battlefield': 1, 'library': 2, 'graveyard': 3, 'exile': 4}
DEFENSE, DEFILER, TASKMASTER, FLOW = 3983, 10257, 12344, 5217
PREFIX = 'UpkeepMandatoryPaymentsRecipe'
SEED = 3793
COLORLESS, MULTICOLOR = 'Darksteel Myr', 'Drogskol Captain'
BASIC, SNOW, NONBASIC, GATE = 'Forest', 'Snow-Covered Island', 'Volcanic Island', 'Izzet Guildgate'
KILL, ARTIFACT = 'Murder', 'Spellbook'
ENCHANTMENT = 'Fervor'
PILOTS = {DEFENSE: ('two', 'one', 'zero', 'below', 'removed_third'),
          DEFILER: ('both', 'no_mono', 'flying'),
          TASKMASTER: ('pick_other', 'only_source', 'flying'),
          FLOW: ('both', 'only_basics', 'one_sided')}
FAMILY = 'upkeep_mandatory_payments'
PROFILE = Path(__file__).with_name('data') / 'upkeep_mandatory_payments_wave9_profiles.json'
DOOM, MONUMENT, HARVESTER, DISASTER, INSTINCT, PIT, VORTEX, SLUG = 9766, 10531, 6898, 4008, 8079, 151, 344, 6728
POSSESSION, ONI, COLLAPSE, RUST, CHANCE, DJINN, ARROWS, SHISATO = 7330, 7342, 4037, 6772, 4054, 455, 1648, 7375
FOLLOWERS = {
    DOOM: ('self', 'other', 'trample'), MONUMENT: ('empty', 'pay', 'flying', 'indestructible'),
    HARVESTER: ('self', 'other', 'hit', 'noncombat'), DISASTER: ('six', 'seven', 'indestructible'),
    INSTINCT: ('creature', 'noncreature', 'empty'), PIT: ('other', 'alone', 'trample'),
    VORTEX: ('paid', 'no_land', 'deplete'), SLUG: ('both', 'empty'),
    POSSESSION: ('own_host', 'foreign_host', 'trample'), ONI: ('ogre', 'no_ogre', 'fear', 'fear_black', 'fear_artifact'),
    COLLAPSE: ('three', 'four', 'indestructible', 'regeneration'),
    RUST: ('pay', 'alone', 'flying'), CHANCE: ('five', 'six'),
    DJINN: ('island', 'forest', 'last_land', 'flying'), ARROWS: ('one', 'three', 'fizzle'),
    SHISATO: ('self', 'other', 'hit'),
}
SOURCES = {DEFENSE:'urza_legacy.c', DEFILER:'alara_reborn.c', TASKMASTER:'avacyn_restored.c', FLOW:'planeshift.c',
           DOOM:'eventide.c', MONUMENT:'zendikar.c', HARVESTER:'darksteel.c', DISASTER:'urza_legacy.c',
           INSTINCT:'guildpact.c', PIT:'unlimited.c', VORTEX:'the_dark.c', SLUG:'mirrodin.c',
           POSSESSION:'champions_of_kamigawa.c', ONI:'champions_of_kamigawa.c', COLLAPSE:'urza_legacy.c',
           RUST:'mirrodin.c', CHANCE:'urza_legacy.c', DJINN:'arabian_nights.c', ARROWS:'homelands.c',
           SHISATO:'champions_of_kamigawa.c'}
SMALL, WALL, RELIC = 'Prodigal Sorcerer', 'Dazzling Ramparts', 'Darksteel Relic'
ISLAND_DUAL, SHIELD, BOUNCE = 'Tundra', 'Wrap in Vigor', 'Boomerang'
SNAKE, OGRE = 'Sakura-Tribe Scout', 'Ogre Taskmaster'
JOLT = 'Hermetic Study'
GAPS = {
    DEFENSE: ['Initial threshold and a pre-upkeep creature loss are covered. The intervening-if recheck during the trigger response is unobserved.'],
    INSTINCT: ['Real reveal acknowledgement and resulting card movement are covered. Visibility to the opponent is unobserved.'],
    POSSESSION: ['Spirit and loss of original Bear subtype are observed directly. Demon is preserved in the pinned Oracle but lacks a direct subtype alias in the current observer.'],
    ARROWS: ['Three real activations and fourth-cost denial establish depletion. The current observer lacks an arrowhead counter alias.'],
    CHANCE: ['The production scheduled-turn selector observes one extra turn and return to the normal opponent.'],
    SHISATO: ['Real damage history and one missed untap are covered, followed by the next normal untap.'],
}


class PaidBoard:
    def __init__(self, csvid, name, mode, owner, rows, oracle):
        self.csvid, self.name, self.mode, self.owner, self.foe = csvid, name, mode, owner, 1 - owner
        self.rows, self.oracle = rows, oracle
        self.setup, self.steps, self.objects = [], [], {}
        self.life = [20, 20]
        self.library = [[], []]
        self.add("source", name, owner, "hand")

    def add(self, ref, name, seat, zone, *, opponent_owned=False):
        self.setup.append((ref, seat, ZONES[zone], self.rows[name]["csvid"], 16 if opponent_owned else 0))
        self.objects[ref] = dict(name=name, player=seat, zone=zone)
        if zone == "library":
            self.library[seat].append(ref)

    def emit(self, op, ref="", other="", prop="", *, player=0, value=0, zone=0, index=0, color=0):
        assert op in OPS
        self.steps.append((op, ref, other, prop, player, value, zone, index, color))

    def mana(self, op, seat, values=ZERO):
        for color, value in enumerate(values):
            self.emit(op, player=seat, value=value, color=color)

    def fund(self, seat, values):
        self.mana("set_mana", seat, values)
        self.emit("refresh")

    def cost(self, ref):
        record = self.oracle[self.objects[ref]["name"]]
        return cost_from_oracle(record)

    def move(self, ref, zone):
        obj = self.objects[ref]
        if obj["zone"] == "library":
            self.library[obj["player"]].remove(ref)
        obj["zone"] = zone

    def observe(self, ref, prop, value):
        self.emit("assert_card", ref=ref, prop=prop, value=value)

    def inspect_source(self):
        self.observe("source", "in_play", 1)
        for stat in ("power", "toughness"):
            if stat in self.oracle[self.name]:
                self.observe("source", stat, int(self.oracle[self.name][stat]))

    def receipts(self, pools=(ZERO, ZERO)):
        for seat in (0, 1):
            self.emit("assert_life", player=seat, value=self.life[seat])
            self.mana("assert_mana", seat, pools[seat])
            objects = [obj for obj in self.objects.values() if obj["player"] == seat]
            counts = Counter((obj["name"], obj["zone"]) for obj in objects)
            for name in sorted({obj["name"] for obj in objects}):
                for zone, code in ZONES.items():
                    self.emit("assert_zone_multiplicity", player=seat, zone=code,
                              index=self.rows[name]["csvid"], value=counts[name, zone])

    def resolve(self):
        self.emit("resolve")
        self.emit("refresh")
        self.emit("assert_choices_consumed")
        self.emit("assert_stack")

    def cast_source(self):
        self.emit("turn", player=self.owner)
        self.fund(self.foe, ZERO)
        self.fund(self.owner, self.cost("source"))
        self.emit("cast", ref="source", value=1)
        self.emit("assert_stack", value=1)
        self.mana("assert_mana", self.owner)
        self.resolve()
        self.move("source", "battlefield")
        self.inspect_source()

    def start_combat(self, *, actor, attacker):
        self.emit("advance_turn")
        if actor == self.owner:
            self.emit("advance_turn")
        self.emit("turn", player=actor)
        self.emit("begin_attackers")
        self.emit("attack", ref=attacker, value=1)
        self.observe(attacker, "attacking", 1)

    def declaration_end(self):
        self.emit("finish_attackers")
        self.emit("resolve")
        self.emit("refresh")
        self.emit("assert_unused_choices")
        self.emit("assert_stack")

    def complete_combat(self, *, attacker, blocker=None, legal=False, prevent_damage=False, pre_block=None):
        self.emit("begin_blockers")
        if blocker is not None:
            self.emit("block", ref=blocker, other=attacker, value=int(legal))
        if pre_block is not None:
            pre_block()
        self.emit("advance_combat")
        self.emit("assert_unused_choices")
        self.observe(attacker, "blocked", int(legal))
        self.emit("combat_damage")
        self.resolve()
        self.emit("end_combat")

        attacking = self.objects[attacker]
        power = int(self.oracle[attacking["name"]]["power"])
        if not legal:
            if not prevent_damage:
                self.life[1 - attacking["player"]] -= power
            return
        blocking = self.objects[blocker]
        block_power = int(self.oracle[blocking["name"]]["power"])
        for ref, amount in ((blocker, power), (attacker, block_power)):
            toughness = int(self.oracle[self.objects[ref]["name"]]["toughness"])
            if amount >= toughness:
                self.move(ref, "graveyard")
            else:
                self.observe(ref, "damage", amount)

    def pools(self, owner_pool=ZERO):
        return (owner_pool, ZERO) if self.owner == 0 else (ZERO, owner_pool)

    def deck(self, player, cards):
        for index, card in enumerate(cards):
            self.add(f"library_{player}_{index}", card, player, "library")

    def assert_top(self, player):
        self.emit("assert_zone", player=player, zone=ZONES["library"], value=len(self.library[player]))
        for index, ref in enumerate(self.library[player]):
            self.emit("assert_zone_card", player=player, zone=ZONES["library"], index=index,
                      value=self.rows[self.objects[ref]["name"]]["csvid"])

    def assert_zone_ref(self, ref, zone, amount):
        obj = self.objects[ref]
        self.emit("assert_zone_multiplicity", player=obj["player"], zone=ZONES[zone],
                  index=self.rows[obj["name"]]["csvid"], value=amount)

    def draw(self, player, count):
        assert len(self.library[player]) >= count
        for ref in self.library[player][:count]:
            self.move(ref, "hand")

    def state(self, owner_pool=ZERO):
        self.receipts(self.pools(owner_pool))
        for player in (0, 1):
            self.assert_top(player)

    def pending_cast(self, ref, *, player, target=None, response=False, fee_ref=None):
        self.fund(player, self.cost(fee_ref or ref))
        if target is not None:
            self.emit("choose_target", ref=target, player=player)
        self.emit("cast_response" if response else "cast", ref=ref, value=1)
        self.emit("assert_stack", value=2 if response else 1)
        self.mana("assert_mana", player)

    def begin_source(self):
        self.emit("turn", player=self.owner)
        self.fund(self.foe, ZERO)
        self.pending_cast("source", player=self.owner)
        self.assert_top(self.owner)
        self.assert_top(self.foe)

    def complete_source(self):
        self.resolve()
        self.move("source", "battlefield")
        self.inspect_source()






    def decks(self):
        self.deck(self.owner, (FOREST, ISLAND, PLAINS))
        self.deck(self.foe, (MOUNTAIN, SWAMP))

    def prepare_upkeep(self, player):
        self.emit("advance_turn")
        self.emit("untap_step", player=player)

    def upkeep(self, player):
        self.emit("upkeep_step", player=player)
        self.resolve()

    def start_paid_source(self):
        self.begin_source()
        self.complete_source()
        self.state()

    def check_other_upkeep(self):
        self.prepare_upkeep(self.foe)
        self.upkeep(self.foe)
        self.state()

    def case_spell(self, ref, player, *, target=None):
        self.pending_cast(ref, player=player, target=target)
        self.resolve()
        self.move(ref, "graveyard")


class PilotBoard(PaidBoard):
    def shuffle_receipt(self, player, count):
        self.emit('assert_shuffle_count', player=player, value=count)

    def defense(self):
        searches = self.mode in ('two', 'one', 'zero')
        count = {'two': 2, 'one': 1, 'zero': 0}.get(self.mode, 0)
        # Distinct fetched cards, with the unselected tail stable under the real shuffle.
        if count == 2:
            deck = (BEAR, BASIC, GIANT)
        elif count == 1:
            deck = (BEAR, GIANT, GIANT)
        else:
            deck = (BEAR, BEAR)
        self.deck(self.owner, deck)
        enemy_count = 2 if self.mode == 'below' else 3
        for i in range(enemy_count):
            self.add(f'enemy_{i}', VAMPIRE, self.foe, 'battlefield')
        self.add('enemy_decoy', ARTIFACT, self.foe, 'battlefield')
        if self.mode == 'below':
            for i in range(3):
                self.add(f'ally_{i}', BEAR, self.owner, 'battlefield')
        if self.mode == 'removed_third':
            self.add('murder', KILL, self.owner, 'hand')
        self.start_paid_source()
        self.check_other_upkeep()
        self.shuffle_receipt(self.owner, 0)
        if self.mode == 'removed_third':
            self.case_spell('murder', self.owner, target='enemy_2')
            self.move('enemy_2', 'graveyard')
            self.state()
        self.prepare_upkeep(self.owner)
        if searches:
            for name in (BEAR, GIANT)[:count]:
                self.emit('choose_zone_card', player=self.owner, value=self.rows[name]['csvid'])
            if count < 2:
                self.emit('choose_zone', player=self.owner, value=-1)
        self.upkeep(self.owner)
        self.shuffle_receipt(self.owner, int(searches))
        self.shuffle_receipt(self.foe, 0)
        if searches:
            self.move('source', 'graveyard')
            for index in ((0, 2) if count == 2 else (0,) if count == 1 else ()):
                self.move(f'library_{self.owner}_{index}', 'battlefield')
        self.state()

    def attack_flying(self):
        self.emit('turn', player=self.owner)
        self.emit('begin_attackers')
        self.emit('attack', ref='source', value=1)
        self.declaration_end()
        self.complete_combat(attacker='source', blocker='ground', legal=False)

    def creature_payment(self):
        defiler = self.csvid == DEFILER
        choices = self.mode in ('both', 'pick_other')
        flying = self.mode == 'flying'
        eligible = (0, 1) if choices and defiler else (self.owner,) if choices else ()
        for player in (0, 1):
            if player in eligible:
                self.add(f'fee_{player}', VAMPIRE, player, 'battlefield')
                self.add(f'other_{player}', GIANT if player == 0 else VAMPIRE, player, 'battlefield')
            if defiler:
                self.add(f'colorless_{player}', COLORLESS, player, 'battlefield')
                self.add(f'multicolor_{player}', MULTICOLOR, player, 'battlefield')
        if not defiler:
            self.add('noncreature', ARTIFACT, self.owner, 'battlefield')
            self.add('foe_candidate', BEAR, self.foe, 'battlefield')
        if flying:
            self.add('ground', COLORLESS if defiler else BEAR, self.foe, 'battlefield')
        self.start_paid_source()
        for player in (self.foe, self.owner):
            self.prepare_upkeep(player)
            if player == 0 and player in eligible:
                self.emit('choose_target', ref=f'fee_{player}', player=0)
            self.upkeep(player)
            if player in eligible:
                self.move(f'fee_{player}', 'graveyard')
            self.state()
        if flying:
            self.attack_flying()
            self.state()

    def flow(self):
        eligible = (0, 1) if self.mode == 'both' else (self.foe,) if self.mode == 'one_sided' else ()
        for player in (0, 1):
            self.add(f'basic_{player}', BASIC, player, 'battlefield')
            self.add(f'snow_{player}', SNOW, player, 'battlefield')
            self.add(f'nonland_{player}', ARTIFACT, player, 'battlefield')
            if player in eligible:
                self.add(f'fee_{player}', NONBASIC, player, 'battlefield')
                if self.mode == 'both':
                    self.add(f'alternate_{player}', GATE if player == 0 else NONBASIC, player, 'battlefield')
        self.start_paid_source()
        for player in (self.foe, self.owner):
            self.prepare_upkeep(player)
            if player == 0 and player in eligible:
                self.emit('choose_target', ref='fee_0', player=0)
            self.upkeep(player)
            if player in eligible:
                self.move(f'fee_{player}', 'graveyard')
            self.state()

    def run(self):
        {DEFENSE: self.defense, DEFILER: self.creature_payment,
         TASKMASTER: self.creature_payment, FLOW: self.flow}[self.csvid]()


class UpkeepBoard(PaidBoard):
    def __init__(self, *args):
        super().__init__(*args)
        self.turn = self.owner

    def cost(self, ref):
        record = self.oracle[self.objects[ref]['name']]
        if self.objects[ref]['name'] == self.name and self.csvid == DOOM:
            assert record['mana_cost'] == '{4}{B/G}{B/G}{B/G}'
            return [4, 3, 0, 0, 0, 0]
        return super().cost(ref)

    def state(self, owner_pool=ZERO):
        # Missing triggers leave legal contingent inputs as ordinary observations.
        self.emit('assert_unused_choices', value=0)
        super().state(owner_pool)

    def resolve(self):
        self.emit('resolve')
        self.emit('refresh')
        self.emit('assert_unused_choices', value=0)
        self.emit('assert_choices_consumed')
        self.emit('assert_stack')

    def prepare_upkeep(self, player):
        assert self.turn == 1 - player
        super().prepare_upkeep(player)
        self.turn = player

    def next_turn(self, *, scheduled=False, expected=None):
        if scheduled:
            self.emit('advance_scheduled_turn', value=expected)
            self.turn = expected
        else:
            self.emit('advance_turn')
            self.turn = 1 - self.turn

    def own_upkeep(self, *, choice=None):
        self.check_other_upkeep()
        self.prepare_upkeep(self.owner)
        if choice:
            choice()
        self.upkeep(self.owner)

    def select_sacrifice(self, ref, *, player=None, automatic=False):
        chooser = self.owner if player is None else player
        if chooser == 0 or not automatic:
            self.emit('choose_target', ref=ref, player=chooser)

    def paid(self, ref, *, player=None, target=None, choices=None):
        actor = self.owner if player is None else player
        self.pending_cast(ref, player=actor, target=target)
        if choices:
            choices()
        self.resolve()
        record = self.oracle[self.objects[ref]['name']]
        self.move(ref, 'battlefield' if any(kind in record['type_line'] for kind in ('Creature', 'Artifact', 'Enchantment')) else 'graveyard')

    def own_attack(self, ref='source'):
        assert self.turn == self.owner
        self.emit('turn', player=self.owner)
        self.emit('begin_attackers')
        self.emit('attack', ref=ref, value=1)
        self.observe(ref, 'attacking', 1)
        self.declaration_end()

    def damage(self, *, power, blocker=None, legal=False, trample=0, surviving=True, self_damage=0, before_damage=None):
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
        if not legal:
            self.life[self.foe] -= power
        else:
            self.life[self.foe] -= trample
            self.move(blocker, 'graveyard')
            if surviving:
                self.observe('source', 'damage', self_damage)

    def stats(self, ref, p, t):
        self.observe(ref, 'power', p)
        self.observe(ref, 'toughness', t)

    def sacrifice_creature(self):
        other = self.mode != 'self' and not (self.csvid == PIT and self.mode == 'alone')
        if other:
            self.add('payment', WALL if self.csvid == DOOM else VAMPIRE, self.owner, 'battlefield')
        if self.mode == 'trample':
            self.add('blocker', 'Welkin Tern' if self.csvid == PIT else BEAR, self.foe, 'battlefield')
        self.start_paid_source()
        if other and self.csvid == DOOM:
            self.stats('payment', 0, 7)
        choose = None
        if self.csvid == DOOM or other:
            choose = lambda: self.select_sacrifice('payment' if other else 'source', automatic=self.csvid != DOOM)
        self.own_upkeep(choice=choose)
        if other:
            self.move('payment', 'graveyard')
        elif self.csvid == DOOM:
            self.move('source', 'graveyard')
        if self.csvid == DOOM:
            self.life[self.owner] += 7 if other else 10
        elif not other:
            self.life[self.owner] -= 7
        if self.mode == 'trample':
            self.own_attack()
            self.damage(power=10 if self.csvid == DOOM else 7, blocker='blocker', legal=True,
                        trample=8 if self.csvid == DOOM else 6, self_damage=2)
        self.state()

    def monument(self):
        alive = self.mode != 'empty'
        if alive:
            self.add('payment', GIANT if self.owner == 1 and self.mode in ('flying', 'indestructible') else BEAR,
                     self.owner, 'battlefield')
        riders = self.mode in ('flying', 'indestructible')
        if riders:
            self.add('survivor', GIANT, self.owner, 'battlefield')
            self.add('ground', VAMPIRE, self.foe, 'battlefield')
        if self.mode == 'indestructible':
            self.add('kill', KILL, self.foe, 'hand')
        self.start_paid_source()
        if alive:
            self.stats('payment', 4 if self.owner == 1 and riders else 3, 4 if self.owner == 1 and riders else 3)
        if riders:
            self.stats('survivor', 4, 4)
            self.stats('ground', 2, 1)
        self.own_upkeep(choice=lambda: self.select_sacrifice('payment', automatic=True) if alive else None)
        self.move('payment' if alive else 'source', 'graveyard')
        if self.owner == 1 and riders:
            self.emit('bind_permanent_copy', ref='survivor', player=self.owner, value=self.rows[GIANT]['csvid'], index=0)
        if self.mode == 'indestructible':
            self.paid('kill', player=self.foe, target='survivor')
            self.observe('survivor', 'in_play', 1)
            self.stats('survivor', 4, 4)
        if self.mode == 'flying':
            self.own_attack('survivor')
            self.emit('begin_blockers')
            self.emit('block', ref='ground', other='survivor', value=0)
            self.emit('advance_combat')
            self.emit('combat_damage')
            self.resolve()
            self.emit('end_combat')
            self.life[self.foe] -= 4
        self.state()

    def harvester(self):
        other = self.mode != 'self'
        if other:
            self.add('fee', ENCHANTMENT, self.owner, 'battlefield')
        if self.mode in ('hit', 'noncombat'):
            self.add('enemy_a', RELIC, self.foe, 'battlefield')
            self.add('enemy_b', RELIC, self.foe, 'battlefield')
        if self.mode == 'noncombat':
            self.add('gift', JOLT, self.owner, 'hand')
        self.start_paid_source()
        self.own_upkeep(choice=lambda: self.select_sacrifice('fee' if other else 'source', automatic=True))
        self.move('fee' if other and self.owner == 0 else 'source', 'graveyard')
        if self.owner == 1 and other:
            # The automated seat legally sacrifices its source, so its surviving-source rider is not reached.
            self.state()
            return
        if self.mode == 'noncombat':
            self.paid('gift', target='source')
            self.emit('choose_player', player=self.owner, value=self.foe)
            self.emit('activate', ref='gift', value=1)
            self.resolve()
            self.life[self.foe] -= 1
        elif self.mode == 'hit':
            self.own_attack()
            def sacrifices():
                if self.foe == 0:
                    for ref in ('enemy_a', 'enemy_b'):
                        self.select_sacrifice(ref, player=0)
            self.damage(power=5, before_damage=sacrifices)
            self.move('enemy_a', 'graveyard')
            self.move('enemy_b', 'graveyard')
        self.state()

    def disaster(self):
        collapse = self.csvid == COLLAPSE
        regen_player = 0 if self.mode == 'regeneration' else self.foe
        threshold = 4 if collapse else 7
        below = self.mode in ('three', 'six')
        count = threshold - int(below)
        for i in range(count):
            self.add(f'victim_{i}', VAMPIRE if collapse else FOREST, i % 2, 'battlefield')
        if self.mode == 'indestructible':
            self.add('immune', COLORLESS if collapse else 'Darksteel Citadel', self.foe, 'battlefield')
        if self.mode == 'regeneration':
            self.add('shield', SHIELD, regen_player, 'hand')
            for index in range(2):
                self.add(f'regen_land_{index}', FOREST, regen_player, 'battlefield')
        self.start_paid_source()
        self.check_other_upkeep()
        self.prepare_upkeep(self.owner)
        if self.mode == 'regeneration':
            self.emit('choose_priority', ref='shield', player=regen_player)
            if regen_player == 0:
                for index in range(2):
                    self.emit('choose_mana_source', ref=f'regen_land_{index}')
        self.upkeep(self.owner)
        if self.mode == 'regeneration':
            self.move('shield', 'graveyard')
            for index in range(2):
                self.observe(f'regen_land_{index}', 'tapped', 1)
        if not below:
            self.move('source', 'graveyard')
            for i in range(count):
                self.move(f'victim_{i}', 'graveyard')
        if self.mode == 'indestructible':
            self.observe('immune', 'in_play', 1)
        self.state()

    def instinct(self):
        creature = self.mode == 'creature'
        if self.mode != 'empty':
            self.deck(self.owner, (GIANT, FOREST) if creature else (FOREST, FOREST))
        self.start_paid_source()
        self.own_upkeep(choice=lambda: self.emit('choose_zone', player=0, value=-1) if self.mode != 'empty' else None)
        if creature:
            entrant = f'library_{self.owner}_0'
            self.move(entrant, 'battlefield')
            self.emit('bind_permanent_copy', ref='entrant', player=self.owner, value=self.rows[GIANT]['csvid'])
            self.stats('entrant', 3, 3)
            self.own_attack('entrant')
            self.emit('begin_blockers')
            self.emit('advance_combat')
            self.emit('combat_damage')
            self.resolve()
            self.emit('end_combat')
            self.life[self.foe] -= 3
        self.state()
        self.next_turn()
        if creature:
            self.move(entrant, 'graveyard')
        self.state()

    def vortex(self):
        no_land = self.mode == 'no_land'
        if not no_land:
            self.add('cast_fee', FOREST, self.owner, 'battlefield')
            self.add('own_land', FOREST, self.owner, 'battlefield')
            self.add('enemy_land', FOREST, self.foe, 'battlefield')
            if self.mode == 'paid':
                self.add('spare', FOREST, self.owner, 'battlefield')
        self.emit('turn', player=self.owner)
        self.fund(self.foe, ZERO)
        self.fund(self.owner, self.cost('source'))
        if self.owner == 0 and not no_land:
            self.emit('choose_target', ref='cast_fee', player=0)
        self.emit('cast', ref='source', value=1)
        if no_land:
            # A legal cast must create the pending source before its unless-counter trigger resolves.
            self.emit('require_card', ref='source', prop='in_hand', value=0)
        self.emit('assert_stack', value=1)
        self.mana('assert_mana', self.owner)
        self.emit('announce_spell', ref='source', value=1)
        self.resolve()
        self.move('source', 'graveyard' if no_land else 'battlefield')
        if no_land:
            self.state()
            return
        self.move('cast_fee', 'graveyard')
        self.state()
        for player, ref in ((self.foe, 'enemy_land'), (self.owner, 'own_land')):
            self.prepare_upkeep(player)
            self.select_sacrifice(ref, player=player, automatic=True)
            self.upkeep(player)
            self.move(ref, 'graveyard')
            if player == self.owner and self.mode == 'deplete':
                self.move('source', 'graveyard')
            self.state()

    def artifact_fee(self):
        slug = self.csvid == SLUG
        pay = self.mode in ('both', 'pay', 'flying')
        if pay:
            for player in ((0, 1) if slug else (self.owner,)):
                self.add(f'fee_{player}', RELIC, player, 'battlefield')
        self.add('wrong_type', ENCHANTMENT, self.owner, 'battlefield')
        if self.mode == 'flying':
            self.add('ground', VAMPIRE, self.foe, 'battlefield')
        self.start_paid_source()
        if slug:
            for player in (self.foe, self.owner):
                self.prepare_upkeep(player)
                if pay:
                    self.select_sacrifice(f'fee_{player}', player=player, automatic=True)
                self.upkeep(player)
                if pay:
                    self.move(f'fee_{player}', 'graveyard')
                self.state()
        else:
            self.own_upkeep(choice=lambda: self.select_sacrifice(f'fee_{self.owner}', automatic=True) if pay else None)
            if pay:
                self.move(f'fee_{self.owner}', 'graveyard')
            else:
                self.life[self.owner] -= 4
            self.observe('source', 'tapped', int(not pay))
            if self.mode == 'flying':
                self.own_attack()
                self.damage(power=4, blocker='ground')
            self.state()

    def possession(self):
        foreign = self.mode == 'foreign_host'
        self.add('host', BEAR, self.foe if foreign else self.owner, 'battlefield')
        self.add('payment', VAMPIRE, self.owner, 'battlefield')
        if self.mode == 'trample':
            self.add('blocker', BEAR, self.foe, 'battlefield')
        self.emit('turn', player=self.owner)
        self.fund(self.foe, ZERO)
        self.paid('source', target='host')
        self.stats('host', 5, 5)
        self.emit('assert_matching_permanents', player=self.foe if foreign else self.owner,
                  index=self.rows[BEAR]['csvid'], prop='subtype_Spirit', value=1)
        self.emit('assert_matching_permanents', player=self.foe if foreign else self.owner,
                  index=self.rows[BEAR]['csvid'], prop='subtype_Bear', value=0)
        self.own_upkeep(choice=lambda: self.select_sacrifice('payment', automatic=True))
        self.move('payment', 'graveyard')
        self.stats('host', 5, 5)
        if self.mode == 'trample':
            self.own_attack('host')
            self.emit('begin_blockers')
            self.emit('block', ref='blocker', other='host', value=1)
            self.emit('advance_combat')
            self.emit('combat_damage')
            self.resolve()
            self.emit('end_combat')
            self.move('blocker', 'graveyard')
            self.observe('host', 'damage', 2)
            self.life[self.foe] -= 3
        self.state()

    def oni(self):
        ogre = self.mode != 'no_ogre'
        if ogre:
            self.add('ogre', OGRE, self.owner, 'battlefield')
        if self.mode.startswith('fear'):
            self.add('blocker', BLACK if self.mode == 'fear_black' else COLORLESS if self.mode == 'fear_artifact' else BEAR,
                     self.foe, 'battlefield')
        self.start_paid_source()
        self.own_upkeep(choice=lambda: self.select_sacrifice('source', automatic=True) if not ogre else None)
        if not ogre:
            self.move('source', 'graveyard')
        if self.mode.startswith('fear'):
            self.own_attack()
            if self.mode == 'fear_artifact':
                self.emit('begin_blockers')
                self.emit('block', ref='blocker', other='source', value=1)
                self.emit('advance_combat')
                self.emit('combat_damage')
                self.resolve()
                self.emit('end_combat')
                self.observe('blocker', 'damage', 5)
                self.observe('source', 'damage', 0)
            else:
                self.damage(power=5, blocker='blocker', legal=self.mode == 'fear_black', self_damage=2)
        self.state()

    def chance(self):
        self.life[self.owner] = 5 if self.mode == 'five' else 6
        self.emit('set_life', player=self.owner, value=self.life[self.owner])
        self.start_paid_source()
        self.own_upkeep()
        extra = self.mode == 'five'
        if extra:
            self.move('source', 'graveyard')
        self.state()
        self.next_turn(scheduled=True, expected=self.owner if extra else self.foe)
        self.state()
        self.next_turn(scheduled=True, expected=self.foe if extra else self.owner)
        self.state()

    def djinn(self):
        island = self.mode == 'island'
        self.add('payment', ISLAND_DUAL if island else FOREST, self.owner, 'battlefield')
        if self.mode != 'last_land':
            self.add('spare', FOREST, self.owner, 'battlefield')
        if self.mode == 'flying':
            self.add('ground', VAMPIRE, self.foe, 'battlefield')
        self.start_paid_source()
        self.own_upkeep(choice=lambda: self.select_sacrifice('payment', automatic=True))
        self.move('spare' if island and self.owner == 1 else 'payment', 'graveyard')
        if island and self.owner == 0:
            self.life[self.owner] -= 3
        if self.mode == 'last_land':
            self.move('source', 'graveyard')
        if self.mode == 'flying':
            self.own_attack()
            self.damage(power=5, blocker='ground')
        self.state()

    def arrows(self):
        self.add('victim', WALL, self.foe, 'battlefield')
        if self.mode == 'three':
            self.add('untap', 'Twiddle', self.owner, 'hand')
        if self.mode == 'fizzle':
            self.add('bounce', BOUNCE, self.foe, 'hand')
        self.start_paid_source()
        activations = 3 if self.mode == 'three' else 1
        self.check_other_upkeep()
        self.prepare_upkeep(self.owner)
        self.upkeep(self.owner)
        self.observe('source', 'in_play', 1)
        for count in range(activations):
            if count:
                self.check_other_upkeep()
                self.prepare_upkeep(self.owner)
                self.upkeep(self.owner)
            self.emit('can_activate', ref='source', value=1)
            self.emit('choose_target', ref='victim', player=self.owner)
            self.emit('activate', ref='source', value=1)
            self.observe('source', 'tapped', 1)
            self.emit('assert_stack', value=1)
            if self.mode == 'fizzle':
                self.fund(self.foe, self.cost('bounce'))
                self.emit('choose_target', ref='victim', player=self.foe)
                self.emit('cast', ref='bounce', value=1)
                self.mana('assert_mana', self.foe)
                self.emit('assert_stack', value=2)
                # Ordinary response-to-ability cast uses the live activation stack.
                self.resolve()
                self.move('bounce', 'graveyard')
                self.move('victim', 'hand')
            else:
                self.resolve()
                self.observe('victim', 'minus1_counters', count + 1)
                self.stats('victim', -count - 1, 6 - count)
            self.emit('can_activate', ref='source', value=0)
            self.state()
        if activations == 3:
            self.paid('untap', target='source', choices=lambda: self.emit('choose_dialog', player=self.owner, value=1))
            self.observe('source', 'tapped', 0)
            self.emit('can_activate', ref='source', value=0)
        self.check_other_upkeep()
        self.prepare_upkeep(self.owner)
        self.upkeep(self.owner)
        if activations == 3:
            self.move('source', 'graveyard')
        else:
            self.observe('source', 'in_play', 1)
        self.state()

    def shisato(self):
        other = self.mode != 'self'
        if other:
            self.add('payment', SNAKE, self.owner, 'battlefield')
        self.add('non_snake', WALL, self.owner, 'battlefield')
        if self.mode == 'hit':
            self.add('enemy', SMALL, self.foe, 'battlefield')
        self.start_paid_source()
        self.own_upkeep(choice=lambda: self.select_sacrifice('payment' if other else 'source', automatic=True))
        self.move('payment' if other and self.owner == 0 else 'source', 'graveyard')
        if self.owner == 1 and other:
            self.state()
            return
        if self.mode == 'hit':
            self.emit('choose_player', player=self.foe, value=self.owner)
            self.emit('activate', ref='enemy', value=1)
            self.resolve()
            self.life[self.owner] -= 1
            self.observe('enemy', 'tapped', 1)
            self.own_attack()
            self.damage(power=2)
            self.prepare_upkeep(self.foe)
            self.observe('enemy', 'tapped', 1)
            self.upkeep(self.foe)
            self.state()
            # Return via actual turn edges, sacrificing Shisato at its next upkeep.
            self.prepare_upkeep(self.owner)
            self.select_sacrifice('source', automatic=True)
            self.upkeep(self.owner)
            self.move('source', 'graveyard')
            self.prepare_upkeep(self.foe)
            self.observe('enemy', 'tapped', 0)
            self.upkeep(self.foe)
        self.state()

    def run(self):
        self.emit('present_ai_dialogs', value=1)
        actions = {DOOM:self.sacrifice_creature, PIT:self.sacrifice_creature, MONUMENT:self.monument,
                   HARVESTER:self.harvester, DISASTER:self.disaster, COLLAPSE:self.disaster,
                   INSTINCT:self.instinct, VORTEX:self.vortex, SLUG:self.artifact_fee, RUST:self.artifact_fee,
                   POSSESSION:self.possession, ONI:self.oni, CHANCE:self.chance, DJINN:self.djinn,
                   ARROWS:self.arrows, SHISATO:self.shisato}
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
    modes = PILOTS[csvid] if csvid in PILOTS else FOLLOWERS[csvid]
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
                or row.get('kind') != 'card' or oracle[name].get('layout') != 'normal' or oracle[name].get('card_faces')):
            raise ValueError('pinned upkeep rules card changed: ' + name)
        if name in pins['sources']:
            classify(oracle[name], row['csvid'])


def trial(csvid, name, variant, rows, oracle):
    mode, seat = variant.rsplit('_', 1)
    builder = PilotBoard if csvid in PILOTS else UpkeepBoard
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
        if csvid in GAPS:
            recipe['untested_components'] = GAPS[csvid]
        cases.append(dict(name=f'{PREFIX}_{csvid}_{variant}', card=name, fixture='empty_main', seed=SEED,
                          setup=[setup_record(row, zones, name_by_id) for row in board.setup],
                          steps=[action(row, zones) for row in board.steps], _recipe=recipe))
    return cases
