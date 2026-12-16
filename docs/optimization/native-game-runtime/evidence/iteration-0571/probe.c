/* Execute the private scan on real GAME reservations. Synthetic team,
 * observation and pose inputs. No perception/visibility provider is claimed. */
#define G_Cod1MapEntities ProbeMapEntities
#include "gsc_host/g_cod1_entity_host.c"
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
qboolean ProbeMapEntities(void){return qtrue;}
static gclient_t clients[4];
static unsigned slot(unsigned i){return i<32?144+i:i-32;}
static GscEntityRef ref(unsigned i){GscEntityRef r={77,slot(i),5+i};return r;}
static void getn(FILE*h,void*out,unsigned n){assert(fread(out,4,n,h)==n);}
static unsigned get1(FILE*h){unsigned v;getn(h,&v,1);return v;}
static int denied,drifts;
static unsigned empty,issued,ranked,called,wrapping,stopped,models;
static void check_drifts(const cod1ActorLease_t*l,const C1VisibilityPlan*plan,int index){
    cod1ActorLease_t q={0},save=q;
    C1VisibilityPlan c=*plan;
    Cod1ObservationTarget*b=cod1Actors[l->actorIndex].observationTargets+index;
    ++b->serial;assert(ActorVisibilityNext(&c,&q)==C1PER14_INVALID);--b->serial;
    ++level.time;c=*plan;assert(ActorVisibilityNext(&c,&q)==C1PER14_INVALID);--level.time;
    ++level.framenum;c=*plan;assert(ActorVisibilityNext(&c,&q)==C1PER14_INVALID);--level.framenum;
    ++cod1EntityGeneration[slot(index)];c=*plan;assert(ActorVisibilityNext(&c,&q)==C1PER14_INVALID);
    --cod1EntityGeneration[slot(index)];
    ++cod1Sentients[index].defaults.team;c=*plan;assert(ActorVisibilityNext(&c,&q)==C1PER14_INVALID);--cod1Sentients[index].defaults.team;
    ++cod1EntityEpoch;c=*plan;assert(ActorVisibilityNext(&c,&q)==C1PER14_INVALID);--cod1EntityEpoch;
    c=*plan;++c.observer.serial;assert(ActorVisibilityNext(&c,&q)==C1PER14_INVALID);
    assert(!memcmp(&q,&save,sizeof(q)));
    drifts+=7;
}
static void run(FILE*h,unsigned ordinal){
    unsigned self=get1(h),now=get1(h),start=get1(h),stop=get1(h),count=get1(h),queries=get1(h),final=get1(h);
    unsigned cells[36][6],list[36][2],ids[36];
    cod1ActorLease_t lease[36],*l=lease+self;
    cod1ActorRecord_t*a;
    C1VisibilityPlan plan;
    char error[512]={0};
    assert(self<32&&count<=35&&queries<=count);
    getn(h,cells,36*6);getn(h,list,count*2);getn(h,ids,queries);
    ActorPoolReset();level.time=now;level.framenum=ordinal+1;
    cod1EntityEpoch=77;cod1EntityActive=cod1EntityReady=1;
    level.maxclients=4;level.clients=clients;level.num_entities=176;g_gametype.integer=GT_SINGLE_PLAYER;
    for(unsigned i=0;i<36;i++){
        GscEntityRef q=ref(i);
        gentity_t*e=g_entities+q.slot;memset(e,0,sizeof(*e));
        e->inuse=qtrue;e->s.number=q.slot;e->r.svFlags=SVF_NOCLIENT;cod1EntityGeneration[q.slot]=q.generation;
        memcpy(e->r.currentOrigin,cells[i]+3,12);
        if(i<32){if(!G_Cod1ActorReserve(&q,lease+i,error,sizeof(error))){printf("reserve %u %u %s\n",ordinal,i,error);abort();}}
        else{
            e->client=clients+q.slot;e->client->pers.connected=CON_CONNECTED;
            assert(G_Cod1PlayerSentientReserve(&q,lease+i,NULL,0));
        }
        assert(lease[i].sentientIndex==i&&ActorLeaseValid(lease+i));
        cod1Sentients[i].defaults.team=cells[i][1];
    }
    a=cod1Actors+l->actorIndex;
    for(unsigned i=0;i<36;i++){
        if(cells[i][0]>>31)assert(G_Cod1ActorRelease(lease+i,NULL,0));
        else{
            cod1Sentients[i].activation=cells[i][0];
            assert(ActorObservationWriteBody(l,cod1Sentients+i,lease+i));
            a->observations.row[i].word[2]=cells[i][2];
        }
    }
    a->nativeVisibilityQueriesF0=start;
    c1per14Memory_t before=a->observations;
    assert(ActorVisibilityCollect(l,&plan)&&plan.count==count);
    for(unsigned j=0;j<count;j++){
        if(plan.list[j].index!=list[j][0]||plan.list[j].priority!=list[j][1]){
            printf("sample %u pair %u got %u/%08x need %u/%08x\n",ordinal,j,plan.list[j].index,plan.list[j].priority,list[j][0],list[j][1]);
            abort();
        }
    }
    ranked+=count;
    /* The real provider admits exhaustion. The open eye query cannot yet
     * cause a counter increment, pose change or fabricated successful exit. */
    assert(ActorSpawnNative6AA70(l,error,sizeof(error))==!queries);
    if(queries){assert(strstr(error,"native6A2B0 eye query required"));++denied;check_drifts(l,&plan,ids[0]);}
    else{assert(!error[0]);++empty;}
    assert(a->nativeVisibilityQueriesF0==start&&!memcmp(&before,&a->observations,sizeof(before)));
    for(unsigned j=0;j<=queries;j++){
        cod1ActorLease_t out={0};int idx=ActorVisibilityNext(&plan,&out);
        if(j==queries){assert(idx==C1PER14_NONE&&!out.serial);break;}
        assert(idx==(int)ids[j]&&!memcmp(&out,lease+idx,sizeof(out)));++called;
        if(out.kind==COD1_ACTOR_LEASE_PLAYER)++models;
        /* Same explicit input as at the intercepted original dispatch. */
        if(j+1==stop){++a->nativeVisibilityQueriesF0;++stopped;}
    }
    if(final<start)++wrapping;
    assert(final==a->nativeVisibilityQueriesF0&&!memcmp(&before,&a->observations,sizeof(before)));
    ++issued;
}
int main(void){
    _set_error_mode(_OUT_TO_STDERR);setbuf(stdout,NULL);
    FILE*h=fopen("order.bin","rb");assert(h&&sizeof(unsigned)==4);
    for(unsigned k=0;k<1944;k++)run(h,k);
    assert(fgetc(h)==EOF&&!ferror(h));fclose(h);ActorPoolReset();
    printf("runs=%u ranked=%u calls=%u player=%u stop=%u wrap=%u empty=%u refused=%d drift=%d\n",
        issued,ranked,called,models,stopped,wrapping,empty,denied,drifts);
    assert(issued==1944&&ranked==22452&&called==6196&&empty==915&&denied==1029&&
        stopped==667&&wrapping==227&&models&&drifts==7203);
    puts("PASS 1944");
    return 0;
}
