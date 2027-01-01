"""Counter noncreature spells and verify their final zones."""
import re

import creature_counter_destinations_recipes as counters

FAMILY = "noncreature_counter_destinations"
ANSWERS = {
    "negate": ("Negate", 9395, "{1}{U}", "graveyard", "Counter target noncreature spell."),
    "annul": ("Annul", 3694, "{U}", "graveyard", "Counter target artifact or enchantment spell."),
    **{key: counters.ANSWERS[key] for key in ("remand", "lapse", "dissipate")},
}


def variants(shape):
    first = "negate" if shape["type_line"] in ("Instant", "Sorcery") else "annul"
    return [f"{mode}_{seat}" for mode in (first, "remand", "lapse", "dissipate") for seat in (0, 1)]


def parameters(record):
    types = set(record["type_line"].split(" — ")[0].split())
    spell = record["type_line"] in ("Instant", "Sorcery")
    if (record["layout"] != "normal" or not (spell or types.intersection({"Artifact", "Enchantment"}))
            or (spell and "target" in record["oracle_text"].lower())
            or "Creature" in types or "Aura" in record["type_line"]
            or not re.fullmatch(r"(\{(?:\d+|[WUBRG])\})+", record["mana_cost"])
            or "countered" in record["oracle_text"].lower()):
        raise ValueError("Expected a counterable fixed-cost noncreature spell")
    return {key: record[key] for key in ("oracle_id", "type_line", "mana_cost")}


def spec(declaration, record):
    shape = parameters(record)
    if (declaration.get("family") != FAMILY or declaration.get("version") != 2
            or declaration.get("oracle_text") != record["oracle_text"]
            or declaration.get("params") != shape or declaration.get("variants") != variants(shape)):
        raise ValueError("Review cast cost, spell text and counterspell outcomes")
    return dict(shape, family=FAMILY)


def validate_witnesses(oracle, rows):
    if rows["Giant Growth"]["csvid"] != 97:
        raise ValueError("Changed imprint candidate")
    for name, number, cost, _, text in ANSWERS.values():
        if (rows[name]["csvid"], oracle[name]["mana_cost"], oracle[name]["oracle_text"]) != (number, cost, text):
            raise ValueError(f"Changed counterspell: {name}")


def expand(name, csvid, declaration, shape, selected, rows, oracle):
    return [scenario(name, csvid, declaration, shape, variant) for variant in selected]


def scenario(name, csvid, declaration, shape, variant):
    response = ANSWERS[variant.split("_")[0]]
    needs_check = "Enchantment" in shape["type_line"] or shape["type_line"] in ("Instant", "Sorcery")
    return counters.counter_scenario(name, csvid, declaration, shape, variant, response,
                                     "NoncreatureCounterDestinations", needs_check)
