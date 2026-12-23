"""Mixed skeletal and delta-only leaves in one server playback tree."""
import argparse
from pathlib import Path
import struct
import subprocess
import tempfile

from run_campaign_animation_metadata_test import sample
from run_campaign_entity_knob_test import ROOT, SERVER, GAME, extract, routine


PREFIX = r"""
#include <assert.h>
#include <limits.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include "cod1_actor_generic_metadata14.h"
#include "qcommon/cod1_actor_generic_clock14.h"
#include "qcommon/cod1_actor_bone14.h"
#define Z_Malloc(n) calloc(1,n)
#define Z_Free free
typedef struct {uint64_t epoch; unsigned slot,generation; uint64_t lease;} cod1SpatialActorKey_t;
typedef struct cdAssets_s cdAssets_t;
typedef struct {cdAssets_t *assets;} cdTree_t;
static uint64_t cod1DObjMutation=23;
static int CD_Path(const char *s,size_t n){return *s && memchr(s,0,n)!=NULL;}
"""

MOCK = r"""
static int reads,releases,mode;
static int CDPA_Still(const cod1PlayRequest_t *q,uint64_t m,uint64_t f){
    return q->key.epoch==7 && m==cod1DObjMutation && f==11;
}
static int FS_ReadFile(const char *path,void **out){
    ++reads;
    if(!strcmp(path,"xanim/body")){*out=bodyBytes;return sizeof(bodyBytes);}
    assert(!strcmp(path,"xanim/delta"));
    if(mode==2)++cod1DObjMutation;
    *out=deltaBytes;
    return sizeof(deltaBytes)-(mode==1);
}
static void FS_FreeFile(void *p){
    assert(p==bodyBytes || p==deltaBytes);
    if(mode==3 && p==deltaBytes)++cod1DObjMutation;
    ++releases;
}
"""

CHECK = r"""
int main(void){
    cdTree_t one={0},two={0};
    cod1PlayLayout_t layout={0};
    cod1PlayRequest_t request={0};
    c1ar14Root_t *root=NULL;
    c1ab14Clip_t *body=NULL;
    c1ar14Sample_t half;
    c1anm14Metadata_t meta={0},before={0};
    cdAssets_t *a;
    assert(!C1AR14_Decode(deltaBytes,sizeof(deltaBytes),&root) && !root);
    assert(!C1AB14_Decode(deltaBytes,sizeof(deltaBytes),&body) && !body);
    assert(C1AR14_DecodeMetadata(deltaBytes,sizeof(deltaBytes),&root));
    assert(!C1AB14_DecodeBody(deltaBytes,sizeof(deltaBytes),root,&body) && !body);
    assert(!C1AGM14_Build(root,&meta) && !memcmp(&meta,&before,sizeof(meta)));
    assert(C1AGM14_BuildClock(root,&meta));
    before=meta;
    root->rotationKeys=root->translationKeys=0;
    assert(!C1AGM14_BuildClock(root,&meta) && !memcmp(&meta,&before,sizeof(meta)));
    C1AR14_Free(root);
    request.key.epoch=7;
    request.space.nodes=3;
    layout.row[0].children=2;
    strcpy(layout.row[1].name,"body");
    strcpy(layout.row[2].name,"delta");
    for(mode=3;mode;--mode){
        assert(!CDPA_Load(&one,&request,&layout,11));
        assert(!one.assets && !cdAssetList && reads==releases);
    }
    assert(CDPA_Load(&one,&request,&layout,11));
    a=one.assets;
    assert(a && a==cdAssetList && a->refs==1 && a->body[1] && a->body[1]->bones==1);
    assert(!a->body[2] && a->clips[2] && !a->clips[2]->bones);
    assert(C1AGM14_Valid(a->meta[1]) && C1AGM14_Valid(a->meta[2]));
    assert(a->hz[1]==a->hz[2] && a->hz[2]==25.0f/18.0f);
    assert(a->meta[2]->count==2 && !strcmp(a->meta[2]->payload[0],"mark"));
    assert(a->meta[2]->notes[0].phase==0.5f && !strcmp(a->meta[2]->payload[1],"end"));
    assert(C1AR14_SampleRaw(a->clips[2],0.5f,&half));
    assert(half.translation[0]==2 && half.translation[1]==2 && half.translation[2]==2.5f);
    assert(CDPA_Load(&one,&request,&layout,11) && a->refs==1);
    assert(CDPA_Load(&two,&request,&layout,11) && two.assets==a && a->refs==2);
    assert(reads==8 && releases==reads);
    CDPA_Release(one.assets);
    assert(cdAssetList==a && a->refs==1);
    CDPA_Release(two.assets);
    assert(!cdAssetList);
    puts("PASS mixed playback resources, root motion, authored mark, shared lifetime, stale reads");
    return 0;
}
"""


def source(files, check):
    api = SERVER / "sv_cod1_play_api.inc"
    return "\n".join([
        PREFIX,
        extract(GAME / "cod1_dobj.h", "#define COD1_PLAYBACK_VERSION", "/* Paired ABI83"),
        extract(api, "struct cdAssets_s {", "static int cdPlayBusy;"),
        routine(api, "static void CDPA_Dispose("),
        routine(api, "static void CDPA_Release("),
        files,
        routine(api, "static int CDPA_Decode("),
        routine(api, "static int CDPA_Load("),
        check,
    ])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    delta = (struct.pack("<HHHBHHhHBB6fB", 14, 19, 0, 2, 25, 1, 0, 2, 0, 18,
                         0, 3, 1, 4, 1, 4, 1) + b"mark\0" + struct.pack("<H", 9))
    files = "".join("static unsigned char %sBytes[]={%s};\n" % (name, ",".join(map(str, data)))
                    for name, data in [("body", sample(0)), ("delta", delta)])
    for profile in (ROOT / "src/qcommon", GAME.parent / "qcommon"):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            (path / "resources.c").write_text(source(files + MOCK, CHECK), encoding="utf-8")
            subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/I", profile,
                            "/I", ROOT / "src/qcommon", "/I", ROOT / "src", *flags,
                            "resources.c", "/link", "/incremental:no"], cwd=path, check=True)
            subprocess.run([path / "resources.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
