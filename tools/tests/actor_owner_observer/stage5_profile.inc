/* Private diagnostic, included by the instrumented gsc_fixture.c only. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
enum {P5_RUN,P5_CALL,P5_ADAPT,P5_NATIVE,P5_EVENT,P5_GC,P5_COW,P5_INTERN,P5_FRAME,P5_LOCAL,P5_VALUE,P5_PHASE,P5_KINDS};
static const char *const P5Names[]={"run","call","argv","native","event","gc","cow","intern","frame","local","value","phase"};
typedef struct {
 unsigned map,gen,tick,ops,reads,writes;
 unsigned compact_bytes,classic_bytes,operand_bytes,distinct,atom_bytes;
 unsigned count[P5_KINDS];
 long long incl[P5_KINDS],self[P5_KINDS],total;
} P5Row;
typedef struct {int prev;long long start;} P5Scope;
static P5Row P5Rows[32],*P5Current;
static unsigned P5Used,P5Map,P5Errors;
static int P5LastTick,P5Active=-1,P5Init;
static long long P5Last,P5Hz,P5Min;
static const char *P5Path;
static long long p5stamp(void){LARGE_INTEGER q;QueryPerformanceCounter(&q);return q.QuadPart;}
static void p5flush(void){
 unsigned i,k;FILE *f;
 if(!P5Path||!P5Used)return;
 f=fopen(P5Path,"ab");if(!f){P5Errors++;return;}
 for(i=0;i<P5Used;i++){
  const P5Row *r=P5Rows+i;
  for(k=0;k<P5_KINDS;k++)fprintf(f,"%u,%u,%u,%s,%u,%lld,%lld,%lld,%u,%u,%u,%u,%u,%u,%u,%u,%lld,%lld,%u\n",
      r->map,r->gen,r->tick,P5Names[k],r->count[k],r->incl[k],r->self[k],r->total,
      r->ops,r->reads,r->writes,r->compact_bytes,r->classic_bytes,r->operand_bytes,r->distinct,r->atom_bytes,P5Hz,P5Min,P5Errors);
 }
 fclose(f);P5Used=0;
}
static void p5init(void){
 unsigned i;LARGE_INTEGER f;FILE *out;
 P5Init=1;P5Path=getenv("CODPORT_STAGE5_PROFILE");if(!P5Path||!*P5Path){P5Path=NULL;return;}
 out=fopen(P5Path,"ab+");if(!out){P5Path=NULL;return;}
 fseek(out,0,SEEK_END);
 if(!ftell(out))fputs("map_epoch,generation,tick,scope,calls,inclusive,self,union,opcodes,local_reads,local_writes,compact_frame_bytes,classic_frame_bytes,operand_capacity_bytes,live_atoms,atom_capacity_bytes,hz,min_qpc_pair,errors\n",out);
 fclose(out);QueryPerformanceFrequency(&f);P5Hz=f.QuadPart;P5Min=0x7fffffffffffffffLL;
 for(i=0;i<128;i++){long long a=p5stamp(),delta=p5stamp()-a;if(delta<P5Min)P5Min=delta;}
 atexit(p5flush);
}
static void p5begin(unsigned generation,int now){
 if(P5Active!=-1){P5Errors++;return;}
 P5Current=NULL;
 if(!P5Init)p5init();if(!P5Path)return;
 if(now<=P5LastTick||generation==1)P5Map++;P5LastTick=now;
 if((generation&7)!=0)return;
 if(P5Used==32)p5flush();if(P5Used==32)return;
 P5Current=&P5Rows[P5Used++];memset(P5Current,0,sizeof(*P5Current));
 P5Current->map=P5Map;P5Current->gen=generation;P5Current->tick=(unsigned)now;
}
static P5Scope p5enter(int kind){
 P5Scope s;s.prev=P5Active;s.start=p5stamp();
 if(s.prev>=0)P5Current->self[s.prev]+=s.start-P5Last;
 P5Active=kind;P5Last=s.start;P5Current->count[kind]++;return s;
}
static void p5leave(P5Scope s){
 long long end=p5stamp(),span=end-s.start;
 P5Current->self[P5Active]+=end-P5Last;P5Current->incl[P5Active]+=span;
 if(s.prev<0)P5Current->total+=span;
 P5Last=end;P5Active=s.prev;
}
