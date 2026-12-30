/* Synthetic x86 harness. All engine imports below are local counters. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define MAX_QPATH 64
#define PM_NORMAL 0
#define PMF_FOLLOW 1
#define SNAPFLAG_NOT_ACTIVE 2
#define FS_READ 0
typedef int qboolean;
typedef int fileHandle_t;
_Static_assert(sizeof(void*) == 4, "x86 only");
static struct Snapshot { int snapFlags; struct { int pm_type, pm_flags; } ps; } snap;
static struct { struct Snapshot *snap; } cg = { &snap };
static struct { char mapname[MAX_QPATH]; } cgs;
#define REQUIRE(c) do { if (!(c)) { printf("failed %s line %d\n",#c,__LINE__); exit(1); } } while (0)
static const char training[]="maps/training.bsp";
static const char intro[]="maps/us_intro.bsp";
static const char *setting=training;
static const char *fileData="X050\n";
static int catcher, opens, reads, closes, commands, samples, notices;
static unsigned sampleSequence;
static char lastPath[64], lastCommand[64], lastEvent[16];
static void trap_Cvar_VariableStringBuffer(const char *key,char *dst,int cap) {
    REQUIRE(!strcmp(key,"cg_e0330Route") && cap==65);
    snprintf(dst,(size_t)cap,"%s",setting);
}
static int trap_Key_GetCatcher(void) { return catcher; }
static void trap_SendConsoleCommand(const char *s) {
    ++commands;
    strcpy_s(lastCommand,sizeof(lastCommand),s);
}
static void CG_E0330RouteSample(const char *kind,unsigned seq,int time) {
    REQUIRE(time>=0);
    ++samples;
    sampleSequence=seq;
    strcpy_s(lastEvent,sizeof(lastEvent),kind);
}
static int trap_FS_FOpenFile(const char *path,fileHandle_t *file,int mode) {
    REQUIRE(mode==FS_READ && !strcmp(cgs.mapname,training));
    ++opens;
    strcpy_s(lastPath,sizeof(lastPath),path);
    *file=fileData ? 1:0;
    return fileData ? (int)strlen(fileData):-1;
}
static int trap_FS_ReadCount(char *data,int length,fileHandle_t file) {
    REQUIRE(file==1 && length==5);
    ++reads;
    memcpy(data,fileData,5);
    return 5;
}
static void trap_FS_FCloseFile(fileHandle_t file) { REQUIRE(file==1); ++closes; }
static void CG_Printf(const char *fmt,...) { REQUIRE(fmt); ++notices; }
#define Com_sprintf snprintf
#include "buttons.inc"
#include "frame.inc"
/* A fresh instance, including independent function-static variables. */
#define CG_E0330RouteFrame Fresh
#include "frame.inc"
#undef CG_E0330RouteFrame
#define CG_E0330RouteFrame Reload
#include "frame.inc"
#undef CG_E0330RouteFrame
static void world(const char *name) { strcpy_s(cgs.mapname,sizeof(cgs.mapname),name); }
static void counts(int o,int r,int c,int s) {
    REQUIRE(opens==o && reads==r && closes==r && commands==c && samples==s);
}
static void step(unsigned n) {
    char wanted[64];
    snprintf(wanted,sizeof(wanted),"e0330route/step%04u.bin",n);
    REQUIRE(!strcmp(lastPath,wanted));
}
int main(void) {
    const char *bad[]={"","1","maps/training","training","maps/Training.bsp","maps/training.bspX",
                       "maps/training.bsp000000000000000000000000000000000000000000000000000000"};
    unsigned i;
    world(training);
    for(i=0;i<sizeof(bad)/sizeof(*bad);i++) {
        setting=bad[i]; CG_E0330RouteFrame((int)i*200,0);
    }
    setting=training;
    world(""); CG_E0330RouteFrame(1600,0);
    world("maps/train"); CG_E0330RouteFrame(1800,0);
    world(intro); CG_E0330RouteFrame(2000,0);
    world("maps/pathfinder.bsp"); CG_E0330RouteFrame(2200,0);
    world(training); CG_E0330RouteFrame(2400,1);
    cg.snap=NULL; CG_E0330RouteFrame(2600,0); cg.snap=&snap;
    snap.snapFlags=SNAPFLAG_NOT_ACTIVE; CG_E0330RouteFrame(2800,0); snap.snapFlags=0;
    snap.ps.pm_flags=PMF_FOLLOW; CG_E0330RouteFrame(3000,0); snap.ps.pm_flags=0;
    snap.ps.pm_type=1; CG_E0330RouteFrame(3200,0); snap.ps.pm_type=PM_NORMAL;
    catcher=1; CG_E0330RouteFrame(3400,0); catcher=0;
    counts(0,0,0,0);
    CG_E0330RouteFrame(3600,0); counts(1,1,1,0); step(1);
    REQUIRE(!strcmp(lastCommand,"+attack\n"));
    CG_E0330RouteFrame(3700,0); counts(1,1,1,0);
    world(intro); CG_E0330RouteFrame(3750,0); counts(1,1,2,0);
    REQUIRE(!strcmp(lastCommand,"-attack\n"));
    CG_E0330RouteFrame(4000,0); counts(1,1,2,0);
    printf("same instance held switch: opens=1 reads=1 commands=2 samples=0\n");
    world(training); fileData=NULL; CG_E0330RouteFrame(4200,0); step(2);
    CG_E0330RouteFrame(4299,0); counts(2,1,2,0);
    fileData="P000\n"; CG_E0330RouteFrame(4300,0); counts(3,2,2,1); step(2);
    REQUIRE(sampleSequence==2 && !strcmp(lastEvent,"sample"));
    fileData="L002\n"; CG_E0330RouteFrame(4400,0); step(3);
    CG_E0330RouteFrame(4419,0); counts(4,3,3,1);
    CG_E0330RouteFrame(4420,0); counts(4,3,4,2);
    REQUIRE(sampleSequence==3 && !strcmp(lastEvent,"release") && !strcmp(lastCommand,"-left\n"));
    fileData="X050\n"; CG_E0330RouteFrame(4569,0); counts(4,3,4,2);
    CG_E0330RouteFrame(4570,0); step(4); counts(5,4,5,2);
    REQUIRE(!strcmp(lastCommand,"+attack\n"));
    /* Old instance never receives a transition frame. */
    world(intro); Fresh(0,0); Fresh(700,0); counts(5,4,5,2);
    REQUIRE(!strcmp(lastCommand,"+attack\n"));
    printf("fresh intro: extra opens=0 reads=0 commands=0 samples=0 (no inherited release)\n");
    world(training); Reload(0,0); counts(6,5,6,2); step(1);
    REQUIRE(!strcmp(lastCommand,"+attack\n"));
    setting=""; Reload(10,0); counts(6,5,7,2);
    REQUIRE(!strcmp(lastCommand,"-attack\n"));
    setting=training; Reload(159,0); counts(6,5,7,2);
    fileData="P00\n"; Reload(160,0); step(2);
    REQUIRE(closes==6 && reads==5 && opens==7);
    fileData="P00x\n"; Reload(260,0); step(3);
    REQUIRE(closes==7 && reads==6 && opens==8);
    fileData="P000\n"; Reload(360,0); step(4);
    REQUIRE(closes==8 && reads==7 && opens==9 && commands==7 && samples==3 && sampleSequence==4);
    REQUIRE(notices==6);
    printf("fresh training reopens step 1; total opens=%d reads=%d closes=%d commands=%d samples=%d\n",
           opens,reads,closes,commands,samples);
    return 0;
}
