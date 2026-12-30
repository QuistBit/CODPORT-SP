static int player(void *u,const GscPlayerNativeRequest *q,GscPlayerNativeResult *o,
    char *e,size_t cap,int(*cur)(void*),void *ctx){abort();return 0;}
extern void lifecycle(int);
extern void beginOwner(void),endOwner(void),resumeOwner(void);
static void run(void){
    GscSessionMapAnimationSelection selection={0};
    GscPlayerNativeHost p={NULL,player};
    GscSessionSnapshot view;
    unsigned j;
    calls=reads=releases=visits=failures=refuse=swap=used=0;live=map_live=1;error[0]=0;id=0;
    level.num_entities=145;level.startTime=16000;level.clients=g_clients;level.gentities=g_entities;g_gametype.integer=GT_SINGLE_PLAYER;
    memset(g_entities,0,sizeof(g_entities));
    for(j=MAX_CLIENTS;j<144;++j)g_entities[j].inuse=qtrue;
    prepareEngine(g_entities,sizeof(gentity_t));
    beginOwner();G_Cod1EntityMapBegin();G_Cod1EntityMapReady();endOwner();
    ref.epoch=gscTestMapEpoch=G_Cod1EntityMapEpoch();ref.slot=144;
    CHECK(ref.epoch&&cod1EntityReady&&!scriptModelThreads[144].born);
    CHECK((session=make())!=NULL);
    CHECK(gsc_session_select_r198_execution(session,&p,error,sizeof(error)));
    CHECK(gsc_session_select_r198_entity_operations(session,G_Cod1EntityDeleteHost(),error,sizeof(error)));
    selection.map_certificate.receipt=ref.epoch;selection.map_certificate.current=map;
    CHECK(gsc_session_select_root_map(session,&selection.map_certificate,error,sizeof(error)));
    selection.names.count=2;
    strcpy(selection.names.names[0],"animation_rig_parachute");strcpy(selection.names.names[1],"c47");
    for(j=0;j<2;j++){selection.catalogs[j].atr_bytes=atr[j];selection.catalogs[j].atr_size=sizes[j];}
    CHECK(GscMapSelectTreeNamespace(&selection,NULL,error,sizeof(error)));
    strcpy(source,"#using_animtree(\"animation_rig_parachute\");\nmain(){"
        "t=spawn(\"script_model\",(1,2,3));t useAnimTree(#animtree);t setmodel(\"xmodel/c47\");wait 0.05;"
        "t delete();u=spawn(\"script_model\",(2,3,4));u setmodel(\"xmodel/crate_misc1\");u useAnimTree(#animtree);wait 0.05;u delete();}");
    CHECK(gsc_session_prepare_program(session,"diagnostic/tree.gsc",1,&id,error,sizeof(error)));
    CHECK(gsc_session_prepare_runtime(session,id,error,sizeof(error)));
    if(backend)CHECK(gsc_session_select_stack_vm(session,id,error,sizeof(error)));
    lifecycle(scenario);
    CHECK(gsc_session_snapshot(session,&view)&&reads&&reads==releases);
    CHECK(view.state==(!scenario?GSC_SESSION_COMPLETED:scenario==3?GSC_SESSION_RUNNING:GSC_SESSION_FAILED));
    CHECK(gsc_session_destroy(session,error,sizeof(error)));
    session=NULL;resumeOwner();G_Cod1EntityMapEnd();endOwner();
    CHECK(!G_Cod1EntityMapEpoch()&&!scriptModelThreads[144].born);
    extern void closed(int);
    closed(scenario);
    printf("backend=%d case=%d calls=%d births=%d visits=%u\n",backend,scenario,calls,used,visits);
}
int main(void){
    int n;setvbuf(stdout,NULL,_IONBF,0);
    for(n=0;n<2;n++){
        FILE *f=fopen(n?"second.atr":"first.atr","rb");
        CHECK(f);sizes[n]=fread(atr[n],1,sizeof(atr[n]),f);CHECK(sizes[n]&&feof(f));fclose(f);
    }
    for(backend=0;backend<2;backend++)
        for(scenario=0;scenario<4;scenario++)run();
    return 0;
}
