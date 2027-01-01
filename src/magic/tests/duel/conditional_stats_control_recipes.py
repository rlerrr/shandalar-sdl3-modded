"""Check conditional stats before and after bouncing the relevant permanent."""
import re

FAMILY = "conditional_stats_control"
# Oracle condition witnesses and power/toughness changes. Each witness is
# tested separately under both controllers, with the other condition absent.
PROFILES = {
    "Dauntless River Marshal": [("Island", 1, 1)],
    "Flinthoof Boar": [("Mountain", 1, 1)],
    "Jorubai Murk Lurker": [("Swamp", 1, 1)],
    "Kird Chieftain": [("Forest", 1, 1)],
    "Prized Elephant": [("Forest", 1, 1)],
    "Liu Bei, Lord of Shu": [("Guan Yu, Sainted Warrior", 2, 2), ("Zhang Fei, Fierce Warrior", 2, 2)],
    "Tek": [("Swamp", 2, 0), ("Plains", 0, 2)],
    "Renegade Firebrand": [("Chandra Nalaar", 1, 0)],
    "Sidewinder Naga": [("Desert", 1, 0)],
    "Jace's Sentinel": [("Jace, the Mind Sculptor", 1, 0)],
    "Kumena's Speaker": [("Island", 1, 1), ("Merfolk of the Pearl Trident", 1, 1)],
    "Thrash of Raptors": [("Colossal Dreadmaw", 2, 0)],
    "Angrath's Ambusher": [("Angrath, the Flame-Chained", 2, 0)],
    "Teferi's Sentinel": [("Teferi, Temporal Archmage", 4, 0)],
    "Aerial Engineer": [("Ornithopter", 2, 0)],
    "Gearsmith Guardian": [("Air Elemental", 2, 0)],
    "Dovin's Automaton": [("Dovin Baan", 2, 2)],
}


def variants(shape):
    return [f"{i}_{side}_{seat}" for i in range(len(shape["witnesses"]))
            for side in ("own", "opposing") for seat in (0, 1)]


def parameters(record):
    if not re.fullmatch(r"(\{(?:\d+|[WUBRG])\})+", record["mana_cost"]):
        raise ValueError("Expected fixed mana payment")
    witnesses = [list(w) for w in PROFILES[record["name"]]]
    for _, dp, dt in witnesses:
        if f"+{dp}/+{dt}" not in record["oracle_text"]:
            raise ValueError("Review conditional bonus")
    return dict(oracle_id=record["oracle_id"], mana_cost=record["mana_cost"],
                power=int(record["power"]), toughness=int(record["toughness"]), witnesses=witnesses)


def spec(declaration, record):
    shape = parameters(record)
    if (declaration.get("family") != FAMILY or declaration.get("version") != 2
            or declaration.get("params") != shape or declaration.get("oracle_text") != record["oracle_text"]
            or declaration.get("variants") != variants(shape)):
        raise ValueError("Review conditional stats and supported permanents")
    return dict(shape, family=FAMILY)


def validate_witnesses(oracle, rows):
    if (oracle["Boomerang"]["mana_cost"] != "{U}{U}" or
            oracle["Boomerang"]["oracle_text"] != "Return target permanent to its owner's hand."):
        raise ValueError("Review bounce spell")
    for profile in PROFILES.values():
        for name, _, _ in profile:
            if name not in rows or name not in oracle:
                raise ValueError(f"Missing support: {name}")


def expand(name, csvid, declaration, shape, selected, rows, oracle):
    return [scenario(name, csvid, declaration, shape, variant, rows) for variant in selected]


def scenario(name, csvid, declaration, shape, variant, rows):
    index, side, seat = variant.split("_")
    owner = int(seat)
    foe = 1 - owner
    controller = owner if side == "own" else foe
    witness, dp, dt = shape["witnesses"][int(index)]
    setup = [dict(name=name, ref="source", player=owner, zone="hand"),
             dict(name=witness, ref="support", player=controller, zone="battlefield"),
             dict(name="Boomerang", ref="bounce", player=foe, zone="hand")]
    steps = []

    def emit(op, **args):
        steps.append(dict(op=op, **args))

    def check(active):
        emit("assert_card", ref="source", property="in_play", value=1)
        emit("assert_card", ref="source", property="power", value=shape["power"] + (dp if active else 0))
        emit("assert_card", ref="source", property="toughness", value=shape["toughness"] + (dt if active else 0))

    emit("turn", player=owner)
    cost = shape["mana_cost"]
    mana = [sum(map(int, re.findall(r"\d+", cost)))] + [cost.count(c) for c in "BUGRW"]
    for color, amount in enumerate(mana):
        emit("set_mana", player=owner, color=color, value=amount)
    emit("cast", ref="source", value=1)
    emit("assert_stack", value=1)
    emit("assert_mana_total", player=owner, value=0)
    emit("resolve")
    emit("refresh")
    emit("assert_card", ref="support", property="in_play", value=1)
    check(controller == owner)
    for color in range(6):
        emit("set_mana", player=foe, color=color, value=2 if color == 2 else 0)
    emit("choose_target", player=foe, ref="support")
    emit("cast", ref="bounce", value=1)
    emit("assert_stack", value=1)
    emit("assert_mana_total", player=foe, value=0)
    emit("resolve")
    emit("refresh")
    emit("assert_stack", value=0)
    emit("assert_choices_consumed")
    emit("assert_zone_contains", player=controller, zone="hand", value=rows[witness]["csvid"])
    check(False)
    recipe = dict(declaration, variant=variant, covered_clauses=[f"Conditional stats with and without {witness}"],
                  gaps=["Other abilities and simultaneous enablers are not exercised."])
    del recipe["variants"]
    return dict(name=f"ConditionalStatsControl_{csvid}_{variant}", card=name, fixture="empty_main",
                setup=setup, steps=steps, _recipe=recipe)
