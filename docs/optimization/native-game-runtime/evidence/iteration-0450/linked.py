from pathlib import Path
src=(Path(__file__).parent/'provider.py').read_text(encoding="utf-8-sig")
exec(src.split('for mode in (1,5):')[0])
def linked(module,mode,lean,prior,buttons,fixed,yaw=23):
    global calls,flow
    setup(module,mode)
    for va in (0x201270cc,0x300d05ac):put(va,85)
    for va in (0x20126a8c,0x300cff6c):put(va,1)
    if mode==5:floats(P+0xb4,yaw)
    if prior:
        floats(P+0xc0,11);put(P+0xbc,11);put(P+0xc8,11)
    floats(P+0x40,lean)
    floats(P+0x350,0,0,0)
    floats(P+0x3bc,9,10,11)
    put(P+0x54,8)
    before=[word(P+0xbc),vec(P+0xc0)[0],word(P+0xc8),word(P+0xcc),word(P+0xd0),*vec(P+0xb0),word(P+16),word(P+0x4c)]
    out,seen=step(module,1100,angles=(8192,15872,0),flags=prior,buttons=buttons,fixed=fixed)
    assert flow==([51,"server","world","clip"] if base==G else [41,"client","world","clip"])*len(calls)
    return dict(before=before,calls=calls,events=[k for k,v in seen],state=out,local=vec(P+0x3bc))
rows=[]
for params in [(1,0,1,0x1000,0),(1,0,1,0x1000,8),(1,0,0,0x4000,0),(5,.8,0,0,0),(5,.8,0,0,8)]+[(5,lean,0,0,0,yaw) for lean in (.8,-.8) for yaw in (-173,-95,-39,0,43,78,139,256)]:
    a=linked(G,*params)
    b=linked(C,*params)
    assert a==b,(a,b)
    n=7 if params[4] else 1
    assert a['events']==['outer']+['single','pre','angles','lean','bound','state','posture','bounds','timer','adjacent']*n
    expected=[(6,0x810011)]*2 if params[2] else [(8,0x281c011)]*n if params[0]==5 else []
    assert [(hi[0],mask) for _,lo,hi,_,mask in a['calls']]==expected
    if len(params)==5:print(params,a['before'],a['state']['flags'],a['state']['view'],a['state']['delta'],[c[0][2] for c in a['calls']])
    rows.append(dict(params=params,**a))
(w/'linked.json').write_bytes((json.dumps(rows,separators=(',',':'))+'\n').encode())
