"""Legal counterspell targets that resolve despite the counter attempt."""
import re

import creature_counter_destinations_recipes as counters

FAMILY = "uncounterable_spells"


def variants(shape):
    modes = ["plain", "remand", "lapse", "dissipate"]
    if not shape["burn"]:
        modes.append("exclude")
    if shape["global_effect"]:
        modes.extend(("opposing", "removed"))
    return [f"{mode}_{seat}" for mode in modes for seat in (0, 1)]


def parameters(record):
    text = record["oracle_text"]
    provider = "Creature spells can't be countered." in text
    burn = record["name"] == "Inescapable Blaze"
    if (record["layout"] != "normal" or not (provider or text.startswith("This spell can't be countered."))
            or not re.fullmatch(r"(\{(?:\d+|[WUBRG]|R/G)\})+", record["mana_cost"])):
        raise ValueError("Review uncounterable spell")
    return dict(oracle_id=record["oracle_id"], mana_cost=record["mana_cost"], global_effect=provider,
                burn=burn, power=record.get("power"), toughness=record.get("toughness"))


def spec(declaration, record):
    shape = parameters(record)
    if (declaration.get("family") != FAMILY or declaration.get("version") != 2
            or declaration.get("params") != shape or declaration.get("oracle_text") != record["oracle_text"]
            or declaration.get("variants") != variants(shape)):
        raise ValueError("Review spell protection and resolution")
    return dict(shape, family=FAMILY)


def validate_witnesses(oracle, rows):
    counters.validate_witnesses(oracle, rows)
    bear = oracle["Grizzly Bears"]
    if (bear["mana_cost"], bear["power"], bear["toughness"], bear["oracle_text"]) != ("{1}{G}", "2", "2", ""):
        raise ValueError("Changed creature witness")
    if oracle["Boomerang"]["oracle_text"] != "Return target permanent to its owner's hand.":
        raise ValueError("Changed bounce witness")


def expand(name, csvid, declaration, shape, selected, rows, oracle):
    return [scenario(name, csvid, declaration, shape, variant, rows) for variant in selected]


def scenario(name, csvid, declaration, shape, variant, rows):
    mode, seat = variant.split("_")
    owner = int(seat)
    foe = 1 - owner
    provider = shape["global_effect"]
    spell = "Grizzly Bears" if provider else name
    cost = "{1}{G}" if provider else shape["mana_cost"].replace("{R/G}", "{G}")
    setup = [dict(name=spell, ref="spell", player=owner, zone="hand"),
             dict(name="Island", ref="draw", player=foe, zone="library")]
    steps = []

    def emit(op, **kwargs):
        steps.append(dict(op=op, **kwargs))

    def fund(player, payment):
        amounts = [sum(map(int, re.findall(r"\d+", payment)))] + [payment.count(c) for c in "BUGRW"]
        for color, amount in enumerate(amounts):
            emit("set_mana", player=player, color=color, value=amount)

    emit("turn", player=owner)
    if provider:
        setup.append(dict(name=name, ref="source", player=foe if mode == "opposing" else owner, zone="battlefield"))
    if mode == "removed":
        setup.append(dict(name="Boomerang", ref="bounce", player=foe, zone="hand"))
        fund(foe, "{U}{U}")
        emit("choose_target", player=foe, ref="source")
        emit("cast", ref="bounce", value=1)
        emit("resolve")
        emit("assert_zone_contains", player=owner, zone="hand", value=csvid)
    fund(owner, cost)
    if shape["burn"]:
        emit("require_can_cast", ref="spell", value=1)
        emit("choose_player", player=owner, value=foe)
    emit("cast", ref="spell", value=1)
    emit("assert_stack", value=1)
    emit("assert_mana_total", player=owner, value=0)
    if mode == "plain":
        emit("resolve")
    else:
        key = "exclude" if mode in ("opposing", "removed") else mode
        answer, number, payment, _, text = counters.ANSWERS[key]
        setup.append(dict(name=answer, ref="answer", player=foe, zone="hand"))
        fund(foe, payment)
        emit("announce_spell", ref="spell")
        emit("cast_response", ref="answer", value=1)
        emit("assert_stack", value=2)
        emit("assert_mana_total", player=foe, value=0)
        emit("resolve_response")
        emit("assert_zone_contains", player=foe, zone="graveyard", value=number)
        # Remand and Exclude draw even when countering fails.
        draws = text.endswith("Draw a card.")
        emit("assert_zone_contains", player=foe, zone="hand" if draws else "library", value=126)
        emit("assert_zone", player=foe, zone="hand", value=int(draws))
    emit("assert_stack", value=0)
    emit("assert_choices_consumed")
    emit("assert_life", player=foe, value=14 if shape["burn"] else 20)
    if mode == "removed" or shape["burn"]:
        emit("assert_zone_contains", player=owner, zone="graveyard", value=rows[spell]["csvid"])
    else:
        emit("assert_card", ref="spell", property="in_play", value=1)
        for prop in ("power", "toughness"):
            emit("assert_card", ref="spell", property=prop, value=2 if provider else int(shape[prop]))
        emit("assert_zone", player=owner, zone="graveyard", value=0)
    emit("assert_zone", player=owner, zone="exile", value=0)
    emit("assert_zone", player=owner, zone="hand", value=int(mode == "removed"))
    emit("assert_zone", player=owner, zone="library", value=0)
    recipe = dict(declaration, variant=variant, covered_clauses=["Counter attempts and spell resolution"],
                  gaps=["Other abilities and combat are not exercised."])
    del recipe["variants"]
    return dict(name=f"UncounterableSpells_{csvid}_{variant}", card=name, fixture="empty_main",
                setup=setup, steps=steps, _recipe=recipe)
