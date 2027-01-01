"""Saga entry, first chapters, and countering the enchantment spell."""
import re

import noncreature_counter_destinations_recipes as counters

FAMILY = "saga_first_chapter"


def variants(shape):
    return [f"{mode}_{seat}" for mode in ("entry", "annul", "remand") for seat in (0, 1)]


def parameters(record):
    if (record["layout"] != "saga" or record["type_line"] != "Enchantment — Saga"
            or not re.fullmatch(r"(\{(?:\d+|[WUBRG])\})+", record["mana_cost"])):
        raise ValueError("Expected a fixed-cost Saga")
    return dict(oracle_id=record["oracle_id"], mana_cost=record["mana_cost"], type_line=record["type_line"])


def spec(declaration, record):
    shape = parameters(record)
    if (declaration.get("family") != FAMILY or declaration.get("version") != 2
            or declaration.get("params") != shape or declaration.get("oracle_text") != record["oracle_text"]
            or declaration.get("variants") != variants(shape)):
        raise ValueError("Review Saga chapters")
    return dict(shape, family=FAMILY)


def validate_witnesses(oracle, rows):
    counters.validate_witnesses(oracle, rows)
    if oracle["Grizzly Bears"]["toughness"] != "2" or oracle["Air Elemental"]["oracle_text"] != "Flying":
        raise ValueError("Changed first chapter witnesses")


def expand(name, csvid, declaration, shape, selected, rows, oracle):
    return [scenario(name, csvid, declaration, shape, variant, rows) for variant in selected]


def scenario(name, csvid, declaration, shape, variant, rows):
    if not variant.startswith("entry"):
        return counters.scenario(name, csvid, declaration, shape, variant)
    owner = int(variant[-1])
    foe = 1 - owner
    setup = [dict(name=name, ref="source", player=owner, zone="hand")]
    steps = []
    results = []

    def emit(op, **args):
        steps.append(dict(op=op, **args))

    def witness(card, player=owner, zone="battlefield", ref="witness"):
        setup.append(dict(name=card, ref=ref, player=player, zone=zone))

    def zone_card(card, zone, player=owner):
        results.append(dict(op="assert_zone_contains", zone=zone, player=player, value=rows[card]["csvid"]))

    emit("turn", player=owner)
    cost = shape["mana_cost"]
    mana = [sum(map(int, re.findall(r"\d+", cost)))] + [cost.count(c) for c in "BUGRW"]
    for color, amount in enumerate(mana):
        emit("set_mana", player=owner, color=color, value=amount)
    emit("cast", ref="source", value=1)
    emit("assert_stack", value=1)
    emit("assert_mana_total", player=owner, value=0)
    if name == "Chainer's Torment":
        results.extend([dict(op="assert_life", player=owner, value=22),
                        dict(op="assert_life", player=foe, value=18)])
    elif name == "Fall of the Thran":
        witness("Forest")
        witness("Island", foe, ref="other")
        zone_card("Forest", "graveyard")
        zone_card("Island", "graveyard", foe)
    elif name in ("History of Benalia", "Rite of Belzenlok"):
        results.append(dict(op="assert_zone", zone="battlefield", player=owner,
                            value=2 if name == "History of Benalia" else 3))
    elif name in ("Triumph of Gerrard", "Phyrexian Scriptures"):
        witness("Grizzly Bears")
        emit("choose_target", player=owner, ref="witness")
        results.append(dict(op="assert_counter", ref="witness", counter_kind="plus1", value=1))
    elif name == "The Eldest Reborn":
        witness("Grizzly Bears", foe)
        if foe == 0:
            emit("choose_target", player=foe, ref="witness")
        zone_card("Grizzly Bears", "graveyard", foe)
    elif name == "The First Eruption":
        witness("Grizzly Bears")
        witness("Air Elemental", foe, ref="flyer")
        results.extend([dict(op="assert_card", ref="witness", property="damage", value=1),
                        dict(op="assert_card", ref="flyer", property="damage", value=0)])
    elif name == "The Flame of Keld":
        witness("Forest", zone="hand")
        if owner == 0:
            emit("choose_zone_card", player=owner, value=rows["Forest"]["csvid"])
        zone_card("Forest", "graveyard")
    elif name == "The Mending of Dominaria":
        for card in ("Forest", "Island"):
            witness(card, zone="library", ref=card.lower())
            zone_card(card, "graveyard")
    elif name == "The Mirari Conjecture":
        witness("Giant Growth", zone="graveyard")
        emit("choose_zone_card", player=owner, value=rows["Giant Growth"]["csvid"])
        zone_card("Giant Growth", "hand")
    elif name == "Time of Ice":
        witness("Grizzly Bears", foe)
        emit("choose_target", player=owner, ref="witness")
        results.append(dict(op="assert_card", ref="witness", property="tapped", value=1))
    elif name == "The Antiquities War":
        witness("Ornithopter", zone="library")
        emit("choose_zone_card", player=owner, value=rows["Ornithopter"]["csvid"])
        if owner == 0:
            emit("choose_dialog", player=owner, value=0)
        zone_card("Ornithopter", "hand")
    elif name == "Song of Freyalise":
        witness("Grizzly Bears")
        results.extend([dict(op="bind_internal_effect", ref="grant", player=owner, value=902),
                        dict(op="require_can_activate", ref="grant", value=1),
                        dict(op="choose_target", player=owner, ref="witness"),
                        dict(op="choose_color", player=owner, value=3),
                        dict(op="activate", ref="grant", value=1),
                        dict(op="assert_card", ref="witness", property="tapped", value=1),
                        dict(op="assert_mana", player=owner, color=3, value=1),
                        dict(op="assert_choices_consumed")])
    else:
        raise ValueError("Add a first chapter scenario")
    emit("resolve")
    emit("refresh")
    emit("assert_stack", value=0)
    emit("assert_card", ref="source", property="in_play", value=1)
    emit("assert_counter", ref="source", counter_kind="lore", value=1)
    emit("assert_choices_consumed")
    steps.extend(results)
    recipe = dict(declaration, variant=variant, covered_clauses=["Entry lore counter and chapter I"],
                  gaps=["Later chapters and optional alternatives are not exercised."])
    del recipe["variants"]
    return dict(name=f"SagaFirstChapter_{csvid}_{variant}", card=name, fixture="empty_main",
                setup=setup, steps=steps, _recipe=recipe)
