"""E0440 isolated ENGINE/GAME proposal. Apply only to the pinned prior candidate."""
from pathlib import Path
import hashlib,json,shutil
w=Path('build/native-game-runtime/iteration-0438')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0437/candidate-src'
stage=w/'candidate-src'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def index(root):
    return {p.relative_to(root).as_posix():pin(p.read_bytes()) for p in (root/'src').rglob('*') if p.is_file()}
def aggregate(d):
    return pin(json.dumps(d,sort_keys=True,separators=(',',':')).encode())
source=index(base)
assert aggregate(source)['sha256']=='aebc23af7759070775e95ef766cbb1af81ca88a612d5fd232b5413efe8b5195b'
if not stage.exists() and __name__!='verify':shutil.copytree(base,stage)
def change(name,pairs):
    p=Path('src')/name
    data=(base/p).read_bytes()
    for before,after in pairs:
        old=before.encode()
        if old not in data:old=old.replace(b'\n',b'\r\n')
        assert data.count(old)==1,(name,before[:50],data.count(old))
        data=data.replace(old,after.encode())
    if __name__=='verify':assert (stage/p).read_bytes()==data
    else:(stage/p).write_bytes(data)
def body(k):return (e/k).read_text(encoding="utf-8-sig").rstrip()
p='server/sv_cod1_play_api.inc'
data=(base/'src'/p).read_text(encoding="utf-8")
old=data[data.index('/* Private immutable decoder output'):data.index('static int CDS_ActiveNodes')].rstrip()
change(p,[(old,body('map.inc')),
    ('C1AST14_SampleBones(&pose->bank,nodes,n,plan.lane,plan.count,compact,128)',
     'C1AST14_SampleBonesMode(&pose->bank,nodes,n,plan.lane,plan.count,compact,128,1)')])
p='qcommon/cod1_actor_sample_bones14.h'
data=(base/'src'/p).read_text(encoding="utf-8")
start=data.index('static int C1AST14_SampleBones(')
signature=data[start:data.index('{',start)]
end=data[start:].rstrip()
new=end.replace(signature,signature.replace('SampleBones(','SampleBonesMode(')[:-1]+',int allowAbsent)').replace('count,compact,capacity);','count,compact,capacity,allowAbsent);')
new=new[:-len('#endif')]+signature+'{\n    return C1AST14_SampleBonesMode(bank,nodes,n,lane,count,compact,capacity,0);\n}\n#endif'
change(p,[(end,new),
    ('    unsigned count;','    unsigned count;\n    int allowAbsent;'),
    ('        if(physical>=s->bank->bones', '        if(physical==127 && s->allowAbsent)continue;\n        if(physical>=s->bank->bones'),
    ('capacity){\n    c1ab14Accumulator_t staged', 'capacity,int allowAbsent){\n    c1ab14Accumulator_t staged'),
    ('s.bank=bank;s.node=nodes;', 's.allowAbsent=allowAbsent;s.bank=bank;s.node=nodes;')])
candidate=index(stage)
manifest={'source_count':len(candidate),'source_hash_set':aggregate(candidate),
          'changed':{k:v for k,v in sorted(candidate.items()) if source.get(k)!=v}}
if __name__=='verify':assert manifest==json.loads((w/'source.json').read_bytes())
else:(w/'source.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
print(len(manifest['changed']),manifest['source_hash_set'])
