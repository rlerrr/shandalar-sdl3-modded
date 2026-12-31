"""Oracle-pinned block legality, targeting and combat damage for keyword creatures."""
import re

FAMILY = "evasion_and_damage"
FLYERS = {
    "white": ("Suntail Hawk", "{W}"),
    "blue": ("Flying Men", "{U}"),
    "black": ("Bog Imp", "{1}{B}"),
    "red": ("Dragon Hatchling", "{1}{R}"),
    "green": ("Scryb Sprites", "{G}"),
}
KEYWORDS = {"flying", "shroud", "infect", "first strike", "double strike", "trample"}
KEYWORDS.update("protection from " + color for color in FLYERS)


def variants(shape):
    words = shape["keywords"]
    modes = ["open", "flyer"]
    if "flying" in words:
        modes.extend(["ground", "reach"])
    if "infect" in words and "flying" not in words:
        modes.append("reach")
    if any(word.startswith("protection") for word in words):
        modes.append("protected_color")
    return [f"{mode}_{seat}" for mode in modes for seat in (0, 1)]


def spec(declaration, record):
    text = record.get("oracle_text", "")
    words = re.sub(r" \([^()]*\)", "", text).lower().replace(", ", "\n").splitlines()
    if (record.get("layout") != "normal" or "Creature" not in record["type_line"]
            or not words or not set(words) <= KEYWORDS
            or ("flying" not in words and len(words) != 1)
            or not re.fullmatch(r"(\{(?:\d+|[WUBRG])\})+", record["mana_cost"])
            or not record["power"].isdigit() or not record["toughness"].isdigit()
            or int(record["toughness"]) < 1):
        raise ValueError("Expected a normal creature with supported combat keywords")
    shape = {k: record[k] for k in ("oracle_id", "mana_cost", "power", "toughness")}
    shape["keywords"] = words
    if (declaration.get("family") != FAMILY or declaration.get("version") != 2
            or declaration.get("oracle_text") != text or declaration.get("params") != shape
            or declaration.get("variants") != variants(shape)):
        raise ValueError("Review changed Oracle text, stats, payment or combat matchups")
    return dict(shape, family=FAMILY)


def validate_witnesses(oracle, rows):
    expected = {
        "Grizzly Bears": ("{1}{G}", "2", "2", ""),
        "Giant Spider": ("{3}{G}", "2", "4", "Reach (This creature can block creatures with flying.)"),
    }
    for color, (name, cost) in FLYERS.items():
        if color == "black":
            expected[name] = (cost, "1", "1", "Flying (This creature can't be blocked except by creatures with flying or reach.)")
        elif color == "red":
            expected[name] = (cost, "0", "1", "Flying\n{R}: This creature gets +1/+0 until end of turn.")
        else:
            expected[name] = (cost, "1", "1", "Flying")
    for name, values in expected.items():
        if name not in rows or tuple(oracle[name][k] for k in ("mana_cost", "power", "toughness", "oracle_text")) != values:
            raise ValueError(f"Review blocker: {name}")


def expand(name, csvid, declaration, shape, selected, rows, oracle):
    return [combat_case(name, csvid, declaration, shape, variant, oracle) for variant in selected]


def combat_case(name, csvid, declaration, shape, variant, oracle):
    mode, seat = variant.rsplit("_", 1)
    owner = int(seat)
    foe = 1 - owner
    words = shape["keywords"]
    power = int(shape["power"])
    protected = next((w.split()[-1] for w in words if w.startswith("protection")), None)
    neutral = "blue" if protected == "white" else "white"
    blocker = {"reach": "Giant Spider", "ground": "Grizzly Bears"}.get(mode, FLYERS[neutral][0])
    if mode == "protected_color":
        blocker = FLYERS[protected][0]
    # Both ground and reach witnesses are green, just like Scryb Sprites.
    blocker_color = "green" if mode in ("reach", "ground") else (
        protected if mode == "protected_color" else neutral)
    has_protection = protected == blocker_color
    setup = [dict(name=name, ref="source", player=owner, zone="hand"),
             dict(name=blocker, ref="blocker", player=foe, zone="battlefield")]
    steps = []

    def emit(op, **args):
        steps.append(dict(op=op, **args))

    def check(ref, prop, value):
        emit("assert_card", ref=ref, property=prop, value=value)

    emit("turn", player=owner)
    cost = shape["mana_cost"]
    mana = [sum(map(int, re.findall(r"\d+", cost)))] + [cost.count(c) for c in "BUGRW"]
    for color, amount in enumerate(mana):
        emit("set_mana", player=owner, color=color, value=amount)
    emit("cast", ref="source", value=1)
    emit("assert_stack", value=1)
    emit("assert_mana_total", player=owner, value=0)
    emit("resolve")
    emit("assert_stack", value=0)
    check("source", "in_play", 1)
    check("source", "power", power)
    check("source", "toughness", int(shape["toughness"]))
    if "shroud" in words or protected:
        # Probe the creature-targeting rules from both controllers with the same color.
        setup.append(dict(name=blocker, ref="friendly", player=owner, zone="battlefield"))
        for ref in ("friendly", "blocker"):
            emit("can_target_creature", ref=ref, other="source",
                 value=int("shroud" not in words and not has_protection))
            emit("can_target_creature", ref=ref, other="friendly", value=1)

    emit("advance_turn")
    emit("advance_turn")
    emit("begin_attackers")
    emit("attack", ref="source", value=1)
    emit("finish_attackers")
    emit("begin_blockers")
    blocked = mode in ("flyer", "reach") and not has_protection
    if mode != "open":
        emit("block", ref="blocker", other="source", value=int(blocked))
    emit("advance_combat")
    check("source", "blocked", int(blocked))
    emit("combat_damage")

    damage = power * (2 if "double strike" in words else 1)
    if blocked:
        lethal = int(oracle[blocker]["toughness"])
        survives = damage < lethal
        damage = max(0, damage - lethal) if "trample" in words else 0
        check("blocker", "in_play", int(survives))
        if "infect" in words and survives:
            check("blocker", "minus1_counters", power)
            check("blocker", "damage", 0)
        if mode == "flyer" and ("first strike" in words or "double strike" in words):
            check("source", "in_play", 1)
            check("source", "damage", 0)
    emit("assert_life", player=foe, value=20 if "infect" in words else 20 - damage)
    emit("assert_poison", player=foe, value=damage if "infect" in words else 0)
    emit("assert_life", player=owner, value=20)
    emit("assert_choices_consumed")
    recipe = dict(declaration, variant=variant, covered_clauses=declaration["oracle_text"].splitlines(),
                  gaps=["Single attacker and at most one blocker. Target checks use creature targeting probes."])
    del recipe["variants"]
    return dict(name=f"EvasionAndDamage_{csvid}_{variant}", card=name, fixture="empty_main",
                setup=setup, steps=steps, _recipe=recipe)
