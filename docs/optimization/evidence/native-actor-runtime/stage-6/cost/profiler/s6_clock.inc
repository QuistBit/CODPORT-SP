#include <windows.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
static const char *const S6Names[]={"game_other","ai","motion","tree","xanim","dobj_tags","collision","notetrack","ownership","publish","log","run","call","argv","native_body","event","gc","cow","intern","frame","local","value","phase","controller_guard_other","controller_guard_main","controller_guard_prefix","controller_source_private","controller_runtime_storage","controller_native_registry","session_script_roots_cache_current"};
typedef struct { unsigned calls;long long own,inclusive; } S6Cell;
#define S6_ID_MAX 1024
typedef struct { char name[72],body[80];int descriptor;unsigned hash; } S6NativeName;
/* Native zero represents work outside an active named implementation.
 * Each interval goes into a single (actor stage, category, native) cell. */
static S6Cell S6Cells[S6_ID_MAX][2][S6_COUNT];
static S6NativeName S6Ids[S6_ID_MAX];
static unsigned short S6Table[2*S6_ID_MAX];
static unsigned char S6Used[S6_ID_MAX];
static unsigned short S6Touched[S6_ID_MAX];
static int S6IdCount=1,S6TouchedCount;
int S6ControllerPath;
int S6Active;
const char *S6Request;
static int S6Kind,S6Actor,S6Id,S6Now=-1,S6Sample,S6Calls,S6Errors,S6Init;
static unsigned S6Edges;
static long long S6Total,S6Last,S6Start,S6Hz,S6Window,S6Cal;
static FILE *S6File;
static long long s6now(void){LARGE_INTEGER q;QueryPerformanceCounter(&q);return q.QuadPart;}
static unsigned s6hash(const char *s,unsigned h){while(*s)h=(h^(unsigned char)*s++)*16777619u;return h;}
static void s6label(char *dest,unsigned size,const char *src){
 unsigned i;for(i=0;src[i]&&i+1<size;i++){char c=src[i];dest[i]=(c<32||c==','||c=='"')?'_':c;}dest[i]=0;
}
static int s6id(const char *name,int desc,const char *body){
 unsigned hash,slot;int id;
 if(!name||!*name)name="-";
 hash=s6hash(body,s6hash(name,2166136261u)^(unsigned)desc);slot=hash%(2*S6_ID_MAX);
 for(;;slot=(slot+1)%(2*S6_ID_MAX)){
  id=S6Table[slot];
  if(!id){
   if(S6IdCount==S6_ID_MAX){++S6Errors;return 0;}
   id=S6Table[slot]=(unsigned short)S6IdCount++;
   s6label(S6Ids[id].name,sizeof(S6Ids[id].name),name);s6label(S6Ids[id].body,sizeof(S6Ids[id].body),body);
   S6Ids[id].descriptor=desc;S6Ids[id].hash=hash;break;
  }
  if(S6Ids[id].hash==hash&&S6Ids[id].descriptor==desc&&!strcmp(S6Ids[id].name,name)&&!strcmp(S6Ids[id].body,body))break;
 }
 return id;
}
static void s6touch(int id){
 if(!S6Used[id]){S6Used[id]=1;S6Touched[S6TouchedCount++]=(unsigned short)id;}
}
static void s6emit(void){
 int n,actor,k;
 if(!S6File||!S6Sample||!S6Calls)return;
 for(n=0;n<S6TouchedCount;n++){
  int id=S6Touched[n];const S6NativeName *entry=S6Ids+id;
  for(actor=0;actor<2;actor++)for(k=0;k<S6_COUNT;k++){
   const S6Cell *c=&S6Cells[id][actor][k];if(!c->calls&&!c->own&&!c->inclusive)continue;
   fprintf(S6File,"%lld,%d,%d,%lld,%lld,%u,%lld,%d,%d,%s,%d,%s,%d,%s,%u,%lld,%lld\n",
    S6Window,S6Now,S6Calls,S6Total,S6Hz,S6Edges,S6Cal,S6Errors,actor,S6Names[k],id,
    id?entry->name:"-",id?entry->descriptor:-1,id?entry->body:"-",c->calls,c->own,c->inclusive);
  }
  memset(S6Cells[id],0,sizeof(S6Cells[id]));S6Used[id]=0;
 }
 S6TouchedCount=0;S6Calls=0;S6Total=0;S6Edges=0;
}
static void s6close(void){s6emit();if(S6File){fclose(S6File);S6File=NULL;}}
void S6RootBegin(int now){
 if(!S6Init){const char *path=getenv("CODPORT_STAGE6_COST");LARGE_INTEGER hz;long long a,v=0;int i;
  S6Init=1;if(!path||!*path)return;
  S6File=fopen(path,"ab+");if(!S6File)return;
  fseek(S6File,0,SEEK_END);if(!ftell(S6File))fputs("window,tick,root_calls,root_qpc,hz,qpc_boundaries,calibration_ticks_per_4096,errors,in_actor_stage,scope,native_id,script,descriptor,body,calls,self_qpc,inclusive_qpc\n",S6File);
  QueryPerformanceFrequency(&hz);S6Hz=hz.QuadPart;S6Window=s6now();
  a=s6now();for(i=0;i<4096;i++)v+=s6now()&1;S6Cal=s6now()-a;if(v<0)S6Errors++;
  atexit(s6close);
 }
 if(!S6File)return;
 if(S6Active){S6Errors++;return;}
 if(now!=S6Now){int t=now/50;s6emit();S6Now=now;S6Sample=t%8==((t/8)*5+3)%8;}
 if(!S6Sample)return;
 s6touch(0);S6Kind=S6_OTHER;S6Id=S6Actor=0;S6Request=NULL;S6Active=1;++S6Calls;
 S6Start=S6Last=s6now();
}
void S6RootEnd(void){
 long long q;
 if(!S6Active)return;
 q=s6now();S6Cells[S6Id][S6Actor][S6Kind].own+=q-S6Last;S6Total+=q-S6Start;S6Edges+=2;
 if(S6ControllerPath||S6Actor||S6Id||S6Kind!=S6_OTHER)S6Errors++;
 S6Active=0;
}
S6Scope S6Enter(int kind,int flags,const char *name,int descriptor,const char *body){
 S6Scope s;long long q=s6now();
 S6Cells[S6Id][S6Actor][S6Kind].own+=q-S6Last;s.kind=S6Kind;s.native=S6Id;s.actor=S6Actor;s.request=S6Request;s.start=q;
 if(flags&S6_ACTOR)S6Actor=1;
 if(flags&S6_VM){S6Id=0;S6Request=NULL;}
 if(flags&S6_REQUEST)S6Request=name;
 if(flags&S6_NATIVE){S6Id=s6id(S6Request,descriptor,body);s6touch(S6Id);}
 if(kind==S6_GUARD){
  if(S6ControllerPath==S6_PATH_MAIN)kind=S6_GUARD_MAIN;
  else if(S6ControllerPath==S6_PATH_PREFIX)kind=S6_GUARD_PREFIX;
 }
 S6Kind=kind;s.entered=S6Id;S6Cells[S6Id][S6Actor][S6Kind].calls++;
 S6Last=q;S6Edges++;return s;
}
void S6Leave(S6Scope s){
 long long q=s6now();
 S6Cell *c=&S6Cells[S6Id][S6Actor][S6Kind];
 c->own+=q-S6Last;c->inclusive+=q-s.start;
 if(s.entered!=S6Id)S6Errors++;
 S6Kind=s.kind;S6Id=s.native;S6Actor=s.actor;S6Request=s.request;S6Last=q;S6Edges++;
}
