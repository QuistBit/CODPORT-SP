#include "g_local.h"
#include "gsc_session.h"
#include "g_cod1_entity_host.h"
static int EntitySetModel(void*,const GscEntityRef*,const char*,char*,size_t);
#include "session_fixture.inc"
level_locals_t level;
gentity_t g_entities[MAX_GENTITIES];
static uint64_t serial=55;
static int hintOpen=1,act=1,changed,sets,gets,lastSeen,stale;
static char pool[32][MAX_STRING_CHARS];
static int (*lastCurrent)(void *);
static void *lastToken;
static int EntitySpawn(void*u,const char*n,const float*x,GscEntityRef*r,char*e,size_t c){abort();return 0;}
static int EntitySpawnWithFlags(void*u,const char*n,const float*x,int32_t f,GscEntityRef*r,char*e,size_t c){abort();return 0;}
static int EntitySetModel(void*u,const GscEntityRef*q,const char*s,char*e,size_t c){abort();return 0;}
static int player(void*u,const GscPlayerNativeRequest*q,GscPlayerNativeResult*r,char*e,size_t c,int(*f)(void*),void*p){abort();return 0;}
int G_Cod1EntitySameAllocation(const GscEntityRef *q){
    return q&&q->epoch==ref.epoch&&q->slot<MAX_GENTITIES&&g_entities[q->slot].inuse&&
        (!memcmp(q,&tailRef,sizeof(*q))||!memcmp(q,&kid,sizeof(*q)));
}
int G_Cod1EntityCapture(const gentity_t *e,GscEntityRef *out){
    *out=e==g_entities+144?tailRef:kid;
    return e==g_entities+out->slot&&G_Cod1EntitySameAllocation(out);
}
static int EntityValidate(void *u,const GscEntityRef *q){return G_Cod1EntitySameAllocation(q);}
static int ActorMapAvailable(void){return map_live;}
uint64_t G_Cod1EntityMapEpoch(void){return ref.epoch;}
static int ActorPoseLease(const GscEntityRef *q,cod1ActorLease_t *out){
    if(q->slot!=145||!act)return 0;
    memset(out,0,sizeof(*out));out->entity=*q;out->serial=serial;return 1;
}
static int ActorLeaseValid(const cod1ActorLease_t *l){return act&&l->serial==serial&&G_Cod1EntitySameAllocation(&l->entity);}
static int ActorGoalBuffers(const void *p,size_t n,void *out,size_t b,char *e,size_t cap){
    return p&&n==sizeof(GscHintRequest)&&!out&&!b&&cap&&e;
}
static int ActorOverlap(const void *p,size_t n,const void *q,size_t m){return 0;}
int G_Cod1EntityStorageProtected(const void *p,size_t n){return 0;}
int G_Cod1GscTestFollowupActive(void){return 0;}
int G_Cod1GscTestUseSelectionActive(void){return hintOpen;}
void G_Cod1TriggerUse(gentity_t *e,gentity_t *o,gentity_t *a){abort();}
static void EntityError(char *e,size_t n,const char *t){if(e&&n)snprintf(e,n,"%s",t);}
#include "trigger.inc"
#include "gsc_host/g_cod1_entity_hints.inc"
static int offset(int n){n-=CS_COD1_SCRIPT_HINTS+1;CHECK(n>=0&&n<32);return n;}
static int context(void *p){return p==&level&&map_live;}
static void disrupt(int onWrite){
    if(changed)return;
    if(scenario==1&&!onWrite)level.time+=50;
    else if(scenario==2&&onWrite)++tailRef.generation;
    else if(scenario==3&&onWrite)map_live=0;
    else if(scenario==4&&!onWrite)G_Cod1HintOwnersReset();
    else if(scenario==5&&onWrite)++serial;
    else if(scenario==6&&!onWrite){
        GscHintRequest q={0};char e[16];
        CHECK(!HintStore(NULL,&q,e,sizeof(e),context,&level));
    }else if(scenario==7&&onWrite)++level.framenum;
    else return;
    ++changed;
}
void trap_GetConfigstring(int n,char *out,int cap){
    CHECK(cap>=(int)sizeof(pool[0]));
    strcpy(out,pool[offset(n)]);++gets;
    disrupt(0);
}
void trap_SetConfigstring(int n,const char *text){
    int i=offset(n);CHECK(!pool[i][0]&&strlen(text)<sizeof(pool[i]));
    strcpy(pool[i],text);++sets;
    disrupt(1);
}
static struct {int cod1MapEntities;} cgs={1};
static const char *CG_ConfigString(int n){return pool[offset(n)];}
static const char *CG_Cod1LocaleLookupObjective(const char *s){
    return !strcmp(s,"KEY_ONE")?"Use &&1":!strcmp(s,"KEY_TWO")?"Next":NULL;
}
static const char *CG_Cod1LocaleLookup(const char *s){return "unset";}
static const char *CG_Cod1PromptLocalize(const char *s){return "other";}
static const char *CG_Cod1PromptUseKey(void){return "E";}
#define Q_stricmp _stricmp
#include "display.inc"
static int observe(void *u,const GscHintRequest *q,char *e,size_t cap,int(*cur)(void*),void *token){
    CHECK(cur(token)&&q->now_ms==level.time&&q->now_ms==17100);
    if(lastCurrent){CHECK(!lastCurrent(lastToken));++stale;}
    lastCurrent=cur;lastToken=token;
    ++calls;
    const GscHintHost *h=G_Cod1HintHost();
    if(scenario==8)((GscHintRequest*)q)->message[0]^=1;
    int ok=h->invoke(h->user,q,e,cap,cur,token);
    if(scenario)CHECK(!ok);
    if(!scenario){
        CHECK(ok);
        int target=G_Cod1HintIndex(g_entities+q->owner.slot);
        switch(calls){
        case 1: CHECK(target==1&&sets==1&&!strcmp(pool[0],"H:KEY_ONE\x15")&&!strcmp(display(target),"Use E"));break;
        case 2: CHECK(target==1&&sets==1);break;
        case 3: CHECK(target==2&&sets==2&&!strcmp(pool[1],"H:KEY_ONE\x15""12\x14""KEY_TWO\x15"));break;
        case 4: CHECK(!target&&q->clear&&sets==2);break;
        case 5: CHECK(target==1&&sets==2);break;
        case 6: CHECK(target==3&&sets==3&&!strcmp(pool[2],"H:key_one\x15"));break;
        default:abort();
        }
    }
    return ok;
}
static void reset(void){
    gentity_t *e=g_entities+144;
    memset(g_entities,0,sizeof(g_entities));memset(pool,0,sizeof(pool));
    map_live=act=hintOpen=1;sets=gets=changed=reads=releases=calls=0;
    error[0]=0;level.time=17000;level.framenum=1;
    tailRef=ref;kid=ref;kid.slot=145;
    e->inuse=qtrue;e->classname="trigger_use";e->use=G_Cod1TriggerUse;
    e->s.eType=ET_INVISIBLE;e->r.contents=CONTENTS_TRIGGER;e->r.bmodel=qtrue;
    e->r.linked=qtrue;e->r.svFlags=SVF_NOCLIENT;e->s.modelindex=27;
    g_entities[145].inuse=qtrue;
    G_Cod1HintOwnersReset();
}
static void test(void){
    reset();
    GscSession *s=make();CHECK(s);
    GscPlayerNativeHost p={NULL,player};
    GscMapExecutionCertificate cm={ref.epoch,map};
    GscHintHost h={NULL,observe};
    uint64_t id=0,gen=0;
    CHECK(gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
    CHECK(!gsc_session_select_hints(s,&h,error,sizeof(error)));error[0]=0;
    CHECK(gsc_session_select_root_map(s,&cm,error,sizeof(error)));
    CHECK(gsc_session_select_hints(s,&h,error,sizeof(error)));
    CHECK(!gsc_session_select_hints(s,&h,error,sizeof(error)));error[0]=0;
    CHECK(gsc_session_select_r237_frame_buckets(s,error,sizeof(error)));
    CHECK(gsc_session_select_r243_thread_start(s,error,sizeof(error)));
    strcpy(source,"main(){wait 0.05;t=getent(\"trigger\",\"targetname\");a=getent(\"actor\",\"targetname\");");
    if(scenario==5)strcat(source,"a setHintString(&\"KEY_ONE\");}");
    else strcat(source,"t setHintString(&\"KEY_ONE\");a sethintstring(&\"KEY_ONE\");"
         "a setHintString(&\"KEY_ONE\",\"12\",&\"KEY_TWO\");t setHintString(\"\",&\"IGNORED\");"
         "t setHintString(&\"KEY_ONE\");a setHintString(&\"key_one\");}");
    CHECK(gsc_session_prepare_program(s,"diagnostic/tree.gsc",1,&id,error,sizeof(error)));
    CHECK(gsc_session_prepare_runtime(s,id,error,sizeof(error)));
    if(backend)CHECK(gsc_session_select_stack_vm(s,id,error,sizeof(error)));
    CHECK(!gsc_session_select_hints(s,&h,error,sizeof(error)));error[0]=0;
    CHECK(gsc_session_start(s,id,17000,error,sizeof(error)));
    int ok=1;
    for(int tick=1;tick<=3&&!calls;tick++){
        level.time=17000+tick*50;level.framenum++;
        ok=gsc_session_r237_frame_begin(s,id,level.time,&gen,error,sizeof(error));
        if(ok)ok=gsc_session_r237_frame_phase_slice(s,id,gen,0,NULL,error,sizeof(error));
        if(ok)ok=gsc_session_r237_frame_phase_slice(s,id,gen,1,NULL,error,sizeof(error));
        if(!ok)break;
    }
    CHECK(calls&&lastCurrent&&!lastCurrent(lastToken));
    if(!scenario){
        CHECK(ok&&calls==6&&sets==3);
        CHECK(G_Cod1HintIndex(g_entities+144)==1&&G_Cod1HintIndex(g_entities+145)==3);
        ++serial;CHECK(!G_Cod1HintIndex(g_entities+145));
        ++tailRef.generation;CHECK(!G_Cod1HintIndex(g_entities+144));
    }else{
        CHECK((scenario==3?ok:!ok)&&calls==1&&!cod1HintOwners[144].kind&&!cod1HintOwners[145].kind);
        CHECK(changed==(scenario!=8));
        if(scenario==3){
            GscSessionSnapshot view;CHECK(gsc_session_snapshot(s,&view));
            CHECK(view.state==GSC_SESSION_COMPLETED);printf("expired state=%d expected=%d\n",view.state,GSC_SESSION_COMPLETED);
        }
    }
    CHECK(reads==releases);
    printf("vm=%d case=%d calls=%d reads=%d writes=%d frame_result=%d\n",backend,scenario,calls,gets,sets,!!ok);
    map_live=1;CHECK(gsc_session_destroy(s,NULL,0));
}
static void full(void){
    scenario=0;reset();
    GscHintRequest q={0};q.owner=tailRef;q.now_ms=level.time;
    for(int k=0;k<32;k++){
        sprintf(q.message,"ROW%d",k);
        CHECK(HintStore(NULL,&q,error,sizeof(error),context,&level));
        CHECK(G_Cod1HintIndex(g_entities+144)==k+1);
    }
    CHECK(gets==560&&sets==32);
    strcpy(q.message,"FULL");CHECK(!HintStore(NULL,&q,error,sizeof(error),context,&level));
    CHECK(G_Cod1HintIndex(g_entities+144)==32);
    strcpy(q.message,"ROW31");q.owner=kid;
    CHECK(HintStore(NULL,&q,error,sizeof(error),context,&level)&&sets==32&&gets==624);
    q.clear=1;q.message[0]=0;
    CHECK(HintStore(NULL,&q,error,sizeof(error),context,&level)&&!G_Cod1HintIndex(g_entities+145));
    CHECK(G_Cod1HintIndex(g_entities+144)==32);
    hintOpen=0;CHECK(!G_Cod1HintIndex(g_entities+144));hintOpen=1;
    ++ref.epoch;CHECK(!G_Cod1HintIndex(g_entities+144));
    reset();strcpy(pool[0],"L:KEY_ONE");CHECK(!strcmp(display(1),"Use E"));
    q.owner=tailRef;q.clear=0;strcpy(q.message,"OTHER");
    CHECK(!HintStore(NULL,&q,error,sizeof(error),context,&level)&&!sets);
    CHECK(!display(0)[0]&&!display(255)[0]);
    printf("pool=32 capacity_refusal=1 reuse=1 clear=1 epoch=1 foreign=1\n");
}
int main(void){
    setvbuf(stdout,NULL,_IONBF,0);
    for(backend=0;backend<2;backend++)for(scenario=0;scenario<=8;scenario++)test();
    full();CHECK(stale==27);printf("PASS hints stale=%d\n",stale);return 0;
}
#include "gsc_postcohort_private.h"
int G_Cod1ActorPostCohortNative(GscSession*s,uint64_t i,uint64_t r,const void*l,char*e,size_t c){abort();return 0;}
int G_Cod1ActorPostCohortNativeCheck(GscSession*s,uint64_t i,uint64_t r,const void*l){abort();return 0;}
int G_Cod1ActorPostCohortNativeFinish(GscSession*s,uint64_t i,uint64_t r,const void*l,int ok){abort();return 0;}
