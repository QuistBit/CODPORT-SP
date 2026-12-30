#include "samples.inc"
static unsigned recorded,trace[17];
#include "trace.inc"
/* Occupied node +40 is a controlled comparison only. There is deliberately
 * no substitution of the friendly-chain node, nor a production claim. */
static int occupied(const Original*r){
    float delta[3];memcpy(delta,r->pos,sizeof(delta));
    double x=delta[0],y=delta[1],z=delta[2];
    return x*x+y*y<4&&z*z>6400?(int)C1APS14_NodeMask((uint16_t)r->flags):7;
}
static int path(const Original*r){
    unsigned char p[C1PF_BYTES]={0};
    C1PFSetShort(p,0x380,r->count);C1PFSetShort(p,0x386,r->cursor);
    for(int j=0;j<r->count;j++){
        C1PFSetFloat(p,28*j,(float)(j+1));C1PFSetFloat(p,28*j+4,1);C1PFSetFloat(p,28*j+8,3);
        C1PFSetWord(p,28*j+24,(uint32_t)r->ids[j]);
    }
    C1PFSetFloat(p,0x3c8,r->match?(float)r->count:-1);C1PFSetFloat(p,0x3cc,1);C1PFSetFloat(p,0x3d0,3);
    int index=StancePhysical(p);
    assert(index>=-1&&index<=32&&index!=0);
    return index==-1?7:(int)C1APS14_NodeMask((uint16_t)(4<<((index-1)%3)));
}
void matrix(void){
    unsigned n=sizeof(golden)/sizeof(golden[0]),writes=0,paths=0,claims=0;
    for(unsigned j=0;j<n;j++){
        const Original*r=golden+j;
        unsigned mask=r->mask,m=mask;
        int ok=0,out=-1;
        recorded=0;
        if(r->actor&&r->setter){
            ok=StanceWrite(&mask,r->codes,r->argc);
            assert(ok==TraceStores(&m,r->codes,r->argc)&&mask==m);
        }else if(r->actor&&!r->setter){
            int nodeMask=7;
            if(r->count){nodeMask=path(r);paths++;}
            else if(r->occupied){nodeMask=occupied(r);claims++;}
            ok=C1APS14_Allowed(mask,nodeMask,r->codes[0],&out);
            if(ok)assert(out==r->result);
        }
        assert(mask==r->after&&r->ok==ok&&recorded==r->stores&&!memcmp(trace,r->writes,recorded*4));writes+=recorded;
    }
    unsigned char p[C1PF_BYTES]={0};assert(StancePhysical(p)==-2);
    C1PFSetShort(p,0x380,33);assert(StancePhysical(p)==-2);
    C1PFSetShort(p,0x380,1);C1PFSetShort(p,0x386,-1);assert(StancePhysical(p)==-2);
    C1PFSetShort(p,0x386,1);assert(StancePhysical(p)==-2);
    C1PFSetShort(p,0x386,0);C1PFSetWord(p,0x3c8,0x7f800000u);assert(StancePhysical(p)==-2);
    printf("matrix rows=%u stores=%u paths=%u occupied=%u bounds=5 frame=%u old_payload=%u\n",n,writes,paths,claims,
      (unsigned)sizeof(R243StanceGameFrame),(unsigned)(sizeof(cod1ActorRecord_t)+sizeof(cod1SentientRecord_t)+sizeof(gentity_t)));
}
