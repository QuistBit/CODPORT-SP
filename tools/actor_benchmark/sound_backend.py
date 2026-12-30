"""Classify startup and mixer evidence without copying raw console lines."""
import re


START = "------- sound initialization -------"
DS = "Initializing DirectSound"
DS_ERROR = "DirectSound init: "
INFO = "----- Sound Info -----"
PCM = "[E0331 PCM] "
RATES = (11025, 22050, 44100)
# win_snd.c uses a 64 KiB secondary buffer, 16-bit stereo.
FRAMES = 16384
SINK = re.compile(r"software output active rate=([0-9]{5}) channels=2 bits=16 frames=([0-9]{1,6})")
PULSE = re.compile(r"played=([0-9]{1,20}) committed=([0-9]{1,20}) nonzero=([0-9]{1,20}) digest=[a-f0-9]{1,16}")
RESULT = re.compile(r"(CoInitialize|Initialize|CoCreateInstance8?|SetCooperativeLevel|Play|GetCaps|"
                    r"CreateSoundBuffer\((?:hardware|software)\))=(0x[a-fA-F0-9]{8})")


def sound_info(rows, start):
    block = rows[start+1:start+15]
    end = "----------------------"
    if end not in block:
        return None
    values = {}
    for line in block[:block.index(end)]:
        m = re.fullmatch(r" *([0-9]{1,7}) (speed|stereo|samplebits|samples|submission_chunk)", line)
        if m:
            if m[2] in values:
                return None
            values[m[2]] = int(m[1])
    if (values.get("speed") not in RATES or values.get("stereo") != 1 or values.get("samplebits") != 16
            or values.get("submission_chunk") != 1 or not values.get("samples") or values["samples"] % 2):
        return None
    return dict(rate=values["speed"], channels=2, bits=16, frames=values["samples"]//2)


def directsound(rows, device, errors, info):
    results = {}
    for line in errors:
        for part in rows[line][len(DS_ERROR):].split():
            code = RESULT.fullmatch(part)
            if (not code or code[1] in results or int(code[2], 16) == 0
                    or (line < device) != (code[1] == "CoInitialize")):
                return None
            results[code[1]] = code[2].lower()
    # CoInitialize and Initialize warnings alone do not terminate SNDDMA_InitDS.
    terminal = {"CoCreateInstance", "SetCooperativeLevel", "CreateSoundBuffer(software)", "Play", "GetCaps"}
    fatal = terminal.intersection(results)
    if not info:
        if len(fatal) == 1:
            return dict(state="DIRECTSOUND_FAILED", errors=results)
        return None
    fmt = sound_info(rows, info[0])
    if not fmt or fatal or info[0] <= max([device, *errors]):
        return None
    return dict(state="DIRECTSOUND_READY", format=fmt, errors=results)


def software(rows, pcm, info):
    sink = SINK.fullmatch(rows[pcm[0]][len(PCM):])
    if not sink or not info or pcm[0] >= info[0]:
        return None
    rate, frames = map(int, sink.groups())
    fmt = sound_info(rows, info[0])
    if frames != FRAMES or fmt != dict(rate=rate, channels=2, bits=16, frames=frames):
        return None
    played = committed = nonzero = 0
    mixing = False
    for line in pcm[1:]:
        pulse = PULSE.fullmatch(rows[line][len(PCM):])
        if not pulse or line <= info[0]:
            return None
        p, c, n = map(int, pulse.groups())
        # E0331PcmCursor pulses every five seconds of committed data. Each
        # cursor advance consumes less than one ring of interleaved frames.
        if not (rate*5 <= p-played < rate*5+frames and p <= c < p+frames and
                committed < c < 2**64 and 0 <= n-nonzero <= p-played):
            return None
        mixing |= played > 0 and n > nonzero
        played, committed, nonzero = p, c, n
    return dict(state="PCM_MIXING" if mixing else "PCM_READY", format=fmt, pulses=len(pcm)-1)


def evidence(rows):
    starts, ds, errors, info, pcm = [], [], [], [], []
    for i, line in enumerate(rows):
        if line == START:
            starts.append(i)
        elif line == DS:
            ds.append(i)
        elif line.startswith(DS_ERROR):
            errors.append(i)
        elif line == INFO:
            info.append(i)
        elif line.startswith(PCM):
            pcm.append(i)
    result = None
    if (len(starts) == 1 and len(info) <= 1 and len(ds) + bool(pcm) == 1 and
            starts[0] < min(ds + errors + info + pcm)):
        if ds:
            result = directsound(rows, ds[0], errors, info)
        elif not errors:
            result = software(rows, pcm, info)
    return result or dict(state="UNKNOWN")


def relation(a, b):
    """Report differences in setup independently of the event comparison."""
    states = {a["state"], b["state"]}
    if "UNKNOWN" in states:
        return "UNCONFIRMED"
    if "DIRECTSOUND_FAILED" in states:
        return "UNAVAILABLE" if a == b else "DIFFERENT_STARTUP"
    if a["format"] != b["format"]:
        return "DIFFERENT_FORMAT"
    if "DIRECTSOUND_READY" in states and len(states) > 1:
        return "DIFFERENT_BACKENDS"
    if "PCM_READY" in states:
        return "UNCONFIRMED_MIX"
    return "SAME_SETUP" if a.get("errors") == b.get("errors") else "DIFFERENT_STARTUP"


def identity(item):
    """The paired matrix key cannot include pulse counts or wall-clock progress."""
    state = item["state"]
    errors = " ".join(f"{key}={value}" for key, value in item.get("errors", {}).items())
    if "format" not in item:
        return (state+" "+errors).rstrip()
    fmt = item["format"]
    if state == "DIRECTSOUND_READY" and not errors and fmt["rate"] == 22050 and fmt["frames"] == FRAMES:
        return "device"  # Preserve the usual Windows device label.
    backend = "PCM" if state.startswith("PCM_") else "DirectSound"
    return f"{backend} {fmt['rate']} Hz {fmt['frames']} frames {errors}".rstrip()
