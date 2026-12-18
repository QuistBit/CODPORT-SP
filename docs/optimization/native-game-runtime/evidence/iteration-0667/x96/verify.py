"""E0669. Check only text receipts. Never import or launch a control file."""
from pathlib import Path
import argparse
import hashlib
import json
import runpy

OLD, NEW = 'e0667-training-bound', 'e0669-clear'
RENAME = {'exit_tower.py', 'range_driver.py', 'send_route_step.py'}
PARENT = '9ac023f63f760d4de3f3733bccf8baa3caafea53'
OLD_PAIR = '8827fd35ac1ccc1bf12f395d980c4888af0daee07a4436fecbf65a8bbdcd0385'
GAME = 'qagamex86.dll'


def need(ok, what):
    if not ok:
        raise ValueError(what)


def stamp(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def unique(pairs):
    d = dict(pairs)
    need(len(d) == len(pairs), 'duplicate JSON key')
    return d


def parse(raw):
    return json.loads(raw.decode('utf-8'), object_pairs_hook=unique)


def read(path, expected=None):
    raw = path.read_bytes()
    if expected:
        need(stamp(raw)['sha256'] == expected, path.name)
    return parse(raw)


def texts(folder, names):
    need({p.name for p in folder.iterdir() if p.suffix.lower() == '.py'} == set(names), 'control set')
    result = {}
    for name in names:
        path = folder / name
        need(path.resolve().parent == folder.resolve() and not path.is_symlink(), 'control location')
        result[name] = path.read_bytes()
    return result


def project(original, pins, previous):
    need(len(pins) == 13 and RENAME <= pins.keys() and pins.keys() == original.keys(), 'source set')
    output = {}
    for name, data in original.items():
        need(stamp(data)['sha256'] == pins[name], 'source '+name)
        need(data.count(OLD.encode()) == int(name in RENAME) and NEW.encode() not in data, 'occurrences')
        output[name] = data.replace(OLD.encode(), NEW.encode())
    hashes = {k: stamp(v)['sha256'] for k, v in output.items()}
    return output, dict(generated=hashes, previous=stamp(previous), source=OLD, trial=NEW)


def verify(pair, inputs, files, expected, ctl):
    need(pair['trial'] == NEW and pair['experiment'] == 'E0669' and pair['side'] == 'candidate', 'trial')
    need(pair['parent'] == PARENT, 'parent')
    need(pair['controls'] == inputs == ctl, 'control lineage')
    need(files.keys() == expected.keys(), 'file set')
    for name, data in files.items():
        need(data == expected[name] and stamp(data)['sha256'] == inputs['generated'][name], name)


def main(root, mode):
    runs = root/'build/native-game-runtime'
    pre = runs/'iteration-0665/candidate'
    old = read(pre/'PAIR.json', OLD_PAIR)
    prior = (runs/'iteration-0664/candidate/PAIR.json').read_bytes()
    bound = old['controls']
    need(old['trial'] == bound['trial'] == OLD and bound['source'] == parse(prior)['trial']
         and bound['previous'] == stamp(prior), 'old lineage')
    need(read(pre/'controls/inputs.json') == bound, 'old inputs')
    previous = (pre/'PAIR.json').read_bytes()
    need(stamp(previous)['sha256'] == OLD_PAIR, 'old pair')
    orig = texts(pre/'controls', bound['generated'])
    expected, ctl = project(orig, bound['generated'], previous)
    print('expected', json.dumps(ctl, sort_keys=True))
    print('expected inputs.json (sorted indent 2 LF)', stamp((json.dumps(ctl, sort_keys=True, indent=2)+'\n').encode()))
    checker = Path(__file__).resolve().parents[1]/'x94/check.py'
    need(stamp(checker.read_bytes().replace(b'\r\n', b'\n'))['sha256'] ==
         '3ddfc78ba978cf50f2d4f3ae643fd22898772e3e7a1ef651e4f47b3a90ce8746', 'X94')
    x = runpy.run_path(str(checker))
    change, game, _ = x['supply'](runs/'iteration-0666')
    need(change['before'] == old['production_src_tree'] == old['candidate'] == x['BASE']
         and change['previous_game'] == old['artifacts'][GAME], 'base')
    if mode == 'expected':
        print('EXPECTED ONLY, no E0669 input inspected')
        return
    post = runs/'iteration-0667/candidate'
    pair = read(post/'PAIR.json')
    verify(pair, read(post/'controls/inputs.json', '8deb123c9c51de2ee490fc111b8eaea1f4cb511a7be854e35374f16f2240d151'), texts(post/'controls', expected), expected, ctl)
    need(pair['production_src_tree'] == old['production_src_tree'] and pair['candidate'] == change['src_tree'], 'trees')
    need(pair['settings'] == old['settings'], 'settings')
    need(pair['artifacts'] == {**old['artifacts'], GAME: game}, 'module receipts')
    need(pair['files'] == {**old['files'], GAME: 'build/native-game-runtime/iteration-0666/ordinary/bin/'+GAME}, 'module paths')
    need(pair['observer_abi']['status'] == 0 and pair['observer_abi']['result'].startswith(x['ABI']), 'observer ABI')
    print('controls verified 10 identical / 3 single replacements')
    if mode == 'pair':
        return
    before = read(pre/'ENTRY.json', 'd5314bc2365378c951bde6ecf512696ed4940fcb747967854238176878cdf142')
    after = read(post/'ENTRY.json')
    need(after['experiment'] == 'E0669' and after['arm'] == 'candidate', 'receipt')
    campaign = root/'build/native-campaign-runtime'
    a = x['trace'](old, before, campaign/OLD/'profile/main/console.log', x['BASE'], change['previous_game'], old)
    # Independent reference, never rewrite actual pair, controls or previous.
    reference = dict(settings=old['settings'], artifacts=old['artifacts'], controls=ctl)
    b = x['trace'](pair, after, campaign/NEW/'profile/main/console.log', change['src_tree'], game, reference)
    for result in (a, b):
        x['report'](result)
    for kind, left, right in zip(('events', 'changes', 'owners'), x['signature'](a), x['signature'](b)):
        print(kind, 'shared', sum((left & right).values()), 'before only', sum((left-right).values()),
              'after only', sum((right-left).values()))
    need(x['signature'](a) == x['signature'](b), 'different coverage or behaviour')
    print('external multisets equal; same slot/gen/tick sequence:', a == b)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('root', type=Path)
    parser.add_argument('mode', choices=['expected', 'pair', 'closed'], default='expected', nargs='?')
    args = parser.parse_args()
    main(args.root, args.mode)
