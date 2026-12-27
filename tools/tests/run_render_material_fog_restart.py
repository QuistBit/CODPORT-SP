"""GL_NV_fog_distance survives the renderer's vid_restart, even with a clean cvar."""
import argparse
from run_render_material_common import ROOT, run_probe

PROBE = r"""
#include <assert.h>
#include <stdio.h>
#include <string.h>
#define GL_EYE_PLANE_ABSOLUTE_NV 0x855C
#define GL_EYE_RADIAL_NV 0x855B
#define GL_EYE_PLANE 0x2502
#define qfalse 0
#ifdef _MSC_VER
#define Q_stricmp _stricmp
#else
#include <strings.h>
#define Q_stricmp strcasecmp
#endif
static struct { int NVFogAvailable, NVFogMode; } glConfig;
static struct { const char *string; int modified; } mode, *r_nv_fogdist_mode=&mode;
static int resets;
static void change(const char *name, const char *value){
    assert(!strcmp(name,"r_nv_fogdist_mode") && !strcmp(value,"GL_EYE_RADIAL_NV"));
    mode.string=value;
    resets++;
}
static struct { void (*Cvar_Set)(const char*,const char*); } ri={change};
static void begin(void) {
@CONTROL@
}
int main(void){
    static const char *names[]={"GL_EYE_RADIAL_NV","gl_eye_plane_absolute_nv","GL_EYE_PLANE","?"};
    static const int values[]={GL_EYE_RADIAL_NV,GL_EYE_PLANE_ABSOLUTE_NV,GL_EYE_PLANE,GL_EYE_RADIAL_NV};
    int i, pass;
    for(i=0;i<4;i++){
        mode.string=names[i]; mode.modified=1; resets=0;
        glConfig.NVFogAvailable=glConfig.NVFogMode=0;
        begin(); assert(mode.modified && !glConfig.NVFogMode && !resets);
        glConfig.NVFogAvailable=1;
        begin(); assert(!mode.modified && glConfig.NVFogMode==values[i] && resets==(i==3));
        for(pass=0;pass<4;pass++){
            glConfig.NVFogMode=0; /* GLW_InitExtensions on the next context. */
            begin(); assert(!mode.modified && glConfig.NVFogMode==values[i] && resets==(i==3));
            begin(); assert(glConfig.NVFogMode==values[i]);
        }
        mode.string="GL_EYE_PLANE"; mode.modified=1;
        begin(); assert(!mode.modified && glConfig.NVFogMode==GL_EYE_PLANE);
    }
    puts("PASS NV fog selection, 16 context resets, cvar edits, bad values and absent extension");
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    source = (ROOT / "src/renderer/tr_cmds.c").read_text(encoding="latin1")
    start = source.index("if ( glConfig.NVFogAvailable", source.index("// fog control"))
    code = source[start:source.index("\n\t}", start)+3]
    print(*run_probe(PROBE.replace("@CONTROL@", code), "renderer", args.asan))


if __name__ == "__main__":
    main()
