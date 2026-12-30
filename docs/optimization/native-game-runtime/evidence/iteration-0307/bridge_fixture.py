"""Compile actual clock/bridge bodies; selected-profile/range providers controlled."""
from pathlib import Path
import re,json,hashlib
from proposal_sources import ROOT,game_sources
sha=lambda b:hashlib.sha256(b).hexdigest()


def definition(text,signature):
 m=re.search(re.escape(signature)+r'[^;{]*\{',text);assert m,signature
 i=m.start();start=m.end()-1;depth=0
 for j in range(start,len(text)):
  if text[j]=='{':depth+=1
  elif text[j]=='}':
   depth-=1
   if not depth:return text[i:j+1]
 raise ValueError(signature)


def write_bridge(d):
 original=(ROOT/'src/game/gsc_host/g_cod1_training_turret_host.inc').read_text(encoding='utf-8')
 candidate=game_sources()['src/game/gsc_host/g_cod1_training_turret_host.inc'];records=[]
 def body(signature):
  b=definition(candidate,signature);records.append(dict(signature=signature,body_sha256=sha(b.encode())));return b
 # Full actual selected-profile record, runner type, and level_locals_t.
 begin=original.index('typedef struct {\n GscEntityRef owner;');end=original.index('static uint64_t gscTestTurretCertificateSerial;')
 layout=original[begin:end]
 c='''#define COD1_GSC_TEST_WIP 1
#include "../g_local.h"
#include "../g_cod1_actor.h"
#include "../g_cod1_node_host.h"
#include "../cod1_gsc/gsc_session.h"
#include "../cod1_gsc/gsc_spatial_borrow.h"
#include "../g_cod1_spatial_borrow.h"
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
level_locals_t level;
static GscSession*gscTestSession;static uint64_t gscTestId,bridgeEpoch;
static int bridgeEnabled=1,bridgeForeignCount;
static int GscTestTurretDeveloperCurrent(uint64_t);
static int GscTestCarbineCurrent(void*);
static int WeaponRegistrationPrivate(const void*,size_t);
static int GscTestTurretCurrent(void*);
uint64_t G_Cod1EntityMapEpoch(void){return bridgeEpoch;}
'''+layout+'\n'
 ammo=(ROOT/'src/game/bg_cod1_ammo_registry.h').read_text(encoding='utf-8')
 c+=definition(ammo,'static int CAR_Overlap(')+'\n'
 i=original.index('typedef struct {const void*input;const void*copy;');j=original.index('static int GscTestTurretBuffers(',i)
 c+=original[i:j]
 for sig in ['static int GscTestTurretBuffers(','static int GscTestTurretClockValid(','static int GscTestTurretClockCurrent(','static void GscTestTurretClockSet(']:c+=body(sig)+'\n'
 # Actual full bridge segment, not a surrogate transport implementation.
 a=candidate.index('#include "../cod1_gsc/gsc_spatial_borrow.h"');b=candidate.index('static const GscSpatialNativeHost*GscTestTurretSpatialHost(',a)
 c+=candidate[a:b]
 for sig in ['static int GscTestSpatialScope(','static int GscTestSpatialCurrent(','int G_Cod1GscSpatialRequestCurrent(','static int GscTestTurretSpatialInvoke(']:body(sig)
 c+=body('static int GscTestTurretCurrent(')+'\n'
 c+='''
/* No weapon registry or actor bootstrap is accepted by this component. These
 * dependencies only validate the selected diagnostic profile and its ranges. */
static int WeaponRegistrationPrivate(const void*p,size_t n){
 return CAR_Overlap(p,n,&level,sizeof(level))||CAR_Overlap(p,n,&gscTestTurret,sizeof(gscTestTurret))||
  CAR_Overlap(p,n,&gscTestSession,sizeof(gscTestSession))||CAR_Overlap(p,n,&gscTestId,sizeof(gscTestId));
}
int actor_bridge_foreign(void){
 GscTestSpatialLease*l=gscTestSpatialActive;
 if(!l)return 0;
 assert(!G_Cod1GscSpatialRequestCurrent(l->physical,GscTestSpatialCurrent,l));
 ++bridgeForeignCount;return 1;
}
static int GscTestTurretDeveloperCurrent(uint64_t id){
 if(gscTestSpatialActive&&gscTestSpatialActive->checking)actor_bridge_foreign();
 return bridgeEnabled&&id==600;
}
static int GscTestCarbineCurrent(void*u){(void)u;return bridgeEnabled&&gscTestSession&&bridgeEpoch==77;}
GscSpatialNativeHost actor_bridge_select(GscSession*s,int origin,int logical,const GscSpatialNativeHost*host){
 GscSpatialNativeHost outer={NULL,GscTestTurretSpatialInvoke};
 assert(!gscTestSpatialActive);memset(&level,0,sizeof(level));memset(&gscTestTurret,0,sizeof(gscTestTurret));
 gscTestSession=s;gscTestId=31;bridgeEpoch=77;level.time=origin+logical;bridgeEnabled=1;bridgeForeignCount=0;
 gscTestTurret.selected=1;gscTestTurret.id=31;gscTestTurret.developerReceipt=600;gscTestTurret.realSpatial=*host;
 return outer;
}
int actor_bridge_host_time(void){return level.time;}
int actor_bridge_probe(const GscSpatialNativeRequest*q,int(*f)(void*),void*x){
 GscTestSpatialLease*l=gscTestSpatialActive;GscSessionSpatialReceipt r,bad,sentinel;
 GscSpatialNativeRequest copy;uint64_t epoch;int now;
 assert(l&&G_Cod1GscSpatialRequestCurrent(q,f,x));copy=*q;
 assert(!G_Cod1GscSpatialRequestCurrent(&copy,f,x));
 assert(!G_Cod1GscSpatialRequestCurrent(q,GscTestTurretClockCurrent,&l->clock));
 assert(!G_Cod1GscSpatialRequestCurrent(q,f,NULL));
 assert(gsc_session_spatial_request_receipt(l->session,31,l->clock.input,l->clock.current,l->clock.context,&r));
 assert(r.host_ms==level.time&&r.vm.request.now_ms==1);
 assert(gsc_session_spatial_request_current(l->session,&r,l->clock.input,l->clock.current,l->clock.context));
 memset(&bad,0xa7,sizeof(bad));sentinel=bad;
 assert(!gsc_session_spatial_request_receipt(l->session,31,q,l->clock.current,l->clock.context,&bad));
 assert(!gsc_session_spatial_request_receipt(l->session,32,l->clock.input,l->clock.current,l->clock.context,&bad));
 assert(!gsc_session_spatial_request_receipt(l->session,31,l->clock.input,f,x,&bad));
 assert(!memcmp(&bad,&sentinel,sizeof(bad)));
 r.vm.dispatch++;
 assert(!gsc_session_spatial_request_current(l->session,&r,l->clock.input,l->clock.current,l->clock.context));
 now=level.time;++level.time;assert(!G_Cod1GscSpatialRequestCurrent(q,f,x));level.time=now;
 epoch=bridgeEpoch;++bridgeEpoch;assert(!G_Cod1GscSpatialRequestCurrent(q,f,x));bridgeEpoch=epoch;
 assert(G_Cod1GscSpatialRequestCurrent(q,f,x));
 assert(f(x)&&bridgeForeignCount>0&&G_Cod1GscSpatialRequestCurrent(q,f,x));
 return 1;
}
int actor_bridge_expired(void){
 assert(!gscTestSpatialActive);
 assert(!G_Cod1GscSpatialRequestCurrent(NULL,NULL,NULL));return 1;
}
'''
 path=d/'src/game/gsc_host/bridge_component.inc';path.parent.mkdir(parents=True,exist_ok=True);path.write_text(c,encoding='utf-8',newline='\n')
 (d/'tools/tests/bridge_component.c').write_text('#include "../../src/game/gsc_host/bridge_component.inc"\n',encoding='utf-8',newline='\n')
 for name,value in game_sources().items():
  f=d/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(value,encoding='utf-8',newline='\n')
 (d/'bridge-source-proof.json').write_text(json.dumps(dict(bodies=records,full_profile_layout_sha256=sha(layout.encode()),actual_level_header='src/game/g_local.h',CAR_overlap='actual bg_cod1_ammo_registry.h',boundaries=['selected Developer/Carbine current callbacks and private range provider are controlled','epoch/current GAME time/initial profile are controlled inputs','actual level_locals_t and full gscTestTurret/TrainingRunner layout compiled','no actual Actor/bootstrap/eye matrix/FrameRead or clock permission']),indent=2)+'\n',encoding='utf-8')
