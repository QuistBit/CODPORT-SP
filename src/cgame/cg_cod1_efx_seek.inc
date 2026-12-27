/* Deterministic G capture for mode 6 runner and spatial emitter graphs.
 * Admission is transitive, including alternatives the seed will not pick.
 * Anything that can trace, use an attachment, mark a surface, start audio
 * or spawn on impact/expiry must stay in the live scheduler. */
static int ceRangeSeeking;
static int ceRangeGraph(int id,int depth,unsigned char height[CE_CACHE]) {
    const ceCached *c;
    int i,j,h=1;
    if(id<=0 || id>ceState.cacheCount || depth>CE_DEPTH)return 0;
    c=ceState.cache+id-1;
    if(c->mode!=6 || c->state!=2 || !c->scriptTicket || c->sound || !c->def ||
       c->def->count<=0 || c->def->count>CEFX_PRIMS)return 0;
    if(height[id-1])return depth+height[id-1]<=CE_DEPTH+1;
    for(i=0;i<c->def->count;i++) {
        const cePrimitive *p=c->def->prim+i;
        const int *children;
        int n;
        if(p->modelCount || p->impactCount || p->deathCount || p->soundCount)return 0;
        if(p->type==CE_RUNNER) {
            if(p->flags || p->emitCount || p->shaderCount)return 0;
            n=p->playCount;children=c->child[i];
        } else if(p->type==CE_EMITTER) {
            if(p->flags!=CE_EMIT || p->playCount || p->shaderCount)return 0;
            n=p->emitCount;children=c->emitted[i];
        } else {
            if((p->type!=CE_PARTICLE && p->type!=CE_ORIENTED && p->type!=CE_LINE &&
                p->type!=CE_TAIL && p->type!=CE_LIGHT) || p->playCount || p->emitCount ||
               ((p->flags&~(CE_ALPHA|CE_SHADER_TIME)) && !ceStandaloneImpactParticle(p)))return 0;
            continue;
        }
        if(n<=0 || n>CEFX_MEDIA)return 0;
        for(j=0;j<n;j++) {
            int child=children[j];
            if(!ceRangeGraph(child,depth+1,height))return 0;
            if(h<=height[child-1])h=height[child-1]+1;
        }
    }
    height[id-1]=(unsigned char)h;
    return 1;
}
static int ceRangeCurrent(const ceScriptLease *lease,uint64_t scene) {
    return scene==ceScriptSceneGeneration && ceScriptCurrent(lease) &&
           scene==ceScriptSceneGeneration && cgs.cod1MapEntities &&
           cgs.gametype==GT_SINGLE_PLAYER && cgs.localServer &&
           !Q_stricmp(cgs.mapname,"maps/render_test.bsp");
}
static int ceRangeReplay(int id,const vec3_t origin,const vec3_t basis[3],
                         int ms,const ceScriptLease *lease) {
    unsigned char height[CE_CACHE]={0};
    uint64_t scene=ceScriptSceneGeneration;
    ceRangeBatch q={0};
    ceLive *pages[(CE_LIVE+CE_RANGE_PAGE-1)/CE_RANGE_PAGE];
    int i,at=0,visible=0;
    unsigned saved;
    if(ceRangeSeeking)return -2;
    if(!ceRangeGraph(id,0,height))return -1;
    /* Hard replay ceiling independent of the requested age. Charge the
     * active slot span, allocation probes, spawn attempts and 8 ms ticks.
     * Failure is reported before submitting any part of an incomplete tree. */
    q.work=CE_LIVE*1024;
    ceRangeSeeking=1;
    q.pages=pages;q.budget=CE_BUDGET;q.serial=ceScriptSerial;
    saved=ceState.random;
    ceState.random=0xa61579b3U;
    ceSpawnInto(id,origin,basis,0,0,&q);
    while(!q.failed) {
        double next=(double)ms+1;
        if(!ceRangeCharge(&q,q.count+1))break;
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
    ceState.random=saved;
    if(q.failed || !ceRangeCurrent(lease,scene))visible=-2;
    else for(i=0;i<q.count;i++) {
        ceLive *l=ceFrameSlot(&q,i);
        if(!l->used || l->type==CE_EMITTER || ms<l->start || ms>=l->end)continue;
        /* ceDrawAt expects absolute start/end for interpolation, and the
         * range-local time for shader starts and per-frame noise. */
        l->start+=(double)lease->time-ms;
        l->end+=(double)lease->time-ms;
        ceDrawAt(l,(unsigned)ms);
        if(!ceRangeCurrent(lease,scene)) { visible=-2;break; }
        ++visible;
    }
    for(i=0;i<q.count;i+=CE_RANGE_PAGE)free(pages[i/CE_RANGE_PAGE]);
    ceRangeSeeking=0;
    return visible;
}
