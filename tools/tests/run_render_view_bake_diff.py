"""Differential Windows x86 merged-viewmodel bake, without GL or game startup.

Run from the x86 Native Tools command prompt, e.g.
  python -B tools/tests/run_render_view_bake_diff.py --main C:\\CoD\\main --base HEAD^ --rounds 4 --check-sequence
--base accepts a commit, a repository directory or staged obj/inputs.
The candidate defaults to the current campaign checkout. No asset is written
to the staging area. Only checksums, timings and structural counts leave C.
"""
from __future__ import annotations

import argparse
from contextlib import ExitStack, contextmanager
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import statistics
import struct
import subprocess
import sys
import tempfile
import zipfile


WEAPONS = ("fg42", "colt", "thompson", "kar98k", "bren")
HANDS = ("", "viewmodel_hands_us", "viewmodel_hands_british_air", "viewmodel_hands_russian")
LABELS = ("default", "US", "British_air", "Russian")
MAGIC = 0x39323842


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def u32(n):
    return struct.pack("<I", n)


def pack(data):
    if isinstance(data, str):
        data = data.encode("ascii")
    return u32(len(data)) + data


def leaf(path, prefix):
    raw = path.removeprefix(prefix)
    check(bool(re.fullmatch(r"[a-zA-Z0-9_@./-]+", raw)) and ".." not in raw
          and not raw.startswith("/") and len(prefix + raw) < 64, "invalid asset reference")
    return raw


def xmodel(data):
    """Read v14 material lists independently of XM14_Model and C1VM14_Skin0."""
    check(len(data) > 40 and data[:2] == b"\x0e\x00", "expected v14 XModel")
    at = 26

    def integer(fmt):
        nonlocal at
        n = struct.unpack_from(fmt, data, at)[0]
        at += struct.calcsize(fmt)
        return n

    def name():
        nonlocal at
        end = data.index(b"\0", at)
        check(end - at < 128, "XModel name overflow")
        atom = data[at:end].decode("ascii")
        at = end + 1
        return atom

    lods = []
    for _ in range(3):
        at += 4
        lods.append(name())
    at += 4
    collision = integer("<I")
    check(collision <= len(data) // 40, "invalid v14 collision count")
    for _ in range(collision):
        count = integer("<I")
        at += 36 + 48 * count
        check(at <= len(data), "truncated collision data")
    skins = []
    for lod in lods:
        count = integer("<H") if lod else 0
        check(count <= 64, "too many v14 skins")
        skins.append([name() for _ in range(count)])
    check(at == len(data) and lods[0] and skins[0], "invalid v14 skin table")
    return lods, skins


def parse_def(data):
    check(data.startswith(b"WEAPONFILE\\") and 11 <= len(data) < 16384, "invalid weapon definition")
    tokens = data.rstrip(b"\r\n")[11:].split(b"\\")
    if len(tokens) % 2 and not tokens[-1]:
        tokens.pop()
    check(len(tokens) % 2 == 0, "odd weapon definition fields")
    # Ignore unrelated display text in other code pages.
    return {k.decode("ascii"): v.decode("latin1") for k, v in zip(tokens[::2], tokens[1::2])}


def clip_order(d):
    def on(field):
        return float(d.get(field) or "0") != 0

    idle, fire = d["idleAnim"], d["fireAnim"]
    ads = d.get("adsFireAnim") or fire
    clips = [fire, d.get("reloadAnim") or idle, d.get("reloadEmptyAnim") or idle,
             d.get("altDropAnim") or idle, ads, d["dropAnim"], d["raiseAnim"],
             d.get("lastShotAnim") or fire, d.get("adsLastShotAnim") or ads,
             d.get("emptyIdleAnim") or idle]
    if on("boltAction"):
        clips.extend([d.get("rechamberAnim") or idle, d.get("adsRechamberAnim") or idle])
    if on("segmentedReload"):
        clips.extend([d["reloadStartAnim"], d["reloadEndAnim"]])
    if d.get("weaponType") == "grenade":
        clips.append(d["holdFireAnim"])
    if float(d.get("meleeDamage") or "0") > 0:
        clips.append(d["meleeAnim"])
    return [idle] + ([d["adsUpAnim"]] if on("aimDownSight") else []), clips


def frames_of(data):
    check(len(data) >= 9, "truncated animation header")
    version, n, bones, flags, fps = struct.unpack_from("<HHHBH", data)
    check(version == 14 and 0 < bones <= 128 and flags <= 1 and
          1 <= fps <= 1000 and 1 <= n + flags <= 128, "invalid v14 XAnim")
    return n + flags


def corpus(main, weapons, hands):
    # Same resolution rule as run_render_actor_lod_test.inputs.
    files, cases = {}, []
    with ExitStack() as stack:
        index = {}
        for path in sorted(main.glob("*.pk3"), key=lambda p: p.name.lower()):
            archive = stack.enter_context(zipfile.ZipFile(path))
            for info in archive.infolist():
                key = info.filename.lower().replace("\\", "/")
                if key.startswith(("weapons/sp/", "xmodel/", "xmodelparts/", "xmodelsurfs/", "xanim/", "skins/")):
                    index[key] = (archive, info)
        check(index, "empty PK3 index, pass the installed main directory")
        for weapon in weapons:
            for hand in hands:
                case = f"{weapon}/{LABELS[hand]}"
                required = set()

                def get(path):
                    key = path.lower()
                    check(key in index, f"{case}: missing required {key.split('/')[0]} input")
                    required.add(key)
                    if key not in files:
                        z, inf = index[key]
                        check(0 < inf.file_size <= 16 * 1024 * 1024, "invalid input size")
                        files[key] = z.read(inf)
                    return files[key]

                d = parse_def(get("weapons/sp/" + weapon))
                ancillary, schedule = clip_order(d)
                for x in ancillary:
                    get("xanim/" + leaf(x, "xanim/"))
                nframes = 1 + sum(frames_of(get("xanim/" + leaf(x, "xanim/"))) for x in schedule)
                check(1 < nframes <= 8192, "invalid expected frame count")
                materials = []
                for part, model in enumerate((HANDS[hand] or d["handModel"], d["gunModel"])):
                    model = leaf(model, "xmodel/")
                    lods, skins = xmodel(get("xmodel/" + model))
                    get("xmodelparts/" + leaf(lods[0], "xmodelparts/"))
                    surface_path = "xmodelsurfs/" + leaf(lods[0], "xmodelsurfs/")
                    get(surface_path)
                    names = skins[0]
                    if not part:
                        hands_count = len(names)
                        if (not hand and model in ("viewmodel_hands_new", "viewmodel_hands_sten")
                                and lods[0] == model + "4" and not skins[1] and not skins[2]
                                and names == ["viewhands@default.jpg"] * 4):
                            names = ["viewhands@hand.dds"] * 2 + ["viewsleeves_new.tga"] * 2
                    materials.extend("skins/" + leaf(x, "skins/") for x in names)
                resource = weapon + ("@" + HANDS[hand] if hand else "")
                check(len(resource) + 11 < 64, "view key overflow")
                cases.append(dict(label=case, resource=resource, frames=nframes, hands=hands_count,
                                  materials=materials, required=sorted(required),
                                  direct_skin_entries=sum(x.lower() in index for x in materials),
                                  omit=surface_path.lower()))
    keys = sorted(files)
    body = bytearray(u32(MAGIC) + u32(len(keys)))
    for path in keys:
        body.extend(pack(path) + pack(files[path]))
    body.extend(u32(len(cases)))
    for case in cases:
        names = case["materials"]
        body.extend(pack(case["resource"]) + u32(case["frames"]) + u32(case["hands"]) + u32(len(names)))
        body.extend(b"".join(pack(x) for x in names))
        body.extend(u32(keys.index(case["omit"])) + u32(len(case["required"])))
        for key in case["required"]:
            body.extend(u32(keys.index(key)))
    return bytes(body), cases


# Production types, v14 parsers, manifest and R_LoadCod1ViewWeapon come from
# the selected revision. Only external renderer imports and the non-GL shader
# registry are supplied here. No CV14, VM, WeaponDef or MD3 routine is replaced.
DRIVER = r"""
#include <stdint.h>
#include <float.h>
#include <io.h>
#include <fcntl.h>
#include "tr_local.h"
#include <bcrypt.h>
#include "tr_cod1_viewmodel.h"
#ifndef _M_IX86
#error Run the test with the x86 MSVC toolchain
#endif
_Static_assert(sizeof(void *)==4,"x86 only");
_Static_assert(MAX_QPATH==64,"check the input protocol");
_Static_assert(sizeof(md3Header_t)==108 && sizeof(md3Surface_t)==108,"unexpected MD3 layout");
_Static_assert(sizeof(md3Frame_t)==56 && sizeof(md3Tag_t)==112,"unexpected MD3 frame ABI");
_Static_assert(sizeof(md3Shader_t)==68 && sizeof(md3XyzNormal_t)==8,"unexpected MD3 codec");
#define LIMIT_FILES 512
#define LIMIT_CASES 32
#define LIMIT_SURFS 128
#define REQUIRE(x) do{ if(!(x)) die(__LINE__); }while(0)
static void die(int n){fprintf(stderr,"view bake invariant failed, harness line %d\n",n);exit(5);}
void QDECL Com_Error(int level,const char *fmt,...){(void)level;(void)fmt;die(__LINE__);}
void QDECL Com_Printf(const char *fmt,...){(void)fmt;}
refimport_t ri;
trGlobals_t tr;
typedef struct { char path[MAX_QPATH];unsigned n;byte *data;int seen; } File;
typedef struct {
    char resource[MAX_QPATH],material[LIMIT_SURFS][MAX_QPATH];
    unsigned frames,hands,surfs,omit,nfiles,required[LIMIT_FILES];
} Case;
static File files[LIMIT_FILES];
static Case cases[LIMIT_CASES],*current;
static unsigned nf,nc,reads,rawBytes,blocked,missing,fsLive,lookups,badOrder,notices,warnings,failures;
static unsigned numHunks,hunkSize[16],nintern;
static void *hunks[16];
static shader_t registry[LIMIT_SURFS+1];
static int negative;
static unsigned trace[8192*LIMIT_SURFS];
static unsigned word(void){
    unsigned n=0;
    REQUIRE(fread(&n,4,1,stdin)==1);
    return n;
}
static void atom(char *dst){
    unsigned n=word();
    REQUIRE(n&&n<MAX_QPATH&&fread(dst,1,n,stdin)==n);
    dst[n]=0;
    REQUIRE(strlen(dst)==n);
}
static void preload(void){
    unsigned i,j;
    REQUIRE(word()==0x39323842);
    nf=word();REQUIRE(nf&&nf<=LIMIT_FILES);
    for(i=0;i<nf;i++){
        File *f=files+i;
        atom(f->path);f->n=word();
        REQUIRE(f->n&&f->n<=16*1024*1024);
        f->data=(byte *)malloc(f->n);
        REQUIRE(f->data&&fread(f->data,1,f->n,stdin)==f->n);
        if(i)REQUIRE(strcmp(files[i-1].path,f->path)<0);
    }
    nc=word();REQUIRE(nc&&nc<=LIMIT_CASES);
    for(i=0;i<nc;i++){
        Case *c=cases+i;
        atom(c->resource);c->frames=word();c->hands=word();c->surfs=word();
        REQUIRE(c->frames>1&&c->frames<=8192&&c->hands>0&&c->hands<c->surfs&&c->surfs<=LIMIT_SURFS);
        for(j=0;j<c->surfs;j++)atom(c->material[j]);
        c->omit=word();c->nfiles=word();REQUIRE(c->nfiles<=nf&&c->omit<nf);
        for(j=0;j<c->nfiles;j++){c->required[j]=word();REQUIRE(c->required[j]<nf);}
    }
}
static int readFile(const char *path,void **out){
    int lo=0,hi=(int)nf-1;
    REQUIRE(out&&path);
    *out=NULL;reads++;
    while(lo<=hi){
        int n=(lo+hi)>>1;
        File *f=&files[n];
        int cmp=_stricmp(path,f->path);
        if(cmp<0){hi=n-1;continue;}
        if(cmp>0){lo=n+1;continue;}
        if(negative&&n==(int)current->omit){blocked++;return -1;}
        *out=malloc((size_t)f->n+1);REQUIRE(*out!=NULL);
        memcpy(*out,f->data,f->n);((byte *)*out)[f->n]=0;
        f->seen=1;rawBytes+=f->n;fsLive++;
        return (int)f->n;
    }
    missing++;
    return -1;
}
static void releaseFile(void *p){REQUIRE(p&&fsLive);--fsLive;free(p);}
static void *allocateHunk(int size,ha_pref pref){
    void *p;
    REQUIRE(pref==h_low&&size>0&&size<=64*1024*1024&&numHunks<16);
    p=malloc((size_t)size);REQUIRE(p);
    /* Surface any uninitialised MD3 bytes in the full-image comparison. */
    hunkSize[numHunks]=(unsigned)size;hunks[numHunks++]=p;return p;
}
static void setCvar(const char *name,const char *value){
    if(value&&*value){
        if(!strcmp(name,"r_cod1ViewWarn"))warnings++;
        if(!strcmp(name,"r_cod1ViewFail"))failures++;
    }
}
static void QDECL message(int level,const char *fmt,...){
    (void)fmt;
    if(level==PRINT_WARNING)notices++;
}
/* This registry assigns positive handles in actual lookup order. It has
 * no prior knowledge of the bytes expected at each surface index. */
shader_t *R_FindShader(const char *name,int lightmap,qboolean mip){
    unsigned i;
    REQUIRE(name&&*name&&strlen(name)<MAX_QPATH&&lightmap==LIGHTMAP_NONE&&mip==qtrue);
    REQUIRE(lookups<sizeof(trace)/sizeof(trace[0]));
    for(i=1;i<=nintern;i++)if(!strcmp(name,registry[i].name))break;
    if(i>nintern){
        REQUIRE(i<=LIMIT_SURFS);
        nintern=i;Q_strncpyz(registry[i].name,name,sizeof(registry[i].name));
        registry[i].index=i;registry[i].defaultShader=qfalse;
    }
    trace[lookups++]=i;
    return &registry[i];
}

static BCRYPT_ALG_HANDLE sha;
static ULONG objSize;
static byte *obj;
static BCRYPT_HASH_HANDLE hasher;
static void hashInit(void){
    ULONG got,n;
    REQUIRE(BCryptOpenAlgorithmProvider(&sha,BCRYPT_SHA256_ALGORITHM,NULL,0)>=0);
    REQUIRE(BCryptGetProperty(sha,BCRYPT_OBJECT_LENGTH,(PUCHAR)&objSize,sizeof(objSize),&got,0)>=0);
    REQUIRE(BCryptGetProperty(sha,BCRYPT_HASH_LENGTH,(PUCHAR)&n,sizeof(n),&got,0)>=0&&n==32);
    obj=malloc(objSize);REQUIRE(obj!=NULL);
}
static void beginHash(void){
    REQUIRE(BCryptCreateHash(sha,&hasher,obj,objSize,NULL,0,0)>=0);
}
static void includeBytes(const void *src,size_t bytes){
    if(bytes)REQUIRE(BCryptHashData(hasher,(PUCHAR)src,(ULONG)bytes,0)>=0);
}
static void includeName(const char *s){
    unsigned n=(unsigned)strlen(s);
    includeBytes(&n,4);includeBytes(s,n);
}
static void endHash(byte out[32]){
    REQUIRE(BCryptFinishHash(hasher,out,32,0)>=0);
    REQUIRE(BCryptDestroyHash(hasher)>=0);
}
static void writeHash(const byte *raw){
    unsigned i;char text[65];const char *hex="0123456789abcdef";
    for(i=0;i<32;i++){text[2*i]=hex[raw[i]>>4];text[2*i+1]=hex[raw[i]&15];}
    text[64]=0;printf("\"%s\"",text);
}
static void validString(const char *s,unsigned size){REQUIRE(memchr(s,0,size)!=NULL);}
static void inspect(const model_t *model,int detail){
    const md3Header_t *h=model->md3[0];
    const md3Frame_t *frames;
    const md3Tag_t *tags;
    const byte *xyz[LIMIT_SURFS];
    unsigned stride[LIMIT_SURFS],offset=0,i,j,k,size,verts=0,tris=0;
    static byte frameSHA[8192][32];
    byte full[32],names[32],bindings[32],dynamic[32];
    int varied=0;
    REQUIRE(model->type==MOD_MESH&&model->numLods==1&&h&&model->dataSize>(int)sizeof(*h));
    for(i=1;i<MD3_MAX_LODS;i++)REQUIRE(!model->md3[i]);
    for(i=0;i<numHunks;i++)if(hunks[i]==h)break;
    REQUIRE(i<numHunks&&hunkSize[i]==(unsigned)model->dataSize);
    size=hunkSize[i];
    REQUIRE(h->ident==MD3_IDENT&&h->version==MD3_VERSION&&h->ofsEnd==(int)size);
    REQUIRE((unsigned)h->numFrames==current->frames&&h->numTags>=0&&h->numTags<=MD3_MAX_TAGS);
    REQUIRE((unsigned)h->numSurfaces==current->surfs);
    validString(h->name,sizeof(h->name));
    REQUIRE(h->ofsFrames==sizeof(*h));
    REQUIRE(h->ofsTags==(int)(sizeof(*h)+current->frames*sizeof(md3Frame_t)));
    offset=h->ofsTags+current->frames*h->numTags*sizeof(md3Tag_t);
    REQUIRE(offset<size&&(unsigned)h->ofsSurfaces==offset);
    frames=(const md3Frame_t *)((const byte *)h+h->ofsFrames);
    tags=(const md3Tag_t *)((const byte *)h+h->ofsTags);
    beginHash();
    for(i=0;i<current->surfs;i++){
        const md3Surface_t *s;
        const md3Shader_t *m;
        const md3Triangle_t *tri;
        const md3St_t *st;
        char surface[MAX_QPATH];
        REQUIRE(offset<=size&&size-offset>=sizeof(*s));
        s=(const md3Surface_t *)((const byte *)h+offset);
        REQUIRE(s->ident==SF_MD3&&s->numFrames==h->numFrames&&s->numShaders==1);
        REQUIRE(s->numVerts>0&&s->numVerts<=MD3_MAX_VERTS&&s->numTriangles>0&&s->numTriangles<=MD3_MAX_TRIANGLES);
        REQUIRE(s->ofsShaders==sizeof(*s)&&s->ofsTriangles==sizeof(*s)+sizeof(md3Shader_t));
        REQUIRE(s->ofsSt==s->ofsTriangles+s->numTriangles*sizeof(*tri));
        REQUIRE(s->ofsXyzNormals==s->ofsSt+s->numVerts*sizeof(*st));
        stride[i]=s->numVerts*sizeof(md3XyzNormal_t);
        REQUIRE(s->ofsEnd==s->ofsXyzNormals+current->frames*stride[i]&&(unsigned)s->ofsEnd<=size-offset);
        validString(s->name,sizeof(s->name));
        if(i<current->hands)snprintf(surface,sizeof(surface),"cod1_hands_%u",i);
        else snprintf(surface,sizeof(surface),"cod1_weapon_%u",i-current->hands);
        REQUIRE(!strcmp(s->name,surface));
        m=(const md3Shader_t *)((const byte *)s+s->ofsShaders);
        validString(m->name,sizeof(m->name));
        REQUIRE(!strcmp(m->name,current->material[i]));
        REQUIRE(m->shaderIndex>0&&(unsigned)m->shaderIndex<=nintern&&!strcmp(m->name,registry[m->shaderIndex].name));
        includeName(m->name);
        tri=(const md3Triangle_t *)((const byte *)s+s->ofsTriangles);
        st=(const md3St_t *)((const byte *)s+s->ofsSt);
        for(j=0;j<(unsigned)s->numTriangles;j++)for(k=0;k<3;k++)
            REQUIRE((unsigned)tri[j].indexes[k]<(unsigned)s->numVerts);
        for(j=0;j<(unsigned)s->numVerts;j++)for(k=0;k<2;k++)REQUIRE(isfinite(st[j].st[k]));
        xyz[i]=(const byte *)s+s->ofsXyzNormals;
        verts+=s->numVerts;tris+=s->numTriangles;offset+=s->ofsEnd;
    }
    REQUIRE(offset==size&&verts&&tris&&lookups>=nintern&&nintern);
    endHash(names);
    /* Confirm every exact R_FindShader request in order, independently
     * of how many calls were made for a particular frame. */
    beginHash();
    for(i=1;i<=nintern;i++)includeName(registry[i].name);
    includeBytes(trace,(size_t)lookups*sizeof(trace[0]));
    endHash(bindings);
    for(i=0;i<lookups;i++)
        if(strcmp(registry[trace[i]].name,current->material[i%current->surfs]))badOrder++;
    beginHash();includeBytes(h,size);endHash(full);
    printf(",\"md3_bytes\":%u,\"frames\":%u,\"tags\":%d,\"surfaces\":%u,\"verts\":%u,\"triangles\":%u,"
           "\"lookup_count\":%u,\"order_differences\":%u,\"md3_sha256\":",
           size,current->frames,h->numTags,current->surfs,verts,tris,lookups,badOrder);
    writeHash(full);printf(",\"materials_sha256\":");writeHash(names);
    printf(",\"lookup_sha256\":");writeHash(bindings);
    if(detail){
        printf(",\"frame_sha256\":[");
        for(i=0;i<current->frames;i++){
            const md3Frame_t *f=frames+i;
            const md3Tag_t *t=tags+i*h->numTags;
            REQUIRE(isfinite(f->radius)&&f->radius>=0);
            for(j=0;j<3;j++)
                REQUIRE(isfinite(f->bounds[0][j])&&isfinite(f->bounds[1][j])&&f->bounds[0][j]<=f->bounds[1][j]);
            for(j=0;j<(unsigned)h->numTags;j++){
                unsigned v;
                validString(t[j].name,sizeof(t[j].name));REQUIRE(!strcmp(t[j].name,tags[j].name));
                for(k=0;k<3;k++){
                    REQUIRE(isfinite(t[j].origin[k]));
                    for(v=0;v<3;v++)REQUIRE(isfinite(t[j].axis[k][v]));
                }
            }
            beginHash();
            includeBytes(f,sizeof(*f));includeBytes(t,h->numTags*sizeof(*t));
            for(j=0;j<current->surfs;j++){
                const byte *row=xyz[j]+i*stride[j];
                if(i&&!varied&&memcmp(row,xyz[j],stride[j]))varied=1;
                includeBytes(row,stride[j]);
            }
            endHash(frameSHA[i]);
            if(i)putchar(',');writeHash(frameSHA[i]);
        }
        REQUIRE(varied);
        beginHash();includeBytes(frameSHA,(size_t)current->frames*32);endHash(dynamic);
        printf("],\"all_frames_sha256\":");writeHash(dynamic);
    }
}
static void request(unsigned index,unsigned mode){
    model_t model={0};
    unsigned i,fp,fpAfter,csr;
    LARGE_INTEGER start,stop,freq;
    ULONG64 cycles0=0,cycles1=0;
    HANDLE thread=GetCurrentThread();
    int ok;
    REQUIRE(index<nc&&mode<=2&&!numHunks&&!fsLive);
    current=&cases[index];negative=mode==2;
    R_CV14ForgetEquivalences();
    memset(registry,0,sizeof(registry));
    for(i=0;i<nf;i++)files[i].seen=0;
    nintern=reads=rawBytes=blocked=missing=lookups=badOrder=notices=warnings=failures=0;
    Com_sprintf(model.name,sizeof(model.name),"cod1view64/%s",current->resource);
    model.index=1;tr.numModels=2;tr.models[1]=&model;
    REQUIRE(QueryPerformanceFrequency(&freq));
    REQUIRE(__control87_2(0,0,&fp,NULL));
    csr=_mm_getcsr()&0xffc0u;
    REQUIRE(QueryThreadCycleTime(thread,&cycles0));
    REQUIRE(QueryPerformanceCounter(&start));
    ok=R_LoadCod1ViewWeapon(&model,model.name+11);
    REQUIRE(QueryPerformanceCounter(&stop));
    REQUIRE(QueryThreadCycleTime(thread,&cycles1));
    REQUIRE(__control87_2(0,0,&fpAfter,NULL));
    REQUIRE(!((fp^fpAfter)&(_MCW_PC|_MCW_RC|_MCW_EM|_MCW_DN|_MCW_IC))&&csr==(_mm_getcsr()&0xffc0u));
    REQUIRE(!fsLive&&!missing);
    if(negative){
        REQUIRE(blocked&&!ok&&!model.md3[0]);printf("{\"negative\":true}\n");
    }else{
        REQUIRE(ok&&numHunks&&!blocked);
        for(i=0;i<current->nfiles;i++)REQUIRE(files[current->required[i]].seen);
        printf("{\"ms\":%.9f,\"cycles\":%llu,\"fs_calls\":%u,\"fs_bytes\":%u,\"warnings\":%u,"
               "\"recoveries\":%u,\"notices\":%u,\"fp\":%u,\"mxcsr\":%u",
               (stop.QuadPart-start.QuadPart)*1000.0/freq.QuadPart,(unsigned long long)(cycles1-cycles0),
               reads,rawBytes,warnings,failures,notices,fp&(_MCW_PC|_MCW_RC|_MCW_EM|_MCW_DN|_MCW_IC),csr);
        inspect(&model,mode==1);puts("}");
    }
    R_CV14ForgetEquivalences();
    tr.models[1]=NULL;tr.numModels=0;
    while(numHunks)free(hunks[--numHunks]);
    fflush(stdout);
}
static model_t sequenceModels[16];
static void registerNext(unsigned index,unsigned mode){
    model_t *m;
    unsigned i,prior,num=0,total=0;
    int success;
    LARGE_INTEGER start,stop,freq;
    REQUIRE(index<nc&&mode>=3&&mode<=5&&!fsLive);
    if(mode==3){
        R_CV14ForgetEquivalences();
        for(i=1;i<(unsigned)tr.numModels;i++)tr.models[i]=NULL;
        while(numHunks)free(hunks[--numHunks]);
        tr.numModels=1;nintern=0;
        memset(registry,0,sizeof(registry));
        memset(sequenceModels,0,sizeof(sequenceModels));
    }
    REQUIRE(tr.numModels>0&&tr.numModels<16);
    current=&cases[index];negative=0;
    reads=rawBytes=blocked=missing=lookups=badOrder=notices=warnings=failures=0;
    m=sequenceModels+tr.numModels;
    m->index=tr.numModels;tr.models[tr.numModels++]=m;
    Com_sprintf(m->name,sizeof(m->name),"cod1view64/%s",current->resource);
    prior=numHunks;
    REQUIRE(QueryPerformanceFrequency(&freq));
    REQUIRE(QueryPerformanceCounter(&start));
    success=R_LoadCod1ViewWeapon(m,m->name+11);
    REQUIRE(QueryPerformanceCounter(&stop));
    REQUIRE(success&&!missing&&!fsLive&&m->md3[0]&&m->dataSize==m->md3[0]->ofsEnd);
    REQUIRE((unsigned)m->md3[0]->numFrames==current->frames&&m->dataSize>0);
    for(i=1;i<(unsigned)m->index;i++)if(m->md3[0]==tr.models[i]->md3[0])num=i;
    REQUIRE(numHunks==prior+(num?0:1));

#ifdef CV709_RETAINED_LIMIT
    for(i=0;i<(unsigned)cv709Count;i++)total+=cv709Saved[i]->bytes+(int)sizeof(*cv709Saved[i]);
    REQUIRE(total==cv709Bytes);
#else
    for(i=0;i<(unsigned)cv709Count;i++)total+=cv709Saved[i].bytes;
#endif

    REQUIRE(total<=2*1024*1024u);
    {
        byte h[32];
        beginHash();includeBytes(m->md3[0],(size_t)m->dataSize);endHash(h);
        printf("{\"ms\":%.6f,\"bytes\":%d,\"saved\":%d,\"retained\":%u,\"shared\":%u,\"intact\":",
            (stop.QuadPart-start.QuadPart)*1000.0/freq.QuadPart,m->dataSize,cv709Count,total,num);
        writeHash(h);puts("}");
        fflush(stdout);
    }
    if(mode==5){
        R_CV14ForgetEquivalences();REQUIRE(cv709Count==0);
#ifdef CV709_RETAINED_LIMIT
        REQUIRE(cv709Bytes==0);
        for(i=0;i<sizeof(cv709Saved)/sizeof(cv709Saved[0]);i++)REQUIRE(!cv709Saved[i]);
#endif
        for(i=1;i<(unsigned)tr.numModels;i++)tr.models[i]=NULL;
        tr.numModels=nintern=0;
        while(numHunks)free(hunks[--numHunks]);
    }
}

int main(void){
    unsigned i,mode;
    _setmode(_fileno(stdin),_O_BINARY);
    _setmode(_fileno(stdout),_O_BINARY);
    ri.FS_ReadFile=readFile;ri.FS_FreeFile=releaseFile;ri.Hunk_Alloc=allocateHunk;
    ri.Printf=message;ri.Cvar_Set=setCvar;
    preload();hashInit();puts("BAKE928");fflush(stdout);
    while((i=word())!=0xffffffffu){mode=word();if(mode>=3)registerNext(i,mode);else request(i,mode);}
    for(i=0;i<nf;i++)free(files[i].data);
    free(obj);REQUIRE(BCryptCloseAlgorithmProvider(sha,0)>=0);
    return 0;
}
"""

def repository():
    candidates = [Path.cwd(), *Path(__file__).resolve().parents]
    for folder in candidates:
        if (folder / "tools/windows-x86.json").is_file() and (folder / "src/renderer/tr_model.c").is_file():
            return folder
    raise ValueError("use --root with a CODPORT-SP source tree")


class Source:
    """Read only source files and manifests. A revision never needs a checkout."""
    def __init__(self, root, value):
        self.root = root
        self.sha = None
        self.cat = None
        self.cache = {}
        path = Path(value).expanduser().resolve()
        if path.is_dir():
            if path.name.lower() == "src" and (path / "renderer/tr_model.c").is_file():
                path = path.parent
            check((path / "src/renderer/tr_model.c").is_file(), "source path must contain src/renderer/tr_model.c")
            self.path = path
            self.prepared = not (path / "tools/windows-x86.json").is_file()
            check(self.prepared or (path / "tools/source-revisions/campaign/src/game/q_shared.h").is_file(),
                  "repository has no campaign overlay")
        else:
            check(not value.startswith("-"), "invalid base revision")
            self.path = None
            self.prepared = False
            cmd = ["git", "-C", str(root)]
            self.sha = subprocess.check_output(cmd + ["rev-parse", "--verify", "--end-of-options",
                                                       value + "^{commit}"], text=True).strip()
            check(bool(re.fullmatch("[0-9a-f]{40,64}", self.sha)), "invalid source hash")
            names = subprocess.check_output(cmd + ["ls-tree", "-r", "-z", "--name-only", self.sha,
                                                   "--", "src", "tools/source-revisions",
                                                   "tools/windows-headers.json", "tools/windows-x86.json"])
            self.names = set(names.decode("utf-8").split("\0"))
            check("tools/source-revisions/campaign/src/game/q_shared.h" in self.names, "missing campaign overlay")
            self.cat = subprocess.Popen(cmd + ["cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)

    def close(self):
        if self.cat:
            self.cat.stdin.close()
            self.cat.stdout.close()
            check(self.cat.wait() == 0, "could not read source objects")

    def contains(self, key):
        return key in self.names if self.sha else (self.path / key).is_file()

    def get(self, key):
        if key in self.cache:
            return self.cache[key]
        check(not key.startswith("/") and not re.search(r"[\n\r:]", key) and ".." not in PurePosixPath(key).parts,
              "bad staged source path")
        if self.sha:
            check(key in self.names, "required source absent: " + key)
            self.cat.stdin.write((self.sha + ":" + key + "\n").encode())
            self.cat.stdin.flush()
            hdr = self.cat.stdout.readline().split()
            check(len(hdr) == 3 and hdr[1] == b"blob", "expected a source blob")
            data = self.cat.stdout.read(int(hdr[2]))
            check(len(data) == int(hdr[2]) and self.cat.stdout.read(1) == b"\n", "short source object")
        elif self.prepared and key.startswith("tools/"):
            data = (self.root / key).read_bytes()
        else:
            data = (self.path / key).read_bytes()
        self.cache[key] = data
        return data


def stage_units(src, path, target, unit):
    # Mirror tools/build_windows.py: active campaign first, preserve the
    # shared ABI, then select per-TU historical headers on that source set.
    import posixpath
    targets = json.loads(src.get("tools/windows-x86.json").decode("utf-8-sig"))
    revisions = json.loads(src.get("tools/windows-headers.json").decode("utf-8-sig"))
    group, = (g for g in targets[target]["compile"] if unit in g["sources"])
    pinned = revisions[group["headers"]] if "headers" in group and not src.prepared else {}
    shared = {"src/server/server.h", "src/client/client.h", "src/qcommon/qcommon.h",
              "src/game/cod1_precache.h", "src/game/g_cod1_gsc_test.h", "src/renderer/tr_local.h"}
    prefix = "tools/source-revisions/campaign/"
    visiting = set()
    include_dirs = ["src/renderer", "src/game", "src/cgame", "src"]
    flags = group["flags"]
    check("/c" in flags and "/Gy" in flags and "/fp:precise" in flags, "unexpected toolchain manifest")
    include_dirs.extend(flag[2:] for flag in flags if flag.startswith("/I"))

    def key_for(rel):
        active = prefix + rel
        if not src.prepared and src.contains(active):
            return active
        if rel in pinned and rel not in shared:
            return pinned[rel]
        return rel

    def stage(rel):
        if rel in visiting:
            return
        visiting.add(rel)
        source = key_for(rel)
        check(src.contains(source), "missing active translation unit: " + rel)
        data = src.get(source)
        staged = path / rel
        staged.parent.mkdir(parents=True, exist_ok=True)
        staged.write_bytes(data)
        for inc in re.findall(rb'(?m)^\s*#\s*include\s*"([^"\n]+)"', data):
            inc = inc.decode("ascii").replace("\\", "/")
            for base in [posixpath.dirname(rel), *include_dirs]:
                child = posixpath.normpath(posixpath.join(base, inc))
                if not child.startswith("src/") or ":" in child or not child.endswith((".h", ".inc", ".inl")):
                    continue
                if src.contains(key_for(child)):
                    stage(child)
                    break

    if target == "renderer":
        for name in ("tr_local.h", "tr_cod1_viewmodel.h"):
            stage("src/renderer/" + name)
    else:
        stage(unit)
    return [flag for flag in flags if not flag.startswith("/I")] + ["/I" + str(path / d) for d in include_dirs]


def pe_code(exe):
    """Reject same-binary A/B and verify the actual linked x86 PE image."""
    data = exe.read_bytes()
    check(data[:2] == b"MZ", "expected Windows executable")
    pe = struct.unpack_from("<I", data, 60)[0]
    check(data[pe:pe+4] == b"PE\0\0", "invalid PE signature")
    machine, count, _, _, _, opt, _ = struct.unpack_from("<HHIIIHH", data, pe+4)
    check(machine == 0x014c and struct.unpack_from("<H", data, pe+24)[0] == 0x010b, "expected PE32 i386")
    table = pe+24+opt
    for n in range(count):
        key, actual, _, size, offset = struct.unpack_from("<8sIIII", data, table+40*n)
        if key.rstrip(b"\0") == b".text":
            check(0 < actual <= size and offset+size <= len(data), "bad PE code bounds")
            return digest(data[offset:offset+actual])
    raise ValueError("no PE code section")


def build(src, root, extras):
    root.mkdir()
    compiled, dependency_hashes = [], {}
    units = [("renderer", "src/renderer/tr_model.c"), ("wolf", "src/game/q_math.c"),
             ("wolf", "src/game/q_shared.c")]
    for target, unit in units:
        name = Path(unit).stem
        path = root / name
        path.mkdir()
        flags = stage_units(src, path, target, unit)
        if target == "renderer":
            (path / "bake.c").write_text(DRIVER, encoding="utf-8")
            source = "bake.c"
        else:
            source = unit
        flags += ["/D_WIN32_WINNT=0x0601"] + ["/D" + s for s in extras]
        cmd = ["cl.exe", *flags, "/sourceDependencies", "includes.json", "/Foone.obj", source]
        run = subprocess.run(cmd, cwd=path, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        if run.returncode:
            sys.stderr.buffer.write(run.stdout)
            raise RuntimeError("x86 compilation failed for " + unit)
        compiled.append(str(path / "one.obj"))
        inc = json.loads((path / "includes.json").read_text(encoding="utf-8-sig"))["Data"]["Includes"]
        for filename in [*inc, source]:
            dep = (path / filename).resolve()
            if dep.is_relative_to(path / "src"):
                rel = dep.relative_to(path).as_posix().lower()
                dependency_hashes[name + ":" + rel] = digest(dep.read_bytes().replace(b"\r\n", b"\n"))
    check("tr_model:src/renderer/tr_cod1_viewmodel.h" in dependency_hashes,
          "compiler did not use the actual merged viewmodel loader")
    cmd = ["link.exe", "/nologo", "/machine:x86", "/subsystem:console", "/stack:8388608",
           "/incremental:no", "/opt:ref", "/out:bake.exe", *compiled, "bcrypt.lib", "kernel32.lib"]
    subprocess.run(cmd, cwd=root, check=True)
    metadata = dict(active_source_sha256=digest(json.dumps(dependency_hashes, sort_keys=True).encode()),
                    dependencies=len(dependency_hashes), revision=src.sha,
                    origin="revision" if src.sha else "staged" if src.prepared else "checkout",
                    defines=extras, text_sha256=pe_code(root / "bake.exe"))
    return root / "bake.exe", metadata, dependency_hashes


@contextmanager
def worker(exe, packet):
    proc = subprocess.Popen([str(exe)], cwd=exe.parent, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    try:
        proc.stdin.write(packet)
        proc.stdin.flush()
        check(proc.stdout.readline().strip() == b"BAKE928", "failed to initialize x86 bake worker")

        def run(index, mode):
            proc.stdin.write(u32(index) + u32(mode))
            proc.stdin.flush()
            response = proc.stdout.readline()
            check(response, f"case {index} mode {mode}: x86 worker failed")
            return json.loads(response)

        yield run
        proc.stdin.write(u32(0xffffffff))
        proc.stdin.flush()
        proc.stdin.close()
        check(proc.wait(timeout=20) == 0, "worker did not exit cleanly")
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait()
        proc.stdout.close()
        proc.stdin.close()


def validate(row, case):
    label = case["label"]
    check(row["frames"] == case["frames"] and row["surfaces"] == len(case["materials"]),
          label + ": geometry count mismatch")
    expected = digest(b"".join(pack(s) for s in case["materials"]))
    check(row["materials_sha256"] == expected, label + ": material order differs from PK3 oracle")
    check(row["order_differences"] == 0, label + ": R_FindShader call order changed")
    hashes = row["frame_sha256"]
    check(len(hashes) == row["frames"] and len(set(hashes)) > 1, label + ": missing or inert animation")
    check(digest(b"".join(bytes.fromhex(h) for h in hashes)) == row["all_frames_sha256"], label + ": bad digest stream")


def compare(a, b, label, full):
    if full:
        check(len(a["frame_sha256"]) == len(b["frame_sha256"]), label + ": frame count changed")
        for i, (x, y) in enumerate(zip(a["frame_sha256"], b["frame_sha256"])):
            check(x == y, f"{label}: first different frame {i}, {x} vs {y}")
    for key in ("md3_sha256", "md3_bytes", "frames", "tags", "surfaces", "verts", "triangles",
                "materials_sha256", "lookup_sha256", "lookup_count", "warnings", "recoveries", "notices",
                "fp", "mxcsr"):
        check(a[key] == b[key], f"{label}: {key} mismatch, {a[key]} vs {b[key]}")


def stats(samples):
    if not samples:
        return None
    times = sorted(s["ms"] for s in samples)
    return dict(n=len(times), median_ms=statistics.median(times), min_ms=times[0], max_ms=times[-1],
                median_cycles=statistics.median(s["cycles"] for s in samples),
                ms=[s["ms"] for s in samples], cycles=[s["cycles"] for s in samples])


def observations(workers, cases, args):
    records, checks, samples = [], [], [{}, {}]
    for i, case in enumerate(cases):
        label = case["label"]
        print("Checking", label, file=sys.stderr, flush=True)
        pair = []
        for who in range(2):
            check(workers[who](i, 2).get("negative"), label + ": missing XModelSurfs was accepted")
            result = workers[who](i, 1)
            validate(result, case)
            pair.append(result)
            samples[who][i] = []
        compare(*pair, label, True)
        checks.append(pair)
        ref = pair[0]
        record = dict(case=label, missing_surface_rejected=True, direct_skin_entries=case["direct_skin_entries"],
                      material_slot_sha256=[digest(n.encode("ascii")) for n in case["materials"]],
                      fs_calls=[x["fs_calls"] for x in pair], fs_bytes=[x["fs_bytes"] for x in pair])
        for key in ("md3_sha256", "all_frames_sha256", "md3_bytes", "frames", "tags", "surfaces", "verts",
                    "triangles", "lookup_count", "lookup_sha256", "materials_sha256", "warnings", "recoveries",
                    "notices", "fp", "mxcsr"):
            record[key] = ref[key]
        if args.all_hashes:
            record["frame_sha256"] = ref["frame_sha256"]
        records.append(record)
    if not args.verify_only:
        for iteration in range(-args.warmup, args.rounds):
            first = iteration & 1
            order = range(len(cases)-1, -1, -1) if iteration & 2 else range(len(cases))
            for i in order:
                for who in (first, 1-first):
                    r = workers[who](i, 0)
                    compare(checks[i][who], r, cases[i]["label"] + " repeat", False)
                    if iteration >= 0:
                        samples[who][i].append(r)
    totals = [[], []]
    for i, rec in enumerate(records):
        for who, name in enumerate(("base", "candidate")):
            rec[name] = stats(samples[who][i])
        if rec["candidate"]:
            rec["delta_ms"] = rec["candidate"]["median_ms"] - rec["base"]["median_ms"]
            rec["speedup"] = rec["base"]["median_ms"] / rec["candidate"]["median_ms"]
            rec["paired_delta_ms"] = [y["ms"]-x["ms"] for x, y in zip(samples[0][i], samples[1][i])]
            rec["paired_speedup_median"] = statistics.median(x["ms"]/y["ms"]
                                                            for x, y in zip(samples[0][i], samples[1][i]))
    if not args.verify_only:
        for who in range(2):
            for j in range(args.rounds):
                totals[who].append({k: sum(samples[who][i][j][k] for i in range(len(cases)))
                                    for k in ("ms", "cycles")})
    return dict(cases=records, frames_checked=sum(c["frames"] for c in cases),
                total_base=stats(totals[0]), total_candidate=stats(totals[1]))


def registration_sequences(bins, main):
    """Default weapons followed by an explicit US-hands Colt in one registry.

    Check loaded bytes across the old eight-entry boundary. Also exhaust the
    byte budget and check that omission of proof never blocks a valid model.
    The same two workers process each reset, including the final short repeat.
    """
    weapons = ["m1garand", "thompson", "thompson_semi", "fraggrenade",
               "kar98k", "stielhandgranate", "m1carbine", "mp40", "colt",
               "fg42", "bren", "bar", "luger"]
    packet, cases = corpus(main, weapons, [0, 1])
    ids = {x["label"]: i for i, x in enumerate(cases)}
    default = [ids[w + "/default"] for w in weapons if w != "colt"]
    results = []
    with ExitStack() as stack:
        pair = [stack.enter_context(worker(exe, packet)) for exe in bins]
        for position in (1, 8, 9, len(weapons), 1):
            order = default[:position-1] + [ids["colt/default"], ids["colt/US"]]
            rows = []
            for j, index in enumerate(order):
                mode = 3 if not j else 5 if j == len(order)-1 else 4
                a, b = [run(index, mode) for run in pair]
                label = cases[index]["label"]
                check(a["intact"] == b["intact"] and a["bytes"] == b["bytes"] > 0,
                      f"{label} registration {j+1}: MD3 mismatch")
                check(b["retained"] <= 2 * 1024 * 1024, "receipt budget exceeded")
                rows.append(dict(case=label, base=a, candidate=b))
            last = rows[-1]["candidate"]
            check(last["intact"] == rows[-2]["candidate"]["intact"], "US Colt differs from default")
            if position <= 9:
                check(last["shared"] == position, f"Colt {position}: equivalent model rebaked")
            if position == len(weapons):
                check(last["saved"] < position and not last["shared"],
                      "large sequence did not exercise the over-budget fallback")
            results.append(dict(colt_position=position, rows=rows))
    return dict(input_sha256=digest(packet), sequences=results)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path)
    parser.add_argument("--main", type=Path, required=True)
    parser.add_argument("--base", required=True, help="Local revision, checkout or staged source tree")
    parser.add_argument("--candidate", help="Defaults to the selected working tree")
    parser.add_argument("--weapons", nargs="+", choices=WEAPONS, default=list(WEAPONS))
    parser.add_argument("--hands", nargs="+", type=int, choices=range(4), default=list(range(4)))
    parser.add_argument("--warmup", type=int, default=1)
    parser.add_argument("--rounds", type=int, default=4)
    parser.add_argument("--verify-only", action="store_true")
    parser.add_argument("--check-sequence", action="store_true",
                        help="Also test consecutive registrations and cache budget with stock SP PK3s")
    parser.add_argument("--all-hashes", action="store_true")
    parser.add_argument("--report", type=Path, help="Write hashes and metrics only")
    for name in ("base", "candidate"):
        parser.add_argument("--"+name+"-define", action="append", default=[], metavar="COD1_NAME=1")
    args = parser.parse_args()
    root = args.root.resolve() if args.root else repository()
    if args.rounds < 1 or args.warmup < 0:
        parser.error("require --rounds >=1 and --warmup >=0")
    for token in args.base_define + args.candidate_define:
        if not re.fullmatch(r"COD1_[A-Z0-9_]+=[01]", token):
            parser.error("only explicit Boolean COD1_* defines are accepted")
    if os.name != "nt" or not shutil.which("cl.exe") or not shutil.which("link.exe"):
        parser.error("run from MSVC x86 Native Tools with Windows SDK")
    if os.environ.get("VSCMD_ARG_TGT_ARCH", "x86").lower() != "x86":
        parser.error("x86 MSVC target required")
    if args.report and (args.report.suffix.lower() != ".json" or args.report.exists()):
        parser.error("--report must be a new .json file")
    with tempfile.TemporaryDirectory(prefix="c1v928-") as temp, ExitStack() as stack:
        bins = []
        metadata = {}
        deps = []
        for side, value, flags in (("base", args.base, args.base_define),
                                   ("candidate", args.candidate or str(root), args.candidate_define)):
            source = Source(root, value)
            try:
                exe, info, dependencies = build(source, Path(temp).resolve() / side, flags)
            finally:
                source.close()
            bins.append(exe)
            metadata[side] = info
            deps.append(dependencies)
        changed = sorted(k for k in deps[0].keys() | deps[1].keys() if deps[0].get(k) != deps[1].get(k))
        check(changed or args.base_define != args.candidate_define,
              "identical active source set and settings, no differential experiment")
        check(metadata["base"]["text_sha256"] != metadata["candidate"]["text_sha256"],
              "both x86 .text sections are identical, no executable code change to test")
        metadata["changed_source_count"] = len(changed)
        metadata["changed_dependencies"] = changed
        packet, cases = corpus(args.main, args.weapons, args.hands)
        metadata["input_sha256"] = digest(packet)
        workers = [stack.enter_context(worker(exe, packet)) for exe in bins]
        result = observations(workers, cases, args)
        if args.check_sequence:
            stack.close()
            result["registry"] = registration_sequences(bins, args.main)
    report = dict(test="R_LoadCod1ViewWeapon x86 CPU", inputs=metadata,
                  scope="cold model registry, in-memory PK3 assets, deterministic non-GL shader handles",
                  timing="QPC around the complete loader only, alternate A/B and B/A",
                  warmup=0 if args.verify_only else args.warmup, **result)
    payload = json.dumps(report, ensure_ascii=True, indent=2)
    if args.report:
        with args.report.open("x", encoding="utf-8") as file:
            file.write(payload + "\n")
        print(f"Matched {len(result['cases'])} cases and {result['frames_checked']} frames")
    else:
        print(payload)


if __name__ == "__main__":
    main()
