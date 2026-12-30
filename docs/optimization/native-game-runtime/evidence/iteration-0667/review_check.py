"""Audit of the returned static assessment. No module is loaded or executed."""
from collections import Counter, defaultdict
from pathlib import Path, PurePosixPath
import argparse
import hashlib
import json
import re
import subprocess
import zipfile

BASE = '9ac023f63f760d4de3f3733bccf8baa3caafea53'
REVIEW = 'e78edc6ccea414e986c9bced12bdbcd97fad24bf'
ORIGIN = '6f6fb90292e7eacb4079e243cd036807c41bdff9'
PREFIX = 'docs/deferred-research/'
REPORT = PREFIX + 'CODPORT-SP_Architecture_9ac023f6.md'
PROOF = PREFIX + 'CODPORT-SP_Evidence_9ac023f6.json'
URL = 'https://github.com/QuistBit/CODPORT-SP/'
HASHES = {
    REPORT: '66d82f49b0d27e59ad6dfa842bba219a3533047a2b46ae8459ed57e151c30f08',
    PROOF: '6974cf35c48ea7c95590c1884d2e17f5b74fc6bd57280903fd6e3237096ba1dd',
}


def require(ok, label):
    if not ok:
        raise ValueError(label)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def git(*args):
    return subprocess.check_output(['git', *args]).decode('utf-8').strip()


def objects(keys):
    data = {}
    with subprocess.Popen(['git', 'cat-file', '--batch'], stdin=subprocess.PIPE, stdout=subprocess.PIPE) as p:
        try:
            for rev, path in sorted(set(keys)):
                require(rev in (REVIEW, BASE, ORIGIN), 'revision')
                require(re.fullmatch(r'(?:docs|src|tools)/[a-zA-Z0-9._/+\-]+', path)
                        and '..' not in PurePosixPath(path).parts, 'repository path')
                p.stdin.write((rev + ':' + path + '\n').encode())
                p.stdin.flush()
                oid, kind, n = p.stdout.readline().decode().strip().split()
                raw = p.stdout.read(int(n))
                require(kind == 'blob' and len(raw) == int(n) and p.stdout.read(1) == b'\n', path)
                data[rev, path] = (oid, raw)
        finally:
            p.stdin.close()
    require(p.returncode == 0, 'batch reader')
    return data


def verify_files():
    require(git('rev-list', '--parents', '-1', REVIEW) == REVIEW + ' ' + BASE, 'review parent')
    require(REVIEW in git('rev-list', 'HEAD').splitlines(), 'review not in history')
    require(git('rev-list', '--parents', '-1', BASE) == BASE + ' ' + ORIGIN, 'baseline parent')
    changes = git('diff', '--name-status', BASE, REVIEW).splitlines()
    require(sorted(changes) == sorted('A\t'+p for p in HASHES), 'unexpected change in return')
    files = objects([(REVIEW, path) for path in HASHES] + [(BASE, PREFIX+'REGISTRY.json')])
    for name in HASHES:
        content = files[REVIEW, name][1]
        require(sha(content) == HASHES[name], name)
        require(Path(name).read_bytes().replace(b'\r\n', b'\n') == content, 'working file differs '+name)
    doc = files[REVIEW, REPORT][1].decode('utf-8')
    data = json.loads(files[REVIEW, PROOF][1])
    cases = json.loads(files[BASE, PREFIX+'REGISTRY.json'][1])['cases']
    require(data['report'] == dict(filename=Path(REPORT).name, sha256=HASHES[REPORT]), 'report binding')
    require(data['revision'] == BASE and data['registry_baseline'] == ORIGIN, 'report revisions')
    require(data['repository'] == 'QuistBit/CODPORT-SP' and data['ref'] == 'optimization/native-game-runtime', 'branch')
    for rev in (ORIGIN, BASE, REVIEW):
        require(git('rev-parse', rev+':src') == data['active_src_tree'], 'source tree')
    delta = git('diff', '--name-only', ORIGIN, BASE).splitlines()
    require(data['comparison']['baseline_to_revision'] == dict(commits=1, changed_paths=len(delta),
            src_changes=sum(p.startswith('src/') for p in delta)), 'delta')
    return doc, data, cases


def verify_links(doc, data, cases):
    refs = data['registry_file_verification']['files']
    links = data['report_links']
    owners = defaultdict(set)
    for k, item in cases.items():
        for q in item['sources'] + item['evidence']:
            if q['kind'] == 'public':
                owners[q['path']].add(k)
    require(set(owners) == set(refs) and len(refs) == data['registry_file_verification']['n_unique'], 'registry coverage')
    files = objects([(v['checked_at'], k) for k,v in refs.items()] + [(BASE, k) for k in links])
    for path, ref in refs.items():
        require(ref['checked_at'] in (ORIGIN, BASE), path)
        oid, raw = files[ref['checked_at'], path]
        require((ref['git_blob'], ref['sha256'], ref['bytes']) == (oid, sha(raw), len(raw)), path)
        require(owners[path] == set(ref['cases']), path+' cases')
        for k in owners[path]:
            items = cases[k]['sources'] + cases[k]['evidence']
            matching = [e for e in items if e['kind'] == 'public' and e['path'] == path]
            require(all((e['blob'], e['sha256'], e['bytes']) == (oid, sha(raw), len(raw)) for e in matching), path+' source')
    urls = [URL + 'commit/' + BASE, URL + 'compare/' + ORIGIN + '...' + BASE]
    lines = 0
    for path, ref in links.items():
        oid, raw = files[BASE, path]
        require((ref['git_blob'], ref['sha256'], ref['size']) == (oid, sha(raw), len(raw)), path)
        for anchor in ref['anchors']:
            target = URL+'blob/'+BASE+'/'+path+anchor['ref']
            require('['+anchor['text']+']('+target+')' in doc, 'link text '+path)
            urls.append(target)
            if anchor['ref']:
                m = re.fullmatch(r'#L([0-9]+)(?:-L([0-9]+))?', anchor['ref'])
                require(m and 1 <= int(m[1]) <= int(m[2] or m[1]) <= len(raw.splitlines()), target)
                lines += 1
    require(Counter(urls) == Counter(re.findall(r'\]\(([^)]+)\)', doc)), 'link list')
    rows = {}
    for line, text in enumerate(doc.splitlines(),1):
        m = re.match(r'^\| \[([A-Z][0-9]+)\]\([^)]+\) \| (\w+) \| (.+?) \| (.+?) \|$', text)
        if not m:
            continue
        key = m[1]
        require(key in cases and key not in rows and m[2] == cases[key]['status'], 'case '+key)
        require('/cases/'+key+'/HANDOFF.md)' in text, 'handoff '+key)
        rows[key] = dict(line=line, observed_status=m[2], finding=m[3], remaining=m[4])
    require(set(rows) == set(cases), 'case table')
    return dict(unique_inputs=len(refs), input_case_pairs=sum(map(len,owners.values())), link_files=len(links),
                line_ranges=lines, links=len(urls), cases=rows)



def verify_hashes(data, archive):
    # The receipt covers the supplied byte ranges only, without interpreting them.
    mods = data['modules']
    require(set(mods) == {'CoDSP.exe', 'gamex86.dll', 'cgamex86.dll'}, 'module set')
    segments = data['segments']
    require(len({x['id'] for x in segments}) == len(segments) == 38, 'segment identity')
    for s in segments:
        info = mods[s['module']]
        start, size = s['file_offset'], s['length']
        require(0 <= start < start+size <= info['size'], 'bounds '+s['id'])
        require(int(s['VA_end_exclusive'],16) - int(s['VA_start'],16) == size, 'length '+s['id'])
    if archive is None:
        return None
    require(sha(archive.read_bytes()) == data['archive']['sha256'], 'archive digest')
    with zipfile.ZipFile(archive) as z:
        require(len(z.namelist()) == len(set(z.namelist())) == 7 and z.testzip() is None, 'archive entries')
        for k,r in mods.items():
            raw = z.read(k)
            require(len(raw) == r['size'] and sha(raw) == r['sha256'], k)
            for s in segments:
                if s['module'] == k:
                    a = s['file_offset']
                    require(sha(raw[a:a+s['length']]) == s['sha256'], s['id'])
    return dict(archive_sha256=data['archive']['sha256'], modules=sorted(mods),
                segments=dict(Counter(s['module'] for s in segments)), total=len(segments))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', type=Path, help='optional local source archive for byte identity only')
    parser.add_argument('--record', type=Path)
    opt = parser.parse_args()
    doc, proof, cases = verify_files()
    result = verify_links(doc, proof, cases)
    result.update(revision=BASE, review=REVIEW, sha256=HASHES,
                  local_hash_check=verify_hashes(proof, opt.archive), dynamic_test=False, status_change=False)
    if opt.record:
        with opt.record.open('x', encoding='utf-8', newline='\n') as f:
            json.dump(result, f, ensure_ascii=False, indent=2, sort_keys=True)
            f.write('\n')
    print('PASS', len(result['cases']), 'cases', result['unique_inputs'], 'inputs', result['links'],
          'links', result['line_ranges'], 'ranges', 'local archive checked' if opt.archive else 'no local archive')


if __name__ == '__main__':
    main()
