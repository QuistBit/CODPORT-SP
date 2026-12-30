from pathlib import Path
w=Path('build/native-game-runtime/iteration-0445')
s=w/'candidate-src/src'
g=(s/'game/g_save.c').read_bytes()
m=(s/'qcommon/msg.c').read_bytes()
def piece(data,start,end):
    a=data.index(start)
    return data[a:data.index(end,a)]
def body(data,start):return piece(data,start,b'\n}')+b'\n}'
def emit(name,pieces):
    data=b'\n'.join(pieces)+b'\n'
    if __name__=='verify':assert (w/name).read_bytes()==data
    else:(w/name).write_bytes(data)
emit('msg.inc',[
    piece(m,b'static huffman_t msgHuff;',b'void MSG_WriteByte('),
    body(m,b'void MSG_WriteShort('),body(m,b'void MSG_WriteLong('),
    piece(m,b'int MSG_ReadChar(',b'float MSG_ReadFloat('),
    piece(m,b'extern cvar_t *cl_shownet;',b'void MSG_WriteDelta('),
    m[m.rindex(b'typedef struct {',0,m.index(b'} netField_t;')):m.index(b'} netField_t;')+len(b'} netField_t;')],
    *[x for x in m.splitlines() if x.startswith(b'#define FLOAT_INT_')],
    piece(m,b'#define PSF(',b'void MSG_initHuffman() {'),body(m,b'void MSG_initHuffman() {')])
import json,hashlib
ref=json.loads(Path('docs/optimization/native-game-runtime/evidence/iteration-0444/BUILD_INPUTS.json').read_bytes())['exact_inputs']
for name in ['bg_cod1_link_cmd.h','bg_cod1_link_stance.h','bg_cod1_posture_state.h','mode.inc']:
    data=(w.parent/'iteration-0444'/name).read_bytes()
    assert hashlib.sha256(data).hexdigest()==ref[name]['sha256']
    if name=='mode.inc':
        code=(s/'game/g_cod1_player_lifetime.inc').read_bytes()
        assert piece(code,b'enum { C1LINK_FREE',b'static int Cod1LinkTailMode')==data
    if __name__=='verify':assert (w/name).read_bytes()==data
    else:(w/name).write_bytes(data)
