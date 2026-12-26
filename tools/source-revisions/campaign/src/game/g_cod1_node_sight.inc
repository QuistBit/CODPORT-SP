/* 726C0 visits every link in descending local index. On the first
 * blocker, C1DP_Block swaps an active link with the last active one.
 * That index is >= the current index, so the unread suffix is stable.
 * The queue stores only read-only collision results for this one owner.
 * The scalar walker still updates links, blockers and the pool in order. */
typedef struct {unsigned node,used;} C1GraphEdgeCursor;
typedef struct {
 C1GraphInitial*base;
 const C1DPState*state;
 C1GraphEdgeCursor cursor;
 unsigned owner,started,consumed,calls;
 unsigned from[COD1_NAV_SIGHT_MAX],to[COD1_NAV_SIGHT_MAX];
 cod1NavigationSight_t batch;
} C1GraphSightSweep;
static int Cod1GraphNextEdge(const C1DPState*s,C1GraphEdgeCursor*p,unsigned*from,unsigned*to){
 while(p->node<s->node_count){
  const C1DPNode*n=s->nodes+p->node;
  if(p->used<n->count){
   const unsigned offset=n->count-1-p->used++;
   if(n->first>=s->link_count||offset>=s->link_count-n->first)return -1;
   *from=p->node;*to=s->links[n->first+offset].target;
   return *to<s->node_count?1:-1;
  }
  ++p->node;p->used=0;
 }
 return 0;
}
static int Cod1GraphSightFill(C1GraphSightSweep*w,const GscEntityRef*ref,unsigned from,unsigned to,
 const float*mins,const float*maxs,unsigned mask){
 C1GraphInitial*c=w->base;
 C1GraphAcquire*a=c->acquire;
 C1GraphEdgeCursor next=w->cursor;
 cod1NavigationRequest_t q={0},before;
 cod1NavigationResource_t resource={0};
 cod1NavigationSight_t*batch=&w->batch,reply;
 const C1DPState*s=w->state;
 const gentity_t*e=g_entities+ref->slot;
 uint32_t flags,after;
 unsigned i;
 int status;
 /* The late world capture certifies an unprojected, linked brush with
  * no Actor lease. Keep the first real scalar query on every mover. */
 if(!cod1GraphLatePin.active||c->lastEntity!=ref->slot||!c->traces||
    !G_Cod1LateDisconnectHeld(a->world)||!e->r.bmodel||!e->r.linked||
    e->r.contents!=CONTENTS_SOLID||e->s.eType!=ET_MOVER||
    !G_Cod1PathEntityRead(ref,&flags)||flags!=0x3000u)return 0;
 memset(batch,0,sizeof(*batch));batch->slot=ref->slot;
 for(;;){
  i=batch->count++;
  w->from[i]=from;w->to[i]=to;
  memcpy(batch->edge[i].start,s->nodes[from].origin,12);
  memcpy(batch->edge[i].end,s->nodes[to].origin,12);
  if(batch->count==COD1_NAV_SIGHT_MAX)break;
  do{
   status=Cod1GraphNextEdge(s,&next,&from,&to);
   if(status<0)return 0;
  }while(status&&Cod1GraphDistantEdge(c,ref,s->nodes[from].origin,s->nodes[to].origin,mins,maxs,mask));
  if(!status)break;
 }
 q.version=COD1_NAV_RESOURCE_VERSION;q.bytes=sizeof(q);
 q.incarnation=a->resource.incarnation;q.length=a->resource.length;
 q.operation=COD1_NAV_SIGHT;before=q;reply=*batch;
 /* The preceding full fence remains current during private graph edits.
  * Require a new one immediately after every synchronous request. */
 ++w->calls;
 status=trap_Cod1NavigationResource(&q,&resource,&reply,sizeof(reply));
 if(!Cod1GraphAcquireCurrent(a)||status!=1||memcmp(&q,&before,sizeof(q))||
    memcmp(&resource,&a->resource,sizeof(resource))||reply.completed!=batch->count||
    reply.count!=batch->count||reply.slot!=batch->slot||
    memcmp(reply.edge,batch->edge,sizeof(reply.edge))||
    !G_Cod1PathEntityRead(ref,&after)||after!=flags)return 0;
 for(i=0;i<reply.count;i++)if(reply.result[i]!=0&&reply.result[i]!=-1)return 0;
 *batch=reply;w->consumed=0;
 return 1;
}
static int Cod1GraphSightTrace(void*ctx,unsigned from,unsigned to,const float*start,const float*end,
 const float*mins,const float*maxs,unsigned entity,unsigned mask){
 C1GraphSightSweep*w=ctx;
 C1GraphInitial*c=w->base;
 const GscEntityRef*ref;
 unsigned u,v,i;
 int first=!w->started||w->owner!=entity,hit;
 if(!cod1GraphLatePin.active||entity>=c->owners->count||!c->owners->rows[entity].active||
    c->owners->rows[entity].flags!=0x3000u||mask!=0x02820011u||
    mins[0]!=-15||mins[1]!=-15||mins[2]!=18||maxs[0]!=15||maxs[1]!=15||maxs[2]!=72)return -1;
 ref=&c->owners->rows[entity].ref;
 if(ref->slot!=entity||!G_Cod1EntitySameAllocation(ref))return -1;
 if(first){
  if(w->consumed!=w->batch.count)return -1;
  w->cursor.node=w->cursor.used=0;w->started=1;w->owner=entity;
 }
 if(Cod1GraphNextEdge(w->state,&w->cursor,&u,&v)!=1||from!=u||to!=v||
    start!=w->state->nodes[u].origin||end!=w->state->nodes[v].origin)return -1;
 if(first)return Cod1GraphInitialTrace(c,from,to,start,end,mins,maxs,entity,mask);
 if(Cod1GraphDistantEdge(c,ref,start,end,mins,maxs,mask)){
  ++c->pruned;return 0;
 }
 if(w->consumed==w->batch.count&&!Cod1GraphSightFill(w,ref,from,to,mins,maxs,mask))return -1;
 i=w->consumed;
 if(i>=w->batch.count||w->batch.slot!=entity||w->from[i]!=from||w->to[i]!=to||
    memcmp(w->batch.edge[i].start,start,12)||memcmp(w->batch.edge[i].end,end,12))return -1;
 ++w->consumed;hit=w->batch.result[i]!=0;
 ++c->traces;c->hits+=(unsigned)hit;
 return hit;
}
