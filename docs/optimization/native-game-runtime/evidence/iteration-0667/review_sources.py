"""Cross-check published port references. Local notes are used only when recording."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess as sp

BASE = '9ac023f63f760d4de3f3733bccf8baa3caafea53'
REVIEWERS = {
    "A97": [
        "audio-a97",
        "2df24af9c250ea291bbf24ea1d9b868aa7eeb577",
        [
            "X59",
            "E0630"
        ]
    ],
    "M109": [
        "motion-m109",
        "337d7aa21d016aa882fc0739f31f7550f7657797",
        [
            "M69",
            "M50",
            "E0570",
            "E0640"
        ]
    ],
    "X101": [
        "x101",
        "636a58026ef1d7743db250d1650a21c65f5094bb",
        [
            "X38",
            "X40",
            "E0515",
            "E0579"
        ]
    ]
}
RANGES = {
    "X59": [
        [
            "src/game/cod1_gsc/gsc_vm_locomotion_main.inc",
            36,
            36
        ],
        [
            "src/game/gsc_host/g_cod1_training_turret_host.inc",
            777,
            793
        ],
        [
            "docs/optimization/native-game-runtime/evidence/iteration-0662/ENTRY.json",
            121,
            178
        ],
        [
            "docs/optimization/native-game-runtime/evidence/iteration-0662/README.md",
            25,
            25
        ],
        [
            "docs/optimization/native-game-runtime/evidence/iteration-0653/README.md",
            9,
            13
        ]
    ],
    "M69": [
        [
            "src/game/gsc_host/g_cod1_turret_host.inc",
            795,
            806
        ],
        [
            "docs/optimization/native-game-runtime/evidence/iteration-0665/candidate/ENTRY.json",
            435,
            452
        ]
    ],
    "M50": [
        [
            "src/game/gsc_host/g_cod1_actor_observation.inc",
            57,
            72
        ],
        [
            "docs/optimization/native-game-runtime/evidence/iteration-0662/x77/README.md",
            1,
            5
        ]
    ],
    "E0515": [
        [
            "docs/optimization/native-game-runtime/evidence/iteration-0513/bound.inc",
            67,
            85
        ],
        [
            "src/game/gsc_host/g_cod1_actor_locomotion_resources.inc",
            193,
            208
        ]
    ],
    "E0570": [
        [
            "docs/optimization/native-game-runtime/evidence/iteration-0567/README.md",
            13,
            17
        ],
        [
            "docs/optimization/native-game-runtime/evidence/iteration-0568/README.md",
            27,
            29
        ]
    ],
    "E0579": [
        [
            "src/game/gsc_host/g_cod1_actor_scripted_prefix.inc",
            218,
            234
        ],
        [
            "docs/optimization/native-game-runtime/evidence/iteration-0577/README.md",
            33,
            35
        ]
    ],
    "E0630": [
        [
            "docs/optimization/native-game-runtime/evidence/iteration-0628/gsc_vm_map_touch.inc",
            43,
            53
        ],
        [
            "docs/optimization/native-game-runtime/evidence/iteration-0628/README.md",
            15,
            17
        ]
    ],
    "E0640": [
        [
            "docs/optimization/native-game-runtime/evidence/iteration-0638/README.md",
            13,
            19
        ],
        [
            "docs/optimization/native-game-runtime/evidence/iteration-0639/README.md",
            7,
            10
        ]
    ],
    "X38": [
        [
            "src/game/gsc_host/g_cod1_actor_face_frame.inc",
            469,
            506
        ],
        [
            "src/game/gsc_host/g_cod1_actor_face_frame.inc",
            600,
            617
        ]
    ],
    "X40": [
        [
            "src/game/cod1_gsc/gsc_vm_event_payloads.inc",
            85,
            165
        ],
        [
            "src/game/cod1_gsc/gsc_vm_r237_frame_buckets.inc",
            133,
            175
        ]
    ]
}
HERE = Path(__file__).resolve().parent


def blob(ref, name):
    return sp.check_output(['git', 'show', ref + ':' + name])


def checksum(raw):
    return hashlib.sha256(raw).hexdigest()


def check(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record-local', action='store_true')
    save = parser.parse_args().record_local
    packet = json.loads((HERE/'REPORT_CHECK.json').read_bytes())
    check(packet['revision'] == BASE and packet['review'] == 'e78edc6ccea414e986c9bced12bdbcd97fad24bf', 'basis')
    out = HERE/'PORT_REVIEW.json'
    prior = {} if save else json.loads(out.read_bytes())
    provenance = {}
    seen = set()
    for name, (directory, commit, cases) in REVIEWERS.items():
        check(not seen.intersection(cases), 'duplicate case')
        seen.update(cases)
        if save:
            raw = blob(commit, 'docs/coordination/work/'+directory+'/README.md')
            raw.decode('utf-8')
            pin = checksum(raw)
        else:
            pin = prior['local_reviews'][name]['sha256']
        provenance[name] = dict(commit=commit, cases=cases, sha256=pin)
    check(seen == set(RANGES) == set(packet['cases']), 'review coverage')
    files = {}
    sources = {}
    for case, rows in RANGES.items():
        details = []
        for f, start, end in rows:
            if f not in files:
                files[f] = blob(BASE, f)
            raw = files[f]
            lines = raw.split(b'\n')
            check(1 <= start <= end <= len(lines) and lines[start-1].strip(), f+' '+str(start))
            sig = lines[start-1].decode('utf-8').strip()[:48]
            details.append(dict(kind='public', path=f, commit=BASE, sha256=checksum(raw), bytes=len(raw),
                blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\x00'+raw).hexdigest(),
                line=start, end=end, symbol=sig, range_sha256=checksum(b'\n'.join(lines[start-1:end]))))
        sources[case] = details
    result = dict(revision=BASE, external=packet['review'], local_reviews=provenance, sources=sources,
                  public_files=len(files), ranges=sum(map(len, RANGES.values())))
    if save:
        with out.open('x', encoding='utf-8', newline='\n') as stream:
            json.dump(result, stream, indent=2, ensure_ascii=False, sort_keys=True)
            stream.write('\n')
    else:
        check(result == prior, 'port review mismatch')
    print('PASS port sources', len(files), 'files', result['ranges'], 'line ranges')
    if not save:
        print('Local worker notes are recorded by digest only.')


if __name__ == '__main__':
    main()
