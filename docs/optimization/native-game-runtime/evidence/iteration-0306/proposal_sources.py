"""Unapplied VM/Session request-provenance proposal, without GAME grants."""
from pathlib import Path
import difflib

ROOT=Path(__file__).resolve().parents[5]
HEADER='''/* Private GAME VM/Session interface. A receipt proves an active spatial
 * dispatch, not Actor ownership, resource readiness or clock permission. */
#ifndef COD1_GSC_SPATIAL_BORROW_H
#define COD1_GSC_SPATIAL_BORROW_H
#include "gsc_fixture.h"
typedef struct {
 uint64_t dispatch,runtime_identity,task_serial;
 GscSpatialNativeRequest request;
} GscSpatialNativeReceipt;
/* Pure checks. Exact original VM request/current/context, synchronous lifetime.
 * Foreign current/certificate callbacks cannot issue or validate a receipt. */
int gsc_runtime_spatial_request_receipt(const GscRuntime*,const GscSpatialNativeRequest*,size_t,
 int(*)(void*),void*,GscSpatialNativeReceipt*);
int gsc_runtime_spatial_request_current(const GscRuntime*,const GscSpatialNativeReceipt*,
 const GscSpatialNativeRequest*,int(*)(void*),void*);
#endif
'''
ISSUER='''#include "gsc_spatial_borrow.h"
typedef struct GscSpatialDispatch {
 GscRuntime*r;Task*task;void*budget;const GscSpatialNativeRequest*input;
 GscSpatialNativeReceipt receipt;GscEntityExecutionCertificate actor;
 GscMapExecutionCertificate map;GscSpatialNativeHost host;int checking;
} GscSpatialDispatch;
static int spatial_dispatch_private(const GscRuntime*r,const void*p,size_t n){
 const GscSpatialDispatch*d=r?r->spatial_dispatch:NULL;
 return d&&(Cod1ModelStringOverlap(p,n,d,sizeof(*d))||
  Cod1ModelStringOverlap(p,n,d->input,sizeof(*d->input)));
}
static int spatial_dispatch_scope(const GscSpatialDispatch*d){
 GscRuntime*r=d?d->r:NULL;Task*t=d?d->task:NULL;
 return r&&t&&r->spatial_dispatch==d&&!d->checking&&!r->error[0]&&
  r->entity_method_busy&&!r->entity_field_busy&&!r->entity_prepare_busy&&
  !r->entity_certificate_busy&&!r->entity_inheritance_busy&&!r->state_arena_busy&&
  r->executing_task==t&&task_member(r,t)&&t->status!=TASK_DEAD&&
  t->serial==d->receipt.task_serial&&r->array_token==d->receipt.runtime_identity&&
  r->execution_budget==d->budget&&r->now_ms==d->receipt.request.now_ms&&
  !memcmp(&t->certificate,&d->actor,sizeof(d->actor))&&
  !memcmp(&t->map_certificate,&d->map,sizeof(d->map))&&
  !memcmp(&r->spatial_natives,&d->host,sizeof(d->host))&&
  d->input&&!memcmp(d->input,&d->receipt.request,sizeof(*d->input));
}
static int spatial_dispatch_current(void*context){
 GscSpatialDispatch*d=context;int ok;
 if(!spatial_dispatch_scope(d))return 0;
 d->checking=1;ok=player_native_current(d->r);d->checking=0;
 return ok&&spatial_dispatch_scope(d);
}
static int spatial_dispatch_input(const GscRuntime*r,const GscSpatialNativeRequest*q,
 int(*current)(void*),void*context){
 const GscSpatialDispatch*d=r?r->spatial_dispatch:NULL;
 return d&&q==d->input&&current==spatial_dispatch_current&&context==d&&spatial_dispatch_scope(d);
}
int gsc_runtime_spatial_request_receipt(const GscRuntime*r,const GscSpatialNativeRequest*q,size_t n,
 int(*current)(void*),void*context,GscSpatialNativeReceipt*out){
 if(n!=sizeof(*q)||!out||!spatial_dispatch_input(r,q,current,context)||
    !gsc_runtime_storage_separate(r,out,sizeof(*out))||
    Cod1ModelStringOverlap(q,sizeof(*q),out,sizeof(*out)))return 0;
 *out=r->spatial_dispatch->receipt;return 1;
}
int gsc_runtime_spatial_request_current(const GscRuntime*r,const GscSpatialNativeReceipt*receipt,
 const GscSpatialNativeRequest*q,int(*current)(void*),void*context){
 return receipt&&spatial_dispatch_input(r,q,current,context)&&
  !memcmp(receipt,&r->spatial_dispatch->receipt,sizeof(*receipt));
}
'''


def change(text,old,new):
    assert text.count(old)==1,old[:100]
    return text.replace(old,new)


def sources():
    base=ROOT/'src/game/cod1_gsc';out={}
    t=(base/'gsc_fixture.c').read_text(encoding='utf-8')
    t=change(t,'GscSpatialNativeHost spatial_natives;int spatial_natives_enabled,entity_coordinates_enabled;',
        'GscSpatialNativeHost spatial_natives;int spatial_natives_enabled,entity_coordinates_enabled;\n                    struct GscSpatialDispatch*spatial_dispatch;uint64_t spatial_next_dispatch;')
    t=change(t,'static GSC_STATE_INLINE int runtime_private_overlap(',
        'static int spatial_dispatch_private(const GscRuntime*,const void*,size_t);\nstatic GSC_STATE_INLINE int runtime_private_overlap(')
    t=change(t,'return prepared_entry_script_scope_private(r,p,bytes)||native_turret_storage_overlap(r,p,bytes)||',
        'return spatial_dispatch_private(r,p,bytes)||prepared_entry_script_scope_private(r,p,bytes)||native_turret_storage_overlap(r,p,bytes)||')
    out['gsc_fixture.c']=t
    t=(base/'gsc_vm_spatial_natives.inc').read_text(encoding='utf-8')
    t=ISSUER+t
    t=change(t,'GscSpatialNativeRequest request,expected;', 'GscSpatialNativeRequest request,expected;GscSpatialDispatch dispatch;')
    t=change(t,'if(r->entity_method_busy||r->entity_field_busy||r->entity_inheritance_busy||',
        'if(r->spatial_dispatch||r->entity_method_busy||r->entity_field_busy||r->entity_inheritance_busy||')
    t=change(t,'error[0]=0;ok=r->spatial_natives.invoke(r->spatial_natives.user,&request,&result,\n        error,sizeof(error),player_native_current,r);error[sizeof(error)-1]=0;',
        '''if(!r->executing_task||!r->executing_task->serial||r->spatial_next_dispatch==UINT64_MAX){
        r->entity_method_busy=0;return rfail(r,line,"spatial dispatch lacks a live task or sequence");}
    memset(&dispatch,0,sizeof(dispatch));dispatch.r=r;dispatch.task=r->executing_task;
    dispatch.budget=r->execution_budget;dispatch.input=&request;dispatch.host=r->spatial_natives;
    dispatch.actor=dispatch.task->certificate;dispatch.map=dispatch.task->map_certificate;
    dispatch.receipt.dispatch=++r->spatial_next_dispatch;
    dispatch.receipt.runtime_identity=r->array_token;dispatch.receipt.task_serial=dispatch.task->serial;
    dispatch.receipt.request=request;r->spatial_dispatch=&dispatch;
    error[0]=0;ok=r->spatial_natives.invoke(r->spatial_natives.user,&request,&result,
        error,sizeof(error),spatial_dispatch_current,&dispatch);
    r->spatial_dispatch=NULL;error[sizeof(error)-1]=0;''')
    out['gsc_vm_spatial_natives.inc']=t
    t=(base/'gsc_session.c').read_text(encoding='utf-8')
    t=change(t,'#include "gsc_session.h"','#include "gsc_session.h"\n#include "gsc_spatial_borrow.h"')
    t=change(t,'GscSession *s=user;GscSpatialNativeRequest copy,expected;GscSpatialNativeResult result;SessionPlayerLease lease;int ok;',
        'GscSession *s=user;GscSpatialNativeRequest copy,expected;GscSpatialNativeResult result;SessionPlayerLease lease;GscSpatialNativeReceipt receipt;int ok;')
    t=change(t,'return session_reject(error,cap,"spatial native outside selected session");\n lease.session=',
        'return session_reject(error,cap,"spatial native outside selected session");\n if(!gsc_runtime_spatial_request_receipt(s->runtime,request,sizeof(*request),current,context,&receipt))\n  return session_reject(error,cap,"spatial native lacks exact VM dispatch");\n lease.session=')
    t=change(t,'ok=s->spatial_natives.invoke(s->spatial_natives.user,&copy,&result,error,cap,session_player_current,&lease);\n if(ok!=1||!session_player_current(&lease))return 0;',
        'ok=s->spatial_natives.invoke(s->spatial_natives.user,&copy,&result,error,cap,session_player_current,&lease);\n if(ok!=1||!session_player_current(&lease)||\n    !gsc_runtime_spatial_request_current(s->runtime,&receipt,request,current,context))return 0;')
    out['gsc_session.c']=t;out['gsc_spatial_borrow.h']=HEADER
    return out


def write_patch(path):
    text=''
    for name,value in sources().items():
        old=ROOT/'src/game/cod1_gsc'/name
        oldtext=old.read_text(encoding='utf-8') if old.exists() else ''
        text+=''.join(difflib.unified_diff(oldtext.splitlines(True),value.splitlines(True),
            fromfile='a/src/game/cod1_gsc/'+name if old.exists() else '/dev/null',tofile='b/src/game/cod1_gsc/'+name))
    path.write_text(text,encoding='utf-8',newline='\n')


if __name__=='__main__':write_patch(Path(__file__).with_name('query_provenance.patch'))
