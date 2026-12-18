"""E0667 mutation tests on selected lines only. No raw text exported."""
from pathlib import Path
import runpy
import sys

a = runpy.run_path(str(Path(__file__).with_name('elder.py')))
raw = a['read'](sys.argv[1],'7b34a194f7802c44a8e732dbd8969229ae44f001937a0fcaa370cc778a2ff464',128<<20)
rows = raw.decode('latin1').splitlines()
pick = [19742,19759,19760,19826,21888,21909,21951,21952,21983,21984,22036,22145,
        22203,22232,22444,22675,22676,22758,23420,23498,23632]
part = [rows[n-1] for n in pick]
inspect = lambda lines:a['inspect'](lines,0)
assert list(map(len,inspect(part)['before_W']))==[0,7]
one = [s for n,s in zip(pick,part) if not (21952<=n<=22036 or n>=23420)]
assert len(inspect(one)['voices'])==1  # all evidence gone is indistinguishable here
for i in range(len(part)):
    for bad in (part[:i]+part[i+1:],part[:i]+[part[i]]+part[i:]):
        try:
            inspect(bad)
        except (AssertionError, KeyError):
            continue
        raise AssertionError(i)
for i,x,y in [(8,'generation=1','generation=2'),(6,'woken=1','woken=0'),
              (7,'elder2','elder1'),(4,'1162021','1060981'),(7,'52000','51950')]:
    assert x in part[i]
    try:
        inspect(part[:i]+[part[i].replace(x,y)]+part[i+1:])
    except AssertionError:
        continue
    raise AssertionError(i)
print('47 mutations rejected. Removing every trace of Elder2 admits a single recorded chain.')
