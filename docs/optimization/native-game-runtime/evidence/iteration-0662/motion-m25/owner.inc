/* Private single-threaded projection. Include after actor_registry, no ABI.
 * Event sites are attestations by the engine owner, never script inputs.
 * Every success covers only that edge. Any missing proof poisons the epoch. */
#include <limits.h>
#include <math.h>
enum { M25_POOL=1,M25_CLIENT=2,M25_QUEUE=4,M25_CONTACT=8,M25_STATE=16,M25_CALLBACK=32,
       M25_ALL=63,M25_NONE=2047,M25_WORLD=2046 };
typedef struct {
 cod1ActorLease_t lease;          /* zero serial iff inactive */
 uint32_t hit;                    /* observed +35c, after this operation */
 int hitCurrent;                  /* ActorContactCurrent or known sentinel */
 float xy[2];                     /* current Entity+E0/E4 */
} M25View;
typedef struct {
 M25View member[36];              /* indexed by Sentient index */
 uint64_t epoch,sequence;
 int32_t now;
 unsigned coverage;
} M25Proof;
typedef struct {
 cod1ActorLease_t id;
 uint64_t link;                   /* 0 null, otherwise unique allocation serial */
 uint32_t hit;
 int32_t deadline;
} M25Cell;
typedef struct {
 M25Cell c[36];
 uint64_t epoch,sequence,maxSerial;
 int32_t now;
 int valid;
 uint64_t gate,request;
} M25Book;
typedef struct {
 unsigned site;                   /* exact branch, M25_* or relative address */
 cod1ActorLease_t actor,other;      /* always full identity */
 uint32_t hit;
 int category,pathCount,chain;     /* +25c, signed +6f4, validated +778 present */
 float direction[2];               /* +70c/+710 */
 int directionKnown;
} M25Edge;
enum { M25_BIRTH=1,M25_FENCE,M25_CLOSE,M25_DISPATCH,M25_GATE,M25_ACTOR_RELEASE,M25_ACK260 };
typedef struct {
 int request260;                  /* 1 obliges owner to stage +260=1 */
 int deferred;                    /* only meaningful for M25_GATE */
 int sentientHit;
 M25Cell current;
} M25Result;
static int M25Same(const cod1ActorLease_t*a,const cod1ActorLease_t*b){
 return a->serial&&a->serial==b->serial&&a->entity.epoch==b->entity.epoch&&
        a->entity.generation==b->entity.generation&&a->entity.slot==b->entity.slot&&
        a->actorIndex==b->actorIndex&&a->sentientIndex==b->sentientIndex&&a->kind==b->kind;
}
static M25Cell*M25Find(M25Book*b,uint64_t serial){
 unsigned i;
 if(serial)for(i=0;i<36;i++)if(b->c[i].id.serial==serial)return b->c+i;
 return NULL;
}
static int M25Check(M25Book*b,const M25Proof*p){
 unsigned i,j;
 for(i=0;i<36;i++){
  const M25Cell*a=b->c+i;
  const M25View*v=p->member+i;
  if(!a->id.serial){if(v->lease.serial)return 0;continue;}
  if(!M25Same(&a->id,&v->lease))return 0;
  if(a->id.kind==2)continue;
  if(a->link&&!M25Find(b,a->link))return 0;
  if(!v->hitCurrent||a->hit!=v->hit||a->hit>M25_NONE)return 0;
  if(a->hit<M25_WORLD){
   for(j=0;j<36;j++)if(b->c[j].id.serial&&b->c[j].id.entity.slot==a->hit)break;
   if(j==36||j==i)return 0; /* non-Sentient needs its own independent proof */
  }
 }
 return 1;
}
/* Finite coordinates only. Conservative refusal if a double computation
 * can straddle a float rounding boundary around a native threshold. */
static int M25Distance(float x,float y,float*sq){
 double xx=(double)x*x,yy=(double)y*y,d=xx+yy;
 float f;
 if(!isfinite(d)||d>3.4028234663852886e38)return 0;
 f=(float)d;
 if(d!=(double)f && fabs(d-(double)f)>=0.00006103515625-1e-10 && d>=1024.0 && d<=1407.0)return 0;
 if(d!=(double)f && fabs(d-(double)f)>=0.000030517578125-1e-10 && d>=899.0 && d<1024.0)return 0;
 *sq=f;return 1;
}
static int M25Dispatch(M25Book*b,const M25Proof*p,M25Cell*a,const M25Edge*e,M25Result*out){
 const float*x,*y;
 float dx,dy,d;
 M25Cell*t;
 if(!a->link)return 1;
 t=M25Find(b,a->link);
 if(!t||!M25Same(&t->id,&e->other))return 0;
 x=p->member[a->id.sentientIndex].xy;y=p->member[t->id.sentientIndex].xy;
 dx=x[0]-y[0];dy=x[1]-y[1];
 if(!M25Distance(dx,dy,&d))return 0;
 if(d>=1406.25f){
  if(t->id.kind==1&&t->link==a->id.serial)t->link=0;
  a->link=0;
 }else if(d>=900.0f){
  if(e->chain!=0&&e->chain!=1)return 0;
  if(!e->chain&&(e->category==1||e->category==7)&&e->pathCount>0){
   if(e->pathCount>32767||!e->directionKnown||
      !isfinite(e->direction[0])||!isfinite(e->direction[1]))return 0;
   if((double)e->direction[0]*dx>-(double)e->direction[1]*dy){
    out->request260=1;a->link=0;
   }
  }
 }
 return 1;
}
static int M25Apply(M25Book*b,const M25Proof*p,const M25Edge*e,M25Result*out){
 M25Cell*a,*t;unsigned i;
 const cod1ActorLease_t*k=&e->actor;
 if(k->entity.epoch!=p->epoch||!k->serial||!k->entity.generation||
    k->sentientIndex>=36||k->entity.slot>=M25_WORLD)return 0;
 a=b->c+k->sentientIndex;
 if(b->request&&(e->site!=M25_ACK260||b->request!=k->serial))return 0;
 if(b->gate&&(k->serial!=b->gate||p->now!=b->now||
    (e->site!=M25_CLOSE&&e->site!=0x53a3e&&e->site!=0x53f68&&
     e->site!=0x54673&&e->site!=0x546c6&&e->site!=0x5473e)))return 0;
 if(e->site!=M25_BIRTH){
  for(i=0;i<36;i++)if(b->c[i].id.serial&&b->c[i].id.kind==2)break;
  if(i==36)return 0;
 }
 if(e->site==M25_BIRTH){
  if(a->id.serial||k->serial<=b->maxSerial)return 0;
  if(k->kind==1){if(k->actorIndex>=32||!k->entity.slot)return 0;}
  else if(k->kind!=2||k->actorIndex!=UINT32_MAX||k->entity.slot)return 0;
  for(i=0;i<36;i++){
   const cod1ActorLease_t*j=&b->c[i].id;
   if(j->serial&&(j->actorIndex==k->actorIndex||j->entity.slot==k->entity.slot))return 0;
  }
  b->maxSerial=k->serial;a->id=*k;a->hit=M25_NONE;return 1;
 }
 if(!M25Same(k,&a->id)||k->kind!=1)return 0;
 t=M25Find(b,e->other.serial);
 if(e->other.serial&&(!t||t==a||!M25Same(&e->other,&t->id)))return 0;
 switch(e->site){
 case M25_ACTOR_RELEASE:
  for(i=0;i<36;i++)if(b->c[i].id.serial){
   if(b->c[i].link==k->serial)b->c[i].link=0;
   if(b->c[i].hit==k->entity.slot)b->c[i].hit=M25_NONE;
  }
  memset(a,0,sizeof(*a));return 1;
 case M25_ACK260:
  if(b->request!=k->serial||e->category!=1)return 0;
  b->request=0;break;
 case M25_CLOSE:
  if(b->gate!=k->serial)return 0;
  b->gate=0;break;
 case M25_FENCE:break;
 case M25_DISPATCH:
  if(!M25Dispatch(b,p,a,e,out))return 0;
  if(out->request260)b->request=k->serial;
  break;
 case 0x510e9:
  if(e->hit<M25_WORLD&&(!t||t->id.entity.slot!=e->hit))return 0;
  if(e->hit>=M25_WORLD&&t)return 0;
  a->hit=e->hit;
  if(t&&t->id.kind==1&&!t->link)t->link=k->serial;
  break;
 case 0x50473:
  if(!t||e->hit!=t->id.entity.slot)return 0;
  a->hit=e->hit;break;
 case 0x50489:a->hit=M25_NONE;break;
 case 0x1477f:
  if(!t||t->id.kind!=2||a->link)return 0;
  a->link=t->id.serial;break;
 case 0x504a0:case 0x5344e:case 0x53a3e:
  if(!t||t->id.kind!=1||a->link)return 0;
  if(e->site==0x53a3e&&(b->gate!=k->serial||t->hit>=M25_WORLD))return 0;
  a->link=t->id.serial;break;
 case 0x5a03a:case 0x5a040:case 0x5e198:case 0x5e1a2:
  a->link=0;break; /* one destination per actual store */
 case 0x5b019:case 0x5e31a:case 0x5e464:a->deadline=0;break;
 case M25_GATE: /* after verified 53460, before the remainder of 53500 */
  if(p->now<a->deadline)out->deferred=1;
  else if(a->link){
   if(p->now>INT32_MAX-50)return 0;
   a->deadline=p->now+50;out->deferred=1;
  }else b->gate=k->serial;
  break;
 case 0x53f68:case 0x54673:case 0x546c6:case 0x5473e:
  if(b->gate!=k->serial||p->now<a->deadline||p->now>INT32_MAX-500)return 0;
  a->deadline=p->now+500;b->gate=0;break;
 default:return 0;
 }
 out->current=*a;out->sentientHit=a->hit<M25_WORLD;
 return 1;
}
static int M25Step(M25Book*b,const M25Proof*p,const M25Edge*e,M25Result*out){
 M25Book next;M25Result r={0};
 if(!b)return 0;
 if(!b->valid||!p||!e||!out||!b->epoch||p->epoch!=b->epoch||p->coverage!=M25_ALL||
    b->sequence==UINT64_MAX||p->sequence!=b->sequence+1||p->now<b->now||
    p->now<0){b->valid=0;return 0;}
 next=*b;
 if(!M25Apply(&next,p,e,&r)||!M25Check(&next,p)){b->valid=0;return 0;}
 next.now=p->now;next.sequence=p->sequence;*out=r;*b=next;return 1;
}
static int M25ChainLive(int32_t now,int32_t deadline,int32_t entity1a4){
 if(now>=entity1a4){
  if(deadline>INT32_MAX-50)return -1;
  deadline+=50;
 }
 return now<deadline;
}
