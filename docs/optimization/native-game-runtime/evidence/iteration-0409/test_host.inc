static int nspawn,childrenFreed,armed,guardChecks;
static char strings[16][128];
static int used;
char *G_NewString(const char *s){
    CHECK(used<16 && strlen(s)<128);
    return strcpy(strings[used++],s);
}
qboolean G_EntitiesFree(void){return qtrue;}
gentity_t *G_Spawn(void){
    gentity_t *e;
    unsigned slot=ref.slot+nspawn++;
    CHECK(slot<ref.slot+3);
    e=g_entities+slot;
    CHECK(!e->inuse);
    memset(e,0,sizeof(*e));
    e->inuse=qtrue;e->s.number=slot;
    cod1EntityGeneration[slot]=ref.generation;
    return e;
}
void G_FreeEntity(gentity_t *e){
    CHECK(e->inuse&&e->s.number>(int)ref.slot&&!strcmp(e->classname,"sound_blend"));
    e->inuse=qfalse;
    ++childrenFreed;
}
static void retireOwner(void){
    GscEntityRef old=ref;
    GscVehicleRow *row=GscVehicleFind(&ref);
    CHECK(row&&G_Cod1VehicleBeforeFree(&ref)&&!row->present);
    g_entities[ref.slot].inuse=qfalse;
    ++ref.generation;
    cod1EntityGeneration[ref.slot]=ref.generation;
    CHECK(!G_Cod1EntitySameAllocation(&old));
    nspawn=0;
}
static void interruptOwner(void){
    if(!armed)return;
    armed=0;
    if(scenario==2)++GscVehicleFind(&ref)->program;
    else if(scenario==3)retireOwner();
    else abort();
}
static int player(void *u,const GscPlayerNativeRequest *q,GscPlayerNativeResult *o,
    char *e,size_t cap,int(*cur)(void*),void *ctx){abort();return 0;}
static int filesCurrent(void *user){return 1;}
static int filesList(void *user,char *out,size_t cap){CHECK(cap>=4);memcpy(out,"C47",4);return 1;}
static int filesRead(void *user,const char *path,char **out,size_t *bytes){
    FILE *f=fopen("C47.def","rb");
    CHECK(f&&!strcmp(path,"vehicles/C47"));
    *out=malloc(1024);
    *bytes=fread(*out,1,1024,f);
    CHECK(*bytes==532&&feof(f));fclose(f);return 1;
}
static void filesRelease(void *user,char *data){free(data);}
static void loadVehicle(void){
    C1VR14Files files={NULL,filesCurrent,filesList,filesRead,filesRelease};
    CHECK(C1VR14_Load(&files,gscSoundIndices,&gscVehicleScratch,&gscVehicleBank));
    CHECK(gscVehicleBank.count==1);
    gscVehicleBankEpoch=G_Cod1EntityMapEpoch();
}
static int vehicleReceive(void *u,const GscEntityTreeRequest *q,char *e,size_t cap,GscEntityTreeCurrent cur,void *ctx){
    GscVehicleRow *r=GscVehicleFind(&q->entity);
    GscEntityTreeRequest copy=*q;
    uint64_t before;
    CHECK(r && r->program==q->program_identity && G_Cod1VehicleThreadCurrent(&q->entity,r->serial));
    CHECK(GscVehiclePrepared(r)&&cur(ctx,q)&&!cur(ctx,&copy)&&!G_Cod1ScriptTreeAcquire(&q->entity));
    CHECK(!GscEntityTreeApply(session,&copy,cur,ctx));
    CHECK(q->compiled_count==(q->tree_index?2:0));
    ++calls;
    before=r->treeRevision;
    if(calls==1){
        first=*q;CHECK(!before&&q->tree_index==1&&nspawn==3);
        if(scenario==1){
#define REFUSE(field,value) do{uint64_t saved=(field); (field)=(value); \
    CHECK(!GscEntityTreeApply(session,q,cur,ctx)&&!r->treeRevision); \
    (field)=saved; ++guardChecks;}while(0)
            REFUSE(r->committed,0);
            REFUSE(r->program,q->program_identity+1);
            REFUSE(r->freeing,1);
            REFUSE(r->deleteAttempted,1);
            REFUSE(gscVehicleBusy,1);
            REFUSE(gscVehicleDelete.active,1);
            REFUSE(gscVehicleBankEpoch,q->entity.epoch+1);
            REFUSE(g_entities[ref.slot].r.linked,0);
            REFUSE(cod1EntityGeneration[ref.slot+1],ref.generation+1);
#undef REFUSE
        }
    }
    if(scenario>=2){
        if(scenario==4)++r->topology.topologySerial;
        else armed=1;
        CHECK(!GscEntityTreeApply(session,q,cur,ctx)&&!armed&&!r->treeRevision);
        if(scenario==4)--r->topology.topologySerial;
        return 0;
    }
    CHECK(GscEntityTreeApply(session,q,cur,ctx));
    CHECK(!GscEntityTreeApply(session,q,cur,ctx));
    if(calls==2||calls==5)CHECK(r->treeRevision==before);
    else CHECK(r->treeRevision>before);
    if(calls==2||calls==6)CHECK(q->definition_identity==first.definition_identity);
    if(calls==3||calls==7)CHECK(q->tree_index==2&&q->definition_identity!=first.definition_identity);
    if(calls==7)CHECK(!before&&q->entity.generation==first.entity.generation+1);
    return cur(ctx,q);
}
static int vehicleStep(int now){
    int ok;
    if(visits==1){
        ok=gsc_session_start(session,id,now,error,sizeof(error));
        if(scenario>=2){
            CHECK(!ok&&calls==1);
            if(scenario!=3)retireOwner();
            return 1;
        }
        CHECK(ok&&calls==1);return 0;
    }
    if(visits==2)return 1;
    if(visits==5)retireOwner();
    CHECK(gsc_session_advance(session,id,now,error,sizeof(error)));
    if(visits==6)retireOwner();
    return 1;
}
extern void vehicleEngine(int);
static void vehicleRun(void){
    GscSessionMapAnimationSelection selection={0};
    GscMapExecutionCertificate cert={77,map};
    GscEntityTreeHost host={NULL,vehicleReceive};
    GscPlayerNativeHost p={NULL,player};
    GscSessionSnapshot view;
    int j;
    nspawn=childrenFreed=used=armed=guardChecks=calls=reads=releases=visits=0;
    live=map_live=1;error[0]=0;id=0;
    level.num_entities=256;g_gametype.integer=GT_SINGLE_PLAYER;
    memset(g_entities+ref.slot,0,3*sizeof(*g_entities));
    prepareEngine(g_entities,sizeof(gentity_t));
    CHECK((session=make())!=NULL);
    host.user=session;
    CHECK(gsc_session_select_r198_execution(session,&p,error,sizeof(error)));
    CHECK(gsc_session_select_vehicle_spawn(session,&gscVehicleHost,error,sizeof(error)));
    CHECK(gsc_session_select_root_map(session,&cert,error,sizeof(error)));
    selection.map_certificate=cert;selection.names.count=2;
    strcpy(selection.names.names[0],"animation_rig_parachute");strcpy(selection.names.names[1],"c47");
    for(j=0;j<2;j++){selection.catalogs[j].atr_bytes=atr[j];selection.catalogs[j].atr_size=sizes[j];}
    CHECK(gsc_session_select_map_animation_namespace(session,&selection,error,sizeof(error)));
    CHECK(gsc_session_select_entity_tree(session,&host,error,sizeof(error)));
    strcpy(source,"#using_animtree(\"animation_rig_parachute\");\nmain(){"
        "t=spawnVehicle(\"xmodel/c47\",\"probe\",\"C47\",(1,2,3),(4,5,6));"
        "level.trees=[];t.pick=\"one\";t.tree=#animtree;level.trees[t.pick]=t.tree;"
        "t useAnimTree(level.trees[t.pick]);wait 0.05;"
        "t useAnimTree(t.tree);t.pick=\"two\";level.trees[t.pick]=second();t useAnimTree(level.trees[t.pick]);wait 0.05;"
        "t stopUseAnimTree();t stopUseAnimTree();t useAnimTree(#animtree);wait 0.05;"
        "z=spawnVehicle(\"xmodel/c47\",\"probe\",\"C47\",(4,5,6),(1,2,3));"
        "z.pick=\"two\";z useAnimTree(level.trees[z.pick]);wait 0.05;}\n"
        "#using_animtree(\"c47\");\nsecond(){return #animtree;}");
    CHECK(gsc_session_prepare_program(session,"diagnostic/tree.gsc",1,&id,error,sizeof(error)));
    CHECK(gsc_session_prepare_runtime(session,id,error,sizeof(error)));
    if(backend)CHECK(gsc_session_select_stack_vm(session,id,error,sizeof(error)));
    vehicleEngine(scenario);
    CHECK(gsc_session_snapshot(session,&view)&&reads&&reads==releases&&!GscVehicleFind(&ref));
    if(scenario==1)CHECK(view.state==GSC_SESSION_COMPLETED&&calls==7&&visits==6&&childrenFreed==4&&guardChecks==9);
    else CHECK(view.state!=GSC_SESSION_COMPLETED&&visits==1&&childrenFreed==2);
    CHECK(gsc_session_destroy(session,error,sizeof(error)));
    printf("backend=%d vehicle=%d calls=%d guards=%d childFree=%d\n",backend,scenario,calls,guardChecks,childrenFreed);
}
