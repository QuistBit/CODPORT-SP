"""Pause and resume the regular CE scheduler on the range without advancing game FX.

Use the same installed effects and mark projector as the seek fixture. Hold
each sampled frame with the active client clock, including zero and long
frames. Compare actual polygon vertices, references and light submissions.
"""
import argparse
from pathlib import Path

import run_render_material_efx_mark_seek as marks
from run_render_material_common import archive_paths

DRIVER = r"""
static struct { int state,serial; } rtcBatch;
static int axisOverride;
static int RTC_Read(const char *key,int low,int high,int def) {
    if(!strcmp(key,"rt_fxaxis"))return axisOverride;
    return def;
}
"""
CHECKS = r"""
static int holds,observedFrames,heldBytes,released;
static ceLive previous[CE_LIVE];

static int pauseFrame(int id,int ms) {
    int i,k,delta,elapsed=0,all=active(),oldTrace=traces,casts=projectors;
    int countAtStart=ceState.spawned,plays=ceState.played;
    const int steps[]={0,7,50,1751};
    unsigned random=ceState.random;
    uint64_t serial=ceScriptSerial;
    int savedCompared=compared;
    RTC_Sample *s=rtc.sample;
    memcpy(previous,ceState.live,sizeof(previous));
    memset(&rtc,0,sizeof(rtc));
    rtc.serial=1;rtc.count=1;rtc.zone=6;rtc.elapsed=ms;rtc.fxRequest=-1;
    s->zone=6;strcpy(s->kind,"fx");s->asset=id;
    cg_renderTestActive=qtrue;axisOverride=0;
    CG_RenderTestFxFrame();
    CHECK(rtc.fxValid&&!rtc.fxMode);
    s->next=ms+4800;
    rtc.fixedClock=1;
    if(sizes[step])++observedFrames;
    for(k=0;k<4;k++){
        delta=steps[k];cg.time+=delta;elapsed+=delta;
        CG_RenderTestFxFrame();
        CHECK(ceState.held&&rtc.fxMode==1&&rtc.fxNoise==ms);
        CHECK(s->next==ms+4800+elapsed);
        RTC_Effect(s);
        stageMode=6;offset=0;
        polygons=lights=refs=marks=models=0;
        drawLive();
        stageMode=0;
        CHECK(!ceState.held&&!marks&&active()==all);
        CHECK(traceHash==hashNow[step]&&traces==oldTrace&&projectors==casts);
        CHECK(ceState.random==random&&ceScriptSerial==serial);
        CHECK(ceState.played==plays&&ceState.spawned==countAtStart);
        CHECK(offset==sizes[step]&&polygons==polygonsNow[step]&&refs==refsNow[step]&&lights==lightsNow[step]);
        for(i=0;i<CE_LIVE;i++){
            ceLive *l=ceState.live+i;
            ceLive *expect=previous+i;
            if(!l->used && !expect->used) continue;
            CHECK(l->used==expect->used);
            if(ceRangeLive(expect)){
                expect->start+=delta;expect->last+=delta;expect->emitTick+=delta;expect->end+=delta;
            }
            CHECK(!memcmp(l,expect,sizeof(*l)));
        }
        ++holds;
    }
    heldBytes+=compared-savedCompared;compared=savedCompared;
    rtc.fixedClock=0;rtc.elapsed+=50;cg.time+=50;
    CG_RenderTestFxFrame();
    CHECK(!rtc.fxMode&&rtc.fxValid&&!ceState.held&&s->next==ms+4800+elapsed);
    drawLive();
    for(i=0;i<CE_LIVE;i++){
        ceLive *l=ceState.live+i;
        if(!ceRangeLive(l) || !l->scheduled || l->start>cg.time)continue;
        CHECK(l->last==cg.time);
        ++released;
    }
    return 0;
}
static int transitions(void){
    RTC_Sample *s=rtc.sample;
    int i,id,spawns,seen=0;
    unsigned random;
    ceLive saved;
    CG_Cod1EfxShutdown();CG_Cod1EfxClear();world();
    id=CG_Cod1EfxScriptRegister(files[0].path,allow,NULL);CHECK(id);
    memset(&rtc,0,sizeof(rtc));rtc.count=1;rtc.serial=7;rtc.zone=6;
    rtc.elapsed=200;rtc.fxRequest=-1;
    s->zone=6;strcpy(s->kind,"fx");s->asset=id;VectorCopy(origin,s->origin);
    cg_renderTestActive=qtrue;
    CG_RenderTestFxFrame();RTC_Effect(s);
    CHECK(ceState.spawned && s->next==cg.time+4800 && s->submitted);
    for(i=0;i<CE_LIVE;i++)if(ceRangeLive(ceState.live+i)){saved=ceState.live[i];seen++;break;}
    CHECK(seen);
    /* A weapon or a mode 7 world attachment has a different owner. */
    ceState.live[CE_LIVE-1]=saved;ceState.live[CE_LIVE-1].muzzle=1;
    ceState.live[CE_LIVE-2]=saved;ceState.live[CE_LIVE-2].defId=++ceState.cacheCount;
    ceState.cache[ceState.cacheCount-1].mode=7;
    CG_Cod1EfxRangeHold(-1,15,0);CG_Cod1EfxRangeHold(1,-1,0);CG_Cod1EfxRangeHold(1,86400001,0);
    CHECK(!ceState.held);
    cgs.localServer=0;CG_Cod1EfxRangeHold(50,150,0);cgs.localServer=1;
    cgs.gametype=GT_FFA;CG_Cod1EfxRangeHold(50,150,0);cgs.gametype=GT_SINGLE_PLAYER;
    strcpy(cgs.mapname,"maps/pathfinder.bsp");CG_Cod1EfxRangeHold(50,150,0);
    strcpy(cgs.mapname,"maps/render_test.bsp");
    CHECK(!ceState.held && !memcmp(&saved,ceState.live+i,sizeof(saved)));
    cg.time+=50;CG_Cod1EfxRangeHold(50,150,0);
    CHECK(ceState.held&&ceState.live[i].start==saved.start+50);
    CHECK(ceState.live[CE_LIVE-1].start==saved.start&&ceState.live[CE_LIVE-2].start==saved.start);
    CG_Cod1EfxRangeClear();
    CHECK(!ceState.held&&!ceState.live[i].used&&ceState.live[CE_LIVE-1].used&&ceState.live[CE_LIVE-2].used);
    ceState.live[CE_LIVE-1].used=ceState.live[CE_LIVE-2].used=0;
    --ceState.cacheCount;
    rtc.fxRequest=175;spawns=ceState.spawned;
    CG_RenderTestFxFrame();RTC_Effect(s);
    CHECK(rtc.fxWaiting&&!rtc.fxValid&&ceState.spawned==spawns);
    rtc.elapsed=175;rtc.clockShot=rtc.serial;rtc.fixedClock=1;
    axisOverride=1;collision=1;
    CG_RenderTestFxFrame();RTC_Effect(s);
    CHECK(rtc.fxMode==2&&!rtc.fxWaiting&&s->submitted&&!strcmp(s->path,"efx-clock"));
    random=ceState.random;
    rtc.elapsed=0;rtc.fxRequest=0;cg.time+=50;
    CG_RenderTestFxFrame();RTC_Effect(s);
    CHECK(!s->submitted&&!strcmp(s->path,"efx-inactive"));
    rtc.elapsed=175;rtc.fxRequest=175;cg.time+=50;
    CG_RenderTestFxFrame();RTC_Effect(s);
    CHECK(s->submitted&&ceState.random==random&&ceState.spawned==spawns);
    axisOverride=2;CG_RenderTestFxFrame();RTC_Effect(s);CHECK(!s->submitted);
    rtc.fixedClock=rtc.clockShot=0;rtc.fxRequest=-1;
    CG_RenderTestFxFrame();RTC_Effect(s);
    CHECK(!rtc.fxMode&&ceState.spawned>spawns);
    rtcBatch.state=2;rtc.fixedClock=1;CG_RenderTestFxFrame();rtcBatch.state=0;
    CHECK(!rtc.fxMode&&!ceState.held);
    rtc.installedBsp=1;CG_RenderTestFxFrame();rtc.installedBsp=0;
    CHECK(!rtc.fxMode&&!ceState.held);
    CG_Cod1EfxClear();CG_InitMarkPolys();
    printf("holds=%d observed=%d frozenBytes=%d advancedAfterRelease=%d\n",holds,observedFrames,heldBytes,released);
    CHECK(holds&&observedFrames&&heldBytes&&released);
    return 0;
}
"""


def source(work, core):
    control = (work / "cg_cod1_render_test.inc").read_text(encoding="utf-8")
    fields = control[control.index("qboolean cg_renderTestActive;"):control.index("static int RTC_Read(")]
    clock = control[control.index("void CG_RenderTestFxFrame("):control.index("static int RTC_Material(")]
    insert = "static int reference(int id,int ms,int frame){"
    support = ('#include "../game/bg_cod1_render_range.h"\n#include "cg_cod1_render_test.h"\n'
               + fields + DRIVER + clock + CHECKS)
    assert core.count(insert) == 1
    core = core.replace(insert, support + "\n" + insert)
    core = core.replace("    if(polygons+lights+refs)++submitted;",
                        "    if(polygons+lights+refs)++submitted;\n"
                        "    if(collision==1){CHECK(!pauseFrame(id,ms));}")
    return core.replace("CHECK(!direction());", "CHECK(!direction());CHECK(!transitions());")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    source_args = parser.add_mutually_exclusive_group()
    source_args.add_argument("--main", type=Path)
    source_args.add_argument("--manifest", type=Path)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    result = marks.probe(marks.inputs(archive_paths(args)), args.asan, transform=source)
    print(result.stdout.decode("ascii", "replace"), end="")
    if result.returncode or b"holds=" not in result.stdout or b"rejected=0 " not in result.stdout:
        raise SystemExit(result.returncode or 1)
