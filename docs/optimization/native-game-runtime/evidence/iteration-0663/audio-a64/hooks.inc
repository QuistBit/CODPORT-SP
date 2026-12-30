/* A64 state belongs to this one GAME owner thread. */
#define A64_RESULTS 1
static void A64Count(unsigned *v){if(*v==UINT32_MAX)A64Data.bad=1;else ++*v;}
static int A64Return(unsigned k,int selected,int outcome){
 if(A64Data.open){
  unsigned *p=A64Data.open+k;
  if((*p&65535u)==65535u)A64Data.bad=1;
  else *p+=1u+(!selected&&!outcome?65536u:0u);
 }
 return outcome;
}
static void A64Visit(const Frame *f,unsigned pc,unsigned line,unsigned kind,int boundary){
 unsigned *p=A64Data.open,tag;
 const GscEntityRef *e;
 if(!p)return;
 tag=f->self.kind==V_ENTITY?1u:f->self.kind==V_LEVEL?2u:3u;
 e=tag==1?&f->self.entity:NULL;
 if(!p[6]){
  p[8]=(unsigned)f->fn;p[9]=pc;p[10]=line;p[11]=tag;
  if(e){p[12]=(unsigned)e->epoch;p[13]=(unsigned)(e->epoch>>32);p[14]=e->slot;p[15]=e->generation;}
 }else if(tag!=p[11]||(e&&(e->epoch!=(((uint64_t)p[13]<<32)|p[12])||e->slot!=p[14]||e->generation!=p[15])))p[16]=1;
 A64Count(p+6);
 if(boundary)p[7]|=32;
 else switch(kind){
 case I_CALL:case I_DYNAMIC_CALL:case I_METHOD:p[7]|=2;break;
 case I_THREAD:case I_DYNAMIC_THREAD:case I_METHOD_THREAD:p[7]|=4;break;
 case I_WAIT:case I_WAITER:p[7]|=8;break;
 case I_NOTIFY:p[7]|=16;break;
 default:p[7]|=1;break;
 }
}
