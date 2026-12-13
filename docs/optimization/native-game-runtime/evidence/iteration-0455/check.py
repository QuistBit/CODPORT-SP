from pathlib import Path
import json,struct,hashlib,runpy
w=Path('build/native-game-runtime/iteration-0455').resolve()
where=Path(__file__).parent
ev=Path('docs/optimization/native-game-runtime/evidence')
prev=w.parent/'iteration-0454'
source=prev/'candidate-src'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def write(p,m):
    p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
r=dict(experiment='E0457',parent='e094a67b26309830c22aef2ee54ddabb44c1dd26',components={},tools={})
for f in ('iteration-0441/original.py','iteration-0441/original.json','iteration-0443/extract.py','iteration-0443/wire.c','iteration-0454/BUILD_INPUTS.json'):
    p=ev/f
    entry=pin(p.read_bytes().replace(b'\r\n',b'\n'))
    assert entry==read(p.parent/'MANIFEST.json')['files'][p.name]
    r['tools'][f]=entry
for f in ['docs/optimization/evidence/client-audit/prediction/verify.py','docs/optimization/native-game-runtime/evidence/iteration-0341/verify_retail_grenade_engine_paths.py']:
    entry=pin(Path(f).read_bytes().replace(b'\r\n',b'\n'))
    assert entry['sha256']==read(ev/'iteration-0441/original.json')['helpers'][f]
    r['tools'][f]=entry
base=read(ev/'iteration-0454/BUILD_INPUTS.json')
files={p.relative_to(source).as_posix():pin(p.read_bytes()) for p in (source/'src').rglob('*') if p.is_file()}
assert len(files)==base['isolated']['count']==1914
assert aggregate(files)==base['isolated']['all']
r['source_set']=base['isolated']['all']
ps=pin((prev/'joint/paired-plain/ps.bin').read_bytes())
assert ps==base['components']['plain']['state']==base['components']['asan']['state']
r['player_states']=ps
for name in ["QUESTION.txt","cg_cod1_link_view.h","extract.py","driver.c","engine.c","consumer.c","build.cmd","original.py","original.json","ring.py","ring.json","plain.txt","check.py"]:
    assert text(where/name)==text(w/name),name
runpy.run_path(str(where/'extract.py'),run_name='verify')
for key in ('plain','asan'):
    folder=w/('wire-'+key)
    local={}
    items=list((folder/'deps').glob('*.json'))
    assert len(items)==4
    for p in items:
        data=read(p)['Data']
        for k in [data['Source']]+data['Includes']:
            entry=Path(k).resolve()
            if entry.is_relative_to(w) or entry.is_relative_to(source):
                local[entry.relative_to(w.parent).as_posix()]=pin(entry.read_bytes())
            else:assert 'microsoft visual studio' in k.lower() or 'windows kits' in k.lower(),k
    for name in ('cg_local.h','client.h','cg_cod1_link_view.h','bg_cod1_entity_link_math.h','read.inc','loop.inc','predict.inc','render.inc','input.inc','ring.inc','msg.inc','huffman.c'):
        assert any(p.endswith('/'+name) for p in local)
    log=(folder/'compile.log').read_bytes()
    assert b'warning C' not in log and b'error C' not in log and b'error LNK' not in log
    rows=(w/('wire-'+key+'.txt')).read_bytes()
    assert rows==(w/'plain.txt').read_bytes()
    assert rows.decode().splitlines()==['current=37 reads=102','direct ring=1111101','rows=37 exchanges=74 bits=22292 submissions=21 command_words=111']
    raw=(folder/'out.bin').read_bytes()
    assert len(raw)==37*304 and raw==(w/'wire-plain/out.bin').read_bytes()
    write(w/(key+'-inputs.json'),local)
    result=dict(count=len(local),inputs=aggregate(local),warnings=0,binary=pin((folder/'test.exe').read_bytes()),stream=pin(raw),log=pin(rows))
    print(key,len(local),result['stream'])
    r['components'][key]=result
assert r['components']['plain']['inputs']==r['components']['asan']['inputs']
original=read(w/'original.json')
r['original']={k:original[k] for k in ('cgame','engine','unicorn')}
for k in ('engine','cgame'):assert base['original'][k]==original[k]
stock=original['rows']
assert len(stock)==37
inputs=[]
for k,sample in enumerate(stock):
    off=304*k
    ta,t,mask,latest,reset=struct.unpack_from('<5i',raw,off)
    inputs.append((ta,t,mask,latest,reset))
    a=struct.unpack_from('<2i12f3i',raw,off+20)
    b=struct.unpack_from('<2i12f3i',raw,off+88)
    if latest:assert sample[0]==b[0]
    if k<18:
        assert not mask and latest
        if k%3==2:
            assert a[0] in (1,5) and b[0]==a[0]-1 and a[8:11]==b[8:11]
        else:assert a[0]==0 and b[0] in (1,5)
    assert raw[off+156:off+304]==struct.pack('<2i12f5i15f3i',*sample),k
assert sum(q[3] for q in inputs)==34 and sum(s[17] for s in stock)==21
assert [x[18] for x in stock[18:21]]==[0,0,1] and [x[17] for x in stock[18:21]]==[0,0,1]
assert stock[21][:17]==stock[22][:17] and stock[21][-3:]!=stock[22][-3:]
assert stock[23][11:14]==stock[22][28:31] and stock[23][17]==1
assert stock[24][17]==stock[25][17]==0 and stock[24][19:28]==stock[25][19:28]
assert stock[29][17]==0 and stock[29][0]==5 and stock[30][17]==1
assert stock[35][8:11]==[90,-90,180]
ring=read(w/'ring.json')
assert ring==[[0,0,0],[2,-1,0],[2,0,0],[2,1,1],[2,2,1],[65,1,0],[65,2,1]]
r['comparison']=dict(rows=37,from_tail=18,controlled=19,exchanges=74,body_bits=22292,eligible_movement_pairs=34,submitted=21,projection_bytes=37*148,command_words=111,bit_differences=0,original_ring_reads=34*67+3,port_ring_reads=102,original_direct='0001101',port_direct='1111101',ring_queries=[[c,n] for c,n,_ in ring])
write(w/'BUILD_INPUTS.json',r)
print(r['comparison'])
