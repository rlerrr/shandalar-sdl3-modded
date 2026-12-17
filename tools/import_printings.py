"""Build a local printing catalog from Cards.dat and Scryfall Default Cards."""
import argparse
import re
import gzip
import json
from pathlib import Path
import struct
from collections import defaultdict
from printing_names import candidates, key, UNAVAILABLE


def read_cards(path, metadata=None):
    data = path.read_bytes()
    count, size = struct.unpack_from("<II", data)
    start = 8 + count * 0x98  # platform/cards_dat.h
    if start + size > len(data):
        raise ValueError("Truncated Cards.dat")
    names = {}
    for i in range(count):
        cid, offset = struct.unpack_from("<iI", data, 8 + i * 0x98)
        end = data.index(0, start + offset, start + size)
        if not 0 <= cid < count or cid in names:
            raise ValueError(f"Invalid CSV ID {cid}")
        names[str(cid)] = data[start + offset:end].decode("cp1252", errors="replace")
        if metadata is not None:
            expansion, kind, type_offset = struct.unpack_from("<I4xI4xI", data, 8 + i * 0x98 + 12)
            type_start = start + type_offset
            type_line = data[type_start:data.index(0, type_start, start + size)]
            if type_line in (b"Scheme", b"Ongoing Scheme"):
                kind = 10
            metadata[str(cid)] = expansion, kind
    return names


def records(path):
    # Default Cards and JSONL exports store one object per line.
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8-sig") as stream:
        for line in stream:
            line = line.strip()
            if line and line not in ("[", "]"):
                value = json.loads(line.removesuffix(","))
                if isinstance(value, list):
                    yield from value
                else:
                    yield value


def preference(record):
    return record["special"], record["released"], record["id"]


def build(names, cards, registry, config, metadata=None, frozen=False):
    by_name = defaultdict(dict)
    types = {"token": "token", "double_faced_token": "token", "emblem": "emblem",
             "host": "host"}
    for card in cards:
        layout = card["layout"]
        if card["lang"] != "en" or (layout not in types and layout not in {
            "normal", "saga", "class", "leveler", "adventure", "split",
            "transform", "modal_dfc", "flip", "meld", "battle", "prototype", "mutate", "augment",
        }):
            continue
        faces = card.get("card_faces") or [card]
        if layout == "split":
            faces = [card, *faces]
        for face in faces:
            kind = types.get(layout, "card")
            if layout == "split" and face is not card:
                kind = "half"
            if kind == "token" and face["name"].endswith(" Emblem"):
                kind = "emblem"
            artist = face.get("artist") or card.get("artist")
            if not artist and face["name"] in {"Dungeon of the Mad Mage", "Lost Mine of Phandelver",
                                                "Tomb of Annihilation", "Look at Me, I'm R&D"}:
                artist = "Uncredited"
            url = (face.get("image_uris") or card.get("image_uris", {})).get("art_crop")
            if not artist or not url or not url.startswith("https://cards.scryfall.io/"):
                continue
            record = {
                "id": card["id"], "set": card["set"], "number": card["collector_number"],
                "set_name": config.get("sets", {}).get(card["set"], card["set_name"]),
                "released": card["released_at"], "artist": artist, "art_crop": url,
                "special": bool(card.get("promo") or card.get("digital") or card.get("oversized")
                                or card.get("variation") or card.get("full_art")
                                or card.get("set_type") in {"promo", "memorabilia"}
                                or card.get("frame_effects") and
                                {"showcase", "extendedart"}.intersection(card["frame_effects"])),
                "illustration_id": face.get("illustration_id") or card.get("illustration_id"),
                "rarity": card["rarity"], "frame": card["frame"], "border": card["border_color"],
            }
            by_name[kind, key(face["name"])][card["id"]] = record
            number = card["collector_number"]
            if card["set"] == "ust" and number and number[-1] in "abcdef":
                by_name["variant", key(face["name"] + " " + number[-1])][card["id"]] = record

    catalog = {}
    report = {"unmatched": {}, "excluded": {}, "unavailable": {}, "near_limit": {}, "alternates": {}}
    for cid, name in names.items():
        if cid in config.get("exclude", []):
            report["excluded"][cid] = name
            continue
        expansion, card_type = (metadata or {}).get(cid, (1, 1))
        options = list(candidates(name, expansion, card_type))
        if cid in config.get("names", {}):
            options = [("card", config["names"][cid], "override")]
        if not options:
            report["excluded"][cid] = name
            continue
        if options[0][0] == "card":
            options.append(("half", name, "split_face"))
        matches = None
        for kind, target, reason in options:
            matches = by_name.get((kind, key(target)))
            if frozen and matches:
                matches = {uid: matches[uid] for uid in registry.get(cid, ()) if uid in matches}
            if matches:
                if reason != "card" or target != name:
                    report["alternates"][cid] = [name, reason, target]
                break
        if not matches:
            report["unavailable" if name in UNAVAILABLE else "unmatched"][cid] = name
            continue
        # Never reorder or reclaim missing UUIDs. Index zero is the main alias.
        slots = registry.setdefault(cid, [])
        if len(set(slots)) != len(slots):
            raise ValueError(f"Duplicate printing assignment for {cid}")
        ordered = sorted(matches, key=lambda uid: (matches[uid]["released"], uid))
        known = set(slots)
        slots.extend(uid for uid in ordered if uid not in known)
        if len(slots) > 1023:
            raise ValueError(f"{name} ({cid}) needs {len(slots)} slots, maximum 1023")
        if len(slots) >= 900:
            report["near_limit"][cid] = len(slots)
        main = config.get("main", {}).get(cid, min(ordered, key=lambda uid: preference(matches[uid])))
        if main not in matches:
            raise ValueError(f"Missing main printing {main} for {name}")
        catalog[cid] = {"main": slots.index(main) + 1,
                        "printings": {i: matches[uid] for i, uid in enumerate(slots, 1)
                                      if uid in matches}}
    return catalog, report


def ordered_printings(catalog):
    """Main first, then regular releases before special variants."""
    for cid, card in catalog.items():
        def priority(item):
            slot, record = item
            return slot != card["main"], preference(record)

        for slot, record in sorted(card["printings"].items(), key=priority):
            yield cid, slot, slot == card["main"], record


def menu_expansions(path):
    if not path.exists():
        path = next((p for p in path.parent.iterdir() if p.name.lower() == "menus.txt"), path)
    if not path.exists():
        return {}
    lines = path.read_text("cp1252", errors="replace").splitlines()
    start = lines.index("@EXPANSIONNAMES") + 2
    # Same eight format entries and one-based expansion numbering as config.c.
    return {name.casefold(): i for i, name in
            enumerate(lines[start + 8:start + int(lines[start - 1])], 1)}


def pack_printings(catalog, expansions, hidden):
    """Little-endian PRN1 format shared with src/printing_index.h."""
    strings = {}
    rows = bytearray()
    row = struct.Struct("<HHHHB16sI")
    for cid, slot, main, record in ordered_printings(catalog):
        name = record["set_name"]
        artist = " ".join(record["artist"].split())
        if not name or not artist or "\0" in name + artist or not 1 <= slot <= 1023:
            raise ValueError(f"Invalid printing metadata for {cid}")
        match = re.fullmatch(
            r"https://cards\.scryfall\.io/art_crop/(front|back)/([a-f0-9])/([a-f0-9])/"
            r"([a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12})\.jpg(?:\?([1-9][0-9]*))?",
            record["art_crop"])
        if not match or match[2] + match[3] != match[4][:2]:
            raise ValueError(f"Unsupported art URL for {cid}: {record['art_crop']}")
        flags = slot | (main << 10) | ((match[1] == "back") << 11)
        rows.extend(row.pack(int(cid), flags, strings.setdefault(artist, len(strings)),
                             strings.setdefault(name, len(strings)), expansions.get(name.casefold(), 0),
                             bytes.fromhex(match[4].replace("-", "")), int(match[5] or 0)))
    header = struct.pack("<4sIHH", b"PRN1", len(rows) // row.size, len(hidden), len(strings))
    return (header + rows + struct.pack(f"<{len(hidden)}H", *map(int, hidden))
            + b"".join(value.encode() + b"\0" for value in strings))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("cards", "bulk", "registry", "output"):
        parser.add_argument(arg, type=Path)
    parser.add_argument("--config", type=Path)
    parser.add_argument("--require-complete", action="store_true",
                        help="Fail on unexpected gaps before replacing the runtime indexes")
    parser.add_argument("--frozen", action="store_true",
                        help="Use only registered slots and leave the ID registry unchanged")
    args = parser.parse_args()
    registry = json.loads(args.registry.read_text("utf-8")) if args.registry.exists() else {}
    config = json.loads(args.config.read_text("utf-8")) if args.config else {}
    metadata = {}
    names = read_cards(args.cards, metadata)
    catalog, report = build(names, records(args.bulk), registry, config, metadata, args.frozen)
    if not catalog:
        raise ValueError("No matching printings")
    if args.require_complete and report["unmatched"]:
        raise ValueError(f"Unexpected gaps: {report['unmatched']}")
    args.output.mkdir(parents=True, exist_ok=True)
    packed = pack_printings(catalog, menu_expansions(args.cards.with_name("Menus.txt")),
                            [cid for group in ("excluded", "unavailable") for cid in report[group]])
    outputs = [(args.output / "printings.json", catalog), (args.output / "printing-report.json", report)]
    if not args.frozen:
        outputs.append((args.registry, registry))
    for path, obj in outputs:
        tmp = path.with_suffix(path.suffix + ".tmp")
        tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        tmp.replace(path)
    tmp = args.output / "printings.bin.tmp"
    tmp.write_bytes(packed)
    tmp.replace(args.output / "printings.bin")
    print(f"{len(catalog)} covered, {len(report['excluded'])} excluded, "
          f"{len(report['unavailable'])} unavailable, {len(report['unmatched'])} unmatched")


if __name__ == "__main__":
    main()
