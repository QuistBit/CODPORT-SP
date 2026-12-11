"""Exercise the typed Session/VM callback using issued spatial requests."""
import importlib.util
import json
import sys
import types

import typed_owner_sources as proposal

ROOT=proposal.ROOT
DOCS=proposal.DOCS
previous=DOCS/"iteration-0321/test_game_spatial.py"
sys.modules["game_spatial_sources"]=proposal
spec=importlib.util.spec_from_file_location("e0323_component",previous)
fixture=importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixture)


def replace(text,old,new):
    assert text.count(old)==1,(old,text.count(old))
    return text.replace(old,new)


C_DECLARATIONS=r'''
int actor_main_owner_session_current(GscSession*);
void actor_main_owner_flip_forwarded(GscSession*);
static unsigned ownerExact,ownerWrongKey,ownerForeign,ownerRetired,ownerSession,ownerExpired;
static int ownerWatch,ownerMutation,ownerMutationFired;
'''

C_PROBE=r'''
  if(ownerWatch){
   CHECK(!gsc_runtime_spatial_request_check_owner(runtime,&savedReceipt,d->input,spatial_dispatch_current,d));
   ++ownerForeign;
  }
  if(ownerMutation&&!ownerMutationFired){
   ownerMutationFired=1;
   if(ownerMutation==1)((GscSpatialNativeRequest*)d->input)->kind^=1;
   else actor_main_owner_flip_forwarded(session);
  }
'''

C_CHECKS=r'''
  {
   int before=actorCalls;
   GscSpatialNativeRequest requestCopy=*d->input;
   GscSpatialNativeReceipt receiptCopy=savedReceipt;
   ++receiptCopy.task_serial;
   CHECK(!gsc_runtime_spatial_request_check_owner(runtime,&receiptCopy,d->input,spatial_dispatch_current,d));
   CHECK(!gsc_runtime_spatial_request_check_owner(runtime,NULL,d->input,spatial_dispatch_current,d));
   CHECK(!gsc_runtime_spatial_request_check_owner(runtime,&savedReceipt,&requestCopy,spatial_dispatch_current,d));
   CHECK(!gsc_runtime_spatial_request_check_owner(runtime,&savedReceipt,d->input,player_native_current,d));
   CHECK(!gsc_runtime_spatial_request_check_owner(runtime,&savedReceipt,d->input,spatial_dispatch_current,NULL));
   CHECK(!gsc_runtime_spatial_request_check_owner(NULL,&savedReceipt,d->input,spatial_dispatch_current,d));
   CHECK(actorCalls==before);
   ownerWrongKey+=6;
   ownerWatch=1;
   CHECK(gsc_runtime_spatial_request_check_owner(runtime,&savedReceipt,d->input,spatial_dispatch_current,d));
   CHECK(actorCalls>before);
   ++ownerExact;

   ownerMutation=1;ownerMutationFired=0;
   CHECK(!gsc_runtime_spatial_request_check_owner(runtime,&savedReceipt,d->input,spatial_dispatch_current,d));
   CHECK(ownerMutationFired&&!runtime->error[0]);
   ((GscSpatialNativeRequest*)d->input)->kind^=1;
   CHECK(gsc_runtime_spatial_request_current(runtime,&savedReceipt,d->input,spatial_dispatch_current,d));
   ++ownerRetired;

   ownerMutation=2;ownerMutationFired=0;
   CHECK(!actor_main_owner_session_current(session));
   CHECK(ownerMutationFired&&!runtime->error[0]);
   actor_main_owner_flip_forwarded(session);
   ownerMutation=ownerWatch=0;
   CHECK(actor_main_owner_session_current(session));
   ++ownerSession;
  }
'''

SESSION=r'''
int actor_main_owner_session_current(GscSession*s){
 return session_spatial_current(s->spatial_dispatch);
}
void actor_main_owner_flip_forwarded(GscSession*s){
 SessionSpatialLease*l=s->spatial_dispatch;
 if(!l)abort();
 ((GscSpatialNativeRequest*)l->forwarded)->kind^=1;
}
'''


def write_bridge(directory):
    fixture.write_bridge(directory)
    unit=directory/"tools/tests"
    main=unit/"actor_main_owned_test.c"
    text=main.read_text(encoding="utf-8")
    mark="static void probe_foreign_receipt(void);"
    text=replace(text,mark,C_DECLARATIONS+mark)
    mark="  CHECK(!gsc_runtime_spatial_request_receipt(runtime,d->input,sizeof(*d->input),spatial_dispatch_current,d,&out));"
    text=replace(text,mark,C_PROBE+mark)
    mark="  savedInput=d->input;savedContext=d;"
    text=replace(text,mark,C_CHECKS+mark)
    mark=" if(wakeProbe){CHECK(spatialCalls==1&&runResult==(transportMode==1));return transportMode==1;}"
    text=replace(text,mark,
        """ if(wakeProbe){
  CHECK(!gsc_runtime_spatial_request_check_owner(runtime,&savedReceipt,savedInput,spatial_dispatch_current,savedContext));
  ++ownerExpired;
  CHECK(spatialCalls==1&&runResult==(transportMode==1));return transportMode==1;
 }""")
    mark=' printf("SESSION_GAME_BRIDGE_RESULT'
    text=replace(text,mark,r'''
 CHECK(ownerExact==48&&ownerWrongKey==288&&ownerForeign>=144&&ownerRetired==48&&ownerSession==48&&ownerExpired==48);
 printf("TYPED_OWNER_RESULT exact=%u wrong_key=%u recursive_refused=%u VM_post=%u Session_post=%u expired=%u\n",
  ownerExact,ownerWrongKey,ownerForeign,ownerRetired,ownerSession,ownerExpired);
'''+mark)
    main.write_text(text,encoding="utf-8",newline="\n")
    session=unit/"actor_main_owned_session.c"
    session.write_text(session.read_text(encoding="utf-8")+SESSION,encoding="utf-8",newline="\n")


def save_receipt(directory,asan,exit_code):
    fixture.save_receipt(directory,asan,exit_code)
    path=directory/"receipt.json"
    receipt=json.loads(path.read_text(encoding="utf-8"))
    lines=(directory/"run.stdout.log").read_text(encoding="ascii").splitlines()
    result=next(line for line in lines if line.startswith("TYPED_OWNER_RESULT "))
    receipt["typed_owner"]=result
    receipt["scope"]=("Actual VM/Session and GAME clock adapter. Controlled certificates and clock. "
        "Exact receipt and wrong keys, nested refusal, expiry and separate VM/Session post-callback mutations.")
    path.write_text(json.dumps(receipt,indent=2)+"\n",encoding="utf-8",newline="\n")


def main():
    sys.modules["proposal_sources"]=types.SimpleNamespace(sources=fixture.vm_sources)
    sys.modules["bridge_fixture"]=types.SimpleNamespace(write_bridge=write_bridge)
    spec=importlib.util.spec_from_file_location("e0309_component",fixture.BASE/"run_session_bridge.py")
    component=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(component)
    component.save_receipt=save_receipt
    component.main()


if __name__=="__main__":
    main()
