typedef struct {uint64_t prior;int budget;} A52Token;
static int A52Open(A52Token *t,const GscR237Profile53 *p,const GscRuntime *r,const Task *task,int budget){
 A52Ledger *s=&A52Data;
 unsigned *a;
 if(!p||s->profile!=p)return 0;
 if(s->open||s->depth||s->n>=A52CAP||!task->serial){s->bad|=16;return 0;}
 a=s->rows[s->n];s->open=a;
 a[0]=s->index;a[1]=++s->ordinal;
 a[2]=r->stack_program.words?2u:r->results_enabled?1u:0u;
 a[3]=a[4]=UINT32_MAX;
 if(a[2]!=2&&task->depth>0&&task->depth<=MAX_FRAMES&&r->program&&r->program->funcs){
  const Frame *f=&task->frames[task->depth-1];
  if(f->fn>=0&&f->fn<r->program->func_count&&f->pc>=0&&f->pc<=r->program->code_count){
   a[3]=(unsigned)f->fn;a[4]=(unsigned)f->pc;
  }
 }
 a[5]=(unsigned)task->serial;a[6]=(unsigned)(task->serial>>32);
 a[12]=s->phase;t->prior=p->ticks[GSC53_SOURCE];t->budget=budget;
 return 1;
}
static void A52Enter(void){
 A52Ledger *s=&A52Data;
 if(s->open){
  if(s->depth&&++s->open[10]==0)s->bad|=32;
  ++s->depth;
 }
}
static void A52Leave(int ok){
 A52Ledger *s=&A52Data;
 if(s->open){
  if(!s->depth){s->bad|=32;return;}
  if(--s->depth){if(!ok&&++s->open[11]==0)s->bad|=32;}
  else s->open[9]=ok?1:2;
 }
}
static void A52Close(const A52Token *t,const GscR237Profile53 *p,int budget,int ok){
 A52Ledger *s=&A52Data;
 unsigned *a=s->open;
 uint64_t delta=p->ticks[GSC53_SOURCE]-t->prior;
 if(!a||s->profile!=p||s->depth||a[9]!=(ok?1u:2u)||budget>t->budget||
    p->clock_failures||delta>UINT32_MAX){s->bad|=64;s->open=NULL;return;}
 a[7]=(unsigned)((int64_t)t->budget-budget);a[8]=(unsigned)delta;
 s->open=NULL;++s->n;
}
