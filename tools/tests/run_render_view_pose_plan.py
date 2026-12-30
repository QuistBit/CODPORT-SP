"""Differential tests of one merged view bake. No archives or renderer context."""
import argparse
import struct
from run_render_material_common import ROOT, run_probe


def anim(frames, loop=False, dense=False, notes=False, shift=0):
    """Three bones, signed full/simple Q, constant, empty and sparse tracks."""
    count = frames + int(loop)
    data = bytearray(struct.pack("<HHHBHBB", 14, frames, 3, loop, 24, 3, 2))
    data += b"tag_torso\0tag_weapon\0unused\0"
    marks = {}

    def keys(name, ids, fmt, make):
        data.extend(struct.pack("<H", len(ids)))
        if 1 < len(ids) < count:
            marks[name + "ids"] = len(data)
            data.extend(struct.pack("<" + ("H" if count > 256 else "B") * len(ids), *ids))
        for i in ids:
            marks[name] = len(data)
            data.extend(struct.pack("<" + fmt, *make(i)))

    sparse = (0, count // 2, count - 1)
    first = range(count) if dense else sparse
    keys("q", first, "hhh", lambda i: (shift + 2 * i, 12 - i, -1500))
    keys("v", sparse, "fff", lambda i: (-0.0, i / 3, -15.75 + i))
    keys("sq", sparse, "h", lambda i: (i * 3 - 8000,))
    keys("sv", first, "fff", lambda i: (i - 50, -i / 7, 0.5))
    keys("c", [0], "hhh", lambda i: (2, 1, -3))
    keys("nil", [], "fff", lambda i: ())
    data += b"\x02abc" if notes else b"\0"
    return bytes(data), marks


def many_bones():
    """Cover both sides of each bitset byte and the final supported bone."""
    data = bytearray(struct.pack("<HHHBH", 14, 3, 128, 0, 20))
    data += b"\x55" * 16 + b"\xaa" * 16
    for i in range(128):
        data += b"bone" + str(i).encode("ascii") + b"\0"
    for i in range(128):
        data += struct.pack("<HBB", 2, 0, 2)
        if i & 1:
            data += struct.pack("<hh", i, -i)
        else:
            data += struct.pack("<hhhhhh", i, 333, -15, 2, i, 127)
        data += struct.pack("<H", 0)
    return bytes(data) + b"\0"


def parts():
    return (struct.pack("<HHHBfffhhh", 14, 1, 1, 0, -0.0, 7.5, 1.0, 101, -333, 414) +
            b"tag_weapon\0" + bytes(range(24)) + b"slide\0" + bytes(range(24)))


def vectors():
    dense, marks = anim(7, dense=True)
    short, short_marks = anim(256)
    wide, wide_marks = anim(256, True)
    skeleton = parts()
    examples = {
        "many": many_bones(), "dense": dense, "changed": anim(7, dense=True, shift=71)[0],
        "shortIds": short, "wideIds": wide, "loopMax": anim(4095, True)[0],
        "loopNote": anim(8, True, notes=True)[0],
        "plainParts": skeleton, "classified": skeleton + b"\x00\xfe",
        "shortClass": skeleton + b"\x01", "parentErr": skeleton[:6] + b"\1" + skeleton[7:],
        "badTail": dense[:-1] + b"\1", "extraTail": dense + b"\0",
        "overflow": anim(4096, True)[0],
    }

    def bad(name, stream, offset, overwrite):
        examples[name] = stream[:offset] + overwrite + stream[offset + len(overwrite):]

    bad("badQ", dense, marks["q"], struct.pack("<hhh", 32767, 32767, 32767))
    bad("badF", dense, marks["v"], struct.pack("<I", 0x7fc00000))
    bad("badFlags", dense, 6, b"\x02")
    bad("badIds", short, short_marks["qids"] + 1, b"\x00")
    bad("badWideIds", wide, wide_marks["qids"] + 4, struct.pack("<H", 257))
    return "\n".join(
        "static const byte " + name + "[]={" + ",\n".join(
            ",".join(map(str, buf[i:i+48])) for i in range(0, len(buf), 48)) + "};"
        for name, buf in examples.items())


PREFIX = r'''
#include <stdio.h>
#include <stdlib.h>
#include "cod1_xmodel14.h"
static int floats;
static float readFloat(xm14Reader *r){++floats;return XM14_F32(r);}
#define XM14_F32 readFloat
#include "cod1_viewmodel14.h"
#undef XM14_F32
#if defined(__SSE__) || defined(_M_IX86) || defined(_M_X64)
#include <xmmintrin.h>
#endif
#define CHECK(c) do{if(!(c)){fprintf(stderr,"%d: %s\n",__LINE__,#c);exit(2);}}while(0)
typedef unsigned char byte;
#define MAX_QPATH 64
typedef struct {int count;} cv709Receipt;
static int reads,released,fullPose,fullParts,alive,attempt,failAt,enabled;
static int bytes;
static const void *input;
static void useSource(const void *src,int size){input=src;bytes=size;}
static int readFile(const char *path,void **result){
    CHECK(path && *path);++reads;*result=(void*)input;return bytes;
}
static void releaseFile(void *ptr){CHECK(ptr==input);++released;}
static struct { int (*FS_ReadFile)(const char*,void**);void (*FS_FreeFile)(void*); }
    ri={readFile,releaseFile};
static void R_CV14CaptureFile(cv709Receipt *r,const char *path,int n,const void *src){
    CHECK(path && src==input && n==bytes);if(r)++r->count;
}
static void *trackedAlloc(size_t n){
    void *p;
    if(++attempt==failAt)return NULL;
    p=malloc(n);CHECK(p);++alive;return p;
}
static void trackedFree(void *p){if(p){CHECK(alive>0);--alive;free(p);}}
static int referencePose(const void *src,size_t n,float at,cv14Pose *p){
    ++fullPose;return CV14_SamplePose(src,n,at,p);
}
static int referenceParts(const void *src,size_t n,cv14Skeleton *p){
    ++fullParts;return CV14_Parts(src,n,p);
}
#define CV14_SamplePose referencePose
#define CV14_Parts referenceParts
#define malloc trackedAlloc
#define free trackedFree
'''


TEST = r'''
#undef CV14_SamplePose
#undef CV14_Parts
#undef malloc
#undef free
#define BUF(x) x,(int)sizeof(x)
static cv14Pose expected,got;
static cv14Skeleton rest,posed;
static void dispose(cv14BakeFile *s){
    R_CV14DropPosePlans(s);R_CV14DropPosePlans(s);
    trackedFree(s->data);memset(s,0,sizeof(*s));
}
static void compare(cv14BakeFile *s,const char *path,const byte *src,int n,float at,int valid){
    int ok;
    useSource(src,n);
    memset(&got,0xa5,sizeof(got));
    ok=CV14_SamplePose(src,(size_t)n,at,&expected);CHECK(ok==valid);
    CHECK(R_CV14PoseInput(path,&got,at,s)==ok);
    CHECK(!memcmp(&got,&expected,sizeof(got)));
}
static void clip(const byte *src,int n){
    cv14BakeFile s={0};
    static const float times[]={0.0f,-0.0f,0.25f,0.5f,1,1.25f,2,2.875f,3,4,5,6,6.99f,
        7,8,127.5f,128,255,255.25f,256,300,2048,4094.9375f,4095,4095.5f,0,2};
    int before=fullPose,read=reads;
    unsigned i;
    for(i=0;i<sizeof(times)/sizeof(*times);i++)compare(&s,"clip",src,n,times[i],1);
    CHECK(reads==read+1);
    if(enabled)CHECK(s.posePlan && fullPose==before+1);
    compare(&s,"clip",src,n,-1,0);compare(&s,"clip",src,n,4096,0);
    compare(&s,"clip",src,n,NAN,0);compare(&s,"clip",src,n,2.25f,1);
    dispose(&s);
}
static void reject(const byte *src,int n){
    cv14BakeFile s={0};
    compare(&s,"broken",src,n,0,0);CHECK(!s.posePlan);
    compare(&s,"broken",src,n,1,0);CHECK(!s.posePlan);dispose(&s);
}
static void skeleton(cv14BakeFile *s,const char *path,const byte *src,int n,int ok){
    int size;void *p=NULL;
    useSource(src,n);
    size=R_CV14ReadInput(s,0,path,&p);
    CHECK(size==n && CV14_Parts(src,(size_t)n,&rest)==ok);
    CHECK(R_CV14BakeParts(s,p,size,&posed)==ok);
    CHECK(!memcmp(&rest,&posed,sizeof(rest)));
    R_CV14ReleaseInput(s,0,p);
}
static void partsCases(void){
    cv14BakeFile s={0};
    cv14Transform root;
    int count=fullParts;
    CV14_Identity(&root);root.p[0]=10;
    skeleton(&s,"class",BUF(classified),1);
    CHECK(posed.hasClassification && posed.metadata[1].classification==254);
    CHECK(CV14_SamplePose(BUF(dense),1,&got));
    CV14_ApplyPose(&posed,&got,&root);
    skeleton(&s,"class",BUF(classified),1);
    CV14_ApplyAttachedPose(&posed,&got,&root,"tag_weapon");
    skeleton(&s,"class",BUF(classified),1);
    if(enabled)CHECK(fullParts==count+1 && s.partsPlan);
    skeleton(&s,"legacy",BUF(plainParts),1);CHECK(!posed.hasClassification);
    skeleton(&s,"broken",BUF(shortClass),0);CHECK(!s.partsPlan);
    skeleton(&s,"parent",BUF(parentErr),0);CHECK(!s.partsPlan);
    failAt=attempt+2;skeleton(&s,"class",BUF(classified),1);CHECK(!s.partsPlan);failAt=0;
    skeleton(&s,"class",BUF(classified),1);
    failAt=attempt+1;skeleton(&s,"temp",BUF(parentErr),0);failAt=0;
    skeleton(&s,"class",BUF(classified),1);
    dispose(&s);
}
static void ownership(void){
    cv14BakeFile s={0},other={0};
    cv709Receipt receipt={0};
    int old;
    s.receipt=&receipt;
    compare(&s,"a",BUF(dense),0,1);
    compare(&other,"a",BUF(changed),0,1);
    compare(&s,"a",BUF(dense),0,1);
    CHECK(receipt.count==1);
    /* A failed private copy must sample the transient source and retain A. */
    failAt=attempt+1;compare(&s,"b",BUF(changed),0,1);failAt=0;
    CHECK(!strcmp(s.path,"a") && receipt.count==2);
    compare(&s,"a",BUF(dense),2,1);
    compare(&s,"skip.cfg",BUF(badQ),0,0);CHECK(!strcmp(s.path,"a"));
    compare(&s,"b",BUF(changed),0,1);compare(&s,"b",BUF(changed),3,1);
    compare(&s,"a",BUF(dense),0,1);
    compare(&s,"wrong",BUF(badF),0,0);CHECK(!s.posePlan);
    failAt=attempt+2;compare(&s,"a",BUF(dense),2.5f,1);failAt=0;CHECK(!s.posePlan);
    compare(&s,"a",BUF(dense),2.5f,1);
    compare(&s,"a",BUF(dense),2.5f,1);
    compare(&s,"a",BUF(dense),0,1);
    old=reads;compare(NULL,"a",BUF(changed),0,1);CHECK(reads==old+1);
    useSource(NULL,-1);CHECK(!R_CV14PoseInput("missing",&got,0,&s));
    compare(&s,"a",BUF(dense),0,1);
    dispose(&s);dispose(&other);
}
static void modeChange(void){
#if defined(__SSE__) || defined(_M_IX86) || defined(_M_X64)
    cv14BakeFile clipFile={0},partFile={0};
    int ca,cb;
    unsigned save=_mm_getcsr();
    compare(&clipFile,"a",BUF(dense),0,1);
    skeleton(&partFile,"p",BUF(classified),1);
    ca=fullPose;cb=fullParts;
    _mm_setcsr(save^0x2000u);
    compare(&clipFile,"a",BUF(dense),0,1);
    skeleton(&partFile,"p",BUF(classified),1);
    CHECK(fullPose==ca+1 && fullParts==cb+1);
    _mm_setcsr(save);
    compare(&clipFile,"a",BUF(dense),1,1);
    skeleton(&partFile,"p",BUF(classified),1);
    if(enabled)CHECK(fullPose==ca+1 && fullParts==cb+1);
    dispose(&clipFile);dispose(&partFile);
#endif
}
static void cost(void){
    cv14BakeFile s={0};
    int i,old=fullPose,decoded,reference;
    useSource(BUF(dense));
    CHECK(R_CV14PoseInput("hip",&got,0,&s));
    decoded=floats;
    for(i=1;i<299;i++)CHECK(R_CV14PoseInput("hip",&got,0,&s));
    if(enabled)CHECK(fullPose==old+1 && floats==decoded);
    printf("hip full=%d extra_float_reads=%d\n",fullPose-old,floats-decoded);
    dispose(&s);
    /* Each moving sample must still evaluate both selected keys. Count
     * only scalar XM14_F32 reads on the current reader and the indexed one. */
    decoded=floats;
    for(i=0;i<7;i++)CHECK(CV14_SamplePose(BUF(dense),(float)i,&got));
    reference=floats-decoded;
    decoded=floats;
    for(i=0;i<7;i++)CHECK(R_CV14PoseInput("moving",&got,(float)i,&s));
    if(enabled)CHECK(reference==210 && floats-decoded==96);
    printf("moving baseline_float_reads=%d actual=%d\n",reference,floats-decoded);
    dispose(&s);
}
int main(void){
    cv14PoseFP fp;
    int n;
    enabled=R_CV14PoseMode(&fp);
#if (defined(_MSC_VER) && (defined(_M_IX86) || defined(_M_X64))) || (defined(__GNUC__) && defined(__SSE__) && (defined(__i386__) || defined(__x86_64__)))
    CHECK(enabled);
#endif
    clip(BUF(many));clip(BUF(dense));clip(BUF(shortIds));clip(BUF(wideIds));clip(BUF(loopNote));clip(BUF(loopMax));
    reject(BUF(badQ));reject(BUF(badF));reject(BUF(badIds));reject(BUF(badWideIds));
    reject(BUF(badFlags));reject(BUF(overflow));reject(BUF(badTail));reject(BUF(extraTail));
    for(n=1;n<(int)sizeof(dense);n++)reject(dense,n);
    partsCases();ownership();modeChange();cost();
    CHECK(alive==0 && reads==released+1);
    printf("view pose plan ok enabled=%d pose=%zu parts=%zu\n",enabled,sizeof(cv14PosePlan),sizeof(cv14PartsPlan));
    return 0;
}
'''


def source():
    renderer = (ROOT / "src/renderer/tr_cod1_viewmodel.h").read_text("utf8")
    begin = renderer.index("/* Private to one R_LoadCod1ViewWeapon.")
    end = renderer.index("static int R_CV14PartInput(", begin)
    return "\n".join((PREFIX, renderer[begin:end], vectors(), TEST))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    print("\n".join(run_probe(source(), "renderer", args.asan)))
