/* Ground truth at service boundaries from brush.py. Use real G_RunMover,
 * with a controlled owner stamp and the supplied model-space tag response. */
static const GscEntityRef childRef={77,146,3};
static gentity_t *const childEnt=g_entities+146;
static unsigned served,poses,lookups,order,thinks,steps,denied,linksBefore;
static int wanted,induce,changed;
static uint64_t stamp;
static const float *modelRow;
static double errLinear,errAngle,errLocal;
uint64_t ProbeLinkReadStamp(const GscEntityRef*r){
    return !frameOk && r && EntityLinkSame(r,recordEnabled?&prop:&childRef) && G_Cod1EntitySameAllocation(r)?stamp:0;
}
static const char*tagName(int idx){return !idx?"tag_origin":idx==2?"tag_middle":"tag_tip";}
static int provideTag(const cod1ScriptTagRequest_t*q,cod1ScriptTagResult_t*out){
    assert(q->version==COD1_SCRIPT_TAG_API&&q->bytes==sizeof(*q));
    assert(q->model.modelIndex==1&&!strcmp(q->model.path,names[1]));
    assert(q->model.expected==8&&q->model.topology==40&&q->model.gameTime==17050);
    assert(!memcmp(&q->model.key,&target->tree.key,sizeof(target->tree.key)));
    assert(!strcmp(q->name,tagName(wanted))&&wanted>=0);
    memset(out,0,sizeof(*out));
    out->version=q->version;out->bytes=sizeof(*out);
    out->topology=40;out->revision=8;out->frame=47+(level.framenum>=86);
    out->index=wanted;
    if(q->expectedIndex<0){
        assert(frameOk&&q->expectedIndex==-1);lookups++;
        if(induce==1){out->index=-1;return COD1_DOBJ_TAG_ABSENT;}
    }else{
        assert(q->expectedIndex==wanted&&(frameOk||stamp));poses++;
        out->hasMatrix=1;memcpy(out->matrix,modelRow,48);
        if(induce==2)stamp++;
        if(induce==3)target->tree.revision++;
        if(induce==4)world->r.currentOrigin[1]++;
        if(induce==5)out->index++;
    }
    return COD1_DOBJ_OK;
}
static void linkService(gentity_t*e){
    assert(stamp&&e==childEnt&&e->r.contents==CONTENTS_SOLID&&e->r.bmodel);
    assert(e->s.solid==SOLID_BMODEL&&e->s.modelindex==2&&e->clipmask==MASK_SOLID);
    assert(e->s.apos.trType==TR_INTERPOLATE&&e->s.pos.trType==TR_INTERPOLATE);
    e->r.linked=qtrue;served++;
    switch(induce){
    case 6:e->r.contents=0;break;
    case 7:e->clipmask^=1;break;
    case 8:e->s.solid=0;break;
    case 9:e->r.mins[0]++;break;
    case 10:e->r.maxs[2]--;break;
    case 11:e->r.linked=qfalse;break;
    case 12:e->s.modelindex++;break;
    case 13:stamp++;break;
    case 14:assert(G_Cod1EntityLinksBeforeFree(&prop));break;
    }
}
static void nearVector(const float*a,const float*b,unsigned n,double*worst,double limit){
    for(unsigned j=0;j<n;j++){
        double d=fabs((double)a[j]-b[j]);
        if(!(d<=limit))printf("brush error row=%u component=%u value=%.9g want=%.9g\n",steps,j,a[j],b[j]);
        assert(d<=limit);if(d>*worst)*worst=d;
        if(memcmp(a+j,b+j,4))changed++;
    }
}
static void putPose(gentity_t*e,const float*v){
    memcpy(e->r.currentOrigin,v,12);memcpy(e->r.currentAngles,v+3,12);
}
static GscEntityLinkRequest beginBrush(const float *v){
    gentity_t*e=childEnt;
    int argc=(int)v[0];wanted=argc>1?(int)v[1]:-1;
    setProp(1,1);level.num_entities=147;cod1EntityGeneration[146]=3;
    memset(e,0,sizeof(*e));
    e->scriptStatus.scriptEventIndex=-1;e->s.number=146;e->inuse=qtrue;e->s.eType=ET_MOVER;e->s.modelindex=2;
    e->model="*2";e->classname="script_brushmodel";e->spawnflags=(int)v[2];
    e->r.bmodel=e->r.linked=qtrue;e->s.solid=SOLID_BMODEL;
    e->r.contents=CONTENTS_SOLID;e->r.svFlags=SVF_USE_CURRENT_ORIGIN;
    e->clipmask=MASK_SOLID;
    VectorSet(e->r.mins,-9,-18,-21);VectorSet(e->r.maxs,22,17,5);
    putPose(e,v+3);putPose(world,v+27);modelRow=v+33;
    GscEntityLinkRequest q={0};
    q.operation=GSC_ENTITY_LINK_ATTACH;q.child=childRef;q.parent=prop;
    q.now_ms=level.time;
    if(argc>1)strcpy(q.tag,tagName(wanted));
    if(argc==4){q.explicit_offsets=1;memcpy(q.origin,v+9,12);memcpy(q.angles,v+12,12);}
    assert(!EntityLinkOwner(&childRef)&&!EntityLinkCapable(&childRef));
    assert(!G_Cod1EntityLinkBrushFrame(e));
    return q;
}
static int issue(const GscEntityLinkRequest*q){
    char err[256]={0};
    int ok=EntityLinkInvoke(NULL,q,err,sizeof(err),currentPart,&prop);
    assert(!cod1EntityLinkBusy&&(ok||err[0]));
    return ok;
}
static void thinkBrush(gentity_t*e){
    assert(e==childEnt&&order==2&&served==linksBefore+1&&!e->nextthink);thinks++;
}
static void visitBrush(int slot,gentity_t*e){
    if(!order){assert(slot==145&&e==world);order=1;return;}
    assert(order==1&&slot==146&&e==childEnt);order=2;
    G_RunMover(e);
}
static void doneBrush(void){
    assert(G_Cod1EntityLinksBeforeFree(&prop));
    assert(G_Cod1EntityLinksBeforeFree(&childRef));
    assert(!cod1EntityLinkHeads[145]&&!cod1EntityLinkParents[145].epoch&&!cod1LinkTags[146].name[0]);
    assert(!EntityLinkOwner(&childRef)&&!G_Cod1EntityLinkBrushFrame(childEnt));
    memset(childEnt,0,sizeof(*childEnt));cod1EntityGeneration[146]=0;induce=0;stamp=0;
}
static void followBrush(const float *v){
    gentity_t*e=childEnt;
    GscEntityLinkRequest q=beginBrush(v);
    unsigned a=poses,b=lookups;
    C1EntityLink*edge=cod1EntityLinks+146;
    G_Cod1EntityLinkBrushBorn(&childRef);
    assert(EntityLinkCapable(&childRef)&&edge->brushIndex==2);
    assert(issue(&q)&&edge->named==(wanted>=0)&&EntityLinkSame(&edge->parent,&prop));
    assert(poses==a+(v[0]==2)&&lookups==b+(wanted>=0));
    assert(!memcmp(e->r.currentOrigin,v+3,12)&&!memcmp(e->r.currentAngles,v+6,12));
    nearVector(edge->local,v+15,12,&errLocal,0.0001);
    frameOk=0;
    for(unsigned j=0;j<4;j++){
        const float*p=v+27+24*j;
        modelRow=p+6;putPose(world,p);stamp=100+steps;level.framenum++;
        order=0;linksBefore=served;
        e->think=thinkBrush;e->nextthink=level.time;
        assert(G_Cod1EntityFrameSlot(146,visitBrush));
        assert(G_Cod1EntityFrameSlot(145,visitBrush)&&G_Cod1EntityFrameSlot(146,visitBrush));
        assert(order==2&&served==steps+1&&thinks==steps+1);
        assert(e->s.modelindex==2&&e->r.contents==CONTENTS_SOLID&&e->s.solid==SOLID_BMODEL);
        assert(e->r.linked&&e->r.bmodel&&e->clipmask==MASK_SOLID);
        assert(e->r.mins[1]==-18&&e->r.maxs[2]==5);
        assert(!memcmp(e->r.currentOrigin,e->s.pos.trBase,12)&&!memcmp(e->r.currentAngles,e->s.apos.trBase,12));
        nearVector(e->r.currentOrigin,p+18,3,&errLinear,0.0001);
        nearVector(e->r.currentAngles,p+21,3,&errAngle,0.0001);
        steps++;
    }
    assert(poses==a+(v[0]==2)+4*(wanted>=0));
    q.operation=GSC_ENTITY_UNLINK;frameOk=1;
    assert(issue(&q)&&!edge->parent.epoch&&!edge->named&&edge->brushIndex==2);
    assert(e->s.pos.trType==TR_STATIONARY&&e->s.apos.trType==TR_STATIONARY);
    assert(!G_Cod1EntityLinkBrushFrame(e)&&e->s.modelindex==2&&e->r.contents==CONTENTS_SOLID);
    nearVector(e->r.currentOrigin,v+117,3,&errLinear,0.0001);
    nearVector(e->r.currentAngles,v+120,3,&errAngle,0.0001);
    doneBrush();
}
static void rejectBrush(const float *v){
    for(int k=0;k<=32;k++){
        GscEntityLinkRequest q=beginBrush(v);
        gentity_t*e=childEnt;
        if(k!=0){
            if(k==15)e->r.linked=qfalse;
            if(k==16)e->r.contents=0;
            if(k==17)e->model="*3";
            if(k==18)e->r.bmodel=qfalse;
            if(k==19)e->s.eType=ET_GENERAL;
            if(k==20)e->classname="script_origin";
            G_Cod1EntityLinkBrushBorn(&childRef);
        }
        if(k==1)induce=1;
        if(k>=2&&k<=14){
            assert(issue(&q));frameOk=0;stamp=101;induce=k;
            unsigned initial=served;
            assert(G_Cod1EntityLinkBrushFrame(e)==-1&&served==initial+(k>=6));
        }else if(k>=28){
            assert(issue(&q));frameOk=0;stamp=101;
            if(k==28)stamp=0;
            if(k==29)cod1EntityGeneration[146]++;
            if(k==30)cod1EntityGeneration[145]++;
            if(k==31)target->tree.topology++;
            if(k==32){e->s.modelindex=3;e->model="*3";}
            unsigned initial=served;
            assert(G_Cod1EntityLinkBrushFrame(e)==-1&&initial==served);
            cod1EntityGeneration[146]=cod1EntityGeneration[145]=3;
        }else{
            if(k>=15&&k<=20)assert(!EntityLinkOwner(&childRef));
            if(k==21)e->r.svFlags|=SVF_CASTAI;
            if(k==22)e->teammaster=world;
            if(k==23)q.parent.generation++;
            if(k==24)q.child.generation++;
            if(k==25)q.now_ms++;
            if(k==26)q.parent=q.child;
            if(k==27)e->s.solid=0;
            assert(!issue(&q)&&!cod1EntityLinks[146].parent.epoch);
        }
        denied++;doneBrush();
    }
}
static void brushControls(void){
    float v[12][123];FILE *f=fopen("../iteration-0579/brush.bin","rb");
    assert(f&&fread(v,sizeof(v),1,f)==1&&fgetc(f)==EOF&&!fclose(f));
    for(unsigned j=0;j<12;j++)followBrush(v[j]);
    assert(debugReads==48&&steps==48&&served==48&&poses==44&&lookups==10&&thinks==48);
    printf("brush trials=12 rows=%u poses=%u names=%u links=%u think=%u\n",steps,poses,lookups,served,thinks);
    printf("brush different=%d local=%.12g linear=%.12g angle=%.12g\n",changed,errLocal,errLinear,errAngle);
    rejectBrush(v[3]);assert(denied==33);
    printf("brush denied=%u callback=%u\n",denied,served-steps);
}
