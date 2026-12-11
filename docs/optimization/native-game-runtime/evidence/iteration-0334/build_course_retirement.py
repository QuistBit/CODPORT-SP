"""Compose the selected clock-owner retirement change and build the private GAME."""
import argparse
import difflib
from pathlib import Path
import runpy
import sys
import types

ROOT=Path.cwd()
DOCS=ROOT/"docs/optimization/native-game-runtime/evidence"
HOST="src/game/gsc_host/"
TRANSACTION="src/game/g_cod1_entity_host.h"
RECEIPTS=HOST+"g_cod1_actor_delete_receipts.inc"
RUNTIME=HOST+"g_cod1_native_thread_frame.inc"
COURSE=HOST+"g_cod1_turret_host.inc"
SELECTOR=HOST+"g_cod1_training_turret_host.inc"

def all_sources():
    proposal={}
    def change(path,old,new):
        text=proposal[path] if path in proposal else (ROOT/path).read_text(encoding="utf-8")
        assert text.count(old)==1,(path,old[:150],text.count(old))
        proposal[path]=text.replace(old,new)
    declaration="int G_Cod1ActorBootstrapDeleteCandidate(const GscEntityRef *,cod1ActorLease_t *);"
    change(TRANSACTION,declaration,declaration+"\n"+
        "int G_Cod1ActorBootstrapReadCommittedDelete(const GscEntityRef *,uint64_t,cod1ActorDeleteReceipt_t *);")
    change(RECEIPTS,"int G_Cod1ActorBootstrapDeleteRead(",'''/* A caller can close responsibility for the original actor, never acquire a
 * replacement lease. Check the original free state until the caller consumes
 * the tombstone. The catalog retains the committed row across later reuse. */
int G_Cod1ActorBootstrapReadCommittedDelete(const GscEntityRef *ref,uint64_t mapReceipt,
                                            cod1ActorDeleteReceipt_t *out) {
    uint32_t i;
    if(!ref||!out||Cod1ActorPrefixPrivate(ref,sizeof(*ref))||
       Cod1ActorPrefixPrivate(out,sizeof(*out))||Cod1AiOverlap(ref,sizeof(*ref),out,sizeof(*out))||
       !Cod1ActorPrefixHeaderCurrent(mapReceipt)||!cod1ActorPrefix.selected||
       !cod1ActorPrefix.runComplete||cod1ActorPrefixBusy||
       ref->epoch!=cod1ActorPrefix.epoch||cod1ActorPrefix.placedRows>COD1_ACTOR_CAPACITY)return 0;
    for(i=0;i<cod1ActorPrefix.placedRows;++i) {
        const cod1ActorBootstrapRow_t *row=&cod1ActorPrefix.rows[i];
        if(!Cod1AiRefEqual(ref,&row->entity))continue;
        if(!Cod1ActorDeleteAuthorized(i)||!G_Cod1EntityDeleteRetiredIdentity(ref,&row->lease))return 0;
        *out=cod1ActorDeletes[i].receipt;
        return 1;
    }
    return 0;
}
int G_Cod1ActorBootstrapDeleteRead(''')
    change(SELECTOR," int instructorResolved,instructorStopped;",
                    " int instructorResolved,instructorStopped;\n uint64_t instructorDeleteTransaction;")
    start="/* close_door can delete this instructor inside the resumed GSC bucket."
    end="\nstatic int FoleyBucketPost53("
    text=proposal[SELECTOR]
    old=text[text.index(start):text.index(end,text.index(start))]
    change(SELECTOR,old,'''/* Only the current map authority can present a committed placed-actor row
 * to either the fresh course entry or the already-open note bucket. */
static int GscTestReadPlacedRetirement(const GscEntityRef *actor,cod1ActorDeleteReceipt_t *out){
 GscMapExecutionCertificate map=gscTestCarbineActors.map_certificate;
 return map.current&&map.receipt&&map.current(map.receipt)==1&&
    G_Cod1ActorBootstrapReadCommittedDelete(actor,map.receipt,out);
}
int FoleySameBucketRetirement(const GscEntityRef *actor,const cod1ActorLease_t *lease){
 cod1ActorDeleteReceipt_t receipt;
 if(!lease||memcmp(actor,&lease->entity,sizeof(*actor)))return 0;
 if(G_Cod1TrainingJumperDeleteCommitted(actor,lease))return 1;
 return GscTestReadPlacedRetirement(actor,&receipt)&&!memcmp(&receipt.lease,lease,sizeof(*lease));
}
''')
    change(SELECTOR,"    if (gscTestTurret.instructorStopped || !gscTestTurret.programSelected) return;",
                    "    if (gscTestTurret.instructorStopped || gscTestTurret.instructorDeleteTransaction || !gscTestTurret.programSelected) return;")
    change(RUNTIME,''' if(!resume && !GscTestResolveInstructor())return 0;
 if(!actor->epoch)return !resume;''',''' const int resolved=resume||gscTestTurret.instructorDeleteTransaction||GscTestResolveInstructor();
 if(!actor->epoch)return resolved&&!resume;''')
    change(RUNTIME,''' return TrainingCourseClocksBeforeVmSlice(actor,now,generation,GscTestTurretCurrent,NULL,resume,expired);''',r''' if(!resolved){
  cod1ActorDeleteReceipt_t receipt;
  if(!gscTestTurret.instructorResolved||!GscTestTurretCurrent(NULL)||
     !GscTestReadPlacedRetirement(actor,&receipt))return 0;
  gscTestTurret.instructorDeleteTransaction=receipt.transaction;
  if(g_debugMove.integer)G_Printf("[course] original actor retired entity=%u/%u tick=%d transaction=%llu\n",
    actor->slot,actor->generation,now,(unsigned long long)receipt.transaction);
 }
 return TrainingCourseClocksBeforeVmSlice(gscTestTurret.instructorDeleteTransaction?NULL:actor,
                                         now,generation,GscTestTurretCurrent,NULL,resume,expired);''')
    change(COURSE,'''  if(instructor)cursor->instructor=*instructor;
  cursor->stage=1;
 }else if(!instructor||instructor->epoch!=cursor->instructor.epoch||
          instructor->slot!=cursor->instructor.slot||instructor->generation!=cursor->instructor.generation)return 0;''','''  if(instructor)cursor->instructor=*instructor;
  else memset(&cursor->instructor,0,sizeof(cursor->instructor));
  cursor->stage=1;
 }else if(instructor?!ActorRefEqual(instructor,&cursor->instructor):cursor->instructor.epoch!=0)return 0;''')
    change(COURSE,'''  int result=FoleyPrivateSelectedBeforeVm(instructor,now,frame,current,ctx,&cursor->instructorLease,&cursor->continuation,expired);
  if(!result||current(ctx)!=1){G_Printf("[474C course boundary] tick=%d line=%d\\n",now,__LINE__);return 0;}
  if(result==2){if(!ActorClockContinuationCurrent(&cursor->continuation,instructor,now,frame,current,ctx))return 0;return 2;}''','''  if(instructor){
   int result=FoleyPrivateSelectedBeforeVm(instructor,now,frame,current,ctx,&cursor->instructorLease,&cursor->continuation,expired);
   if(!result||current(ctx)!=1){G_Printf("[474C course boundary] tick=%d line=%d\\n",now,__LINE__);return 0;}
   if(result==2){if(!ActorClockContinuationCurrent(&cursor->continuation,instructor,now,frame,current,ctx))return 0;return 2;}
  }''')
    change(COURSE," if(!G_Cod1EntitySameAllocation(instructor)){",
        " if(instructor&&!G_Cod1EntitySameAllocation(instructor)){")
    return proposal

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--patch",type=Path)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    changed=all_sources()
    if args.patch:
        assert not args.output
        lines=[]
        for path,text in sorted(changed.items()):
            old=(ROOT/path).read_text(encoding="utf-8")
            lines+=difflib.unified_diff(old.splitlines(True),text.splitlines(True),fromfile="a/"+path,tofile="b/"+path)
        args.patch.write_text("".join(lines),encoding="utf-8",newline="\n")
        return
    assert args.output
    earlier=runpy.run_path(str(DOCS/"iteration-0331/build_prone_command.py"))["all_sources"](True)
    assert not set(changed)&set(earlier)
    overlay=dict(earlier,**changed)
    overlay[RUNTIME]=overlay[RUNTIME].replace("  if(g_debugMove.integer)G_Printf(\"[course] original actor retired",
                                               "  G_Printf(\"[course] original actor retired")
    sys.argv=[sys.argv[0],"--output",str(args.output)]
    sys.modules["proposal_sources"]=types.SimpleNamespace(ROOT=ROOT,all_sources=lambda:overlay)
    runpy.run_path(str(DOCS/"iteration-0308/build_candidate.py"),run_name="__main__")

if __name__=="__main__":
    main()
