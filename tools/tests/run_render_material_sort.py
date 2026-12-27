"""Check registration after RC_DRAW_SURFS with real sort pack, insert and unpack."""
import argparse
from run_render_material_common import ROOT, run_probe


def function(source, signature):
    start = source.index(signature)
    return source[start:source.index("\n}", start) + 2]


def source(root=ROOT):
    directory = root / "src/renderer"
    main = (directory / "tr_main.c").read_text("utf-8")
    shaders = (directory / "tr_shader.c").read_text("utf-8")
    return "\n".join((
        '#include "tr_local.h"',
        'trGlobals_t tr;',
        'backEndData_t *backEndData[SMP_FRAMES];',
        'int r_firstSceneDrawSurf;',
        function(main, "void R_AddDrawSurf( surfaceType_t *surface,"),
        function(main, "void R_DecomposeSort( unsigned sort,"),
        function(shaders, "static void SortNewShader( void ) {"),
        MAIN,
    ))


MAIN = r"""
static backEndData_t frame;
static shader_t material[12];
static int checks, badShader, badFields, badState;

static shader_t *add(float bucket) {
    shader_t *s = &material[tr.numShaders];
    tr.shaders[tr.numShaders++] = s;
    s->sort = bucket;
    SortNewShader();
    return s;
}

static void emit(int i) {
    tr.shiftedEntityNum = (i & (MAX_GENTITIES - 1)) << QSORT_ENTITYNUM_SHIFT;
    R_AddDrawSurf(NULL, &material[i & 3], (i + 17) & 31, (i + 2) & 3, (i >> 1) & 1);
}

static void verify(int start, int end) {
    int i, ent, fog, light, tess;
    shader_t *actual;
    for (i = start; i < end; i++) {
        unsigned key = frame.drawSurfs[i & DRAWSURF_MASK].sort;
        R_DecomposeSort(key, &ent, &actual, &fog, &light, &tess);
        badShader += actual != &material[i & 3];
        badFields += fog != ((i + 17) & 31) || light != ((i + 2) & 3) ||
                     tess != ((i >> 1) & 1) || ent != (i & (MAX_GENTITIES - 1));
        checks++;
    }
}

int main(void) {
    int i;
    unsigned marker = ~0u;
    add(1);
    add(2);
    add(3);
    add(4);
    tr.registered = qtrue;
    tr.smpFrame = 1;
    backEndData[1] = &frame;
    tr.refdef.drawSurfs = frame.drawSurfs;
    for (i = 0; i < 128; i++) emit(i);
    r_firstSceneDrawSurf = tr.refdef.numDrawSurfs;
    frame.drawSurfs[128].sort = marker;
    add(2.5f);
    verify(0, 128);
    badState += frame.drawSurfs[128].sort != marker;
    for (; i < 256; i++) emit(i);
    r_firstSceneDrawSurf = tr.refdef.numDrawSurfs;
    add(3);
    verify(0, 256);
    add(5);
    verify(0, 256);
    add(0);
    verify(0, 256);
    for (; i < MAX_DRAWSURFS + 16; i++) emit(i);
    r_firstSceneDrawSurf = tr.refdef.numDrawSurfs;
    frame.dlights[0].origin[0] = 1.0f;
    add(-1);
    verify(16, MAX_DRAWSURFS + 16);
    badState += frame.dlights[0].origin[0] != 1.0f;
    badState += r_firstSceneDrawSurf != MAX_DRAWSURFS + 16;
    badState += tr.refdef.numDrawSurfs != MAX_DRAWSURFS + 16;
    /* R_ToggleSmpFrame resets the queued prefix even when refdef persists. */
    r_firstSceneDrawSurf = 0;
    marker = frame.drawSurfs[0].sort;
    add(-2);
    badState += frame.drawSurfs[0].sort != marker;
    for (i = 0; i < tr.numShaders; i++)
        badState += tr.sortedShaders[i]->sortedIndex != i;
    printf("checked=%d wrong_shader=%d wrong_fields=%d wrong_state=%d\n",
           checks, badShader, badFields, badState);
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    result, = run_probe(source(), "renderer", args.asan)
    print(result)
    if not result.endswith("wrong_shader=0 wrong_fields=0 wrong_state=0"):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
