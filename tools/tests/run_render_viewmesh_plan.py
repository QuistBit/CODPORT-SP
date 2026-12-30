"""Synthetic differential C test for the v14 viewmodel surface decoder.

No VFS assets, registration, renderer or game needed. Compare the original
scalar routine with the ordinary, recording and replay paths including every
vertex bit and winding. Inject allocation failures into each ownership class.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
RENDER = ROOT / "src/renderer"

PRELUDE = r"""
#define _CRT_SECURE_NO_WARNINGS
#include <stdlib.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#define CHECK(x) do{if(!(x)){fprintf(stderr,"FAIL line %d: %s\n",__LINE__,#x);exit(1);}}while(0)
static int allocations,deny,live;
static void *reserve(size_t n,size_t width,int clear){
 void *p;
 if(++allocations==deny)return NULL;
 p=clear?calloc(n,width):malloc(n*width);
 CHECK(p);++live;return p;
}
static void release(void *p){if(p){CHECK(live>0);--live;free(p);}}
#define malloc(n) reserve((n),1,0)
#define calloc(n,w) reserve((n),(w),1)
#define free(p) release(p)
"""

MONITOR = r"""
static int reads,normals,points;
static float countedFloat(xm14Reader *r){++reads;return XM14_F32(r);}
static void countedNormal(const float *q,const float *v,float *out){
 ++normals;CV14_Rotate(q,v,out);
}
static void countedPoint(const cv14Transform *t,const float *v,float *out){
 ++points;CV14_Point(t,v,out);
}
#define XM14_F32 countedFloat
#define CV14_Rotate countedNormal
#define CV14_Point countedPoint
"""

# The pre-split scalar implementation, independent of the new dispatcher.
REFERENCE = r"""
#undef XM14_F32
#undef CV14_Rotate
#undef CV14_Point
static int scalar(const void *data,size_t size,const cv14Skeleton *s,xm14Mesh *m) {
    xm14Reader r;int i,j,k,c,a,b,d,faces,bone,bi,totalWeights,expectedWeights,unweighted,expectedUnweighted;
    unsigned short counts[CV14_VERTS];float sums[CV14_VERTS],pos[3],out[3],w;
    xm14Surface *surf;memset(m,0,sizeof(*m));r.p=(const unsigned char*)data;r.n=size;r.at=0;r.ok=1;
    if(XM14_U16(&r)!=14)return 0;m->ns=XM14_U16(&r);if(!m->ns || m->ns>XM14_SURFS)goto bad;
    for(i=0;i<m->ns;i++){
        surf=&m->s[i];XM14_U8(&r);surf->nv=XM14_U16(&r);surf->nt=XM14_U16(&r);XM14_U16(&r);bone=XM14_U16(&r);
        if(!r.ok || !surf->nv || surf->nv>CV14_VERTS || !surf->nt || surf->nt>CV14_TRIS || (bone!=65535 && bone>=s->n))goto bad;
        expectedWeights=expectedUnweighted=-1;
        if(bone==65535){expectedWeights=XM14_U16(&r);expectedUnweighted=XM14_U16(&r);}
        surf->v=(xm14Vertex*)calloc(surf->nv,sizeof(*surf->v));surf->idx=(unsigned short*)calloc(surf->nt*3,sizeof(*surf->idx));
        if(!surf->v || !surf->idx)goto bad;faces=0;
        while(faces<surf->nt){
            c=XM14_U8(&r);if(c<3)goto bad;a=XM14_U16(&r);b=XM14_U16(&r);if(a>=surf->nv || b>=surf->nv)goto bad;
            for(j=2;j<c;j++){
                d=XM14_U16(&r);if(!r.ok || d>=surf->nv)goto bad;
                if(a!=b && a!=d && b!=d){
                    if(faces>=surf->nt)goto bad;
                    /* RTCW front winding: same conversion as PATCH19 statics. */
                    surf->idx[3*faces]=d;surf->idx[3*faces+1]=(unsigned short)((j&1)?b:a);surf->idx[3*faces+2]=(unsigned short)((j&1)?a:b);faces++;
                }a=b;b=d;
            }
        }
        totalWeights=unweighted=0;
        for(j=0;j<surf->nv;j++){
            for(k=0;k<3;k++)pos[k]=XM14_F32(&r);
            for(k=0;k<2;k++)surf->v[j].uv[k]=XM14_F32(&r);
            counts[j]=bone==65535?XM14_U16(&r):0;bi=bone==65535?XM14_U16(&r):bone;
            if(bi>=s->n || counts[j]>8)goto bad;
            CV14_Rotate(s->world[bi].q,pos,surf->v[j].normal);
            for(k=0;k<3;k++)pos[k]=XM14_F32(&r);
            w=counts[j]?XM14_F32(&r):1;if(w<0 || w>1)goto bad;sums[j]=w;
            CV14_Point(&s->world[bi],pos,out);for(k=0;k<3;k++)surf->v[j].xyz[k]=w*out[k];
            totalWeights+=counts[j];if(!counts[j])unweighted++;
        }
        if(bone==65535 && (totalWeights!=expectedWeights || unweighted!=expectedUnweighted))goto bad;
        for(j=0;j<surf->nv;j++){
            for(c=0;c<counts[j];c++){
                bi=XM14_U16(&r);if(bi>=s->n)goto bad;
                for(k=0;k<3;k++)pos[k]=XM14_F32(&r);w=XM14_F32(&r);if(w<0 || w>1)goto bad;
                sums[j]+=w;CV14_Point(&s->world[bi],pos,out);for(k=0;k<3;k++)surf->v[j].xyz[k]+=w*out[k];
            }
            if(fabs(sums[j]-1)>0.001)goto bad;
            for(k=0;k<3;k++)if(!(surf->v[j].xyz[k]>-100000000 && surf->v[j].xyz[k]<100000000))goto bad;
        }
        if(!r.ok)goto bad;
    }
    if(r.ok && r.at==r.n)return 1;
bad:XM14_Free(m);return 0;
}
"""

CASES = r"""
typedef struct {unsigned char b[4096];size_t n;} Packet;
static Packet stream;
static cv14Skeleton sk;
static size_t uvAt,firstBone,extraCount,extraBone,lastWeight,posAt,declared,rigidBone,firstWeight;
static void put8(unsigned x){CHECK(stream.n<sizeof(stream.b));stream.b[stream.n++]=(unsigned char)x;}
static void put16(unsigned x){put8(x);put8(x>>8);}
static void bits32(unsigned x){put16(x);put16(x>>16);}
static void real(float v){unsigned x;memcpy(&x,&v,4);bits32(x);}
static void make(void){
 int i,j,c;
 static const unsigned more[4]={0,1,2,8};
 stream.n=0;put16(14);put16(2);
 for(i=0;i<2;++i){
  put8(3);put16(4);put16(2);put16(42);
  if(!i)rigidBone=stream.n;
  put16(i?65535:0);
  if(i){declared=stream.n;put16(11);put16(1);}
  /* Two degenerate triangles followed by both winding parities. */
  put8(6);put16(0);put16(1);put16(1);put16(2);put16(3);put16(0);
  for(j=0;j<4;++j){
   real(.25f);real(-.75f);real(1);
   if(!i&&!j)uvAt=stream.n;
   real((float)j*.25f);bits32(0x80000000u);
   if(i){
    if(j==3)extraCount=stream.n;
    put16(more[j]);if(j==2)firstBone=stream.n;put16(j%3);
   }
   if(!i&&!j)posAt=stream.n;
   real((float)j);real((float)-j*.5f);real((float)j*.375f);
   if(i&&j){if(j==1)firstWeight=stream.n;real(j==1?.375f:j==2?.25f:0);}
  }
  if(i)for(j=0;j<4;++j)for(c=0;c<(int)more[j];++c){
   if(j==1)extraBone=stream.n;
   put16((j+c+1)%3);real((float)(j+c));real((float)(-3*c));real(.625f);
   lastWeight=stream.n;real(j==1?.625f:j==2?(c?.5f:.25f):.125f);
  }
 }
}
static void pose(int sample){
 int i;
 sk.n=3;
 for(i=0;i<sk.n;++i){
  cv14Transform *t=sk.world+i;
  double a=(sample+3*i)*.013;
  CV14_Identity(t);t->p[0]=(float)(sample-140)*.125f;
  t->p[1]=(float)(7-i);t->p[2]=-.25f*sample;
  t->q[i]=(float)sin(a);t->q[3]=(float)cos(a);
 }
}
static void equalMesh(const xm14Mesh *a,const xm14Mesh *b){
 int i;CHECK(a->ns==b->ns);
 for(i=0;i<a->ns;++i){
  const xm14Surface *x=a->s+i,*y=b->s+i;
  CHECK(x->nv==y->nv&&x->nt==y->nt&&x->v!=y->v&&x->idx!=y->idx);
  CHECK(!memcmp(x->v,y->v,x->nv*sizeof(*x->v)));
  CHECK(!memcmp(x->idx,y->idx,x->nt*3*sizeof(*x->idx)));
 }
}
static void emptyMesh(const xm14Mesh *m){
 static const xm14Mesh blank={0};CHECK(!memcmp(m,&blank,sizeof(*m)));
}
static int compare(const Packet *src,cv14MeshPlan **owner,int expected){
 xm14Mesh a,b,c;int ok,actual;
 int capture=*owner==NULL;
 deny=0;
 ok=scalar(src->b,src->n,&sk,&a);
 if(expected>=0)CHECK(ok==expected);
 CHECK(CV14_Mesh(src->b,src->n,&sk,&b)==ok);
 if(ok)equalMesh(&a,&b);else emptyMesh(&b);
 reads=points=normals=0;
 actual=CV14_BakeMesh(src->b,src->n,&sk,&c,owner);
 CHECK(actual==ok);
 if(ok){
  equalMesh(&a,&c);
  if(src==&stream){
   CHECK(points==19&&normals==8);
   CHECK(reads==(capture?111:0));
   CHECK(c.s[0].idx[0]==3&&c.s[0].idx[1]==1&&c.s[0].idx[2]==2);
   CHECK(c.s[0].idx[3]==0&&c.s[0].idx[4]==3&&c.s[0].idx[5]==2);
  }
  /* Simulate visibility collapsing or replacing the writable frame. */
  memset(c.s[0].v,0xa7,c.s[0].nv*sizeof(*c.s[0].v));
  memset(c.s[0].idx,0xa7,c.s[0].nt*3*sizeof(*c.s[0].idx));
 }else emptyMesh(&c);
 XM14_Free(&a);XM14_Free(&b);XM14_Free(&c);
 return ok;
}
static void invalid(size_t pos,unsigned value,int width){
 Packet bad=stream;
 cv14MeshPlan *p=NULL;
 int i;
 for(i=0;i<width;++i)bad.b[pos+i]=(unsigned char)(value>>(8*i));
 CHECK(!compare(&bad,&p,0)&&!p&&!live);
}
static void decodeCases(void){
 cv14MeshPlan *p=NULL,*same;
 Packet copy=stream;
 unsigned i;
 for(i=0;i<299;i++){
  pose(i);CHECK(compare(&stream,&p,1)&&p);
 }
 same=p;
 CHECK(compare(&copy,&p,1)&&!reads&&p==same); /* different buffer */
 copy.b[uvAt+3]=0x3f;
 CHECK(compare(&copy,&p,1)&&reads==111);
 CHECK(compare(&copy,&p,1)&&!reads);
 copy.b[firstBone]=3;
 CHECK(!compare(&copy,&p,0)&&!p&&!live); /* same buffer, new contents */
 copy=stream;
 CHECK(compare(&copy,&p,1)&&p);
 sk.n=2;CHECK(!compare(&copy,&p,0)&&!p&&!live);
 pose(0);CHECK(compare(&stream,&p,1));same=p;
 sk.world[0].p[0]=100000000.0f;
 CHECK(!compare(&stream,&p,0)&&p==same&&!reads);
 sk.world[0].p[0]=-100000000.0f;
 CHECK(!compare(&stream,&p,0)&&p==same&&!reads);
 {unsigned bits=0x7fc00000u;memcpy(&sk.world[0].p[0],&bits,4);}
 CHECK(!compare(&stream,&p,0)&&p==same&&!reads);
 pose(1);CHECK(compare(&stream,&p,1)&&p==same);
 CV14_FreeMeshPlan(p);p=NULL;CHECK(!live);
 for(i=0;i<stream.n;i++){
  copy=stream;copy.n=i;CHECK(!compare(&copy,&p,0)&&!p&&!live);
 }
 copy=stream;copy.n++;CHECK(!compare(&copy,&p,0)&&!p&&!live);
 invalid(0,13,2);invalid(2,XM14_SURFS+1,2);
 invalid(5,CV14_VERTS+1,2);invalid(7,CV14_TRIS+1,2);invalid(7,1,2);
 invalid(rigidBone,3,2);invalid(13,2,1);invalid(14,4,2);
 invalid(uvAt,0x7fc01234u,4);invalid(posAt,0x7f800000u,4);
 invalid(extraCount,9,2);invalid(firstBone,3,2);invalid(extraBone,3,2);
 invalid(declared,10,2);invalid(declared+2,2,2);
 invalid(firstWeight,0xbf800000u,4);invalid(lastWeight,0x40000000u,4);
 invalid(lastWeight,0,4);invalid(lastWeight,0xff800000u,4);
 for(i=0;i<stream.n;++i){
  copy=stream;copy.b[i]^=0x40;
  if(compare(&copy,&p,-1))CHECK(compare(&copy,&p,1)&&!reads);
  CV14_FreeMeshPlan(p);p=NULL;CHECK(!live);
 }
}
static void allocationCases(void){
 cv14MeshPlan *p=NULL;
 xm14Mesh out,ref;
 int i,valid,held;
 pose(7);deny=0;CHECK(scalar(stream.b,stream.n,&sk,&ref));
 for(i=1;i<=10;i++){
  /* Plan header, rigid v/idx, weighted v/idx and influences are
   * optional. Output vertex/index pairs remain mandatory. */
  valid=i!=2&&i!=3&&i!=6&&i!=7;
  allocations=points=normals=0;deny=i;
  CHECK(CV14_BakeMesh(stream.b,stream.n,&sk,&out,&p)==valid);
  CHECK(!p);
  if(valid){CHECK(points==19&&normals==8);equalMesh(&ref,&out);}
  else emptyMesh(&out);
  XM14_Free(&out);CHECK(live==4);
 }
 deny=0;CHECK(CV14_BakeMesh(stream.b,stream.n,&sk,&out,&p)&&p);
 XM14_Free(&out);held=live;
 for(i=1;i<=4;i++){
  allocations=0;deny=i;
  CHECK(!CV14_BakeMesh(stream.b,stream.n,&sk,&out,&p));
  emptyMesh(&out);CHECK(live==held&&p);
 }
 deny=0;CHECK(CV14_BakeMesh(stream.b,stream.n,&sk,&out,&p));equalMesh(&ref,&out);
 XM14_Free(&out);XM14_Free(&ref);CV14_FreeMeshPlan(p);CHECK(!live);
}
"""

ROUTING = r"""
typedef unsigned char byte;
#define MAX_QPATH 96
typedef struct { int unused; } cv709Receipt;
static int fsGets,fsDrops,observations;
static int getBytes(const char *path,void **out){
 ++fsGets;*out=NULL;
 if(strstr(path,"missing"))return -1;
 *out=malloc(stream.n);CHECK(*out);memcpy(*out,stream.b,stream.n);
 return (int)stream.n;
}
static void dropBytes(void *p){++fsDrops;free(p);}
static struct { int (*FS_ReadFile)(const char*,void**);void (*FS_FreeFile)(void*); } ri={getBytes,dropBytes};
static int CW_ViewPath(char *p,const char *name,const char *prefix,int option){
 (void)option;
 if(!*name||strlen(name)+strlen(prefix)>=MAX_QPATH)return 0;
 strcpy(p,prefix);strcat(p,name);return 1;
}
static void R_CV14CaptureFile(cv709Receipt *r,const char *p,int n,const void *q){
 (void)r;(void)p;(void)n;(void)q;++observations;
}
/* The other optional plans have separate owners, unused by this test. */
#define R_CV14DropPosePlans(...) ((void)0)
@INPUT@
static int part(xm14Model *model,cv14Skeleton *sk,xm14Mesh *mesh,cv14BakeFile *files){
 char path[MAX_QPATH];void *data=NULL;int n,ok;
@PART@
}
static void routing(void){
 cv14BakeFile files[8]={0};
 xm14Model model={0};
 xm14Mesh out,ref;
 int i;
 pose(7);deny=0;CHECK(scalar(stream.b,stream.n,&sk,&ref));
 strcpy(model.lod[0],"synthetic");model.ns[0]=2;
 for(i=0;i<5;i++){
  reads=points=normals=0;CHECK(part(&model,&sk,&out,files+2));
  CHECK(reads==(i<2?111:0)&&points==19&&normals==8);
  CHECK(!!files[4].meshPlan==(i>0)&&!files[7].meshPlan);
  equalMesh(&ref,&out);XM14_Free(&out);
 }
 CHECK(fsGets==1&&fsDrops==1&&observations==1);
 CHECK(part(&model,&sk,&out,NULL));equalMesh(&ref,&out);XM14_Free(&out);
 CHECK(fsGets==2&&fsDrops==2&&observations==1);
 allocations=0;deny=2; /* FS succeeded, copying its result failed */
 CHECK(part(&model,&sk,&out,files+5));equalMesh(&ref,&out);XM14_Free(&out);
 CHECK(!files[7].data&&!files[7].meshPlan&&fsGets==3&&fsDrops==3);
 deny=0;
 CHECK(part(&model,&sk,&out,files+5));XM14_Free(&out);
 CHECK(part(&model,&sk,&out,files+5));XM14_Free(&out);
 CHECK(files[7].meshPlan&&files[7].meshPlan!=files[4].meshPlan);
 files[4].data[extraBone]=3;
 CHECK(!part(&model,&sk,&out,files+2)&&!files[4].meshPlan);emptyMesh(&out);
 CHECK(part(&model,&sk,&out,files+5));equalMesh(&ref,&out);XM14_Free(&out);
 strcpy(model.lod[0],"second");
 CHECK(part(&model,&sk,&out,files+5));CHECK(!files[7].meshPlan);XM14_Free(&out);
 model.ns[0]=3;CHECK(!part(&model,&sk,&out,files+5));XM14_Free(&out);
 strcpy(model.lod[0],"missing");
 CHECK(!part(&model,&sk,&out,files+5)&&!files[7].meshPlan);
 XM14_Free(&ref);
 @FREE@
 CHECK(!live);
}
int main(void){
 make();decodeCases();allocationCases();routing();
 printf("PASS v14 mesh: 299 changing poses, %zu truncations and mutations, ownership and replay\n",stream.n);
 return 0;
}
"""


def fixture():
    header = (RENDER / "cod1_viewmodel14.h").read_text(encoding="utf-8")
    renderer = (RENDER / "tr_cod1_viewmodel.h").read_text(encoding="utf-8")
    start = header.index("/* A single registration may read the same private surface stream")
    header = header[:start] + MONITOR + header[start:]
    # Use the actual raw slot, FS reader and mesh branch. Keep unrelated
    # clip or skeleton plans outside this narrow compilation.
    slot = renderer.index("    cv709Receipt *receipt;\n")
    file_type = renderer[renderer.rindex("typedef struct {", 0, slot):slot] + "    cv709Receipt *receipt;\n} cv14BakeFile;\n"
    section = renderer.index("static int R_CV14ReadInput(")
    raw = renderer[section:renderer.index("\n}", renderer.index("static void R_CV14ReleaseInput(", section)) + 2]
    begin = renderer.index('    if(!CW_ViewPath(path,model->lod[0],"xmodelsurfs/",0))')
    part = renderer[begin:renderer.index("\n}", begin)]
    cleanup = renderer[renderer.index("    for(i=0;i<8;i++)free(files[i].data);"):]
    cleanup = cleanup[:cleanup.index("    if(pose.md3[0])")]
    assert "CV14_FreeMeshPlan(files[i].meshPlan)" in cleanup
    code = ROUTING.replace("@INPUT@", file_type + raw).replace("@PART@", part).replace("@FREE@", cleanup)
    return "\n".join((PRELUDE, header, REFERENCE, CASES, code))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("--source-only", action="store_true")
    args = parser.parse_args()
    code = fixture()
    if args.source_only:
        print("Generated v14 mesh fixture", len(code))
        return
    with tempfile.TemporaryDirectory() as work:
        (Path(work) / "mesh.c").write_text(code, encoding="utf-8")
        flags = ["/Zi", "/Od", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(RENDER), "mesh.c", "/link", "/incremental:no"],
                       cwd=work, check=True)
        subprocess.run([Path(work) / "mesh.exe"], cwd=work, check=True)


if __name__ == "__main__":
    main()
