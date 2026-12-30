#include "gsc_script_roots.h"

/* Native GAME2FA30 requires main/precache/spawner before BSP allocation.
 * Port handles are real committed function indexes+1, never native addresses
 * or execution certificates. No writable output can alias program storage. */
uint64_t gsc_program_identity(const GscProgram*g){
 return g&&!g->invalid&&g->linked?g->function_program_token:0;
}
uint32_t gsc_program_script_function_handle(const GscProgram*g,const char*module,const char*function){
 int m,f;size_t n;
 if(!gsc_program_identity(g)||!module||!function)return 0;
 for(n=0;n<128&&module[n];n++){}if(!n||n==128)return 0;
 for(n=0;n<64&&function[n];n++){}if(!n||n==64)return 0;
 m=find_module(g,module);if(m<0||(f=find_func(g,m,function))<0||g->funcs[f].module!=m)return 0;
 return (uint32_t)f+1;
}

/* Resolve several functions of one module without repeating module lookup.
 * Output is caller-owned storage; each result has scalar handle semantics. */
void gsc_program_script_function_handles(const GscProgram*g,const char*module,
 const char*const*functions,uint32_t*handles,unsigned count){
 unsigned k;size_t n;int m=-1,f;
 if(gsc_program_identity(g)&&module&&functions){
  for(n=0;n<128&&module[n];n++){}
  if(n&&n<128)m=find_module(g,module);
 }
 for(k=0;k<count;k++){
  handles[k]=0;
  if(m<0||!functions[k])continue;
  for(n=0;n<64&&functions[k][n];n++){}
  if(!n||n==64)continue;
  f=find_func(g,m,functions[k]);
  if(f>=0&&g->funcs[f].module==m)handles[k]=(uint32_t)f+1;
 }
}

/* Check the entire fixed set against the live program. All 21 literal
 * module paths are canonical. For a table this large find_module compares
 * those keys byte for byte and takes the first occurrence. Remove a key
 * only after find_func has checked visibility and the handle. No lookup
 * results survive this call or a possible change in the program. */
int gsc_program_global_roots_match(const GscProgram*g,const uint32_t*expected,unsigned count){
 static const char prefix[]="animscripts/";
 unsigned char head[26]={0},next[GSC_GLOBAL_SCRIPT_ROOT_COUNT];
 unsigned n,key,remaining=count;int m,f;
 if(count!=GSC_GLOBAL_SCRIPT_ROOT_COUNT||!expected||!gsc_program_identity(g)||
    g->module_count<GSC_GLOBAL_SCRIPT_ROOT_COUNT)return 0;
 for(n=0;n<count;n++){
  key=(unsigned char)gsc_global_script_names[n][0]-'a';
  if(key>=26)return 0;
  next[n]=head[key];head[key]=(unsigned char)(n+1);
 }
 for(m=0;m<g->module_count;m++){
  const char*name=g->modules[m];unsigned char*slot;
  if(strncmp(name,prefix,sizeof(prefix)-1))continue;
  name+=sizeof(prefix)-1;key=(unsigned char)name[0]-'a';
  if(key>=26)continue;
  for(slot=head+key;*slot;slot=next+n){
   n=*slot-1;
   if(strcmp(name,gsc_global_script_names[n]))continue;
   f=find_func(g,m,"main");
   if(f<0||g->funcs[f].module!=m||expected[n]!=(uint32_t)f+1)return 0;
   *slot=next[n];
   if(!--remaining)return 1;
   break;
  }
 }
 return 0;
}
