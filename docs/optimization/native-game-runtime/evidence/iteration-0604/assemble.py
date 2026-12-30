"""Reproduce the reviewed PCM service and the narrow loaded-loop bridge.
Only frozen project blobs are read. Never edit a checkout or another proposal."""
from pathlib import Path
import json,sys,hashlib,subprocess,shutil
w=Path('build/native-game-runtime/iteration-0602/owner-study/integration/sample-loop')
base=w.parent.parent/'readers-src'
source=Path(__file__).parent
root=w/'candidate-src'
priorService='f20622696db7cc08f88f38feba5a05e4c976e4b2'
acceptedService='5b287dc9d35a86315ad576b17bc0d923c7acabb8'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def scan(d):return {p.relative_to(d).as_posix():pin(p.read_bytes()) for p in (d/'src').rglob('*') if p.is_file()}
def aggregate(a):return pin(json.dumps(a,sort_keys=True,separators=(',',':')).encode())
def write(p,b):
    if __name__!='verify' and not p.exists():
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(b)
    assert p.read_bytes()==b,p
def save(p,x):write(p,(json.dumps(x,indent=2,sort_keys=True)+'\n').encode())
def lf(b):return b.replace(b'\r\n',b'\n')
def raw(k):return (base/k).read_bytes()
def term(k):return b'\r\n' if b'\r\n' in raw(k) else b'\n'
def blob(rev,k):return subprocess.check_output(['git','show',rev+':'+k])
def inc(k):return (source/k).read_text('utf-8-sig').strip('\n')
def sub(t,a,b):
    assert t.count(a)==1,(a,t.count(a))
    return t.replace(a,b)
before=scan(base)
assert len(before)==1942 and aggregate(before)['sha256']=='8d6a3519eddb20f65896597930ec7655765eb975a600c486ac7b6fe1f616dd6b'
edits={}
pinned={}
def reviewed(k,exists=True):
    # The entire preimage of each modified file must equal the archived one.
    if exists:assert lf(raw(k))==blob(priorService,k),k
    else:assert k not in before,k
    b=blob(acceptedService,k)
    pinned[k]=pin(b)
    edits[k]=b.replace(b'\n',term(k) if exists else b'\n')
def edit(k,*pairs):
    orig=edits[k] if k in edits else raw(k)
    t=lf(orig).decode('utf-8')
    for a,b in pairs:t=sub(t,a,b)
    edits[k]=t.encode().replace(b'\n',b'\r\n' if b'\r\n' in orig else b'\n')
c='src/client/'
g='src/game/'
h=g+'gsc_host/'
# Earlier E0128..E0134 compatibility work, same mixer, cache and AL base.
for k in ('snd_dma.c','snd_mix.c','snd_al_lab.cpp','snd_al_lab.h','snd_al_lab.inc'):
    reviewed(c+k)
for k in ('snd_cod1_loaded_al.inc','snd_cod1_loaded_loop.inc','snd_cod1_loaded_owner.h','snd_cod1_loaded_owner.inc','snd_al_loaded.inc'):
    reviewed(c+k,False)
reviewed(g+'bg_cod1_sound_channel.h',False)
# The later E0591 voice/loop files have two additional dispatch paths.
# Preserve them. Only master visibility and loaded cleanup are adopted.
edit(c+'snd_cod1_voice.inc',('t->request.mix_mode==2&&SCV_MasterActive()', 't->request.mix_mode==2&&S_Cod1AliasMasterActive()'))
# Distinguish resident auto loops from v3/v4 streams. Same structure sizes,
# strict version/mode pairing, unchanged tombstones and receipts.
edit(g+'bg_cod1_loop_sound.h',
 ('#define C1L_SOUND_ARGC 23', '''/* v5 carries one loaded spatial auto sample with native ranges.
 * It cannot be decoded as either a stream or a retirement. */
#define C1L_SAMPLE 2u
#define C1L_SOUND_ARGC 23'''),
 ('if(p->native_parameters>1)return 0;', '''if(p->native_parameters>C1L_SAMPLE)return 0;
 if(p->native_parameters==C1L_SAMPLE && (!p->live||p->sound.channel||
    !memchr(p->sound.path,0,64)))return 0;'''),
 ('memcpy(text,p->sound.channel?"c1o 4 ":"c1o 3 ",6);',
  'memcpy(text,p->native_parameters==C1L_SAMPLE?"c1o 5 ":p->sound.channel?"c1o 4 ":"c1o 3 ",6);'),
 ('strcmp(a[1],argc==C1L_CHANNEL_ARGC?"4":"3")','(argc==C1L_CHANNEL_ARGC?strcmp(a[1],"4"):(strcmp(a[1],"3")&&strcmp(a[1],"5")))'),
 ('p.native_parameters=(unsigned)v;if(!C1L_Valid(&p))', 'p.native_parameters=(unsigned)v;if((p.native_parameters==C1L_SAMPLE)!=(!strcmp(a[1],"5"))||!C1L_Valid(&p))'))
edit(h+'g_cod1_loop_sound_host.inc',
 ('#include "../g_cod1_loop_sound_core.h"','#include "../g_cod1_loop_sound_core.h"\n#include "../bg_cod1_loop_sound.h"'),
 ('static int GscLoopSoundResolve(','''/* A native single sample has its own decoder and owner. No implicit
 * stream conversion. The sample service admits only spatial auto. */
static int GscLoopSoundProfile(const Cod1SSVariant *v){
 int channel=Cod1SS_LoopChannel(v->channel);
 if(v->streamed==1)return channel>=0?1:0;
 if(v->streamed || channel!=0 || !v->channel[0] || v->mix_mode ||
    v->subtitle[0] || !memchr(v->path,0,64))return 0;
 return C1L_SAMPLE;
}
static int GscLoopSoundResolve('''),
 ('/* The paired reader admits singleton spatial streams, with distinct\n  * channel semantics on a fresh play. Other plans remain explicit HOLD. */',
  '/* Commit exactly one descriptor. The client must confirm actual output. */'),
 ('!s->plan->variants[0].streamed||Cod1SS_LoopChannel(s->plan->variants[0].channel)<0','!GscLoopSoundProfile(s->plan->variants)'))
edit(h+'g_cod1_loop_delivery_host.inc',
 ('return v->streamed&&v->probability>=0', 'return (unsigned)GscLoopSoundProfile(v)==p->native_parameters&&v->probability>=0'),
 ('v=r->plan->variants;if(!v->streamed||!v->channel[0]||Cod1SS_LoopChannel(v->channel)<0)return 0;',
  'v=r->plan->variants;if(!v->channel[0]||!GscLoopSoundProfile(v))return 0;'),
 ('p->live=1;p->native_parameters=1;', 'p->live=1;p->native_parameters=(unsigned)GscLoopSoundProfile(v);'))
sample=c+'snd_cod1_loop_sample.inc'
assert sample not in before
edits[sample]=(inc('sample.inc')+'\n').encode()
edit(c+'snd_cod1_loop_sound.inc',
 ('#include "snd_cod1_stream_wav.h"', '#include "snd_cod1_stream_wav.h"\n#include "snd_cod1_loaded_owner.h"'),
 ('static int SCL_Clear(void){int i,ok=1;SCL_Advance();',
  'static void SCL_SampleClear(void);\nstatic int SCL_Clear(void){int i,ok=1;uint64_t op;SCL_Advance();op=sclRevision;SCL_SampleClear();if(op!=sclRevision)return 0;'),
 ('int S_Cod1LoopStream(const struct cod1LoopStreamRequest_s*input){', '#include "snd_cod1_loop_sample.inc"\nint S_Cod1LoopStream(const struct cod1LoopStreamRequest_s*input){'),
 ('if(SCL_Current(&l)){for(i=0;i<1024;i++)if(sclDeferredFrame[i]!=r.frame)',
  'if(SCL_Current(&l)&&SCL_SampleEnd(&l,r.frame)){for(i=0;i<1024;i++)if(sclDeferredFrame[i]!=r.frame)'),
 (' if(r.operation==C1L_STOP){if(!replace)',
  ''' if(r.packet.sound.sequence<sclLastSequence[r.packet.sound.entity])goto done;
 if(r.packet.native_parameters==C1L_SAMPLE){
  if(r.operation==C1L_STOP)ok=SCL_SampleStop(&l,&r.packet);
  else if(!snd.s_soundMute&&dma.speed>0&&r.frame>sclEndedFrame)ok=SCL_SampleUpdate(&l,&r);
  goto done;
 }
 if(r.operation==C1L_STOP){if(!replace)'''))
assert aggregate(pinned)['sha256']=='24822275daf1f59ff320829d3ad74b7fda6a794e0a3b6b52f3ff9610bfa53dd8'
save(w/'service.json',pinned)
assert len(edits)==17,len(edits)
for k,b in edits.items():write(root/k,b)
after=scan(root)
assert len(after)==1949
assert {k for k in after if after[k]!=before.get(k)}==set(edits)
print('service',aggregate(pinned),'candidate',aggregate(after))
save(w/'sources.json',dict(before=aggregate(before),after=aggregate(after),changes={k:after[k]for k in sorted(edits)}))
