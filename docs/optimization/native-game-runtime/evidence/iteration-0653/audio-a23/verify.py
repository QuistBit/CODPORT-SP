"""Verify the shipped PE, or recheck all source bindings and build logs in place."""
from pathlib import Path
import hashlib,json,re,struct,sys
if not __debug__:raise RuntimeError('assertions required')
here=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_bytes())
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def stamp(p):return pin(p.read_bytes())
def clean(p):return pin(p.read_bytes().replace(b'\r\n',b'\n'))
symbols={'snd_dma':['SLD_Request','SLD_PaintChannels','S_Cod1LoadedLoop','S_Cod1LoadedMix','S_Update_Mix'],
         'snd_mix':['S_Cod1LoadedPaint','S_Cod1LoadedPaintFinite','S_PaintChannelFrom16Cod1Loop','S_PaintChannels'],
         'win_snd':['E0331Pcm'+x for x in ('Begin','Cursor','Init','Shutdown','Submit')]}
def inspect(p):
    r=read(here/'RESULT.json')
    b=p.read_bytes()
    assert pin(b)==r['engine']!=r['baseline']
    i=struct.unpack_from('<I',b,60)[0]
    assert b[:2]==b'MZ' and b[i:i+4]==b'PE\0\0'
    assert struct.unpack_from('<H',b,i+4)[0]==0x14c
    assert struct.unpack_from('<H',b,i+24)[0]==0x10b
    assert b.count(b's_e0331Pcm')==1 and b.count(b'[E0331 PCM]')==2
    assert all(t not in b for t in (b'[A01',b'[A06',b'[A07',b'[A09',b'[A16',b'[A18'))
    assert r['abi']==[86,61] and r['protocol']==61
    assert not any(r['return_codes'].values())
    assert r['symbols']==symbols and r['reused']==60 and r['objects']==62
    return r

def linked(d):
    m=(d/'engine.map').read_text(errors='replace')
    for obj,labels in symbols.items():
        for label in labels:
            assert len(re.findall(r'\s_'+label+r'\s+[0-9a-fA-F]+\s+f\s+'+obj+r'\.obj\s*$',m,re.M))==1
    for name in ('sldEmpty','sldPaint'):
        assert len(re.findall(r'\s_'+name+r'\s+[0-9a-fA-F]+\s+snd_dma\.obj\s*$',m,re.M))==1
    for obj in ('snd_dma','snd_mix'):
        text=(d.parent/'logs'/('symbols-'+obj+'.log')).read_text(errors='replace')
        for k in ('S_Cod1LoadedPaint','S_PaintChannels','S_Cod1LoadedMix'):
            line,=[v for v in text.splitlines() if v.endswith('| _'+k)]
            assert 'External' in line and ('UNDEF' in line)==((obj=='snd_dma')^(k=='S_Cod1LoadedMix'))

def guards(source):
    def region(start,end):
        i=source.index(start)
        return source[i:source.index(end,i)]
    def require(seq,*checks):
        assert all(k in seq for k in checks)
    request=region('static int SLD_Request(', '#include "snd_cod1_loaded_al.inc"')
    require(request,'!SLD_Current()', 'r->scene.incarnation!=sldScene.incarnation',
            'r->scene.epoch!=sldScene.epoch','r->scene.server!=sldScene.server',
            'r->key.resource!=sldResources[r->key.handle]', '!loop || sldEmpty.revision!=sldRevision',
            'other->last_clock!=sldEmpty.prior','!other->finite && SLD_ResourceCurrent(other)',
            'lane->active && !lane->finite && lane->last_clock<=s_paintedtime',
            'SLD_KeyEqual(&lane->request.key,&r->key) && SLD_ResourceCurrent(lane)')
    key=region('static int SLD_KeyEqual(', 'static int SLD_SameLifetime(')
    for k in ('entity_epoch','alias_generation','resource','entity','generation','channel','handle'):
        assert 'a->'+k+' == b->'+k in key
    assert '!strcmp(a->alias,b->alias)' in key
    loop=region('int S_Cod1LoadedLoop(', 'int S_Cod1LoadedOneShot(')
    require(loop,'!SLD_Request(&r,1)','r.sequence<sldSequence[r.key.entity]',
            'if(old && SLD_KeyEqual(&old->request.key,&r.key))',
            '!SLD_ResourceCurrent(old)','next=*old','sldRevision==operation && SLD_Current() && SLD_ResourceCurrent(&next)')
    assert '!SLD_Request(&r,0)' in source
    reset=region('int S_Cod1LoadedReset(', 'int S_Cod1LoadedUsesSfx(')
    assert source.count('sldScene=scene;')==1 and reset.index('S_Cod1LoadedClear(1)')<reset.index('sldScene=scene;')
    require(source,'memset(sldLanes,0,sizeof(sldLanes))','sldEmpty.revision = 0;',
            'sldEmpty.device!=s_soundtime','sldEmpty.cursor!=s_paintedtime')

def evidence(d):
    linked(d)
    source=(d/'units/snd_dma/src/client/snd_cod1_loaded_owner.inc').read_text()
    guards(source)
    result=read(d/'CLOSURE.json')
    logs=d.parent/'logs'
    operations=['before','compile-snd_dma','compile-snd_mix','compiled','link','linked',
                'symbols-snd_dma','symbols-snd_mix','abi-GAME','abi-PAIR']
    proof={};codes={}
    for k in operations:
        item=read(logs/(k+'.json'))
        rc=int((logs/(k+'.rc')).read_text())
        assert rc==item['code']==0
        codes[k]=rc
        log=logs/(k+'.log')
        assert item['log']['sha256']==stamp(log)['sha256']
        def short(x):
            return dict(name=Path(x['path']).name,bytes=x['bytes'],sha256=x['sha256'])
        proof[k]=dict(tool=short(item['tool']),inputs=list(map(short,item['inputs'])),
                      outputs=list(map(short,item['outputs'])),log=stamp(log))
        for x in [item['tool']]+item['inputs']+item['outputs']:
            p=Path(x['path'])
            if not p.is_absolute():p=d.parents[3]/p
            assert stamp(p)=={key:x[key] for key in ('sha256','bytes')}
        if k.startswith('compile-') or k=='link':
            assert not re.search(rb'(?:warning|error) (?:LNK|C)\d+',log.read_bytes())
        if k.startswith('abi-'):
            assert stamp(log)==result['drivers'][k[4:]]
    assert proof['link']['outputs'][0]['sha256']==stamp(d/'bin/WolfSP.exe')['sha256']
    for name in ('snd_dma','snd_mix'):
        assert proof['compile-'+name]['outputs'][0]==proof['symbols-'+name]['inputs'][1]
        assert proof['compile-'+name]['outputs'][0] in proof['link']['inputs']
    return dict(result,engine=stamp(d/'bin/WolfSP.exe'),symbols=symbols,operations=proof,
                return_codes=codes,abi=[86,61],protocol=61,
                scripts={k:clean(here/k) for k in ('prepare.py','pins.json')})

def full(r,nr,d):
    assert r['scripts']=={k:clean(here/k)for k in ('prepare.py','pins.json')}
    from prepare import prepare
    inputs=prepare(nr,d,'compiled')
    assert all(v==r[k] for k,v in inputs.items())
    assert r==evidence(d)

if __name__=='__main__':
    r=inspect(Path(sys.argv[1]))
    if len(sys.argv)>2:
        nr,d=(Path(x).resolve() for x in sys.argv[2:])
        full(r,nr,d)
    print('PASS A23',r['engine'])
