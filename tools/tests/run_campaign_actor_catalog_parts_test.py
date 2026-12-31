"""Verify campaign CGAME composition changes against full DObj reconstruction."""
import argparse
from pathlib import Path
import struct
import subprocess
import tempfile
import zipfile

import run_campaign_actor_catalog_test as catalog
import run_dobj_bone_query_test as training

ROOT = Path(__file__).resolve().parents[2]
CLIENT = ROOT / "tools/source-revisions/campaign/src/cgame"


def source():
    def block(s, begin, end):
        start = s.index(begin)
        return s[start:s.index(end, start)]

    actor = (CLIENT / "cg_cod1_face_unmounted_actor.inc").read_text(encoding="utf-8")
    resource = (CLIENT / "cg_cod1_face_resource40.inc").read_text(encoding="utf-8")
    query = (ROOT / "tools/tests/dobj_bone_query_test.c").read_text(encoding="utf-8")
    # Keep production snapshot validation, both wire families, the actual
    # asset decoders and the complete registration path. The trap fixtures
    # emulate only the surrounding engine and its synchronous invalidations.
    return ("#define COD1_TOWER_GREETING\n" + catalog.FIXTURE.split("static int trap_FS_FOpenFile(")[0] +
            block(query, "typedef struct {\n    unsigned magic,tick,slot,generation,kind,models,bone,bones;",
                  "static void controlled_eye(").replace("CHECK(", "assert(") +
            FILES + actor[:actor.index('#include "cg_cod1_face_resource40.inc"')] +
            block(catalog.FIXTURE, "static int trap_R_RegisterCod1TurretActor(", "static int bank(") +
            resource + "\n#endif\n" +
            block(catalog.FIXTURE, "static void reset(void)", "static int draw(void)") + CHECKS)


FILES = r"""
#define CGTA_CACHE 16
enum { MODELS=6, FILES_MAX=MODELS*2+47+C1ASB14_COUNT };
static c1at14Input_t files[MODELS];
static char paths[FILES_MAX][140];
static void *bytes[FILES_MAX];
static size_t sizes[FILES_MAX];
static int failedOpen,interrupt,effect,step,closes,animReads;
static void CGFA4_Reset(void);
static void CGSP_Reset(void){}
static void boundary(void){
    if(++step!=interrupt)return;
    switch(effect){
    case 1:CGFA4_Reset();break;
    case 2:a.entities[0].cod1TurretActorGeneration++;break;
    case 3:text[a.entities[0].cod1TurretActorConfig][6]='Q';break;
    case 4:cg.snap=NULL;break;
    case 5:a.entities[1]=a.entities[0];a.numEntities++;break;
    case 6:cgs.cod1MapEntities=0;break;
    default:assert(0);
    }
}
static int trap_FS_FOpenFile(const char *s,fileHandle_t *f,int mode){
    ++reads;assert(mode==FS_READ);boundary();
    if(reads==failedOpen)return -1;
    for(int i=0;i<FILES_MAX;i++)if(!strcmp(paths[i],s)){
        *f=i+1;
        if(i>=2*MODELS)++animReads;
        return (int)sizes[i];
    }
    return -1;
}
static void trap_FS_Read(void *p,int n,fileHandle_t f){
    assert(f>0&&f<=FILES_MAX&&n==(int)sizes[f-1]);
    memcpy(p,bytes[f-1],n);boundary();
}
static void trap_FS_FCloseFile(fileHandle_t f){
    assert(f>0&&f<=FILES_MAX);++closes;boundary();
}
"""


CHECKS = r"""
static unsigned comparisons;
static const char *gun[2]={"weapon_thompson","weapon_m1carbine"};
static void list(void){
    for(int i=0;i<2;i++)printf("xmodel/%s\n",gun[i]);
    for(int i=0;i<47;i++)printf("xanim/%s\n",C1AFU14_Name(i));
    for(int i=0;i<C1ASB14_COUNT;i++)printf("xanim/%s\n",c1asb14Names[i]);
}
static void assets(void){
    FILE *f=fopen("witness.bin","rb");
    static c1mrModelHeader_t model[MODELS];
    assert(f&&fread(&witness,sizeof(witness),1,f)==1&&witness.models==4);
    fclose(f);
    for(unsigned i=0;i<MODELS;i++){
        c1at14Input_t *in=files+i;
        in->modelName=i<4?witness.model[i]:gun[i-4];
        in->tag=i<4?witness.attachment[i]:"tag_weapon_right";
        bytes[2*i]=read_asset(i,"model",sizes+2*i);
        bytes[2*i+1]=read_asset(i,"parts",sizes+2*i+1);
        in->model=bytes[2*i];in->modelBytes=sizes[2*i];
        in->parts=bytes[2*i+1];in->partsBytes=sizes[2*i+1];
        assert(C1MR_DecodeModel(in->model,in->modelBytes,model+i));
        in->partsName=model[i].lodName[0];
        if(i<4)assert(!strcmp(in->partsName,witness.parts[i]));
        sprintf(paths[2*i],"xmodel/%s",in->modelName);
        sprintf(paths[2*i+1],"xmodelparts/%s",in->partsName);
    }
    for(unsigned i=0;i<47+C1ASB14_COUNT;i++){
        unsigned k=2*MODELS+i;
        bytes[k]=read_asset(i,"anim",sizes+k);
        sprintf(paths[k],"xanim/%s",i<47?C1AFU14_Name(i):c1asb14Names[i-47]);
    }
}
static void clear(void){
    reset();
    cgs.cod1MapEntities=1;
    failedOpen=interrupt=step=closes=animReads=0;
}
static void compare(const c1ad14Resource_t *model,const c1at14Input_t in[8],unsigned n,int captured){
    static c1aw14Pose_t actual,expected;
    c1ad14Resource_t *reference=NULL;
    assert(C1AD14_Create(in,n,&reference));
    const c1at14Resource_t *current=model->assembly,*raw=reference->assembly;
    c1dtTopology_t topology=raw->topology;
    assert(n==current->count&&n==current->topology.modelCount);
    for(unsigned i=0;i<n;i++){
        assert(current->topology.models[i].resource==current->part+i);
        topology.models[i].resource=current->part+i;
        assert(!strcmp(current->tag[i],raw->tag[i]));
        assert(!memcmp(current->part+i,raw->part+i,sizeof(current->part[i])));
        assert(!memcmp(current->bind+i,raw->bind+i,sizeof(current->bind[i])));
        assert(!memcmp(model->raw[i],reference->raw[i],sizeof(*model->raw[i])));
    }
    assert(!memcmp(&current->topology,&topology,sizeof(topology)));
    assert(C1AD14_Build(model,witness.accum,topology.boneCount,&actual));
    assert(C1AD14_Build(reference,witness.accum,topology.boneCount,&expected));
    assert(!memcmp(&actual,&expected,sizeof(actual)));
    if(captured){
        assert(actual.bones==witness.bones);
        for(unsigned k=0;k<witness.bones;k++){
            assert(!memcmp(actual.q[k],witness.pose.q[k],sizeof(actual.q[k])));
            assert(!memcmp(actual.matrix[k],witness.pose.matrix[k],sizeof(actual.matrix[k])));
        }
    }
    C1AD14_Free(reference);++comparisons;
}
static cgfa4Resource_t *request(const char *order,const char *last,int wire,int config,
                              int success,int filesExpected,int registered){
    cgfa4Lease_t lease={0};c1at14Input_t input[8]={0};
    unsigned n=(unsigned)strlen(order);
    char *t=text[config];int before=regs;
    assert(n>0&&n<=8);
    install(config,1,wire,578);
    strcpy(t,config==CS_COD1_JUMPER?"j:1:0:578:2|c1ta1|":"c1ta1|");
    for(unsigned i=0;i<n;i++){
        unsigned k=order[i]-'0';
        assert(k<MODELS);
        input[i]=files[k];
        if(i+1==n&&last)input[i].tag=last;
        sprintf(t+strlen(t),"%s%s@%s",i?"|":"",input[i].modelName,input[i].tag);
    }
    lease.revision=cgfa4Revision;lease.snapshot=cg.snap;lease.actor=a.entities[0];
    strcpy(lease.config,t);
    assert(CGFA4_Current(&lease));
    reads=closes=animReads=step=0;
    cgfa4Resource_t *r=CGFA4_Resource(&lease);
    if(!!r!=success||reads-animReads!=filesExpected||regs-before!=registered)
        fprintf(stderr,"%s wire=%d ok=%d reads=%d anim=%d regs=%d step=%d\n",order,wire,
                !!r,reads,animReads,regs-before,step);
    assert(!!r==success&&reads-animReads==filesExpected&&regs-before==registered);
    assert(closes==reads-!!failedOpen);
    if(r){
        cod1TurretActorResourceState_t def;
        assert(CGFA4_Current(&lease)&&r->handle&&r->resource);
        assert(C1TAW_Composition(strstr(t,"c1ta1|"),&def));
        assert(!memcmp(&def,&r->definition,sizeof(def)));
        compare(r->resource,input,n,!last&&!strcmp(order,"0123"));
    }
    return r;
}
static cgfa4Resource_t *source(const char *order,int loads,int reg){
    return request(order,NULL,29,C1TAW_ConfigIndex(8),1,loads,reg);
}
static void transitions(void){
    int c=C1TAW_ConfigIndex(8);
    clear();
    cgfa4Resource_t *armed=source("01234",10,1);
    cgfa4Resource_t *dead=source("0123",0,1);
    assert(armed!=dead&&armed->handle!=dead->handle);
    assert(dead->resource->assembly!=armed->resource->assembly);
    for(int i=0;i<4;i++)assert(dead->resource->raw[i]!=armed->resource->raw[i]);
    assert(source("01234",0,0)==armed);
    assert(source("0132",0,1)!=dead);
    request("01234","tag_unavailable_attachment",29,c,0,0,0);
    assert(source("01234",0,0)==armed);
    request("01234","tag_weapon_left",29,c,1,0,1);
    assert(source("01235",2,1)!=armed);
    assert(request("0123",NULL,29,C1TAW_ConfigIndex(100),1,0,0)==dead);
    assert(!dead->bank.count&&!armed->bank.count);
    assert(request("0123",NULL,25,c,1,0,0)==dead);
    assert(animReads==47+C1ASB14_COUNT&&dead->bank.count==C1ASB14_LEAVES&&!armed->bank.count);
    cgfa4Resource_t *face=request("0123",NULL,4,c,1,0,1);
    assert(face!=dead&&face->bank.count==47&&source("0123",0,0)==dead);
    clear();
    face=request("0123",NULL,4,c,1,8,1);
    assert(face->bank.count==47);
    assert(!source("01234",2,1)->bank.count);
    clear();
    request("0123",NULL,29,CS_COD1_JUMPER,1,8,1);
    source("0123",8,1);
    source("01234",2,1);
    request("01234",NULL,29,CS_COD1_JUMPER,1,10,1);
    assert(cgfa4Catalogs[0].count==2);
}
static void interrupted(void){
    int c=C1TAW_ConfigIndex(8);
    for(int failure=1;failure<=6;failure++)for(int k=1;k<=6;k++){
        clear();source("0123",8,1);
        interrupt=k;effect=failure;
        request("01234",NULL,29,c,0,k<=3?1:2,0);
        assert(cgfa4Catalogs[0].count==(failure!=1));
        cg.snap=&a;a.numEntities=1;cgs.cod1MapEntities=1;interrupt=0;
        source("01234",failure==1?10:2,1);
    }
    for(int i=1;i<=6;i++){
        clear();source("01234",10,1);fail=i;
        request("0123",NULL,29,c,0,0,1);
        assert(cgfa4Catalogs[0].count==(i!=4));
        fail=0;cg.snap=&a;a.numEntities=1;
        source("0123",i==4?8:0,1);
    }
    for(int i=1;i<=2;i++){
        clear();source("0123",8,1);failedOpen=i;
        request("01234",NULL,29,c,0,i,0);
        assert(cgfa4Catalogs[0].count==1);
        failedOpen=0;source("01234",2,1);
    }
    clear();source("0123",8,1);interrupt=2;effect=1;
    request("0123",NULL,25,c,0,0,0);
    assert(!cgfa4Catalogs[0].count&&!cgfa4Ready);
    interrupt=0;source("0123",8,1);
}
static void identities(void){
    const int c=C1TAW_ConfigIndex(8);
    cgfa4Lease_t lease={0};
    clear();
    cgfa4Resource_t *all=source("01234",10,1);
    lease.revision=cgfa4Revision;lease.snapshot=cg.snap;lease.actor=a.entities[0];
    strcpy(lease.config,text[c]);
    ++a.entities[0].cod1TurretActorGeneration;
    assert(!CGFA4_Resource(&lease));
    lease.actor=a.entities[0];
    assert(CGFA4_Resource(&lease)==all&&regs==1);
    ++lease.actor.cod1TurretEpochLo;
    assert(!CGFA4_Resource(&lease));
    lease.actor=a.entities[0];
    /* A differently cased path must reach the filesystem. Our provider
     * intentionally has no such spelling. No registration is published. */
    text[c][6]='C';strcpy(lease.config,text[c]);reads=0;
    assert(!CGFA4_Resource(&lease)&&reads==1&&regs==1);
    text[c][6]='c';strcpy(lease.config,text[c]);
    assert(CGFA4_Resource(&lease)==all);
    CGFA4_Reset();assert(!CGFA4_Resource(&lease));
    source("01234",10,1);
    /* Opaque or incomplete registrations are not sources. Re-read only
     * the unconfirmed part, or rebuild the whole composition. */
    for(unsigned i=0;i<6;i++){
        clear();all=source("01234",10,1);
        c1at14Resource_t *a=all->resource->assembly;
        switch(i){
        case 0:--all->definition.size;break;
        case 1:--all->definition.partCount;break;
        case 2:--all->definition.version;break;
        case 3:all->handle=0;break;
        case 4:--a->count;break;
        case 5:a->part[0].model.lodName[0][0]=0;break;
        }
        source("0123",i==5?2:8,1);
    }
    for(unsigned i=0;i<2;i++){
        clear();all=source("01234",10,1);
        if(i)all->resource->raw[1]->magic=0;
        else --all->resource->assembly->bind[1].n;
        request("0123",NULL,29,c,0,0,0);
        assert(cgfa4Catalogs[0].count==1);
    }
    /* File lengths must remain authoritative on a mixed read. */
    for(unsigned i=8;i<10;i++)for(unsigned j=0;j<3;j++){
        clear();source("0123",8,1);
        size_t saved=sizes[i];
        sizes[i]=j==0?0:j==1?1:16u*1024*1024+1;
        request("01234",NULL,29,c,0,i==8?1:2,0);
        sizes[i]=saved;
        assert(cgfa4Catalogs[0].count==1);
        source("01234",2,1);
    }
}
int main(int argc,char **argv){
    if(argc==2&&!strcmp(argv[1],"--list")){list();return 0;}
    assert(C1ASB14_COUNT==60);
    assets();transitions();interrupted();identities();clear();
    for(unsigned i=0;i<FILES_MAX;i++)free(bytes[i]);
    printf("PASS registered CGAME parts, %u dense comparisons and %u witness bones\n",comparisons,witness.bones);
    return 0;
}
"""


def assets(folder, main, names, evidence=training.EVIDENCE):
    training.extract(folder, main, evidence)
    wanted = {name.lower() for name in names}
    data = {}
    # Use the same ordered PK3 precedence for both halves of a model.
    for archive in sorted(main.glob("*.pk3"), key=lambda p: p.name.lower()):
        with zipfile.ZipFile(archive) as pack:
            for path in pack.namelist():
                key = path.lower().replace("\\", "/")
                if key in wanted:
                    data[key] = pack.read(path)
    parts = []
    for i, key in enumerate(names[:2]):
        raw = data[key.lower()]
        assert struct.unpack_from("<H", raw)[0] == 14
        parts.append("xmodelparts/" + raw[30:raw.index(0, 30)].decode("ascii").lower())
        (folder / f"{i+4}.model").write_bytes(raw)
    for i, name in enumerate(names[2:]):
        (folder / f"{i}.anim").write_bytes(data[name.lower()])
    for archive in sorted(main.glob("*.pk3"), key=lambda p: p.name.lower()):
        with zipfile.ZipFile(archive) as pack:
            for path in pack.namelist():
                key = path.lower().replace("\\", "/")
                if key in parts:
                    (folder / f"{parts.index(key)+4}.parts").write_bytes(pack.read(path))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--main", type=Path, required=True, help="Local install with original PK3 files")
    parser.add_argument("--evidence", type=Path, default=training.EVIDENCE, help="Archived Training tag witness directory")
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        (folder / "test.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", *flags,
                        "/DWIN32", "/D_WINDOWS", "/D_CRT_SECURE_NO_WARNINGS",
                        "/I" + str(CLIENT.parent / "game"), "/I" + str(ROOT / "src/game"),
                        "/I" + str(ROOT / "src/cgame"), "test.c", "/link", "/incremental:no",
                        "/STACK:4194304"], check=True, cwd=folder)
        exe = folder / "test.exe"
        names = subprocess.check_output([exe, "--list"], cwd=folder, text=True).splitlines()
        assets(folder, args.main, names, args.evidence)
        subprocess.run([exe], check=True, cwd=folder)


if __name__ == "__main__":
    main()
