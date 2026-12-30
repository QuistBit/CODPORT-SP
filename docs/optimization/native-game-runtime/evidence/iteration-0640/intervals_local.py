from pathlib import Path
import runpy,json,hashlib,collections
w=Path('build/native-game-runtime/iteration-0640')
p=Path('build/native-campaign-runtime')/json.loads((w/'PAIR.json').read_bytes())['trial']/'profile/main/console.log'
raw=p.read_bytes()
ev=Path('docs/optimization/native-game-runtime/evidence/iteration-0639')
f=ev/'analyze.py'
assert hashlib.sha256(f.read_bytes().replace(b'\r\n',b'\n')).hexdigest()==json.loads((ev/'MANIFEST.json').read_bytes())['files'][f.name]['sha256']
a=runpy.run_path(str(f),run_name='verify')['analyze']
r=a(raw.decode('utf-8','replace').splitlines(),'E0641')
r['sha256']=hashlib.sha256(raw).hexdigest()
summary=dict(groups=len(r['groups']),issues=len(r['problems']),ambiguous=sum(bool(g['issues']) for g in r['groups']),
    classes=collections.Counter(g['classification'] for g in r['groups']),
    pairs=r['paired_536_first_lines'],sha256=r['sha256'])
print(summary)
print('problems',r['problems'][:5])
for g in r['groups']:
 if g['issues']:print(g['t'],g['owner'],g['issues']);break
out=w/'intervals.json'
with out.open('xb') as f:f.write((json.dumps(r,sort_keys=True,indent=2)+'\n').encode())
