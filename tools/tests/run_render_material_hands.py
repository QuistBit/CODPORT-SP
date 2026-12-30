"""Verify view, native and composed hand skins using the same local v14 assets."""
import argparse
from contextlib import ExitStack
from pathlib import Path
import struct
import zipfile

from run_render_material_common import ROOT, archive_paths, run_probe


def pack(data):
    return struct.pack("<I", len(data)) + data


def inputs(args):
    with ExitStack() as stack:
        index = {}
        for path in archive_paths(args):
            archive = stack.enter_context(zipfile.ZipFile(path))
            for key in archive.namelist():
                index[key.lower().replace("\\", "/")] = (archive, key)
        assets = {}

        def add(key):
            key = key.lower()
            if key not in assets:
                owner, name = index[key]
                assets[key] = owner.read(name)
            return assets[key]

        def model(name):
            metadata = add("xmodel/" + name)
            lod = metadata[30:metadata.index(0, 30)].decode("ascii")
            add("xmodelparts/" + lod)
            add("xmodelsurfs/" + lod)

        for key in sorted(index):
            if key.startswith("xmodel/viewmodel_hands"):
                model(key.split("/")[1])
            if not key.startswith("weapons/sp/") or key.endswith("/"):
                continue
            archive, name = index[key]
            data = archive.read(name).decode("latin1").split("\\")
            d = dict(zip(data[1::2], data[2::2]))
            if not d.get("handModel") or not d.get("gunModel"):
                continue
            add(key)
            model(d["handModel"])
            model(d["gunModel"])
            for field, value in d.items():
                if field.lower().endswith("anim") and value:
                    add("xanim/" + value)

        return struct.pack("<I", len(assets)) + b"".join(
            pack(path.encode("ascii")) + pack(data) for path, data in assets.items())


def includes(code):
    # The inlined loaders normally resolve ../game relative to src/renderer.
    return code.replace('#include "../game/', '#include "' + (ROOT / "src/game").as_posix() + "/")


def math_helpers():
    source = (ROOT / "src/game/q_math.c").read_text("utf-8")
    helpers = []
    for signature in ("void ClearBounds(", "void AddPointToBounds(", "vec_t VectorNormalize("):
        start = source.index(signature)
        helpers.append(source[start:source.index("\n}", start) + 2])
    return "\n".join(helpers)


def source():
    renderer = ROOT / "src/renderer"

    def through(name, signature):
        text = (renderer / name).read_text("utf-8")
        return text[:text.index("\n}", text.index(signature)) + 2] + "\n#endif\n"

    return "\n".join((
        '#include "tr_local.h"',
        '#include <io.h>',
        '#include <fcntl.h>',
        through("tr_cod1_viewmodel.h", "static qboolean R_LoadCod1ViewFrame("),
        through("tr_cod1_native.h", "static qboolean R_LoadCod1NativeViewWeapon("),
        through("tr_cod1_native_animated.h", "static qboolean R_LoadCod1NativeAnimated("),
        (renderer / "tr_cod1_turret_actor_resource.inc").read_text("utf-8"),
        math_helpers(),
        TEST,
    ))


TEST = r'''
#define CHECK(x) do {if(!(x)){fprintf(stderr,"%s line %d failed: %s\n",label,__LINE__,#x);exit(2);}}while(0)
static const char *label="start";
static struct {char path[128];int bytes;void *data;} files[1024];
static int fileCount,shaderCount,failView,failNative,failWorld,explicitErrors,weaponErrors;
static int profiles,nations,surfaceChecks,plainWorld,worldOnly,poses,boltAliases;
static shader_t shaders[256];
static model_t slot;
static cvar_t enabled;
cvar_t *r_cod1NativeXModel=&enabled;
trGlobals_t tr;
refimport_t ri;

static int word(void){
    int n=0;
    CHECK(fread(&n,4,1,stdin)==1&&n>0&&n<=16*1024*1024);
    return n;
}
static int readFile(const char *path,void **out){
    for(int i=0;i<fileCount;i++)if(!_stricmp(path,files[i].path)){
        *out=files[i].data;
        return files[i].bytes;
    }
    *out=NULL;return -1;
}
static void releaseFile(void *data){}
static void *allocate(int bytes,ha_pref pref){return calloc(1,bytes);}
static void QDECL message(int level,const char *fmt,...){
    if(level==PRINT_WARNING){va_list ap;va_start(ap,fmt);vfprintf(stderr,fmt,ap);va_end(ap);}
}
static void setCvar(const char *key,const char *value){}
void QDECL Com_sprintf(char *dst,int n,const char *fmt,...){
    va_list ap;va_start(ap,fmt);int size=vsnprintf(dst,n,fmt,ap);va_end(ap);CHECK(size>=0&&size<n);
}
void Q_strncpyz(char *dst,const char *src,int n){CHECK(strlen(src)<(size_t)n);strcpy(dst,src);}
int Q_stricmp(const char *a,const char *b){return _stricmp(a,b);}
int Q_stricmpn(const char *a,const char *b,int n){return _strnicmp(a,b,n);}
int Q_strncmp(const char *a,const char *b,int n){return strncmp(a,b,n);}
long myftol(float n){return (long)n;}
float RadiusFromBounds(const vec3_t a,const vec3_t b){return 1.0f;}
void R_ClearActorCapturePins(void){}
model_t *R_AllocModel(void){memset(&slot,0,sizeof(slot));slot.index=1;return &slot;}
shader_t *R_FindShader(const char *name,int lightmap,qboolean mip){
    CHECK(!strncmp(name,"skins/",6)&&lightmap==LIGHTMAP_NONE&&mip==qtrue);
    CHECK(shaderCount<255);
    shader_t *sh=shaders+(++shaderCount);sh->index=shaderCount;
    Q_strncpyz(sh->name,name,sizeof(sh->name));return sh;
}

static void checkMaterial(const char *actual,const xm14Model *meta,int part,int selected,int j,int *bad){
    const char *leaf=meta->skin[0][j];
    if(!part&&!selected)leaf=j<2?"viewhands@hand.dds":"viewsleeves_new.tga";
    CHECK(actual&&!strncmp(actual,"skins/",6));
    if(strcmp(actual+6,leaf)){
        if(part)weaponErrors++;
        else if(selected)explicitErrors++;
        else (*bad)++;
    }
    surfaceChecks++;
}

static void checkProfile(cwDef_t *d,const cwViewProfile *profile,model_t *model,const char *key){
    cod1NativeAnimState_t state={0};
    cv14Transform final[CV14_BONES];
    int i,j,n;
    void *bytes;
    cwViewAnim info;
    for(i=0;i<CW_VIEW_CLIPS;i++){
        const char *clip=CW_ViewClip(profile,i);
        if(!*clip)continue;
        n=readFile(clip,&bytes);
        CHECK(CW_ViewAnimInfo(bytes,n,&info));
    }
    if(*CW_String(d,"viewFlashEffect")){
        int tag;
        for(tag=0;tag<model->cod1Native->numTags;tag++)
            if(!strcmp(model->cod1Native->tags[tag].name,"tag_flash"))break;
        CHECK(tag<model->cod1Native->numTags);
    }
    CHECK(R_LoadCod1NativeAnimated(model,key));
    state.version=COD1_NATIVE_STATE_VERSION;state.size=sizeof(state);
    for(i=1;i<COD1_NATIVE_LEAVES;i++){
        state.weight[i]=1;
        for(j=0;j<3;j++){
            state.time[i]=j*.5f;
            CHECK(CN_Evaluate(&model->cod1Native->animated->definition,&state,final));
            poses++;
        }
        state.weight[i]=0;
    }
    if(CW_Number(d,"boltAction")){
        const char *fields[]={"rechamberAnim","adsRechamberAnim"};
        const int leaves[]={6,18};
        for(i=0;i<2;i++)if(!*CW_String(d,fields[i])){
            cnDefinition_t *def=&model->cod1Native->animated->definition;
            const cnLeaf_t *a=def->leaf+1,*b=def->leaf+leaves[i];
            cwViewProfile changed;
            int id=CW_FieldIndex(fields[i]);
            const char *saved=d->value[id];
            CHECK(!strcmp(profile->extra[i],profile->idle));
            CHECK(a->data!=b->data && a->size==b->size && !memcmp(a->data,b->data,a->size));
            d->value[id]="../invalid";CHECK(!CW_ViewProfile(d,&changed));
            d->value[id]="explicit_absent";
            CHECK(CW_ViewProfile(d,&changed) && !strcmp(changed.extra[i],"xanim/explicit_absent"));
            d->value[id]=saved;boltAliases++;
        }
    }
    if(!*CW_String(d,"emptyIdleAnim"))CHECK(!strcmp(profile->emptyIdle,profile->idle));
    free(model->cod1Native->animated);model->cod1Native->animated=NULL;
}

static void single(const char *weapon,const char *hands,int bare){
    static cwDef_t definition;
    static xm14Model meta[2];
    cwViewProfile profile;
    model_t view={0},native={0};
    cv14BakeFile input[8]={0};
    int i,j,n,k=0,ready;
    char path[128],key[128];
    void *bytes;
    cod1TurretActorResourceState_t def={0};
    label=hands[0]?hands:weapon;
    Com_sprintf(path,sizeof(path),"weapons/sp/%s",weapon);
    n=readFile(path,&bytes);
    CHECK(n>0&&CW_Parse(&definition,weapon,bytes,n)>0);
    ready=CW_ViewProfile(&definition,&profile);
    if(!ready){
        /* Missing animation contracts do not prevent world DObj registration. */
        CHECK(!hands[0]&&!bare);
        memset(&profile,0,sizeof(profile));
        CHECK(CW_ViewPath(profile.hands,CW_String(&definition,"handModel"),"xmodel/",1));
        CHECK(CW_ViewPath(profile.gun,CW_String(&definition,"gunModel"),"xmodel/",1));
        fprintf(stderr,"world only, no view profile: %s\n",weapon);
    }
    CHECK(CW_ViewSelectHands(&profile,hands));
    Com_sprintf(key,sizeof(key),"%s%s%s",weapon,hands[0]?"@":"",hands);
    def.version=COD1_TURRET_ACTOR_RESOURCE_VERSION;def.size=sizeof(def);
    def.partCount=bare?1:2;
    strcpy(def.model[0],profile.hands);
    if(!bare){strcpy(def.model[1],profile.gun);strcpy(def.tag[1],"tag_weapon");}
    for(i=0;i<def.partCount;i++){
        Com_sprintf(path,sizeof(path),"xmodel/%s",def.model[i]);
        n=readFile(path,&bytes);
        CHECK(n>0&&XM14_Model(bytes,n,&meta[i]));
    }
    CHECK(meta[0].ns[0]==4);
    shaderCount=0;
    CHECK(RE_RegisterCod1TurretActor(&def)==1);
    CHECK(RE_RegisterCod1TurretActor(&def)==1&&slot.cod1TurretActor);
    for(i=0;i<def.partCount;i++)for(j=0;j<meta[i].ns[0];j++){
        shader_t *sh=R_Cod1ActorLodShader(slot.cod1TurretActor,i,0,j);
        CHECK(sh);
        checkMaterial(sh->name,&meta[i],i,profile.selectedHands,j,&failWorld);
    }
    R_Cod1TurretActorReset();
    if(bare){plainWorld++;return;}
    if(!ready){worldOnly++;return;}
    shaderCount=0;
    CHECK(R_LoadCod1NativeViewWeapon(&native,key));
    if(!profile.selectedHands)checkProfile(&definition,&profile,&native,key);
    CHECK(R_LoadCod1ViewFrame(&view,&profile,profile.idle,0,input));
    md3Header_t *header=view.md3[0];
    md3Surface_t *surface=(md3Surface_t*)((byte*)header+header->ofsSurfaces);
    CHECK(header->numSurfaces==meta[0].ns[0]+meta[1].ns[0]);
    CHECK(native.cod1Native->numSurfaces==header->numSurfaces);
    for(i=0;i<2;i++)for(j=0;j<meta[i].ns[0];j++,k++){
        const md3Shader_t *sh=(const md3Shader_t*)((byte*)surface+surface->ofsShaders);
        checkMaterial(sh->name,&meta[i],i,profile.selectedHands,j,&failView);
        checkMaterial(native.cod1Native->surfaces[k].shader->name,&meta[i],i,profile.selectedHands,j,&failNative);
        surface=(md3Surface_t*)((byte*)surface+surface->ofsEnd);
    }
    free(header);free(native.cod1Native);
    for(i=0;i<8;i++)R_CV14DropPosePlans(&input[i]);
    for(i=0;i<8;i++)free(input[i].data);
    if(profile.selectedHands)nations++;else profiles++;
}

#ifdef COD1_VIEW_HANDS_MATERIAL_H
static void controls(void){
    static xm14Model hand;
    void *bytes;
    const char *name="viewmodel_hands_new";
    int n=readFile("xmodel/viewmodel_hands_new",&bytes);
    CHECK(n>0&&XM14_Model(bytes,n,&hand));
    for(unsigned j=0;j<4;j++){
        const char *leaf=hand.skin[0][j];
        CHECK(C1VM14_Skin0(&hand,name,1,0,j)==leaf);
        CHECK(C1VM14_Skin0(&hand,name,0,1,j)==leaf);
        CHECK(C1VM14_Skin0(&hand,"viewmodel_hands",0,0,j)==leaf);
        CHECK(C1VM14_Skin0(&hand,"viewmodel_hands_sten",0,0,j)==leaf);
    }
    CHECK(!C1VM14_Skin0(&hand,name,0,0,4));
    hand.ns[1]=1;
    CHECK(C1VM14_Skin0(&hand,name,0,0,0)==hand.skin[0][0]);
    hand.ns[1]=0;
    hand.ns[0]=3;
    CHECK(C1VM14_Skin0(&hand,name,0,0,0)==hand.skin[0][0]);
    hand.ns[0]=4;
    strcpy(hand.skin[0][3],"authored.tga");
    for(unsigned j=0;j<4;j++)CHECK(C1VM14_Skin0(&hand,name,0,0,j)==hand.skin[0][j]);
}
#endif

/* Standalone synthetic controls for R_CV14HideFarParts. Keep the
 * previous two-pass union-find here as an independent comparison. */
static void R_CV14OldHideFarParts(xm14Mesh *mesh) {
    int parent[CV14_VERTS],hidden[CV14_VERTS],i,j,k,a,b,c;xm14Surface *s;
    for(i=0;i<mesh->ns;i++) {
        s=&mesh->s[i];memset(hidden,0,s->nv*sizeof(int));
        for(j=0;j<s->nv;j++)parent[j]=j;
        for(j=0;j<s->nt;j++)for(k=1;k<3;k++) {
            a=s->idx[j*3];b=s->idx[j*3+k];
            while(parent[a]!=a)a=parent[a];while(parent[b]!=b)b=parent[b];
            if(a!=b)parent[b]=a;
        }
        for(j=0;j<s->nv;j++) {
            a=j;while(parent[a]!=a)a=parent[a];b=j;
            while(parent[b]!=b){c=parent[b];parent[b]=a;b=c;}
            for(k=0;k<3;k++)if(s->v[j].xyz[k]<-500 || s->v[j].xyz[k]>500)hidden[a]=1;
        }
        for(j=0;j<s->nv;j++)if(hidden[parent[j]])memset(s->v[j].xyz,0,sizeof(s->v[j].xyz));
    }
}

static unsigned farCases;
static void compareFarParts(const xm14Vertex *input,int n,unsigned short *indices,int t){
    static xm14Vertex a[CV14_VERTS],b[CV14_VERTS];
    static unsigned short original[CV14_TRIS*3];
    xm14Mesh x={0},y={0};
    const size_t bytes=n*sizeof(*input),topology=t*3*sizeof(*indices);
    CHECK(n>0&&n<=CV14_VERTS&&t>=0&&t<=CV14_TRIS);
    memcpy(a,input,bytes);memcpy(b,input,bytes);memcpy(original,indices,topology);
    x.ns=y.ns=1;x.s[0].nv=y.s[0].nv=n;x.s[0].nt=y.s[0].nt=t;
    x.s[0].v=a;y.s[0].v=b;x.s[0].idx=original;y.s[0].idx=indices;
    R_CV14OldHideFarParts(&x);R_CV14HideFarParts(&y);
    CHECK(y.ns==1&&y.s[0].nv==n&&y.s[0].nt==t&&y.s[0].v==b&&y.s[0].idx==indices);
    CHECK(!memcmp(a,b,bytes)&&!memcmp(original,indices,topology));
    ++farCases;
}

static void hideFarControls(void){
    static xm14Vertex v[CV14_VERTS];
    static unsigned short idx[CV14_TRIS*3];
    static const unsigned edge[]={
        0x43f9ffffu,0x43fa0000u,0x43fa0001u,0xc3f9ffffu,0xc3fa0000u,0xc3fa0001u,
        0,0x80000000u,1,0x80000001u,0x7f800000u,0xff800000u,0x7fc01234u
    };
    int n,graph,bits,j,k,t,mask,bit,a,b;
    unsigned q;
    CHECK(sizeof(float)==sizeof(unsigned));
    for(j=0;j<CV14_VERTS;j++){
        v[j].normal[0]=(float)(j+1);
        v[j].uv[1]=(float)(-j);
    }
    /* Every undirected graph and set of far vertices through n=5.
     * Repeated corners encode a single edge. Include isolated vertices. */
    for(n=1;n<=5;n++){
        bits=n*(n-1)/2;
        for(graph=0;graph<(1<<bits);graph++){
            t=bit=0;
            for(a=0;a<n;a++)for(b=0;b<a;b++){
                if(graph&(1<<bit)){
                    idx[3*t]=(unsigned short)a;idx[3*t+1]=(unsigned short)b;
                    idx[3*t+2]=(unsigned short)a;++t;
                }
                ++bit;
            }
            for(mask=0;mask<(1<<n);mask++){
                for(j=0;j<n;j++){
                    v[j].xyz[0]=-.0f;v[j].xyz[1]=500;v[j].xyz[2]=-500;
                    if(mask&(1<<j))v[j].xyz[j%3]=(j&1)?-501.0f:501.0f;
                }
                compareFarParts(v,n,idx,t);
            }
        }
    }
    /* Actual triangles, adjacent binary32 values around both limits
     * on every axis, signed zeros and exceptional inputs. */
    for(j=0;j<6;j++){
        idx[j]=(unsigned short)j;
        for(k=0;k<3;k++)v[j].xyz[k]=(float)(1+j+k);
    }
    for(j=0;j<6;j++)for(k=0;k<3;k++){
        for(q=0;q<sizeof(edge)/sizeof(edge[0]);q++){
            memcpy(&v[j].xyz[k],edge+q,sizeof(float));
            compareFarParts(v,6,idx,2);
        }
        v[j].xyz[k]=(float)(1+j+k);
    }
    /* Same mesh storage, vertex values, sizes and index buffer address.
     * Change which island contains the sole far vertex between calls. */
    v[0].xyz[2]=-501;compareFarParts(v,6,idx,2);
    idx[1]=3;idx[2]=4;idx[3]=1;idx[4]=2;compareFarParts(v,6,idx,2);
    for(j=0;j<CV14_TRIS;j++){
        int corner=j%(CV14_VERTS-2);
        idx[3*j]=(unsigned short)(corner+2);
        idx[3*j+1]=(unsigned short)(corner+1);
        idx[3*j+2]=(unsigned short)corner;
    }
    for(j=0;j<CV14_VERTS;j++)for(k=0;k<3;k++)v[j].xyz[k]=-500;
    compareFarParts(v,CV14_VERTS,idx,CV14_TRIS);
    v[CV14_VERTS-1].xyz[2]=501;
    compareFarParts(v,CV14_VERTS,idx,CV14_TRIS);
    for(j=0;j<CV14_VERTS;j++)v[j].xyz[0]=501;
    compareFarParts(v,CV14_VERTS,idx,CV14_TRIS);
    CHECK(farCases==33866+234+2+3);
}

int main(void){
    label="far mesh";hideFarControls();label="start";
    _setmode(_fileno(stdin),_O_BINARY);
    fileCount=word();CHECK(fileCount<=1024);
    for(int i=0;i<fileCount;i++){
        int n=word();CHECK(n<128&&fread(files[i].path,1,n,stdin)==n);
        n=word();files[i].bytes=n;files[i].data=calloc(1,n+1);
        CHECK(files[i].data&&fread(files[i].data,1,n,stdin)==n);
    }
#ifdef COD1_VIEW_HANDS_MATERIAL_H
    controls();
#endif
    tr.registered=qtrue;enabled.integer=3;
    ri.FS_ReadFile=readFile;ri.FS_FreeFile=releaseFile;ri.Hunk_Alloc=allocate;
    ri.Printf=message;ri.Cvar_Set=setCvar;
    for(int i=0;i<fileCount;i++){
        const char *s=files[i].path;
        if(!strncmp(s,"weapons/sp/",11))single(s+11,"",0);
        if(!strncmp(s,"xmodel/viewmodel_hands_",23)&&strcmp(s+7,"viewmodel_hands_new")&&
           strcmp(s+7,"viewmodel_hands_sten"))single("bar",s+7,0);
    }
    single("bar","",1);single("sten","",1);
    CHECK(profiles+worldOnly>=33&&nations>=13&&plainWorld==2);
    for(int i=0;i<fileCount;i++)free(files[i].data);
    printf("profiles=%d selected=%d bare=%d onlyWorld=%d poses=%d boltAliases=%d surfaces=%d view=%d native=%d world=%d explicit=%d guns=%d\n",
           profiles,nations,plainWorld,worldOnly,poses,boltAliases,surfaceChecks,failView,failNative,failWorld,explicitErrors,weaponErrors);
    CHECK(profiles>=33 && !worldOnly && boltAliases>=2 && poses==profiles*60);
    return 0;
}
'''


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    source_files = parser.add_mutually_exclusive_group(required=True)
    source_files.add_argument("--main", type=Path)
    source_files.add_argument("--manifest", type=Path)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    row, = run_probe(includes(source()), "renderer", args.asan, inputs(args))
    print(row)
    if not row.endswith("view=0 native=0 world=0 explicit=0 guns=0"):
        raise SystemExit(1)
