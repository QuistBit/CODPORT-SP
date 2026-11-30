"""Instrument a *copy* of a frozen GSC host for QPC measurements in Training.

Usage: python instrument-gsc-command-seam.py ORIGINAL_INCLUDES_FILE NEW_FILE
The caller compiles the generated file in place of the input only in the
private measurement build. Use the same transform on control and candidate.
"""
from argparse import ArgumentParser
from pathlib import Path


def instrument(c):
    key='static int ActorGenericTransactionCore('
    assert c.count(key)==1
    c=c.replace(key,"typedef struct {int direct;const char *compat;} ScratchCmdRecord;\nstatic ScratchCmdRecord *scratchCmd;\n"+key)
    is_direct='[XAnim GSC] direct' in c
    if is_direct:
        old='if(ok&&g_debugMove.integer>1)G_Printf("[XAnim GSC] direct owner=%u tick=%d method=%u node=%u\\n",owner.slot,now,((GscActorAnimationRequest*)user)->method,command.target);'
        assert c.count(old)==1
        c=c.replace(old,'if(ok&&scratchCmd)scratchCmd->direct=1;')
        old='if(compatReason)G_Printf("[XAnim GSC] compatibility owner=%u tick=%d method=%u reason=%s\\n",owner.slot,now,((GscActorAnimationRequest*)user)->method,compatReason);'
        assert c.count(old)==1
        c=c.replace(old,'if(compatReason&&scratchCmd)scratchCmd->compat=compatReason;')
    old=' ok=ActorGenericTransactionCore(ref,runtime,catalog,now,borrowed,bytes,error,cap,'
    assert c.count(old)==1
    prepare=""" ScratchCmdRecord sample={0},*outer=scratchCmd;
 LARGE_INTEGER begin={0},end={0},hz={0};int measuring=kind&&g_debugMove.integer>1&&user&&bytes==sizeof(GscActorAnimationRequest);
 if(measuring){QueryPerformanceFrequency(&hz);scratchCmd=&sample;QueryPerformanceCounter(&begin);}
"""
    c=c.replace(old,prepare+old)
    old=' return ActorControllerGenericSourceFinish(owned,ok);'
    assert c.count(old)==1
    finish=""" if(measuring){
  const GscActorAnimationRequest *q=user;uint32_t hash=2166136261u;
  unsigned i; QueryPerformanceCounter(&end);scratchCmd=outer;
  for(i=0;i<sizeof(q->notify)&&q->notify[i];i++){hash^=(unsigned char)q->notify[i];hash*=16777619u;}
  G_Printf("[GSC seam] t=%d owner=%u gen=%u k=%d m=%u n=%u stop=%u w=%08x b=%08x rate=%08x name=%08x direct=%d compat=%s ok=%d ticks=%llu hz=%llu\\n",
   now,q->entity.slot,q->entity.generation,kind,q->method,q->animation[0].ordinal,q->animation[1].ordinal,
   q->scalar_bits[0],q->scalar_bits[1],q->scalar_bits[2],hash,sample.direct,sample.compat?sample.compat:"none",ok,
   (unsigned long long)(end.QuadPart-begin.QuadPart),(unsigned long long)hz.QuadPart);
 }
"""
    c=c.replace(old,finish+old)
    return c


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.input.resolve() == args.output.resolve():
        parser.error("provide a separate output file for the diagnostic build")
    with args.output.open("x", encoding="utf-8") as output:
        output.write(instrument(args.input.read_text(encoding="utf-8")))


if __name__ == "__main__":
    main()
