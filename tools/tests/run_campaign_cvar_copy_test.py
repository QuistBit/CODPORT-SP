"""Compare live Cvar reads byte-for-byte against the engine's string helper."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]

CHECK = r"""
#include <assert.h>
#include <setjmp.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "q_shared.h"

static int fallback,expect_error;
static jmp_buf error_path;
void QDECL Com_Error(int code,const char*fmt,...){
    if(expect_error&&code==ERR_FATAL)longjmp(error_path,1);
    abort();
}
static void observe_copy(char *dest,const char *src,int size){
    ++fallback;
    Q_strncpyz(dest,src,size);
}
#define Q_strncpyz observe_copy
#include "cvar.c"
#undef Q_strncpyz

static cvar_t *declare(char*name){
    long hash=generateHashValue(name);
    cvar_t*var=cvar_indexes+cvar_numIndexes++;
    var->name=name;
    var->hashNext=hashTable[hash];
    hashTable[hash]=var;
    memset(cvarReadLookups,0,sizeof(cvarReadLookups));
    return var;
}
static void invalid(char*name,int cap){
    char dest[2]={1,2};
    expect_error=1;
    if(!setjmp(error_path)){
        Cvar_VariableStringBuffer(name,dest,cap);
        assert(0);
    }
    expect_error=0;
}
int main(void){
    static const int sizes[]={1,2,7,30,31,32,33,63,64,65,127,255,256,257,511,512,514,1024,1100};
    static const int lengths[]={0,1,2,4,10,15,16,30,31,32,33,63,64,65,97,128,255,256,514,1023,1190};
    char dest[1140],ref[1140],query[64]="test_setting";
    cvar_t *entry=declare("test_setting");
    size_t i,j;
    int offset,count=0,short_calls=0;
    for(i=0;i<sizeof(lengths)/sizeof(lengths[0]);i++){
        const int n=lengths[i];
        char *text=malloc(n+1);
        assert(text);
        for(int p=0;p<n;p++)text[p]=(char)(1+(p*73)%255);
        text[n]=0;
        entry->string=text;entry->integer=n;
        for(j=0;j<sizeof(sizes)/sizeof(sizes[0]);j++){
            const int cap=sizes[j];
            for(offset=0;offset<32;offset++){
                memset(dest,0x65,sizeof(dest));memset(ref,0x65,sizeof(ref));
                Q_strncpyz(ref+offset,text,cap);
                fallback=0;
                Cvar_VariableStringBuffer(query,dest+offset,cap);
                assert(!memcmp(dest,ref,sizeof(dest)));
                assert(Cvar_VariableIntegerValue(query)==n);
                if(n<32&&cap>=64&&!fallback)++short_calls;
                ++count;
            }
        }
        free(text);
    }
    entry->string="updated";
    Cvar_VariableStringBuffer(query,dest,514);
    assert(!strcmp(dest,"updated")&&!dest[513]);
    strcpy(query,"unknown");
    memset(dest,0x65,sizeof(dest));
    Cvar_VariableStringBuffer(query,dest,514);
    assert(!*dest&&dest[1]==0x65&&dest[513]==0x65);
    strcpy(query,"TEST_SETTING");
    Cvar_VariableStringBuffer(query,dest,256);
    assert(!strcmp(dest,"updated")&&!dest[255]);
    invalid(query,-1);invalid(query,0);
    entry->string=NULL;invalid(query,256);
    assert(short_calls==9*11*32);
    printf("PASS %d Cvar buffer comparisons, %d short reads, mutable name, misses and invalid input\n",count,short_calls);
    return 0;
}
"""


def function(source, signature):
    start = source.index(signature)
    return source[start:source.index("\n}", start) + 2]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        cvar = (ROOT / "src/qcommon/cvar.c").read_text(encoding="utf-8")
        shared = (ROOT / "src/game/q_shared.c").read_text(encoding="utf-8")
        last = function(cvar, "void Cvar_VariableStringBuffer(")
        (path / "cvar.c").write_text(cvar[:cvar.index(last)] + last, encoding="utf-8")
        routines = ("int Q_islower(", "void Q_strncpyz(", "int Q_stricmpn(", "int Q_stricmp(")
        helper = '#include "q_shared.h"\n' + "\n".join(function(shared, name) for name in routines)
        (path / "q_shared.c").write_text(helper, encoding="utf-8")
        (path / "reads.c").write_text(CHECK, encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/std:c11", "/MT", "/Gy", "/Gw", *flags,
                        "/DWIN32", "/D_CRT_SECURE_NO_WARNINGS", "/I", ROOT / "src/game",
                        "/I", ROOT / "src/qcommon", "reads.c", "q_shared.c",
                        "/link", "/opt:ref", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "reads.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
