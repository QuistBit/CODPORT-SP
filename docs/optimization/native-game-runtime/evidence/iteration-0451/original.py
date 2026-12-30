from pathlib import Path
w451=Path('build/native-game-runtime/iteration-0451')
root=Path('docs/optimization/native-game-runtime/evidence')
src=(root/'iteration-0450/provider.py').read_text(encoding="utf-8-sig")
exec(src.split('for mode in (1,5):')[0])
assert driver.count('bytes([80,41,20])')==1
exec(driver[driver.index('def step('):].replace('bytes([80,41,20])','bytes(axes)').replace('put(E+0x13c,0x200c011)','put(E+0x13c,mask)'))
assert [word(p) for p in (0x2009a1d8,0x30059d78)]==[0x3a83126f]*2
assert [vec(p)[0] for p in (0x2009a1b0,0x30059d20)]==[180,180]
boundary={G+0x832c:'timer',C+0x79db:'timer',G+0xd590:'enter',C+0xca50:'enter',G+0x835d:'leave',C+0x7a0c:'leave'}
def read():
    return (bytes(cpu.mem_read(P,0x46c)),bytes(cpu.mem_read(M,0x120)))
def delta(before,after):
    return [[area,hex(j),int.from_bytes(a[j:j+4],'little'),int.from_bytes(b[j:j+4],'little')] for area,a,b in zip(('ps','move'),before,after) for j in range(0,len(a),4) if a[j:j+4]!=b[j:j+4]]
inside=False
def store_obs(_,access,addr,size,val,unused):
    if inside:
        region,offset=('ps',addr-P) if addr<M else ('move',addr-M)
        slices[-1]['writes'].append([region,hex(offset),size,val])
for start,length in ((P,0x46c),(M,0x120)):
    cpu.hook_add(u.UC_HOOK_MEM_WRITE,store_obs,begin=start,end=start+length-1)
def watch(_,ip,size,unused):
    global before,timed,inside
    if not recording:return
    loc=boundary[ip]
    if loc=='timer':
        timed=read()
        return
    if loc=='enter':
        inside=True
        before=read()
        evt=word(P+0x74)
        slices.append(dict(writes=[],seconds=vec(0x20127044 if base==G else 0x300d0524)[0],time=word(P),flags=word(P+12),timer=word(P+16),axes=list(cpu.mem_read(M+24,3)),buttons=word(M+8)&65535,
            eye=[word(P+0xbc),vec(P+0xc0)[0],word(P+0xc4),word(P+0xc8),word(P+0xcc)],events=evt,
            event=word(P+0x78+4*((evt-1)&3)) if evt else 0,ground=word(P+0x54),lean=vec(P+0x40)[0],view=vec(P+0xb0),
            top=vec(M+0xf4)[2],timed=delta(timed,before)))
    else:
        inside=False
        slices[-1]['adjacent']=delta(before,read())
for a in boundary:cpu.hook_add(u.UC_HOOK_CODE,watch,begin=a,end=a)
def run(module,mode=1,flags=0,buttons=0,span=50,fixed=0,timer=20,seed=0,eye=None,axes_in=(80,41,20)):
    global slices,recording,axes
    recording=False
    axes=(80,41,20)
    setup(module,mode)
    for va in (0x201270cc,0x300d05ac):put(va,85)
    for va in (0x20126a8c,0x300cff6c):put(va,1)
    put(P+16,timer)
    if seed:
        assert mode==1
        put(P+0xa8,seed)
    put(P+0x54,8)
    put(P+0x74,0)
    floats(P+0x40,0)
    floats(P+0x350,0,0,0)
    if eye is not None:
        assert mode==5
        floats(P+0xc0,eye)
    if flags&3:
        height=11 if flags&1 else 40
        floats(P+0xc0,height);put(P+0xbc,height);put(P+0xc8,height)
    floats(P+0x3bc,9,10,11)
    slices=[]
    recording=True
    # Match the input producer: a stance consumes the vertical axis.
    axes=tuple(x&255 for x in (*axes_in[:2],0 if buttons&0xc000 else axes_in[2]))
    out,seen=step(module,1050+span,angles=(8192,15872,0),flags=flags,buttons=buttons,fixed=fixed)
    assert [k for k,v in seen]==['outer']+['single','pre','angles','lean','bound','state','posture','bounds','timer','adjacent']*len(slices)
    assert all('adjacent' in row for row in slices)
    return dict(slices=slices,final=out,probes=len(calls))
cases=dict(plain={},past=dict(span=-1),same=dict(span=0),crouch=dict(buttons=0x8000,fixed=8),refused=dict(buttons=0x4000,fixed=8),
    prior=dict(flags=2,buttons=0x4000,span=135),hold=dict(flags=0x4002,buttons=0x5000,fixed=8),
    backwards=dict(axes_in=(-80,0,20),span=133),carry=dict(flags=8,buttons=0,span=135),
    load=dict(flags=0x10000,span=1400,fixed=17,timer=50),long=dict(span=1200,timer=75),expired=dict(flags=0x200,span=106,timer=66),
    dead=dict(mode=5,buttons=0x8000,span=141),dead_held=dict(mode=5,flags=0x4000,buttons=0x4000,fixed=8),
    turn=dict(flags=1,buttons=0x1000,fixed=8),live_mark=dict(seed=1,fixed=17),
    falling=dict(mode=5,span=247,fixed=33),rising=dict(mode=5,eye=2,span=43,fixed=9),
    maximum=dict(mode=5,eye=60,span=401,fixed=200))
runs=[]
for name,opts in cases.items():
    a=run(G,**opts);b=run(C,**opts)
    assert a==b,(name,a['slices'][:1],b['slices'][:1])
    loc='0xa0' if opts.get('mode')==5 else '0xa8'
    for k,item in enumerate(a['slices']):
        assert item['writes']==[['ps',loc,4,0]],(name,item)
        assert item['adjacent']==([['ps',loc,1,0]] if opts.get('seed') and not k else []),(name,item)
        assert all(delta[1] in ('0x10','0xc') for delta in item['timed'])
    print(name,len(a['slices']),a['slices'][0]['adjacent'] if a['slices'] else [])
    runs.append(dict(name=name,inputs=opts,**a))
(w451/'original.json').write_bytes((json.dumps(runs,separators=(',',':'))+'\n').encode())
