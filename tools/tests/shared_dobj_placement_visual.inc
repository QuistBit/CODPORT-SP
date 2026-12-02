/* The file holds frozen results of the genuine x86 CGAME trajectories and
 * three angle evaluations. Local bones and animation sample time must survive. */
static void VisualPlacement(void){
    FILE *f=fopen("retail-placement.bin","rb");
    centity_t *cent=cg_entities+171;
    entityState_t *a=cg.activeSnapshots[0].entities,*b=&cent->nextState;
    cod1TurretActorRenderState_t pose={0};
    unsigned n=0;
    float record[19];
    CHECK(f);
    cg.snap=cg.activeSnapshots;cg.nextSnap=cg.activeSnapshots+1;
    cg.snap->serverTime=1000;cg.nextSnap->serverTime=1050;
    memset(a,0,sizeof(*a));a->number=171;
    a->cod1TurretEpochLo=3;a->cod1TurretActorGeneration=9;a->cod1TurretActorVersion=25;
    cent->currentState=*a;cent->interpolate=qtrue;*b=*a;
    b->cod1TurretActorVersion=29;b->cod1TurretActorConfig=a->cod1TurretActorConfig+1;
    pose.sampleTick=1100;pose.p[0][1]=42;pose.q[0][2]=.5f;
    while(fread(record,sizeof(record),1,f)==1){
        memcpy(a->pos.trBase,record,12);memcpy(a->apos.trBase,record+3,12);
        memcpy(b->pos.trBase,record+6,12);memcpy(b->apos.trBase,record+9,12);
        cg.frameInterpolation=record[12];
        CHECK(CGSP_PlaceClient(a,cent,&pose)==(cg.frameInterpolation>0));
        CHECK(!memcmp(pose.origin,record+13,12)&&!memcmp(pose.baseAngles,record+16,12));
        CHECK(pose.sampleTick==1100&&pose.p[0][1]==42&&pose.q[0][2]==.5f);
        ++n;
    }
    CHECK(n==10&&feof(f)&&!ferror(f));fclose(f);
    cg.frameInterpolation=.5f;
    ++b->cod1TurretActorGeneration;CHECK(!CGSP_PlaceClient(a,cent,&pose));--b->cod1TurretActorGeneration;
    ++b->cod1TurretEpochLo;CHECK(!CGSP_PlaceClient(a,cent,&pose));--b->cod1TurretEpochLo;
    b->eFlags|=EF_TELEPORT_BIT;CHECK(!CGSP_PlaceClient(a,cent,&pose));b->eFlags=0;
    cent->interpolate=qfalse;CHECK(!CGSP_PlaceClient(a,cent,&pose));cent->interpolate=qtrue;
    cg.nextSnap=NULL;CHECK(!CGSP_PlaceClient(a,cent,&pose));
    CHECK(!memcmp(pose.origin,a->pos.trBase,12)&&!memcmp(pose.baseAngles,a->apos.trBase,12));
    cg.nextSnap=cg.activeSnapshots+1;
    printf("retail_client_placements=%u retained_model_local_pose=1 changed_profile_and_model=1 discontinuities=5\n",n);
}
