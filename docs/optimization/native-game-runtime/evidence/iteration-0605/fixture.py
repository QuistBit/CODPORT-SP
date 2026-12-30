"""Local read-only mounted tables, original WAV media and code fragments."""
from pathlib import Path
import zipfile,hashlib,sys,json,struct,csv
w=Path('build/native-game-runtime/iteration-0605')
verify=__name__=='verify'
private=w/'files'
if not verify:private.mkdir(exist_ok=True)
def digest(raw):return hashlib.sha256(raw).hexdigest()
def save(p,raw):
    if not verify and not p.exists():
        with p.open('xb') as f:f.write(raw)
    assert p.read_bytes()==raw,p
def local(name):return private/Path(name).name
if verify:
    tables={'soundaliases/'+p.name:p.read_bytes() for p in private.glob('*.csv')}
else:
    tables={}
    for p in sorted(Path(sys.argv[1]).glob('*.pk3')):
        with zipfile.ZipFile(p)as z:
            for entry in z.namelist():
                k=entry.lower()
                if k.startswith('soundaliases/') and k.endswith('.csv') and k.count('/')==1:
                    tables[k]=z.read(entry)
rawtable=b''.join((n+'\0').encode()+v for n,v in sorted(tables.items()))
assert len(tables)==6 and digest(rawtable)=='400f5a61987a521f1f2cd538b9401d11a63f8180ff82f10d7387b7bc7c13d12a'
for name,raw in tables.items():save(local(name),raw)
save(w/'tables.inc',(',\n'.join(json.dumps(Path(k).name) for k in sorted(tables))+'\n').encode())
rows=list(csv.reader(tables['soundaliases/iw_sound.csv'].decode('latin1').splitlines()))
rows=[r for r in rows if r and r[0].lower().startswith('ambient') and len(r)>10]
wav=sorted({'sound/'+r[2].lower() for r in rows if r[2].lower().endswith('.wav')})
mp3='sound/'+next(r[2] for r in rows if r[0]=='ambient_pathfinder').lower()
assert len(wav)==7 and mp3.endswith('.mp3')
if not verify:
    data={}
    for p in sorted(Path(sys.argv[1]).glob('*.pk3')):
        with zipfile.ZipFile(p)as z:
            for entry in z.namelist():
                k=entry.lower()
                if k in wav or k==mp3:data[k]=z.read(entry)
    for k in wav+[mp3]:save(local(k),data[k])
def inspect(k):
    b=local(k).read_bytes()
    item={'bytes':len(b),'sha256':digest(b)}
    if k==mp3:return item
    assert b[:4]==b'RIFF' and b[8:12]==b'WAVE' and struct.unpack_from('<I',b,4)[0]==len(b)-8
    a=12;chunks=[]
    while a<len(b):
        tag,n=struct.unpack_from('<4sI',b,a);tag=tag.decode('latin1')
        chunks.append((tag,n))
        if tag=='fmt ':fmt,ch,hz,rate,align,bits=struct.unpack_from('<HHIIHH',b,a+8)
        if tag=='data':at=a+8;size=n
        a+=8+n+(n&1)
    assert a==len(b) and fmt==1 and rate==align*hz and not size%align
    assert align==ch*bits//8 and bits==16
    item.update(offset=at,frames=size//align,rate=hz,channels=ch,width=bits//8,tail=len(b)-at-size,chunks=chunks)
    return item
items={k:inspect(k)for k in wav+[mp3]}
night=items['sound/ambient/amb_night03.wav']
assert night['sha256']=='1f3e01df9306f095f632ba3aae641746f07f33667baabea49195f5c7e832b0b5'
assert night['frames']==692224 and night['tail']==108
catalog=dict(aliases=len(rows),wav_rows=sum(r[2].lower().endswith('.wav')for r in rows),tables=digest(rawtable),
             resource_pins=items)
save(w/'MEDIA.json',(json.dumps(catalog,indent=2,sort_keys=True)+'\n').encode())
save(w/'media.inc',('\n'.join('{"'+k+'",'+','.join(str(items[k][v]) for v in ('bytes','offset','frames','rate','channels','width','tail'))+'},' for k in wav)+'\n').encode())
for mode,base in [('control',w.parent/'iteration-0604'),('active',w)]:
    folder=base/'candidate-src/src/client'
    def part(file,signature):
        text=(folder/file).read_text('utf-8-sig')
        assert text.count(signature)==1,signature
        start=text.index(signature)
        return text[start:text.index('\n}',start)+2].strip()+'\n'
    save(w/('reader_'+mode+'.inc'),''.join(part('snd_dma.c',k)for k in (
        'void S_ByteSwapRawSamples( int samples, int width, int s_channels, short *data ) {',
        'void S_RawSamples( int samples, int rate,',
        'float S_GetStreamingFade( streamingSound_t *ss ) {',
        'void S_UpdateStreamingSounds( void ) {')).encode())
    save(w/'u32.inc',part('snd_cod1_music.inc','static unsigned int S_Cod1MusicU32(').encode())
print('tables=6 WAV=7 MP3=1',[(Path(k).name,v['bytes'],v.get('tail'))for k,v in items.items()])
