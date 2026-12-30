static int checkBoundary(void *user,const GscEntityTreeRequest *q,char *e,size_t size,GscEntityTreeCurrent current,void *ctx){
    CHECK(current(ctx,q)&&q->tree_index==(calls?2:1));
    CHECK(q->declared_count==(calls?5:35)&&q->compiled_count==(calls?2:32));
    if(!calls)first=*q;
    else CHECK(q->definition_identity!=first.definition_identity);
    ++calls;
    return current(ctx,q);
}
static void boundary(int leaves){
    GscSessionMapAnimationSelection selection={0};
    GscMapExecutionCertificate cert={77,map};
    GscEntityTreeHost host={NULL,checkBoundary};
    char flat[1024]={0};
    int j,ok;
    calls=reads=releases=0;live=map_live=1;error[0]=0;id=0;
    CHECK((session=make())!=NULL);
    host.user=session;
    CHECK(gsc_session_select_root_map(session,&cert,error,sizeof(error)));
    selection.map_certificate=cert;selection.names.count=2;
    strcpy(selection.names.names[0],"table");strcpy(selection.names.names[1],"c47");
    for(j=0;j<35;j++)sprintf(flat+strlen(flat),"anim%d\n",j);
    selection.catalogs[0].atr_bytes=flat;selection.catalogs[0].atr_size=strlen(flat);
    selection.catalogs[1].atr_bytes=atr[1];selection.catalogs[1].atr_size=sizes[1];
    CHECK(gsc_session_select_map_animation_namespace(session,&selection,error,sizeof(error)));
    CHECK(gsc_session_select_entity_tree(session,&host,error,sizeof(error)));
    strcpy(source,"#using_animtree(\"table\");\nmain(){t=getent(\"probe\",\"targetname\");t useAnimTree(#animtree);t useAnimTree(second());}\nrefs(){");
    for(j=0;j<leaves;j++)sprintf(source+strlen(source),"a=%%anim%d;",j);
    strcat(source,"}\n#using_animtree(\"c47\");\nsecond(){return #animtree;}");
    CHECK(gsc_session_prepare_program(session,"diagnostic/tree.gsc",1,&id,error,sizeof(error)));
    CHECK(gsc_session_prepare_runtime(session,id,error,sizeof(error)));
    if(backend)CHECK(gsc_session_select_stack_vm(session,id,error,sizeof(error)));
    ok=gsc_session_start(session,id,17000,error,sizeof(error));
    if(leaves==31)CHECK(ok&&calls==2);
    else CHECK(!ok&&!calls&&strstr(error,"compiled size 33"));
    CHECK(gsc_session_destroy(session,error,sizeof(error)));
    printf("backend=%d retained=%d ok=%d calls=%d\n",backend,leaves,ok,calls);
}
