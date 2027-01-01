"""Counter creature spells before entry and check each replacement destination."""
import re

FAMILY = "creature_counter_destinations"
ANSWERS = {
    "exclude": ("Exclude", 1529, "{2}{U}", "graveyard", "Counter target creature spell.\nDraw a card."),
    "remand": ("Remand", 1454, "{1}{U}", "hand",
               "Counter target spell. If that spell is countered this way, put it into its owner's hand "
               "instead of into that player's graveyard.\nDraw a card."),
    "lapse": ("Memory Lapse", 1455, "{1}{U}", "library",
              "Counter target spell. If that spell is countered this way, put it on top of its owner's library "
              "instead of into that player's graveyard."),
    "dissipate": ("Dissipate", 2452, "{1}{U}{U}", "exile",
                  "Counter target spell. If that spell is countered this way, exile it instead of putting it "
                  "into its owner's graveyard."),
}


def variants(shape):
    return [f"{mode}_{seat}" for mode in ANSWERS for seat in (0, 1)]


def parameters(record):
    if (record["layout"] != "normal" or "Creature" not in record["type_line"].split(" — ")[0].split()
            or not re.fullmatch(r"(\{(?:\d+|[WUBRG])\})+", record["mana_cost"])
            or "countered" in record["oracle_text"].lower()):
        raise ValueError("Expected a counterable fixed-cost creature")
    return {key: record[key] for key in ("oracle_id", "type_line", "mana_cost")}


def spec(declaration, record):
    shape = parameters(record)
    if (declaration.get("family") != FAMILY or declaration.get("version") != 2
            or declaration.get("oracle_text") != record["oracle_text"]
            or declaration.get("params") != shape or declaration.get("variants") != variants(shape)):
        raise ValueError("Review cast cost, creature text and counterspell outcomes")
    return dict(shape, family=FAMILY)


def validate_witnesses(oracle, rows):
    for name, number, cost, _, text in ANSWERS.values():
        if (rows[name]["csvid"], oracle[name]["mana_cost"], oracle[name]["oracle_text"]) != (number, cost, text):
            raise ValueError(f"Changed counterspell: {name}")
    if oracle["Negate"]["oracle_text"] != "Counter target noncreature spell." or oracle["Negate"]["mana_cost"] != "{1}{U}":
        raise ValueError("Changed Negate probe")
    if rows["Forest"]["csvid"] != 91 or rows["Island"]["csvid"] != 126:
        raise ValueError("Changed library witnesses")


def expand(name, csvid, declaration, shape, selected, rows, oracle):
    return [scenario(name, csvid, declaration, shape, variant) for variant in selected]


def scenario(name, csvid, declaration, shape, variant):
    mode = variant.split("_")[0]
    needs_check = "Flash" in declaration["oracle_text"].splitlines() or "Enchantment" in shape["type_line"]
    return counter_scenario(name, csvid, declaration, shape, variant, ANSWERS[mode],
                            "CreatureCounterDestinations", needs_check)


def counter_scenario(name, csvid, declaration, shape, variant, response, prefix, needs_check):
    owner = int(variant.split("_")[1])
    foe = 1 - owner
    answer, number, cost, destination, text = response
    draws = text.endswith("Draw a card.")
    setup = [dict(name=name, ref="source", player=owner, zone="hand"),
             dict(name=answer, ref="answer", player=foe, zone="hand"),
             dict(name="Forest", ref="original", player=owner, zone="library"),
             dict(name="Island", ref="draw", player=foe, zone="library")]
    # Leave an imprint candidate in hand even though Chrome Mox never enters.
    imprint = name == "Chrome Mox"
    if imprint:
        setup.append(dict(name="Giant Growth", ref="candidate", player=owner, zone="hand"))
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
    if needs_check:
        emit("require_can_cast", ref="source", value=1)
    emit("cast", ref="source", value=1)
    emit("assert_stack", value=1)
    emit("assert_mana_total", player=owner, value=0)
    if shape["type_line"] in ("Instant", "Sorcery"):
        emit("assert_spell_target_count", ref="source", value=0)
    emit("announce_spell", ref="source")
    if answer == "Exclude" and "your devotion" in declaration["oracle_text"]:
        # Devotion changes the permanent on the battlefield, not the spell on the stack.
        setup.append(dict(name="Negate", ref="noncreature", player=foe, zone="hand"))
        emit("can_cast_response", ref="noncreature", value=0)
        emit("can_cast_response", ref="answer", value=1)
        emit("cast_response", ref="answer", value=1)
        emit("assert_stack", value=2)
        emit("assert_mana_total", player=foe, value=0)
        emit("assert_choices_consumed")
        recipe = dict(declaration, variant=variant, covered_clauses=["Creature spell at zero devotion"],
                      gaps=["Response resolution and battlefield abilities are not exercised."])
        del recipe["variants"]
        return dict(name=f"{prefix}_{csvid}_{variant}", card=name, fixture="empty_main",
                    setup=setup, steps=steps, _recipe=recipe)
    emit("cast_response", ref="answer", value=1)
    emit("assert_stack", value=2)
    emit("assert_mana_total", player=foe, value=0)
    # A countered spell was never a permanent. Expose the erroneous discard
    # by accepting the prompt on the human seat until the trigger is fixed.
    if name == "Warped Devotion" and answer == "Remand" and owner == 0:
        emit("choose_zone_card", player=owner, value=csvid)
    emit("resolve_response")
    emit("assert_stack", value=0)
    emit("assert_choices_consumed")
    for player in (owner, foe):
        emit("assert_zone", player=player, zone="battlefield", value=0)
        emit("assert_life", player=player, value=20)
    for zone in ("library", "hand", "graveyard", "exile"):
        count = int(zone == "library") + int(zone == destination) + int(imprint and zone == "hand")
        emit("assert_zone", player=owner, zone=zone, value=count)
    if imprint:
        emit("assert_zone_contains", player=owner, zone="hand", value=97)
    if destination == "library":
        emit("assert_zone_card", player=owner, zone="library", index=0, value=csvid)
    else:
        emit("assert_zone_contains", player=owner, zone=destination, value=csvid)
    emit("assert_zone_card", player=owner, zone="library", index=int(destination == "library"), value=91)
    emit("assert_zone", player=foe, zone="graveyard", value=1)
    emit("assert_zone_contains", player=foe, zone="graveyard", value=number)
    emit("assert_zone", player=foe, zone="hand", value=int(draws))
    emit("assert_zone", player=foe, zone="library", value=int(not draws))
    emit("assert_zone_contains", player=foe, zone="hand" if draws else "library", value=126)
    recipe = dict(declaration, variant=variant, covered_clauses=[f"Paid spell countered by {answer}"],
                  gaps=["Successful resolution and subsequent abilities are not exercised."])
    del recipe["variants"]
    return dict(name=f"{prefix}_{csvid}_{variant}", card=name, fixture="empty_main",
                setup=setup, steps=steps, _recipe=recipe)
