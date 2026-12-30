import sys
sys.path.insert(0,'docs/optimization/native-game-runtime/evidence/iteration-0431')
from animated import *
from early import early
import subprocess
parent=work.parent
work=parent/'iteration-0434'
main=Path(sys.argv[1])
model,parts,clip=sources(main)
read=observed(main,parts,clip)
data=bytearray()
with zipfile.ZipFile(main/'pak0.pk3') as z:
    pins=json.loads((ev/'iteration-0430/rig-plain.json').read_bytes())['inputs']
    paths=['xmodel/parachute_animrig_churchguy','xmodelparts/parachute_animrig_churchguy1']
    aux=[z.read(k) for k in paths]
    assert all(hashlib.sha256(z.read(k)).hexdigest()==pins[k]['sha256'] for k in paths)
for blob in (model,parts,clip,*aux):data.extend(struct.pack('<I',len(blob))+blob)
# Keep coordinates transient. Check the original pre-selection row digest
# before feeding the tag values to the candidate through standard input.
template,_,_,tag=setup(main.parent,parts)
row,mask,seq=template.read(tag)
assert mask==5 and seq==[120,124,125,126,132]
values=struct.pack('<12f',*(x for j,x in enumerate(struct.unpack('<16f',row)) if j%4!=3))
for key in ('joined','separated'):
    sample=json.loads((ev/'iteration-0433'/(key+'.json')).read_bytes())
    assert sample['row_sha256']==hashlib.sha256(values).hexdigest()
    data.extend(values*len(sample['reads']))
proj={}
for name in ('uninterrupted','stop','early'):
    tape=early(main.parent/'gamex86.dll',sys.argv[-1]) if name=='early' else (parent/'iteration-0412'/(name+'.bin')).read_bytes()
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
    stats={};cost={}
    for line in r.stdout.decode().splitlines():
        print(line)
        s,*vs=line.split()
        if s=='cost':
            fields=['clip_reads','model_reads','parts_reads','fresh_comparisons','repeated_reads','pose_bytes','rig_bytes','prior_resource_bytes','clip_header_bytes','bank_bytes','selection_reads','selection_cold','tag_pairs','copied_rows','late_refusals']
            assert len(vs)==len(fields)
            cost=dict(zip(fields,map(int,vs)))
            continue
        name=('uninterrupted','stop','early')[int(s)]
        keys=['prepares','samples','events','partial','matrix_changes','post_stop','post_stop_nonbind','post_stop_changes','post_stop_phase_changes','peak_axis_error','peak_position_error']
        assert len(vs)==len(keys)
        stats[name]=dict(zip(keys,[*map(int,vs[:-2]),*map(float,vs[-2:])]))
        assert stats[name]['matrix_changes']==proj[name]['matrix_changes']
        if s!='0':assert stats[name]['post_stop_changes']==proj[name]['changes_after_boundary']
    assert json.loads((ev/'iteration-0431/rig-plain.json').read_bytes())==dict(original=proj,compared=stats)
    assert cost and len(stats)==3
    (work/('rig-'+mode+'.json')).write_bytes((json.dumps(dict(original=proj,compared=stats,counts=cost),indent=2)+'\n').encode())
