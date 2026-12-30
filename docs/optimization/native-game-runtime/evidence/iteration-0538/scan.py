from pathlib import Path
import runpy,sys,hashlib,json,zipfile,collections,re
from collections import Counter
w=Path('build/native-game-runtime/iteration-0538')
d=Path('docs/optimization/native-game-runtime/evidence')
p=d/'iteration-0036'
source=p/'campaign_census.py'
def sha(b):return hashlib.sha256(b).hexdigest()
prior=json.loads((p/'campaign-module-metadata.json').read_bytes())
assert prior['generator_sha256']==sha(source.read_bytes().replace(b'\r\n',b'\n'))=='ad9b34348887734fa4cf9475b93e2ca362f1d24cd431e146e26dad6a6270a06c'
parse=runpy.run_path(str(source))['entities']
assets=Path(sys.argv[1])
import struct
maps=[];summary=Counter();pack=bytearray()
def pin(data):return dict(bytes=len(data),sha256=sha(data))
def decode(b,n):
    if n<1 or n>2048 or len(b)<6 or struct.unpack_from('<IH',b)!=(7,n):return None
    at=6;edges=0;visibility=bytearray();need=(n*(n-1)+7)//8
    for i in range(n):
        if at+2>len(b):return None
        count,=struct.unpack_from('<H',b,at);at+=2
        if count>32767 or count*6>len(b)-at:return None
        for j in range(count):
            if struct.unpack_from('<H',b,at)[0]>=n:return None
            at+=6
        edges+=count
    arch=at
    while len(visibility)<need:
        if at==len(b):return None
        u=b[at];at+=1
        if u==255:return None
        if u<128:
            if at==len(b):return None
            visibility+=bytes(u)+b[at:at+1];at+=1
        else:
            if at+255-u>len(b):return None
            visibility+=b[at:at+255-u];at+=255-u
        if len(visibility)>need:return None
    s=2166136261
    for x in visibility:s=(s^x)*16777619&0xffffffff
    return dict(edges=edges,compressed_offset=arch,consumed=at,visibility=pin(visibility),visibility_tag=s)
for m in prior['BSP_members']:
    if m['map_category']=='mp-path':continue
    lump=m['entity_lump']
    with zipfile.ZipFile(assets/m['archive']) as z:
        with z.open(m['member']) as stream:
            header=stream.read(272)
            assert header[:8]==b'IBSP'+struct.pack('<I',59)
            n,pos=struct.unpack_from('<II',header,8+31*8)
            assert n==0 or pos>=272 and pos+n<=m['bytes']
            stream.seek(lump['offset']);raw=stream.read(lump['bytes'])
            if n:stream.seek(pos)
            nav=stream.read(n)
    assert sha(raw)==lump['sha256']
    rows=parse(raw)
    assert len(rows)==m['entity_count']
    nodes=0;names=Counter();kinds=Counter();flags=collections.defaultdict(Counter)
    for row in rows:
        e=dict((k.lower(),v) for k,v in row)
        name=e.get('classname','');f=int(e.get('spawnflags')or'0')
        if name.startswith('node_'):
            nodes+=1
            for k,v in row:
                if k.lower()=='radius':continue
                if k!=k.lower() or k=='type':names[k]+=1
            continue
        if name.startswith('actor_'):name='spawner'if f&1 else 'actor'
        elif name.startswith('weapon_'):name='pickup'
        kinds[name]+=1
        if name in ('trigger_multiple','script_brushmodel','trigger_use','trigger_damage','script_model'):
            flags[name][str(f)]+=1
    result=decode(nav,nodes)
    summary.update(maps=1,nodes=nodes,valid=int(result!=None),unsupported_keys=sum(names.values()),no_bytes=int(not n))
    summary.update(dynamic_brushes=sum(v for k,v in flags['script_brushmodel'].items() if int(k)&1),
                   nonzero_multiple=sum(v for k,v in flags['trigger_multiple'].items() if int(k)!=0))
    assert n==len(nav)
    maps.append(dict(map=m['fs_key'],entity=pin(raw),header=pin(header),navigation=pin(nav),nodes=nodes,keys=names,classes=kinds,flags=flags,decoded=result))
    pack+=struct.pack('<II',nodes,n)+nav
assert len(maps)==33
main=next(r for r in maps if r['map']=='maps/pathfinder.bsp')
assert main['nodes']==1057 and main['flags']['script_brushmodel']=={'0':71,'1':3}
assert dict(main['flags']['trigger_multiple'])=={'0':31,'2':5,'10':3,'24':1,'3':1}
out=dict(summary=summary,maps=maps,input=pin(pack),
    scope='BSP59 raw records before dispatch. Direct bounded decode of lump 31, no trace, placement or map lifetime. Parsed spawnflags here describe source rows only.')
data=(json.dumps(out,indent=2,sort_keys=True)+'\n').encode()
(w/'NAV.json').write_bytes(data)
(w/'input.bin').write_bytes(pack)
print(summary,main['decoded'],pin(data))
