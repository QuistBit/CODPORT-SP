"""Exercise the actual common adapter using E0309's issued VM/Session fixture."""
from pathlib import Path
import hashlib
import importlib.util
import json
import re
import sys
import types

import game_spatial_sources as proposal

ROOT=proposal.ROOT
BASE=proposal.DOCS/"iteration-0307"
VM="src/game/cod1_gsc/"


def vm_sources():
    return {path.removeprefix(VM):text for path,text in proposal.all_sources().items() if path.startswith(VM)}


def write_bridge(directory):
    unit=directory/"src/game/gsc_host"
    unit.mkdir(parents=True,exist_ok=True)
    actual=proposal.all_sources()
    scope=unit/"g_cod1_game_spatial.inc"
    scope.write_text(actual[proposal.SCOPE],encoding="utf-8",newline="\n")
    header="src/game/g_cod1_spatial_borrow.h"
    (directory/header).write_text(actual[header],encoding="utf-8",newline="\n")
    ammo=(ROOT/"src/game/bg_cod1_ammo_registry.h").read_text(encoding="utf-8")
    overlap=re.search(r"static int CAR_Overlap\([^\{]+\{[^\}]+\}",ammo)[0]
    c=r'''
#define COD1_GSC_TEST_WIP 1
#include "../g_local.h"
#include "../g_cod1_actor.h"
#include "../g_cod1_node_host.h"
#include "../cod1_gsc/gsc_session.h"
#include "../g_cod1_spatial_borrow.h"
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>

level_locals_t level;
static GscSession *gscTestSession;
static uint64_t gscTestId,gscTestMapEpoch,bridgeEpoch;
static int gscTestStopRequested,gscTestCompleted;
static int actorRoute,bridgeOwner=1;
uint64_t G_Cod1EntityMapEpoch(void){return bridgeEpoch;}

''' + overlap + r'''
static int WeaponRegistrationPrivate(const void *p,size_t bytes){
 return CAR_Overlap(p,bytes,&level,sizeof(level))||
  CAR_Overlap(p,bytes,&gscTestSession,sizeof(gscTestSession))||
  CAR_Overlap(p,bytes,&gscTestId,sizeof(gscTestId));
}
int G_Cod1GscActorReadPhase(cod1ActorReadPhase_t *out){(void)out;return 0;}
int G_Cod1ActorEyeOwnsCompletion(GscSpatialComplete f,const void *p,size_t bytes){
 (void)f;(void)p;(void)bytes;return 0;
}
static int bridge_owner(void *unused){(void)unused;return bridgeOwner;}
#include "g_cod1_game_spatial.inc"

void actor_bridge_set_route(int actor){actorRoute=actor;}
int actor_bridge_foreign(void){
 GscGameSpatialLease *l=gscGameSpatialActive;
 if(!l)return 0;
 assert(!G_Cod1GscSpatialRequestCurrent(l->physical,GscGameSpatialCurrent,l));
 return 1;
}
GscSpatialNativeHost actor_bridge_select(GscSession *s,int origin,int logical,const GscSpatialNativeHost *host){
 const GscSpatialNativeHost *selected;
 assert(!gscGameSpatialActive);
 memset(&gscGameSpatialBinding,0,sizeof(gscGameSpatialBinding));
 memset(&level,0,sizeof(level));
 gscTestSession=s;gscTestId=31;gscTestMapEpoch=bridgeEpoch=77;
 level.time=origin+logical;level.previousTime=level.time-1;level.framenum=8;
 gscTestStopRequested=gscTestCompleted=0;bridgeOwner=1;
 selected=GscGameSpatialSelect(host,actorRoute?bridge_owner:NULL,actorRoute);
 assert(selected&&!GscGameSpatialSelect(host,NULL,0));
 return *selected;
}
int actor_bridge_host_time(void){return level.time;}
int actor_bridge_probe(const GscSpatialNativeRequest *q,int (*f)(void *),void *x){
 GscGameSpatialLease *l=gscGameSpatialActive;
 GscSpatialNativeRequest copy=*q;cod1SpatialControllerRead_t receipt,before;
 assert(l&&G_Cod1GscSpatialRequestCurrent(q,f,x));
 assert(!G_Cod1GscSpatialRequestCurrent(&copy,f,x));
 assert(!G_Cod1GscSpatialRequestCurrent(q,f,NULL));
 assert(!G_Cod1GscSpatialRequestCurrent(q,l->current,l->context));
 assert(!GscGameSpatialBuffers(q,&l->receipt,sizeof(l->receipt),NULL,0));
 assert(!GscGameSpatialSelect(&l->binding->backend,NULL,0));
 assert((GscGameSpatialPoseLease(q,f,x)!=NULL)==actorRoute);
 if(!actorRoute){
  memset(&receipt,0xa7,sizeof(receipt));before=receipt;
  assert(!G_Cod1GscSpatialControllerRead(q,f,x,&receipt));
  assert(!memcmp(&receipt,&before,sizeof(receipt)));
 }
 if(actorRoute){bridgeOwner=0;assert(!f(x));bridgeOwner=1;}
 ++level.time;assert(!G_Cod1GscSpatialRequestCurrent(q,f,x));--level.time;
 ++level.previousTime;assert(!G_Cod1GscSpatialRequestCurrent(q,f,x));--level.previousTime;
 ++level.framenum;assert(!G_Cod1GscSpatialRequestCurrent(q,f,x));--level.framenum;
 ++bridgeEpoch;assert(!G_Cod1GscSpatialRequestCurrent(q,f,x));--bridgeEpoch;
 ++gscTestId;assert(!G_Cod1GscSpatialRequestCurrent(q,f,x));--gscTestId;
 gscTestStopRequested=1;assert(!G_Cod1GscSpatialRequestCurrent(q,f,x));gscTestStopRequested=0;
 assert(f(x)&&G_Cod1GscSpatialRequestCurrent(q,f,x));
 return 1;
}
int actor_bridge_expired(void){
 assert(!gscGameSpatialActive);
 assert(!G_Cod1GscSpatialRequestCurrent(NULL,NULL,NULL));return 1;
}
'''
    (unit/"bridge_component.inc").write_text(c,encoding="utf-8",newline="\n")
    tests=directory/"tools/tests"
    (tests/"bridge_component.c").write_text('#include "../../src/game/gsc_host/bridge_component.inc"\n',
                                           encoding="utf-8",newline="\n")
    owned=tests/"actor_main_owned_test.c"
    text=owned.read_text(encoding="utf-8")
    changes={
        "int stack,owned,wake,transport,origin,cases=0;":
            "extern void actor_bridge_set_route(int);\n int stack,owned,wake,transport,origin,route,cases=0;",
        " for(origin=0;origin<2;": " for(route=0;route<2;++route)for(origin=0;origin<2;",
        "Observation o;bridgeOrigin=": "Observation o;actor_bridge_set_route(route);bridgeOrigin=",
        'ISSUED_EYE origin=%d': 'ISSUED_EYE actor_route=%d origin=%d',
        '\n",bridgeOrigin,stack': '\n",route,bridgeOrigin,stack',
        'cases=%d no_notify_controls=8 deliberate_refusals=8 transport_successes=8 late_certificate_retirements=8 GAME_borrow=UNQUALIFIED':
            'cases=%d world_routes=32 actor_routes=32 no_notify_controls=16 deliberate_refusals=16 transport_successes=16 late_certificate_retirements=16',
    }
    for old,new in changes.items():
        old=old.replace('\n",bridgeOrigin','\\n",bridgeOrigin')
        new=new.replace('\n",route','\\n",route')
        assert text.count(old)==1,old
        text=text.replace(old,new)
    owned.write_text(text,encoding="utf-8",newline="\n")


def pin(p):
    data=p.read_bytes()
    return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())


def save_receipt(d,asan,exit_code):
    stdout=d/"run.stdout.log"
    stderr=d/"run.stderr.log"
    text=stdout.read_text(encoding="ascii")
    assert exit_code==0 and not stderr.read_bytes()
    assert text.count("ISSUED_EYE actor_route=0")==text.count("ISSUED_EYE actor_route=1")==32
    assert "cases=64 world_routes=32 actor_routes=32 no_notify_controls=16 deliberate_refusals=16 transport_successes=16 late_certificate_retirements=16" in text
    sources={str(p.relative_to(d)).replace("\\","/"):pin(p) for p in (
        *sorted((d/"tools/tests").iterdir()),d/"src/game/gsc_host/bridge_component.inc",
        d/"src/game/gsc_host/g_cod1_game_spatial.inc",d/"src/game/g_cod1_spatial_borrow.h",
        *((d/VM)/name for name in sorted(vm_sources())))}
    for path,saved in vm_sources().items():
        assert ((d/VM)/path).read_bytes()==saved.encode()
    (d/"receipt.json").write_text(json.dumps(dict(
        asan=asan,exit_code=exit_code,cases=64,world_routes=32,actor_routes=32,results=text.splitlines()[-1],
        stdout=pin(stdout),stderr=pin(stderr),compiled_inputs=sources,exe=pin(d/"controller-eye.exe"),
        scope="Real issued VM/Session and GAME adapter. Controlled backend, resource authority, clock and completion provider."
    ),indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    sys.modules["proposal_sources"]=types.SimpleNamespace(sources=vm_sources)
    sys.modules["bridge_fixture"]=types.SimpleNamespace(write_bridge=write_bridge)
    spec=importlib.util.spec_from_file_location("e0309_component",BASE/"run_session_bridge.py")
    component=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(component)
    component.save_receipt=save_receipt
    component.main()
