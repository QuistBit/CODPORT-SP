from pathlib import Path
import runpy,json,hashlib
where=Path(__file__).parent
ev=Path('docs/optimization/native-game-runtime/evidence')
d=ev/'iteration-0497'
w=Path('build/native-game-runtime/iteration-0498')
prev=w.parent/'iteration-0497'
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def pin(data):return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
def get(k):
    x=(d/k).read_bytes().replace(b'\r\n',b'\n')
    assert pin(x)==read(d/'MANIFEST.json')['files'][k]
    return x.decode()
def put(name,data):
    if isinstance(data,str):data=data.encode()
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
get('fixture.py')
old=runpy.run_path(str(d/'fixture.py'),run_name='verify')
once=old['once']
s=old['s']
compiled=old['compiled']
base=json.loads(get('BUILD_INPUTS.json'))
assert old['inputs']['aggregate'](compiled)==base['source']['after']
for name in ['probe.c','server.inc','history.inc','publish.inc','send.inc','frame.inc','objects.rsp','bridge.inc','admit.inc','support.inc','select.inc','filesystem.inc','consumer.inc','render.inc']:
    put(name,(prev/name).read_bytes())
put('map.c',once(text(prev/'map.c'),'fault<9;fault++','fault<=7;fault+=fault?3:4'))
cmp=once(text(prev/'compare.inc'),'static void attach(', '#include "collect.inc"\nstatic void attach(')
cmp=once(cmp,'input.version=COD1_UNMOUNTED_ACTOR_WIRE_VERSION;input.flags=1;input.config=CS_COD1_TURRET_ACTORS;',
    'input.version=COD1_SOURCE_POSE_WIRE_VERSION;input.flags=1;input.config=CS_COD1_TURRET_ACTORS+src.entity.slot-144;')
cmp=once(cmp,' Supply(input,rows);',' capture_body(&input);Supply(input,rows);')
cmp=once(cmp,'q.build.modelCount=1;', '''q.build.modelCount=3;
 strcpy(q.build.models[1].model,"xmodel/basehead_a_02");
 strcpy(q.build.models[2].model,"xmodel/gear_US_helmet_net");''')
put('compare.inc',cmp)
st=text(prev/'server.c')
st=st[:st.index(' packet=(entityState_t)')]+''' extern void SupplyWire(entityState_t*,unsigned);
 SupplyWire(&packet,input.key.slot);
'''+st[st.index(' sv.configstrings[input.config]'):]
st=once(st,' check_old(0);\n if(enabled){',' extern void CheckPoses(void);\n CheckPoses();\n check_old(0);\n if(enabled){')
st=once(st,'model.count==1','model.count==3')
st=once(st,'callbacks==3&&reads==4','callbacks==3&&(reads==8||reads==12)')
st=st.replace('character_airborne@"','character_airborne@|basehead_a_02@|gear_US_helmet_net@"').replace('character_airborne_101@"','character_airborne_101@|basehead_a_02@|gear_US_helmet_net@"')
put('server.c',st)
refs=[]
def part(file,a,z):
    k='src/cgame/cg_cod1_'+file+'.inc'
    raw=(s/k).read_bytes()
    assert pin(raw)==compiled[k]
    data=b''.join(raw.splitlines(keepends=True)[a-1:z])
    refs.append([k,a,z,pin(data)])
    return data
p='face_unmounted_actor'
put('pose.inc',b'\n'.join([part('turret_actor',10,10),part(p,1,53),part('anim_profile32',50,53),
    part('anim_profile32',55,71),part(p,55,55),b'''static int CGFA4_Walk(const cgfa4Lease_t*l,cgfa4Resource_t*r,float p,c1ab14Accumulator_t*a){abort();return 0;}
#define CGFA4_CourseClip CGFA4_Walk
#define CGFA4_Jumper(...) (abort(),0)''',part(p,284,308),part('shared_pose',162,196),b'#endif']))
put('pose.json',json.dumps(refs,indent=2)+'\n')
cl=once(get('client.c'),'static uint64_t cgfa4Revision=1;','static uint64_t cgfa4Revision;')
cl=once(cl,'static void project(', '#include "evaluate.inc"\nstatic void project(')
cl=once(cl,' CGSP_HostStep(0,-1);',' CGFA4_Reset();')
cl=once(cl,'model.count==1','model.count==3')
cl=once(cl,'def[side].partCount=1;', '''def[side].partCount=3;
 strcpy(def[side].model[1],"basehead_a_02");strcpy(def[side].model[2],"gear_US_helmet_net");''')
put('client.c',cl)
put('probe.cmd',once(text(prev/'probe.cmd'),r'pushd build\native-game-runtime\iteration-0497',r'pushd build\native-game-runtime\iteration-0498'))
vfs=text(prev/'vfs.py')
vfs=once(vfs,'len(runs)==18 and runs[:9]==runs[9:]','len(runs)==6 and runs[:3]==runs[3:]')
vfs=once(vfs,'cases=18','cases=6')
vfs=once(vfs,'runs[:9]])','runs[:3]])')
put('vfs.py',vfs)
