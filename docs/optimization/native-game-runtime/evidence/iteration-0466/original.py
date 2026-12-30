"""E0468. Supplied GAME loader with synthetic file services."""
from pathlib import Path
import hashlib,json,sys
ev=Path('docs/optimization/native-game-runtime/evidence')
p=ev/'iteration-0461/original.py'
src=p.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(src).hexdigest()==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][p.name]['sha256']
exec(src.decode().split('def load_table():')[0])
out=Path('build/native-game-runtime/iteration-0466')
ref=prior('iteration-0461','REFERENCE.json')
assert hashlib.sha256(raw).hexdigest()==ref['game']
name=z(0x20096620)
header=z(0x20096614).encode()
assert name=='info/ai_lochit_dmgtable' and header==b'LOCDMGTABLE'
names=[z(u(image,0xa5aa0+4*j)) for j in range(19)]
assert len(set(names))==19 and names[2]=='head'
def digest(b):return hashlib.sha256(b).hexdigest()
matches=[]
for f in sorted((game.parent/'main').glob('*.pk3')):
    with zipfile.ZipFile(f) as a:
        for path in a.namelist():
            if path.lower()==name:matches.append((f.name,a.read(path)))
assert [e[0] for e in matches]==['pak5.pk3']
real=matches[0][1]
assert digest(real)==ref['table']['sha256']
assert not (game.parent/'main'/name).exists()
def words():
    return list(struct.unpack('<19I',m.mem_read(0x20127e40,76)))
def run(label,data):
    global m
    m=Uc(UC_ARCH_X86,UC_MODE_32)
    m.mem_map(base,len(image));m.mem_write(base,bytes(image));m.mem_map(0x70000000,0x20000)
    m.reg_write(CW,0x27f)
    ints(0x200e9a94,trap);ints(0x200a4834,trap+4)
    m.mem_write(trap,b'\xc3'*5)
    ints(0x20127e40,*([0x40400000]*19))
    # Synthetic thread slot referencing the supplied module's static C locale.
    locale=get(0x2009f0bc)
    assert base<=locale<base+len(image) and get(locale+0x28)==1
    ints(trap+0x864,locale)
    registers=[];ops=[];errors=[];conversions=[]
    def text(a):return bytes(m.mem_read(a,64)).split(b'\0')[0].decode('ascii')
    def edge(m,pc,size,_):
        s=m.reg_read(SP)
        def arg(k):return get(s+k*4+4)
        result=0
        if pc==0x20076ccd:result=trap+0x800
        elif pc==trap:
            assert arg(1)==1 and not ops
            registers.append(text(arg(0)));result=200+len(registers)
        elif pc==trap+4:
            if arg(0)==21:
                assert text(arg(1))==name and arg(3)==0 and not ops and registers==names
                assert words()==[0x3f800000]*18+[0]
                ops.append('open')
                ints(arg(2),17 if data is not None else 0)
                result=len(data) if data is not None else -1
            elif arg(0)==22:
                assert arg(3)==17
                off=sum(x for x in ops if isinstance(x,int))
                result=arg(2)
                ops.append(result)
                assert off+result<=len(data)
                if result:m.mem_write(arg(1),data[off:off+result])
            else:
                assert arg(0)==37 and arg(1)==17
                ops.append('close')
        elif pc==0x2001e580:
            assert arg(0)==1
            errors.append(hex(get(s)-5))
            m.emu_stop();return
        elif pc==0x200750ab:
            conversions.append(get(s))
            return
        else:raise AssertionError(hex(pc))
        m.reg_write(AX,result&0xffffffff);m.reg_write(SP,s+4);m.reg_write(IP,get(s))
    for pc in (trap,trap+4,0x200750ab,0x2001e580,0x20076ccd):m.hook_add(UC_HOOK_CODE,edge,begin=pc,end=pc)
    ints(stack,stop);m.reg_write(SP,stack)
    try:m.emu_start(0x200182f0,stop,count=3000000)
    except Exception:
        print(label,hex(m.reg_read(IP)),hex(m.reg_read(SP)),hex(get(m.reg_read(SP))),ops,conversions[:3]);raise
    assert errors or (m.reg_read(IP)==stop and m.reg_read(SP)==stack+4)
    assert list(struct.unpack('<19H',m.mem_read(0x200a9358,38)))==list(range(201,220))
    result=dict(name=label,length=None if data is None else len(data),ops=ops,errors=errors,converted=len(conversions),
                words=words() if not errors else None)
    print(label,ops,errors,len(conversions),hex(words()[2]))
    return result
cases=[('resource',real),('none',None),('empty',b''),('magic',header.lower()),('header_only',header),
       ('partial',header+b'\\HEAD\\2.5\\gun\\1'),('no_leading_sep',header+b'head\\3'),
       ('duplicate',header+b'\\head\\3\\HEAD\\7'),('unknown',header+b'\\unknown\\7\\neck\\2'),
       ('missing_value',header+b'\\head'),('empty_first',header+b'\\head\\\\head\\9'),
       ('zero',header+b'\\head\\0'),('negative',header+b'\\head\\-0.25'),
       ('suffix',header+b'\\head\\1.25junk'),('text',header+b'\\head\\no'),
       ('exponent',header+b'\\head\\ +2.5e-1'),('quote',header+b'\\head\\2"'),
       ('semicolon',header+b'\\bad\\1;'),('large',header+b'a'*8192),
       ('boundary',header+b'\\head\\3\\x\\'.ljust(8191,b'a'))]
cases+=[('hex',header+b'\\head\\0x1.8p+1'),('d_exp',header+b'\\head\\2.5D1'),('null',header+b'\\head\\2\0;'),('nan',header+b'\\head\\nan'),('infinity',header+b'\\head\\inf')]
runs=[run(*c) for c in cases]
assert runs[0]['converted']==19 and runs[0]['words'][2]==0x40800000
for entry in runs:
    values=entry.pop('words')
    entry['digest']=digest(struct.pack('<19I',*values)) if values else None
    entry['slot2']=values[2] if values else None
(out/'REFERENCE.json').write_bytes((json.dumps(dict(game=ref['game'],resource=ref['table']['sha256'],registered=19,
    names=digest('\n'.join(names).encode()),cases=runs),indent=2)+'\n').encode())
with (out/'inputs.bin').open('wb') as f:
    for label,b in cases:
        f.write(struct.pack('<i',-1 if b is None else len(b)));f.write(b or b'')
