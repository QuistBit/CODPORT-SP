"""Replay a packed audio bank with the ordinary GAME resolver and with V1.

Use from an x86 MSVC developer prompt. Input is local. Results contain only
timings, counters and checksums. No game install, logs or assets are copied.
"""
import argparse
from collections import Counter
import hashlib
import json
import math
import os
from pathlib import Path
import re
import statistics
import subprocess
import sys
import tempfile
import zipfile

sys.dont_write_bytecode = True
import run_opt_sound_catalog_test as fixture


# Keep the owner scratch of ordinary GAME reads in the comparison.
READ = r'''#include "gsc_host/bg_cod1_sound_read56.inc"
static Cod1SSReadBuffer56 shelf;
static int old_read(void *u,const char *path,char **d,size_t *sz){
    fileHandle_t f=0;int len,n;
    ++reads;
    len=FS_FOpenFileRead(path,&f,qtrue);
    if(!f||len<=0){if(f)FS_FCloseFile(f);return 0;}
    fsh[f].fileSize=len;
    *d=Cod1SS_ReadAcquire56(&shelf,len);assert(*d);
    n=FS_Read(*d,len,f);FS_FCloseFile(f);
    if(n!=len){Cod1SS_ReadRelease56(&shelf,*d);*d=NULL;return 0;}
    *sz=len;return 1;
}
static void old_release(void *u,char *d){Cod1SS_ReadRelease56(&shelf,d);}
'''
CLOCK = r'''static unsigned __int64 measure(int side,int loops,unsigned __int64 *cycles,unsigned __int64 *cpu){
    int i,ok;
    LARGE_INTEGER a,b;
    FILETIME t1,t2,k0,u0,k1,u1;
    HANDLE thread=GetCurrentThread();
    ULONGLONG c0,c1;
    ULARGE_INTEGER first,second,third,fourth;
    Cod1SSPlan plan;
    Cod1SSDiagnostic diag;
    assert(GetThreadTimes(thread,&t1,&t2,&k0,&u0));
    assert(QueryThreadCycleTime(thread,&c0)&&QueryPerformanceCounter(&a));
    for(i=0;i<loops;++i){
        ok=side?GscCatalogResolve(&provider,"step_run_grass","pathfinder",&plan,&diag,4,0,&ac[1]):
            Cod1ScriptSoundResolveModeCached56(&provider,"step_run_grass","pathfinder",&plan,&diag,4,0,&ac[0]);
        assert(ok==1&&plan.count==4);
    }
    assert(QueryPerformanceCounter(&b)&&QueryThreadCycleTime(thread,&c1));
    assert(GetThreadTimes(thread,&t1,&t2,&k1,&u1));
    *cycles=c1-c0;
    first.LowPart=k0.dwLowDateTime;first.HighPart=k0.dwHighDateTime;
    second.LowPart=u0.dwLowDateTime;second.HighPart=u0.dwHighDateTime;
    third.LowPart=k1.dwLowDateTime;third.HighPart=k1.dwHighDateTime;
    fourth.LowPart=u1.dwLowDateTime;fourth.HighPart=u1.dwHighDateTime;
    *cpu=third.QuadPart+fourth.QuadPart-first.QuadPart-second.QuadPart;
    return b.QuadPart-a.QuadPart;
}
int main(int argc,char **argv){
    unsigned __int64 a,b,c,d,e,f;
    int i,j,loops=12,pairs=48;
    LARGE_INTEGER hz;
    stub.string="";
    fs_debug=fs_homepath=fs_basepath=fs_basegame=fs_cdpath=fs_copyfiles=fs_gamedirvar=fs_restrict=&stub;
    assert(sizeof(void*)==4);
    mount(NULL);strcpy(fs_searchpaths->dir->gamedir,"synthetic3");
    for(i=1;i<argc;++i)mount(argv[i]);
    mount(NULL);strcpy(fs_searchpaths->dir->gamedir,"synthetic2");
    mount(NULL);strcpy(fs_searchpaths->dir->gamedir,"synthetic1");
    assert(QueryPerformanceFrequency(&hz));
    enable();
    check("step_run_grass",4,0);
    assert(acceptedCsv==1&&acceptedWave==1&&ready==1&&direct==0&&probeCalls==4&&reads==6);
    printf("freq %llu loops %d pairs %d\n",hz.QuadPart,loops,pairs);
    for(i=-2;i<pairs;++i){
        if(i&1){b=measure(1,loops,&d,&f);a=measure(0,loops,&c,&e);}
        else{a=measure(0,loops,&c,&e);b=measure(1,loops,&d,&f);}
        printf("%d %llu %llu %llu %llu %llu %llu\n",i,a,b,c,d,e,f);
    }
    j=(pairs+2)*loops+1;
    assert(acceptedCsv==j&&acceptedWave==j&&probeCalls==4*j&&reads==6*j);
    Cod1SS_ReadReset56(&shelf);Cod1SS_AbsentReset56(&ac[0]);Cod1SS_AbsentReset56(&ac[1]);
    GscSoundCatalogReset();FS_Shutdown(qfalse);
    return 0;
}
'''
MISSION = r'''
static void differential(const char *map,const char *alias,unsigned profile,unsigned loop){
    Cod1SSPlan a,b;
    Cod1SSDiagnostic d1={0},d2={0};
    unsigned i,seq=0,stream=0,subs=0,mix=0,ns,rs,ws,pr,br,bl,cold,aw,warm,dec,bdec;
    int x,y;
    memset(&a,0x33,sizeof(a));b=a;
    ns=acceptedCsv;rs=reads;ws=probeCalls;pr=acceptedWave;dec=decodes;
    cold=fsAliasProof?fsAliasProof->generation:0;
    y=GscCatalogResolve(&provider,alias,map,&b,&d2,profile,loop,&ac[1]);
    warm=fsAliasProof?fsAliasProof->generation:0;
    bdec=decodes-dec;aw=acceptedWave-pr;bl=reads; br=probeCalls;
    x=Cod1ScriptSoundResolveModeCached56(&provider,alias,map,&a,&d1,profile,loop,&ac[0]);
    assert(x==y&&d1.reason==d2.reason&&d1.line==d2.line&&!memcmp(&a,&b,sizeof(a)));
    if(x==1)for(i=0;i<a.count;++i){
        seq=seq*257u+a.variants[i].sequence;
        stream+=!!a.variants[i].streamed;
        subs+=!!a.variants[i].subtitle[0];
        mix+=!!a.variants[i].mix_mode;
    }
    printf("%d %u %u %s %u %s %u %u %u %u %u %u %u %u %u %u %u %u %u\n",x,d1.reason,d1.line,
       x==1?a.table:"-",x==1?a.count:0,x==1?a.variants[0].channel:"-",stream,subs,mix,seq,
       acceptedCsv-ns,aw,warm&&warm!=cold,bl-rs,br-ws,reads-bl,probeCalls-br,bdec,warm);
}
int main(int argc,char **argv){
    unsigned profile,loop;
    int i;
    char map[128],alias[128];
    stub.string="";
    fs_debug=fs_homepath=fs_basepath=fs_basegame=fs_cdpath=fs_copyfiles=fs_gamedirvar=fs_restrict=&stub;
    assert(sizeof(void*)==4);
    mount(NULL);strcpy(fs_searchpaths->dir->gamedir,"synthetic3");
    for(i=1;i<argc;++i)mount(argv[i]);
    mount(NULL);strcpy(fs_searchpaths->dir->gamedir,"synthetic2");
    mount(NULL);strcpy(fs_searchpaths->dir->gamedir,"synthetic1");
    enable();
    while(scanf("%127s %127s %u %u",map,alias,&profile,&loop)==4)
        differential(map,alias,profile,loop);
    Cod1SS_ReadReset56(&shelf);Cod1SS_AbsentReset56(&ac[0]);Cod1SS_AbsentReset56(&ac[1]);
    GscSoundCatalogReset();FS_Shutdown(qfalse);
    return 0;
}
'''


def source(timed):
    common = fixture.source().split('static void all(void){', 1)[0]
    start, stop = common.index('static int old_read('), common.index('static int old_exists(')
    common = common[:start] + READ + common[stop:]
    if timed:
        return '#define WIN32_LEAN_AND_MEAN\n#include <windows.h>\n' + common + CLOCK
    return common + MISSION


def build(d, timed):
    exe = d / 'test.exe'
    src = d / 'test.c'
    src.write_text(source(timed), encoding='utf8')
    cmd = ['cl.exe', '/nologo', '/TC', '/O2', '/MT', '/W2', '/std:c11',
           '/D_CRT_SECURE_NO_WARNINGS', '/Fe:test.exe', '/I' + str(fixture.ROOT / 'src/qcommon'),
           '/I' + str(fixture.CAMPAIGN), '/I' + str(fixture.ROOT / 'src/game'),
           'test.c', '/link', '/INCREMENTAL:NO']
    subprocess.run(cmd, check=True, cwd=d, env=dict(os.environ, TEMP=str(d), TMP=str(d)))
    return exe, {'source': sha(src), 'exe': sha(exe)}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(exe, paks, payload=b''):
    p = subprocess.run([exe, *paks], check=True, cwd=exe.parent, input=payload,
                       stdout=subprocess.PIPE, timeout=90)
    return p.stdout.decode('ascii').splitlines()


def stats(values):
    s = sorted(values)
    return dict(mean=statistics.mean(s), p50=statistics.median(s),
                p95=s[math.ceil(.95 * len(s)) - 1], p99=s[math.ceil(.99 * len(s)) - 1],
                p999=s[math.ceil(.999 * len(s)) - 1], maximum=s[-1])


def summarize_clock(lines):
    h, *trials = lines
    hz, n, pairs = map(int, h.split()[1::2])
    if hz <= 0 or n != 12 or pairs != 48:
        raise ValueError('unexpected benchmark header')
    rows = []
    for t in trials:
        i, a, b, c1, c2, u, v = map(int, t.split())
        rows.append(dict(index=i, order='BA' if i % 2 else 'AB',
                         qpc=[a, b], cycles=[c1, c2], cpu_100ns=[u, v]))
    if [x['index'] for x in rows] != list(range(-2, pairs)):
        raise ValueError('incomplete paired series')
    table = {}
    for key, scale, unit in [('qpc', 1e6 / hz, 'us'), ('cycles', 1., 'cycles'), ('cpu_100ns', .1, 'cpu_us')]:
        a, b = [stats(x[key][k] * scale / n for x in rows if x['index'] >= 0) for k in (0, 1)]
        saved = a['mean'] - b['mean']
        dst = table[unit] = dict(baseline=a, candidate=b, saved_mean=saved)
        if a['mean']:
            dst['change_pct'] = -100 * (saved / a['mean'])
        if b['p50']:
            dst['speedup_p50'] = a['p50'] / b['p50']
    return dict(hz=hz, loops=n, pairs=pairs, summary=table, rows=rows)


def static_cases(paks):
    text = None
    for p in paks:
        with zipfile.ZipFile(p, 'r') as z:
            for info in z.infolist():
                if info.filename.lower() == 'maps/pathfinder.gsc':
                    text = z.read(info).decode('latin1')
    if not text:
        raise ValueError('local map script not found')
    code = re.sub(r'//[^\r\n]*|/\*[\s\S]*?\*/', '', text)
    hits = {}
    for m in re.finditer(r'(?i)\b(play(?:loop)?sound)\s*\(\s*"([a-z0-9_\-]+)"', code):
        loop = int(m[1].lower() == 'playloopsound')
        hits[(m[2], 0 if loop else 4, loop, 'map static')] = 1
    return list(hits)


def cases(log, mission, paks):
    entries = []
    if log:
        for line in log.read_text('latin1').splitlines():
            match = re.search(r'\balias=([a-zA-Z0-9_\-]+)', line)
            if not match:
                continue
            if '[voice start]' in line:
                kind = 'voice start'
            elif 'FOOTSTEP_HELD' in line:
                kind = 'footstep held'
            else:
                continue
            entries.append((match[1], 4, 0, kind))
        if not entries:
            raise ValueError('no matching diagnostic lines')
    if mission == 'pathfinder':
        entries.extend(static_cases(paks))
    unique = list(dict.fromkeys((a, p, l) for a, p, l, _ in entries))
    checks = entries + [(a, p, l, 'warm duplicate') for a, p, l in unique]
    checks += [(a, p, 0, 'voice profile') for a, _, l in unique if not l for p in [0, 2, 3]]
    if any(len(a) >= 128 for a, *_ in checks):
        raise ValueError('overlength alias')
    return checks


def summarize_cases(checks, lines):
    results = Counter()
    groups = {}
    keys = ('status reason line table count channel streams captions mixed sequence_fold '
            'accepted_tables accepted_wavs cold fallback_csv fallback_wav legacy_csv '
            'legacy_wav inflate_calls generation').split()
    if not checks or len(checks) != len(lines):
        raise ValueError('empty or incomplete functional comparison')
    for (_, _, _, kind), line in zip(checks, lines):
        record = dict(zip(keys, line.split(), strict=True))
        target = groups.setdefault(kind, Counter())
        for dest in (target, results):
            dest['requests'] += 1
            dest[{'1': 'ready', '0': 'none', '-1': 'held'}[record['status']]] += 1
            for key in keys[10:-1]:
                dest[key] += int(record[key])
    if (results['accepted_tables'] != results['requests'] or
            results['accepted_wavs'] != results['ready'] or
            results['cold'] != 1 or results['fallback_csv'] or results['fallback_wav']):
        raise ValueError('unexpected fallback in the archive-only comparison')
    return dict(total=results, groups=groups)


def verify(path):
    data = json.loads(path.read_text('utf8'))
    clock = data['clock']
    rows = clock['rows']
    head = 'freq {hz} loops {loops} pairs {pairs}'.format(**clock)
    trials = [' '.join(map(str, [x['index'], *x['qpc'], *x['cycles'], *x['cpu_100ns']])) for x in rows]
    if summarize_clock([head, *trials]) != clock:
        raise ValueError('counter summary differs from raw paired samples')
    for key in ('pathfinder', 'burnville'):
        if key not in data:
            continue
        x = data[key]
        total = sum((Counter(group) for group in x['groups'].values()), Counter())
        if (total != Counter(x['total']) or total['accepted_tables'] != total['requests'] or
                total['accepted_wavs'] != total['ready'] or total['cold'] != 1 or
                total['fallback_csv'] or total['fallback_wav']):
            raise ValueError('differential counts do not agree')
    print('verified counters, SHA-256', sha(path))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--main', type=Path)
    parser.add_argument('--verify', type=Path, help='check existing counters without a game or compiler')
    parser.add_argument('--pf-log', type=Path)
    parser.add_argument('--burn-log', type=Path)
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    if args.verify:
        verify(args.verify)
        return
    if not args.main or not args.out:
        parser.error('specify --main and --out to build and measure')
    if args.out.exists():
        parser.error('choose a new output file')
    paks = sorted(args.main.resolve().glob('*.pk3'))
    if len(paks) != 16:
        parser.error('the reference fixture expects 16 mounted archives')
    result = {'schema': 'sound-catalog-v1-replay', 'tool_sha256': sha(Path(__file__))}
    with tempfile.TemporaryDirectory(prefix='campaign_sound_') as tmp:
        exe, sig = build(Path(tmp), True)
        result['clock'] = summarize_clock(run(exe, paks))
        result['clock_sha256'] = sig
        exe, sig = build(Path(tmp), False)
        result['corpus_sha256'] = sig
        for mission, log in [('pathfinder', args.pf_log), ('burnville', args.burn_log)]:
            if mission == 'burnville' and not log:
                continue
            checks = cases(log, mission, paks)
            payload = ''.join(f'{mission} {a} {p} {l}\n' for a, p, l, _ in checks).encode('ascii')
            result[mission] = summarize_cases(checks, run(exe, paks, payload))
    with args.out.open('x', encoding='utf8', newline='\n') as f:
        json.dump(result, f, indent=2, allow_nan=False)
        f.write('\n')
    print('result SHA-256', sha(args.out))


if __name__ == '__main__':
    main()
