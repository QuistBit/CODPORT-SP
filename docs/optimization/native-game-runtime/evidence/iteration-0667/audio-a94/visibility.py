"""Small ordered reliable-stream model. No port execution or runtime inputs."""
import hashlib
import json
from pathlib import Path
import subprocess

if not __debug__:
    raise RuntimeError("enable assertions")
HERE = Path(__file__).resolve().parent


def sources():
    pins = json.loads((HERE / "sources.json").read_bytes())
    for name, digest in pins["files"].items():
        raw = subprocess.check_output(["git", "show", pins["commit"] + ":" + name], cwd=HERE)
        assert hashlib.sha256(raw).hexdigest() == digest, name
    return len(pins["files"])


def observe(change, now, pose, received, single=True):
    # Synthetic subset. Only cs for 10 and 11 consume reliable numbers.
    commands = [(10, 3), (11, 4)]
    states = {10: 4, 11: 1}
    current = None
    applied = 0
    history = []
    first = None
    previous = -1
    for tick, cmd in received:
        assert previous < tick <= pose
        previous = tick
        # Server sends all pending cs before this snapshot. No packet loss.
        watermark = 2 if tick >= change else 0
        if watermark and first is None:
            first = tick
        # SP consumes on accepting next. Others wait for transition.
        if single or tick <= now:
            while applied < watermark:
                index, value = commands[applied]
                states[index] = value
                applied += 1
                history.append((tick, applied))
        if tick > now:
            break
        current = tick, cmd
    assert current
    return (now, *current, pose, states[10], states[11]), first, history


def main():
    print("source pins", sources())
    packets = [(528550, 528515), (528600, 528565), (528650, 528615),
               (528700, 528665), (528750, 528715), (528800, 528761), (528850, 528815)]
    before = (528598, 528550, 528515, 528600, 4, 1)
    after = (528817, 528800, 528761, 528850, 3, 4)
    for tick, _ in packets[2:]:
        assert observe(tick, 528598, 528600, packets[:2])[0] == before
        visible, first, history = observe(tick, 528817, 528850, packets)
        assert visible == after and first == tick and history == [(tick, 1), (tick, 2)]
        print("same sampled fields, synthetic first carrier", first)
    # No intervening snapshot. Publication and delivery need not share a tick.
    pair = packets[:2] + packets[-2:]
    assert observe(528650, 528817, 528850, pair)[1:] == observe(528800, 528817, 528850, pair)[1:]
    # Same last pose and same player state. Without that next packet, or
    # outside SP, a change arriving on 528850 is still invisible here.
    for stream, sp in ((packets[:-1], True), (packets, False)):
        assert observe(528850, 528817, 528850, stream, sp)[0] == after[:4] + (4, 1)
    assert observe(528600, 528598, 528600, packets[:2])[0] != before
    assert observe(528600, 528598, 528600, packets[:1])[0] == before
    assert observe(528800, 528817, 528850, packets[:-1])[0] == after
    print("coalescing, SP/non-SP and absent next controls passed")


if __name__ == "__main__":
    main()
