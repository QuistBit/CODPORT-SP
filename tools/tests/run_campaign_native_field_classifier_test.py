"""Differential native field classification with the actual Q_stricmp and field list."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_health_model_test import GAME, SRC, source, function

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "gsc_fixture.h"
static const char *const fields[]={
#include "gsc_entity_native_fields.inc"
};
static unsigned checks,compares,oldcalls,newcalls,validations,rejections;
static GscEntityRef current={ 1,3,7 };
static int EntityValidate(void *u,const GscEntityRef *ref) {
    (void)u;
    ++validations;
    return ref->epoch==current.epoch && ref->slot==current.slot &&
           ref->generation==current.generation;
}
static void EntityError(char *error,size_t n,const char *reason) {
    assert(error && n && reason && *reason);
    ++rejections;
    error[0]='e';
}
@STRINGS@
static int compare(const char *a,const char *b) {
    ++compares;
    return Q_stricmp(a,b);
}
#define Q_stricmp compare
@CLASSIFY@
#undef Q_stricmp
static int expected(const char *s) {
    size_t i;
    if(!compare(s,"favoriteenemy"))return GSC_ENTITY_FIELD_ASSIGNABLE_REFERENCE;
    if(!compare(s,"grenade") || !compare(s,"enemy"))return GSC_ENTITY_FIELD_REFERENCE;
    for(i=0;i<sizeof(fields)/sizeof(fields[0]);i++)
        if(!compare(s,fields[i]))return GSC_ENTITY_FIELD_VALUE;
    return GSC_ENTITY_FIELD_DYNAMIC;
}
static void match(const char *name) {
    unsigned before=validations;
    int a,b;
    char error[4]={0};
    compares=0;
    a=expected(name);
    oldcalls+=compares;
    compares=0;
    b=ActorScriptClassify(NULL,&current,name,error,sizeof(error));
    newcalls+=compares;
    assert(a==b && !error[0] && validations==before+1);
    ++checks;
}
int main(void) {
    GscEntityRef bad=current;
    size_t i,n;
    unsigned b,c;
    char s[130],error[4]={0};
    ++bad.generation;
    assert(ActorScriptClassify(NULL,NULL,"health",error,sizeof(error))==-1);
    assert(ActorScriptClassify(NULL,&current,NULL,error,sizeof(error))==-1);
    assert(ActorScriptClassify(NULL,&bad,"enemy",error,sizeof(error))==-1);
    assert(ActorScriptClassify(NULL,&bad,"health",error,sizeof(error))==-1);
    assert(ActorScriptClassify(NULL,&bad,"foo",error,sizeof(error))==-1);
    assert(validations==3 && rejections==5 && !compares);
    match("");match("eNeMy");match("GrEnAdE");match("origin");match("targetname");
    for(i=0;i<sizeof(fields)/sizeof(fields[0]);++i) {
        const char *f=fields[i];
        assert(f[0] && strlen(f)<128);
        match(f);
        for(n=0;f[n];n++){
            strcpy(s,f);
            s[n]=0;
            match(s);
            s[n]=(char)(f[n]^32);
            match(s);
        }
        strcpy(s,f);strcat(s,"x");match(s);
    }
    for(b=0;b<=255;++b) {
        char t[2]={(char)b,0};
        match(t);
        for(c=0;c<=255;++c) {
            char v[8]={(char)b,(char)c,'e','d',0};
            match(v);
        }
    }
    memset(s,'x',sizeof(s));s[127]=0;match(s);
    printf("fields=%u checks=%u validations=%u linear=%u candidate=%u\n",
           (unsigned)(sizeof(fields)/sizeof(fields[0])),checks,validations,oldcalls,newcalls);
    assert(newcalls*4u<oldcalls);
    return 0;
}
"""


def build():
    shared = source("q_shared.c")
    cmp = "\n".join(function(shared, sig) for sig in (
        "int Q_islower(", "int Q_stricmpn(", "int Q_stricmp("))
    classify = function(source("gsc_host/g_cod1_actor_script_fields.inc"),
                        "static int ActorScriptClassify(")
    return CHECK.replace("@STRINGS@", cmp).replace("@CLASSIFY@", classify)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    includes = ["/I"+str(base / folder) for base in (GAME, SRC)
                for folder in ("", "gsc_host", "cod1_gsc")]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "fields.c").write_text(build(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags, *includes,
                        "/D_CRT_SECURE_NO_WARNINGS", "fields.c", "/link", "/incremental:no"],
                       check=True, cwd=path)
        subprocess.run([path / "fields.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
