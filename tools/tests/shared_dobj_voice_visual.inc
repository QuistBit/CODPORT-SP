/* The reliable event and four-part composition were recorded during stock
 * Training. R232 supplies only the base clock lanes for these Foley samples. */
static void VisualVoicePose(const char *goldenPath){
    static const char config[]="c1ta1|character_foley@|head_foley@|gear_US_helmet_scrim@|gear_US_Foley@";
    static const int elapsed[]={0,50,200,1000,5150,5300,5600};
    FILE *golden=fopen(goldenPath,"rb");
    snapshot_t *snap=cg.activeSnapshots;
    entityState_t *s=snap->entities;
    cgua3Lease_t l={0};cgua3Resource_t *r;
    c1spObject_t o={0};c1spRow_t rows[C1AUT14_NODES]={0};
    centity_t cent={0};cod1TurretActorRenderState_t quiet,shared;
    unsigned n,changed=0;
    CHECK(golden&&fseek(golden,28,SEEK_SET)==0);
    memset(s,0,sizeof(*s));snap->numEntities=1;snap->serverTime=cg.time=10000;cg.snap=snap;cg.nextSnap=NULL;
    s->number=199;s->eType=ET_GENERAL;s->cod1TurretActorGeneration=228;s->cod1TurretEpochLo=1;
    s->cod1TurretActorVersion=3;s->cod1TurretActorFlags=1;s->cod1TurretActorGun=-1;s->cod1TurretActorTick=snap->serverTime;
    s->cod1TurretActorConfig=CS_COD1_TURRET_ACTORS;
    CHECK(fread(s->cod1TurretActorGenericCurrent,98*sizeof(float),1,golden)==1&&fread(s->cod1TurretActorPhases,42*sizeof(float),1,golden)==1);
    fclose(golden);
    strcpy(cgs.mapname,"maps/training.bsp");strcpy(cgs.gameState.stringData+1,config);
    cgs.gameState.stringOffsets[s->cod1TurretActorConfig]=1;
    strcpy(cgs.gameState.stringData+512,"c1e 1 0000000000000002");cgs.gameState.stringOffsets[CS_COD1_SCRIPT_EFFECTS]=512;
    CG_Cod1ScriptQuakeConfigChanged(CS_COD1_SCRIPT_EFFECTS);
    cent.currentState=*s;l.actor=*s;l.snapshot=snap;l.revision=cgua3Revision;strcpy(l.config,config);
    CHECK(CGUA3_Current(&l));r=CGUA3_Resource(&l);CHECK(r&&r->definition.partCount==4);
    o.abi=C1SP_ABI;o.version=3;o.flags=1;o.key.slot=199;o.key.generation=228;o.key.epoch=1;o.key.topology=33;o.actorTick=s->cod1TurretActorTick;
    for(n=0;n<C1AUT14_NODES;n++){
        const c1aut14Definition_t *def=c1aut14Definitions+n;
        c1spRow_t *row=rows+o.count++;row->ordinal=def->ordinal;row->server.currentWeight=s->cod1TurretActorGenericCurrent[n];
        row->server.phase=(def->leaf>=0&&def->leaf<2)?s->cod1TurretActorPhases[0][def->leaf]:0;row->client=row->server;
    }
    CHECK(CG_Cod1BriefingElapsed(s)<0&&CGSP_UnmountedPose(&l,r,&o,rows,0,&quiet));
    cgs.serverCommandSequence=176;CG_ExecuteNewServerCommands(177);
    CHECK(visualVoiceCommands==1&&visualVoicePlays==1&&visualVoiceAcks==1&&CG_Cod1BriefingElapsed(s)==0);
    for(n=0;n<sizeof(elapsed)/sizeof(*elapsed);n++){
        unsigned sends=visualSubmissions;int ms=-1,body=0,gesture;
        c1ast14Node_t nodes[55];
        cg.time=snap->serverTime+elapsed[n];
        CHECK(CGUA3_Entity(&cent)==1&&visualSubmissions==sends+1);
        CHECK(CGSP_UnmountedPose(&l,r,&o,rows,0,&shared)&&!memcmp(&shared,&visualSubmitted,sizeof(shared)));
        CHECK(CGSP_UnmountedPose(&l,r,&o,rows,1,&shared)&&!memcmp(&shared,&visualSubmitted,sizeof(shared)));
        CHECK(C1AUT14_Nodes(s->cod1TurretActorGenericCurrent,s->cod1TurretActorPhases,nodes));
        gesture=CGUA3_Briefing(r,&l,nodes,&ms,&body);
        if(elapsed[n]<5534)CHECK(gesture==55&&ms==elapsed[n]&&body==(elapsed[n]<5200));
        else CHECK(gesture==0&&!memcmp(&shared,&quiet,sizeof(quiet)));
        if(memcmp(shared.q,quiet.q,sizeof(quiet.q))||memcmp(shared.p,quiet.p,sizeof(quiet.p)))++changed;
    }
    CHECK(changed>=4);
    {
        cgspActor_t *slot=CGSP_Actor(199);cgspClockOwner_t *owner=&slot->clock;
        unsigned start=cgspStats.frames,wait=cgspStats.waitingModels;
        cgspFrameMsec=0;cgspStep=1;cg_sharedDObj.integer=1;cg.sharedDObjHost=1;cg_sharedDObjCompare.integer=0;
        owner->rows=rows;owner->capacity=o.count;owner->object=o;owner->valid=1;owner->lastStep=1;
        owner->current.slot=199;owner->current.epoch=owner->object.key.epoch=2;owner->current.generation=228;
        CGSP_UnmountedRender(&l,r,&shared);
        CHECK(cgspStats.frames==start&&cgspStats.waitingModels==wait+1);
        owner->current.epoch=owner->object.key.epoch=1;owner->current.generation=owner->object.key.generation=229;
        CGSP_UnmountedRender(&l,r,&shared);
        CHECK(cgspStats.frames==start&&cgspStats.waitingModels==wait+2);
        s->cod1TurretActorGeneration++;CHECK(CG_Cod1BriefingElapsed(s)<0);s->cod1TurretActorGeneration--;
        s->cod1TurretEpochLo++;CHECK(CG_Cod1BriefingElapsed(s)<0);s->cod1TurretEpochLo--;
        owner->rows=NULL;owner->capacity=0;CGSP_Reset();cg_sharedDObj.integer=0;cg.sharedDObjHost=0;
    }
    printf("foley_reliable=1 streamPlay=%u audioAck=%u fixedSnapshotElapsedCases=7 changedFullPoses=%u bones=%u staleEpochRefusals=1 staleGenerationRefusals=1\n",visualVoicePlays,visualVoiceAcks,changed,r->bank.bones);
    CGUA3_Reset();cg.nextSnap=cg.activeSnapshots+1;
}

