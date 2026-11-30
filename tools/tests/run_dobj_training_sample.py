"""Compare selected tracks with all channels on the archived four-model Training pose."""
import argparse
import json
from pathlib import Path
import runpy
import tempfile


ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = ROOT / "docs/optimization/evidence/native-actor-runtime/stage-2b/paired/cost"
CHECKS = Path(__file__).with_name("dobj_query_training_sample.inc").resolve()


def instrument(source, anchor, replacement):
    if source.count(anchor) != 1:
        raise ValueError(f"Training replay entry changed: {anchor}")
    return source.replace(anchor, replacement)


def run(main, asan):
    packing = (ROOT / "src/game/gsc_host/g_cod1_turret_animation_bank.inc").read_text()
    packing = packing[packing.index("static void *TurretCopyTrack("):packing.index("static int TurretBankRead(")]
    source = (ARCHIVE / "replay.c").read_text()
    source = instrument(source, "static Witness saved;", "static Witness saved;\n" + packing)
    source = instrument(source, "int main(int argc,char **argv)",
                        f'#include "{CHECKS.as_posix()}"\nint main(int argc,char **argv)')
    sample = "if(!C1AST14_Sample(&bank,decoded.node,decoded.count,actual,128)||"
    source = instrument(source, sample, """if(!sparseChecks(&bank,&decoded,resource))goto done;
    for(i=0;i<bank.count;i++){
        TurretPackDecodedBody(owned+i);
        if(!owned[i]->packedBytes)goto done;
        bank.clip[i]=owned[i];
    }
    if(!sparseChecks(&bank,&decoded,resource))goto done;
    """ + sample)
    archive = runpy.run_path(str(ARCHIVE / "replay.py"))
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "training.c"
        src.write_text(source)
        result = archive["run"](main, src, ["/fsanitize=address", "/Z7"] if asan else [])
    expected = json.loads((ARCHIVE / "replay.json").read_text())
    if result["resources"] != expected["resources"] or result["witness_sha256"] != expected["witness_sha256"]:
        raise ValueError("The installed game resources differ from the captured Training pose")
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("main", type=Path, help="retail game main directory")
    cli.add_argument("--asan", action="store_true")
    args = cli.parse_args()
    print(run(args.main.resolve(), args.asan)["result"])
