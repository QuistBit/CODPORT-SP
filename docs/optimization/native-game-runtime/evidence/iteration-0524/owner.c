/* Map selection and the receiver of the actual GAME combat ticket.
 * Only the map, clock, initial owner state and ENGINE services are controlled. */
#define G_Cod1MapEntities ProbeMapEntities
#include "gsc_host/g_cod1_gsc_test.c"
#include <assert.h>
#include "samples.inc"
extern int fault;
static GscNativeTurretEvents retired;
static unsigned calls,duplicates,rejected,verified;
static int (*previous)(void*);
static void*key;
static void check_retired(void){
    if(retired.token){
        GscEntityRef v={77,146,3},a={77,144,3};
        assert(!retired.current(retired.context,retired.token));
        assert(!retired.begin(retired.context,retired.token,&v,&a));
        assert(!retired.emit(retired.context,retired.token,GSC_NATIVE_TURRET_DAMAGE,1));
        assert(!retired.end(retired.context,retired.token));
    }
}
static int observe(void*u,const GscTurretRequest*q,GscTurretReply*out,char*why,size_t cap,int(*cur)(void*),void*p){
    assert(u==gscTestSession&&q&&q->now_ms==17050&&cur(p)==1&&p&&out->kind==-1);
    assert(q->entity.epoch==77&&q->entity.generation==3&&q->entity.slot==(samples[fault].issue==3?146:145));
    assert(gsc_session_map_turret_pending(u,q,out,why,cap,cur,p));
    if(previous)assert(key!=p&&!previous(key));
    check_retired();previous=cur;key=p;
    GscTurretRequest copy=*q;GscTurretReply other={0x5abcea};char err[384]={0};
    GscNativeTurretEvents temp={0};
    assert(!GscMapTurretDispatch(u,&copy,out,why,cap,cur,p)&&out->kind==-1);
    assert(!GscMapTurretDispatch(u,q,&other,why,cap,cur,p)&&other.kind==0x5abcea);
    assert(!GscMapTurretDispatch(u,q,out,err,cap,cur,p)&&out->kind==-1);
    assert(!GscMapTurretDispatch(u,q,out,why,cap-1,cur,p)&&out->kind==-1);
    assert(!GscMapTurretDispatch(u,q,out,why,cap,cur,NULL)&&out->kind==-1);
    assert(!GscMapTurretDispatch(NULL,q,out,why,cap,cur,p)&&out->kind==-1);
    assert(gsc_session_native_turret_events(u,gscTestId,cur,p,&temp)!=1&&!temp.token);
    rejected+=7;
    int ok=GscMapTurretDispatch(u,q,out,why,cap,cur,p);
    GscTurretReply saved=*out;
    assert(!gameNativeTurret&&!gsc_session_map_turret_pending(u,q,out,why,cap,cur,p));
    assert(!GscMapTurretDispatch(u,q,out,why,cap,cur,p)&&!memcmp(&saved,out,sizeof(saved)));
    duplicates++;
    assert(gsc_session_native_turret_events(u,gscTestId,cur,p,&temp)!=1&&!temp.token);
    rejected++;
    if(q->kind==GSC_TURRET_SHOOT)calls++;
    if(ok)assert(out->kind==GSC_TURRET_RESULT_VOID);
    return ok;
}
int select_commands(GscSession*s,char*why,size_t cap){
    if(samples[fault].direct)return GscMapSelectTurretCommands(s,why,cap);
    GscTurretHost actual={s,observe};
    return gsc_session_select_map_turret_commands(s,&actual,why,cap)&&
        gsc_session_select_native_turret_events(s,why,cap);
}
void open_game(GscSession*s,uint64_t id){
    assert(!gameNativeTurret&&!gscTestSession&&!gscTestBusy);
    check_retired();previous=NULL;key=NULL;
    calls=duplicates=verified=rejected=0;
    gscTestSession=s;gscTestId=id;gscTestEntityMode=43;gscTestStopRequested=gscTestCompleted=0;
    assert(GscTestEnter());
}
void inspect(int phase){
    GameNativeTurretScope*o=gameNativeTurret;
    if(phase<0){assert(!o&&!gscTestStopRequested);return;}
    assert(o&&o->phase==phase&&GscNativeTurretScopeCurrent(o)&&!o->checking);
    assert(o->placed==GscMapEventPlaced&&o->services.token);
    if(phase==4)assert(o->ticket&&o->victim.slot==146&&o->attacker.slot==144);
    if(!phase&&o->services.token!=retired.token){
        GscNativeTurretEvents temp={0};
        check_retired();
        if(previous){
            assert(gsc_session_native_turret_events(gscTestSession,gscTestId,previous,key,&temp)!=1&&!temp.token);
            rejected++;
        }
        retired=o->services;verified++;
    }
}
void close_game(void){
    const Sample*s=samples+fault;
    assert(!gameNativeTurret&&gscTestBusy&&!gscTestStopRequested);
    check_retired();if(previous)assert(!previous(key));
    if(!s->direct)assert(calls==(s->issue?1:s->calls));
    assert(verified==(s->issue?(s->issue>3):s->calls));
    printf("operations=%u prepost=%u replay=%u typed=%u ",calls,rejected,duplicates,verified);
    GscTestLeave();gscTestSession=NULL;gscTestId=0;
}
