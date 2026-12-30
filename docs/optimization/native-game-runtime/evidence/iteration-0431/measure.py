from animated import *
from early import early
import subprocess
main=Path(sys.argv[1])
model,parts,clip=sources(main)
read=observed(main,parts,clip)
data=bytearray()
for blob in (model,parts,clip):data.extend(struct.pack('<I',len(blob))+blob)
proj={}
for name in ('uninterrupted','stop','early'):
    tape=early(main.parent/'gamex86.dll',sys.argv[-1]) if name=='early' else (work.parent/'iteration-0412'/(name+'.bin')).read_bytes()
    data.extend(tape[:104])
    prev=None
    moved=after=0
    for tick,attempt,resume,raw in trace(name,tape):
        row=read(raw)
        xyz=[x for i,x in enumerate(struct.unpack('<16f',row)) if i%4!=3]
        assert all(map(math.isfinite,xyz))
        if prev and any(abs(x-y)>1.e-5 for x,y in zip(prev,xyz)):
            moved+=1
            if (tick,attempt)>((10,0) if name=='early' else (99,0)):after+=1
        prev=xyz
        if tick:data.extend(struct.pack('<3I',tick,attempt,resume))
        data.extend(raw+row)
    proj[name]=dict(trace_sha256=hashlib.sha256(tape).hexdigest(),matrix_changes=moved,changes_after_boundary=after)
print(proj,flush=True)
for mode in sys.argv[2:-1]:
    assert mode in ('plain','asan')
    r=subprocess.run([str((work/('rig-'+mode)/'rig.exe').resolve())],input=data,stdout=subprocess.PIPE,check=True)
    stats={}
    for line in r.stdout.decode().splitlines():
        print(line)
        s,*vs=line.split()
        name=('uninterrupted','stop','early')[int(s)]
        keys=['prepares','samples','events','partial','matrix_changes','post_stop','post_stop_nonbind','post_stop_changes','post_stop_phase_changes','peak_axis_error','peak_position_error']
        assert len(vs)==len(keys)
        stats[name]=dict(zip(keys,[*map(int,vs[:-2]),*map(float,vs[-2:])]))
        assert stats[name]['matrix_changes']==proj[name]['matrix_changes']
        if s!='0':assert stats[name]['post_stop_changes']==proj[name]['changes_after_boundary']
    assert len(stats)==3
    (work/('rig-'+mode+'.json')).write_bytes((json.dumps(dict(original=proj,compared=stats),indent=2)+'\n').encode())
