static unsigned matches,refusals;
static int query_path(void*u,const R243ActorFloatRequest*q,R243ActorFloatReply*out,char*e,size_t cap,int(*cur)(void*),void*p){
    const R243ActorFloatHost*h=R243GameActorFloatHost();
    const Group*g=groups+fault;
    assert(fault>=9&&called<(unsigned)g->calls&&cur(p)&&q->entity.slot==144);
    const RouteRow*r=routes+g->start+called;
    cod1ActorRecord_t*a=cod1Actors;
    unsigned char*path=(unsigned char*)a->defaults.pathWords;
    unsigned m=g->mutation;
    int now=level.time;
    R243ActorFloatRequest clone=*q;
    R243ActorFloatReply before=*out;
    assert(q->method==r->method&&q->now==0&&a->nativeDataInitialized&&a->dataInitialized);
    assert(!G_Cod1NodeGraphPathRead(q,stamp));
    memset(path,0,C1PF_BYTES);
    a->pathGraphReceipt=r->count>0?stamp:0;
    for(int i=0;i<32;i++)C1PFSetWord(path,i*28+20,r->edges[i]);
    C1PFSetShort(path,0x380,r->count);
    C1PFSetShort(path,0x382,r->total);
    C1PFSetShort(path,0x386,r->low);
    C1PFSetShort(path,0x388,r->high);
    C1PFSetWord(path,0x3ac,r->base);C1PFSetWord(path,0x3b4,r->remain);C1PFSetWord(path,0x3c4,r->tail);
    memcpy(path+0x398,r->aim,8);
    memcpy(a->defaults.lifeWords+(0x278-0x26c)/4,r->velocity,12);
    memcpy(g_entities[144].r.currentAngles+YAW,&r->yaw,4);
    memcpy(a->nativeData.entity.angles+YAW,&r->yaw,4);
    if(m==6)++a->pathGraphReceipt;
    if(m==7)a->pathPlanning=1;
    if(m==8)C1PFSetShort(path,0x386,r->count);
    if(m==9)a->motion.active=1;
    if(m==10)g_entities[144].r.currentAngles[YAW]+=1.f;
    if(m==12)a->motion.busy=1;
    if(m==13)C1PFSetShort(path,0x388,r->count);
    lastCurrent=cur;lastNonce=p;called++;
    assert(!h->query(h->user,&clone,out,e,cap,cur,p)&&!memcmp(&before,out,sizeof(before)));
    window=1;
    int ok=h->query(h->user,q,out,e,cap,cur,p);
    window=0;
    if(ok!=g->ok||(ok&&(out->kind!=COD1_FLOAT_VALUE||out->bits!=r->expect))){
        fprintf(stderr,"query %s index=%u method=%u ok=%d bits=%08x expected=%08x error=%s\n",
          g->name,g->start+called-1,q->method,ok,out->bits,r->expect,e);abort();
    }
    if(!ok){assert(!memcmp(&before,out,sizeof(before)));refusals++;}
    else{
        R243ActorFloatReply saved=*out;
        assert(!h->query(h->user,q,out,e,cap,cur,p)&&!memcmp(&saved,out,sizeof(saved)));
        ++matches;
    }
    assert(!r243ActorFloatGameActive&&!G_Cod1NodeGraphPathRead(q,stamp)&&!allocations);
    level.time=now;
    if(m==11)cod1EntityGeneration[144]=3;
    a->pathPlanning=0;a->motion.active=a->motion.busy=0;
    return ok;
}
int select_distance(GscSession*s,char*e,size_t cap){
    R243ActorFloatHost h=*R243GameActorFloatHost();h.query=query_path;
    if(!select_stance(s,e,cap))return 0;
    if(!gsc_session_select_r202_ai_arrays(s,G_Cod1AiArrayHost(),e,cap))return 0;
    return gsc_session_select_r243_actor_float_methods(s,&h,7u,e,cap);
}
