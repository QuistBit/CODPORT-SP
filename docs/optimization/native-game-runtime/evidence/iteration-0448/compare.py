from pathlib import Path
import json,struct
w=Path('build/native-game-runtime/iteration-0448')
def f32(n):return struct.unpack('<f',struct.pack('<f',n))[0]
def compare(w):
    rows=json.loads((w/'original.json').read_bytes())
    lines=(w/'plain.txt').read_text().splitlines()
    todo=iter(lines)
    probes=steps=turns=fail=0
    worst=0
    for j,(case,r) in enumerate(rows):
        calls=iter(r['calls'])
        events=r['events']
        assert r['order'][0]=='outer'
        n=0
        for e in events:
            if e[0]=='query':
                turns+=1
                for _ in range(2):
                    a,b=next(calls)
                    k,id,*v=next(todo).split()
                    assert k=='T' and int(id)==j
                    probes+=1
                    result=[f32(float(x)) for x in v]
                    err=max(abs(x-y) for x,y in zip(result,a+b))
                    if err:print('trace',j,err)
                    worst=max(worst,err)
            if e[0]!='adjacent':continue
            k,id,*v=next(todo).split()
            assert k=='S' and int(id)==j
            steps+=1;n+=1
            expected=[e[1],e[2],*e[3],*e[4],*e[5:],r['final'][1][0]]
            result=[f32(float(x)) for x in v]
            assert len(result)==len(expected)
            if result!=expected:
                fail+=1
                print('case',j,n,[(i,x,y) for i,(x,y) in enumerate(zip(expected,result)) if x!=y])
        assert r['order'][1:]==['single','pre','angles','lean','bound','state','posture','bounds','timer','adjacent']*n
        assert next(calls,None)==None
    prediction=json.loads((w/'coupled.json').read_bytes())
    assert prediction['marker_bits']==168 and prediction['baseline_bits']==106
    assert prediction['markers']==[13.25,14.25,15.25,0,0,0]
    for j,row in enumerate(prediction['rows']):
        assert row['entries'][0][2]==row['body']
        result=row['result']
        assert row['intervals']==([row['prior']]*2+[8]*3 if row['fixed'] else [20])
        assert len(row['samples'])==(6 if row['fixed'] else 2)
        assert result['ground']==2047 and result['bound']==result['steps']==(3 if row['fixed'] else 1)
        assert result['angles']==len(row['intervals'])
        assert row['entries'][-1][-1]==len(row['samples'])
        samples=iter(row['samples'])
        n=0
        for index,entry in enumerate(row['entries']):
            if entry[0]!='0x30006470':continue
            post=row['entries'][index+1]
            if entry[1]:
                turns+=1
                for _ in range(2):
                    a,b=next(samples)
                    k,id,*v=next(todo).split()
                    assert k=='T' and int(id)==j+100
                    probes+=1
                    err=max(abs(f32(float(x))-y) for x,y in zip(v,a+b))
                    if err:print('cg trace',j,err)
                    worst=max(worst,err)
            k,id,*v=next(todo).split()
            assert int(id)==j+100
            data=[f32(float(x)) for x in v]
            if post[0]=='0x30006710':
                assert k=='P' and data==[n,entry[2],post[3],entry[5]],(j,data,entry,post)
            else:
                assert k=='S' and post[0]=='0x300079b9'
                assert [data[1],data[9]]==[entry[2],post[3]],(j,data,entry,post)
                steps+=1
            n+=1
        assert data[0]==result['time'] and data[5:8]==result['before_view'] and data[9]==result['lean']
        assert next(samples,None)==None
    assert next(todo,None)==None
    print(len(rows),turns,probes,steps,worst,fail)
    assert not fail and not worst
compare(w)
