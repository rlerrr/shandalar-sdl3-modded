"""Individual combat abilities on established creatures, including loss of abilities."""
import re

FAMILY = "combat_keyword_removal"
PARTNERS = {"Khorvath Brightflame": "{5}{R}", "Sylvia Brightspear": "{2}{W}"}
ATTACK = {"defender", "haste", "vigilance"}
BLOCK = {"reach", "deathtouch"}
DAMAGE = {"first strike", "double strike", "lifelink", "trample"}
TARGET = {"hexproof", "shroud"}
WITNESSES = {
    "Turn to Frog": ("{1}{U}", None, None,
                     "Until end of turn, target creature loses all abilities and becomes a blue Frog with base power and toughness 1/1."),
    "Scryb Sprites": ("{G}", "1", "1", "Flying"),
    "Grizzly Bears": ("{1}{G}", "2", "2", ""),
    "Kami of Old Stone": ("{3}{W}", "1", "7", ""),
}


def variants(shape):
    modes = ("friendly", "opposing") if shape["keyword"] in TARGET else ("printed", "frog")
    return [f"{mode}_{seat}" for mode in modes for seat in (0, 1)]


def spec(declaration, record):
    text = record.get("oracle_text", "")
    keyword = declaration.get("params", {}).get("keyword")
    lines = re.sub(r" \([^()]*\)", "", text.lower()).splitlines()
    if (record.get("layout") != "normal" or "Creature" not in record["type_line"]
            or keyword not in ATTACK | BLOCK | DAMAGE | TARGET
            or not any(keyword in line.split(", ") and ":" not in line for line in lines)):
        raise ValueError("Expected a printed combat keyword")
    shape = {k: record[k] for k in ("oracle_id", "type_line", "power", "toughness")}
    shape["keyword"] = keyword
    if record["name"] in PARTNERS and record["mana_cost"] != PARTNERS[record["name"]]:
        raise ValueError("Review partner payment")
    if (declaration.get("version") != 2 or declaration.get("family") != FAMILY
            or declaration.get("oracle_text") != text or declaration.get("params") != shape
            or declaration.get("variants") != variants(shape)):
        raise ValueError("Review changed Oracle record or missing matchup")
    return dict(shape, family=FAMILY)


def validate_witnesses(oracle, rows):
    for name, expected in WITNESSES.items():
        if name not in rows or tuple(oracle[name].get(k) for k in ("mana_cost", "power", "toughness", "oracle_text")) != expected:
            raise ValueError(f"Review combat witness: {name}")


def expand(name, csvid, declaration, shape, selected, rows, oracle):
    return [scenario(name, csvid, declaration, shape, variant) for variant in selected]


def scenario(name, csvid, declaration, shape, variant):
    mode, seat = variant.split("_")
    owner = int(seat)
    foe = 1 - owner
    keyword = shape["keyword"]
    frog = mode == "frog"
    active = foe if keyword in BLOCK else owner
    power = 1 if frog else int(shape["power"])
    setup = [dict(name=name, ref="source", player=owner, zone="battlefield")]
    steps = []

    def add(ref, card, player):
        setup.append(dict(name=card, ref=ref, player=player, zone="battlefield"))

    def emit(op, **args):
        steps.append(dict(op=op, **args))

    def check(ref, prop, value):
        emit("assert_card", ref=ref, property=prop, value=value)

    emit("turn", player=active)
    if name in PARTNERS:
        setup[0]["zone"] = "hand"
        cost = PARTNERS[name]
        for color, amount in enumerate([int(cost[1])] + [cost.count(c) for c in "BUGRW"]):
            emit("set_mana", player=owner, color=color, value=amount)
        emit("cast", ref="source", value=1)
        emit("assert_stack", value=1)
        emit("assert_mana_total", player=owner, value=0)
        emit("choose_player", player=owner, value=owner)
        emit("choose_dialog", player=owner, value=1)  # Decline the optional search.
        emit("resolve")
        check("source", "in_play", 1)
        if keyword != "haste":
            emit("advance_turn")
            emit("advance_turn")
    elif keyword == "haste":
        setup[0]["state"] = ["sick"]
    giant = name == "Hotheaded Giant"
    if giant:
        check("source", "minus1_counters", 2)
    if frog:
        setup.append(dict(name="Turn to Frog", ref="spell", player=active, zone="hand"))
        for color, amount in enumerate((1, 0, 1, 0, 0, 0)):
            emit("set_mana", player=active, color=color, value=amount)
        emit("choose_target", ref="source", player=active)
        emit("cast", ref="spell", value=1)
        emit("assert_stack", value=1)
        emit("assert_mana_total", player=active, value=0)
        emit("resolve")
        emit("assert_stack", value=0)
        if giant:
            # The 1/1 base does not remove the two -1/-1 counters.
            check("source", "in_play", 0)
        else:
            check("source", "power", 1)
            check("source", "toughness", 1)

    if keyword in TARGET:
        player = owner if mode == "friendly" else foe
        add("probe", "Scryb Sprites", player)
        add("control", "Grizzly Bears", owner)
        emit("can_target_creature", ref="probe", other="control", value=1)
        emit("can_target_creature", ref="probe", other="source",
             value=int(keyword == "hexproof" and player == owner))
    elif giant and frog:
        emit("assert_stack", value=0)
    elif keyword in ATTACK:
        emit("begin_attackers")
        legal = {"haste": not frog, "defender": frog, "vigilance": True}[keyword]
        emit("attack", ref="source", value=int(legal))
        check("source", "attacking", int(legal))
        check("source", "tapped", int(legal and (frog or keyword != "vigilance")))
    elif keyword in BLOCK:
        add("attacker", "Scryb Sprites" if keyword == "reach" else "Kami of Old Stone", foe)
        emit("begin_attackers")
        emit("attack", ref="attacker", value=1)
        emit("finish_attackers")
        emit("begin_blockers")
        legal = keyword == "deathtouch" or not frog
        emit("block", ref="source", other="attacker", value=int(legal))
        emit("advance_combat")
        check("attacker", "blocked", int(legal))
        if keyword == "deathtouch":
            emit("combat_damage")
            check("attacker", "in_play", int(frog))
            emit("assert_life", player=owner, value=20)
    else:
        blocked = keyword in ("trample", "first strike")
        if blocked:
            add("blocker", "Scryb Sprites", foe)
            # Establish the blocker before Thalia can make it enter tapped.
            setup.insert(0, setup.pop())
            check("blocker", "tapped", 0)
        emit("begin_attackers")
        emit("attack", ref="source", value=1)
        emit("finish_attackers")
        emit("begin_blockers")
        if blocked:
            emit("block", ref="blocker", other="source", value=1)
        emit("advance_combat")
        check("source", "blocked", int(blocked))
        emit("combat_damage")
        damage = power
        gain = power if not frog and name == "Fiendslayer Paladin" else 0
        if blocked:
            check("blocker", "in_play", 0)
            damage = power - 1 if keyword == "trample" and not frog else 0
            if keyword == "first strike":
                check("source", "in_play", int(not frog))
                if not frog:
                    check("source", "damage", 0)
        elif not frog and keyword == "double strike":
            damage *= 2
        elif not frog and keyword == "lifelink":
            gain = power * (2 if name == "Rhox Faithmender" else 1)
        emit("assert_life", player=foe, value=20 - damage)
        emit("assert_life", player=owner, value=20 + gain)
    emit("assert_choices_consumed")
    recipe = dict(declaration, variant=variant, covered_clauses=[keyword.capitalize()],
                  gaps=["Single keyword on an established permanent. Targeting uses a creature-target probe."])
    del recipe["variants"]
    return dict(name=f"CombatKeywordRemoval_{csvid}_{variant}", card=name, fixture="empty_main",
                setup=setup, steps=steps, _recipe=recipe)
