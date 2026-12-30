static int intake,attempts,loans,returns,mode;
static char order[16];
static volatile int foreignChecks;
static int sameMap(uint64_t e){++foreignChecks;return map(e);}
static int readCatalog(void *u,const char *name,GscSessionSource *s,char *e,size_t cap){
    int i=!strcmp(name,"c47");
    CHECK(u==session && map_live && attempts<15 && loans==returns);
    CHECK(i||!strcmp(name,"animation_rig_parachute"));
    order[attempts++]=(char)('1'+i);
    if(mode==1 && i)return 0;
    s->data=atr[i];s->size=(mode==3&&i)?0:sizes[i];s->token=atr[i];
    ++loans;
    return mode==4&&i?2:1;
}
static void releaseCatalog(void *u,const GscSessionSource *s){
    CHECK(u==session && loans==returns+1 && s->token==s->data);
    ++returns;
    if(mode==2 && s->token==atr[1])map_live=0;
}
static GscDeclarationNamespaceProvider provider(void){
    GscDeclarationNamespaceProvider p={session,readCatalog,releaseCatalog,{77,map}};
    return p;
}
static void resetIntake(void){
    attempts=loans=returns=mode=0;
    memset(order,0,sizeof(order));
}
static void selectMap(const GscSessionMapAnimationSelection *a){
    GscDeclarationNamespaceProvider p=provider();
    resetIntake();
    CHECK(!GscMapSelectTreeNamespace(a,&p,error,sizeof(error)));
    CHECK(!GscMapSelectTreeNamespace(NULL,NULL,error,sizeof(error)));
    CHECK(GscMapSelectTreeNamespace(intake?NULL:a,intake?&p:NULL,error,sizeof(error)));
    CHECK(!attempts);
}
static void checkIntake(void){
    CHECK(attempts==2*intake && loans==returns && loans==attempts);
    CHECK(!strcmp(order,intake?"12":""));
}
static int prepare(void){
    error[0]=0;
    return gsc_session_prepare_program(session,"diagnostic/tree.gsc",1,&id,error,sizeof(error));
}
static void boundaries(void){
    GscMapExecutionCertificate cert={77,map};
    GscDeclarationNamespaceProvider p;
    GscSessionSnapshot view;
    GscEntityTreeHost host;
    uint64_t old;
    int k,total=0;
    const char *test="#using_animtree(\"animation_rig_parachute\");\n"
        "main(){t=getent(\"probe\",\"targetname\");t useAnimTree(#animtree);}\n"
        "#using_animtree(\"c47\");\nunused(){return 1;}";
    live=map_live=1;calls=reads=releases=0;id=0;
    resetIntake();
    CHECK((session=make())!=NULL);
    p=provider();host.user=session;host.invoke=GscMapTreeInvoke;
    CHECK(!GscMapSelectTreeNamespace(NULL,&p,error,sizeof(error)));
    CHECK(gsc_session_select_required_declarations(session,&p,error,sizeof(error)));
    CHECK(!gsc_session_select_entity_tree(session,&host,error,sizeof(error)));
    CHECK(!gsc_session_select_root_map(session,&cert,error,sizeof(error)));
    strcpy(source,"#using_animtree(\"c47\");\nmain(){x=#animtree;}");
    CHECK(prepare() && attempts==1 && returns==1);
    CHECK(gsc_session_prepare_runtime(session,id,error,sizeof(error)));
    CHECK(gsc_session_destroy(session,error,sizeof(error)));
    CHECK((session=make())!=NULL);
    resetIntake();
    p=provider();
    CHECK(gsc_session_select_root_map(session,&cert,error,sizeof(error)));
    CHECK(!gsc_session_select_required_declarations(session,&p,error,sizeof(error)));
    p.certificate.current=sameMap;
    CHECK(!GscMapSelectTreeNamespace(NULL,&p,error,sizeof(error)));
    CHECK(map!=sameMap&&!foreignChecks);
    p.certificate.current=map;p.certificate.receipt=78;
    CHECK(!GscMapSelectTreeNamespace(NULL,&p,error,sizeof(error)));
    p=provider();
    CHECK(GscMapSelectTreeNamespace(NULL,&p,error,sizeof(error)));
    CHECK(!attempts);
    strcpy(source,"main(){return 1;}");
    CHECK(!prepare()&&!id&&!attempts);
    strcpy(source,test);
    CHECK(prepare()&&!strcmp(order,"12")&&returns==2);
    old=id;
    CHECK(gsc_session_prepare_runtime(session,id,error,sizeof(error)));
    for(k=1;k<=4;k++){
        resetIntake();mode=k;
        CHECK(!prepare()&&!id&&!calls&&attempts==2&&!strcmp(order,"12"));
        CHECK(loans==returns&&returns==(k==1?1:2));
        CHECK(gsc_session_snapshot(session,&view)&&view.state==GSC_SESSION_FAILED&&!view.has_runtime&&!view.has_program);
        CHECK(!gsc_session_prepare_runtime(session,old,error,sizeof(error)));
        CHECK(!gsc_session_start(session,old,17000,error,sizeof(error)));
        total+=returns;
        map_live=1;
    }
    resetIntake();
    strcpy(source,"#using_animtree(\"c47\");\nmain(){x=#animtree;}\n"
        "#using_animtree(\"animation_rig_parachute\");\nother(){return 1;}");
    CHECK(prepare()&&id!=old&&!strcmp(order,"21")&&returns==2);
    map_live=0;
    CHECK(!gsc_session_prepare_runtime(session,id,error,sizeof(error)));
    CHECK(gsc_session_snapshot(session,&view)&&!view.has_runtime);
    map_live=1;
    resetIntake();
    strcpy(source,test);
    CHECK(prepare()&&id!=old&&!strcmp(order,"12")&&returns==2);
    CHECK(gsc_session_prepare_runtime(session,id,error,sizeof(error)));
    CHECK(gsc_session_destroy(session,error,sizeof(error)));
    CHECK(!calls&&reads==releases);
    printf("authority=separate pending=0 reload=12,21,12 failures=4 releases=%d stale=refused\n",total);
}
