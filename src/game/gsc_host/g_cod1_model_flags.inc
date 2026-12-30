/* GAME 384E0, 38070 and 380B0. The constructor receipt stands for the
 * native script_model flag. No actor, sentient or damage owner is made. */
static int modelWorldBusy,modelWorldReentered;

static int ModelWorldCurrent(const GscEntityRef *q){
    return EntityValidate(NULL,q)&&G_Cod1EntitySameAllocation(q)&&
        !level.spawning&&!level.restarted&&level.time>=0;
}
static int ModelWorldRole(const GscEntityRef *q,int kind){
    const gentity_t *e=g_entities+q->slot;
    const ScriptModelThreadOwner *r=scriptModelThreads+q->slot;
    if((kind!=1&&kind!=2)||e->item||e->s.solid||ScriptModelThreadKind(e)!=kind||
       r->loading||r->editing||r->releasing)return 0;
    if(r->born&&!memcmp(&r->owner,q,sizeof(*q)))
        return r->kind==kind&&G_Cod1RuntimeScriptContents(q)>=0;
    return G_Cod1PlacedModelThreadCurrent(q,q->generation)?2:0;
}
/* GAME 39F00 and 39FC0 change C4 and the prediction bit only on brushes.
 * For a script_model or script_origin both tail-call DPrintf (1D010).
 * The latter branch still requires a genuine live constructor and lease.
 * In particular, hiding a brush or losing its link never changes its role. */
int G_Cod1ScriptSolidity(int solid,const GscEntityRef *input,int now,char *error,size_t cap,
                         int (*current)(void *),void *lease){
    GscEntityRef q;
    const gentity_t *e;
    gentity_t before;
    int tick,frame,kind,role,pass;
    if(modelWorldBusy){modelWorldReentered=1;return 0;}
    if(!input||!current||now<0||(solid!=0&&solid!=1))goto refuse;
    q=*input;
    if(!ModelWorldCurrent(&q))goto refuse;
    e=g_entities+q.slot;
    if(e->classname&&!strcmp(e->classname,"script_brushmodel"))
        return solid?G_Cod1ScriptBrushSolid(input,now,error,cap,current,lease):
                     G_Cod1ScriptBrushNotSolid(input,now,error,cap,current,lease);
    kind=ScriptModelThreadKind(e);
    if(!kind||g_gametype.integer!=GT_SINGLE_PLAYER||!G_Cod1MapEntities())goto refuse;
    role=ModelWorldRole(&q,kind);
    if(!role)goto refuse;
    tick=level.time;frame=level.framenum;before=*e;
    modelWorldBusy=1;modelWorldReentered=0;
    for(pass=0;pass<2;pass++){
        if(current(lease)!=1||modelWorldReentered||level.time!=tick||level.framenum!=frame||
           g_gametype.integer!=GT_SINGLE_PLAYER||!G_Cod1MapEntities()||
           memcmp(input,&q,sizeof(q))||!ModelWorldCurrent(&q)||
           memcmp(e,&before,sizeof(before))||ModelWorldRole(&q,kind)!=role)break;
        if(!pass)G_DPrintf("cannot use the solid/notsolid commands on a %s entity\n",
                           kind==1?"script_model":"script_origin");
    }
    modelWorldBusy=0;
    if(pass==2)return 1;
refuse:
    EntityError(error,cap,"solid/notsolid requires a current script brush, model or origin and session");
    return 0;
}
static int ModelWorldApply(int method,const GscEntityRef *input,int now,char *error,size_t cap,
                           int (*current)(void *),void *lease){
    GscEntityRef q;
    gentity_t before,*e;
    ScriptModelThreadOwner *r;
    int tick,role=0,i;
    if(!input||!current||now<0||!GSC_MODEL_FLAGS_METHOD(method))return 0;
    q=*input;
    if(!ModelWorldCurrent(&q))return 0;
    tick=level.time;
    e=g_entities+q.slot;before=*e;
    if(method==GSC_MAKE_FAKE_AI_METHOD){
        role=ModelWorldRole(&q,1);
        if(!role){
            EntityError(error,cap,"makeFakeAI must be applied to a script_model");
            return 0;
        }
        if(e->r.linkcount<0||e->r.linkcount==INT_MAX)return 0;
        for(i=0;i<3;i++)if(!isfinite(e->r.currentOrigin[i])||!isfinite(e->r.currentAngles[i]))return 0;
    }
    if(current(lease)!=1||modelWorldReentered||level.time!=tick||
       memcmp(input,&q,sizeof(q))||!ModelWorldCurrent(&q)||memcmp(e,&before,sizeof(before))||
       (role&&ModelWorldRole(&q,1)!=role)){
        EntityError(error,cap,"model action lost its receiver or session");
        return 0;
    }
    /* The lighting flags are independent of class, hull and link state. */
    if(method==GSC_LOCK_LIGHT_VIS_METHOD){e->s.eFlags|=C1SM_LOCK_LIGHT_VIS;return 1;}
    if(method==GSC_UNLOCK_LIGHT_VIS_METHOD){e->s.eFlags&=~C1SM_LOCK_LIGHT_VIS;return 1;}

    ActorNativeStaticInvalidateSource(&q);
    r=scriptModelThreads+q.slot;
    e->r.svFlags&=~0x18;
    e->s.eFlags|=C1SM_FAKE_AI;
    VectorSet(e->r.mins,-15,-15,0);
    VectorSet(e->r.maxs,15,15,72);
    /* Ordinary models keep native 2080 in the constructor receipt only.
     * makeFakeAI adds 8000 and publishes the resulting box to the world. */
    e->r.contents=C1SM_DRONE_CONTENTS;
    if(role==1)r->nativeContents=C1SM_DRONE_CONTENTS;
    trap_LinkEntity(e);
    if(!modelWorldReentered&&level.time==tick&&!memcmp(input,&q,sizeof(q))&&
       ModelWorldCurrent(&q)&&e->r.linked&&e->r.linkcount==before.r.linkcount+1&&
       e->r.svFlags==(before.r.svFlags&~0x18)&&
       e->s.eFlags==(before.s.eFlags|C1SM_FAKE_AI)&&C1SM_DroneShape(e)&&
       ModelWorldRole(&q,1)==role)return 1;
    /* Never write back a saved body after crossing the link boundary. */
    if(role==1&&G_Cod1EntitySameAllocation(&q)&&r->born&&!memcmp(&q,&r->owner,sizeof(q)))r->broken=1;
    EntityError(error,cap,"makeFakeAI lost its receiver during link");
    return 0;
}
int G_Cod1ModelWorldAction(int method,const GscEntityRef *input,int now,char *error,size_t cap,
                           int (*current)(void *),void *lease){
    int ok;
    if(modelWorldBusy){modelWorldReentered=1;return 0;}
    modelWorldBusy=1;modelWorldReentered=0;
    ok=ModelWorldApply(method,input,now,error,cap,current,lease);
    modelWorldBusy=0;
    return ok;
}
