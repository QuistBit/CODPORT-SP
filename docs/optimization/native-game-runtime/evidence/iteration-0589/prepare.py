from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0589')
prev=w.parent/'iteration-0588'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0588/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0590' and b['source']['after']['sha256']=='91287d3966a5a430dcc66621290743d61cfdabdd9131e1459dd0f1595f853e08'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def scan(folder):
    return {p.relative_to(folder).as_posix():pin(p.read_bytes()) for p in (folder/'src').rglob('*') if p.is_file()}
def read(p):return p.read_text(encoding="utf-8-sig")
def put(p,data):
    if __name__=='verify':assert p.read_bytes()==data,p
    elif not p.exists() or p.read_bytes()!=data:p.write_bytes(data)
def sub(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)
before=scan(base)
assert aggregate(before)==b['source']['after'] and len(before)==1942
if not root.exists() and __name__!='verify':shutil.copytree(base,root)
v='src/game/cod1_gsc/'
h='src/game/gsc_host/'
def edit(name,*edits):
    t=read(base/name)
    for old,repl in edits:t=sub(t,old,repl)
    if b'\r\n' in (base/name).read_bytes():t=t.replace('\n','\r\n')
    put(root/name,t.encode())
source=Path(__file__).parent
def prior(n,f):
    p=d/f'iteration-{n:04d}'/f
    raw=p.read_bytes().replace(b'\r\n',b'\n')
    assert pin(raw)==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][f]
    return raw.decode()
def inc(name):return read(source/name).strip()+'\n'
def before_line(anchor,data):
    return anchor,data+anchor

def block(name,a,b):
    s=read(base/name);start=s.index(a)
    return s[start:s.index(b,start)]
edit('src/game/bg_cod1_script_sound.h',
 ("static Cod1SSResourceStatus Cod1SS_Fail(",
  "/* 42B630 initializes the channel to auto. 42D9EA skips empty cells.\n * Keep the original spatial channel distinct for streamed voice loops. */\nstatic int Cod1SS_LoopChannel(const char *channel) {\n if(!channel)return -1;\n if(!channel[0]||Cod1SS_Equal(channel,\"auto\"))return 0;\n return Cod1SS_Equal(channel,\"voice\")?3:-1;\n}\nstatic Cod1SSResourceStatus Cod1SS_Fail("),
 ("(!loopMode || !Cod1SS_Equal(values[CHANNEL],\"auto\"))",
  "(!loopMode || Cod1SS_LoopChannel(values[CHANNEL])<0)"))
edit('src/game/gsc_host/g_cod1_loop_sound_host.inc',
 ("/* R243 persistent loop state. This provider is deliberately NOT selected by a\n * gameplay profile until paired client transport/streaming playback exists.",
  "/* R243 persistent loop state for the paired client transport and PCM reader."),
 ("/* Fresh client admission currently implements only the original singleton\n  * streamed spatial-auto profile. Unsupported plans remain explicit HOLD. */",
  "/* The paired reader admits singleton spatial streams, with distinct\n  * channel semantics on a fresh play. Other plans remain explicit HOLD. */"),
 ("strcmp(s->plan->variants[0].channel,\"auto\")",
  "Cod1SS_LoopChannel(s->plan->variants[0].channel)<0"))
edit('src/game/gsc_host/g_cod1_loop_delivery_host.inc',
 ("committed singleton streamed-auto loop descriptors",
  "committed singleton spatial loop descriptors"),
 (" v=r->plan->variants;\n if(p->native_parameters)",
  " v=r->plan->variants;\n if(!v->channel[0]||Cod1SS_LoopChannel(v->channel)!=(int)p->sound.channel)return 0;\n if(p->native_parameters)"),
 ("v->probability>=0&&!strcmp(v->channel,\"auto\")",
  "v->probability>=0"),
 (" v=r->plan->variants;if(!v->streamed||strcmp(v->channel,\"auto\"))return 0;",
  " v=r->plan->variants;if(!v->streamed||!v->channel[0]||Cod1SS_LoopChannel(v->channel)<0)return 0;"),
 ("memset(p,0,sizeof(*p));p->live=1;p->native_parameters=1;",
  "memset(p,0,sizeof(*p));p->live=1;p->native_parameters=1;p->sound.channel=(uint32_t)Cod1SS_LoopChannel(v->channel);"))
edit('src/game/bg_cod1_loop_sound.h',
 ("#define C1L_SOUND_ARGC 23",
  "/* Canonical v3 remains byte-identical for auto and retirement.\n * Paired v4 carries one additional, explicit spatial voice channel. */\n#define C1L_SOUND_ARGC 23\n#define C1L_CHANNEL_ARGC (C1L_SOUND_ARGC+1)"),
 ("C1S_Valid(&v)&&!v.channel&&",
  "C1S_Valid(&v)&&(!v.channel||(v.channel==3&&p->native_parameters))&&"),
 ("memcpy(text,\"c1o 3 \",6);",
  "memcpy(text,p->sound.channel?\"c1o 4 \":\"c1o 3 \",6);"),
 ("CQ_WriteHex(text+at,8,p->native_parameters);at+=8;text[at]=0;",
  "CQ_WriteHex(text+at,8,p->native_parameters);at+=8;\n if(p->sound.channel){text[at++]=' ';CQ_WriteHex(text+at,8,p->sound.channel);at+=8;}\n text[at]=0;"),
 ("!out||argc!=C1L_SOUND_ARGC",
  "!out||(argc!=C1L_SOUND_ARGC&&argc!=C1L_CHANNEL_ARGC)"),
 ("if(strcmp(a[0],\"c1o\")||strcmp(a[1],\"3\"))return 0;memset(&p,0,sizeof(p));",
  "if(strcmp(a[0],\"c1o\")||strcmp(a[1],argc==C1L_CHANNEL_ARGC?\"4\":\"3\"))return 0;memset(&p,0,sizeof(p));\n if(argc==C1L_CHANNEL_ARGC){\n  if(!CQ_ParseHex(a[C1L_SOUND_ARGC],8,&v)||v!=3)return 0;\n  p.sound.channel=(uint32_t)v;\n }"))
edit('src/cgame/cg_cod1_loop_sound.inc',
 ("char copied[C1L_SOUND_ARGC][COD1_SS_PATH_BYTES+1];const char*a[C1L_SOUND_ARGC]",
  "char copied[C1L_CHANNEL_ARGC][COD1_SS_PATH_BYTES+1];const char*a[C1L_CHANNEL_ARGC]"),
 (" if(!e||trap_Argc()!=C1L_SOUND_ARGC)return;\n for(i=0;i<C1L_SOUND_ARGC;i++){",
  " int argc;\n if(!e)return;argc=trap_Argc();\n if((argc!=C1L_SOUND_ARGC&&argc!=C1L_CHANNEL_ARGC)||!CGL_Current(e,inc,rev))return;\n for(i=0;i<argc;i++){"),
 ("C1L_Decode(C1L_SOUND_ARGC,a,&p)",
  "C1L_Decode(argc,a,&p)"))
edit('src/game/bg_cod1_loop_parameters.h',
 ("Supported spatial auto-channel only.",
  "Spatial auto and voice use this same distance branch."))
edit('src/client/snd_cod1_voice.inc',
 ("int S_Cod1VoiceStream(const struct cod1VoiceRequest_s *input){",
  "static int SCL_DisplaceLoop(const cod1VoiceRequest *r);\nint S_Cod1VoiceStream(const struct cod1VoiceRequest_s *input){"),
 (" if(r.packet.sound.sequence<=scvSequence)goto done;",
  " if(r.packet.sound.sequence<=scvSequence)goto done;\n if(!SCL_DisplaceLoop(&r)||!SCV_Current(&lease))goto done;"))
edit('src/client/snd_cod1_loop_sound.inc',
 ("int S_Cod1LoopStream(const struct cod1LoopStreamRequest_s*input){",
  "/* 443440 refreshes the same loop first. On a fresh nonzero channel,\n * 442580 retires the matching entity/channel before draws and allocation.\n * The two PCM services share the sound lock, but own separate revisions.\n * A close must not accept a replacement scene or a nested stream start. */\nstatic int SCL_DisplaceFinite(const C1LPacket *p){\n int i,ok;\n if(scvBusy)return 0;\n for(i=1;i<MAX_STREAMING_SOUNDS;i++){\n  SCVLease before;\n  const SCVTrack *track=&scvTracks[i];\n  const C1NPacket *q=&track->request.packet;\n  if(!SCV_Reserved(i)||q->sound.entity!=p->sound.entity||q->sound.channel!=3)continue;\n  if(q->sound.epoch!=p->sound.epoch||q->generation!=p->generation||\n     track->request.incarnation!=scvIncarnation||scvModule!=sclServer||scvEpoch!=p->sound.epoch||\n     !track->file||streamingSounds[i].file!=track->file)return 0;\n  before=SCV_Lease();\n  if(!SCV_Current(&before))return 0;\n  scvBusy=1;\n  ok=SCV_Close(i)&&scvRevision==before.revision+1;\n  before.revision=scvRevision;\n  ok=ok&&SCV_Current(&before);\n  scvBusy=0;\n  return ok;\n }\n return 1;\n}\nstatic int SCL_DisplaceLoop(const cod1VoiceRequest *r){\n int i,ok;\n if(sclBusy)return 0;\n for(i=1;i<MAX_STREAMING_SOUNDS;i++){\n  SCLLease before;\n  const SCLTrack *track=&sclTracks[i];\n  cod1LoopStreamRequest prior;\n  if(!SCL_Reserved(i)||track->request.packet.sound.entity!=r->packet.sound.entity||\n     track->request.packet.sound.channel!=3)continue;\n  prior=track->request;\n  if(prior.packet.sound.epoch!=r->packet.sound.epoch||prior.packet.generation!=r->packet.generation||\n     prior.incarnation!=sclIncarnation||sclServer!=scvModule||sclEpoch!=prior.packet.sound.epoch||\n     !track->file||streamingSounds[i].file!=track->file)return 0;\n  before=SCL_Lease();\n  if(!SCL_Current(&before))return 0;\n  sclBusy=1;\n  ok=SCL_Close(i)&&sclRevision==before.revision+1;\n  before.revision=sclRevision;\n  ok=ok&&SCL_Current(&before);\n  /* The desired loop remains owned by CGAME. Only its exact accepted\n   * packet may try again at the next refresh without a new sequence. */\n  if(ok){\n   unsigned entity=prior.packet.sound.entity;\n   sclDeferred[entity]=prior.packet;\n   sclDeferredFrame[entity]=prior.frame;\n  }\n  sclBusy=0;\n  return ok;\n }\n return 1;\n}\nint S_Cod1LoopStream(const struct cod1LoopStreamRequest_s*input){"),
 ("if(SCL_SameOwner(&r.packet,&t->request.packet)&&!strcmp(r.packet.alias,t->request.packet.alias)",
  "if(SCL_SameOwner(&r.packet,&t->request.packet)&&r.packet.sound.channel==t->request.packet.sound.channel&&!strcmp(r.packet.alias,t->request.packet.alias)"),
 (" gain=r.packet.sound.gain;pitch=r.packet.sound.pitch;",
  " if(r.packet.sound.channel==3){\n  if(!SCL_DisplaceFinite(&r.packet)||!SCL_Current(&l))goto done;\n  if(replace&&sclTracks[replace].request.packet.sound.channel==3){\n   after=sclRevision;\n   if(!SCL_Close(replace)||sclRevision!=after+1)goto done;\n   l.revision=sclRevision;\n   if(!SCL_Current(&l))goto done;\n   replace=0;\n  }\n }\n gain=r.packet.sound.gain;pitch=r.packet.sound.pitch;"),
 ("pending.channel=CHAN_AUTO;",
  "pending.channel=r.packet.sound.channel==3?CHAN_VOICE:CHAN_AUTO;"))
revision_headers=json.loads(prior(588,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1942 and len(changes)==8,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
