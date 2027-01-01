"""Normal land plays, entry conditions and the land play limit."""
FAMILY = "land_play_limits"


def variants(shape):
    modes = ["spent", "offturn", "play"]
    if not shape["sacrifice"]:
        modes.extend(("bounce", "destroy"))
    return [f"{mode}_{seat}" for mode in modes for seat in (0, 1)]


def parameters(record):
    text = record["oracle_text"]
    if "Land" not in record["type_line"].split(" — ")[0].split() or record["layout"] != "normal":
        raise ValueError("Expected an ordinary land")
    return dict(oracle_id=record["oracle_id"], type_line=record["type_line"],
                tapped="enters tapped." in text,
                sacrifice=text.startswith("If this land would enter, sacrifice"),
                gain=int("When this land enters, you gain 1 life." in text))


def spec(declaration, record):
    shape = parameters(record)
    if (declaration.get("family") != FAMILY or declaration.get("version") != 2
            or declaration.get("params") != shape or declaration.get("oracle_text") != record["oracle_text"]
            or declaration.get("variants") != variants(shape)):
        raise ValueError("Review land entry and payment conditions")
    return dict(shape, family=FAMILY)


def validate_witnesses(oracle, rows):
    for name, cost, text in (("Stone Rain", "{2}{R}", "Destroy target land."),
                             ("Boomerang", "{U}{U}", "Return target permanent to its owner's hand.")):
        if (oracle[name]["mana_cost"], oracle[name]["oracle_text"]) != (cost, text):
            raise ValueError(f"Changed answer: {name}")
    if oracle["Plains"]["type_line"] != "Basic Land — Plains":
        raise ValueError("Changed reserve land")


def expand(name, csvid, declaration, shape, selected, rows, oracle):
    return [scenario(name, csvid, declaration, shape, variant, rows) for variant in selected]


def scenario(name, csvid, declaration, shape, variant, rows):
    mode, seat = variant.split("_")
    owner = int(seat)
    foe = 1 - owner
    setup = [dict(name=name, ref="source", player=owner, zone="hand"),
             dict(name="Plains", ref="reserve", player=owner, zone="hand")]
    steps = []

    def emit(op, **args):
        steps.append(dict(op=op, **args))

    emit("turn", player=foe if mode == "offturn" else owner)
    if mode == "spent":
        emit("play_land", ref="reserve", value=1)
    legal = mode not in ("spent", "offturn")
    emit("play_land", ref="source", value=int(legal))
    emit("assert_stack", value=0)
    if not legal:
        emit("assert_zone_contains", player=owner, zone="hand", value=csvid)
        emit("assert_zone", player=owner, zone="battlefield", value=int(mode == "spent"))
    else:
        # No Swamp, untapped pair, or matching reveal card is available.
        emit("play_land", ref="reserve", value=0)
        emit("assert_zone_contains", player=owner, zone="hand", value=rows["Plains"]["csvid"])
        if shape["sacrifice"]:
            emit("assert_zone_contains", player=owner, zone="graveyard", value=csvid)
            emit("assert_zone", player=owner, zone="battlefield", value=0)
        else:
            emit("assert_card", ref="source", property="in_play", value=1)
            emit("assert_card", ref="source", property="tapped", value=int(shape["tapped"]))
    emit("assert_life", player=owner, value=20 + (shape["gain"] if legal else 0))
    if mode in ("bounce", "destroy"):
        bounce = mode == "bounce"
        answer = "Boomerang" if bounce else "Stone Rain"
        setup.append(dict(name=answer, ref="answer", player=foe, zone="hand"))
        if not bounce:
            emit("advance_turn")
        for color, amount in enumerate((0, 0, 2, 0, 0, 0) if bounce else (2, 0, 0, 0, 1, 0)):
            emit("set_mana", player=foe, color=color, value=amount)
        emit("choose_target", player=foe, ref="source")
        emit("cast", ref="answer", value=1)
        emit("assert_stack", value=1)
        emit("assert_mana_total", player=foe, value=0)
        emit("resolve")
        emit("assert_stack", value=0)
        emit("assert_zone_contains", player=owner, zone="hand" if bounce else "graveyard", value=csvid)
        emit("assert_zone_contains", player=foe, zone="graveyard", value=rows[answer]["csvid"])
        emit("assert_zone", player=owner, zone="battlefield", value=0)
        if bounce:
            emit("play_land", ref="reserve", value=0)
    emit("assert_choices_consumed")
    recipe = dict(declaration, variant=variant, covered_clauses=["Land play timing, quota and zone changes"],
                  gaps=["Activated abilities and optional entry payments are not exercised."])
    del recipe["variants"]
    return dict(name=f"LandPlayLimits_{csvid}_{variant}", card=name, fixture="empty_main",
                setup=setup, steps=steps, _recipe=recipe)
