/* Private E0648 projection, after M25/M26. No installation or writes to owners.
   Call only at the held first cursor, after f->done. Output storage is private. */
typedef struct {
 uint32_t since[4];
 int32_t friendly[4],wait;
 unsigned char cache;
} M30Suppression;
typedef struct {
 M30Suppression post;
 unsigned expired,changed;
} M30Update;
static M30Update M30Expire(const M30Suppression*pre,uint32_t now){
 M30Update u={0}; unsigned i;
 u.post=*pre;
 for(i=0;i<4;i++){
  uint32_t bits=now-pre->since[i];
  int32_t age;
  memcpy(&age,&bits,sizeof(age));
  if((pre->friendly[i]&&age>=300)||age>=pre->wait){
   u.expired|=1u<<i;
   if(pre->since[i]||u.post.cache)u.changed|=1u<<i;
   u.post.since[i]=0;u.post.cache=0;
  }
 }
 return u;
}
typedef struct {
 M30Suppression pre;
 float xyz[3],yaw,small,radius;
 uint64_t graph;
 uint32_t nearest;
 unsigned char fallback;
} M30Live;
typedef struct {
 const C1MCPrepared*row;
 cod1ActorLease_t self;
 int now;
 uint64_t frame;
 M30Live live;
 M30Update update;
} M30Request;
typedef struct {
 const M30Request*call;
 cod1ActorLease_t owner;
 uint64_t frame;
 int now;
 int dispatchComplete,rankComplete,enemyKnown;
 GscEntityRef enemy;
 M25Book history; /* current, after actual dispatch */
 M26Input input;
} M30Reply;
typedef int (*M30Provider)(const M30Request*,M30Reply*);
static int M30Empty(const GscEntityRef*r){return !r->epoch&&!r->slot&&!r->generation;}
static int M30ReadLive(const C1MCPrepared*,int,uint64_t,M30Live*);
static int M30Reject(const M30Request*q,M30Reply*out){(void)q;(void)out;return 0;}
/* No registered provider. A preview, including an empty best, cannot grant this. */
static int M30Choose(const C1MCPrepared*row,int now,uint64_t frame,int*source,int*category,
 int*nativeClass,int*value120,float position[3],M30Provider provider){
 M30Request q={0};M30Reply r={0};M30Live check={0};
 M26Answer choice;
 C1MCPrepared captured;
 const M26Input*in=&r.input;
 const M25View*member;
 unsigned i,si;
 int rc;
 if(!row||!source||!category||!nativeClass||!value120||!position||!provider||
    *source||*category||*nativeClass!=-1||*value120!=-1||now<0)return -1;
 if(frame!=1)return frame?0:-1;
 {
  unsigned i,j;
  int*dst[4]={source,category,nativeClass,value120};
  if(C1PSOverlap(row,sizeof(*row),position,12))return -1;
  for(i=0;i<4;i++){
   if(C1PSOverlap(row,sizeof(*row),dst[i],4)||C1PSOverlap(dst[i],4,position,12))return -1;
   for(j=0;j<i;j++)if(C1PSOverlap(dst[i],4,dst[j],4))return -1;
  }
 }
 if((si=row->lease.sentientIndex)>=36||row->lease.actorIndex>=32||
    row->lease.kind!=1||!row->lease.serial||!row->lease.entity.epoch)return -1;
 memcpy(&captured,row,sizeof(captured));
 q.row=row;q.self=row->lease;q.now=now;q.frame=frame;
 if(M30ReadLive(row,now,frame,&q.live)!=1)return -1;
 q.update=M30Expire(&q.live.pre,(uint32_t)now);
 /* No private caller has permission to publish a cache/plane mutation. */
 if(q.update.changed)return -1;
 rc=provider(&q,&r);
 if(memcmp(&captured,row,sizeof(captured))||!M25Same(&row->lease,&q.self)||M30ReadLive(row,now,frame,&check)!=1||
    memcmp(&q.live,&check,sizeof(check))||rc!=1||r.call!=&q||r.frame!=frame||r.now!=now||
    !M25Same(&q.self,&r.owner)||r.dispatchComplete!=1||r.rankComplete!=1||
    r.enemyKnown!=1||!M30Empty(&r.enemy))return -1;
 /* Equal physical/raw vectors and both radii validated in M30ReadLive.
    Both 51EB0 branches therefore succeed. Retained 78F checked separately. */
 member=in->p.member+si;
 if(!M25Same(&q.self,&in->self)||in->site!=M26_EARLY||in->classified!=-1||
    in->p.now!=now||in->p.epoch!=q.self.entity.epoch||r.history.now!=now||
    in->claim||in->cower||in->alternate||in->velocityCurrent!=1||
    in->velocity[0]!=0||in->velocity[1]!=0||memcmp(member->xy,q.live.xyz,8)||
    memcmp(in->z+si,q.live.xyz+2,4)||member->hit!=M25_NONE||
    !M26Read(&r.history,in,&choice)||choice.wrote||choice.action!=C1AG14_STOP)return -1;
 /* Other legal branches are outside X29's contract. */
 if(q.live.yaw==-1.0f||!isfinite(q.live.yaw))return -1;
 for(i=0;i<3;i++)position[i]=q.live.xyz[i];
 *source=1;*category=choice.category;*nativeClass=choice.cell0269;*value120=5;
 return 1;
}
static int x30_motion(const C1MCPrepared*row,int now,uint64_t frame,int*source,int*category,
 int*nativeClass,int*value120,float position[3]){
 return M30Choose(row,now,frame,source,category,nativeClass,value120,position,M30Reject);
}
