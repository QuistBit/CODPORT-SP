/* Controlled SERVER and graph providers. Every producer above this boundary
 * uses the staged GAME implementation. No publication or script changes. */
vmCvar_t g_gravity;
static FILE *values;
static int fault,live,opened,closed,traced,queried;
int G_Cod1NavigationWorldBegin(unsigned mask,uint64_t *receipt) {
    CHECK(mask==0x2820011 && !live);
    if(fault==1)return 0;
    *receipt=31;live=1;++opened;
    if(fault==2)++cod1LocoResources.revision;
    return 1;
}
int G_Cod1NavigationWorldCurrent(uint64_t receipt) {
    CHECK(live && receipt==31);
    return fault!=3;
}
void G_Cod1NavigationWorldEnd(uint64_t receipt) {
    CHECK(live && receipt==31);
    ++closed;live=0;
    if(fault==4)++cod1Actors->dobj.summary.topologySerial;
}
int trap_Cod1SpatialCapsuleTrace(const cod1SpatialTraceQuery_t *q,trace_t *t) {
    CHECK(live && q->passEntity[0]==144 && q->passEntity[1]==ENTITYNUM_NONE &&
          q->bytes==sizeof(*q) && q->version==COD1_SPATIAL_VERSION &&
          q->contentsMask==0x2820011 && q->mins[0]==-15 && q->maxs[2]==72);
    ++traced;
    if(fault==5)return -1;
    if(fault==6)++cod1EntityGeneration[144];
    if(fault==7)++cod1Sentients[0].serial;
    if(fault==8)++o->tree.revision;
    if(fault==9)g_entities[144].r.currentOrigin[1]++;
    if(fault==10)++cod1Actors->defaults.lifeWords[7];
    if(fault==11)g_gravity.value=801;
    if(fault==12)++cod1Actors->nativeData.entity.nativeEntityFlags;
    if(fault==13)++cod1Actors->nativeData.orientation.lookPitch;
    if(fault==14)++level.time;
    if(fault==15)cod1EntityLinks[144].parent.epoch=77;
    if(fault==16)++cod1ActorReserve.receipt;
    if(fault==17)++((cod1SpatialTraceQuery_t*)q)->passEntity[0];
    t->entityNum=fault==18?ENTITYNUM_NONE+1:ENTITYNUM_NONE;
    t->fraction=1;memcpy(t->endpos,q->end,12);
    if(fault>=20){
        t->startsolid=t->allsolid=qtrue;t->fraction=0;t->contents=1;
        t->entityNum=ENTITYNUM_WORLD;t->plane.normal[2]=1;memcpy(t->endpos,q->start,12);
    }
    return COD1_SPATIAL_OK;
}
typedef struct {unsigned char records[64*116];C1NTree *tree;FILE *input;unsigned remaining;} Scene;
static int Nearby(void *ctx,const float *center,C1PredictionNodes *out) {
    Scene *s=ctx;
    ++queried;
    if(fault==21)return 0;
    if(fault==22)++cod1LocoResources.revision;
    if(fault==23){out->count=65;return 1;}
    if(fault==24)++((float*)center)[1];
    return ActorPredictionNearby(s->records,sizeof(s->records),s->tree,center,out);
}
static int Solid(void *ctx,const float *a,const float *b,const float *lo,const float *hi,
                 int pass,unsigned mask,C1APTrace *out) {
    Scene *s=ctx;
    unsigned char raw[48];
    CHECK(pass==19 && mask==0x2820011 && s->remaining);
    CHECK(fread(raw,1,48,s->input)==48 && !memcmp(raw,a,12) && !memcmp(raw+12,b,12) &&
          !memcmp(raw+24,lo,12) && !memcmp(raw+36,hi,12));
    --s->remaining;
    out->entity=2046;out->startsolid=out->allsolid=1;
    memcpy(out->end,a,12);out->normal[2]=1;out->contents=1;
    return 1;
}
static void CheckOriginal(void) {
    unsigned i,j,info[3],total=0;
    Scene s={0};
    unsigned char life[264],want[264];
    float origin[3];
    s.input=fopen("vectors.local","rb");CHECK(s.input);
    for(i=0;i<16;++i){
        C1PredictionStep step={0};
        CHECK(fread(life,1,264,s.input)==264 && fread(want,1,264,s.input)==264 && fread(info,4,3,s.input)==3);
        CHECK(info[0]<=64);
        for(j=0;j<info[0];++j)CHECK(fread(s.records+j*116+0x38,1,12,s.input)==12);
        if(!info[0])C1APSetF(s.records,0x38,1000);
        s.tree=C1NTreeBuild(s.records,sizeof(s.records),info[0]?info[0]:1);
        CHECK(s.tree);
        s.remaining=info[1];total+=info[1];
        memcpy(origin,life,12);memcpy(step.motion.world,life+0x2c,12);
        step.motion.physics=2;
        memset(life,0x3f,12);memset(life+0x2c,0x3f,12);memset(life+0x40,0,8);
        CHECK(ActorPredictionSolve(&step,life,origin,0x10f,800,0,Solid,&s,Nearby,&s));
        CHECK(!s.remaining && !step.move.result && step.move.counter==info[2] && step.flags==0x103);
        CHECK(!step.changed && step.ground==2046 && queried==(int)i+1);
        CHECK(!memcmp(step.move.physics,want,264));
        CHECK(fwrite(step.move.physics,1,264,values)==264);
        C1NTreeFree(s.tree);
    }
    CHECK(fgetc(s.input)==EOF && feof(s.input) && !fclose(s.input));
    printf("retail=%u traces=%u exact=%u nodes=%d\n",i,total,i*264,queried);
}
static void SetPhysics(void) {
    unsigned char *p=(unsigned char*)cod1Actors->defaults.lifeWords;
    float box[]={-15,-15,0,15,15,72};
    cod1Actors->dataInitialized=1;cod1Actors->defaults.allocation.cell0120=1;
    cod1Actors->nativeMode264=4;cod1Actors->nativeData.entity.nativeEntityFlags=0x100f;
    g_entities[144].r.linked=qtrue;g_entities[144].r.currentOrigin[2]=7;
    C1APSetU(p,0x18,2047);C1APSetU(p,0x38,1);C1APSetU(p,0x3c,144);
    C1APSetU(p,0x48,50);C1APSetU(p,0x64,0x2820011);C1APSetU(p,0xf0,2047);
    memcpy(p+0x4c,box,24);g_gravity.value=800;
}
static void CheckPhysics(int allowed) {
    Scene scene={0};
    C1ActorReserveFields before={0},after={0};
    C1PredictionStep step,keep;
    uint64_t frame=gscFrameCursor.generation,revision=o->tree.revision;
    int hits,graphs;
    ActorReserveTransfer(&before,r,0);
    memset(&step,0x5a,sizeof(step));memcpy(&keep,&step,sizeof(step));
    CHECK(!ActorPredictionPhysics(r,frame+1,0,NULL,NULL,&step) && !memcmp(&keep,&step,sizeof(step)));
    if(!allowed){
        CHECK(!ActorPredictionPhysics(r,frame,0,NULL,NULL,&step) && !memcmp(&keep,&step,sizeof(step)));
        return;
    }
    C1APSetF(scene.records,0x40,14);
    scene.tree=C1NTreeBuild(scene.records,sizeof(scene.records),1);CHECK(scene.tree);
    for(fault=0;fault<=25;++fault){
        int ok;
        hits=traced;graphs=queried;
        if(fault==19)cod1EntityLinks[144].parent.epoch=77;
        ok=ActorPredictionPhysics(r,frame,6,fault==20?NULL:Nearby,&scene,&step);
        CHECK(opened==closed && !live);
        if(!fault || fault==25){
            CHECK(ok && step.motion.category==4 && step.move.counter==7 && step.flags==0x1003);
            CHECK(C1APF(step.move.physics,0x44)==800 && !C1APU(step.move.physics,0x40));
            if(!fault)CHECK(step.move.result && !step.changed && step.ground==2047 && graphs==queried);
            else CHECK(!step.move.result && step.changed && step.ground==2046 && C1APF(step.move.physics,8)==14);
            CHECK(fwrite(step.move.physics,1,264,values)==264);
            printf("stage=%d result=%d ground=%u changed=%d queries=%d graph=%d\n",
                   fault,step.move.result,step.ground,step.changed,traced-hits,queried-graphs);
            memcpy(&keep,&step,sizeof(step));
        } else {
            if(ok)fprintf(stderr,"unexpected success %d\n",fault);
            CHECK(!ok && !memcmp(&step,&keep,sizeof(step)));
            if(fault==19 || fault<3)CHECK(hits==traced);
        }
        if(fault==2 || fault==22)--cod1LocoResources.revision;
        if(fault==4)--cod1Actors->dobj.summary.topologySerial;
        if(fault==6)--cod1EntityGeneration[144];
        if(fault==7)--cod1Sentients[0].serial;
        if(fault==8)--o->tree.revision;
        if(fault==9)g_entities[144].r.currentOrigin[1]--;
        if(fault==10)--cod1Actors->defaults.lifeWords[7];
        if(fault==11)g_gravity.value=800;
        if(fault==12)--cod1Actors->nativeData.entity.nativeEntityFlags;
        if(fault==13)--cod1Actors->nativeData.orientation.lookPitch;
        if(fault==14)--level.time;
        if(fault==15 || fault==19)cod1EntityLinks[144].parent.epoch=0;
        if(fault==16)--cod1ActorReserve.receipt;
    }
    fault=0;hits=opened;
    cod1Actors->nativeMode264=5;
    CHECK(ActorPredictionPhysics(r,frame,6,NULL,NULL,&step) && step.move.result && opened==hits);
    cod1Actors->nativeMode264=4;
    cod1Actors->defaults.lifeWords[6]=2046;
    CHECK(ActorPredictionPhysics(r,frame,6,NULL,NULL,&step) && step.move.result && step.move.counter==6 && opened==hits);
    cod1Actors->defaults.lifeWords[6]=2047;
    C1NTreeFree(scene.tree);
    ActorReserveTransfer(&after,r,0);
    CHECK(!memcmp(&before,&after,sizeof(before)) && o->tree.revision==revision);
    printf("refusals=24 direct_no_scan=1 stationary_no_scan=1 private_unchanged=1 opened=%d closed=%d\n",opened,closed);
}
