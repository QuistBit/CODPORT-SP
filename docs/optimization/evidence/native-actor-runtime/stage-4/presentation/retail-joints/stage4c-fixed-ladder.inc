/* One component input is one locally captured actor composition and an
 * original leaf phase/weight. The zeroed input accumulator isolates this
 * leaf; uncaptured parent weights and sibling contributions are absent. */
int main(void){
 static const char *const names[]={"bip01 l foot","bip01 r foot","bip01 head"};
 FILE *input=fopen("fixed-cases.txt","rb");unsigned row=0;
 int slot,clip,expected;
 float phase,weight;
 char config[1024];
 CHECK(input);dllEntry(VisualSystem);cgs.cod1MapEntities=qtrue;cg.snap=cg.activeSnapshots;cg.nextSnap=NULL;
 while(fscanf(input,"%d %d %f %f %d %1023s",&slot,&clip,&phase,&weight,&expected,config)==6){
    c1ab14Accumulator_t accum[128]={0};c1aw14Pose_t pose;
    cgfa4Lease_t l={0};cgfa4Resource_t *r;snapshot_t *snap=cg.snap;entityState_t *s=snap->entities;
    unsigned j;
    memset(s,0,sizeof(*s));snap->numEntities=1;snap->serverTime=cg.time=1000+(int)row*50;
    s->number=slot;s->eType=ET_GENERAL;s->cod1TurretActorGeneration=1;s->cod1TurretEpochLo=1;
    s->cod1TurretActorVersion=COD1_SCRIPTED_ACTOR_WIRE_VERSION;s->cod1TurretActorGun=-1;s->cod1TurretActorTick=snap->serverTime;
    s->cod1TurretActorConfig=CS_COD1_TURRET_ACTORS;s->cod1TurretActorFlags=3;s->frame=clip;
    s->cod1TurretActorGenericCurrent[0]=1;
    strcpy(cgs.gameState.stringData+1,config);cgs.gameState.stringOffsets[s->cod1TurretActorConfig]=1;
    l.snapshot=snap;l.actor=*s;l.revision=cgfa4Revision;strcpy(l.config,config);
    CHECK(CGFA4_Current(&l));r=CGFA4_Resource(&l);CHECK(r);
    CHECK(CGFA4_CourseLayer(&l,r,clip,phase,weight,accum));
    CHECK(CGAP32_Skeleton(r->resource,accum,r->bank.bones,&pose));
    printf("isolated_case %u %u %d %d %.9g %.9g",row,pose.bones,expected,clip,phase,weight);
    for(j=0;j<3;j++){int b=C1AT14_Find(r->resource->assembly,names[j]);CHECK(b>=0&&(unsigned)b<pose.bones);
        printf(" %.9g %.9g %.9g",pose.matrix[b][12],pose.matrix[b][13],pose.matrix[b][14]);}
    puts("");++row;
 }
 fclose(input);CHECK(row==6);CGFA4_Reset();return 0;
}

