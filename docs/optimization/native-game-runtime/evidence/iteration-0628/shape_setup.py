from pathlib import Path
import hashlib,json
w=Path('build/native-game-runtime/iteration-0628')
where=Path(__file__).parent
def seal(b):
    return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def put(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
def part(s,start):
    p=s.index(start)
    return s[p:s.index('\n}',p+1)+2]+'\n'
inputs={}
def code(f):
    b=(w/'candidate-src/src'/f).read_bytes()
    inputs['src/'+f]=seal(b)
    return b.decode('utf-8-sig').replace('\r\n','\n')
def rows(s,*ranges):
    r=s.splitlines()
    return ''.join('\n'.join(r[a-1:b])+'\n'for a,b in ranges)
put('contact.inc',(part(code('server/sv_world.c'),'clipHandle_t SV_ClipHandleForEntity(')+
                  part(code('server/sv_game.c'),'qboolean    SV_EntityContact(')).encode())
s=code('qcommon/cm_load.c')
v=code('qcommon/cm_v59.c')
put('state.inc',(rows(v,(6,8),(10,12),(16,49),(92,99),(113,181))+
                v[v.index('void CM_LoadV59InlineBrushes(void) {'):]+
                part(s,'cmodel_t    *CM_ClipHandleToModel(')+
                part(s,'clipHandle_t    CM_InlineModel(')).encode())
put('shape-inputs.json',(json.dumps(inputs,indent=2,sort_keys=True)+'\n').encode())
put('trigger-state.inc',(rows(v,(6,8),(11,12),(16,49),(92,99),(113,181))+
                part(s,'cmodel_t    *CM_ClipHandleToModel(')+
                part(s,'clipHandle_t    CM_InlineModel(')).encode())
