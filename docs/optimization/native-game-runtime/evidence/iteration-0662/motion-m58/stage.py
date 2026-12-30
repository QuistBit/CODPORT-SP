"""Return the two GAME-private E0659 candidate texts in memory only."""
from pathlib import Path
import hashlib

HERE = Path(__file__).resolve().parent


def pin(path, expected):
    data = path.read_bytes().replace(b'\r\n', b'\n')
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(path.name)
    return data.decode('utf8')


def once(src, needle, replacement):
    if src.count(needle) != 1:
        raise ValueError(needle)
    return src.replace(needle, replacement)


def candidate(game):
    game = Path(game)
    main = pin(game/'g_main.c', '2cf2091fbc31fb9a283a796a0c055dc7f0c23b7cded9ef3bd57275d8999102f8')
    host = pin(game/'gsc_host/g_cod1_entity_host.c', '3f9815dace2c1295c06388f1ecda71bb6c38fd2cbaae97ca1d634d5adf2a4f60')
    pin(game/'gsc_host/g_cod1_actor_map_clock.inc', '731d2958d6c8d4a1fce50f826efad54cf7fa991491fb58a3874631df900ca63b')
    pin(game/'gsc_host/g_cod1_gsc_test.c', '2eeb496ce8b092bc6ae445409953f574bccb4d3386528f5ffc57980c207775ed')
    decl = 'M48Value M48Preview(M47Identity,uint64_t);'
    private = decl + '\ntypedef struct {int32_t due;uint32_t handler;int present;} M58Native;\nM58Native M58ReadNative(M47Identity,uint64_t);'
    host = once(host, decl, private)
    main = once(main, decl, private)
    mark = '/* Include privately after g_cod1_actor_orientation.inc.'
    host = once(host, mark, (HERE/'native.inc').read_text() + '\n' + mark)
    header = 'static void M49Think(gentity_t *ent,int terminal) {'
    end = 'void G_RunThink(gentity_t *ent){M49Think(ent,0);}'
    body = main[main.index(header):main.index(end)]
    altered = once(body, header, 'static void M58Body(gentity_t *ent,int terminal,M58Txn *tx) {')
    altered = once(altered, 'memcpy(&before,&m47,sizeof(before));check=1;',
                   'memcpy(&before,&m47,sizeof(before));check=1;M58Arm(tx,ent,&before);')
    post = 'if(terminal)X42Sample(ent,1,check,passed);'
    altered = once(altered, post, post + '\n        M58ScriptDone(tx,ent,check,passed);')
    take = 'if(check){int role=M47Take(ent);'
    altered = once(altered, take, take + 'M58Take(tx,ent,role);')
    main = once(main, body, (HERE/'timer.inc').read_text() + '\n' + altered + (HERE/'wrapper.inc').read_text())
    return {'g_main.c': main, 'gsc_host/g_cod1_entity_host.c': host}
