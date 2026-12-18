from copy import deepcopy
from audit import archived, compare, need, Path, hashlib, sys, json

here = Path(__file__).resolve().parent
strict = here.parent/'motion-m103'/'compare.py'
need(hashlib.sha256(strict.read_bytes().replace(b'\r\n',b'\n')).hexdigest() ==
     '6aa077d3cf051aa2696b7fdd37dd09a19a2f867d0b838aa57f8825b9370c953e', 'M103 revision')
sys.path.insert(0,str(strict.parent))
from compare import batches

base, earlier = archived(665), archived(664)
out = compare(base,earlier)
need(out == json.loads((here/'receipt.json').read_bytes()) and not out['identical_posted'], 'reference')
need(len(batches(base)[2])==8,'M103 reference')
try:
    batches(earlier)
except ValueError as exc:
    need(str(exc)=='order IDs','wrong M103 failure')
else:
    raise RuntimeError('M103 accepted different batches')

negative = []
for path,val in [
    (['training','done'],10),
    (['orders',0,'seq'],1021),
    (['orders',3,'then'],'exit'),
    (['stages',2,0],'auto-003-frag-rack'),
    (['stages',7,1],0),
    (['stages',11,2],1045),
    (['training','ready','7',7],36),
    (['training','slots','6',8],36),
    (['weapons','changes',3,1],36),
    (['weapons','charge',3],420),
    (['weapons','attack_to_drop','9'],[]),
    (['last_unanswered_sample'],None),
    (['clean_handover'],True),
    (['all_posted'],base['all_posted']),
    (['artifacts','report.json'],base['artifacts']['report.json'])]:
    case=deepcopy(earlier)
    p=case
    for k in path[:-1]:
        p=p[k]
    p[path[-1]]=val
    try:
        compare(base,case)
    except ValueError as exc:
        negative.append(str(exc))
    else:
        raise RuntimeError(path)
print(len(negative), 'rejected, M103 refuses earlier route, reference matched')
