from pathlib import Path
w=Path('build/native-game-runtime/iteration-0449')
import json
settings=json.loads((w/'settings.json').read_bytes())
prior=Path('docs/optimization/native-game-runtime/evidence/iteration-0448/original.py')
src=prior.read_text(encoding="utf-8-sig").split('cases=[')[0]
exec(src)
w=Path('build/native-game-runtime/iteration-0449')
assert settings['game'][0][2:] == ['bg_prone_yawcap','85',512]
assert settings['game'][1][2:] == ['bg_prone_softyawedge','1',512]
assert [r[2:] for r in settings['cgame']]==[r[2:] for r in settings['game']]
rows=[]
for y in [8192,14563,14564,15473,15474,16384,50973,50972,50063,50062,49152]:
    case=dict(yaw=y,moving=0,limit=int(settings['game'][0][3]),auto=int(settings['game'][1][3]))
    a=run(G,**case);b=run(C,**case)
    assert a==b
    rows.append([case,a])
    print(y,len(a['calls']),a['final'][0][1],a['final'][1][1])
(w/'edge.json').write_bytes((json.dumps(rows,separators=(',',':'))+'\n').encode())
