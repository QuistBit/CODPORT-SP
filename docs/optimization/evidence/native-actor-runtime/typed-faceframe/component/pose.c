#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef struct { unsigned slot,generation; } GscEntityRef;
typedef struct { unsigned count,source[60];float weight[60],phase[60],controller[6]; } c1asp14Packet_t;
typedef struct { unsigned count,leaves,resource[60]; struct {unsigned ordinal;} node[60]; } c1asp14Decoded_t;
typedef struct { int ok; c1asp14Packet_t packet; } C1SourcePoseResult;
typedef struct {struct {int scripted;} frame;struct {int tick;} saved;int *tree,*actor;uint64_t epoch;} C1FaceFrameCall;
static int actor,tree,refused,callbacks,leaves,collects,scans,tag;
static C1FaceFrameCall call={{1},{100},&tree,&actor,8};
static uint64_t cod1EntityEpoch=8;
static struct { uint64_t revision;void*root,*body; } cod1JumperResources={2};
static unsigned c1asp14Source[]={5};static char* c1asp14Name[]={"leaf"};
static struct {char*name;} cod1GenericNames[6]={{0},{0},{0},{0},{0},{"leaf"}};
static int ActorGoalBuffers(const void*a,size_t n,void*b,size_t z,void*c,size_t v){++scans;return a&&n&&b&&z&&!c&&!v;}
static int ActorGenericPrivate(const void*p,size_t n){++scans;assert(p&&n);return 0;}
static int current(void*ctx){++callbacks;assert(ctx==&tag);return callbacks!=refused;}
static C1FaceFrameCall *ActorFaceFrameRead(const GscEntityRef *r,int now,int(*cb)(void*),void*ctx){return r&&r->generation==9&&now==100&&cb(ctx)?&call:NULL;}
static C1FaceFrameCall *ActorFaceFrameReadValue(GscEntityRef r,int now,int(*cb)(void*),void*ctx){return ActorFaceFrameRead(&r,now,cb,ctx);}
static int ActorFaceFrameReadCurrent(C1FaceFrameCall*c){assert(c==&call);return current(&tag);}
static void ActorFaceFrameLeave(C1FaceFrameCall*c){assert(c==&call);++leaves;}
static uint64_t ActorProfileStart31(void){return 0;}
static void ActorProfileFinish31(int k,uint64_t start,uint64_t epoch,int now,unsigned owner,int ok,int b,unsigned n,unsigned l,unsigned ladder){(void)k;(void)start;(void)epoch;(void)now;(void)owner;(void)ok;(void)b;(void)n;(void)l;(void)ladder;}
static int TrainingJumperAllocation(const GscEntityRef*r){return r->slot==8;}
static int ActorFaceFrameClosure(int *r){return r==&tree;}
static int ActorLocomotionClosure(int *r){return r==&tree;}
static int ActorSourcePoseCollect(int *r,c1asp14Packet_t*p,c1asp14Decoded_t*d){
    assert(r==&tree);++collects;memset(p,0,sizeof(*p));memset(d,0,sizeof(*d));
    p->count=2;p->source[1]=5;p->phase[1]=.125f;p->weight[1]=.75f;d->count=2;d->leaves=1;return 1;
}
static int ActorJumperReady(uint64_t epoch){return epoch==8;}
static int ActorJumperValid(void*r,void*b){return r==b;}
static int ActorLocomotionBody(unsigned o){return o==5;}
static int ActorLocomotionRoot(unsigned o){return o==5;}
static int ActorPronePosePacket(int*a,int now,float*s){assert(a==&actor&&now==100);s[2]=2.5f;return 1;}
static unsigned C1AP31_Ladder(unsigned ordinal){return ordinal==428;}
#include "old-pose.inc"
#include "new-pose.inc"
int main(void){
    for(unsigned slot=7;slot<=8;++slot)for(int fail=0;fail<=2;++fail){
        GscEntityRef ref={slot,9};c1asp14Packet_t legacy;memset(&legacy,0xa5,sizeof(legacy));
        c1asp14Packet_t saved=legacy;
        callbacks=leaves=collects=scans=0;refused=fail;
        int ok=OldPose(&ref,100,&legacy,current,&tag);
        int calls=callbacks,free_calls=leaves,sample_calls=collects;
        assert(scans==2 && calls==(fail==1?1:2));
        callbacks=leaves=collects=scans=0;
        C1SourcePoseResult typed=NewPose(ref,100,current,&tag);
        assert(!scans && calls==callbacks && leaves==free_calls && collects==sample_calls);
        assert(typed.ok==ok && ok==(fail==0));
        if(ok)assert(!memcmp(&legacy,&typed.packet,sizeof(legacy)));
        else assert(!memcmp(&legacy,&saved,sizeof(saved)));
    }
    puts("Source pose: entire 748-byte packet, both ordinary and traversal owners, refusals at both callbacks passed");
    return 0;
}
