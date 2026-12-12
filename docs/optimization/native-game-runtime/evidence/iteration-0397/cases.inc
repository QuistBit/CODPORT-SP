/* Observe the private value without publishing any Actor or world state. */
static FILE *values;
static unsigned plans;
static C1PredictionFacing sample={{8,65,112},{4,280,233},{5,13},18,0,0,0,0,17100};
static void Emit(const C1PredictionMotion *p) {
    CHECK(fwrite(&p->root,20,1,values)==1);
    CHECK(fwrite(&p->offset,4,1,values)==1);
    CHECK(fwrite(p->base,12,1,values)==1);
    CHECK(fwrite(p->alternate,12,1,values)==1);
    CHECK(fwrite(&p->desired,4,1,values)==1);
    CHECK(fwrite(&p->body.yaw,4,1,values)==1);
    CHECK(fwrite(&p->look,44,1,values)==1);
    CHECK(fwrite(&p->physics,4,1,values)==1);
    CHECK(fwrite(p->local,12,1,values)==1);
    CHECK(fwrite(p->world,12,1,values)==1);
    ++plans;
}
static void Controlled(void) {
    const int mode[]={6,4,4,6,3,2,5,7,0},alt[]={0,1,0,1,1,1,0,0,1};
    const float q[][2]={{0,1},{0,1},{1,1},{-1,1},{.2f,.9f},{1,1},{.125f,.75f},{0,1},{.875f,.25f}};
    C1PredictionFacing f=sample;
    C1PredictionMotion p,keep;
    unsigned i;
    c1ari14Result_t rootValue={{0,1},{2,-1,3}};
    for(i=0;i<9;i++){
        f.useAlternate=alt[i];
        memcpy(rootValue.q2,q[i],8);
        CHECK(ActorPredictionCompute(&f,mode[i],&rootValue,&p));
        CHECK(p.category==(mode[i]?mode[i]:4));
        Emit(&p);
    }
    keep=p;
    CHECK(!ActorPredictionCompute(&f,1,&rootValue,&p));
    CHECK(!ActorPredictionCompute(&f,8,&rootValue,&p));
    CHECK(!ActorPredictionCompute(&f,6,NULL,&p));
    memset(rootValue.q2,0,8);
    CHECK(!ActorPredictionCompute(&f,4,&rootValue,&p));
    CHECK(!memcmp(&keep,&p,sizeof(p)));
}
static void TurningLeaf(void) {
    unsigned char data[8626];
    FILE *p=fopen("turn.local","rb");
    c1ar14Root_t *clip=NULL;
    c1ab14Clip_t *bones=NULL;
    c1ari14Node_t active[]={{0,-1,-1,1,1,0,0},{1,0,0,0,1,.25f,.75f}};
    c1ari14Result_t delta,other;
    C1PredictionMotion m;
    const c1ar14Root_t *bank[1];
    CHECK(p && fread(data,1,sizeof(data),p)==sizeof(data) && !fclose(p));
    CHECK(C1AB14_DecodePair(data,sizeof(data),&clip,&bones));
    bank[0]=clip;
    CHECK(C1ARI14_Interval(bank,1,active,2,1,&delta));
    CHECK(C1ARI14_Interval(bank,1,active,2,0,&other));
    CHECK(delta.q2[0]!=0 && other.q2[0]==0 && other.translation[0]==0 && other.translation[2]==0);
    CHECK(ActorPredictionCompute(&sample,6,&delta,&m) && m.offset!=0);
    Emit(&m);
    C1AR14_Free(clip);C1AB14_Free(bones);
}
static void SetFacing(void) {
    cod1ActorRecord_t *a=cod1Actors;
    cod1ActorOrientationDefaults_t *orient=&a->nativeData.orientation;
    a->defaults.allocation.cell0120=1;
    orient->pitch=8;orient->yaw=65;orient->yawCopy=112;
    orient->lookPitch=5;orient->lookYaw=13;
    memcpy(a->orientAngles138,sample.alternate,12);
    g_entities[144].r.currentAngles[1]=18;
    a->nativeMode264=6;
}
static void CheckPlan(int allowed) {
    C1PredictionMotion m={0},keep;
    C1ActorReserveFields before={0},after={0};
    uint64_t frame=gscFrameCursor.generation,revision=o->tree.revision;
    const c1XAnimRow_t *row=C1XAnimGet(&o->tree,273);
    unsigned mode=cod1Actors[0].nativeMode264;
    c1ar14Root_t *resource=cod1LocoResources.leaf[273].root;
    ActorReserveTransfer(&before,r,0);
    CHECK(ActorPredictionPrepareMotion(r,frame,&m)==allowed);
    if(allowed){
        c1ari14Node_t active[]={{0,-1,-1,1,1,0,0},{273,0,0,1,1,0,0}};
        c1ari14Result_t direct;
        const c1ar14Root_t *bank[1]={resource};
        active[1].oldPhase=row->server.oldPhase;
        active[1].phase=row->server.phase;
        CHECK(C1ARI14_Interval(bank,1,active,2,1,&direct));
        CHECK(!memcmp(&m.root,&direct,sizeof(direct)) && m.category==6 && m.physics==4);
        Emit(&m);
    }
    keep=m;
    CHECK(!ActorPredictionPrepareMotion(r,frame+1,&m));
    if(allowed){
        cod1Actors[0].nativeMode264=8;
        CHECK(!ActorPredictionPrepareMotion(r,frame,&m));
        cod1Actors[0].nativeMode264=mode;
        cod1LocoResources.leaf[273].root=NULL;
        CHECK(!ActorPredictionPrepareMotion(r,frame,&m));
        cod1LocoResources.leaf[273].root=resource;
    }
    CHECK(!memcmp(&keep,&m,sizeof(m)));
    ActorReserveTransfer(&after,r,0);
    CHECK(!memcmp(&before,&after,sizeof(before)) && o->tree.revision==revision);
}
