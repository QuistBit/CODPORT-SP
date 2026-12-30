/* Map-private, synchronous only. No output inside movement. */
typedef struct {
    unsigned kind,cmd,move,step,spawn,mask,actors,eligible,bits[6],status,frac,gen,ai,contents,aux;
    int tick,frame,user,ps,slot,n,arg;
    uint64_t serial;
} M67Row;
static struct {
    M67Row rows[128];
    unsigned count,sent,issue,cmd,move,step,spawn,phase,sub,cut,closed;
    int firstFrame;
    const pmove_t *current;
    uint64_t player;
} m67;
static M67Row *M67New(unsigned kind,int slot,int arg){
    M67Row*r;
    unsigned si;
    const cod1ActorLease_t*l;
    if(m67.closed||!m60Birth.epoch)return NULL;
    if(m67.count>=128){m67.issue|=1;return NULL;}
    r=&m67.rows[m67.count++];
    r->kind=kind;r->slot=slot;r->arg=arg;r->tick=level.time;r->frame=level.framenum;
    r->spawn=m67.spawn;r->cmd=m67.cmd;r->move=m67.move;r->step=m67.step;
    if(m60Birth.failed||m60Birth.epoch!=cod1EntityEpoch)m67.issue|=2;
    si=cod1SentientByEntity[0];
    if(!si||si>36)m67.issue|=4;
    else{
        l=m60Birth.bySentient+si-1;
        if(!l->serial||l->entity.slot||!ActorLeaseValid(l)||l->kind!=COD1_ACTOR_LEASE_PLAYER||
           (m67.player&&l->serial!=m67.player))m67.issue|=4;
        else m67.player=l->serial;
    }
    if(slot>=0&&slot<ENTITYNUM_WORLD){
        unsigned ai=cod1ActorByEntity[slot];
        r->gen=cod1EntityGeneration[slot];r->contents=g_entities[slot].r.contents;
        r->ai=ai;
        si=cod1SentientByEntity[slot];
        if(ai||si){
            if(!si||si>36)m67.issue|=8;
            else{
                l=m60Birth.bySentient+si-1;
                if(!l->serial||l->entity.slot!=(unsigned)slot||!ActorLeaseValid(l)||
                   l->entity.generation!=r->gen)m67.issue|=8;
                else r->serial=l->serial;
            }
        }
    }
    return r;
}
static void M67Pose(M67Row*r,const pmove_t*p){
    unsigned i;
    if(!r)return;
    r->n=p->numtouch;r->user=p->cmd.serverTime;r->ps=p->ps->commandTime;r->mask=p->tracemask;
    memcpy(r->bits,p->ps->origin,12);memcpy(r->bits+3,p->ps->velocity,12);
    if(p->numtouch<0||p->numtouch>MAXTOUCH)m67.issue|=16;
    for(i=0;i<36;i++){
        const cod1ActorLease_t*l=m60Birth.bySentient+i;
        const gentity_t*b;
        unsigned bit;
        if(!l->serial||l->kind==COD1_ACTOR_LEASE_PLAYER)continue;
        if(l->entity.slot>=MAX_GENTITIES||l->actorIndex>=32||!ActorLeaseValid(l)){m67.issue|=8;continue;}
        b=g_entities+l->entity.slot;bit=UINT32_C(1)<<l->actorIndex;
        r->actors|=bit;
        if(b->r.linked&&(p->tracemask&b->r.contents))r->eligible|=bit;
    }
}
void M67Client(const gentity_t*e,int kind,const pmove_t*p,int slot,int arg){
    M67Row*r;
    if(e!=g_entities||!m60Birth.epoch||m67.closed)return;
    if(kind==1){if(m67.spawn)m67.issue|=32;m67.spawn=1;}
    if(kind==2&&!m67.spawn)m67.issue|=32;
    if(kind==3||kind==4){if(m67.phase)m67.issue|=32;++m67.cmd;m67.step=0;}
    if(kind==5){
        if(!p||m67.phase||!m67.cmd)m67.issue|=32;
        m67.current=p;m67.phase=1;++m67.move;m67.step=0;
    }
    if(kind>=5&&(!p||!e->client||p!=m67.current||p->ps!=&e->client->ps)){m67.issue|=64;return;}
    r=M67New(kind,slot,arg);
    if(r&&e->client){r->user=e->client->pers.cmd.serverTime;r->ps=e->client->ps.commandTime;}
    if(p)M67Pose(r,p);
    if(kind==2)m67.spawn=0;
    if(kind==6){if(m67.phase!=1||m67.sub||!m67.step)m67.issue|=128;m67.phase=2;}
    if(kind==7){if(m67.phase!=2)m67.issue|=128;m67.phase=3;}
    if(kind>=8&&kind<=11&&m67.phase!=3)m67.issue|=128;
    if(kind==11){m67.phase=0;m67.current=NULL;}
}
void M67PM(const pmove_t*p,int kind,int slot,int arg,const trace_t*t){
    M67Row*r;
    if(!m60Birth.epoch||m67.closed||!p||!p->ps||p->ps->clientNum)return;
    if(p!=m67.current||m67.phase!=1){m67.issue|=256;return;}
    if(kind==12){if(m67.sub)m67.issue|=512;m67.sub=1;++m67.step;}
    if(!m67.sub)m67.issue|=512;
    r=M67New(kind,slot,arg);
    M67Pose(r,p);
    if(t&&r){
        memcpy(&r->frac,&t->fraction,4);
        r->status=1u|(t->allsolid?2u:0u)|(t->startsolid?4u:0u);
        r->aux=t->contents;
    }
    if(kind==14)m67.sub=0;
}
void M67Core(const void*ctx,int entity,int old,int count,unsigned mask,const float*f,int start,int all){
    M67Row*r;
    if(!ctx||ctx!=m67.current||m67.closed)return;
    if(m67.phase!=1||!m67.sub){m67.issue|=512;return;}
    r=M67New(21,entity==2046?ENTITYNUM_WORLD:(entity==2047?ENTITYNUM_NONE:entity),old);
    if(!r)return;
    r->n=count;r->mask=mask;r->status=1u|(all?2u:0u)|(start?4u:0u);
    memcpy(&r->frac,f,4);
}
void M67End(int final){
    if(!m60Birth.epoch||m67.closed)return;
    if(!final){
        if(m67.cut)return;
        m67.cut=1;m67.firstFrame=level.framenum;
    }else{
        if(!m67.cut||level.framenum<=m67.firstFrame)return;
        if((unsigned)level.framenum!=(unsigned)m67.firstFrame+1u)m67.issue|=1024;
        m67.closed=1;
    }
    if(m67.phase||m67.spawn||m67.sub||!m67.player||m60Birth.failed)m67.issue|=2048;
    while(m67.sent<m67.count){
        const M67Row*r=&m67.rows[m67.sent++];
        G_Printf("[M67] i=%u k=%u t=%d f=%d s=%u c=%u m=%u j=%u time=%d,%d n=%d a=%d e=%d,%u,%u,%llu,%x mask=%x,%x,%x tr=%x,%08x,%x pv=%08x,%08x,%08x,%08x,%08x,%08x\n",
            m67.sent,r->kind,r->tick,r->frame,r->spawn,r->cmd,r->move,r->step,r->user,r->ps,r->n,r->arg,
            r->slot,r->gen,r->ai,(unsigned long long)r->serial,r->contents,r->mask,r->actors,r->eligible,
            r->status,r->frac,r->aux,r->bits[0],r->bits[1],r->bits[2],r->bits[3],r->bits[4],r->bits[5]);
    }
    G_Printf("[M67] end=%d f=%d h=%d epoch=%llu player=%llu rows=%u issue=%x grant=0\n",
        final,level.framenum,level.time,(unsigned long long)m60Birth.epoch,(unsigned long long)m67.player,m67.sent,m67.issue);
}
