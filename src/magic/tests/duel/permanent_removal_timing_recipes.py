"""Paid artifact and enchantment spells facing countermagic or removal."""
import re

FAMILY = "permanent_removal_timing"
ANSWERS = {
    "counter": ("Annul", 3694, "{U}", "Counter target artifact or enchantment spell."),
    "bounce": ("Boomerang", 585, "{U}{U}", "Return target permanent to its owner's hand."),
    "destroy": ("Disenchant", 64, "{1}{W}", "Destroy target artifact or enchantment."),
}


def variants(shape):
    return [f"{mode}_{seat}" for mode in ANSWERS for seat in (0, 1)]


def parameters(record):
    if (record["layout"] != "normal" or record["type_line"] not in (
            "Artifact", "Enchantment", "Legendary Enchantment", "Legendary Artifact", "Artifact — Equipment")
            or not re.fullmatch(r"(\{(?:\d+|[WUBRG])\})+", record["mana_cost"])):
        raise ValueError("Expected a fixed-cost noncreature artifact or enchantment")
    return dict(oracle_id=record["oracle_id"], mana_cost=record["mana_cost"], type_line=record["type_line"],
                survives_destroy="Artifacts you control have indestructible." in record["oracle_text"])


def spec(declaration, record):
    shape = parameters(record)
    if (declaration.get("family") != FAMILY or declaration.get("version") != 2
            or declaration.get("oracle_text") != record["oracle_text"]
            or declaration.get("params") != shape or declaration.get("variants") != variants(shape)):
        raise ValueError("Review permanent characteristics and removal outcomes")
    return dict(shape, family=FAMILY)


def validate_witnesses(oracle, rows):
    for name, number, cost, text in ANSWERS.values():
        if (rows[name]["csvid"], oracle[name]["mana_cost"], oracle[name]["oracle_text"]) != (number, cost, text):
            raise ValueError(f"Changed removal witness: {name}")


def expand(name, csvid, declaration, shape, selected, rows, oracle):
    return [scenario(name, csvid, declaration, shape, variant) for variant in selected]


def scenario(name, csvid, declaration, shape, variant):
    mode, seat = variant.split("_")
    owner = int(seat)
    foe = 1 - owner
    answer, number, cost, _ = ANSWERS[mode]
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
    # Artifact spells can be cast without an affirmative EVENT_CAN_CAST
    # from the card. Only gate enchantments before announcing a response.
    if "Enchantment" in shape["type_line"]:
        emit("require_can_cast", ref="source", value=1)
    emit("cast", ref="source", value=1)
    emit("assert_stack", value=1)
    emit("assert_mana_total", player=owner, value=0)
    protected = mode == "destroy" and "can't be the target of white spells" in declaration["oracle_text"]
    if mode == "counter":
        emit("announce_spell", ref="source")
        emit("cast_response", ref="answer", value=1)
        emit("assert_stack", value=2)
        emit("resolve_response")
    else:
        emit("resolve")
        emit("assert_stack", value=0)
        emit("assert_card", ref="source", property="in_play", value=1)
        emit("assert_zone", player=owner, zone="hand", value=0)
        if protected:
            # Raiding Party is the only permanent, so Disenchant has no legal target.
            emit("require_can_cast", ref="answer", value=0)
        else:
            emit("choose_target", player=foe, ref="source")
            emit("cast", ref="answer", value=1)
            emit("assert_stack", value=1)
            emit("resolve")
    emit("assert_stack", value=0)
    emit("assert_choices_consumed")
    emit("assert_mana_total", player=foe, value=2 if protected else 0)
    emit("assert_zone", player=foe, zone="hand", value=int(protected))
    emit("assert_zone", player=foe, zone="graveyard", value=int(not protected))
    emit("assert_zone_contains", player=foe, zone="hand" if protected else "graveyard", value=number)
    survives = protected or (mode == "destroy" and shape["survives_destroy"])
    destination = "battlefield" if survives else "hand" if mode == "bounce" else "graveyard"
    for zone in ("hand", "battlefield", "graveyard"):
        emit("assert_zone", player=owner, zone=zone, value=int(zone == destination))
    if survives:
        emit("assert_card", ref="source", property="in_play", value=1)
    else:
        emit("assert_zone_contains", player=owner, zone=destination, value=csvid)
    recipe = dict(declaration, variant=variant, covered_clauses=[f"Paid cast and {answer} interaction"],
                  gaps=["Other abilities of the permanent are not exercised."])
    del recipe["variants"]
    return dict(name=f"PermanentRemovalTiming_{csvid}_{variant}", card=name, fixture="empty_main",
                setup=setup, steps=steps, _recipe=recipe)
