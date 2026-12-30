from pathlib import Path
w=Path('build/native-game-runtime/iteration-0405')
s=w/'candidate-src/src/server'
g=s.parent/'game'
def body(p,pattern):
    data=p.read_bytes()
    start=data.index(pattern.encode())
    return data[start:data.index(b'\n}',start)+2]+b'\n'
(w/'spatial.inc').write_bytes((s/'sv_cod1_spatial.inc').read_bytes().split(b'static int CS_Contents(')[0])
(w/'basic.inc').write_bytes(body(g/'q_math.c','int VectorCompare(')+b''.join(
    body(g/'q_shared.c',name) for name in ['int Q_islower(', 'int Q_stricmpn(', 'int Q_stricmp(']))
