"""Vary only Actor +2A4 at the real method entry. This is not a death simulation."""
from pathlib import Path
src=Path('docs/optimization/native-game-runtime/evidence/iteration-0398/recovery.py')
exec(src.read_text(encoding="utf-8").split('\np=Blocked(raw)')[0])
w=Path('build/native-game-runtime/iteration-0399')
samples=[]
for fixture in (Probe,Blocked):
    class State(fixture):
        def invoke(self,ip):
            assert ip==0x200696e0
            self.put(a+0x2a4,self.cell)
            super().invoke(ip)
    for cell in (1,0):
        p=State(raw)
        p.nodes=[(5,6,12)]
        p.cell=cell
        p.run(4,(2,-1,3),0,2046)
        result=bytearray(p.cpu.mem_read(a+0x26c,264))
        assert p.get(a+0x2a4)==cell
        result[0x38:0x3c]=bytes(4)
        sample=dict(cell=cell,events=p.events,result=p.result,
            position=p.vector(p.entity+0xe0),trace_count=len(p.traces),
            trace_hash=hashlib.sha256(b''.join(p.traces)).hexdigest(),
            masked_physics_hash=hashlib.sha256(result).hexdigest())
        print(sample)
        samples.append(sample)
    assert dict(samples[-2],cell=0)==samples[-1]
(w/'CELL.json').write_bytes((json.dumps(dict(game=ref['GAME_SHA256'],controlled='Actor +2A4, delta, collision, graph, DObj sink',samples=samples),indent=2)+'\n').encode())
