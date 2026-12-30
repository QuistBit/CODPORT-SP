/* Registration half of the differential host. This includes the same
 * unmodified input parser, Session, server bank and clock as the public
 * registration test. A second translation unit owns the real drop. */
#include "registration.inc"

DropChecks witness;
static int total_cases,rejected;
static int offer_drop(int version,int bytes,int width){
    return G_Cod1AcceptDropRegistrationReads(COD1_MODEL_RESOURCE_REFERENCE_VERSION+version,
        sizeof(cod1ModelResourceReference_t)+bytes,MAX_STRING_CHARS+width);
}
static void check_contract(void){
    reset(0);
    CHECK(offer_drop(0,0,0)==-1 && !G_Cod1DropRegistrationReadsActive());
    CHECK(offer(0,0,0)==COD1_REGISTRATION_READ_API);
    CHECK(offer_drop(0,0,0)==-1 && !G_Cod1DropRegistrationReadsActive());
    CHECK(G_Cod1AcceptModelReads(CS_MODELS,MAX_MODELS,MAX_QPATH)==COD1_MODEL_READ_API);
    CHECK(G_Cod1RegistrationReadsActive()&&!G_Cod1DropRegistrationReadsActive());
    CHECK(offer_drop(1,0,0)==-1&&offer_drop(0,-1,0)==-1&&offer_drop(0,0,-1)==-1);
    CHECK(G_Cod1RegistrationReadsActive()&&!G_Cod1DropRegistrationReadsActive());
    CHECK(offer_drop(0,0,0)==COD1_DROP_REGISTRATION_API&&G_Cod1DropRegistrationReadsActive());
    CHECK(G_Cod1AcceptModelReads(CS_MODELS,MAX_MODELS-1,MAX_QPATH)==-1);
    CHECK(!G_Cod1DropRegistrationReadsActive());
    CHECK(G_Cod1AcceptModelReads(CS_MODELS,MAX_MODELS,MAX_QPATH)==COD1_MODEL_READ_API);
    CHECK(G_Cod1RegistrationReadsActive()&&!G_Cod1DropRegistrationReadsActive());
    CHECK(offer_drop(0,0,0)==COD1_DROP_REGISTRATION_API);
    CHECK(offer(1,0,0)==-1&&!G_Cod1DropRegistrationReadsActive());
    CHECK(offer(0,0,0)==COD1_REGISTRATION_READ_API&&!G_Cod1DropRegistrationReadsActive());
    CHECK(offer_drop(0,0,0)==COD1_DROP_REGISTRATION_API);
    dllEntry(NULL);
    CHECK(!G_Cod1DropRegistrationReadsActive()&&!G_Cod1RegistrationReadsActive());
    cod1WeaponRegistrationRow_t sample;
    CHECK(!G_Cod1ReadDropWeaponRegistration(&sample,NULL,0));
}
int trap_Cod1ModelPrecache(const cod1ModelPrecache_t *request){
    int slot=lookup(request->name);
    CHECK(witness.mode==WORLD&&request->version==COD1_PRECACHE_VERSION&&request->bytes==sizeof(*request));
    CHECK(slot>0);event(6000u+(unsigned)slot);
    if(witness.fault==RESET_WORLD)reset_now();
    if(witness.fault==WORLD_PRECACHE)change_source(RAW_CHANGED);
    return witness.fault==WORLD_REFUSED ? 0 : MAX_MODELS-slot;
}
int G_Cod1ScriptModelResolve(const char *name,const char **out){
    int slot=lookup(name);
    CHECK(witness.mode==WORLD&&slot>0&&out);event(7000u+(unsigned)slot);
    if(witness.fault==WORLD_RESOLVE)change_source(RAW_REVISION);
    *out=models[slot];return slot;
}
void change_source(int cause){
    switch(cause){
    case SPAWN_BYTES:case LINK_BYTES:case RAW_CHANGED:
        cwDefs[47].text[CW_TEXT_SIZE-1]^=1;break;
    case SPAWN_ROOT:cwFamilyRoot[47]=(cwFamilyRoot[47]+1)%48;break;
    case LINK_TOKEN:cwDefs[47].value[0]=cwDefs[0].text;break;
    case SPAWN_BANK:case RAW_MODEL:++bank;break;
    case SESSION_CLOCK:++session.view.logical_ms;break;
    case RAW_REVISION:cwRegistryMutationDepth=1;break;
    case SPAWN_REVOKE:case LINK_REVOKE:
        CHECK(offer_drop(1,0,0)==-1&&!G_Cod1DropRegistrationReadsActive());break;
    default:CHECK(0);
    }
}
static int sample(int mode,int selected,cod1WeaponRegistrationRow_t *row,
                  int reason,int callback,int alloc,int failRead,int dirtyRead){
    int root=cwFamilyRoot[47];
    const char *token=cwDefs[47].value[0];
    char tail=cwDefs[47].text[CW_TEXT_SIZE-1];
    reset(mode!=LEGACY);
    memset(&witness,0,sizeof(witness));
    witness.mode=mode;witness.fault=reason;
    witness.fail_callback=callback;witness.fail_allocation=alloc;
    badAt=failRead;tamperAt=dirtyRead;
    if(mode==PUBLISHED || mode==UNKNOWN || mode==ALIASED || mode==WORLD || mode==ADJACENT_DROP)
        CHECK(offer_drop(0,0,0)==COD1_DROP_REGISTRATION_API);
    int ok=run_drop(selected,row!=NULL,row);
    CHECK(!weaponRegistrationGuard.active&&!weaponRegistrationGuard.cancelled);
    cwDefs[47].text[CW_TEXT_SIZE-1]=tail;cwDefs[47].value[0]=token;
    cwFamilyRoot[47]=root;cwRegistryMutationDepth=0;
    CHECK(CAR_Current(&base));
    ++total_cases;rejected+=!ok;
    return ok;
}
static void compare(const DropChecks *before){
    CHECK(before->spawns==witness.spawns&&before->links==witness.links);
    CHECK(before->calls==witness.calls&&before->rollback==witness.rollback);
    CHECK(before->registered==witness.registered&&before->material==witness.material);
    CHECK(before->effective_weapon==witness.effective_weapon);
    CHECK(before->clip==witness.clip&&before->reserve==witness.reserve);
    CHECK(before->events==witness.events&&!memcmp(before->order,witness.order,sizeof(witness.order)));
}
static int terminal_trial(int mode,int target,int seed,int bad){
    reset(1);
    memset(&witness,0,sizeof(witness));witness.mode=mode;
    if(mode==PUBLISHED||mode==ADJACENT_DROP)CHECK(offer_drop(0,0,0)==COD1_DROP_REGISTRATION_API);
    int status=run_terminal(target,seed,bad);
    CHECK(!weaponRegistrationGuard.active && !weaponRegistrationGuard.cancelled);
    return status;
}
static int terminal_pair(int target,int seed,int bad){
    int status=terminal_trial(OLD,target,seed,bad);
    DropChecks before=witness;
    int count=reads,next_draw=rand();
    if(status)snapshot_drop(0);
    CHECK(status==terminal_trial(PUBLISHED,target,seed,bad));
    CHECK(count==reads && before.ammo_draws==witness.ammo_draws && next_draw==rand());
    compare(&before);
    if(status)snapshot_drop(1);
    CHECK(status==terminal_trial(ADJACENT_DROP,target,seed,bad));
    CHECK(count==reads && before.ammo_draws==witness.ammo_draws && next_draw==rand());
    compare(&before);
    if(status)snapshot_drop(1);
    return status;
}
static void terminal_matrix(void){
    const int seeds[]={1,333,918,2077};
    int fg42=CW_Find("fg42")+1;
    int completed=0,checked=0,loaded=0,reserve=0;
    CHECK(fg42>0);
    for(unsigned pos=0;pos<sizeof(seeds)/sizeof(seeds[0]);++pos){
        for(int k=1;k<=CW_Count();++k){
            int ok=terminal_pair(k,seeds[pos],0);
            CHECK(ok==0||ok==1);
            ++checked;completed+=ok;
            if(ok){loaded+=witness.clip>0;reserve+=witness.reserve>0;}
            if(k==fg42 && pos==0){
                CHECK(ok);
                printf("FG42 seed=1 calls=%d imports=%d clip=%d reserve=%d ammo draws=%d\n",
                       witness.calls,reads,witness.clip,witness.reserve,witness.ammo_draws);
            }
        }
    }
    for(int f=1;f<=6;++f){CHECK(terminal_pair(fg42,1,f)==2);++checked;}
    CHECK(completed && loaded && reserve);
    printf("%d paired throw cases, %d completed, %d with clip, %d with reserve, 6 targeted refusals\n",
           checked,completed,loaded,reserve);
}
static void reset_trial(int mode,int stage,int nonlocal_exit){
    int selected=CW_Find("fg42")+1;
    CHECK(selected>0 && stage>=0 && stage<=3);
    reset(mode!=LEGACY);
    memset(&witness,0,sizeof(witness));
    witness.mode=mode;witness.fault=RESET_REGISTER+stage;
    if(mode==PUBLISHED || mode==UNKNOWN || mode==WORLD || mode==ADJACENT_DROP)
        CHECK(offer_drop(0,0,0)==COD1_DROP_REGISTRATION_API);
    run_reset(selected,nonlocal_exit);
    if(nonlocal_exit)return;
    CHECK(!weaponRegistrationGuard.active && !weaponRegistrationGuard.cancelled);
    reset(1);memset(&witness,0,sizeof(witness));witness.mode=PUBLISHED;
    CHECK(offer_drop(0,0,0)==COD1_DROP_REGISTRATION_API);
    CHECK(run_drop(selected,0,NULL) && witness.calls==16 && !witness.allocations);
}
static void check_adjacent(int selected,int imports){
    static const int reasons[]={SPAWN_BYTES,SPAWN_ROOT,SPAWN_CACHE,SPAWN_REVOKE,SPAWN_CANCEL,
        LINK_BODY,LINK_TOKEN,LINK_TABLE,LINK_SERIAL,LINK_REPRIME,LINK_REVOKE,LINK_REALLOCATED,
        OWNER_CHANGED,QUEUE_CHANGED,REENTER_SPAWN,UNCOVERED_BEFORE_LINK,UNCOVERED_BEFORE_MODEL};
    DropChecks before;
    /* Post-caller validation remains exact, including the tail of a
     * definition unrelated to the selected gun with unchanged revision. */
    for(int n=5;n<=16;++n){
        CHECK(!sample(UNKNOWN,selected,NULL,TAMPER_AFTER_REGISTRATION+n,0,0,0,0));
        before=witness;
        CHECK(!sample(ADJACENT_DROP,selected,NULL,TAMPER_AFTER_REGISTRATION+n,0,0,0,0));
        CHECK(witness.calls==n && witness.car_visits[n]==1);
        compare(&before);
    }
    for(int n=1;n<=16;++n){
        CHECK(!sample(UNKNOWN,selected,NULL,0,n,0,0,0));before=witness;
        CHECK(!sample(ADJACENT_DROP,selected,NULL,0,n,0,0,0));compare(&before);
    }
    for(int i=1;i<=imports;++i){
        /* Include even a violating MODEL or CS_MODELS provider. The
         * matching pre-caller check must fail before dispatch. */
        CHECK(!sample(UNKNOWN,selected,NULL,0,0,0,0,i));before=witness;
        CHECK(!sample(ADJACENT_DROP,selected,NULL,0,0,0,0,i));compare(&before);
        CHECK(!sample(UNKNOWN,selected,NULL,0,0,0,i,0));before=witness;
        CHECK(!sample(ADJACENT_DROP,selected,NULL,0,0,0,i,0));compare(&before);
    }
    for(unsigned i=0;i<sizeof(reasons)/sizeof(reasons[0]);++i){
        int ok=sample(UNKNOWN,selected,NULL,reasons[i],0,0,0,0);
        before=witness;if(ok)snapshot_drop(0);
        CHECK(sample(ADJACENT_DROP,selected,NULL,reasons[i],0,0,0,0)==ok);
        compare(&before);if(ok)snapshot_drop(1);
    }
}
int main(int argc,char **argv){
    cod1WeaponRegistrationRow_t row,other;
    DropChecks before;
    int linked=0,spawns=0,selected=0,budget=0,reads_before=0;
    install();check_contract();
    if(argc==3){reset_trial(atoi(argv[1]),atoi(argv[2]),1);return 0;}
    CHECK(argc==1);
    for(int k=1;k<=CW_Count();++k){
        reset(1);memset(&witness,0,sizeof(witness));run(k,1);
        linked+=result.count>1;
        CHECK(sample(OLD,k,&row,0,0,0,0,0)&&probes==6&&witness.entity_car==1);
        before=witness;
        CHECK(sample(PUBLISHED,k,&other,0,0,0,0,0)&&probes==4&&witness.entity_car==1);
        CHECK(!memcmp(&row,&other,sizeof(row)));
        CHECK(witness.covered==1&&!witness.allocations&&!witness.bytes);
        CHECK(!before.allocations&&!before.bytes);
        compare(&before);
        CHECK(sample(ADJACENT_DROP,k,&other,0,0,0,0,0));
        CHECK(probes==6 && witness.entity_car==2 && !memcmp(&row,&other,sizeof(row)));
        compare(&before);
        int ready=sample(OLD,k,NULL,0,0,0,0,0);
        before=witness;
        if(ready)snapshot_drop(0);
        int original_reads=reads;
        CHECK(sample(PUBLISHED,k,NULL,0,0,0,0,0)==ready);
        compare(&before);
        if(!ready)continue;
        snapshot_drop(1);
        CHECK(reads==original_reads&&probes==4);
        CHECK(before.entity_car==12&&before.calls==16);
        CHECK(witness.entity_car==5&&witness.covered==5&&witness.calls==16);
        /* Exact CAR at entry, before/after allocation, after linking and at
         * release. Check both the logical requests and actual live scans. */
        CHECK(witness.car_points==((1u<<4)|(1u<<8)|(1u<<9)|(1u<<11)|(1u<<15)));
        CHECK(before.definitions==13u*CW_Count()&&witness.definitions==6u*CW_Count());
        CHECK(witness.spawns==1&&witness.links==1&&!witness.rollback);
        CHECK(sample(ADJACENT_DROP,k,NULL,0,0,0,0,0));
        compare(&before);snapshot_drop(1);
        CHECK(!witness.covered && witness.entity_car==19 && probes==6 && reads==original_reads);
        CHECK(witness.definitions==20u*CW_Count());
        /* A shared boundary still has the preceding post, never two
         * omissions. All four imports and both write boundaries stay exact. */
        for(int n=4;n<=16;n++){
            int single=n==4||n==5||n==8||n==10||n==12||n==15||n==16;
            CHECK(witness.car_visits[n]==(single?1u:2u));
        }
        if(!selected||!strcmp(CW_Get(k-1)->name,"fg42")){
            selected=k;budget=reads-4;reads_before=reads;
        }
        ++spawns;
    }
    CHECK(linked==10&&spawns&&selected&&budget>0);
    check_adjacent(selected,reads_before);
    CHECK(sample(OLD,selected,NULL,0,0,0,0,0));before=witness;snapshot_drop(0);
    for(int i=UNKNOWN;i<=LEGACY;++i){
        CHECK(sample(i,selected,NULL,0,0,0,0,0));
        snapshot_drop(1);
        CHECK(!witness.covered&&!witness.allocations);
        CHECK(witness.entity_car==(i==LEGACY?12:24));
        compare(&before);
    }
    CHECK(sample(WORLD,selected,NULL,0,0,0,0,0));
    CHECK(probes==0&&!witness.allocations&&witness.calls==18);
    CHECK(witness.entity_car==30&&!witness.covered);
    snapshot_drop(1);
    CHECK(!sample(WORLD,selected,NULL,WORLD_PRECACHE,0,0,0,0)&&!witness.spawns);
    CHECK(!sample(WORLD,selected,NULL,WORLD_RESOLVE,0,0,0,0)&&!witness.spawns);
    CHECK(!sample(WORLD,selected,NULL,WORLD_REFUSED,0,0,0,0)&&!witness.spawns);
    CHECK(!sample(WORLD,selected,NULL,0,0,0,1,0)&&!witness.spawns);
    CHECK(sample(PUBLISHED,selected,NULL,ALIAS_PRIVATE,0,0,0,0));
    CHECK(!sample(PUBLISHED,selected,NULL,REENTER_READ,0,0,0,0));
    for(int i=1;i<=16;i++){
        CHECK(!sample(OLD,selected,NULL,0,i,0,0,0));before=witness;
        CHECK(!sample(PUBLISHED,selected,NULL,0,i,0,0,0));compare(&before);
    }
    for(int i=1;i<=budget;i++){
        CHECK(!sample(OLD,selected,NULL,0,0,0,i,0));before=witness;
        CHECK(!sample(PUBLISHED,selected,NULL,0,0,0,i,0));compare(&before);
        /* A broken V1 reader cannot pass modified bytes to the next owner
         * callback or to the entity, even when it claimed to be read-only. */
        CHECK(!sample(OLD,selected,NULL,0,0,0,0,i));before=witness;
        CHECK(!sample(PUBLISHED,selected,NULL,0,0,0,0,i));compare(&before);
    }
    /* All four private model reads remain ordered. A provider violating
     * the contract must not publish changed bytes to Spawn or to the caller. */
    for(int i=1;i<=4;i++){
        int after_link=i>2;
        CHECK(!sample(PUBLISHED,selected,NULL,0,0,0,0,budget+i));
        CHECK(witness.calls==(after_link?15:8));
        CHECK(witness.spawns==after_link&&witness.links==after_link&&witness.rollback==after_link);
    }
    CHECK(!sample(PUBLISHED,selected,NULL,UNCOVERED_BEFORE_LINK,0,0,0,0));
    CHECK(witness.calls==11&&witness.spawns==1&&!witness.links&&witness.rollback==1);
    CHECK(!sample(PUBLISHED,selected,NULL,UNCOVERED_BEFORE_MODEL,0,0,0,0));
    CHECK(witness.calls==13&&witness.spawns==1&&witness.links==1&&witness.rollback==1);
    for(int reason=SPAWN_BYTES;reason<=RAW_MODEL;++reason){
        if(reason==ALIAS_PRIVATE||reason==REENTER_READ)continue;
        int accept=reason==LINK_REPRIME||reason==SPAWN_REVOKE||reason==LINK_REVOKE;
        if(reason==QUEUE_CHANGED||reason==OWNER_CHANGED||reason==RAW_CHANGED||
           reason==RAW_REVISION||reason==RAW_MODEL||reason==SESSION_CLOCK){
            CHECK(!sample(UNKNOWN,selected,NULL,reason,0,0,0,0));continue;
        }
        CHECK(sample(PUBLISHED,selected,NULL,reason,0,0,0,0)==accept);
        if(reason==SPAWN_BYTES||reason==SPAWN_ROOT||reason==SPAWN_CACHE)
            CHECK(witness.calls==9&&!witness.links&&witness.rollback==1);
        if(reason==LINK_BYTES||reason==LINK_TOKEN||reason==LINK_TABLE)
            CHECK(witness.calls==11&&witness.links==1&&witness.rollback==1);
        if(reason==SPAWN_REVOKE)CHECK(witness.entity_car==9);
        if(reason==LINK_REVOKE)CHECK(witness.entity_car==8);
        if(reason==LINK_REALLOCATED)CHECK(!witness.rollback);
        if(reason==LINK_TABLE)continue;
        before=witness;
        CHECK(sample(OLD,selected,NULL,reason,0,0,0,0)==accept);
        compare(&before);
    }
    /* The five former allocator failure cases have no allocations left to
     * poison. Keep the injections and require the complete ordinary result. */
    for(int n=1;n<=2;n++){
        CHECK(sample(PUBLISHED,selected,NULL,0,0,n,0,0));before=witness;
        CHECK(!before.allocations && before.calls==16);
        CHECK(sample(OLD,selected,NULL,0,0,n,0,0) && !witness.allocations);compare(&before);
    }
    CHECK(sample(UNKNOWN,selected,NULL,0,0,2,0,0) && !witness.allocations);compare(&before);
    printf("48 rows, %d linked, %d inventory spawns, %d checks (%d refusals), %d imports\n",
           linked,spawns,total_cases,rejected,reads_before);
    printf("ordered callbacks 16, exact CAR scopes 6+12 -> 4+5, no temporary allocations\n");
    reset_trial(LEGACY,0,0);reset_trial(WORLD,1,0);
    for(int stage=2;stage<=3;stage++){
        reset_trial(PUBLISHED,stage,0);reset_trial(UNKNOWN,stage,0);reset_trial(WORLD,stage,0);
    }
    reset_trial(ADJACENT_DROP,2,0);reset_trial(ADJACENT_DROP,3,0);
    printf("10 nested resets followed by a fresh drop, 24 -> 19 local non-native CAR reads\n");
    terminal_matrix();
    return 0;
}
