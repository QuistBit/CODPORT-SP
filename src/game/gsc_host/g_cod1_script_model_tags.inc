/* 20045B40 uses the 64-byte row transform. Translation has its own
 * summation order. The three pad components are zero and the last is 1. */
#if defined(_MSC_VER) && defined(_M_IX86)
static void ScriptTagSinCos(float degrees,float*sn,float*cs){
    float angle,s,c;
    const unsigned factor=0x3c8efa35u;
    __asm {
        fld degrees
        fmul dword ptr factor
        fstp angle
        fld angle
        fsincos
        fstp c
        fstp s
    }
    *sn=s;*cs=c;
}
static __declspec(noinline) int ScriptTagWorldInner(const float o[3],const float a[3],
        const float local[4][3],float world[16]){
    int i,j;
    float sy,cy,sp,cp,sr,cr,t;
    float f[3],left[3],up[3];
    for(i=0;i<3;i++)if(!isfinite(o[i])||!(a[i]>=-3600.f&&a[i]<=3600.f))return 0;
    ScriptTagSinCos(a[1],&sy,&cy);
    ScriptTagSinCos(a[0],&sp,&cp);
    ScriptTagSinCos(a[2],&sr,&cr);
    f[0]=cp*cy;f[1]=cp*sy;f[2]=-sp;
    t=sr*sp;
    left[0]=0.f-(float)((double)cr*sy-(double)t*cy);
    left[1]=0.f-(float)(-(double)cr*cy-(double)t*sy);
    left[2]=0.f-(-sr*cp);
    t=cr*sp;
    up[0]=(float)((double)t*cy+(double)sr*sy);
    up[1]=(float)((double)t*sy-(double)sr*cy);
    up[2]=cr*cp;
    for(i=0;i<4;i++){
        for(j=0;j<3;j++){
            double x=(double)local[i][0]*f[j],y=(double)local[i][1]*left[j],z=(double)local[i][2]*up[j];
            double v;
            if(i==3)v=(j==1?z+y+x:x+z+y)+o[j];
            else v=(j==1||(i&&j==2))?y+z+x:x+y+z;
            world[4*i+j]=(float)v;
            if(!isfinite(world[4*i+j]))return 0;
        }
        world[4*i+3]=i==3?1.f:0.f;
    }
    return 1;
}
#endif
static int ScriptTagWorld(const float o[3],const float a[3],const float local[4][3],float world[16]){
#if defined(_MSC_VER) && defined(_M_IX86)
    int ok;
    unsigned char saved[108];uint32_t mx,nearestMx=0x1f80u;
    const unsigned short nearest=0x027f;
    __asm fnsave saved
    __asm stmxcsr mx
    __asm fldcw nearest
    __asm ldmxcsr nearestMx
    ok=ScriptTagWorldInner(o,a,local,world);
    __asm ldmxcsr mx
    __asm frstor saved
    return ok;
#else
    (void)o;(void)a;(void)local;(void)world;
    return 0;
#endif
}
/* 20010CD0 reads an affine frame with 16-byte stride. The 10B80
 * convention is the same after discarding each fourth component. */
static int ScriptTagAngles(const float world[16],float out[3]){
#if defined(_MSC_VER) && defined(_M_IX86)
    float packed[12];
    int i,ok;
    unsigned char saved[108];uint32_t mx,nearestMx=0x1f80u;
    const unsigned short nearest=0x027f;
    for(i=0;i<4;i++)memcpy(packed+i*3,world+i*4,12);
    __asm fnsave saved
    __asm stmxcsr mx
    __asm fldcw nearest
    __asm ldmxcsr nearestMx
    ok=C1EL_Angles(packed,out);
    __asm ldmxcsr mx
    __asm frstor saved
    return ok;
#else
    (void)world;(void)out;
    return 0;
#endif
}

extern int G_Cod1MapTagView(const cod1ActorBankOwner_t*,const GscEntityRef*,
 uint64_t,int,int(*)(void*),void*,const GscActorLookRequest*,int,uint64_t,uint64_t,uint64_t);

typedef struct {
    const GscEntityRef*input;
    const GscActorLookRequest*request;
    GscActorLookRequest original;
    GscEntityRef ref;
    ScriptModelThreadOwner receipt;
    gentity_t body;
    cod1ActorBankOwner_t bank;
    char path[sizeof(((cod1ScriptModelRequest_t*)0)->path)];
    uint64_t serial,generation;
    int frame,now,vehicle;
    int (*current)(void*);
    void*ctx;
} C1ScriptTagCall;

static int ScriptTagCheck(const C1ScriptTagCall*c){
    const GscEntityRef*r=&c->ref;
    const ScriptModelThreadOwner*slot=scriptModelThreads+r->slot;
    GscTreeModel live;
    const gentity_t*e=g_entities+r->slot;
    return cod1ActorLookOperation.busy&&!cod1ActorLookOperation.cancelled&&
        cod1ActorLookOperation.serial==c->serial&&!cod1GenericOperation.busy&&
        !cod1GenericOperation.cancelled&&cod1MapTrees.generation==c->generation&&
        ActorGenericMapMatches(&c->bank)&&level.time==c->now&&level.framenum==c->frame&&
        G_Cod1ScriptFrameEntered()&&cod1EntityReady&&!memcmp(r,c->input,sizeof(*r))&&
        (!c->request||!memcmp(&c->original,c->request,sizeof(c->original)))&&
        (c->vehicle ? G_Cod1VehicleScriptTree(r,&live)&&!memcmp(&live,&c->receipt.tree,sizeof(live)) :
         !memcmp(&c->receipt,slot,sizeof(*slot))&&G_Cod1ScriptTreeCurrent(r,&slot->tree))&&
        !memcmp(&c->body,e,sizeof(*e))&&e->model&&!strcmp(e->model,c->path);
}
static int ScriptTagFence(const C1ScriptTagCall*c){
    return ScriptTagCheck(c)&&c->current(c->ctx)==1&&ScriptTagCheck(c);
}
/* 20032360. Within a single GAME time the same token reuses the first
 * matrix, even if a later command moved that same model. Keep the saved
 * result local until all ownership checks have returned. */
static int ScriptTagSample(const C1ScriptTagCall*c,float world[16]){
    const char*name=c->original.tag;
    const GscEntityRef*r=&c->ref;
    const GscTreeModel*model=c->vehicle?&c->receipt.tree:&scriptModelThreads[r->slot].tree;
    const C1ScriptTagCache*hit=&scriptTagCache;
    cod1ScriptTagResult_t lookup={0},row={0};
    int missing=0;
    if(!name[0]||!memchr(name,0,sizeof(c->original.tag)))return 0;
    if(hit->tick==c->now&&hit->index==(unsigned)c->body.s.modelindex&&
       !memcmp(&hit->bank,&c->bank,sizeof(c->bank))&&!memcmp(&hit->owner,r,sizeof(*r))&&
       !memcmp(&hit->model,model,sizeof(*model))&&!strcmp(hit->tag,name)){
        memcpy(world,hit->world,sizeof(hit->world));
        return 1;
    }
    if(c->vehicle){
        int status=G_Cod1VehicleScriptTag(r,model,name,-1,&lookup);
        if(status!=1)return status<0&&ScriptTagFence(c)?-1:0;
        if(!ScriptTagFence(c)||G_Cod1VehicleScriptTag(r,model,name,lookup.index,&row)!=1)return 0;
    }else{
        if(!ScriptTagQuery(r,model,name,-1,&lookup,NULL,0,&missing))
            return missing&&ScriptTagFence(c)?-1:0;
        if(!ScriptTagFence(c)||!G_Cod1ScriptTag(r,model,name,lookup.index,&row))return 0;
    }
    if(row.frame!=lookup.frame||!ScriptTagFence(c))return 0;
    return ScriptTagWorld(c->body.r.currentOrigin,c->body.r.currentAngles,row.matrix,world);
}

static int ScriptTagReadMap(const GscEntityRef*input,uint64_t runtime,int now,
        const GscActorLookRequest*q,GscActorLookReply*out,char*error,size_t cap,
        int(*current)(void*),void*ctx){
    C1ScriptTagCall c;
    const ScriptModelThreadOwner*slot;
    const GscTreeModel*m;
    const gentity_t*e;
    float world[16],vector[3];
    int status=0,ok=0;
    if(!input||!runtime||!current||input->slot>=MAX_GENTITIES||
       cod1ActorLookOperation.busy||cod1ActorLookOperation.serial==UINT64_MAX||
       cod1GenericOperation.busy||!G_Cod1ScriptFrameEntered()||now!=level.time||
       !ActorGenericMapMatches(&cod1GenericMapOwner)||input->epoch!=cod1GenericMapOwner.epoch||
       !G_Cod1EntitySameAllocation(input)||!ActorGoalBuffers(input,sizeof(*input),out,out?sizeof(*out):0,error,cap)||
       ActorGenericPrivate(input,sizeof(*input))||ActorGenericPrivate(error,cap)||
       (q&&(!out||input!=&q->entity||q->runtime_identity!=runtime||!q->catalog_identity||q->now_ms!=now||
            q->precision_bits!=53||q->rounding||ActorGenericPrivate(q,sizeof(*q))||ActorGenericPrivate(out,sizeof(*out))||
            (q->method!=GSC_ACTOR_LOOK_TAG_ORIGIN&&q->method!=GSC_ACTOR_LOOK_TAG_ANGLES))))return 0;
    slot=scriptModelThreads+input->slot;e=g_entities+input->slot;
    c.vehicle=e->s.density==COD1_VEHICLE_NET_MARKER;
    if(c.vehicle){
        memset(&c.receipt,0,sizeof(c.receipt));
        if(!G_Cod1VehicleScriptTree(input,&c.receipt.tree))return 0;
    }else{
        if(!G_Cod1ScriptTreeCurrent(input,&slot->tree))return 0;
        c.receipt=*slot;
    }
    m=c.vehicle?&c.receipt.tree:&slot->tree;
    if(!m->topology||!e->s.modelindex||!e->model||
       !*e->model||strlen(e->model)>=sizeof(c.path)||m->key.slot!=input->slot||
       m->key.epoch!=input->epoch||m->key.generation!=input->generation)return 0;
    c.input=input;c.ref=*input;c.request=q;c.body=*e;c.bank=cod1GenericMapOwner;
    c.frame=level.framenum;c.now=now;c.current=current;c.ctx=ctx;c.generation=cod1MapTrees.generation;
    strcpy(c.path,e->model);
    if(q)c.original=*q;
    c.serial=++cod1ActorLookOperation.serial;
    cod1ActorLookOperation.busy=1;cod1ActorLookOperation.cancelled=0;
    if(!G_Cod1MapTagView(&c.bank,input,runtime,now,current,ctx,q,0,m->key.lease,m->topology,m->revision)||
       !ScriptTagFence(&c))goto done;
    if(q){
        status=ScriptTagSample(&c,world);
        if(status!=1){
            if(status<0&&ScriptTagCheck(&c))EntityError(error,cap,"tag argument not found in current model");
            goto done;
        }
        if(q->method==GSC_ACTOR_LOOK_TAG_ORIGIN)memcpy(vector,world+12,12);
        else if(!ScriptTagAngles(world,vector))goto done;
    }
    if(!ScriptTagFence(&c)||
       !G_Cod1MapTagView(&c.bank,input,runtime,now,current,ctx,q,1,m->key.lease,m->topology,m->revision)||
       !ScriptTagCheck(&c))goto done;
    if(q){
        scriptTagCache.bank=c.bank;scriptTagCache.owner=c.ref;scriptTagCache.model=*m;
        scriptTagCache.index=c.body.s.modelindex;scriptTagCache.tick=now;
        strcpy(scriptTagCache.tag,c.original.tag);
        memcpy(scriptTagCache.world,world,sizeof(world));
        memset(out,0,sizeof(*out));out->kind=GSC_ACTOR_LOOK_RESULT_VECTOR;
        memcpy(out->vector_bits,vector,12);
    }
    ok=1;
done:
    cod1ActorLookOperation.busy=0;
    return ok;
}
