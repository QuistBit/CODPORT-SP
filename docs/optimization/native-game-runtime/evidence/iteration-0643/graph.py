"""Continue the exact solver boundary on deliberately small, controlled graphs."""
from pathlib import Path
import hashlib
s=Path(__file__).with_name('source.py').read_text('utf-8-sig').rstrip()
assert hashlib.sha256(s.encode()).hexdigest()=='21f91d5174d22cf60eab1e188a3ecfbe32cd0dd302ddcefd9f3dac256001f20c'
def change(key,value):
    global s
    assert s.count(key)==1
    s=s.replace(key,value)
change('active=1,lookup="none"','active=1,lookup="both",graph="direct",threshold=0.,until=0')
change("    m.mem_map(base,len(image))","    m.reg_write(unicorn.x86_const.UC_X86_REG_FPCW,0x027f)\n    m.mem_map(base,len(image))")
change("imports={0x200e9970:", "imports={0x200a4834:'trace',0x200e9970:")
change("        if op=='node_arg':","""        if op=='trace':
            row.update(service=arg(1),mask=arg(8),skip=arg(7))
            assert arg(1)==51 and arg(8)==0x820011 and arg(7)==2047,row
            row.update(start=vec(arg(3)),mins=vec(arg(4)),maxs=vec(arg(5)),end=vec(arg(6)),fraction=1)
            p=arg(2)
            m.mem_write(p,bytes(48));f(p,1.,*row['end']);half(p+40,2047)
            ret()
        elif op=='node_arg':""")
change('    dispatch={}',"""    assert graph in ('empty','direct','blocked','bend')
    f(actor+0x754,threshold);put(actor+0x748,until)
    for j in range(3):
        key=nodeBase+j*116
        address=0x70054000+j*64
        targets=([[] for _ in range(3)] if graph=='empty' else
                 [[1],[2],[]] if graph=='bend' else [[2],[],[]])
        put(key+0x58,address);half(key+0x20,len(targets[j]))
        for k,dst in enumerate(targets[j]):
            teams=[0]*4
            if graph=='blocked':teams[team]=1
            a,b0=(world,turn1,turn2)[j],(world,turn1,turn2)[dst]
            cost=sum((x-y)**2 for x,y in zip(a,b0))**.5
            m.mem_write(address+k*12,struct.pack('<H2x4Bf',dst,*teams,cost))
    dispatch={}""")
change("0x200548c0:'locomotion',","0x200548c0:'locomotion',0x2005fa70:'build',0x20053500:'classify',0x200548c7:'classified',")
change("        if op==stop_after or op in ('motion','alternate','tail','step','locomotion','search','search_with_avoidance'):","""        elif op=='build':
            current=nodeBase+2*116
            parents=[]
            for j in range(3):
                assert nodeBase<=current<nodeBase+3*116 and not (current-nodeBase)%116
                parents.append((current-nodeBase)//116)
                if current==nodeBase:break
                current=get(current+0x68)
            row['chain']=parents[::-1]
            assert row['chain']==([0,1,2] if graph=='bend' else [0,2])
        elif op=='locomotion':
            row.update(target=vec(actor+0x700),threshold=threshold,until=get(actor+0x748),far=arg(1),kind=reg(AX))
            assert row['path']>0 and reg(DI)==actor
        elif op=='classify':
            assert arg(1)==actor and arg(2)==1
        elif op=='classified':row.update(result=reg(AX))
        if op==stop_after or op in ('motion','alternate','tail','step','search_with_avoidance'):""")
change('lookup=lookup,active=active,trace=trace','lookup=lookup,active=active,graph=graph,threshold=threshold,until=until,trace=trace')
exec(compile(s,'source.py','exec'))
