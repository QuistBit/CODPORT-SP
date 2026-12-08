#include <windows.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <ctype.h>
#include <stdarg.h>
#include "game/q_shared.h"
#include "qcommon/qcommon.h"
#define CHECK(x) ((x)?(void)0:(fprintf(stderr,"FAIL %d %s\n",__LINE__,#x),ExitProcess(3)))
void QDECL Com_Printf(const char*fmt,...){CHECK(fmt);}
void QDECL Com_Error(int code,const char*fmt,...){(void)code;(void)fmt;CHECK(0);}
static unsigned char *image,*native_match,*native_escape,*native_comment,*native_line,*native_value,*native_grammar,*native_file,*native_overlay,*native_probe,*native_ref,*native_store,*native_flagstore,*native_flagfind,*native_destroy,*native_get,*native_getflags,*native_reset,*native_context,*native_dir,*native_base,*native_lastpart,*native_settext,*native_appendtext;
static void put32(void*p,uintptr_t v){memcpy(p,&v,4);}
static unsigned get32(const void*p){unsigned v;memcpy(&v,p,4);return v;}
typedef struct {unsigned pad;union{char shortbuf[16];char*heap;}u;unsigned length,capacity;} Str;
static char*text(Str*s){return s->capacity>=16?s->u.heap:s->u.shortbuf;}
static void*assign(Str*s,const char*p,unsigned n){char*copy;CHECK(n<20000);copy=malloc(n+1);CHECK(copy);memcpy(copy,p,n);copy[n]=0;if(s->capacity>=16)free(s->u.heap);memset(s->u.shortbuf,0,16);if(n>=16){s->u.heap=copy;s->capacity=n;}else{memcpy(s->u.shortbuf,copy,n+1);free(copy);s->capacity=15;}s->length=n;return s;}
static void*erase(Str*s,unsigned pos,unsigned count){char*p=text(s);CHECK(pos<=s->length);if(count>s->length-pos)count=s->length-pos;memmove(p+pos,p+pos+count,s->length-pos-count+1);s->length-=count;return s;}
__declspec(naked)static void native_assign(void){__asm{push dword ptr[esp+8]
 push dword ptr[esp+8]
 push ecx
 call assign
 add esp,12
 ret 8}}
__declspec(naked)static void native_erase(void){__asm{push dword ptr[esp+8]
 push dword ptr[esp+8]
 push ecx
 call erase
 add esp,12
 ret 8}}
static unsigned find(unsigned pos,Str*s,const char*p,unsigned n){unsigned i;CHECK(pos<=s->length&&strlen(p)==n);for(i=pos;i+n<=s->length;i++)if(!memcmp(text(s)+i,p,n))return i;return~0u;}
__declspec(naked)static void native_find(void){__asm{push dword ptr[esp+12]
 push dword ptr[esp+12]
 push dword ptr[esp+12]
 push eax
 call find
 add esp,16
 ret 12}}
static void CoD_UIReadLanguageValue(char**,char*,size_t);
static const char*active_line;static unsigned real_resource,real_UI_mismatches,real_escape_values;
static unsigned atexits,refs,values,flags,english_values,groups,files,lines,errors,missing_end,ui_mismatches;static uint64_t digest=1469598103934665603ull;static char last_value[20000],last_ref[20000];
static void hash(const char*s){for(;*s;s++){digest^=(unsigned char)*s;digest*=1099511628211ull;}digest^=255;digest*=1099511628211ull;}
static int atexit_leaf(void(*p)(void)){CHECK(p);atexits++;return 0;}
static char formatbuf[4096];static const char*format(const char*f,...){va_list v;va_start(v,f);vsnprintf(formatbuf,sizeof(formatbuf),f,v);va_end(v);return formatbuf;}
static void cookie_check(unsigned c){CHECK(c==get32(image+0x163940));}
__declspec(naked)static void cookie(void){__asm{pushad
 push ecx
 call cookie_check
 add esp,4
 popad
 ret}}
void*Z_Malloc(int n){void*p;CHECK(n>=0);p=calloc(1,(size_t)n);CHECK(p);return p;}
void Z_Free(void*p){CHECK(p);free(p);}
char*CopyString(const char*s){char*p=Z_Malloc((int)strlen(s)+1);strcpy(p,s);return p;}
int FS_ReadFile(const char*p,void**out){(void)p;(void)out;CHECK(0);return -1;}
void FS_FreeFile(void*p){(void)p;CHECK(0);}
char**FS_ListFiles(const char*p,const char*e,int*n){(void)p;(void)e;(void)n;CHECK(0);return NULL;}
void FS_FreeFileList(char**p){(void)p;CHECK(0);}
static cvar_t *fs_language;
static const char*fs_languageNames[]={"english","french","german","italian","spanish","british","russian","polish","korean","taiwanese","japanese","chinese","thai","leet"};
#include "qcommon/cod1_stringed_catalog.inc"
static unsigned rb_nodes;
static unsigned rb_check(SENode*n,SENode*parent,const char*lo,const char*hi){unsigned a,b;if(n->nil)return 1;CHECK(n->parent==parent&&(!lo||strcmp(lo,SE_Text(&n->key))<0)&&(!hi||strcmp(SE_Text(&n->key),hi)<0));CHECK(!n->red||(!n->left->red&&!n->right->red));a=rb_check(n->left,n,lo,SE_Text(&n->key));b=rb_check(n->right,n,SE_Text(&n->key),hi);CHECK(a==b);rb_nodes++;return a+!n->red;}
static void check_tree(SEMap*m){if(!m->head)return;rb_nodes=0;CHECK(!m->head->parent->red);rb_check(m->head->parent,m->head,NULL,NULL);CHECK(rb_nodes==m->size);}
static unsigned char*owner;typedef struct{char*key;unsigned char*node;}Item;static Item entries[5000],flagitems[128];static unsigned entry_count,flag_count,vector_count,groups2,original_files;static unsigned char head[104],flaghead[44];
static Str*effective(unsigned char*n){return(Str*)(n+0x28);}static Str*decorated(unsigned char*n){return(Str*)(n+0x44);}
static void release_string(Str*s){if(s->capacity>=16)free(s->u.heap);memset(s,0,sizeof(*s));s->capacity=15;}
static void*copy_string(Str*dst,Str*src,unsigned pos,unsigned count){CHECK(pos<=src->length);if(count>src->length-pos)count=src->length-pos;return assign(dst,text(src)+pos,count);}
__declspec(naked)static void native_copy(void){__asm{push dword ptr[esp+12]
 push dword ptr[esp+12]
 push dword ptr[esp+12]
 push ecx
 call copy_string
 add esp,16
 ret 12}}
static void*append_bytes(Str*dst,const char*src,unsigned n){char*buf=malloc(dst->length+n+1);unsigned old=dst->length;CHECK(buf);memcpy(buf,text(dst),old);memcpy(buf+old,src,n);assign(dst,buf,old+n);free(buf);return dst;}
__declspec(naked)static void native_append(void){__asm{push eax
 push ecx
 push edx
 call append_bytes
 add esp,12
 ret}}
static unsigned char*lookup(void*map,const char*key){Item*a;unsigned n,i;unsigned char*nil;if(map==owner+0x78){a=entries;n=entry_count;nil=head;}else{CHECK(map==owner+0x98);a=flagitems;n=flag_count;nil=flaghead;}for(i=0;i<n;i++)if(!strcmp(a[i].key,key))return a[i].node;return nil;}
static void*find_node(void*map,Str*key,unsigned*out){*out=(unsigned)(uintptr_t)lookup(map,text(key));return out;}
__declspec(naked)static void native_mapfind(void){__asm{push ebx
 push esi
 push edi
 call find_node
 add esp,12
 ret}}
static void*__stdcall entry_insert(void*map,Str*key){unsigned char*n=lookup(map,text(key));CHECK(map==owner+0x78);if(n==head){CHECK(entry_count<5000);n=calloc(1,104);CHECK(n);effective(n)->capacity=decorated(n)->capacity=15;entries[entry_count].key=_strdup(text(key));CHECK(entries[entry_count].key);entries[entry_count++].node=n;put32(owner+0x80,entry_count);}return n+0x28;}
static void*__stdcall flag_insert(void*map,Str*key){unsigned char*n=lookup(map,text(key));CHECK(map==owner+0x98);if(n==flaghead){CHECK(flag_count<128);n=calloc(1,44);CHECK(n);flagitems[flag_count].key=_strdup(text(key));CHECK(flagitems[flag_count].key);flagitems[flag_count++].node=n;put32(owner+0xa0,flag_count);}return n+0x28;}
static void vector_push(void*vec,Str*s){Str*begin=(void*)(uintptr_t)get32((char*)vec+4);CHECK(vec==owner+0x88&&vector_count<128);if(!begin){begin=calloc(128,sizeof(Str));CHECK(begin);put32((char*)vec+4,(uintptr_t)begin);put32((char*)vec+12,(uintptr_t)(begin+128));}assign(begin+vector_count,text(s),s->length);vector_count++;put32((char*)vec+8,(uintptr_t)(begin+vector_count));}
__declspec(naked)static void native_vectorpush(void){__asm{push dword ptr[esp+4]
 push eax
 call vector_push
 add esp,8
 ret 4}}
static void clear_nodes(void*map){unsigned i;if(map==owner+0x78){for(i=0;i<entry_count;i++){release_string(effective(entries[i].node));release_string(decorated(entries[i].node));free(entries[i].key);free(entries[i].node);}entry_count=0;}else{CHECK(map==owner+0x98);for(i=0;i<flag_count;i++){free(flagitems[i].key);free(flagitems[i].node);}flag_count=0;}}
__declspec(naked)static void native_treeclear(void){__asm{push ecx
 call clear_nodes
 add esp,4
 ret 4}}
static void vector_clear(void*vec,void*unused){Str*begin=(void*)(uintptr_t)get32((char*)vec+4);unsigned i;(void)unused;CHECK(vec==owner+0x88);for(i=0;i<vector_count;i++)release_string(begin+i);vector_count=0;}
static uintptr_t external(unsigned a){switch(a){case 0x51aa00:return(uintptr_t)strncpy;case 0x51ac60:return(uintptr_t)strstr;case 0x51c7b0:return(uintptr_t)strchr;case 0x51ccb0:return(uintptr_t)strrchr;case 0x51b159:return(uintptr_t)isspace;case 0x52abd8:return(uintptr_t)_strnicmp;case 0x52ab6f:return(uintptr_t)_stricmp;case 0x51a945:return(uintptr_t)atoi;case 0x52c900:return(uintptr_t)_strupr;case 0x51d2f0:return(uintptr_t)strtok;case 0x48d4e0:return(uintptr_t)native_assign;case 0x48d580:return(uintptr_t)native_erase;case 0x4a2440:return(uintptr_t)native_find;case 0x51d97c:return(uintptr_t)atexit_leaf;case 0x440940:return(uintptr_t)format;case 0x523cd9:return(uintptr_t)cookie;case 0x51d9f0:return(uintptr_t)free;case 0x48cce0:return(uintptr_t)native_copy;case 0x4a3090:return(uintptr_t)native_append;case 0x4a1f40:case 0x48ca70:return(uintptr_t)native_mapfind;case 0x4a1e00:return(uintptr_t)entry_insert;case 0x48c960:return(uintptr_t)flag_insert;case 0x4a2070:return(uintptr_t)native_vectorpush;case 0x4a26d0:case 0x48d1d0:return(uintptr_t)native_treeclear;case 0x4a4c50:return(uintptr_t)vector_clear;default:fprintf(stderr,"unbound %x\n",a);CHECK(0);return 0;}}
/* GENERATED_NATIVE_LOADER */
static void context(const char*path,int mode){__asm{push esi
 push mode
 mov ecx,path
 mov esi,owner
 call native_context
 pop esi}SE_BeginFile(path,mode);}
static void reference_call(const char*ref){((void(__stdcall*)(void*,const char*))native_ref)(owner,ref);SE_Reference(ref);}
static void store_call(const char*ref,const char*value,int fallback){__asm{push fallback
 push value
 push owner
 mov ecx,ref
 call native_store}SE_Store(ref,value,fallback);}
static void flag_call(const char*token,const char*ref){__asm{push ref
 push owner
 mov ecx,token
 call native_flagstore}SE_Flag(token,ref);}
static const char*get(const char*key,int secondary){const char*r;__asm{push secondary
 mov edx,key
 call native_get
 add esp,4
 mov r,eax}return r;}
static unsigned getflags(const char*key){unsigned r;__asm{mov edx,key
 call native_getflags
 mov r,eax}return r;}
static void reset(int keep){((void(__stdcall*)(void*,int))native_reset)(owner,keep);FS_StringEdReset(keep);}
static const char*line(char*input){const char*r,*other;__asm{push ebx
 push input
 mov ebx,owner
 call native_grammar
 mov r,eax
 pop ebx}other=SE_ParseLine(input);CHECK(!!r==!!other);return r;}
__declspec(naked)static int native_nextcall(char**p,char*buf,void*ctx){__asm{push ebx
 mov eax,dword ptr[esp+8]
 mov ebx,dword ptr[esp+12]
 push dword ptr[esp+16]
 call native_line
 pop ebx
 ret}}
static int next(char**p,char*buf){int r,other;char*saved=*p;char cmp[16384];r=native_nextcall(p,buf,owner);other=SE_NextLine(&saved,cmp,sizeof(cmp));CHECK(r==other&&saved==*p&&(!r||!strcmp(buf,cmp)));return r;}
static void check(const char*key,const char*primary,const char*secondary,unsigned mask){const char*a=get(key,0),*b=get(key,1);CHECK(a&&b&&!strcmp(a,primary)&&!strcmp(b,secondary)&&getflags(key)==mask);CHECK(FS_StringEdGet(key,0)&&FS_StringEdGet(key,1)&&!strcmp(FS_StringEdGet(key,0),primary)&&!strcmp(FS_StringEdGet(key,1),secondary)&&FS_StringEdFlags(key)==mask);check_tree(&se.entries);check_tree(&se.flags);groups2++;}
int main(int argc,char**argv){unsigned i;FILE*f;char path[2048],logical[256],buf[16384],*data,*cur;long n;CHECK(argc==3&&sizeof(Str)==28&&sizeof(SEString)==28&&sizeof(SENode)==104&&sizeof(SEContext)==164);load_original(argv[1]);owner=image+0xff9e90;memset(owner,0,176);put32(owner+0x7c,(uintptr_t)head);put32(owner+0x9c,(uintptr_t)flaghead);put32(head+4,(uintptr_t)head);put32(flaghead+4,(uintptr_t)flaghead);memset(image+0x1001188,0,28);put32(image+0x10011a0,15);put32(image+0x10011a4,0);memset(image+0x10011a8,0,28);put32(image+0x10011c0,15);put32(image+0x10011c4,0);
context("localizedstrings/english/menu.str",1);reference_call("KEY");store_call("KEY","base",0);check("MENU_KEY","base","[base]",0);CHECK(!get("menu_KEY",0)&&!get("MENU_key",0)&&!get("MENU_MISSING",0)&&!getflags("MISSING"));CHECK(!FS_StringEdGet("menu_KEY",0)&&!FS_StringEdGet("MENU_key",0)&&!FS_StringEdGet("MISSING",0));groups2++;
reference_call("EMPTY");check("MENU_EMPTY","","",0);reference_call("KEY");check("MENU_KEY","base","[base]",0);flag_call("A","KEY");flag_call("B","KEY");flag_call("A","KEY");check("MENU_KEY","base","[base]",3);CHECK(flag_count==2&&vector_count==2);groups2++;
context("localizedstrings/french/menu.str",1);reference_call("KEY");store_call("KEY","english-before",1);check("MENU_KEY","english-before","[english-before]",3);store_call("KEY","traduit",0);check("MENU_KEY","traduit","[english-before]",3);store_call("KEY","#same",0);check("MENU_KEY","english-before","[#same]",3);store_call("KEY","#SAME",0);check("MENU_KEY","english-before","[#same]",3);reference_call("OTHER");store_call("OTHER","#same",0);check("MENU_OTHER","english-before","[#same]",0);
context("localizedstrings/french/menu.str",0);reference_call("KEY");store_call("KEY","new-base",1);store_call("KEY","new-fr",0);check("MENU_KEY","new-fr","new-fr",3);put32(owner+0x84,1);se.mode=1;check("MENU_KEY","new-fr","[#same]",3);put32(owner+0x84,0);se.mode=0;groups2++;
context("localizedstrings/english/menu.str",1);reference_call("SAME");store_call("SAME","#same",0);check("MENU_SAME","#same","[#same]",0);reset(1);CHECK(!entry_count&&flag_count==2&&vector_count==2&&!get("MENU_KEY",0)&&!get32(owner)&&!text((Str*)(owner+4))[0]&&!text((Str*)(owner+0x20))[0]);groups2++;context("localizedstrings/english/menu.str",1);reference_call("KEY");flag_call("B","KEY");check("MENU_KEY","","",2);reset(0);CHECK(!entry_count&&!flag_count&&!vector_count&&!get32(owner+0x8c));groups2++;context("localizedstrings/english/menu.str",1);reference_call("KEY");flag_call("B","KEY");check("MENU_KEY","","",1);reset(0);
f=fopen(argv[2],"r");CHECK(f);while(fgets(path,sizeof(path),f)){FILE*in;char*name;path[strcspn(path,"\r\n")]=0;in=fopen(path,"rb");CHECK(in&&!fseek(in,0,SEEK_END));n=ftell(in);CHECK(n>0&&n<1000000&&!fseek(in,0,SEEK_SET));data=malloc((size_t)n+1);CHECK(data&&fread(data,1,(size_t)n,in)==(size_t)n&&!fclose(in));data[n]=0;name=strstr(path,"__english__");CHECK(name);name+=11;snprintf(logical,sizeof(logical),"localizedstrings/english/%s",name);context(logical,1);cur=data;while(next(&cur,buf))if(buf[0])CHECK(!line(buf));CHECK(get32(owner));original_files++;free(data);}CHECK(!fclose(f)&&original_files==57&&entry_count==se.entries.size);check_tree(&se.entries);for(i=0;i<entry_count;i++){const char*a=get(entries[i].key,0),*b=get(entries[i].key,1);CHECK(a&&b&&FS_StringEdGet(entries[i].key,0)&&FS_StringEdGet(entries[i].key,1)&&!strcmp(a,FS_StringEdGet(entries[i].key,0))&&!strcmp(b,FS_StringEdGet(entries[i].key,1))&&getflags(entries[i].key)==FS_StringEdFlags(entries[i].key));CHECK(a&&b&&b[0]=='['&&b[strlen(b)-1]==']');hash(entries[i].key);hash(a);hash(b);}printf("PASS STORAGE groups=%u original_files=%u catalog_entries=%u digest=%016llx maps=BOUNDED_HOST string_ownership=HOST native_domain_mutations=ACTUAL C_catalog_equivalence=PASS red_black=PASS\n",groups2,original_files,entry_count,(unsigned long long)digest);reset(0);release_string((Str*)(owner+4));release_string((Str*)(owner+0x20));release_string((Str*)(owner+0x3c));release_string((Str*)(owner+0x58));release_string((Str*)(image+0x1001188));release_string((Str*)(image+0x10011a8));return 0;}
