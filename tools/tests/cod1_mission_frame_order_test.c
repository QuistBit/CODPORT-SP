#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "../../src/game/bg_cod1_mission_transition.h"

enum { GSC_SESSION_ERROR_CAP=256, EXEC_APPEND=0, RELOAD_NEXTMAP_WAITING=4 };
static struct { int time, reloadDelayTime; } level;
static struct { int phase; } gscChangeLevel;
static Cod1MissionTransition gscTestFinale;
static int gscTestSession=1, gscTestFinaleSelected=1, gscTestCompleted;
static int paused, reload, victories, nextMaps, notifyTime, postFromScript, fades;

static int GscTestEnter(void) { return 1; }
static void GscTestLeave(void) {}
static void GscTestDrop(void) { assert(0); }
static int GscTestGraphPendingFrame(int now) { return 0; }
static int GscTestClientStartupFrame(int now) { return 0; }
static int GscTestFrameSelectionRetired(void) { return 0; }
static int GscChangeFrame(void) { return 1; }
static int GscTestFinaleAdmission(const Cod1MissionTransition *s,int now) {
    return now==level.time && s->epoch==9 && s->session==3;
}
static int GscTestFailureFrame(Cod1MissionTransition s,int now,int flags) { assert(0);return 0; }
static void GscTestError(char *s,size_t n,const char *msg) { snprintf(s,n,"%s",msg); }
static int trap_Cvar_VariableIntegerValue(const char *name) {
    if(!strcmp(name,"cl_paused")) return paused;
    if(!strcmp(name,"g_reloading")) return reload;
    assert(!strcmp(name,"sv_cheats"));return 0;
}
static void trap_Cvar_Set(const char *name,const char *value) {
    assert(!strcmp(name,"g_reloading")); reload=atoi(value);
}
static const char *va(const char *fmt,int start) {
    static char buf[64];snprintf(buf,sizeof(buf),fmt,start);return buf;
}
static void trap_SendServerCommand(int recipient,const char *text) {
    assert(recipient==-1 && notifyTime!=level.time);
    if(!strcmp(text,"openvictoryscreen")) ++victories;
    else if(!strncmp(text,"scr_fade ",9)) ++fades;
    else assert(!strcmp(text,"snd_fade 0 1000"));
}
static void trap_SendConsoleCommand(int when,const char *text) {
    assert(when==EXEC_APPEND && !strcmp(text,"spmap us_intro\n") && notifyTime!=level.time);
    ++nextMaps;
}
static int GscSoundNotifyFlush(int now,char *error,size_t cap) {
    notifyTime=now;
    if(postFromScript) {
        assert(Cod1MissionTransitionBegin(&gscTestFinale,3,9,now,"us_intro",0));
        postFromScript=0;
    }
    return 1;
}
#define G_Printf(...) ((void)0)
#include "mission_frame.inc"

static void tick(int time) {
    char error[GSC_SESSION_ERROR_CAP]={0};
    level.time=time;
    assert(GscTestBeginFrame(time,error)==1 && !error[0]);
    GscTestLeave();
}

static void advance_to_popup(void) {
    int time;
    Cod1MissionTransitionReset(&gscTestFinale);
    paused=reload=victories=nextMaps=notifyTime=fades=0;
    postFromScript=1;
    tick(1000);
    assert(gscTestFinale.phase==1 && !fades);
    tick(1050);
    assert(fades==1 && gscTestFinale.at==1050 && gscTestFinale.deadline==2050);
    for(time=1100;time<=2050;time+=50) tick(time);
    assert(!victories);
    tick(2100);
    assert(victories==1 && gscTestFinale.deadline==2150 && !nextMaps);
}

int main(void) {
    advance_to_popup();
    /* CG accepts future snapshot B, the stock menu pauses and later closes. */
    paused=1;tick(2150);tick(2200);
    assert(victories==1 && !nextMaps);
    paused=0;tick(2250);tick(2300);
    assert(victories==1 && nextMaps==1);

    /* Retail can catch up three steps without an intervening presentation. */
    advance_to_popup();
    tick(2150);assert(!nextMaps);
    tick(2200);assert(nextMaps==1 && victories==1);
    puts("mission serviced before GSC; next tick, strict deadlines, UI pause, unrendered catch-up: passed");
    return 0;
}
