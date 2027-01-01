"""Hybrid pip allocations with exact funding and a paid response."""
import re

import creature_counter_destinations_recipes as counters

FAMILY = "hybrid_counter_payment"
# Isolate payment when a rejected split would leave no parent for cast_response.
PAYMENT_ONLY = {
    "Whisper Agent", "Piston-Fist Cyclops", "Scuttlegator", "Senate Griffin",
    "Mary O'Kill", "Fresh-Faced Recruit", "Unnerving Assault",
}
PAIR = re.compile(r"\{([WUBRG])/([WUBRG])\}")


def variants(shape):
    return [f"split{i}_{seat}" for i in range(len(shape["payments"])) for seat in (0, 1)]


def parameters(record):
    cost = record["mana_cost"]
    pairs = PAIR.findall(cost)
    if (not pairs or len(set(pairs)) != 1 or record["layout"] != "normal"
            or not re.fullmatch(r"(\{(?:\d+|[WUBRG]|[WUBRG]/[WUBRG])\})+", cost)
            or "countered" in record["oracle_text"].lower()):
        raise ValueError("Expected repeated hybrid symbols of one color pair")
    creature = "Creature" in record["type_line"].split(" — ")[0].split()
    if not creature and "target" in record["oracle_text"].lower():
        raise ValueError("Targeted spells require additional casting choices")
    base = PAIR.sub("", cost)
    left, right = pairs[0]
    payments = [base + f"{{{left}}}" * i + f"{{{right}}}" * (len(pairs) - i)
                for i in range(len(pairs) + 1)]
    return dict(oracle_id=record["oracle_id"], type_line=record["type_line"], mana_cost=cost,
                creature=creature, payments=payments)


def spec(declaration, record):
    shape = parameters(record)
    if (declaration.get("family") != FAMILY or declaration.get("version") != 2
            or declaration.get("params") != shape or declaration.get("oracle_text") != record["oracle_text"]
            or declaration.get("variants") != variants(shape)):
        raise ValueError("Review hybrid symbols and payment allocations")
    return dict(shape, family=FAMILY)


def validate_witnesses(oracle, rows):
    counters.validate_witnesses(oracle, rows)


def expand(name, csvid, declaration, shape, selected, rows, oracle):
    return [scenario(name, csvid, declaration, shape, variant) for variant in selected]


def scenario(name, csvid, declaration, shape, variant):
    payment = shape["payments"][int(variant.split("_")[0][5:])]
    if name in PAYMENT_ONLY:
        owner = int(variant[-1])
        setup = [dict(name=name, ref="source", player=owner, zone="hand")]
        steps = [dict(op="turn", player=owner)]
        pools = [sum(map(int, re.findall(r"\d+", payment)))] + [payment.count(c) for c in "BUGRW"]
        steps.extend(dict(op="set_mana", player=owner, color=color, value=amount)
                     for color, amount in enumerate(pools))
        steps.extend([dict(op="cast", ref="source", value=1), dict(op="assert_stack", value=1),
                      dict(op="assert_mana_total", player=owner, value=0),
                      dict(op="assert_choices_consumed")])
        recipe = dict(declaration, variant=variant, covered_clauses=[f"Hybrid payment with {payment}"],
                      gaps=["Stops at announcement before responses or resolution."])
        del recipe["variants"]
        return dict(name=f"HybridCounterPayment_{csvid}_{variant}", card=name, fixture="empty_main",
                    setup=setup, steps=steps, _recipe=recipe)
    response = counters.ANSWERS["exclude"] if shape["creature"] else counters.ANSWERS["remand"]
    case = counters.counter_scenario(name, csvid, declaration, dict(shape, mana_cost=payment), variant,
                                     response, "HybridCounterPayment", not shape["creature"])
    if name == "Invert the Skies":
        steps = case["steps"]
        index = next(i for i, step in enumerate(steps) if step["op"] == "cast")
        steps.insert(index, dict(op="choose_dialog", player=int(variant[-1]), value=int("{G}" in payment)))
    case["_recipe"]["covered_clauses"].append(f"Hybrid payment with {payment}")
    return case
