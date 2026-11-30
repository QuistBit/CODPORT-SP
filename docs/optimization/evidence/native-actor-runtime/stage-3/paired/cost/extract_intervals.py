"""Extract actor timing and ladder markers into separately verifiable tracks."""
import argparse
import gzip
from pathlib import Path
import re


ACTOR = re.compile(rb'\[(\w+) ladder\] (?:grounded )?owner=\d+/\d+ (?:frame=(428) |assignment=(21|23) )')
ROUTE = re.compile(rb'z:\s+(?:here\.|got2carbine)\s*')
TICK = b'[GSC_TICK] map=training active=1 '


def extract(console, out):
    route_tick = ladder_tick = False
    with (console.open('rb') as source,
          (out/'ladder-events.txt').open('wb') as ladder,
          (out/'candidate-cost.log.gz').open('wb') as archive,
          gzip.GzipFile(filename='', mode='wb', fileobj=archive, mtime=0) as route):
        for line in source:
            if ROUTE.fullmatch(line):
                route.write(line)
                route_tick = True
            elif ACTOR.match(line):
                ladder.write(line)
                ladder_tick = True
            elif line.startswith(TICK):
                if route_tick:
                    route.write(line)
                    route_tick = False
                if ladder_tick:
                    ladder.write(line)
                    ladder_tick = False
            elif line.startswith((b'[ACTOR_AUDIT]', b'[ACTOR_AUDIT_CAL]', b'[OPT_FRAME] stage=actors ')):
                route.write(line)
    if route_tick or ladder_tick:
        raise ValueError('marker without closing tick')


def read_landmarks(path):
    actors, pending = {}, []
    with path.open('rb') as source:
        for line in source:
            marker = ACTOR.match(line)
            if marker:
                pending.append((marker[1].decode(), (marker[2] or marker[3]).decode()))
            elif line.startswith(TICK):
                tick = int(re.search(rb'\btime=(\d+)', line)[1])
                for owner, event in pending:
                    row = actors.setdefault(owner, {})
                    if event in row:
                        raise ValueError(f'repeated {owner}/{event}')
                    row[event] = tick
                pending.clear()
            else:
                raise ValueError('unexpected line in ladder markers')
    if pending:
        raise ValueError('marker without closing tick')
    return actors


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('console', type=Path)
    parser.add_argument('out', type=Path)
    args=parser.parse_args()
    extract(args.console,args.out)
