#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define CHECK(x) do{if(!(x)){fprintf(stderr,"line %d: %s\n",__LINE__,#x);exit(1);}}while(0)
typedef float vec3_t[3];
typedef int c1fp35Token;
typedef struct {int events[4],eventParms[4],eventSequence,oldEventSequence,entityEventSequence;} ps_t;
typedef struct {ps_t ps;} client_t;
typedef struct gentity_s {
    int inuse,flags,eventTime,freeAfterEvent,unlinkAfterEvent,neverFree,physicsObject;
    struct {int eFlags,eType,event,events[4],eventParms[4],eventSequence,pos;vec3_t origin;} s;
    struct {int linked,svFlags;} r;
    struct gentity_s *tagParent;
    client_t *client;
    const char *classname;
} gentity_t;
enum {MAX_CLIENTS=1, MAX_GENTITIES=12, EVENT_VALID_MSEC=300, GT_SINGLE_PLAYER=2};
enum {EF_NODRAW=1, FL_NODRAW=2, EF_CAPSULE=4, SVF_CAPSULE=8, FL_TEAMSLAVE=16, qfalse=0};
enum {ET_MISSILE=1,ET_FLAMEBARREL,ET_FP_PARTS,ET_FIRE_COLUMN,ET_FIRE_COLUMN_SMOKE,ET_EXPLO_PART,ET_RAMJET,ET_ZOMBIESPIT,ET_ITEM,ET_ALARMBOX,ET_MOVER,ET_PROP};
enum {C1FP35_GSC,C1FP35_ENTITIES,C1FP35_AI,C1FP35_GAME_POST,C1FP35_GAME};
static gentity_t g_entities[MAX_GENTITIES];
static struct {int framenum,time,previousTime,maxclients,num_entities,restarted,intermissiontime;} level;
static struct {int integer;char string[4];} g_gametype,g_missionStats,g_listEntity;
static unsigned ms;
static int nextScriptYield,errors,prep,saves,script,loopsound,ai,endframe,rules,rng,shutdowns,linked,retired;
static int visits[MAX_GENTITIES],originBeforeThink,linkBeforeThink;
static unsigned trap_Milliseconds(void){return ms;}
static int C1FP35_Begin(int time){return time;}
static void C1FP35_End(int a,int b,int c){(void)a;(void)b;(void)c;}
static void G_Error(const char *s){(void)s;++errors;}
static void G_UpdateCvars(void){++prep;}
static void G_CheckPendingSaveGame(void){++saves;}
static int G_Cod1GscTestRunFrameSlice(int time,int(*expired)(void)){
    CHECK(time==level.time);++script;
    if(expired && nextScriptYield){nextScriptYield=0;return 0;}
    return 1;
}
static void G_Cod1GscLoopSoundFrame(void){++loopsound;}
static void G_Cod1RngOwnerEnd(void){++rng;}
static void G_Cod1GscTestShutdown(void){++shutdowns;}
static void BG_EvaluateTrajectory(int *pos,int t,vec3_t out){CHECK(t==level.time);out[0]=(float)*pos;out[1]=out[2]=0;}
static void G_SetOrigin(gentity_t *ent,vec3_t out){memcpy(ent->s.origin,out,sizeof(vec3_t));}
#define VectorCopy(from,to) memcpy(to,from,sizeof(vec3_t))
static void trap_LinkEntity(gentity_t *ent){++linked;ent->r.linked=1;}
static void trap_UnlinkEntity(gentity_t *ent){ent->r.linked=0;}
static void G_FreeEntity(gentity_t *ent){++retired;ent->inuse=0;}
static void visit(gentity_t *ent){++visits[ent-g_entities];++ms;}
#define G_RunMissile visit
#define G_RunSpit visit
#define G_RunItem visit
#define G_RunMover visit
#define G_RunClient visit
static int G_Cod1ScriptMotionFrame(gentity_t *ent){(void)ent;return 0;}
static int G_Cod1EntityLinkRunEntity(gentity_t *ent){(void)ent;return 1;}
static void G_RunThink(gentity_t *ent){
    if(ent->tagParent){originBeforeThink=(int)ent->s.origin[0];linkBeforeThink=linked;}
    visit(ent);
}
static int AICast_Active(void){return 0;}
static void AICast_StartServerFrame(int time){(void)time;++ai;}
static void G_PlayerRunAgePlayTime(void){++ai;}
static void ClientEndFrame(gentity_t *ent){(void)ent;++endframe;}
static void CheckExitRules(void){++rules;}
static void CheckTeamStatus(void){}
static void CheckVote(void){}
static void CheckCvars(void){}
static void CheckReloadStatus(void){}
static void G_Printf(const char *fmt,...){(void)fmt;}
static void trap_Cvar_Set(const char *a,const char *b){(void)a;(void)b;}
#define COD1_GSC_TEST_WIP 1
#include "game-frame.inc"

static void init(void) {
    memset(&level,0,sizeof(level));memset(g_entities,0,sizeof(g_entities));memset(visits,0,sizeof(visits));
    g_frameSliceStage=G_FRAME_CLOSED;
    level.time=1000;level.framenum=7;level.maxclients=1;level.num_entities=4;
    g_gametype.integer=GT_SINGLE_PLAYER;ms=0;
    prep=saves=script=loopsound=ai=endframe=rules=rng=shutdowns=linked=retired=errors=nextScriptYield=0;
    g_entities[0].inuse=1;g_entities[1].inuse=1;
    g_entities[1].s.eType=ET_MOVER;g_entities[1].s.pos=17;
    g_entities[2].inuse=1;g_entities[2].eventTime=20;g_entities[2].freeAfterEvent=1;
    g_entities[3].inuse=1;g_entities[3].tagParent=g_entities+1;g_entities[3].r.linked=1;
}
int main(void) {
    init();
    CHECK(G_OpenFrame(1050) && G_OpenFrame(1050));
    CHECK(level.framenum==8 && level.previousTime==1000 && level.time==1050);
    CHECK(!prep && !saves && !script);
    CHECK(!G_OpenFrame(1100) && errors==1 && level.time==1050);
    nextScriptYield=1;
    CHECK(G_RunFrameSlice(1050,1)==COD1_FRAME_MORE);
    CHECK(script==1 && prep==1 && saves==1 && !visits[0] && !loopsound);
    CHECK(G_RunFrameSlice(1050,1)==COD1_FRAME_MORE && visits[0]==1);
    CHECK(G_RunFrameSlice(1050,1)==COD1_FRAME_MORE && visits[1]==1);
    g_entities[1].s.pos=29; /* independent input between two slots */
    CHECK(G_RunFrameSlice(1050,1)==COD1_FRAME_TAIL);
    CHECK(script==2 && loopsound==1 && visits[3]==1 && retired==1 && originBeforeThink==29 && linkBeforeThink==1);
    CHECK(!ai && !endframe && !rules && g_frameSliceEntity==4);
    g_entities[4].inuse=1;++level.num_entities;
    CHECK(G_RunFrameSlice(1050,2)==COD1_FRAME_TAIL && !visits[4] && !rules);
    CHECK(G_RunFrameSlice(1050,0)==COD1_FRAME_DONE && ai==1 && endframe==1 && rules==1 && !visits[4]);
    CHECK(g_frameSliceStage==G_FRAME_CLOSED && level.framenum==8);
    G_RunFrame(1100);CHECK(visits[4]==1 && visits[3]==2 && rules==2 && level.framenum==9);
    init();
    CHECK(G_OpenFrame(1050));CHECK(G_RunFrameSlice(1050,1)==COD1_FRAME_MORE);
    G_RunFrame(1100);CHECK(level.framenum==9 && rules==2 && visits[1]==2 && visits[3]==2 && !errors);
    init();
    CHECK(G_OpenFrame(1050) && G_RunFrameSlice(1050,1)==COD1_FRAME_MORE);
    g_entities[4].inuse=1; ++level.num_entities;
    CHECK(G_RunFrameSlice(1050,1)==COD1_FRAME_MORE && visits[1]==1);
    CHECK(G_RunFrameSlice(1050,1)==COD1_FRAME_MORE && visits[3]==1 && !visits[4]);
    CHECK(G_RunFrameSlice(1050,1)==COD1_FRAME_TAIL && visits[4]==1);
    CHECK(G_RunFrameSlice(1050,0)==COD1_FRAME_DONE && rules==1);
    init();level.restarted=1;
    CHECK(G_OpenFrame(1050) && G_RunFrameSlice(1050,1)==COD1_FRAME_TAIL);
    CHECK(!prep && !script && !shutdowns && level.time==1000 && level.framenum==7);
    CHECK(G_RunFrameSlice(1050,0)==COD1_FRAME_DONE && rng==1 && shutdowns==1 && !rules);
    CHECK(G_RunFrameSlice(1050,1)==COD1_FRAME_MORE && errors==1);
    puts("open/idempotence, different tick, script resume, entity cursor/retire/parent, deferred tail, full drain, restart: passed");
    return 0;
}
