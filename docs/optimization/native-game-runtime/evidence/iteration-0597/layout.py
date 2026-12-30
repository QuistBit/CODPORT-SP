from pathlib import Path
import struct,re,hashlib,json
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def inspect(a):
    assert a[:2]==b'MZ'
    pe=struct.unpack_from('<I',a,60)[0]
    assert a[pe:pe+4]==b'PE\0\0' and struct.unpack_from('<H',a,pe+4)[0]==0x14c
    assert struct.unpack_from('<H',a,pe+24)[0]==0x10b
    n,op=struct.unpack_from('<H',a,pe+6)[0],struct.unpack_from('<H',a,pe+20)[0]
    segs=[]
    for j in range(n):
        pos=pe+24+op+40*j
        name=a[pos:pos+8].split(b'\0')[0].decode('ascii')
        mem,start,length,raw=struct.unpack_from('<IIII',a,pos+8)
        segs.append((name,raw,length,start))
    def rawat(off):
        x=pe+24+96+off*8
        addr,total=struct.unpack_from('<II',a,x)
        if not addr:return 0,0
        return next((raw+addr-start,total)for name,raw,length,start in segs if start<=addr<start+length)
    debug,size=rawat(6)
    assert debug and size>=28 and size%28==0
    return segs,[pe+8,debug+4]
def zeroed(a,pairs):
    work=bytearray(a)
    for k,n in pairs:
        assert 0<k<=len(work)-n
        work[k:k+n]=bytes(n)
    return bytes(work)
def differences(a,b):
    assert len(a)==len(b)
    return [i for i,(x,y) in enumerate(zip(a,b)) if x!=y]
def link_check(folder,data):
    path=folder/'WolfSP.map'
    table=path.read_text('cp1252')
    probe=(folder/'WolfSP.exe').read_bytes()
    assert inspect(data)==inspect(probe)
    ignored=[(k,4)for k in inspect(data)[1]]
    assert zeroed(data,ignored)==zeroed(probe,ignored)
    sites={}
    for s in ('eal','streams','dll'):
        m=re.findall(r'^\s*\w+:\w+\s+\?'+s+r'@\?A0x\S+\s+([0-9a-f]{8})\s+snd_al_lab\.obj\s*$',table,re.M)
        assert len(m)==1,(s,m)
        sites[s]=int(m[0],16)
    return sites,dict(map=pin(path.read_bytes()),symbols=sites,exe=pin(probe))
def compare(w,old,new,name):
    segs,stamps=inspect(old)
    assert inspect(new)==(segs,stamps)
    raw=differences(old,new)
    mask=[(i,4)for i in stamps]
    delta=differences(zeroed(old,mask),zeroed(new,mask))
    info=dict(previous=pin(old),current=pin(new),different_bytes=len(raw),timestamp_fields=stamps,excluding_timestamps=len(delta))
    if name!='WolfSP.exe':
        assert not delta
    else:
        def segment(k):
            return next((a,b) for n,a,b,_ in segs if n==k)
        text,size=segment('.text')
        constants,span=segment('.rdata')
        a,left=link_check(w/'from589',old)
        b,right=link_check(w/'from597',new)
        assert a['dll']==b['dll'] and a['streams']==b['eal']
        assert a['eal']-a['streams']==b['dll']-b['streams']==1200
        assert b['streams']-b['eal']==a['dll']-a['eal']==24
        refs={}
        for label in ('streams','eal'):
            def locations(data,num):
                seq=struct.pack('<I',num)
                return [m.start()+text for m in re.finditer(re.escape(seq),data[text:text+size])]
            x=locations(old,a[label])
            y=locations(new,b[label])
            assert x==y and x,(label,x,y)
            mask.extend((i,4) for i in x)
            refs[label]=x
        assert len(refs['streams'])+len(refs['eal'])==15
        marker=b'----- R_Init -----\n\0'
        positions=[]
        for data in (old,new):
            block=data[constants:constants+span]
            assert block.count(marker)==1
            q=constants+block.index(marker)+len(marker)
            assert re.fullmatch(rb'\d\d:\d\d:\d\d',data[q:q+8]) and data[q+8:q+12]==bytes(4)
            positions.append(q)
        assert positions[0]==positions[1]
        assert b'__DATE__, __TIME__' in (w/'candidate-src/src/renderer/tr_init.c').read_bytes()
        mask.append((positions[0],8))
        info.update(previous_map=left,current_map=right,operand_offsets=refs,build_clock=positions[0])
    assert zeroed(old,mask)==zeroed(new,mask)
    info.update(unclassified=0,comparison_only=pin(zeroed(old,mask)))
    return info
