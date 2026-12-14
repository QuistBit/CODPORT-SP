"""E0477. Follow E0476 through state 6 conversion, preserving the original entity."""
from pathlib import Path
import json,hashlib
ev=Path('docs/optimization/native-game-runtime/evidence')
def prior26(name):
    p=ev/'iteration-0474'/name
    data=p.read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(data).hexdigest()==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][name]['sha256']
    return data.decode()
phase_src=prior26('phase.py')
src=prior26('original.py').split('    for t in times:')[0]
exec(phase_src[phase_src.index('src=src.replace'):phase_src.index("exec(src+'''")])
suffix=phase_src.split("exec(src+'''")[1].split('    stop=frame()\n    assert stop==0x2004d4d0')[0]
src=src.replace("    ent,a=actor()", "    ent,a=actor()\n    pool=0x2012fa80")
src=src.replace("if event=='convert_entry':m.emu_stop()","if event=='finish':setup()\n        if event=='convert_entry':at_conversion()")
src=src.replace("        assert get(a)==ent","        if 'convert_entry' not in calls:assert get(a)==ent")
src=src.replace("if op==123:","if op==92:\n            assert arg(3)==1 and arg(4)==0x12121212 and arg(5)==144\n            calls.append('create92')\n        elif op==94:\n            calls.append('free94')\n        elif op==123:")
exec(src+suffix+'''
    def setup():
        for offset in (0x184,0x190,0x100):
            put(0x200e9900+offset,get(0x8d88d0+offset))
        for pc,key,text in [(0x2002f319,0x202e05de,b"killanimscript"),(0x2002f478,0x202e0602,b"player")]:
            assert rd(get(pc),len(text)+1)==text+bytes(1)
            word=run_token[text]
            m.mem_write(key,word.to_bytes(2,'little'))
        put(0x202db224,pool)
        put(0x202db238,sent)
        for k in range(1,36):put(sent+0x60*k+0x5c,0xffffffff)
        put(0x200e9ad4,0xfffffff0);put(0x20125608,0xffffffe0)
        put(pool+0x10c,sent+0x1000);put(sent+0x1000,pool,1)
        m.mem_write(pool+0x118,bytes([1]));m.mem_write(pool+0x12e,run_token[b"player"].to_bytes(2,'little'))
        put(pool+0x104,sent+0x2000)
        put(0x202dfcf0,0x12121212)
        put(0x202dfd70,0x34343434,0xffffffff)
        put(0x202db268,3);put(0x20295e8c,3)
        for k in range(1,3):put(0x202dfd70+32*k,0x34343434+k,0xffffffff)
        if label=='second':put(0x202dfd74,135)
        put(0x200ea5c8,3)
        for j in (1,2):
            q=0x200ea5d0+0x74*j
            put(q+4,sent)
            put(q+0x22,j)
        node=0x200ea5d0
        put(node,sent,sent)
        put(node+0x4c,1|(2<<16))
        put(sent+0x40,node)
        put(sent+8,pool)
        for k in (1,2,3):
            peer=a+0x122c*k
            dst=pool+712*(140+k)
            link=sent+96*k
            put(peer,dst,link)
            put(dst+0x108,peer,link);put(dst+6,140+k)
            m.mem_write(dst+0x118,bytes([1]))
            put(link,dst,2 if k==1 else 1,ent)
            put(link+0x5c,0 if k!=3 else 0xffffffff)
            put(peer+0x11ac,0 if k!=3 else 0xffffffff)
            put(peer+0x6fc,0x0090cafe)
            put(peer+0x35c,144)
            put(peer+0x11d0,ent)
            put(peer+0x778,a if k!=2 else 0,ent)
            put(peer+0x7f8,33,44)
            put(peer+0x34,18200 if label=='long' else 17060)
            put(peer+0x10f8,sent)
            for i in range(4):
                t=peer+0x1100+i*24
                put(t-4,9,sent if i!=1 else link,7,6,5,4)
            put(dst+0x144,ent);put(dst+0xf8,144);put(dst+10,144)
        put(sent+0x3c,1)
        put(sent+96+0x34,sent,1200)
        put(sent+96*3+0x34,sent,1200)
        if label=='model':
            put(0x200e9a04,get(0x8d88d0+0x104))
            m.mem_write(ent+0x12d,bytes([1]));put(0x200bdc7c,0x56565656)
        if label=='foreign':
            put(sent+96*2+0x34,sent,1200)
            put(sent+0x3c,2)
            put(node+0x4c,0x0002ffff)
        rec['before']=peers()
        rec['claim_before']=claim()
    run_token={k:run(get(0x8d88d0+0x194),get(pc),1)&65535 for pc,k in [(0x2002f319,b"killanimscript"),(0x2002f478,b"player")]}
    def peers():
        ret=[]
        for k in (1,2,3):
            p=a+0x122c*k;d=pool+712*(140+k);l=sent+96*k
            ret.append([get(p+0x6fc),get(p+0x35c),int(bool(get(p+0x11d0))),int(bool(get(p+0x778))),int(bool(get(p+0x77c))),
                *vec(p+0x7f8,2),get(p+0x34),int(bool(get(l+0x34))),get(l+0x38),{0:-1,pool:0,ent:144}[get(l+8)],int(bool(get(d+0x144))),get(d+0xf8),get(d+10)&65535,
                int(bool(get(p+0x10f8))),*[int(bool(get(p+0x1100+i*24+j))) for i in range(4) for j in (-4,0,4,8,12,16)]])
        return ret
    def claim():
        node=0x200ea5d0
        return [int(bool(get(sent+0x40))),int(bool(get(node))),int(bool(get(node+4))),
            *sum(([get(node+0x74*j+0x22)&65535,int(bool(get(node+0x74*j+4)))] for j in (1,2)),[])]
    slot=int(label=='second')
    record=0x202dfd70+32*slot
    rec=dict(label=label,marks=[],slot=slot)
    def at_conversion():
        if label in ('active','expired','settled','exit'):
            put(a+0x18c,0,16550-int(label in ('expired','settled')),500 if label in ('active','settled') else 0xfffffe0c,bits(3),bits(2),bits(1))
        if label=='mode8':put(a+0x25c,8)
        if label=='flag':put(ent+0x294,1)
        if label=='clear':put(a+0x18c,0,0,0,bits(3),bits(2),bits(1))
        rec.update(enemy_count=get(sent+0x3c),team=peers(),claim=claim(),input=vec(a+0x18c,6),mode=get(a+0x25c),flag=get(ent+0x294),count=len(row['initial']))
    def mark(pc):
        if pc==0x2004c676:rec['actor']=peers()
        if pc==0x2004c689:rec['entity']=peers()
        if pc==0x2004d6c4:rec['sample']=vec(record+8,6)
        if pc==0x2004d699:rec['saved']=vec(record+8,6)
        rec['marks'].append([hex(pc),int(bool(get(ent+0x108))),int(bool(get(ent+0x10c))),get(a+0x11ac),get(sent+0x5c),
            get(0x202dfcf0),*vec(record,2)])
    for pc in (0x2004c550,0x2004c676,0x20072f10,0x2004c689,0x2004d57b,0x2004cca0,0x2004d631,0x2004d66d,0x2004d679,0x200448f0,0x2004d689,0x2004d699,0x2004d6c4,0x2004d6cf,0x2004e75c):hook(pc,mark)
    stop=frame()
    assert stop==end and get(0x202dc160)==7
    rec.update(events=calls[calls.index('finish'):],queries=len(row['initial'])-rec.pop('count'),final=vec(record,8),
        identity=[get(ent+6)&65535,get(ent)&255,get(ent+0x118)&255,get(ent+0x1a4),get(ent+0x14),get(ent+0x1a8),get(ent+0x1c4)],
        after=claim())
    m.reg_write(AX,ent)
    rec['lookup']=run(0x20044860)
    results.append(rec)
    print(label,rec['enemy_count'],rec['queries'])
''')
for key in ('wake','second','active','expired','mode8','settled','exit','flag','clear','model','long','foreign'):trial(key)
out=Path('build/native-game-runtime/iteration-0475')
(out/'REFERENCE.json').write_bytes((json.dumps(dict(game=sha(game),fixed_engine=sha(image),prior_engine=sha(prior),cases=results),indent=1)+'\n').encode())
