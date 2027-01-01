"""Blocking and flying-dependent modifiers on creatures with additional Oracle text."""
import re

FAMILY = "flying_interactions"
ENTRY_COSTS = {"Derevi, Empyrial Tactician": "{G}{W}{U}", "Dragonlord Silumgar": "{4}{U}{B}"}
MATCHUPS = ("block", "shift")
WITNESSES = {
    "Hill Giant": ("{3}{R}", "3", "3", ""),
    "Grizzly Bears": ("{1}{G}", "2", "2", ""),
    "Wind Drake": ("{2}{U}", "2", "2", "Flying"),
    "Phantom Warrior": ("{1}{U}{U}", "2", "2", "This creature can't be blocked."),
    "Gravitational Shift": ("{3}{U}{U}", None, None,
                            "Creatures with flying get +2/+0.\nCreatures without flying get -2/-0."),
    "Naturalize": ("{1}{G}", None, None, "Destroy target artifact or enchantment."),
}


def variants(shape):
    return [f"{matchup}_{owner}" for matchup in MATCHUPS for owner in (0, 1)]


def spec(declaration, record):
    text = record.get("oracle_text", "")
    first_line = re.sub(r" \([^()]*\)", "", text.partition("\n")[0])
    if (record.get("layout") != "normal" or "Creature" not in record["type_line"]
            or "flying" not in first_line.lower().split(", ")
            or not record["power"].isdigit() or not record["toughness"].isdigit()):
        raise ValueError("Expected printed flying and numeric creature stats")
    shape = {k: record[k] for k in ("oracle_id", "type_line", "power", "toughness")}
    if record["name"] in ENTRY_COSTS and record["mana_cost"] != ENTRY_COSTS[record["name"]]:
        raise ValueError("Review the entry spell payment")
    if (declaration.get("version") != 2 or declaration.get("family") != FAMILY
            or declaration.get("oracle_text") != text or declaration.get("params") != shape
            or declaration.get("variants") != variants(shape)):
        raise ValueError("Review the full Oracle record and both flying matchups")
    return dict(shape, family=FAMILY)


def validate_witnesses(oracle, rows):
    for name, expected in WITNESSES.items():
        if name not in rows or tuple(oracle[name].get(k) for k in ("mana_cost", "power", "toughness", "oracle_text")) != expected:
            raise ValueError(f"Review flying witness: {name}")


def expand(name, csvid, declaration, shape, selected, rows, oracle):
    return [scenario(name, csvid, declaration, shape, variant) for variant in selected]


def scenario(name, csvid, declaration, shape, variant):
    mode, seat = variant.split("_")
    owner = int(seat)
    opponent = 1 - owner
    setup = [dict(name=name, ref="source", player=owner, zone="battlefield"),
             dict(name="Wind Drake", ref="drake", player=opponent, zone="battlefield")]
    steps = []

    def emit(op, **fields):
        steps.append(dict(op=op, **fields))

    def check(ref, prop, value):
        emit("assert_card", ref=ref, property=prop, value=value)

    def stats(shift):
        # The opposing witnesses are outside controller-only buffs.
        for ref, power, toughness in (("source", int(shape["power"]) + shift, int(shape["toughness"])),
                                      ("drake", 2 + shift, 2), ("bear", 2 - shift, 2)):
            check(ref, "in_play", 1)
            check(ref, "power", power)
            check(ref, "toughness", toughness)

    def cast(ref, cost, player=opponent):
        for color, amount in enumerate(cost):
            emit("set_mana", player=player, color=color, value=amount)
        if ref == "removal":
            emit("choose_target", player=opponent, ref="shift")
        emit("cast", ref=ref, value=1)
        emit("assert_stack", value=1)
        emit("assert_mana_total", player=player, value=0)
        if ref == "source":
            emit("choose_target", player=owner, ref="giant")
            if csvid == 13614:
                emit("choose_dialog", player=owner, value=0)
        emit("resolve")
        emit("assert_stack", value=0)

    if csvid in (13614, 14898):
        # These entry triggers require a target before the combat test starts.
        setup[0]["zone"] = "hand"
        setup.append(dict(name="Hill Giant", ref="giant", player=opponent, zone="battlefield"))
        emit("turn", player=owner)
        emit("present_ai_dialogs", value=1)
        if csvid == 13614:
            cast("source", (0, 0, 1, 1, 0, 1), owner)
            check("giant", "tapped", 1)
        else:
            cast("source", (4, 1, 1, 0, 0, 0), owner)
            emit("bind_permanent", ref="captured", player=owner, value=110, index=-1)
            check("captured", "in_play", 1)
        emit("assert_choices_consumed")
        emit("advance_turn")
    else:
        emit("turn", player=opponent)
    if mode == "block":
        setup.extend([dict(name="Phantom Warrior", ref="warrior", player=opponent, zone="battlefield"),
                      dict(name="Grizzly Bears", ref="bear", player=owner, zone="battlefield")])
        check("source", "tapped", 0)
        emit("begin_attackers")
        for attacker in ("drake", "warrior"):
            emit("attack", ref=attacker, value=1)
        emit("finish_attackers")
        emit("begin_blockers")
        emit("block", ref="bear", other="drake", value=0)
        emit("block", ref="source", other="warrior", value=0)
        emit("block", ref="source", other="drake", value=1)
        emit("advance_combat")
        check("source", "blocking_count", 1)
        check("bear", "blocking_count", 0)
        check("drake", "blocked", 1)
        check("warrior", "blocked", 0)
    else:
        setup.extend([dict(name="Grizzly Bears", ref="bear", player=opponent, zone="battlefield"),
                      dict(name="Gravitational Shift", ref="shift", player=opponent, zone="hand"),
                      dict(name="Naturalize", ref="removal", player=opponent, zone="hand")])
        stats(0)
        cast("shift", (3, 0, 2, 0, 0, 0))
        check("shift", "in_play", 1)
        stats(2)
        cast("removal", (1, 0, 0, 1, 0, 0))
        check("shift", "in_play", 0)
        stats(0)
    emit("assert_choices_consumed")
    covered = ["Flying"]
    if name in ENTRY_COSTS:
        covered.append(declaration["oracle_text"].splitlines()[1])
    recipe = dict(declaration, variant=variant, covered_clauses=covered,
                  gaps=["Checks blocking or a flying modifier. Combat damage and later triggers are outside this case."])
    del recipe["variants"]
    return dict(name=f"FlyingInteractions_{csvid}_{variant}", card=name, fixture="empty_main",
                setup=setup, steps=steps, _recipe=recipe)
