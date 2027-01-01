"""Tap costs and nonmana activation restrictions on established permanents."""
import re

FAMILY = "tap_ability_access"
MATRIX = "Damping Matrix"
WITNESSES = {
    MATRIX: ("{3}", "Activated abilities of artifacts and creatures can't be activated unless they're mana abilities."),
    "Naturalize": ("{1}{G}", "Destroy target artifact or enchantment."),
    "Prodigal Sorcerer": ("{2}{U}", "{T}: This creature deals 1 damage to any target."),
}
TAP = re.compile(r"^(?:\{(?:\d+|[WUBRG])\})*(?:, )?\{T\}: .+$", re.M)


def variants(shape):
    modes = ["matrix", "tapped"]
    if "Creature" in shape["type_line"]:
        modes.append("fresh")
    if not shape["ability"].startswith("{T}"):
        modes.append("short")
    return [f"{mode}_{player}" for mode in modes for player in (0, 1)]


def spec(declaration, record):
    text = record.get("oracle_text", "")
    lines = TAP.findall(text)
    if (record.get("layout") != "normal" or len(lines) != 1 or text.count(":") != 1
            or not {"Creature", "Artifact"}.intersection(record["type_line"].split())
            or "Add " in lines[0] or record["name"] == "Doubling Cube"):
        raise ValueError("Expected one nonmana ability with a fixed tap cost")
    shape = dict(oracle_id=record["oracle_id"], type_line=record["type_line"], ability=lines[0])
    if (declaration.get("family") != FAMILY or declaration.get("version") != 2
            or declaration.get("params") != shape or declaration.get("oracle_text") != text
            or declaration.get("variants") != variants(shape)):
        raise ValueError("Review the Oracle ability, full text and eligibility cases")
    return dict(shape, family=FAMILY)


def validate_witnesses(oracle, rows):
    for name, expected in WITNESSES.items():
        if name not in rows or (oracle[name]["mana_cost"], oracle[name]["oracle_text"]) != expected:
            raise ValueError(f"Review the restriction or payment for {name}")


def mana_cost(ability):
    cost = ability.split(":")[0]
    return [sum(map(int, re.findall(r"\d+", cost)))] + [cost.count(c) for c in "BUGRW"]


def expand(name, csvid, declaration, shape, selected, rows, oracle):
    return [scenario(name, csvid, declaration, shape, variant) for variant in selected]


def scenario(name, csvid, declaration, shape, variant):
    mode, seat = variant.split("_")
    owner = int(seat)
    foe = 1 - owner
    setup, steps = [], []

    def add(card, ref, player, zone="battlefield", state=None):
        entry = dict(name=card, ref=ref, player=player, zone=zone)
        if state:
            entry["state"] = [state]
        setup.append(entry)

    def emit(op, **args):
        steps.append(dict(op=op, **args))

    def fund(player, amounts):
        for color, amount in enumerate(amounts):
            emit("set_mana", player=player, color=color, value=amount)

    def probe(allowed):
        emit("refresh")
        emit("assert_card", ref="source", property="in_play", value=1)
        emit("assert_card", ref="source", property="tapped", value=int(mode == "tapped"))
        if mode == "matrix":
            emit("can_activate", ref="control", value=int(allowed))
        emit("can_activate", ref="source", value=int(allowed))

    def cast(ref, amounts):
        fund(owner, amounts)
        if ref == "removal":
            emit("choose_target", player=owner, ref="matrix")
        emit("cast", ref=ref, value=1)
        emit("assert_stack", value=1)
        emit("assert_mana_total", player=owner, value=0)
        emit("resolve")
        emit("assert_stack", value=0)
        emit("assert_card", ref="matrix", property="in_play", value=int(ref == "matrix"))

    # Provide legal targets for the reviewed abilities. Lands are tapped so
    # available mana cannot conceal a missing symbol in the short payment.
    add("Grizzly Bears", "ally", owner)
    add("Raging Goblin", "red", owner)
    add("Ornithopter", "flyer", foe)
    add("Grizzly Bears", "victim", foe, state="tapped")
    add("Darksteel Relic", "artifact", foe)
    add("Snow-Covered Forest", "forest", owner, state="tapped")
    add("Snow-Covered Island", "island", owner, state="tapped")
    add("Plains", "plains", foe, state="tapped")
    add("Island", "opposing_island", foe, state="tapped")
    if name in ("Rimewind Taskmage", "Fendeep Summoner"):
        for i in range(2):
            add("Snow-Covered Swamp", f"swamp{i}", owner, state="tapped")
    if name in ("Agadeem Occultist", "Deadeye Tracker", "Coffin Queen"):
        add("Raging Goblin", "dead", foe, "graveyard")
        add("Forest", "dead_land", foe, "graveyard")
    if name in ("Dralnu, Lich Lord", "Feldon of the Third Path"):
        add("Giant Growth", "instant", owner, "graveyard")
        add("Grizzly Bears", "dead", owner, "graveyard")
    add("Watchwolf", "multicolor", owner, "hand")
    add("Memnite", "historic", owner, "hand")
    add("Giant Growth", "pump", owner, "hand")
    add("Grizzly Bears", "opposing_hand", foe, "hand")
    for player in (owner, foe):
        for i, card in enumerate(("Forest", "Giant Growth", "Grizzly Bears")):
            add(card, f"library{player}_{i}", player, "library")
    add(name, "source", owner, state={"fresh": "sick", "tapped": "tapped"}.get(mode))
    cost = mana_cost(shape["ability"])
    fund(owner, cost)
    emit("turn", player=owner)
    if mode == "matrix":
        # An independent tap ability on the other side checks both the global
        # restriction and its removal even if the source never activates.
        add("Prodigal Sorcerer", "control", foe)
        add(MATRIX, "matrix", owner, "hand")
        add("Naturalize", "removal", owner, "hand")
        probe(True)
        cast("matrix", [3, 0, 0, 0, 0, 0])
        fund(owner, cost)
        probe(False)
        cast("removal", [1, 0, 0, 1, 0, 0])
        fund(owner, cost)
        probe(True)
    elif mode == "short":
        short = cost.copy()
        short[next(i for i, n in enumerate(short) if n)] -= 1
        fund(owner, short)
        probe(False)
        fund(owner, cost)
        probe(True)
    elif mode == "fresh":
        probe("Haste" in declaration["oracle_text"].splitlines())
    else:
        probe(False)
    emit("assert_choices_consumed")
    recipe = dict(declaration, variant=variant, covered_clauses=[shape["ability"].split(":")[0]],
                  gaps=["Tests activation availability only. The source ability is not resolved."])
    del recipe["variants"]
    return dict(name=f"TapAbilityAccess_{csvid}_{variant}", card=name, fixture="empty_main",
                setup=setup, steps=steps, _recipe=recipe)
