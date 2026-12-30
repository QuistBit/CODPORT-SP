from pathlib import Path
w=Path('build/native-game-runtime/iteration-0449')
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
a=g.index(b'} ignoreField_t;')
emit('records.inc',[
    piece(g,b'static int ver;',b'} saveField_t;')+b'} saveField_t;',
    g[g.rindex(b'typedef struct {',0,a):a+len(b'} ignoreField_t;')],
    piece(g,b'static saveField_t gclientFields[]',b'static saveField_t castStateFields'),
    piece(g,b'static ignoreField_t gclientIgnoreFields[]',b'static ignoreField_t castStateIgnoreFields'),
    piece(g,b'#define SAVE_ENCODE_COUNT_BYTES',b'void WriteClient('),
    b'static void restore(fileHandle_t f,saveField_t *field,byte *base){int index;byte *p=base+field->ofs;switch(field->type){',
    piece(g[g.index(b'void ReadField('):],b'case F_ENTITY:',b'case F_CLIENT:'),
    b'default:abort();}}',
    piece(g,b'void ReadClient(',b'// make sure they face the right way')+b'}'])

p=(s/'game/bg_pmove.c').read_bytes()
t=(s/'game/bg_misc.c').read_bytes()
emit('move.inc',[body(t,b'void BG_AddPredictableEventToPlayerstate( int newEvent,'), body(p,b'static void PM_CheckDuck( void ) {')])
import json
lines=[]
for j,row in enumerate(json.loads((w/'original.json').read_bytes())):
    lines.append('beginSeries('+','.join(map(str,[j,*row['params']]))+');')
    for k,item in enumerate(row['steps']):
        lines.append('step('+','.join(map(str,[k,item['want'],item['yaw'],item['pitch'],*item['normal']]))+');')
emit('cases.inc',['\n'.join(lines).encode()])
