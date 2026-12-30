"""Replay recorded original LOD numbers on the x86 port without resources, graphics or a game.

Run in an x86 MSVC developer shell
    python tools/tests/run_render_lod_evidence.py --evidence <local docs/optimization/evidence> [--asan]
The fixtures are data only. Neither external executables nor their generators are needed.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import tempfile


HERE = Path(__file__).resolve()
ROOT = HERE.parents[2]
SRC = ROOT / "src"
RENDERER = SRC / "renderer"
ENGINE = "4ab9724df2d2f85d9eeaece6982b5856ab4bab4c227d1673704eecd0c2ff2ef9"
VIEW = ("native-lod/original/lod_view.json",
        "76b8c94053940cfdfe9a00809c5c16d97581ec5a9dd6579dd898abd778a6ffe6")
LOD = ("native-client-runtime/renderer/lod.json",
       "3d344de0ea5d2ece4bebbc74092c2c62c8d2ca61eefda63223813ded4c79d05c")
# native-client-runtime/renderer/lod_retail.py:112 fixes these three thresholds
# in all seven override_cases. Individual model_cases carry their own bands.
OVERRIDE_BANDS = (800, 1200, 0)
DEFAULT_VARS = (-1, 0, 0, 0)


def fixture(root, spec):
    rel, expected = spec
    path = root / rel
    if not path.is_file():
        raise SystemExit(f"missing LOD data {path} (use --evidence <docs/optimization/evidence>)")
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    actual = hashlib.sha256(raw).hexdigest()
    if actual != expected:
        raise SystemExit(f"unexpected SHA-256 for {path}: {actual}, expected {expected}")
    return json.loads(raw)


HARNESS = r"""
#if !defined(_M_IX86) || !defined(_MSC_VER)
#error MSVC x86 required
#endif
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <io.h>
#include <fcntl.h>
#include "tr_local.h"
#include "tr_cod1_world_float.h"
#include "tr_cod1_turret_actor.h"
#include "cod1_actor_lod.h"

refimport_t ri;
trGlobals_t tr;
static cvar_t enabled, scale, bias, high, medium, low, forced, report;
cvar_t *r_lodbias = &bias;
static cvar_t *getCvar(const char *name, const char *value, int flags) {
#define GET(n,v,x) if (!strcmp(name,n) && !strcmp(value,v)) return &x
    GET("r_cod1ActorLod","1",enabled);
    GET("r_cod1ActorLodScale","1",scale);
    GET("r_highLodDist","-1",high);
    GET("r_mediumLodDist","0",medium);
    GET("r_lowLodDist","0",low);
    GET("r_lodViewDist","0",forced);
    GET("r_cod1ActorLodReport","0",report);
#undef GET
    fprintf(stderr,"unexpected cvar %s=%s\n",name,value);
    exit(4);
}

static cod1TurretActorSubmission_t variant;
int R_CaptureCod1TurretActorLods(const cod1TurretActorRenderState_t *state, trRefEntity_t *out,
    const signed char levels[C1AA14_PARTS]) {
    out->cod1TurretActorSubmission = &variant;
    return 1;
}

/* Tap actual arguments. All arithmetic and level decisions stay in production code. */
static struct {
    int distances, selections, custom;
    float multiplier, bias, distance, thresholds[3], forced;
} observed;
static float tapDistance(const float *eye, const float *obj, float scale, float bias, float entityScale) {
    ++observed.distances;
    observed.multiplier = scale;
    observed.bias = bias;
    return C1LOD_Distance(eye,obj,scale,bias,entityScale);
}
static int tapSelect(float distance, const float *bands, unsigned count, const float *custom, float forced) {
    ++observed.selections;
    observed.distance = distance;
    observed.custom = custom != NULL;
    if (custom) memcpy(observed.thresholds, custom, sizeof observed.thresholds);
    observed.forced = forced;
    return C1LOD_Select(distance,bands,count,custom,forced);
}

#define C1LOD_Distance tapDistance
#define C1LOD_Select tapSelect
/* ACTOR_FRONTEND */
/* WORLD_FRONTEND */
#undef C1LOD_Distance
#undef C1LOD_Select

static unsigned bits(float value) {
    unsigned word;
    memcpy(&word, &value, sizeof word);
    return word;
}

static trRefEntity_t entity;
static c1aa14Resource_t resource;
static cod1TurretActorModel_t actor;
static cod1TurretActorSubmission_t submission;
static cod1WorldHeader_t worldHeader;
static model_t world;

static void wrappers(const float *bands, unsigned count, const float *vars) {
    cod1TurretActorSubmission_t *selected;
    unsigned i;
    int level;
    if (count < 1 || count > 3 || !R_Cod1ActorLodEnabled()) exit(5);
    high.value=vars[0]; medium.value=vars[1]; low.value=vars[2]; forced.value=vars[3];
    /* All declared levels are resident. No model loading, culling or draw submission. */
    resource.partCount = 1;
    actor.resource = &resource;
    world.numLods = count;
    for (i=0; i<3; ++i) {
        world.md3[i] = i<count ? (md3Header_t *)&worldHeader : NULL;
        worldHeader.distance[i] = resource.part[0].model.distance[i] = bands[i];
        resource.part[0].model.lod[i][0] = i<count ? 'm' : 0;
        if (i) resource.part[0].alternate[i-1].count = i<count;
    }
    for (i=0; i<2; ++i) {
        memset(&observed,0,sizeof observed);
        if (!i) {
            submission.variants = NULL;
            selected = R_ResolveActorLod(&entity, &submission, &actor);
            level = selected ? selected->levels[0] : -1;
        } else {
            level = R_Cod1WorldLOD(&entity,&world);
        }
        printf(" %d %d %d %u %u %u %d %u %u %u %u",
            level, observed.distances, observed.selections,
            bits(observed.multiplier), bits(observed.bias), bits(observed.distance),
            observed.custom, bits(observed.thresholds[0]), bits(observed.thresholds[1]),
            bits(observed.thresholds[2]), bits(observed.forced));
    }
}

int main(void) {
    float a[12];
    const float base[3] = {800,1200,0}, defaults[4] = {-1,0,0,0};
    ri.Cvar_Get = getCvar;
    enabled.integer = 1;
    R_InitCod1ActorLod();
    _setmode(_fileno(stdin), _O_BINARY);
    while (fread(a,sizeof a,1,stdin)==1) {
        switch ((int)a[0]) {
        case 0: /* view */
            tr.viewParms.fovX=a[1]; tr.viewParms.fovY=a[2]; scale.value=a[3]; bias.value=a[4];
            printf("%u",bits(C1LOD_ViewMultiplier(a[1],a[2],a[3])));
            wrappers(base,3,defaults);
            break;
        case 1: /* distance, including the original signed entity scalar */
            printf("%u",bits(C1LOD_Distance(a+1,a+4,a[7],a[8],a[9])));
            break;
        case 2: /* exact selector input from coincident origins and the recorded distance as bias */
            tr.viewParms.fovX=tr.viewParms.fovY=80; scale.value=1; bias.value=a[1];
            printf("%d",C1LOD_Select(a[1],a+3,(unsigned)a[2],a[6]>=0 ? a+6 : NULL,a[9]));
            if (a[2]>0) wrappers(a+3,(unsigned)a[2],a+6);
            break;
        case 3: /* live cvar setup, inspect the inputs at the selector boundary */
            tr.viewParms.fovX=tr.viewParms.fovY=80; scale.value=1; bias.value=900;
            printf("0");
            wrappers(base,3,a+1);
            break;
        default: return 6;
        }
        puts("");
    }
    return ferror(stdin) ? 7 : 0;
}
"""


def source():
    def section(name, start, end=None):
        code = (RENDERER / name).read_text(encoding="utf-8-sig")
        a = code.index(start)
        b = code.index(end, a) if end else a
        return code[a:code.index("\n}", b) + 2]

    actor = section("tr_cod1_turret_actor_frontend.inc", "static cvar_t *r_actorLod,",
                    "static cod1TurretActorSubmission_t *R_ResolveActorLod(")
    world = section("tr_mesh.c", "static int R_Cod1WorldLOD(")
    return HARNESS.replace("/* ACTOR_FRONTEND */", actor).replace("/* WORLD_FRONTEND */", world)


def cases(views, lod):
    for row in views:
        yield "view", row, [0, *row[:4]]
    for r in lod["distance_cases"]:
        yield "distance", r, [1, *r["view"], *r["origin"], r["multiplier"], r["bias"], r["scale"]]
    for r in lod["model_cases"]:
        bands = r["bands"]
        yield "model", r, [2, r["distance"], len(bands), *bands, *([0] * (3-len(bands))), *DEFAULT_VARS]
    for r in lod["override_cases"]:
        limits = DEFAULT_VARS[:3] if r["custom"] is None else r["custom"]
        yield "override", r, [2, r["distance"], 3, *OVERRIDE_BANDS, *limits, r["forced"]]
    for r in lod["cvar_setup_cases"]:
        yield "cvar-effective", r, [3, *r["cvars"]]
    # Secondary control, not a new original measurement. A negative forced
    # distance must have exactly the same effect as the recorded disabled value.
    r = next(r for r in lod["override_cases"] if not r["forced"] and r["custom"] is None)
    negative = next(r["cvars"][3] for r in lod["cvar_setup_cases"] if r["cvars"][3] < 0)
    yield "disabled-control", r, [2, r["distance"], 3, *OVERRIDE_BANDS, -1, 0, 0, negative]


def bits(x):
    return struct.unpack("<I", struct.pack("<f", x))[0]


def check(rows, result):
    lines = result.splitlines()
    if len(lines) != len(rows):
        raise SystemExit(f"short or extra output: got {len(lines)} for {len(rows)} inputs")
    count, misses, observed = Counter(), Counter(), Counter()
    for (kind, row, packet), line in zip(rows, lines):
        count[kind] += 1
        label = f"{kind}[{count[kind]}]"
        problems = []

        def expect(key, value, wanted):
            if value != wanted:
                problems.append(f"{key}={value} expected={wanted}")

        values = list(map(int, line.split()))
        direct = values.pop(0)
        if kind == "distance":
            expect("distance", direct, bits(row["output"]))
        elif kind == "view":
            expect("multiplier", direct, bits(row[5]))
        elif kind != "cvar-effective":
            expect("selector", direct, row.get("actual", row.get("output")))

        # The empty model exists only in the recorded selector fixture.
        if kind != "distance" and (kind != "model" or row["bands"]):
            if len(values) != 22:
                raise SystemExit(f"bad wrapper output {label}: {line}")
            for name in ("actor", "world"):
                level, nd, ns, mult, bias, dist, custom, x, y, z, force = values[:11]
                del values[:11]
                if kind == "view":
                    expect(name + ".distance_calls", nd, 1)
                    expect(name + ".multiplier", mult, bits(row[5]))
                    expect(name + ".bias", bias, bits(row[4]))
                elif kind == "cvar-effective":
                    expect(name + ".selector_calls", ns, 1)
                    expect(name + ".override", custom, row["override"])
                    if row["override"]:
                        observed[name + ".active_arrays"] += 1
                        expect(name + ".thresholds", [x, y, z], list(map(bits, row["global_thresholds"])))
                    # The recorded setup normalized nonpositive viewDist before selection.
                    expect(name + ".forced_distance", force, bits(row["forced_distance"]))
                else:
                    expect(name + ".level", level, row.get("actual", row.get("output")))
                    if kind != "disabled-control":
                        observed[name + ".recorded_levels"] += 1
                    # World early-outs at near LOD when the first band is unbounded.
                    bypass = name == "world" and kind == "model" and row["bands"][0] == 0
                    if bypass and not ns:
                        observed["world.zero_band_shortcut"] += 1
                    else:
                        expect(name + ".selector_calls", ns, 1)
                        expect(name + ".distance", dist, bits(row["distance"]))
        if values:
            raise SystemExit(f"unexpected wrapper output {label}: {line}")
        if problems:
            misses[kind] += 1
            print(f"{label} {row}: " + ", ".join(problems))
    print("numeric " + " ".join(f"{k}={n-misses[k]}/{n}" for k, n in count.items()))
    print("wrappers omit empty models; " +
          " ".join(f"{k}={n}" for k,n in sorted(observed.items())))
    print("raw disabled threshold arrays unobserved; visual frames and projected-radius paths untested")
    if misses:
        raise SystemExit(f"{sum(misses.values())} differing rows")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    views, lod = fixture(args.evidence, VIEW), fixture(args.evidence, LOD)
    if lod["engine_sha256"] != ENGINE:
        raise SystemExit("unrecognized LOD recording")
    overrides = ROOT / "tools/source-revisions/campaign/src/renderer"
    for unit in ("tr_mesh.c", "tr_cod1_turret_actor_frontend.inc", "cod1_actor_lod.h"):
        if (overrides / unit).exists():
            raise SystemExit(f"renderer source overlay {unit} needs review before numeric replay")
    rows = list(cases(views, lod))
    data = b"".join(struct.pack("<12f", *a, *([0] * (12-len(a)))) for _, _, a in rows)
    flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
    includes = (RENDERER, SRC / "game", SRC / "cgame", SRC)
    with tempfile.TemporaryDirectory(prefix="lod_numeric_") as work:
        path = Path(work)
        (path / "numeric.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", *flags,
                        "/DWIN32", "/D_WINDOWS", "/D_CRT_SECURE_NO_WARNINGS",
                        *["/I" + str(p) for p in includes], "/Gy", "numeric.c", str(SRC / "game/q_math.c"),
                        "/link", "/incremental:no", "/opt:ref"], check=True, cwd=path)
        out = subprocess.run([path / "numeric.exe"], cwd=path, input=data, stdout=subprocess.PIPE, check=True)
    print("x86", *flags, "engine fixture", ENGINE)
    check(rows, out.stdout.decode("ascii"))


if __name__ == "__main__":
    main()
