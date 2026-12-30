"""Verify complete, current table bytes before reusing a campaign sound index. MSVC x86."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT=Path(__file__).resolve().parents[2]
PROFILE=ROOT/'tools/source-revisions/campaign/src'
SRC=ROOT/'src'

BODY=r"""
#include <assert.h>
#include <stdio.h>
#include <fenv.h>
#include "bg_cod1_script_sound.h"
enum { TABLES=6 };
static const size_t sizes[TABLES]={15592,64000,56000,23000,82768,369800};
static Cod1SSAbsentCache56 cache;
static char *allocated[TABLES],*text[TABLES];
static unsigned slotOffset;
typedef struct {unsigned current,expire,read,release,list,exists,missing,at,steps[100];} Trace;
typedef struct {Trace log;Cod1SSPlan plan;Cod1SSDiagnostic diag;int status,error;} Result;
static Result expected,seen;
static void mark(Trace*f,unsigned step){assert(f->at<100);f->steps[f->at++]=step;}
static int current(void*u){Trace*f=u;mark(f,1);++f->current;return f->current!=f->expire;}
static int list(void*u,char *out,size_t cap){
    Trace*f=u;mark(f,2);++f->list;
    assert(cap>42);
    for(int i=0;i<TABLES;++i)snprintf(out+i*6,6,"%d.csv",i);
    return TABLES;
}
static int read_table(void*u,const char*path,char**out,size_t*n){
    Trace*f=u;
    int i=path[13]-'0';
    assert((unsigned)i<TABLES);
    mark(f,10+i);++f->read;*out=text[i];*n=sizes[i];
    return 1;
}
static void release_table(void*u,char*p){
    Trace*f=u;
    assert(p==text[f->release]);
    mark(f,20+f->release);++f->release;
}
static int exists(void*u,const char*path){
    Trace*f=u;
    assert(!strncmp(path,"sound/steps/",12));
    mark(f,30+f->exists);++f->exists;
    return f->exists!=f->missing;
}
static void prepare_data(int active,int offset){
    size_t sum=0;
    for(int i=0;i<TABLES;++i){
        size_t n=sizes[i],pos;
        sum+=n;
        char*p=allocated[i]=malloc(n+offset);assert(p);
        text[i]=p+=offset;
        pos=snprintf(p,n,"name,file,sequence,vol_min,vol_max\n");
        if(i==active){
            slotOffset=(unsigned)pos;
            for(int j=0;j<4;++j)
                pos+=snprintf(p+pos,n-pos,"step,steps/move%d.wav,%d,0.31,0.74\n",j,j);
        }
        while(n-pos>=128){
            memcpy(p+pos,"other,noise.wav,0,",18);
            memset(p+pos+18,' ',109);
            p[pos+127]='\n';
            pos+=128;
        }
        if(pos<n){memset(p+pos,'x',n-pos);p[pos]='#';}
    }
    assert(sum==611160);
}
static void clear_data(void){
    Cod1SS_AbsentReset56(&cache);
    assert(!cache.used && !cache.index_used);
    for(int i=0;i<TABLES;++i){
        free(allocated[i]);allocated[i]=text[i]=NULL;
    }
}
static void resolve(int variant,Result*r,unsigned expire,unsigned missing){
    memset(r,0,sizeof(*r));
    r->log.expire=expire;r->log.missing=missing;
    memset(&r->plan,0xa5,sizeof(r->plan));
    Cod1SSFiles files={&r->log,current,list,read_table,release_table,exists};
    errno=EDOM;
    r->status=Cod1ScriptSoundResolveModeCached56(&files,"step","training",&r->plan,&r->diag,4,0,variant ? &cache : NULL);
    r->error=errno;
}
static int check(unsigned expire,unsigned missing){
    resolve(0,&expected,expire,missing);
    resolve(1,&seen,expire,missing);
    assert(!memcmp(&expected,&seen,sizeof(seen)));
    return expected.status;
}
static void regression(void){
    unsigned changes=0,probes=0;
    for(int offset=0;offset<=1;++offset){
        int active=offset?0:5;
        prepare_data(active,offset);
        assert(check(0,0)==1 && expected.plan.count==4);
        for(int j=0;j<6;++j){
            assert(cache.tables[j].index.ready==1);
            assert(cache.tables[j].bytes && cache.tables[j].bytes!=text[j]);
        }
        assert(!fesetround(FE_DOWNWARD));assert(check(0,0)==1);
        assert(!fesetround(FE_UPWARD));assert(check(0,0)==1);
        assert(!fesetround(FE_TONEAREST));assert(check(0,0)==1);
        unsigned visits=expected.log.current;
        for(unsigned j=1;j<=visits;++j){
            assert(check(j,0)==-1 && expected.diag.reason==COD1_SS_REASON_STALE);
            ++probes;
        }
        for(unsigned j=1;j<=4;++j)assert(check(0,j)==-1 && expected.diag.reason==COD1_SS_REASON_MISSING_FILE);
        for(int id=0;id<6;++id){
            size_t targets[]={0,1,15,16,31,32,63,64,127,255,256,1023,1024,sizes[id]/2,sizes[id]-1};
            for(unsigned k=0;k<sizeof(targets)/sizeof(*targets);++k){
                char *p=text[id]+targets[k],save=*p;
                *p=0;
                assert(check(0,0)==-1 && expected.diag.reason==COD1_SS_REASON_INPUT);
                *p=save;
                assert(check(0,0)==1);
                ++changes;
            }
        }
        char *row=text[active]+slotOffset;
        row[0]='x';assert(check(0,0)==1 && expected.plan.count==3);
        row[0]='s';assert(check(0,0)==1 && expected.plan.count==4);
        char *num=row+strlen("step,steps/move0.wav,0,");
        assert(!memcmp(num,"0.31",4));
        *num='x';assert(check(0,0)==-1 && expected.diag.reason==COD1_SS_REASON_NUMBER);
        *num='0';assert(check(0,0)==1);
        clear_data();
    }
    printf("mutations=%u stale=%u cache-versus-complete\n",changes,probes);
}

static void fallback(void){
    char table[]="file,name,sequence\nsteps/move0.wav,step,0\n";
    Cod1SSPlan result;
    Cod1SSDiagnostic diag;
    const size_t n=sizeof(table)-1;
    for(int i=0;i<2;++i){
        assert(Cod1SS_ParseCached56(&cache,"test.csv",table,n,"step","training",&result,&diag,4,0)==1);
        assert(cache.tables[0].index.ready==-1);
    }
    table[n-2]=0;
    assert(Cod1SS_ParseCached56(&cache,"test.csv",table,n,"step","training",&result,&diag,4,0)==-1);
    assert(diag.reason==COD1_SS_REASON_INPUT);
    assert(!cache.used && !cache.index_used);
}
static void spans(void){
    static const size_t lengths[]={1,15,16,17,31,32,33,63,64,65,255,256,257,1023,1024,1025,2049,611160};
    for(size_t k=0;k<sizeof(lengths)/sizeof(*lengths);++k)for(int offset=0;offset<4;++offset){
        size_t n=lengths[k];
        char *left=malloc(n+(offset&1)),*right=malloc(n+(offset>>1));
        assert(left && right);
        char *a=left+(offset&1),*b=right+(offset>>1);
        memset(a,0x3c,n);memcpy(b,a,n);
        assert(Cod1SS_TableMatches56(a,b,n));
        for(size_t i=0;i<n;i+=(n>4096?65521:1)){
            b[i]^=1;
            assert(!Cod1SS_TableMatches56(a,b,n));
            b[i]^=1;
        }
        b[n-1]^=1;assert(!Cod1SS_TableMatches56(a,b,n));
        free(right);free(left);
    }
}
int main(void){
    assert(sizeof(void*)==4);
    spans();
    fallback();
    regression();
    return 0;
}
"""


def exercise(d,asan=False,overrides=None):
    if overrides:
        for name,value in overrides.items():
            (d/name).write_bytes(value.encode())
    (d/'check.c').write_bytes(BODY.encode())
    args=['cl.exe','/nologo','/TC','/W3','/O2','/MT','/std:c11','/Gy','/DWIN32','/D_WINDOWS',
          '/D_CRT_SECURE_NO_WARNINGS','/I'+str(PROFILE/'game'),'/I'+str(SRC/'game'),
          'check.c','/Fe:check.exe','/link','/incremental:no','/opt:ref']
    if asan:args.insert(1,'/fsanitize=address')
    done=subprocess.run(args,cwd=d,capture_output=True,timeout=60)
    if done.returncode:
        raise RuntimeError((done.stdout+done.stderr).decode(errors='replace')[-1600:])
    result=subprocess.run([d/'check.exe'],cwd=d,capture_output=True,timeout=90)
    print((result.stdout+result.stderr).decode(errors='replace')[:1400],flush=True)
    result.check_returncode()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--asan',action='store_true')
    args=parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        exercise(Path(work),args.asan)


if __name__=='__main__':
    main()
