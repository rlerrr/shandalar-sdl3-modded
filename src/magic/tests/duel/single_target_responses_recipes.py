"""One-target spells interrupted by a paid response before resolution."""
import re

FAMILY = "single_target_responses"
RESPONSES = {
    "Counterspell": (48, "{U}{U}", "Counter target spell."),
    "Boomerang": (585, "{U}{U}", "Return target permanent to its owner's hand."),
    "Gilded Light": (6533, "{1}{W}", "You gain shroud until end of turn. (You can't be the target of spells or abilities.)\nCycling {2} ({2}, Discard this card: Draw a card.)"),
}
PERMANENTS = {
    "Grizzly Bears": (106, "Creature — Bear", ""),
    "Air Elemental": (0, "Creature — Elemental", "Flying"),
    "Flying Men": (420, "Creature — Human", "Flying"),
    "Ornithopter": (514, "Artifact Creature — Thopter", "Flying"),
    "Forest": (91, "Basic Land — Forest", "({T}: Add {G}.)"),
}


def variants(shape):
    return [f"{mode}_{seat}" for mode in ("counter", "illegal") for seat in (0, 1)]


def target_shape(text):
    rule = re.sub(r" \([^()]*\)", "", text).lower()
    if len(re.findall(r"\btarget\b", rule)) != 1:
        raise ValueError("Expected a single target")
    if re.search(r"target (opponent|player)\b", rule):
        return "player", False
    own = bool(re.search(r"target (creature|permanent|land) you (control|own)", rule))
    if "target land" in rule:
        return "Forest", own
    if "target artifact or enchantment" in rule:
        return "Ornithopter", own
    if "target permanent with mana value 1" in rule:
        return "Flying Men", own
    if any(phrase in rule for phrase in ("target creature with flying", "target creature with power 4",
                                         "target creature with toughness 4")):
        return "Air Elemental", own
    if "target creature" in rule or "target permanent" in rule:
        return "Grizzly Bears", own
    raise ValueError("Unreviewed target kind")


def parameters(record):
    text = record["oracle_text"]
    if (record["layout"] != "normal"
            or not re.fullmatch(r"(\{(?:\d+|[WUBRG])\})+", record["mana_cost"])):
        raise ValueError("Expected a fixed-cost spell")
    if "Aura" in record["type_line"].split():
        # An Aura spell targets according to its enchant ability, even if
        # other abilities printed on the Aura have additional targets.
        enchant = next((line for line in text.splitlines() if line.startswith("Enchant ")), "")
        if enchant not in ("Enchant creature", "Enchant creature you control", "Enchant creature or Vehicle",
                           "Enchant creature an opponent controls", "Enchant permanent", "Enchant land",
                           "Enchant player"):
            raise ValueError(f"Review enchant restriction: {enchant}")
        target = {"Enchant player": "player", "Enchant land": "Forest"}.get(enchant, "Grizzly Bears")
        own = enchant == "Enchant creature you control"
    elif record["type_line"] in ("Instant", "Sorcery"):
        target, own = target_shape(text)
    else:
        raise ValueError("Expected an instant, sorcery or Aura")
    return dict(oracle_id=record["oracle_id"], mana_cost=record["mana_cost"], target=target, own=own)


def spec(declaration, record):
    text = record["oracle_text"]
    shape = parameters(record)
    if (declaration.get("family") != FAMILY or declaration.get("version") != 2
            or declaration.get("oracle_text") != text or declaration.get("params") != shape
            or declaration.get("variants") != variants(shape)):
        raise ValueError("Review target, payment, text and response matchups")
    return dict(shape, family=FAMILY)


def validate_witnesses(oracle, rows):
    for name, (csvid, characteristic, text) in {**RESPONSES, **PERMANENTS}.items():
        key = "mana_cost" if name in RESPONSES else "type_line"
        if (rows[name]["csvid"], oracle[name][key], oracle[name]["oracle_text"]) != (csvid, characteristic, text):
            raise ValueError(f"Changed response witness: {name}")


def expand(name, csvid, declaration, shape, selected, rows, oracle):
    return [scenario(name, csvid, declaration, shape, variant) for variant in selected]


def scenario(name, csvid, declaration, shape, variant):
    mode, seat = variant.split("_")
    owner = int(seat)
    foe = 1 - owner
    target = shape["target"]
    controller = owner if shape["own"] else foe
    countered = mode == "counter"
    response = "Counterspell" if countered else ("Gilded Light" if target == "player" else "Boomerang")
    response_id, response_cost, _ = RESPONSES[response]
    setup = [dict(name=name, ref="source", player=owner, zone="hand"),
             dict(name=response, ref="answer", player=foe, zone="hand")]
    if target != "player":
        setup.append(dict(name=target, ref="target", player=controller, zone="battlefield"))
    else:
        setup.append(dict(name="Grizzly Bears", ref="bear", player=foe, zone="battlefield"))
    for player in (owner, foe):
        for index, card in enumerate(("Island", "Hill Giant", "Giant Growth")):
            setup.append(dict(name=card, ref=f"deck{player}_{index}", player=player, zone="library"))
            setup.append(dict(name=card, ref=f"hand{player}_{index}", player=player, zone="hand"))
    steps = []

    def emit(op, **args):
        steps.append(dict(op=op, **args))

    def fund(player, cost):
        mana = [sum(map(int, re.findall(r"\d+", cost)))] + [cost.count(c) for c in "BUGRW"]
        for color, amount in enumerate(mana):
            emit("set_mana", player=player, color=color, value=amount)

    emit("turn", player=owner)
    fund(owner, shape["mana_cost"])
    fund(foe, response_cost)
    emit("require_can_cast", ref="source", value=1)
    # A sole opponent is usually selected automatically. Eternal Flame also
    # allows a planeswalker and presents an explicit choice.
    automatic = "target opponent" in declaration["oracle_text"].lower() and name != "Eternal Flame"
    if target == "player" and not automatic and name != "Psychic Transfer":
        emit("choose_player", player=owner, value=foe)
    elif target != "player" and name != "Tempt with Reflections":
        emit("choose_target", ref="target", player=owner)
    emit("cast", ref="source", value=1)
    emit("assert_choices_consumed")
    emit("assert_mana_total", player=owner, value=0)
    emit("assert_stack", value=1)
    emit("assert_spell_target_count", ref="source", value=1)
    emit("announce_spell", ref="source")
    if response == "Boomerang":
        emit("choose_target", ref="target", player=foe)
    emit("cast_response", ref="answer", value=1)
    emit("assert_stack", value=2)
    emit("assert_mana_total", player=foe, value=0)
    # resolve_response drains both the answer and any remaining parent.
    emit("resolve_response")
    emit("assert_stack", value=0)
    emit("assert_choices_consumed")
    if target == "player":
        emit("assert_card", ref="bear", property="in_play", value=1)
        emit("assert_card", ref="bear", property="damage", value=0)
    elif countered:
        emit("assert_card", ref="target", property="in_play", value=1)
    else:
        emit("assert_zone_contains", player=controller, zone="hand", value=PERMANENTS[target][0])
    for player, card in ((owner, csvid), (foe, response_id)):
        returned = response == "Boomerang" and player == controller
        emit("assert_zone", player=player, zone="hand", value=3 + int(returned))
        emit("assert_zone", player=player, zone="library", value=3)
        emit("assert_zone", player=player, zone="graveyard", value=1)
        emit("assert_zone_contains", player=player, zone="graveyard", value=card)
        emit("assert_zone", player=player, zone="battlefield", value=int(
            (target == "player" and player == foe) or (target != "player" and countered and player == controller)))
        emit("assert_life", player=player, value=20)
        emit("assert_energy", player=player, value=0)
    recipe = dict(declaration, variant=variant, covered_clauses=["Target choice and response before resolution"],
                  gaps=["No successful resolution or alternative casting cost."])
    del recipe["variants"]
    return dict(name=f"SingleTargetResponses_{csvid}_{variant}", card=name, fixture="empty_main",
                setup=setup, steps=steps, _recipe=recipe)
