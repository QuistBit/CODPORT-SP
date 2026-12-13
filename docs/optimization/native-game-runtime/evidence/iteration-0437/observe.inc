static GscEntityRef kid,tailRef;
static C1LinkTag savedTag;
static uint64_t scriptFrame,entityFrame,tailFrame,entityStamp;
static int inject,which,lookups,poses;
static unsigned pairs,explicitCount,late,denials,matched,turnVisits;
static int context(void *p){return p==&level&&G_Cod1ScriptFrameEntered();}
void tagReturn(int status,const cod1ScriptTagResult_t *row){
    if(!which)return;
    CHECK(status==COD1_DOBJ_OK&&row&&row->index==0&&row->frame);
    if(row->hasMatrix)++poses;else ++lookups;
    if(which==1)scriptFrame=row->frame;
    if(which==2)entityFrame=row->frame;
    if(which==3)tailFrame=row->frame;
    if(inject==1){
        GscEntityRef fresh;
        ++cod1EntityGeneration[0];
        CHECK(G_Cod1EntityCapture(g_entities,&fresh)&&!G_Cod1LinkReadStamp(&fresh));
    }
    if(inject==2)++scriptModelThreads[144].tree.revision;
    if(inject==3)g_entities[144].r.currentOrigin[0]+=50;
    if(inject==4)++scriptModelThreads[144].tree.key.lease;
    if(inject==5)CHECK(G_RunFrameSlice(level.time,1)==COD1_FRAME_TAIL);
}
static void bindChild(void){
    const GscEntityLinkHost *host=G_Cod1EntityLinkHost();
    GscEntityLinkRequest q={0};
    gentity_t *e=g_entities+143;
    char err[256]={0};
    scriptFrame=entityFrame=tailFrame=entityStamp=0;
    lookups=poses=0;
    level.maxclients=1;
    g_entities[0].s.number=0;g_entities[0].inuse=qtrue;g_entities[0].client=g_clients;
    G_Cod1EntityBorn(g_entities);
    CHECK(G_Cod1EntityCapture(g_entities,&tailRef));
    e->s.number=143;e->classname="script_origin";
    G_Cod1EntityBorn(e);
    CHECK(G_Cod1EntityCapture(e,&kid));
    G_Cod1EntityLinkOriginBorn(&kid);
    CHECK(!G_Cod1LinkReadStamp(&kid)&&!G_Cod1LinkReadStamp(&tailRef));
    q.operation=GSC_ENTITY_LINK_ATTACH;q.now_ms=level.time;q.child=kid;q.parent=ref;
    q.explicit_offsets=scenario&1;q.argc=q.explicit_offsets?4:2;
    strcpy(q.tag,"TAG_origin");
    which=1;
    CHECK(host->invoke(host->user,&q,err,sizeof(err),context,&level));
    which=0;
    CHECK(scriptFrame&&lookups==1&&poses==!q.explicit_offsets);
    explicitCount+=q.explicit_offsets;
    savedTag=cod1LinkTags[143];
    CHECK(cod1EntityLinks[143].named&&savedTag.index==0);
}
static void visitChild(int slot,gentity_t *e){
    if(slot!=143||level.time!=17000)return;
    CHECK(!G_Cod1ScriptFrameEntered()&&!G_Cod1ScriptTreeAcquire(&ref));
    CHECK(!G_Cod1LinkReadStamp(&tailRef)&&!G_Cod1LinkReadStamp(&ref));
    entityStamp=G_Cod1LinkReadStamp(&kid);
    CHECK(entityStamp&&e==g_entities+143);
    int prior=poses;
    which=2;
    CHECK(G_Cod1EntityLinkRunEntity(e));
    which=0;
    CHECK(entityFrame>scriptFrame&&poses==prior+1&&e->r.linked);
    CHECK(!memcmp(e->s.pos.trBase,e->r.currentOrigin,12));
    CHECK(e->s.pos.trType==TR_INTERPOLATE);
    ++turnVisits;
}
static void visitTail(gentity_t *e){
    if(level.time!=17000)return;
    float frame[12],out[12]={0};
    cod1ScriptTagResult_t denied;
    int prior=poses;
    uint64_t turn=G_Cod1LinkReadStamp(&tailRef);
    CHECK(e==g_entities&&turn&&turn!=entityStamp&&!G_Cod1LinkReadStamp(&kid));
    CHECK(!G_Cod1ScriptFrameEntered()&&!G_Cod1ScriptTreeAcquire(&ref));
    CHECK(!G_Cod1ScriptTag(&ref,&scriptModelThreads[144].tree,savedTag.name,0,&denied));
    CHECK(!EntityLinkParentFrame(&tailRef,&ref,&savedTag,entityStamp,frame));
    CHECK(!EntityLinkParentFrame(&kid,&ref,&savedTag,turn,frame));
    C1LinkTag stale=savedTag;
    ++stale.model.revision;
    CHECK(!EntityLinkParentFrame(&tailRef,&ref,&stale,turn,frame));
    denials+=4;
    which=3;
    CHECK(EntityLinkParentFrame(&tailRef,&ref,&savedTag,turn,frame));
    CHECK(poses==prior+1&&tailFrame>entityFrame);
    float world[12];
    CHECK(C1EL_Multiply(cod1EntityLinks[143].local,frame,world));
    CHECK(!memcmp(world+9,g_entities[143].r.currentOrigin,12));
    ++matched;
    for(inject=1;inject<=5;inject++){
        float x=g_entities[144].r.currentOrigin[0],blank[12]={0};
        CHECK(!EntityLinkParentFrame(&tailRef,&ref,&savedTag,turn,out));
        CHECK(!memcmp(blank,out,sizeof(out)));
        if(inject==1)--cod1EntityGeneration[0];
        if(inject==2)--scriptModelThreads[144].tree.revision;
        if(inject==3)g_entities[144].r.currentOrigin[0]=x;
        if(inject==4)--scriptModelThreads[144].tree.key.lease;
        ++late;
    }
    CHECK(poses==prior+6&&!G_Cod1LinkReadStamp(&tailRef));
    inject=which=0;
    ++pairs;
}
static void releaseChild(void){
    GscEntityLinkRequest q={0};
    char err[256]={0};
    const GscEntityLinkHost *host=G_Cod1EntityLinkHost();
    q.operation=GSC_ENTITY_UNLINK;q.child=kid;q.now_ms=level.time;
    CHECK(host->invoke(host->user,&q,err,sizeof(err),context,&level));
    CHECK(!cod1EntityLinks[143].named&&!cod1LinkTags[143].name[0]&&!cod1EntityLinkHeads[144]);
    level.maxclients=0;
}
static void reportTurns(void){
    printf("links pairs=%u visits=%u explicit=%u matched=%u early=%u late=%u tag_bytes=%u\n",
        pairs,turnVisits,explicitCount,matched,denials,late,(unsigned)sizeof(C1LinkTag));
    CHECK(pairs==16&&turnVisits==16&&explicitCount==8&&matched==16&&denials==64&&late==80);
}
