from pathlib import Path
w=Path('build/native-game-runtime/iteration-0425')
base=w.parent/'iteration-0424'
h=w/'candidate-src/src/game/gsc_host'
here=Path(__file__).resolve().parent
def read(p):return p.read_text(encoding="utf-8-sig")
def emit(name,data):
    if isinstance(data,str):data=(data.rstrip()+'\n').encode()
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
def span(s,a,b=''):
    p=s.index(a)
    return s[p:s.index(b,p) if b else s.index('\n}',p)+2]
gen=Path('docs/optimization/native-game-runtime/evidence/iteration-0424/generate.py')
exec(read(gen),{'__file__':str(gen.resolve()),'__name__':'verify'})
for name in ['types','common','ops','sparse','accept','loco','mutate','frame','placed','record','clock-source','decode','role','advance','runner']:
    emit('e0426-'+name+'.inc',(base/(name+'.inc')).read_bytes())
nf=read(h/'g_cod1_native_thread_frame.inc')
play=read(h/'g_cod1_entity_playback.inc')
emit('vehicle-head.inc','\n'.join([
 span(nf,'static int GscTestNativeFrameError('),
 span(nf,'typedef struct {GscSession*session;uint64_t id,epoch,generation;int now;} GscVehicleSessionFrame;','static int GscVehicleSessionAdvance('),
 span(play,'typedef struct {\n    uint64_t id,generation,epoch;','static int GscPlaybackAdvance('),
 span(play,'static int GscPlaybackPass(','static int GscPlaybackFrame('),
 span(play,'static int GscPlaybackFrame(')]))
emit('vehicle-tail.inc',span(nf,'static int GscVehicleSessionAdvance('))
p=read(base/'physical.c')
for f in w.glob('e0426-*.inc'):
    p=p.replace('#include "'+f.name[6:]+'"','#include "'+f.name+'"')
emit('frame.c',p+'\n'+read(here/'vehicle.inc'))
s=read(base/'integrate.c')
s=s.replace(span(s,' for(when=17050',' CHECK(assoc==1'),''' extern void vehicle(void*,uint64_t);
 vehicle(s,id);CHECK(s->view.state==GSC_SESSION_RUNNING);cleanup();
 printf("vm=%d waiting=1 roles=%d\\n",backend,observations);
''')
s=s.replace(span(s,' for(backend=0;',' printf("checked_in_callback='),' for(backend=0;backend<2;backend++){scenario=66;run();}\n')
s=s.replace('if(scenario>=20)setup(scenario,gsc_runtime_instance_identity(s->runtime),catalogId(s->runtime));','')
emit('vm.c',s+'\nvoid clockstamp(int t){when=t;}\nuint64_t runtimeStamp(void*p){return gsc_runtime_instance_identity(((GscSession*)p)->runtime);}\nuint64_t graphStamp(void*p){return catalogId(((GscSession*)p)->runtime);}')
emit('inspectB.c',(base/'inspectB.c').read_bytes())
cmd=read(base/'join.cmd').replace('0424','0425').replace(r'..\iteration-0423\candidate-src','candidate-src').replace('integrate.c physical.c','vm.c frame.c').replace('joined-','frame-')
emit('frame.cmd',cmd)
