"""Three private source deltas. No writes in A16 and no PCM input files."""
import hashlib,json,sys
from pathlib import Path
if not __debug__:
    raise RuntimeError('assertions required')
here=Path(__file__).resolve().parent
worker=Path('build/worker').resolve()
unit=worker/'a16/set01/units'
files={'snd_mix.c':'snd_mix','snd_cod1_loaded_loop.inc':'snd_mix',
       'snd_cod1_loaded_owner.inc':'snd_dma','snd_cod1_loop_sound.inc':'snd_dma'}

def sha(b):
    return hashlib.sha256(b).hexdigest()

def once(s,old,new):
    assert s.count(old)==1,old
    return s.replace(old,new)

def function(s,prefix):
    i=s.index(prefix)
    return s[i:s.index('\n}',i)+2]

def counted(s,integer):
    """Reuse the pinned arithmetic, advancing the normal output exactly once."""
    if integer:
        s=once(s,'static void S_PaintChannelFrom16( channel_t *ch,','static void A18_Integer(unsigned *acc, channel_t *ch,')
        s=once(s,'int data, aoff, boff;', 'unsigned nz=0; int data, aoff, boff;')
        s=once(s,'''samp[i].left += ( data * leftvol ) >> 8;
			samp[i].right += ( data * rightvol ) >> 8;''',
               '''int dl=(data*leftvol)>>8, dr=(data*rightvol)>>8;
            samp[i].left+=dl;
            samp[i].right+=dr;
            nz+=(dl|dr)!=0;''')
        return once(s,'\n\t} else {\n\t\tfleftvol', '''
        acc[0]+=(unsigned)count;
        acc[1]+=nz;
    } else {
		fleftvol''')
    s=once(s,'static void S_PaintChannelFrom16Cod1Loop(channel_t *ch,',
           'static void A18_Loop(unsigned *acc,channel_t *ch,')
    s=once(s,'double position;','unsigned nz=0; double position;')
    s=once(s,'S_PaintChannelFrom16(ch, sc,','A18_Integer(acc,ch, sc,')
    s=once(s,'''out[i].left += (value * left) >> 8;
        out[i].right += (value * right) >> 8;''',
           '''int dl=(value*left)>>8, dr=(value*right)>>8;
        out[i].left+=dl;
        out[i].right+=dr;
        nz+=(dl|dr)!=0;''')
    return s[:-1]+'''    acc[0]+=(unsigned)count;
    acc[1]+=nz;
}'''

def transform(raw):
    s={k:b.decode().replace('\r\n','\n') for k,b in raw.items()}
    mix='snd_mix.c'
    loop='snd_cod1_loop_sound.inc'
    owner='snd_cod1_loaded_owner.inc'
    integer=counted(function(s[mix],'static void S_PaintChannelFrom16('),True)
    frac=counted(function(s['snd_cod1_loaded_loop.inc'],'static void S_PaintChannelFrom16Cod1Loop('),False)
    wrapper=function(s[mix],'void S_Cod1LoadedPaint(channel_t')
    wrapper=once(wrapper,'void S_Cod1LoadedPaint(channel_t','void A18_Paint(unsigned *acc,channel_t')
    assert wrapper.count('S_PaintChannelFrom16Cod1Loop(channel,')==2
    wrapper=wrapper.replace('S_PaintChannelFrom16Cod1Loop(channel,','A18_Loop(acc,channel,')
    s[mix]+='\n'+integer+'\n'+frac+'\n'+wrapper+'\n'
    s[loop]=once(s[loop],'static A01Paint a01Last[MAX_GENTITIES];','''static A01Paint a01Last[MAX_GENTITIES];
typedef struct {
    uint64_t cookie, resource, first, seen, nz;
    int slot, handle, channel, invalid;
} A18Meter;
typedef struct {
    A18Meter meter;
    uint64_t path, alias;
    int length, rate, bound;
} A18Receipt;
static A18Meter a18Meter;
void A18_Paint(unsigned *,channel_t *,const sfx_t *,int,int);
static void A18_Bind(A18Receipt *,const A01Stop *,const C1LPacket *);''')
    s[loop]=once(s[loop],' A01Stop a01={0};',' A01Stop a01={0}; A18Receipt a18={0};')
    s[loop]=once(s[loop],'A01_Before(&a01,&r.packet);','''A01_Before(&a01,&r.packet);
   if(r.packet.sound.entity==178)A18_Bind(&a18,&a01,&r.packet);''')
    k='    t->completed,t->prestart,t->revisit,t->eligible,t->last_end);'
    s[loop]=once(s[loop],k,k+r'''
  if(r.packet.sound.entity==178)
   Com_Printf("[A18 ADD] owner=%u gen=%u seq=%llu first=%llu cookie=%llu res=%llu slot=%d handle=%d chan=%d rate=%d length=%d path=%016llx alias=%016llx bound=%d seen=%llu nz=%llu\n",
    r.packet.sound.entity,r.packet.generation,r.packet.sound.sequence,a18.meter.first,
    a18.meter.cookie,a18.meter.resource,a18.meter.slot,a18.meter.handle,a18.meter.channel,
    a18.rate,a18.length,a18.path,a18.alias,a18.bound,a18.meter.seen,a18.meter.nz);''')
    k='static int A01_Lanes(unsigned owner) {'
    s[owner]=once(s[owner],k,'''static uint64_t A18_Tag(const char *text, size_t limit){
    uint64_t h=UINT64_C(14695981039346656037);size_t i;
    for(i=0;i<limit;++i){
        unsigned char c=(unsigned char)text[i];
        if(!c)return i?h:0;
        h=(h^c)*UINT64_C(1099511628211);
    }
    return 0;
}
static void A18_Bind(A18Receipt *out,const A01Stop *o,const C1LPacket *p){
    const A18Meter *m=&a18Meter;
    const SCLSample *b=sclSamples+178;
    const SLDLane *lane;
    if(!o->matched||o->before!=1||m->invalid||!m->cookie||m->cookie!=o->paint.cookie||
       m->slot<0||m->slot>=MAX_CHANNELS)return;
    lane=sldLanes+m->slot;
    if(!lane->active||lane->finite||lane->playback!=m->cookie||
       lane->request.sequence!=p->sound.sequence||!SLD_ResourceCurrent(lane)||
       !SLD_KeyEqual(&b->key,&lane->request.key)||m->handle!=b->key.handle||
       m->resource!=b->key.resource||m->channel!=b->key.channel)return;
    out->meter=*m;out->length=lane->length;out->rate=lane->rate;
    out->path=A18_Tag(p->sound.path,sizeof(p->sound.path));
    out->alias=A18_Tag(p->alias,sizeof(p->alias));
    out->bound=out->path!=0&&out->alias!=0;
}
'''+k)
    k='            S_Cod1LoadedPaint(ch,lane->sfx,count,clock-lane->start);'
    s[owner]=once(s[owner],k,'''            if(lane->request.key.entity==178){
                A18Meter *m=&a18Meter;
                const SLDKey *key=&lane->request.key;
                unsigned acc[2]={0,0};
                if(m->cookie!=lane->playback){
                    memset(m,0,sizeof(*m));m->cookie=lane->playback;
                    m->first=lane->request.sequence;m->slot=i;
                    m->resource=key->resource;m->handle=key->handle;m->channel=key->channel;
                }
                if(m->slot!=i||m->handle!=key->handle||m->resource!=key->resource||
                   m->channel!=key->channel||ch->doppler)m->invalid=1;
                A18_Paint(acc,ch,lane->sfx,count,clock-lane->start);
                if(UINT64_MAX-m->seen<acc[0]||UINT64_MAX-m->nz<acc[1])m->invalid=1;
                else {m->seen+=acc[0];m->nz+=acc[1];}
            }else S_Cod1LoadedPaint(ch,lane->sfx,count,clock-lane->start);''')
    return {k:(s[k].replace('\n','\r\n') if b'\r\n' in raw[k] else s[k]).encode()
            for k in (mix,owner,loop)}

def prepare(dest):
    assert dest.is_relative_to(worker/'a18')
    pins=json.loads((here.parent/'audio-a16/RESULT.json').read_bytes())['closure']['changes']
    raw={}
    for k,target in files.items():
        raw[k]=(unit/target/'src/client'/k).read_bytes()
        expected='1074ceabc3b2dd437b7ad6da5418a003137a6647b24aee8b33766681ce06997b' if k=='snd_cod1_loaded_loop.inc' else pins['src/client/'+k]['candidate']['sha256']
        assert sha(raw[k])==expected
    delta=transform(raw)
    dest.mkdir(exist_ok=False)
    for k,b in delta.items():
        (dest/k).write_bytes(b)
    result={k:dict(before=sha(b),after=sha(delta.get(k,b))) for k,b in raw.items()}
    (dest/'changes.json').write_text(json.dumps(result,sort_keys=True,indent=2))
    print('verified',len(raw),'changed',len(delta))

if __name__=='__main__':
    prepare(Path(sys.argv[1]).resolve())
