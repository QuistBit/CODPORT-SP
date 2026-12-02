/* R232 original ENGINE poses for an eight-part actor with no MG owner.
 * Exercise ordinary CG dispatch as well as independently selected clock banks. */
static void VisualUnmounted(const char *goldenPath){
    static const char config[]="c1ta1|character_airborneslvup@|basehead_a_02@|gear_US_helmet_net@|gear_US_garandbelt@|gear_US_frntgnrc@|gear_US_load1@|gear_US_load2@|gear_US_bandolier@";
    snapshot_t *snap=cg.activeSnapshots;
    entityState_t *wire=snap->entities;
    centity_t cent={0};
    c1spObject_t object={0};
    FILE *golden=fopen(goldenPath,"rb");
    unsigned header[7],frame,checks=0,nonzero=0;
    double maxPos=0,maxQuat=0;
    CHECK(golden&&fread(header,sizeof(header),1,golden)==1);
    CHECK(header[0]==0x32334c47u&&header[1]==1&&header[2]==50&&header[3]==42&&header[4]==118&&header[5]==20&&header[6]==sizeof(c1aw14Pose_t));
    memset(wire,0,sizeof(*wire));
    wire->number=171;wire->eType=ET_GENERAL;wire->pos.trType=wire->apos.trType=TR_STATIONARY;
    wire->pos.trBase[0]=4482;wire->pos.trBase[1]=-5209;wire->pos.trBase[2]=-65;
    wire->cod1TurretEpochLo=123;wire->cod1TurretEpochHi=456;
    wire->cod1TurretActorVersion=3;wire->cod1TurretActorGeneration=7;
    wire->cod1TurretActorGun=-1;wire->cod1TurretActorFlags=1;wire->cod1TurretActorConfig=CS_COD1_TURRET_ACTORS;
    strcpy(cgs.gameState.stringData+1,config);cgs.gameState.stringOffsets[wire->cod1TurretActorConfig]=1;
    cg.snap=snap;snap->numEntities=1;cg.sharedDObjHost=0;cent.currentState.number=wire->number;
    object.version=3;object.flags=1;object.key.slot=171;object.key.generation=7;
    object.key.epoch=((uint64_t)456<<32)|123u;
    memcpy(object.origin,wire->pos.trBase,sizeof(object.origin));
    for(frame=0;frame<20;++frame){
        c1spRow_t rows[C1AUT14_NODES]={0};
        c1aw14Pose_t native;
        cgua3Lease_t lease={0};
        cgua3Resource_t *resource;
        cod1TurretActorRenderState_t shared;
        unsigned i,k,before=visualSubmissions;
        CHECK(fread(wire->cod1TurretActorGenericCurrent,98*sizeof(float),1,golden)==1);
        CHECK(fread(wire->cod1TurretActorPhases,42*sizeof(float),1,golden)==1&&fread(&native,sizeof(native),1,golden)==1);
        snap->serverTime=wire->cod1TurretActorTick=object.actorTick=100+50*frame;
        wire->apos.trBase[1]=object.angles[1]=(float)(5*frame);
        CHECK(CGUA3_Entity(&cent)==1&&visualSubmissions==before+1);
        lease.snapshot=snap;lease.actor=*wire;lease.revision=cgua3Revision;strcpy(lease.config,config);
        resource=CGUA3_Resource(&lease);CHECK(resource&&resource->definition.partCount==8&&resource->bank.bones==118);
        object.count=0;
        for(i=0;i<C1AUT14_NODES;++i){
            const c1aut14Definition_t *def=c1aut14Definitions+i;
            float weight=wire->cod1TurretActorGenericCurrent[i];
            float phase=def->leaf>=0&&def->leaf<2?wire->cod1TurretActorPhases[0][def->leaf]:0;
            c1spRow_t *row;
            if(!weight&&!phase)continue;
            row=rows+object.count++;row->ordinal=(uint16_t)def->ordinal;
            row->server.currentWeight=weight;row->server.phase=phase;row->client=row->server;
            if(weight&&phase)++nonzero;
        }
        CHECK(CGSP_UnmountedPose(&lease,resource,&object,rows,0,&shared));
        CHECK(!memcmp(&visualSubmitted,&shared,sizeof(shared)));
        for(i=0;i<object.count;++i)memset(&rows[i].server,0,sizeof(rows[i].server));
        CHECK(CGSP_UnmountedPose(&lease,resource,&object,rows,1,&shared));
        CHECK(!memcmp(&visualSubmitted,&shared,sizeof(shared))&&native.bones==118);
        for(i=0;i<native.bones;++i){
            double norm=0;
            for(k=0;k<4;++k)norm+=(double)native.q[i][k]*native.q[i][k];
            CHECK(norm>1e-15&&norm<1e15);norm=sqrt(norm);
            for(k=0;k<4;++k){
                double e=fabs(shared.q[i][k]-native.q[i][k]/norm);
                CHECK(e<.000002);if(e>maxQuat)maxQuat=e;
            }
            for(k=0;k<3;++k){
                double e=fabs(shared.p[i][k]-native.matrix[i][12+k]);
                CHECK(e<.00002);if(e>maxPos)maxPos=e;
            }
            ++checks;
        }
    }
    CHECK(nonzero&&checks==2360&&fgetc(golden)==EOF);fclose(golden);CGUA3_Reset();
    printf("unmounted_v3_original_frames=20 rendererSubmissions=20 exactBankBoneRows=%u animatedRows=%u nativePosMax=%.9g nativeQuatMax=%.9g\n",checks,nonzero,maxPos,maxQuat);
}
