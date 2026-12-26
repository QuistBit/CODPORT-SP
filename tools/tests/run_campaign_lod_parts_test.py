"""Verify the ENGINE registration path against paired local XModel v14 records."""
import argparse
from contextlib import ExitStack
from pathlib import Path
import struct
import subprocess
import tempfile
import zipfile

from run_campaign_vehicle_event_test import ROOT, CAMPAIGN

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <fcntl.h>
#include <io.h>
#include "cod1_precache.h"
#include "cod1_model_resource.h"
#include "bg_cod1_turret_pose.h"
int Q_stricmp(const char*a,const char*b){return _stricmp(a,b);}
int Q_stricmpn(const char*a,const char*b,int n){return _strnicmp(a,b,n);}
static void *Z_Malloc(int size){assert(size>0);return calloc(1,size);}
static void Z_Free(void*p){free(p);}
enum {SS_LOADING=1,SS_GAME};
static struct {int state,serverId;} sv={SS_GAME,17};
static int CM_HasV59(void){return 1;}
static const char*paths[2];
static void*blobs[2];
static int sizes[2],reads;
static int FS_ReadFile(const char*name,void**out){
 assert(reads<2&&!strcmp(paths[reads],name));*out=blobs[reads];return sizes[reads++];
}
static void FS_FreeFile(void*p){assert(p==blobs[0]||p==blobs[1]);}
/* Real server code */
static int word(void){
 int n;
 assert(fread(&n,4,1,stdin)==1&&n>=0&&n<=CP_BLOB_MAX);
 return n;
}
static void checkGun(const c1mrResource_t*r,int bipod){
 c1tpStaticPose_t idle,turn,saved;
 c1tpWorldFlash_t a,b;
 c1mrResource_t invalid;
 C1TRModel tags;
 const float zero[3]={0},controls[3]={0,35,0},offset[3]={4,20,7},base[3]={0,42,0};
 assert(C1TR_Tags(r,&tags)&&tags.aim>=0&&tags.flash>=0);
 assert(C1TR_Model(r,&tags)==bipod);
 assert(C1TP_StaticResource(r,zero,&idle)==bipod);
 assert(C1TP_BuildPose(r,zero,0,&idle)&&C1TP_BuildPose(r,controls,0,&turn));
 assert(idle.bones==(bipod?13:3)&&idle.bones==turn.bones&&idle.flash==tags.flash);
 assert(!memcmp(idle.p[tags.aim],turn.p[tags.aim],12));
 assert(C1TP_WorldMuzzle(&idle,offset,base,&a)&&C1TP_WorldMuzzle(&turn,offset,base,&b));
 assert(memcmp(a.forward,b.forward,12)&&C1TP_WorldFlash(&turn,offset,base,&b)==bipod);
 saved=idle;invalid=*r;
 strcpy(invalid.skeleton.boneName[0],"tag_aim");
 assert(!C1TP_BuildPose(&invalid,controls,0,&idle)&&!memcmp(&idle,&saved,sizeof(idle)));
 invalid=*r;invalid.skeleton.parent[tags.flash]=tags.flash;
 assert(!C1TP_BuildPose(&invalid,controls,0,&idle)&&!memcmp(&idle,&saved,sizeof(idle)));
 invalid=*r;strcpy(invalid.skeleton.boneName[tags.flash],"detached");
 assert(C1TP_BuildPose(&invalid,controls,0,&idle)&&idle.flash==-1);
 assert(!C1TP_WorldMuzzle(&idle,offset,base,&a));
}
int main(void){
 int total,loaded=0,spaces=0,guns=0;
 const char*bad[]={""," "," first","last ","a /b","a/ b","a/b /c","one//two","a\tb","x\\y","a:b","x/y?","folder/..","./name"};
 assert(CD_LodPath("sub/asset with spaces")&&!CD_Path("sub/asset with spaces",64));
 assert(!Cod1PrecacheName("xmodel/asset with spaces",1));
 for(unsigned i=0;i<sizeof(bad)/sizeof(*bad);i++)assert(!CD_LodPath(bad[i]));
 _setmode(_fileno(stdin),_O_BINARY);
 total=word();
 for(int i=0;i<total;i++){
  char model[MAX_QPATH]={0},path[sizeof("xmodelparts/")+C1MR_NAME_MAX]={0};
  cod1ModelPrecache_t q={COD1_PRECACHE_VERSION,sizeof(q)};
  cod1ModelResourceReference_t ref={COD1_MODEL_RESOURCE_REFERENCE_VERSION,sizeof(ref),COD1_MODEL_RESOURCE_QUERY};
  cod1ModelResourceReference_t result,valid;
  int len=word(),slot;
  assert(len<MAX_QPATH&&fread(model,1,len,stdin)==len);
  len=word();assert(len<sizeof(path)&&fread(path,1,len,stdin)==len);
  paths[0]=model;paths[1]=path;reads=0;
  for(int j=0;j<2;j++){
   sizes[j]=word();blobs[j]=malloc(sizes[j]);
   assert(blobs[j]&&fread(blobs[j],1,sizes[j],stdin)==sizes[j]);
  }
  strcpy(q.name,model);strcpy(ref.name,model);
  assert(SV_Cod1ModelResourceReference(&ref,&result)==COD1_PRECACHE_UNAVAILABLE);
  slot=SV_Cod1ModelPrecache(&q);
  if(slot!=1)fprintf(stderr,"model=%s registration=%d reads=%d\n",model,slot,reads);
  assert(slot==1&&reads==2&&SV_Cod1ModelPrecache(&q)==1&&reads==2);
  assert(SV_Cod1ModelResourceReference(&ref,&result)==1&&result.slot==1);
  result.operation=COD1_MODEL_RESOURCE_VALIDATE;
  assert(SV_Cod1ModelResourceReference(&result,&valid)==1&&!memcmp(&valid,&result,sizeof(valid)));
  const c1mrResource_t*r=cod1PrecacheBank[0].resource;
  assert(r&&cod1PrecacheBank[0].collision&&r->skeleton.boneCount>0);
  assert(!strcmp(r->model.lodName[0],r->partsName)&&CD_LodPath(r->partsName));
  if(strchr(r->partsName,' ')){assert(!CD_Path(r->partsName,C1MR_NAME_MAX));spaces++;}
  if(!strcmp(model,"xmodel/vehicle_plane_stuka_gun")||
     !strcmp(model,"xmodel/vehicle_tank_panzeriv_machinegun")||
     !strcmp(model,"xmodel/mg42_bipod")){
   checkGun(r,!strcmp(model,"xmodel/mg42_bipod"));guns++;
  }
  SV_Cod1PrecacheClearScene();
  assert(SV_Cod1ModelResourceReference(&result,&valid)==COD1_PRECACHE_STALE);
  loaded++;
  for(int j=0;j<2;j++)free(blobs[j]);
 }
 printf("PASS %d v14 XModel/parts registrations and scene retirement, %d with embedded spaces, %d gun poses\n",loaded,spaces,guns);
 return 0;
}
"""


def corpus(paths):
    rows = []
    with ExitStack() as stack:
        index = {}
        for path in paths:
            pack = stack.enter_context(zipfile.ZipFile(path))
            for info in pack.infolist():
                key = info.filename.lower().replace("\\", "/")
                if key.startswith(("xmodel/", "xmodelparts/")) and not info.is_dir():
                    index[key] = pack, info
        for key, (pack, info) in index.items():
            if not key.startswith("xmodel/"):
                continue
            data = pack.read(info)
            assert data[:2] == b"\x0e\x00"
            name = b"xmodelparts/" + data[30:].split(b"\0", 1)[0].replace(b"\\", b"/")
            asset, part = index[name.decode("ascii").lower()]
            fields = (key.encode("ascii"), name, data, asset.read(part))
            rows.append(b"".join(struct.pack("<I", len(s)) + s for s in fields))
    return struct.pack("<I", len(rows)) + b"".join(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("archives", type=Path, nargs="*")
    args = parser.parse_args()
    dobj = (CAMPAIGN / "src/server/sv_cod1_dobj.inc").read_text(encoding="utf-8")
    bank = (CAMPAIGN / "src/server/sv_cod1_precache.inc").read_text(encoding="utf-8")
    code = dobj[dobj.index("static int CD_String("):dobj.index("static int CD_ModelPath(")]
    code += bank[:bank.index("static int CP_CopyRegisteredModel(")]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "lod.c").write_text(CHECK.replace("/* Real server code */", code), encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags, "/D_CRT_SECURE_NO_WARNINGS",
                        "/I" + str(CAMPAIGN / "src/game"), "/I" + str(ROOT / "src/game"),
                        "/I" + str(CAMPAIGN / "src/qcommon"), "/I" + str(ROOT / "src/qcommon"), "/I" + str(ROOT / "src/server"), "lod.c",
                        "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "lod.exe"], input=corpus(args.archives), check=True, cwd=path)


if __name__ == "__main__":
    main()
