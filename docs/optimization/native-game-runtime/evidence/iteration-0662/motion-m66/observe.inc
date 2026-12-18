/* Only evidence for the GAME player path. No replacement trace. */
static struct {
    unsigned reads,real,moves,ends,issue,ever,eligible,firstMask,firstLinked,firstIntersect,full;
    int firstLevel,firstSync,firstUser,firstPs,moveAt,moveCmd,movePs,mode,mask,fixed,msec,after,touches;
} m66;
void M66Input(const gentity_t*e,int site,int now,int sync,int user,int ps,const pmove_t*p){
    unsigned i,seen=0,linked=0,intersect=0;
    if(e!=g_entities||!m60Birth.epoch||m65.stop)return;
    if(site==1){
        if(!m66.reads++){
            m66.firstLevel=now;m66.firstSync=sync;m66.firstUser=user;m66.firstPs=ps;
        }
        return;
    }
    if(site==2){++m66.real;return;}
    if(!p||!p->ps||!e->client||p->ps!=&e->client->ps||m65.pending||m60Birth.failed||
       m60Birth.epoch!=cod1EntityEpoch||m65.err){m66.issue|=1;return;}
    if(site==4){
        if(m66.ends>=m66.moves||p->numtouch<0||p->numtouch>MAXTOUCH){m66.issue|=2;return;}
        if(!m66.ends++){m66.after=p->ps->commandTime;m66.touches=p->numtouch;}
        if(p->numtouch==MAXTOUCH)++m66.full;
        return;
    }
    if(site!=3||m66.ends!=m66.moves){m66.issue|=4;return;}
    for(i=0;i<36;i++){
        const cod1ActorLease_t*l=&m65.born[i].lease;
        const gentity_t*b;
        unsigned bit;
        if(l->serial!=m60Birth.bySentient[i].serial){m66.issue|=8;return;}
        if(!l->serial)continue;
        if(l->entity.slot>=MAX_GENTITIES||!ActorLeaseValid(l)){m66.issue|=8;return;}
        if(l->kind==COD1_ACTOR_LEASE_PLAYER)continue;
        if(l->actorIndex>=32||l->kind!=COD1_ACTOR_LEASE_ACTOR){m66.issue|=16;return;}
        bit=UINT32_C(1)<<l->actorIndex;
        b=g_entities+l->entity.slot;
        seen|=bit;
        if(!b->r.linked)continue;
        linked|=bit;
        if(p->tracemask&b->r.contents)intersect|=bit;
    }
    if(!m66.moves++){
        m66.moveAt=now;m66.moveCmd=p->cmd.serverTime;m66.movePs=p->ps->commandTime;
        m66.mode=p->ps->pm_type;m66.mask=p->tracemask;m66.fixed=p->pmove_fixed;m66.msec=p->pmove_msec;
        m66.firstMask=seen;m66.firstLinked=linked;m66.firstIntersect=intersect;
    }
    m66.ever|=seen;m66.eligible|=intersect;
}
static void M66Report(unsigned slot,int frame,int now){
    unsigned i=slot<MAX_GENTITIES?cod1ActorByEntity[slot]:0;
    if(m66.moves!=m65.pm||m66.ends!=m65.returned||m66.moves!=m66.ends||m65.err||!i||i>32)m66.issue|=32;
    G_Printf("[M66] f=%d h=%d slot=%u ai1=%u issue=%u reads=%u real=%u moves=%u ends=%u user=%d,%d,%d,%d pm=%d,%d,%d,%d,%x,%d,%d returned=%d,%d full=%u actors=%08x linked=%08x intersect=%08x ever=%08x eligible=%08x grant=0\n",
        frame,now,slot,i,m66.issue,m66.reads,m66.real,m66.moves,m66.ends,
        m66.firstLevel,m66.firstSync,m66.firstUser,m66.firstPs,m66.moveAt,m66.moveCmd,m66.movePs,
        m66.mode,(unsigned)m66.mask,m66.fixed,m66.msec,m66.after,m66.touches,m66.full,
        m66.firstMask,m66.firstLinked,m66.firstIntersect,m66.ever,m66.eligible);
}
