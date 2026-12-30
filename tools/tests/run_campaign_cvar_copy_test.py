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


char *CopyString(const char *text){
    char *copy=malloc(strlen(text)+1);
    assert(copy);
    return strcpy(copy,text);
}
void Z_Free(void *p){free(p);}
void QDECL Com_Printf(const char *fmt,...){abort();}
void QDECL Com_DPrintf(const char *fmt,...){}

static long reference_hash(const char *text){
    long h=0;
    for(int i=0;text[i];++i)h+=(long)(char)tolower(text[i])*(i+119);
    return h&(FILE_HASH_SIZE-1);
}
static cvar_t *reference_find(const char *text){
    for(cvar_t *v=hashTable[reference_hash(text)];v;v=v->hashNext)
        if(!Q_stricmp(text,v->name))return v;
    return NULL;
}
static void check_lookup_lifetime(void){
    char query[96];
    cvar_t *keep,*middle,*first,*last;
    for(int n=0;n<94;++n)for(int c=1;c<128;++c){
        memset(query,c,n);
        query[n]=0;
        assert(generateHashValue(query)==reference_hash(query));
    }
    strcpy(query,"developer_script");
    for(int n=0;n<6;++n)assert(!Cvar_FindReadVar(query));
    /* Four names in the same bucket. Reuse an address for different
     * names and confirm that the chain is consulted on every miss. */
    assert(reference_hash(query)==reference_hash("g_redlimbotime"));
    assert(reference_hash(query)==reference_hash("r_roundImagesDown"));
    assert(reference_hash(query)==reference_hash("r_ext_NV_fog_dist"));
    last=Cvar_Set2("g_redlimbotime","11",qfalse);
    keep=Cvar_Get("r_ext_NV_fog_dist","22",CVAR_USER_CREATED|CVAR_NORESTART);
    assert(!Cvar_FindReadVar(query));
    {
        char *saved=last->name;
        last->name="DEVELOPER_SCRIPT";
        assert(Cvar_FindReadVar(query)==last);
        last->name=saved;
    }
    assert(!Cvar_FindReadVar(query));
    middle=Cvar_Set2("DEVELOPER_SCRIPT","33",qfalse);
    first=Cvar_Get("r_roundImagesDown","44",CVAR_USER_CREATED|CVAR_ROM);
    assert(Cvar_FindReadVar(query)==middle);
    Cvar_Set(query,"37");
    assert(Cvar_VariableIntegerValue(query)==37);
    for(int c=1;c<128;++c){
        query[0]=(char)c;
        assert(Cvar_FindReadVar(query)==reference_find(query));
    }
    strcpy(query,"g_redlimbotime");
    assert(Cvar_FindReadVar(query)==last);
    strcpy(query,"DEVELOPER_SCRIPT");
    assert(Cvar_FindReadVar(query)==middle);
    Cvar_Restart_f();
    assert(!middle->name&&!last->name&&!Cvar_FindReadVar(query));
    assert(Cvar_FindReadVar("r_roundImagesDown")==first);
    assert(Cvar_FindReadVar("R_EXT_NV_FOG_DIST")==keep);
    assert(Cvar_Set2(query,"42",qfalse)!=middle);
    assert(Cvar_VariableIntegerValue(query)==42);
    keep->flags=first->flags=CVAR_USER_CREATED;
    Cvar_Restart_f();
    assert(!Cvar_FindReadVar(query)&&!hashTable[reference_hash(query)]);
    puts("PASS 11938 hash inputs and live names, case, collisions, inserts, updates and restart");
}

static void check_read_miss(void){
    char query[265],*saved;
    cvar_t *a,*b,*head,live;
    int count=0;
    memset(&live,0,sizeof(live));
    /* The same caller changes exactly one byte after a miss. Insert
     * only in the changed spelling's bucket to detect stale hash use,
     * including names at either end of the short-key boundary. */
    for(int n=1;n<=260;++n){
        memset(query,'a',n);query[n]=0;
        for(int i=0;i<n;++i){
            assert(!Cvar_FindReadVar(query));
            assert(!Cvar_FindReadVar(query));
            query[i]='b';
            long hash=reference_hash(query);
            head=hashTable[hash];live.name=query;live.hashNext=head;
            hashTable[hash]=&live;
            assert(Cvar_FindReadVar(query)==&live);
            hashTable[hash]=head;
            memset(cvarReadLookups,0,sizeof(cvarReadLookups));
            query[i]='a';++count;
        }
    }
    strcpy(query,"developer_script");
    a=Cvar_Set2(query,"1",qfalse);
    b=Cvar_Set2("g_redlimbotime","2",qfalse);
    assert(a&&b&&b!=a&&reference_hash(query)==reference_hash(b->name));
    assert(Cvar_FindReadVar(query)==a);
    saved=b->name;
    /* Use separate storage for the overlay spelling so the mutable
     * request can miss four times before the duplicate lookup. */
    b->name="developer_script";
    strcpy(query,"missing_setting");
    for(int i=0;i<4;i++)assert(!Cvar_FindReadVar(query));
    strcpy(query,"developer_script");
    assert(Cvar_FindReadVar(query)==b&&reference_find(query)==b);
    b->name=saved;
    assert(Cvar_FindReadVar(query)==a);
    Cvar_Restart_f();
    assert(!Cvar_FindReadVar(query));
    printf("PASS %d mutated misses, replacement order and live chain precedence\n",count);
}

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
static void check_program_record_order(void){
    cvar_t live={0};
    unsigned slot=0;
    const long hash=reference_hash("developer_script");
    cvar_t *saved=hashTable[hash];
    char spelling[64]="developer_script";
    memset(cvarReadLookups,0,sizeof(cvarReadLookups));
    memset(cvarReadHashes,0,sizeof(cvarReadHashes));
    hashTable[hash]=NULL;
    /* Stop at the first key or the NULL second input. Every call performs
     * one live lookup, whether that lookup resolves a record or not. */
    for(unsigned n=1;n<=8;n++){
        assert(!Cvar_Cod1ProgramControls("required",NULL,NULL,NULL,NULL));
        if(n==1){
            while(slot<256&&!cvarReadLookups[slot].next)++slot;
            assert(slot<256);
        }
        cvarReadBucket_t *bucket=cvarReadLookups+slot;
        cvarReadLookup_t *way=bucket->ways+((n-1)&3);
        size_t address=way->queryAddress;
        assert(address&&(((address>>2)^(address>>10))&255)==slot);
        assert(bucket->next==n&&!way->record);
        assert(cvarReadHashes[slot&15].pending==(n==1?hash+1:0));
        if(n>1){
            assert(!strcmp(cvarReadHashes[slot&15].name,spelling));
            assert(cvarReadHashes[slot&15].hash==hash);
        }
    }

    /* Insert a current record without flushing the caches. Its name is
     * distinct mutable storage. Exact lookups and case-folded chain hits
     * have different replacement effects even when they return one record. */
    cvarReadBucket_t *bucket=cvarReadLookups+slot;
    live.name=spelling;
    live.string="required";
    hashTable[hash]=&live;
    assert(!Cvar_Cod1ProgramControls("required",NULL,NULL,NULL,NULL));
    assert(bucket->next==9&&bucket->ways[0].record==&live);
    assert(!Cvar_Cod1ProgramControls("required",NULL,NULL,NULL,NULL));
    assert(bucket->next==9);
    strcpy(spelling,"DEVELOPER_SCRIPT");
    for(unsigned n=10;n<=11;n++){
        assert(!Cvar_Cod1ProgramControls("required",NULL,NULL,NULL,NULL));
        assert(bucket->next==n&&bucket->ways[(n-1)&3].record==&live);
    }
    strcpy(spelling,"d");
    assert(!Cvar_Cod1ProgramControls("required",NULL,NULL,NULL,NULL));
    assert(bucket->next==12&&!bucket->ways[3].record);
    for(unsigned i=0;i<256;i++)assert(i==slot||!cvarReadLookups[i].next);
    hashTable[hash]=saved;
    memset(cvarReadLookups,0,sizeof(cvarReadLookups));
    memset(cvarReadHashes,0,sizeof(cvarReadHashes));
    puts("PASS program read order, late insertion, mutable spelling and live replacement cursors");
}

static void compare_live_program(void){
    static char *names[]={"developer_script","savegame_loading","mapname",
                          "g_cod1GscFloat32RandomFloat","g_cod1GscDeclarationTrees"};
    enum { N=COD1_PROGRAM_CONTROLS_TREES };
    char text[5][N+64],expected[5][N];
    cvar_t *cv[5];
    int i,j,n,k,count=0;
    memset(expected,0,sizeof(expected));
    #define MATCH() Cvar_Cod1ProgramControls(expected[0],expected[1],expected[2],expected[3],expected[4])
    cod1ProgramValues_t live={-7,1,1},unchanged=live;
    #define VALUES() Cvar_Cod1ProgramValues(expected[0],expected[1],expected[2],expected[3],expected[4],&live,sizeof(live))
    assert(Cvar_Cod1ProgramValues(expected[0],expected[1],expected[2],expected[3],expected[4],NULL,sizeof(live))==-1);
    assert(Cvar_Cod1ProgramValues(expected[0],expected[1],expected[2],expected[3],expected[4],&live,sizeof(live)+1)==-1);
    assert(!memcmp(&live,&unchanged,sizeof(live)));
    assert(VALUES()==1&&live.bytes==sizeof(live)&&!live.developer&&!live.save);
    /* A miss follows VariableStringBuffer's empty first byte. Immediately
     * registering the setting must invalidate a miss as well as a hit. */
    assert(MATCH());
    for(i=0;i<5;i++){
        cv[i]=declare(names[i]);
        strcpy(text[i],"1");
        cv[i]->string=text[i];
        cv[i]->integer=i?-(i+17):39;
        live=unchanged;
        assert(!MATCH()&&!VALUES()&&!memcmp(&live,&unchanged,sizeof(live)));
        strcpy(expected[i],"1");
        assert(MATCH()&&VALUES()==1&&live.bytes==sizeof(live));
        assert(live.developer==39&&live.save==(i?-18:0));
        cv[0]->integer=-9;assert(VALUES()==1&&live.developer==-9);
        cv[0]->integer=39;
        cv[i]->string=NULL;live=unchanged;
        assert(!VALUES()&&!memcmp(&live,&unchanged,sizeof(live)));
        cv[i]->string=text[i];
    }
    for(i=0;i<5;i++){
        int cap=i==4?N:MAX_CVAR_VALUE_STRING;
        for(n=0;n<N+63;n++){
            for(k=0;k<n;k++)text[i][k]=(char)(1+(k*29+n*3)%255);
            text[i][n]=0;
            memset(expected[i],0x64,sizeof(expected[i]));
            Cvar_VariableStringBuffer(names[i],expected[i],cap);
            assert(MATCH());
            for(j=0;j<cap;j++){
                expected[i][j]^=0x40;
                assert(MATCH()==(j>n));
                live=unchanged;
                if(j>n)assert(VALUES()==1&&live.developer==39&&live.save==-18);
                else assert(!VALUES()&&!memcmp(&live,&unchanged,sizeof(live)));
                expected[i][j]^=0x40;
                ++count;
            }
        }
        /* String content and pointer may both change between calls. */
        cv[i]->string="second";assert(!MATCH());
        cv[i]->string=text[i];assert(MATCH());
        cv[i]->string=NULL;assert(!MATCH());
        cv[i]->string=text[i];
    }
    assert(!Cvar_Cod1ProgramControls(NULL,expected[1],expected[2],expected[3],expected[4]));
    printf("PASS %d program-control byte comparisons, misses, name registration and live replacement\n",count);
    #undef VALUES
    #undef MATCH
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
    check_lookup_lifetime();
    check_read_miss();
    check_program_record_order();
    compare_live_program();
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
        last = function(cvar, "void Cvar_Set(")
        restart = function(cvar, "void Cvar_Restart_f(")
        (path / "cvar.c").write_text(cvar[:cvar.index(last)] + last + "\n" + restart, encoding="utf-8")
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
