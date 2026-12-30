"""Verify the signed zero from VM quadrant weights through the GAME tree."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
VM = ROOT / "src/game/cod1_gsc"
CAMPAIGN = ROOT / "tools/source-revisions/campaign/src/game/cod1_gsc"

FIXTURE = r"""
#include <assert.h>
#include <stdio.h>
#include "cod1_actor_generic_tree14.h"
enum { V_NUMBER=1, V_VECTOR, VECTOR_MATH_SIN, VECTOR_MATH_COS, VECTOR_MATH_ASIN,
       VECTOR_MATH_TO_ANGLES, VECTOR_MATH_FORWARD, VECTOR_MATH_RIGHT, VECTOR_MATH_UP,
       VECTOR_MATH_DOT, VECTOR_MATH_DISTANCE, VECTOR_MATH_DISTANCE_SQUARED,
       VECTOR_MATH_NORMALIZE, VECTOR_MATH_LENGTH_SQUARED };
enum { GSC_FLOAT_ROUND_NEAREST, GSC_FLOAT_ROUND_DOWN, GSC_FLOAT_ROUND_UP, GSC_FLOAT_ROUND_ZERO };
typedef struct { int kind,integer; float number,vector[3]; } Value;
typedef struct { int vector_math_enabled,errors; } GscRuntime;
static int rfail(GscRuntime *r,int line,const char *why){ ++r->errors; return 0; }
static int vector_math_arity(int kind){ return kind==VECTOR_MATH_SIN; }
static int scalar_float(GscRuntime *r,const Value *v,int line,float *out){
 *out=v->number;return v->kind==V_NUMBER && !v->integer;
}
static int vector_arithmetic_finite(GscRuntime *r,const Value *v,int line){assert(0);return 0;}
static int scalar_get_integer(GscRuntime *r,const Value *v,int line,int32_t *i){assert(0);return 0;}
@FUNCTIONS@
int main(void){
 static const uint32_t rejected[]={1,0x80000001u,0x007fffffu,0x807fffffu,0xbf800000u,
                                   0x80800000u,0x7f800000u,0xff800000u,0x7fc00000u,0xff800001u};
 c1agt14Definition_t d[2]={{0,1,0},{0,0,0}};
 c1atl14Node_t pos[2]={0},neg[2]={0};
 GscRuntime r={1,0};
 Value yaw={V_NUMBER},sine={0},weight={V_NUMBER};
 unsigned i;uint32_t a,b,raw;float value;
 assert(vector_math_call(&r,VECTOR_MATH_SIN,&yaw,1,1,&sine));
 assert(float_arithmetic_number_bits(&r,&sine,2,&a)&&a==0);
 assert(float_arithmetic_exact_product_ratio(0xbf800000u,a,'*',&b)&&b==0x80000000u);
 memcpy(&weight.number,&b,4);
 assert(actor_animation_float(&r,&sine,3,0,&raw)&&raw==a);
 assert(actor_animation_float(&r,&weight,4,0,&raw)&&raw==b);
 memcpy(&value,&raw,4);
 pos[1].currentWeight=neg[1].currentWeight=0.5f;
 assert(C1AGT14_SetAnim(d,pos,2,1,0,.05f,1,0));
 assert(C1AGT14_SetAnim(d,neg,2,1,value,.05f,1,0));
 assert(!memcmp(pos,neg,sizeof(pos)) && !neg[1].goalWeight && neg[1].remaining==.025f);
 weight.number=-1;
 assert(actor_animation_float(&r,&weight,5,1,&raw)&&raw==0xbf800000u);
 weight.number=1;
 assert(actor_animation_float(&r,&weight,6,0,&raw)&&raw==0x3f800000u);
 assert(!r.errors);
 for(i=0;i<sizeof(rejected)/sizeof(*rejected);i++){
  memcpy(&weight.number,rejected+i,4);
  assert(!actor_animation_float(&r,&weight,7,0,&raw));
 }
 assert(r.errors==(int)i);
 printf("PASS sin -> multiply -> GetFloat -> SetAnim, signed zero fades agree, %u invalid scalars refused\n",i);
 return 0;
}
"""


def function(path, name):
    source = path.read_text(encoding="utf-8")
    a = source.index("static int " + name + "(")
    return source[a:source.index("\n}", a) + 2]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    pieces = [function(VM / "gsc_float_arithmetic.inc", "float_arithmetic_" + suffix)
              for suffix in ("round", "normal_or_zero", "exact_product_ratio")]
    pieces += [function(VM / "gsc_vm_float_arithmetic.inc", "float_arithmetic_number_bits"),
               function(VM / "gsc_vm_vector_math.inc", "vector_math_call"),
               function(CAMPAIGN / "gsc_vm_r232_actor_animations.inc", "actor_animation_float")]
    code = FIXTURE.replace("@FUNCTIONS@", "\n".join(pieces))
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "zero.c").write_text(code, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/fp:precise",
                        "/I" + str(ROOT / "src/qcommon"), *flags, "zero.c",
                        "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "zero.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
