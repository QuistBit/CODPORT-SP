from extend import *
import collections
def project(t):
    events={k:[]for k in ('scan','candidate','inside','front','actor_near','other','other_near')}
    stored=[]
    r=dict(events,limit=0,stored=stored,code=None,deadline=t['deadline'],timeout=t['timeout'],tail=t['tail'])
    def clear():stored.extend([[0x778,0,4],[0x77c,0,4]])
    clear()
    if t['timeout']>clock:r['code']=1;return r
    if t['mode']:
        r.update(timeout=clock+50,code=1)
        stored.append([0x770,clock+50,4])
        return r
    x,y=[f(u*20.)for u in t['move']]
    speed=f(y*y+x*x)
    if speed<1:
        x,y=(f(190.*u)for u in struct.unpack_from('<ff',path,0x398))
        assert x or y
        speed=190.**2
    radius=max(30.,t['interval'])
    cap=max(f(radius*radius),speed)
    r['limit']=word(cap)
    margin=f(speed*value(0x3c23d70b)) if t['category']==1 else 0
    tx,ty=struct.unpack_from('<ff',path,0x3a4)
    seen={q[0]:q[1:]for q in t['rows']}
    for index in range(36):
        r['scan'].append(index)
        if index not in seen:continue
        slot,team,actor,base,current=seen[index]
        if actor and team==(0,2,1,0)[t['team']]:continue
        r['candidate'].append(index)
        a,b,c=(f(s-u)for s,u in zip(base,t['origin']))
        if c*c>=6400. or f(a*a+b*b)>=cap:continue
        r['inside'].append(index)
        if f((x*a+y*b)-margin)<=0 and (tx*a+ty*b)<=0 and t['look']>value(0x3a83126f):continue
        r['front'].append(index)
        if not actor:
            r['other'].append(index)
            if not (t['mask']&0x02000000):continue
        r['actor_near' if actor else 'other_near'].append(index)
        return r
    clear()
    if t['tail']!=2047:
        r['tail']=2047;stored.append([0x6fe,2047,2])
        if t['category']!=1 and clock>=t['deadline']:
            r['code']=1;return r
    r.update(deadline=0,code=0)
    stored.append([0x774,0,4])
    return r
def combined():
    tests=list(series())+list(extension())
    rows=read(w/'CALLS.json')+read(w/'MASK.json')
    assert len(rows)==len(tests)==857
    return list(zip(tests,rows))

def encode(t,r):
    typ=1 if r['actor_near'] else 2 if r['other_near'] else 0
    close=(r['actor_near'] or r['other_near'] or [36])[0]
    roster=[[-1,0,0,0,0,0]for _ in range(36)]
    roster[t['own']]=[1,178,t['team'],*map(word,plus(t['origin'],(300.,300.,10.)))]
    for i,slot,team,actor,a,b in t['rows']:
        assert roster[i][0]==-1
        roster[i]=[1 if actor else 2,slot,team,*map(word,a)]
    values=[t['own'],t['category'],t['mode'],t['timeout'],t['deadline'],t['mask'],
            *map(word,t['origin']),*map(word,t['move']),word(t['interval']),word(t['look']),t['tail']]
    for entry in roster:values.extend(entry)
    assert len(values)==230
    answer=[r['code'] if r['code'] is not None else -1,typ,close,r['limit'],r['timeout'],r['deadline'],r['tail'],
            sum(i[0]==0x778 for i in r['stored']),sum(i[0]==0x770 for i in r['stored']),
            sum(i[0]==0x6fe for i in r['stored']),sum(i[0]==0x774 for i in r['stored'])]
    def packed(values):return struct.pack('<%dI'%len(values),*(v&0xffffffff for v in values))
    return packed(values),packed(answer)
def make():
    inputs=bytearray(path)
    answers=bytearray()
    labels=collections.Counter()
    counts=collections.Counter()
    for j,(t,r) in enumerate(combined()):
        assert r==project(t),(j,t,r,project(t))
        labels[t['label']]+=1
        counts['visits']+=len(r['scan'])
        counts['writes']+=len(r['stored'])
        counts['candidate']+=len(r['candidate'])
        counts['other_near']+=len(r['other_near'])
        counts['actor_near']+=len(r['actor_near'])
        counts['result_0']+=int(r['code']==0)
        counts['result_1']+=int(r['code']==1)
        p,q=encode(t,r)
        inputs.extend(p);answers.extend(q)
    assert counts['result_0']==413 and counts['result_1']==80
    assert (counts['actor_near'],counts['other_near'])==(279,85)
    for k,data in (('input.bin',inputs),('answers.bin',answers)):
        if not (w/k).is_file():(w/k).write_bytes(data)
        assert (w/k).read_bytes()==data
    v=dict(total=sum(labels.values()),sets=dict(labels),counts=dict(counts),input=pin(inputs),answers=pin(answers),
           path=pin(path),calls=pin((w/'CALLS.json').read_bytes()),mask=pin((w/'MASK.json').read_bytes()))
    save(w/'VECTORS.json',v)
    print(v['counts'],v['answers'])
    return v
if __name__=='__main__':make()
