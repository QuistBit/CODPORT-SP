from pathlib import Path
import sys,json,struct
if not __debug__:raise RuntimeError('assertions required')
w=Path(sys.argv[1])
sys.path.insert(0,str(w/'a38/training38.pyz'))
import wire38 as v
from io import BytesIO
def encode(tag,rows,flags=0):
    yield b'['+tag+b'] B 0 3\n'
    for i,x in enumerate(rows,1):
        for part in range(4 if tag.startswith(b'A38') else 1):
            start=b'['+tag+b'] R '+str(i).encode()+b' '
            if tag.startswith(b'A38'):
                start+=str(part).encode()+b' '
                segment=x[:7]+x[7+part*48:7+(part+1)*48]
            else:segment=x
            yield start+b' '.join(b'%x'%k for k in segment)+b'\n'
    yield b'['+tag+b'] E 0 3 %d %d %d\n'%(len(rows),flags,v.a.checksum(rows))
def data(mode):
    source=(w/'a34/synthetic.txt').read_bytes().splitlines(True)
    for tag in (b'S',b'C'):
        t=b'A28'+tag
        _,values=v.j.block(source,b'['+t+b']')
        items={}
        for x in values:
            key=tuple(x[:3]);words=[0]*190
            for i,ordinal in enumerate(v.ids):
                if x[4]&(1<<i):
                    words[i]=x[13+i];words[60+i]=x[6+i];words[120+i]=ordinal
            if tag==b'S' and mode!='equal':
                if x[2] in (100,200):words[189]=0x80000000
                if x[2]==200:words[188]=0x80000000
            if mode=='reverse' and tag==b'C':words[186]=0x80000000
            if mode=='sign' and x[2]==100:words[186]=0xbf800000 if tag==b'S' else 0x3f800000
            if mode=='even' and tag==b'C':words[185]=words[186]=0x3f800000
            if mode=='subnormal' and tag==b'S':words[187]=1
            if mode=='fake' and tag==b'C':words[60]^=1
            x[5]=v.a.checksum([words])
            row=items.setdefault(key,x[:6]+[0]+words)
            row[6]+=1 if tag==b'S' else x[29]
        body=list(items.values())
        if tag==b'C':
            if mode=='bad_hash':body[0][5]^=1
            if mode=='bad_count':body[0][6]+=1
            if mode=='bad_key':body[0][2]+=1
            if mode=='key_missing':body.pop()
            if mode=='duplicate':body.append(body[0])
            if mode=='reorder':body.reverse()
        l=source.index(b'['+t+b'] B 0 3\n')
        r=l+len(values)+2
        source[l:r]=[*encode(b'A38'+tag,body,int(mode=='overflow')),*encode(t,values)]
    return source
if __name__=='__main__':
    dest=Path(sys.argv[2])
    good=data('zero')
    with dest.open('xb') as f:f.writelines(good)
    _,proof=v.proof(good)
    assert proof['server']==21 and proof['client']==14 and proof['negative_zero_words']==21 and proof['client_visits']==70
    assert v.proof(data('equal'))[1]['negative_zero_words']==0
    count=0
    def fail(body):
        global count
        try:v.proof(body)
        except (AssertionError,ValueError,TypeError,IndexError,KeyError):count+=1;return
        raise AssertionError('false acceptance')
    for mode in ('reverse','sign','even','subnormal','fake','bad_hash','bad_count','bad_key','key_missing','duplicate','reorder','overflow'):
        fail(data(mode))
    for i,line in enumerate(good):
        if line.startswith(b'[A38'):
            fail(good[:i]+good[i+1:])
            fail(good[:i]+[line]+good[i:])
    test=[[141,1,i,1,1,0,1]+[0]*190 for i in range(1025)]
    assert len(v.capture(encode(b'A38S',test[:-1]),b'[A38S]')[1])==1024
    try:v.capture(encode(b'A38S',test),b'[A38S]')
    except AssertionError:count+=1
    else:raise AssertionError('accepted overflow')
    print(json.dumps(dict(synthetic=True,refusals=count,server=proof['server'],client=proof['client'],
                          words=proof['negative_zero_words'],visits=proof['client_visits'])))
