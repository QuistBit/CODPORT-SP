/* Shared 736A0 projection, separate placed and dynamic authority. A graph
 * result is DATA only. It grants no claim, movement or entry permission. */
static int cod1PlacedTargetBusy,cod1PlacedTargetCancelled;
static int ActorFactoryTargetCurrent(GscSession *,uint64_t,const GscEntityRef *,const cod1ActorLease_t *);
static int NativeStaticTextCapture(const char *,cod1NativeStaticText_t *);
typedef struct {
    const GscActorBootstrapServices *api;
    GscSession *session;
    GscEntityRef source;
    uint64_t id,program,intake;
    int now,previous,frame;
} ActorTargetScope;
typedef struct {
    C1PostinitPosition v;
    cod1NativeStaticText_t target,name;
    GscEntityRef prior;
    uint32_t team,followMin,followMax,deadline,tail[4];
    int32_t debug;
    float angles[3];
} ActorTargetInputs;
static int ActorTargetPhaseCurrent(const ActorTargetScope *c,const cod1ActorLease_t *l,int attempted){
    const cod1ActorRecord_t *a;
    if(cod1PlacedTargetCancelled||!ActorMapAvailable()||!cod1EntityReady||level.spawning||level.restarted||
       level.time!=c->now||level.previousTime!=c->previous||level.framenum!=c->frame||
       l->kind!=COD1_ACTOR_LEASE_ACTOR||!ActorLeaseValid(l))return 0;
    if(c->session){
        if(!c->program||!c->intake||!EntityValidate(NULL,&c->source)||
           G_Cod1SpawnerIntakeIdentity(&c->source)!=c->intake||
           gsc_session_spawn_issued_owner_program(c->session,c->id,&c->source,&l->entity,l->serial)!=c->program||
           !ActorFactoryTargetCurrent(c->session,c->id,&c->source,l))return 0;
    }else if(!c->api||!G_Cod1ActorBootstrapPostinitCurrent(l))return 0;
    a=cod1Actors+l->actorIndex;
    return a->positionPostinit&&a->targetAttempted==attempted&&!a->placedTargetApplied&&!a->dynamicTargetApplied&&a->alive&&
        !a->initialized&&a->nativeDataInitialized&&a->dataInitialized&&
        !memcmp(a->nativeData.entity.origin,g_entities[l->entity.slot].r.currentOrigin,12)&&
        !memcmp(a->nativeData.entity.angles,g_entities[l->entity.slot].r.currentAngles,12)&&
        a->spatial.linked&&!a->spatial.busy&&!a->dobj.busy&&!a->modelBusy&&!a->modelMethodBusy&&
        !a->motion.active&&!a->motion.busy&&!a->goal.assigned&&!a->criticalBusy&&!a->scriptStateBusy;
}
static int ActorTargetScopeCurrent(const ActorTargetScope*c,const cod1ActorLease_t*l){
    return ActorTargetPhaseCurrent(c,l,0);
}

static int ActorPlacedTargetBank(ActorTargetScope*,const cod1ActorLease_t*);
/* 73941 runs inside the issued or placed target operation, before script INIT.
 * Keep this authority local to the node's two scans. It cannot authorize
 * an ordinary UPDATE, replay the goal write or complete the factory. */
typedef struct {
    ActorTargetScope scope;
    cod1ActorLease_t observer;
    GscActorBootstrapNodeTarget node;
} C1TargetScan;
static const C1TargetScan *cod1TargetScan;
/* Placement may clear a node's type without discarding its name or
 * resolved position. It remains a point target, never a cover claim. */
static int ActorTargetNodeReply(const GscActorBootstrapNodeTarget*n){
    return n->status==1||(n->status==2&&n->type<=17&&
        isfinite(n->origin[0])&&isfinite(n->origin[1])&&isfinite(n->origin[2]));
}
static int ActorTargetNeedsScan(const GscActorBootstrapNodeTarget*n){
    return n->status==2&&n->type>=2&&n->type<=12;
}
static int ActorTargetScanCurrent(const C1TargetScan *p,const cod1ActorLease_t *l){
    return p&&p==cod1TargetScan&&cod1PlacedTargetBusy==1&&!cod1PlacedTargetCancelled&&
        (!!p->scope.session!=!!p->scope.api)&&p->scope.id&&p->scope.program&&
        ActorTargetNeedsScan(&p->node)&&l&&!memcmp(l,&p->observer,sizeof(*l))&&
        ActorTargetPhaseCurrent(&p->scope,l,1)&&p==cod1TargetScan&&!cod1PlacedTargetCancelled&&
        !memcmp(cod1Sentients[l->sentientIndex].rawGoal.position,p->node.origin,12);
}
static int ActorTargetScanNode(const ActorTargetScope*c,const cod1ActorLease_t*l,
    const GscActorBootstrapNodeTarget*node,char*error,size_t cap){
    C1TargetScan scan;
    int ok;
    if(cod1TargetScan){cod1PlacedTargetCancelled=1;return 0;}
    scan.scope=*c;scan.observer=*l;scan.node=*node;
    /* A BSP row has a synchronous bootstrap facade and no issued spawn.
     * Pin the live map bank without borrowing a controller's INIT. */
    if(!c->session&&!ActorPlacedTargetBank(&scan.scope,l))return 0;
    cod1TargetScan=&scan;
    ok=ActorTargetScanCurrent(&scan,l)&&ActorSpawnNative6AA70(l,error,cap)&&
       ActorTargetScanCurrent(&scan,l)&&ActorSpawnNative6BA60(l,error,cap)&&
       ActorTargetScanCurrent(&scan,l);
    cod1TargetScan=NULL;
    return ok;
}
/* 73A80 also accepts named triggers and spawn points. The resulting
 * point is a complete order. Only a Sentient has an observation row
 * and can be tracked as a leader. Keep the map's target string intact. */
static int ActorTargetTracking(const cod1SentientRecord_t*s,const GscEntityRef*target,
                               const uint32_t*observation,GscEntityRef*out){
    if(observation){*out=*target;return 1;}
    if(s->followSerial||s->followPending||s->followDirect||s->rawGoal.node004c)return 0;
    memset(out,0,sizeof(*out));
    return 1;
}
/* Only fields that determine the decision travel across the query. A live
 * callback cannot silently retarget an actor or change its path preconditions. */
static int ActorTargetRead(const ActorTargetScope*c,const cod1ActorLease_t*l,ActorTargetInputs*out){
    const cod1ActorRecord_t *a;const cod1SentientRecord_t *s;const gentity_t *e;
    C1PostinitPosition *v=&out->v;
    if(!ActorTargetScopeCurrent(c,l))return 0;
    a=cod1Actors+l->actorIndex;s=cod1Sentients+l->sentientIndex;e=g_entities+l->entity.slot;
    memset(out,0,sizeof(*out));
    if(!NativeStaticTextCapture(e->target,&out->target)||
       !NativeStaticTextCapture(e->targetname,&out->name)||
       !s->enemyKnown||s->enemy.epoch||s->enemy.slot||s->enemy.generation)return 0;
    out->prior=s->rawGoal.entityGoal;
    if((out->prior.epoch||out->prior.slot||out->prior.generation)&&!EntityValidate(NULL,&out->prior))return 0;
    memcpy(out->angles,e->r.currentAngles,12);memcpy(v->position,e->r.currentOrigin,12);
    memcpy(v->goal,s->rawGoal.position,12);v->radius=s->defaults.goalradius;v->cell20=s->defaults.cell0020;
    v->node8=out->prior.epoch!=0;v->node40=s->rawGoal.node0040;v->node4c=s->rawGoal.node004c;
    v->path6f4=a->defaults.pathWords[(0x6f4-0x374)/4];
    v->cursor6fa=(int16_t)(a->defaults.pathWords[(0x6f8-0x374)/4]>>16);
    v->cell774=a->defaults.cell0774;v->cell7e4=a->rawGoalCell07e4;v->cell78f=a->rawGoalCell078f;
    out->team=s->defaults.team;out->followMin=a->defaults.allocation.followmin;
    out->followMax=a->defaults.allocation.followmax;out->deadline=s->nativeEnemyDeadline38;
    out->debug=g_cod1AIDebugThreat.integer;memcpy(out->tail,a->goalObservationTail,sizeof(out->tail));
    return !v->node40&&!v->node4c&&!(int16_t)v->path6f4&&!v->cursor6fa;
}
static int ActorTargetFirst(const char*text,int classname,GscEntityRef*out){
 unsigned i;for(i=0;i<(unsigned)level.num_entities&&i<MAX_GENTITIES;i++){
  gentity_t*e=g_entities+i;const char*value=classname?e->classname:e->targetname;
  if(e->inuse&&value&&!strcmp(text,value))return G_Cod1EntityCapture(e,out)?2:0;
 }return 1;
}
/* 0 invalid, 1 no entity (try graph), 2 exact entity, 3 start with
 * no current player. The last case passes NULL to 73810, no node fallback. */
static int ActorTargetNamed(const char*text,GscEntityRef*out){
    int found=ActorTargetFirst(text,0,out);
    if(found==2&&g_entities[out->slot].classname&&
       !strcmp(g_entities[out->slot].classname,"info_player_deathmatch")){
        memset(out,0,sizeof(*out));found=ActorTargetFirst("player",1,out);
        if(found==1)return 3;
    }
    return found;
}
/* Prove too few conversions for a bounded decimal prefix. Unknown CRT
 * syntax, exponents outside the supported parser and nonfinite values
 * cannot be classified as the native warning just because parsing failed. */
static int ActorTargetShortVector(const char *text){
    const char*p=text;int n;
    if(!strcmp(text,"-")||!strcmp(text,"."))return 1;
    for(n=0;n<2;n++){
        int digits=0;
        if(*p=='-'||*p=='+')++p;
        while(C1TargetDigit((unsigned char)*p)){++digits;++p;}
        if(*p=='.'){++p;while(C1TargetDigit((unsigned char)*p)){++digits;++p;}}
        if(!digits)return 0;
        while(C1TargetSpace((unsigned char)*p))++p;
        if(!*p)return 1;
    }
    return 0;
}
static int ActorTargetNode(const ActorTargetScope*c,const cod1ActorLease_t*l,const char*name,
 GscActorBootstrapNodeTarget*out,char*error,size_t cap){
    GscEntityRef row=l->entity;
    char text[128];
    memcpy(text,name,sizeof(text));memset(out,0,sizeof(*out));
    if(c->session){
        if(!gsc_session_spawn_node_target(c->session,c->id,&c->source,&row,l->serial,c->now,text,out)){
            EntityError(error,cap,"dynamic target requires its current published graph and issued owner");return 0;
        }
    }else if(!c->api->node_target(c->api->context,&row,text,out,error,cap))return 0;
    if(!ActorRefEqual(&row,&l->entity)||memcmp(text,name,sizeof(text))||
       !ActorTargetNodeReply(out)){
        EntityError(error,cap,"postinit node lookup returned an invalid status, type or borrowed owner");return 0;
    }
    return 1;
}
static int ActorTargetResolve(const ActorTargetScope*c,const cod1ActorLease_t*l,char*error,size_t cap){
    ActorTargetInputs saved,last;
    GscEntityRef tracking={0};
    GscActorBootstrapNodeTarget node={0},repeat={0};
    cod1ActorRecord_t*a;cod1SentientRecord_t*s;
    const uint32_t*observation=NULL;
    const float*position=NULL;
    C1FollowGoalPlan plan={0};
    const char*text;GscEntityRef picked={0},again={0};
    int found=0,vector=0,warning=0,entity=0,mask=0,changed=0;
    uint64_t directGraph=0,directSerial=0;
    float goal[3];unsigned i;
    if(!ActorTargetRead(c,l,&saved))goto lost;
    text=saved.target.text;
    if(saved.target.present){
        if(!text[0]){EntityError(error,cap,"empty target lacks an interned identity");return 0;}
        if(C1TargetDigit((unsigned char)text[0])||text[0]=='-'||text[0]=='.'){
            vector=C1TargetParse(text,goal);
            if(!vector){
                if(!ActorTargetShortVector(text)){EntityError(error,cap,"target coordinates require a supported finite decimal conversion");return 0;}
                warning=1;
            }
        }else{
            found=ActorTargetNamed(text,&picked);
            if(!found)goto lost;
            if(found==1){
                if(!ActorTargetNode(c,l,text,&node,error,cap))return 0;
                if(node.status==1)warning=2;
                else{
                    vector=1;memcpy(goal,node.origin,sizeof(goal));
                    mask=ActorTargetNeedsScan(&node);
                }
            }else if(found==3){
                if(saved.prior.epoch)goto lost;
            }else entity=!ActorRefEqual(&saved.prior,&picked);
        }
    }
    if(warning){
        if(!ActorTargetRead(c,l,&last)||memcmp(&saved,&last,sizeof(last)))goto lost;
        G_Printf(warning==1?"^3WARNING: entity '%s' targets bad position '%s'\n":
            "^3WARNING: entity '%s' couldn't find target '%s'\n",saved.name.text,text);
    }
    if(c->api&&c->api->current(c->api->context)!=1)goto lost;
    /* A placed current check or a warning is a real external call after the
     * first lookup. Reacquire the graph fence only on those paths. */
    if(found==1&&(c->api||warning)){
        if(!ActorTargetScopeCurrent(c,l)||!ActorTargetNode(c,l,text,&repeat,error,cap)||
           memcmp(&node,&repeat,sizeof(node)))goto lost;
    }
    if(!ActorTargetRead(c,l,&last)||memcmp(&saved,&last,sizeof(last)))goto lost;
    if(found&&(ActorTargetNamed(text,&again)!=found||!ActorRefEqual(&again,&picked)))goto lost;
    if(found==2&&!EntityValidate(NULL,&picked))goto lost;
    a=cod1Actors+l->actorIndex;s=cod1Sentients+l->sentientIndex;
    if(vector){
        for(i=0;i<3;i++)if(saved.v.goal[i]!=goal[i])changed=1;
        if(!C1PostinitTargetApply(&saved.v,goal))goto lost;
    }else if(entity){
        if(!ActorEntityGoalData(a,s,&picked,&observation,&position,&plan,error,cap))return 0;
        /* Spawn markers resolve to the player. A hostile or direct
         * target has an observation row without a formation plan. */
        if(observation&&!plan.target){
            unsigned index=cod1SentientByEntity[picked.slot];
            if(!index||index>COD1_SENTIENT_CAPACITY||
               !(directSerial=cod1Sentients[index-1].serial)||
               !(directGraph=G_Cod1PositionGoalGraph(l->entity.epoch)))goto lost;
        }
        if(!ActorTargetTracking(s,&picked,observation,&tracking)||
           !C1PostinitEntityTargetApply(&saved.v,position,0))goto lost;
    }
    /* No further provider calls. Commit the 739A0 or 73810 prefix before
     * 73941. Failure of a required hostile pass cannot replay the prefix. */
    if(vector||entity){
        memcpy(s->rawGoal.position,saved.v.goal,12);s->defaults.cell0020=saved.v.cell20;
        if(entity){
            ActorCommitFollowGoal(s,&plan);
            s->rawGoal.entityGoal=tracking;
            if(directSerial)ActorCommitDirectGoal(s,directSerial,directGraph,c->now);
        }
        else if(changed)memset(&s->rawGoal.entityGoal,0,sizeof(s->rawGoal.entityGoal));
        a->defaults.pathWords[(0x6f4-0x374)/4]=saved.v.path6f4;
        a->defaults.cell0774=saved.v.cell774;a->rawGoalCell07e4=saved.v.cell7e4;a->rawGoalCell078f=saved.v.cell78f;
        if(observation){
            a->rawGoalCell07e4=observation[0];
            memcpy(a->goalObservationTail,observation+1,sizeof(a->goalObservationTail));
        }
    }
    a->targetAttempted=1;
    if(mask&&!ActorTargetScanNode(c,l,&node,error,cap))return 0;
    if(c->session)a->dynamicTargetApplied=1;
    else a->placedTargetApplied=1;
    return 1;
lost:
    EntityError(error,cap,"target requires the same issued or placed Actor, live goal inputs and empty path");return 0;
}
static int ActorDynamicPostinitTarget(GscSession*s,uint64_t id,const GscEntityRef*source,
 const cod1ActorLease_t*l,char*error,size_t cap){
    ActorTargetScope scope={0};int ok;
    if(cod1PlacedTargetBusy){cod1PlacedTargetCancelled=1;return 0;}
    scope.session=s;scope.id=id;scope.source=*source;
    scope.intake=G_Cod1SpawnerIntakeIdentity(source);
    scope.program=gsc_session_spawn_issued_owner_program(s,id,source,&l->entity,l->serial);
    scope.now=level.time;scope.previous=level.previousTime;scope.frame=level.framenum;
    cod1PlacedTargetBusy=1;cod1PlacedTargetCancelled=0;
    ok=ActorTargetResolve(&scope,l,error,cap);
    cod1PlacedTargetBusy=0;return ok&&!cod1PlacedTargetCancelled;
}
static int ActorPlacedPostinitTarget(const GscActorBootstrapServices*input,const cod1ActorLease_t*inputLease,char*error,size_t cap){
    GscActorBootstrapServices api;cod1ActorLease_t l;ActorTargetScope scope={0};
    if(!input||!inputLease||ActorGoalPrivate(input,sizeof(*input))||ActorGoalPrivate(inputLease,sizeof(*inputLease))||
       ActorGoalPrivate(error,cap)||ActorOverlap(error,cap,input,sizeof(*input))||
       !ActorArguments(inputLease,sizeof(*inputLease),NULL,0,error,cap))return 0;
    api=*input;l=*inputLease;scope.api=&api;
    scope.now=level.time;scope.previous=level.previousTime;scope.frame=level.framenum;
    if(!api.current||!api.node_target||!api.storage_separate||!api.storage_separate(api.context,input,sizeof(*input))||
       !api.storage_separate(api.context,inputLease,sizeof(*inputLease))||!api.storage_separate(api.context,error,cap)||
       api.current(api.context)!=1)return 0;
    return ActorTargetResolve(&scope,&l,error,cap);
}
int G_Cod1ActorPlacedPostinitTarget(const GscActorBootstrapServices*api,const cod1ActorLease_t*l,char*error,size_t cap){
 int ok;
 if(cod1PlacedTargetBusy){cod1PlacedTargetCancelled=1;return 0;}
 if(ActorOverlap(api,api?sizeof(*api):0,&cod1PlacedTargetBusy,sizeof(cod1PlacedTargetBusy))||
    ActorOverlap(api,api?sizeof(*api):0,&cod1PlacedTargetCancelled,sizeof(cod1PlacedTargetCancelled))||
    ActorOverlap(l,l?sizeof(*l):0,&cod1PlacedTargetBusy,sizeof(cod1PlacedTargetBusy))||
    ActorOverlap(l,l?sizeof(*l):0,&cod1PlacedTargetCancelled,sizeof(cod1PlacedTargetCancelled))||
    ActorOverlap(error,cap,&cod1PlacedTargetBusy,sizeof(cod1PlacedTargetBusy))||
    ActorOverlap(error,cap,&cod1PlacedTargetCancelled,sizeof(cod1PlacedTargetCancelled)))return 0;
 cod1PlacedTargetBusy=1;cod1PlacedTargetCancelled=0;
 ok=ActorPlacedPostinitTarget(api,l,error,cap);
 cod1PlacedTargetBusy=0;return ok&&!cod1PlacedTargetCancelled;
}
