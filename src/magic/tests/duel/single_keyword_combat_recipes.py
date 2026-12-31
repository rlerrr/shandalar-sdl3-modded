"""Paid casts and combat declarations for creatures with one Oracle keyword."""
import re

FAMILY = "single_keyword_combat"
LANDS = ("Plains", "Island", "Swamp", "Mountain", "Forest")
WALKS = {land + "walk": land for land in LANDS}
KEYWORDS = set(WALKS) | {"Reach", "Defender", "First strike", "Double strike", "Trample"}


def variants(shape):
    keyword = shape["keyword"]
    if keyword in WALKS:
        modes = ("matching_land", "different_land")
    elif keyword in ("Reach", "Defender"):
        modes = ("attack", "defend")
    else:
        modes = ("blocked", "unblocked")
    return [f"{mode}_{seat}" for mode in modes for seat in (0, 1)]


def spec(declaration, record):
    text = record.get("oracle_text", "")
    keyword = text.split(" (")[0]
    if (declaration.get("family") != FAMILY or declaration.get("version") != 2
            or record.get("layout") != "normal" or not record["type_line"].startswith(("Creature ", "Artifact Creature "))
            or keyword not in KEYWORDS or not re.fullmatch(re.escape(keyword) + r"( \([^()]+\))?", text)
            or not re.fullmatch(r"(\{(?:[0-9]+|[WUBRG])\})+", record["mana_cost"])):
        raise ValueError("Expected a normal creature with a single combat keyword")
    shape = {key: record[key] for key in ("mana_cost", "power", "toughness", "oracle_id")}
    shape["keyword"] = keyword
    if (declaration.get("params") != shape or declaration.get("oracle_text") != text
            or declaration.get("variants") != variants(shape)):
        raise ValueError("Combat declaration differs from pinned Oracle or omits a matchup")
    return dict(shape, family=FAMILY)


def validate_witnesses(oracle, rows):
    for name, stats in {"Savannah Lions": ("2", "1", ""), "Grizzly Bears": ("2", "2", ""),
                        "Wind Drake": ("2", "2", "Flying")}.items():
        if name not in rows or tuple(oracle[name][k] for k in ("power", "toughness", "oracle_text")) != stats:
            raise ValueError(f"Changed combat witness: {name}")
    growth = oracle["Giant Growth"]
    if growth["mana_cost"] != "{G}" or growth["oracle_text"] != "Target creature gets +3/+3 until end of turn.":
        raise ValueError("Changed Giant Growth witness")
    for land in LANDS:
        if land not in rows or oracle[land]["type_line"] != f"Basic Land — {land}":
            raise ValueError(f"Changed basic land: {land}")


def expand(name, csvid, declaration, shape, selected, rows, oracle):
    return [combat_case(name, csvid, declaration, shape, variant) for variant in selected]


def combat_case(name, csvid, declaration, shape, variant):
    mode, seat = variant.rsplit("_", 1)
    owner = int(seat)
    foe = 1 - owner
    keyword = shape["keyword"]
    power, toughness = int(shape["power"]), int(shape["toughness"])
    defending = mode == "defend"
    setup, steps = [], []

    def add(ref, card, player, zone="battlefield"):
        setup.append(dict(ref=ref, name=card, player=player, zone=zone))

    def emit(op, **fields):
        steps.append(dict(op=op, **fields))

    def check(ref, prop, value):
        emit("assert_card", ref=ref, property=prop, value=value)

    def cast(ref, cost):
        mana = [sum(map(int, re.findall(r"\d+", cost)))] + [cost.count(c) for c in "BUGRW"]
        for color, amount in enumerate(mana):
            emit("set_mana", player=owner, color=color, value=amount)
        if ref == "growth":
            emit("choose_target", ref="source", player=owner)
        emit("cast", ref=ref, value=1)
        emit("assert_stack", value=1)
        emit("assert_mana_total", player=owner, value=0)
        emit("resolve")
        emit("assert_stack", value=0)

    add("source", name, owner, "hand")
    emit("turn", player=owner)
    cast("source", shape["mana_cost"])
    check("source", "in_play", 1)
    check("source", "power", power)
    check("source", "toughness", toughness)
    emit("advance_turn")
    if not defending:
        emit("advance_turn")
        check("source", "sick", 0)
    if keyword in WALKS:
        land = WALKS[keyword]
        if mode == "different_land":
            land = "Island" if land == "Forest" else "Forest"
        add("terrain", land, foe)
    if defending:
        add("attacker", "Wind Drake" if keyword == "Reach" else "Grizzly Bears", foe)
        if keyword == "Reach":
            add("ground", "Grizzly Bears", owner)
    if mode == "blocked":
        add("blocker", "Savannah Lions", foe)
        # A 1/1 needs excess power to demonstrate trample against a 2/1.
        if keyword == "Trample" and power == 1:
            add("growth", "Giant Growth", owner, "hand")
            cast("growth", "{G}")
            power += 3
            check("source", "power", power)
    elif keyword in WALKS:
        add("blocker", "Grizzly Bears", foe)

    attacker = "attacker" if defending else "source"
    allowed = int(defending or keyword != "Defender")
    emit("begin_attackers")
    emit("attack", ref=attacker, value=allowed)
    check(attacker, "attacking", allowed)
    if allowed:
        emit("finish_attackers")
        emit("begin_blockers")
        if defending:
            if keyword == "Reach":
                emit("block", ref="ground", other=attacker, value=0)
            emit("block", ref="source", other=attacker, value=1)
        elif keyword in WALKS or mode == "blocked":
            emit("block", ref="blocker", other=attacker, value=int(mode != "matching_land"))
        emit("advance_combat")
        blocked = defending or mode in ("blocked", "different_land")
        check(attacker, "blocked", int(blocked))
        emit("combat_damage")
        damage = 0
        if not blocked:
            damage = power * (2 if keyword == "Double strike" else 1)
        elif mode == "blocked":
            check("blocker", "in_play", 0)
            if keyword == "Trample":
                damage = power - 1
            else:
                check("source", "in_play", 1)
                check("source", "damage", 0)
        emit("assert_life", player=owner, value=20)
        emit("assert_life", player=foe, value=20 - damage)
    emit("assert_choices_consumed")
    recipe = dict(declaration, variant=variant, covered_clauses=[declaration["oracle_text"]],
                  gaps=["Single combat with at most one assigned blocker."])
    del recipe["variants"]
    return dict(name=f"SingleKeywordCombat_{csvid}_{variant}", card=name, fixture="empty_main",
                setup=setup, steps=steps, _recipe=recipe)
