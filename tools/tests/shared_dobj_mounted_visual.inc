#include "shared_dobj_body_visual.inc"
#include "cg_cod1_shared_mounted_rows.h"

/* R232 stores the numeric inputs to both MG groups and the composed result
 * from original instructions. The eight names and the actor/gun association
 * are the immutable eight-part case in its original renderer driver. */
static void VisualMounted(const char *goldenPath){
    static const char composition[]="c1ta1|character_airborneslvup@|basehead_a_02@|gear_US_helmet_net@|gear_US_garandbelt@|gear_US_frntgnrc@|gear_US_load1@|gear_US_load2@|gear_US_bandolier@";
    FILE *f=fopen(goldenPath,"rb");
    cgspMountedProfile_t profile;
    cgta2Lease_t l={0};
    entityState_t *gun=cg.snap->entities,*actor=gun+1;
    double posMax=0,quatMax=0;
    unsigned bodyRows=0,bodyCases=0;
    unsigned h[7],frame,i,k,t,groupPhaseReads=0,minRows=C1ALT14_NODES,maxRows=0;
    CHECK(f&&fread(h,sizeof(h),1,f)==1&&h[0]==0x32334c47&&h[1]==1&&h[2]==98&&h[3]==82&&h[4]==118&&h[5]==20&&h[6]==sizeof(c1aw14Pose_t));
    CHECK(CGSP_MountedProfile(&profile));
    memset(gun,0,sizeof(*gun)*2);
    gun->number=170;gun->eType=ET_GENERAL;gun->modelindex=1;gun->cod1TurretVersion=2;
    gun->cod1TurretGeneration=9;gun->cod1TurretEpochLo=123;gun->cod1TurretEpochHi=456;
    actor->number=171;actor->eType=ET_GENERAL;actor->cod1TurretActorVersion=2;
    actor->cod1TurretActorGeneration=7;actor->cod1TurretActorGun=170;actor->cod1TurretActorGunGeneration=9;
    actor->cod1TurretEpochLo=123;actor->cod1TurretEpochHi=456;actor->cod1TurretActorFlags=1;
    actor->cod1TurretActorConfig=CS_COD1_TURRET_ACTORS;actor->pos.trBase[0]=4482;actor->pos.trBase[1]=-5209;actor->pos.trBase[2]=-65;
    cg.snap->numEntities=2;cgs.gameModels[1]=123;
    strcpy(l.config,composition);
    cgs.gameState.stringOffsets[CS_COD1_TURRET_ACTORS]=1;strcpy(cgs.gameState.stringData+1,composition);
    cgs.gameState.stringOffsets[CS_MODELS+1]=1+(int)sizeof(composition);
    strcpy(cgs.gameState.stringData+cgs.gameState.stringOffsets[CS_MODELS+1],COD1_TURRET_MODEL_ALIAS);
    for(frame=0;frame<20;frame++){
        float w[98],phases[2][21];
        c1aw14Pose_t expected,pose;cod1TurretActorRenderState_t wire;
        c1atl14Node_t clocks[2][25]={0};const c1atl14Node_t *groups[2]={clocks[0],clocks[1]};
        c1spRow_t rows[C1ALT14_NODES+1]={0};
        c1ast14Node_t nodes[C1ALT14_NODES],dense[C1ALT14_NODES];
        c1ab14Accumulator_t accumulated[128];unsigned n=0;
        cgta2Resource_t *r;
        CHECK(fread(w,sizeof(w),1,f)==1&&fread(phases,sizeof(phases),1,f)==1&&fread(&expected,sizeof(expected),1,f)==1);
        cg.snap->serverTime=gun->cod1TurretTick=actor->cod1TurretActorTick=100+50*frame;
        actor->apos.trBase[1]=(float)frame*5;
        memcpy(actor->cod1TurretActorGenericCurrent,w,sizeof(w));
        memcpy(actor->cod1TurretActorPhases,phases,sizeof(phases));
        l.snapshot=cg.snap;l.actor=*actor;l.gun=*gun;l.revision=cgta2Revision;
        CHECK(C1TAW_Valid(actor,cg.snap->serverTime)&&C1TW_Valid(gun,cg.snap->serverTime)&&CGTA2_Current(&l));
        r=CGTA2_Resource(&l);CHECK(r&&r->definition.partCount==8&&r->bank.bones==118&&r->bank.count==82);
        CHECK(CGTA2_SamplePose(&l,r,&wire));
        for(i=0;i<C1ALT14_NODES;i++)if(w[i]){
            rows[n].ordinal=(uint16_t)c1alt14Definitions[i].ordinal;
            rows[n].leaf=(c1alt14Definitions[i].leaf>=0);
            rows[n].server.currentWeight=w[i];rows[n].client.currentWeight=w[i];++n;
        }
        if(n<minRows)minRows=n;if(n>maxRows)maxRows=n;
        for(t=0;t<2;t++)for(i=0;i<25;i++){
            const unsigned slot=profile.groupSlot[t][i];
            clocks[t][i].currentWeight=w[slot];
            if(i>=4){clocks[t][i].phase=phases[t][i-4];groupPhaseReads++;}
            /* The generic instance may keep different values on mounted rows. */
            for(k=0;k<n;k++)if(rows[k].ordinal==c1alt14Definitions[slot].ordinal)
                rows[k].server.currentWeight=rows[k].client.currentWeight=.03125f;
        }
        CHECK(C1ALT14_Nodes(w,phases,dense));
        {
            c1spRow_t united[C1ALT14_NODES]={0};
            c1spObject_t object={0};
            c1ast14Node_t fixed[C1ALT14_NODES];
            cod1TurretActorRenderState_t direct;
            unsigned g,j;
            for(i=0;i<C1ALT14_NODES;i++){
                united[i].ordinal=(uint16_t)c1alt14Definitions[i].ordinal;
                united[i].server.currentWeight=w[i];united[i].client.currentWeight=w[i];
            }
            for(g=0;g<2;g++)for(j=0;j<25;j++){
                c1spRow_t *u=united+profile.groupSlot[g][j];u->provider=C1SP_MG_MOUNTED;
                u->server=clocks[g][j];u->client=clocks[g][j];
            }
            CHECK(CGSP_MountedNodesUnified(united,98,0,fixed)&&!memcmp(dense,fixed,sizeof(fixed)));
            for(i=0;i<C1ALT14_NODES;i++)united[i].server.currentWeight=0;
            CHECK(CGSP_MountedNodesUnified(united,98,1,fixed)&&!memcmp(dense,fixed,sizeof(fixed)));
            object.key.slot=l.actor.number;object.key.generation=l.actor.cod1TurretActorGeneration;
            object.key.epoch=123ULL|(456ULL<<32);object.actorTick=l.actor.cod1TurretActorTick;
            object.version=2;object.flags=1;object.abi=C1SP_ABI;object.clockTransfer=47;object.mg.seedTransfer=47;object.mg.bankReceipt=99;object.count=98;object.treeRevision=8;object.mg.epoch=object.key.epoch;
            object.mg.kind=C1SP_MG_MOUNTED;object.mg.identity=77;object.mg.revision=frame+1;
            object.mg.sampleTick=object.actorTick;object.mg.genericTick=100;
            object.mg.gunSlot=l.gun.number;object.mg.gunGeneration=l.gun.cod1TurretGeneration;
            memcpy(object.origin,l.actor.pos.trBase,12);memcpy(object.angles,l.actor.apos.trBase,12);
            CHECK(CGSP_MountedSource(&object,&l,1));
            { c1spObject_t changed=object;changed.mg.revision++;CHECK(!CGSP_SameTransfer(&changed,&object)); }
            CHECK(CGSP_MountedSample(&l,r,&object,united,1,&direct)&&!memcmp(&direct,&wire,sizeof(wire)));
            object.mg.gunGeneration++;CHECK(!CGSP_MountedSource(&object,&l,1));object.mg.gunGeneration--;
            object.actorTick=object.mg.sampleTick=object.actorTick+50;
            CHECK(!CGSP_MountedSource(&object,&l,1)&&CGSP_MountedSource(&object,&l,0));
            object.actorTick=object.mg.sampleTick=actor->cod1TurretActorTick;
            for(i=0;i<98;i++)united[i].server=united[i].client;
            VisualMountedModes(&l,r,&object,united,frame);
            /* Both real group phases can change with constant generic revision. */
            for(g=0;g<2;g++)for(j=0;j<21;j++)united[profile.groupSlot[g][j+4]].client.phase=1.0f-phases[g][j];
            CHECK(CGSP_MountedNodesUnified(united,98,1,fixed));
            for(g=0;g<2;g++)for(j=0;j<21;j++)CHECK(fixed[profile.groupSlot[g][j+4]].phase==1.0f-phases[g][j]);
            united[profile.groupSlot[0][0]].provider=C1SP_MG_NONE;
            CHECK(!CGSP_MountedNodesUnified(united,98,1,fixed));
        }

        CHECK(CGSP_MountedNodes(&profile,rows,n,0,groups,nodes)&&!memcmp(nodes,dense,sizeof(nodes)));
        for(i=0;i<n;i++)memset(&rows[i].server,0,sizeof(rows[i].server));
        CHECK(CGSP_MountedNodes(&profile,rows,n,1,groups,nodes)&&!memcmp(nodes,dense,sizeof(nodes)));
        rows[n].ordinal=22;rows[n].leaf=1;rows[n].client.goalWeight=1;
        CHECK(!CGSP_MountedNodes(&profile,rows,n+1,1,groups,nodes));
        CHECK(CGSP_MountedNodes(&profile,rows,n,1,groups,nodes));
        CHECK(C1AST14_Sample(&r->bank,nodes,C1ALT14_NODES,accumulated,128)&&C1AD14_Build(r->resource,accumulated,r->bank.bones,&pose));
        CHECK(pose.bones==118&&expected.bones==pose.bones&&wire.boneCount==(int)pose.bones);
        for(i=0;i<pose.bones;i++){
            double norm=0,originalNorm=0;
            for(k=0;k<4;k++){norm+=(double)pose.q[i][k]*pose.q[i][k];originalNorm+=(double)expected.q[i][k]*expected.q[i][k];}
            CHECK(norm>1e-15&&originalNorm>1e-15);norm=sqrt(norm);originalNorm=sqrt(originalNorm);
            for(k=0;k<4;k++){
                float q=(float)(pose.q[i][k]/norm);
                double err=fabs(q-(float)(expected.q[i][k]/originalNorm));
                CHECK(C1ASP14_Bits(q)==C1ASP14_Bits(wire.q[i][k])&&err<.00001);
                if(err>quatMax)quatMax=err;
            }
            CHECK(!memcmp(wire.p[i],&pose.matrix[i][12],12));
            for(k=0;k<3;k++){
                double err=fabs(pose.matrix[i][12+k]-expected.matrix[i][12+k]);
                CHECK(err<=.0001);if(err>posMax)posMax=err;
            }
        }
        /* Feed the actual two-group inputs through the independent v1 base
         * body path. The composed v2 native golden is not a v1 reference. */
        {
            centity_t cent={0};cgtaCache_t *base;
            unsigned beforeSubmits=visualSubmissions;
            actor->cod1TurretActorVersion=COD1_TURRET_ACTOR_WIRE_VERSION;
            memset(actor->cod1TurretActorGenericCurrent,0,sizeof(actor->cod1TurretActorGenericCurrent));
            for(t=0;t<2;t++)for(k=0;k<25;k++)actor->cod1TurretActorCurrent[t][k]=w[profile.groupSlot[t][k]];
            if(C1TAW_Valid(actor,cg.snap->serverTime)){
                cent.currentState=*actor;CHECK(CG_Cod1TurretActorEntity(&cent)==1&&visualSubmissions==beforeSubmits+1);
                base=CGTA_Resource(composition);CHECK(base&&base->definition.partCount==8);
                CHECK(CGSP_MountedBody(&base->bank,base->body,groups,&pose));
                CHECK(visualSubmitted.version==COD1_TURRET_ACTOR_RENDER_VERSION&&
                      pose.bones==(unsigned)visualSubmitted.boneCount&&pose.bones<118);
                for(i=0;i<pose.bones;i++){
                    double norm=0;
                    for(k=0;k<4;k++)norm+=(double)pose.q[i][k]*pose.q[i][k];
                    CHECK(norm>1e-15);norm=sqrt(norm);
                    for(k=0;k<4;k++)CHECK(C1ASP14_Bits((float)(pose.q[i][k]/norm))==C1ASP14_Bits(visualSubmitted.q[i][k]));
                    CHECK(!memcmp(visualSubmitted.p[i],pose.matrix[i]+12,12));
                }
                bodyRows+=pose.bones;bodyCases++;
            }
            actor->cod1TurretActorVersion=COD1_TURRET_ACTOR_WIRE_GENERIC_VERSION;
            memset(actor->cod1TurretActorCurrent,0,sizeof(actor->cod1TurretActorCurrent));
        }
    }
    CHECK(fgetc(f)==EOF);fclose(f);VisualBody200(&profile,composition);CGSP_Reset();
    printf("mounted_v2_endpoints=20 identical_bone_rows=2360 mgLeafPhaseReads=%u minGenericRows=%u maxGenericRows=%u nativePositionMax=%.9g nativeQuatMax=%.9g\n",groupPhaseReads,minRows,maxRows,posMax,quatMax);
    CHECK(bodyCases>0);printf("unified_v2_same_native_samples=20 distinct_same_generic_revision_group_phases=840 full_poses=20 peer_validation=1\n");
    printf("mounted_v1_from_valid_groups=%u identical_base_bone_rows=%u separate_attachment_assembly=1\n",bodyCases,bodyRows);
}

