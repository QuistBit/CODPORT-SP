import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

root = Path(__file__).parent

def profile(path):
    result = {}
    for line in path.read_text().splitlines():
        if '=' not in line or line.startswith(('#','//')):
            continue
        key, value = line.split('=',1)
        key = key.split(':',1)[0]
        if key.startswith(('WITH_','WITHOUT_','BUILD_','CMAKE_C_FLAGS','CMAKE_CXX_FLAGS','CMAKE_MSVC_RUNTIME_LIBRARY')):
            result[key] = value
    return result

old = profile(root/'candidate-1/CMakeCache.txt')
current = profile(root/'rdpbuild/CMakeCache.txt')
assert old == current, {k:(old.get(k),current.get(k)) for k in old.keys()|current.keys() if old.get(k)!=current.get(k)}
assert current['CMAKE_MSVC_RUNTIME_LIBRARY'] == 'MultiThreadedDLL'
old_manifest = json.loads((root/'candidate-1/client-build-manifest.json').read_text())
assert hashlib.sha256((root/'source/freerdp-3.34.1/client/CMakeLists.txt').read_bytes()).hexdigest() == old_manifest['patch']['hashes']['client/CMakeLists.txt']
records = []
for path in sorted((root/'rdpbuild').rglob('*.lib')):
    if 'CMakeFiles' in path.parts or path.name == 'sfreerdp3.lib':
        continue
    data = path.read_bytes()
    assert data.startswith(b'!<arch>\n'), str(path)
    offset = 8
    members = 0
    while offset < len(data):
        assert offset + 60 <= len(data), str(path)
        header = data[offset:offset+60]
        assert header[58:60] == b'`\n', str(path)
        size = int(header[48:58].decode('ascii').strip())
        assert size >= 0 and offset + 60 + size <= len(data), str(path)
        offset += 60 + size + (size & 1)
        members += 1
    assert offset == len(data), str(path)
    records.append({'path':str(path.relative_to(root)), 'bytes':len(data), 'members':members,
                    'sha256':hashlib.sha256(data).hexdigest(),
                    'modified_utc':datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).isoformat()})
out = root/'static-archives-bootstrap2-before.json'
if out.exists():
    before=json.loads(out.read_text())
    assert before['archives'] == records, 'Archive inputs changed during Sample-only build'
    print(json.dumps({'unchanged_after_sample_link':True,'archives':len(records)}))
else:
    out.write_text(json.dumps({'created_utc':datetime.now(timezone.utc).isoformat(),
        'provenance':'Complete current same-source MD archives after verified writer-tree stop; no retroactive prior SHA equality claim',
        'profile_equal_to_candidate1':True,'archives':records},indent=2)+'\n')
    print(json.dumps({'profile_equal_to_candidate1':True,'coff_archive_parses':len(records)}))
