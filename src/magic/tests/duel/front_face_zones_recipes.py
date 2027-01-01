"""Front-face payments and zones for transforming and flip cards."""
import re

import creature_counter_destinations_recipes as counters
import creature_exile_power_recipes as removal
import noncreature_counter_destinations_recipes as noncreatures

FAMILY = "front_face_zones"


def variants(shape):
    modes = [shape["counter"], "remand", "lapse", "dissipate"]
    if shape["removal"]:
        modes.extend(("bounce", "exile", "boost", "interrupt"))
    return [f"{mode}_{seat}" for mode in modes for seat in (0, 1)]


def parameters(record):
    face = record["selected_face"]
    if (record["layout"] not in ("transform", "flip") or face["name"] != record["card_faces"][0]["name"]
            or record["engine_face"] != face["name"] or "Aura" in face["type_line"]
            or not re.fullmatch(r"(\{(?:\d+|[WUBRG])\})+", face["mana_cost"])):
        raise ValueError("Expected a fixed-cost, nontargeted front face")
    kinds = face["type_line"].split(" — ")[0].split()
    creature = "Creature" in kinds
    counter = "exclude" if creature else "annul" if "Planeswalker" not in kinds else "negate"
    # The removal scenarios have no entry decisions, cost modifiers or spell triggers.
    simple = creature and not re.search(r"enter|spells your opponents|whenever you cast an instant|flash",
                                        face["oracle_text"], re.I)
    return dict(oracle_id=record["oracle_id"], front=face["name"], type_line=face["type_line"],
                mana_cost=face["mana_cost"], power=face.get("power"), toughness=face.get("toughness"),
                counter=counter, removal=simple)


def spec(declaration, record):
    shape = parameters(record)
    if (declaration.get("family") != FAMILY or declaration.get("version") != 2
            or declaration.get("params") != shape
            or declaration.get("oracle_text") != record["selected_face"]["oracle_text"]
            or declaration.get("variants") != variants(shape)):
        raise ValueError("Review front face and payment")
    return dict(shape, family=FAMILY)


def validate_witnesses(oracle, rows):
    counters.validate_witnesses(oracle, rows)
    noncreatures.validate_witnesses(oracle, rows)
    removal.validate_witnesses(oracle, rows)


def expand(name, csvid, declaration, shape, selected, rows, oracle):
    return [scenario(name, csvid, declaration, shape, variant) for variant in selected]


def scenario(name, csvid, declaration, shape, variant):
    mode = variant.split("_")[0]
    if mode in ("bounce", "exile", "boost", "interrupt"):
        case = removal.scenario(name, csvid, declaration, shape, variant)
        case["name"] = f"FrontFaceZones_{csvid}_{variant}"
        return case
    answers = counters.ANSWERS if mode == "exclude" else noncreatures.ANSWERS
    check = "Enchantment" in shape["type_line"] or "Flash" in declaration["oracle_text"].splitlines()
    return counters.counter_scenario(name, csvid, declaration, shape, variant, answers[mode],
                                     "FrontFaceZones", check)
