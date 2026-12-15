"""Names and alternate forms in the October 2022 Cards.dat database."""
import re


# These denote the source of an effect or the underlying permanent.
SOURCES = {
    "Treetop Village Ape": "Treetop Village",
    "Svogthos Animated": "Svogthos, the Restless Tomb",
    "Gideon, Champion Animated": "Gideon, Champion of Justice",
    "Sarkhan Dragonspeaker Animated": "Sarkhan, the Dragonspeaker",
    "Blinkmoth": "Blinkmoth Nexus",
    "Infective Blinkmoth": "Inkmoth Nexus",
    "Darksteel Mutation Insect": "Darksteel Mutation",
    "Wolves of the Hunt": "Master of the Hunt",
    "Poison Snake": "Serpent Generator",
    "Minor Demon": "Boris Devilboon",
    "Djinn": "Bottle of Suleiman",
    "Tetravite": "Tetravus",
    "Spawn of Azar": "Necropolis of Azar",
    "Giant Bird": "Chicken Egg",
    "Camarid": "Homarid Spawning Bed",
    "Caribou": "Caribou Range",
    "Deserter": "Kjeldoran Home Guard",
    "Elemental Cat": "Firecat Blitz",
    "Goblin Scout": "Goblin Scouts",
    "Kaldra": "Helm of Kaldra",
    "Kelp": "Wall of Kelp",
    "Monkey": "Monkey Cage",
    "Orb": "Phantasmal Sphere",
    "Pincher": "Summoning Station",
    "Prism": "Diamond Kaleidoscope",
    "Riptide Replicator Token": "Riptide Replicator",
    "Roc": "Roc Egg",
    "Sand": "Dune-Brood Nephilim",
    "Spawnwrithe Token": "Spawnwrithe",
    "Spike": "Spike Breeder",
    "Splinter Token": "Splintering Wind",
    "Starfish": "Spiny Starfish",
    "Tombspawn": "Tombstone Stairwell",
    "Twin": "Gemini Engine",
    "Urami": "Tomb of Urami",
    "Wirefly": "Wirefly Hive",
    "Wood": "Jungle Patrol",
    "Expansion-Symbol": "Symbol Status",
    "Vitu-Ghazi": "Awakening of Vitu-Ghazi",
    "Eldrazi Sliver": "Slivdrazi Monstrosity",
    "Gunk": "Gunk Slug",
    "Half": "Smelt // Herd // Saw",
    "Unicorn": "Blessed Sanctuary",
    "Reassembling Skeleton Token": "Reassembling Skeleton",
    "Time Walk Token": "Time Walk",
    "Kaya, Ghost Haunter Emblem": "Kaya, Ghost Haunter",
    "Kaya, Ghost Haunter Emblem 2": "Kaya, Ghost Haunter",
    "Puresteel Angel Emblem": "Puresteel Angel",
    "Seek Bolas's Counsel Emblem": "Seek Bolas's Counsel",
    "Inzerva, Master of Insights Emblem": "Inzerva, Master of Insights",
}

# Related illustrations where the export has no matching dedicated token.
RELATED = {
    "Antelope": "Graceful Antelope",
    "Aura Curse": "Curse of the Pierced Heart",
    "Gorilla": "Gorilla Warrior",
    "Missile": "Magic Missile",
}
TOKEN_ALIASES = {
    "The Monarch": "The Monarch", "On an Adventure": "On an Adventure",
    "Face-Down Creature": "Morph", "The City's Blessing": "City's Blessing",
    "Day Token": "Day", "Night Token": "Night",
    "Legitimate Businessperson": "Citizen", "Essence": "Avatar",
    "Phyrexian Zombie": "Zombie",
}
EMBLEMS = {
    "Elspeth's": "Elspeth, Knight-Errant", "Koth's": "Koth of the Hammer",
    "Venser's": "Venser, the Sojourner", "Sorin's": "Sorin, Lord of Innistrad",
    "Tamiyo's": "Tamiyo, the Moon Sage", "Liliana's": "Liliana of the Dark Realms",
    "Domri's": "Domri Rade", "Garruk's": "Garruk, Caller of Beasts",
    "Kiora's": "Kiora, the Crashing Wave", "Dack's": "Dack Fayden",
    "Garruk Predator": "Garruk, Apex Predator", "Sarkhan's Dragonspeaker": "Sarkhan, the Dragonspeaker",
    "Sorin's Solemn": "Sorin, Solemn Visitor", "Daretti's": "Daretti, Scrap Savant",
    "Ob Nixilis'": "Ob Nixilis of the Black Oath", "Teferi's": "Teferi, Temporal Archmage",
    "Narset's": "Narset Transcendent", "Liliana, the Last Hope's": "Liliana, the Last Hope",
    "Tamiyo, Field Researcher's": "Tamiyo, Field Researcher",
}
ALIASES = {
    "Our Market Research Shows That Players": "Our Market Research Shows That Players Like Really Long Card Names So We Made This Card to Have the Absolute Longest Card Name Ever Elemental",
    "The Ultimate Nightmare of WOTC": "The Ultimate Nightmare of Wizards of the Coast® Customer Service",
}
INTERNAL = {"Empty", "None", "Data Card", "Contraption Deck", "Rules Engine",
            "Black", "Blue", "Green", "Red", "White", "Special Effect", "Deadbox",
            "Madness Effect", "Generic Animated Land", "Empty pile"}

# No printing in Default Cards. Recheck each import in case one is added.
UNAVAILABLE = {"Blinding Radiance", "Goblin Bruiser", "Ogre Painbringer", "Titanic Pelagosaur"}


def key(name):
    return name.casefold().replace("®", "").replace("\ufffd", "")


def candidates(name, expansion, card_type):
    """Yield (index, name, match reason) in preference order."""
    if name.startswith("*") or card_type in (10, 11) or (not expansion and name in INTERNAL):
        return
    if card_type == 8 or name in TOKEN_ALIASES:
        yield "token", name, "token"
        if name.endswith(" Token"):
            yield "token", name[:-6], "token"
        if name in TOKEN_ALIASES:
            yield "token", TOKEN_ALIASES[name], "token_alias"
    elif not expansion:
        base = re.sub(r" (Animated|Suspended|Bestowed|Incarnate|Effect)$", "", name)
        if base != name:
            yield "card", base, "source"
    elif expansion == 0x1000 and name.endswith((" Emblem", " Emblem 2")):
        base = name.removesuffix(" Emblem")
        yield "emblem", EMBLEMS.get(base, base) + " Emblem", "emblem"
    else:
        yield "card", ALIASES.get(name, name), "card"
        if " // " in name:
            yield "host", name.replace(" // ", " "), "host"
        if re.search(r" [A-F]$", name):
            yield "variant", name, "variant"
    if name in SOURCES:
        yield "card", SOURCES[name], "source"
    if name in RELATED:
        yield "card", RELATED[name], "related"
