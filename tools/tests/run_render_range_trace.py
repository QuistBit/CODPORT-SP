"""Exercise the actual renderer diagnostic table with x86 front-end state."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]

SOURCE = r"""
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <stdarg.h>
#include "tr_local.h"
#include "tr_cod1_range_trace.h"
refimport_t ri;
trGlobals_t tr;
static cvar_t enabled,serial;
static char last[1024];
static int reports;
static cvar_t *get(const char *n,const char *d,int flags){
    assert(flags==CVAR_TEMP&&!strcmp(d,"0"));
    if(!strcmp(n,"rt_trace"))return &enabled;
    assert(!strcmp(n,"rt_serial"));return &serial;
}
void Q_strncpyz(char *dst,const char *src,int n){
    assert(strlen(src)<(size_t)n);strcpy(dst,src);
}
static void QDECL message(int level,const char *fmt,...){
    va_list ap;int count;
    assert(level==PRINT_ALL);
    va_start(ap,fmt);count=vsnprintf(last,sizeof(last),fmt,ap);va_end(ap);
    assert(count>0&&count<sizeof(last));reports++;
}
#include "tr_cod1_range_trace.inc"

int main(void){
    trRefEntity_t e={0};
    static shader_t palette[MAX_SHADERS];
    int i,old;
    ri.Cvar_Get=get;ri.Printf=message;
    tr.numShaders=MAX_SHADERS;
    for(i=0;i<MAX_SHADERS;i++){
        tr.shaders[i]=palette+i;
        sprintf(palette[i].name,"metal_%d",i);
    }
    tr.defaultShader=palette;palette[3].defaultShader=qtrue;
    e.e.hModel=12;e.e.entityNum=27;e.e.origin[1]=1.25f;e.e.axis[2][2]=1;
    R_RenderTestInit();
    R_RenderTestModel(&e,0,9,"surface");
    enabled.integer=1;
    R_RenderTestModel(&e,0,9,"surface");
    serial.integer=42;tr.viewParms.isPortal=qtrue;
    R_RenderTestModel(&e,0,9,"surface");
    tr.viewParms.isPortal=qfalse;
    R_RenderTestSurface(&e,0,0,NULL,9,"surface");
    R_RenderTestSurface(&e,MAX_GENTITIES,0,NULL,9,"surface");
    assert(!reports);
    for(i=0;i<MAX_SHADERS;i++){
        R_RenderTestModel(&e,1,i,"surface");
        assert(reports==i+1);
        assert(strstr(last,i==0||i==3?"default=1 ":"default=0 "));
        assert(strstr(last,"serial=42 levels=- ")&&strstr(last,"xyz=0.000,1.250,0.000"));
        assert(strstr(last,"up=0.0000,0.0000,1.0000"));
    }
    tr.refdef.time=999;
    for(i=MAX_SHADERS-1;i>=0;i--)R_RenderTestModel(&e,1,i,"surface");
    assert(reports==MAX_SHADERS);
    old=reports;
#define NEXT(op) do{op;assert(reports==++old);}while(0)
    tr.refdef.time=1000;
    NEXT(R_RenderTestModel(&e,1,7,"surface"));
    NEXT(R_RenderTestModel(&e,0,7,"surface"));
    e.e.hModel++;
    NEXT(R_RenderTestModel(&e,0,7,"surface"));
    serial.modificationCount++;
    NEXT(R_RenderTestModel(&e,0,7,"surface"));
    serial.integer++;
    NEXT(R_RenderTestModel(&e,0,7,"surface"));
    NEXT(R_RenderTestSurface(&e,27,0,"0,1,-1",7,"skeleton"));
    NEXT(R_RenderTestSurface(&e,27,0,"0,2,-1",7,"skeleton"));
    assert(strstr(last,"levels=0,2,-1")&&strstr(last,"shader=metal_7 "));
    R_RenderTestSurface(&e,27,0,"0,2,-1",7,"skeleton");
    NEXT(R_RenderTestSurface(&e,91,0,"0,2,-1",7,"skeleton"));
    NEXT(R_RenderTestSurface(&e,27,0,"0,2,-1",7,"skeleton"));
    NEXT(R_RenderTestModel(&e,0,-1,"frustum"));
    assert(strstr(last,"material=-1 route=frustum shader=- ")&&strstr(last,"default=-1 "));
    NEXT(R_RenderTestModel(&e,0,MAX_SHADERS,"bad-index"));
    assert(strstr(last,"shader=- "));
    NEXT(R_RenderTestModel(&e,-1,-1,"lod-culled"));
    NEXT(R_RenderTestModel(&e,0,9,"surface"));
    e.e.origin[2]=120;
    R_RenderTestModel(&e,0,9,"surface");assert(reports==old);
    tr.refdef.rdflags=RDF_COD1_RANGE_CLOCK;
    NEXT(R_RenderTestModel(&e,0,9,"surface"));
    e.e.origin[2]=.125f;
    NEXT(R_RenderTestModel(&e,0,9,"surface"));
    assert(strstr(last,"xyz=0.000,1.250,0.125 "));
    R_RenderTestModel(&e,0,9,"surface");assert(reports==old);
    e.e.axis[0][1]=1;
    NEXT(R_RenderTestModel(&e,0,9,"surface"));
    e.e.axis[2][0]=1;
    NEXT(R_RenderTestModel(&e,0,9,"surface"));
    tr.refdef.rdflags=0;enabled.integer=2;
    e.e.origin[1]=80;
    NEXT(R_RenderTestModel(&e,0,9,"surface"));
    serial.integer=0;
    R_RenderTestModel(&e,0,7,"surface");
    enabled.integer=0;serial.integer=100;
    R_RenderTestModel(&e,0,7,"surface");
    assert(reports==old);
    printf("distinct=%d duplicate=%d resets=%d bytes=%zu\n",
           MAX_SHADERS,MAX_SHADERS+1,reports-MAX_SHADERS,sizeof(r_renderReports));
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path/"trace.c").write_text(SOURCE, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/DWIN32", "/D_WINDOWS", "/D_CRT_SECURE_NO_WARNINGS",
                        "/I"+str(ROOT/"src/renderer"), "/Gy", "trace.c",
                        str(ROOT/"src/game/q_math.c"), "/link", "/opt:ref",
                        "/incremental:no"], check=True, cwd=path)
        subprocess.run([path/"trace.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
