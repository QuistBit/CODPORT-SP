#include <assert.h>
#include <stddef.h>
#include "g_local.h"
static byte stream[8192];
static int end,pos;
static gentity_t pool[6];
void trap_FS_Read(void *out,int n,fileHandle_t f) {
    assert(f==1 && n>=0 && pos+n<=end);
    memcpy(out,stream+pos,n);pos+=n;
}
#define g_entities pool
#define G_Error(...) abort()
#define ReadField restore
#include "records.inc"
int verify_record(const playerState_t *ps){
    gclient_t sample,got,expected;
    byte tmp[sizeof(sample)];
    int width,old,raw,n,hook=4;
    assert(sizeof(*ps)==1568 && sizeof(sample)==2272 && offsetof(gclient_t,noclip)==1828);
    memset(&sample,0,sizeof(sample));sample.ps=*ps;
    for(n=sizeof(*ps);n<sizeof(sample);n++)((byte*)&sample)[n]=(byte)(n*23);
    memcpy(&sample.hook,&hook,sizeof(hook));
    assert(!C1ClientSize(2247) && !C1ClientSize(2260) && !C1ClientSize(0));
    for(old=0;old<=2;old++)for(raw=0;raw<=1;raw++){
        expected=sample;
        expected.hook=pool+4;
        width=old==2?2248:old==1?2264:2272;
        if(old){
            int prefix=width-704;
            if(old==2){expected.ps.cod1LinkMode=0;VectorClear(expected.ps.cod1LinkAngles);}
            expected.ps.cod1PronePitchValid=0;
            expected.ps.cod1ProneYaw=expected.ps.cod1ProneBodyPitch=0;
            memcpy(tmp,&sample,prefix);
            memcpy(tmp+prefix,&sample.pers,704);
            assert(!memcmp(tmp+prefix+384,&hook,4));
        }else memcpy(tmp,&sample,width);
        if(raw){
            ver=10;memcpy(stream,tmp,width);end=width;
        }else{
            ver=18;
            n=G_Save_Encode(tmp,stream+4,width,sizeof(stream)-4);
            memcpy(stream,&n,sizeof(n));end=n+4;
        }
        pos=0;memset(&got,0x63,sizeof(got));
        ReadClient(1,&got,width);
        assert(pos==end && !memcmp(&got,&expected,sizeof(got)));
    }
    return 6;
}
