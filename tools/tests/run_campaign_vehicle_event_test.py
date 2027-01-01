"""Exercise typed script events with the real x86 campaign VM and node validator."""
import argparse
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
CAMPAIGN = ROOT / "tools/source-revisions/campaign"

CHECK = r"""
#include <assert.h>
#include "gsc_fixture.c"
void __cdecl G_Printf(const char *fmt,...){(void)fmt;}

static int calls,mode;
static int check_node(void *ctx,const GscVehicleNodeRef *ref,int now,int *live,char *why,
                      size_t cap,int (*current)(void *),void *lease){
    GscRuntime *r=ctx;
    assert(current(lease)==1&&now==150&&r->vehicle_node_busy&&r->entity_method_busy);
    ++calls;
    *live=(ref->epoch>0&&ref->generation>0&&ref->index<40);
    if(mode==1)*live=0;
    if(mode==2)*live=2;
    if(mode==3)++((GscVehicleNodeRef*)ref)->generation;
    if(mode==4)++r->now_ms;
    if(mode==6)++r->executing_task->serial;
    if(mode==7&&calls==2)*live=0;
    if(mode==8&&calls==2)--r->task_count;
    if(mode==9&&calls==2)r->next_serial=r->executing_task->serial;
    return mode==5?0:1;
}
static int send_event(GscRuntime *r,int task,int op,const Value *owner,const char *filter){
    Task *t=r->tasks+task;
    Frame *f=&t->frames[0];
    Value args[2]={{0}};
    int indices[2]={0};
    r->executing_task=t;
    assert(t->status==TASK_READY);
    args[0].kind=V_STRING;strcpy(args[0].str,"land");
    if(filter){args[1].kind=V_STRING;strcpy(args[1].str,filter);}
    return run_payload_event(r,t,f,op,owner,args,indices,filter?2:1,12);
}
static int check_path_node(void *ctx,const GscNodeRef *ref,int now,int *live,char *why,
                           size_t cap,int (*current)(void *),void *lease){
    GscRuntime *r=ctx;
    assert(current(lease)==1&&now==150&&r->node_query_busy&&r->entity_method_busy);
    assert(!r->vehicle_node_busy);
    ++calls;
    *live=(ref->epoch>0&&ref->generation>0&&ref->index<40);
    if(mode==1)*live=0;
    if(mode==2)*live=2;
    if(mode==3)++((GscNodeRef*)ref)->generation;
    if(mode==4)++r->now_ms;
    if(mode==6)++r->executing_task->serial;
    if(mode==7&&calls==2)*live=0;
    if(mode==8&&calls==2)--r->task_count;
    if(mode==9&&calls==2)r->next_serial=r->executing_task->serial;
    return mode==5?0:1;
}
static GscRuntime *fresh(GscProgram *g){
    GscRuntime *r=calloc(1,sizeof(*r));int i;
    assert(r);r->program=g;
    g->vehicle_nodes_selected=1;
    r->vehicle_nodes_enabled=r->state_enabled=r->arrays_enabled=1;
    r->event_payloads_enabled=r->endon_enabled=r->waittillmatch_enabled=1;
    r->vehicle_nodes.user=r;r->vehicle_nodes.validate=check_node;
    g->node_queries_selected=r->node_queries_enabled=1;
    r->node_queries.user=r;r->node_queries.validate=check_path_node;
    if(g->r237_frame_buckets_selected)assert(gsc_runtime_select_r237_frame_buckets(r));
    r->now_ms=150;r->task_count=7;r->next_serial=8;
    for(i=0;i<r->task_count;i++){
        r->tasks[i].serial=i+1;r->tasks[i].depth=1;r->tasks[i].status=TASK_READY;
    }
    return r;
}
static void path_events(GscProgram *g){
    GscRuntime *r;
    Value path={0},vehicle={0},other,changed,wrong;
    const GscEntityRef same={UINT64_C(0x100000008),19,4};
    path.kind=V_NODE;path.node=(GscNodeRef){same.epoch,19,4};
    vehicle.kind=V_VEHICLE_NODE;vehicle.vehicle_node=(GscVehicleNodeRef){same.epoch,19,4};
    other=changed=wrong=path;
    ++other.node.index;++changed.node.generation;wrong.node.epoch=8;
    mode=0;calls=0;r=fresh(g);
    /* A loop can run on a path node while the actor itself is a model.
     * The same reference numbers in other domains must not cancel it. */
    assert(send_event(r,0,ENTITY_EVENT_ENDON,&path,NULL));
    assert(send_event(r,0,ENTITY_EVENT_ENDON,&path,NULL)&&r->tasks[0].endon_count==1);
    assert(send_event(r,0,ENTITY_EVENT_WAITTILL,&path,NULL));
    assert(send_event(r,1,ENTITY_EVENT_WAITTILLMATCH,&path,"end"));
    assert(send_event(r,2,ENTITY_EVENT_WAITTILL,&vehicle,NULL));
    assert(send_event(r,3,ENTITY_EVENT_WAITTILL,&other,NULL));
    assert(send_event(r,4,ENTITY_EVENT_WAITTILL,&changed,NULL));
    assert(send_event(r,5,ENTITY_EVENT_ENDON,&vehicle,NULL));
    assert(send_event(r,5,ENTITY_EVENT_ENDON,&other,NULL)&&r->tasks[5].endon_count==2);
    assert(send_event(r,6,ENTITY_EVENT_NOTIFY,&wrong,NULL));
    assert(!endon_matches(r,r->tasks,&same,"land")&&!payload_matches(r->tasks,&same,"land"));
    assert(payload_deliver(r,&same,"land",NULL,0,12)==0);
    for(int i=0;i<5;i++)assert(r->tasks[i].status==TASK_EVENT);
    assert(send_event(r,6,ENTITY_EVENT_NOTIFY,&path,"start"));
    assert(r->tasks[0].status==TASK_DEAD&&r->tasks[0].context_retired);
    assert(r->tasks[5].status==TASK_READY&&r->tasks[5].endon_count==2);
    assert(r->tasks[1].status==TASK_EVENT);
    assert(send_event(r,6,ENTITY_EVENT_NOTIFY,&path,"end"));
    assert(r->tasks[1].status==TASK_READY&&!r->tasks[1].event_match_active);
    for(int i=2;i<5;i++)assert(r->tasks[i].status==TASK_EVENT);
    assert(send_event(r,6,ENTITY_EVENT_NOTIFY,&vehicle,NULL));
    assert(r->tasks[2].status==TASK_READY&&r->tasks[5].status==TASK_DEAD);
    assert(r->tasks[3].status==TASK_EVENT&&r->tasks[4].status==TASK_EVENT);
    assert(send_event(r,6,ENTITY_EVENT_NOTIFY,&changed,NULL));
    assert(r->tasks[3].status==TASK_EVENT&&r->tasks[4].status==TASK_READY);
    assert(!r->error[0]);free(r);
    for(int i=1;i<=9;i++){
        mode=0;r=fresh(g);
        assert(send_event(r,0,ENTITY_EVENT_WAITTILL,&path,NULL));
        assert(send_event(r,1,ENTITY_EVENT_ENDON,&path,NULL));
        calls=0;mode=i;
        assert(!send_event(r,6,ENTITY_EVENT_NOTIFY,&path,NULL));
        assert(r->error[0]&&r->tasks[0].status==TASK_EVENT&&!r->entity_method_busy&&!r->node_query_busy);
        assert(r->tasks[1].status==TASK_READY&&r->tasks[1].endon_count==1&&calls==(i>=7?2:1));
        free(r);
    }
    mode=0;calls=0;r=fresh(g);r->node_queries_enabled=0;
    assert(!send_event(r,0,ENTITY_EVENT_ENDON,&path,NULL)&&r->error[0]&&!calls);
    assert(!r->tasks[0].endon_count);free(r);
    r=fresh(g);wrong=path;wrong.node.generation=0;
    assert(!send_event(r,0,ENTITY_EVENT_WAITTILL,&wrong,NULL)&&r->error[0]&&!calls);
    assert(r->tasks[0].status==TASK_READY);free(r);
    r=fresh(g);r->tasks[0].serial=0;
    assert(send_event(r,0,ENTITY_EVENT_ENDON,&path,NULL));
    assert(send_event(r,6,ENTITY_EVENT_NOTIFY,&path,NULL)&&r->tasks[0].status==TASK_DEAD);
    free(r);
    puts("PASS path events, separate node domains, identity, matching, endon and commit validation");
}
int main(void){
    GscProgram *g=calloc(1,sizeof(*g));
    GscRuntime *r;Task *tasks;
    Value node={0},level={0},other,changed,wrong;
    GscEntityRef same={UINT64_C(0x100000008),19,4};
    assert(g);
    path_events(g);calls=0;
    node.kind=V_VEHICLE_NODE;node.vehicle_node=(GscVehicleNodeRef){same.epoch,19,4};
    other=changed=wrong=node;
    ++other.vehicle_node.index;++changed.vehicle_node.generation;
    wrong.vehicle_node.epoch=8;level.kind=V_LEVEL;
    r=fresh(g);tasks=r->tasks;
    if(!send_event(r,0,ENTITY_EVENT_WAITTILL,&node,NULL)){
        fprintf(stderr,"first node waiter: %s\n",r->error);return 1;
    }
    assert(send_event(r,1,ENTITY_EVENT_WAITTILLMATCH,&node,"ready"));
    assert(send_event(r,2,ENTITY_EVENT_WAITTILL,&other,NULL));
    assert(send_event(r,3,ENTITY_EVENT_WAITTILL,&level,NULL));
    assert(send_event(r,4,ENTITY_EVENT_ENDON,&node,NULL));
    assert(send_event(r,4,ENTITY_EVENT_ENDON,&node,NULL)&&tasks[4].endon_count==1);
    assert(send_event(r,4,ENTITY_EVENT_WAITTILL,&node,NULL));
    assert(send_event(r,5,ENTITY_EVENT_WAITTILL,&changed,NULL));
    assert(!payload_matches(&tasks[0],&same,"land")&&!payload_matches(&tasks[0],NULL,"land"));
    assert(!endon_matches(r,&tasks[4],&same,"land")&&!endon_matches(r,&tasks[4],NULL,"land"));
    assert(send_event(r,6,ENTITY_EVENT_NOTIFY,&wrong,NULL));
    assert(payload_deliver(r,&same,"land",NULL,0,12)==0);
    for(int i=0;i<6;i++)assert(tasks[i].status==TASK_EVENT);
    assert(send_event(r,6,ENTITY_EVENT_NOTIFY,&node,"other"));
    assert(tasks[0].status==TASK_READY&&tasks[1].status==TASK_EVENT);
    assert(tasks[4].status==TASK_DEAD&&tasks[4].context_retired);
    assert(send_event(r,6,ENTITY_EVENT_NOTIFY,&node,"ready"));
    assert(tasks[1].status==TASK_READY&&!tasks[1].event_match_active);
    assert(tasks[2].status==TASK_EVENT&&tasks[3].status==TASK_EVENT&&tasks[5].status==TASK_EVENT);
    assert(send_event(r,6,ENTITY_EVENT_NOTIFY,&changed,NULL)&&tasks[5].status==TASK_READY);
    assert(send_event(r,6,ENTITY_EVENT_NOTIFY,&other,NULL)&&tasks[2].status==TASK_READY);
    assert(send_event(r,6,ENTITY_EVENT_NOTIFY,&level,NULL)&&tasks[3].status==TASK_READY);
    assert(!r->error[0]&&calls==17);
    free(r);
    /* Serial zero is a valid issued root. It can own filters, cancel a
     * child and notify independently of the order of its directory slot. */
    r=fresh(g);r->tasks[0].serial=0;
    assert(send_event(r,0,ENTITY_EVENT_WAITTILLMATCH,&node,"ready"));
    assert(send_event(r,1,ENTITY_EVENT_NOTIFY,&node,"ready")&&r->tasks[0].status==TASK_READY);
    assert(send_event(r,1,ENTITY_EVENT_ENDON,&node,NULL));
    assert(send_event(r,0,ENTITY_EVENT_NOTIFY,&node,NULL)&&r->tasks[1].status==TASK_DEAD);
    assert(send_event(r,0,ENTITY_EVENT_ENDON,&node,NULL));
    assert(send_event(r,2,ENTITY_EVENT_NOTIFY,&node,NULL)&&r->tasks[0].status==TASK_DEAD);
    assert(!r->error[0]);free(r);
    for(int i=0;i<3;i++){
        r=fresh(g);calls=0;
        if(!i)r->next_serial=r->tasks[6].serial;
        if(i==1){r->tasks[6].serial=0;r->next_serial=0;}
        if(i==2)r->task_count=6;
        assert(!send_event(r,6,ENTITY_EVENT_NOTIFY,&node,NULL)&&r->error[0]&&!calls);
        free(r);
    }
    for(int i=1;i<=9;i++){
        mode=0;r=fresh(g);
        assert(send_event(r,0,ENTITY_EVENT_WAITTILL,&node,NULL));
        assert(send_event(r,1,ENTITY_EVENT_ENDON,&node,NULL));
        calls=0;mode=i;
        assert(!send_event(r,6,ENTITY_EVENT_NOTIFY,&node,NULL));
        assert(r->error[0]&&r->tasks[0].status==TASK_EVENT&&!r->entity_method_busy&&!r->vehicle_node_busy);
        assert(r->tasks[1].status==TASK_READY&&r->tasks[1].endon_count==1);
        assert(calls==(i>=7?2:1));
        free(r);
    }
    mode=0;calls=0;r=fresh(g);
    assert(send_event(r,6,ENTITY_EVENT_ENDON,&node,NULL));
    assert(send_event(r,6,ENTITY_EVENT_NOTIFY,&node,NULL));
    assert(r->tasks[6].status==TASK_DEAD&&r->tasks[6].context_retired&&!r->error[0]);
    free(r);
    assert(gsc_program_select_r237_frame_buckets(g));
    r=fresh(g);r->advancing=1;
    assert(send_event(r,6,ENTITY_EVENT_ENDON,&other,NULL));
    assert(send_event(r,6,ENTITY_EVENT_ENDON,&node,NULL));
    assert(send_event(r,6,ENTITY_EVENT_NOTIFY,&node,NULL));
    assert(r->tasks[6].status==TASK_READY&&!r->tasks[6].context_retired&&r->tasks[6].endon_count==1);
    assert(r->tasks[6].endon[0].scope==EVENT_VEHICLE_NODE);
    assert(vehicle_node_ref_equal(&r->tasks[6].endon[0].vehicle,&other.vehicle_node));
    free(r);
    r=fresh(g);wrong=node;wrong.vehicle_node.generation=0;calls=0;
    assert(!send_event(r,1,ENTITY_EVENT_WAITTILL,&wrong,NULL)&&r->error[0]);
    assert(!calls&&r->tasks[1].status==TASK_READY);
    free(r);free(g);
    puts("PASS node waittill, filters, endon, issued root zero, directory and 9 invalid callbacks");
    return 0;
}
"""


def stage(folder):
    """Use the campaign overlay and then the base source for quoted includes."""
    pending = [Path("src/game/cod1_gsc") / name for name in
               ("gsc_fixture.c", "gsc_native_imports.c", "gsc_session.c")]
    done = set()
    while pending:
        path = pending.pop()
        if path in done:
            continue
        done.add(path)
        source = CAMPAIGN / path
        if not source.is_file():
            source = ROOT / path
        target = folder / path
        target.parent.mkdir(exist_ok=True, parents=True)
        data = source.read_bytes()
        target.write_bytes(data)
        for part in re.findall(rb'(?m)^\s*#\s*include\s+"([^"]+)"', data):
            inc = (ROOT / path.parent / part.decode("ascii")).resolve().relative_to(ROOT)
            if (CAMPAIGN / inc).is_file() or (ROOT / inc).is_file():
                pending.append(inc)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        stage(path)
        (path / "events.c").write_text(CHECK, encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/std:c11", "/MT", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "events.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "src/game/cod1_gsc/gsc_session.c", "/link", "/opt:ref", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "events.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
