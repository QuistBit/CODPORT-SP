from pathlib import Path
src=(Path(__file__).parent/'sort.py').read_text(encoding="utf-8-sig")
exec(src.split('sorted_sets={')[0])
import zipfile,re
site=(Path(__file__).parent/'sites.py').read_text(encoding="utf-8-sig")
exec(site[site.index('def ents('):site.index('ev=Path(')])
# Same isolated per-thread C locale service as E0468. Conversion stays in GAME.
locale=get(0x2009f0bc)
assert get(locale+0x28)==1
put(heap+0x864,locale)
m.hook_add(UC_HOOK_CODE,lambda *_:ret(heap+0x800),begin=0x20076ccd,end=0x20076ccd)
r=heap+0x10000
def field(seq):
 m.mem_write(r,bytes(116))
 put(0x202db270,len(seq))
 for i,(key,value) in enumerate(seq):
    p=source+256*i
    assert len(key)+1<64 and len(value)+1<128
    m.mem_write(p,key.encode()+b'\0');m.mem_write(p+64,value.encode()+b'\0')
    put(0x202db274+8*i,p,p+64)
 m.reg_write(AX,r)
 m.reg_write(UC_X86_REG_FPCW,0x27f)
 go(0x2006d990)
 return get(r+0x48)
out={'game':sha(game),'field':{},'levels':{},'tokens':{}}
for k,series in {
 'absent':[],'empty':[('radius','')],'integer':[('radius','4')],'decimal':[('radius','408.167664')],
 'upper':[('RADIUS','9')],'repeat':[('radius','4'),('radius','9')],'negative':[('radius','-2.125')],
 'prefix':[('radius','12abc')],'letter':[('radius','e9')],'D':[('radius','2D3')],'plus':[('radius',' +3.25 ')],
 'tiny':[('radius','1e-45')],'negative_zero':[('radius','-0')],'hex':[('radius','0x1b')],'exponent':[('radius','-1.1e2')]
 }.items():
    bits=field(series);out['field'][k]=bits
    print(k,hex(bits))
tokens=[];raw=bytearray()
with zipfile.ZipFile(Path(sys.argv[2])/'pak4.pk3') as z:
 for name,s in sites['levels'].items():
    b=z.read(f'maps/{name}.bsp')
    assert sig(b)==s['source']
    nodes=[r for r in ents(b) if r['classname'].startswith('node_')]
    records=(w/(name+'.bin')).read_bytes()
    assert len(nodes)==s['nodes'] and sig(records)==s['records']
    counts=[0,0,0]
    for j,row in enumerate(nodes):
        if 'radius' in row:
            v=row['radius'];assert 0<len(v)<64
            bits=field([('radius',v)])
            tokens.append(v)
            raw+=struct.pack('<64sI',v.encode('ascii'),bits)
            counts[0]+=1
            if not bits:counts[1]+=1
        else:bits=out['field']['absent']
        if bits!=struct.unpack_from('<I',records,116*j+0x48)[0]:counts[2]+=1
    assert counts[0]==s['radii']
    out['levels'][name]=counts;print(name,counts)
out['tokens']=dict(count=len(tokens),unique=len(set(tokens)),size=max(map(len,tokens)),data=sig(raw))
(w/'radii.bin').write_bytes(raw)
save('RADII.json',out)
print(out['tokens'])
