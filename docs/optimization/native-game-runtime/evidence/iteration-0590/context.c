/* Actual GAME tail, visit, model query and publication. Controlled ENGINE
 * responses and identities. Check that the PS copy follows LinkEntity. */
#include "g_spawn.c"
#include <assert.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
void dllEntry(int(QDECL*)(int,...));
void beginEdge(GscEntityRef,GscEntityRef,int);
void beginLife(GscEntityRef);
void beginTail(GscEntityRef,int);
void retireParent(void);
void changeActivity(void);
static int mode,logs,reason,stamp,tagfail,visit,publish,frame;
static int queries,links,accepted,denied,totalLogs,totalQueries,totalLinks;
static float prior[3],expected[3];
static int QDECL service(int command,...){
 va_list args;int result=0;
 va_start(args,command);
 if(command==G_PRINT){
  const char*line=va_arg(args,const char*);
  const char*where=strstr(line,"reason=");
  assert(OBSERVED&&mode<20&&!strncmp(line,"[E0592 ",7)&&where);
  logs++;totalLogs++;
  if(strstr(line," tail]"))reason=atoi(where+7);
  else if(strstr(line," tag]"))tagfail=atoi(where+7);
  else if(strstr(line," visit]"))visit=atoi(where+7);
  else if(strstr(line," publish]"))publish=atoi(where+7);
  else if(strstr(line," frame]"))frame=atoi(where+7);
  else if(strstr(line," stamp]"))stamp=atoi(where+7);
  else assert(0);
 }else if(command==G_COD1_DOBJ_SCRIPT_TAG){
  const cod1ScriptTagRequest_t*q=va_arg(args,const cod1ScriptTagRequest_t*);
  cod1ScriptTagResult_t*out=va_arg(args,cod1ScriptTagResult_t*);
  assert(q->version==COD1_SCRIPT_TAG_API&&q->bytes==sizeof(*q));
  assert(q->model.key.slot==144&&q->model.key.generation==3&&q->model.key.epoch==77);
  assert(q->model.gameTime==level.time&&q->expectedIndex==5&&!strcmp(q->name,"tag_test"));
  assert(!links&&!queries++&&!memcmp(prior,g_clients->ps.origin,12));totalQueries++;
  memset(out,0,sizeof(*out));out->version=q->version;out->bytes=sizeof(*out);
  out->frame=9;out->revision=q->model.expected;out->topology=q->model.topology;
  out->index=q->expectedIndex;out->hasMatrix=1;
  out->matrix[0][0]=out->matrix[1][1]=out->matrix[2][2]=1;
  out->matrix[3][0]=4;out->matrix[3][1]=2;out->matrix[3][2]=12;
  if(mode==13)retireParent();
  if(mode==14)changeActivity();
  if(mode==15)out->revision++;
  if(mode==16)g_entities[144].r.currentOrigin[1]++;
  result=mode==5?-2:COD1_DOBJ_OK;
 }else if(command==G_LINKENTITY){
  gentity_t*e=va_arg(args,gentity_t*);
  assert(!links++&&e==g_entities&&queries==(mode!=21));totalLinks++;
  assert(!memcmp(prior,e->client->ps.origin,12));
  assert(e->s.pos.trType==TR_INTERPOLATE&&!memcmp(expected,e->s.pos.trBase,12));
  assert(!memcmp(expected,e->r.currentOrigin,12));e->r.linked=qtrue;
  if(mode==6)changeActivity();
  if(mode==7)e->r.linked=qfalse;
  if(mode==8)e->s.pos.trTime++;
  if(mode==9)e->r.currentOrigin[1]++;
  if(mode==17)retireParent();
 }else {fprintf(stderr,"unexpected service %d\n",command);assert(0);}
 va_end(args);return result;
}
static void run(int m){
 GscEntityRef child={77,0,2},parent={77,144,3};
 gentity_t*e=g_entities,*p=g_entities+144;gclient_t*c=g_clients;int ok;
 mode=m;logs=reason=stamp=tagfail=visit=publish=frame=links=queries=0;
 memset(&level,0,sizeof(level));memset(e,0,sizeof(*e));memset(p,0,sizeof(*p));memset(c,0,sizeof(*c));
 g_gametype.integer=GT_SINGLE_PLAYER;g_cod1MapEntities=qtrue;
 level.clients=g_clients;level.num_entities=145;level.maxclients=1;
 level.time=1200+50*m;level.framenum=24+m;
 e->s.number=0;e->s.eType=ET_PLAYER;e->inuse=qtrue;e->client=c;e->health=100;e->r.linked=qtrue;
 c->pers.connected=CON_CONNECTED;c->sess.sessionTeam=TEAM_FREE;
 c->ps.pm_type=PM_NORMAL;c->ps.stats[STAT_HEALTH]=100;c->ps.mins[2]=-24;
 c->ps.cod1EyeHeight=60;c->ps.cod1EyeTarget=60;
 VectorSet(c->ps.origin,-1,-2,-3);memcpy(prior,c->ps.origin,12);
 p->s.number=144;p->inuse=qtrue;p->classname="script_model";p->s.eType=ET_GENERAL;
 p->s.density=COD1_SCRIPT_MODEL_NET_MARKER;p->model="xmodel/test";p->s.modelindex=5;
 VectorSet(p->r.currentOrigin,20+m,10,18);VectorSet(expected,24+m,12,54);
 if(m==21){VectorSet(expected,20+m,10,42);}
 beginLife(child);beginTail(child,m);beginEdge(child,parent,m);
 if(m==1)e->client=NULL;
 if(m==2)c->sess.sessionTeam=TEAM_SPECTATOR;
 if(m==4)c->ps.cod1EyeTarget=0;
 ok=G_Cod1PlayerLinkEndFrame(e);
 printf("case %d ok=%d query=%d link=%d logs=%d tail=%d stamp=%d tag=%d frame=%d visit=%d publish=%d\n",
  mode,ok,queries,links,logs,reason,stamp,tagfail,frame,visit,publish);fflush(stdout);
 assert(ok==(m>=20));
 assert(queries==((m>=5&&m<=9)||(m>=13&&m<=17)||m==20||m==22));
 assert(links==((m>=6&&m<=9)||m==17||m>=20));
 assert(!memcmp(c->ps.origin,ok?expected:prior,12));
 if(ok){accepted++;assert(!logs);return;}
 denied++;if(!OBSERVED){assert(!logs);return;}
 assert(reason==(m<=9?m:m==10?3:5));
 if(m==3||m==10)assert(stamp==(m==3?1:2));
 if(m==5||m==15)assert(tagfail==3&&frame==3&&visit==4);
 if(m==11)assert(visit==3);
 if(m==12)assert(frame==2&&visit==4);
 if(m==14)assert(publish==1&&visit==9);
 if(m==16)assert(frame==4&&visit==4);
 if(m==17)assert(visit==10);
}
int main(void){
 int n;dllEntry(service);
 run(20);run(21);for(n=1;n<=17;n++)run(n);run(22);
 printf("PASS accepted=%d denied=%d queries=%d links=%d logs=%d\n",accepted,denied,totalQueries,totalLinks,totalLogs);
 return 0;
}
