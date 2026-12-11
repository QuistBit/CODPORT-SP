"""Propose a dispatch-scoped Task slot check on the E0323 spatial path."""
import difflib
import importlib.util
from pathlib import Path
import runpy
import sys
import types

ROOT=Path.cwd()
DOCS=ROOT/"docs/optimization/native-game-runtime/evidence"
spec=importlib.util.spec_from_file_location("e0323_spatial",DOCS/"iteration-0321/game_spatial_sources.py")
parent=importlib.util.module_from_spec(spec)
spec.loader.exec_module(parent)
VM=parent.early.VM
SCOPE=parent.SCOPE


def all_sources(observe=False):
    if observe:
        import observe_eye_work
        files=observe_eye_work.all_sources()
    else:
        files=parent.all_sources()

    def update(name,old,new,count=1):
        content=files.get(name)
        if content is None:
            content=(ROOT/name).read_text(encoding="utf-8")
        assert content.count(old)==count,(name,old[:120],content.count(old))
        files[name]=content.replace(old,new)

    fixture=VM+"gsc_fixture.c"
    update(fixture,"static int task_member(const GscRuntime*,const Task*);",
        """static int task_member_index(const GscRuntime*,const Task*);
static int task_member(const GscRuntime*,const Task*);""")
    life=VM+"gsc_vm_lifetime.inc"
    content=files.get(life)
    if content is None:
        content=(ROOT/life).read_text(encoding="utf-8")
    a=content.index("static int task_member(")
    b=content.index("static void task_results_clear",a)
    directory=content[a:b].replace("static int task_member(","static int task_member_index(")
    if observe:
        values=("n","n","embedded+n")
        for value in values:
            assert "return 1;" in directory
            directory=directory.replace("return 1;",f"return {value};",1)
    else:
        for location,retval in [("&r->tasks[n]","n"),("r->lifetime_tasks[n]","n"),("r->extra_tasks[n]","embedded+n")]:
            before=f"if({location}==task)return 1;"
            assert directory.count(before)==1
            directory=directory.replace(before,f"if({location}==task)return {retval};")
    assert directory.count("    return 0;")==1
    directory=directory.replace("    return 0;","    return -1;")
    files[life]=content[:a]+directory+"""static int task_member(const GscRuntime *r,const Task *task) {
    return task_member_index(r,task)>=0;
}
"""+content[b:]
    vm=VM+"gsc_vm_spatial_natives.inc"
    update(vm," GscSpatialComplete complete;void*completion;size_t completion_bytes;",
        """ GscSpatialComplete complete;void*completion;size_t completion_bytes;
 int taskIndex;""")
    update(vm,"  r->executing_task==t&&task_member(r,t)&&t->status!=TASK_DEAD&&",
        """  r->executing_task==t&&d->taskIndex>=0&&d->taskIndex<r->task_count&&
  task_at(r,d->taskIndex)==t&&t->status!=TASK_DEAD&&""")
    update(vm,"    GscSpatialNativeResult result;Value staged;char error[384];int kind,finished,ok,j,status=0",
        "    GscSpatialNativeResult result;Value staged;char error[384];int kind,finished,ok,j,taskIndex,status=0")
    update(vm,"    if(!r->executing_task||r->spatial_next_dispatch==UINT64_MAX){",
        """    if(!r->executing_task||(taskIndex=task_member_index(r,r->executing_task))<0||
       r->spatial_next_dispatch==UINT64_MAX){""")
    update(vm,"    dispatch.budget=r->execution_budget;dispatch.input=&request;dispatch.host=r->spatial_natives;",
        """    /* The directory index is private to this synchronous dispatch. Recheck
     * the live slot, current task and exact serial before each use. */
    dispatch.taskIndex=taskIndex;
    dispatch.budget=r->execution_budget;dispatch.input=&request;dispatch.host=r->spatial_natives;""")
    if observe:
        header="src/game/g_cod1_eye_work_diag.h"
        update(header,"unsigned memberCalls,memberSteps,headerCopies", "unsigned memberCalls,memberSteps,indexChecks,headerCopies")
        update(vm,"  task_at(r,d->taskIndex)==t&&t->status!=TASK_DEAD&&",
            """  (++cod1EyeWork.indexChecks,task_at(r,d->taskIndex)==t)&&t->status!=TASK_DEAD&&""")
        update(vm,"slots_scanned=%u ", "slots_scanned=%u index_checked=%u ")
        update(vm,"w->memberCalls,w->memberSteps,w->headerCopies","w->memberCalls,w->memberSteps,w->indexChecks,w->headerCopies")
    return files


def write_increment(path):
    baseline=parent.all_sources()
    chunks=[]
    for name,text in all_sources().items():
        old=baseline.get(name)
        if old is None:
            old=(ROOT/name).read_text(encoding="utf-8")
        chunks+=difflib.unified_diff(old.splitlines(True),text.splitlines(True),fromfile="a/"+name,tofile="b/"+name)
    path.write_text("".join(chunks),encoding="utf-8",newline="\n")


if __name__=="__main__":
    witness="--observer" in sys.argv
    if witness:
        sys.argv.remove("--observer")
    if sys.argv[1]=="--component":
        del sys.argv[1]
        sys.modules["game_spatial_sources"]=types.SimpleNamespace(ROOT=ROOT,DOCS=DOCS,SCOPE=SCOPE,all_sources=all_sources)
        fixture=DOCS/"iteration-0321/test_game_spatial.py"
        source=fixture.read_text(encoding="utf-8")
        anchor='    owned.write_text(text,encoding="utf-8",newline="\\n")'
        test = '''
  {
   int index=d->taskIndex;
   CHECK(index>=0&&index<runtime->task_count);
   d->taskIndex=-1;
   CHECK(!gsc_runtime_spatial_request_current(runtime,&savedReceipt,d->input,spatial_dispatch_current,d));
   d->taskIndex=runtime->task_count;
   CHECK(!gsc_runtime_spatial_request_current(runtime,&savedReceipt,d->input,spatial_dispatch_current,d));
   if(runtime->task_count>1){
    d->taskIndex=index?0:1;
    CHECK(!gsc_runtime_spatial_request_current(runtime,&savedReceipt,d->input,spatial_dispatch_current,d));
   }
   d->taskIndex=index;
   CHECK(gsc_runtime_spatial_request_current(runtime,&savedReceipt,d->input,spatial_dispatch_current,d));
  }
'''
        injection = '    text=text.replace("  savedInput=d->input;savedContext=d;",'+repr(test)+'+"  savedInput=d->input;savedContext=d;",1)\n'
        assert source.count(anchor)==1
        exec(compile(source.replace(anchor,injection+anchor),str(fixture),"exec"),
             {"__name__":"__main__","__file__":str(fixture)})

    elif sys.argv[1]=="--increment":
        write_increment(Path(sys.argv[2]))
    else:
        selected=all_sources(witness)
        if sys.argv[1]=="build":
            del sys.argv[1]
            sys.modules["proposal_sources"]=types.SimpleNamespace(ROOT=ROOT,all_sources=lambda:selected)
            runpy.run_path(str(DOCS/"iteration-0308/build_candidate.py"),run_name="__main__")
        else:
            parent.early.parent.parent.earlier.previous.previous.initial.prior.prior.prior.write_patch(Path(sys.argv[1]),selected)
