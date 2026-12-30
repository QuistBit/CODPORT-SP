"""Synthetic exact-normal tests for a patched renderer. No retail inputs."""
import argparse
from pathlib import Path
import sys


def repo():
    for parent in Path(__file__).resolve().parents:
        if (parent / "tools/tests/run_render_material_common.py").is_file():
            return parent
    raise RuntimeError("Run from inside the SP repository")


PREFIX = r'''
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <float.h>
#if defined(_M_IX86) || defined(_M_X64) || defined(__SSE__)
#include <xmmintrin.h>
#endif
#ifndef M_PI
#define M_PI 3.14159265358979323846
#endif
#define CHECK(c) do{if(!(c)){fprintf(stderr,"%d %s\n",__LINE__,#c);exit(2);}}while(0)
'''

COUNT = r'''
static unsigned long long callsToOriginal;
static short countedNormal(const float *n){++callsToOriginal;return R_CV14Normal(n);}
#define R_CV14Normal countedNormal
'''

CASES = r'''
#undef R_CV14Normal
static unsigned long long requests;
static void verifyNormal(cv14NormalSlot *table,const float n[3]){
    short golden=R_CV14Normal(n);
    CHECK(golden==R_CV14NormalOnce(table,n));
    requests++;
}
static unsigned rng=12345;
static float axis(void){
    rng=rng*1664525u+1013904223u;
    return ((int)(rng>>16)-32768)*(1.0f/32768);
}
int main(void){
    cv14NormalBake a={0},b={0};
    cv14NormalSlot *t=R_CV14NormalSurface(&a);
    unsigned long long before;
    unsigned i,k;
    unsigned bits=0x80000000u;
    float plus[3]={-1.0f,0.0f,0.0f},minus[3]={-1.0f,0.0f,0.0f};
    float x[3]={1.0f,.3f,.4f},y[3]={.4f,-.5f,.6f},n[3];
    memcpy(minus+1,&bits,4);
    CHECK(!R_CV14NormalSurface(NULL));
    verifyNormal(NULL,plus);
    CHECK(callsToOriginal==1);
    /* The rendered sign of atan2 depends on the raw sign of y. */
    verifyNormal(t,plus);
    before=callsToOriginal;
    verifyNormal(t,plus);
    CHECK(callsToOriginal==before+!t);
    before=callsToOriginal;
    verifyNormal(t,minus);
    CHECK(callsToOriginal==before+1);
    before=callsToOriginal;
    verifyNormal(R_CV14NormalSurface(&b),plus);
    CHECK(callsToOriginal==before+1);
    if(t){
        CHECK(sizeof(*t)==16);
        verifyNormal(t,x);
        a.fp.mxcsr^=0x2000u;
        before=callsToOriginal;
        verifyNormal(R_CV14NormalSurface(&a),x);
        CHECK(callsToOriginal==before+1);
    }
#if CV14_NORMAL_TABLE==1
    before=callsToOriginal;
    verifyNormal(t,y);verifyNormal(t,x);
    CHECK(callsToOriginal==before+2);
#endif
#if defined(_M_IX86) || defined(_M_X64) || defined(__SSE__)
    {
        unsigned mode=_mm_getcsr();
        _mm_setcsr(mode|0x1f80u);
        CHECK(R_CV14NormalSurface(&a));
        /* Do not evaluate a conversion while a trap is unmasked. */
        _mm_setcsr(((mode|0x1f80u)&~0x80u)&~63u);
        CHECK(!R_CV14NormalSurface(&a));
        _mm_setcsr(mode);
    }
#endif
    for(i=0;i<120000;i++){
        if(!(i%299))t=R_CV14NormalSurface(i%2?&a:&b);
        for(k=0;k<3;k++)n[k]=axis();
        if(!(i%3))memcpy(n,plus,sizeof(n));
        if(!(i%19))n[1]=minus[1];
        if(!(i%71))memset(n,0,sizeof(n));
        if(!(i%173))n[2]=0.00001f;
        verifyNormal(t,n);
        verifyNormal(t,n);
    }
    printf("normal table slots=%u requests=%llu conversions=%llu\n",
           CV14_NORMAL_TABLE,requests,callsToOriginal);
    return 0;
}
'''


def source(text, collide):
    mode = text.index("typedef struct { unsigned x87,mxcsr; } cv14PoseFP;")
    reader = text.index("static int R_CV14PoseMode(", mode)
    first = text.index("static short R_CV14Normal(const float *n) {")
    split = text.index("/* Cache only the conversion to MD3", first)
    end = text.index("static qboolean R_LoadCod1ViewFrame(", split)
    body = text[split:end]
    if collide:
        size = next(line for line in body.splitlines() if line.startswith("#define CV14_NORMAL_TABLE "))
        body = body.replace(size, "#define CV14_NORMAL_TABLE 1")
    return "\n".join((PREFIX, text[mode:text.index("\n", mode)],
                      text[reader:text.index("/* Raw geometry", reader)],
                      text[first:split], COUNT, body, CASES))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("--source-only", action="store_true")
    args = parser.parse_args()
    root = repo()
    text = (root / "src/renderer/tr_cod1_viewmodel.h").read_text("utf8")
    sys.path.insert(0, str(root / "tools/tests"))
    from run_render_material_common import run_probe
    for collide in (False, True):
        code = source(text, collide)
        if args.source_only:
            print("Generated normal test", collide, len(code))
        else:
            print("\n".join(run_probe(code, "renderer", args.asan)))


if __name__ == "__main__":
    main()
