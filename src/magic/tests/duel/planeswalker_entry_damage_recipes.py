"""Paid planeswalker entry, loyalty damage, and removal."""
import re

FAMILY = "planeswalker_entry_damage"
ANSWERS = {
    "shock": ("Shock", 1147, "{R}", "Shock deals 2 damage to any target.", 2),
    "bolt": ("Lightning Bolt", 145, "{R}", "Lightning Bolt deals 3 damage to any target.", 3),
    "bounce": ("Boomerang", 585, "{U}{U}", "Return target permanent to its owner's hand.", 0),
    "destroy": ("Hero's Downfall", 13458, "{1}{B}{B}", "Destroy target creature or planeswalker.", 0),
}


def variants(shape):
    return [f"{mode}_{seat}" for mode in ANSWERS for seat in (0, 1)]


def parameters(record):
    if (record["layout"] != "normal" or not record["type_line"].startswith("Legendary Planeswalker")
            or not re.fullmatch(r"(\{(?:\d+|[WUBRG])\})+", record["mana_cost"])
            or not record["loyalty"].isdigit()):
        raise ValueError("Expected a fixed-cost planeswalker with fixed starting loyalty")
    return {key: record[key] for key in ("oracle_id", "type_line", "mana_cost", "loyalty")}


def spec(declaration, record):
    shape = parameters(record)
    if (declaration.get("family") != FAMILY or declaration.get("version") != 2
            or declaration.get("oracle_text") != record["oracle_text"]
            or declaration.get("params") != shape or declaration.get("variants") != variants(shape)):
        raise ValueError("Review cast cost, loyalty and removal outcomes")
    return dict(shape, family=FAMILY)


def validate_witnesses(oracle, rows):
    for name, number, cost, text, _ in ANSWERS.values():
        if (rows[name]["csvid"], oracle[name]["mana_cost"], oracle[name]["oracle_text"]) != (number, cost, text):
            raise ValueError(f"Changed removal spell: {name}")


def expand(name, csvid, declaration, shape, selected, rows, oracle):
    return [scenario(name, csvid, declaration, shape, variant) for variant in selected]


def scenario(name, csvid, declaration, shape, variant):
    mode, seat = variant.split("_")
    owner = int(seat)
    foe = 1 - owner
    answer, number, cost, _, damage = ANSWERS[mode]
    loyalty = int(shape["loyalty"])
    setup = [dict(name=name, ref="source", player=owner, zone="hand"),
             dict(name=answer, ref="answer", player=foe, zone="hand")]
    steps = []

    def emit(op, **args):
        steps.append(dict(op=op, **args))

    def fund(player, payment):
        mana = [sum(map(int, re.findall(r"\d+", payment)))] + [payment.count(c) for c in "BUGRW"]
        for color, amount in enumerate(mana):
            emit("set_mana", player=player, color=color, value=amount)

    emit("turn", player=owner)
    fund(owner, shape["mana_cost"])
    fund(foe, cost)
    emit("require_can_cast", ref="source", value=1)
    emit("cast", ref="source", value=1)
    emit("assert_stack", value=1)
    emit("assert_mana_total", player=owner, value=0)
    emit("resolve")
    emit("assert_stack", value=0)
    emit("assert_card", ref="source", property="in_play", value=1)
    emit("assert_counter", ref="source", counter_kind="loyalty", value=loyalty)
    emit("choose_target", ref="source", player=foe)
    emit("cast", ref="answer", value=1)
    emit("assert_stack", value=1)
    emit("assert_mana_total", player=foe, value=0)
    emit("resolve")
    emit("assert_stack", value=0)
    emit("assert_choices_consumed")
    emit("refresh")
    survives = 0 < damage < loyalty
    if survives:
        emit("assert_counter", ref="source", counter_kind="loyalty", value=loyalty - damage)
    else:
        emit("assert_zone_contains", player=owner, zone="hand" if mode == "bounce" else "graveyard", value=csvid)
    emit("assert_zone", player=owner, zone="battlefield", value=int(survives))
    emit("assert_zone", player=owner, zone="hand", value=int(mode == "bounce"))
    emit("assert_zone", player=owner, zone="graveyard", value=int(not survives and mode != "bounce"))
    emit("assert_zone_contains", player=foe, zone="graveyard", value=number)
    for player in (owner, foe):
        emit("assert_life", player=player, value=20)
    recipe = dict(declaration, variant=variant, covered_clauses=[f"Starting loyalty and {answer}"],
                  gaps=["Loyalty abilities are not activated."])
    del recipe["variants"]
    return dict(name=f"PlaneswalkerEntryDamage_{csvid}_{variant}", card=name, fixture="empty_main",
                setup=setup, steps=steps, _recipe=recipe)
