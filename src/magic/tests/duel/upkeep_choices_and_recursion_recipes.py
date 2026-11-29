"""Entry triggers and card selection scenarios from exact pinned Oracle records."""

from collections import Counter
from functools import lru_cache
import json
from pathlib import Path

from counter_condition_recurrence_recipes import exact
from recipes import card, cost_from_oracle, step

FAMILY = "upkeep_choices_and_recursion"
PROFILE = Path(__file__).with_name("data") / "upkeep_choices_and_recursion_wave9_profiles.json"
MUDSLIDE, MIRROR, PURGATORY, PYRE = 2043, 6930, 2569, 5077
MODES = {
    MUDSLIDE: ("own_two", "opposing_payment", "decline", "unfunded"),
    MIRROR: ("imprint_copy", "decline_copy", "no_imprint"),
    PURGATORY: ("own_return", "borrowed_return", "unfunded", "token_guard"),
    PYRE: ("return_recast", "unfunded", "decline", "creature_damage"),
}
SINGLE = set()
PREFIX = "UpkeepChoicesAndRecursionRecipe"
SEED = 9002
ZONES = {"hand": 0, "battlefield": 1, "library": 2, "graveyard": 3, "exile": 4}
ZERO = [0] * 6
FOREST, ISLAND, MOUNTAIN, PLAINS, SWAMP = "Forest", "Island", "Mountain", "Plains", "Swamp"
BEAR, GIANT, FLYER = "Grizzly Bears", "Hill Giant", "Suntail Hawk"
NOURISH, WRATH, MANA_SHORT = "Nourish", "Wrath of God", "Mana Short"
WITNESSES = {FOREST, ISLAND, MOUNTAIN, PLAINS, SWAMP, BEAR, GIANT, FLYER, NOURISH, WRATH, MANA_SHORT}


SELECTION, ROHGAHH, HAVEN, CURSE, VAPOR, WARP, EVOCATION, GNAT, MOON, SIPHONER, KOW = (
    2564, 777, 357, 1830, 2648, 2658, 11193, 8490, 15093, 16710, 17793
)
FOLLOWERS = (SELECTION, ROHGAHH, HAVEN, CURSE, VAPOR, WARP, EVOCATION, GNAT, MOON, SIPHONER, KOW)
MODES.update({
    SELECTION: ("take_second", "decline_first_bottom", "unfunded"),
    ROHGAHH: ("paid", "short_red", "decline"),
    HAVEN: ("rescue_return", "borrowed_return", "normal_permission", "decline_return"),
    CURSE: ("two_own", "opposing_payment", "unfunded"),
    VAPOR: ("pay_flying", "short_blue", "decline"),
    WARP: ("phase_in_and_pay", "phase_in_unpaid"),
    EVOCATION: ("both_lands", "both_creatures", "both_spells"),
    GNAT: ("pay_flying", "unfunded", "decline"),
    MOON: ("one_spell_combat", "two_own", "two_opposing"),
    SIPHONER: ("one_blocker_draw", "two_blockers_draw", "short_energy", "decline"),
    KOW: ("roll_one", "roll_other", "opposing_upkeep"),
})
SINGLE |= {(ROHGAHH,"decline"), (GNAT,"decline"), (SIPHONER,"decline"), (HAVEN,"decline_return"),
           (KOW,"roll_one"), (KOW,"roll_other")}
AIR, DRAKE, KOBOLDS, CRIMSON = "Air Elemental", "Wind Drake", "Kobolds of Kher Keep", "Crimson Kobolds"
BOOK, MURDER, SPIDER, ORNI = "Spellbook", "Murder", "Giant Spider", "Ornithopter"
WITNESSES |= {AIR, DRAKE, KOBOLDS, CRIMSON, BOOK, MURDER, SPIDER, ORNI}
ZONE_NAMES = {code:name for name,code in ZONES.items()}
GAPS = {
    MIRROR: ["The AI activation uses live slots incorrectly; the original lawful X/payment/filter/copy receipts stay exact."],
    HAVEN: ["Actual exile is exercised in the production regeneration window because the AI handler restricts its targets to destroyed creatures. Ordinary activation availability is independently asserted."],
    EVOCATION: ["Each seeded hand contains one eligible card, making the actual random selection seed-independent. Public versus private reveal presentation is unobserved."],
    KOW: ["Human-controller die outcomes use the independently traced first host RNG draw and seeds 2/48. The AI controller's own-upkeep die path reads the network result packet instead of sampling RNG, so that path remains unobserved; its opposing-upkeep control is exercised."],
}


@lru_cache(maxsize=1)
def profiles():
    return json.loads(PROFILE.read_bytes())


def classify(record, csvid):
    if (csvid not in MODES or record.get("layout") != "normal" or record.get("selected_face")
            or record.get("card_faces") or "upkeep" not in record.get("oracle_text", "")):
        raise ValueError("whole pinned upkeep choices and recursion record required")
    return dict(csvid=csvid, printed_mana=record["mana_cost"], rules=record["oracle_text"])


def variants(shape):
    return [f"{mode}_{seat}" for mode in MODES[shape["csvid"]]
            for seat in ((1,) if shape["csvid"] == KOW and mode == "opposing_upkeep" else
                         (0,) if (shape["csvid"], mode) in SINGLE else (0, 1))]


def validate_variants(shape, selected):
    if (type(selected) is not list or not selected or any(type(mode) is not str for mode in selected)
            or len(set(selected)) != len(selected) or set(selected) - set(variants(shape))):
        raise ValueError("distinct supported upkeep choices and recursion scenarios required")


def spec(declaration, record):
    source = profiles()["sources"].get(record.get("name"))
    if not source or not exact(source["oracle"], record):
        raise ValueError("exact pinned upkeep choices and recursion primary required")
    shape = classify(record, source["registry"]["csvid"])
    if (declaration.get("family") != FAMILY or type(declaration.get("version")) is not int
            or declaration["version"] != 2 or declaration.get("oracle_text") != record["oracle_text"]
            or not exact(declaration.get("params"), shape)):
        raise ValueError("versioned whole upkeep choices and recursion declaration required")
    validate_variants(shape, declaration.get("variants"))
    return dict(shape, family=FAMILY)


def validate_witnesses(oracle, rows):
    pins = profiles()
    if set(pins) != {"sources", "witnesses"} or set(pins["witnesses"]) != WITNESSES:
        raise ValueError("independent exact upkeep choices and recursion witnesses required")
    if {pin["registry"]["csvid"] for pin in pins["sources"].values()} != set(MODES):
        raise ValueError("exact upkeep choices and recursion primaries required")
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

    def add(self, ref, name, seat, zone, *, tapped=False, opponent_owned=False, token=False):
        fixture = card(name, ref, seat, zone)
        if tapped:
            fixture["state"] = ["tapped"]
        if opponent_owned:
            fixture.setdefault("state", []).append("opponent_owned")
        if token:
            fixture.setdefault("state", []).append("token")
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
        elif op in {"choose_trigger_source", "choose_x", "choose_player", "choose_color", "assert_matching_permanents",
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
        return ZERO.copy() if record["mana_cost"] == "{0}" else cost_from_oracle(record)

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

    def end_upkeep(self, player):
        self.emit("upkeep_step", player=player)
        self.emit("assert_unused_choices")
        self.resolve()

    def mudslide(self):
        cross = self.mode == "opposing_payment"
        declined = self.mode == "decline"
        funded = self.mode != "unfunded"
        two = self.mode == "own_two"
        active = self.foe if cross else self.owner
        self.decks()
        grounded = ["ground0", "ground1"] if two else ["ground0"]
        for ref in grounded:
            self.add(ref, BEAR, active, "battlefield", tapped=True)
        self.add("flyer", FLYER, active, "battlefield", tapped=True)
        self.add("other_ground", GIANT, 1-active, "battlefield", tapped=True)
        lands = [f"fee_{index}" for index in range(2 * len(grounded) if funded else 1)]
        for ref in lands:
            self.add(ref, FOREST, active, "battlefield", tapped=True)
        self.start_paid_source()
        for player in (self.foe, self.owner):
            self.prepare_upkeep(player)
            if player == active:
                for ref in grounded:
                    self.observe(ref, "tapped", 1)
                self.observe("flyer", "tapped", 0)
                for ref in lands:
                    self.observe(ref, "tapped", 0)
                if funded:
                    for index in range(len(grounded)):
                        self.emit("choose_dialog", player=player, value=int(declined))
                        if not declined and player == 0:
                            for ref in lands[2*index:2*index+2]:
                                self.emit("choose_mana_source", ref=ref)
            self.end_upkeep(player)
            if player == active:
                for ref in grounded:
                    self.observe(ref, "tapped", int(not funded or declined))
                for ref in lands:
                    self.observe(ref, "tapped", int(funded and not declined))
            self.observe("other_ground", "tapped", 1)
            self.state()

    def mirror(self):
        imprinted = self.mode != "no_imprint"
        copy = self.mode == "imprint_copy"
        self.decks()
        if imprinted:
            self.add("imprint", NOURISH, self.owner, "hand")
            self.add("creature_decoy", BEAR, self.owner, "hand")
            self.add("drain", MANA_SHORT, self.foe, "hand")
        self.start_paid_source()
        self.emit("can_activate", ref="source", value=1)
        if imprinted:
            self.fund(self.owner, [2,0,0,0,0,0])
            if self.owner == 0:
                self.emit("choose_x", player=0, value=2)
            else:
                self.emit("choose_zone_card", player=1, value=self.rows[NOURISH]["csvid"])
            self.emit("activate", ref="source", value=1)
            self.emit("assert_stack", value=1)
            self.mana("assert_mana", self.owner)
            self.observe("source", "tapped", 1)
            self.emit("observe_search_filters", value=1)
            self.emit("choose_zone_card", player=self.owner, value=self.rows[NOURISH]["csvid"])
            self.resolve()
            self.emit("assert_offered_count", value=2)
            self.emit("assert_offered_legal_card", index=self.rows[NOURISH]["csvid"], value=1)
            self.emit("assert_offered_legal_card", index=self.rows[BEAR]["csvid"], value=0)
            self.move("imprint", "exile")
            self.state()
            self.emit("choose_player", player=self.foe, value=self.owner)
            self.pending_cast("drain", player=self.foe)
            self.resolve()
            self.move("drain", "graveyard")
            self.state()
        self.check_other_upkeep()
        self.prepare_upkeep(self.owner)
        if imprinted:
            if self.owner == 0:
                self.emit("choose_trigger_source", ref="source", player=0)
            self.emit("choose_zone_card" if copy else "choose_optional_zone", player=self.owner,
                      value=self.rows[NOURISH]["csvid"])
        self.end_upkeep(self.owner)
        if copy:
            self.life[self.owner] += 6
        self.state()
        self.observe("source", "tapped", 0)
        self.emit("assert_forced_zone_choices")

    def purgatory(self):
        borrowed = self.mode == "borrowed_return"
        token = self.mode == "token_guard"
        paid = self.mode in ("own_return", "borrowed_return")
        self.decks()
        lands = [f"fee_{index}" for index in range(4 if paid else 3)]
        for ref in lands:
            self.add(ref, FOREST, self.owner, "battlefield")
        controller = self.foe if borrowed else self.owner
        self.add("corpse", BEAR, controller, "battlefield", opponent_owned=borrowed, token=token)
        self.add("wrath", WRATH, self.owner, "hand")
        self.start_paid_source()
        self.pending_cast("wrath", player=self.owner)
        self.resolve()
        self.move("wrath", "graveyard")
        self.move("corpse", "gone" if token else "exile")
        self.objects["corpse"]["player"] = self.owner
        self.state()
        self.check_other_upkeep()
        self.prepare_upkeep(self.owner)
        if paid:
            if self.owner == 0:
                self.emit("choose_trigger_source", ref="source", player=0)
                self.emit("choose_zone_card", player=0, value=self.rows[BEAR]["csvid"])
                for ref in lands:
                    self.emit("choose_mana_source", ref=ref)
        self.end_upkeep(self.owner)
        if paid:
            self.move("corpse", "battlefield")
            self.life[self.owner] -= 2
            self.emit("bind_permanent_copy", ref="returned", player=self.owner,
                      value=self.rows[BEAR]["csvid"])
            self.observe("returned", "power", 2)
            self.observe("returned", "toughness", 2)
            self.observe("returned", "sick", 1)
        for ref in lands:
            self.observe(ref, "tapped", int(paid))
        self.state()

    def pyre(self):
        creature = self.mode == "creature_damage"
        returned = self.mode in ("return_recast", "creature_damage")
        decline = self.mode == "decline"
        self.decks()
        lands = [f"fee_{index}" for index in range(3 if returned or decline else 2)]
        for ref in lands:
            self.add(ref, SWAMP, self.owner, "battlefield")
        if creature:
            self.add("victim", BEAR, self.foe, "battlefield")
        self.start_paid_source()
        self.fund(self.owner, [1,0,0,0,2,0])
        self.emit("can_activate", ref="source", value=1)
        self.emit("choose_target" if creature else "choose_player", ref="victim" if creature else "",
                  player=self.owner, value=0 if creature else self.foe)
        self.emit("activate", ref="source", value=1)
        self.emit("assert_stack", value=1)
        self.move("source", "graveyard")
        self.state()
        self.resolve()
        if creature:
            self.move("victim", "graveyard")
        else:
            self.life[self.foe] -= 2
        self.state()
        self.check_other_upkeep()
        self.prepare_upkeep(self.owner)
        if returned or decline:
            self.emit("choose_dialog", player=self.owner, value=int(decline))
            if returned and self.owner == 0:
                for ref in lands:
                    self.emit("choose_mana_source", ref=ref)
        self.end_upkeep(self.owner)
        if returned:
            self.move("source", "hand")
            self.emit("bind_hand_copy", ref="source", player=self.owner, value=self.csvid)
        for ref in lands:
            self.observe(ref, "tapped", int(returned))
        self.state()
        if self.mode == "return_recast":
            self.emit("turn", player=self.owner)
            self.pending_cast("source", player=self.owner)
            self.resolve()
            self.move("source", "battlefield")
            self.inspect_source()
            self.state()
            self.fund(self.owner, [1,0,0,0,2,0])
            self.emit("choose_player", player=self.owner, value=self.foe)
            self.emit("activate", ref="source", value=1)
            self.emit("assert_stack", value=1)
            self.move("source", "graveyard")
            self.resolve()
            self.life[self.foe] -= 2
            self.state()

    def common_start(self, *, target=None):
        self.emit("turn",player=self.owner)
        self.fund(self.foe,ZERO)
        self.pending_cast("source",player=self.owner,target=target)
        self.resolve()
        self.move("source","battlefield")
        self.state()

    def lands(self, names, *, player=None):
        player=self.owner if player is None else player
        refs=[f"fee_{i}" for i in range(len(names))]
        for ref,name in zip(refs,names):
            self.add(ref,name,player,"battlefield")
        return refs

    def mana_intents(self, refs, player=None):
        player=self.owner if player is None else player
        if player==0:
            for ref in refs:
                self.emit("choose_mana_source",ref=ref)

    def upkeep_done(self, player, *, replay=True):
        if replay:
            self.emit("capture")
        self.emit("upkeep_step",player=player)
        self.emit("assert_unused_choices")
        self.resolve()
        if replay:
            self.emit("record_state")
            self.emit("restore")
            self.emit("ai_roundtrip")
            self.emit("upkeep_step",player=player)
            self.emit("assert_unused_choices")
            self.resolve()
            self.emit("assert_recorded_state")

    def own_upkeep_ready(self):
        self.check_other_upkeep()
        self.prepare_upkeep(self.owner)

    def paid_card(self, ref, actor, *, target=None, destination="graveyard"):
        self.pending_cast(ref,player=actor,target=target)
        self.resolve()
        self.move(ref,destination)

    def selection(self):
        paid=self.mode=="take_second"
        affordable=self.mode!="unfunded"
        refs=self.lands((FOREST,)* (4 if affordable else 3))
        self.deck(self.owner,(ISLAND,FOREST,SWAMP))
        self.deck(self.foe,(MOUNTAIN,PLAINS))
        self.common_start()
        self.own_upkeep_ready()
        self.emit("choose_zone",player=self.owner,value=-1)
        self.emit("present_ai_dialogs",value=1)
        if affordable:
            self.emit("choose_dialog",player=self.owner,value=int(not paid))
            if paid:
                self.mana_intents(refs)
        chosen=FOREST if paid else ISLAND
        self.emit("choose_zone_card",player=self.owner,value=self.rows[chosen]["csvid"])
        self.upkeep_done(self.owner)
        self.emit("present_ai_dialogs")
        self.emit("assert_offered_count",value=2)
        if paid:
            selected=self.library[self.owner][1]
            self.move(selected,"hand")
            self.move("source","graveyard")
        else:
            self.library[self.owner].append(self.library[self.owner].pop(0))
        for ref in refs:
            self.observe(ref,"tapped",int(paid))
        self.state()

    def rohgahh(self):
        paid=self.mode=="paid"
        decline=self.mode=="decline"
        self.decks()
        refs=self.lands((MOUNTAIN,)*(3 if paid or decline else 2))
        self.add("own_kobold",KOBOLDS,self.owner,"battlefield")
        self.add("foe_kobold",KOBOLDS,self.foe,"battlefield")
        self.add("other_kobold",CRIMSON,self.owner,"battlefield")
        self.common_start()
        self.observe("own_kobold","power",2)
        self.observe("own_kobold","toughness",3)
        self.observe("foe_kobold","power",0)
        self.observe("other_kobold","power",0)
        self.own_upkeep_ready()
        if paid:
            self.mana_intents(refs)
        elif decline:
            self.emit("choose_cancel_mana",player=0)
        self.upkeep_done(self.owner)
        if paid:
            for ref in refs:
                self.observe(ref,"tapped",1)
        else:
            for ref in ("source","own_kobold"):
                self.objects[ref]["player"]=self.foe
            self.emit("bind_permanent_copy",ref="transferred",player=self.foe,value=self.csvid)
            self.observe("transferred","tapped",1)
            self.emit("assert_matching_permanents",player=self.foe,index=self.rows[KOBOLDS]["csvid"],prop="tapped",value=1)
            self.emit("assert_matching_permanents",player=self.foe,index=self.rows[KOBOLDS]["csvid"],prop="power",value=2)
            self.observe("other_kobold","in_play",1)
        self.state()

    def haven(self):
        borrowed=self.mode=="borrowed_return"
        query=self.mode=="normal_permission"
        decline=self.mode=="decline_return"
        self.decks()
        self.add("protected",BEAR,self.owner,"battlefield",opponent_owned=borrowed)
        self.add("removal",MURDER,self.foe,"hand")
        if not query:
            self.add("drain",MANA_SHORT,self.foe,"hand")
        self.emit("turn",player=self.owner)
        self.fund(self.foe,ZERO)
        self.fund(self.owner,ZERO)
        self.emit("play_land",ref="source",value=1)
        self.move("source","battlefield")
        self.state()
        self.fund(self.owner,[2,0,0,0,0,0])
        self.emit("can_activate",ref="source",value=1)
        if query:
            self.observe("source","tapped",0)
            self.state([2,0,0,0,0,0])
            return
        self.pending_cast("removal",player=self.foe,target="protected")
        self.emit("announce_spell",ref="removal")
        self.emit("choose_target",ref="protected",player=self.owner)
        self.emit("activate_response",ref="source",value=1)
        self.emit("assert_unused_choices")
        self.emit("assert_stack",value=2)
        self.emit("resolve")
        self.emit("assert_unused_choices")
        self.emit("refresh")
        self.emit("assert_stack")
        self.move("removal","graveyard")
        self.move("protected","exile")
        self.objects["protected"]["player"]=self.foe if borrowed else self.owner
        self.observe("source","tapped",1)
        self.state()
        self.emit("choose_player",player=self.foe,value=self.owner)
        self.paid_card("drain",self.foe)
        self.state()
        self.own_upkeep_ready()
        if not decline and self.owner==0:
            self.emit("choose_trigger_source",ref="source",player=0)
        self.upkeep_done(self.owner)
        if not decline:
            self.move("source","graveyard")
            self.move("protected","battlefield")
            recipient=self.foe if borrowed else self.owner
            self.emit("bind_permanent_copy",ref="returned",player=recipient,value=self.rows[BEAR]["csvid"])
            self.observe("returned","sick",1)
            self.observe("returned","power",2)
        self.state()

    def curse(self):
        cross=self.mode=="opposing_payment"
        funded=self.mode!="unfunded"
        active=self.foe if cross else self.owner
        self.decks()
        self.add("first_blue",AIR,active,"battlefield",tapped=True)
        two=self.mode=="two_own"
        if two:
            self.add("second_blue",DRAKE,active,"battlefield",tapped=True)
        self.add("green",BEAR,active,"battlefield",tapped=True)
        refs=self.lands((ISLAND,)*(2 if two else int(funded)),player=active)
        self.common_start()
        for player in (self.foe,self.owner):
            self.prepare_upkeep(player)
            if player==active:
                self.observe("first_blue","tapped",1)
                self.observe("green","tapped",0)
                if funded:
                    for index in range(2 if two else 1):
                        self.emit("choose_dialog",player=player)
                        self.mana_intents([refs[index]],player)
            self.upkeep_done(player)
            if player==active:
                self.observe("first_blue","tapped",int(not funded))
                if two:
                    self.observe("second_blue","tapped",0)
                for ref in refs:
                    self.observe(ref,"tapped",int(funded))
            self.state()

    def vapor(self):
        paid=self.mode=="pay_flying"
        decline=self.mode=="decline"
        self.decks()
        refs=self.lands((ISLAND,)*(2 if paid or decline else 1))
        self.add("ground",BEAR,self.foe,"battlefield")
        self.common_start()
        self.own_upkeep_ready()
        if paid or decline:
            self.emit("choose_dialog",player=self.owner,value=int(decline))
            if paid:
                self.mana_intents(refs)
        self.upkeep_done(self.owner)
        self.observe("source","in_play",int(paid))
        self.state()
        if paid:
            self.emit("turn",player=self.owner)
            self.emit("begin_attackers")
            self.emit("attack",ref="source",value=1)
            self.declaration_end()
            self.emit("begin_blockers")
            self.emit("block",ref="ground",other="source",value=0)
            self.emit("advance_combat")
            self.emit("combat_damage")
            self.resolve()
            self.emit("end_combat")
            self.life[self.foe]-=3
        else:
            self.prepare_upkeep(self.foe)
            self.upkeep_done(self.foe)
            self.observe("source","in_play",0)
            self.prepare_upkeep(self.owner)
            self.observe("source","in_play",1)
            self.observe("source","power",3)
        self.state()

    def warp(self):
        paid=self.mode=="phase_in_and_pay"
        self.decks()
        refs=self.lands((FOREST,FOREST,FOREST,ISLAND) if paid else (FOREST,ISLAND))
        self.add("murder",MURDER,self.foe,"hand")
        self.common_start()
        self.own_upkeep_ready()
        self.observe("source","in_play",0)
        self.emit("can_target_creature",ref="murder",other="source",value=0)
        self.upkeep_done(self.owner)
        self.state()
        self.prepare_upkeep(self.foe)
        self.upkeep_done(self.foe)
        self.prepare_upkeep(self.owner)
        self.observe("source","in_play",1)
        self.emit("assert_counter",ref="source",prop="plus1",value=1)
        self.observe("source","power",2)
        self.observe("source","toughness",2)
        self.emit("can_target_creature",ref="murder",other="source",value=1)
        if paid:
            self.emit("choose_dialog",player=self.owner)
            self.mana_intents(refs)
        self.upkeep_done(self.owner)
        self.observe("source","in_play",int(paid))
        self.state()

    def evocation(self):
        land=self.mode=="both_lands"
        creature=self.mode=="both_creatures"
        self.decks()
        for player in (0,1):
            self.add(f"random_{player}",FOREST if land else BEAR if creature else NOURISH,player,"hand")
        self.common_start()
        for player in (self.foe,self.owner):
            self.prepare_upkeep(player)
            self.emit("choose_dialog",player=self.owner,value=0)
            self.upkeep_done(player)
            self.move(f"random_{player}","battlefield" if land or creature else "graveyard")
            if not land and not creature:
                self.life[player]+=6
            self.state()

    def gnat(self):
        paid=self.mode=="pay_flying"
        decline=self.mode=="decline"
        self.decks()
        refs=self.lands((FOREST,)*int(paid or decline))
        self.add("ground",BEAR,self.foe,"battlefield")
        self.common_start()
        self.emit("advance_turn")
        self.emit("advance_turn")
        self.emit("turn",player=self.owner)
        self.emit("begin_attackers")
        self.emit("attack",ref="source",value=1)
        self.declaration_end()
        self.emit("begin_blockers")
        self.emit("block",ref="ground",other="source",value=0)
        self.emit("advance_combat")
        self.emit("combat_damage")
        self.resolve()
        self.emit("end_combat")
        self.life[self.foe]-=1
        self.own_upkeep_ready()
        self.observe("source","tapped",1)
        if paid:
            if self.owner==0:
                self.emit("choose_trigger_source",ref="source",player=0)
            self.mana_intents(refs)
        self.upkeep_done(self.owner)
        self.observe("source","tapped",int(not paid))
        for ref in refs:
            self.observe(ref,"tapped",int(paid))
        self.state()

    def moon(self):
        own_two=self.mode=="two_own"
        opposing=self.mode=="two_opposing"
        self.decks()
        self.add("host",BEAR,self.owner,"battlefield")
        self.add("blocker",GIANT,self.foe,"battlefield")
        for index in range(2 if opposing else int(own_two)):
            self.add(f"extra_{index}",BOOK,self.foe if opposing else self.owner,"hand")
        self.common_start(target="host")
        self.observe("host","power",5)
        self.observe("host","toughness",4)
        if own_two:
            self.paid_card("extra_0",self.owner,destination="battlefield")
        if not own_two:
            self.check_other_upkeep()
        if opposing:
            self.emit("turn",player=self.foe)
            for index in range(2):
                self.paid_card(f"extra_{index}",self.foe,destination="battlefield")
        if own_two:
            self.prepare_upkeep(self.foe)
            self.upkeep_done(self.foe)
            self.move("source","graveyard")
            self.observe("host","power",2)
            self.state()
            return
        self.prepare_upkeep(self.owner)
        self.upkeep_done(self.owner)
        if opposing:
            self.move("source","graveyard")
            self.observe("host","power",2)
            self.state()
            return
        self.emit("turn",player=self.owner)
        self.emit("begin_attackers")
        self.emit("attack",ref="host",value=1)
        self.declaration_end()
        self.emit("begin_blockers")
        self.emit("block",ref="blocker",other="host",value=1)
        self.emit("advance_combat")
        self.emit("combat_damage")
        self.resolve()
        self.emit("end_combat")
        self.move("blocker","graveyard")
        self.life[self.foe]-=2
        self.observe("host","damage",3)
        self.state()

    def siphoner(self):
        short=self.mode=="short_energy"
        decline=self.mode=="decline"
        paired=self.mode=="two_blockers_draw"
        self.decks()
        if not short:
            self.add("first",ORNI,self.foe,"battlefield")
            if paired:
                self.add("second",ORNI,self.foe,"battlefield")
        self.common_start()
        self.emit("assert_energy",player=self.owner,value=1)
        if not short:
            self.emit("advance_turn")
            self.emit("advance_turn")
            self.emit("turn",player=self.owner)
            self.emit("begin_attackers")
            self.emit("attack",ref="source",value=1)
            self.declaration_end()
            self.emit("assert_energy",player=self.owner,value=2)
            self.emit("begin_blockers")
            if paired:
                self.emit("block",ref="first",other="source",value=1)
                self.emit("block",ref="second",other="source",value=1)
            else:
                self.emit("block",ref="first",other="source",value=0)
            self.emit("advance_combat")
            if paired and self.owner==0:
                self.emit("choose_target",ref="first",player=0)
                self.emit("choose_target",ref="second",player=0)
            self.emit("combat_damage")
            self.resolve()
            self.emit("end_combat")
            if paired:
                self.observe("first","damage",1)
                self.observe("second","damage",1)
            else:
                self.life[self.foe]-=2
        self.own_upkeep_ready()
        if not short and not decline and self.owner==0:
            self.emit("choose_trigger_source",ref="source",player=0)
        self.upkeep_done(self.owner)
        took=not short and not decline
        self.emit("assert_energy",player=self.owner,value=0 if took else 1 if short else 2)
        if took:
            self.draw(self.owner,1)
            self.life[self.owner]-=1
        self.state()

    def kow(self):
        explode=self.mode=="roll_one"
        self.decks()
        self.add("own_small",BEAR,self.owner,"battlefield")
        self.add("foe_small",BEAR,self.foe,"battlefield")
        self.add("survivor",SPIDER,self.foe,"battlefield")
        self.common_start()
        self.check_other_upkeep()
        if self.mode=="opposing_upkeep":
            self.inspect_source()
            self.observe("survivor","damage",0)
            self.state()
            return
        self.prepare_upkeep(self.owner)
        self.upkeep_done(self.owner)
        if explode:
            for ref in ("source","own_small","foe_small"):
                self.move(ref,"graveyard")
            self.life=[17,17]
            self.observe("survivor","damage",3)
        else:
            self.inspect_source()
            self.observe("survivor","damage",0)
        self.state()

    def run(self):
        scenarios={
            MUDSLIDE:self.mudslide,MIRROR:self.mirror,PURGATORY:self.purgatory,PYRE:self.pyre,
            SELECTION:self.selection,ROHGAHH:self.rohgahh,HAVEN:self.haven,CURSE:self.curse,
            VAPOR:self.vapor,WARP:self.warp,EVOCATION:self.evocation,GNAT:self.gnat,
            MOON:self.moon,SIPHONER:self.siphoner,KOW:self.kow,
        }
        scenarios[self.csvid]()



def xorshift(state):
    state ^= (state << 13) & 0xffffffff
    state ^= state >> 17
    return state ^ ((state << 5) & 0xffffffff)


def case_seed(csvid, mode):
    if csvid != KOW or mode == "opposing_upkeep":
        return SEED
    return 2 if mode == "roll_one" else 48

def expand(name, csvid, declaration, shape, selected, rows, oracle):
    validate_variants(shape, selected)
    validate_witnesses(oracle, rows)
    if profiles()["sources"][name]["registry"]["csvid"] != csvid:
        raise ValueError("exact registered upkeep choices and recursion primary CSVID required")
    output = []
    for variant in selected:
        mode, seat = variant.rsplit("_", 1)
        board = Board(csvid, name, mode, int(seat), rows, oracle)
        board.run()
        output.append(dict(
            name=f"{PREFIX}_{csvid}_{variant}", card=name, fixture="empty_main", seed=case_seed(csvid, mode),
            setup=board.setup, steps=board.steps,
            _recipe=dict(family=FAMILY, version=2, variant=variant, params=declaration["params"],
                         oracle_text=declaration["oracle_text"], untested_components=GAPS.get(csvid, [])),
        ))
    return output
