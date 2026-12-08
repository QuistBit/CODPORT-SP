#include <windows.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <ctype.h>
#include <stdarg.h>
#include "game/q_shared.h"
#define CHECK(x) ((x)?(void)0:(fprintf(stderr,"FAIL %d %s\n",__LINE__,#x),ExitProcess(3)))
void QDECL Com_Printf(const char*fmt,...){CHECK(fmt);}
void QDECL Com_Error(int code,const char*fmt,...){(void)code;(void)fmt;CHECK(0);}
static unsigned char *image,*native_match,*native_escape,*native_comment,*native_line,*native_value,*native_grammar,*native_file,*native_overlay,*native_probe;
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
static void __stdcall reference(unsigned char*owner,const char*v){refs++;CHECK(strlen(v)<sizeof(last_ref));strcpy(last_ref,v);hash("REFERENCE");hash(v);assign((Str*)(owner+4),v,(unsigned)strlen(v));}
static void flag(const char*v,unsigned char*owner,const char*ref){CHECK(owner&&ref);flags++;hash("FLAG");hash(v);hash(ref);}
__declspec(naked)static void native_flag(void){__asm{push dword ptr[esp+8]
 push dword ptr[esp+8]
 push ecx
 call flag
 add esp,12
 ret 8}}
static void language(const char*ref,unsigned char*owner,const char*v,int english){CHECK(owner&&ref&&(english==0||english==1));values++;english_values+=(unsigned)english;CHECK(strlen(v)<sizeof(last_value));strcpy(last_value,v);hash("LANG");hash(ref);hash(v);hash(english?"fallback":"selected");if(real_resource){char*cur=(char*)active_line+5;char ui[MAX_TOKEN_CHARS];while(*cur&&*cur!=32&&*cur!=9)cur++;CoD_UIReadLanguageValue(&cur,ui,sizeof(ui));if(strstr(active_line,"\\n"))real_escape_values++;if(strcmp(ui,v))real_UI_mismatches++;}}
__declspec(naked)static void native_language(void){__asm{push dword ptr[esp+12]
 push dword ptr[esp+12]
 push dword ptr[esp+12]
 push ecx
 call language
 add esp,16
 ret 12}}
static unsigned char owner_storage[176];static unsigned char*owner=owner_storage;static void reset(const char*);
static unsigned reads,frees,driver_groups;static const char*authored_file;
static int read_file(const char*path,void**out){FILE*f;long n;reads++;*out=NULL;if(authored_file){if(strcmp(path,"case.str"))return-1;n=(long)strlen(authored_file);if(!n)return 0;*out=_strdup(authored_file);CHECK(*out);return(int)n;}f=fopen(path,"rb");if(!f)return-1;CHECK(!fseek(f,0,SEEK_END));n=ftell(f);CHECK(n>=0&&n<1000000&&!fseek(f,0,SEEK_SET));if(n){*out=malloc((size_t)n+1);CHECK(*out&&fread(*out,1,(size_t)n,f)==(size_t)n);((char*)*out)[n]=0;}CHECK(!fclose(f));return(int)n;}
static void free_file(void*p){CHECK(p);frees++;free(p);}
static void init_file(void*ctx,const char*path,int mode){CHECK(ctx==owner&&path&&(mode==0||mode==1));reset("english");}
__declspec(naked)static void native_init(void){__asm{push dword ptr[esp+4]
 push ecx
 push esi
 call init_file
 add esp,12
 ret 4}}
__declspec(naked)static void grammar_tap(void){__asm{push eax
 mov eax,dword ptr[esp+8]
 mov active_line,eax
 pop eax
 jmp native_grammar}}
static uintptr_t external(unsigned a){switch(a){case 0x423430:return(uintptr_t)read_file;case 0x4236d0:return(uintptr_t)free_file;case 0x4a0030:return(uintptr_t)native_init;case 0x4a0880:return(uintptr_t)grammar_tap;case 0x51ccb0:return(uintptr_t)strrchr;case 0x51aa00:return(uintptr_t)strncpy;case 0x51ac60:return(uintptr_t)strstr;case 0x51c7b0:return(uintptr_t)strchr;case 0x51b159:return(uintptr_t)isspace;case 0x52abd8:return(uintptr_t)_strnicmp;case 0x52ab6f:return(uintptr_t)_stricmp;case 0x51a945:return(uintptr_t)atoi;case 0x52c900:return(uintptr_t)_strupr;case 0x51d2f0:return(uintptr_t)strtok;case 0x48d4e0:return(uintptr_t)native_assign;case 0x48d580:return(uintptr_t)native_erase;case 0x4a2440:return(uintptr_t)native_find;case 0x51d97c:return(uintptr_t)atexit_leaf;case 0x440940:return(uintptr_t)format;case 0x523cd9:return(uintptr_t)cookie;case 0x4a0ba0:return(uintptr_t)reference;case 0x4a06a0:return(uintptr_t)native_flag;case 0x4a0e70:return(uintptr_t)native_language;default:fprintf(stderr,"unbound %x\n",a);CHECK(0);return 0;}}
/* GENERATED_NATIVE_LOADER */
static int next_line(char**p,char*dest,unsigned char*owner){int result;__asm{push ebx
 push owner
 mov eax,p
 mov ebx,dest
 call native_line
 mov result,eax
 pop ebx}return result;}
static const char*parse_line(char*line,unsigned char*owner){const char*result;active_line=line;__asm{push ebx
 push line
 mov ebx,owner
 call native_grammar
 mov result,eax
 pop ebx}return result;}
static const char*file_driver(const char*path,int mode,int optional){const char*result;__asm{push ebx
 push optional
 push mode
 mov ecx,path
 call native_file
 add esp,8
 mov result,eax
 pop ebx}return result;}
static const char*overlay_driver(const char*path,int mode){const char*result;__asm{push ebx
 mov ecx,path
 mov ebx,mode
 call native_overlay
 mov result,eax
 pop ebx}return result;}
static void admission(const char*src,int expected){unsigned before=frees;authored_file=src;CHECK(!!file_driver("case.str",1,0)==expected);CHECK(frees-before==!!src[0]);driver_groups++;}

static void reset(const char*selected){assign((Str*)(owner+4),"",0);assign((Str*)(owner+0x58),selected,(unsigned)strlen(selected));put32(owner,0);put32(owner+0x74,!_stricmp(selected,"english"));last_value[0]=last_ref[0]=0;}
static void authored(const char*source,int expect_error,int expect_end,const char*expected_value){char*data=_strdup(source),*cursor=data,line[16384];const char*error=NULL;unsigned old=values;CHECK(data);reset("english");while(next_line(&cursor,line,owner)){lines++;if(line[0]&&(error=parse_line(line,owner)))break;}CHECK(!!error==expect_error&&(int)get32(owner)==expect_end);if(expected_value){CHECK(values>old&&!strcmp(last_value,expected_value));}groups++;free(data);}
/* GENERATED_UI_VALUE */
int main(int argc,char**argv){FILE*f;char path[2048],uivalue[MAX_TOKEN_CHARS];unsigned i;CHECK(argc==3&&sizeof(Str)==28);load_original(argv[1]);owner=image+0xff9e90;memset(owner,0,176);memset(image+0x1001188,0,28);put32(image+0x10011a0,15);put32(image+0x10011a4,0);memset(image+0x10011a8,0,28);put32(image+0x10011c0,15);put32(image+0x10011c4,0);authored("VERSION 1\nREFERENCE A\nLANG_ENGLISH \"one\\ntwo\"\nENDMARKER\n",0,1,"one\ntwo");authored("VERSION 2\n",1,0,NULL);authored("UNKNOWN x\n",1,0,NULL);authored("LANG_ENGLISH \"orphan\"\n",1,0,NULL);authored("FLAGS test\n",1,0,NULL);authored("CONFIG x\nFILENOTES \"\"\nNOTES x\nREFERENCE \"A\"\nFLAGS one two\nLANG_ENGLISH \"a // b\" //tail\nENDMARKER",0,1,"a // b");authored("REFERENCE a\r\nLANG_ENGLISH \"quoted \"middle\" end\"\r\nENDMARKER",0,1,"quoted \"middle\" end");authored("REFERENCE A\nLANG_ENGLISH \"\"\nENDMARKER",0,1,"");authored("REFERENCE A\nLANG_ENGLISH \"abc\"   \t\nENDMARKER",0,1,"abc");authored("REFERENCE A\nLANG_ENGLISH #same\nENDMARKER",0,1,"#same");authored("REFERENCE A\nLANG_ENGLISH \"text\"\n",0,0,"text");authored("  VERSION 1\n",1,0,NULL);authored("//comment\n\r\nVERSION 1\nENDMARKER\n",0,1,NULL);reset("french");{char r[]="REFERENCE A",a[]="LANG_ENGLISH \"base\"",b[]="LANG_FRENCH \"traduit\"",c[]="LANG_GERMAN \"bad\"";unsigned old=english_values;CHECK(!parse_line(r,owner)&&!parse_line(a,owner)&&english_values==old+1&&!strcmp(last_value,"base"));CHECK(!parse_line(b,owner)&&english_values==old+1&&!strcmp(last_value,"traduit"));CHECK(parse_line(c,owner));groups++;}reset("english");{char v[]=" \"one\\ntwo\"";char*p=v;CoD_UIReadLanguageValue(&p,uivalue,sizeof(uivalue));CHECK(!strcmp(uivalue,"one\\ntwo"));CHECK(strcmp(uivalue,"one\ntwo"));ui_mismatches++;}admission("VERSION 1\nENDMARKER\n",0);admission("VERSION 1\n",1);admission("VERSION 2\nENDMARKER\n",1);admission("",1);CHECK(file_driver("case.ste",1,1)==NULL&&file_driver("case.ste",1,0)!=NULL);driver_groups++;authored_file="VERSION 1\nENDMARKER\n";{unsigned old=reads,fr=frees;CHECK(!overlay_driver("case.str",1)&&reads-old==2&&frees-fr==1);}driver_groups++;authored_file="VERSION 2\n";{unsigned old=reads,fr=frees;CHECK(overlay_driver("case.str",1)&&reads-old==1&&frees-fr==1);}driver_groups++;authored_file=NULL;real_resource=1;f=fopen(argv[2],"r");CHECK(f);while(fgets(path,sizeof(path),f)){const char*error;path[strcspn(path,"\r\n")]=0;CHECK(path[0]);error=file_driver(path,1,0);if(error)errors++;if(!get32(owner))missing_end++;CHECK(!error&&get32(owner));files++;}CHECK(!fclose(f)&&files==57&&real_UI_mismatches&&real_escape_values&&atexits==2);for(i=0;i<2;i++){Str*s=(Str*)(image+(i?0x10011a8:0x1001188));if(s->capacity>=16)free(s->u.heap);}if(((Str*)(owner+4))->capacity>=16)free(((Str*)(owner+4))->u.heap);if(((Str*)(owner+0x58))->capacity>=16)free(((Str*)(owner+0x58))->u.heap);printf("PASS STRINGED authored_groups=%u file_admission_groups=%u original_files=%u lines=%u refs=%u values=%u flags=%u fallback_values=%u errors=%u missing_end=%u UI_escape_mismatch=%u original_UI_value_mismatches=%u original_escape_values=%u trace_digest=%016llx atexit_recorded=%u catalog_storage=RECORDED_ONLY\n",groups,driver_groups,files,lines,refs,values,flags,english_values,errors,missing_end,ui_mismatches,real_UI_mismatches,real_escape_values,(unsigned long long)digest,atexits);return 0;}
