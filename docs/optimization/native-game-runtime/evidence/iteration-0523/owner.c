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
void start_factory(const Original*r,uint64_t program){
    GscTurretFactoryRow*t=gscFactoryTurrets;
    assert(t->present&&t->committed&&t->serial&&t->owner.slot==145&&t->owner.epoch==77&&
       t->owner.generation==3&&t->program==program&&GscTurretFactoryThreadCurrent(&t->owner,t->serial));
    assert(t->record.flags==0x1003&&!t->record.state&&t->handler==13&&t->due==17150);
    /* Seed only the two observed private fields. Other constructor values
     * must survive until the next real controller frame. */
    t->record.flags=r->before[1];t->record.state=r->state;
    expected=*t;
}
void check_factory(const Original*r,int outcome,int failure){
    GscTurretFactoryRow*t=gscFactoryTurrets;
    assert(!gscFactoryTurretBusy);
    if(outcome)expected.record.flags=r->after[1];
    if(failure==13)expected.record.flags^=0x40;
    if(failure==14)expected.record.state++;
    if(failure==16)expected.serial++;
    if(failure==17)expected.program++;
    if(failure==18)expected.committed=0;
    assert(!memcmp(&expected,t,sizeof(expected)));
    if(outcome)assert(GscTurretFactoryThreadCurrent(&t->owner,t->serial));
}
void alter_factory(int why,int factory){
    GscTurretFactoryRow*t=gscFactoryTurrets;
    if(!factory){
        assert(why==15&&!t->present);
        ++gscFactoryTurretSerial;t->present=1;t->owner=(GscEntityRef){77,145,3};return;
    }
    assert(gscFactoryTurretBusy);
    switch(why){
    case 13:t->record.flags^=0x40;break;
    case 14:t->record.state++;break;
    case 16:t->serial++;break;
    case 17:t->program++;break;
    case 18:t->committed=0;break;
    case 19:gscTestItem.incarnation++;break;
    case 20:assert(!G_Cod1TurretFactoryMapCleanup());break;
    case 21:CW_ResetRegistry();break;
    default:assert(0);
    }
}
void close_factory(void){
    GscEntityRef ref={77,145,3};
    assert(!gscFactoryTurretBusy&&G_Cod1TurretFactoryBeforeFree(&ref)&&!G_Cod1TurretFactoryOwns(&ref));
    gscTestSession=NULL;gscTestId=0;gscFactoryTurretCancelled=0;
}
