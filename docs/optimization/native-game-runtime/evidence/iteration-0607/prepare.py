from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0607')
prev=w.parent/'iteration-0605'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0605/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0607' and b['source']['after']['sha256']=='92f2cb52dd3d02bb2e7b5f108cf990b857d916ed051d4e9e903049ba43120a8c'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def scan(folder):
    return {p.relative_to(folder).as_posix():pin(p.read_bytes()) for p in (folder/'src').rglob('*') if p.is_file()}
def read(p):return p.read_text(encoding="utf-8-sig")
def put(p,data):
    if __name__=='verify':assert p.read_bytes()==data,p
    else:p.write_bytes(data)
def sub(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)
before=scan(base)
assert aggregate(before)==b['source']['after'] and len(before)==1949
if not root.exists() and __name__!='verify':shutil.copytree(base,root)

host='src/game/gsc_host/'
edits={
 "g_cod1_actor_face_frame.inc": [
  [
   "static int ActorFaceFramePrivate(const void *p,size_t n){",
   "static int ActorMapClockPrivate(const void*,size_t);\nstatic int ActorMapClockCallBound(const C1FaceFrameCall*);\nstatic int ActorMapClockFrame(const C1FaceFrameCall*);\nstatic int ActorMapClockRead(const C1FaceFrameCall*,const C1GARecord*);\nstatic int ActorMapClockChanges(const C1FaceFrameCall*,const c1XAnimTxn_t*);\nstatic int ActorFaceFramePrivate(const void *p,size_t n){\n if(ActorMapClockPrivate(p,n))return 1;"
  ],
  [
   "(c->epoch!=cod1GenericEpoch && !ActorControllerMapFrame(c))",
   "(c->epoch!=cod1GenericEpoch && !ActorControllerMapFrame(c) && !ActorMapClockFrame(c))"
  ],
  [
   "r->revision==UINT64_MAX||!ActorFaceFrameClosure(r))goto refused;",
   "r->revision==UINT64_MAX||(ActorMapClockCallBound(c)?\n       !ActorMapClockRead(c,r):!ActorFaceFrameClosure(r)))goto refused;"
  ],
  [
   " if(!ActorFaceFrameReadCurrent(c)||!ActorFaceFrameClosure(c->tree))return 0;\n ActorFaceFramePublish(c,next);\n if(ActorControllerMapFrame(c))",
   " int map;\n if(!ActorFaceFrameReadCurrent(c))return 0;\n map=ActorMapClockFrame(c);\n if(!map&&!ActorFaceFrameClosure(c->tree))return 0;\n ActorFaceFramePublish(c,next);\n if(map||ActorControllerMapFrame(c))"
  ],
  [
   " C1ActorXAnim *owner=ActorXAnimAcquire(call->tree);",
   " C1ActorXAnim *owner=ActorMapClockFrame(call)?\n     cod1ActorXAnim+call->lease.actorIndex:ActorXAnimAcquire(call->tree);"
  ],
  [
   " unsigned i;int previous;\n if(!ActorFaceFrameReadCurrent(c) || tx->failed || tx->revision!=tx->tree->revision)return 0;",
   " unsigned i;int previous,map;\n if(!ActorFaceFrameReadCurrent(c) || tx->failed || tx->revision!=tx->tree->revision)return 0;\n map=ActorMapClockFrame(c);\n if(map&&!ActorMapClockChanges(c,tx))return 0;"
  ],
  [
   " if(!ActorFaceFrameClosureNative(r,tx) || !C1XAnimApply(tx)){",
   " if((!map&&!ActorFaceFrameClosureNative(r,tx)) || !C1XAnimApply(tx)){"
  ],
  [
   " ActorFaceFramePublish(c,next);\n ActorXAnimAcceptMetadata(r,c->saved.revision);",
   " ActorFaceFramePublish(c,next);\n if(map){\n  cod1MapTrees.projection[c->lease.actorIndex].record=r->revision;\n  cod1MapTrees.projection[c->lease.actorIndex].tree=tx->tree->revision;\n }else ActorXAnimAcceptMetadata(r,c->saved.revision);"
  ],
  [
   " if(cod1NativeAnimEnabled)ok=ActorXAnimRunFrame(c,&next,dt,0);",
   " if(ActorMapClockCallBound(c)&&!ActorFaceFrameReadCurrent(c))goto done;\n if(cod1NativeAnimEnabled||ActorMapClockFrame(c))ok=ActorXAnimRunFrame(c,&next,dt,0);"
  ],
  [
   " if(cod1NativeAnimEnabled){\n  ok=ActorXAnimRunFrame(c,&next,dt,1);",
   " if(cod1NativeAnimEnabled||ActorMapClockFrame(c)){\n  ok=ActorXAnimRunFrame(c,&next,dt,1);"
  ]
 ],
 "g_cod1_entity_host.c": [
  [
   "#include \"g_cod1_actor_placed_init.inc\"",
   "#include \"g_cod1_actor_placed_init.inc\"\n#include \"g_cod1_actor_map_clock.inc\""
  ]
 ],
 "g_cod1_gsc_test.c": [
  [
   "enum { GSC_FRAME_BEGIN, GSC_FRAME_NATIVE, GSC_FRAME_POST, GSC_FRAME_ACTORS };",
   "#include \"g_cod1_map_clock.h\"\nstatic C1MCBinding gscMapClockBinding;\nenum { GSC_FRAME_BEGIN, GSC_FRAME_NATIVE, GSC_FRAME_POST, GSC_FRAME_ACTORS };"
  ],
  [
   "    uint64_t generation,sessionId;\n} gscFrameCursor;",
   "    uint64_t generation,sessionId;\n    C1MCCursor mapClock;\n} gscFrameCursor;"
  ],
  [
   "    GscMapPoseReset();GscMapLengthReset();",
   "    memset(&gscMapClockBinding,0,sizeof(gscMapClockBinding));\n    GscMapPoseReset();GscMapLengthReset();"
  ],
  [
   " return s==gscTestSession&&b.id==gscTestId&&!gscTestStopRequested&&\n  gscTestEarlyProgram.consumed==prepared&&G_Cod1ActorPlacedMapDataCurrent(&b,view.declared);",
   " if(s!=gscTestSession||b.id!=gscTestId||gscTestStopRequested||\n    gscTestEarlyProgram.consumed!=prepared||!G_Cod1ActorPlacedMapDataCurrent(&b,view.declared))return 0;\n if(prepared){\n  C1MCBinding binding={0};\n  binding.resources=G_Cod1ActorMapClockResources();\n  if(!binding.resources.bankGeneration)return 0;\n  binding.bank=b;binding.key.runtime=view.instance;binding.key.program=view.program;\n  binding.key.catalog=view.space;binding.key.definition=view.definition;\n  binding.key.index=1;binding.key.nodes=view.nodes;\n  gscMapClockBinding=binding;\n }\n return 1;"
  ],
  [
   "    if(gscFrameCursor.generation){",
   "    if(gscFrameCursor.mapClock.q.stage){\n        const C1MCRequest*q=&gscFrameCursor.mapClock.q;\n        return !GscTestFrameSelectionRetired()&&GscMapClockCurrent(q)&&\n               gsc_session_resume_game_frame(gscTestSession,gscTestId,now,q->generation,1)&&GscMapClockCurrent(q);\n    }\n    if(gscFrameCursor.generation){"
  ]
 ],
 "g_cod1_native_thread_frame.inc": [
  [
   "static int GscVehicleSessionAdvance(int now,int*advanced,char*error,size_t cap){GscSessionSnapshot s;GscR237FrameView view;GscVehicleSessionFrame c;GscPlaybackCursor playback={0};int decision;\n if(!gsc_session_r237_frame_buckets_selected(gscTestSession)||!gscVehicleBankEpoch||gscVehicleBankEpoch!=G_Cod1EntityMapEpoch()||\n  !gsc_session_snapshot(gscTestSession,&s)||s.session_id!=gscTestId||s.busy||s.error[0]||s.origin_host_ms<0||\n  !gsc_session_r237_frame_view(gscTestSession,gscTestId,&view))return GscTestNativeFrameError(error,cap,\"vehicle Session frame identity unavailable\");\n decision=C1NativeThreadFrameDecision(s.origin_host_ms,s.last_host_ms,s.logical_ms,view.host_now_ms,view.frame_open,now);\n if(decision==C1_NATIVE_FRAME_REFUSE)return GscTestNativeFrameError(error,cap,\"vehicle physical/logical frame clocks differ\");\n if(decision==C1_NATIVE_FRAME_SAME){*advanced=0;return 1;}\n memset(&c,0,sizeof(c));c.session=gscTestSession;c.id=gscTestId;c.epoch=gscVehicleBankEpoch;c.now=now;\n if(!gsc_session_r237_frame_begin(c.session,c.id,now,&c.generation,error,cap)||!GscVehicleSessionCurrent(&c)||!GscVehicleFrames(now,GscVehicleSessionCurrent,&c,GscVehicleSessionNote,&c)||!GscTurretFactoryFrames(now,GscVehicleSessionCurrent,&c))return GscTestNativeFrameError(error,cap,\"vehicle firstthink/frame/world boundary refused\");\n return GscProfilePhase53(c.session,c.id,c.generation,0,NULL,error,cap,GSC53_CURRENT)&&\n  GscPlaybackFrame(&playback,c.generation,NULL,error,cap)==1&&\n  GscProfilePhase53(c.session,c.id,c.generation,1,NULL,error,cap,GSC53_EXCLUSIVE);\n}",
   "#include \"g_cod1_map_clock_driver.inc\"\nstatic int GscVehicleSessionAdvance(int now,int*advanced,int (*expired)(void),char*error,size_t cap){\n GscSessionSnapshot s;GscR237FrameView view;GscVehicleSessionFrame c;GscPlaybackCursor playback={0};\n int decision,result;\n if(!gsc_session_r237_frame_buckets_selected(gscTestSession)||!gscVehicleBankEpoch||gscVehicleBankEpoch!=G_Cod1EntityMapEpoch()||\n  !gsc_session_snapshot(gscTestSession,&s)||s.session_id!=gscTestId||s.busy||s.error[0]||s.origin_host_ms<0||\n  !gsc_session_r237_frame_view(gscTestSession,gscTestId,&view))return GscTestNativeFrameError(error,cap,\"vehicle Session frame identity unavailable\");\n memset(&c,0,sizeof(c));c.session=gscTestSession;c.id=gscTestId;c.epoch=gscVehicleBankEpoch;c.now=now;\n if(gscFrameCursor.mapClock.q.stage){\n  c.generation=gscFrameCursor.mapClock.q.generation;\n  if(!GscVehicleSessionCurrent(&c))return GscTestNativeFrameError(error,cap,\"map actor frame retired\");\n }else{\n  decision=C1NativeThreadFrameDecision(s.origin_host_ms,s.last_host_ms,s.logical_ms,view.host_now_ms,view.frame_open,now);\n  if(decision==C1_NATIVE_FRAME_REFUSE)return GscTestNativeFrameError(error,cap,\"vehicle physical/logical frame clocks differ\");\n  if(decision==C1_NATIVE_FRAME_SAME){*advanced=0;return 1;}\n  if(!gsc_session_r237_frame_begin(c.session,c.id,now,&c.generation,error,cap)||!GscVehicleSessionCurrent(&c)||\n     !GscVehicleFrames(now,GscVehicleSessionCurrent,&c,GscVehicleSessionNote,&c)||\n     !GscTurretFactoryFrames(now,GscVehicleSessionCurrent,&c))return GscTestNativeFrameError(error,cap,\"vehicle firstthink/frame/world boundary refused\");\n }\n result=GscMapClockAdvance(&c,expired,error,cap);\n if(!result)return GscTestNativeFrameError(error,cap,\"map actor clock refused\");\n if(result==2)return 2;\n if(result==C1MC_COMPLETE)\n  return GscProfilePhase53(c.session,c.id,c.generation,1,NULL,error,cap,GSC53_EXCLUSIVE);\n return GscProfilePhase53(c.session,c.id,c.generation,0,NULL,error,cap,GSC53_CURRENT)&&\n  GscPlaybackFrame(&playback,c.generation,NULL,error,cap)==1&&\n  GscProfilePhase53(c.session,c.id,c.generation,1,NULL,error,cap,GSC53_EXCLUSIVE);\n}"
  ],
  [
   "if(gscVehicleFramesSelected)return GscVehicleSessionAdvance(now,advanced,error,cap);",
   "if(gscVehicleFramesSelected)return GscVehicleSessionAdvance(now,advanced,expired,error,cap);"
  ]
 ],
 "g_cod1_actor_locomotion_resources.inc": [
  [
   "static int ActorXAnimFrameAdvance(const C1GARecord*r,C1FaceFrame*f,float dt,c1XAnimTxn_t *tx){\n c1agc14Step_t *step=malloc(sizeof(*step));int ok;\n if(!step)return 0;\n#if defined(_WIN32) && defined(_MSC_VER) && defined(_M_IX86)\n C1PhaseProfile46 t=ActorPhaseProfileStart46(&r->lease.entity,level.time);\n#endif\n ok=C1XAnimStep(tx,cod1LocoResources.metadata,cod1LocoResources.frequency,dt,1,1,step);\n#if defined(_WIN32) && defined(_MSC_VER) && defined(_M_IX86)\n ActorPhaseProfileEnd46(C1AP46_CLOCK_KERNEL,t,ok);\n#endif\n if(ok)ok=ActorLocomotionDecodeFrame(r,f,step);\n free(step);return ok;",
   "static int ActorXAnimFrameAdvance(const C1GARecord*r,C1FaceFrame*f,float dt,c1XAnimTxn_t *tx){\n c1agc14Step_t *step=malloc(sizeof(*step));int ok;\n if(!step)return 0;\n#if defined(_WIN32) && defined(_MSC_VER) && defined(_M_IX86)\n C1FaceFrameCall*call=cod1FaceFrameOperation;\n int map=ActorMapClockCallBound(call);\n C1PhaseProfile46 t=ActorPhaseProfileStart46(&r->lease.entity,level.time);\n /* Profiling may query a cvar before the first sample in a frame. */\n if(map&&(!ActorFaceFrameReadCurrent(call)||!ActorMapClockRead(call,r))){free(step);return 0;}\n#endif\n ok=C1XAnimStep(tx,cod1LocoResources.metadata,cod1LocoResources.frequency,dt,1,1,step);\n#if defined(_WIN32) && defined(_MSC_VER) && defined(_M_IX86)\n ActorPhaseProfileEnd46(C1AP46_CLOCK_KERNEL,t,ok);\n if(ok&&map&&t.start&&!ActorFaceFrameReadCurrent(call))ok=0;\n#endif\n if(ok)ok=ActorLocomotionDecodeFrame(r,f,step);\n free(step);return ok;"
  ]
 ]
}
new=["g_cod1_map_clock.h","g_cod1_actor_map_clock.inc","g_cod1_map_clock_driver.inc"]
for filename in new:
    path=host+filename
    assert path not in before
    put(root/path,(read(Path(__file__).parent/filename).rstrip()+'\n').encode())
for filename,patch in edits.items():
    path=host+filename;data=read(base/path)
    for first,last in patch:data=sub(data,first,last)
    raw=(base/path).read_bytes()
    code=data.encode('utf-8')
    if b'\r\n' in raw:
        assert raw.count(b'\r\n')==raw.count(b'\n')
        code=code.replace(b'\n',b'\r\n')
    if raw.startswith(b'\xef\xbb\xbf'):code=b'\xef\xbb\xbf'+code
    put(root/path,code)
after=scan(root)
changes={k:v for k,v in sorted(after.items())if before.get(k)!=v}
assert set(changes)=={host+f for f in list(edits)+new} and set(before)<=set(after)
revision_headers=b['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
