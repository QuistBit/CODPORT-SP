"""Exercise registered actor topology reuse with synthetic v14 data on MSVC x86."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
COMMON = ROOT / 'src/qcommon'


def reference(text):
    # Compile a second copy of the complete pose computation with unconditional
    # topology construction. Keep the x86 control-word scope in both copies.
    body = text[text.index('static C1AB14_NOINLINE int C1AD14_BuildInner'):text.rindex('#endif')]
    start = body.index(' if(C1AD14_RecordedTopology(r))')
    end = body.index(' memset(&pose,0,sizeof(pose));', start)
    body = (body[:start] + ' if(C1DT_Build(inputs,r->assembly->count,&topology)!=C1DT_OK||'
            'memcmp(&topology,&r->assembly->topology,sizeof(topology)))return 0;' + body[end:])
    body = body.replace('const c1dtTopology_t *selected;', '').replace('selected->bones', 'topology.bones')
    return body.replace('C1AD14_Build', 'reference_build')


CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include "cod1_actor_dobj_pose14.h"

@REFERENCE@

static unsigned comparisons, rejected, changed, tracked, longName;
static c1aw14Pose_t actual, expected, empty;
static c1ab14Accumulator_t channels[128];

static c1ad14Resource_t *assemble(unsigned count, unsigned bones, unsigned anchor) {
    static unsigned char models[8][128], parts[8][24000];
    c1at14Input_t in[8]={0};
    c1ad14Resource_t *resource=NULL;
    unsigned i,j;
    assert(count>=1 && count<=8 && bones>=4*count && bones<128 && anchor<bones-(count-1)*4);
    for (i=0;i<count;++i) {
        unsigned n=i ? 4 : bones-(count-1)*4;
        unsigned char *m=models[i], *p=parts[i];
        memset(m,0,128);
        memset(p,0,24000);
        *m=14;m+=26; m+=4;memcpy(m,"rig",4);m+=4;m+=10+8;*m=1;m+=2;memcpy(m,"mat",4);m+=4;
        *p=14;p+=2;*p=(unsigned char)(n-1);p+=2;*p=1;p+=2;
        for (j=1;j<n;++j) {
            float x=(float)j*.01f;
            *p++=(unsigned char)(j-1);
            memcpy(p,&x,4);p+=18;
        }
        for (j=0;j<n;++j) {
            if (!j) strcpy((char*)p,"root");
            else if (!i && j==anchor) strcpy((char*)p,"attach");
            else if (!i && j==1 && longName) {memset(p,'x',longName);p[longName]=0;}
            else sprintf((char*)p,"bone_%u_%u",i,j);
            p+=strlen((char*)p)+1+24;
        }
        if (i%2) p+=n;
        in[i].modelName="body";
        in[i].partsName="rig";
        in[i].tag=(i && i==count-1)?"attach":"";
        in[i].model=models[i];in[i].modelBytes=m-models[i];
        in[i].parts=parts[i];in[i].partsBytes=p-parts[i];
    }
    assert(C1AD14_Create(in,count,&resource));
    assert(resource && resource->assembly->topology.boneCount==bones);
    return resource;
}

static int verify(c1ad14Resource_t *r,int registered) {
    const unsigned bones=r->assembly->topology.boneCount;
    int a,b;
    assert(C1AD14_RecordedTopology(r)==registered);
    memset(&empty,0x39,sizeof(empty));
    expected=actual=empty;
    a=reference_build(r,channels,bones,&expected);
    b=C1AD14_Build(r,channels,bones,&actual);
    assert(a==b && !memcmp(&actual,&expected,sizeof(actual)));
    if (!a) {assert(!memcmp(&actual,&empty,sizeof(actual)));++rejected;}
    ++comparisons;
    if (registered)++tracked;
    return a;
}

static void flip(c1ad14Resource_t *r,void *address,unsigned bit,int result) {
    unsigned char *v=address;
    *v^=(unsigned char)bit;
    int ok=verify(r,0);
    if(result>=0)assert(ok==result);
    *v^=(unsigned char)bit;
    ++changed;
}

static void test(unsigned count,unsigned bones) {
    c1ad14Resource_t *r=assemble(count,bones,3);
    c1at14Resource_t *a=r->assembly;
    c1mrSkeleton_t *s=&a->part[0].skeleton;
    unsigned i,j;
    memset(channels,0,sizeof(channels));
    assert(verify(r,1));
    for (i=0;i<bones;++i) {
        channels[i].weight=1;
        channels[i].q[3]=1;
        channels[i].t[1]=(float)i*.001f;
    }
    assert(verify(r,1));
    for (i=0;i<count;++i) {
        c1mrResource_t *part=&a->part[i];
        c1mrSkeleton_t *row=&part->skeleton;
        flip(r,part->modelName,'b',0);
        flip(r,part->partsName,'r',0);
        flip(r,part->modelName,32,1);
        flip(r,part->partsName,32,1);
        flip(r,&row->rootCount,1,0);
        flip(r,&row->boneCount,128,0);
        flip(r,&row->hasClassification,1,0);
        flip(r,a->tag[i],32,i==0);
        flip(r,a->tag[i]+127,1,1);
        for (j=0;j<row->boneCount;++j) {
            flip(r,row->boneName[j],32,-1);
            flip(r,row->boneName[j]+31,1,1);
            flip(r,&row->parent[j],1,0);
        }
    }
    /* Every output byte matters, including padding and unused rows. */
    if(count==5) {
        for(i=0;i<sizeof(a->topology);++i)
            flip(r,(unsigned char*)&a->topology+i,1,0);
        for(i=0;i<32;++i)flip(r,s->boneName[0]+i,1,-1);
    }
    /* A valid parent relink with a new topology must use the rebuilt path. */
    s->parent[3]=0;
    assert(!verify(r,0));
    a->topology.bones[3].parentBone=0;
    assert(verify(r,0));
    s->parent[3]=2;
    a->topology.bones[3].parentBone=2;
    assert(verify(r,1));
    /* Moves, raw binds and validation still run on a topology match. */
    memset(channels,0,sizeof(channels));
    assert(verify(r,1));
    float prev=actual.matrix[2][12];
    r->raw[0]->source.local[2].p[0]+=1;
    assert(verify(r,1) && actual.matrix[2][12]>prev);
    r->raw[0]->magic^=1;
    assert(!verify(r,1));
    r->raw[0]->magic^=1;
    channels[1].weight=-1;
    assert(!verify(r,1));
    channels[1].weight=0;
    memset(s->boneName[1],'a',128);
    assert(!verify(r,0));
    C1AD14_Free(r);
}

int main(void) {
    assert(sizeof(void*)==4);
    test(1,10);test(2,8);test(5,113);test(8,127);test(5,113);
    c1ad14Resource_t *r=assemble(5,113,80),*again=assemble(5,113,80);
    c1at14Resource_t *a=r->assembly;
    assert(verify(r,1) && verify(again,1));
    r->assembly=again->assembly;
    assert(verify(r,0));
    r->assembly=a;
    C1AD14_Free(again);
    assert(verify(r,1));
    memset(&r->registered,0,sizeof(r->registered));
    assert(verify(r,0));
    C1AD14_Free(r);
    for (unsigned len=31;len<=127;++len) {
        longName=len;
        r=assemble(2,8,3);
        assert(verify(r,len==31));
        if(len==31){
            r->assembly->part[0].skeleton.boneName[1][31]='x';
            assert(verify(r,0));
            memset(r->assembly->part[0].skeleton.boneName[1],'x',128);
            assert(!verify(r,0));
        }
        C1AD14_Free(r);
    }
    printf("PASS registered topology comparisons=%u rejected=%u edited=%u tracked=%u pose=%u record=%u asm=%u\n",
           comparisons,rejected,changed,tracked,(unsigned)sizeof(actual),(unsigned)sizeof(c1ad14TopologyRecord_t),
           (unsigned)sizeof(c1at14Resource_t));
    return 0;
}
"""


def run(d, source, asan):
    (d / 'registration.c').write_text(source, encoding='utf-8')
    flags = ['/fsanitize=address', '/Od'] if asan else ['/O2']
    subprocess.run(['cl', '/nologo', '/std:c11', '/MD', '/Gy', '/Gw', '/D_CRT_SECURE_NO_WARNINGS',
                    '/I', COMMON, *flags, 'registration.c', '/link', '/opt:ref', '/incremental:no',
                    '/stack:8388608'], cwd=d, check=True)
    subprocess.run([d / 'registration.exe'], cwd=d, check=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--asan', action='store_true')
    args = parser.parse_args()
    baseline = reference((COMMON / 'cod1_actor_dobj_pose14.h').read_text('utf-8'))
    with tempfile.TemporaryDirectory() as work:
        run(Path(work), CHECK.replace('@REFERENCE@', baseline), args.asan)
