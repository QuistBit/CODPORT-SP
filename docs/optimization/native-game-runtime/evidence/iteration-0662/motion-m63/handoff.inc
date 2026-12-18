/* Input for a future M57 contact reader. Intentionally carries neither
 * history, dispatch receipt nor an inferred link. Row i is Sentient i. */
typedef struct {
    M47Identity turn;
    uint64_t slice,completion;
    cod1ActorLease_t self,player;
    M63View member[36];
    float z[36],xy2[36];
    uint32_t active,physical,possibleReverse,velocity[3],delta[3];
    unsigned sources;
    int allDistant,noNear;
} M63Contact;

static int M63Pack(const M61Fresh*v,M63Contact*out){
    const M60Result*r=&v->physical.all;
    unsigned i;
    if(v->sessionRead!=1||v->physical.roster||!r->sources||r->sources!=r->actors||
       r->occupied!=r->sources+1||r->players!=1||!v->stamp||!v->completion||
       v->completion!=r->completion||!r->allDistant||!r->empty53330||
       v->observer.sentientIndex>=36||v->target.sentientIndex>=36||
       memcmp(&v->observer,&r->row[v->observer.sentientIndex].lease,sizeof(v->observer))||
       memcmp(&v->target,&r->row[v->target.sentientIndex].lease,sizeof(v->target)))return 0;
    memset(out,0,sizeof(*out));
    out->turn=v->id;out->slice=v->stamp;out->completion=v->completion;
    out->self=v->observer;out->player=v->target;
    out->active=r->mask;out->possibleReverse=r->possibleReverse;
    memcpy(out->velocity,r->velocity,12);memcpy(out->delta,r->request,12);
    for(i=0;i<36;i++){
        const M60Member*m=r->row+i;
        M63View*d=out->member+i;
        if(!m->lease.serial)continue;
        d->lease=m->lease;memcpy(d->xy,m->origin,8);out->z[i]=m->origin[2];out->xy2[i]=m->xy2;
        if(m->lease.kind==COD1_ACTOR_LEASE_ACTOR){
            if(m->lease.actorIndex>=32||(m->hit!=2046&&m->hit!=2047))return 0;
            d->hit=m->hit;d->hitCurrent=1;
            out->physical|=UINT32_C(1)<<m->lease.actorIndex;
        }else if(m->lease.kind!=COD1_ACTOR_LEASE_PLAYER||i!=v->target.sentientIndex)return 0;
        if(i!=v->observer.sentientIndex){
            if(!isfinite(m->xy2)||m->xy2<1406.25f)return 0;
            ++out->sources;
        }
    }
    out->allDistant=r->allDistant;out->noNear=r->empty53330;
    return out->sources==r->sources&&out->active==out->physical;
}
