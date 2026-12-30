"""Instrument the E0323 native GetEye observer with per-request work counters."""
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
HOST=parent.HOST
VM=parent.early.VM
HEADER="src/game/g_cod1_eye_work_diag.h"


def all_sources():
    files=parent.all_sources(True)

    def update(name,old,new,count=1):
        content=files.get(name)
        if content is None:
            content=(ROOT/name).read_text(encoding="utf-8")
        assert content.count(old)==count,(name,old[:120],content.count(old))
        files[name]=content.replace(old,new)

    def enter(name,signature,field):
        update(name,signature,signature+"\n E0324_ADD("+field+",1);")

    def instrument(name,func,field):
        name=HOST+name+".inc"
        content=files.get(name)
        if content is None:
            content=(ROOT/name).read_text(encoding="utf-8")
        i=content.index(func+"(")
        end=content.index("{",i)+1
        assert ";" not in content[i:end],func
        files[name]=content[:end]+"\n E0324_ADD("+field+",1);"+content[end:]

    files[HEADER]=Path(__file__).with_name("g_cod1_eye_work_diag.h").read_text(encoding="utf-8")
    update(VM+"gsc_fixture.c",'#include "gsc_fixture.h"','#include "gsc_fixture.h"\n#include "../g_cod1_eye_work_diag.h"\nC1EyeWork cod1EyeWork;')
    files[VM+"gsc_session.c"]='#include "../g_cod1_eye_work_diag.h"\n'+files[VM+"gsc_session.c"]
    entity=HOST+"g_cod1_entity_host.c"
    files[entity]='#include "../g_cod1_eye_work_diag.h"\n'+(ROOT/entity).read_text(encoding="utf-8")
    scope=parent.SCOPE
    files[scope]='#include "../g_cod1_eye_work_diag.h"\n'+files[scope]
    vm=VM+"gsc_vm_spatial_natives.inc"
    enter(vm,"static int spatial_dispatch_scope(const GscSpatialDispatch*d){","dispatch")
    enter(VM+"gsc_session.c","static int session_spatial_scope(const SessionSpatialLease*l){","session")
    enter(scope,"static int GscGameSpatialScope(const GscGameSpatialLease *l){","game")
    update(scope," lease.gameFrame=level.framenum;lease.previousTime=level.previousTime;",
           """ lease.gameFrame=level.framenum;lease.previousTime=level.previousTime;
 E0324_SET(physical,physical.now_ms);E0324_SET(gameFrame,lease.gameFrame);""")
    update(vm,"    GscSpatialNativeResult result;Value staged;char error[384];int kind,finished,ok,j,status=0;",
              "    GscSpatialNativeResult result;Value staged;char error[384];int kind,finished,ok,j,status=0,measure=0;")
    update(vm,"    expected=request;r->entity_method_busy=1;",
        """    expected=request;r->entity_method_busy=1;
    if(kind==GSC_SPATIAL_GET_EYE&&request.now_ms<=200&&!cod1EyeWork.active){
        memset(&cod1EyeWork,0,sizeof(cod1EyeWork));cod1EyeWork.active=1;measure=1;
        E0324_SET(slot,request.receiver.slot);E0324_SET(logical,request.now_ms);
        E0324_SET(taskSlots,r->task_count);E0324_SET(vmOpen,r->r237_frame_open);
    }""")
    update(vm,"    if(finished<0){r->entity_method_busy=0;return finished==-2;}",
              "    if(finished<0){if(measure)cod1EyeWork.active=0;r->entity_method_busy=0;return finished==-2;}")
    update(vm,'        r->entity_method_busy=0;return rfail(r,line,"spatial dispatch lacks a live task or sequence");}',
              '        if(measure)cod1EyeWork.active=0;\n        r->entity_method_busy=0;return rfail(r,line,"spatial dispatch lacks a live task or sequence");}')
    update(vm,"    dispatch.receipt.request=request;r->spatial_dispatch=&dispatch;",
              "    E0324_SET(controller,dispatch.receipt.controller.actor_serial!=0);\n    dispatch.receipt.request=request;r->spatial_dispatch=&dispatch;")
    update(vm,"    r->spatial_dispatch=NULL;r->entity_method_busy=0;\n    return status;",
        r'''    r->spatial_dispatch=NULL;r->entity_method_busy=0;
    if(measure){
        const C1EyeWork *w=&cod1EyeWork;
        cod1EyeWork.active=0;
        fprintf(stderr,
         "[E0324 WORK] slot=%u logic=%u host=%u gameframe=%u open=%u controller=%u slots=%u actor=%u hit=%u source=%u scripted=%u sparse=%u dobj=%u completion=%u ok=%d "
         "dispatch=%u session=%u game=%u look=%u read=%u resource_check=%u controller_check=%u source_check=%u tag=%u frame_check=%u member=%u slots_scanned=%u "
         "header_copies=%u header_bytes=%u body_copies=%u body_bytes=%u receipt_copies=%u receipt_bytes=%u frame_metadata_bytes=%u full_count=%u full_bytes=%u full_side_bytes=%u "
         "imports=%u import_visits=%u sparse_clock_bytes=%u sample_copies=%u sample_bytes=%u closures=%u closure_visits=%u source_passes=%u asb_passes=%u asb_visits=%u "
         "eye_alloc=%u eye_bytes=%u tag_alloc=%u tag_bytes=%u frame_alloc=%u frame_bytes=%u frame_reuse=%u resource_alloc=%u resource_bytes=%u resource_requests=%u resource_miss=%u\n",
         w->slot,w->logical,w->physical,w->gameFrame,w->vmOpen,w->controller,w->taskSlots,
         w->actor,w->hit,w->source,w->scripted,w->sparse,w->dobj,w->completions,status,
         w->dispatch,w->session,w->game,w->look,w->read,w->resources,w->controllerRead,w->sourceRead,w->tag,w->frame,
         w->memberCalls,w->memberSteps,w->headerCopies,w->headerBytes,w->bodyCopies,w->bodyBytes,w->receiptCopies,w->receiptBytes,w->frameMetadataBytes,
         w->fullTreeCopies,w->fullTreeBytes,w->fullTreeSideBytes,w->sparseImports,w->sparseImportVisits,w->sparseClockBytes,
         w->sampleCopies,w->sampleBytes,w->closurePasses,w->closureVisits,w->sourcePasses,w->asbPasses,w->asbVisits,
         w->eyeAllocs,w->eyeBytes,w->tagAllocs,w->tagBytes,w->frameAllocs,w->frameBytes,w->frameReuse,
         w->resourceAllocs,w->resourceBytes,w->resourceRequests,w->resourceMisses);
        fflush(stderr);
    }
    return status;''')
    life=VM+"gsc_vm_lifetime.inc"
    update(life,"    int n, count=r->task_count;\n    if(!r->lifetime_enabled)",
        "    int n, count=r->task_count;\n    E0324_ADD(memberCalls,1);\n    if(!r->lifetime_enabled)")
    for expr,steps in [("&r->tasks[n]","n+1"),("r->lifetime_tasks[n]","n+1"),("r->extra_tasks[n]","embedded+n+1")]:
        update(life,f"if({expr}==task)return 1;",f"if({expr}==task){{E0324_ADD(memberSteps,{steps});return 1;}}")
    update(life,"    return 0;\n}\nstatic void task_results_clear",
        "    E0324_ADD(memberSteps,count);\n    return 0;\n}\nstatic void task_results_clear")

    look=parent.early.parent.LOOK
    enter(look,"static int ActorLookScope(C1ALCall*c){","look")
    enter(look,"static int ActorEyeComplete(void*context,const GscSpatialNativeResult*reply){","completions")
    update(look," s=malloc(sizeof(*s));if(!s)return 0;s->observeOnly=0;",
        """ E0324_SET(actor,1);E0324_SET(sparse,cod1NativeAnimEnabled);E0324_SET(dobj,cod1NativeDObjEnabled);
 s=malloc(sizeof(*s));if(!s)return 0;E0324_ALLOC(eye,sizeof(*s));
 E0324_ADD(bodyCopies,2);E0324_ADD(bodyBytes,sizeof(s->actor)+sizeof(s->body));s->observeOnly=0;""")
    update(look," hit=cache->valid&&cache->tick==c.now&&!memcmp(&cache->lease,&c.lease,sizeof(c.lease));",
        " hit=cache->valid&&cache->tick==c.now&&!memcmp(&cache->lease,&c.lease,sizeof(c.lease));E0324_SET(hit,hit);")
    update(look,"   s->read=*c.poseRead;s->cache=next;", "   s->read=*c.poseRead;E0324_COPY(receipt,sizeof(s->read));s->cache=next;")

    pose=HOST+"g_cod1_actor_pose_read.inc"
    for sig,field in [
        ("static int ActorPoseReadAllowed(const C1GARecord*r,int now,const C1ActorPoseRead*read){","read"),
        ("static int ActorPoseReadResourcesCurrent(const C1ActorPoseRead*read){","resources"),
        ("static int ActorPoseReadSourceCurrent(const C1GARecord*r,const C1ActorPoseRead*read){","sourceRead"),
    ]: enter(pose,sig,field)
    update(pose,"read.header=*r;","read.header=*r;E0324_COPY(header,sizeof(read.header));",2)
    update(pose," *out=read;\n return 1;\n}"," *out=read;E0324_COPY(receipt,sizeof(read));\n return 1;\n}",2)
    enter(HOST+"g_cod1_actor_controller_animation.inc",
        "static int ActorControllerAnimationPoseWindow(const cod1SpatialControllerRead_t*read){","controllerRead")

    frame=HOST+"g_cod1_actor_face_frame.inc"
    enter(frame,"static int ActorFaceFrameReadCurrent(C1FaceFrameCall *c){","frame")
    enter(frame,"static int ActorFaceFrameClosureView(const C1GARecord*r,const C1ActorXAnimView *view){","closurePasses")
    update(frame,"  if(!view&&i+4<=C1GA_COUNT&&ActorFaceFourDormant(r,i)){i+=3;continue;}",
        """  if(!view&&i+4<=C1GA_COUNT&&ActorFaceFourDormant(r,i)){E0324_ADD(closureVisits,4);i+=3;continue;}
  E0324_ADD(closureVisits,1);""")
    update(frame," c->tree=r;c->saved=*r;c->treeIdentity=r->notify->ownerIdentity;\n c->frame=cod1FaceFrames[c->lease.actorIndex];",
        """ c->tree=r;c->saved=*r;c->treeIdentity=r->notify->ownerIdentity;
 E0324_COPY(header,sizeof(c->saved));
 c->frame=cod1FaceFrames[c->lease.actorIndex];E0324_ADD(frameMetadataBytes,sizeof(c->frame));""")
    update(frame," memcpy(c->actor,cod1Actors+c->lease.actorIndex,sizeof(*c->actor));",
        " E0324_ADD(bodyCopies,2);E0324_ADD(bodyBytes,sizeof(*c->actor)+sizeof(*c->entity));\n memcpy(c->actor,cod1Actors+c->lease.actorIndex,sizeof(*c->actor));")
    workspace=HOST+"g_cod1_face_frame_workspace45.h"
    update(workspace," if(a)actorFaceIdle45=NULL;\n else a=malloc(sizeof(*a));",
        """ if(a){actorFaceIdle45=NULL;E0324_ADD(frameReuse,1);}
 else{a=malloc(sizeof(*a));if(a)E0324_ALLOC(frame,sizeof(*a));}""")
    clone=HOST+"g_cod1_actor_clone_storage45.h"
    update(clone," memcpy(stage->nodes,old->nodes,C1GA_COUNT*sizeof(*stage->nodes));",
        """ E0324_COPY(fullTree,C1GA_COUNT*sizeof(*stage->nodes));
 E0324_ADD(fullTreeSideBytes,sizeof(*stage->notify)+(size_t)old->notify->nameCount*sizeof(*stage->names));
 memcpy(stage->nodes,old->nodes,C1GA_COUNT*sizeof(*stage->nodes));""")

    tag=HOST+"g_cod1_actor_face_tags.inc"
    enter(tag,"static int ActorFaceTagCurrent(const C1FActorTagCall *c){","tag")
    update(tag," fileHandle_t f=0;void *p=NULL;int n=trap_FS_FOpenFile(path,&f,FS_READ);",
        " fileHandle_t f=0;void *p=NULL;int n;\n E0324_ADD(resourceRequests,1);n=trap_FS_FOpenFile(path,&f,FS_READ);")
    update(tag," p=calloc(1,(size_t)n);if(!p)goto done;c->readBuffer=p;",
        " p=calloc(1,(size_t)n);if(!p)goto done;E0324_ALLOC(resource,n);c->readBuffer=p;")
    update(tag," c->stageResource=calloc(1,sizeof(*c->stageResource));if(!c->stageResource)return NULL;",
        """ E0324_ADD(resourceMisses,1);
 c->stageResource=calloc(1,sizeof(*c->stageResource));if(!c->stageResource)return NULL;
 E0324_ALLOC(resource,sizeof(*c->stageResource));""")
    update(tag," c=calloc(1,sizeof(*c));if(!c)return 0;c->serial=cod1FaceTagSerial;",
        " c=calloc(1,sizeof(*c));if(!c)return 0;E0324_ALLOC(tag,sizeof(*c));c->serial=cod1FaceTagSerial;")
    update(tag," c->actorBefore=cod1Actors[c->lease.actorIndex];c->entityBefore=g_entities[actor->slot];c->genericBefore=cod1GenericActors[c->lease.actorIndex];",
        """ c->actorBefore=cod1Actors[c->lease.actorIndex];c->entityBefore=g_entities[actor->slot];c->genericBefore=cod1GenericActors[c->lease.actorIndex];
 E0324_COPY(header,sizeof(c->genericBefore));E0324_ADD(bodyCopies,2);E0324_ADD(bodyBytes,sizeof(c->actorBefore)+sizeof(c->entityBefore));""")
    update(tag," cod1FaceTagOperation=c;cod1FaceTagBusy=c->actor.epoch;\n if(!c->sourcePose){",
        """ cod1FaceTagOperation=c;cod1FaceTagBusy=c->actor.epoch;
 E0324_SET(source,c->sourcePose>0);E0324_SET(scripted,c->scripted);
 if(!c->sourcePose){""")
    update(tag," memcpy(c->weights,weights,sizeof(weights));memcpy(c->phases,phases,sizeof(phases));",
        """ E0324_ADD(sampleCopies,2);E0324_ADD(sampleBytes,sizeof(weights)+sizeof(phases));
 memcpy(c->weights,weights,sizeof(weights));memcpy(c->phases,phases,sizeof(phases));""")
    asb=HOST+"g_cod1_actor_scripted_frame.inc"
    update(asb," for(i=0;i<C1ASB14_NODES;i++){\n  const c1afu14Definition_t*d=C1ASB14_Definition(i);unsigned source=d->ordinal;const char*name;",
        """ E0324_ADD(asbPasses,1);
 for(i=0;i<C1ASB14_NODES;i++){
  const c1afu14Definition_t*d=C1ASB14_Definition(i);unsigned source=d->ordinal;const char*name;
  E0324_ADD(asbVisits,1);""")
    update(asb," memcpy(output,weights,sizeof(weights));memcpy(phases,times,sizeof(times));if(facial)memcpy(facial,face,sizeof(face));ok=1;",
        """ E0324_ADD(sampleCopies,2+(facial!=NULL));E0324_ADD(sampleBytes,sizeof(weights)+sizeof(times)+(facial?sizeof(face):0));
 memcpy(output,weights,sizeof(weights));memcpy(phases,times,sizeof(times));if(facial)memcpy(facial,face,sizeof(face));ok=1;""")
    instrument("g_cod1_actor_source_pose","static int ActorSourcePoseCollectRead","sourcePasses")
    xanim=HOST+"g_cod1_actor_xanim.inc"
    update(xanim,"    if (!C1XAnimStart(&tx,&owner->tree)) return NULL;\n    for (i=0;i<C1GA_COUNT;i++) {",
        """    if (!C1XAnimStart(&tx,&owner->tree)) return NULL;
    E0324_ADD(sparseImports,1);
    for (i=0;i<C1GA_COUNT;i++) {
        E0324_ADD(sparseImportVisits,1);""")
    update(xanim,"        row->server = *node;", "        row->server = *node;E0324_ADD(sparseClockBytes,sizeof(*node));")
    return files


if __name__=="__main__":
    selected=all_sources()
    if len(sys.argv)>1 and sys.argv[1]=="build":
        del sys.argv[1]
        sys.modules["proposal_sources"]=types.SimpleNamespace(ROOT=ROOT,all_sources=lambda:selected)
        runpy.run_path(str(DOCS/"iteration-0308/build_candidate.py"),run_name="__main__")
    else:
        parent.early.parent.parent.earlier.previous.previous.initial.prior.prior.prior.write_patch(Path(sys.argv[1]),selected)
