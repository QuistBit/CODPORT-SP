/* Real GAME factory and registry. Map marker, CW family selection, time,
 * binding of already registered items and world link service are controlled. */
#define G_Cod1MapEntities ProbeMapEntities
#include "gsc_host/g_cod1_gsc_test.c"
#include <assert.h>
#include "samples.inc"
static const char name[]="mg42_bipod_unmanned";
static int read_resource(const char*path,char*data,int capacity){
    int n=0;
    assert(!strcmp(path,"weapons/sp/mg42_bipod_unmanned"));
    printf("?%s\n",path);
    assert(fread(&n,4,1,stdin)==1&&n==724&&capacity>n);
    assert(fread(data,1,n,stdin)==(size_t)n);
    data[n]=0;return n;
}
int select_factory(GscSession*s,char*why,size_t cap){
    return gsc_session_select_turret_spawn(s,&gscTurretFactoryHost,why,cap);
}
void open_factory(GscSession*s,uint64_t id){
    assert(!gscFactoryTurretBusy&&!gscFactoryTurrets->present);
    gscTestSession=s;gscTestId=id;gscTestEntityMode=43;gscTestStopRequested=gscTestCompleted=0;
    gscSoundEpoch=77;memset(gscSoundIndices,0,sizeof(gscSoundIndices));
    CW_ResetRegistry();assert(CW_AddFamily(read_resource,name)==0&&CW_Count()==1);
    memset(&gscTestItem,0,sizeof(gscTestItem));gscTestItemInitialization=0;
    gscTestItem.session=s;gscTestItem.id=id;gscTestItem.map_epoch=77;gscTestItem.epoch=3;
    gscTestItem.incarnation=91;gscTestItem.mode=43;gscTestItem.owned=1;
    gscTestItem.fingerprint=CI_Fingerprint();gscTestItem.registry_revision=CW_RegistryRevision();
    gscTestItem.registered[1]=gscTestItem.complete[1]=1;
}
static GscTurretFactoryRow expected;
static int began;
int map_dispatch(void*u,const GscTurretRequest*q,GscTurretReply*out,char*why,size_t cap,int(*cur)(void*),void*p){
    assert(!gameNativeTurret);
    return GscMapTurretDispatch(u,q,out,why,cap,cur,p);
}
int direct_selection(GscSession*s,char*why,size_t cap){return GscMapSelectTurretCommands(s,why,cap);}
void before_factory(uint64_t program){
    GscTurretFactoryRow*r=gscFactoryTurrets;
    if(!began){
        assert(r->present&&r->committed&&r->serial&&r->owner.slot==147&&r->owner.epoch==77&&
            r->owner.generation==3&&r->program==program&&GscTurretFactoryThreadCurrent(&r->owner,r->serial));
        assert(r->record.flags==0x1003&&!r->record.state&&r->record.private78==-1&&r->record.team==3&&
            r->handler==13&&r->due==17150);
        expected=*r;began=1;
    }
    assert(!memcmp(&expected,r,sizeof(expected)));
}
void expect_factory(const Operation*op,int success,int failure){
    GscTurretFactoryRow*r=gscFactoryTurrets;
    assert(!gscFactoryTurretBusy&&began);
    if(op->slot==147){
        assert(expected.record.team==op->before);
        if(success)expected.record.team=op->after;
        if(failure==13)expected.record.flags^=0x40;
        if(failure==14)expected.record.state++;
        if(failure==16)expected.serial++;
        if(failure==17)expected.program++;
        if(failure==18)expected.committed=0;
        if(failure==22)expected.record.team=2;
    }
    assert(!memcmp(&expected,r,sizeof(expected)));
    if(success)assert(GscTurretFactoryThreadCurrent(&r->owner,r->serial));
}
void alter_factory(int why,int slot){
    GscTurretFactoryRow*r=gscFactoryTurrets;
    if(slot==145){
        assert(why==15&&r->present&&!gscFactoryTurrets[1].present);
        gscFactoryTurrets[1].present=1;gscFactoryTurrets[1].owner=(GscEntityRef){77,145,3};return;
    }
    assert(gscFactoryTurretBusy&&slot==147);
    switch(why){
    case 13:r->record.flags^=0x40;break;
    case 14:r->record.state++;break;
    case 16:r->serial++;break;
    case 17:r->program++;break;
    case 18:r->committed=0;break;
    case 19:gscTestItem.incarnation++;break;
    case 20:assert(!G_Cod1TurretFactoryMapCleanup());break;
    case 21:CW_ResetRegistry();break;
    case 22:r->record.team=2;break;
    default:assert(0);
    }
}
int close_factory(void){
    GscEntityRef ref={77,147,3};
    GscTurretFactoryRow*r=gscFactoryTurrets;
    int team=r->record.team;
    assert(r->present&&r->record.private78==-1&&!gameNativeTurret);
    assert(!gscFactoryTurretBusy&&G_Cod1TurretFactoryBeforeFree(&ref)&&!G_Cod1TurretFactoryOwns(&ref));
    if(gscFactoryTurrets[1].present){
        ref.slot=145;assert(G_Cod1TurretFactoryBeforeFree(&ref));
    }
    began=0;gscTestSession=NULL;gscTestId=0;gscFactoryTurretCancelled=0;
    return team;
}
