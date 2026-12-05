"""Corroborate bounded E0112 static findings against local retail PE images.

No retail bytes/disassembly are emitted. This is a pin/address check, not an
instruction decoder, emulator, runtime test, or current-pose authority.
"""
from pathlib import Path
import argparse
import hashlib
import json
import struct


class Image:
    def __init__(self, path, size, digest):
        self.data = Path(path).read_bytes()
        self.digest = hashlib.sha256(self.data).hexdigest()
        assert len(self.data) == size and self.digest == digest, 'image pin'
        pe = struct.unpack_from('<I', self.data, 0x3c)[0]
        assert self.data[pe:pe+4] == b'PE\0\0'
        opt = pe + 24
        assert struct.unpack_from('<H', self.data, opt)[0] == 0x10b
        self.base = struct.unpack_from('<I', self.data, opt+28)[0]
        count = struct.unpack_from('<H', self.data, pe+6)[0]
        length = struct.unpack_from('<H', self.data, pe+20)[0]
        self.sections = [struct.unpack_from('<8sIIIIIIHHI', self.data,
                         opt+length+40*i) for i in range(count)]

    def offset(self, address):
        for _, _, rva, size, raw, *_ in self.sections:
            if self.base+rva <= address < self.base+rva+size:
                return raw+address-self.base-rva
        raise ValueError(hex(address))

    def span(self, start, end):
        a = self.offset(start)
        b = self.offset(end-1)+1
        assert b-a == end-start
        return self.data[a:b]

    def word(self, address):
        return struct.unpack('<I', self.span(address, address+4))[0]

    def string(self, address):
        at = self.offset(address)
        return self.data[at:self.data.index(b'\0', at)].decode('ascii')

    def relative_call_sites(self, start, end, target):
        # A narrowly pinned byte-pattern check; manual disassembly established
        # these instruction boundaries. Do not treat arbitrary matches as code.
        data = self.span(start, end)
        return [hex(start+i) for i in range(len(data)-4)
                if data[i] == 0xe8 and start+i+5+
                struct.unpack_from('<i', data, i+1)[0] == target]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--game', required=True)
    p.add_argument('--engine', required=True)
    args = p.parse_args()
    game = Image(args.game, 737280,
        '27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577')
    engine = Image(args.engine, 21393408,
        '4ac885ef7c214904ea00c29dcc8f99064711131210d64ad35629125da3cf4e02')
    calls = game.relative_call_sites(0x20022630, 0x20022959, 0x20045a90)
    assert calls == ['0x20022688', '0x200226d3']
    assert game.word(0x200a5a94) == 0x20022dc0
    literals = {hex(a): game.string(a) for a in
                (0x2009554c, 0x20095260, 0x20095240, 0x200901d8)}
    assert list(literals.values()) == [
        'tag_aim', 'tag_butt', 'tag_aim_animated', 'tag_flash']
    zero = struct.unpack('<3f', game.span(0x2008b34c, 0x2008b358))
    assert zero == (0.0, 0.0, 0.0)
    slots = {hex(s): hex(engine.word(0x44b310+4*s))
             for s in (0x78, 0x7c, 0x7d, 0x7e, 0x83, 0x84, 0x8b, 0x8d)}
    assert slots == {'0x78': '0x44af89', '0x7c': '0x44afd4',
                     '0x7d': '0x44afed', '0x7e': '0x44afff',
                     '0x83': '0x44b059', '0x84': '0x44b068',
                     '0x8b': '0x44b107', '0x8d': '0x44b12a'}
    spans = {'GAME-firstthink': (game, 0x20022630, 0x20022959),
             'GAME-prepare': (game, 0x20045a90, 0x20045b03),
             'GAME-controller1': (game, 0x20022dc0, 0x20022ee0),
             'GAME-writer': (game, 0x200457e0, 0x2004590c),
             'ENGINE-mask-gate': (engine, 0x449ff0, 0x44a047),
             'ENGINE-local-base': (engine, 0x449f50, 0x449f88),
             'ENGINE-matrix-base': (engine, 0x449ec0, 0x449ef8)}
    result = {'schema': 1, 'experiment': 'E0112', 'status': 'STATIC_PINS_PASS',
              'GAME_sha256': game.digest, 'ENGINE_sha256': engine.digest,
              'non_actor_prepare_call_sites': calls,
              'controller1': '0x20022dc0', 'tag_literals': literals,
              'controller_translation': zero, 'dispatch_slots': slots,
              'spans': {name: {'start': hex(a), 'end_exclusive': hex(b),
                        'sha256': hashlib.sha256(image.span(a, b)).hexdigest()}
                        for name, (image, a, b) in spans.items()},
              'runtime_test': False, 'numerical_equivalence': False,
              'current_pose_provider_implemented': False}
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
