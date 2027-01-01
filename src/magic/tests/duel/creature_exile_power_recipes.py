"""Compare power at exile with Giant Growth above and below the removal spell."""
import re

FAMILY = "creature_exile_power"
SPELLS = {
    "Unsummon": (260, "{U}", "Return target creature to its owner's hand."),
    "Swords to Plowshares": (240, "{W}", "Exile target creature. Its controller gains life equal to its power."),
    "Giant Growth": (97, "{G}", "Target creature gets +3/+3 until end of turn."),
}


def variants(shape):
    return [f"{mode}_{seat}" for mode in ("bounce", "exile", "boost", "interrupt") for seat in (0, 1)]


def parameters(record):
    if (record["layout"] != "normal" or "Creature" not in record["type_line"]
            or not re.fullmatch(r"(\{(?:\d+|[WUBRG])\})+", record["mana_cost"])
            or not record["power"].isdigit() or not record["toughness"].isdigit()
            or int(record["toughness"]) < 1):
        raise ValueError("Expected a fixed-cost creature with printed stats")
    return {k: record[k] for k in ("oracle_id", "mana_cost", "type_line", "power", "toughness")}


def spec(declaration, record):
    shape = parameters(record)
    if (declaration.get("family") != FAMILY or declaration.get("version") != 2
            or declaration.get("oracle_text") != record["oracle_text"]
            or declaration.get("params") != shape or declaration.get("variants") != variants(shape)):
        raise ValueError("Review creature stats, payment and exile interactions")
    return dict(shape, family=FAMILY)


def validate_witnesses(oracle, rows):
    if oracle["Air Elemental"]["toughness"] != "4" or oracle["Air Elemental"]["oracle_text"] != "Flying":
        raise ValueError("Changed damage witness")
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
    pump = mode in ("boost", "interrupt")
    spell = "Unsummon" if mode == "bounce" else "Swords to Plowshares"
    power, toughness = int(shape["power"]), int(shape["toughness"])
    setup = [dict(name=name, ref="source", player=owner, zone="hand"),
             dict(name=spell, ref="removal", player=foe, zone="hand")]
    if pump:
        setup.append(dict(name="Giant Growth", ref="pump", player=owner, zone="hand"))
    firesong = name == "Firesong and Sunspeaker" and mode != "bounce"
    if firesong:
        setup.append(dict(name="Air Elemental", ref="witness", player=foe, zone="battlefield"))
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
    emit("choose_target", ref="source", player=first[1])
    emit("cast", ref=first[0], value=1)
    emit("assert_stack", value=1)
    emit("assert_mana_total", player=first[1], value=0)
    if pump:
        emit("announce_spell", ref=first[0])
        emit("choose_target", ref="source", player=second[1])
        emit("cast_response", ref=second[0], value=1)
        emit("assert_stack", value=2)
        emit("assert_mana_total", player=second[1], value=0)
    if firesong:
        # Exile precedes life gain. Fire only an erroneously offered trigger at the witness.
        emit("choose_optional_target", player=owner, ref="witness")
    emit("resolve_response" if pump else "resolve")
    if firesong:
        emit("assert_card", ref="witness", property="in_play", value=1)
        emit("assert_card", ref="witness", property="damage", value=0)
    emit("assert_stack", value=0)
    emit("assert_choices_consumed")
    # Growth changes last known power only if it resolves before exile.
    bounce = mode == "bounce"
    gain = 0 if bounce else power + (3 if mode == "boost" else 0)
    emit("assert_life", player=owner, value=20 + gain)
    emit("assert_life", player=foe, value=20)
    emit("assert_zone_contains", player=owner, zone="hand" if bounce else "exile", value=csvid)
    emit("assert_zone", player=owner, zone="hand", value=int(bounce))
    emit("assert_zone", player=owner, zone="exile", value=int(not bounce))
    emit("assert_zone", player=owner, zone="battlefield", value=0)
    emit("assert_zone", player=owner, zone="graveyard", value=int(pump))
    if pump:
        emit("assert_zone_contains", player=owner, zone="graveyard", value=SPELLS["Giant Growth"][0])
    emit("assert_zone_contains", player=foe, zone="graveyard", value=SPELLS[spell][0])
    recipe = dict(declaration, variant=variant, covered_clauses=[f"Paid cast, printed stats and {spell}"],
                  gaps=["Other abilities and combat are not exercised."])
    del recipe["variants"]
    return dict(name=f"CreatureExilePower_{csvid}_{variant}", card=name, fixture="empty_main",
                setup=setup, steps=steps, _recipe=recipe)
