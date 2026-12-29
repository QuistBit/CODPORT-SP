#include "../game/bg_cod1_render_range.h"
#include "cg_cod1_script_fx.h"

qboolean cg_renderTestActive;
int cg_actorDropTrace, cg_actorDropView;
static struct { int ent,item,model,frame,rest; unsigned mask; } abShot;
typedef struct {
    int id,zone,page,slot,rejected,grounded;
    char kind[20],mode[24],name[MAX_QPATH];
    vec3_t origin,observedOrigin,observedAngles;
    int seen,submitted,handle,asset,noted;
    double next;
    const char *path;
} RTC_Sample;
static struct {
    RTC_Sample sample[RT_MAX_ROWS];
    int rowForEntity[MAX_GENTITIES];
    int serial,count,zone,page,slot,cam,elapsed,trace,previousLog,ready;
    int drawingHud,hudSample,installedBsp;
    int fixedClock,clockShot;
    int fxChanged,fxMode,fxAge,fxNoise,fxValid,fxTick,fxWaiting,fxRequest,fxAxis;
    cgRenderTestView_t view;
} rtc;
static int RTC_Read(const char *key,int low,int high,int def) {
    char text[48];
    trap_Cvar_VariableStringBuffer(key,text,sizeof(text));
    return RT_Decimal(text,low,high,def);
}
#include "cg_cod1_render_batch.inc"

static const char *const rtcZoneNames[RT_ZONES]={
    "Static models","Motion & visibility","Characters","Weapons & items",
    "Vehicles","Skeleton & tags","Materials & FX","HUD & reticles","Light & LOD"
};
/* The GAME clock is sampled once per view. A seek starts an independent
 * shot on each new serial. A pause only suspends the current motion. */
qboolean CG_RenderTestClock(int *time,int *shot) {
    if (!cg_renderTestActive || !cg.snap || !rtc.fixedClock) return qfalse;
    *time=rtc.elapsed;
    *shot=rtc.clockShot;
    return qtrue;
}
void CG_RenderTestStop(void) {
    CG_ScriptTraceReset(0);
    cg_actorDropTrace=cg_actorDropView=0;
    cg.cod1ActorDropPlayback=qfalse;
    if (!cg_renderTestActive) return;
    CG_RenderTestRigsReset();
    memset(&rtc,0,sizeof(rtc));
    cg_renderTestActive=qfalse;
}
void CG_RenderTestStart(void) {
    char owner[MAX_QPATH],path[MAX_QPATH];
    CG_RenderTestStop();
    trap_Cvar_VariableStringBuffer("sv_rtMap",owner,sizeof(owner));
    Com_sprintf(path,sizeof(path),"maps/%s.bsp",owner);
    rtc.installedBsp=*owner && !strcmp(path,cgs.mapname);
    if(cgs.cod1MapEntities && cgs.gametype==GT_SINGLE_PLAYER && cgs.localServer &&
       RTC_Read("rt_trace",0,3,0)==3)
        CG_ScriptTraceReset(RTC_Read("rt_serial",1,999999,0));
    if(cgs.cod1MapEntities && cgs.gametype==GT_SINGLE_PLAYER && cgs.localServer &&
       !Q_stricmp(cgs.mapname,"maps/actor_benchmark.bsp")){
        cg_actorDropTrace=RTC_Read("ab_dropTrace",0,2,0);
        if(cg_actorDropTrace==2){
            if(!RTC_Read("ab_batch",0,1,0)||!RTC_Read("ab_exit",0,1,0))cg_actorDropTrace=1;
            else {
                memset(&abShot,0,sizeof(abShot));
                if(!rtc.installedBsp)cg_actorDropView=RTC_Read("ab_dropView",0,2,0);
                if(!rtc.installedBsp && !cg_actorDropView && RTC_Read("ab_dropUse",0,1,0) &&
                   RTC_Read("g_syncronousClients",0,1,0) && RTC_Read("ab_fixed",0,2,0)==1 &&
                   RTC_Read("ab_duration",0,600000,0)==20000 && RTC_Read("ab_seed",0,999999,0)==2003) {
                    char mode[32];
                    int count=RTC_Read("ab_count",0,32,0);
                    trap_Cvar_VariableStringBuffer("ab_case",mode,sizeof(mode));
                    cg.cod1ActorDropPlayback=(count==1&&!strcmp(mode,"damage"))||(count==2&&!strcmp(mode,"combat"));
                }
            }
        }
    }
    if (cgs.cod1MapEntities && cgs.gametype==GT_SINGLE_PLAYER && cgs.localServer &&
        (rtc.installedBsp || !Q_stricmp(cgs.mapname,"maps/render_test.bsp"))) {
        cg_renderTestActive=qtrue;
        RTC_PlanBegin();
        RTC_ProbeBegin();
        CG_Printf("[render_test] stage=client map=%s controls=rt\n",cgs.mapname);
    }
}
static void RTC_PrintHelp(void) {
    CG_Printf("rt zone A..I | page -1..N | next | prev | slot -1..7 | solo 0/1 | pick <name>\n");
    CG_Printf("rt cam 0..5 (0 walk) | distance 64..2800 | spin -360..360 | yaw -360..360 | turret 0/1 | drop 0/1 | fog 0/1\n");
    CG_Printf("rt anim <clip|off> | pause 0/1 | time <ms|-1> | overlay 0/1 | trace 0..2 | reset\n");
    CG_Printf("rt fxheight 1..1400 (G pages) | fxaxis 0 auto, 1 up, 2 horizontal\n");
    CG_Printf("rt link 0/1/2   E truck and crate: off, tag offset, keep world pose. Unlink at 3000 ms\n");
    CG_Printf("rt vehicle germanfordtruck/off   E spawnVehicle with an animated driver\n");
    CG_Printf("rt hud 0/1/2   H showcase slot 0 compass, 1..3 BAR, 4 frag, 5 arc, 6 FG42, 7 Springfield\n");
    CG_Printf("rt view <weapon|off>   F showcase slots 0 idle, 1 fire, 2 reload, 3 ADS fire, 4 bolt, 5 empty, 6 raise, 7 drop\n");
}
void CG_RenderTestControls(void) {
    static const char *const keys[]={"page","slot","solo","cam","distance","spin","yaw",
        "turret","drop","fog","pause","time","overlay","trace","hud","fx","fxheight","fxaxis","light","bg","height","angle"};
    char action[32],value[RT_LABEL_MAX],key[48];
    int i;
    if (!cg_renderTestActive) {
        CG_Printf("Load the diagnostic map with spmap render_test\n"); return;
    }
    trap_Argv(1,action,sizeof(action));
    trap_Argv(2,value,sizeof(value));
    if (!Q_stricmp(action,"zone") || !Q_stricmp(action,"reset") ||
        !Q_stricmp(action,"anim") || !Q_stricmp(action,"pick") ||
        !Q_stricmp(action,"next") || !Q_stricmp(action,"prev") || !Q_stricmp(action,"page")) {
        trap_Cvar_Set("rt_view","");
        trap_Cvar_Set("rt_link","0");
        trap_Cvar_Set("rt_vehicle","");
    }
    if (!Q_stricmp(action,"vehicle")) {
        int off=!Q_stricmp(value,"off");
        if (rtc.installedBsp || (!off && Q_stricmp(value,"germanfordtruck"))) {
            CG_Printf("rt vehicle germanfordtruck/off on render_test only\n"); return;
        }
        trap_Cvar_Set("rt_link","0");
        trap_Cvar_Set("rt_vehicle",off?"":"germanfordtruck");
        if (!off) {
            trap_Cvar_Set("rt_zone","E"); trap_Cvar_Set("rt_page","-1");
            trap_Cvar_Set("rt_slot","-1"); trap_Cvar_Set("rt_solo","1");
            trap_Cvar_Set("rt_pick",""); trap_Cvar_Set("rt_anim","");
            trap_Cvar_Set("rt_view",""); trap_Cvar_Set("rt_cam","1");
            trap_Cvar_Set("rt_distance","340"); trap_Cvar_Set("rt_height","63");
            trap_Cvar_Set("rt_angle","0");
        }
        trap_Cvar_Set("rt_reset",va("%d",RTC_Read("rt_reset",0,99000000,0)+1));
        return;
    }
    if (!Q_stricmp(action,"link")) {
        int mode=RT_Decimal(value,0,2,-1);
        if (mode<0 || rtc.installedBsp) { CG_Printf("rt link 0/1/2 on render_test only\n"); return; }
        if (mode) {
            trap_Cvar_Set("rt_zone","E"); trap_Cvar_Set("rt_page","-1");
            trap_Cvar_Set("rt_slot","-1"); trap_Cvar_Set("rt_solo","1");
            trap_Cvar_Set("rt_pick",""); trap_Cvar_Set("rt_anim","");
            trap_Cvar_Set("rt_view",""); trap_Cvar_Set("rt_cam","1");
        }
        trap_Cvar_Set("rt_vehicle","");
        trap_Cvar_Set("rt_link",va("%d",mode));
        trap_Cvar_Set("rt_reset",va("%d",RTC_Read("rt_reset",0,99000000,0)+1));
        return;
    }
    if (!Q_stricmp(action,"slot") || !Q_stricmp(action,"view")) {
        trap_Cvar_Set("rt_link","0");
        trap_Cvar_Set("rt_vehicle","");
    }
    if (!Q_stricmp(action,"view") && RT_BaseName(value)) {
        if (Q_stricmp(value,"off")) {
            trap_Cvar_Set("rt_anim","");
            if (RTC_Read("rt_slot",-1,7,-1)<0) trap_Cvar_Set("rt_slot","0");
            trap_Cvar_Set("rt_view",value);
        } else trap_Cvar_Set("rt_view","");
        return;
    }
    if (!Q_stricmp(action,"next") || !Q_stricmp(action,"prev")) {
        int n=RTC_Read("rt_pages",0,RT_NUM_PAGES,0);
        int page=RTC_Read("rt_page",-1,RT_NUM_PAGES-1,-1);
        page+=!Q_stricmp(action,"next")?1:-1;
        if (page>=n) page=-1;
        if (page< -1) page=n-1;
        trap_Cvar_Set("rt_page",va("%d",page)); trap_Cvar_Set("rt_slot","-1");
    } else if (!Q_stricmp(action,"zone") && RT_Zone(*value)>=0 && !value[1]) {
        trap_Cvar_Set("rt_zone",value);
        trap_Cvar_Set("rt_page","-1"); trap_Cvar_Set("rt_slot","-1");
        trap_Cvar_Set("rt_anim",""); trap_Cvar_Set("rt_cam","1");
    } else if (!Q_stricmp(action,"reset")) {
        for (i=0;i<(int)(sizeof(keys)/sizeof(*keys));i++) {
            Com_sprintf(key,sizeof(key),"rt_%s",keys[i]); trap_Cvar_Set(key,"");
        }
        trap_Cvar_Set("rt_zone","E"); trap_Cvar_Set("rt_anim","");
        trap_Cvar_Set("rt_pick",""); trap_Cvar_Set("rt_reset",va("%d",cg.time%10000000));
    } else if (!Q_stricmp(action,"pick") && RT_SafeName(value,MAX_QPATH-1)) {
        trap_Cvar_Set("rt_pick",value); trap_Cvar_Set("rt_cam","1"); trap_Cvar_Set("rt_anim","");
    } else if (!Q_stricmp(action,"anim") && RT_SafeName(value,MAX_QPATH*2-1)) {
        trap_Cvar_Set("rt_anim",!Q_stricmp(value,"off")?"":value);
    } else if (!Q_stricmp(action,"shot") && *value) {
        for (i=0;value[i];i++) if (!((value[i]>='a'&&value[i]<='z') ||
            (value[i]>='A'&&value[i]<='Z') || (value[i]>='0'&&value[i]<='9') ||
            value[i]=='-' || value[i]=='_')) break;
        if (value[i] || i>=48) { CG_Printf("rt shot <name>\n"); return; }
        trap_SendConsoleCommand(va("rt_capture %s\n",value));
    } else {
        for (i=0;i<(int)(sizeof(keys)/sizeof(*keys));i++) if (!Q_stricmp(action,keys[i])) {
            if (RT_Decimal(value,-360,86400000,-999)==-999) break;
            Com_sprintf(key,sizeof(key),"rt_%s",keys[i]);
            trap_Cvar_Set(key,value);
            if (!Q_stricmp(action,"pause") && !strcmp(value,"0")) trap_Cvar_Set("rt_time","-1");
            return;
        }
        RTC_PrintHelp();
    }
}
static int RTC_PlanOrigin(const RTC_Sample *s) {
    int i;
    /* Installed maps publish source coordinates, not range-grid positions.
     * Match RT_BspReadPose and the B mover's 90-unit sweep on X only. */
    if (rtc.installedBsp &&
        (((s->zone==0 || s->zone==1) && !strcmp(s->kind,"inline") &&
          !strcmp(s->mode,s->zone ? "script_brushmodel" : "inline")) ||
         (s->zone==8 && !strcmp(s->kind,"bsp") && !strcmp(s->mode,"world")))) {
        for (i=0;i<3;i++)
            if (!(fabs(s->origin[i])<=(s->zone==1 && i==0 ? 1000090 : 1000000))) return 0;
        return 1;
    }
    return fabs(s->origin[0])<8192 && fabs(s->origin[1])<8192 && fabs(s->origin[2])<8192;
}
static void RTC_Plan(int serial) {
    RTC_Sample prev[RT_MAX_ROWS];
    int i,j,n=RTC_Read("rt_count",0,RT_MAX_ROWS,0);
    int prior=rtc.count,oldFx=0,sameFx=0,newFx=0;
    for (i=0;i<prior;i++) if (rtc.sample[i].zone==6 && !strcmp(rtc.sample[i].kind,"fx")) oldFx++;
    memcpy(prev,rtc.sample,sizeof(prev));
    memset(rtc.rowForEntity,0,sizeof(rtc.rowForEntity));
    memset(rtc.sample,0,sizeof(rtc.sample));
    rtc.serial=serial; rtc.count=0; rtc.ready=0; rtc.hudSample=0;
    memset(&rtc.view,0,sizeof(rtc.view));
    for (i=0;i<n;i++) {
        char line[256];
        RTC_Sample *s=rtc.sample+rtc.count;
        trap_Cvar_VariableStringBuffer(va("rt_row%d",i),line,sizeof(line));
        if (sscanf(line,"%d %d %d %d %d %19s %23s %f %f %f %63[^\r\n]",
                   &s->id,&s->zone,&s->page,&s->slot,&s->rejected,s->kind,s->mode,
                   s->origin,s->origin+1,s->origin+2,s->name)!=11 ||
            s->zone<0 || s->zone>=RT_ZONES || s->slot<0 || s->slot>=RT_SLOTS ||
            s->id< -1 || s->id>=MAX_GENTITIES || !RT_SafeName(s->name,sizeof(s->name)-1) ||
            !RTC_PlanOrigin(s)) {
            CG_Printf("[render_test] stage=plan reason=invalid-handoff row=%d\n",i);
            memset(s,0,sizeof(*s)); continue;
        }
        if (s->id>=0) rtc.rowForEntity[s->id]=rtc.count+1;
        if (s->zone==6 && !strcmp(s->kind,"fx")) newFx++;
        for (j=0;j<prior;j++) {
            RTC_Sample *o=prev+j;
            if (o->slot==s->slot && o->zone==s->zone && o->page==s->page &&
                !strcmp(o->name,s->name) && !strcmp(o->kind,s->kind)) {
                s->asset=o->asset;
                if (s->zone==6 && !strcmp(s->kind,"fx") &&
                    !memcmp(s->origin,o->origin,sizeof(s->origin))) sameFx++;
                s->grounded=o->grounded;
                /* Every shot needs its own client receipt, even when two
                 * consecutive shots reference exactly the same material. */
                if (!rtcBatch.state) { s->next=o->next; s->noted=o->noted; }
                break;
            }
        }
        rtc.count++;
    }
    if (sameFx!=oldFx || sameFx!=newFx) rtc.fxChanged=1;
}
/* The command is consumed on a subsequent frame. A request is never
 * proof of a capture. The report pairs the actual backbuffer receipt with
 * that frame's CG and renderer records. No console waits or edits to player state. */
static void CG_ActorDropRequest(int ent,const char *mode,int list) {
    char label[48],path[MAX_QPATH];
    fileHandle_t file;
    int length;
    Com_sprintf(label,sizeof(label),"abdrop_%d_%s",ent,mode);
    Com_sprintf(path,sizeof(path),"screenshots/%s.jpg",label);
    length=trap_FS_FOpenFile(path,&file,FS_READ);
    if(length>=0){
        trap_FS_FCloseFile(file);
        CG_Printf("[ABDrop] stage=skip label=%s reason=existing-file\n",label);
        return;
    }
    CG_Printf("[ABDrop] stage=request label=%s frame=%d ent=%d\n",label,cg.time,ent);
    if(list)trap_SendConsoleCommand("entitylist\n");
    trap_SendConsoleCommand(va("rt_capture %s\n",label));
}
static void CG_ActorDropCapture(const entityState_t *es) {
    int still=es->pos.trType==TR_STATIONARY&&es->apos.trType==TR_STATIONARY;
    unsigned bit;
    if(!es->otherEntityNum2 || !es->modelindex2 || cg_paused.integer)return;
    if(!abShot.ent){
        abShot.ent=es->number;abShot.item=es->modelindex;abShot.model=es->modelindex2;
    }
    if(abShot.ent!=es->number || abShot.item!=es->modelindex || abShot.model!=es->modelindex2 ||
       (abShot.mask && cg.clientFrame-abShot.frame<3))return;
    if(es->pos.trType==TR_GRAVITY && !abShot.mask)bit=1u;
    else if(still && cgs.scrFadeAlphaCurrent<=.001f && cg.viewFade<=.001f){
        if(!(abShot.mask&2u)){bit=2u;abShot.rest=cg.time;}
        else if(!(abShot.mask&4u) && cg.time-abShot.rest>=1500)bit=4u;
        else return;
    }else return;
    abShot.mask|=bit;abShot.frame=cg.clientFrame;
    CG_ActorDropRequest(es->number,bit==1?"throw":bit==2?"ground":"late",bit==2u);
}
/* A server hint and an event have distinct jobs. Keep both observations
 * separate from the final, client-visible weapon selection. */
static void CG_ActorDropUse(const entityState_t *es,int handle) {
    const playerState_t *ps=&cg.snap->ps;
    int wp,old,clip,stock;
    const char *world;
    if(!(abShot.mask&4u)||abShot.item<=0||abShot.item>=bg_numItems)return;
    wp=bg_itemlist[abShot.item].giTag;
    if(wp<=WP_NONE||wp>=WP_NUM_WEAPONS||!CW_WeaponDef(wp))return;
    if(es->number==abShot.ent){
        if(!(abShot.mask&16u) && es->modelindex==abShot.item && es->modelindex2==abShot.model &&
           ps->serverCursorHint==HINT_WEAPON && ps->serverCursorHintVal==abShot.item &&
           !COM_BitCheck(ps->weapons,wp)){
            abShot.mask|=16u;
            CG_Printf("[ABDrop] stage=cursor tick=%d frame=%d ent=%d hint=%d value=%d active=%d wp=%d "
                      "serverAim=%.3f,%.3f predictedAim=%.3f,%.3f cameraAim=%.3f,%.3f\n",
                      cg.snap->serverTime,cg.time,es->number,ps->serverCursorHint,
                      ps->serverCursorHintVal,ps->weapon,wp,ps->viewangles[PITCH],ps->viewangles[YAW],
                      cg.predictedPlayerState.viewangles[PITCH],cg.predictedPlayerState.viewangles[YAW],
                      cg.refdefViewAngles[PITCH],cg.refdefViewAngles[YAW]);
            CG_ActorDropRequest(es->number,"hint",0);
        }
        return;
    }
    if(abShot.mask&32u || es->modelindex<=0 || es->modelindex>=bg_numItems ||
       bg_itemlist[es->modelindex].giType!=IT_WEAPON || es->pos.trType!=TR_STATIONARY ||
       es->apos.trType!=TR_STATIONARY || !COM_BitCheck(ps->weapons,wp) ||
       ps->weapon!=wp || ps->weaponstate!=WEAPON_READY || ps->weaponTime>0)return;
    old=bg_itemlist[es->modelindex].giTag;
    if(old<=WP_NONE || old>=WP_NUM_WEAPONS || !CW_WeaponDef(old) ||
       COM_BitCheck(ps->weapons,old))return;
    clip=BG_FindClipForWeapon(wp);stock=BG_PlayerAmmoIndex(ps,wp);
    if(clip<=0||clip>=MAX_WEAPONS||stock<=0||stock>=MAX_WEAPONS)return;
    world=CW_String(CW_WeaponDef(old),"worldModel");
    abShot.mask|=32u;
    CG_Printf("[ABDrop] stage=equipped tick=%d frame=%d ent=%d old=%d item=%d model=%d handle=%d "
              "defined=%s weapon=%d predicted=%d selected=%d clip=%d reserve=%d "
              "serverAim=%.3f,%.3f predictedAim=%.3f,%.3f cameraAim=%.3f,%.3f\n",
              cg.snap->serverTime,cg.time,es->number,old,es->modelindex,es->modelindex2,handle,
              world&&*world?world:"-",ps->weapon,cg.predictedPlayerState.weapon,cg.weaponSelect,
              ps->ammoclip[clip],ps->ammo[stock],ps->viewangles[PITCH],ps->viewangles[YAW],
              cg.predictedPlayerState.viewangles[PITCH],cg.predictedPlayerState.viewangles[YAW],
              cg.refdefViewAngles[PITCH],cg.refdefViewAngles[YAW]);
    CG_ActorDropRequest(es->number,"equip",1);
}


static void CG_RenderTestObserved(const centity_t *cent,const char *stage,int handle,int submitted) {
    int id=cent->currentState.number;
    RTC_Sample *s;
    if(cg_actorDropTrace && cg.snap && cent->currentState.eType==ET_ITEM){
        const entityState_t *es=&cent->currentState;
        const char *world=es->modelindex2>0&&es->modelindex2<MAX_MODELS ?
            CG_ConfigString(CS_MODELS+es->modelindex2):NULL;
        CG_Printf("[ABDrop] stage=client tick=%d frame=%d ent=%d item=%d model=%d marked=%d "
                  "start=%d move=%d still=%d route=%s handle=%d submitted=%d world=%s "
                  "base=%.3f,%.3f,%.3f xyz=%.3f,%.3f,%.3f fade=%.3f,%.3f\n",
                  cg.snap->serverTime,cg.time,id,es->modelindex,es->modelindex2,es->otherEntityNum2,
                  es->pos.trTime,es->pos.trType,
                  es->pos.trType==TR_STATIONARY&&es->apos.trType==TR_STATIONARY,
                  stage,handle,submitted,world&&*world?world:"-",
                  es->pos.trBase[0],es->pos.trBase[1],es->pos.trBase[2],
                  cent->lerpOrigin[0],cent->lerpOrigin[1],cent->lerpOrigin[2],cgs.scrFadeAlphaCurrent,cg.viewFade);
        if(cg_actorDropTrace==2 && submitted){
            CG_ActorDropCapture(es);
            if(cg.cod1ActorDropPlayback)CG_ActorDropUse(es,handle);
        }
        return;
    }
    if (id<0 || id>=MAX_GENTITIES || !rtc.rowForEntity[id]) return;
    s=rtc.sample+rtc.rowForEntity[id]-1;
    s->seen=1;
    VectorCopy(cent->lerpOrigin,s->observedOrigin);
    VectorCopy(cent->lerpAngles,s->observedAngles);
    s->path=stage;
    s->handle=handle;
    s->submitted=submitted;
}
/* Read a bounded definition name only on the F showcase. A manual slot
 * change does not necessarily advance the GAME handoff serial. */
static void RTC_SelectView(void) {
    char name[RT_LABEL_MAX]="";
    if (rtc.zone==5 && rtc.page==-1 && rtc.slot>=0)
        trap_Cvar_VariableStringBuffer("rt_view",name,sizeof(name));
    if (!RT_BaseName(name)) name[0]=0;
    if (rtc.view.slot==rtc.slot && !strcmp(rtc.view.name,name)) return;
    memset(&rtc.view,0,sizeof(rtc.view));
    rtc.view.slot=rtc.slot;
    Q_strncpyz(rtc.view.name,name,sizeof(rtc.view.name));
}
/* The projection and Native-2 submission must use the same shot. A new
 * plan name can already be visible while its snapshot is still pending. */
const cgRenderTestView_t *CG_RenderTestCurrentView(void) {
    if (!cg_renderTestActive || !cg.snap || !rtc.serial || !rtc.view.name[0]) return NULL;
    if (rtcBatch.state>=2 && rtc.serial==rtcBatch.serial) return NULL;
    return &rtc.view;
}
qboolean CG_RenderTestFirstPerson(void) {
    if (!cg_renderTestActive || !cg.snap || !rtc.serial || !rtc.view.name[0]) return qfalse;
    /* Keep the live gun out of pending or failed samples. */
    if (CG_RenderTestCurrentView()) CG_RenderTestViewPose(&rtc.view,rtc.elapsed);
    return qtrue;
}
void CG_RenderTestView(void) {
    char zone[8];
    int serial=RTC_Read("rt_serial",0,1000000000,0),i,seek;
    rtc.fixedClock=rtc.clockShot=0;
    if (!serial || !cg.snap) {
        rtc.cam=0;
        rtc.view.name[0]=0;
        return;
    }
    if (serial!=rtc.serial) RTC_Plan(serial);
    trap_Cvar_VariableStringBuffer("rt_zone",zone,sizeof(zone));
    rtc.zone=RT_Zone(*zone);
    if (rtc.zone<0) rtc.zone=4;
    rtc.page=RTC_Read("rt_page",-1,RT_NUM_PAGES-1,-1);
    rtc.slot=RTC_Read("rt_slot",-1,RT_SLOTS-1,-1);
    rtc.cam=RTC_Read("rt_cam",0,5,0);
    rtc.elapsed=RTC_Read("rt_clock",0,86400000,-1);
    seek=RTC_Read("rt_time",-1,86400000,-1);
    rtc.fxRequest=seek;
    if (rtc.elapsed<0) rtc.elapsed=0;
    else if (!rtc.installedBsp && (rtcBatch.state<2 || rtc.serial!=rtcBatch.serial)) {
        if (seek>=0 && seek==rtc.elapsed) {
            rtc.fixedClock=1;
            rtc.clockShot=rtc.serial;
        } else if (seek<0) rtc.fixedClock=RTC_Read("rt_pause",0,1,0);
    }
    rtc.trace=RTC_Read("rt_trace",0,2,0);
    RTC_SelectView();
    for (i=0;i<rtc.count;i++) {
        RTC_Sample *s=rtc.sample+i;
        s->seen=s->submitted=s->handle=0;
        s->path=NULL;
    }
}
static void RTC_CameraAt(const vec3_t center,const vec3_t angles,int dist) {
    vec3_t forward;
    AngleVectors(angles,forward,NULL,NULL);
    VectorMA(center,-(float)dist,forward,cg.refdef.vieworg);
    VectorCopy(angles,cg.refdefViewAngles);
    AnglesToAxis(angles,cg.refdef.viewaxis);
}
/* Follow only the submitted throw in this capture. Resolve from the current
 * snapshot on every view, before packet entities or model LOD are sampled.
 * No range clock, scripted camera, forced LOD or change to the player. */
static void RTC_DropCamera(void) {
    int i;
    const vec3_t angles={65,90,0};
    if(cg_actorDropTrace!=2 || !cg.snap || !abShot.ent || !(abShot.mask&1u))return;
    for(i=0;i<cg.snap->numEntities;++i){
        const entityState_t *es=cg.snap->entities+i;
        if(es->number!=abShot.ent)continue;
        if(es->eType!=ET_ITEM || es->modelindex!=abShot.item || es->modelindex2!=abShot.model ||
           !es->otherEntityNum2 || es->pos.trType!=TR_STATIONARY || es->apos.trType!=TR_STATIONARY)return;
        RTC_CameraAt(es->pos.trBase,angles,64);
        if(cg_actorDropView==2)cg.refdef.vieworg[0]+=28.0f;
        if(!(abShot.mask&8u)){
            abShot.mask|=8u;
            CG_Printf("[ABDrop] stage=view ent=%d tick=%d frame=%d target=%.3f,%.3f,%.3f "
                      "eye=%.3f,%.3f,%.3f angles=65,90,0 fov=%.3f,%.3f\n",
                      es->number,cg.snap->serverTime,cg.time,es->pos.trBase[0],es->pos.trBase[1],es->pos.trBase[2],
                      cg.refdef.vieworg[0],cg.refdef.vieworg[1],cg.refdef.vieworg[2],cg.refdef.fov_x,cg.refdef.fov_y);
        }
        return;
    }
}
/* Preserve the authored camera placement after the normal player transform.
 * The native ADS root is already part of the sampled tag_torso pose. */
void CG_RenderTestCamera(void) {
    vec3_t center,angles;
    int i,dist,height,yaw,hands=0;
    if(cg_actorDropView){RTC_DropCamera();return;}
    /* CG_CalcViewValues clears refdef before this hook. Flag the sky,
     * world and subsequent HUD, even when the camera is free. */
    if (rtc.fixedClock) cg.refdef.rdflags|=RDF_COD1_RANGE_CLOCK;
    if (!rtc.cam) return;
    if (rtc.installedBsp) {
        char data[160]; int owner;
        trap_Cvar_VariableStringBuffer("rt_bspView",data,sizeof(data));
        if (rtc.count==1 && sscanf(data,"%d %f %f %f %f %f %f",&owner,
                &center[0],&center[1],&center[2],&angles[0],&angles[1],&angles[2])==7 &&
                owner==rtc.serial) {
            VectorCopy(center,cg.refdef.vieworg);
            VectorCopy(angles,cg.refdefViewAngles);
            AnglesToAxis(angles,cg.refdef.viewaxis);
        }
        return;
    }
    RT_Center(rtc.zone,center);
    if (!rtc.view.name[0] && rtc.slot>=0) for (i=0;i<rtc.count;i++) {
        RTC_Sample *s=rtc.sample+i;
        if (s->zone==rtc.zone && s->slot==rtc.slot) {
            VectorCopy(s->origin,center);
            hands=!strcmp(s->mode,"rig") && !Q_stricmpn(s->name,"viewmodel_",10);
            break;
        }
    }
    height=rtc.zone==4?(rtc.slot>=0?55:132):rtc.zone==6?90:42;
    if (rtc.zone==5 && rtc.page<0 && (rtc.slot<0 || rtc.view.name[0])) height=249;
    if (hands) height=0;
    center[2]+=RTC_Read("rt_height",-800,1400,height);
    dist=rtc.zone==4?850:rtc.zone==1?710:rtc.zone==6?720:rtc.zone==8?850:470;
    if (rtc.zone==5) dist=810;
    if (rtc.page>=0) dist=rtc.zone==4?1000:685;
    if (!rtc.view.name[0] && rtc.slot>=0) dist=rtc.zone==4?350:rtc.zone==3?90:155;
    if (hands) dist=74;
    dist=RTC_Read("rt_distance",64,2800,dist);
    yaw=rtc.cam==2?90:rtc.cam==3?180:rtc.cam==4?-45:0;
    VectorSet(angles,rtc.cam==5?65:rtc.cam==4?22:5,RTC_Read("rt_angle",-360,360,yaw),0);
    RTC_CameraAt(center,angles,dist);
}

int CG_Cod1RenderTestInG(void) {
    return cg_renderTestActive && rtc.zone==6;
}
/* A clocked seek constructs one reproducible shot. Pause without a
 * seek instead holds the live particles, including the latest emission
 * and its random choices. The render clock never replaces cg.time. */
void CG_RenderTestFxFrame(void) {
    int i,delta=0,mode,reset,axis;
    if (!cg_renderTestActive || rtc.installedBsp || rtcBatch.state ||
        !rtc.serial || !cg.snap) return;
    if (rtc.fxValid && cg.time>=rtc.fxTick && rtc.fxTick>=0)
        delta=cg.time-rtc.fxTick;
    /* During a pending seek GAME still owns the previous clock. Do not
     * stamp that previous value as the requested frame. */
    rtc.fxWaiting=rtc.fxRequest>=0 && (!rtc.fixedClock || !rtc.clockShot);
    if (rtc.fxWaiting) {
        if (rtc.fxValid) CG_Cod1EfxRangeClear();
        rtc.fxValid=0;
        return;
    }
    axis=RTC_Read("rt_fxaxis",0,2,0);
    reset=axis!=rtc.fxAxis || rtc.fxChanged || !rtc.fxValid || cg.time<rtc.fxTick;
    mode=0;
    if (rtc.fixedClock) {
        if (rtc.clockShot || reset || rtc.fxMode==2) mode=2;
        else mode=1;
    }
    if (reset || (mode==2)!=(rtc.fxMode==2)) {
        if (rtc.fxValid) CG_Cod1EfxRangeClear();
        for (i=0;i<rtc.count;i++) {
            RTC_Sample *s=rtc.sample+i;
            if (s->zone==6 && !strcmp(s->kind,"fx")) s->next=s->noted=0;
        }
    }
    if (mode==1) {
        if (rtc.fxMode!=1) rtc.fxNoise=rtc.fxTick;
        CG_Cod1EfxRangeHold(delta,rtc.elapsed,rtc.fxNoise);
        for (i=0;i<rtc.count;i++) {
            RTC_Sample *s=rtc.sample+i;
            if (s->zone==6 && !strcmp(s->kind,"fx") && s->next)
                s->next+=delta;
        }
    }
    if (mode==2 && (rtc.fxMode!=mode || rtc.fxAge!=rtc.elapsed)) {
        for (i=0;i<rtc.count;i++) if (rtc.sample[i].zone==6 &&
            !strcmp(rtc.sample[i].kind,"fx")) rtc.sample[i].noted=0;
    }
    rtc.fxAxis=axis;rtc.fxMode=mode;rtc.fxAge=rtc.elapsed;
    rtc.fxChanged=0;rtc.fxTick=cg.time;rtc.fxValid=1;
}
static int RTC_FxAllowed(void *user) {
    return cg_renderTestActive && cg.snap && user && *(const int *)user==rtc.serial;
}
static void RTC_Info(RTC_Sample *s,const char *path,int accepted) {
    if (!s->noted) {
        CG_Printf("[render_test] stage=client zone=%c page=%d slot=%d kind=%s route=%s handle=%d accepted=%d name=%s\n",
                  'A'+s->zone,s->page,s->slot,s->kind,path,s->asset,accepted,s->name);
        s->noted=1;
    }
    s->path=path; s->submitted=accepted; s->handle=s->asset;
}
static void RTC_Effect(RTC_Sample *s) {
    int serial=rtc.serial,axis,directed;
    float up[3]={0,0,1};
    char path[MAX_QPATH];
    if (!s->asset) {
        if (strlen(s->name)+8>=sizeof(path)) s->asset=-1;
        else {
            Com_sprintf(path,sizeof(path),"fx/%s.efx",s->name);
            s->asset=CG_Cod1EfxScriptRegister(path,RTC_FxAllowed,&serial);
            if (s->asset<=0) s->asset=-1;
            else s->grounded=!strncmp(s->name,"impacts/",8) || CG_Cod1EfxRangeGrounded(s->asset);
        }
    }
    if (s->asset<0) { RTC_Info(s,"efx-register",0); return; }
    axis=RTC_Read("rt_fxaxis",0,2,0);
    directed=axis==1 || (!axis && s->grounded);
    if (!rtcBatch.state && (rtc.fxWaiting || rtc.fxMode==1)) return;
    if (rtcBatch.state || rtc.fxMode==2) {
        int live,age=rtcBatch.state?RTC_Read("rt_time",-1,86400000,-1):rtc.elapsed;
        if (rtcBatch.state && (rtcBatch.state<2 || rtc.serial==rtcBatch.serial || age<0 ||
            age!=rtc.elapsed || rtc.zone!=s->zone || rtc.page!=s->page)) return;
        live=CG_Cod1EfxRangeSample(s->asset,s->origin,directed,
                                  up,RTC_FxAllowed,&serial,age);
        if (!RTC_FxAllowed(&serial)) return;
        if (rtc.trace && s->zone==6 && !s->noted)
            CG_Printf("[render_test] stage=efx-solids zone=G serial=%d page=%d slot=%d solids=%d snap=%d next=%d message=%d\n",
                      serial,s->page,s->slot,CG_Cod1RenderTestSolidCount(),cg.snap->serverTime,
                      cg.nextSnap ? cg.nextSnap->serverTime : -1,cgs.processedSnapshotNum);
        if (!s->noted)
            CG_Printf("[render_test] stage=efx-clock serial=%d page=%d slot=%d age=%d live=%d name=%s up=%d z=%.2f\n",
                      serial,s->page,s->slot,age,live,s->name,directed,s->origin[2]);
        RTC_Info(s,live>0?"efx-clock":live==0?"efx-inactive":
                   live==-1?"efx-live-only":"efx-cancel",live>0);
        return;
    }
    if (!s->next || cg.time>=s->next) {
        int ok=CG_Cod1EfxScriptPlay(s->asset,s->origin,directed,up,RTC_FxAllowed,&serial);
        s->next=(double)cg.time+RTC_Read("rt_fx",500,60000,4800);
        RTC_Info(s,ok?"efx":"efx-play",ok);
    }
}
static int RTC_Material(RTC_Sample *s,int hud) {
    if (!s->asset) {
        s->asset=hud?trap_R_RegisterShaderNoMip(s->name):trap_R_RegisterShader(s->name);
        if (!s->asset) s->asset=-1;
    }
    if (s->asset<0) { RTC_Info(s,"shader-register",0); return 0; }
    return 1;
}
static void RTC_Panel(RTC_Sample *s) {
    polyVert_t v[4];
    int i;
    if (!RTC_Material(s,0)) return;
    for (i=0;i<4;i++) {
        int right=i==1 || i==2,top=i<2;
        VectorCopy(s->origin,v[i].xyz);
        v[i].xyz[1]+=right?-74:74; v[i].xyz[2]+=top?161:13;
        v[i].st[0]=(float)right; v[i].st[1]=(float)!top;
        memset(v[i].modulate,255,sizeof(v[i].modulate));
    }
    trap_R_AddPolyToScene(s->asset,4,v);
    RTC_Info(s,"world-poly",1);
}
void CG_RenderTestScene(void) {
    int i,j,seen=0,draw=0,expected=0;
    int log=rtc.trace && (rtc.ready==4 || cg.time>=rtc.previousLog+1000);
    if (!rtc.serial || !cg.snap) return;
    if (log) rtc.previousLog=cg.time;
    for (i=0;i<rtc.count;i++) {
        RTC_Sample *s=rtc.sample+i;
        if (s->rejected) continue;
        if (rtc.view.name[0] && s->zone==5 && s->page<0) continue;
        if (s->id>=0) {
            int snapshot=0;
            expected++; seen+=s->seen; draw+=s->submitted;
            if (!log) continue;
            for (j=0;j<cg.snap->numEntities;j++)
                if (cg.snap->entities[j].number==s->id) { snapshot=1; break; }
            CG_Printf("[render_test] stage=client zone=%c page=%d slot=%d ent=%d tick=%d snapshot=%d received=%d route=%s handle=%d submitted=%d name=%s "
                      "serial=%d xyz=%.3f,%.3f,%.3f angles=%.3f,%.3f,%.3f\n",
                      'A'+s->zone,s->page,s->slot,s->id,cg.snap->serverTime,snapshot,s->seen,
                      s->path?s->path:snapshot?"filtered":"absent",s->handle,s->submitted,s->name,rtc.serial,
                      s->observedOrigin[0],s->observedOrigin[1],s->observedOrigin[2],
                      s->observedAngles[0],s->observedAngles[1],s->observedAngles[2]);
            continue;
        }
        if (!strcmp(s->kind,"light")) {
            if (RTC_Read("rt_light",0,1,1)) {
                vec3_t p;
                VectorCopy(s->origin,p); p[1]+=156*sinf(.002f*rtc.elapsed);
                trap_R_AddLightToScene(p,300,1,.48f,.19f,0); RTC_Info(s,"dlight",1);
            }
        } else if (!strcmp(s->kind,"fx")) {
            if (!rtcBatch.state || s->zone==rtc.zone) RTC_Effect(s);
        }
        else if ((!strcmp(s->kind,"shader")||!strcmp(s->kind,"image")) && strcmp(s->mode,"hud"))
            RTC_Panel(s);
    }
    if (!rtc.ready || log) {
        int fog=0;
#if defined(COD1_DIRECT_FOG_WIP) && COD1_DIRECT_FOG_WIP
        fog=CG_Cod1DirectFogActive() && RTC_Read("r_wolffog",0,1,0);
#endif
        CG_Printf("[render_test] stage=frame serial=%d tick=%d time=%d expected=%d seen=%d submitted=%d camera=%d fog=%d origin=%.1f,%.1f,%.1f angles=%.1f,%.1f,%.1f shaderClock=%d traceVersion=2\n",
                  rtc.serial,cg.snap->serverTime,rtc.elapsed,expected,seen,draw,rtc.cam,fog,
                  cg.refdef.vieworg[0],cg.refdef.vieworg[1],cg.refdef.vieworg[2],
                  cg.refdefViewAngles[0],cg.refdefViewAngles[1],cg.refdefViewAngles[2],
                  rtc.fixedClock ? rtc.elapsed : cg.time);
    }
    if (rtc.ready<100) rtc.ready++;
}

/* Screen measurements use a 480-high virtual viewport with square pixels.
 * The two halves behind every HUD sample make lost alpha easy to spot. */
static void RTC_Quad(float x,float y,float w,float h,const float *tint,int shader) {
    float scale=cgs.glconfig.vidHeight/480.0f;
    trap_R_SetColor(tint);
    trap_R_DrawStretchPic(x*scale,y*scale,w*scale,h*scale,0,0,1,1,shader);
    trap_R_SetColor(NULL);
}
static void RTC_Rect(float x,float y,float w,float h,const float *color) {
    RTC_Quad(x,y,w,h,color,cgs.media.whiteShader);
}
static void RTC_Hud(float width) {
    int i,solo=RTC_Read("rt_solo",0,1,0) && rtc.slot>=0;
    const vec4_t light={.86f,.86f,.84f,1},dark={.06f,.065f,.07f,1};
    const int bg=RTC_Read("rt_bg",0,2,0);
    for (i=0;i<rtc.count;i++) {
        RTC_Sample *s=rtc.sample+i;
        float size=solo?254.0f:108.0f;
        float x=solo?(width-size)*.5f:(width*.5f-246)+(s->slot%4)*128;
        float y=solo?98.0f:82.0f+(s->slot/4)*164;
        if (s->zone!=7 || strcmp(s->mode,"hud") || s->rejected) continue;
        RTC_Rect(x,y,size*.5f,size,bg==2?dark:light);
        RTC_Rect(x+size*.5f,y,size*.5f,size,bg==1?light:dark);
        if (RTC_Material(s,1)) {
            RTC_Quad(x+6,y+6,size-12,size-12,NULL,s->asset);
            RTC_Info(s,"hud",1);
        }
        if (RTC_Read("rt_overlay",0,1,1)) {
            const char *part=strrchr(s->name,'/');
            char label[32];
            Com_sprintf(label,sizeof(label),"%d  %.20s",s->slot,part?part+1:s->name);
            RTC_Rect(x,y+size,size,20,dark);
            CG_RenderTestLabel(x+4,y+size+14,label,.195f);
        }
    }
}
void CG_RenderTestOverlay(void) {
    float width;
    int zone,focus=-1,i;
    const char *hudLabel=NULL;
    char line[256];
    const vec4_t dark={.025f,.043f,.053f,.88f},gold={.85f,.63f,.24f,1};
    RTC_Step();
    if (!rtc.serial || !cg.snap || !cgs.glconfig.vidHeight) return;
    width=480.0f*cgs.glconfig.vidWidth/cgs.glconfig.vidHeight;
    zone=rtc.zone;
    if (!rtc.cam) {
        int a=(int)floor((cg.refdef.vieworg[0]+3072)/2048);
        int b=(int)floor((3072-cg.refdef.vieworg[1])/2048);
        if (a>=0 && a<3 && b>=0 && b<3) zone=3*a+b;
    }
    if (zone==7) {
        int mode=RTC_Read("rt_hud",0,2,1);
        if (mode==2 && rtc.page<0) {
            const vec4_t light={.86f,.86f,.84f,1},shade={.06f,.065f,.07f,1};
            int slot=rtc.slot<0?0:rtc.slot,bg=RTC_Read("rt_bg",0,2,0);
            RTC_Rect(0,0,width*.5f,480,bg==2?shade:light);
            RTC_Rect(width*.5f,0,width*.5f,480,bg==1?light:shade);
            hudLabel=CG_RenderTestHudSample(slot,rtc.hudSample!=slot+1);
            rtc.hudSample=slot+1;
        } else if (mode) RTC_Hud(width);
    }
    if (!hudLabel) rtc.hudSample=0;
    if (!RTC_Read("rt_overlay",0,1,1)) return;
    RTC_Rect(14,26,212,41,dark);
    RTC_Rect(14,26,3,41,gold);
    Com_sprintf(line,sizeof(line),"%c   %s",'A'+zone,rtcZoneNames[zone]);
    CG_RenderTestLabel(24,43,line,.29f);
    if (rtc.page>=0 && zone==rtc.zone)
        Com_sprintf(line,sizeof(line),"PAGE %d / %d     %d ms",rtc.page,RTC_Read("rt_pages",1,RT_NUM_PAGES,1)-1,rtc.elapsed);
    else Com_sprintf(line,sizeof(line),"SHOWCASE     %s     %d ms",rtc.cam?"FIXED":"WALK",rtc.elapsed);
    CG_RenderTestLabel(24,59,line,.21f);
    for (i=0;i<9;i++) {
        float x=width-68+(i%3)*17,y=26+(2-i/3)*17;
        RTC_Rect(x,y,16,16,i==zone?gold:dark);
        line[0]=(char)('A'+i); line[1]=0;
        CG_RenderTestLabel(x+5,y+12,line,.2f);
    }
    if (rtc.slot>=0) for (i=0;i<rtc.count;i++) if (rtc.sample[i].zone==zone &&
        rtc.sample[i].slot==rtc.slot) { focus=i; break; }
    if (hudLabel) {
        Com_sprintf(line,sizeof(line),"%d  %s",rtc.hudSample-1,hudLabel);
    } else if (zone==5 && rtc.view.name[0]) {
        Com_sprintf(line,sizeof(line),"%d  %s   first person   h%d   %s",rtc.view.slot,rtc.view.name,
                    rtc.view.handle,rtc.view.accepted?"OK":"UNAVAILABLE");
    } else if (focus>=0) {
        RTC_Sample *s=rtc.sample+focus;
        Com_sprintf(line,sizeof(line),"%d  %s   %s   e%d   h%d   %s",s->slot,s->name,s->mode,
                    s->id,s->handle,s->rejected?"REJECTED":s->path?s->path:"-");
    } else Q_strncpyz(line,"rt zone A..I    /    rt cam 0..5    /    rt next    /    rt slot 0..7    /    rt solo 1",sizeof(line));
    RTC_Rect(width*.5f-207,410,414,21,dark);
    CG_RenderTestLabel(width*.5f-199,424,line,.205f);
}
