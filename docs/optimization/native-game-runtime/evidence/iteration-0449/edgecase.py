from pathlib import Path
import json
w=Path('build/native-game-runtime/iteration-0449')
def save(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data
    else:(w/name).write_bytes(data)
lines=[]
for j,(case,row) in enumerate(json.loads((w/'edge.json').read_bytes())):
    assert case==dict(yaw=case['yaw'],moving=0,limit=85,auto=1)
    args=[j,case['yaw'],0,.5,.5,0,0,1,0,50,0,1,8,85,-1]
    lines.append('one('+','.join(map(str,args))+');')
save('edge_cases.inc',('\n'.join(lines)+'\n').encode())
save('edge_probe.c',(w/'probe.c').read_bytes().replace(b'turn_cases.inc',b'edge_cases.inc'))
if __name__=='verify':
    check=Path('docs/optimization/native-game-runtime/evidence/iteration-0448/compare.py').read_text(encoding="utf-8-sig")
    check=check[:check.index('    prediction=json.loads')]+check[check.index('    assert next(todo,None)==None'):]
    exec(check.replace('iteration-0448','iteration-0449').replace("w/'original.json'","w/'edge.json'").replace("w/'plain.txt'","w/'edge.txt'"))
