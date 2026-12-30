/* Actual production inline parser only; no GAME/VM/world state. */
#include "g_cod1_declaration_trees.h"
#include "gsc_declaration_trees_build.h"
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
_Static_assert(sizeof(void*)==4&&sizeof(GscMapAnimationNames)==516,"actual x86 public names type");
static const char*const cases[]={"empty_cap1","empty_cap514","single_generic","single_digit","single63","single64_refused","two_names","eight_short","max511_cap512","max511_cap514","ninth_refused","duplicate_adjacent","duplicate_nonadjacent","leading_comma","trailing_comma","double_comma","uppercase","hyphen","slash","dot","space","tab","non_ascii","capacity0","capacity515","null_raw","null_out","unterminated514","max511_cap511_refused","oversize512","oversize513","raw_out_overlap"};
static void check(int ok,const char*why){if(!ok){fprintf(stderr,"DT_CHECK %s\n",why);exit(1);}}
static void maximum(char*raw){int i,j;size_t n=0;for(i=0;i<8;i++){if(i)raw[n++]=',';for(j=0;j<63;j++)raw[n++]=(char)('a'+i);}raw[n]=0;check(n==511,"independent exact maximum511");}
static void group(int k){char raw[520]={0},before[520];GscMapAnimationNames out,old,zero;char*input=raw;GscMapAnimationNames*output=&out;size_t cap=514,n,i,j;int ok,unchanged,input_same,all_zero,zero_tail=1;
 memset(&out,0xa5,sizeof(out));memset(&zero,0,sizeof(zero));strcpy(raw,"generic_human");
 if(k==0||k==1)raw[0]=0;if(k==0)cap=1;if(k==3)strcpy(raw,"7");
 if(k==4||k==5){memset(raw,'a',k==4?63:64);raw[k==4?63:64]=0;}
 if(k==6)strcpy(raw,"generic_human,mg42");if(k==7)strcpy(raw,"a,b,c,d,e,f,g,h");
 if(k==8||k==9||k==28||k==29||k==30){maximum(raw);if(k==8)cap=512;if(k==28)cap=511;if(k==29||k==30){raw[511]='x';raw[512]=0;if(k==30){raw[512]='x';raw[513]=0;}}}
 if(k==10)strcpy(raw,"a,b,c,d,e,f,g,h,i");if(k==11)strcpy(raw,"a,a");if(k==12)strcpy(raw,"a,b,c,d,e,f,g,a");if(k==13)strcpy(raw,",a");if(k==14)strcpy(raw,"a,");if(k==15)strcpy(raw,"a,,b");
 if(k==16)strcpy(raw,"Generic_human");if(k==17)strcpy(raw,"a-b");if(k==18)strcpy(raw,"a/b");if(k==19)strcpy(raw,"a.b");if(k==20)strcpy(raw,"a b");if(k==21)strcpy(raw,"a\tb");if(k==22){raw[0]=(char)0xe9;raw[1]=0;}
 if(k==23)cap=0;if(k==24)cap=515;if(k==25)input=NULL;if(k==26)output=NULL;if(k==27){memset(raw,'a',514);raw[514]=0;}
 if(k==31){strcpy(out.names[0],"generic_human");input=out.names[0];cap=64;}
 old=out;n=cap;if(input)memcpy(before,input,n);ok=C1DT45_Parse(input,cap,output);check(ok==0||ok==1,"strict boolean parser result");check(!ok||(output&&out.count<=8),"bounded successful public output");
 unchanged=!output||!memcmp(&out,&old,sizeof(out));input_same=!input||!memcmp(input,before,n);all_zero=output&&!memcmp(&out,&zero,sizeof(out));
 if(ok){for(i=0;i<8;i++){size_t start=0;if(i<out.count){const char*end=memchr(out.names[i],0,64);check(end!=NULL,"bounded accepted name");start=(size_t)(end-out.names[i]);}for(j=start;j<64;j++)if(out.names[i][j])zero_tail=0;}}else zero_tail=0;
 printf("DT_CASE {\"schema\":1,\"case\":%d,\"name\":\"%s\",\"capacity\":%u,\"accepted\":%d,\"output_checked\":%s,\"output_unchanged\":%s,\"input_checked\":%s,\"input_unchanged\":%s,\"all_zero\":%s,\"zero_tail\":%s,\"count\":%d,\"names\":[",k,cases[k],(unsigned)cap,ok,output?"true":"false",unchanged?"true":"false",input?"true":"false",input_same?"true":"false",all_zero?"true":"false",zero_tail?"true":"false",ok?(int)out.count:-1);
 if(ok)for(i=0;i<out.count;i++)printf("%s\"%s\"",i?",":"",out.names[i]);printf("]}\n");
}
int main(int argc,char**argv){int i;if(argc!=2||strcmp(argv[1],"run"))return 2;printf("DT_SOURCE {\"schema\":1,\"build_id\":\"%s\",\"configuration\":\"%s\",\"pointer_bytes\":%u,\"MAX_RAW\":%u,\"READ_CAPACITY\":%u,\"GameInit_calls\":0,\"Game_or_Actor_authority\":false}\n",DT_BUILD_ID,DT_CONFIGURATION,(unsigned)sizeof(void*),(unsigned)C1DT45_MAX_RAW,(unsigned)C1DT45_READ_CAPACITY);for(i=0;i<32;i++)group(i);printf("DT_RESULT {\"schema\":1,\"status\":\"passed\",\"groups\":32,\"GAME_world_claim\":false,\"production_speed_claim\":false}\n");return 0;}
