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
#include "qcommon/cod1_actor_current_root14.h"
#include "qcommon/cod1_actor_scripted_record14.h"
#define Z_Malloc(n) calloc(1,n)
#define Z_Free free
typedef struct {uint64_t epoch; unsigned slot,generation; uint64_t lease;} cod1SpatialActorKey_t;
typedef struct cdAssets_s cdAssets_t;
#include "qcommon/cod1_actor_sparse_tree14.h"
typedef struct {struct {c1atl14Node_t nodes[32];} state;} cdPlayback_t;
typedef struct {cdAssets_t *assets;cdPlayback_t *playback;unsigned nodes;} cdTree_t;
typedef struct {
    struct {const int *top;} views[1];
    c1ast14Bank_t bank;
    unsigned char byNode[32];
} cdScriptPose_t;
static int CDS_Map(const int *top,const c1ab14Clip_t *body,unsigned char *map){
    assert(top && body->bones==1 && !strcmp(body->bone[0].name,"tag_origin"));
    map[0]=0;
    return 1;
}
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
    if(!strcmp(path,"xanim/loop")){*out=loopBytes;return sizeof(loopBytes);}
    assert(!strcmp(path,"xanim/delta"));
    if(mode==2)++cod1DObjMutation;
    *out=deltaBytes;
    return sizeof(deltaBytes)-(mode==1);
}
static void FS_FreeFile(void *p){
    assert(p==bodyBytes || p==deltaBytes || p==loopBytes);
    if(mode==3 && p==deltaBytes)++cod1DObjMutation;
    ++releases;
}
"""

CHECK = r"""
static void projection(cdTree_t *tree){
    cdPlayback_t play={0};
    cdScriptPose_t pose={0};
    cdAssets_t *a=tree->assets;
    const c1ar14Root_t *delta=a->clips[2];
    const c1ab14Clip_t *body=a->body[1];
    const c1anm14Metadata_t *meta=a->meta[2];
    c1ast14Node_t active[32];
    c1ab14Accumulator_t out;
    unsigned char lane[128]={1};
    unsigned n;
    int topology;
    pose.bank.bones=1;pose.views[0].top=&topology;
    tree->nodes=3;tree->playback=&play;
    play.state.nodes[2].phase=0.5f;
    play.state.nodes[2].currentWeight=1;
    /* A valid delta clip updates world placement only. Its local
     * bone query takes the existing no-channel (bind pose) path. */
    assert(CDS_ActiveNodes(&pose,tree,active,&n) && n==1);
    assert(!pose.bank.count && !pose.byNode[2]);
    assert(!CDS_ActiveNodes(NULL,tree,active,&n));
    play.state.nodes[1].currentWeight=0.25f;
    play.state.nodes[2].currentWeight=0.75f;
    assert(CDS_ActiveNodes(&pose,tree,active,&n) && n==3);
    assert(active[1].leaf==0 && active[2].leaf==-1 && active[2].ordinal==2);
    assert(active[2].currentWeight==0.75f && active[2].phase==0.5f);
    assert(pose.bank.count==1 && pose.byNode[1]==1 && !pose.byNode[2]);
    assert(C1AST14_SampleBonesMode(&pose.bank,active,n,lane,1,&out,1,1));
    assert(out.weight==0.25f && out.q[3]==1 && out.t[0]==6 && out.t[1]==-4 && out.t[2]==2);
    assert(!CDS_ActiveNodes(NULL,tree,active,&n));
    play.state.nodes[2].currentWeight=0;
    assert(CDS_ActiveNodes(NULL,tree,active,&n) && n==2 && active[1].leaf==1);
    /* A missing body on a skeletal clip is still an error. */
    a->body[1]=NULL;
    assert(!CDS_ActiveNodes(&pose,tree,active,&n));
    a->body[1]=body;
    play.state.nodes[1].currentWeight=0;
    play.state.nodes[2].currentWeight=1;
    assert(CDS_ActiveNodes(&pose,tree,active,&n) && n==1 && pose.bank.count==1);
    a->clips[2]=NULL;
    assert(!CDS_ActiveNodes(&pose,tree,active,&n));
    a->clips[2]=a->clips[1];
    assert(!CDS_ActiveNodes(&pose,tree,active,&n));
    a->clips[2]=delta;
    a->meta[2]=NULL;
    assert(!CDS_ActiveNodes(&pose,tree,active,&n));
    a->meta[2]=meta;
    pose.byNode[2]=1;
    assert(!CDS_ActiveNodes(&pose,tree,active,&n));
    pose.byNode[2]=0;
    play.state.nodes[2].phase=2;
    assert(!CDS_ActiveNodes(&pose,tree,active,&n));
    play.state.nodes[2].phase=0;
    assert(CDS_ActiveNodes(&pose,tree,active,&n) && n==1);
    tree->nodes=0;tree->playback=NULL;
    puts("PASS delta-only and mixed tag poses, unchanged snapshots, stale channels and missing resources");
}

static void synchronization(void){
    cdTree_t first={0},second={0};
    cod1PlayLayout_t layout={0},bad;
    cod1PlayRequest_t request={0};
    CDPEntityScripted state={0},before;
    CDPNormalStart start={0};
    c1agt14Definition_t defs[5];
    CDPEntityCatalog catalog;
    cdAssets_t *a;
    const unsigned invalid[][2]={
        {0,COD1_PLAY_BRANCH_COMPLETE}, {1,4}, {1,0x80000000u},
        {1,COD1_PLAY_BRANCH_LOOPSYNC|COD1_PLAY_BRANCH_NONLOOPSYNC},
        {2,COD1_PLAY_BRANCH_NONLOOPSYNC}, {2,COD1_PLAY_BRANCH_LOOPSYNC},
        {3,COD1_PLAY_BRANCH_COMPLETE}, {4,COD1_PLAY_BRANCH_NONLOOPSYNC}
    };
    unsigned i;
    int initial=reads;
    request.key.epoch=7;
    request.space.index=5;
    request.space.nodes=5;
    layout.row[0].children=1;
    layout.row[1].children=2;
    layout.row[1].branchFlags=COD1_PLAY_BRANCH_NONLOOPSYNC|COD1_PLAY_BRANCH_COMPLETE;
    layout.row[2].parent=1;layout.row[2].children=1;
    layout.row[2].branchFlags=COD1_PLAY_BRANCH_COMPLETE;
    layout.row[3].parent=1;strcpy(layout.row[3].name,"body");
    layout.row[4].parent=2;strcpy(layout.row[4].name,"delta");
    for(i=0;i<sizeof(invalid)/sizeof(*invalid);i++){
        bad=layout;
        bad.row[invalid[i][0]].branchFlags=invalid[i][1];
        assert(!CDPA_Load(&first,&request,&bad,11));
        assert(!first.assets && !cdAssetList && reads==initial);
    }
    bad=layout;bad.row[2].parent=2;
    assert(!CDPA_Load(&first,&request,&bad,11));
    bad=layout;bad.row[2].children=2;
    assert(!CDPA_Load(&first,&request,&bad,11));
    assert(!first.assets && !cdAssetList && reads==initial);
    /* A loop beneath an inherited nonloop mode fails after the first
     * valid leaf. Inverting the mismatch fails on the first clip. */
    bad=layout;strcpy(bad.row[4].name,"loop");
    assert(!CDPA_Load(&first,&request,&bad,11));
    assert(!first.assets && !cdAssetList && reads==initial+2 && reads==releases);
    bad=layout;bad.row[1].branchFlags=COD1_PLAY_BRANCH_LOOPSYNC;
    assert(!CDPA_Load(&first,&request,&bad,11));
    assert(!first.assets && !cdAssetList && reads==initial+3 && reads==releases);
    assert(CDPA_Load(&first,&request,&layout,11));
    a=first.assets;
    assert(a && a->refs==1 && a->def[1].flags==14 && a->def[2].flags==10);
    assert(!a->def[3].flags && !a->def[4].flags && a->body[3] && !a->body[4]);
    /* Same identity, different attributes must not alias an admitted bank. */
    bad=layout;bad.row[2].branchFlags=0;
    assert(!CDPA_Load(&second,&request,&bad,11) && !second.assets && a->refs==1);
    assert(!CDPA_Load(&first,&request,&bad,11) && first.assets==a && a->refs==1);
    assert(CDPA_Load(&second,&request,&layout,11) && second.assets==a && a->refs==2);
    assert(reads==initial+5 && reads==releases);
    memcpy(defs,a->def,sizeof(defs));
    catalog=(CDPEntityCatalog){defs,5,5,a->clips,a->meta};
    for(i=0;i<5;i++)state.flags[i].cursor=-1;
    start.clip=(5u<<16)|3;start.root=5u<<16;start.token=1;
    assert(CDPNormalConstruct(&catalog,&state,&start) && state.present);
    assert(state.record.clip==start.clip && state.flags[3].token==1);
    before=state;
    defs[2].flags=8; /* Lost the inherited mode. */
    assert(!CDPNormalStop(&catalog,&state) && !memcmp(&before,&state,sizeof(state)));
    defs[2].flags=14; /* An extra explicit root. */
    assert(!CDPNormalStop(&catalog,&state) && !memcmp(&before,&state,sizeof(state)));
    defs[2].flags=a->def[2].flags;
    assert(CDPNormalStop(&catalog,&state) && !state.present && !state.flags[3].token);
    CDPA_Release(second.assets);
    CDPA_Release(first.assets);
    assert(!cdAssetList);
}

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
    projection(&one);
    assert(CDPA_Load(&one,&request,&layout,11) && a->refs==1);
    assert(CDPA_Load(&two,&request,&layout,11) && two.assets==a && a->refs==2);
    assert(reads==8 && releases==reads);
    CDPA_Release(one.assets);
    assert(cdAssetList==a && a->refs==1);
    CDPA_Release(two.assets);
    assert(!cdAssetList);
    synchronization();
    puts("PASS mixed resources, markers, sync validation, start/stop, shared lifetime, stale reads");
    return 0;
}
"""


def source(files, check):
    api = SERVER / "sv_cod1_play_api.inc"
    return "\n".join([
        PREFIX,
        extract(GAME / "cod1_dobj.h", "#define COD1_PLAYBACK_VERSION", "/* Paired ABI83"),
        extract(api, "typedef struct {\n    c1atl14Node_t nodes[32];", "/* Immutable compiled order"),
        extract(api, "struct cdAssets_s {", "static int cdPlayBusy;"),
        routine(api, "static void CDPA_Dispose("),
        routine(api, "static void CDPA_Release("),
        files,
        routine(api, "static int CDPA_Decode("),
        routine(api, "static int CDPA_CompileLayout("),
        routine(api, "static int CDPA_Load("),
        routine(api, "static int CDS_ActiveNodes("),
        check,
    ])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    delta = (struct.pack("<HHHBHHhHBB6fB", 14, 19, 0, 2, 25, 1, 0, 2, 0, 18,
                         0, 3, 1, 4, 1, 4, 1) + b"mark\0" + struct.pack("<H", 9))
    body = sample(0)[:-10] + b"\x01tag_origin\0" + struct.pack("<HH3fB", 0, 1, 6, -4, 2, 0)
    files = "".join("static unsigned char %sBytes[]={%s};\n" % (name, ",".join(map(str, data)))
                    for name, data in [("body", body), ("delta", delta), ("loop", sample(1))])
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
