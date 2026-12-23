"""Test the linked-map animation metadata bank with real version 14 clips."""
import argparse
from pathlib import Path
import struct
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include "tools/source-revisions/campaign/src/game/cod1_gsc/gsc_fixture.h"
#include "src/game/bg_cod1_vehicle14.h"
#include "samples.h"
typedef struct TestSession {int running;} GscSession;
typedef int fileHandle_t;
static GscSession session={1},*gscTestSession=&session;
static uint64_t gscTestId=17,gscTestMapEpoch=19,program=23;
static struct {int time;}level={1000};
static int opened,closed,reads,mode,calls,when,invalid,inuse,allocs;
enum {FS_READ=0, LEAVES=24};
static GscAnimationLengthRequest bindings[LEAVES];
static int GscVehicleMapCurrent(uint64_t e){return e==19&&!invalid;}
static int GscTestModuleReadCurrent(void){return !invalid;}
static uint64_t G_Cod1EntityMapEpoch(void){return gscTestMapEpoch;}
static uint64_t gsc_session_prepared_program_identity(GscSession*s,uint64_t id){
    return s==&session&&id==17?program:0;
}
static int gsc_session_is_running(GscSession*s,uint64_t id){return s==&session&&id==17&&s->running;}
static int gsc_session_map_animation_metadata_request(GscSession*s,uint64_t id,
                                                     unsigned i,GscAnimationLengthRequest*q){
    if(s!=&session||id!=17)return -1;
    if(i>=LEAVES)return 0;
    *q=bindings[i];return 1;
}
static void G_Printf(const char*fmt,...){(void)fmt;}
static void GscTestError(char*out,size_t cap,const char*why){if(cap)snprintf(out,cap,"%s",why);}
static unsigned char root_only[sizeof(clips[0])-10];
static int trap_FS_FOpenFile(const char*path,fileHandle_t*f,int mode){
    int i=-1;
    assert(!inuse&&mode==FS_READ&&sscanf(path,"xanim/synthetic_%d",&i)==1&&i>=0&&i<12);
    opened++;*f=inuse=i+1;return i==0&&root_only[0]?sizeof(root_only):sizeof(clips[0]);
}
static int trap_FS_ReadCount(void*out,int length,int f){
    if(f==1&&root_only[0]){
        assert(f==inuse&&length==sizeof(root_only));
        memcpy(out,root_only,length);reads++;return length;
    }
    assert(f==inuse&&length==sizeof(clips[0]));
    memcpy(out,clips[f-1],length);reads++;
    if(mode==12)((unsigned char*)out)[0]=0;
    if(mode==13)program++;
    return mode==14?length-1:length;
}
static void trap_FS_FCloseFile(int f){assert(f==inuse);closed++;inuse=0;}
#define Com_sprintf snprintf
#define COD1_GSC_VFS_CALLOC(n,size) (allocs++,calloc(n,size))
#define COD1_GSC_VFS_FREE(p) (allocs--,free(p))
#include "tools/source-revisions/campaign/src/game/gsc_host/g_cod1_map_animation_length.inc"
#include "tools/source-revisions/campaign/src/game/gsc_host/g_cod1_map_start_pose.inc"
static GscStartOriginRequest q;
static int current(void*x){
    if(++calls!=when)return 1;
    switch(mode){
        case 1:return 0;
        case 2:level.time++;break;
        case 3:q.origin[1]++;break;
        case 4:gscTestId++;break;
        case 5:session.running=0;break;
        case 6:gscMapLengthBank.rows[0].start.translation[1]++;break;
        case 7:gscMapLengthBank.program++;break;
        case 8:gscMapLengthBank.serial++;break;
        case 9:GscMapLengthReset();break;
        case 10:assert(!GscMapLengthQuery(NULL,NULL,NULL,NULL,0,NULL,NULL));break;
        case 11:invalid=1;break;
        case 15:gscMapLengthBank.rows[0].endTranslation[0]++;break;
    }
    return 1;
}
static void load(void){
    int n=opened;
    mode=invalid=0;level.time=1000;gscTestId=17;session.running=1;program=23;
    assert(GscMapLengthResources(NULL,0));
    assert(opened==n+12&&reads==opened&&closed==opened&&!inuse&&!allocs);
    assert(gscMapLengthBank.count==LEAVES);
}
static void select_clip(int i,int kind){
    memset(&q,0,sizeof(q));
    q.runtime_identity=bindings[i].runtime_identity;q.catalog_identity=31;
    q.ordinal=bindings[i].ordinal;q.query_kind=kind;q.now_ms=50;
    q.origin[0]=10;q.origin[1]=-8;q.origin[2]=16;q.angles[1]=45;
    strcpy(q.tree,bindings[i].tree);strcpy(q.name,bindings[i].name);
    calls=0;when=1;
}
static void refuse(void){
    GscStartOriginReply before={{11,13,17}},out=before;
    assert(!GscMapPoseQuery(NULL,&q,&out,NULL,0,current,NULL)&&!memcmp(&out,&before,sizeof(out)));
    assert(!gscMapLengthBusy);
}
int main(void){
    for(int i=0;i<LEAVES;i++){
        bindings[i].runtime_identity=29;bindings[i].ordinal=1+i%12;
        sprintf(bindings[i].tree,"rig_%d",i/12);
        sprintf(bindings[i].name,"synthetic_%d",i%12);
    }
    load();
    for(int i=0;i<LEAVES;i++){
        int n=i%12;
        GscAnimationLengthReply length;
        assert(GscMapLengthQuery(NULL,bindings+i,&length,NULL,0,current,NULL));
        assert(length.frames==18+n&&length.fps==25+n);
        c1ar14Root_t*root=NULL;c1ar14Sample_t sample;
        assert(C1AR14_Decode(clips[n],sizeof(clips[n]),&root)&&C1AR14_SampleRaw(root,0,&sample));
        C1AR14_Free(root);
        for(int k=1;k<=2;k++){
            GscStartOriginReply expected,out;
            select_clip(i,k);
            assert(C1ASP14_Query(k,q.origin,q.angles,sample.q2,sample.translation,expected.vector));
            assert(GscMapPoseQuery(NULL,&q,&out,NULL,0,current,NULL)&&calls==2);
            assert(!memcmp(&out,&expected,sizeof(out)));
        }
        select_clip(i,1);q.ordinal++;refuse();
        select_clip(i,1);q.runtime_identity++;refuse();
        select_clip(i,1);q.catalog_identity=0;refuse();
        select_clip(i,1);q.flags=1;refuse();
        select_clip(i,1);q.tree[0]='x';refuse();
        select_clip(i,1);q.name[0]='x';refuse();
        select_clip(i,4);refuse();
        {
            GscStartOriginReply out;
            select_clip(i,3);q.angles[1]=0;
            assert(GscMapPoseQuery(NULL,&q,&out,NULL,0,current,NULL)&&calls==2);
            assert(out.vector[0]==4&&out.vector[1]==-2&&out.vector[2]==3);
            select_clip(i,3);q.angles[1]=90;
            assert(GscMapPoseQuery(NULL,&q,&out,NULL,0,current,NULL)&&calls==2);
            assert(fabsf(out.vector[0]-2)<1e-5f&&fabsf(out.vector[1]-4)<1e-5f&&out.vector[2]==3);
        }
    }
    assert(reads==12);
    {
        c1ar14Root_t *delta=NULL;
        GscAnimationLengthReply l;
        GscStartOriginReply pose;
        unsigned char invalid_root[sizeof(root_only)+1]={0};
        unsigned char empty[]={14,0,2,0,0,0,2,30,0,0,0,0,0,0};
        memcpy(root_only,clips[0],sizeof(root_only)-1);root_only[4]=0;
        assert(!C1AR14_Decode(root_only,sizeof(root_only),&delta)&&!delta);
        assert(!C1AR14_DecodeMetadata(empty,sizeof(empty),&delta));
        empty[6]=0;
        assert(!C1AR14_DecodeMetadata(empty,10,&delta));
        for(size_t n=0;n<sizeof(root_only);n++)
            assert(!C1AR14_DecodeMetadata(root_only,n,&delta)&&!delta);
        memcpy(invalid_root,root_only,sizeof(root_only));
        assert(!C1AR14_DecodeMetadata(invalid_root,sizeof(invalid_root),&delta));
        invalid_root[6]=0;
        assert(!C1AR14_DecodeMetadata(invalid_root,sizeof(root_only),&delta));
        assert(C1AR14_DecodeMetadata(root_only,sizeof(root_only),&delta));
        assert(!delta->bones&&delta->rotationKeys==1&&delta->translationKeys==2&&
               delta->prefixBytes==sizeof(root_only)-1&&!delta->noteCount);
        C1AR14_Free(delta);
        load();assert(GscMapLengthQuery(NULL,bindings,&l,NULL,0,current,NULL)&&l.frames==18&&l.fps==25);
        select_clip(0,3);q.angles[1]=0;
        assert(GscMapPoseQuery(NULL,&q,&pose,NULL,0,current,NULL));
        assert(pose.vector[0]==4&&pose.vector[1]==-2&&pose.vector[2]==3);
        root_only[0]=0;
        puts("PASS root-only clip, length, cycle, strict skeleton rejection, truncated and empty channels");
    }
    for(int fault=1;fault<=11;fault++)for(int stage=1;stage<=2;stage++){
        load();select_clip(0,1);mode=fault;when=stage;refuse();
    }
    for(int stage=1;stage<=2;stage++){
        load();select_clip(0,3);mode=15;when=stage;refuse();
    }
    load();select_clip(0,3);gscMapLengthBank.rows[0].sampledEnd=0;refuse();
    for(int m=12;m<=14;m++){
        load();uint64_t serial=gscMapLengthBank.serial;
        mode=m;assert(!GscMapLengthResources(NULL,0));
        assert(!inuse&&!allocs&&opened==closed&&serial==gscMapLengthBank.serial);
    }
    GscMapLengthReset();select_clip(0,2);refuse();
    puts("PASS 24 linked leaves, 12 decodes, 48 start and 48 cycle queries, 168 invalid keys, 24 callback and 3 load failures");
    return 0;
}
"""


def sample(i):
    # Two distinct translation keys. Odd clips have a serialized loop endpoint.
    end = 18 + i
    return (struct.pack("<HHHBHHhHBB6fB", 14, 19+i-(i%2), 1, 2+(i%2), 25+i, 1, i*1000,
                        2, 0, end, 2*i, 3-i, i+1, 2*i+4, 1-i, i+4, 1) + b"root\0" + bytes(5))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/Zi", "/fsanitize=address"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        rows = ["{" + ",".join(map(str, sample(i))) + "}" for i in range(12)]
        (path / "samples.h").write_text(
            "static const unsigned char clips[12][%d]={%s};" % (len(sample(0)), ",".join(rows)),
            encoding="ascii")
        (path / "bank.c").write_text(CHECK, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise",
                        "/D_CRT_SECURE_NO_WARNINGS", "/I", ROOT, "/I", ROOT / "src/game/cod1_gsc",
                        *flags, "bank.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "bank.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
