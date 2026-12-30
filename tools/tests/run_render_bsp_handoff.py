"""Test the CGAME handoff for world and inline brushes without running the client."""
import argparse
from run_render_material_common import ROOT, run_probe


PROBE = r"""
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <math.h>
#include "../game/bg_cod1_render_range.h"
#define MAX_QPATH 64
#define MAX_GENTITIES 2048
typedef float vec3_t[3];
typedef struct { int slot; } cgRenderTestView_t;
static struct { int state; } rtcBatch;
static const char *row;
static int refused;
static void trap_Cvar_VariableStringBuffer(const char *key,char *out,int n) {
    const char *value=!strcmp(key,"rt_count")?"1":row;
    assert(!strcmp(key,"rt_count") || !strcmp(key,"rt_row0"));
    assert(strlen(value)<(unsigned)n);
    strcpy(out,value);
}
static const char *va(const char *fmt,int i) {
    assert(!strcmp(fmt,"rt_row%d") && !i);
    return "rt_row0";
}
static void CG_Printf(const char *fmt,int i) {
    assert(!i && strstr(fmt,"invalid-handoff"));
    refused++;
}
/* SAMPLE */
/* PLAN */

static void check(int installed,const char *text,int expected) {
    row=text;
    refused=0;
    rtc.installedBsp=installed;
    RTC_Plan(rtc.serial+1);
    assert(rtc.count==expected && refused==!expected);
    assert(rtc.rowForEntity[138]==(expected && rtc.sample[0].id==138));
}
int main(void) {
    const char *door="138 1 220 7 0 inline script_brushmodel -1332 8240 48 maps/demo.bsp#*62";
    check(1,door,1);
    assert(rtc.sample[0].origin[1]==8240);
    check(1,"138 1 220 7 0 inline script_brushmodel -1264 8240 48 maps/demo.bsp#*62",1);
    check(1,"138 0 0 6 0 inline inline 0 -16384 0 maps/demo.bsp#*28",1);
    check(1,"-1 8 0 0 0 bsp world 0 0 32768 maps/demo.bsp",1);
    check(1,"138 1 0 0 0 inline script_brushmodel 1000090 0 -1000000 maps/demo.bsp#*1",1);
    check(1,"138 1 0 0 0 inline script_brushmodel 1000091 0 0 maps/demo.bsp#*1",0);
    check(1,"138 1 0 0 0 inline script_brushmodel 0 -1000001 0 maps/demo.bsp#*1",0);
    check(1,"138 0 0 0 0 inline inline 1000001 0 0 maps/demo.bsp#*1",0);
    check(1,"-1 8 0 0 0 bsp world 0 0 nan maps/demo.bsp",0);
    check(1,"-1 8 0 0 0 bsp world 0 0 inf maps/demo.bsp",0);
    check(1,"138 1 0 0 0 inline script_brushmodel 0 8240 0 ../bad",0);
    check(1,"138 1 0 0 0 xmodel model 0 8240 0 demo",0);
    check(0,door,0);
    check(0,"138 0 0 0 0 xmodel model 0 8192 0 demo",0);
    check(0,"138 0 0 0 0 xmodel model 0 -8191 0 demo",1);
    puts("PASS CGAME brush and world coordinates, non-finite, stale rows and range bounds");
    return 0;
}
"""


def source():
    path = ROOT / "tools/source-revisions/campaign/src/cgame/cg_cod1_render_test.inc"
    text = path.read_text("utf-8")
    sample = text[text.index("typedef struct {"):text.index('#include "cg_cod1_render_batch.inc"')]
    plan = text[text.index("static int RTC_PlanOrigin("):text.index("static void CG_RenderTestObserved(")]
    return PROBE.replace("/* SAMPLE */", sample).replace("/* PLAN */", plan)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    result, = run_probe(source(), "cgame", parser.parse_args().asan)
    if not result.startswith("PASS "):
        raise AssertionError(result)
    print(result)
