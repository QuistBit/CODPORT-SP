"""Reproduce the existing windows-x86.json GAME recipe for the isolated patch.
Run inside an x86 MSVC developer environment; source-tree identity is supplied
by SOURCE_MANIFEST.json and checked separately by the review/replay audit.
"""
from pathlib import Path
import argparse,json,shutil,sys
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--build-dir',type=Path,required=True);a=p.parse_args();R=a.root.resolve()
sys.path.insert(0,str(R/'tools/tests'));import run_gsc_float32_randomfloat_test as w
cc=Path(shutil.which('cl.exe'));link=Path(shutil.which('link.exe'))

d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);obj=d/'obj';obj.mkdir();dep=obj/'dependencies';dep.mkdir();inputs=d/'inputs';shutil.copytree(R/'src',inputs/'src',ignore=shutil.ignore_patterns('.vs'));(d/'bin').mkdir()
menu=Path('main/ui/menudef.h');(inputs/menu).parent.mkdir(parents=True);shutil.copyfile(R/menu,inputs/menu)
target=json.loads((R/'tools/windows-x86.json').read_text())['game'];sets=json.loads((R/'tools/windows-headers.json').read_text());active={};steps=[];headers=[]
r=dict(status='running',source_src_tree='e44369d37d788fd10ea8e68e998f61373a0bb0e1',steps=steps,per_group_header_inputs=headers,output=str(d/'bin'/target['output']),input_root=str(inputs),object_dir=str(obj))
try:
 for i,group in enumerate(target['compile']):
  selected=sets[group['headers']]if 'headers'in group else{}
  for path in active.keys()|selected.keys():
   revision=selected.get(path,path)
   if revision!=active.get(path,path):shutil.copyfile(R/revision,inputs/path)
  active=selected;headers.append(dict(group=i,inputs=[dict(path=p,revision=v,sha256=w.sha(inputs/p))for p,v in sorted(selected.items())]))
  flags=['/I'+str(inputs/x[2:])if x.startswith('/I')else x for x in group['flags']]
  cmd=[str(cc),*flags,'/MP2','/sourceDependencies',str(dep)+'/', '/Fo'+str(obj)+'/',*[str(inputs/x)for x in group['sources']]]
  x=w.measure(cmd,obj,'compile-'+str(i),w.windows_api(),300);steps.append(x);assert not x['exit_code']and not x['timed_out']and x['owned_child_reaped'],x
 flags=[]
 for f in target['link']:
  if f=='@objects':flags.extend(str(obj/(Path(p).stem+'.obj'))for p in target['objects'])
  elif f.startswith('/DEF:'):flags.append('/DEF:'+str(R/f[5:]))
  else:flags.append(f)
 x=w.measure([str(link),*flags,'/OUT:'+r['output']],obj,'link',w.windows_api(),300);steps.append(x);assert not x['exit_code']and not x['timed_out']and x['owned_child_reaped'],x
 r.update(status='PASS',module_sha256=w.sha(r['output']),module_bytes=Path(r['output']).stat().st_size,objects=len(target['objects']),dependency_records=[dict(path=str(p),sha256=w.sha(p))for p in dep.glob('*.json')],affected_sources=[dict(path=p,source_sha256=w.sha(R/p),compiled_sha256=w.sha(inputs/p))for p in ['src/game/cod1_gsc/gsc_fixture.h', 'src/game/cod1_gsc/gsc_vm_delete_transactions.inc', 'src/game/cod1_gsc/gsc_session_delete_transactions.inc', 'src/game/gsc_host/g_cod1_vehicle_delete.inc']]);print(json.dumps(dict(status=r['status'],GAME=r['module_sha256'],objects=r['objects'],dependencies=len(r['dependency_records']))),flush=True)
finally:(d/'game-build.json').write_text(json.dumps(r,indent=2)+'\n')
