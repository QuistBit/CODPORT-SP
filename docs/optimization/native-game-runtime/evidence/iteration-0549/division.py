from pathlib import Path
w=Path('build/native-game-runtime/iteration-0549')
src=(w/'original.py').read_text(encoding="utf-8-sig")
assert src.count('values=set()')==1
exec(src.split('values=set()')[0])
assert get(0x467640+4*0x4c)==0x4662a8
def quotient(value,divisor,as_real):
    put(slot,bits(value),4,0,0,0xabad1dea,5)
    put(code,0x4c31);put(frame+12,code)
    m.reg_write(SP,stack);m.reg_write(BP,frame);m.reg_write(SI,slot)
    m.emu_start(0x463887,0x4657b5,count=200)
    assert reg(PC)==0x4657b5 and get(slot+4)==5 and signed(get(slot))==int(value)
    assert get(frame+12)==code+1
    put(slot+8,bits(divisor) if as_real else divisor,4 if as_real else 5)
    m.reg_write(SI,slot+8)
    stop=0x466333 if as_real else 0x4662d6
    m.emu_start(0x463887,stop,count=200)
    assert reg(PC)==stop and reg(SI)==slot and get(slot+16)==0xabad1dea
    assert get(frame+12)==code+2
    assert get(slot+4)==(4 if as_real else 5)
    expected=int(value)/divisor
    if as_real:assert get(slot)==bits(expected)
    else:assert signed(get(slot))==int(expected)
    return get(slot)
reference=json.loads((w/'ORIGINAL.json').read_bytes())
data=(w/'numeric.bin').read_bytes()
assert reference['records']['sha256']==sha(data)
out=bytearray()
different=0
for tag,b,val in struct.iter_unpack('<IIi',data):
    if tag!=4:continue
    q=as_float(b)
    integer=quotient(q,24,False)
    real=quotient(q,24,True)
    out+=struct.pack('<II',integer,real)
    different+=int(signed(integer)!=as_float(real))
assert len(out)==reference['floats']*8 and different
raw=(json.dumps(dict(cases=reference['records'],opcode=0x4c,divisor=24,controls='0x27f',different=different,
    pairs=len(out)//8,outputs=sha(out),scope='Original numeric cast then division in the same VM value slot with immediate int or float right operand. No full compiler claim.'),indent=2,sort_keys=True)+'\n').encode()
(w/'DIVISION.json').write_bytes(raw)
print(sha(raw),different)
