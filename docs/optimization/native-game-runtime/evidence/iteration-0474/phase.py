from pathlib import Path
src=(Path(__file__).parent/'original.py').read_text(encoding='utf-8-sig').split('    for t in times:')[0]
src=src.replace('    for pc in points:hook(pc,observe)',"""    points.update({0x2001f0c0:'frame',0x2001ef10:'slot',0x2001e8f0:'due',0x2001f8a0:'published',0x2001f2be:'queue',0x2001f801:'stage7',0x2001f090:'advance',0x2001f2c4:'drained'})
    for pc in points:hook(pc,observe)""")
src=src.replace('        if op==112:',"""        if op==123:
            assert arg(2)==144 and arg(3)==bits(.05)
            calls.append('prepare')
        elif op==146:
            calls.append('service146')
        elif op==6:
            row['services']+=1
        elif op==112:""")
src=src.replace("            calls.append('step')","""            calls.append('step')
            if label=='partial' and arg(0)==0x2001f418 and 'partial' not in calls:
                calls.append('partial')
                ret(1);return""")
exec(src+'''
    assert get(0x200a5980)==0x2004e500 and get(0x8d88d0+0x1b8)==0x46ad90
    put(0x200e9ab8,0x46ad90)
    put(0x202944ac,0xffffffff)
    put(0x202db254,1)
    put(0x202db22c,145)
    put(0x202dc160,6)
    put(0x202dc168,144)
    put(ent+0x1a4,17000,2)
    m.mem_write(ent,bytes([11]))
    calls=[]
    row=dict(label=label,services=0,calls=calls,initial=[],refresh=[],physics=[],areas=[],links=[])
    def frame():
        m.reg_write(SP,stack);put(stack,end,1,0)
        m.emu_start(0x2001f0c0,end,count=1000000)
        return m.reg_read(PC)
    stop=frame()
    assert stop==end and get(0x202dc160)==7
    assert get(ent+0x140)==1 and get(ent+0x1a4)==17050 and get(ent+0x14)==1
    assert vec(ent+0x20,3)==vec(ent+0xe0,3) and 'scheduler' not in calls
    row['stage7']=dict(origin=vec(ent+0x20,3),next=get(ent+0x1a4),frame=get(ent+0x140))
    if label=='revisit':
        # Isolate the same-slot guard from the due-time test.
        before=len(calls)
        m.reg_write(AX,ent)
        run(0x2001ef10)
        assert calls[before:]==['slot']
    run(0x2001f090)
    assert get(0x202db258)==17050 and get(0x202dc160)==0
    stop=frame()
    assert stop==0x2004d4d0 and get(0x202dc160)==6 and get(ent+0x140)==2
    assert not get(ent+0x1a4) and get(sent+4)==4
    row['at_convert']=snap()
    row['counts']={k:len(row.pop(k)) for k in ('initial','physics','refresh','areas')}
    results.append(row)
    print(label,calls[calls.index('advance'):])
''')
for key in ('wake','cancel','partial','revisit'):trial(key)
(out/'PHASE.json').write_bytes((json.dumps(dict(game=sha(game),fixed_engine=sha(image),prior_engine=sha(prior),cases=results),indent=1)+'\n').encode())
