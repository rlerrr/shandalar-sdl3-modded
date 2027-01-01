"""Paid creature casts followed by damage, toughness loss, or a pump response."""
import re

FAMILY = "creature_toughness_thresholds"
SUPPORT = {
    "Swamps": ("Swamp", 239, "Basic Land — Swamp"),
    "Islands": ("Island", 126, "Basic Land — Island"),
    "Forests": ("Forest", 91, "Basic Land — Forest"),
    "artifacts": ("Ornithopter", 514, "Artifact Creature — Thopter"),
    "other artifacts": ("Ornithopter", 514, "Artifact Creature — Thopter"),
    "other creatures": ("Grizzly Bears", 106, "Creature — Bear"),
    "enchantments": ("Fervor", 1604, "Enchantment"),
}
SPELLS = {
    "Boomerang": (585, "{U}{U}", "Return target permanent to its owner's hand."),
    "Lightning Bolt": (145, "{R}", "Lightning Bolt deals 3 damage to any target."),
    "Last Gasp": (1444, "{1}{B}", "Target creature gets -3/-3 until end of turn."),
    "Giant Growth": (97, "{G}", "Target creature gets +3/+3 until end of turn."),
}


def variants(shape):
    modes = ["bolt", "gasp", "rescue", "interrupt"]
    if "requires" in shape:
        modes.append("withdraw")
    return [f"{mode}_{seat}" for mode in modes for seat in (0, 1)]


def parameters(record):
    if (record["layout"] != "normal" or "Creature" not in record["type_line"]
            or not re.fullmatch(r"(\{(?:\d+|[WUBRG])\})+", record["mana_cost"])
            or not record["power"].isdigit() or not record["toughness"].isdigit()
            or int(record["toughness"]) < 1):
        raise ValueError("Expected a fixed-cost creature with printed stats")
    shape = {k: record[k] for k in ("oracle_id", "mana_cost", "type_line", "power", "toughness")}
    text = record["oracle_text"]
    needed = re.search(r"When you control no (.+?), sacrifice this creature\.", text)
    if needed:
        shape["requires"] = needed[1]
    bonus = re.search(r"During your turn, this creature gets \+(\d+)/\+(\d+)", text)
    if bonus:
        shape["turn_bonus"] = [int(bonus[1]), int(bonus[2])]
    return shape


def spec(declaration, record):
    shape = parameters(record)
    if (declaration.get("family") != FAMILY or declaration.get("version") != 2
            or declaration.get("oracle_text") != record["oracle_text"]
            or declaration.get("params") != shape or declaration.get("variants") != variants(shape)):
        raise ValueError("Review creature stats, payment and damage interactions")
    return dict(shape, family=FAMILY)


def validate_witnesses(oracle, rows):
    for name, number, kind in SUPPORT.values():
        if (rows[name]["csvid"], oracle[name]["type_line"]) != (number, kind):
            raise ValueError(f"Changed supporting permanent: {name}")
    for name, (number, cost, text) in SPELLS.items():
        if (rows[name]["csvid"], oracle[name]["mana_cost"], oracle[name]["oracle_text"]) != (number, cost, text):
            raise ValueError(f"Changed spell: {name}")


def expand(name, csvid, declaration, shape, selected, rows, oracle):
    return [scenario(name, csvid, declaration, shape, variant) for variant in selected]


def scenario(name, csvid, declaration, shape, variant):
    mode, seat = variant.split("_")
    owner = int(seat)
    foe = 1 - owner
    interrupt = mode == "interrupt"
    pump = mode in ("rescue", "interrupt")
    spell = "Last Gasp" if mode == "gasp" else "Lightning Bolt"
    power, toughness = int(shape["power"]), int(shape["toughness"])
    if mode == "withdraw":
        spell = "Boomerang"
    if "turn_bonus" in shape:
        power += shape["turn_bonus"][0]
        toughness += shape["turn_bonus"][1]
    setup = [dict(name=name, ref="source", player=owner, zone="hand"),
             dict(name=spell, ref="removal", player=foe, zone="hand")]
    if "requires" in shape:
        support, support_id, _ = SUPPORT[shape["requires"]]
        setup.append(dict(name=support, ref="support", player=owner, zone="battlefield"))
    if pump:
        setup.append(dict(name="Giant Growth", ref="pump", player=owner, zone="hand"))
    if name == "Kithkin Mourncaller":
        setup.append(dict(name="Forest", ref="draw", player=owner, zone="library"))
    steps = []

    def emit(op, **args):
        steps.append(dict(op=op, **args))

    def fund(player, cost):
        mana = [sum(map(int, re.findall(r"\d+", cost)))] + [cost.count(c) for c in "BUGRW"]
        for color, amount in enumerate(mana):
            emit("set_mana", player=player, color=color, value=amount)

    def check(prop, value):
        emit("assert_card", ref="source", property=prop, value=value)

    emit("turn", player=owner)
    fund(owner, shape["mana_cost"])
    if name == "Quirion Explorer":
        # Stop on a rejected cast before attempting to target an absent creature.
        emit("require_can_cast", ref="source", value=1)
    emit("cast", ref="source", value=1)
    emit("assert_stack", value=1)
    emit("assert_mana_total", player=owner, value=0)
    emit("resolve")
    emit("assert_stack", value=0)
    check("in_play", 1)
    check("power", power)
    check("toughness", toughness)
    check("damage", 0)
    fund(foe, SPELLS[spell][1])
    if pump:
        fund(owner, SPELLS["Giant Growth"][1])
    first, second = (("pump", owner), ("removal", foe)) if interrupt else (("removal", foe), ("pump", owner))
    emit("choose_target", ref="support" if mode == "withdraw" else "source", player=first[1])
    emit("cast", ref=first[0], value=1)
    emit("assert_stack", value=1)
    emit("assert_mana_total", player=first[1], value=0)
    shirei = name == "Shirei, Shizo's Caretaker" and mode == "gasp"
    # Only seat 1 prompts. Accept, then check that Shirei cannot return itself.
    if shirei and owner == 1:
        emit("choose_dialog", player=owner, value=0)
    if pump:
        emit("announce_spell", ref=first[0])
        emit("choose_target", ref="source", player=second[1])
        emit("cast_response", ref=second[0], value=1)
        emit("assert_stack", value=2)
        emit("assert_mana_total", player=second[1], value=0)
    # Seat 0 is incorrectly offered a draw for a nonattacking creature.
    # Accept it to expose the zone changes. Remove this choice when fixed.
    probe_draw = name == "Kithkin Mourncaller" and owner == 0 and mode != "rescue"
    if probe_draw:
        emit("choose_number", player=owner, value=1)
    emit("resolve_response" if pump else "resolve")
    emit("assert_stack", value=0)
    emit("assert_choices_consumed")
    delta = 3 if pump else -3 if mode == "gasp" else 0
    damage = 3 if spell == "Lightning Bolt" else 0
    # If Bolt resolves first, check lethal damage before Growth can resolve.
    alive = toughness > damage if interrupt else toughness + delta > damage
    if mode == "withdraw":
        emit("assert_zone_contains", player=owner, zone="hand", value=support_id)
        alive = False
    check("in_play", int(alive))
    if alive:
        check("power", power + delta)
        check("toughness", toughness + delta)
        check("damage", damage)
    else:
        emit("assert_zone_contains", player=owner, zone="graveyard", value=csvid)
    if pump:
        emit("assert_zone_contains", player=owner, zone="graveyard", value=SPELLS["Giant Growth"][0])
    emit("assert_zone", player=owner, zone="graveyard", value=int(pump) + int(not alive))
    emit("assert_zone_contains", player=foe, zone="graveyard", value=SPELLS[spell][0])
    for player in (owner, foe):
        emit("assert_life", player=player, value=20)
        emit("assert_zone", player=player, zone="hand", value=int(mode == "withdraw" and player == owner))
    if name == "Kithkin Mourncaller":
        emit("assert_zone", player=owner, zone="library", value=1)
    if shirei:
        emit("advance_turn")
        emit("assert_zone_contains", player=owner, zone="graveyard", value=csvid)
    clause = "Sacrifice after losing the required permanent" if mode == "withdraw" else "Paid cast, stats and lethal thresholds"
    recipe = dict(declaration, variant=variant, covered_clauses=[clause],
                  gaps=["Other abilities and end-of-turn cleanup are not exercised."])
    del recipe["variants"]
    return dict(name=f"CreatureToughnessThresholds_{csvid}_{variant}", card=name, fixture="empty_main",
                setup=setup, steps=steps, _recipe=recipe)
