"""Private test vectors, little endian. Do not copy game files or captures into the evidence."""
from joint import *
import struct,itertools
lead=w.parent
base=lead/'iteration-0646'
pinned=('src/game/bg_cod1_path_follow.h','src/game/bg_cod1_path_search.h',
        'src/game/bg_cod1_path_reachable.h','src/qcommon/cod1_actor_may_move14.h')
def read(p):return json.loads(p.read_bytes())
def check(p,raw):
    if not p.exists():p.write_bytes(raw)
    assert p.read_bytes()==raw
def save(p,value):check(p,(json.dumps(value,sort_keys=True,indent=2)+'\n').encode())
def fp(f):return struct.unpack('<I',struct.pack('<f',float(f)))[0]
def vec(text):return tuple(fp(x)for x in text.split(','))
def locked():
    b=json.loads(verified(648,'BUILD_INPUTS.json'))
    earlier=json.loads(verified(646,'BUILD_INPUTS.json'))
    assert earlier['source']['after']==b['source']
    inputs=read(base/'game-inputs.json')
    assert earlier['game_inputs']==pin(json.dumps(inputs,sort_keys=True,separators=(',',':')).encode())
    for name in pinned:assert pin((base/'candidate-src'/name).read_bytes())==inputs[name],name
    return b,{name:inputs[name]for name in pinned}
def vectors():
    b,headers=locked()
    original=json.loads(verified(647,'ENTRY.json'))['pathfinder']['staged_route']
    prior=lead/'iteration-0648'
    def series(k):
        assert pin((prior/k).read_bytes())==b['private_hashes'][k]
        return read(prior/k)
    raw=bytearray(984)
    for r in original['nonzero']:struct.pack_into('<I',raw,4*r['n'],int(r['value'],16))
    assert pin(raw)==b['path']==original['generated_path']
    origin=vec(original['request']['origin'])
    target=vec(original['request']['target'])
    assert struct.unpack_from('<3I',raw,0x38c)==target
    assert struct.unpack_from('<I',raw,0x3d4)==(0,)
    now=original['request']['now']
    assert now==24750
    records=[]
    answers=[]
    counts={}
    def add(name,a,z,threshold,vx,vy,t,deadline,code,mode,inside,stationary,far0,request,cat,cell120,tail=2047):
        counts[name]=counts.get(name,0)+1
        records.append(struct.pack('<17I',*a,*z,threshold,vx,vy,t,deadline,code,mode,inside,stationary,tail,len(records)))
        assert code in (0,1,2) and cat in (1,7) and cell120 in (2,4)
        answers.append(struct.pack('<5I',far0,request,cat,0,cell120))
    idle=0x202dfac0
    full=series('BASE.json')['trace']
    selector=[r for r in full if r['op']=='selector'][-1]
    add('map_inputs',origin,target,fp(b['walkdist']),0,0,now,0,0,0,0,0,1,selector['request'],selector['requested'],2)
    for row in series('DISTANCE.json'):
        far=row[7]
        add('distance',row[:3],row[3:6],row[6],0,0,now,0,0,0,0,0,far,idle+16-32*far,1,2)
    for code,far,until,link,x,y,req,cat in series('SELECTOR.json'):
        add('selection',origin,target,fp(128 if far else 2048),x,y,now,until,code,link,0,int(code==1),far,req,cat,2)
    joint=read(w/'JOINT.json')
    assert len(set(tuple(r[:6])for r in joint))==len(joint)==256
    for limit,obs,mode,timeout,deadline,inside,far,code,stationary,req,cat,cell120,tail,timer in joint:
        assert timer==(now+50 if mode and timeout<=now else timeout)
        assert tail==(obs if timeout>now or mode else 2047)
        add('joint',origin,target,limit,0,0,now,deadline,code,mode,inside,stationary,far,req,cat,cell120,tail)
    matrix=read(w/'WRAP.json')
    for t,deadline,far,req,cat in matrix:
        add('wrap',origin,target,fp(128 if far else 2048),0,0,t,deadline,0,0,0,0,far,req,cat,2)
    inp=bytes(raw)+b''.join(records)
    ans=b''.join(answers)
    assert len(inp)==984+68*len(records) and len(ans)==20*len(records)
    check(w/'input.bin',inp);check(w/'answers.bin',ans)
    return dict(counts=counts,total=len(records),path=b['path'],source=b['source'],game_headers=headers,
        input=pin(inp),answers=pin(ans),joint=pin((w/'JOINT.json').read_bytes()),wrap=pin((w/'WRAP.json').read_bytes()))
if __name__=='__main__':
    data=vectors();save(w/'VECTORS.json',data)
    print(data['total'],data['counts'],data['answers'])
