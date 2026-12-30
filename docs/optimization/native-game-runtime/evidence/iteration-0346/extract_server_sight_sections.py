"""Extract the existing server data definitions and helper bodies for the isolated SERVER fixture."""
from pathlib import Path
import argparse
import re


def function(text, name):
    start = re.search(r"^static [^\n;]+\b" + name + r"\s*\(", text, re.MULTILINE).start()
    end = text.index("\n}\n", start) + len("\n}\n")
    return text[start:end]


def extract(source):
    server = source / "server"
    living = (server / "sv_cod1_spatial.inc").read_text(encoding="utf-8")
    world = (server / "sv_world.c").read_text(encoding="utf-8")
    math = (source / "game/q_math.c").read_text(encoding="utf-8")
    vector = re.search(r"^int VectorCompare\s*\(", math, re.MULTILINE).start()
    block = [world[world.index("typedef struct worldSector_s"):world.index("int sv_numworldSectors;") + len("int sv_numworldSectors;")],
             living[living.index("typedef struct"):living.index("static int CS_ModelLaneCurrent")],
             "static cod1SpatialActorState_t cod1SpatialActors[MAX_GENTITIES];\nstatic uint64_t cod1SpatialEpoch;",
             "static int CS_ModelLaneCurrent(int slot) { return !cod1SpatialActors[slot].hasDObj; }",
             math[vector:math.index("\n}\n", vector) + len("\n}\n")]]
    for name in ("CS_TableReady", "CS_Finite", "CS_Bounds", "CS_Passes", "CS_StateValid", "CS_Contents"):
        block.append(function(living,name))
    area = living.index("typedef struct {\n    const float *mins, *maxs;")
    block.append(living[area:living.index("int SV_Cod1SpatialArea")])
    block.append(function(living,"CS_Ignored"))
    return "\n\n".join(block)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_bytes(extract(args.source).encode("utf-8"))
