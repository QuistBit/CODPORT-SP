from pathlib import Path
w=Path('build/native-game-runtime/iteration-0449')
driver=Path('docs/optimization/native-game-runtime/evidence/iteration-0442/original.py')
exec(driver.read_text(encoding="utf-8-sig").split('for both,expected')[0])
import re
def table(path,base,fields):
    data=Path(path).read_bytes()
    out=[]
    def label(address):return bytes(cpu.mem_read(address,32)).split(b'\0')[0].decode('ascii')
    for f in fields:
        loc,=[x.start() for x in re.finditer(re.escape(struct.pack('<I',f-12)),data)]
        row=base+loc
        assert word(row)+12==f
        out.append([hex(row),hex(f),label(word(row+4)),label(word(row+8)),word(row+12)])
    return out
a=table(sys.argv[1],G,[0x201270cc,0x20126a8c])
b=table(sys.argv[2],C,[0x300d05ac,0x300cff6c])
print(a,b)
assert [r[2:] for r in a]==[r[2:] for r in b]
(w/'settings.json').write_bytes((json.dumps(dict(game=a,cgame=b),indent=2)+'\n').encode())
