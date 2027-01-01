"""Paid X creatures, starting counters and zero-toughness state checks."""
import re

FAMILY = "variable_creature_entry"


def variants(shape):
    prefix = "cancel" if shape["manual_payment"] else "x"
    return [f"{mode}{x}_{seat}" for x in (0, 1, 3, 4) for seat, mode in enumerate((prefix, "x"))]


def parameters(record):
    text = record["oracle_text"]
    if (record["layout"] != "normal" or "Creature" not in record["type_line"]
            or not re.fullmatch(r"\{X\}(\{[WUBRG]\})*", record["mana_cost"])):
        raise ValueError("Expected a single X and fixed colored pips")
    if "enters with X +1/+1 counters" in text:
        model = "pairs"
    elif "enters with X +1/+0 counters" in text:
        model = "power"
    elif "equal to the amount of mana spent to cast it" in text:
        model = "spent"
    elif "for each color of mana spent to cast it" in text:
        model = "colors"
    else:
        raise ValueError("Review starting counters")
    return dict(oracle_id=record["oracle_id"], mana_cost=record["mana_cost"], model=model,
                manual_payment=record["name"] in ("Endless One", "Shifting Wall"),
                power=int(record["power"]), toughness=int(record["toughness"]))


def spec(declaration, record):
    shape = parameters(record)
    if (declaration.get("family") != FAMILY or declaration.get("version") != 2
            or declaration.get("params") != shape or declaration.get("oracle_text") != record["oracle_text"]
            or declaration.get("variants") != variants(shape)):
        raise ValueError("Review X payment and entry effects")
    return dict(shape, family=FAMILY)


def validate_witnesses(oracle, rows):
    if oracle["Forest"]["type_line"] != "Basic Land — Forest":
        raise ValueError("Expected a land for the library")


def expand(name, csvid, declaration, shape, selected, rows, oracle):
    return [scenario(name, csvid, declaration, shape, variant) for variant in selected]


def scenario(name, csvid, declaration, shape, variant):
    amount, seat = variant.split("_")
    cancel = amount.startswith("cancel")
    x, owner = int(amount[6:] if cancel else amount[1:]), int(seat)
    setup = [dict(name=name, ref="source", player=owner, zone="hand")]
    # Genesis Hydra has no eligible nonland card. Krasis can draw without decking.
    if name in ("Genesis Hydra", "Hydroid Krasis"):
        for i in range(5):
            setup.append(dict(name="Forest", ref=f"land{i}", player=owner, zone="library"))
    steps = []

    def emit(op, **kwargs):
        steps.append(dict(op=op, **kwargs))

    mana = [x] + [shape["mana_cost"].count(c) for c in "BUGRW"]
    counters = x
    if shape["model"] == "spent":
        counters = sum(mana)
    elif shape["model"] == "colors":
        # Use at most two colors to distinguish colors spent from total mana.
        mana = [0, x // 2, x - x // 2, 0, 0, 0]
        counters = sum(v > 0 for v in mana)
    emit("turn", player=owner)
    for color, value in enumerate(mana):
        emit("set_mana", player=owner, color=color, value=value)
    # The seat 0 mana prompt supports incremental payment and cancellation.
    if cancel:
        for _ in range(x):
            emit("choose_mana", player=owner, color=0)
        emit("choose_cancel_mana", player=owner)
        emit("cast", ref="source", value=0)
        emit("assert_stack", value=0)
        emit("assert_mana", player=owner, color=0, value=x)
        emit("assert_zone_contains", player=owner, zone="hand", value=csvid)
        emit("assert_zone", player=owner, zone="battlefield", value=0)
        emit("assert_choices_consumed")
        recipe = dict(declaration, variant=variant, covered_clauses=["Cancel X payment and restore mana"],
                      gaps=["No resolution after cancellation."])
        del recipe["variants"]
        return dict(name=f"VariableCreatureEntry_{csvid}_{variant}", card=name, fixture="empty_main",
                    setup=setup, steps=steps, _recipe=recipe)
    if name != "Chamber Sentry" or owner == 0:
        emit("choose_x", player=owner, value=x)
    if name == "Genesis Hydra" and x:
        emit("choose_zone", player=owner, value=-1)
    emit("cast", ref="source", value=1)
    emit("assert_stack", value=1)
    emit("assert_mana_total", player=owner, value=0)
    emit("resolve")
    emit("refresh")
    emit("assert_stack", value=0)
    emit("assert_choices_consumed")
    toughness = shape["toughness"] + (0 if shape["model"] == "power" else counters)
    if toughness:
        emit("assert_card", ref="source", property="in_play", value=1)
        emit("assert_card", ref="source", property="power", value=shape["power"] + counters)
        emit("assert_card", ref="source", property="toughness", value=toughness)
        if shape["model"] != "power":
            emit("assert_counter", ref="source", counter_kind="plus1", value=counters)
    else:
        emit("assert_zone", player=owner, zone="battlefield", value=0)
        emit("assert_zone_contains", player=owner, zone="graveyard", value=csvid)
    draws = x // 2 if name == "Hydroid Krasis" else 0
    emit("assert_life", player=owner, value=20 + draws)
    emit("assert_zone", player=owner, zone="hand", value=draws)
    if name in ("Genesis Hydra", "Hydroid Krasis"):
        emit("assert_zone", player=owner, zone="library", value=5 - draws)
    recipe = dict(declaration, variant=variant, covered_clauses=["X payment and initial creature stats"],
                  gaps=["No alternative payments or subsequent activated abilities."])
    del recipe["variants"]
    return dict(name=f"VariableCreatureEntry_{csvid}_{variant}", card=name, fixture="empty_main",
                setup=setup, steps=steps, _recipe=recipe)
