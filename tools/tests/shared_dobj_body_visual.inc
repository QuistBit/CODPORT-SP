#include "cg_cod1_shared_mounted_rows.h"
#include "../qcommon/cod1_shared_dobj_mg_body.h"

/* The exact 200 inputs of the archived R232 v1 actor+gun MSG test. The
 * no-generic GAME test verifies publication and lifetime independently. */
static void VisualBody200(const cgspMountedProfile_t *profile,const char *composition) {
    entityState_t *gun=cg.snap->entities,*s=gun+1;
    const entityState_t saved=*s;
    cgtaCache_t *r=CGTA_Resource(composition);
    c1spObject_t o={0};
    c1spRow_t rows[51];
    c1atl14Node_t groups[2][25]={0},seeds[2][25]={0};
    c1spMGClocks_t mg={0};
    float freq[2][21]={0};
    uint16_t ordinal[2][25];
    unsigned frame,g,k,points=0,mode,before,used;
    centity_t cent={0};
    CHECK(r&&r->body);
    CGSP_Reset();cg.sharedDObjHost=1;cg_sharedDObj.integer=1;
    o.abi=C1SP_ABI;o.key.slot=s->number;o.key.generation=s->cod1TurretActorGeneration;
    o.key.epoch=((uint64_t)(uint32_t)s->cod1TurretEpochHi<<32)|(uint32_t)s->cod1TurretEpochLo;
    o.key.topology=9;o.key.tree=105;o.mg.kind=C1SP_MG_MOUNTED;o.mg.epoch=o.key.epoch;
    o.mg.identity=105;o.mg.bankReceipt=88;o.mg.gunSlot=gun->number;o.mg.gunGeneration=gun->cod1TurretGeneration;
    o.version=s->cod1TurretActorVersion=1;o.flags=s->cod1TurretActorFlags;o.config=s->cod1TurretActorConfig;
    memcpy(o.origin,s->pos.trBase,sizeof(o.origin));memcpy(o.angles,s->apos.trBase,sizeof(o.angles));
    memset(s->cod1TurretActorGenericCurrent,0,sizeof(s->cod1TurretActorGenericCurrent));
    memset(&visualModels,0,sizeof(visualModels));visualModels.count=r->definition.partCount;
    visualModels.bones=118;visualModels.baseBones=r->bank.bones;visualModels.topology=9;
    for(k=0;k<visualModels.count;++k){
        snprintf(visualModels.models[k].model,sizeof(visualModels.models[k].model),"xmodel/%s",r->definition.model[k]);
        strcpy(visualModels.models[k].tag,r->definition.tag[k]);
    }
    mg.identity=o.mg.identity;
    for(g=0;g<2;++g) {
        mg.client[g]=seeds[g];mg.frequency[g]=freq[g];mg.loop[g]=g;
        for(k=0;k<25;++k) {
            ordinal[g][k]=(uint16_t)c1alt14Definitions[profile->groupSlot[g][k]].ordinal;
            mg.server[g][k]=groups[g]+k;
            if(k>=4)freq[g][k-4]=g?6:0;
        }
    }
    cg.sharedDObjSnapshot[0].session=50;
    for(frame=0;frame<200;++frame) {
        o.mg.sampleTick=o.actorTick=cg.snap->serverTime=gun->cod1TurretTick=s->cod1TurretActorTick=100+50*frame;
        o.mg.seedTransfer=o.clockTransfer=frame+1;o.treeRevision=o.mg.revision=frame+1;
        cg.sharedDObjSnapshot[0].message=100+frame;
        for(g=0;g<2;++g)for(k=0;k<25;++k) {
            c1atl14Node_t *n=groups[g]+k;
            n->currentWeight=n->goalWeight=s->cod1TurretActorCurrent[g][k]=(float)((frame+g*5+k*11)%100+1)/100;
            if(k>=4)n->phase=s->cod1TurretActorPhases[g][k-4]=(float)((frame*3+g*7+(k-4)*11)%101)/100;
            n->rate=1;n->oldPhase=.125f;seeds[g][k]=*n;seeds[g][k].phase=n->oldPhase;
        }
        o.count=C1SP_MGBodyRows(ordinal,&mg,rows,51);CHECK(o.count==51);
        mockMounted=&o;mockMountedRows=rows;preCurrent=o;
        preRead.abi=C1SP_ABI;preRead.current=1;preRead.session=50;preRead.epoch=o.key.epoch;
        preRead.slot=o.key.slot;preRead.generation=o.key.generation;preRead.message=cg.sharedDObjSnapshot[0].message;
        preRead.actorTick=preRead.time=o.actorTick;
        cent.currentState=*s;
        for(mode=0;mode<2;++mode) {
            before=visualSubmissions;used=cgspMountedStats[2].currentSample;
            cg_sharedDObjCompare.integer=mode;
            CGSP_HostStep(1,16);CGSP_Receive(cg.snap,0);CGSP_UpdateSnapshotClocks(cg.snap);
            CHECK(CG_Cod1TurretActorEntity(&cent)==1 && visualSubmissions==before+1);
            CHECK(cgspMountedStats[2].currentSample==used+1);
            CHECK(!cgspStats.clockRefused && !cgspStats.endpointMismatch && !cgspStats.modelMismatch);
            if(mode)points+=r->bank.bones;
        }
    }
    CHECK(cgspMountedStats[2].submittedCompared==200 && cgspStats.changedPoses && !cgspMountedStats[2].otherSource);
    printf("v1_R232_actual_client_route=200 base_bones=%u compare_off_and_on=400 independent_steps=%u different_local_poses=%u\n",
        points,cgspStats.steps,cgspStats.changedPoses);
    *s=saved;mockMounted=NULL;mockMountedRows=NULL;memset(&preCurrent,0,sizeof(preCurrent));
    memset(&preRead,0,sizeof(preRead));preReads=preQueries=0;CGSP_Reset();
}
