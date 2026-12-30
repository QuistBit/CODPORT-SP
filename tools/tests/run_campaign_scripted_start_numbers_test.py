"""x86 numeric contracts for a selected v14 actor leaf entering a scripted pose."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]

TEST = r"""
#include <assert.h>
#include <stdio.h>
#include "cod1_actor_current_root14.h"
#include "cod1_actor_scripted_record14.h"
#if !defined(_M_IX86) || defined(NDEBUG)
#error Use the x86 native tools prompt with assertions enabled.
#endif

static void singleYaw(void) {
    /* Synthetic root-only record. A single key at approximately -90 degrees,
     * no translation track. No game asset, resolver or mission is required. */
    const int z = -23170;
    const unsigned char bytes[] = {14,0, 3,0, 0,0, 2, 20,0, 1,0,
                                   (unsigned char)z, (unsigned char)((uint16_t)z >> 8), 0,0, 0};
    const float phases[] = {0.f, 0.125f, 0.5f, 1.f};
    const float origin[] = {125.f, 7.f, 100.f}, angles[] = {0.f, 0.f, 0.f};
    const float now[] = {124.f, 7.f, 104.f}, facing[] = {0.f, 45.f, 0.f};
    c1ar14Root_t *root = NULL;
    const c1ar14Root_t *bank[1];
    c1arc14Result_t sample;
    c1arc14Node_t node = {1,0,-1,0,1,1.f,0.f,0.f};
    c1asr14Record_t record = {0}, original;
    c1asr14Pose_t out;
    float invalid[3] = {0};
    unsigned i;
    assert(C1AR14_DecodeMetadata(bytes, sizeof(bytes), &root));
    assert(root->flags==2 && root->rotationKeys==1 && root->translationKeys==0);
    assert(root->rotation[0][0]==z && root->rotation[0][1]==-z);
    bank[0] = root;
    for(i=0; i<sizeof(phases)/sizeof(phases[0]); ++i) {
        node.phase = phases[i];
        assert(C1ARC14_Current(bank,1,&node,1,0,&sample));
        assert(C1ASR14_Word(&sample.q2[0])==0xbf35056au);
        assert(C1ASR14_Word(&sample.q2[1])==0x3f35056au);
        assert(!sample.translation[0] && !sample.translation[1] && !sample.translation[2]);
        assert(C1ASR14_NormalBasis(&record,1,5,origin,angles));
        assert(C1ASR14_StartCorrection(&record,sample.q2,sample.translation,now,facing));
        assert(record.positionCorrection[0]==-1 && record.positionCorrection[1]==0 &&
               record.positionCorrection[2]==4);
        assert(fabs(record.angleCorrection[0])<0.0001 &&
               fabs(record.angleCorrection[1]-135.)<0.0001 &&
               fabs(record.angleCorrection[2])<0.0001);
        assert(C1ASR14_UpdatePose(&record,sample.q2,sample.translation,10000.f,&out));
        assert(!memcmp(origin,out.origin,sizeof(origin)));
        assert(fabs(out.angles[1]-270.)<0.0001);
    }
    {
        /* World coordinates used for both arguments of teleport. The
         * scripted basis comes from the independently oriented tag. */
        const float at[3] = {200.75f,6760.5f,-823.125f};
        const float tag[3] = {0.f,5.f,0.f};
        assert(C1ASR14_NormalBasis(&record,1,5,at,tag));
        assert(C1ASR14_StartCorrection(&record,sample.q2,sample.translation,at,at));
        assert(!record.positionCorrection[0] && !record.positionCorrection[1] &&
               !record.positionCorrection[2]);
        assert(fabs(record.angleCorrection[0]+159.25)<0.0001 &&
               fabs(record.angleCorrection[1]-5.5)<0.0001 &&
               fabs(record.angleCorrection[2]+103.125)<0.0001);
        assert(C1ASR14_UpdatePose(&record,sample.q2,sample.translation,10000.f,&out));
        assert(fabs(out.angles[1]-275.)<0.0001);
    }
    original = record;
    assert(!C1ASR14_StartCorrection(&record,invalid,sample.translation,now,facing));
    invalid[1] = 1.e-14f;
    assert(!C1ASR14_StartCorrection(&record,invalid,sample.translation,now,facing));
    invalid[1] = 129.f;
    assert(!C1ASR14_StartCorrection(&record,invalid,sample.translation,now,facing));
    invalid[1] = 1000001.f;
    assert(!C1ASR14_StartCorrection(&record,sample.q2,invalid,now,facing));
    assert(!C1ASR14_StartCorrection(&record,sample.q2,sample.translation,invalid,facing));
    invalid[1] = NAN;
    assert(!C1ASR14_StartCorrection(&record,sample.q2,sample.translation,now,invalid));
    assert(!C1ASR14_StartCorrection(&record,sample.q2,sample.translation,record.origin,facing));
    assert(!memcmp(&record,&original,sizeof(record)));
    C1AR14_Free(root);
}

static void rawAngles(void) {
    const float origin[3] = {128.f, 6744.25f, -808.f}, zero[3] = {0};
    const float unwrapped[3] = {3600.000244140625f,6744.25f,-3600.000244140625f};
    const float reference[3] = {0.f,0.123456f,0.f};
    const float identity[2] = {0.f,1.f};
    const float ties[3] = {3780.f,-3780.f,3600.f};
    const float edge[3] = {-1000000.f,0.f,1000000.f};
    const float rejected[] = {1000000.0625f,-1000000.0625f,INFINITY,-INFINITY,NAN};
    c1asr14Record_t record = {0}, original;
    unsigned i,j;
    assert(C1ASR14_NormalBasis(&record,1,5,origin,zero));
    assert(C1ASR14_StartCorrection(&record,identity,zero,origin,ties));
    assert(record.angleCorrection[0]==180.f && record.angleCorrection[1]==-180.f &&
           record.angleCorrection[2]==0.f);
    assert(C1ASR14_StartCorrection(&record,identity,zero,origin,edge));
    assert(record.angleCorrection[0]==80.f && record.angleCorrection[1]==0.f &&
           record.angleCorrection[2]==-80.f);
    assert(C1ASR14_NormalBasis(&record,1,5,origin,reference));
    assert(C1ASR14_StartCorrection(&record,identity,zero,origin,unwrapped));
    /* float(6744.25 - 0.123456) - 19*360, distinct from wrapping input first. */
    assert(record.angleCorrection[0]==0.000244140625f &&
           record.angleCorrection[1]==-95.87353515625f &&
           record.angleCorrection[2]==-0.000244140625f);
    original=record;
    assert(!C1ASR14_NormalBasis(&record,1,5,origin,unwrapped));
    for(i=0;i<sizeof(rejected)/sizeof(rejected[0]);i++)for(j=0;j<3;j++){
        float bad[3]={0};
        bad[j]=rejected[i];
        assert(!C1ASR14_StartCorrection(&record,identity,zero,origin,bad));
        assert(!memcmp(&record,&original,sizeof(record)));
    }
}

static void worldInputs(void) {
    /* Observed identical position and orientation inputs, reconstructed
     * against an independent identity basis and an identity leaf. */
    const struct {float point[3], difference[3];} cases[] = {
        {{166.43893432617188f, 6820.54345703125f, -877.31689453125f},
         {166.43893432617188f, -19.45654296875f, -157.31689453125f}},
        {{-3666.7216796875f, -1249.0655517578125f, 57.90354919433594f},
         {-66.7216796875f, -169.0655517578125f, 57.90354919433594f}}
    };
    const float zero[3]={0}, identity[2]={0,1};
    for(unsigned i=0; i<sizeof(cases)/sizeof(cases[0]); ++i) {
        c1asr14Record_t record={0};
        const float *point=cases[i].point;
        assert(C1ASR14_NormalBasis(&record,1,5,point,zero));
        assert(C1ASR14_StartCorrection(&record,identity,zero,point,point));
        for(unsigned j=0;j<3;++j) {
            assert(record.positionCorrection[j]==0.f);
            assert(record.angleCorrection[j]==cases[i].difference[j]);
        }
        assert(!C1ASR14_NormalBasis(&record,1,5,point,point));
    }
}

int main(void) {
    worldInputs();
    singleYaw();
    rawAngles();
    puts("scripted pose direct leaf numeric checks passed");
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "work.c").write_text(TEST, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W2", "/fp:precise",
                        *flags, "/I" + str(ROOT / "src/qcommon"), "work.c",
                        "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "work.exe"], cwd=path, check=True, timeout=15)


if __name__ == "__main__":
    main()
