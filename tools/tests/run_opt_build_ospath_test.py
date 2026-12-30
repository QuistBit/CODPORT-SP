"""Differential checks for FS_BuildOSPath, including overlapping old slots."""
from pathlib import Path
import argparse, subprocess, tempfile
import run_opt_sound_archive_cache_test as base

def function(s,name):
    start,_,_,_,_,end=base.instrument.definition(s,name)
    return s[start:end]+'\n'

PREFIX=r'''
#include <stdio.h>
#include <stdlib.h>
#include <stdarg.h>
#include <string.h>
#include <assert.h>
#include <stdint.h>
#define QDECL __cdecl
#define MAX_OSPATH 256
#define PATH_SEP '\\'
#define Com_Error(...) abort()
static char fs_gamedir[MAX_OSPATH]="main";
static unsigned errors,logs[2][2];
static void Com_Printf(const char *fmt,int length,int size){
 assert(errors<2&&!strcmp(fmt,"Com_sprintf: overflow of %i in %i\n"));
 logs[errors][0]=length;logs[errors++][1]=size;
}
static char *reference(const char *base,const char *game,const char *qpath){
 char temp[MAX_OSPATH];
 static char out[2][MAX_OSPATH];
 static int toggle;
 toggle^=1;
 if(!game||!*game)game=fs_gamedir;
 Com_sprintf(temp,sizeof(temp),"/%s/%s",game,qpath);
 FS_ReplaceSeparators(temp);
 Com_sprintf(out[toggle],sizeof(out[0]),"%s%s",base,temp);
 return out[toggle];
}
'''
BODY=r'''
static unsigned seed=2003,success,oversize,tests;
static uint32_t draw(void){return seed=1664525u*seed+1013904223u;}
static char *make(char *text,int n){
 const char values[]="aAZ0 -.%n+=<>:/\\\x80\xc3\xa9\xff";
 for(int i=0;i<n;++i)text[i]=values[draw()%(sizeof(values)-1)];
 text[n]=0;return text;
}
static char *left[2],*right[2];
static void check(const char *base,const char *game,const char *path,int overlap){
 unsigned count,old[2][2];int index=tests++&1;
 char *a,*b;
 errors=0;
 a=reference(overlap==1?left[index]:base,overlap==2?left[index]:game,
             overlap==3?left[index]:path);
 count=errors;memcpy(old,logs,sizeof(old));errors=0;
 b=FS_BuildOSPath(overlap==1?right[index]:base,overlap==2?right[index]:game,
                  overlap==3?right[index]:path);
 assert(count==errors&&!memcmp(old,logs,count*sizeof(old[0])));
 assert(!memcmp(a,b,MAX_OSPATH));
 if(left[index])assert(left[index]==a && right[index]==b);
 left[index]=a;right[index]=b;
 if(left[!index]){
  assert(left[!index]!=a&&right[!index]!=b);
  assert(!memcmp(left[!index],right[!index],MAX_OSPATH));
 }
 if(errors)++oversize;else ++success;
}
int main(void){
 char b[460],g[460],q[460];
 check("D:/project","main","soundaliases/common.csv",0);
 check(".","","sound\\misc/step.wav",0);
 check("","","",1);check("",NULL,"",2);check("",NULL,"",3);
 for(int n=0;n<420;++n){
  check("x","g",make(q,n),0);check("",NULL,make(q,n),0);
  check(make(b,n),"","x",0);check("a",make(g,n),"b",0);
 }
 for(int n=0;n<15000;++n){
  int overlap=(n%9<3)?(1+n%3):0;
  unsigned bound=n%2?70u:460u;
  make(b,draw()%bound);make(g,draw()%bound);make(q,draw()%bound);
  check(b,n%5?g:NULL,q,overlap);
 }
 assert(success>3000&&oversize>3000);
 printf("paths=%u fit=%u overflow=%u slot, suffix, warnings and zero padding matched\n",tests,success,oversize);
 return 0;
}
'''
def code(files):
    shared=(base.ROOT/'src/game/q_shared.c').read_text('utf8')
    at=PREFIX.index('static char *reference')
    return (PREFIX[:at]+function(shared,'Q_strncpyz')+function(shared,'Com_sprintf')+
            function(files,'FS_ReplaceSeparators')+function(files,'FS_BuildOSPath')+
            PREFIX[at:]+BODY)

def test(d,files,asan):
    exe=base.compile_source(d,code(files),asan)
    subprocess.run([exe],cwd=d,check=True,timeout=40)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--asan',action='store_true')
    args=parser.parse_args()
    with tempfile.TemporaryDirectory() as work:test(Path(work),base.read('files.c'),args.asan)
