from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0605')
prev=w.parent/'iteration-0604'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0604/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0606' and b['source']['after']['sha256']=='40972f945320609cf8705ba0a53fd32fbce13299ec6c9b7d2d26e1b0499a2741'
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
amb='src/client/snd_cod1_ambient.inc'
dma='src/client/snd_dma.c'
c=read(base/amb)
c=sub(c,'#include "../game/bg_cod1_ambient.h"','#include "../game/bg_cod1_ambient.h"\n#include "snd_cod1_stream_wav.h"')
c=sub(c,'    int draining;','    int draining,begun,reading;')
c=sub(c,'fileHandle_t file=track->file;int index;','fileHandle_t file=track->file;int index,begun=track->begun;')
c=sub(c,'            Sys_EndStreamedFile(file);FS_FCloseFile(file);','            if(begun)Sys_EndStreamedFile(file);\n            FS_FCloseFile(file);')
c=sub(c,'static int SCA_Prepare(',r'''/* Discover the actual PCM extent, even in a PK3. FS_Seek supports absolute
 * zero for every backing store. Pass other offsets via bounded reads only. */
typedef struct {
    const cod1AmbientSoundLease_t *lease;
    fileHandle_t file;
    uint32_t position,length;
} SCAWaveReader;
static int SCA_WaveCurrent(void *user) {
    SCAWaveReader *r=user;
    return r && r->file && SCA_Current(r->lease);
}
static int SCA_Position(SCAWaveReader *r,uint32_t at) {
    unsigned char discard[8192];uint32_t n;
    if(!SCA_WaveCurrent(r) || at>r->length)return 0;
    if(at<r->position) {
        if(FS_Seek(r->file,0,FS_SEEK_SET)!=0 || !SCA_WaveCurrent(r))return 0;
        r->position=0;
    }
    while(r->position<at) {
        n=at-r->position;
        if(n>sizeof(discard))n=sizeof(discard);
        if(FS_Read(discard,(int)n,r->file)!=(int)n || !SCA_WaveCurrent(r))return 0;
        r->position+=n;
    }
    return 1;
}
static int SCA_WaveRead(void *user,uint32_t at,void *out,size_t bytes) {
    SCAWaveReader *r=user;
    if(!out || !SCA_Position(r,at) || bytes>r->length-at ||
       FS_Read(out,(int)bytes,r->file)!=(int)bytes || !SCA_WaveCurrent(r))return 0;
    r->position+=(uint32_t)bytes;
    /* Ambient RIFFs must account for the complete file, including padding. */
    return at!=0 || (bytes>=8 && C1V_LE32((const unsigned char *)out+4)==r->length-8);
}
static int SCA_Inspect(fileHandle_t file,int length,const cod1AmbientSoundLease_t *lease,
                       wavinfo_t *info) {
    unsigned char header[44];SCAWaveReader r;C1VFile io;C1VPCM pcm;
    if(!file || length<=44 || length>COD_MP3_MAX_PCM || !SCA_Current(lease))return 0;
    r.lease=lease;r.file=file;r.position=0;r.length=(uint32_t)length;
    if(!SCA_WaveRead(&r,0,header,sizeof(header)))return 0;
    /* Preserve the original canonical layout and MP3 cache fast path. */
    if(SCA_PCM(header,length,info)) {info->dataofs=44;return 1;}
    io.user=&r;io.current=SCA_WaveCurrent;io.read_at=SCA_WaveRead;
    if(!C1V_Inspect(&io,r.length,&pcm) || !SCA_Position(&r,pcm.offset))return 0;
    memset(info,0,sizeof(*info));info->format=WAV_FORMAT_PCM;
    info->channels=(int)pcm.channels;info->width=(int)pcm.width;info->rate=(int)pcm.rate;
    info->samples=(int)pcm.frames;info->dataofs=(int)pcm.offset;
    return 1;
}
static int SCA_Prepare(''')
c=sub(c,'    unsigned char header[44];char decoded[MAX_QPATH];fileHandle_t file=0;int length,got=0;',
        '    char decoded[MAX_QPATH];fileHandle_t file=0;int length;')
c=sub(c,'''    if(file && SCA_Current(lease))got=FS_Read(header,44,file);
    if(!file || !SCA_Current(lease) || got!=44 || !SCA_PCM(header,length,&pending->info)) {''',
        '''    if(!SCA_Inspect(file,length,lease,&pending->info)) {''')
c=sub(c,'track->file=pending.file;track->plan=event.plan;', 'track->file=pending.file;track->begun=1;track->plan=event.plan;')
c=sub(c,'    if(ss->kill==1 && track->file) {','''    if(track->file && (!track->begun || track->reading || ss->samples<=0))ss->kill=1;
    if(ss->kill==1 && track->file) {''')
c=sub(c,'        Sys_EndStreamedFile(file);FS_FCloseFile(file);return 1;',
        '''        {int begun=track->begun;track->begun=track->reading=0;
         if(begun)Sys_EndStreamedFile(file);}
        FS_FCloseFile(file);return 1;''')
assert c.count('static int SCA_Rewind(')==1 and c.rstrip().endswith('ss->looped=qtrue;return 1;\n}')
c=c[:c.index('static int SCA_Rewind(')]+r'''static int SCA_Rewind(int index,const cod1AmbientSoundLease_t *lease) {
    streamingSound_t *ss=&streamingSounds[index];
    cod1AmbientSoundTrack_t *track;SCAWaveReader r;
    if(!SCA_Owns(index) || !SCA_Current(lease) || !ss->file || ss->samples)return 0;
    track=&s_cod1Ambient.track[SCA_Relative(index)];
    if(!track->begun || track->reading || ss->info.dataofs<44)return 0;
    r.file=ss->file;r.lease=lease;
    r.length=r.position=(uint32_t)ss->info.dataofs+
        (uint32_t)ss->info.samples*ss->info.width*ss->info.channels;
    /* A reset in End/Begin must see the actual platform stream state.
     * Abandoned zero-sample streams are retired by SCA_Tick before any read. */
    track->begun=0;Sys_EndStreamedFile(r.file);
    if(!SCA_Position(&r,(uint32_t)ss->info.dataofs))return 0;
    track->begun=1;Sys_BeginStreamedFile(r.file,0x10000);
    if(!SCA_Current(lease))return 0;
    ss->samples=ss->info.samples;ss->looped=qtrue;return 1;
}
'''
m=read(base/dma)
m=sub(m,'fileSamples = bufferSamples * ss->info.rate / dma.speed;', '''if(ambientOwned) {
                int64_t request=(int64_t)bufferSamples*ss->info.rate/dma.speed;
                fileSamples=request>ss->samples?ss->samples:(int)request;
            } else fileSamples = bufferSamples * ss->info.rate / dma.speed;''')
m=sub(m,'''r = Sys_StreamedRead( raw, 1, fileBytes, ss->file );
            if(ambientOwned && !SCA_Current(&ambientLease))break;''',
      '''if(ambientOwned)s_cod1Ambient.track[SCA_Relative(i)].reading=1;
            r = Sys_StreamedRead( raw, 1, fileBytes, ss->file );
            if(ambientOwned && !SCA_Current(&ambientLease))break;''')
m=sub(m,'''if(ambientOwned && !SCA_Current(&ambientLease))break;

			*rp = qtrue;''',
      '''if(ambientOwned && !SCA_Current(&ambientLease))break;
            if(ambientOwned)s_cod1Ambient.track[SCA_Relative(i)].reading=0;

			*rp = qtrue;''')
for path,data in [(amb,c),(dma,m)]:
    raw=(base/path).read_bytes()
    code=data.encode('utf-8')
    if b'\r\n' in raw:
        assert raw.count(b'\r\n')==raw.count(b'\n')
        code=code.replace(b'\n',b'\r\n')
    if raw.startswith(b'\xef\xbb\xbf'):code=b'\xef\xbb\xbf'+code
    put(root/path,code)
after=scan(root)
assert before.keys()==after.keys()
changes={k:v for k,v in sorted(after.items())if before[k]!=v}
assert set(changes)=={amb,dma}
revision_headers=b['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
