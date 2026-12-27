/* Offline shots are queued from a completed CGAME view, after the stock
 * pregame command and the real GAME handoff. A +wait chain on the launch
 * line would block the menu's EXEC_APPEND and capture an opaque fade. */
#define RTC_BATCH_ROWS 256
typedef struct {
    char label[48],zone[2],anim[MAX_QPATH*2];
    int page,slot,cam,elapsed,solo,distance,angle,overlay,background,height;
} RTC_Shot;
static struct {
    RTC_Shot shot[RTC_BATCH_ROWS];
    int total,index,state,frame,stamp,serial,tga,exit,start;
} rtcBatch;

static int RTC_LoadPlan(void) {
    char *data,*line,*end;
    fileHandle_t file;
    int n,ok=0,i;
    const char header[]="#render_test_capture_v1\n";
    n=trap_FS_FOpenFile("render_test.plan",&file,FS_READ);
    if (n<0) return 0;
    data=n>0 && n<=65536?(char *)malloc(n+1):NULL;
    if (!data || trap_FS_ReadCount(data,n,file)!=n || n<=(int)sizeof(header) ||
        memcmp(data,header,sizeof(header)-1) || memchr(data,0,n)) goto done;
    data[n]=0; line=data+sizeof(header)-1;
    while (*line) {
        char extra[2],number[10][16];
        RTC_Shot *q;
        end=strchr(line,'\n');
        if (!end || end-line>=320 || rtcBatch.total>=RTC_BATCH_ROWS) goto done;
        *end=0;
        q=rtcBatch.shot+rtcBatch.total;
        if (sscanf(line,"%47s %1s %15s %15s %15s %15s %15s %15s %15s %15s %15s %15s %127s %1s",
           q->label,q->zone,number[0],number[1],number[2],number[3],number[4],number[5],
           number[6],number[7],number[8],number[9],q->anim,extra)!=13) goto done;
        if (!RT_BaseName(q->label) || RT_Zone(*q->zone)<0 ||
            !RT_SafeName(q->anim,sizeof(q->anim)-1)) goto done;
        for (i=0;i<rtcBatch.total;i++) if (!Q_stricmp(q->label,rtcBatch.shot[i].label)) goto done;
#define RTC_PARSE(field,k,lo,hi) if ((q->field=RT_Decimal(number[k],lo,hi,-9999))==-9999) goto done
        RTC_PARSE(page,0,-1,RT_NUM_PAGES-1);
        RTC_PARSE(slot,1,-1,RT_SLOTS-1);
        RTC_PARSE(cam,2,0,5);
        RTC_PARSE(elapsed,3,0,86400000);
        RTC_PARSE(solo,4,0,1);
        RTC_PARSE(distance,5,0,2800);
        RTC_PARSE(angle,6,-361,360);
        RTC_PARSE(overlay,7,0,1);
        RTC_PARSE(background,8,0,2);
        RTC_PARSE(height,9,-801,1400);
#undef RTC_PARSE
        if (!Q_stricmpn(q->anim,"view/",5) &&
            (RT_Zone(*q->zone)!=5 || q->page!=-1 || q->slot<0 || !RT_BaseName(q->anim+5))) goto done;
        if (!Q_stricmpn(q->anim,"link/",5) &&
            (RT_Zone(*q->zone)!=4 || q->page!=-1 || q->slot!=-1 ||
             (strcmp(q->anim+5,"1") && strcmp(q->anim+5,"2")))) goto done;
        if (!Q_stricmpn(q->anim,"vehicle/",8) &&
            (RT_Zone(*q->zone)!=4 || q->page!=-1 || q->slot!=-1 ||
             Q_stricmp(q->anim+8,"germanfordtruck"))) goto done;
        if (q->distance>0 && q->distance<64) goto done;
        ++rtcBatch.total;
        line=end+1;
    }
    ok=rtcBatch.total>0;
done:
    free(data); trap_FS_FCloseFile(file); return ok;
}
static void RTC_PlanBegin(void) {
    memset(&rtcBatch,0,sizeof(rtcBatch));
    if (RTC_Read("rt_batch",0,1,0)!=1) return;
    rtcBatch.exit=RTC_Read("rt_exit",0,1,0);
    rtcBatch.tga=RTC_Read("rt_tga",0,1,0);
    if (!RTC_LoadPlan()) {
        CG_Printf("[render_test] stage=batch reason=invalid-plan\n");
        rtcBatch.state=-1;
    } else {
        CG_Printf("[render_test] stage=batch rows=%d\n",rtcBatch.total);
        rtcBatch.state=1;
    }
}
static void RTC_Set(const char *name,int val) {
    trap_Cvar_Set(name,va("%d",val));
}
static void RTC_PlanApply(const RTC_Shot *q) {
    int view=!Q_stricmpn(q->anim,"view/",5);
    int link=!Q_stricmpn(q->anim,"link/",5);
    int vehicle=!Q_stricmpn(q->anim,"vehicle/",8);
    trap_Cvar_Set("rt_zone",q->zone);
    RTC_Set("rt_page",q->page); RTC_Set("rt_slot",q->slot);
    RTC_Set("rt_cam",q->cam); RTC_Set("rt_time",q->elapsed);
    RTC_Set("rt_solo",q->solo); RTC_Set("rt_distance",q->distance);
    RTC_Set("rt_angle",q->angle); RTC_Set("rt_overlay",q->overlay);
    RTC_Set("rt_bg",q->background); RTC_Set("rt_height",q->height);
    /* Keep diagnostic selectors out of the GAME rig XAnim field. */
    trap_Cvar_Set("rt_view",view?q->anim+5:"");
    trap_Cvar_Set("rt_link",link?q->anim+5:"0");
    trap_Cvar_Set("rt_vehicle",vehicle?"germanfordtruck":"");
    trap_Cvar_Set("rt_anim",view || link || vehicle || !strcmp(q->anim,"-")?"":q->anim);
    trap_Cvar_Set("rt_pick","");
    RTC_Set("rt_reset",RTC_Read("rt_reset",0,99000000,0)+1);
    rtcBatch.serial=rtc.serial;
    rtcBatch.frame=cg.clientFrame; rtcBatch.stamp=cg.time;
    rtcBatch.state=2;
    CG_Printf("[render_test] stage=select shot=%s zone=%s page=%d slot=%d time=%d\n",
              q->label,q->zone,q->page,q->slot,q->elapsed);
}
static void RTC_PlanFinish(int ok) {
    CG_Printf("[render_test] stage=complete captured=%d expected=%d ok=%d\n",
              rtcBatch.index,rtcBatch.total,ok);
    rtcBatch.state=0;
    trap_Cvar_Set("rt_batch","0");
    if (rtcBatch.exit) trap_SendConsoleCommand("quit\n");
}
static int RTC_CaptureSize(const RTC_Shot *q) {
    char path[100];
    fileHandle_t f;
    int len;
    Com_sprintf(path,sizeof(path),"screenshots/%s.%s",q->label,rtcBatch.tga?"tga":"jpg");
    len=trap_FS_FOpenFile(path,&f,FS_READ);
    if (len>=0) trap_FS_FCloseFile(f);
    return len;
}
#include "cg_cod1_render_scenario.inc"
static void RTC_Step(void) {
    RTC_Shot *q;
    if (rtcProbe.mode) { RTC_ProbeStep(); return; }
    if (!rtcBatch.state || !cg.snap) return;
    if (rtcBatch.state<0) { RTC_PlanFinish(0); return; }
    if (rtcBatch.index>=rtcBatch.total) { RTC_PlanFinish(1); return; }
    q=rtcBatch.shot+rtcBatch.index;
    if (!rtcBatch.start) rtcBatch.start=cg.time;
    if (rtcBatch.state==1) {
        if (cg.time-rtcBatch.start<500 || cgs.scrFadeAlphaCurrent>.001f ||
            cg.viewFade>.001f || cg_paused.integer) {
            if (cg.time-rtcBatch.start>12000) {
                CG_Printf("[render_test] stage=batch reason=fade alpha=%.3f view=%.3f\n",
                          cgs.scrFadeAlphaCurrent,cg.viewFade);
                RTC_PlanFinish(0);
            }
            return;
        }
        if (RTC_CaptureSize(q)>=0) {
            CG_Printf("[render_test] stage=batch reason=existing-file shot=%s\n",q->label);
            RTC_PlanFinish(0); return;
        }
        RTC_PlanApply(q);
    } else if (rtcBatch.state==2) {
        if (cg.time-rtcBatch.stamp>8000) {
            CG_Printf("[render_test] stage=batch reason=no-snapshot shot=%s\n",q->label);
            RTC_PlanFinish(0); return;
        }
        if ((!rtc.installedBsp && !rtc.fixedClock) || rtc.serial==rtcBatch.serial ||
            rtc.ready<5 || rtc.zone!=RT_Zone(*q->zone) ||
            rtc.page!=q->page || rtc.slot!=q->slot || rtc.elapsed!=q->elapsed ||
            cg.clientFrame-rtcBatch.frame<6 ||
            cg.time-rtcBatch.stamp<RTC_Read("rt_settle",350,6000,350)) return;
        trap_SendConsoleCommand(va("rt_capture %s%s\n",q->label,rtcBatch.tga?" tga":""));
        rtcBatch.frame=cg.clientFrame; rtcBatch.stamp=cg.time;
        rtcBatch.state=3;
    } else if (rtcBatch.state==3 && cg.clientFrame-rtcBatch.frame>=3) {
        if (RTC_CaptureSize(q)>18) {
            CG_Printf("[render_test] stage=saved shot=%s serial=%d tick=%d\n",q->label,
                      rtc.serial,cg.snap->serverTime);
            rtcBatch.index++; rtcBatch.state=1;
        } else if (cg.time-rtcBatch.stamp>5000) {
            CG_Printf("[render_test] stage=batch reason=no-capture shot=%s\n",q->label);
            RTC_PlanFinish(0);
        }
    }
}
