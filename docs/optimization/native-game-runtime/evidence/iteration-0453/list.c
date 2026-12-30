#include <assert.h>
#include "cg_local.h"
#include "cod1_spatial.h"
#include "bg_cod1_unmounted_actor_wire.h"
#include "scripted_wire.h"
#include "bg_cod1_packed_contact.h"
#include "bg_cod1_contact_row.h"
extern entityState_t actor(int,uint64_t,unsigned,int,int,int,int);
extern void fences(void);
extern int transfer(entityState_t *,entityState_t *,entityState_t *);
cg_t cg;
cgs_t cgs;
centity_t cg_entities[MAX_GENTITIES];
static snapshot_t snaps[2];
static int sends,bits,controls,resets;
void CG_ExecuteNewServerCommands(int seq){assert(!seq);}
void BG_PlayerStateToEntityState(playerState_t *ps,entityState_t *s,qboolean snap){
    assert(!ps->clientNum);memset(s,0,sizeof(*s));s->eType=ET_PLAYER;
}
qboolean CG_EntOnFire(centity_t *c){return qfalse;}
void CG_AttachedPartChange(centity_t *c){abort();}
void CG_ResetPlayerEntity(centity_t *c){assert(c->currentState.number==0);}
void CG_CheckEvents(centity_t *c){}
void BG_EvaluateTrajectory(const trajectory_t *a,int t,vec3_t v){abort();}
vec_t VectorNormalize(vec3_t v){abort();}
#include "client.inc"
static void commit(void){
    snapshot_t *oldFrame;
    centity_t *cent;
    int i;
    for(i=0;i<cg.nextSnap->numEntities;i++)
        cg_entities[cg.nextSnap->entities[i].number].trailTime=-1;
    #include "transition.inc"
    for(i=0;i<cg.snap->numEntities;i++){
        int id=cg.snap->entities[i].number;
        if(cg_entities[id].trailTime==cg.snap->serverTime)resets++;
    }
    assert(oldFrame!=cg.snap);
}
static entityState_t baseline[32];
static int live[32];
static void project(void);
static void advance(int now,entityState_t *values,int count){
    snapshot_t *s=&snaps[cg.snap==snaps];
    int member[32]={0};
    memset(s,0,sizeof(*s));s->serverTime=now;s->numEntities=count;
    for(int i=0;i<count;i++){
        int id=values[i].number;
        assert(id>=0 && id<32 && !member[id]);member[id]=1;
        bits+=transfer(baseline+id,values+i,s->entities+i);sends++;
        baseline[id]=s->entities[i];
    }
    for(int i=0;i<32;i++){
        if(live[i] && !member[i]){
            entityState_t end;
            bits+=transfer(baseline+i,NULL,&end);sends++;
            memset(baseline+i,0,sizeof(*baseline));
        }
        live[i]=member[i];
    }
    assert(CG_SetNextSnap(s));project();
}
/* Project just checked Actor rows in one pass. Unclaimed rows must go
 * through their own owner. No change to snapshot or CG rendering state. */
static const entityState_t *chosen[32];
static void project(void){
    snapshot_t *s=cg.nextSnap;
    int seen[32]={0};
    for(int k=0;k<32;k++)assert(!chosen[k]);
    assert(s && s!=cg.snap && !cg.nextFrameTeleport && !cg.thisFrameTeleport);
    for(int i=0;i<s->numEntities;i++){
        const entityState_t *value=&s->entities[i];
        int id=value->number;
        assert(id>=0 && id<32 && !seen[id]);seen[id]=1;
        const centity_t *c=&cg_entities[id];
        assert(!memcmp(value,&c->nextState,sizeof(*value)));
        if(!value->cod1TurretActorVersion)continue;
        chosen[id]=BG_ContactActorRow(c->currentValid?&c->currentState:NULL,cg.snap->serverTime,
                &c->nextState,s->serverTime);
        assert(chosen[id]);
    }
}
static int kind(const entityState_t *e){
    return cg.nextSnap && e && e->number>0 && e->number<32 && chosen[e->number]==e?11:-1;
}
static void expect(int id,int reset,int z){
    const centity_t *c=&cg_entities[id];
    const entityState_t *e=chosen[id];
    assert(e==(reset?&c->nextState:&c->currentState));
    assert(e->solid==(z?((z+32)<<16|0x10f):0));
    assert(kind(e)==11);
    if(c->nextState.solid){
        assert(BG_Cod1PackedContact(e,0x2810011,kind)==0);
        assert(BG_Cod1PackedContact(e,0x281c011,kind)==1);
    }
    controls++;
}
static void report(const char *name){
    printf("%s %d",name,cg_numSolidEntities);
    for(int i=0;i<cg_numSolidEntities;i++){
        centity_t *c=cg_solidEntities[i];
        printf(" %d:%d:%d:%d",(int)(c-cg_entities),c->currentState.cod1TurretActorGeneration,c->currentState.solid,c->interpolate);
    }
    printf(" items %d",cg_numTriggerEntities);
    for(int i=0;i<cg_numTriggerEntities;i++)printf(" %d",(int)(cg_triggerEntities[i]-cg_entities));
    printf(" chosen");
    for(int i=0;i<cg.nextSnap->numEntities;i++){
        int id=cg.nextSnap->entities[i].number;
        if(chosen[id] && cg_entities[id].nextState.solid)
            printf(" %d:%d",id,chosen[id]->solid);
    }
    puts("");
    for(int j=0;j<cg.nextSnap->numEntities;j++)chosen[cg.nextSnap->entities[j].number]=NULL;
    commit();
}
int main(void){
    const uint64_t epoch=UINT64_C(0x100000005);
    entityState_t row[7]={0},x,bad;
    cgs.gametype=GT_SINGLE_PLAYER;
    fences();
    cg.snap=snaps;
    row[0]=actor(7,epoch,1,50,72,0,0);
    row[1].number=4;row[1].eType=ET_ITEM;
    row[2].number=10;row[2].solid=SOLID_BMODEL;
    row[3].number=9;row[3].solid=SOLID_BMODEL;row[3].eFlags=EF_NONSOLID_BMODEL;
    row[4].number=12;
    row[5].number=0;row[5].eType=ET_PLAYER;row[5].solid=0x68010f;
    row[6]=actor(16,epoch,1,50,72,1,0);
    for(int i=0;i<6;i++){
        centity_t *c=cg_entities+row[i].number;
        c->currentValid=qtrue;c->currentState=row[i];
        c->currentState.cod1TurretActorTick=0;
        cg.snap->entities[i]=c->currentState;
    }
    cg.snap->numEntities=6;
    advance(50,row,7);expect(7,0,72);expect(16,1,72);
    assert(!chosen[0] && !chosen[4] && !chosen[10] && kind(NULL)==-1);
    assert(kind(&cg_entities[0].currentState)==-1 && kind(&cg_entities[7].nextState)==-1);
    report("membership");
    x=actor(7,epoch,1,100,24,1,0);
    advance(100,&x,1);expect(7,0,72);
    bad=x;bad.cod1TurretActorGeneration=0;assert(!BG_ContactActorRow(NULL,50,&bad,100));
    bad=x;bad.solid=SOLID_BMODEL;assert(!BG_ContactActorRow(NULL,50,&bad,100));
    bad=row[0];bad.cod1TurretActorVersion=0;assert(!BG_ContactActorRow(&bad,50,&x,100));
    bad=x;bad.number=0;assert(!BG_ContactActorRow(NULL,50,&bad,100));
    assert(!BG_ContactActorRow(NULL,100,&x,100) && !BG_ContactActorRow(NULL,50,&x,101));
    assert(kind(&x)==-1 && !BG_ContactActorRow(row+6,50,&x,100));
    report("change_height");
    x=row[1];x.number=7;x.solid=0x68010f;
    advance(150,&x,1);assert(!chosen[7]);report("reuse_item");
    x=actor(7,epoch,3,200,72,0,0);
    advance(200,&x,1);expect(7,1,72);report("reuse_actor");
    x=actor(7,epoch,3,250,72,0,1);
    advance(250,&x,1);expect(7,1,72);report("teleport");
    advance(300,NULL,0);assert(!chosen[7]);report("absent");
    assert(!cg_entities[7].currentValid);
    x=actor(7,epoch,3,350,72,0,1);
    advance(350,&x,1);expect(7,1,72);report("return");
    x.cod1TurretActorTick=400;x.solid=0;
    advance(400,&x,1);expect(7,0,72);report("clear_solid");
    x=actor(7,epoch,3,450,72,0,1);
    advance(450,&x,1);expect(7,0,0);report("restore_solid");
    x=actor(7,epoch,4,500,24,0,1);
    advance(500,&x,1);expect(7,1,24);assert(cg_entities[7].interpolate);report("new_generation");
    x=actor(7,epoch+(UINT64_C(1)<<32),4,550,72,0,1);
    advance(550,&x,1);expect(7,1,72);assert(cg_entities[7].interpolate);report("new_epoch");
    printf("PASS messages=%d bits=%d selected=%d reset_calls=%d\n",sends,bits,controls,resets);
    return 0;
}
