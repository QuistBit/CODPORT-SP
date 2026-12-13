/* Observe the existing candidate unchanged. No new link or player provider. */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include "g_local.h"
#include "g_cod1_entity_host.h"
#define CHECK(c) do{if(!(c)){fprintf(stderr,"check failed line %d: %s\n",__LINE__,#c);exit(1);}}while(0)
level_locals_t level;
gentity_t g_entities[MAX_GENTITIES];
static uint64_t cod1EntityEpoch=13;
static uint32_t cod1EntityGeneration[MAX_GENTITIES];
static unsigned char cod1EntityRetired[MAX_GENTITIES];
static int cod1EntityReady=1,cod1EntityActive=1;
#include "support.inc"
static int ActorMapAvailable(void){return cod1EntityReady&&cod1EntityActive;}
static int ActorGoalBuffers(const void *p,size_t n,void *out,size_t b,char *err,size_t cap){
 return p&&n==sizeof(GscEntityLinkRequest)&&!out&&!b&&err&&cap==256&&!ActorOverlap(p,n,err,cap);
}
#include "g_cod1_entity_links.inc"
static GscEntityRef parent,child,player;
static int published,retire;
static gclient_t client;
static int current(void *ctx){return ctx==&level;}
void trap_LinkEntity(gentity_t *e){
 CHECK(e==g_entities+child.slot);
 published++;
 if(retire){
  CHECK(G_Cod1EntityLinksBeforeFree(&parent));
  cod1EntityGeneration[parent.slot]++;
 }
}
static GscEntityRef allocate(int slot,char *name){
 GscEntityRef ref;
 gentity_t *e=&g_entities[slot];
 e->s.number=slot;e->classname=name;e->inuse=qtrue;
 cod1EntityGeneration[slot]=1;
 CHECK(G_Cod1EntityCapture(e,&ref));
 return ref;
}
static int ask(GscEntityRef who,int op,int offsets,const char*tag){
 GscEntityLinkRequest r={0};
 char error[256]={0};
 const GscEntityLinkHost*host=G_Cod1EntityLinkHost();
 r.operation=op;r.parent=parent;r.child=who;r.now_ms=level.time;
 r.explicit_offsets=offsets;r.argc=offsets?4:1;
 if(tag[0]){strcpy(r.tag,tag);if(!offsets)r.argc=2;}
 return host->invoke(host->user,&r,error,sizeof(error),current,&level);
}
int main(void){
 level.num_entities=160;level.time=17100;
 EntityLinksReset();
 child=allocate(144,"script_origin");parent=allocate(145,"script_model");player=allocate(0,"player");
 g_entities[0].client=&client;
 gentity_t *c=&g_entities[144],*p=&g_entities[145];
 CHECK(!ask(child,GSC_ENTITY_LINK_CHECK,0,""));
 G_Cod1EntityLinkOriginBorn(&child);
 CHECK(ask(child,GSC_ENTITY_LINK_CHECK,0,""));
 CHECK(!ask(player,GSC_ENTITY_LINK_CHECK,0,""));
 CHECK(G_Cod1EntityLinkRunEntity(g_entities)&&published==0);
 VectorSet(p->r.currentOrigin,11,22,33);
 VectorSet(c->r.currentOrigin,20,24,18);
 VectorSet(c->r.currentAngles,0,90,0);
 CHECK(ask(child,GSC_ENTITY_LINK_ATTACH,0,"")&&published==0);
 const float *v=cod1EntityLinks[144].local+9;
 CHECK(v[0]==9&&v[1]==2&&v[2]==-15);
 VectorSet(p->r.currentOrigin,12,24,36);
 CHECK(G_Cod1EntityLinkRunEntity(c)&&published==1);
 CHECK(c->s.pos.trType==TR_INTERPOLATE&&c->s.apos.trType==TR_INTERPOLATE);
 CHECK(fabs(c->r.currentAngles[1]-90)<0.0001);
 printf("relative %.3f %.3f %.3f\n",c->r.currentOrigin[0],c->r.currentOrigin[1],c->r.currentOrigin[2]);
 CHECK(!ask(child,GSC_ENTITY_LINK_ATTACH,1,"sample")&&!ScriptMotionParent(&child)&&!cod1EntityLinkHeads[145]);
 CHECK(c->s.pos.trType==TR_STATIONARY&&c->s.apos.trType==TR_STATIONARY);
 CHECK(ask(child,GSC_ENTITY_LINK_ATTACH,1,""));
 CHECK(G_Cod1EntityLinkRunEntity(c)&&published==2);
 CHECK(!memcmp(p->r.currentOrigin,c->r.currentOrigin,12));
 retire=1;
 CHECK(!G_Cod1EntityLinkRunEntity(c)&&published==3);
 CHECK(!G_Cod1EntitySameAllocation(&parent)&&!ScriptMotionParent(&child)&&!cod1EntityLinkHeads[145]);
 CHECK(!ask(child,GSC_ENTITY_LINK_ATTACH,1,"")&&published==3);
 CHECK(G_Cod1EntityCapture(p,&parent)&&parent.generation==2);
 CHECK(ask(child,GSC_ENTITY_LINK_ATTACH,1,""));
 CHECK(EntityLinksRetire(&child,1));
 cod1EntityGeneration[144]++;
 CHECK(!cod1EntityLinkHeads[145]&&!G_Cod1EntitySameAllocation(&child));
 CHECK(G_Cod1EntityCapture(c,&child)&&child.generation==2);
 CHECK(!ask(child,GSC_ENTITY_LINK_CHECK,0,""));
 puts("player=refused named=detached_then_refused retire_during_publish=refused reused_child_requires_birth=1");
 return 0;
}
