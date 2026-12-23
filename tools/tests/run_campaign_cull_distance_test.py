"""Replay the CGAME float ABI, view-plane decisions and real BSP traversal."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]

TEST = r"""
#include "q_shared.h"
#include <assert.h>
#include <stdio.h>
#define CULL_IN 0
#define CULL_CLIP 1
#define CULL_OUT 2
#define RDF_NOWORLDMODEL 1
#define RDF_SKYBOXPORTAL 8
typedef struct {int key;} msurface_t;
typedef struct mnode_s {
 int visframe,contents;
 struct mnode_s *children[2];
 vec3_t mins,maxs;
 msurface_t **firstmarksurface;
 int nummarksurfaces;
} mnode_t;
typedef struct {vec3_t origin,axis[3];} orientation_test;
typedef struct {int isCod1;} world_test;
static world_test map;
static struct {
 struct {int rdflags;} refdef;
 struct {int c_leafs;} pc;
 struct {
  int isPortal;
  cplane_t frustum[4];
  orientation_test or;
  vec3_t visBounds[2];
 } viewParms;
 orientation_test or;
 int visCount;
 world_test *world;
} tr;
static struct {int integer;} noCull,*r_nocull=&noCull;
static int surfaces;
static void R_AddWorldSurface(msurface_t *s,int bits){surfaces|=s->key;}
@RENDER@
@IMPORTS@
static int syscall(int kind,int value){
 int args[2]={kind,value};
 switch(kind){
 @DISPATCH@
 default:abort();
 }
}
@CLIENT@
static void check_rotated(int signs){
 vec3_t pt,mins,maxs,box[2]={{-1,-1,-1},{1,1,1}};
 cplane_t p;
 int k,x;
 memset(&tr,0,sizeof(tr));
 tr.world=&map;map.isCod1=1;
 for(k=0;k<4;k++)tr.viewParms.frustum[k].dist=-1000000.0f;
 for(k=0;k<3;k++){
  tr.viewParms.or.axis[0][k]=(signs&(1<<k)?1:-1)*(k?2.0f:1.0f)/3;
  tr.viewParms.or.origin[k]=50*(k-1);
 }
 tr.or.axis[0][0]=0.6f;tr.or.axis[0][1]=0.8f;
 tr.or.axis[1][0]=-0.8f;tr.or.axis[1][1]=0.6f;tr.or.axis[2][2]=1;
 trap_Cod1SetCullDist(7200);assert(R_Cod1FarPlane(&p)&&p.signbits==signs);
 for(x=-3;x<=3;x+=3){
  for(k=0;k<3;k++){
   pt[k]=tr.viewParms.or.origin[k]+(7200+x)*tr.viewParms.or.axis[0][k];
   mins[k]=pt[k]-1;maxs[k]=pt[k]+1;
  }
  VectorCopy(pt,tr.or.origin);
  assert(R_CullPointAndRadius(pt,1)==(x<0?CULL_IN:x>0?CULL_OUT:CULL_CLIP));
  assert(R_CullLocalBox(box)==(x<0?CULL_IN:x>0?CULL_OUT:CULL_CLIP));
  assert(BoxOnPlaneSide(mins,maxs,&p)==(x<0?1:x>0?2:3));
 }
}
static void check_view(int axis,int sign){
 cplane_t p;
 vec3_t pt={0},box[2]={{-1,-1,-1},{1,1,1}};
 float offset=sign*90.0f;
 mnode_t nodes[3]={0};
 msurface_t s[2]={{1},{2}},*refs[]={s,s+1};
 int k,first;
 memset(&tr,0,sizeof(tr));
 tr.world=&map;map.isCod1=1;
 for(k=0;k<4;k++)tr.viewParms.frustum[k].dist=-1000000.0f;
 for(k=0;k<3;k++)tr.or.axis[k][k]=1;
 tr.viewParms.or.axis[0][axis]=(float)sign;
 tr.viewParms.or.origin[axis]=offset;
 trap_Cod1SetCullDist(7200);
 assert(R_Cod1FarPlane(&p)&&p.signbits==(sign>0?1<<axis:0));
 for(k=0;k<9;k++){
  int x=k-4;
  pt[axis]=offset+sign*(7200+x);
  VectorCopy(pt,tr.or.origin);
  assert(R_CullPointAndRadius(pt,1)==(x>1?CULL_OUT:x< -1?CULL_IN:CULL_CLIP));
  assert(R_CullLocalBox(box)==(x>1?CULL_OUT:x<=-1?CULL_IN:CULL_CLIP));
 }
 for(first=0;first<2;first++){
  nodes->children[first]=nodes+1;nodes->children[1-first]=nodes+2;nodes->contents=-1;
  for(k=1;k<3;k++){
   float center=offset+sign*(7200+(k==1?-10:10));
   nodes[k].mins[axis]=center-1;nodes[k].maxs[axis]=center+1;
   nodes[k].nummarksurfaces=1;nodes[k].firstmarksurface=refs+(k-1);
  }
  nodes->mins[axis]=offset+sign*7200-11;nodes->maxs[axis]=offset+sign*7200+11;
  surfaces=tr.pc.c_leafs=0;
  R_RecursiveWorldNode(nodes,0,0,&p);
  assert(surfaces==1&&tr.pc.c_leafs==1);
  noCull.integer=1;R_RecursiveWorldNode(nodes,0,0,&p);
  assert(surfaces==3&&R_CullLocalBox(box)==CULL_CLIP&&R_CullPointAndRadius(pt,1)==CULL_CLIP);
  noCull.integer=0;
 }
 tr.viewParms.isPortal=1;assert(!R_Cod1FarPlane(&p));tr.viewParms.isPortal=0;
 tr.refdef.rdflags=RDF_NOWORLDMODEL;assert(!R_Cod1FarPlane(&p));
 tr.refdef.rdflags=RDF_SKYBOXPORTAL;assert(!R_Cod1FarPlane(&p));tr.refdef.rdflags=0;
 map.isCod1=0;assert(!R_Cod1FarPlane(&p)&&R_CullPointAndRadius(pt,1)==CULL_IN);
 map.isCod1=1;
 trap_Cod1SetCullDist(17.25f);assert(R_Cod1FarPlane(&p)&&p.dist==-107.25f);
 trap_Cod1SetCullDist(0);assert(!R_Cod1FarPlane(&p)&&R_CullLocalBox(box)==CULL_IN);
 trap_Cod1SetCullDist(-1);assert(!R_Cod1FarPlane(&p));
 trap_Cod1SetCullDist(NAN);assert(!R_Cod1FarPlane(&p));
 trap_Cod1SetCullDist(INFINITY);assert(!R_Cod1FarPlane(&p));
}
int main(void){
 int axis;
 for(axis=0;axis<3;axis++){check_view(axis,1);check_view(axis,-1);}
 for(axis=0;axis<8;axis++)check_rotated(axis);
 puts("PASS all 8 view octants, 180 bounds, 12 BSP traversals, overrides, reset and float ABI");
 return 0;
}
"""


def fixture():
    def function(text, start):
        i = text.index(start)
        return text[i:text.index("\n}", i) + 2] + "\n"

    def read(name):
        return (ROOT / "src" / name).read_text(encoding="utf-8")

    math = read("game/q_math.c")
    renderer = read("renderer/tr_main.c")
    world = read("renderer/tr_world.c")
    imports = read("cgame/cg_public.h")
    start = imports.index("typedef enum {")
    imports = imports[start:imports.index("} cgameImport_t;") + len("} cgameImport_t;")]
    host = read("client/cl_cgame.c")
    client = read("cgame/cg_syscalls.c")
    code = function(math, "void SetPlaneSignbits( cplane_t")
    code += function(math, "int BoxOnPlaneSide( vec3_t")
    code += renderer[renderer.index("static float cod1CullDistance;"):renderer.index("/*\n=================\nR_CullLocalBox")]
    code += function(renderer, "int R_CullLocalBox(")
    code += function(renderer, "int R_CullPointAndRadius(")
    code += function(world, "static void R_RecursiveWorldNode(")
    code += next(line for line in host.splitlines() if line.startswith("#define VMF(")) + "\n"
    assert "R_Cod1FarPlane( &farPlane ) ? &farPlane : NULL" in world
    assert "RE_Cod1SetCullDist( 0.0f );" in function(host, "void CL_ShutdownCGame(")
    dispatch = host[host.index("case CG_COD1_SET_CULL_DIST:"):host.index("case CG_R_SETFOG:")]
    calls = function(client, "int PASSFLOAT(") + function(client, "void trap_Cod1SetCullDist(")
    return TEST.replace("@IMPORTS@", imports).replace("@RENDER@", code).replace("@DISPATCH@", dispatch).replace("@CLIENT@", calls)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/Zi", "/fsanitize=address"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "cull.c").write_text(fixture(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I", ROOT / "src/game", "cull.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "cull.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
