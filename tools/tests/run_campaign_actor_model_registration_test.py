"""Verify bounded actor model registrations with the real GAME predicate."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
PROFILE = ROOT / "tools/source-revisions/campaign/src"


def read(host):
    key = "game/gsc_host/g_cod1_actor_" + host + ".inc"
    path = PROFILE / key
    return (path if path.exists() else ROOT / "src" / key).read_text(encoding="utf-8")


CHECKS = r"""
#include "g_local.h"
#include "g_cod1_actor.h"
#include "../qcommon/cod1_exact_bytes_r242.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
@REGISTRY@
@PREDICATE@
#undef C1EXACT242_VECTOR_PATH
#define C1EXACT242_VECTOR_PATH 0
#define ActorMapRegistrationName ScalarRegistrationName
#define ActorMapLookRegistration ScalarLookRegistration
@PREDICATE@
#undef ActorMapRegistrationName
#undef ActorMapLookRegistration
static unsigned cases;

static void check(const cod1ActorLease_t *lease, const cod1ActorModelRegistration_t *model){
    int expected=0;
    if(model->modelIndex && model->modelIndex<MAX_MODELS && !model->reserved){
        const cod1ActorRegisteredModel_t *s=cod1ActorRegisteredModels+model->modelIndex;
        if(!memcmp(lease,&model->lease,sizeof(*lease)) && s->epoch==lease->entity.epoch &&
           !memcmp(&s->resource,&model->resource,sizeof(model->resource))){
            unsigned i=0;
            while(i<MAX_QPATH && s->name[i] && s->name[i]==model->nativeName[i])i++;
            expected=i>0 && i<MAX_QPATH && !s->name[i] && !model->nativeName[i];
        }
    }
    assert(ActorMapLookRegistration(lease,model)==expected);
    assert(ScalarLookRegistration(lease,model)==expected);
    cases++;
}

int main(void){
    cod1ActorLease_t lease={0};
    cod1ActorModelRegistration_t model={0};
    cod1ActorRegisteredModel_t *s=cod1ActorRegisteredModels+1;
    unsigned i,j;
    lease.entity.epoch=s->epoch=7;
    lease.entity.slot=11;lease.entity.generation=3;lease.serial=19;
    model.lease=lease;model.modelIndex=1;
    for(i=0;i<sizeof(model.resource);i++)((unsigned char*)&model.resource)[i]=(unsigned char)(31*i+5);
    s->resource=model.resource;
    for(i=0;i<=MAX_QPATH;i++){
        /* A later difference is irrelevant only after a common terminator. */
        for(j=0;j<MAX_QPATH;j++)s->name[j]=model.nativeName[j]=(char)(1+j*3);
        if(i<MAX_QPATH)s->name[i]=model.nativeName[i]=0;
        check(&lease,&model);
        for(j=0;j<MAX_QPATH;j++){
            char byte=s->name[j];
            s->name[j]^=0x5a;check(&lease,&model);
            s->name[j]=0;check(&lease,&model);s->name[j]=byte;
            model.nativeName[j]^=0x5a;check(&lease,&model);
            model.nativeName[j]=0;check(&lease,&model);model.nativeName[j]=byte;
        }
    }
    s->name[4]=model.nativeName[4]=0;
    for(i=0;i<sizeof(model);i++){
        unsigned char *p=(unsigned char*)&model+i;
        *p^=0x5a;check(&lease,&model);*p^=0x5a;
    }
    for(i=0;i<sizeof(*s);i++){
        unsigned char *p=(unsigned char*)s+i;
        *p^=0x5a;check(&lease,&model);*p^=0x5a;
    }
    printf("PASS %u model registrations in default and scalar name checks\n",cases);
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    records = read("model_registry")
    decl = records[records.index("typedef struct {"):records.index("/* A new map")]
    body = read("placed_init")
    block = body[body.index("/* Registration is read-only here."):body.index("static int ActorMapLookModel(")]
    text = CHECKS.replace("@REGISTRY@", decl).replace("@PREDICATE@", block)
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2", "/Ob2"]
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        (folder / "test.c").write_text(text, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W2", "/fp:precise",
                        "/DGAMEDLL", "/DCOD1_GSC_TEST_WIP=1", "/DCOD1_GSC_R216_GAMEPLAY_WIP=1",
                        "/I" + str(PROFILE / "game"), "/I" + str(ROOT / "src/game"),
                        "/I" + str(PROFILE / "game/cod1_gsc"), "/I" + str(ROOT / "src/game/cod1_gsc"),
                        *flags, "test.c", "/link", "/incremental:no"], cwd=folder, check=True)
        subprocess.run([folder / "test.exe"], cwd=folder, check=True)


if __name__ == "__main__":
    main()
