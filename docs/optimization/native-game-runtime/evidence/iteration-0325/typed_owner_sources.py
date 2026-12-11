"""Compose single-owner validation at the Session/VM spatial callback boundary."""
import difflib
from pathlib import Path
import runpy
import sys
import types

ROOT=Path.cwd()
DOCS=ROOT/"docs/optimization/native-game-runtime/evidence"
sys.path.insert(0,str(DOCS/"iteration-0324"))
import eye_hit_sources as prior

VM=prior.prior.VM
SESSION=VM+"gsc_session.c"
DISPATCH=VM+"gsc_vm_spatial_natives.inc"
HEADER=VM+"gsc_spatial_borrow.h"
SCOPE=prior.prior.indexed.SCOPE
DIAG="src/game/g_cod1_eye_work_diag.h"


def all_sources(observe=False):
    files=prior.all_sources(observe)

    def update(name,old,new):
        text=files[name]
        assert text.count(old)==1,(name,old[:120],text.count(old))
        files[name]=text.replace(old,new)

    update(HEADER,
        """int gsc_runtime_spatial_request_current(const GscRuntime*,const GscSpatialNativeReceipt*,
 const GscSpatialNativeRequest*,int(*)(void*),void*);""",
        """int gsc_runtime_spatial_request_current(const GscRuntime*,const GscSpatialNativeReceipt*,
 const GscSpatialNativeRequest*,int(*)(void*),void*);
/* Session's active owner check invokes the usual VM task/certificate callbacks.
 * The exact request and receipt must survive both sides of that call. */
int gsc_runtime_spatial_request_check_owner(const GscRuntime*,const GscSpatialNativeReceipt*,
 const GscSpatialNativeRequest*,int(*)(void*),void*);""")
    update(DISPATCH,
        """static int spatial_dispatch_current(void*context){
 GscSpatialDispatch*d=context;int ok;
 if(!spatial_dispatch_scope(d))return 0;
 d->checking=1;ok=player_native_current(d->r);d->checking=0;
 return ok&&spatial_dispatch_scope(d);
}""",
        """static int spatial_dispatch_check_owner(GscSpatialDispatch*d){
 int ok;
 d->checking=1;ok=player_native_current(d->r);d->checking=0;
 return ok;
}
static int spatial_dispatch_current(void*context){
 GscSpatialDispatch*d=context;
 return spatial_dispatch_scope(d)&&spatial_dispatch_check_owner(d)&&spatial_dispatch_scope(d);
}""")
    update(DISPATCH,"int gsc_runtime_spatial_stage_completion(GscRuntime*r,",
        """int gsc_runtime_spatial_request_check_owner(const GscRuntime*r,const GscSpatialNativeReceipt*receipt,
 const GscSpatialNativeRequest*q,int(*current)(void*),void*context){
"""+(" E0324_ADD(typedOwner,1);\n" if observe else "")+
        """ return gsc_runtime_spatial_request_current(r,receipt,q,current,context)&&
  spatial_dispatch_check_owner(r->spatial_dispatch)&&
  gsc_runtime_spatial_request_current(r,receipt,q,current,context);
}
int gsc_runtime_spatial_stage_completion(GscRuntime*r,""")
    update(SESSION,"static int session_spatial_scope(const SessionSpatialLease*l){",
        "static int session_spatial_local_scope(const SessionSpatialLease*l){")
    update(SESSION,
        """  l->forwarded&&!memcmp(l->forwarded,&l->expected,sizeof(l->expected))&&
  gsc_runtime_spatial_request_current(l->runtime,&l->receipt.vm,l->input,l->base.current,l->base.context);
}
static int session_spatial_current(void*context){
 SessionSpatialLease*l=context;int ok;if(!session_spatial_scope(l))return 0;
 l->checking=1;ok=session_player_current(&l->base);l->checking=0;
 return ok&&session_spatial_scope(l);
}""",
        """  l->forwarded&&!memcmp(l->forwarded,&l->expected,sizeof(l->expected));
}
static int session_spatial_scope(const SessionSpatialLease*l){
 return session_spatial_local_scope(l)&&
  gsc_runtime_spatial_request_current(l->runtime,&l->receipt.vm,l->input,l->base.current,l->base.context);
}
static int session_spatial_current(void*context){
 SessionSpatialLease*l=context;int ok;
 if(!session_spatial_local_scope(l))return 0;
 /* The typed VM call owns both VM fences around its callback. The Session
  * fences still bracket it, including reentry, logical request and host time. */
 l->checking=1;
 ok=gsc_runtime_spatial_request_check_owner(l->runtime,&l->receipt.vm,l->input,l->base.current,l->base.context);
 l->checking=0;
 return ok&&session_spatial_local_scope(l);
}""")
    if observe:
        update(DIAG,"unsigned memberCalls,memberSteps,indexChecks,","unsigned memberCalls,memberSteps,indexChecks,typedOwner,")
        update(DISPATCH,"slots_scanned=%u index_checked=%u ","slots_scanned=%u index_checked=%u typed_owner=%u ")
        update(DISPATCH,"w->memberCalls,w->memberSteps,w->indexChecks,w->headerCopies",
            "w->memberCalls,w->memberSteps,w->indexChecks,w->typedOwner,w->headerCopies")
    return files


def write_increment(path):
    before=prior.all_sources()
    changes=[]
    for name,value in all_sources().items():
        old=before.get(name)
        if old is None:
            old=(ROOT/name).read_text(encoding="utf-8")
        changes+=difflib.unified_diff(old.splitlines(True),value.splitlines(True),fromfile="a/"+name,tofile="b/"+name)
    path.write_text("".join(changes),encoding="utf-8",newline="\n")


def main():
    observe="--observer" in sys.argv
    if observe:
        sys.argv.remove("--observer")
    if sys.argv[1]=="--increment":
        write_increment(Path(sys.argv[2]))
        return
    selected=all_sources(observe)
    if sys.argv[1]=="build":
        del sys.argv[1]
        sys.modules["proposal_sources"]=types.SimpleNamespace(ROOT=ROOT,all_sources=lambda:selected)
        runpy.run_path(str(DOCS/"iteration-0308/build_candidate.py"),run_name="__main__")
    else:
        prior.prior.indexed.parent.early.parent.parent.earlier.previous.previous.initial.prior.prior.prior.write_patch(Path(sys.argv[1]),selected)


if __name__=="__main__":
    main()
