/* Actual CGAME readers. No renderer, network decoding or simulation in this unit. */
#include "cg_local.h"
#include "../game/bg_cod1_turret_actor_wire.h"
#include "../game/bg_cod1_unmounted_actor_wire.h"
#include "../game/bg_cod1_face_unmounted_actor_wire.h"
#include "../game/scripted_wire.h"
#include "../game/source_pose_wire.h"
extern int SV_C1SP_RenderMsec(int,int);
#include "../qcommon/cod1_shared_dobj.h"
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
cg_t cg;
vmCvar_t cg_sharedDObj,cg_sharedDObjCompare;
static uint64_t cgfa4Revision=1;
static int rowReads,currentReads,modelReads,metadata;
extern int FS_ReadFile(const char*,void**);
static void*CGTA_Read(const char*name,int*n){
 void*p=NULL;
 assert(!strncmp(name,"xanim/",6));
 ++metadata;*n=FS_ReadFile(name,&p);return p;
}
int trap_C1SP_Current(unsigned slot,c1spRead_t*q,c1spObject_t*o){
 ++currentReads;return C1SP_ClientCurrent(slot,q,o);
}
int trap_C1SP_Read(const c1spRead_t*q,c1spObject_t*o,c1spRow_t*rows,unsigned cap){
 if(rows)++rowReads;
 return C1SP_ClientRead(q,o,rows,cap);
}
int trap_C1SP_Model(const c1spRead_t*q,c1spModels_t*m){
 ++modelReads;return C1SP_ClientModel(q,m);
}
static void CGSP_Log(const char*why){assert(!strcmp(why,"reset"));}
#include "consumer.inc"

extern int wide,fault;
static cod1TurretActorResourceState_t def[2];
static unsigned bones[2];
static c1spRow_t retained[10];
static int hot,active;
static cgspEndpoint_t*endpoint(int side,int handle){
 snapshot_t*s=cg.activeSnapshots+side;
 return CGSP_BorrowEndpoint(s,s->entities,def+side,handle,bones[side],0);
}
static cgspClockOwner_t*current(int side){
 return CGSP_BorrowCurrent(cg.activeSnapshots[side].entities,def+side,40+side,bones[side],0);
}
static void receive(int side,int msg,const entityState_t*wire){
 snapshot_t*s=cg.activeSnapshots+side;
 s->serverTime=17050;s->numEntities=1;s->entities[0]=*wire;
 cg.sharedDObjSnapshot[side].message=msg;
 cg.sharedDObjSnapshot[side].session=C1SP_Stamp(msg,17050);
 cg_sharedDObjCompare.integer=0;CGSP_Receive(s,side);
 assert(!cgspActors[wire->number]);
 cg_sharedDObjCompare.integer=1;CGSP_Receive(s,side);
}
static void describe(int side){
 cgspEndpoint_t*ep=&cgspActors[144+side]->endpoint[side];
 c1spModels_t model;
 assert(C1SP_ClientModel(&ep->read,&model)&&model.count==1&&model.bones);
 bones[side]=model.bones;
 def[side].partCount=1;
 strcpy(def[side].model[0],side?"character_airborne_101":"character_airborne");
}
static void draw_step(int side,int msec){
 unsigned before;
 int reads;
 snapshot_t*s=cg.activeSnapshots+side;
 CGSP_HostStep(1,msec);
 CGSP_UpdateSnapshotClocks(s);
 before=cgspStats.steps;reads=currentReads;
 CGSP_UpdateSnapshotClocks(s);
 assert(before==cgspStats.steps&&currentReads==reads&&!cgspStats.clockRefused);
}
void BeginClient(int enabled){
 assert(!cgspStep&&!cgspActors[144]&&!cgspActors[145]);
 rowReads=currentReads=modelReads=metadata=0;
 memset(&cg,0,sizeof(cg));memset(def,0,sizeof(def));
 active=enabled;cg.sharedDObjHost=enabled;cg_sharedDObj.integer=enabled;
}
void ReadInitial(const entityState_t*wire,const c1spObject_t*old){
 assert(active&&wire->number==144&&old->count==10);
 receive(0,7,wire);
 assert(cgspActors[144]&&!cgspActors[144]->endpoint[0].loaded);
 describe(0);
 draw_step(0,16);
 cgspClockOwner_t*first=current(0);
 assert(first&&first->object.count==10&&first->lastStep==1&&first->object.key.tree==old->key.tree);
 assert(cgspStats.steps==1&&cgspStats.clientInputs==1&&rowReads==1);
 memcpy(retained,first->rows,sizeof(retained));
}
void ReadAfter(const entityState_t*wire,int msg,int ready,int hasNew,int scenario){
 assert(wire->number==145&&scenario==fault);
 hot=hasNew&&ready;
 if(!active){
    receive(1,msg,wire);draw_step(1,-1);
    assert(!current(1)&&!endpoint(1,41)&&!cgspActors[145]&&!rowReads&&!currentReads);
    return;
 }
 /* Cold historical load after GAME map end and possible Actor header reuse. */
 cgspEndpoint_t*old=endpoint(0,40);
 assert(old&&old->object.count==10&&old->rows!=cgspActors[144]->clock.rows);
 assert(!memcmp(cgspActors[144]->clock.rows,retained,sizeof(retained)));
 assert(CGSP_SameModel(old,&cgspActors[144]->clock));
 assert(endpoint(0,40)==old&&rowReads==2);
 receive(1,msg,wire);
 assert(!!cgspActors[145]==hasNew);
 if(hasNew){
    describe(1);
    cgspEndpoint_t*next=endpoint(1,41);
    assert(next&&next->object.count==6&&next->rows!=old->rows);
    assert(!CGSP_SameModel(next,&cgspActors[144]->clock));
 }else assert(!endpoint(1,41));
 /* Snapshot A still contains 144. A different slot cannot advance it. */
 int dt=SV_C1SP_RenderMsec(9,8);
 assert(dt==(ready?16:-1)&&SV_C1SP_RenderMsec(13,8)==dt);
 draw_step(0,dt);
 assert(!current(0)&&!current(1)&&cgspStats.steps==1&&cgspStats.clientInputs==1);
 assert(!memcmp(cgspActors[144]->clock.rows,retained,sizeof(retained)));
 draw_step(1,SV_C1SP_RenderMsec(16,9));
 assert(!!current(1)==hot&&!current(0));
 if(hot){
    cgspClockOwner_t*owner=current(1);
    assert(owner->rows!=endpoint(1,41)->rows&&owner->object.count==6);
    assert(cgspStats.steps==2&&cgspStats.clientInputs==2);
    entityState_t*entity=cg.activeSnapshots[1].entities;
    ++entity->cod1TurretActorGeneration;
    assert(!current(1)&&!endpoint(1,41));
    --entity->cod1TurretActorGeneration;
    ++entity->cod1TurretEpochLo;
    assert(!current(1)&&!endpoint(1,41));
    --entity->cod1TurretEpochLo;
    assert(current(1)==owner&&endpoint(1,41));
    int readCount=rowReads;
    draw_step(1,SV_C1SP_RenderMsec(0,10));
    assert(current(1)==owner&&cgspStats.steps==3&&cgspStats.zeroSteps==1);
    assert(cgspStats.clientInputs==2&&rowReads==readCount);
 }else assert(cgspStats.steps==1&&cgspStats.clientInputs==1);
}
static void project(const c1spRow_t*rows,unsigned count,int client){
 c1ast14Node_t fixed[C1AUT14_NODES];
 c1asp14Decoded_t decoded;
 int ok=CGSP_FixedNodes(rows,count,client,0,C1AUT14_NODES,fixed);
 int source=CGSP_SourceNodes(rows,count,client,&decoded);
 unsigned seen=0,nonzero=0,missing=0;
 c1ast14Node_t face[C1AFU14_NODES],script[C1ASB14_NODES];
 int f=CGSP_FixedNodes(rows,count,client,0,C1AFU14_NODES,face);
 int s=CGSP_FixedNodes(rows,count,client,0,C1ASB14_NODES,script);
 assert(ok==f&&ok==s&&source==ok);
 for(unsigned i=0;i<C1AUT14_NODES;i++)assert(fixed[i].ordinal==c1aut14Definitions[i].ordinal);
 unsigned fromSource=0,fromFace=0,fromScript=0;
 for(unsigned i=0;i<C1AFU14_NODES;i++)fromFace+=face[i].ordinal==273;
 for(unsigned i=0;i<C1ASB14_NODES;i++)fromScript+=script[i].ordinal==273;
 if(source)for(unsigned i=0;i<decoded.count;i++)fromSource+=decoded.node[i].ordinal==273;
 for(unsigned i=0;i<count;i++){
    unsigned j;
    for(j=0;j<C1AUT14_NODES&&fixed[j].ordinal!=rows[i].ordinal;j++);
    if(rows[i].ordinal==273)seen=(j<C1AUT14_NODES)?2:1;
    if((client?rows[i].client.currentWeight:rows[i].server.currentWeight)>0){
        ++nonzero;if(j==C1AUT14_NODES){
            ++missing;
            if(!fault){
                unsigned hit=0,at=i;
                for(unsigned n=0;n<decoded.count;n++)hit+=decoded.node[n].ordinal==rows[i].ordinal;
                while(at!=C1SP_NONE&&(client?rows[at].client.currentWeight:rows[at].server.currentWeight)>0)
                    at=rows[at].parent;
                assert(hit==(at==C1SP_NONE));
                printf("outside %d %u %u %u %d\n",client,count,rows[i].ordinal,hit,at==C1SP_NONE?-1:(int)rows[at].ordinal);
            }
        }
    }
 }
 printf("projection %d %u %d %d %u %u %u %u %u %u %u %u\n",client,count,ok,source,source?decoded.count:0,seen,nonzero,missing,fromSource,fromFace,fromScript,(unsigned)C1ASB14_NODES);
}
void ReadExpired(void){
 if(active){
    project(endpoint(0,40)->rows,10,0);
    project(cgspActors[144]->clock.rows,10,1);
    if(hot){project(endpoint(1,41)->rows,6,0);project(cgspActors[145]->clock.rows,6,1);}
    int before=rowReads;
    /* Same handle can still use its cached, already copied endpoint.
     * A changed handle requires model validation against the expired stamp. */
    assert(endpoint(0,40)&&!endpoint(0,99)&&rowReads==before);
    assert(!memcmp(cgspActors[144]->clock.rows,retained,sizeof(retained)));
    assert(cgspStats.modelMismatch==1);
 }
 printf("client %d %d %d %d %d %d %d %u %u %u %u %u\n",wide,fault,hot,currentReads,rowReads,modelReads,
        metadata,cgspStats.steps,cgspStats.clientInputs,cgspStats.unavailable,cgspStats.waitingModels,cgspStats.clientEvents);
 CGSP_HostStep(0,-1);
 assert(!cgspStep&&!cgspActors[144]&&!cgspActors[145]&&!cgspSeed&&!cgspNext);
}
