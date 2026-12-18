/* X71, private to cg_ents.c. No projection, pose acquisition or renderer call. */
enum { X71_N=104, X71_CAP=64 };
typedef struct { unsigned x[X71_N]; } X71Row;
static struct { unsigned count,bad; X71Row rows[X71_CAP]; } x71;

static int X71Overlap(const entityState_t *s){
    unsigned ids[60],i,found=0;
    static const float both[]={229,273};
    if(s->cod1TurretActorVersion!=29||A28Slot(s->number)<0)return 0;
    memcpy(ids,(const unsigned char*)s->cod1TurretActorPhases+22*4,20*4);
    memcpy(ids+20,s->cod1TurretActorCurrent,40*4);
    for(i=0;i<60;i++){
        if(ids[i]==A28Bits(both))found|=1;
        if(ids[i]==A28Bits(both+1))found|=2;
    }
    return found==3;
}

static int X71Copy(unsigned *x,unsigned *out,const cod1TurretActorRenderState_t *p,
                   const entityState_t *s){
    unsigned i,h;
    if((unsigned)p->ownerNum!=x[0]||p->generation!=x[1]||p->boneCount!=x[11]||
       p->epochHi!=s->cod1TurretEpochHi||p->epochLo!=s->cod1TurretEpochLo||
       p->sampleTick!=s->cod1TurretActorTick||!x[11]||
       x[11]>sizeof(p->p)/sizeof(p->p[0])||x[11]>sizeof(p->q)/sizeof(p->q[0]))return 0;
    h=A28Digest(2166136261u,p->q,x[11]*4);
    out[0]=A28Digest(h,p->p,x[11]*3);
    memcpy(out+1,p->origin,12);
    memcpy(out+4,p->baseAngles,12);
    for(i=0;i<3;i++){
        unsigned b=x[12+i];
        if(b>=x[11])return 0;
        memcpy(out+7+7*i,p->q[b],16);
        memcpy(out+11+7*i,p->p[b],12);
    }
    return 1;
}

static int X71Take(X71Row *row,const centity_t *cent,const cgfa4Resource_t *r,
                   const entityState_t *s,const cod1TurretActorRenderState_t *a,
                   const cod1TurretActorRenderState_t *b){
    unsigned *x=row->x;
    const entityState_t *n=&cent->nextState;
    int here=X71Overlap(s),there=b&&X71Overlap(n);
    if(!here&&!there)return 0;
    if((here&&there)||!r->resource||!r->resource->assembly){x71.bad=1;return 0;}
    memset(row,0,sizeof(*row));
    x[0]=s->number;x[1]=s->cod1TurretActorGeneration;x[2]=s->cod1TurretActorConfig;
    x[3]=cg.time;x[4]=cg.clientFrame;x[5]=A28Bits(&cg.frameInterpolation);
    x[6]=s->cod1TurretActorTick;x[7]=cg.snap->serverTime;
    x[8]=b?n->cod1TurretActorTick:0;x[9]=cg.nextSnap?cg.nextSnap->serverTime:0;
    x[10]=there?3:b?2:1;x[11]=a->boneCount;
    x[12]=C1AT14_Find(r->resource->assembly,"bip01 pelvis");
    x[13]=C1AT14_Find(r->resource->assembly,"bip01 l foot");
    x[14]=C1AT14_Find(r->resource->assembly,"bip01 r foot");
    x[15]=cg.nextSnap!=NULL;x[16]=cent->interpolate!=0;
    x[17]=b?x[5]:0;x[18]=a->hModel;x[19]=s->cod1TurretActorVersion;
    if(!X71Copy(x,x+20,a,s)||(b&&!X71Copy(x,x+48,b,n))){x71.bad=1;return 0;}
    return 1;
}

static void X71Flush(void){
    unsigned i,j,part,h=2166136261u;
    char buf[480];
    CG_Printf("[X71] B %u %u\n",a28.hi,a28.lo);
    for(i=0;i<x71.count;i++)for(part=0;part<2;part++){
        int n=0;
        buf[0]=0;
        for(j=0;j<52;j++){
            unsigned v=x71.rows[i].x[52*part+j];
            int k=snprintf(buf+n,sizeof(buf)-n," %x",v);
            if(k<=0||(size_t)k>=sizeof(buf)-n){x71.bad=1;break;}
            n+=k;h=A28Mix(h,v);
        }
        CG_Printf("[X71] R %u %u%s\n",i+1,part,buf);
    }
    CG_Printf("[X71] E %u %u %u %u %u\n",a28.hi,a28.lo,x71.count,x71.bad,h);
    memset(&x71,0,sizeof(x71));
}
