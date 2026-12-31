"""Run moving V59 box queries with x86 MSVC and the campaign header overlay."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]


def fixtures():
    # Match the verified surface fixtures in E0346. Sight has a stationary
    # mode. The motion API rejects stationary box requests separately.
    normal = ((-1, -1, -1), (1, 1, 5))
    wide = ((-2, -2, -1), (2, 2, 1))
    squat = ((-3, -3, -0.5), (3, 3, 0.5))
    cases = []
    for kind, label, variant, inward, start, end, hull in (
        (0,"curve_front",0,0,(0,0,8),(0,0,-1),normal),
        (0,"curve_back",0,0,(0,0,-9),(0,0,2),normal),
        (0,"curve_border_miss",0,0,(4,0,8),(4,0,-1),normal),
        (0,"curve_border_near",0,0,(2.75,0,8),(2.75,0,-1),normal),
        (0,"curve_inward_near",0,1,(2.75,0,8),(2.75,0,-1),normal),
        (0,"curve_ramp",1,0,(0,1,7),(0,1,-1),wide),
        (0,"curve_ramp_short",1,1,(2.5,1,7),(2.5,1,1.25),squat),
        (0,"curve_stationary",1,0,(0,0,0),(0,0,0),normal),
        (1,"mesh_front",0,0,(0,0,8),(0,0,-1),normal),
        (1,"mesh_miss_away",0,0,(0,0,1),(0,0,9),normal),
        (1,"mesh_squat",0,0,(0,0,8),(0,0,0),squat),
        (1,"mesh_squat_down",1,0,(0,0,8),(0,0,0),squat),
        (1,"mesh_tall_down",1,0,(0,0,8),(0,0,-0.5),normal),
        (1,"mesh_edge_height",0,0,(0,0,8),(0,0,0.75),wide),
    ):
        for box in (True, False):
            if start == end:
                continue
            cases.append((label + ("_box" if box else "_capsule"), kind, box, variant, inward, start, end, *hull))

    return cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("--map", type=Path, action="append", default=[])
    parser.add_argument("--evidence", type=Path, default=ROOT / "docs/optimization/native-game-runtime/evidence/iteration-0344",
                        help="Directory holding RETAIL_SURFACE_SIGHT.json")
    options = parser.parse_args()
    evidence = options.evidence
    oracle = json.loads((evidence / "RETAIL_SURFACE_SIGHT.json").read_text())["cases"]
    with tempfile.TemporaryDirectory() as work:
        d = Path(work)
        (d / "v59").mkdir()
        for src in [ROOT / "src/qcommon", ROOT / "tools/source-revisions/campaign/src/qcommon"]:
            for pattern in ["cod1*.h", "v59/*.h", "v59/*.inc", "v59/*.c"]:
                for f in src.glob(pattern):
                    (d / f.relative_to(src)).write_bytes(f.read_bytes())
        flags = ["/Od", "/fsanitize=address", "/Zi"] if options.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:strict", "/DWIN32", "/DNDEBUG",
                        "/D_CRT_SECURE_NO_WARNINGS", "/I.", "/I" + str(ROOT / "src/qcommon/v59"), *flags, str(Path(__file__).with_name("v59_box_trace.c").resolve()),
                        *sorted((d / "v59").glob("*.c")), "/link", "/incremental:no"], check=True, cwd=d)
        exe = d / "v59_box_trace.exe"
        cases = fixtures()
        lines = [" ".join(str(x) for x in (kind, int(box), variant, inward, *s, *e, *mi, *ma))
                 for _, kind, box, variant, inward, s, e, mi, ma in cases]
        report = subprocess.run([exe], cwd=d, input="\n".join(lines)+"\n", text=True,
                                stdout=subprocess.PIPE, check=True).stdout.splitlines()
        assert len(report) == len(cases) == 26
        for line, case in zip(report, cases):
            name = case[0]
            hit, fraction, normal_z = map(float, line.split())
            assert hit == oracle[name]["hit"], (name, line, oracle[name])
            if name in ("curve_front_box", "mesh_front_box"):
                expected = (7 - .125) / 9 - (.00001 if case[1] else 0)
                assert abs(fraction - expected) < 1e-6 and normal_z == 1, (name, line)
        print("PASS 26 moving surface cases, trace output, query isolation and shape guards")
        for file in options.map:
            subprocess.run([exe, file.resolve()], cwd=d, check=True)


if __name__ == "__main__":
    main()
