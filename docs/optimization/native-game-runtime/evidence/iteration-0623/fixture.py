from pathlib import Path
import hashlib,json
w=Path('build/native-game-runtime/iteration-0623')
where=Path(__file__).parent
d=Path('docs/optimization/native-game-runtime/evidence/iteration-0622')
def seal(b):
    return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def previous(name):
    b=(d/name).read_bytes().replace(b'\r\n',b'\n')
    assert seal(b)==json.loads((d/'MANIFEST.json').read_bytes())['files'][name]
    return b.decode()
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
s=code('server/sv_game.c')
m=code('game/q_math.c')
put('entry.inc',(part(s,'sharedEntity_t *SV_GentityNum( int num ) {')+
                  part(s,'sharedEntity_t *SV_GEntityForSvEntity( svEntity_t *svEnt ) {')+
                  part(code('game/q_shared.c'),'int Q_islower(')+
                  part(code('game/q_shared.c'),'int Q_stricmpn(')+
                  part(m,'int VectorCompare( const vec3_t v1, const vec3_t v2 ) {')).encode())
values=previous('point.c').split('typedef struct { int previous;')[0]
put('geometry.inc',values.encode())
put('world_model.py',previous('world_model.py').encode())
def excerpt(f,*ranges):
    rows=code('server/'+f).splitlines()
    return ''.join('\n'.join(rows[a-1:b])+'\n' for a,b in ranges)
body=excerpt('sv_world.c',(31,35),(87,98))
body+=excerpt('sv_cod1_spatial.inc',(4,18),(23,31),(42,156),(180,191))
body+=excerpt('sv_cod1_dobj.inc',(5,6),(9,17),(20,21),(23,58),(237,277),(348,348),(350,380))
body+=part(code('server/sv_cod1_dobj_query.inc'),'static int CD_QueryResourcesValid(')
body+=excerpt('sv_cod1_actor_model_apply.inc',(73,80))
put('owner.inc',body.encode())
put('inputs.json',(json.dumps(inputs,indent=2,sort_keys=True)+'\n').encode())
