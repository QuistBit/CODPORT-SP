"""Compile the actor LOD selector and replay the recorded retail x86 observations."""
import json
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "docs/optimization/evidence"


def f32(value):
    return f"{value:.17e}f"


def array(values):
    return "(const float[3]){" + ", ".join(map(f32, values or [0.0])) + "}"


def checks():
    archive = EVIDENCE / "native-client-runtime/renderer/lod.json"
    results = json.loads(archive.read_text())
    for row in results["distance_cases"]:
        view, origin = array(row["view"]), array(row["origin"])
        params = ", ".join(f32(row[key]) for key in ("multiplier", "bias", "scale"))
        yield f"C1LOD_Distance({view}, {origin}, {params}) == {f32(row['output'])}"
    for row in results["model_cases"]:
        args = f"{f32(row['distance'])}, {array(row['bands'])}, {len(row['bands'])}, NULL, 0"
        yield f"C1LOD_Select({args}) == {row['actual']}"
    for row in results["override_cases"]:
        override = array(row["custom"]) if row["custom"] is not None else "NULL"
        args = f"{f32(row['distance'])}, {array([800, 1200, 0])}, 3, {override}, {f32(row['forced'])}"
        yield f"C1LOD_Select({args}) == {row['output']}"
    views = json.loads((EVIDENCE / "native-lod/original/lod_view.json").read_text())
    for x, y, scale, _bias, _recorded_bias, multiplier in views:
        args = ", ".join(map(f32, (x, y, scale)))
        yield f"C1LOD_ViewMultiplier({args}) == {f32(multiplier)}"


def main():
    tests = list(checks())
    statements = "\n".join(f"    REQUIRE({test});" for test in tests)
    source = f"""#include <stdio.h>
#include "cod1_actor_lod.h"
#define REQUIRE(test) do {{ if (!(test)) {{ fprintf(stderr, "line %d: %s\\n", __LINE__, #test); return 1; }} }} while (0)
int main(void) {{
{statements}
    return 0;
}}
"""
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)
        (work / "lod_selector.c").write_text(source, encoding="ascii")
        subprocess.run(
            ["cl", "/nologo", "/std:c11", "/O2", "/fp:precise", "/I" + str(ROOT / "src/renderer"), "lod_selector.c"],
            cwd=work, check=True,
        )
        subprocess.run([str(work / "lod_selector.exe")], cwd=work, check=True)
    print(f"PASS {len(tests)} port results match recorded retail x86 values.")


if __name__ == "__main__":
    main()
