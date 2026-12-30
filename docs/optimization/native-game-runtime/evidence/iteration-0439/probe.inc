static unsigned replacements,kept,lost,refused,scans,absences;
static int scanning,fault;
/* Returned status injection only at the two-module boundary. */
int scanReturn(int rc,cod1ScriptTagResult_t *out){
    if(fault){
        CHECK(rc==COD1_DOBJ_TAG_ABSENT&&out->index==-1);
        if(fault==1)return COD1_DOBJ_STALE;
        if(fault==2)++out->revision;
        if(fault==3)out->index=0;
        if(fault==4)++scriptModelThreads[144].tree.revision;
    }
    if(scanning){
        CHECK((rc==COD1_DOBJ_OK||rc==COD1_DOBJ_TAG_ABSENT)&&!out->hasMatrix);
        ++scans;
        if(rc==COD1_DOBJ_TAG_ABSENT)++absences;
    }
    return rc;
}
static GscEntityRef addEdge(unsigned slot,const char *name){
    GscEntityLinkRequest q={0};
    gentity_t *e=g_entities+slot;
    char err[256]={0};
    const GscEntityLinkHost *host=G_Cod1EntityLinkHost();
    e->s.number=slot;e->classname="script_origin";e->inuse=qtrue;
    G_Cod1EntityBorn(e);
    CHECK(G_Cod1EntityCapture(e,&q.child));
    G_Cod1EntityLinkOriginBorn(&q.child);
    q.operation=GSC_ENTITY_LINK_ATTACH;q.now_ms=level.time;q.parent=ref;
    q.explicit_offsets=1;q.argc=4;
    strcpy(q.tag,name);
    CHECK(host->invoke(host->user,&q,err,sizeof(err),context,&level));
    CHECK(cod1EntityLinks[slot].parent.epoch&&cod1EntityLinks[slot].named==!!*name);
    return q.child;
}
extern void newBank(int);
static void replaceParent(void){
    ScriptModelThreadOwner *r=scriptModelThreads+144;
    GscScriptPlayback play=r->playback;
    cod1ScriptTagResult_t row;
    float local[12],origin[3]={5,7,9},angles[3]={1,3,7};
    unsigned hits=scans,miss=absences;
    GscEntityRef a=addEdge(142,"tag_shake");
    GscEntityRef root=addEdge(141,"");
    GscEntityRef b=addEdge(140,"TAG_SHAKE");
    CHECK(cod1EntityLinkHeads[144]==141&&cod1EntityLinks[140].next==142&&
        cod1EntityLinks[141].next==143&&cod1EntityLinks[142].next==144);
    memcpy(local,cod1EntityLinks[143].local,sizeof(local));
    EntityLinkPose(g_entities+142,origin,angles,1);
    for(fault=1;fault<=4;fault++){
        int missing=0;
        CHECK(!ScriptTagQuery(&ref,&r->tree,"not_found",-1,&row,NULL,0,&missing)&&!missing);
        if(fault==4)--r->tree.revision;
        ++refused;
    }
    fault=0;
    CHECK(!G_Cod1ScriptTag(&ref,&r->tree,"not_found",-1,&row));
    CHECK(!G_Cod1ScriptTag(&ref,&r->tree,"not_found",0,&row));
    newBank(0);
    scanning=1;
    CHECK(ScriptTreeSetModel(&ref,"xmodel/c47"));
    scanning=0;
    CHECK(scans==hits+3&&absences==miss&&cod1EntityLinkHeads[144]==141);
    CHECK(!EntityLinkModelCurrent(&ref,&savedTag)&&EntityLinkModelCurrent(&ref,cod1LinkTags+143));
    CHECK(cod1LinkTags[142].index==1&&cod1LinkTags[140].index==1);
    newBank(1);
    CHECK(G_Cod1ScriptTag(&ref,&r->tree,"tag_origin",0,&row)&&row.hasMatrix);
    newBank(2);
    scanning=1;
    CHECK(ScriptTreeSetModel(&ref,"xmodel/parachute_animrig"));
    scanning=0;
    CHECK(scans==hits+6&&absences==miss+2);
    CHECK(cod1EntityLinkHeads[144]==142&&cod1EntityLinks[141].next==144&&!cod1EntityLinks[143].next);
    CHECK(!cod1EntityLinks[140].parent.epoch&&!cod1EntityLinks[142].parent.epoch);
    CHECK(!cod1LinkTags[140].name[0]&&!cod1LinkTags[142].name[0]);
    CHECK(!memcmp(g_entities[142].s.pos.trBase,origin,12)&&!memcmp(g_entities[142].s.apos.trBase,angles,12));
    CHECK(!memcmp(cod1EntityLinks[143].local,local,sizeof(local)));
    CHECK(EntityLinkModelCurrent(&ref,cod1LinkTags+143)&&!cod1LinkTags[143].index);
    newBank(3);
    CHECK(G_Cod1ScriptTag(&ref,&r->tree,"tag_player",2,&row)&&row.hasMatrix);
    newBank(4);
    scanning=1;
    CHECK(ScriptTreeSetModel(&ref,"xmodel/vehicle_car"));
    scanning=0;
    CHECK(scans==hits+7&&absences==miss+2);
    CHECK(EntityLinkModelCurrent(&ref,cod1LinkTags+143)&&cod1LinkTags[143].index==2);
    CHECK(!memcmp(cod1EntityLinks[143].local,local,sizeof(local)));
    CHECK(!G_Cod1ScriptTag(&ref,&r->tree,"tag_origin",0,&row));
    CHECK(G_Cod1ScriptTag(&ref,&r->tree,"tag_origin",2,&row)&&row.hasMatrix);
    newBank(6);
    scanning=1;
    CHECK(ScriptTreeSetModel(&ref,""));
    scanning=0;
    CHECK(scans==hits+7&&cod1EntityLinkHeads[144]==142&&!cod1EntityLinks[141].next);
    CHECK(!cod1EntityLinks[143].parent.epoch&&!cod1LinkTags[143].name[0]);
    newBank(5);
    scanning=1;
    CHECK(ScriptTreeSetModel(&ref,"xmodel/c47"));
    scanning=0;
    CHECK(scans==hits+7&&cod1EntityLinkHeads[144]==142&&!cod1EntityLinks[141].next);
    CHECK(!memcmp(&play,&r->playback,sizeof(play)));
    CHECK(G_Cod1EntityLinksBeforeFree(&root)&&G_Cod1EntityLinksBeforeFree(&a)&&G_Cod1EntityLinksBeforeFree(&b));
    CHECK(!cod1EntityLinkHeads[144]);
    G_Cod1EntityBorn(g_entities+142);
    CHECK(!G_Cod1EntitySameAllocation(&a)&&!cod1EntityLinks[142].parent.epoch);
    replacements+=5;kept+=5;lost+=3;
}
static void reportReplacements(void){
    printf("replacements=%u rescans=%u missing=%u retained_named=%u removed=%u refused=%u\n",
        replacements,scans,absences,kept,lost,refused);
    CHECK(replacements==80&&scans==112&&absences==32&&kept==80&&lost==48&&refused==64);
}
