"""One-off E0067 source-pin and conditional integer-bound reproduction.

Reads installed originals without writing or printing their contents. This is
not a VM, decoder, GAME, original-opcode or campaign test.
"""
import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path

PINS = {
    "animscripts/exposedcombat.gsc": (7749, "43a7e86b5c50b6c8cf0a85093c29f838925a96e3d6c1524bbca3a177595fdf43"),
    "animscripts/init.gsc": (13258, "29b7a46d29f5b052b3f21c194fb3a1beec1569ba376baf757631dd685d1479af"),
    "animscripts/combat.gsc": (28037, "0af12f2ccebba5eaa2b0e970c869b691cf54b06228ad8231e65e3dc2bd6fc60e"),
    "animscripts/prone.gsc": (12054, "e9b3c71fa5b09536c0ef7feddf1d4a2584cadef26f9ac17fb7337ca1a3c005d3"),
    "animscripts/shared.gsc": (14796, "f44705b1df96f7697cf589bcd2b766819d694fe733453cde8fb95784115ac1ef"),
}


def need(condition, message):
    if not condition:
        raise RuntimeError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game-main", type=Path, default=Path(
        r"C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(not args.output.exists(), "Use a fresh output file")
    sources, resources = {}, []
    with zipfile.ZipFile(args.game_main / "pak5.pk3") as archive:
        for member, (size, digest) in PINS.items():
            data = archive.read(member)
            need(len(data) == size and hashlib.sha256(data).hexdigest() == digest,
                 "Original member identity changed")
            sources[member] = data.decode("latin1").splitlines()
            resources.append(dict(archive="pak5.pk3", member=member,
                                  bytes=size, sha256=digest))

    def identifiers(member, line):
        return re.findall(r"[A-Za-z_][A-Za-z0-9_]*", sources[member][line - 1])

    exposed, init = "animscripts/exposedcombat.gsc", "animscripts/init.gsc"
    need(identifiers(exposed, 185) == ["startingAnim", "anim", "lastSideStepAnim"],
         "Cached external-field snapshot changed")
    need(identifiers(exposed, 224) == ["anim", "lastSideStepAnim", "i"],
         "Post-loop writer must publish counter, not normalized index")
    need(identifiers(init, 51) == ["anim", "lastSideStepAnim"] and
         re.findall(r"\d+", sources[init][50]) == ["0"],
         "Initialization literal changed")
    need("DoNoteTracks" in identifiers("animscripts/shared.gsc", 188) and
         "waittill" in identifiers("animscripts/shared.gsc", 196),
         "Suspension source anchors changed")
    refs = {member: [i + 1 for i, line in enumerate(sources[member])
                     if re.search(r"\blastSideStepAnim\b", line)]
            for member in (exposed, init)}
    need(refs == {exposed: [185, 224], init: [51]}, "Two-member lexical slice changed")

    rows = []
    for cached in range(7):
        raw = [counter + cached for counter in range(6)]
        selected = [value - 6 if value >= 6 else value for value in raw]
        need(sorted(selected) == list(range(6)), "Conditional domain failed")
        rows.append(dict(cached=cached, raw_indices=raw, selected_indices=selected))
    result = dict(schema=1, experiment="E0067", status="passed",
                  resources=resources, lexical_refs_in_two_pinned_members=refs,
                  conditional_integer_cases=42, rows=rows,
                  cache_publication_includes_exhaustion_value=6,
                  counterexamples_outside_preconditions=[
                      dict(cached=-1, counter=0, selected=-1),
                      dict(cached=7, counter=5, selected=6)],
                  VM_execution=False, original_execution=False,
                  catalog_decoder_DATA_execution=False,
                  global_alias_or_init_dominance_proof=False,
                  production_speed_claim=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print("PASS E0067: pinned source slice and 42 conditional mathematical cases; not VM execution")


if __name__ == "__main__":
    main()
