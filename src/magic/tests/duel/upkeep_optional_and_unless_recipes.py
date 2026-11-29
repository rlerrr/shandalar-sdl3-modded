"""Entry triggers and card selection scenarios from exact pinned Oracle records."""

from collections import Counter
from functools import lru_cache
import json
from pathlib import Path

from counter_condition_recurrence_recipes import exact
from recipes import card, cost_from_oracle, step

FAMILY = "upkeep_optional_and_unless"
PROFILE = Path(__file__).with_name("data") / "upkeep_optional_and_unless_wave9_profiles.json"
PATH, TYRANT, TIDES, SPAWN = 12346, 6515, 2693, 621
MODES = {
    PATH: ("cast_match", "decline_match", "opposing_match", "noncreature"),
    TYRANT: ("paid_combat", "three_red", "decline"),
    TIDES: ("pay_two_creatures", "opposing_payer", "decline", "unfunded"),
    SPAWN: ("island_and_blocks", "wrong_controller", "decline"),
}
SINGLE = set()
PREFIX = "UpkeepFollowupOptionalAndUnlessRecipe"
SEED = 3793
ZONES = {"hand": 0, "battlefield": 1, "library": 2, "graveyard": 3, "exile": 4}
ZERO = [0] * 6
FOREST, ISLAND, MOUNTAIN, PLAINS, SWAMP = "Forest", "Island", "Mountain", "Plains", "Swamp"
BEAR, CUB, GIANT, SPIDER, FLYER, ZOMBIES = (
    "Grizzly Bears", "Bear Cub", "Hill Giant", "Giant Spider", "Suntail Hawk", "Scathe Zombies"
)
WITNESSES = {FOREST, ISLAND, MOUNTAIN, PLAINS, SWAMP, BEAR, CUB, GIANT, SPIDER, FLYER, ZOMBIES}

DJINN, WURM, AMULET, GALVANOTH, GORILLA, REMAINS, GURZIGOST, TORMENTOR = (
    2464, 3758, 641, 11447, 2288, 6384, 5818, 14117
)
FISH, BELL, KAMI, KHERU, KURO, TSUNAMI, MAGNETIC, MINION = (
    427, 7260, 7673, 14304, 7292, 10595, 439, 2036
)
FOLLOWERS = (DJINN, WURM, AMULET, GALVANOTH, GORILLA, REMAINS, GURZIGOST, TORMENTOR,
             FISH, BELL, KAMI, KHERU, KURO, TSUNAMI, MAGNETIC, MINION)
MODES.update({
    DJINN: ("life_claim", "mana_claim", "decline_flying"),
    WURM: ("pay_trample", "no_enchantment", "decline"),
    AMULET: ("pay_spell_damage", "unfunded", "decline"),
    GALVANOTH: ("cast_spell", "reject_creature", "decline"),
    GORILLA: ("snow_forest_combat", "forest_damage", "wrong_controller"),
    REMAINS: ("amplify_return", "zero_amplify", "unfunded"),
    GURZIGOST: ("pay_and_redirect", "normal_combat", "short_grave"),
    TORMENTOR: ("draw_flying", "opponent_life", "opponent_creature"),
    FISH: ("pay_untap", "unfunded", "island_restriction", "lose_island"),
    BELL: ("team_size_and_end", "decline"),
    KAMI: ("pay_and_soulshift", "unfunded_soulshift", "ineligible_soulshift"),
    KHERU: ("return_combat", "leave_exiles", "unfunded"),
    KURO: ("paid_life_ability", "short_black", "decline"),
    TSUNAMI: ("return_flying", "borrowed_land", "no_land", "decline"),
    MAGNETIC: ("own_payment", "opposing_payment", "unfunded"),
    MINION: ("sacrifice_destroy", "unpaid", "prevented_damage"),
})
SINGLE |= {(WURM, "decline"), (GALVANOTH, "decline"), (BELL, "decline"), (TSUNAMI, "decline")}
BOOK, BOLT, SHOCK, INCINERATE, MURDER = "Spellbook", "Lightning Bolt", "Shock", "Incinerate", "Murder"
FOG, SNOW, UNSUMMON, STONE_RAIN = "Fog", "Snow-Covered Forest", "Unsummon", "Stone Rain"
AIR, SANCTUARY, SPIRIT, EXPENSIVE_SPIRIT = "Air Elemental", "Personal Sanctuary", "Kami of False Hope", "Keiga, the Tide Star"
ANTHEM = "Glorious Anthem"
WITNESSES |= {BOOK, BOLT, SHOCK, INCINERATE, MURDER, FOG, SNOW, UNSUMMON, STONE_RAIN,
              AIR, SANCTUARY, SPIRIT, EXPENSIVE_SPIRIT, ANTHEM}
ZONE_NAMES = {code: name for name, code in ZONES.items()}
GAPS = {
    GALVANOTH: ["The headless selector proves the top-card scope and actual optional cast. Private hand-view presentation is unobserved."],
    GURZIGOST: ["The main-phase activation-eligibility receipt retains the printed activated ability. Positive damage redirection uses the production postblock dialog. Activation at other times and independent redirection refusal are unobserved."],
    REMAINS: ["Amplify Auto reveals every eligible Zombie in the two deterministic reveal fixtures. Partial hidden reveal is unobserved."],
    DJINN: ["Payment and control transfer are exercised on the other player's upkeep. Paying while already controlling the creature has no independent receipt."],
    BELL: ["The delayed end-step sacrifice is observed through the complete production cleanup and end-turn operation."],
    KHERU: ["Random return uses exactly one eligible creature and an ineligible land, so the selected creature is seed-independent."],
}



@lru_cache(maxsize=1)
def profiles():
    return json.loads(PROFILE.read_bytes())


def classify(record, csvid):
    if (csvid not in MODES or record.get("layout") != "normal" or record.get("selected_face")
            or record.get("card_faces") or "upkeep" not in record.get("oracle_text", "")):
        raise ValueError("whole pinned optional upkeep clauses record required")
    return dict(csvid=csvid, printed_mana=record["mana_cost"], rules=record["oracle_text"])


def variants(shape):
    return [f"{mode}_{seat}" for mode in MODES[shape["csvid"]]
            for seat in ((0,) if (shape["csvid"], mode) in SINGLE else (0, 1))]


def validate_variants(shape, selected):
    if (type(selected) is not list or not selected or any(type(mode) is not str for mode in selected)
            or len(set(selected)) != len(selected) or set(selected) - set(variants(shape))):
        raise ValueError("distinct supported optional upkeep clauses scenarios required")


def spec(declaration, record):
    source = profiles()["sources"].get(record.get("name"))
    if not source or not exact(source["oracle"], record):
        raise ValueError("exact pinned optional upkeep clauses primary required")
    shape = classify(record, source["registry"]["csvid"])
    if (declaration.get("family") != FAMILY or type(declaration.get("version")) is not int
            or declaration["version"] != 2 or declaration.get("oracle_text") != record["oracle_text"]
            or not exact(declaration.get("params"), shape)):
        raise ValueError("versioned whole optional upkeep clauses declaration required")
    validate_variants(shape, declaration.get("variants"))
    return dict(shape, family=FAMILY)


def validate_witnesses(oracle, rows):
    pins = profiles()
    if set(pins) != {"sources", "witnesses"} or set(pins["witnesses"]) != WITNESSES:
        raise ValueError("independent exact optional upkeep clauses witnesses required")
    if {pin["registry"]["csvid"] for pin in pins["sources"].values()} != set(MODES):
        raise ValueError("exact optional upkeep clauses primaries required")
    for group in ("sources", "witnesses"):
        for name, pin in pins[group].items():
            row = rows.get(name, {})
            if (not exact(oracle.get(name), pin["oracle"]) or not exact(row, pin["registry"])
                    or row.get("kind") != "card" or oracle[name].get("layout") != "normal"):
                raise ValueError("changed entry source or witness: " + name)
            if group == "sources":
                if not str(row.get("handler", "")).startswith("manalinkeh_card_"):
                    raise ValueError("implemented entry primary required")
                classify(oracle[name], row["csvid"])


class Board:
    def __init__(self, csvid, name, mode, owner, rows, oracle):
        self.csvid, self.name, self.mode, self.owner, self.foe = csvid, name, mode, owner, 1 - owner
        self.rows, self.oracle = rows, oracle
        self.setup, self.steps, self.objects = [], [], {}
        self.life = [20, 20]
        self.library = [[], []]
        self.add("source", name, owner, "hand")

    def add(self, ref, name, seat, zone, *, tapped=False, opponent_owned=False):
        fixture = card(name, ref, seat, zone)
        if tapped:
            fixture["state"] = ["tapped"]
        if opponent_owned:
            fixture.setdefault("state", []).append("opponent_owned")
        self.setup.append(fixture)
        self.objects[ref] = dict(name=name, player=seat, zone=zone)
        if zone == "library":
            self.library[seat].append(ref)

    def emit(self, op, ref="", other="", prop="", *, player=0, value=0, zone=0, index=0, color=0):
        if op == "choose_mana_source":
            self.steps.append(step(op, ref=ref))
            return
        if op == "assert_counter":
            self.steps.append(step(op, ref=ref, counter_kind=prop, value=value))
            return
        if op in {"untap_step", "upkeep_step", "draw_step"}:
            self.steps.append(step(op, player=player))
            return
        fields = dict(ref=ref, other=other, property=prop, player=player, value=value, index=index, color=color)
        values = {key: item for key, item in fields.items() if item or key == "value"}
        if op in {"set_mana", "assert_mana"}:
            values.update(player=player, color=color)
        elif op.startswith("assert_zone"):
            values.update(player=player, zone=ZONE_NAMES[zone], index=index)
        elif op in {"choose_trigger_source", "choose_player", "choose_color", "assert_matching_permanents",
                    "bind_permanent_copy", "bind_hand_copy", "choose_trigger", "choose_zone_card", "choose_optional_zone", "choose_optional_target", "assert_shuffle_count", "assert_offered_card"}:
            values["player"] = player
        if op in {"bind_permanent_copy", "bind_hand_copy", "assert_offered_card"}:
            values["index"] = index
        if op in {"choose_trigger_source", "choose_optional_target"}:
            values.pop("value")
        self.steps.append(step(op, **values))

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

    def finish_upkeep(self, player):
        replay = self.csvid in FOLLOWERS
        if replay:
            self.emit("capture")
        self.emit("upkeep_step", player=player)
        self.emit("assert_unused_choices")
        self.resolve()
        if replay:
            self.emit("record_state")
            self.emit("restore")
            self.emit("ai_roundtrip")
            self.emit("upkeep_step", player=player)
            self.emit("assert_unused_choices")
            self.resolve()
            self.emit("assert_recorded_state")

    def descendants(self):
        matched = self.mode in ("cast_match", "decline_match")
        play = self.mode == "cast_match"
        top = PLAINS if self.mode == "noncreature" else BEAR
        self.deck(self.owner, (top, ISLAND, SWAMP))
        self.deck(self.foe, (MOUNTAIN, FOREST))
        self.add("own_creature", CUB if matched else GIANT, self.owner, "battlefield")
        self.add("rival_creature", CUB, self.foe, "battlefield")
        self.start_paid_source()
        self.check_other_upkeep()
        self.prepare_upkeep(self.owner)
        self.emit("choose_zone_card", player=self.owner, value=self.rows[top]["csvid"])
        if matched:
            self.emit("choose_dialog", player=self.owner, value=int(not play))
        self.finish_upkeep(self.owner)
        self.emit("assert_offered_count", value=1)
        self.emit("assert_offered_card", player=self.owner, index=0, value=self.rows[top]["csvid"])
        top_ref = self.library[self.owner][0]
        if play:
            self.move(top_ref, "battlefield")
        else:
            self.library[self.owner].append(self.library[self.owner].pop(0))
        self.state()

    def begin_current_combat(self):
        self.emit("turn", player=self.owner)
        self.emit("begin_attackers")
        self.emit("attack", ref="source", value=1)
        self.observe("source", "attacking", 1)
        self.declaration_end()
        self.emit("begin_blockers")

    def finish_current_combat(self):
        self.emit("advance_combat")
        self.observe("source", "blocked", 1)
        self.emit("combat_damage")
        self.resolve()
        self.emit("end_combat")

    def tyrant(self):
        paid = self.mode == "paid_combat"
        insufficient = self.mode == "three_red"
        self.decks()
        red_mana = [f"red_land_{index}" for index in range(3 if insufficient else 4)]
        for ref in red_mana:
            self.add(ref, MOUNTAIN, self.owner, "battlefield")
        if insufficient:
            self.add("off_color", FOREST, self.owner, "battlefield")
        if paid:
            self.add("ground", BEAR, self.foe, "battlefield")
            self.add("reach", SPIDER, self.foe, "battlefield")
        self.start_paid_source()
        self.check_other_upkeep()
        self.prepare_upkeep(self.owner)
        self.emit("present_ai_dialogs", value=1)
        if not insufficient:
            self.emit("choose_dialog", player=self.owner, value=int(not paid))
            if paid and self.owner == 0:
                for ref in red_mana:
                    self.emit("choose_mana_source", ref=ref)
        self.finish_upkeep(self.owner)
        self.emit("present_ai_dialogs")
        for ref in red_mana:
            self.observe(ref, "tapped", int(paid))
        if insufficient:
            self.observe("off_color", "tapped", 0)
        if not paid:
            self.move("source", "graveyard")
            self.state()
            return
        self.state()
        self.emit("turn", player=self.owner)
        self.fund(self.owner, [0, 0, 0, 0, 1, 0])
        self.emit("can_activate", ref="source", value=1)
        self.emit("activate", ref="source", value=1)
        self.resolve()
        self.observe("source", "power", 7)
        self.observe("source", "toughness", 6)
        self.mana("assert_mana", self.owner)
        self.begin_current_combat()
        self.emit("block", ref="ground", other="source", value=0)
        self.emit("block", ref="reach", other="source", value=1)
        self.finish_current_combat()
        self.move("reach", "graveyard")
        self.life[self.foe] -= 10
        self.observe("source", "damage", 0)
        self.emit("cleanup")
        self.emit("refresh")
        self.observe("source", "power", 6)
        self.state()

    def tides(self):
        cross = self.mode == "opposing_payer"
        decline = self.mode == "decline"
        unfunded = self.mode == "unfunded"
        two = self.mode == "pay_two_creatures"
        active = self.foe if cross else self.owner
        self.decks()
        nongreen = ["red", "white"] if two else ["red"]
        self.add("red", GIANT, active, "battlefield", tapped=True)
        if two:
            self.add("white", FLYER, active, "battlefield", tapped=True)
        self.add("green", BEAR, active, "battlefield", tapped=True)
        lands = [f"fee_land_{index}" for index in range(0 if unfunded else 2 * len(nongreen))]
        for ref in lands:
            self.add(ref, FOREST, active, "battlefield", tapped=True)
        self.start_paid_source()
        for player in (self.foe, self.owner):
            self.prepare_upkeep(player)
            if player == active:
                for ref in (*nongreen, "green"):
                    self.observe(ref, "tapped", 1)
                for ref in lands:
                    self.observe(ref, "tapped", 0)
                for index in range(len(nongreen) if not unfunded else 0):
                    self.emit("choose_dialog", player=player, value=int(decline))
                    if not decline and player == 0:
                        for ref in lands[index * 2:index * 2 + 2]:
                            self.emit("choose_mana_source", ref=ref)
            self.finish_upkeep(player)
            if player == active:
                for ref in nongreen:
                    self.observe(ref, "tapped", int(decline or unfunded))
                self.observe("green", "tapped", 1)
                for ref in lands:
                    self.observe(ref, "tapped", int(not decline))
                self.state()

    def spawn(self):
        paid = self.mode == "island_and_blocks"
        island = self.mode != "wrong_controller"
        self.decks()
        self.add("island", ISLAND, self.owner if island else self.foe, "battlefield")
        self.add("off_type", FOREST, self.owner, "battlefield")
        if paid:
            self.add("red_blocker", GIANT, self.foe, "battlefield")
            self.add("black_blocker", ZOMBIES, self.foe, "battlefield")
        self.start_paid_source()
        self.check_other_upkeep()
        self.prepare_upkeep(self.owner)
        if island:
            self.emit("choose_dialog", player=self.owner, value=int(not paid))
            if paid and self.owner == 0:
                self.emit("choose_target", ref="island", player=0)
        self.finish_upkeep(self.owner)
        if paid:
            self.move("island", "graveyard")
        else:
            self.move("source", "graveyard")
            self.life[self.owner] -= 6
        self.state()
        if paid:
            self.begin_current_combat()
            self.emit("block", ref="red_blocker", other="source", value=0)
            self.emit("block", ref="black_blocker", other="source", value=1)
            self.finish_current_combat()
            self.move("black_blocker", "graveyard")
            self.observe("source", "damage", 2)
            self.state()

    def fee_lands(self, color, amount):
        name = {1: SWAMP, 2: ISLAND, 3: FOREST, 4: MOUNTAIN, 5: PLAINS}[color]
        refs = [f"fee_{index}" for index in range(amount)]
        for ref in refs:
            self.add(ref, name, self.owner, "battlefield")
        return refs

    def offer_payment(self, refs, *, pay=True, has_dialog=True):
        self.emit("present_ai_dialogs", value=1)
        if has_dialog:
            self.emit("choose_dialog", player=self.owner, value=int(not pay))
        if pay and self.owner == 0:
            for ref in refs:
                self.emit("choose_mana_source", ref=ref)

    def finish_payment(self, refs, *, paid):
        self.finish_upkeep(self.owner)
        self.emit("present_ai_dialogs")
        for ref in refs:
            self.observe(ref, "tapped", int(paid))

    def owner_upkeep(self):
        self.check_other_upkeep()
        self.prepare_upkeep(self.owner)

    def paid_spell(self, ref, actor, *, target=None):
        self.pending_cast(ref, player=actor, target=target)
        self.resolve()
        self.move(ref, "graveyard")

    def attack_source(self, *, blocker=None, rejected=None, trample=0, double=False):
        self.emit("turn", player=self.owner)
        self.emit("begin_attackers")
        self.emit("attack", ref="source", value=1)
        self.declaration_end()
        self.emit("begin_blockers")
        if rejected is not None:
            self.emit("block", ref=rejected, other="source", value=0)
        if blocker is not None:
            self.emit("block", ref=blocker, other="source", value=1)
        self.emit("advance_combat")
        self.observe("source", "blocked", int(blocker is not None))
        self.emit("combat_damage")
        self.resolve()
        self.emit("end_combat")
        power = int(self.oracle[self.name]["power"])
        if blocker is None:
            self.life[self.foe] -= power * (2 if double else 1)
        else:
            self.move(blocker, "graveyard")
            self.life[self.foe] -= trample

    def ordinary_age(self):
        self.emit("advance_turn")
        self.emit("advance_turn")

    def djinn(self):
        mana = self.mode == "mana_claim"
        claim = self.mode != "decline_flying"
        self.decks()
        for index in range(2 if mana else 0):
            self.add(f"red_{index}", MOUNTAIN, self.foe, "battlefield")
        if not claim:
            self.add("ground", BEAR, self.foe, "battlefield")
        self.start_paid_source()
        self.prepare_upkeep(self.foe)
        self.emit("choose_dialog", player=self.foe, value=1 if mana else 0 if claim else 2)
        if mana and self.foe == 0:
            for index in range(2):
                self.emit("choose_mana_source", ref=f"red_{index}")
        self.finish_upkeep(self.foe)
        if claim:
            self.objects["source"]["player"] = self.foe
            self.emit("bind_permanent_copy", ref="claimed", player=self.foe,
                      index=0, value=self.csvid)
            self.observe("claimed", "power", 5)
            self.observe("claimed", "toughness", 4)
            self.observe("claimed", "sick", 1)
            if not mana:
                self.life[self.foe] -= 2
            else:
                for index in range(2):
                    self.observe(f"red_{index}", "tapped", 1)
            self.state()
        else:
            self.state()
            self.emit("advance_turn")
            self.attack_source(rejected="ground")
            self.state()

    def wurm(self):
        no = self.mode == "no_enchantment"
        decline = self.mode == "decline"
        self.decks()
        if not no:
            self.add("fee_enchantment", ANTHEM, self.owner, "battlefield")
        self.add("rival_enchantment", ANTHEM, self.foe, "battlefield")
        if not no and not decline:
            self.add("blocker", BEAR, self.foe, "battlefield")
        self.begin_source()
        self.resolve()
        self.move("source", "battlefield")
        self.observe("source", "power", 9 + int(not no))
        self.owner_upkeep()
        if not no and self.owner == 0:
            if decline:
                self.emit("choose_cancel_target", player=0)
            else:
                self.emit("choose_target", ref="fee_enchantment", player=0)
        self.finish_upkeep(self.owner)
        if not no and not decline:
            self.move("fee_enchantment", "graveyard")
            self.observe("source", "power", 9)
            # Rival Anthem makes the actual Bear a 3/3.
            self.attack_source(blocker="blocker", trample=6)
            self.observe("source", "damage", 3)
        else:
            self.move("source", "graveyard")
        self.state()

    def amulet(self):
        paid = self.mode == "pay_spell_damage"
        decline = self.mode == "decline"
        self.decks()
        refs = self.fee_lands(3, 3 if paid or decline else 2)
        self.add("large", BOLT, self.foe, "hand")
        self.add("small", SHOCK, self.foe, "hand")
        self.start_paid_source()
        self.owner_upkeep()
        if paid or decline:
            self.offer_payment(refs, pay=paid)
        self.finish_payment(refs, paid=paid)
        if not paid:
            self.move("source", "graveyard")
        self.state()
        self.emit("turn", player=self.owner)
        self.emit("choose_player", player=self.foe, value=self.owner)
        self.paid_spell("large", self.foe)
        self.life[self.owner] -= 2 if paid else 3
        self.state()
        self.emit("choose_player", player=self.foe, value=self.owner)
        self.paid_spell("small", self.foe)
        self.life[self.owner] -= 2
        self.state()

    def galvanoth(self):
        play = self.mode == "cast_spell"
        creature = self.mode == "reject_creature"
        top = BEAR if creature else BOLT
        self.deck(self.owner, (top, ISLAND, SWAMP))
        self.deck(self.foe, (FOREST, MOUNTAIN))
        self.start_paid_source()
        self.owner_upkeep()
        if self.owner == 0 and self.mode != "decline":
            self.emit("choose_trigger_source", ref="source", player=0)
        if self.mode != "decline":
            self.emit("observe_search_filters", value=1)
            self.emit("choose_zone_card" if play else "choose_optional_zone", player=self.owner,
                      value=self.rows[top]["csvid"])
            if play:
                self.emit("choose_player", player=self.owner, value=self.foe)
        self.finish_upkeep(self.owner)
        if play:
            self.move(self.library[self.owner][0], "graveyard")
            self.life[self.foe] -= 3
        self.state()
        if self.mode != "decline":
            self.emit("assert_offered_count", value=1)
            self.emit("assert_offered_legal_card", index=self.rows[top]["csvid"], value=int(play))

    def gorilla(self):
        snow = self.mode == "snow_forest_combat"
        paid = self.mode != "wrong_controller"
        self.decks()
        self.add("forest", SNOW if snow else FOREST, self.owner if paid else self.foe, "battlefield")
        self.add("island", ISLAND, self.owner, "battlefield")
        self.add("victim", BEAR, self.foe, "battlefield")
        if snow:
            self.add("later_blocker", BEAR, self.foe, "battlefield")
        self.start_paid_source()
        self.owner_upkeep()
        if paid and self.owner == 0:
            self.emit("choose_target", ref="forest", player=0)
        self.finish_upkeep(self.owner)
        if not paid:
            self.move("source", "graveyard")
            self.life[self.owner] -= 7
            self.state()
            return
        self.move("forest", "graveyard")
        self.state()
        if snow:
            self.attack_source(blocker="victim", trample=5)
            self.observe("source", "damage", 2)
            self.emit("cleanup")
            self.emit("refresh")
            self.gorilla_expiry_combat()
        else:
            self.emit("turn", player=self.owner)
            self.emit("can_activate", ref="source", value=1)
            self.emit("choose_target", ref="victim", player=self.owner)
            self.emit("activate", ref="source", value=1)
            self.resolve()
            self.move("victim", "graveyard")
            self.observe("source", "tapped", 1)
            self.observe("source", "damage", 2)
        self.state()

    def gorilla_expiry_combat(self):
        # A separate combat after expiry tests the same blocker without trample.
        self.emit("advance_turn")
        self.emit("advance_turn")
        self.emit("untap_step", player=self.owner)
        self.emit("turn", player=self.owner)
        self.emit("begin_attackers")
        self.emit("attack", ref="source", value=1)
        self.declaration_end()
        self.emit("begin_blockers")
        self.emit("block", ref="later_blocker", other="source", value=1)
        self.emit("advance_combat")
        self.emit("combat_damage")
        self.resolve()
        self.emit("end_combat")
        self.move("later_blocker", "graveyard")
        self.observe("source", "damage", 2)

    def remains(self):
        amplified = self.mode == "amplify_return"
        funded = self.mode != "unfunded"
        self.decks()
        refs = self.fee_lands(1, 3 if funded else 2)
        if amplified:
            self.add("zombie", ZOMBIES, self.owner, "hand")
            self.add("removal", MURDER, self.owner, "hand")
        self.begin_source()
        if self.owner == 0:
            self.emit("choose_dialog", player=0)
        if amplified:
            self.emit("choose_zone", player=0, value=-1)
        self.resolve()
        self.move("source", "battlefield" if amplified else "graveyard")
        if amplified:
            self.emit("assert_counter", ref="source", prop="plus1", value=1)
            self.observe("source", "power", 1)
            self.observe("source", "toughness", 1)
            self.emit("assert_zone_multiplicity", player=self.owner, zone=ZONES["hand"],
                      index=self.rows[ZOMBIES]["csvid"], value=1)
            self.paid_spell("removal", self.owner, target="source")
            self.move("source", "graveyard")
        self.state()
        self.owner_upkeep()
        if funded:
            self.emit("choose_dialog", player=self.owner)
            if self.owner == 0:
                for ref in refs:
                    self.emit("choose_mana_source", ref=ref)
        self.finish_upkeep(self.owner)
        if funded:
            self.move("source", "hand")
        self.state()
        for ref in refs:
            self.observe(ref, "tapped", int(funded))

    def gurzigost(self):
        short = self.mode == "short_grave"
        redirect = self.mode == "pay_and_redirect"
        self.decks()
        self.add("corpse0", BOOK, self.owner, "graveyard")
        if not short:
            self.add("corpse1", BOOK, self.owner, "graveyard")
            self.add("blocker", BEAR, self.foe, "battlefield")
            self.add("discard", FOREST, self.owner, "hand")
        self.start_paid_source()
        self.owner_upkeep()
        if not short:
            for _ in range(2):
                self.emit("choose_zone_card", player=self.owner, value=self.rows[BOOK]["csvid"])
        self.finish_upkeep(self.owner)
        if short:
            self.move("source", "graveyard")
            self.state()
            return
        for ref in ("corpse0", "corpse1"):
            self.move(ref, "library")
            self.library[self.owner].append(ref)
        self.state()
        self.emit("turn", player=self.owner)
        if redirect:
            self.fund(self.owner, [0, 0, 0, 2, 0, 0])
            self.emit("can_activate", ref="source", value=1)
        self.emit("begin_attackers")
        self.emit("attack", ref="source", value=1)
        self.declaration_end()
        self.emit("begin_blockers")
        self.emit("block", ref="blocker", other="source", value=1)
        if redirect:
            self.emit("choose_dialog", player=self.owner, value=1)
            self.emit("discard_policy", value=1)
        self.emit("advance_combat")
        self.emit("assert_unused_choices")
        self.emit("combat_damage")
        self.resolve()
        self.emit("end_combat")
        if redirect:
            self.move("discard", "graveyard")
            self.life[self.foe] -= 6
        else:
            self.move("blocker", "graveyard")
        self.observe("source", "damage", 2)
        self.emit("discard_policy")
        self.state()

    def tormentor(self):
        draw = self.mode == "draw_flying"
        sacrifice = self.mode == "opponent_creature"
        self.decks()
        self.add("ground", BEAR, self.foe, "battlefield")
        self.start_paid_source()
        self.owner_upkeep()
        self.emit("present_ai_dialogs", value=1)
        self.emit("choose_dialog", player=self.foe, value=1 if sacrifice else 0 if draw else 2)
        if sacrifice and self.foe == 0:
            self.emit("choose_target", ref="ground", player=0)
        self.finish_upkeep(self.owner)
        self.emit("present_ai_dialogs")
        if draw:
            self.draw(self.owner, 1)
        elif sacrifice:
            self.move("ground", "graveyard")
        else:
            self.life[self.foe] -= 3
        self.state()
        if draw:
            self.attack_source(rejected="ground")
            self.state()

    def fish(self):
        deny = self.mode == "island_restriction"
        destroy = self.mode == "lose_island"
        paid = self.mode == "pay_untap"
        self.decks()
        refs = self.fee_lands(2, 3 if paid else 1 if destroy else 2)
        if not deny:
            self.add("rival_island", ISLAND, self.foe, "battlefield")
        if destroy:
            self.add("rain", STONE_RAIN, self.owner, "hand")
        self.start_paid_source()
        if destroy:
            self.paid_spell("rain", self.owner, target=refs[0])
            self.move(refs[0], "graveyard")
            self.move("source", "graveyard")
            self.state()
            return
        self.ordinary_age()
        self.emit("turn", player=self.owner)
        self.emit("begin_attackers")
        self.emit("attack", ref="source", value=int(not deny))
        self.declaration_end()
        self.emit("begin_blockers")
        self.emit("advance_combat")
        self.emit("combat_damage")
        self.resolve()
        self.emit("end_combat")
        if not deny:
            self.life[self.foe] -= 6
        self.state()
        if deny:
            return
        self.owner_upkeep()
        self.observe("source", "tapped", 1)
        if paid:
            if self.owner == 0:
                self.emit("choose_trigger_source", ref="source", player=0)
                for ref in refs:
                    self.emit("choose_mana_source", ref=ref)
        self.finish_upkeep(self.owner)
        self.observe("source", "tapped", int(not paid))
        for ref in refs:
            self.observe(ref, "tapped", int(paid))
        self.state()

    def bell(self):
        take = self.mode != "decline"
        self.decks()
        self.add("recipient", BEAR, self.owner, "battlefield")
        self.add("other", FLYER, self.owner, "battlefield")
        self.add("rival", GIANT, self.foe, "battlefield")
        self.start_paid_source()
        self.owner_upkeep()
        if take:
            if self.owner == 0:
                self.emit("choose_trigger_source", ref="source", player=0)
            self.emit("choose_target", ref="recipient", player=self.owner)
        self.finish_upkeep(self.owner)
        self.observe("recipient", "power", 4 if take else 2)
        self.observe("recipient", "toughness", 4 if take else 2)
        self.observe("other", "power", 1)
        self.state()
        self.emit("cleanup")
        self.emit("refresh")
        if take:
            self.move("recipient", "graveyard")
        self.state()

    def kami(self):
        pay = self.mode == "pay_and_soulshift"
        eligible = self.mode != "ineligible_soulshift"
        self.decks()
        refs = self.fee_lands(3, int(pay))
        self.add("spirit", SPIRIT if eligible else EXPENSIVE_SPIRIT, self.owner, "graveyard")
        self.add("nonspirit", BEAR, self.owner, "graveyard")
        self.add("removal", MURDER, self.owner, "hand")
        self.start_paid_source()
        self.owner_upkeep()
        if pay:
            self.offer_payment(refs)
        elif eligible:
            self.emit("choose_zone_card", player=self.owner, value=self.rows[SPIRIT]["csvid"])
        self.finish_upkeep(self.owner)
        if not pay:
            self.move("source", "graveyard")
            if eligible:
                self.move("spirit", "hand")
        self.state()
        if pay:
            self.emit("turn", player=self.owner)
            self.pending_cast("removal", player=self.owner, target="source")
            self.emit("choose_zone_card", player=self.owner, value=self.rows[SPIRIT]["csvid"])
            self.resolve()
            self.move("removal", "graveyard")
            self.move("source", "graveyard")
            self.move("spirit", "hand")
            self.state()

    def kheru(self):
        returned = self.mode != "unfunded"
        leaving = self.mode == "leave_exiles"
        self.decks()
        refs = self.fee_lands(1, 3 if returned else 2)
        self.add("corpse", GIANT, self.owner, "graveyard")
        self.add("land_corpse", FOREST, self.owner, "graveyard")
        self.add("ground", BEAR, self.foe, "battlefield")
        self.add("flying", FLYER, self.foe, "battlefield")
        if leaving:
            self.add("bounce", UNSUMMON, self.owner, "hand")
        self.start_paid_source()
        self.owner_upkeep()
        if returned:
            if self.owner == 0:
                self.emit("choose_trigger_source", ref="source", player=0)
                for ref in refs:
                    self.emit("choose_mana_source", ref=ref)
        self.finish_upkeep(self.owner)
        if not returned:
            self.state()
            return
        self.move("corpse", "battlefield")
        self.emit("bind_permanent_copy", ref="revived", player=self.owner,
                  value=self.rows[GIANT]["csvid"])
        self.observe("revived", "power", 3)
        self.observe("revived", "toughness", 3)
        self.state()
        self.emit("turn", player=self.owner)
        if leaving:
            self.paid_spell("bounce", self.owner, target="revived")
            self.move("corpse", "exile")
        else:
            self.emit("begin_attackers")
            self.emit("attack", ref="revived", value=1)
            self.declaration_end()
            self.emit("begin_blockers")
            self.emit("block", ref="ground", other="revived", value=0)
            self.emit("block", ref="flying", other="revived", value=1)
            self.emit("advance_combat")
            self.emit("combat_damage")
            self.resolve()
            self.emit("end_combat")
            self.move("flying", "graveyard")
            self.life[self.foe] -= 2
            self.observe("revived", "damage", 1)
        self.state()
        self.emit("cleanup")
        self.emit("refresh")
        self.move("corpse", "exile")
        self.state()

    def kuro(self):
        paid = self.mode == "paid_life_ability"
        decline = self.mode == "decline"
        self.decks()
        refs = self.fee_lands(1, 4 if paid or decline else 3)
        self.add("victim", GIANT, self.foe, "battlefield")
        self.start_paid_source()
        self.owner_upkeep()
        if paid or decline:
            self.offer_payment(refs, pay=paid)
        self.finish_payment(refs, paid=paid)
        if not paid:
            self.move("source", "graveyard")
            self.state()
            return
        self.state()
        self.emit("turn", player=self.owner)
        self.emit("choose_target", ref="victim", player=self.owner)
        self.emit("activate", ref="source", value=1)
        self.resolve()
        self.life[self.owner] -= 1
        self.observe("victim", "power", 2)
        self.observe("victim", "toughness", 2)
        self.state()
        self.emit("cleanup")
        self.emit("refresh")
        self.observe("victim", "power", 3)
        self.observe("victim", "toughness", 3)
        self.state()

    def tsunami(self):
        no_land = self.mode == "no_land"
        borrowed = self.mode == "borrowed_land"
        decline = self.mode == "decline"
        self.decks()
        if not no_land:
            self.add("land", FOREST, self.owner, "battlefield", opponent_owned=borrowed)
        self.add("rival_land", ISLAND, self.foe, "battlefield")
        self.add("ground", BEAR, self.foe, "battlefield")
        self.start_paid_source()
        self.owner_upkeep()
        if not no_land:
            if decline:
                self.emit("choose_cancel_target", player=self.owner)
            else:
                self.emit("choose_target", ref="land", player=self.owner)
        self.finish_upkeep(self.owner)
        if not no_land and not decline:
            self.move("land", "hand")
            if borrowed:
                self.objects["land"]["player"] = self.foe
        else:
            self.move("source", "graveyard")
        self.state()
        if not no_land and not decline:
            self.attack_source(rejected="ground")
            self.state()

    def magnetic(self):
        cross = self.mode == "opposing_payment"
        funded = self.mode != "unfunded"
        active = self.foe if cross else self.owner
        self.decks()
        self.add("blue", AIR, active, "battlefield", tapped=True)
        self.add("green", BEAR, active, "battlefield", tapped=True)
        refs = [f"green_land_{i}" for i in range(4 if funded else 3)]
        for ref in refs:
            self.add(ref, FOREST, active, "battlefield", tapped=True)
        self.start_paid_source()
        for player in (self.foe, self.owner):
            self.prepare_upkeep(player)
            if player == active:
                self.observe("blue", "tapped", 1)
                self.observe("green", "tapped", 0)
                if funded and player == 0:
                    self.emit("choose_dialog", player=0)
                    for ref in refs:
                        self.emit("choose_mana_source", ref=ref)
            self.finish_upkeep(player)
            if player == active:
                self.observe("blue", "tapped", int(not funded))
                for ref in refs:
                    self.observe(ref, "tapped", int(funded))
            self.state()

    def minion(self):
        paid = self.mode == "sacrifice_destroy"
        prevented = self.mode == "prevented_damage"
        self.decks()
        if paid:
            self.add("fodder", BEAR, self.owner, "battlefield")
        if prevented:
            self.add("preventer", SANCTUARY, self.owner, "battlefield")
        self.add("black_spell", MURDER, self.foe, "hand")
        self.add("red_spell", BOLT, self.foe, "hand")
        self.add("land", FOREST, self.foe, "battlefield")
        self.start_paid_source()
        self.emit("can_target_creature", ref="black_spell", other="source")
        self.emit("can_target_creature", ref="red_spell", other="source", value=1)
        self.owner_upkeep()
        if paid and self.owner == 0:
            self.emit("choose_target", ref="fodder", player=0)
        self.finish_upkeep(self.owner)
        if paid:
            self.move("fodder", "graveyard")
        else:
            self.life[self.owner] -= 0 if prevented else 5
        self.observe("source", "tapped", int(not paid and not prevented))
        self.state()
        if paid:
            self.emit("turn", player=self.owner)
            self.emit("choose_target", ref="land", player=self.owner)
            self.emit("activate", ref="source", value=1)
            self.resolve()
            self.move("land", "graveyard")
            self.observe("source", "tapped", 1)
            self.emit("can_activate", ref="source")
            self.state()

    def run(self):
        scenarios = {
            PATH: self.descendants, TYRANT: self.tyrant, TIDES: self.tides, SPAWN: self.spawn,
            DJINN: self.djinn, WURM: self.wurm, AMULET: self.amulet, GALVANOTH: self.galvanoth,
            GORILLA: self.gorilla, REMAINS: self.remains, GURZIGOST: self.gurzigost,
            TORMENTOR: self.tormentor, FISH: self.fish, BELL: self.bell, KAMI: self.kami,
            KHERU: self.kheru, KURO: self.kuro, TSUNAMI: self.tsunami,
            MAGNETIC: self.magnetic, MINION: self.minion,
        }
        scenarios[self.csvid]()



def expand(name, csvid, declaration, shape, selected, rows, oracle):
    validate_variants(shape, selected)
    validate_witnesses(oracle, rows)
    if profiles()["sources"][name]["registry"]["csvid"] != csvid:
        raise ValueError("exact registered optional upkeep clauses primary CSVID required")
    output = []
    for variant in selected:
        mode, seat = variant.rsplit("_", 1)
        board = Board(csvid, name, mode, int(seat), rows, oracle)
        board.run()
        output.append(dict(
            name=f"{PREFIX}_{csvid}_{variant}", card=name, fixture="empty_main", seed=SEED,
            setup=board.setup, steps=board.steps,
            _recipe=dict(family=FAMILY, version=2, variant=variant, params=declaration["params"],
                         oracle_text=declaration["oracle_text"], untested_components=GAPS.get(csvid, [])),
        ))
    return output
