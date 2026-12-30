"""Extend E0308 as an unapplied Session -> physical GAME request bridge."""
from pathlib import Path
import importlib.util,difflib
ROOT=Path(__file__).resolve().parents[5]
spec=importlib.util.spec_from_file_location('e0308_proposal',Path(__file__).parents[1]/'iteration-0306/proposal_sources.py')
prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
change=prior.change
SESSION_HEADER='''
struct GscSession;
typedef struct {
 uint64_t session_id;GscSpatialNativeReceipt vm;int host_ms;
} GscSessionSpatialReceipt;
int gsc_session_spatial_request_receipt(const struct GscSession*,uint64_t,
 const GscSpatialNativeRequest*,int(*)(void*),void*,GscSessionSpatialReceipt*);
int gsc_session_spatial_request_current(const struct GscSession*,const GscSessionSpatialReceipt*,
 const GscSpatialNativeRequest*,int(*)(void*),void*);
'''
SESSION_ISSUER='''typedef struct SessionSpatialLease {
 SessionPlayerLease base;GscRuntime*runtime;GscSpatialNativeHost host;
 const GscSpatialNativeRequest*input,*forwarded;GscSpatialNativeRequest expected;
 GscSessionSpatialReceipt receipt;int checking;
} SessionSpatialLease;
static int session_spatial_private(const GscSession*s,const void*p,size_t n){
 const SessionSpatialLease*l=s?s->spatial_dispatch:NULL;
 return l&&(session_animation_namespace_overlap(p,n,l,sizeof(*l))||
  session_animation_namespace_overlap(p,n,l->input,sizeof(*l->input))||
  session_animation_namespace_overlap(p,n,l->forwarded,sizeof(*l->forwarded)));
}
static int session_spatial_scope(const SessionSpatialLease*l){
 const GscSession*s=l?l->base.session:NULL;int host;
 return s&&s->spatial_dispatch==l&&!l->checking&&s->busy&&!s->abort_requested&&
  s->view.state==GSC_SESSION_RUNNING&&!s->view.error[0]&&s->runtime==l->runtime&&
  s->view.session_id==l->receipt.session_id&&l->base.id==l->receipt.session_id&&
  !memcmp(&s->spatial_natives,&l->host,sizeof(l->host))&&
  r243_command_host_time((GscSession*)s,l->expected.now_ms,&host)&&host==l->receipt.host_ms&&
  !memcmp(&l->expected,&l->receipt.vm.request,sizeof(l->expected))&&
  l->forwarded&&!memcmp(l->forwarded,&l->expected,sizeof(l->expected))&&
  gsc_runtime_spatial_request_current(l->runtime,&l->receipt.vm,l->input,l->base.current,l->base.context);
}
static int session_spatial_current(void*context){
 SessionSpatialLease*l=context;int ok;if(!session_spatial_scope(l))return 0;
 l->checking=1;ok=session_player_current(&l->base);l->checking=0;
 return ok&&session_spatial_scope(l);
}
static int session_spatial_input(const GscSession*s,const GscSpatialNativeRequest*q,int(*f)(void*),void*x){
 const SessionSpatialLease*l=s?s->spatial_dispatch:NULL;
 return l&&q==l->forwarded&&f==session_spatial_current&&x==l&&session_spatial_scope(l);
}
int gsc_session_spatial_request_receipt(const GscSession*s,uint64_t id,const GscSpatialNativeRequest*q,
 int(*f)(void*),void*x,GscSessionSpatialReceipt*out){
 if(!out||!session_spatial_input(s,q,f,x)||id!=s->spatial_dispatch->receipt.session_id||
    session_animation_namespace_private(s,out,sizeof(*out))||
    !gsc_runtime_storage_separate(s->runtime,out,sizeof(*out)))return 0;
 *out=s->spatial_dispatch->receipt;return 1;
}
int gsc_session_spatial_request_current(const GscSession*s,const GscSessionSpatialReceipt*receipt,
 const GscSpatialNativeRequest*q,int(*f)(void*),void*x){
 return receipt&&session_spatial_input(s,q,f,x)&&
  !memcmp(receipt,&s->spatial_dispatch->receipt,sizeof(*receipt));
}
'''
SESSION_INVOKE='''static int session_spatial_native(void *user,const GscSpatialNativeRequest *request,
 GscSpatialNativeResult *out,char *error,size_t cap,int (*current)(void *),void *context) {
 GscSession*s=user;SessionSpatialLease lease;GscSpatialNativeRequest copy;
 GscSpatialNativeResult result;int ok;
 if(!s||!request||!out||!s->spatial_natives_enabled||!s->spatial_natives.invoke||s->spatial_dispatch)
  return session_reject(error,cap,"spatial native outside selected or fresh session");
 memset(&lease,0,sizeof(lease));lease.base.session=s;lease.base.id=s->view.session_id;
 lease.base.current=current;lease.base.context=context;lease.runtime=s->runtime;lease.host=s->spatial_natives;
 lease.input=request;lease.expected=copy=*request;lease.forwarded=&copy;
 lease.receipt.session_id=s->view.session_id;
 if(!gsc_runtime_spatial_request_receipt(s->runtime,request,sizeof(*request),current,context,&lease.receipt.vm)||
    !r243_command_host_time(s,request->now_ms,&lease.receipt.host_ms))
  return session_reject(error,cap,"spatial native lacks exact VM dispatch/time");
 s->spatial_dispatch=&lease;
 if(!session_spatial_current(&lease)){s->spatial_dispatch=NULL;return 0;}
 memset(&result,0,sizeof(result));
 ok=lease.host.invoke(lease.host.user,&copy,&result,error,cap,session_spatial_current,&lease);
 ok=ok==1&&session_spatial_current(&lease)&&!memcmp(&copy,&lease.expected,sizeof(copy));
 s->spatial_dispatch=NULL;
 if(!ok)return 0;*out=result;return 1;
}
'''
GAME_HEADER='''#ifndef G_COD1_SPATIAL_BORROW_H
#define G_COD1_SPATIAL_BORROW_H
#include "cod1_gsc/gsc_fixture.h"
/* Private synchronous provenance query. No Actor/resource/clock grant. */
int G_Cod1GscSpatialRequestCurrent(const GscSpatialNativeRequest*,int(*)(void*),void*);
#endif
'''
GAME_BRIDGE='''#include "../cod1_gsc/gsc_spatial_borrow.h"
#include "../g_cod1_spatial_borrow.h"
typedef struct {
 GscTestTurretClock clock;GscSession*session;GscSessionSpatialReceipt receipt;GscSpatialNativeHost host;
 const GscSpatialNativeRequest*physical;GscSpatialNativeRequest expected;
 int checking;
} GscTestSpatialLease;
static GscTestSpatialLease*gscTestSpatialActive;
static int GscTestSpatialScope(const GscTestSpatialLease*l){
 const GscTestTurretClock*t=l?&l->clock:NULL;
 GscSpatialNativeRequest physical;if(!l)return 0;physical=l->receipt.vm.request;physical.now_ms=l->receipt.host_ms;
 return l&&gscTestSpatialActive==l&&!l->checking&&l->session==gscTestSession&&
  t->id==gscTestId&&t->epoch==G_Cod1EntityMapEpoch()&&t->actual==level.time&&
  l->receipt.host_ms==t->actual&&l->receipt.vm.request.now_ms==t->logical&&
  t->bytes==sizeof(l->receipt.vm.request)&&t->input&&t->copy&&
  !memcmp(t->input,&l->receipt.vm.request,t->bytes)&&!memcmp(t->copy,&l->receipt.vm.request,t->bytes)&&
  !memcmp(&gscTestTurret.realSpatial,&l->host,sizeof(l->host))&&
  !memcmp(&l->expected,&physical,sizeof(physical))&&
  l->physical&&!memcmp(l->physical,&l->expected,sizeof(l->expected))&&
  l->expected.now_ms==t->actual&&
  gsc_session_spatial_request_current(l->session,&l->receipt,t->input,t->current,t->context);
}
static int GscTestSpatialCurrent(void*context){
 GscTestSpatialLease*l=context;int ok;if(!GscTestSpatialScope(l))return 0;
 l->checking=1;ok=GscTestTurretClockCurrent(&l->clock);l->checking=0;
 return ok&&GscTestSpatialScope(l);
}
int G_Cod1GscSpatialRequestCurrent(const GscSpatialNativeRequest*q,int(*f)(void*),void*x){
 GscTestSpatialLease*l=gscTestSpatialActive;
 return l&&q==l->physical&&f==GscTestSpatialCurrent&&x==l&&GscTestSpatialScope(l);
}
static int GscTestTurretSpatialInvoke(void*u,const GscSpatialNativeRequest*input,GscSpatialNativeResult*out,
 char*error,size_t cap,int(*current)(void*),void*ctx){
 GscSpatialNativeRequest q;GscTestSpatialLease lease;
 GscSpatialNativeHost host=gscTestTurret.realSpatial;int ok;(void)u;
 if(gscTestSpatialActive||!host.invoke||!GscTestTurretBuffers(input,sizeof(*input),out,sizeof(*out),error,cap))return 0;
 memset(&lease,0,sizeof(lease));lease.session=gscTestSession;lease.host=host;
 if(!gsc_session_spatial_request_receipt(gscTestSession,gscTestId,input,current,ctx,&lease.receipt))return 0;
 q=lease.receipt.vm.request;
 GscTestTurretClockSet(&lease.clock,input,&lease.receipt.vm.request,sizeof(q),q.now_ms,current,ctx);
 q.now_ms=lease.clock.actual;lease.physical=&q;lease.expected=q;
 gscTestSpatialActive=&lease;
 if(!GscTestSpatialCurrent(&lease)){gscTestSpatialActive=NULL;return 0;}
 /* The issued Session owns result staging and its final publication fence.
  * Do not add a second reply stage or duplicate the sealed logical request. */
 ok=host.invoke(host.user,&q,out,error,cap,GscTestSpatialCurrent,&lease);
 ok=ok==1&&GscTestSpatialCurrent(&lease);gscTestSpatialActive=NULL;
 return ok;
}
'''


def sources():
 out=prior.sources();out['gsc_spatial_borrow.h']=change(out['gsc_spatial_borrow.h'],'#endif',SESSION_HEADER+'#endif')
 t=out['gsc_session.c']
 t=change(t,'struct GscSession {','static int session_spatial_private(const GscSession*,const void*,size_t);\nstruct GscSession {')
 t=change(t,'GscSpatialNativeHost spatial_natives;int spatial_natives_enabled;',
   'GscSpatialNativeHost spatial_natives;int spatial_natives_enabled;struct SessionSpatialLease*spatial_dispatch;')
 start=t.index('static int session_spatial_native(');end=t.index('static int session_entity_delete(',start)
 t=t[:start]+SESSION_ISSUER+SESSION_INVOKE+t[end:];out['gsc_session.c']=t
 t=(ROOT/'src/game/cod1_gsc/gsc_session_animation_namespace.inc').read_text(encoding='utf-8')
 out['gsc_session_animation_namespace.inc']=change(t,'return s&&(r243_critical_session_private(p,n)||',
   'return s&&(session_spatial_private(s,p,n)||r243_critical_session_private(p,n)||')
 return out


def game_sources():
 path='src/game/gsc_host/g_cod1_training_turret_host.inc';t=(ROOT/path).read_text(encoding='utf-8')
 start=t.index('static int GscTestTurretSpatialInvoke(');end=t.index('static const GscSpatialNativeHost*GscTestTurretSpatialHost(',start)
 return {path:t[:start]+GAME_BRIDGE+t[end:],'src/game/g_cod1_spatial_borrow.h':GAME_HEADER}


def write_patch(path):
 allfiles={'src/game/cod1_gsc/'+k:v for k,v in sources().items()};allfiles.update(game_sources());text=''
 for name,value in allfiles.items():
  old=ROOT/name;oldtext=old.read_text(encoding='utf-8') if old.exists() else ''
  text+=''.join(difflib.unified_diff(oldtext.splitlines(True),value.splitlines(True),fromfile='a/'+name if old.exists() else '/dev/null',tofile='b/'+name))
 path.write_text(text,encoding='utf-8',newline='\n')


if __name__=='__main__':write_patch(Path(__file__).with_name('query_provenance.patch'))
