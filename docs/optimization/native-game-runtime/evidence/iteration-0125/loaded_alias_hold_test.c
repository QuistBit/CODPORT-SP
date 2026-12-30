/* Actual strict production parser on pinned original CSV. This reproduces a
 * real missing loaded master/slave consumer, not native playback acceptance. */
#include "bg_cod1_script_sound.h"
#include <stdio.h>
int main(int argc,char**argv){FILE*f;char*data;long size;int i,k,cases=0;Cod1SSPlan out,before;Cod1SSDiagnostic diag;const char*maps[]={"training","pavlov"};const char*aliases[]={"weap_mg42_loop","weap_mg42_cooldown"};
 if(argc!=2)return 2;f=fopen(argv[1],"rb");if(!f||fseek(f,0,SEEK_END)||(size=ftell(f))<=0||size>COD1_SS_TABLE_BYTES||fseek(f,0,SEEK_SET))return 3;
 data=malloc((size_t)size);if(!data||fread(data,1,(size_t)size,f)!=(size_t)size||fclose(f))return 4;
 for(i=0;i<2;i++)for(k=0;k<2;k++){int status;memset(&out,0xa5,sizeof(out));before=out;memset(&diag,0,sizeof(diag));
  status=k?Cod1ScriptSoundParseTable(data,(size_t)size,aliases[k],maps[i],&out,&diag):Cod1LoopSoundParseTable(data,(size_t)size,aliases[k],maps[i],&out,&diag);
  if(status!=COD1_SS_RESOURCE_HELD||diag.reason!=COD1_SS_REASON_UNSUPPORTED||diag.line!=(unsigned)(537+2*k+i)||memcmp(&out,&before,sizeof(out))){fprintf(stderr,"parser boundary map=%d alias=%d status=%d reason=%d line=%u\n",i,k,status,diag.reason,diag.line);return 5;}cases++;
 }
 free(data);printf("LOADED_ALIAS_HOLD_RESULT cases=%d passed original_CSV=1 native_playback=0\n",cases);return 0;
}
