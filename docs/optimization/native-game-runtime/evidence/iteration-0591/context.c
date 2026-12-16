/* Synthetic input and collision services. Exercise real command dispatch,
 * Pmove and the linked player tail. No animation script or map bootstrap. */
#include "g_spawn.c"
#include "bg_cod1_stance.h"
#include <assert.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
void dllEntry(int(QDECL*)(int,...));
void beginEntities(GscEntityRef,GscEntityRef);
void beginEdge(GscEntityRef,GscEntityRef);
void beginMovement(int,int,int);
void beginSpawn(GscEntityRef);
void finishSpawn(void);
void beginTail(GscEntityRef);
int selectionTests(void);
static usercmd_t raw;
static int expected,paused,current,seen,links,queries,ground,trials,passes,denials,guards,moveLinks,commands;
static int QDECL service(int command,...){
 va_list args;int result=0;
 va_start(args,command);
 if(command==G_GET_USERCMD){
  assert(va_arg(args,int)==0);*va_arg(args,usercmd_t*)=raw;
 }else if(command==G_CVAR_UPDATE){
  assert(va_arg(args,vmCvar_t*)==&g_missionStats);
 }else if(command==G_TRACECAPSULE||command==G_TRACE){
  trace_t *tr=va_arg(args,trace_t*);
  const float *a=va_arg(args,const float*),*lo=va_arg(args,const float*),*hi=va_arg(args,const float*),*b=va_arg(args,const float*);
  memset(tr,0,sizeof(*tr));tr->fraction=1;tr->entityNum=ENTITYNUM_NONE;
  VectorCopy(b,tr->endpos);
  if(lo && hi && lo[2]==-24 && b[2]<a[2] && a[2]==24){
   tr->fraction=0;tr->entityNum=ENTITYNUM_WORLD;tr->plane.normal[2]=1;tr->plane.type=2;
   tr->contents=CONTENTS_SOLID;VectorCopy(a,tr->endpos);ground++;
  }
 }else if(command==G_POINT_CONTENTS||command==G_IN_PVS||command==G_ENTITIES_IN_BOX){
  result=0;
 }else if(command==G_SNAPVECTOR){
  float *v=va_arg(args,float*);for(int i=0;i<3;i++)v[i]=roundf(v[i]);
 }else if(command==G_LINKENTITY){
  gentity_t*e=va_arg(args,gentity_t*);
  assert(e==g_entities);e->r.linked=qtrue;
  if(current){
   assert(queries==1&&!links++&&e->client->ps.origin[2]==24);
   assert(e->s.pos.trType==TR_INTERPOLATE&&e->s.pos.trBase[2]==54&&e->r.currentOrigin[2]==54);
  }else moveLinks++;
 }else if(command==G_COD1_DOBJ_SCRIPT_TAG){
  const cod1ScriptTagRequest_t*q=va_arg(args,const cod1ScriptTagRequest_t*);
  cod1ScriptTagResult_t*out=va_arg(args,cod1ScriptTagResult_t*);
  assert(current&&!queries++&&!links&&q->expectedIndex==5&&!strcmp(q->name,"tag_test"));
  memset(out,0,sizeof(*out));out->version=q->version;out->bytes=sizeof(*out);
  out->frame=9;out->revision=q->model.expected;out->topology=q->model.topology;
  out->index=q->expectedIndex;out->hasMatrix=1;
  out->matrix[0][0]=out->matrix[1][1]=out->matrix[2][2]=1;out->matrix[3][2]=12;
  result=COD1_DOBJ_OK;
 }else if(command==G_PRINT||command==G_ERROR){
  printf("message %s\n",va_arg(args,const char*));assert(0);
 }else {printf("unexpected service %d\n",command);assert(0);}
 va_end(args);return result;
}
int beforeMove(const pmove_t *pm){
 const usercmd_t *m=&pm->cmd,*saved=&g_clients->pers.cmd;
 assert(!current&&!seen++&&pm->ps==&g_clients->ps);
 assert(m->wbuttons==expected);
 if(paused){
  assert(!saved->wbuttons&&!m->buttons&&!m->forwardmove&&!m->rightmove&&!m->upmove&&!m->wolfkick);
  assert(!saved->buttons&&!saved->forwardmove&&!saved->rightmove&&!saved->upmove&&!saved->wolfkick);
  if(m->wbuttons)assert(!m->cod1StanceTemporary);
 }
 commands++;return 1;
}
static void run(int stage,int kind,int fixed,int sync){
 GscEntityRef child={77,0,2},parent={77,144,3};
 gentity_t *e=g_entities,*p=g_entities+144;gclient_t *c=g_clients;
 int has=kind!=1,ok,goal;paused=kind!=2;
 current=seen=queries=links=0;
 memset(&level,0,sizeof(level));memset(e,0,sizeof(*e));memset(p,0,sizeof(*p));memset(c,0,sizeof(*c));
 g_gametype.integer=GT_SINGLE_PLAYER;g_cod1MapEntities=qtrue;
 level.clients=g_clients;level.num_entities=145;level.maxclients=1;level.time=1200;level.framenum=20;
 e->s.number=0;e->s.eType=ET_PLAYER;e->inuse=qtrue;e->client=c;e->health=100;e->r.linked=qtrue;
 e->clipmask=MASK_PLAYERSOLID;c->pers.connected=CON_CONNECTED;c->sess.sessionTeam=TEAM_FREE;
 c->ps.pm_type=PM_NORMAL;c->ps.stats[STAT_HEALTH]=100;c->ps.stats[STAT_MAX_HEALTH]=100;c->respawnTime=3000;
 c->ps.commandTime=1100;c->ps.groundEntityNum=ENTITYNUM_WORLD;
 VectorSet(c->ps.origin,0,0,24);VectorCopy(c->ps.origin,e->r.currentOrigin);
 p->s.number=144;p->inuse=qtrue;p->classname="script_model";p->s.eType=ET_GENERAL;
 p->s.density=COD1_SCRIPT_MODEL_NET_MARKER;p->model="xmodel/test";p->s.modelindex=5;
 VectorSet(p->r.currentOrigin,20,10,18);
 beginMovement(paused?RELOAD_SAVEGAME:0,fixed,sync);
 beginEntities(child,parent);beginSpawn(child);
 if(stage)finishSpawn();
 if(stage==2){
  /* The first ordinary command establishes the shared lean/eye state
   * consumed by subsequent linked commands. No PS bit is injected. */
  paused=0;beginMovement(0,fixed,sync);saveGamePending=0;
  memset(&raw,0,sizeof(raw));raw.serverTime=level.time=1150;
  expected=raw.wbuttons=WBUTTON_COD1_STANCE;
  ClientThink(0);if(sync)G_RunClient(e);
  assert(seen==1&&c->ps.commandTime==(fixed?1152:1150)&&c->ps.cod1EyeTarget==60&&
         c->ps.cod1EyeHeight==60&&(c->ps.stats[STAT_COD1_EDGES]&32));
  seen=0;paused=kind!=2;level.time=1200;
  beginMovement(paused?RELOAD_SAVEGAME:0,fixed,sync);
  beginEdge(child,parent);
 }
 saveGamePending=paused&&stage==0;
#if CANDIDATE
 if(!kind&&!fixed&&!sync&&stage!=2)guards+=selectionTests();
#endif
 memset(&raw,0,sizeof(raw));raw.serverTime=1200;
 if(has)raw.wbuttons=WBUTTON_COD1_STANCE;
 if(paused){
  raw.wbuttons|=WBUTTON_COD1_PRONE|WBUTTON_LEANLEFT;
  raw.upmove=-127;raw.rightmove=64;raw.forwardmove=60;raw.buttons=BUTTON_WALKING;
  raw.wolfkick=1;raw.cod1StanceTemporary=1;
 }
 expected=has&&(CANDIDATE||!paused)?WBUTTON_COD1_STANCE:0;
 printf("test stage=%d kind=%d fixed=%d sync=%d ",stage,kind,fixed,sync);
 ClientThink(0);if(sync){assert(!seen);G_RunClient(e);}
 assert(seen==1&&c->ps.commandTime==1200);
 if(paused)assert(!c->wbuttons&&!c->buttons&&!c->latched_wbuttons&&!c->latched_buttons);
 assert(!c->ps.leanf&&!(c->ps.pm_flags&(PMF_DUCKED|PMF_COD1_PRONE)));
 assert(c->ps.origin[0]==0&&c->ps.origin[1]==0&&c->ps.origin[2]==24);
 if(!stage)finishSpawn();
 if(stage!=2)beginEdge(child,parent);
 current=1;beginTail(child);
 ok=G_Cod1PlayerLinkEndFrame(e);
 goal=expected?60:0;
 printf("format=%d target=%d height=%.0f tail=%d pose=%d link=%d\n",!!expected,c->ps.cod1EyeTarget,c->ps.cod1EyeHeight,ok,queries,links);
 assert(c->ps.cod1EyeTarget==goal&&c->ps.cod1EyeHeight==goal);
 assert(ok==!!expected&&links==ok&&queries==ok&&c->ps.origin[2]==(ok?54:24));
 if(ok)passes++;else denials++;trials++;
}
int main(void){
 int s,k,f,y;setvbuf(stdout,NULL,_IONBF,0);dllEntry(service);
 for(s=0;s<3;s++)for(k=0;k<3;k++)for(f=0;f<2;f++)for(y=0;y<2;y++){
  if(s==2&&(k==1||(!CANDIDATE&&!k)))continue;
  run(s,k,f,y);
 }
 assert(commands==trials+(CANDIDATE?8:4)&&moveLinks==commands&&ground>0);
 printf("PASS trials=%d accepted=%d denied=%d guards=%d links=%d ground=%d\n",trials,passes,denials,guards,moveLinks,ground);
 return 0;
}
