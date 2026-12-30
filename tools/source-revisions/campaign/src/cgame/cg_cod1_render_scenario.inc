/* An opt-in local capture cannot be a launch-line chain of waits. Wait for
 * the ordinary pregame fade, then exercise the live (non-batch) view. No
 * filesystem or resource string can supply console commands. */
enum { RTC_PROBE_PICKUP=1, RTC_PROBE_CLOCK=2, RTC_PROBE_COUNT=6 };
static const char *const rtcProbeLabels[2][RTC_PROBE_COUNT]={
    {"d_world","d_hint","d_player","d_taken","d_ammo","d_ammoafter"},
    {"g_hold1","g_hold2","g_resume","g_time1","g_time2","g_time3"}
};
static struct {
    int mode,index,setup,saving,stamp,frame,weapon,serial;
    char subject[MAX_QPATH];
} rtcProbe;

static void RTC_ProbeFinish(const char *error) {
    CG_Printf("[render_test] stage=probe-end mode=%d name=%s captured=%d expected=%d reason=%s\n",
              rtcProbe.mode,rtcProbe.subject,rtcProbe.index,RTC_PROBE_COUNT,error?error:"complete");
    if (!rtcProbe.setup && RTC_Read("rt_scenario",0,2,0)==rtcProbe.mode)
        trap_Cvar_Set("rt_scenario","0");
    rtcProbe.mode=0;
    if (rtcBatch.exit) trap_SendConsoleCommand("quit\n");
}
static void RTC_ProbeBegin(void) {
    int i,mode=RTC_Read("rt_scenario",0,2,0);
    char subject[256];
    memset(&rtcProbe,0,sizeof(rtcProbe));
    if (!mode || rtcBatch.state || rtc.installedBsp) return;
    rtcBatch.exit=RTC_Read("rt_exit",0,1,0);
    rtcBatch.tga=RTC_Read("rt_tga",0,1,0);
    rtcProbe.mode=mode;
    if (mode==RTC_PROBE_PICKUP && !RTC_Read("sv_cheats",0,1,0)) {
        RTC_ProbeFinish("requires-spdevmap"); return;
    }
    trap_Cvar_VariableStringBuffer("rt_subject",subject,sizeof(subject));
    if (!*subject) Q_strncpyz(subject,mode==RTC_PROBE_PICKUP ?
                               "kar98k":"explosions/pathfinder_explosion",sizeof(subject));
    if (!RT_SafeName(subject,MAX_QPATH-1)) { RTC_ProbeFinish("invalid-subject"); return; }
    Q_strncpyz(rtcProbe.subject,subject,sizeof(rtcProbe.subject));
    for (i=0;i<RTC_PROBE_COUNT;i++) {
        char *label=rtcBatch.shot[i].label;
        Q_strncpyz(label,rtcProbeLabels[mode-1][i],sizeof(rtcBatch.shot[i].label));
        if (RTC_CaptureSize(rtcBatch.shot+i)>=0) { RTC_ProbeFinish("existing-file"); return; }
    }
    CG_Printf("[render_test] stage=probe-start mode=%d name=%s\n",mode,subject);
}
static void RTC_ProbeSelect(void) {
    int drop=rtcProbe.mode==RTC_PROBE_PICKUP;
    rtcProbe.serial=rtc.serial;
    trap_Cvar_Set("rt_vehicle",""); trap_Cvar_Set("rt_view","");
    trap_Cvar_Set("rt_anim",""); RTC_Set("rt_link",0);
    trap_Cvar_Set("rt_zone",drop?"D":"G");
    RTC_Set("rt_slot",-1); RTC_Set("rt_page",-1);
    RTC_Set("rt_drop",drop); RTC_Set("rt_solo",1); RTC_Set("rt_time",-1);
    RTC_Set("rt_pause",0); RTC_Set("rt_spin",0); RTC_Set("rt_overlay",0);
    RTC_Set("rt_cam",drop?5:1); RTC_Set("rt_height",drop?-62:95);
    RTC_Set("rt_distance",drop?96:560); RTC_Set("rt_angle",0);
    trap_Cvar_Set("rt_pick",rtcProbe.subject);
    RTC_Set("rt_reset",RTC_Read("rt_reset",0,99000000,0)+1);
}
static int RTC_ProbeSelected(int drop) {
    return rtc.serial!=rtcProbe.serial && rtc.ready>=5 && rtc.count==1 &&
           rtc.zone==(drop?3:6) && rtc.sample[0].zone==rtc.zone && !rtc.sample[0].rejected &&
           !Q_stricmp(rtc.sample[0].name,rtcProbe.subject) &&
           !strcmp(rtc.sample[0].kind,drop?"weapon":"fx");
}
static int RTC_ProbePickupReady(int index,int age) {
    static const int wait[RTC_PROBE_COUNT]={1250,1800,400,1250,1250,1150};
    RTC_Sample *s=rtc.sample;
    const entityState_t *e;
    int i,wp;
    if (age<wait[index] || !RTC_ProbeSelected(1) || strcmp(s->mode,"drop")) return 0;
    /* Capture failures as well as successes. Once a landing is recorded,
     * a failed activation must still leave usable player and ammo frames. */
    if (index && index!=4) return rtc.cam==(index==1?5:0);
    if (rtc.cam!=5 || s->id<0) return 0;
    for (i=0;i<cg.snap->numEntities;i++) {
        e=&cg.snap->entities[i];
        if (e->number!=s->id || e->eType!=ET_ITEM || e->pos.trType!=TR_STATIONARY ||
            e->modelindex<1 || e->modelindex>=bg_numItems ||
            bg_itemlist[e->modelindex].giType!=IT_WEAPON || e->otherEntityNum2!=1) continue;
        wp=bg_itemlist[e->modelindex].giTag;
        if (wp<=WP_NONE || wp>=WP_NUM_WEAPONS || !CW_WeaponDef(wp) ||
            (rtcProbe.weapon && wp!=rtcProbe.weapon)) return 0;
        rtcProbe.weapon=wp;
        return 1;
    }
    return 0;
}
static int RTC_ProbeClockReady(int index,int age) {
    if (!RTC_ProbeSelected(0) || !rtc.fxValid || rtc.fxWaiting) return 0;
    if (index<2) {
        if (rtc.fxMode!=1 || !rtc.fixedClock || age<(index?950:250)) return 0;
        return 1;
    }
    if (index==2) return !rtc.fixedClock && !rtc.fxMode && age>=500;
    return rtc.fxMode==2 && rtc.clockShot && age>=450 && rtc.elapsed==(index==4?850:100);
}
static void RTC_ProbeAdvance(void) {
    /* Only these fixed, local input sequences can be executed. A release
     * is queued together with its press, even if a map ends on that frame. */
    if (rtcProbe.mode==RTC_PROBE_PICKUP) {
        switch (rtcProbe.index) {
        case 1:trap_SendConsoleCommand("setviewpos -30 2048 24 0\nwait 5\ngoprone\n");break;
        case 2:RTC_Set("rt_cam",0);break;
        case 3:case 5:
            RTC_Set("rt_cam",0);
            trap_SendConsoleCommand("+activate\nwait 5\n-activate\n");break;
        case 4:RTC_ProbeSelect();break;
        }
    } else {
        if (rtcProbe.index==2) RTC_Set("rt_pause",0);
        if (rtcProbe.index>=3) RTC_Set("rt_time",rtcProbe.index==4?850:100);
    }
}
static void RTC_ProbeCapture(const char *label) {
    int w=rtcProbe.weapon,owned=0,a=-1,c=-1;
    playerState_t *ps=&cg.snap->ps;
    RTC_Sample *s=rtc.sample;
    if (w) {
        int clip=BG_FindClipForWeapon(w),ammo=BG_PlayerAmmoIndex(ps,w);
        owned=COM_BitCheck(ps->weapons,w)!=0;
        if ((unsigned)clip<MAX_WEAPONS) c=ps->ammoclip[clip];
        if ((unsigned)ammo<MAX_WEAPONS) a=ps->ammo[ammo];
    }
    CG_Printf("[render_test] stage=probe shot=%s serial=%d tick=%d time=%d camera=%d ent=%d "
              "seen=%d submitted=%d wp=%d owned=%d clip=%d reserve=%d held=%d select=%d "
              "hint=%d value=%d cursor=%d fx=%d fixed=%d\n",
              label,rtc.serial,cg.snap->serverTime,rtc.elapsed,rtc.cam,s->id,
              s->seen,s->submitted,w,owned,c,a,ps->weapon,cg.weaponSelect,
              ps->serverCursorHint,ps->serverCursorHintVal,cg.cursorHintIcon,rtc.fxMode,rtc.fixedClock);
    trap_SendConsoleCommand(va("rt_capture %s%s\n",label,rtcBatch.tga?" tga":""));
}
static void RTC_ProbeStep(void) {
    int age,index=rtcProbe.index;
    const RTC_Shot *q=rtcBatch.shot+index;
    if (!cg.snap) return;
    if (!rtcProbe.stamp) rtcProbe.stamp=cg.time;
    age=cg.time-rtcProbe.stamp;
    if (age>12000 || age<0) { RTC_ProbeFinish(rtcProbe.saving?"capture-timeout":"state-timeout"); return; }
    if (cgs.scrFadeAlphaCurrent>.001f || cg.viewFade>.001f || cg_paused.integer) return;
    if (!rtcProbe.setup) {
        if (age<500 || !rtc.serial) return;
        /* UI_BenchBatch reads the same one-shot request when opening
         * pregame and again before dispatching Start. Consume it only
         * on the first live view after the pause and fade. */
        if (RTC_Read("rt_scenario",0,2,0)!=rtcProbe.mode) {
            RTC_ProbeFinish("changed-scenario"); return;
        }
        trap_Cvar_Set("rt_scenario","0");
        RTC_ProbeSelect();
        rtcProbe.setup=1;
    } else if (rtcProbe.saving) {
        if (cg.clientFrame-rtcProbe.frame<3 || RTC_CaptureSize(q)<=18) return;
        if (++rtcProbe.index==RTC_PROBE_COUNT) { RTC_ProbeFinish(NULL); return; }
        rtcProbe.saving=0;
        RTC_ProbeAdvance();
    } else if (rtcProbe.mode==RTC_PROBE_CLOCK && rtcProbe.setup==1) {
        if (!RTC_ProbeSelected(0) || rtc.elapsed<250 || rtc.fxMode!=0) return;
        RTC_Set("rt_pause",1);
        rtcProbe.setup=2;
    } else {
        if (rtcProbe.mode==RTC_PROBE_PICKUP ? !RTC_ProbePickupReady(index,age)
                                             : !RTC_ProbeClockReady(index,age)) return;
        if (RTC_CaptureSize(q)>=0) { RTC_ProbeFinish("existing-file"); return; }
        RTC_ProbeCapture(q->label);
        rtcProbe.saving=1;
    }
    rtcProbe.stamp=cg.time;
    rtcProbe.frame=cg.clientFrame;
}
