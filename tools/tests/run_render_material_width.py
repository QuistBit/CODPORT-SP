"""Check all legal shader and entity values, x86 sorting and the final insertion."""
import argparse
from run_render_material_common import ROOT, run_probe
from run_render_material_sort import source as late_source, MAIN

TEST = r"""
static backEndData_t frame;
static shader_t material[MAX_SHADERS];
static surfaceType_t ids[MAX_SHADERS];

int main(void) {
    int s, e, fog, light, tess, actualEntity, badShader=0, badFields=0, badSort=0, badLate=0;
    int badMarker=0;
    unsigned mask = 0;
    shader_t *actual;
    if (sizeof(drawSurf_t) != 8 || sizeof(unsigned) != 4) return 2;
    tr.registered = qtrue;
    backEndData[0] = &frame;
    tr.refdef.drawSurfs = frame.drawSurfs;
    for (s = 0; s < MAX_SHADERS; ++s) {
        material[s].sortedIndex = s;
        material[s].sort = (float)s;
        tr.shaders[s] = tr.sortedShaders[s] = &material[s];
    }
    for (s = 0; s < MAX_SHADERS; ++s) {
        tr.refdef.numDrawSurfs = 0;
        for (e = 0; e < MAX_GENTITIES; ++e) {
            unsigned key;
            tr.shiftedEntityNum = e << QSORT_ENTITYNUM_SHIFT;
            R_AddDrawSurf(&ids[s], &material[s], e & 31, (e >> 5) & 3, (e >> 7) & 1);
            key = frame.drawSurfs[e].sort;
            mask |= key;
            badMarker += key == ~0u;
            R_DecomposeSort(key, &actualEntity, &actual, &fog, &light, &tess);
            badShader += actual != &material[s];
            badFields += fog != (e & 31) || light != ((e >> 5) & 3) ||
                         tess != ((e >> 7) & 1) || actualEntity != e;
        }
    }

    /* Reverse the shader keys. The x86 sorter must keep the original pointers. */
    tr.refdef.numDrawSurfs = 0;
    for (s = MAX_SHADERS - 1; s >= 0; --s) {
        tr.shiftedEntityNum = ENTITYNUM_WORLD << QSORT_ENTITYNUM_SHIFT;
        R_AddDrawSurf(&ids[s], &material[s], 31, 3, 1);
    }
    qsortFast(frame.drawSurfs, MAX_SHADERS, sizeof(drawSurf_t));
    for (s = 0; s < MAX_SHADERS; s++)
        badSort += frame.drawSurfs[s].surface != &ids[s];

    tr.refdef.numDrawSurfs = 0;
    for (s = 0; s < MAX_SHADERS - 1; ++s)
        R_AddDrawSurf(&ids[s], &material[s], 31, 3, 1);
    r_firstSceneDrawSurf = tr.refdef.numDrawSurfs;
    tr.numShaders = MAX_SHADERS;
    material[MAX_SHADERS-1].sort = 1022.5f;
    SortNewShader();
    for (s = 0; s < MAX_SHADERS - 1; ++s) {
        R_DecomposeSort(frame.drawSurfs[s].sort, &actualEntity, &actual, &fog, &light, &tess);
        badLate += actual != &material[s] || actualEntity != ENTITYNUM_WORLD ||
                   fog != 31 || light != 3 || tess != 1;
    }
    printf("pairs=%u mask=%08x shader=%d fields=%d marker=%d order=%d late=%d\n",
           (unsigned)(MAX_SHADERS * MAX_GENTITIES), mask, badShader, badFields,
           badMarker, badSort, badLate);
    return 0;
}
"""


def source():
    main = (ROOT / "src/renderer/tr_main.c").read_text("utf-8")
    a = main.index("#define SWAP_DRAW_SURF(")
    b = main.index("\n}", main.index("void qsortFast(", a)) + 2
    return late_source().replace(MAIN, "\nrefimport_t ri;\n" + main[a:b] + "\n" + TEST)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    result, = run_probe(source(), "renderer", args.asan)
    print(result)
    if not result.endswith("shader=0 fields=0 marker=0 order=0 late=0"):
        raise SystemExit(1)
