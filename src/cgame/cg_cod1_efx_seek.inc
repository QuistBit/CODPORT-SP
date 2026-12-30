/* Admit all alternatives before replay. A death callback may allocate in
 * the just-freed slot. Only rows visited by the true final pass are drawn. */
static int ceRangeGraph(int id,int depth,unsigned char height[CE_CACHE],int *physical) {
    const ceCached *c;
    int i,j,h=1,visual;
    if(id<=0 || id>ceState.cacheCount || depth>CE_DEPTH)return 0;
    c=ceState.cache+id-1;
    if(c->mode!=6 || c->state!=2 || !c->scriptTicket || !c->def ||
       c->def->count<=0 || c->def->count>CEFX_PRIMS)return 0;
    visual=c->def->count;
    /* ceSpawnAttached skips the admitted terminal cue. Match the simple
     * visual sampler here, without allowing sounds in a replayed child. */
    if(c->sound) {
        const cePrimitive *cue=c->def->prim+visual-1;
        if(depth || cue->type!=CE_SOUND || cue->soundCount!=1 ||
           !ceScriptModelBurst(c->def,visual-1))return 0;
        --visual;
    }
    if(height[id-1])return depth+height[id-1]<=CE_DEPTH+1;
    for(i=0;i<visual;i++) {
        const cePrimitive *p=c->def->prim+i;
        const int *children;
        int n;
        if(p->soundCount)return 0;
        if(p->flags&CE_PHYSICS)*physical|=1;
        if(p->type==CE_DECAL) {
            if(p->flags || p->playCount || p->emitCount || p->modelCount || p->impactCount ||
               p->deathCount || p->shaderCount<=0 || p->shaderCount>CEFX_MEDIA)return 0;
            for(j=0;j<p->shaderCount;j++) {
                qhandle_t h=c->shaders[i][j];
                /* These two legacy shaders retain frame-dependent colours. */
                if(!h || h==cgs.media.energyMarkShader || h==cgs.media.zombieSpiritWallShader)return 0;
            }
            *physical|=2;
            continue;
        }
        if(p->type==CE_RUNNER) {
            if(p->flags || p->emitCount || p->shaderCount || p->modelCount ||
               p->impactCount || p->deathCount)return 0;
            n=p->playCount;children=c->child[i];
        } else if(p->type==CE_EMITTER) {
            if(p->playCount || p->shaderCount || p->deathCount)return 0;
            if(p->flags&CE_MODEL) {
                if((!(p->flags&CE_PHYSICS) && !ceFreeScriptModel(p)) ||
                   p->flags&~(CE_MODEL|CE_PHYSICS|CE_IMPACT_KILLS|CE_IMPACTFX) ||
                   p->emitCount || p->modelCount<=0 || p->modelCount>CEFX_MEDIA ||
                   p->impactCount!=!!(p->flags&CE_IMPACTFX))return 0;
                for(j=0;j<p->modelCount;j++)if(!c->models[i][j])return 0;
                if(!p->impactCount)continue;
                n=p->impactCount;children=c->impactFx[i];
            } else {
                if(p->modelCount || p->impactCount ||
                   !(p->flags&CE_EMIT) || p->flags&~(CE_EMIT|CE_PHYSICS|CE_IMPACT_KILLS) ||
                   ((p->flags&CE_PHYSICS) && !(p->flags&CE_IMPACT_KILLS)))return 0;
                n=p->emitCount;children=c->emitted[i];
            }
        } else {
            if((p->type!=CE_PARTICLE && p->type!=CE_ORIENTED && p->type!=CE_LINE &&
                p->type!=CE_TAIL && p->type!=CE_LIGHT) || p->playCount || p->emitCount ||
               p->modelCount || p->impactCount)return 0;
            if(p->flags&CE_DEATHFX) {
                if((p->type!=CE_PARTICLE && p->type!=CE_ORIENTED) ||
                   p->flags&~(CE_DEATHFX|CE_ALPHA) || p->deathCount!=1)return 0;
                n=p->deathCount;children=c->deathFx[i];
            } else {
                if(p->deathCount)return 0;
                if(p->flags&CE_PHYSICS) {
                    if(!ceScriptParticleBounce(p) && (!(p->flags&CE_IMPACT_KILLS) ||
                       (p->flags&~(CE_ALPHA|CE_PHYSICS|CE_IMPACT_KILLS|CE_SHADER_TIME))))return 0;
                } else if((p->flags&~(CE_ALPHA|CE_SHADER_TIME)) && !ceStandaloneImpactParticle(p))return 0;
                continue;
            }
        }
        if(n<=0 || n>CEFX_MEDIA)return 0;
        for(j=0;j<n;j++) {
            int child=children[j];
            if(!ceRangeGraph(child,depth+1,height,physical))return 0;
            if(h<=height[child-1])h=height[child-1]+1;
        }
    }
    height[id-1]=(unsigned char)h;
    return 1;
}
static int ceRangeCurrent(const ceScriptLease *lease,uint64_t scene) {
    return scene==ceScriptSceneGeneration && ceScriptCurrent(lease) && ceRangeSeeking>0 &&
           scene==ceScriptSceneGeneration && cgs.cod1MapEntities &&
           cgs.gametype==GT_SINGLE_PLAYER && cgs.localServer &&
           !Q_stricmp(cgs.mapname,"maps/render_test.bsp");
}
/* The real client world trace is deterministic for this capture only when
 * CG_ClipMoveToEntities has no participants. Nothing edits the solid list.
 * Stop on any change of the scene, snapshot pair, camera or lease. */
struct ceRangeTrace_s {
    const ceScriptLease *lease;
    uint64_t scene;
    const snapshot_t *current,*next;
    int message,currentTime,nextTime,physicsTime,renderFlags;
    vec3_t eye,axis[3];
    unsigned hostRandom;
    int remaining;
    int decals,markTime,age,fragments;
    markPoly_t *marks;
};
static int ceRangeTraceCurrent(const struct ceRangeTrace_s *t) {
    return ceRangeCurrent(t->lease,t->scene) &&
        (!t->decals || (t->markTime==cg_markTime.integer && CG_Cod1RenderTestInG())) &&
        t->current==cg.snap && t->next==cg.nextSnap &&
        t->currentTime==cg.snap->serverTime &&
        (!cg.nextSnap || t->nextTime==cg.nextSnap->serverTime) &&
        t->message==cgs.processedSnapshotNum && t->physicsTime==cg.physicsTime &&
        t->renderFlags==cg.refdef.rdflags &&
        !memcmp(t->eye,cg.refdef.vieworg,sizeof(t->eye)) &&
        !memcmp(t->axis,cg.refdef.viewaxis,sizeof(t->axis)) &&
        CG_Cod1RenderTestSolidCount()==0;
}
static int ceRangeTrace(ceRangeBatch *q,trace_t *hit,const vec3_t start,const vec3_t end) {
    struct ceRangeTrace_s *t=q->trace;
    unsigned local=ceState.random;
    int i,ok=0;
    if(!t || t->remaining<=0) { q->failed=1;return 0; }
    --t->remaining;
    /* The trace and admission functions are callbacks. Expose the game's
     * stream while they run and keep any changes they legitimately make. */
    ceState.random=t->hostRandom;
    if(ceRangeTraceCurrent(t)) {
        CG_Trace(hit,start,NULL,NULL,end,ENTITYNUM_NONE,MASK_SOLID);
        ok=ceRangeTraceCurrent(t) &&
           (hit->entityNum==ENTITYNUM_WORLD || hit->entityNum==ENTITYNUM_NONE) &&
           hit->fraction>=0 && hit->fraction<=1;
        if(ok && hit->fraction<1 && !hit->allsolid && !hit->startsolid)
            for(i=0;i<3;i++)
                if(!CQ_Finite(hit->endpos[i]) || !CQ_Finite(hit->plane.normal[i]))ok=0;
    }
    t->hostRandom=ceState.random;
    ceState.random=local;
    if(!ok)q->failed=1;
    return ok;
}
static int ceRangeCollectMark(void *user,const markPoly_t *mp) {
    struct ceRangeTrace_s *t=user;
    markPoly_t *copy;
    /* Bound work even for already expired marks. Refuse an oversized
     * request before drawing rather than replacing gameplay marks. */
    if(++t->fragments>MAX_MARK_POLYS)return 0;
    /* CG_AddMarks precedes CE in CG_DrawActiveFrame. A new mark is first
     * visible at the next sample. The usual final zero-alpha frame counts. */
    if(t->age<=mp->time || t->age>mp->time+mp->duration)return 1;
    copy=(markPoly_t *)malloc(sizeof(*copy));
    if(!copy)return 0;
    *copy=*mp;
    copy->nextMark=t->marks;
    t->marks=copy;
    return 1;
}
static void ceRangeProject(ceRangeBatch *q,const ceLive *copy,const trace_t *trace,int life) {
    struct ceRangeTrace_s *t=q->trace;
    unsigned local=ceState.random;
    int ok;
    if(!t || !t->decals) { q->failed=1;return; }
    ceState.random=t->hostRandom;
    ok=ceRangeTraceCurrent(t) &&
       CG_Cod1RangeProject(copy->shader,trace->endpos,trace->plane.normal,copy->rotation,
           ceClamp(copy->rgb0[0],0,1),ceClamp(copy->rgb0[1],0,1),ceClamp(copy->rgb0[2],0,1),
           ceClamp(copy->alpha0,0,1),ceClamp(copy->size0,0,8192),(int)q->now,life,
           ceRangeCollectMark,t) &&
       ceRangeTraceCurrent(t);
    t->hostRandom=ceState.random;
    ceState.random=local;
    if(!ok)q->failed=1;
}
static int ceRangeReplay(int id,const vec3_t origin,const vec3_t basis[3],
                         int ms,const ceScriptLease *lease) {
    unsigned char height[CE_CACHE]={0};
    uint64_t scene=ceScriptSceneGeneration;
    ceRangeBatch q={0};
    ceLive *pages[(CE_LIVE+CE_RANGE_PAGE-1)/CE_RANGE_PAGE];
    int i,at=0,visible=0,physical=0;
    struct ceRangeTrace_s t={0};
    unsigned drawn[(CE_LIVE+31)/32]={0};
    if(!ceRangeGraph(id,0,height,&physical))return -1;
    if(physical) {
        if(!cg.snap || CG_Cod1RenderTestSolidCount()!=0)return -1;
        t.decals=physical&2;
        if(t.decals && !CG_Cod1RenderTestInG())return -1;
        t.age=ms;t.markTime=cg_markTime.integer;
        t.lease=lease;t.scene=scene;
        t.current=cg.snap;t.next=cg.nextSnap;
        t.currentTime=cg.snap->serverTime;
        if(t.next)t.nextTime=t.next->serverTime;
        t.message=cgs.processedSnapshotNum;t.physicsTime=cg.physicsTime;
        t.renderFlags=cg.refdef.rdflags;
        VectorCopy(cg.refdef.vieworg,t.eye);
        memcpy(t.axis,cg.refdef.viewaxis,sizeof(t.axis));
        t.remaining=CE_LIVE*4;
        q.trace=&t;
    }
    /* Hard replay ceiling independent of the requested age. Charge the
     * active slot span, allocation probes, spawn attempts and 8 ms ticks.
     * Failure is reported before submitting any part of an incomplete tree. */
    q.work=CE_LIVE*1024;
    q.pages=pages;q.budget=CE_BUDGET;q.serial=ceScriptSerial;
    t.hostRandom=ceState.random;
    ceState.random=0xa61579b3U;
    ceSpawnInto(id,origin,basis,0,0,&q);
    while(!q.failed) {
        double next=(double)ms+1;
        if(!ceRangeCharge(&q,q.count+1))break;
        if(at==ms)q.draw=drawn;
        ceScheduleFrame(q.now,&q);
        if(q.failed || at==ms)break;
        /* Jump over idle frames, keeping the original 50 ms grid and
         * the last partial step. Nothing can be born without a live row. */
        for(i=0;i<q.count;i++) {
            const ceLive *l=ceFrameSlot(&q,i);
            if(!l->used)continue;
            if(l->start<=at) { next=at;break; }
            if(next>l->start)next=l->start;
        }
        if(next>ms)break;
        at=next<=at?at+50:(int)ceil(next/50.0)*50;
        if(at>ms)at=ms;
        q.now=(double)at;q.budget=CE_BUDGET;
    }
    ceState.random=t.hostRandom;
    if(q.failed || !(physical?ceRangeTraceCurrent(&t):ceRangeCurrent(lease,scene)))visible=-2;
    /* Match CG_AllocMark's newest-first order and draw marks ahead of
     * the final CE rows. Discard all private fragments on every failure. */
    while(t.marks) {
        markPoly_t *mp=t.marks;
        t.marks=mp->nextMark;
        if(visible>=0) {
            if(CG_Cod1RangeDrawMark(mp,ms) && ceRangeTraceCurrent(&t))++visible;
            else visible=-2;
        }
        free(mp);
    }
    if(visible>=0)for(i=0;i<q.count;i++) {
        ceLive *l=ceFrameSlot(&q,i);
        if(!(drawn[i/32]&(1u<<(i%32))))continue;
        /* ceDrawAt expects absolute start/end for interpolation, and the
         * range-local time for shader starts and per-frame noise. */
        l->start+=(double)lease->time-ms;
        l->end+=(double)lease->time-ms;
        ceDrawAt(l,(unsigned)ms);
        if(!(physical?ceRangeTraceCurrent(&t):ceRangeCurrent(lease,scene))) { visible=-2;break; }
        ++visible;
    }
    for(i=0;i<q.count;i+=CE_RANGE_PAGE)free(pages[i/CE_RANGE_PAGE]);
    return visible;
}
