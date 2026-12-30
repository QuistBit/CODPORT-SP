"""Independent check of the actual ninth transition. No claim for missing contact telemetry."""
from pathlib import Path
import re,zipfile,hashlib
def inspect(root,report,rows):
    archive,=[v for v in report['original_archives'] if Path(v['path']).name=='pak4.pk3']
    with zipfile.ZipFile(archive['path'])as z: raw=z.read('maps/training.gsc')
    sha=lambda b:hashlib.sha256(b).hexdigest()
    assert sha(raw)=='bb86a2a21f3fa39c8e53ecc59d47c099095a719aa11e59c56d7f87eb24170315'
    lines=raw.decode('latin1').splitlines()
    assert all(t.strip()=='level waittill ("grenade");'for t in lines[666:669])
    assert lines[672].strip()=='objective_state(9, "done");' and lines[673].strip()=='objective_current(10);'
    assert lines[1542].strip()=='self waittill ("trigger");' and lines[1544].strip()=='level notify ("grenade");'
    source=(root/'src/game/g_cod1_trigger_damage.inc').read_bytes().replace(b'\r\n',b'\n')
    blast,segment=source.split(b'int G_Cod1GrenadeDamageTriggers(')
    assert b'[R226] GRENADE_TARGET source=blast' in blast and b'[R226]' not in segment
    assert b'G_Cod1GscTestEntityEventWithPayload(e,"trigger",values,2,&awakened);' in segment
    def one(pattern):
        found=[i for i,l in enumerate(rows,1) if re.match(pattern,l)]
        assert len(found)==1,(pattern,len(found))
        return found[0]
    def group(tag,q,expected):
        n=one(r'^\[E0335 PLAYER\] '+tag+' seq='+str(q)+' '+expected+' ')
        assert rows[n+10].startswith('[E0330 OBJ] seq='+str(q)+' index=8 state=3 ')
        for k,state in ((9,4 if q<1027 else 3),(10,1 if q<1027 else 4)):
            assert rows[n+2+k].startswith(f'[E0330 OBJ] seq={q} index={k} state={state} '),(n,k)
        return n
    hits=[]
    for i,line in enumerate(rows,1):
        if line.startswith('[R226] GRENADE_TARGET '):
            m=re.fullmatch(r'\[R226\] GRENADE_TARGET source=blast entity=(\d+) generation=(\d+) damage=(\d+) awakened=([01])',line)
            assert m
            hits.append([i,*map(int,m.groups())])
    assert [r[1:]for r in hits]==[[185,1,247,0],[186,1,167,0],[184,1,201,1]]
    before=group('sample',1026,'snap=426650 weapon=14 state=8 clip=1')
    completed=group('sample',1027,'snap=431950 weapon=14 state=0 clip=1')
    permit=one(r'^\[voice start\] owner=174 tick=430600 seq=625 alias=training_moody_grenade05$')
    assert hits[0][0]<hits[1][0]<before<hits[2][0]<permit<completed
    throws=[int(m[1]) for line in rows if (m:=re.fullmatch(r'\[E0330 ROUTE\] press seq=(\d+) time=\d+ button=X duration=680',line)) and int(m[1])>=980]
    assert throws==[983,991,1016,1025]
    post=[row for row in rows[completed:] if row.startswith('[E0330 ROUTE] press') and ' button=X ' in row]
    assert post==[]
    return dict(script=sha(raw),source=sha(source),reports=hits,voice=permit,
        last_active=before,completed=completed,after_objective_attack=None,
        distinct_blast_targets_before_snapshot=3,authenticated_contact=False,all_blasts_before_nine=True,
        throw_seq=throws,remaining=1)
