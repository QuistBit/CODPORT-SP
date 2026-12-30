/* Data only. No graph acquisition, service call, trace or route mutation. */
typedef struct {
 unsigned valid,n,source,addressed,arrived,left,area,zero,flag,high,eligible;
 unsigned pruned,capped,kept,box,linked,atCenter,sameCenter,changedZ;
} M15Counts;

static int M15XY(const unsigned char*r,const float*goal){
 double dx=(double)C1NQFloat(r+0x38)-goal[0],dy=(double)C1NQFloat(r+0x3c)-goal[1];
 return (float)(dy*dy+dx*dx)<=36864.0f;
}

static void M15Scan(M15Counts*out,const float*goal,uint64_t revision){
 const C1DPGraphCandidate*g=cod1GraphStaged;
 const C1NPPrepared*p=cod1GraphPrepared;
 const C1PNGraph*v=&cod1RouteGraph.view;
 const C1NTree*t=v->tree;
 M15Counts b={0};
 unsigned char eligible[2048]={0},seen[2048]={0};
 unsigned stack[66],depth=1,visits=0;
 *out=b;
 if(!p||!g||!p->records||!g->authoredToPhysical||!g->records||!v->records||
    !revision||cod1RouteGraph.revision!=revision||!t||t!=g->tree||!t->nodes||!t->order||
    !t->count||t->count>2048||!t->used||t->used>2*t->count-1||
    t->count!=g->count||t->count!=v->count||t->count!=p->count)return;
 b.n=t->count;
 for(unsigned i=0;i<t->count;i++){
  const unsigned char*a=p->records+i*116;
  unsigned k=C1NQU16(g->authoredToPhysical+2*i);
  if(k>=t->count||C1NQU16(a+0x28)!=i)return;
  const unsigned char*r=v->records+k*116,*s=g->records+k*116;
  if(C1NQU16(r+0x28)!=i||memcmp(r+0x24,s+0x24,8)||memcmp(r+0x38,s+0x38,12))return;
  unsigned type=C1NQU32(r+0x24);
  if(type>31)return;
  int old=M15XY(a,goal),now=M15XY(r,goal);
  b.source+=old;b.area+=now;b.addressed+=old&&now;
  b.arrived+=!old&&now;b.left+=old&&!now;
  if(!now)continue;
  double dx=(double)C1NQFloat(r+0x38)-goal[0],dy=(double)C1NQFloat(r+0x3c)-goal[1];
  double dz=(double)C1NQFloat(r+0x40)-goal[2];
  int same=dx==0&&dy==0&&dz==0;
  b.atCenter+=same;
  b.changedZ+=C1NQFloat(a+0x40)!=C1NQFloat(r+0x40);
  if(!(0xfffffffeu&(1u<<type))){++b.zero;continue;}
  if(C1NQU16(r+0x2a)&1){++b.flag;continue;}
  if(dz*dz>4096.0){++b.high;continue;}
  ++b.eligible;b.sameCenter+=same;
  eligible[k]=(unsigned char)(-16<dx&&dx<16&&-16<dy&&dy<16&&-73<dz&&dz<1?2:1);
 }
 /* Walk both qualified children even after reaching capacity to separate
  * pruning from truncation. No candidate list is handed to the caller. */
 stack[0]=0;
 while(depth){
  unsigned id=stack[--depth];
  if(id>=t->used||++visits>t->used)return;
  const C1NTreeNode*n=t->nodes+id;
  if(n->axis>=0){
   if(n->axis>1||n->a<=id||n->b<=id||depth>64)return;
   double delta=(double)goal[n->axis]-n->split;
   if(-192.0<=(float)delta)stack[depth++]=n->b;
   if(delta<=192.0)stack[depth++]=n->a;
  }else{
   if(n->axis!=-1||n->a>=t->count||!n->b||n->b>t->count-n->a)return;
   for(unsigned j=0;j<n->b;j++){
    unsigned k=t->order[n->a+j];
    if(k>=t->count||seen[k]++)return;
    if(!eligible[k])continue;
    if(b.kept==64){++b.capped;continue;}
    ++b.kept;b.box+=eligible[k]==2;b.linked+=C1NQU16(v->records+k*116+0x20)!=0;
   }
  }
 }
 b.pruned=b.eligible-b.kept-b.capped;
 b.valid=1;*out=b;
}
